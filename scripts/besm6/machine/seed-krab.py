#!/usr/bin/env python3
"""Put the museum's example programs into the KRAB system's disk, typed at the terminal.

KRAB is the dialogue system of Moscow University in which one wrote and ran programs at a
BESM-6 terminal. Its archive has a format of its own, so this starts the emulator, signs in
with the cipher 419999, sets the key 1968, types every deck in, reads it back and compares.

usage: seed-krab.py ASSETS DECKS OUT.bin        (about three minutes)
"""

import os
import re
import select
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from itertools import zip_longest

# Russian words that come out right when their sounds are typed on a Latin keyboard: volna, krugi.
# KRAB takes six letters.
FILES = {
    "fortran": "ВОЛНА",  # wave
    "shades": "КРУГИ",  # rings
    "pascal": "ФЕРЗИ",  # queens
    "algol": "АЛГОЛ",
    "madlen": "МАДЛЕН",
    "bemsh": "КОД",  # Bemsh is called an autocode
    "own": "ПРОБА",  # a try
}
GAP = 0.02  # seconds between two characters: DISPAK samples its lines slowly
LOOKS = str.maketrans("АВЕКМНОРСТХУЕ", "ABEKMHOPCTXYE")
MARK = re.compile(r"\x1b\[2m.*?\x1b\[m|\x1b\[[0-9;]*[A-Za-z]|\r")


def alike(s):
    """The machine has one code for letters that look alike."""
    return s.translate(LOOKS).rstrip()


class Terminal:
    def __init__(self, port):
        for _ in range(100):
            try:
                self.s = socket.create_connection(("127.0.0.1", port))
                break
            except OSError:
                time.sleep(0.1)
        else:
            sys.exit(f"seed-krab: nobody answers at port {port}")
        self.raw = b""

    def read(self, sec):
        if select.select([self.s], [], [], sec)[0]:
            data = self.s.recv(4096)
            if not data:
                sys.exit("seed-krab: the emulator is gone")
            self.raw += data
            return True
        return False

    def text(self):
        raw = re.sub(rb"\xff[\xfb-\xfe].", b"", self.raw)
        return MARK.sub("", raw.decode("utf8", "replace"))

    def until(self, pattern, limit=20):
        end, heard = time.time() + limit, time.time()
        while time.time() < end:
            if self.read(0.08):
                heard = time.time()
            elif re.search(pattern, self.text()):
                return self.text()
            elif time.time() - heard > 5 and re.search(r"\n\S\s*$", self.text()):
                return self.text()  # a prompt that a busy computer garbled
        sys.exit(f"seed-krab: waited for {pattern!r}, got {self.text()[-400:]!r}")

    def settle(self):
        """The first characters after the start are lost in noise: ask the time until it answers."""
        for _ in range(8):
            self.send("ВРЕ")
            end = time.time() + 3
            while time.time() < end:
                self.read(0.1)
                if re.search("[ДD][AА][TТ][AА]:.*\n", self.text()):
                    time.sleep(0.5)
                    return
        sys.exit("seed-krab: the terminal does not answer")

    def say(self, line, pattern):
        self.send(line)
        return self.until(pattern)

    def send(self, line):
        self.raw = b""
        for ch in line + "\r":
            self.s.sendall(ch.encode())
            end = time.time() + GAP
            while (left := end - time.time()) > 0:
                self.read(left)


def seed(term, decks):
    ready, more = r"\n-\s*$", r"\n\+\s*$"
    term.say("КРАБ", ready)
    term.say("НАЧ", r"\?\s*$")
    term.say("419999", ready)
    term.say("ИКЛ 1968", ready)
    for deck, name in FILES.items():
        with open(f"{decks}/{deck}.deck", encoding="utf8") as f:
            # the decks carry the tape reader's mode switch, a control character
            lines = [ln.rstrip().expandtabs(8) for ln in f.read().replace("\x1d", "").rstrip("\n").split("\n")]
        term.say("ИМЯ " + name, ready)
        term.say("ДОП", more)
        for ln in lines:
            term.say(ln or " ", more)
        term.say("", ready)
        for _ in range(3):  # a letter may be garbled on its way here, not in the file
            got = term.say("ВЫД", r"\n[-#]\s*$")
            while re.search(r"#\s*$", got):
                got += term.say("", r"\n[-#]\s*$")
            back = [m[1] for m in re.finditer(r"^\d{4} (.*)$", got, re.M)]
            wrong = [(a, b) for a, b in zip_longest(lines, back) if alike(a or "") != alike(b or "")]
            if not wrong:
                break
        else:
            sys.exit(f"seed-krab: {name} came back changed, typed and found: {wrong}")
        term.say("ЗАП", r"ПAP|ПАР")
        term.say("", ready)
        print(f"seed-krab: {name}, {len(lines)} lines", flush=True)
    listing = alike(term.say("КТЛ", ready))
    missing = [n for n in FILES.values() if alike(n) not in listing]
    if missing:
        sys.exit(f"seed-krab: not in the catalogue: {missing}\n{listing}")
    term.say("КОН", r"\n\S*\s*$")
    time.sleep(1)
    term.say("КОН", r"\S")
    time.sleep(2)


def main():
    assets, decks, out = (os.path.abspath(p) for p in sys.argv[1:4])
    base = 21000 + os.getpid() % 900 * 10
    with tempfile.TemporaryDirectory(dir=os.path.dirname(out)) as d:
        os.symlink(f"{assets}/disks", f"{d}/disks")
        for src, to in (
            ("disks/sbor2053.bin", "sbor2053.bin"),
            ("disks/krab2063.bin", "krab2063.bin"),
            ("boot_dispak.b6", "boot_dispak.b6"),
        ):
            shutil.copyfile(f"{assets}/{src}", f"{d}/{to}")
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "besm6.ini"), encoding="utf8") as f:
            ini = f.read()
        for i in range(2):
            ini = ini.replace(f"@PORT{i}", str(base + i))
        with open(f"{d}/run.ini", "w", encoding="utf8") as f:
            f.write(ini)
        with open(f"{d}/log", "w") as log:
            sim = subprocess.Popen(
                [f"{assets}/bin/besm6", "run.ini"], cwd=d, stdin=subprocess.PIPE, stdout=log, stderr=log
            )
        try:
            time.sleep(3)  # a line that is connected early in the start stays dumb
            oper = Terminal(base)
            oper.until("[ДD][AА][TТ][AА]:", 30)
            term = Terminal(base + 1)
            time.sleep(1.5)  # the lines carry noise until DISPAK has set its clock
            oper.say("ДАЙ А0", r"\S")
            term.settle()
            seed(term, decks)
        finally:
            sim.kill()
            sim.wait()
        shutil.move(f"{d}/krab2063.bin", out)


main()
