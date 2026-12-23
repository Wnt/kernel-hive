#!/usr/bin/env python3
"""compose-disk.py - release image + depot tree + config -> the station's raw disk.

usage: compose-disk.py --image sculpt-25-04.img --tree <dir> --out disk.raw [--size-gib 4]
       compose-disk.py --image sculpt-25-04.img --extract-config <dir>

The release image is a GPT disk whose third partition (GENODE, ext2) is exactly
full. The composer keeps the BIOS and GRUB partitions byte for byte, stretches
the third one over the whole disk, and rebuilds its file system from the original
files plus <tree> (depot/ and config/25.04/). The partition is NAMED "GENODE*":
Sculpt uses such a partition at boot without being asked, so the depot is there
and config/25.04/ is copied over the built-in configuration.
--extract-config unpacks the image's own /config (provider keys, presets).
"""

import argparse
import gzip
import io
import shutil
import struct
import subprocess
import sys
import tarfile
import tempfile
import uuid
import zlib
from pathlib import Path

SECTOR = 512
FEATURES = "none,ext_attr,resize_inode,dir_index,filetype,sparse_super,large_file"  # the release image's own set


def partition(img: bytes, index: int) -> tuple[int, int]:
    first, last = struct.unpack_from("<QQ", img, 2 * SECTOR + index * 128 + 32)
    return first, last


def dump_genode(img: bytes, dest: Path) -> None:
    """Write the original third partition's files to dest."""
    first, last = partition(img, 2)
    with tempfile.NamedTemporaryFile() as part:
        part.write(img[first * SECTOR : (last + 1) * SECTOR])
        part.flush()
        subprocess.run(["debugfs", "-R", f"rdump /boot {dest}", part.name], check=True, capture_output=True)


def extract_config(img: bytes, dest: Path) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        dump_genode(img, Path(tmp))
        elf = gzip.decompress((Path(tmp) / "boot/image.elf.gz").read_bytes())
    pos = 0
    while (pos := elf.find(b"ustar", pos + 1)) > 0:
        try:
            with tarfile.open(fileobj=io.BytesIO(elf[pos - 257 :]), mode="r:") as tar:
                if any(m.name == "./depot/genodelabs/pubkey" for m in tar.getmembers()):
                    tar.extractall(dest, filter="data")
                    return
        except tarfile.TarError:
            continue
    sys.exit("compose-disk: no config archive found in the image")


def gpt(img: bytes, sectors: int) -> tuple[bytes, bytes]:
    """The image's GPT, third partition stretched and renamed; (primary, backup)."""
    entries = bytearray(img[2 * SECTOR : 34 * SECTOR])
    struct.pack_into("<Q", entries, 2 * 128 + 40, sectors - 2048 - 1)
    entries[2 * 128 + 56 : 3 * 128] = "GENODE*".encode("utf-16le").ljust(72, b"\0")
    disk_guid = uuid.UUID(bytes_le=img[SECTOR + 56 : SECTOR + 72])

    def header(me: int, other: int, table: int) -> bytes:
        head = struct.pack(
            "<8sIIIIQQQQ16sQIII", b"EFI PART", 0x10000, 92, 0, 0, me, other, 34, sectors - 34,
            disk_guid.bytes_le, table, 128, 128, zlib.crc32(entries),
        )  # fmt: skip
        return (head[:16] + struct.pack("<I", zlib.crc32(head)) + head[20:]).ljust(SECTOR, b"\0")

    last = sectors - 1
    return header(1, last, 2) + bytes(entries), bytes(entries) + header(last, 1, last - 32)


def compose(img: bytes, tree: Path, out: Path, size: int) -> None:
    sectors = size // SECTOR
    first, _ = partition(img, 2)
    fs_blocks = (sectors - 2048 - first) * SECTOR // 4096
    primary, backup = gpt(img, sectors)
    mbr = bytearray(img[:SECTOR])
    if mbr[446 + 4] == 0xEE:  # protective MBR entry covers the grown disk
        struct.pack_into("<I", mbr, 446 + 12, sectors - 1)
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        root, fs = Path(tmp) / "root", Path(tmp) / "fs"
        root.mkdir()
        dump_genode(img, root)
        shutil.copytree(tree, root, dirs_exist_ok=True)
        subprocess.run(
            ["mke2fs", "-q", "-t", "ext2", "-O", FEATURES, "-b", "4096", "-I", "256", "-N", "65536", "-m", "0"]
            + ["-E", "root_owner=0:0", "-L", "GENODE", "-d", str(root), str(fs), str(fs_blocks)],
            check=True,
        )
        with open(out, "wb") as disk:
            disk.write(img[: first * SECTOR])
            disk.seek(0)
            disk.write(bytes(mbr) + primary)
            disk.truncate(size)
            disk.seek(first * SECTOR)
            with open(fs, "rb") as src:
                while chunk := src.read(1 << 20):
                    if chunk.count(0) == len(chunk):
                        disk.seek(len(chunk), 1)
                    else:
                        disk.write(chunk)
            disk.seek((sectors - 33) * SECTOR)
            disk.write(backup)


def main() -> None:
    ap = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    ap.add_argument("--image", type=Path, required=True)
    ap.add_argument("--extract-config", type=Path)
    ap.add_argument("--tree", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--size-gib", type=int, default=4)
    args = ap.parse_args()
    img = args.image.read_bytes()
    if args.extract_config:
        extract_config(img, args.extract_config)
    elif args.tree and args.out:
        compose(img, args.tree, args.out, args.size_gib << 30)
    else:
        ap.error("give --extract-config, or --tree and --out")


if __name__ == "__main__":
    main()
