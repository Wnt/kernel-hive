#!/usr/bin/env python3
"""Make the DataRover 840's golden savestate from a cold start, on labhost.

    MAME_NATIVE_BAKE=1 bash <station dir>/x11-runtime.sh   # with the station's environment
    datarover-golden.py <station dir>

It drives the machine through its control socket as a visitor would: first start and pen
calibration, the museum as dialling location, calls answered as a fax after two rings, the owner's
card, and a name card for every machine that `scripts/phone/exchange.json` has in the phone book.
Every wait is in the machine's own seconds, and each card is looked at before the next. The state
is written as `<station dir>/cell/sta/datarover840/golden.sta`; the pictures to look at are in
`<station dir>/bake/`. Copy the state to `<station dir>/sta/datarover840/` as root.
"""

from __future__ import annotations

import json
import os
import re
import socket
import subprocess
import sys
import time

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
PLAIN = "\x1b1234567890-=\b\tqwertyuiop[]\n\0asdfghjkl;'`\0\\zxcvbnm,./"
SHIFT = '\0!@#$%^&*()_+\0\0QWERTYUIOP{}\0\0ASDFGHJKL:"~\0|ZXCVBNM<>?'
NEW, NAME, IS_COMPANY, NAME_DONE = (448, 50), (330, 101), (209, 148), (428, 144)
FAX, NUMBER_DONE = (271, 194), (238, 144)
SIDE = (424, 24, 480, 278)  # the buttons beside a card


class Machine:
    def __init__(self, base: str) -> None:
        self.base, self.n = base, 0
        self.shots = os.path.join(base, "bake")
        os.makedirs(self.shots, exist_ok=True)
        s = socket.socket(socket.AF_UNIX)
        s.settimeout(60)
        s.connect(os.path.join(base, "cell", "ctl.sock"))
        self.f = s.makefile("rw")
        self.f.readline()
        self.keys = {}
        with open(os.path.join(HERE, "../../streamhost/stations/datarover/datarover.keymap"), encoding="utf-8") as f:
            for line in f:
                if line.startswith("0x"):
                    code, port, field = line.rstrip("\n").split("\t")
                    self.keys[int(code, 16)] = f"{port} {field}"

    def do(self, text: str) -> str:
        self.n += 1
        self.f.write(f"{self.n} {text}\n")
        self.f.flush()
        while True:
            answer = self.f.readline()
            if not answer:
                sys.exit("the emulator is gone")
            if answer.split()[0] == str(self.n):
                if " OK" not in answer:
                    sys.exit(f"{text}: {answer.strip()}")
                return answer

    def now(self) -> float:
        m = re.search(r"mtime=([\d.]+)", self.do("PING"))
        return float(m[1]) if m else 0.0

    def until(self, t: float) -> None:
        while self.now() < t:
            time.sleep(0.02)

    def wait(self, seconds: float) -> None:
        self.until(self.now() + seconds)

    def tap(self, x: int, y: int, after: float = 2.0) -> None:
        self.do(f"MOVEA {x} {y}")
        self.wait(0.05)
        self.do("DOWN1")
        self.wait(0.15)
        self.do("UP1")
        self.wait(after)

    def type(self, text: str) -> None:
        for ch in text:
            code, shift = (0x39, False) if ch == " " else (PLAIN.find(ch) + 1, False)
            if not code:
                code, shift = SHIFT.index(ch) + 1, True
            if shift:
                self.do(f"KEY 1 {self.keys[0x2A]}")
                self.wait(0.05)
            for down in (1, 0):
                self.do(f"KEY {down} {self.keys[code]}")
                self.wait(0.06)
            if shift:
                self.do(f"KEY 0 {self.keys[0x2A]}")
                self.wait(0.05)
        self.wait(0.7)

    def shot(self, name: str) -> Image.Image:
        ppm, png = (os.path.join(self.shots, name + e) for e in (".ppm", ".png"))
        shm = os.path.join(self.base, "cell", "fb.shm")
        shmshot = os.path.join(HERE, "../shmshot.py")
        subprocess.run([sys.executable, shmshot, shm, ppm], check=True, stdout=subprocess.DEVNULL)
        with Image.open(ppm) as im:
            im.save(png)
            im.load()
            os.unlink(ppm)
            return im.convert("L")

    def save(self, name: str) -> None:
        for text in ("PAUSE", f"SAVEST {name}", "RESUME"):
            self.do(text)

    def load(self, name: str) -> None:
        self.do(f"LOADST {name}")
        self.wait(0.5)


def first_start(m: Machine) -> None:
    m.until(21)
    m.tap(240, 160, 5)
    for x, y in ((23, 23), (456, 296), (240, 160)):  # the calibration's targets
        m.tap(x, y, 4)
    m.wait(5)
    m.tap(395, 24)  # "Magic Cap 3.1.2" has been read


def telephone(m: Machine) -> None:
    for x, y in ((58, 185), (450, 255), (100, 298), (133, 100), (283, 115)):  # location, stamper, work, area code
        m.tap(x, y, 3)
    m.type("408")
    m.tap(100, 57)  # its name, all selected
    m.type("museum")
    m.shot("01-location")
    m.tap(450, 48, 3)
    m.tap(450, 45)
    m.tap(165, 298)  # lamp, rules
    m.tap(150, 235, 3)
    m.tap(34, 167)  # 3: an announcement; 5 off: do not ask for the location; 6: answer as a fax
    m.tap(447, 236)
    for y in (83, 167, 218):
        m.tap(34, y)
    m.tap(381, 219)  # four rings: two fewer
    m.tap(210, 159)
    m.tap(210, 159)
    m.tap(392, 225)
    m.shot("02-rules")
    m.tap(449, 54)
    m.tap(430, 11, 3)


def owner(m: Machine) -> None:
    m.tap(135, 165, 3)
    m.tap(*NEW, 3)
    m.type("Museum")
    m.tap(*NAME)
    m.type("Visitor")
    m.tap(*NAME_DONE, 3)
    m.tap(235, 110, 3)  # "personalize for Museum Visitor?" yes
    m.shot("03-owner")


def card(m: Machine, name: str, number: str, looks: bytes | None) -> bytes:
    m.save("card")
    for more in range(4):
        m.tap(*NEW, 3 + more)
        m.tap(*IS_COMPANY, 1.5 + more)
        m.type(name)
        m.tap(*NAME_DONE, 3 + more)
        m.tap(*FAX, 2 + more)
        m.type(number)
        m.shot(f"card-{number}-number")
        m.tap(*NUMBER_DONE, 3 + more)
        side = m.shot(f"card-{number}").crop(SIDE).tobytes()
        if looks in (None, side):
            print(name, number, flush=True)
            return side
        m.load("card")
    sys.exit(f"the card of {name} does not come out right: see {m.shots}")


def main() -> None:
    m = Machine(os.path.abspath(sys.argv[1]))
    with open(os.path.join(HERE, "../phone/exchange.json"), encoding="utf-8") as f:
        phone = json.load(f)
    first_start(m)
    telephone(m)
    owner(m)
    looks = None
    for line in [phone["printer"], *phone["modems"]]:
        if line.get("title") and line["name" if "name" in line else "station"] != "datarover":
            looks = card(m, line["title"], line["number"].replace(" ", "")[3:], looks)
    m.tap(34, 298, 4)
    m.do("MOVEA 240 160")
    m.wait(5)
    m.shot("99-desk")
    m.save("golden")


if __name__ == "__main__":
    main()
