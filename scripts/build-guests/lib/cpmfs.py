#!/usr/bin/env python3
"""List, add and remove files on a CP/M 2.2 disk held as logical bytes.

The disk is the area after the boot tracks, in logical sector order: allocation
block 0 starts with the directory. Block numbers are 8 bits (fewer than 256
blocks), so one directory entry maps 16 blocks. `imd_read` and `imd_write` hold
an ImageDisk file as sectors and keep its track headers and interleave.
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class Layout:
    """A CP/M disk parameter block, as far as files need it."""

    block: int  # allocation block size in bytes
    blocks: int  # number of blocks, the directory's included
    entries: int  # directory entries

    @property
    def logical_extents(self) -> int:
        """16 KiB extents in one directory entry (the DPB's EXM + 1)."""
        return max(1, self.block * 16 // 16384)


KAYPRO_II = Layout(1024, 195, 64)
SVI_328 = Layout(2048, 163, 64)
SVI_738 = Layout(2048, 173, 64)


def _name(entry: bytes) -> str:
    text = bytes(x & 127 for x in entry[1:12]).decode("ascii")
    return f"{text[:8].rstrip()}.{text[8:].rstrip()}".rstrip(".")


def _entries(disk, layout):
    for index in range(layout.entries):
        offset = index * 32
        entry = bytes(disk[offset : offset + 32])
        if entry[0] < 16:
            yield offset, entry


def read_files(disk, layout: Layout) -> dict[str, bytes]:
    """Every file, whole; a file is a run of 128-byte records."""
    extents = {}
    for _, entry in _entries(disk, layout):
        blocks = [b for b in entry[16:32] if b]
        extents.setdefault(_name(entry), []).append((entry[12] + 32 * entry[14], entry[15], blocks))
    files = {}
    for name, parts in extents.items():
        parts.sort()
        data = b"".join(
            bytes(disk[b * layout.block : (b + 1) * layout.block]) for _, _, blocks in parts for b in blocks
        )
        files[name] = data[: (parts[-1][0] * 128 + parts[-1][1]) * 128]
    return files


def remove(disk: bytearray, layout: Layout, names) -> None:
    wanted = set(names)
    found = set()
    for offset, entry in list(_entries(disk, layout)):
        if _name(entry) in wanted:
            found.add(_name(entry))
            disk[offset : offset + 32] = b"\xe5" * 32
    if found != wanted:
        raise ValueError(f"not on the disk: {sorted(wanted - found)}")


def free_blocks(disk, layout: Layout) -> list[int]:
    directory = (layout.entries * 32 + layout.block - 1) // layout.block
    used = {b for _, entry in _entries(disk, layout) for b in entry[16:32]}
    return [b for b in range(directory, layout.blocks) if b not in used]


def add(disk: bytearray, layout: Layout, name: str, data: bytes) -> None:
    stem, _, suffix = name.partition(".")
    if len(stem) > 8 or len(suffix) > 3 or name != name.upper():
        raise ValueError(f"not a CP/M name: {name}")
    if name in read_files(disk, layout):
        raise ValueError(f"already on the disk: {name}")
    records = (len(data) + 127) // 128
    data = data.ljust(records * 128, b"\x1a")
    per_entry = layout.logical_extents * 128  # records one directory entry covers
    free = free_blocks(disk, layout)
    used = {offset for offset, _ in _entries(disk, layout)}
    slots = [i * 32 for i in range(layout.entries) if i * 32 not in used]
    parts = [data[i : i + per_entry * 128] for i in range(0, len(data), per_entry * 128)] or [b""]
    need = (len(data) + layout.block - 1) // layout.block
    if need > len(free) or len(parts) > len(slots):
        raise ValueError(f"no room for {name}")
    for number, part in enumerate(parts):
        count = len(part) // 128
        last = max(0, count - 1) // 128  # the last 16 KiB extent used in this entry
        blocks = [free.pop(0) for _ in range((len(part) + layout.block - 1) // layout.block)]
        extent = number * layout.logical_extents + last
        entry = bytearray(32)
        entry[1:12] = (stem.ljust(8) + suffix.ljust(3)).encode("ascii")
        entry[12], entry[14], entry[15] = extent % 32, extent // 32, count - last * 128
        entry[16 : 16 + len(blocks)] = bytes(blocks)
        offset = slots.pop(0)
        disk[offset : offset + 32] = entry
        for i, block in enumerate(blocks):
            chunk = part[i * layout.block : (i + 1) * layout.block].ljust(layout.block, b"\x1a")
            disk[block * layout.block : (block + 1) * layout.block] = chunk


def _imd_tracks(image: bytes):
    """Yield (header bytes, cylinder, head, [(sector id, data)])."""
    cursor = image.index(0x1A) + 1
    while cursor < len(image):
        start = cursor
        _, cylinder, head, count, code = image[cursor : cursor + 5]
        cursor += 5
        identifiers = image[cursor : cursor + count]
        cursor += count * (1 + bool(head & 0x80) + bool(head & 0x40))
        header = image[start:cursor]
        size = 128 << code
        sectors = []
        for identifier in identifiers:
            kind = image[cursor]
            if kind == 0 and cylinder >= 40:  # an unreadable track past the disk's end
                cursor += 1
                continue
            if kind not in (1, 2):
                raise ValueError("missing, deleted or damaged ImageDisk sector")
            length = size if kind == 1 else 1
            data = image[cursor + 1 : cursor + 1 + length]
            sectors.append((identifier, data if kind == 1 else data * size))
            cursor += 1 + length
        yield header, cylinder, head & 1, sectors


def imd_read(image: bytes) -> dict[tuple[int, int], bytes]:
    """(cylinder, head) -> the track's bytes in sector-number order."""
    return {(c, h): b"".join(data for _, data in sorted(sectors)) for _, c, h, sectors in _imd_tracks(image)}


def imd_write(template: bytes, tracks: dict[tuple[int, int], bytes]) -> bytes:
    """`tracks` in the physical layout of `template`."""
    output = bytearray(template[: template.index(0x1A) + 1])
    for header, cylinder, head, sectors in _imd_tracks(template):
        output += header
        size = len(sectors[0][1])
        order = sorted(identifier for identifier, _ in sectors)
        for identifier, _ in sectors:
            start = order.index(identifier) * size
            data = tracks[cylinder, head][start : start + size]
            output += b"\x02" + data[:1] if data == data[:1] * size else b"\x01" + data
    return bytes(output)
