#!/usr/bin/env python3
"""The printer's fax memory (memory.py): a caller on one wire, a slow printer on the other."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ecm
from farend import FarEnd
from faxend import Fax, Page
from memory import KEEP_S, Giver, Taker
from patch import Patch

NS = 1_000_000_000
DCS = bytes.fromhex("ff1383006a7800")  # V.17 at 14400
DIS = bytes.fromhex("ff138000eef8c4809280808000")  # the printer's own
MCF, CFR, RNR, DCN = (bytes((0xFF, 0x13, w)) for w in (0x8C, 0x84, 0xEC, 0xFB))
PAGES = [bytes(i * k % 251 for i in range(n)) for k, n in ((7, 60_000), (11, 3000))]


class Clock:
    t = 1000.0

    def __call__(self) -> float:
        return self.t


class Caller(FarEnd):
    pass


class Printer:
    """The printer's end of the wire: takes pages with error correction, `busy` times says "wait"."""

    def __init__(self, breaks_off: int = 0, answers: bool = True) -> None:
        self.now, self.cmds, self.seen, self.pages, self.calls = 0, [], [], [], 0
        self.block, self.data, self.busy, self.breaks_off, self.answers = {}, b"", 1, breaks_off, answers

    def say(self, *frames: bytes) -> None:
        self.cmds.append(f"at={self.now + NS // 10} v21 " + "/".join(f.hex() for f in frames))

    def line_event(self, t: int, text: str) -> None:
        self.now = max(self.now, t)
        w = text.split()
        if text.endswith("-> ringback"):
            self.calls += 1
            self.block, self.data = {}, b""
            if self.answers:
                self.cmds.append(f"at={self.now} set answer connect")
                self.now += NS // 10
                self.say(DIS)
        elif w[:2] == ["tx", "frame"]:
            self.seen.append(bytes.fromhex(w[2]))
        elif w[:2] == ["tx", "off"]:
            seen, self.seen = self.seen, []
            for f in seen:
                self.hear(f)
            if not seen:
                self.say(CFR)  # the test signal

    def hear(self, f: bytes) -> None:
        if f[:3] == ecm.FCD:
            self.block[f[3]] = f[4:]
        elif f[2] in (ecm.PPS, ecm.RR):
            self.kind = f[3] if f[2] == ecm.PPS else self.kind
            if self.breaks_off and self.kind:
                self.breaks_off -= 1
                self.cmds.append(f"at={self.now} hangup")
            elif self.busy and self.kind:
                self.busy -= 1
                self.say(RNR)
            else:
                self.data += b"".join(self.block[n] for n in sorted(self.block))
                self.block = {}
                if self.kind:
                    self.pages, self.data = [*self.pages, self.data], b""
                self.say(MCF)

    def unit_data(self, data: bytes, t: int) -> None:
        pass

    def tick(self, now: int) -> None:
        self.now = max(self.now, now)

    def take_cmds(self) -> list[str]:
        out, self.cmds = self.cmds, []
        return out


class MemoryTest(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir, self.clock, self.unit_s = tmp.name, Clock(), 0.0
        self.slow = 1.0
        self.new_memory()
        self.printer, self.wire, self.log = Printer(), None, []

    def new_memory(self) -> None:
        self.giver = Giver("5550150", self.dir, clock=self.clock, wall=self.clock)
        self.taker = Taker("5550150", self.giver, clock=self.clock)

    def call(self, pages=PAGES) -> float:
        """How long the caller was on the phone."""
        caller = Caller("5550101", clock=self.clock)
        caller.outbox = [Fax([Page(DCS, p) for p in pages], number="5550150")]
        wire = Patch(caller, self.taker, clock=lambda: int(self.clock() * NS))
        began = self.clock()
        while caller.outbox:
            self.assertLess(self.clock() - began, 200)
            self.step()
            for end in (caller, self.taker):
                for cmd in end.take_cmds():
                    wire.command(end, cmd)
            wire.advance()
        for _ in range(50):
            wire.advance()
            self.step()
        self.assertIsNone(self.taker.call)
        return self.clock() - began

    def step(self) -> None:
        """20 ms of the wall, and of the printer what it makes of them."""
        self.clock.t += 0.02
        self.unit_s += 0.02 * self.slow
        if self.wire is None:
            self.giver.tick(self.giver.now)
        for end in (self.giver, self.printer):
            for cmd in end.take_cmds():
                if end is self.giver and " ring " in cmd:
                    self.wire = Patch(self.giver, self.printer, clock=lambda: int(self.unit_s * NS))
                if self.wire:
                    self.wire.command(end, cmd)
        if self.wire:
            self.wire.advance()
            if self.giver.call is None:
                self.wire = None
        self.log += [r["what"] for r in self.giver.log]
        self.giver.log.clear()

    def until_empty(self, most: float) -> None:
        end = self.clock() + most
        while self.giver.outbox:
            self.assertLess(self.clock(), end)
            self.step()

    def check(self) -> None:
        self.assertEqual(len(self.printer.pages), len(PAGES))
        for got, page in zip(self.printer.pages, PAGES, strict=True):
            self.assertTrue(got[: len(page)] == page and not any(got[len(page) :]))
        self.assertEqual(os.listdir(self.dir), [])

    def test_a_caller_does_not_wait_for_a_printer_that_draws(self):
        self.slow = 0.05
        self.assertLess(self.call(), 80)
        self.assertEqual((len(os.listdir(self.dir)), self.printer.pages), (1, []))
        self.slow = 1.0
        self.until_empty(200)
        self.check()
        self.assertEqual(self.printer.calls, 1)

    def test_the_printer_slows_down_in_the_middle_of_its_call(self):
        self.call()
        for _ in range(1500):
            self.step()
        self.assertEqual(self.giver.call, "up")
        self.slow = 0.05
        for _ in range(9000):
            self.step()
        self.slow = 1.0
        self.until_empty(300)
        self.check()
        self.assertEqual(self.printer.calls, 1)

    def test_a_fax_outlives_a_restart(self):
        self.printer.answers = False
        self.call()
        self.new_memory()
        self.printer, self.wire = Printer(), None
        self.until_empty(300)
        self.check()

    def test_a_file_that_is_no_fax_is_thrown_away(self):
        for name, text in (("1.json", "{"), ("2.json.new", ""), ("3.json", "[]")):
            with open(os.path.join(self.dir, name), "w", encoding="utf-8") as f:
                f.write(text)
        self.new_memory()
        self.assertEqual((self.giver.outbox, os.listdir(self.dir)), ([], []))

    def test_a_call_that_breaks_off_is_made_again(self):
        self.printer = Printer(breaks_off=2)
        self.call()
        self.until_empty(400)
        self.check()
        self.assertEqual(self.printer.calls, 3)

    def test_a_fax_that_always_breaks_off_is_tried_four_times(self):
        self.printer = Printer(breaks_off=99)
        self.call()
        self.until_empty(600)
        self.assertEqual((self.printer.calls, self.log[-1], os.listdir(self.dir)), (4, "FAX DROPPED", []))

    def test_a_printer_that_is_away_is_called_for_an_hour(self):
        self.taker._keep(Fax([Page(DCS, PAGES[1])]))
        while self.giver.outbox:
            self.giver.tick(0)
            if self.giver.call == "dialling":
                self.giver._hangup()
                self.giver._result("BUSY")
            self.clock.t += 10
            self.assertLess(self.clock(), 1000 + KEEP_S + 300)
        self.assertGreater(self.clock(), 1000 + KEEP_S)
        self.assertEqual(os.listdir(self.dir), [])


if __name__ == "__main__":
    unittest.main()
