#!/usr/bin/env python3
"""ser.py <dir> [text] [--until RE] [--timeout S] [--idle S]: type on the rig's serial console and print the answer.

serd.py holds the port and keeps serial.log; it takes text on ser.in."""

import argparse
import os
import re
import socket
import sys
import time

ESCAPES = re.compile(rb"\x1b\[[0-9;?]*[A-Za-z]|\x1b[()][A-Z0-9]|\r")


class Serial:
    def __init__(self, rig: str) -> None:
        self.log = rig + "/serial.log"
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_DGRAM)
        self.sock.connect(rig + "/ser.in")

    def talk(self, text: str = "", until: str | None = None, timeout: float = 50, idle: float = 2) -> str:
        """Everything that came after the text. TimeoutError when `until` did not."""
        start = os.path.getsize(self.log)
        for i in range(0, len(text), 16):
            self.sock.send(text[i : i + 16].encode("latin1"))
            time.sleep(0.02)
        begin = last = time.time()
        size = 0
        while time.time() - begin < timeout:
            with open(self.log, "rb") as f:
                f.seek(start)
                got = f.read()
            if len(got) != size:
                size, last = len(got), time.time()
            if until and re.search(until.encode(), got):
                break
            if not until and time.time() - last > idle:
                break
            time.sleep(0.1)
        else:
            if until:
                raise TimeoutError(f"no {until!r} in {timeout} s; last: {got[-300:]!r}")
        return ESCAPES.sub(b"", got).decode("latin1")


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("rig")
    p.add_argument("text", nargs="?", default="")
    p.add_argument("--until")
    p.add_argument("--timeout", type=float, default=50)
    p.add_argument("--idle", type=float, default=2)
    a = p.parse_args()
    try:
        print(Serial(a.rig).talk(a.text.encode().decode("unicode_escape"), a.until, a.timeout, a.idle)[-6000:])
    except TimeoutError as err:
        print(err)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
