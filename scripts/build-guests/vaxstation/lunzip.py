"""lunzip.py FILE: unpack a .lz file to stdout with the standard library (labhost has no lzip)."""

import lzma
import struct
import sys
import zlib
from pathlib import Path

HEADER, TRAILER = 6, 20


def members(data):
    """The members from last to first, as (start, end, crc, size): each trailer has its member's length."""
    end = len(data)
    while end:
        crc, size, length = struct.unpack("<IQQ", data[end - TRAILER : end])
        yield end - length, end, crc, size
        end -= length


def unpack(data, out):
    for start, end, crc, size in reversed(list(members(data))):
        assert data[start : start + 5] == b"LZIP\1", "not an lzip member"
        code = data[start + 5]
        dictionary = 1 << (code & 31)
        dictionary -= (dictionary >> 4) * (code >> 5)
        lzma1 = {"id": lzma.FILTER_LZMA1, "dict_size": dictionary, "lc": 3, "lp": 0, "pb": 2}
        decoder = lzma.LZMADecompressor(lzma.FORMAT_RAW, filters=[lzma1])
        done = check = 0
        chunk = data[start + HEADER : end - TRAILER]
        while done < size:
            plain = decoder.decompress(chunk, min(1 << 24, size - done))
            chunk = b""
            assert plain, "the member ends early"
            done += len(plain)
            check = zlib.crc32(plain, check)
            out.write(plain)
        assert check == crc, "wrong checksum"


unpack(Path(sys.argv[1]).read_bytes(), sys.stdout.buffer)
