#!/usr/bin/env python3
"""Take rights out of a criu image, in place.

    criu-confine.py <state>/img <filter.bpf>
    criu-confine.py <state>/img --check

criu restores the groups, the capabilities and the system call filter an image
names, and no launcher option can take one away again. This rewrites only those
in every core-*.img (criu's core.proto, creds.proto) and seccomp.img: no groups,
no capability but CAP_NET_RAW, and <filter.bpf> on every thread
(scripts/host/kh_emu/seccomp.py writes it). Memory, files and the disk pair stay
byte-identical, so the checkpoint is the same one with fewer rights. --check
changes nothing and exits 1 when an image holds more than that.

Run it on a COPY of the state, prove that copy restores, then swap it in.
"""

import glob
import os
import struct
import sys

# Field numbers: CoreEntry.thread_core, ThreadCoreEntry.*, CredsEntry.*
THREAD_CORE, CREDS, SECCOMP_MODE, SECCOMP_FILTER = 5, 10, 11, 12
UID, CAPS, CAP_BND, GROUPS = 1, (9, 10, 11, 12, 19), 12, 14
KEEP = 1 << 13  # CAP_NET_RAW
FILTERED = 2  # SECCOMP_MODE_FILTER
TSYNC = 1  # SECCOMP_FILTER_FLAG_TSYNC: criu names the filter once, on the leader, for all threads
NO_FILTER = "no filter"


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


def confine_creds(creds, found):
    if not {UID, CAP_BND} <= {num for num, *_ in fields(creds)}:
        raise ValueError("not a CredsEntry")
    out, words = b"", dict.fromkeys(CAPS, 0)
    for num, _, raw, val in fields(creds):
        if num == GROUPS:
            found.append(f"group {val}")
            continue
        if num in CAPS:  # two words, the low one first
            allowed = 0 if words[num] else KEEP
            words[num] += 1
            if val & ~allowed:
                found.append(f"capabilities {num}: {val:#x}")
            raw = enc(num << 3) + enc(val & allowed)
        out += raw
    return out


def confine_thread(thread, found):
    out, filtered = b"", False
    for num, _, raw, val in fields(thread):
        if num == CREDS:
            new = confine_creds(val, found)
            raw = enc(num << 3 | 2) + enc(len(new)) + new
        elif num in (SECCOMP_MODE, SECCOMP_FILTER):
            filtered |= num == SECCOMP_MODE and val == FILTERED
            continue
        out += raw
    if not filtered:
        found.append(NO_FILTER)
    return out + enc(SECCOMP_MODE << 3) + enc(FILTERED) + enc(SECCOMP_FILTER << 3) + enc(0)


def for_all_threads(path):
    """True when the image's one filter is put on every thread through the leader."""
    with open(path, "rb") as f:
        data = f.read()[12:]
    filters = [dict((num, val) for num, _, _, val in fields(val)) for _, _, _, val in fields(data)]
    return len(filters) == 1 and filters[0].get(3, 0) & TSYNC == TSYNC


def replace(path, data):
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(data)
    os.chmod(tmp, os.stat(path).st_mode & 0o777)
    os.rename(tmp, path)


def main():
    if len(sys.argv) != 3 or not (images := sorted(glob.glob(os.path.join(sys.argv[1], "core-*.img")))):
        print(__doc__.strip(), file=sys.stderr)
        return 2
    check, left, bare, new = sys.argv[2] == "--check", 0, 0, {}
    filters = os.path.join(sys.argv[1], "seccomp.img")
    leader = for_all_threads(filters)
    for path in images:
        with open(path, "rb") as f:
            data = f.read()
        (size,) = struct.unpack_from("<I", data, 8)  # two magics, then one entry
        if len(data) != 12 + size:
            raise ValueError(f"{path}: not a single-entry image")
        found = []
        entry = rewrite(data[12:], [THREAD_CORE], lambda thread, found=found: confine_thread(thread, found))
        if leader and NO_FILTER in found:
            found.remove(NO_FILTER)
            bare += 1
        print(f"{os.path.basename(path)}: {', '.join(found) or 'confined'}")
        left += len(found)
        new[path] = data[:8] + struct.pack("<I", len(entry)) + entry
    if check:
        return 1 if left or bare == len(images) else 0
    with open(sys.argv[2], "rb") as f:
        program = f.read()
    if not program or len(program) % 8:
        raise ValueError(f"{sys.argv[2]}: not a filter program")
    with open(filters, "rb") as f:
        head = f.read(8)
    one = enc(1 << 3 | 2) + enc(len(program)) + program  # SeccompFilter.filter
    entry = enc(1 << 3 | 2) + enc(len(one)) + one  # SeccompEntry.seccomp_filters
    new[filters] = head + struct.pack("<I", len(entry)) + entry
    for path, data in new.items():
        replace(path, data)
    return 0


if __name__ == "__main__":
    sys.exit(main())
