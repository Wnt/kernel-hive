#!/usr/bin/env python3
"""Tests of the museum's telephone exchange that need neither a printer nor a guest.

A small stand-in for the emulator project's modem class is enough for the parts that
are ours: number matching, the `ATD...;` dialogue, and who may use the printer's line.
"""

from __future__ import annotations

import contextlib
import io
import json
import os
import socket
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exchange


class FakeModem:
    cng_stop = False

    def __init__(self, number=""):
        self.number, self.now, self.log = number, 0, []
        self.mode, self.wait, self.call, self.offhook = "cmd", None, None, False
        self.out, self.cmds, self.events = [], [], []
        self.unit_tx, self.tx, self.rx_data, self.tx_data = None, None, [], []
        self.line_end = self.far_busy_until = 0
        self.unit_frames, self.done = [], []

    def _dial(self, rest):
        self.offhook, self.call, self.mode = True, "dialling", "wait"
        self.wait = {"kind": "dial", "until": 90}
        self.cmds += ["at=0 set answer busy", "at=1 ring 0 cng"]
        return "async"

    def _start_rx(self, mod, hdlc):
        self.mode, self.wait = "wait", {"kind": "frh", "mod": mod, "until": None}
        return "async"

    def _hangup(self):
        self.offhook, self.call, self.mode, self.wait = False, None, "cmd", None
        self.cmds.append("at=2 hangup")

    def _result(self, word):
        self.out.append(word)

    def _send_tx(self):
        pass

    def _tx_done(self, t):
        self.done.append(t)
        self.mode, self.wait = "cmd", None

    def take_cmds(self):
        c, self.cmds = self.cmds, []
        return c

    def take_out(self):
        return b""

    def line_event(self, t, text):
        self.events.append(text)

    def tick(self, now):
        pass

    def drop(self, now):
        self.call = None


class FakeUnit:
    def __init__(self, number="408 555 0150", dialled=""):
        self.number, self.sent, self.dialled, self.pending = number, [], dialled, []

    def command(self, cmd):
        self.sent.append(cmd)

    def clock(self):
        return 5

    def events(self):
        e, self.pending = self.pending, []
        return e

    def qom(self, prop, value=None):
        return self.dialled if prop == "dialled" else ""


class Numbers(unittest.TestCase):
    def test_dialling_rules_do_not_matter(self):
        for dialled in ("555-0150", "14085550150", "9,1 (408) 555-0150"):
            self.assertTrue(exchange.same_number(dialled, "408 555 0150"), dialled)

    def test_other_and_short_numbers_do_not_match(self):
        for dialled in ("", "0150", "911", "555-0151"):
            self.assertFalse(exchange.same_number(dialled, "408 555 0150"), dialled)


class Timing(unittest.TestCase):
    def setUp(self):
        self.m = exchange.museum_modem(FakeModem)(number="1")
        self.m.mode, self.m.wait = "wait", {"kind": "tx"}
        self.m.line_event(0, "far v29-9600 on end=1900000000")

    def test_ok_a_little_before_the_transmission_ends(self):
        self.m.tick(1_600_000_000)
        self.assertEqual(self.m.done, [])
        self.m.tick(1_660_000_000)
        self.m.tick(1_700_000_000)
        self.assertEqual(self.m.done, [1_900_000_000])

    def test_old_frames_go_when_the_program_speaks(self):
        self.m.unit_frames.append("a late answer")
        self.m._send_tx()
        self.assertEqual(self.m.unit_frames, [])


class DialInParts(unittest.TestCase):
    def setUp(self):
        self.m = exchange.museum_modem(FakeModem)(number="1")

    def test_magic_cap_dials_in_two_commands(self):
        self.m._dial("T 555-0150;")
        self.assertEqual((self.m.out, self.m.mode, self.m.call, self.m.cmds), (["OK"], "cmd", None, []))
        self.m._dial("")
        self.assertEqual((self.m.dialled, self.m.mode, self.m.call), ("5550150", "wait", "dialling"))

    def test_plain_dial_is_the_librarys(self):
        self.m._dial("T5550150")
        self.assertEqual((self.m.out, self.m.mode, self.m.dialled), ([], "wait", "5550150"))

    def test_hanging_up_forgets_the_part(self):
        self.m._dial("T5550150;")
        self.m._hangup()
        self.m._dial("T5550102")
        self.assertEqual(self.m.dialled, "5550102")


class Calls(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        cls = exchange.museum_modem(FakeModem)
        self.lines = [
            exchange.ModemLine({"name": n, "station": n, "number": f"408 555 {k}", "socket": f"{tmp.name}/{n}"}, cls)
            for n, k in (("a", "0101"), ("b", "0102"))
        ]
        self.unit = FakeUnit()
        self.leased = []
        self.ex = exchange.Exchange(self.unit, self.lines, self.leased.append)
        self.ex.up = True
        for ln in self.lines:
            self.addCleanup(lambda ln=ln: isinstance(ln.conn, socket.socket) and ln.conn.close())
        self.addCleanup(self.ex.sel.close)

    def test_a_call_reaches_the_printer_and_holds_the_station_awake(self):
        a = self.lines[0]
        a.modem._dial("T5550150")
        self.ex.pump(a)
        self.assertEqual(self.unit.sent, ["at=0 set answer busy", "at=1 ring 0 cng"])
        self.ex.refresh_leases()
        self.assertEqual(self.leased, ["a"])

    def test_the_second_caller_gets_busy_and_cannot_touch_the_line(self):
        a, b = self.lines
        a.modem._dial("T5550150")
        self.ex.pump(a)
        n = len(self.unit.sent)
        b.modem._dial("T5550150")
        self.ex.pump(b)
        self.assertEqual((b.modem.out, len(self.unit.sent)), (["BUSY"], n))
        b.modem._hangup()
        self.ex.pump(b)
        self.assertEqual(len(self.unit.sent), n)
        self.assertIs(self.ex.owner, a)

    def test_an_unknown_number_goes_nowhere(self):
        a = self.lines[0]
        a.modem._dial("T911")
        self.ex.pump(a)
        self.assertEqual((a.modem.out, self.unit.sent, self.ex.owner), (["NO CARRIER"], [], None))

    def test_a_modem_record_may_have_any_field(self):
        a = self.lines[0]
        a.modem.log.append({"t": 7, "what": "short frame", "kind": "fcs"})
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            a.flush_log()
        rec = json.loads(out.getvalue())
        self.assertEqual((rec["kind"], rec["of"], rec["vt"]), ("modem", "fcs", 7))

    def test_the_modem_comes_back_when_the_station_restarts(self):
        a = self.lines[0]
        for _ in range(2):  # the station's QEMU starts, then is restarted
            self.ex.connect_serials()
            self.assertIsNone(a.conn)
            a.next_try = 0.0
            with socket.socket(socket.AF_UNIX) as qemu:
                qemu.bind(a.path)
                qemu.listen(1)
                self.ex.connect_serials()
                self.assertIsNotNone(a.conn)
                qemu.accept()[0].close()
            os.unlink(a.path)
            self.ex.serial(a)
            self.assertIsNone(a.conn)

    def test_the_printer_rings_the_modem_it_dialled(self):
        self.lines[1].conn = object()
        self.unit.dialled = "5550102"
        self.unit.pending = [(4, "state dialling -> ringback")]
        self.lines[1].flush_out = lambda: None
        self.ex.poll_unit()
        self.assertEqual(self.lines[1].modem.events, ["state dialling -> ringback"])
        self.assertEqual(self.lines[0].modem.events, [])
        self.assertEqual(self.leased, ["b"])


if __name__ == "__main__":
    unittest.main()
