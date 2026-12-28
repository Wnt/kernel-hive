#!/usr/bin/env python3
"""cbm-apps.py: the disk, tape or cartridge with the office programs of a Commodore station.

    cbm-apps.py <station> [--out DIR] [--cache DIR]

Fetches the programs (each pinned by its sha256), composes the station's medium with
VICE's own c1541 and writes it to assets/<station>/media/. The launcher mounts a fresh
copy at each start (VICE_NATIVE_DISK_TEMPLATE), so what a visitor saves is gone after a
reset. When a drive or a cartridge changes the machine, bake its checkpoint again:
vice-bake.sh <station> --force. The media are never committed. docs/lab/ERA-APPS.md
"""

import argparse
import gzip
import hashlib
import struct
import subprocess
import sys
import tempfile
import urllib.request
from pathlib import Path

ASSETS = Path("/data/vms/streamhost/assets")
ZIMMERS = "http://www.zimmers.net/anonftp/pub/cbm/"
IA = "https://archive.org/download/"

# name: (url, sha256 of the file as it is served)
SOURCES = {
    "wordpro": (
        ZIMMERS + "pet/prod/wordpro4plus.d64.gz",
        "910f4cd92474c5ff1921971de3d97ef3ff84ae6382133b108a1e442659cf0f38",
    ),
    "visicalc": (
        ZIMMERS + "pet/prod/visicalc-norom.d64.gz",
        "222b6bbffde55efe7015563c19c8954090c6db76e3691a63b3399e631ef3071c",
    ),
    # The firmware of the CBM 4022 printer: scripts/prints/as_pages/cbm4022.py reads the letters from it.
    "cbm4022": (
        ZIMMERS + "firmware/printers/4022/901490-01.bin",
        "fc6700d35750e33ac01b79a0a7f1f81f6b913750754ae9478048c8c381c4ff23",
    ),
    "cursor4": (
        ZIMMERS + "magazines/cursor/CURSOR04.d64.gz",
        "bdcb0b003eed296a91d22a73eadb12661983330b322262617d40de20ff879f81",
    ),
    "speedscript128": (
        ZIMMERS + "c128/productivity/speedscript.prg",
        "7a47a13e37ca6767bdc9c04bb7ff5c36d37773fca937e0ef00220ce7757e0c2a",
    ),
    "superscript2": (
        ZIMMERS + "b/prod/superscript_II.d80.gz",
        "db9a867e4cf29fd246d1e1b39a17242d40fe68cefee9e3e484fde9dad9386d93",
    ),
    "writenow": (
        ZIMMERS + "vic20/roms/tools/8k/Write%20Now-sys41000.prg",
        "9265bdeb3fd793df1793257f09352e4e02ad09fd222f272f2ac69db1a00423af",
    ),
    "easyscript": (
        IA + "d64_Easy_Script_64_1982_Precision_Software/Easy_Script_64_1982_Precision_Software.d64",
        "0b5125bbc256f1bda31ed874596a11cca92d03c712db9e17b0d6ddeb954b66b8",
    ),
}


def die(text):
    sys.exit(f"cbm-apps: {text}")


def source(name, cache):
    """The file, unpacked, from the cache or from its archive."""
    url, want = SOURCES[name]
    file = cache / f"{name}-{want[:8]}"
    if not file.exists():
        request = urllib.request.Request(url, headers={"User-Agent": "curl/8"})
        file.write_bytes(urllib.request.urlopen(request, timeout=120).read())
    data = file.read_bytes()
    if hashlib.sha256(data).hexdigest() != want:
        die(f"{file} is not the pinned {name}")
    return gzip.decompress(data) if url.endswith(".gz") else data


class Disk:
    """A disk image, read and written with c1541."""

    def __init__(self, tool, path):
        self.tool, self.path = tool, path

    def run(self, *args):
        done = subprocess.run([self.tool, *map(str, args)], capture_output=True, text=True, errors="replace")
        if done.returncode:
            die(f"c1541 {args}: {done.stdout}{done.stderr}")

    def create(self, label, kind):
        self.path.unlink(missing_ok=True)
        self.run("-format", label, kind, self.path)

    def read(self, name, to):
        self.run("-attach", self.path, "-read", name, to)
        if not to.exists():
            die(f"no {name} on {self.path}")

    def write(self, file, name):
        self.run("-attach", self.path, "-write", file, name)


def t64(programs):
    """A tape with these (name, PRG bytes). VICE loads a T64 without the wait of a real tape."""
    slots = 30
    head = b"C64S tape image file".ljust(32, b"\0")
    head += struct.pack("<HHHH", 0x0101, slots, len(programs), 0) + b"MUSEUM TAPE".ljust(24)
    records = body = b""
    for name, program in programs:
        start = struct.unpack("<H", program[:2])[0]
        data = program[2:]
        at = 64 + 32 * slots + len(body)
        records += struct.pack("<BBHHHI4x", 1, 0x82, start, start + len(data), 0, at)
        records += name.upper().encode().ljust(16)
        body += data
    return head + records.ljust(32 * slots, b"\0") + body


def own_end(program):
    """A BASIC program for the PET 2001 that sets the pointer to its own end first.

    xpet's quick tape load leaves that pointer (124/125 in the first ROMs) at the start of the
    program, and the first variable would overwrite the listing.
    """
    start, body = struct.unpack("<H", program[:2])[0], program[2:]
    lines = []
    while struct.unpack("<H", body[:2])[0]:
        stop = body.index(0, 4)
        lines.append(body[2:stop])
        body = body[stop + 1 :]
    first = b"\x97124,%d:\x97125,%d:\x9c:"  # POKE 124,low: POKE 125,high: CLR
    end = 0
    while True:  # the digits of the address may change the length
        out = b""
        for number, line in enumerate(lines):
            if number == 0:
                line = line[:2] + first % (end & 255, end >> 8) + line[2:]
            at = start + len(out) + len(line) + 3
            out += struct.pack("<H", at) + line + b"\0"
        out += b"\0\0"
        if end == start + len(out):
            return program[:2] + out
        end = start + len(out)


class Builder:
    def __init__(self, station, out, cache):
        self.out, self.cache, self.work = out, cache, Path(tempfile.mkdtemp(prefix="cbm-apps-"))
        self.tool = ASSETS / station / "vice-native/bin/c1541"
        if not self.tool.exists():
            self.tool = ASSETS / "c64/vice-native/bin/c1541"

    def files(self, name, suffix, wanted):
        """Copy files off a source disk; returns {name on the disk: path}."""
        image = self.work / f"{name}{suffix}"
        image.write_bytes(source(name, self.cache))
        found = {}
        for number, entry in enumerate(wanted):
            found[entry] = self.work / f"{name}-{number}"
            Disk(self.tool, image).read(entry, found[entry])
        return found

    def disk(self, file, label, kind, entries):
        disk = Disk(self.tool, self.out / file)
        disk.create(label, kind)
        for path, name in entries:
            disk.write(path, name)
        return self.out / file

    def cbm8032(self):
        # WordPro first: Shift with RUN/STOP loads and runs the first program of the disk.
        words = self.files("wordpro", ".d64", ["wordpro 4", "example letter"])
        sheet = self.files("visicalc", ".d64", ["vc_starter", "visicalc80", "visicalc rom", "vc demo,s"])
        entries = [
            (words["wordpro 4"], "wordpro"),
            (sheet["vc_starter"], "visicalc"),
            (sheet["visicalc80"], "visicalc80"),
            (sheet["visicalc rom"], "visicalc rom"),
            (sheet["vc demo,s"], "vc demo,s"),
            (words["example letter"], "example letter"),
        ]
        self.plain("cbm4022", "cbm4022-901490-01.bin")
        return self.disk("office.d80", "office,80", "d80", entries)

    def pet2001(self):
        editor = self.files("cursor4", ".d64", ["ced"])["ced"]
        tape = self.out / "cursor.t64"
        tape.write_bytes(t64([("CED", own_end(editor.read_bytes()))]))
        # The recorder has PLAY down from the start, so LOAD asks for nothing.
        play = self.out / "play.mon"
        play.write_text("tapectrl 1\nx\n")
        play.chmod(0o644)
        return tape

    def plain(self, name, file):
        """A medium that is used as it comes from its archive."""
        made = self.out / file
        made.write_bytes(source(name, self.cache))
        return made

    def c128(self):
        # For drive 9: the CP/M system disk stays in drive 8.
        words = self.plain("speedscript128", self.work / "speedscript")
        return self.disk("words.d64", "word processor,sp", "d64", [(words, "speedscript")])

    def cbm2(self):
        return self.plain("superscript2", "office.d80")

    def vic20(self):
        return self.plain("writenow", "writenow.prg")

    def c64basic(self):
        # The first program loads the second.
        words = self.files("easyscript", ".d64", ["easyscri", "es"])
        entries = [(words[name], name) for name in ("easyscri", "es")]
        return self.disk("office.d64", "easy script 64,es", "d64", entries)


STATIONS = ["cbm8032", "pet2001", "c128", "cbm2", "vic20", "c64basic"]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("station", choices=STATIONS)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--cache", type=Path, default=Path("/data/assets-staging/cbm-apps"))
    options = parser.parse_args()
    out = options.out or ASSETS / options.station / "media"
    out.mkdir(parents=True, exist_ok=True)
    options.cache.mkdir(parents=True, exist_ok=True)
    made = getattr(Builder(options.station, out, options.cache), options.station)()
    made.chmod(0o644)
    print(hashlib.sha256(made.read_bytes()).hexdigest(), made)


if __name__ == "__main__":
    main()
