#!/usr/bin/env python3
"""cpmfs: files survive a round trip through a CP/M disk and through ImageDisk."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "build-guests" / "lib"))
import cpmfs  # noqa: E402
import kwaj  # noqa: E402


def body(length, seed):
    return bytes((i * 7 + seed) & 255 for i in range(length))


class CpmDisk(unittest.TestCase):
    def test_round_trip_over_extents(self):
        for layout in (cpmfs.KAYPRO_II, cpmfs.SVI_328, cpmfs.SVI_738):
            disk = bytearray(b"\xe5" * layout.block * layout.blocks)
            files = {
                "A.COM": body(128, 1),
                "LONG.OVR": body(41216, 2),
                "EVEN.OVR": body(32768, 3),
                "NOEXT": body(16384, 4),
            }
            for name, data in files.items():
                cpmfs.add(disk, layout, name, data)
            self.assertEqual(cpmfs.read_files(disk, layout), files)
            free = len(cpmfs.free_blocks(disk, layout))
            cpmfs.remove(disk, layout, ["LONG.OVR"])
            self.assertEqual(sorted(cpmfs.read_files(disk, layout)), ["A.COM", "EVEN.OVR", "NOEXT"])
            self.assertEqual(len(cpmfs.free_blocks(disk, layout)) - free, -(-41216 // layout.block))

    def test_refusals(self):
        layout = cpmfs.Layout(1024, 10, 32)
        disk = bytearray(b"\xe5" * 10240)
        cpmfs.add(disk, layout, "ONE.TXT", b"x")
        for name, data in (("ONE.TXT", b"y"), ("BIG.TXT", bytes(9 * 1024)), ("lower.txt", b""), ("NINELETTERS.X", b"")):
            with self.assertRaises(ValueError):
                cpmfs.add(disk, layout, name, data)
        with self.assertRaises(ValueError):
            cpmfs.remove(disk, layout, ["TWO.TXT"])

    def test_imagedisk_keeps_the_interleave(self):
        def track(cylinder, order):
            sectors = b"".join(b"\x01" + body(128, i) if i != 2 else b"\x02\xe5" for i in order)
            return bytes((5, cylinder, 0, len(order), 0)) + bytes(order) + sectors

        image = b"IMD test\x1a" + track(0, (1, 3, 2)) + track(1, (2, 1, 3))
        tracks = cpmfs.imd_read(image)
        self.assertEqual(tracks[0, 0], body(128, 1) + b"\xe5" * 128 + body(128, 3))
        self.assertEqual(cpmfs.imd_write(image, tracks), image)


class Kwaj(unittest.TestCase):
    def test_literals_and_a_match(self):
        packed = bytes((0b0111, *b"abc", 0xEE, 0xF3))  # "abc", then 6 bytes from the window's start
        header = kwaj.MAGIC + bytes((2, 0, 28, 0, 0x19, 0)) + (9).to_bytes(4, "little") + b"T\0TXT\0"
        data = header.ljust(28, b"\0") + packed
        self.assertEqual(kwaj.expand(data), ("T.TXT", b"abcabcabc"))
        self.assertEqual(kwaj.expand(b"plain"), (None, b"plain"))


if __name__ == "__main__":
    unittest.main()
