#!/usr/bin/env python3
"""The pump against itself: what one side says as sound, the other hears. Needs libspandsp2t64."""

import os
import random
import sys
import time
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import pump  # noqa: E402


def run(speaker, listener, seconds, step=720):
    heard = []
    for _ in range(int(seconds * pump.LINE_RATE / step)):
        heard += listener.write(speaker.read(step))
    return heard


class PumpTest(unittest.TestCase):
    def setUp(self):
        self.sp, self.li = pump.Speaker(), pump.Listener()

    def test_frames(self):
        frames = [bytes.fromhex("ffc0040000"), bytes.fromhex("ffc840ffff7e7e00"), bytes.fromhex("ffc88000ee7800")]
        c = self.sp.start("v21", True, lead=37)
        for f in frames:
            c.add_frame(f)
        c.finish()
        heard = run(self.sp, self.li, 4)
        self.assertEqual(heard[0], ("on", "v21"))
        self.assertEqual([v for k, v in heard if k == "frame"], frames)
        self.assertEqual(heard[-1], ("off", "v21"))

    def page(self, mod, short=False):
        data = random.Random(7).randbytes(pump.rate_of(mod) // 8 * 4)
        self.li.expect(mod, short)
        self.sp.read(720)
        c = self.sp.start(mod, False, short)
        c.add_data(data[: len(data) // 2])
        heard = run(self.sp, self.li, 2)
        c.add_data(data[len(data) // 2 :])
        c.finish()
        heard += run(self.sp, self.li, 6)
        got = b"".join(v for k, v in heard if k == "data")
        self.assertEqual(heard[0][0], "on", mod)
        self.assertEqual(heard[-1][0], "off", mod)
        self.assertTrue(data[: len(data) // 2] in got, f"{mod}: {len(got)} bytes, {[k for k, _ in heard][:5]}")

    def test_fast_modems(self):
        for mod in ("v27-2400", "v27-4800", "v29-7200", "v29-9600", "v17-7200", "v17-9600", "v17-12000", "v17-14400"):
            with self.subTest(mod):
                self.sp, self.li = pump.Speaker(), pump.Listener()
                t = time.monotonic()
                self.page(mod)
                self.assertLess(time.monotonic() - t, 6, "slower than the line")


if __name__ == "__main__":
    unittest.main()
