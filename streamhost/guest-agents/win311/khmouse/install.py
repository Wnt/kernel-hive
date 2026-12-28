#!/usr/bin/env python3
"""install.py <station or station dir> <khmouse.drv> — put the mouse driver on a running Windows 3.11.

There is no exec channel into this guest, so it goes the way a person would go:
Alt+F4 leaves Windows, DEBUG takes the file as typed bytes at the DOS prompt, and
Ctrl+Alt+Del starts the machine again. About three minutes. Runs on the box; then
look at the desktop (`labctl shot win311`) and run `checkpoint-guard recapture win311`.
"""

import argparse
import contextlib
import json
import pathlib
import socket
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[4] / "scripts" / "lib"))
from guest_wake import WakeLease

KEYS = {" ": "spc", ".": "dot", ":": "shift-semicolon", "\\": "backslash", "/": "slash", "\n": "ret"}


class Guest:
    def __init__(self, root: pathlib.Path) -> None:
        self.conn = socket.socket(socket.AF_UNIX)
        self.conn.settimeout(30)
        self.conn.connect(str(root / "qmp.sock"))
        self.wire = self.conn.makefile("rw")
        self.wire.readline()
        self.run("qmp_capabilities")

    def run(self, command: str, **arguments: object) -> object:
        self.wire.write(json.dumps({"execute": command, "arguments": arguments}) + "\n")
        self.wire.flush()
        while True:
            reply = json.loads(self.wire.readline())
            if "error" in reply:
                sys.exit(f"{command}: {reply['error']}")
            if "return" in reply:
                return reply["return"]

    def key(self, chord: str, gap: float) -> None:
        keys = [{"type": "qcode", "data": code} for code in chord.split("-")]
        self.run("send-key", keys=keys, **{"hold-time": 12})
        time.sleep(gap)

    def type(self, text: str, gap: float = 0.12, rest: float = 1.0) -> None:
        for char in text + "\n":
            self.key(KEYS.get(char, char), gap)
        time.sleep(rest)

    def absolute(self) -> bool:
        return any(mouse["name"] == "vmmouse" and mouse["current"] for mouse in self.run("query-mice"))


def install(guest: Guest, driver: bytes) -> None:
    guest.key("alt-f4", 3)
    guest.key("ret", 12)
    guest.type("debug", rest=2)
    for at in range(0, len(driver), 16):
        row = " ".join(f"{byte:02x}" for byte in driver[at : at + 16])
        guest.type(f"e{0x100 + at:x} {row}", gap=0.035, rest=0.1)
    for line in ("rcx", f"{len(driver):x}", "nc:\\k.bin", "w", "q"):
        guest.type(line)
    guest.type("cd \\windows\\system")
    guest.type("ren mouse.drv mouse.old")  # fails the second time, and Microsoft's stays
    guest.type("copy /b c:\\k.bin mouse.drv", rest=2)
    guest.type("del c:\\k.bin")
    guest.type("dir mouse.drv", rest=2)
    guest.type("smartdrv /c", rest=4)
    guest.key("ctrl-alt-delete", 5)
    for _ in range(60):
        if guest.absolute():
            break
        time.sleep(2)
    else:
        sys.exit("Windows did not turn the mouse on; look at the machine")
    time.sleep(40)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("station")
    parser.add_argument("driver", type=pathlib.Path)
    args = parser.parse_args()
    live = "/" not in args.station
    root = pathlib.Path("/data/vms/streamhost/stations", args.station) if live else pathlib.Path(args.station)
    with WakeLease(args.station) if live else contextlib.nullcontext():
        time.sleep(3 if live else 0)
        install(Guest(root), args.driver.read_bytes())


if __name__ == "__main__":
    main()
