"""The one fact the runner needs from a disk image: the files it is backed by.

Read here, not with qemu-img: this runs as root on images a guest writes to.
"""

from __future__ import annotations

import os
import struct
from pathlib import Path

MAGIC = b"QFI\xfb"
MAX_CHAIN = 8
SUFFIXES = {".qcow2", ".img", ".raw", ".iso"}
# Shared bases that live outside the media directories or carry no image suffix.
BASE_IMAGES = {
    "/data/vms/bridge/bridge-base.qcow2",
    "/data/vms/bridge/bridge-base-trixie.qcow2",
    "/data/gallery-guests/SerenityOS/_disk_image",
}


class ImageError(ValueError):
    """An image whose header names something it may not."""


def backing_name(path: str) -> str:
    """The backing file name in a qcow2 header; "" for none or another format."""
    with open(path, "rb") as f:
        head = f.read(104)
        if len(head) < 24 or head[:4] != MAGIC:
            return ""
        version, offset, size = struct.unpack(">IQI", head[4:20])
        if version >= 3 and len(head) >= 80 and struct.unpack(">Q", head[72:80])[0] & 4:
            raise ImageError(f"{path}: external data file")
        if not offset:
            return ""
        if size > 1023:
            raise ImageError(f"{path}: backing file name is {size} bytes long")
        f.seek(offset)
        return f.read(size).decode("utf-8", "strict")


def chain(path: str, allowed_roots: tuple[str, ...]) -> list[str]:
    """Every file `path` is backed by, nearest first, all inside `allowed_roots`."""
    found: list[str] = []
    current = path
    while name := backing_name(current):
        if ":" in name:
            raise ImageError(f"{current}: backing file {name!r} is not a plain path")
        target = os.path.normpath(os.path.join(os.path.dirname(current), name))
        real = os.path.realpath(target)
        known = real in BASE_IMAGES
        if not known and not any(real.startswith(root.rstrip("/") + "/") for root in allowed_roots):
            raise ImageError(f"{current}: backing file {target} is outside the media directories")
        if not (known or Path(real).suffix in SUFFIXES) or not os.path.isfile(real):
            raise ImageError(f"{current}: backing file {target} is not a disk image")
        if target in found or len(found) >= MAX_CHAIN:
            raise ImageError(f"{path}: backing chain loops or is longer than {MAX_CHAIN}")
        found.append(target)
        current = target
    return found
