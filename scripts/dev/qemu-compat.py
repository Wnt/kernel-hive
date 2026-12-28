#!/usr/bin/env python3
"""qemu-compat.py: does a station's checkpoint work in another QEMU build? docs/lab/MUSEUM-QEMU.md

    qemu-compat.py <station> --new /opt/qemu-museum-1        both builds, side by side
    qemu-compat.py <station> --new DIR --only new --keep     leave the clone running
        --keys "dir\\n"  --at 0.3,0.4  --click right  --wait 20
        --set "-vga std=cirrus"  --add "-global ..."  --firmware DIR

Runs on labhost, as root. It reads the command line of the station's running QEMU, copies the writable
disks and starts one clone with the old binary and one with the new, confined like the station and off
every network. Both get the same input. The result is one picture: old in the top row, new below.
The running station is only read.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import shlex
import shutil
import signal
import socket
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path("/data/vms/sandbox/qemu-compat")
SLOTS = {"old": 1010, "new": 1011}
SOCKET_FD = re.compile(r"^socket,.*\bfd=\d+")
SHIFT = dict(zip('!@#$%^&*()_+{}|:"~<>?', "1234567890-=[]\\;'`,./", strict=True))
NAMES = {
    " ": "spc", "\n": "ret", "\t": "tab", "-": "minus", "=": "equal", "[": "bracket_left", "]": "bracket_right",
    "\\": "backslash", ";": "semicolon", "'": "apostrophe", "`": "grave_accent", ",": "comma", ".": "dot",
    "/": "slash", "\x1b": "esc",
}  # fmt: skip


def running(station: str) -> tuple[str, list[str]]:
    for proc in Path("/proc").glob("[0-9]*"):
        try:
            argv = (proc / "cmdline").read_bytes().decode().split("\0")[:-1]
            exe = os.readlink(proc / "exe").removesuffix(" (deleted)")
        except OSError:
            continue
        if "/bin/qemu-system-" in exe and "-name" in argv:
            name = argv[argv.index("-name") + 1].split(",")[0]
            if name == f"streamhost-{station}" or name.startswith(f"streamhost-{station}-vmid"):
                return exe, argv
    sys.exit(f"{station}: no QEMU is running under that name")


def pairs(argv: list[str]) -> list[list[str]]:
    out: list[list[str]] = []
    for word in argv[1:]:
        if re.match(r"-[a-zA-Z]", word) or not out or len(out[-1]) == 2:
            out.append([word])
        else:
            out[-1].append(word)
    return out


def field(value: str, key: str) -> str:
    found = re.search(rf"(?:^|,){key}=([^,]*)", value)
    return found[1] if found else ""


def copy(path: str, where: Path) -> str:
    target = where / Path(path).name
    if not target.exists():
        subprocess.run(["cp", "--reflink=auto", "--sparse=auto", path, str(target)], check=True)
    return str(target)


def offline(value: str, tap: str) -> str:
    """A tap becomes a user network that reaches nothing; the device and its MAC stay."""
    kind, _, rest = value.partition(",")
    if tap and kind == "tap":
        return f"tap,id={field(value, 'id')},ifname={tap},script=no,downscript=no"
    keep = [
        o for o in rest.split(",") if o and not re.match(r"(fd|ifname|script|downscript|hostfwd|vhost|restrict)=", o)
    ]
    return ",".join(["user" if kind in ("tap", "user") else kind, *keep, *(["restrict=on"] if kind != "none" else [])])


def clone(argv: list[str], where: Path, tap: str) -> list[str]:
    out: list[str] = []
    ptr = any(p[0] == "-device" and p[-1].startswith("kh-ptr") for p in pairs(argv))
    for option in pairs(argv):
        name, value = option[0], option[-1] if len(option) == 2 else ""
        if name in ("-S", "-sandbox", "-pidfile", "-qmp", "-add-fd", "-mon", "-daemonize", "-gdb"):
            continue
        if name == "-chardev" and SOCKET_FD.match(value):
            ident = field(value, "id")
            if f"chardev={ident},mode=" in " ".join(argv):  # a monitor
                continue
            value = f"null,id=was-{ident}" if ident.startswith("khemu") else f"null,id={ident}"
            if ident == "ptr0" and ptr:
                value = f"socket,id=ptr0,path={where}/ptr.sock,server=on,wait=off"
        elif value.startswith("chardev:khemu"):
            value = value.replace("chardev:", "chardev:was-")
        elif "/dev/fdset/" in value:
            value = "null" if name == "-serial" else f"null,id={field(value, 'id')}"
        elif name in ("-netdev", "-nic") or (name == "-net" and value.startswith(("user", "tap"))):
            value = offline(value, tap) if value != "none" else value
        elif name == "-display":
            value = "none"
        elif name == "-audiodev":
            value = f"none,id={field(value, 'id')}"
        elif name == "-name":
            value = f"compat-{where.parent.name}-{where.name}"
        elif name == "-object" and field(value, "mem-path"):
            value = value.replace(field(value, "mem-path"), copy(field(value, "mem-path"), where))
        elif name == "-drive" and field(value, "file") and "readonly=on" not in value:
            if field(value, "media") != "cdrom" and not field(value, "file").endswith(".iso"):
                value = value.replace(field(value, "file"), copy(field(value, "file"), where))
        out += [name] + ([value] if len(option) == 2 else [])
    return out + ["-S", "-qmp", f"unix:{where}/qmp.sock,server=on,wait=off", "-pidfile", f"{where}/qemu.pid"]


class Qmp:
    def __init__(self, path: Path) -> None:
        self.sock = socket.socket(socket.AF_UNIX)
        self.sock.settimeout(60)
        self.sock.connect(str(path))
        self.io = self.sock.makefile("r")
        self.io.readline()
        self("qmp_capabilities")

    def __call__(self, command: str, fd: int | None = None, **arguments: object) -> object:
        text = json.dumps({"execute": command, "arguments": arguments} if arguments else {"execute": command})
        if fd is None:
            self.sock.sendall(text.encode())
        else:
            socket.send_fds(self.sock, [text.encode()], [fd])
        while line := self.io.readline():
            reply = json.loads(line)
            if "error" in reply:
                raise RuntimeError(f"{command}: {reply['error']['desc']}")
            if "return" in reply:
                return reply["return"]
        raise RuntimeError(f"{command}: QEMU went away")

    def shot(self, path: Path) -> None:
        with open(path, "wb") as f:
            number = self("add-fd", fd=f.fileno())["fdset-id"]  # type: ignore[index]
            self("screendump", filename=f"/dev/fdset/{number}", format="png")
            self("remove-fd", **{"fdset-id": number})

    def keys(self, text: str) -> None:
        for char in text:
            shifted = char.isupper() or char in SHIFT
            char = SHIFT.get(char, char.lower())
            codes = (["shift"] if shifted else []) + [NAMES.get(char, char)]
            self("send-key", keys=[{"type": "qcode", "data": c} for c in codes])
            time.sleep(0.15)

    def move(self, x: float, y: float, click: str) -> None:
        absolute = any(m["current"] and m["absolute"] for m in self("query-mice"))  # type: ignore[attr-defined]
        if absolute:
            events = [("abs", a, int(v * 32767)) for a, v in (("x", x), ("y", y))]
            self("input-send-event", events=[{"type": t, "data": {"axis": a, "value": v}} for t, a, v in events])
        else:
            for _ in range(12):
                step = [{"type": "rel", "data": {"axis": a, "value": v}} for a, v in (("x", 9), ("y", 7))]
                self("input-send-event", events=step)
                time.sleep(0.03)
        time.sleep(0.3)
        for down in (True, False) if click != "none" else ():
            self("input-send-event", events=[{"type": "btn", "data": {"down": down, "button": click}}])
            time.sleep(0.1)


def pin(command: list[str], narrow: bool) -> None:
    """Write out what the 11.0 build took for granted: its newest machine and its own default CPU."""
    aliases = {"pc": "pc-i440fx-11.0", "q35": "pc-q35-11.0"}
    at = next((i for i, word in enumerate(command) if word in ("-machine", "-M")), None)
    if at is None:
        command += ["-machine", aliases["pc"]]
    else:
        name, comma, rest = command[at + 1].partition(",")
        command[at + 1] = aliases.get(name, name.split("+")[0]) + comma + rest
    if "-cpu" not in command:
        command += ["-cpu", "kvm32" if narrow else "kvm64"]


def start(side: str, prefix: str, exe: str, argv: list[str], options: argparse.Namespace) -> tuple[Path, str]:
    where = ROOT / options.station / side
    stop(where)
    shutil.rmtree(where, ignore_errors=True)
    where.mkdir(parents=True)
    tap = f"kqc{side}" if options.tap else ""
    if tap:
        subprocess.run(["ip", "tuntap", "add", tap, "mode", "tap", "vnet_hdr"], check=True)
    command = clone(argv, where, tap)
    old = "/".join(exe.split("/")[:3])
    if options.golden:
        command += ["-loadvm", "golden"]
    if side == "new":
        for change in options.set:
            option, _, value = change.partition("=")
            name, _, was = option.partition(" ")
            for i, word in enumerate(command[:-1]):
                if word == name and command[i + 1].split(",")[0] == was:
                    command[i + 1] = command[i + 1].replace(was, value, 1)
        for extra in options.add:
            command += shlex.split(extra)
        if "x86" in exe or "i386" in exe:
            pin(command, "i386" in exe)
        share = next((d for d in ("qemu", "kvm") if Path(f"{old}/share/{d}").is_dir()), "qemu")
        if "-L" not in command:
            command += ["-L", options.firmware or f"{old}/share/{share}"]
        elif options.firmware:
            command[command.index("-L") + 1] = options.firmware
    binary = f"{prefix}/bin/{Path(exe).name}"
    run = ["kh-emu-run", "--slot", str(SLOTS[side]), "--dir", str(where), "--ro", old]
    for word in command:
        if field(word, "mem-path"):
            run += ["--rw", field(word, "mem-path")]
    run += [f"compat-{side}", "--"]
    with open(where / "qemu.log", "wb") as log:
        (where / "command").write_text(shlex.join([*run, binary, *command]) + "\n")
        subprocess.Popen(
            [*run, binary, *command], stdout=log, stderr=log, stdin=subprocess.DEVNULL, start_new_session=True
        )
    return where, binary


def stop(where: Path) -> None:
    pidfile = where / "qemu.pid"
    if not pidfile.exists():
        return
    pid = int(pidfile.read_text())
    try:
        mine = f"compat-{where.parent.name}-{where.name}" in Path(f"/proc/{pid}/cmdline").read_text().split("\0")
    except OSError:
        return
    if mine:
        os.kill(pid, signal.SIGKILL)
        for _ in range(100):
            if not Path(f"/proc/{pid}").exists():
                return
            time.sleep(0.05)


def ready(where: Path, limit: float) -> Qmp:
    end = time.time() + limit
    while time.time() < end:
        try:
            return Qmp(where / "qmp.sock")
        except (OSError, ValueError):
            if time.time() > end - limit + 3 and not (where / "qemu.pid").exists():
                break
            time.sleep(0.2)
    raise RuntimeError("no answer: " + (where / "qemu.log").read_text()[-900:])


def exercise(where: Path, options: argparse.Namespace) -> list[Path]:
    shots = [where / f"{i}.png" for i in range(4)]
    qmp = ready(where, options.wait)
    qmp.shot(shots[0])
    qmp("cont")
    time.sleep(options.settle)
    qmp.shot(shots[1])
    qmp.keys(options.keys.encode().decode("unicode_escape"))
    time.sleep(options.settle)
    qmp.shot(shots[2])
    qmp.move(*(float(v) for v in options.at.split(",")), options.click)
    time.sleep(options.settle)
    qmp.shot(shots[3])
    print(f"{where.name}: {qmp('query-status')['status']}; {(where / 'qemu.log').read_text()[-400:].strip()}")  # type: ignore[index]
    return shots


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("station")
    parser.add_argument("--new", required=True, metavar="DIR")
    parser.add_argument("--only", choices=("old", "new"))
    parser.add_argument("--keep", action="store_true")
    parser.add_argument("--keys", default="ab")
    parser.add_argument("--at", default="0.3,0.4")
    parser.add_argument("--click", default="right", choices=("left", "right", "none"))
    parser.add_argument("--wait", type=float, default=30)
    parser.add_argument("--settle", type=float, default=2)
    parser.add_argument("--set", action="append", default=[])
    parser.add_argument("--add", action="append", default=[])
    parser.add_argument("--firmware")
    parser.add_argument("--golden", action="store_true", help="load golden: the station itself was started cold")
    parser.add_argument("--tap", action="store_true", help="a tap that leads nowhere, for virtio-net")
    options = parser.parse_args()
    exe, argv = running(options.station)
    prefixes = {"old": "/".join(exe.split("/")[:3]), "new": options.new.rstrip("/")}
    sides = [options.only] if options.only else ["old", "new"]
    rows, failed = [], 0
    clones = {side: start(side, prefixes[side], exe, argv, options)[0] for side in sides}
    for side, where in clones.items():
        try:
            rows += [str(p) for p in exercise(where, options)]
        except (RuntimeError, OSError) as error:
            failed = 1
            print(f"{side}: FAILED: {error}")
        if not options.keep:
            stop(where)
            if options.tap:
                subprocess.run(["ip", "link", "del", f"kqc{side}"], check=False)
            for left in where.iterdir():
                if left.suffix not in (".png", ".log") and left.name != "command":
                    left.unlink()
    if rows:
        sheet = ROOT / options.station / "sheet.png"
        subprocess.run(["montage", *rows, "-tile", "4x", "-geometry", "480x360+4+4", str(sheet)], check=True)
        print(sheet)
    return failed


if __name__ == "__main__":
    sys.exit(main())
