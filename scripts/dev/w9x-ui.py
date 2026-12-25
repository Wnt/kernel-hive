#!/usr/bin/env python3
"""w9x-ui.py — see and drive a Win9x guest's UI: QMP for the hardware side, the in-guest
AutoIt agent (streamhost/guest-agents/win9x/khui.au3, TCP :7789) for the Windows side.

WHY. A framebuffer and a keyboard are enough to drive a guest blind, and that is what
it is: every step is a screenshot, a guessed coordinate and a pause. AutoIt v3 runs in
the guest and can name what is on the screen — windows, controls, menus, Office command
bars — with their rectangles, and act on a control by handle, not by pixel. This tool
is the one client for both planes, so a recipe reads "find the button, click it".

target (one of):
  --station ID     live station: QMP at stations/ID/qmp.sock, agent at the guest's
                   retronet address (registry/stations/ID.json retronet.address, or --guest IP)
  --rig DIR        a clone: QMP at DIR/qmp.sock; when its QEMU runs in a private netns
                   (unshare -n + slirp hostfwd) the tool enters it and dials 127.0.0.1

hardware verbs (QMP — work with no agent, and in a full-screen DirectDraw mode):
  shot OUT.png [X,Y,W,H]     framebuffer to PNG (optional crop); prints the mode size
  key CHORD...               qcodes, '+' or '-' chords: key meta_l+r  key alt-f4  key ret
  type TEXT                  US-layout text as key presses
  hold KEY... / release KEY...
  ps2 [left|right|middle] [N]   a REAL PS/2 button click where the cursor is
  rel DX DY                  relative PS/2 motion (small steps)
  abs X Y                    absolute pointer to pixel X,Y through QEMU (usb-tablet, or vmmouse + its guest driver)
  drag OUTDIR DX DY [STEPS [MS]]  hold the left button, move there and back, one PPM per step
  cd DIR|FILE... / eject     guest-cd.py insert / eject
  sysreset                   the reset button (QMP system_reset); the QEMU process and its devices stay
  awake [SECS]               (stations) hold the wake lease SECS seconds, default 600: run it in the
                             background around a sequence; every command also holds it while it runs
  hmp LINE                   (rigs only) monitor command: hmp savevm kit1 / hmp loadvm kit1
  exec CMD                   COMMAND.COM through the :7788 exec agent (stdout only)

agent verbs (everything is one TCP round trip):
  install [AU3SETUP.EXE]     once per guest: AutoIt v3.2.12.1 + the agent into C:/KHUI, autostarted on every boot
  up                         start an installed agent that is not answering (Start > Run)
  ping | wins [all] | tree WIN [DEPTH] | menu WIN | at X Y | focus | text WIN
  act WIN | close WIN | state WIN min|max|restore|hide|show | move WIN X Y [W H]
  click WIN CTRL [button [n]]   ControlClick (no cursor, no focus needed)
  mclick X Y [button [n]]       cursor to X,Y + mouse_event click
  mmove X Y                     cursor to X,Y (pair with `ps2` for a hardware click)
  send KEYS                     AutoIt Send() syntax: send '!fo'  send '{F5}x97:l97{ENTER}'
  csend WIN CTRL KEYS | settext WIN CTRL TEXT | cmd WIN CTRL COMMAND [OPTION]
  menusel WIN ITEM [SUB...]     WinMenuSelectItem
  run CMDLINE | procs | kill PID|NAME
  eval EXPR                     any AutoIt expression: eval 'WinGetTitle("")'
  script FILE|-                 run a whole .au3 (khlib.au3 is included; Out(s) returns text)
  bars APP [all]                Office command bars with screen rects: bars Excel | bars Word
  icons                         desktop icons: x,y TAB name
  iconset FILE                  put icons back where a saved `icons` listing had them
  put LOCAL REMOTE | get REMOTE [LOCAL]    file transfer, binary safe
  video                         ChangeDisplaySettings(NULL, CDS_RESET): un-wedge a striped VBEMP display
  quit                          stop the agent
WIN is 0xHWND, a title substring, or AutoIt's "[CLASS:x; TITLE:y]". CTRL is a ClassNN
(Button2), an ID (#1), a 0xHWND, or text. An argument @localenv:NAME is replaced, on the box,
by that value from registry/local.env (a password to type). docs/lab/W9X-UI.md has the worked examples.
"""

import base64
import json
import os
import re
import shlex
import socket
import subprocess
import sys
import time

STATIONS = "/data/vms/streamhost/stations"
AGENT_PORT = 7789
EXEC_PORT = 7788
GUEST_AGENT_DIR = "C:\\KHUI"
AUTOIT_EXE = "C:\\KHUI\\AUTOIT3.EXE"

KEYMAP = {
    " ": "spc",
    "\n": "ret",
    "\t": "tab",
    "-": "minus",
    "=": "equal",
    "[": "bracket_left",
    "]": "bracket_right",
    "\\": "backslash",
    ";": "semicolon",
    "'": "apostrophe",
    ",": "comma",
    ".": "dot",
    "/": "slash",
    "`": "grave_accent",
}
SHIFTMAP = {
    "!": "1",
    "@": "2",
    "#": "3",
    "$": "4",
    "%": "5",
    "^": "6",
    "&": "7",
    "*": "8",
    "(": "9",
    ")": "0",
    "_": "minus",
    "+": "equal",
    "{": "bracket_left",
    "}": "bracket_right",
    "|": "backslash",
    ":": "semicolon",
    '"': "apostrophe",
    "<": "comma",
    ">": "dot",
    "?": "slash",
    "~": "grave_accent",
}


def die(msg: str, code: int = 1):
    print("w9x-ui: " + msg, file=sys.stderr)
    sys.exit(code)


def on_box() -> bool:
    return os.path.isdir(STATIONS) and os.path.exists("/usr/sbin/qm")


class QMP:
    def __init__(self, path: str):
        self.s = socket.socket(socket.AF_UNIX)
        self.s.settimeout(30)
        self.s.connect(path)
        self.f = self.s.makefile("rwb")
        self._read()
        self.cmd("qmp_capabilities")

    def _read(self) -> dict:
        while True:
            line = self.f.readline()
            if not line:
                raise RuntimeError("QMP closed")
            msg = json.loads(line)
            if "event" not in msg:
                return msg

    def cmd(self, execute: str, **args) -> dict:
        req = {"execute": execute}
        if args:
            req["arguments"] = args
        self.f.write(json.dumps(req).encode() + b"\n")
        self.f.flush()
        r = self._read()
        if "error" in r:
            raise RuntimeError(f"QMP {execute}: {r['error'].get('desc')}")
        return r

    def screendump(self, path: str):
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "lib"))
        from labqmp import dump_screen

        dump_screen(self.s, self._read, path)

    def events(self, evs: list):
        self.cmd("input-send-event", events=evs)


def kev(k: str, down: bool) -> dict:
    return {"type": "key", "data": {"down": down, "key": {"type": "qcode", "data": k}}}


class Target:
    def __init__(self, station: str | None, rig: str | None, guest: str | None):
        self.station, self.rig = station, rig
        self.dir = os.path.join(STATIONS, station) if station else os.path.abspath(rig)
        self.qmp_path = os.path.join(self.dir, "qmp.sock")
        self.host = guest or ("127.0.0.1" if rig else self._station_ip())
        self._qmp = None

    def _station_ip(self) -> str:
        here = os.path.dirname(os.path.dirname(os.path.dirname(os.path.realpath(__file__))))
        try:
            with open(os.path.join(here, "registry", "stations", f"{self.station}.json")) as fh:
                ip = json.load(fh).get("retronet", {}).get("address")
        except OSError:
            ip = None
        if not ip:
            die(f"no retronet.address for station {self.station}; pass --guest IP")
        return ip

    def netns_pid(self) -> int | None:
        """PID whose netns the agent's hostfwd lives in, when it is not ours."""
        if not self.rig:
            return None
        try:
            pid = int(slurp(os.path.join(self.dir, "qemu.pid")).strip())
            if os.readlink(f"/proc/{pid}/ns/net") != os.readlink("/proc/self/ns/net"):
                return pid
        except (OSError, ValueError):
            pass
        return None

    @property
    def qmp(self) -> QMP:
        if self._qmp is None:
            self._qmp = QMP(self.qmp_path)
        return self._qmp

    def qmp_close(self):
        """QMP serves one client at a time: let go before a helper (guest-cd.py) connects."""
        if self._qmp is not None:
            self._qmp.f.close()
            self._qmp.s.close()
            self._qmp = None

    # ---- :7788 exec agent (warpnet 'E') ----
    def exec(self, cmd: str, timeout: float = 130) -> tuple[str, int | None]:
        s = socket.create_connection((self.host, EXEC_PORT), 10)
        s.settimeout(timeout)
        s.sendall(("E " + cmd + "\n").encode("cp1252"))
        buf = b""
        while b"\n.\n" not in buf and not buf.startswith(b".\n"):
            d = s.recv(65536)
            if not d:
                break
            buf += d
        s.close()
        out, rc = "", None
        for line in buf.split(b"\n"):
            if line.startswith(b"O "):
                out += base64.b64decode(line[2:]).decode("cp1252", "replace")
            elif line.startswith(b"X "):
                rc = int(line[2:] or 0)
        return out, rc

    # ---- :7789 AutoIt agent ----
    def agent(self, verb: str, args: list[str] | None = None, body: bytes = b"", timeout: float = 120) -> bytes:
        head = "\t".join([verb] + (args or [])).encode("cp1252", "replace")
        if b"\n" in head:
            die("an argument holds a newline; use `script` for multi-line input")
        s = socket.create_connection((self.host, AGENT_PORT), 10)
        s.settimeout(timeout)
        s.sendall(f"{len(head)} {len(body)}\n".encode() + head + body)
        buf = b""
        while True:
            d = s.recv(65536)
            if not d:
                break
            buf += d
        s.close()
        return buf


def text(b: bytes) -> str:
    return b.decode("cp1252", "replace").replace("\r\n", "\n")


def do_shot(t: Target, a: list[str]):
    if not a:
        die("shot OUT.png [X,Y,W,H]")
    out = os.path.abspath(a[0])
    ppm = out + ".ppm"
    t.qmp.screendump(ppm)
    with open(ppm, "rb") as fh:
        fh.readline()
        size = fh.readline().decode().strip()
    cmd = ["convert", ppm, "-define", "png:exclude-chunks=date,time"]  # same pixels, same bytes
    if len(a) > 1:
        x, y, w, h = (int(v) for v in a[1].split(","))
        cmd += ["-crop", f"{w}x{h}+{x}+{y}", "+repage"]
    subprocess.check_call(cmd + [out])
    os.unlink(ppm)
    os.chmod(out, 0o644)
    print(f"{out} mode={size.replace(' ', 'x')}")


def do_key(t: Target, a: list[str]):
    for chord in a:
        # '+' or '-' joins a chord (alt+f4, ctrl-esc); a lone "-" or "+" is not a separator
        ks = [k for k in re.split(r"[+-]", chord) if k] if len(chord) > 1 else [chord]
        ks = [{"-": "minus", "+": "equal"}.get(k, k) for k in ks]
        t.qmp.events([kev(k, True) for k in ks])
        time.sleep(0.05)
        t.qmp.events([kev(k, False) for k in reversed(ks)])
        time.sleep(0.1)


def do_type(t: Target, a: list[str]):
    for ch in " ".join(a):
        if ch in SHIFTMAP:
            ks = ["shift", SHIFTMAP[ch]]
        elif ch.isupper():
            ks = ["shift", ch.lower()]
        else:
            ks = [KEYMAP.get(ch, ch)]
        t.qmp.events([kev(k, True) for k in ks])
        time.sleep(0.03)
        t.qmp.events([kev(k, False) for k in reversed(ks)])
        time.sleep(0.05)


def do_ps2(t: Target, a: list[str]):
    button = a[0] if a else "left"
    for i in range(int(a[1]) if len(a) > 1 else 1):
        if i:
            time.sleep(0.08)
        t.qmp.events([{"type": "btn", "data": {"down": True, "button": button}}])
        time.sleep(0.08)
        t.qmp.events([{"type": "btn", "data": {"down": False, "button": button}}])


def do_drag(t: Target, a: list[str]):
    """Hold the left PS/2 button at the pointer's place, move DX,DY in STEPS relative steps
    and back again, and dump the framebuffer MS milliseconds after every step: the frames
    show what the guest had painted mid-drag (a torn window is torn in the framebuffer)."""
    if len(a) < 3:
        die("drag OUTDIR DX DY [STEPS [MS]]")
    out = os.path.abspath(a[0])
    dx, dy = int(a[1]), int(a[2])
    steps = int(a[3]) if len(a) > 3 else 12
    ms = int(a[4]) if len(a) > 4 else 45
    os.makedirs(out, exist_ok=True)
    os.chmod(out, 0o775)
    n = 0

    def frame():
        nonlocal n
        time.sleep(ms / 1000)
        t.qmp.screendump(os.path.join(out, f"{n:03d}.ppm"))
        n += 1

    t.qmp.events([{"type": "btn", "data": {"down": True, "button": "left"}}])
    time.sleep(0.15)
    try:
        for sign in (1, -1):
            for i in range(steps):
                do_rel(
                    t,
                    [
                        str(sign * (dx * (i + 1) // steps - dx * i // steps)),
                        str(sign * (dy * (i + 1) // steps - dy * i // steps)),
                    ],
                )
                frame()
    finally:
        t.qmp.events([{"type": "btn", "data": {"down": False, "button": "left"}}])
    for f in os.listdir(out):
        os.chmod(os.path.join(out, f), 0o644)
    print(f"{out}: {n} frames, {ms} ms after each step")


def do_rel(t: Target, a: list[str]):
    dx, dy = int(a[0]), int(a[1])
    while dx or dy:
        sx = max(-4, min(4, dx))
        sy = max(-4, min(4, dy))
        t.qmp.events(
            [{"type": "rel", "data": {"axis": "x", "value": sx}}, {"type": "rel", "data": {"axis": "y", "value": sy}}]
        )
        dx, dy = dx - sx, dy - sy
        time.sleep(0.008)


def do_abs(t: Target, a: list[str]):
    """Absolute pointer through QEMU's own input layer (a tablet, or vmmouse with its guest
    driver): pixel X Y on the current mode, whose size comes from a screendump header."""
    if len(a) != 2:
        die("abs X Y")
    ppm = f"/tmp/w9x-ui-abs-{os.getpid()}.ppm"
    t.qmp.screendump(ppm)
    with open(ppm, "rb") as fh:
        fh.readline()
        w, h = (int(v) for v in fh.readline().split())
    os.unlink(ppm)
    x, y = int(a[0]) * 0x7FFF // max(1, w - 1), int(a[1]) * 0x7FFF // max(1, h - 1)
    t.qmp.events(
        [{"type": "abs", "data": {"axis": "x", "value": x}}, {"type": "abs", "data": {"axis": "y", "value": y}}]
    )


def do_cd(t: Target, verb: str, a: list[str]):
    tool = os.path.join(os.path.dirname(os.path.realpath(__file__)), "guest-cd.py")
    t.qmp_close()  # a station's wake proof left our connection open, and QMP serves one client
    sys.exit(
        subprocess.call(
            [sys.executable, tool, "insert" if verb == "cd" else "eject", "--qmp", t.qmp_path]
            + [os.path.abspath(p) for p in a]
        )
    )


def w9x_install():
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "lib"))
    import w9x_install as mod

    return mod


QMP_VERBS = ("shot", "key", "type", "hold", "release", "ps2", "rel", "abs", "drag", "cd", "eject", "hmp", "sysreset")


def slurp(path, mode="r"):
    with open(path, mode) as f:
        return f.read()


def local_env(name):
    """A value from the box's gitignored registry/local.env, so a secret never rides a command line."""
    with open("/data/kernel-hive/registry/local.env") as f:
        for line in f:
            key, _, val = line.strip().partition("=")
            if key == name:
                return val.strip("'\"")
    die(f"{name} is not in registry/local.env")


def main() -> int:
    argv = sys.argv[1:]
    station = rig = guest = None
    while argv and argv[0].startswith("--"):
        opt = argv.pop(0)
        if opt in ("-h", "--help"):
            print(__doc__)
            return 0
        if not argv:
            die(f"{opt} needs a value", 2)
        val = argv.pop(0)
        if opt == "--station":
            station = val
        elif opt == "--rig":
            rig = val
        elif opt == "--guest":
            guest = val
        else:
            die(f"unknown option {opt}", 2)
    if not argv or bool(station) == bool(rig):
        print(__doc__)
        return 2
    verb, a = argv[0], argv[1:]

    if not on_box():
        here = os.path.realpath(__file__)
        if not here.startswith("/data/"):
            here = "/data/kernel-hive/scripts/dev/w9x-ui.py"
        stdin = None if verb in ("script", "put") else subprocess.DEVNULL
        return subprocess.call(
            ["ssh", "lab", "python3 " + " ".join(shlex.quote(x) for x in [here] + sys.argv[1:])], stdin=stdin
        )

    a = [local_env(x[10:]) if x.startswith("@localenv:") else x for x in a]
    t = Target(station, rig, guest)
    if station:
        # A station is idle-paused 60 s after its last visitor, and a paused guest acks input
        # it never sees: hold streamhost's wake lease for this command and prove it runs.
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.realpath(__file__)), "..", "lib"))
        import guest_wake

        guest_wake.hold_lease(station)
        guest_wake.wake(lambda c: t.qmp.cmd(c).get("return"), station)
        if verb == "awake":  # keep it awake across a sequence of commands: run in the background
            t.qmp_close()
            time.sleep(float(a[0]) if a else 600)
            return 0
    pid = t.netns_pid()
    if pid and os.environ.get("W9XUI_IN_NS") != "1" and verb not in QMP_VERBS:
        os.environ["W9XUI_IN_NS"] = "1"
        me = [sys.executable, os.path.realpath(__file__)]
        os.execvp("nsenter", ["nsenter", "-t", str(pid), "-n", *me, *sys.argv[1:]])

    if verb == "shot":
        do_shot(t, a)
    elif verb == "key":
        do_key(t, a)
    elif verb == "type":
        do_type(t, a)
    elif verb in ("hold", "release"):
        t.qmp.events([kev(k, verb == "hold") for k in a])
    elif verb == "ps2":
        do_ps2(t, a)
    elif verb == "drag":
        do_drag(t, a)
    elif verb == "rel":
        do_rel(t, a)
    elif verb == "abs":
        do_abs(t, a)
    elif verb in ("cd", "eject"):
        do_cd(t, verb, a)
    elif verb == "sysreset":
        # the reset button: a Win95 that hung in its own shutdown (the striped text screen) boots again
        t.qmp.cmd("system_reset")
    elif verb == "hmp":
        if not rig:
            die("hmp is for rigs (savevm/loadvm on a clone); a station's checkpoint goes through checkpoint-guard")
        print(t.qmp.cmd("human-monitor-command", **{"command-line": " ".join(a)}).get("return", "").rstrip())
        if a and a[0] == "loadvm" and not t.qmp.cmd("query-status")["return"].get("running"):
            t.qmp.cmd("cont")  # seen: loadvm left the clone "paused (restore-vm)"; every agent call then timed out
    elif verb == "exec":
        out, rc = t.exec(" ".join(a))
        sys.stdout.write(out)
        return 0 if rc in (0, None) else 1
    elif verb == "install":
        w9x_install().do_install(sys.modules[__name__], t, a)
    elif verb == "up":
        w9x_install().do_up(sys.modules[__name__], t, a)
    elif verb == "script":
        src = sys.stdin.buffer.read() if (not a or a[0] == "-") else slurp(a[0], "rb")
        src = src.replace(b"\r\n", b"\n").replace(b"\n", b"\r\n")
        sys.stdout.write(text(t.agent("script", a[1:], src, timeout=600)))
    elif verb == "iconset":
        if len(a) != 1:
            die("iconset FILE   (a saved `icons` listing)")
        remote = GUEST_AGENT_DIR + "\\TMP\\ICONS.TXT"
        with open(a[0], "rb") as fh:
            t.agent("put", [remote], fh.read().replace(b"\r\n", b"\n").replace(b"\n", b"\r\n"))
        sys.stdout.write(text(t.agent("iconset", [remote])))
    elif verb == "put":
        if len(a) != 2:
            die("put LOCAL REMOTE")
        sys.stdout.write(text(t.agent("put", [a[1]], slurp(a[0], "rb"))))
    elif verb == "get":
        if not a:
            die("get REMOTE [LOCAL]")
        data = t.agent("get", [a[0]])
        if data.startswith(b"ERR "):
            die(text(data).rstrip())
        if len(a) > 1:
            with open(a[1], "wb") as fh:
                fh.write(data)
            print(f"{a[1]} {len(data)} bytes")
        else:
            sys.stdout.write(text(data))
    else:
        out = text(t.agent(verb, a))
        sys.stdout.write(out if out.endswith("\n") or not out else out + "\n")
        if out.startswith("ERR "):
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
