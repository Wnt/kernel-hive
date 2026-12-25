#!/usr/bin/env python3
"""Drop the supplementary groups recorded in a criu image, in place.

    criu-clear-groups.py <state>/img [--check]

criu restores the groups an image names. An image dumped from a process that was
itself restored by root carries root's group 0, and no launcher option can take it
away again. This rewrites only CredsEntry.groups (criu's creds.proto) in every
core-*.img: memory, files and the disk pair stay byte-identical, so the
checkpoint is the same one with one list emptied. --check changes nothing and
exits 1 when an image still names a group.

Run it on a COPY of the state, prove that copy restores, then swap it in.
"""

import glob
import os
import struct
import sys

# proto field numbers: CoreEntry.thread_core, ThreadCoreEntry.creds, CredsEntry.*
THREAD_CORE, CREDS, UID, CAP_BND, GROUPS = 5, 10, 1, 12, 14


def varint(buf, i):
    val = shift = 0
    while True:
        b = buf[i]
        i += 1
        val |= (b & 0x7F) << shift
        shift += 7
        if not b & 0x80:
            return val, i


def enc(val):
    out = bytearray()
    while val > 0x7F:
        out.append(val & 0x7F | 0x80)
        val >>= 7
    out.append(val)
    return bytes(out)


def fields(buf):
    """Yield (number, wire type, raw bytes of the field, payload)."""
    i = 0
    while i < len(buf):
        start = i
        tag, i = varint(buf, i)
        wire = tag & 7
        if wire == 0:
            val, i = varint(buf, i)
        elif wire == 1:
            val, i = buf[i : i + 8], i + 8
        elif wire == 2:
            size, i = varint(buf, i)
            val, i = buf[i : i + size], i + size
        elif wire == 5:
            val, i = buf[i : i + 4], i + 4
        else:
            raise ValueError(f"wire type {wire}")
        if i > len(buf):
            raise ValueError("truncated field")
        yield tag >> 3, wire, buf[start:i], val


def rewrite(buf, path, leaf):
    """Copy `buf`, applying `leaf` to the message at the end of `path`."""
    if not path:
        return leaf(buf)
    out, hits = b"", 0
    for num, wire, raw, val in fields(buf):
        if num == path[0] and wire == 2:
            new = rewrite(val, path[1:], leaf)
            raw = enc(num << 3 | 2) + enc(len(new)) + new
            hits += 1
        out += raw
    if hits != 1:
        raise ValueError(f"expected one field {path[0]}, found {hits}")
    return out


def main():
    check = "--check" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--check"]
    images = sorted(glob.glob(os.path.join(args[0], "core-*.img"))) if len(args) == 1 else []
    if not images:
        print(__doc__.strip(), file=sys.stderr)
        return 2
    left = 0
    for path in images:
        with open(path, "rb") as f:
            data = f.read()
        (size,) = struct.unpack_from("<I", data, 8)  # two magics, then one entry
        if len(data) != 12 + size:
            raise ValueError(f"{path}: not a single-entry image")
        found = []

        def drop(creds, found=found):
            nums = {num for num, *_ in fields(creds)}
            if not {UID, CAP_BND} <= nums:
                raise ValueError(f"not a CredsEntry: fields {sorted(nums)}")
            keep = b""
            for num, _, raw, val in fields(creds):
                if num == GROUPS:
                    found.append(val)
                else:
                    keep += raw
            return keep

        entry = rewrite(data[12:], [THREAD_CORE, CREDS], drop)
        print(f"{os.path.basename(path)}: groups {found or 'none'}")
        left += len(found)
        if found and not check:
            tmp = path + ".tmp"
            with open(tmp, "wb") as f:
                f.write(data[:8] + struct.pack("<I", len(entry)) + entry)
            os.chmod(tmp, os.stat(path).st_mode & 0o777)
            os.rename(tmp, path)
    return 1 if check and left else 0


if __name__ == "__main__":
    sys.exit(main())
