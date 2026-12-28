#!/usr/bin/env python3
"""The console of the PDP-11 (station decos): the machine's own text and nothing else.

    console.py            run in the kiosk's xterm; starts with RT-11's pack in the drive

F5, F6 and F7 put another disk pack in the drive and start the machine from it: RT-11, RSX-11M,
RSTS/E. The paper guide tells so. The simulator's own lines stay off the screen: what it says
before the @@BOOT@@ line of the .ini is dropped, Ctrl+E does not reach it (it would open its
command prompt), and a machine that halts is started again from the same pack.

Each start runs on a fresh sparse copy of the pack, so the master packs are never written.
Built into the station by build-guests/tiles/decos.sh; docs/guests/decos.md.
"""

import fcntl
import os
import pty
import re
import select
import shutil
import signal
import subprocess
import sys
import termios
import time
import tty

HOME = "/opt/decos"
WORK = "/tmp/decos"  # not /run: root-owned, and the kiosk runs as 'bridge'
PACKS = {b"\x1b[15~": "rt11", b"\x1b[17~": "rsx", b"\x1b[18~": "rsts"}  # xterm's F5, F6, F7
KEY = re.compile(rb"\x1b\[1[578]~")
MARK = b"@@BOOT@@"
CLEAR = b"\x1b[0m\x1b[H\x1b[2J\x1b[3J"


def show(data: bytes) -> None:
    while data:
        data = data[os.write(1, data) :]


def start(system: str) -> tuple[int, int]:
    """Puts the pack of `system` in the drive and starts the machine."""
    os.makedirs(WORK, exist_ok=True)
    disk, ini = f"{WORK}/{system}.dsk", f"{WORK}/{system}.ini"
    copy = ["cp", "--sparse=always", "--no-preserve=mode", "-f"]
    subprocess.run([*copy, f"{HOME}/disks/{system}.dsk", disk], check=True)
    with open(f"{HOME}/ini/{system}.ini") as f:
        text = f.read()
    today = time.strftime("%H:%M %d-%b-%y").upper()
    with open(ini, "w") as f:
        f.write(text.replace("@DISK@", disk).replace("@RSXDATE@", today))
    pid, line = pty.fork()
    if pid == 0:
        os.execv("/usr/local/bin/pdp11", ["pdp11", ini])
    size = fcntl.ioctl(0, termios.TIOCGWINSZ, bytes(8))
    fcntl.ioctl(line, termios.TIOCSWINSZ, size)
    return pid, line


def stop(pid: int, line: int) -> None:
    os.kill(pid, signal.SIGKILL)  # SIMH catches SIGTERM and spins on
    os.waitpid(pid, 0)
    os.close(line)
    shutil.rmtree(WORK, ignore_errors=True)


def run(system: str) -> str:
    """One machine from start to halt or to another pack; says which pack comes next."""
    show(CLEAR)
    pid, line = start(system)
    unseen: bytes | None = b""
    try:
        while True:
            ready, _, _ = select.select([0, line], [], [])
            if line in ready:
                try:
                    data = os.read(line, 65536)
                except OSError:
                    data = b""
                if not data:
                    time.sleep(1)
                    return system
                if unseen is not None:
                    unseen += data
                    head, mark, data = unseen.partition(MARK)
                    if not mark or b"\n" not in data:
                        continue
                    unseen, data = None, data.partition(b"\n")[2]
                show(data)
            if 0 in ready:
                typed = os.read(0, 4096)
                if not typed:
                    sys.exit(0)
                pack = KEY.search(typed)
                if pack and os.path.exists(f"{HOME}/disks/{PACKS[pack[0]]}.dsk"):
                    return PACKS[pack[0]]
                if unseen is None:
                    os.write(line, typed.replace(b"\x05", b""))
    finally:
        stop(pid, line)


if __name__ == "__main__":
    tty.setraw(0)
    system = "rt11"
    while True:
        system = run(system)
