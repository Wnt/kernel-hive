#!/usr/bin/env python3
"""Tests of a call between two stations (patch.py) and of a long page on its way (paging.py)."""

from __future__ import annotations

import os
import sys
import unittest
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exchange
import patch
from test_exchange import FakeModem


class DirectLine(unittest.TestCase):
    """patch.py: one modem's commands are the other one's events."""

    def setUp(self):
        self.t = 0
        self.a, self.b = FakeModem(), FakeModem()
        self.a.now = 7  # the call goes on from the older of the two clocks
        self.p = patch.Patch(self.a, self.b, clock=lambda: self.t)

    def run_to(self, t):
        self.t = t
        self.p.advance()

    def test_ring_and_answer(self):
        self.p.command(self.a, "at=100 ring 0 cng")
        self.run_to(50)
        self.assertEqual(self.b.events, [])
        self.run_to(100)
        self.assertEqual(self.b.events, ["state dialling -> ringback"])
        self.p.command(self.b, "at=200 set answer connect")
        self.run_to(200)
        self.assertEqual(self.a.events, ["answered in ringback"])

    def test_frames_take_their_time(self):
        self.p.command(self.a, "at=0 v21 ff1384")
        self.run_to(1_000_000_000)
        self.assertEqual(self.b.events, ["tx on v21 hdlc=1 cts=0"])
        self.assertEqual(self.a.events, ["far v21 on end=1160000000"])
        self.run_to(1_160_000_000)
        self.assertEqual(self.b.events[1:], ["tx frame ff1384", "tx off v21"])
        self.assertEqual(self.a.events[1:], ["far v21 off"])

    def test_a_page_arrives_at_line_speed(self):
        self.p.command(self.a, "at=0 hs v29-9600 " + "ab" * 1200)  # 0.25 s of training and 1 s of data
        self.run_to(750_000_000)
        self.assertAlmostEqual(len(self.b.got), 600, delta=2)
        self.run_to(1_250_000_000)
        self.assertEqual(bytes(self.b.got), b"\xab" * 1200)
        self.assertEqual(self.b.events[-1], "tx off v29-9600")

    def test_hanging_up_reaches_the_other_end(self):
        self.p.command(self.b, "at=5 hangup")
        self.run_to(5)
        self.assertEqual((self.a.events, self.p.over), (["call cleared by the far end"], True))

    def test_the_last_words_arrive_before_the_line_goes(self):
        self.p.command(self.a, "at=0 v21 ff13fb")
        self.p.command(self.a, "at=900000000 hangup")
        self.run_to(2_000_000_000)
        self.assertEqual(self.b.events[1:], ["tx frame ff13fb", "tx off v21", "call cleared by the far end"])


class BigPage(unittest.TestCase):
    """paging.py: a page is on the line while its machine still gives it."""

    LINE = 1200  # bytes a second of V.29 at 9600

    def setUp(self):
        self.t = 0
        self.a = exchange.museum_modem(FakeModem)(number="1")
        self.b = FakeModem()
        self.a.call = self.b.call = "up"
        self.p = patch.Patch(self.a, self.b, clock=lambda: self.t)
        self.start()

    def start(self, **tx):
        self.a.mode, self.a.wait = "data-tx", None
        self.a.tx = {"kind": "ftm", "mod": "v29-9600", "short": False, "data": bytearray()} | tx

    def run_for(self, seconds, give=None, rate=0):
        """The two modems, 20 ms at a time, while the machine gives `rate` bytes a second."""
        for _ in range(round(seconds / 0.02)):
            self.t += 20_000_000
            self.p.advance()
            if give and not self.a.full():
                n = round(rate * 0.02)
                self.a._tx_data(bytes(give[:n]))
                del give[:n]
            for cmd in self.a.take_cmds():
                self.p.command(self.a, cmd)

    def end(self):
        self.a._queue_tx()

    def test_the_carrier_starts_long_before_the_page_is_here(self):
        page = bytearray(b"\x21\x43\x65" * 20000)
        self.run_for(2, page, 5000)
        self.assertEqual(self.b.events, ["tx on v29-9600 hdlc=0 cts=" + self.b.events[0].split("=")[-1]])
        self.assertGreater(len(self.b.got), 1000)

    def test_the_far_end_hears_one_carrier_with_every_byte(self):
        want = bytes(range(1, 256)) * 80
        page = bytearray(want)
        self.run_for(16, page, 11000)
        self.assertEqual((page, self.a.done), (b"", []))
        self.end()
        self.run_for(6)
        self.assertEqual(bytes(self.b.got), want)
        self.assertEqual([e.split()[1] for e in self.b.events], ["on", "off"])
        self.assertEqual(len(self.a.done), 1)
        # Its OK comes within 0.3 s of the last byte.
        self.assertAlmostEqual(self.a.done[0] / exchange.NS, len(want) / self.LINE, delta=1.0)

    def test_the_machine_is_stopped_when_it_is_far_ahead(self):
        page = bytearray(b"\x55" * 60000)
        self.run_for(10, page, 11000)
        given = 60000 - len(page)
        self.assertLess(given, 10 * self.LINE + 8 * self.LINE)
        self.assertGreaterEqual(given, len(self.b.got))

    def test_a_slow_machine_is_waited_for_with_fill(self):
        first, rest = bytearray(b"\x21\x43\x00" * 1500), bytearray(b"\x01\x21" * 1500)
        self.run_for(8, first, 5000)
        self.run_for(4, rest, 5000)
        self.end()
        self.run_for(6)
        self.assertEqual([e.split()[1] for e in self.b.events], ["on", "off"])
        self.assertEqual(bytes(self.b.got).replace(b"\x00", b""), b"\x21\x43" * 1500 + b"\x01\x21" * 1500)

    def test_a_slow_machine_with_a_white_page_is_heard_as_one_carrier(self):
        # The Power Mac G5, 2026-12-29: less than the line takes, in little pieces. The far efax
        # listens for the carrier for 3 s, and hears the page only up to the first silence.
        lines = [b"\x35\x9b" + bytes([1 + n % 255, 0x80 | n // 255]) for n in range(2000)]
        page = bytearray(b"".join(b"\x00\x01" + line for line in lines) + b"\x00\x01")
        with unittest.mock.patch("time.monotonic", lambda: self.t / exchange.NS):
            began = None
            while page:
                self.run_for(0.02, page, 800)
                if began is None and self.b.events:
                    began = self.t / exchange.NS
            self.end()
            self.run_for(6)
        self.assertLess(began, 2.0)
        self.assertEqual([e.split()[1] for e in self.b.events], ["on", "off"])
        got = [part.strip(b"\x00") for part in bytes(self.b.got).split(b"\x00\x01")]
        self.assertEqual([part for part in got if part], lines)

    def test_slow_error_correction_is_not_taken_for_a_page(self):
        with unittest.mock.patch("time.monotonic", lambda: self.t / exchange.NS):
            self.run_for(3, bytearray(b"\x7e" * 60 + b"\x55" * 5000), 500)  # too little yet to find a frame in
        self.assertIsNone(self.a._page)

    def test_a_test_signal_and_hdlc_frames_are_taken_whole(self):
        self.a._tx_data(bytes(2701))
        self.assertIsNone(self.a._page)
        self.a.is_hdlc = lambda data: ["a frame"]
        self.start()
        self.a._tx_data(b"\x7e" * 9000)
        self.assertEqual((self.a._page, self.a.full()), (None, False))
        self.end()
        self.assertEqual(self.a._cmds, ["sent"])

    def test_xoff_and_xon_for_a_machine_that_asked_for_them(self):
        self.a._exec_line("AT\\Q1")
        self.a._exec_line("AT&K4")
        page = bytearray(b"\x55" * 30000)
        given = len(page)
        for _ in range(1500):  # 30 s; the machine gives while it has not been told XOFF
            self.run_for(0.02, page if self.a._out[-1:] != b"\x13" else None, 11000)
            self.assertFalse(self.a.full())  # its bytes are read all the time
        self.assertEqual(len(page), 0)
        self.assertGreater(self.a._out.count(0x13), 3)
        self.assertEqual(self.a._out[:2], b"\x13\x11")
        self.end()
        self.run_for(6)
        self.assertEqual(len(self.b.got), given)
        self.a._exec_line("AT&F")
        self.assertFalse(self.a.soft_flow)

    def test_a_machine_that_stops_in_the_middle_gets_its_modem_back(self):
        with unittest.mock.patch("time.monotonic", lambda: self.t / exchange.NS):
            self.run_for(9, bytearray(b"\x55" * 9000), 11000)
            self.assertEqual((self.a.mode, self.a.out), ("data-tx", []))
            self.run_for(4)
            self.assertEqual((self.a.mode, self.a.out, self.a._page), ("cmd", ["ERROR"], None))
            self.a.call = "lost"
            self.run_for(9)
            self.assertEqual(self.a.call, "lost")
            self.run_for(2)
            self.assertIsNone(self.a.call)

    def test_a_lost_call_ends_the_page_at_once(self):
        self.run_for(3, bytearray(b"\x55" * 60000), 11000)
        self.a.call = "lost"
        self.assertFalse(self.a.full())  # the machine must get rid of the rest
        self.a._tx_data(b"\x55" * 9000)
        self.end()
        self.assertEqual((self.a.out, self.a.mode, self.a._page), (["NO CARRIER"], "cmd", None))


if __name__ == "__main__":
    unittest.main()
