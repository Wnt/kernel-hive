"""verneed.py IN OUT LIB VERSION

Mark one needed version of a big-endian ELF32 as weak, so that ld.so.1 of an
older Solaris only skips it.
"""

import struct
import sys
from pathlib import Path

SHT_GNU_VERNEED = 0x6FFFFFFE
VER_FLG_WEAK = 2

data = bytearray(Path(sys.argv[1]).read_bytes())
lib, version = sys.argv[3].encode(), sys.argv[4].encode()
(shoff,) = struct.unpack_from(">I", data, 32)
entsize, count = struct.unpack_from(">HH", data, 46)
sections = [struct.unpack_from(">10I", data, shoff + i * entsize) for i in range(count)]


def string_at(table, offset):
    start = table + offset
    return bytes(data[start : data.index(0, start)])


hit = 0
for section in sections:
    if section[1] != SHT_GNU_VERNEED:
        continue
    need = section[4]
    strings = sections[section[6]][4]
    while True:
        _, aux_count, file_name, aux_offset, next_need = struct.unpack_from(">HHIII", data, need)
        aux = need + aux_offset
        for _ in range(aux_count):
            _, flags, _, name, next_aux = struct.unpack_from(">IHHII", data, aux)
            print(string_at(strings, file_name).decode(), string_at(strings, name).decode(), flags)
            if string_at(strings, file_name) == lib and string_at(strings, name) == version:
                struct.pack_into(">H", data, aux + 4, flags | VER_FLG_WEAK)
                hit += 1
            aux += next_aux
        if not next_need:
            break
        need += next_need
Path(sys.argv[2]).write_bytes(data)
print("patched", hit)
