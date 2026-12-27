#!/usr/bin/env python3
"""Type at the TRS-80 over the emulator's vicectl/1 socket, as streamhost does.

usage: trs.py COMMAND [ARGUMENT] ...
  start DISK0 DISK1 [DISK2] | stop
  line TEXT | type TEXT | key NAME | sleep SECONDS | shot NAME     (any number, in order)

TRS_BIN, TRS_ROM  the emulator and model3.rom, for start
TRS_WORK          where fb.shm, emu.log and emu.pid lie
TRS_CTL, TRS_SHOTS  the socket and the directory of the pictures
BUILD=1           start without the kiosk mode
"""

import os
import signal
import socket
import struct
import subprocess
import sys
import time
import zlib
from pathlib import Path

ENV = os.environ
WORK = Path(ENV["TRS_WORK"])
CTL = ENV.get("TRS_CTL", str(WORK / "ctl.sock"))
SHM = Path(ENV.get("TRS_SHM", str(WORK / "fb.shm")))
SHOTS = Path(ENV.get("TRS_SHOTS", str(WORK)))
KEYS = {
    "enter": 0xFF0D,
    "esc": 0xFF1B,
    "ctrl": 0xFFE3,
    "left": 0xFF51,
    "up": 0xFF52,
    "right": 0xFF53,
    "down": 0xFF54,
    "f6": 0xFFC3,
    "f7": 0xFFC4,
    "f10": 0xFFC7,
}


class Control:
    """The socket: each command has a number and is answered by it."""

    def __init__(self) -> None:
        self.number = 0
        for _ in range(100):
            self.sock = socket.socket(socket.AF_UNIX)
            try:
                self.sock.connect(CTL)
                break
            except OSError:
                self.sock.close()
                time.sleep(0.1)
        else:
            raise SystemExit("no emulator")
        self.lines = self.sock.makefile("r")
        if not self.lines.readline().startswith("vicectl/1"):
            raise SystemExit("not a vicectl/1 socket")

    def tap(self, keysym: int) -> None:
        for down in (1, 0):
            self.number += 1
            self.sock.sendall(f"{self.number} KEY {down} {keysym}\n".encode())

    def wait(self) -> None:
        """Until the last command is answered: the keys have then been pressed and released."""
        while True:
            words = self.lines.readline().split()
            if not words:
                raise SystemExit("the emulator is gone")
            if words[0] == "EV":
                continue
            if words[1] == "ERR":
                print(*words)
            if int(words[0]) >= self.number:
                return


def shot(name: str) -> None:
    """The IFB1 picture as a PNG."""
    data = SHM.read_bytes()
    width, height, stride = struct.unpack("<3I", data[8:20])
    rows = b""
    for y in range(height):
        bgrx = data[64 + y * stride : 64 + y * stride + width * 4]
        rgb = bytearray(width * 3)
        rgb[0::3], rgb[1::3], rgb[2::3] = bgrx[2::4], bgrx[1::4], bgrx[0::4]
        rows += b"\0" + bytes(rgb)

    def chunk(kind: bytes, body: bytes) -> bytes:
        return struct.pack(">I", len(body)) + kind + body + struct.pack(">I", zlib.crc32(kind + body))

    head = struct.pack(">2I5B", width, height, 8, 2, 0, 0, 0)
    png = chunk(b"IHDR", head) + chunk(b"IDAT", zlib.compress(rows)) + chunk(b"IEND", b"")
    (SHOTS / f"{name}.png").write_bytes(b"\x89PNG\r\n\x1a\n" + png)


def start(disks: list[str]) -> None:
    env = dict(ENV, HOME=str(WORK), SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy")
    env.update(SDLTRS_CTL=CTL, SDLTRS_SHM=str(SHM))
    if not ENV.get("BUILD"):
        env["SDLTRS_KIOSK"] = "1"
    args = [ENV["TRS_BIN"], "-model", "3", "-romfile3", ENV["TRS_ROM"]]
    args += ["-nofullscreen", "-hideled", "-scale", "1", "-borderwidth", "0"]
    for drive, disk in enumerate(disks):
        args += [f"-disk{drive}", str(Path(disk).resolve())]
    with (WORK / "emu.log").open("w") as log:
        emulator = subprocess.Popen(args, env=env, cwd=WORK, stdout=log, stderr=log, start_new_session=True)
    (WORK / "emu.pid").write_text(str(emulator.pid))
    time.sleep(1)


def main(argv: list[str]) -> None:
    if not argv:
        raise SystemExit(__doc__)
    if argv[0] == "start":
        start(argv[1:])
        return
    if argv[0] == "stop":
        os.kill(int((WORK / "emu.pid").read_text()), signal.SIGTERM)
        time.sleep(0.5)
        return
    control = Control()
    for verb, value in zip(argv[::2], argv[1::2], strict=True):
        if verb in ("type", "line"):
            for char in value:
                control.tap(ord(char))
            if verb == "line":
                control.tap(KEYS["enter"])
            control.wait()
        elif verb == "key":
            control.tap(KEYS[value])
            control.wait()
        elif verb == "sleep":
            time.sleep(float(value))
        elif verb == "shot":
            shot(value)
        else:
            raise SystemExit(f"no such command: {verb}")


main(sys.argv[1:])
