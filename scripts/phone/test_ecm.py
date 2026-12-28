#!/usr/bin/env python3
"""Tests of the error correction the exchange puts into a call to the printer (ecm.py)."""

from __future__ import annotations

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecm

NS = 1_000_000_000
MCF, RNR = b"\xff\x13\x8c", b"\xff\x13\xec"


class Printer:
    """The far end: takes frames, and answers a question 1 s after it."""

    def __init__(self, page: ecm.EcmPage, answers=()):
        self.page, self.answers = page, list(answers)
        self.got, self.block, self.heard, self.now = b"", {}, [], 0
        self.queue = []  # [start, end, text]
        self.carriers = 0

    def run(self, seconds: float, feed=lambda: None) -> None:
        until = self.now + int(seconds * NS)
        while self.now < until and not (self.page.over() and not self.queue):
            self.now += NS // 50
            feed()
            self.lay(self.page.next(self.now))
            for signal in list(self.queue):
                if signal[0] <= self.now and not signal[3]:
                    signal[3] = True
                    self.page.started(signal[1])
                if signal[1] <= self.now:
                    self.queue.remove(signal)
                    self.page.stopped()
                    self.hear(signal[2])

    def lay(self, text: str | None) -> None:
        if not text:
            return
        begins = max(self.now, self.page.end)
        assert not self.queue or begins >= self.queue[-1][1], "two signals at once"
        size = sum(len(frame) // 2 + 3 for frame in text.split()[-1].split("/"))
        self.carriers += text.startswith("hs") and "train=0" not in text
        self.queue.append([begins, begins + size * NS // (1200 if text[0] == "h" else 37), text, False])

    def hear(self, text: str) -> None:
        for frame in map(bytes.fromhex, text.split()[-1].split("/")):
            if frame[:3] == ecm.FCD:
                self.block[frame[3]] = frame[4:]
            elif frame[:2] == ecm.COMMAND:
                self.heard.append(frame)
                answer = self.answers.pop(0) if self.answers else MCF
                if answer == MCF:
                    self.take()
                self.now += NS
                self.lay(self.page.answered(answer, self.now))

    def take(self) -> None:
        self.got += b"".join(self.block[n] for n in sorted(self.block))
        self.block = {}


def new_page(data: bytes, ended=True, number=0) -> ecm.EcmPage:
    page = ecm.EcmPage({"mod": "v29-9600", "short": False, "data": bytearray(data)}, number)
    page.ended = ended
    return page


PAGE = bytes(i * 7 % 251 for i in range(150_000))


class Blocks(unittest.TestCase):
    def test_a_long_page_arrives_in_blocks_of_25_seconds(self):
        page = new_page(PAGE)
        printer = Printer(page)
        printer.run(300)
        self.assertTrue(page.over() and not page.failed)
        n = page.most
        self.assertTrue(20 < n * (ecm.FRAME + 8) / 1200 <= 25)
        self.assertEqual([f.hex() for f in printer.heard], [f"ff13bf0000{b:02x}{n - 1:02x}" for b in range(5)])
        self.assertEqual(page.ask_last(ecm.EOP), bytes.fromhex("ff13bf2f0005") + bytes([len(page.frames) - 1]))
        printer.take()
        self.assertEqual(printer.got[: len(PAGE)], PAGE)
        self.assertFalse(any(printer.got[len(PAGE) :]))
        self.assertEqual((printer.carriers, page.gaps), (6, 0))

    def test_a_page_that_ends_with_a_block_has_no_empty_one_behind_it(self):
        n = new_page(b"").most
        page = new_page(PAGE[: n * ecm.FRAME], number=1)
        printer = Printer(page)
        printer.run(100)
        self.assertEqual(printer.heard, [])
        self.assertEqual(page.ask_last(ecm.MPS).hex(), f"ff13bf4f0100{n - 1:02x}")

    def test_frames_asked_for_again_go_out_again_and_only_those(self):
        ppr = b"\xff\x13\xbc" + bytes([0b1010]) + bytes(31)
        page = new_page(PAGE)
        printer = Printer(page, [ppr])
        printer.run(300)
        printer.take()
        self.assertEqual((page.again, printer.got[: len(PAGE)]), (2, PAGE))

    def test_a_busy_printer_is_asked_until_it_is_ready(self):
        printer = Printer(new_page(PAGE), [RNR, RNR])
        printer.run(300)
        self.assertEqual([f[2] for f in printer.heard], [ecm.PPS, ecm.RR, ecm.RR] + [ecm.PPS] * 4)
        printer.take()
        self.assertEqual(printer.got[: len(PAGE)], PAGE)

    def test_a_printer_that_says_nothing_is_asked_again_and_given_up(self):
        page = new_page(PAGE)
        page.answered = lambda frame, now: None
        printer = Printer(page)
        printer.run(300)
        self.assertEqual((page.failed, len(printer.heard)), (True, ecm.TRIES))

    def test_a_machine_that_stops_giving_gets_a_block_end_and_not_a_hole(self):
        page = new_page(PAGE[:20_000], ended=False)
        printer = Printer(page)
        printer.run(40)
        self.assertEqual([f[3] for f in printer.heard], [ecm.NULL])
        page.data += PAGE[20_000:30_000]
        page.ended = True
        printer.run(60)
        printer.take()
        self.assertEqual((page.over(), page.gaps), (True, 0))
        self.assertEqual(printer.got[:30_000], PAGE[:30_000])

    def test_the_last_question_may_have_to_wait_too(self):
        page = new_page(PAGE[:5000])
        Printer(page).run(20)
        page.ask_last(ecm.EOP)
        self.assertEqual(page.answered(RNR, 0), "v21 ff136f")
        page.stopped()
        self.assertIsNone(page.answered(MCF, 0))
        self.assertIsNotNone(page.question)  # the word is for the caller

    def test_no_speed_makes_a_block_longer_than_the_printers_minute(self):
        for mod in ("v27ter-2400", "v27ter-4800", "v29-7200", "v29-9600", "v17-14400"):
            page = ecm.EcmPage({"mod": mod, "short": False, "data": bytearray()}, 0)
            self.assertLessEqual(page.most * (ecm.FRAME + 8) / page.rate, 25)
            self.assertGreater(page.most, 20)


class Frames(unittest.TestCase):
    def test_the_dcs_gets_the_bit_and_what_goes_with_it(self):
        self.assertEqual(ecm.corrected(bytes.fromhex("ff138300c678")).hex(), "ff138300c6f804")
        self.assertIsNone(ecm.corrected(bytes.fromhex("ff138300c6f804")))
        self.assertIsNone(ecm.corrected(bytes.fromhex("ff0343")))

    def test_the_printer_offers_it(self):
        self.assertTrue(ecm.offered(bytes.fromhex("ff138000eef8c4809280808000")))
        self.assertFalse(ecm.offered(bytes.fromhex("ff138000ee7800")))


if __name__ == "__main__":
    unittest.main()
