"""macos753's printer files: MacBinary packing and the urgentFlag fix
(scripts/build-guests/tiles/macos753-print/mac_files.py)."""

from __future__ import annotations

import importlib.util
import struct
import unittest
from pathlib import Path

DIR = Path(__file__).resolve().parent / "build-guests" / "tiles" / "macos753-print"
SPEC = importlib.util.spec_from_file_location("mac_files", DIR / "mac_files.py")
mac_files = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mac_files)


class MacBinary(unittest.TestCase):
    def test_header_and_padded_forks(self):
        blob = mac_files.macbinary("Disk Copy", 0x4150504C, 0x6464736B, 0x2500, b"d" * 5, b"r" * 130)
        self.assertEqual(len(blob), 128 + 128 + 256)
        self.assertEqual(blob[2 : 2 + blob[1]], b"Disk Copy")
        self.assertEqual(blob[65:73], b"APPLddsk")
        self.assertEqual(blob[73], 0x24)  # hasBeenInited cleared
        self.assertEqual(struct.unpack(">II", blob[83:91]), (5, 130))
        self.assertEqual(struct.unpack(">H", blob[124:126])[0], mac_files.crc16(blob[:124]))
        self.assertEqual(mac_files.crc16(b"123456789"), 0x31C3)  # CRC-16/XMODEM check value

    def test_resource_fork_comes_out_of_appledouble(self):
        head = b"\x00\x05\x16\x07" + b"\0" * 20 + struct.pack(">H3I", 1, 2, 38, 4)
        self.assertEqual(mac_files.resource_fork(head + b"RSRC"), b"RSRC")
        with self.assertRaises(ValueError):
            mac_files.resource_fork(b"\0\0\1\0 a bare fork")


class UrgentFix(unittest.TestCase):
    def test_changes_one_byte_and_refuses_anything_else(self):
        blob = b"x" * 9 + mac_files.URGENT_ON + b"y" * 9
        fixed = mac_files.fix_urgent(blob)
        self.assertEqual(sum(a != b for a, b in zip(blob, fixed, strict=True)), 1)
        for bad in (fixed, blob + blob):
            with self.assertRaises(ValueError):
                mac_files.fix_urgent(bad)


if __name__ == "__main__":
    unittest.main()
