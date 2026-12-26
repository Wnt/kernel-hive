"""The repair of Master Tracks Pro's start, on a made-up program: the real one is not in the repo."""

import importlib.util
import struct
import unittest
from pathlib import Path

PATH = Path(__file__).parent / "build-guests" / "lib" / "mtpro_patch.py"
spec = importlib.util.spec_from_file_location("mtpro_patch", PATH)
mp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(mp)

TARGET = 0x9000


def program_text() -> bytearray:
    text = bytearray(b"\x4e\x71" * (0x10000 // 2))  # NOPs
    for at in mp.CLEANUPS:
        struct.pack_into(">HH", text, at, 0x4FEF, 10)
    for at in mp.PC_RELATIVE:
        struct.pack_into(">Hh", text, at, 0x487A, TARGET - (at + 2))
    return text


class PatchedPart(unittest.TestCase):
    def test_length_and_order(self):
        out = mp.patched_part(bytes(program_text()))
        self.assertEqual(len(out), mp.END - mp.START)
        self.assertEqual(struct.unpack_from(">H", out, 0)[0], 0x41FA)
        self.assertEqual(mp.START + 2 + struct.unpack_from(">h", out, 2)[0], mp.RTS)
        moves = [struct.unpack_from(">Hh", out, 4 + 4 * i) for i in range(4)]
        self.assertEqual(moves, [(0x2948, var) for var in mp.OLD_VECTORS])

    def test_the_handlers_are_still_the_same(self):
        out = mp.patched_part(bytes(program_text()))
        found = []
        for at in range(20, len(out) - 2, 2):
            word, offset = struct.unpack_from(">Hh", out, at)
            if word == 0x487A:
                found.append(mp.START + at + 2 + offset)
        self.assertEqual(found, [TARGET] * len(mp.PC_RELATIVE))

    def test_other_code_is_refused(self):
        text = program_text()
        text[mp.CLEANUPS[2]] = 0
        with self.assertRaises(ValueError):
            mp.patched_part(bytes(text))
        with self.assertRaises(ValueError):
            mp.patch(b"\x60\x1a" + bytes(100))


if __name__ == "__main__":
    unittest.main()
