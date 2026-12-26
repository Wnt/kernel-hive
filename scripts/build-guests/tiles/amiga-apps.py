#!/usr/bin/env python3
"""amiga-apps.py: put a paint program and a word processor on an Amiga station's disk.

    amiga-apps.py a3000      <system.hdf> <media dir>   Deluxe Paint IV + ProWrite 3.2.1
    amiga-apps.py amigaos35  <system.hdf> <media dir>   Deluxe Paint V + ProWrite 3.2.1
    amiga-apps.py icon       <floppy.adf> X Y           move a floppy's own desktop icon

The hard disk is edited host-side with amitools' xdftool, never captured from a
running guest (the root block's bitmap flag is dirty while the guest runs). The
programs are left out on the Workbench with lines in :.backdrop. The media dir holds
the ADFs named in MEDIA, which come from the archive.org item
commodore-amiga-applications-adf and are never committed.
"""

import hashlib
import os
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

XDFTOOL = os.environ.get("XDFTOOL", "xdftool")
MEDIA = {
    "dpaint4-1.adf": "243b4487e7e6f0e675bf1cb3f63f698124cc97a67b980978e322a5ed59fe18b1",
    "dpaint4-art1.adf": "f46ef10ad4f1c0a439242db3e9d7d3737995049297ad59157d61eacdccfe119b",
    "dpaint5-1.adf": "6b34161f9fef43bc9bdb711a8f6e80095f3c9821a585a3141f192437a744f271",
    "prowrite321.adf": "56b2aa79edb8b6612866097ae2f1f6ead60c62b72576472a200acbc8e866f2e1",
}


def xdf(image, *args):
    r = subprocess.run([XDFTOOL, str(image), *map(str, args)], capture_output=True, text=True)
    if r.returncode or "Error" in r.stdout + r.stderr:
        sys.exit(f"amiga-apps: xdftool {args}: {r.stdout}{r.stderr}")
    return r.stdout


def place(info: Path, x: int, y: int):
    """A .info file holds the icon's position at byte 58."""
    b = bytearray(info.read_bytes())
    if b[:2] != b"\xe3\x10":
        sys.exit(f"amiga-apps: {info} is not an icon")
    struct.pack_into(">ii", b, 58, x, y)
    info.write_bytes(b)


def medium(media: Path, name: str) -> Path:
    p = media / name
    if not p.is_file() or hashlib.sha256(p.read_bytes()).hexdigest() != MEDIA[name]:
        sys.exit(f"amiga-apps: {p} is missing or not sha256 {MEDIA[name]}")
    return p


def copy(src, dst, work: Path, pairs, icons=()):
    """pairs: (path on the floppy, path on the disk); icons: disk path -> (x, y)."""
    icons = dict(icons)
    for i, (a, b) in enumerate(pairs):
        t = work / f"{Path(src).stem}-{i}" / Path(b).name
        t.parent.mkdir()
        xdf(src, "read", a, t)
        if b in icons:
            place(t, *icons[b])
        xdf(dst, "write", t, b)


def with_icons(names, drawer):
    return [(n + e, f"{drawer}/{n}{e}") for n in names for e in ("", ".info")]


def disk(station: str, hdf: Path, media: Path):
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        if station == "a3000":
            left = [":DPaintIV/DPaint"]
            xdf(hdf, "makedir", "DPaintIV")
            copy(
                medium(media, "dpaint4-1.adf"),
                hdf,
                work,
                [
                    ("dpaint", "DPaintIV/DPaint"),
                    ("Dpaint.info", "DPaintIV/DPaint.info"),
                    ("fonts/dpaint", "Fonts/dpaint"),
                    ("fonts/dpaint.font", "Fonts/dpaint.font"),
                ],
                {"DPaintIV/DPaint.info": (130, 8)},
            )
            copy(medium(media, "dpaint4-art1.adf"), hdf, work, with_icons(["Picture", "Brush"], "DPaintIV"))
        else:
            left = [":Internet/AWeb3SE/AWeb-II", ":DPaintV/DPaint"]
            xdf(hdf, "makedir", "DPaintV")
            # The program looks for its libraries in PROGDIR:libs, not in LIBS:.
            xdf(hdf, "makedir", "DPaintV/libs")
            libs = [("Libs/" + n, "DPaintV/libs/" + n) for n in ("dpblit.library", "dpcpublt.library")]
            fonts = [("Fonts/dpaint", "Fonts/dpaint"), ("Fonts/dpaint.font", "Fonts/dpaint.font")]
            copy(
                medium(media, "dpaint5-1.adf"),
                hdf,
                work,
                with_icons(["DPaint", "DPlayer", "ReadMe"], "DPaintV") + libs + fonts,
                {"DPaintV/DPaint.info": (130, 10)},
            )
            xdf(hdf, "delete", ".backdrop")
        xdf(hdf, "makedir", "ProWrite")
        copy(
            medium(media, "prowrite321.adf"),
            hdf,
            work,
            with_icons(["ProWrite", "Main Dictionary", "Thesaurus"], "ProWrite"),
            {"ProWrite/ProWrite.info": (137, 60)},
        )
        backdrop = work / "backdrop"
        backdrop.write_text("\n".join([*left, ":ProWrite/ProWrite", ""]))
        xdf(hdf, "write", backdrop, ".backdrop")


def floppy_icon(adf: Path, x: int, y: int):
    top = [line[2:].split()[0] for line in xdf(adf, "list").splitlines() if line[:2] == "  " and line[2:3] != " "]
    name = next(n for n in top if n.lower() == "disk.info")
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp) / name
        xdf(adf, "read", name, t)
        place(t, x, y)
        xdf(adf, "delete", name)
        xdf(adf, "write", t, name)


if __name__ == "__main__":
    a = sys.argv[1:]
    if len(a) == 3 and a[0] in ("a3000", "amigaos35"):
        disk(a[0], Path(a[1]), Path(a[2]))
    elif len(a) == 4 and a[0] == "icon":
        floppy_icon(Path(a[1]), int(a[2]), int(a[3]))
    else:
        sys.exit(__doc__)
