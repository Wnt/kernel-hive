#!/usr/bin/env python3
"""enable-exec.py: put the exec channel (exec_kind sh_tcp) into a RUNNING Solaris or AIX station.

Contract: docs/lab/EXEC-CHANNEL-SPEC.md. Runs on labhost as root, on the station as
its checkpoint restores it, before `checkpoint-guard recapture`:

    enable-exec.py <station>
    KH_EXEC_TOKEN=... enable-exec.py <station> --qmp S --serial S --to 127.0.0.1:PORT   # a rehearsal copy

Reset the station first and wait until its messenger has signed in again: while it does,
its window takes the keyboard. If this script stops half way, reset the station.

These guests have no way in but the desktop, so one line is typed in the Terminal
window: a root shell on the serial port. Everything else goes over that port, and the
shell ends when the work is done. Then the Terminal is cleared and the windows are
put back in their order. The picture before and after is compared; the caller decides
whether a difference is only the clock. Exit 0 = the channel answered.
"""

from __future__ import annotations

import argparse
import json
import re
import socket
import sys
import time
from collections.abc import Callable
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(ROOT / "scripts/lib"), str(ROOT / "scripts/labctl.d")]

import shexec  # noqa: E402
from guest_wake import WakeLease, wake  # noqa: E402
from labqmp import dump_screen  # noqa: E402

STATIONS = Path("/data/vms/streamhost/stations")
KH_EXEC = ROOT / "streamhost/guest-agents/unix-inetd/kh-exec.sh"

# root's shell on AIX is ksh, which keeps a history: a new one starts an empty file.
KSH_END = "rm -f /.sh_history;clear;exec ksh"

# tabs: Alt+Tab presses from the checkpoint's active window to the Terminal. The way back
# is Alt+Tab until `front`, a title bar point as below, says that window is active again.
# title: a point in the Terminal's title bar and its colour while that window is active.
# No command is typed until it is.
# tty: None where Solaris has no node for the serial port the machine has (v120): a small
# kh-exec is typed instead, unseen, and the real one goes in through it.
# open: ultra45 has no Terminal open. Its desktop has the keyboard: typing a name picks
# the icon and Return opens it. Afterwards a click where the pointer rests, on the bare
# desktop, takes the selection away again.
CONFIG = {
    "v120": {"ip": "10.99.0.204", "tabs": 0, "title": (720, 668, "b24d7a"), "tty": None},
    "voyager": {
        "ip": "10.99.0.218",
        "tabs": 2,
        "title": (79, 224, "b24d7a"),
        "front": (600, 14, "b24d7a"),
        "tty": "/dev/cua/a",
    },
    "blade1000": {"ip": "10.99.0.207", "tabs": 0, "title": (608, 654, "c87058"), "tty": "/dev/cua/a"},
    "ultra80": {"ip": "10.99.0.205", "tabs": 0, "title": (96, 718, "d9a046"), "tty": "/dev/cua/a"},
    "ultra45": {"ip": "10.99.0.206", "tabs": 0, "open": "term", "title": (60, 14, "5d53c0"), "tty": "/dev/cua/a"},
    "p5550q": {"ip": "10.99.0.208", "tabs": 0, "title": (480, 460, "eda870"), "tty": "/dev/vty0", "end": KSH_END},
}
KEYS = {
    " ": "spc",
    "/": "slash",
    "<": "shift-comma",
    ">": "shift-dot",
    "&": "shift-7",
    "\n": "ret",
    ";": "semicolon",
    "-": "minus",
    "#": "shift-3",
    "!": "shift-1",
    "$": "shift-4",
    "(": "shift-9",
    ")": "shift-0",
    "*": "shift-8",
    "|": "shift-backslash",
    "'": "apostrophe",
    "=": "equal",
    "{": "shift-bracket_left",
    "}": "shift-bracket_right",
    ".": "dot",
    "_": "shift-minus",
    "`": "grave_accent",
    '"': "shift-apostrophe",
}

# Typed with the echo off, so neither the window nor its scrollback shows it.
BOOTSTRAP = """stty -echo
umask 077
cat >/usr/sbin/kh-exec <<'E'
#!/bin/sh
read t
case $t in
@TOKEN@) echo KHX1; exec /bin/sh;;
esac
E
chmod 700 /usr/sbin/kh-exec
echo 'khexec 7788/tcp' >>/etc/services
echo 'khexec stream tcp nowait root /usr/sbin/kh-exec kh-exec' >>/etc/inetd.conf
kill -HUP `ps -e | grep inetd | cut -c1-6`
umask 022
stty echo
"""


class Qmp:
    def __init__(self, path: str):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(60)
        self.s.connect(path)
        self.f = self.s.makefile("rw")
        self.f.readline()
        self.cmd("qmp_capabilities")

    def cmd(self, name: str, **args: object) -> object:
        self.f.write(json.dumps({"execute": name, "arguments": args}) + "\n")
        self.f.flush()
        while True:
            msg = json.loads(self.f.readline())
            if "error" in msg:
                raise SystemExit(f"enable-exec: {name}: {msg['error']}")
            if "return" in msg:
                return msg["return"]

    def key(self, name: str) -> None:
        self.cmd("human-monitor-command", **{"command-line": f"sendkey {name} 60"})
        time.sleep(0.15)

    def type(self, text: str) -> None:
        for ch in text:
            self.key(KEYS.get(ch, f"shift-{ch.lower()}" if ch.isupper() else ch))

    def click(self) -> None:
        """Where the pointer rests; it is not moved."""
        for mask in (1, 0):
            self.cmd("human-monitor-command", **{"command-line": f"mouse_button {mask}"})
            time.sleep(0.2)

    def active(self, title: tuple[int, int, str], path: Path) -> bool:
        w, _, px = self.shot(path)
        at = 3 * (title[1] * w + title[0])
        return px[at : at + 3].hex() == title[2]

    def shot(self, path: Path) -> tuple[int, int, bytes]:
        path.unlink(missing_ok=True)
        dump_screen(self.s, lambda: json.loads(self.f.readline()), path)
        data = path.read_bytes()
        m = re.match(rb"P6\s+(\d+)\s+(\d+)\s+255\s", data)
        if not m:
            raise SystemExit("enable-exec: no picture")
        return int(m[1]), int(m[2]), data[m.end() :]


def difference(a: tuple[int, int, bytes], b: tuple[int, int, bytes]) -> str:
    if a[:2] != b[:2]:
        return "another size"
    w = a[0]
    px = [i for i in range(w * a[1]) if a[2][3 * i : 3 * i + 3] != b[2][3 * i : 3 * i + 3]]
    if not px:
        return "none"
    xs, ys = [i % w for i in px], [i // w for i in px]
    return f"{len(px)} pixels in x {min(xs)}-{max(xs)}, y {min(ys)}-{max(ys)}"


class Serial:
    def __init__(self, path: str):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.connect(path)
        self.s.settimeout(0.5)
        self.seen = b""

    def put(self, text: str) -> None:
        for line in text.splitlines():
            self.s.sendall(line.encode() + b"\n")
            time.sleep(0.05)

    def wait(self, pattern: bytes, seconds: float) -> re.Match[bytes] | None:
        end = time.monotonic() + seconds
        while time.monotonic() < end:
            if m := re.search(pattern, self.seen):
                return m
            try:
                self.seen += self.s.recv(65536)
            except socket.timeout:
                continue
        return None

    def run(self, text: str, seconds: float = 60) -> str:
        """Run lines in the shell; the quotes keep the echo of the line from matching."""
        self.seen = b""
        self.put(text + "\necho KH-E''ND")
        if not self.wait(rb"KH-END", seconds):
            raise SystemExit("enable-exec: the shell on the serial port does not answer")
        return self.seen.split(b"KH-END")[0].decode("latin-1").replace("\r", "")


def over_channel(host: str, port: int, token: str) -> Callable[..., str]:
    def run(text: str, seconds: float = 60) -> str:
        code, out, diag = shexec.run(host, port, token, text, seconds)
        if diag:
            raise SystemExit(f"enable-exec: {code}: {diag}")
        return out.decode("latin-1")

    return run


def upload(run: Callable[..., str], path: str, text: str) -> None:
    """A here-document, then the guest's own count of it: a serial port drops bytes silently."""
    want = len(text.encode())
    for _ in range(3):
        run(f"umask 077; cat > {path} <<'KH-EOF'\n{text.rstrip()}\nKH-EOF")
        if re.search(rf"\b{want}\b", run(f"wc -c < {path}")):
            return
    raise SystemExit(f"enable-exec: {path} did not arrive whole")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("station", choices=sorted(CONFIG))
    ap.add_argument("--qmp")
    ap.add_argument("--serial")
    ap.add_argument("--to", help="host:port of the channel, when it is not the station's own address")
    ap.add_argument("--shots", default="/tmp", help="directory for the two pictures")
    a = ap.parse_args()
    conf = CONFIG[a.station]
    token = shexec.token_for(a.station)
    if not re.fullmatch(r"[A-Za-z0-9]{8,64}", token):
        raise SystemExit("enable-exec: the token must be 8 to 64 letters and digits")
    host, port = (a.to or f"{conf['ip']}:7788").split(":")
    q = Qmp(a.qmp or str(STATIONS / a.station / "qmp.sock"))
    shots = Path(a.shots).resolve()
    with WakeLease(a.station):
        wake(q.cmd, a.station)
        before = q.shot(shots / f"{a.station}-exec-before.ppm")
        tty = Serial(a.serial or str(STATIONS / a.station / "serial.sock"))
        q.key("shift")  # a guest can lose the first key after a restore
        focus = shots / f"{a.station}-exec-focus.ppm"
        if "open" in conf:
            q.type(conf["open"] + "\n")
        tries = 20 if "open" in conf else conf["tabs"] + 2
        while not q.active(conf["title"], focus):
            if not tries or not (conf["tabs"] or "open" in conf):
                raise SystemExit("enable-exec: the Terminal is not the active window; no command was typed")
            tries -= 1
            if conf["tabs"]:
                q.key("alt-tab")
            time.sleep(4)
        if "open" in conf:
            time.sleep(5)  # the window comes before its prompt
        try:
            if conf["tty"]:
                q.type(f"sh <{conf['tty']} >{conf['tty']} 2>&1 &")
                if not q.active(conf["title"], focus):  # a messenger that lost its server opens a window
                    raise SystemExit("enable-exec: the Terminal lost the keyboard; reset the station")
                q.key("ret")
                time.sleep(3)
                tty.run("stty -echo; PS1=; PS2=")
                run = tty.run
            else:
                q.type(BOOTSTRAP.replace("@TOKEN@", token))
                time.sleep(3)
                run = over_channel(host, int(port), token)
            upload(run, "/usr/sbin/kh-exec.new", KH_EXEC.read_text().replace("@TOKEN@", token))
            run("chmod 700 /usr/sbin/kh-exec.new; mv /usr/sbin/kh-exec.new /usr/sbin/kh-exec")
            upload(run, "/tmp/kh-inst", (HERE / "guest-install.sh.in").read_text())
            print(run("sh /tmp/kh-inst 2>&1; rm -f /tmp/kh-inst", 180).strip())
        finally:
            if conf["tty"]:
                tty.put("exit")
                time.sleep(1)
            q.type(("exit" if "open" in conf else conf.get("end", "clear")) + "\n")
            time.sleep(6 if "open" in conf else 1)
            if "open" in conf:
                q.click()
            for _ in range(6 if "front" in conf else 0):
                if q.active(conf["front"], focus):
                    break
                q.key("alt-tab")
                time.sleep(4)
        time.sleep(3)
        after = q.shot(shots / f"{a.station}-exec-after.ppm")
        code, out, diag = shexec.run(host, int(port), token, "id; exit 3", 60)
    print(f"picture: {difference(before, after)}")
    print(f"channel: rc {code} (3 is right), {out.decode('latin-1').strip()} {diag}")
    return 0 if code == 3 and b"uid=0" in out else 1


if __name__ == "__main__":
    sys.exit(main())
