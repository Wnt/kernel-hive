#!/usr/bin/env python3
"""Host-side file work for macos753's printer: LaserWriter 8.5.1 into MacBinary,
and the one-byte fix its LPR sender needs.

    mac_files.py pack <archive.hqx> <outdir>   every file of the archive as MacBinary II
    mac_files.py fix  <PrintingLib.bin> <out>  clear TCPSend's urgentFlag

A classic Mac file is two forks and a type; `hcopy -m` puts a MacBinary back
together on an HFS volume. `unar -forks visible` writes the resource fork beside
the data fork as an AppleDouble file (NOT the bare fork: packing it as is gives an
application that will not open, "error of type -50").

THE FIX. PrintingLib's MacTCP sender sets urgentFlag beside pushFlag in every
TCPSend, so each send carries one "out-of-band" byte. An ordinary TCP receiver
takes that byte out of the stream, the printer waits for a data file that never
gets complete, and the job never ends (the page may still come out). RFC 1179 has
no urgent data. Open Transport senders do not have the fault; this guest has MacTCP.
"""

from __future__ import annotations

import json
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

APPLEDOUBLE = b"\x00\x05\x16\x07"
MAC_TIME = 2_960_000_000  # October 1997, seconds since 1904
HAS_BEEN_INITED = 0x0100  # cleared, so that the Finder places the icon itself
# move.b #1,$23(a3) [pushFlag] ; move.b #1,$24(a3) [urgentFlag], in the 68K half
URGENT_ON = bytes.fromhex("177c00010023177c00010024")
URGENT_OFF = bytes.fromhex("177c00010023177c00000024")


def crc16(data: bytes) -> int:
    crc = 0
    for byte in data:
        crc ^= byte << 8
        for _ in range(8):
            crc = ((crc << 1) ^ 0x1021) & 0xFFFF if crc & 0x8000 else (crc << 1) & 0xFFFF
    return crc


def resource_fork(appledouble: bytes) -> bytes:
    if appledouble[:4] != APPLEDOUBLE:
        raise ValueError("not an AppleDouble file")
    for i in range(struct.unpack(">H", appledouble[24:26])[0]):
        kind, offset, length = struct.unpack(">3I", appledouble[26 + 12 * i : 38 + 12 * i])
        if kind == 2:
            return appledouble[offset : offset + length]
    return b""


def macbinary(name: str, ftype: int, creator: int, flags: int, data: bytes, rsrc: bytes) -> bytes:
    raw = name.encode("mac_roman")[:31]
    head = bytearray(128)
    head[1] = len(raw)
    head[2 : 2 + len(raw)] = raw
    struct.pack_into(">II", head, 65, ftype, creator)
    head[73] = (flags & ~HAS_BEEN_INITED) >> 8
    struct.pack_into(">IIII", head, 83, len(data), len(rsrc), MAC_TIME, MAC_TIME)
    head[122] = head[123] = 129
    struct.pack_into(">H", head, 124, crc16(bytes(head[:124])))

    def padded(fork: bytes) -> bytes:
        return fork + b"\0" * (-len(fork) % 128)

    return bytes(head) + padded(data) + padded(rsrc)


def pack(archive: Path, outdir: Path) -> None:
    outdir.mkdir(parents=True, exist_ok=True)
    listing = json.loads(subprocess.run(["lsar", "-j", str(archive)], check=True, capture_output=True).stdout)
    files = {e["XADFileName"]: e for e in listing["lsarContents"] if not e.get("XADIsDirectory")}
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run(["unar", "-q", "-forks", "visible", "-o", tmp, str(archive)], check=True)
        root = Path(tmp).resolve()
        for name, entry in files.items():
            path = (root / name).resolve()
            if root not in path.parents:
                raise SystemExit(f"mac_files: refused a path outside the archive: {name!r}")
            rsrc = path.with_name(path.name + ".rsrc")
            blob = macbinary(
                path.name,
                entry["XADFileType"],
                entry["XADFileCreator"],
                entry.get("XADFinderFlags", 0),
                path.read_bytes(),
                resource_fork(rsrc.read_bytes()) if rsrc.exists() else b"",
            )
            (outdir / f"{path.name}.bin").write_bytes(blob)


def fix_urgent(blob: bytes) -> bytes:
    if blob.count(URGENT_ON) != 1:
        raise ValueError(f"expected the TCPSend sequence once, found {blob.count(URGENT_ON)}: not PrintingLib 8.5.1?")
    return blob.replace(URGENT_ON, URGENT_OFF)


def main() -> int:
    if len(sys.argv) != 4 or sys.argv[1] not in ("pack", "fix"):
        print(__doc__, file=sys.stderr)
        return 2
    src, dst = Path(sys.argv[2]), Path(sys.argv[3])
    if sys.argv[1] == "pack":
        pack(src, dst)
    else:
        dst.write_bytes(fix_urgent(src.read_bytes()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
