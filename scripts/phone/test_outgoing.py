#!/usr/bin/env python3
"""The faxes the printer sends (outgoing.py): a printer that loses frames on one wire, a machine that
rejects pages on the other."""

from __future__ import annotations

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ecm import offered
from farend import FarEnd
from faxend import RTN, Fax, Page, Receiver
from outgoing import DIS_ECM, Delivery, EcmReceiver, Pickup, plain
from patch import Patch

NS = 1_000_000_000
DCS = bytes.fromhex("ff1383006ef804")  # V.17 at 14400, error correction
PAGE = bytes(i * 7 % 251 + 1 for i in range(80_000))  # two blocks


class Clock:
    t = 1000.0

    def __call__(self) -> float:
        return self.t


class Printer(FarEnd):
    ecm = True


class Machine(FarEnd):
    """Says "not well" to the first pages."""

    def __init__(self, *args, rejects: int = 0, answers: bool = True, **kw) -> None:
        super().__init__(*args, **kw)
        self.rejects, self.got, self.answers = rejects, [], answers

    def _keep(self, fax: Fax) -> None:
        self.got.append(fax)

    def _receiver(self) -> Receiver:
        machine = self

        class Fussy(Receiver):
            def _say(self, w: int) -> None:
                if w == 0x8C and machine.rejects:
                    machine.rejects -= 1
                    self.fax.pages.pop()
                    self._trained, w = False, RTN
                super()._say(w)

        return Fussy(self.voice, lambda: self.now / NS, self.dis, self.number)

    def _tick(self) -> None:
        if self.answers:
            super()._tick()


class LossyPatch(Patch):
    lose: set[int] = frozenset()  # the frames that do not arrive, counted over the call
    count = 0

    def at(self, t, modem, text) -> None:
        if text.startswith("tx frame ff0306"):
            self.count += 1
            if self.count in self.lose:
                return
        super().at(t, modem, text)


class Outgoing(unittest.TestCase):
    def setUp(self) -> None:
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir, self.clock = tmp.name, Clock()
        self.delivery = Delivery(self.dir, clock=self.clock, wall=self.clock)
        self.pickup = Pickup(self.delivery, clock=self.clock)
        self.log = []

    def run_wire(self, a: FarEnd, b: FarEnd, most: float, lose=frozenset()) -> None:
        """The call that `a` makes."""
        wire = None
        end = self.clock() + most
        while wire is None or a.call or b.call:
            self.assertLess(self.clock(), end)
            self.clock.t += 0.02
            for x in (a, b):
                if wire is None:
                    x.tick(x.now)
                for cmd in x.take_cmds():
                    if wire is None and " ring " in cmd:
                        wire = LossyPatch(a, b, clock=lambda: int(self.clock() * NS))
                        wire.lose = lose
                    if wire:
                        wire.command(x, cmd)
            if wire:
                wire.advance()
        for x in (a, b):
            x.now = x.line_end = 0
            x.take_cmds()
            self.log += [r["what"] for r in x.log]
            x.log.clear()

    def printer_sends(self, pages, lose=frozenset()) -> None:
        printer = Printer("5550150", clock=self.clock)
        printer.outbox = [Fax([Page(plain(DCS), p) for p in pages], number="5550141")]
        self.pickup.number = "5550141"
        self.run_wire(printer, self.pickup, 300, lose)
        self.assertEqual(printer.outbox, [])

    def check(self, got: list[Page], pages) -> None:
        self.assertEqual(len(got), len(pages))
        for g, p in zip(got, pages, strict=True):
            self.assertTrue(g.data[: len(p)] == p and not any(g.data[len(p) :]))

    def test_lost_frames_come_again_and_the_page_is_whole(self):
        pages = [PAGE, PAGE[:5000]]
        self.printer_sends(pages, lose={3, 4, 150, 300})
        (fax,) = self.delivery.outbox
        self.check(fax.pages, pages)
        self.assertEqual((fax.number, len(os.listdir(self.dir))), ("5550141", 1))
        self.assertFalse(any(p.dcs[5:] != b"\x78" for p in fax.pages))

    def test_a_page_the_machine_rejects_is_sent_again(self):
        self.printer_sends([PAGE])
        machine = Machine("5550141", rejects=2, clock=self.clock)
        self.run_wire(self.delivery, machine, 400)
        self.check(machine.got[0].pages, [PAGE])
        self.assertEqual((self.delivery.outbox, os.listdir(self.dir)), ([], []))

    def test_a_machine_that_rejects_everything_is_called_four_times(self):
        self.printer_sends([PAGE[:3000]])
        machine = Machine("5550141", rejects=999, clock=self.clock)
        for _ in range(4):
            self.assertEqual(len(self.delivery.outbox), 1)
            self.run_wire(self.delivery, machine, 400)
        self.assertEqual((self.delivery.outbox, os.listdir(self.dir)), ([], []))
        self.assertIn("FAX DROPPED", self.log)

    def test_a_machine_that_does_not_answer_is_not_rung_for_an_hour(self):
        self.printer_sends([PAGE[:3000]])
        machine = Machine("5550141", answers=False, clock=self.clock)
        for _ in range(4):
            machine.call = None
            while self.delivery.call is None:
                self.clock.t += 1
                self.delivery.tick(0)
            self.clock.t += 100
            self.delivery.tick(0)
        self.assertEqual(self.delivery.outbox, [])

    def test_a_restart_keeps_the_fax_and_its_number(self):
        self.printer_sends([PAGE])
        again = Delivery(self.dir, clock=self.clock, wall=self.clock)
        self.assertEqual([f.number for f in again.outbox], ["5550141"])
        self.check(again.outbox[0].pages, [PAGE])

    def test_a_busy_machine_does_not_hold_up_another(self):
        for number in ("5550101", "5550102"):
            self.delivery.take(Fax([Page(plain(DCS), b"x")]), number)
        self.delivery.tick(0)
        self.assertEqual(self.delivery.dialled, "5550101")
        self.delivery._hangup()
        self.delivery._result("BUSY")
        self.delivery.tick(0)
        self.assertEqual(self.delivery.dialled, "5550102")

    def test_what_we_offer_has_error_correction(self):
        self.assertTrue(offered(DIS_ECM))
        self.assertEqual(plain(DCS).hex(), "ff1383006e78")


class Said:
    """What an EcmReceiver says."""

    def __init__(self) -> None:
        self.said, self.over = [], False

    def frames(self, frames) -> None:
        self.said.append(frames[-1])

    def expect(self, mod, short) -> None:
        pass

    def hangup(self) -> None:
        self.over = True


class Words(unittest.TestCase):
    def setUp(self) -> None:
        self.out = Said()
        self.rx = EcmReceiver(self.out, lambda: 0.0, DIS_ECM, "5550141")
        self.rx.frame(DCS)
        self.rx.data(bytes(2700))
        self.rx.fast_off()

    def test_a_question_heard_twice_makes_one_page(self):
        self.rx.frame(b"\xff\x03\x06\x00" + bytes(256))
        for _ in range(2):
            self.rx.frame(bytes.fromhex("ff13bf2f000000"))
            self.assertEqual(self.out.said[-1].hex(), "ff138c")
        self.assertEqual(len(self.rx.fax.pages), 1)

    def test_a_short_frame_is_asked_for_again(self):
        self.rx.frame(b"\xff\x03\x06\x00" + bytes(200))
        self.rx.frame(b"\xff\x03\x06\x02" + bytes(256))
        self.rx.frame(bytes.fromhex("ff13bf2f000002"))
        self.assertEqual(self.out.said[-1], b"\xff\x13\xbc\x03" + bytes(31))
        self.rx.frame(bytes.fromhex("ff1312"))  # "I go on, slower"
        self.assertEqual(self.out.said[-1].hex(), "ff13c4")

    def test_a_block_given_up_is_no_page(self):
        self.rx.frame(bytes.fromhex("ff13ce2f"))
        self.assertEqual((self.out.over, self.rx.fax.pages), (True, []))


if __name__ == "__main__":
    unittest.main()
