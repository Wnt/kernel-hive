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
import unittest.mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import door
import exchange
import patch
from faxend import Fax, Page


class FakeModem:
    cng_stop = False

    def __init__(self, number=""):
        self.number, self.now, self.log = number, 0, []
        self.mode, self.wait, self.call, self.offhook = "cmd", None, None, False
        self.out, self._cmds, self.events = [], [], []
        self.s, self.rings = [0] * 16, 0
        self.stats = {"frames_in": 0}
        self.got, self.typed = bytearray(), bytearray()
        self.unit_tx, self.tx, self.rx_data, self.tx_data = None, None, [], []
        self.line_end = self.far_busy_until = 0
        self.unit_frames, self.done = [], []

    def _dial(self, rest):
        self.offhook, self.call, self.mode = True, "dialling", "wait"
        self.wait = {"kind": "dial", "until": 90}
        self._cmds += ["at=0 set answer busy", "at=1 ring 0 cng"]
        return "async"

    def _start_rx(self, mod, hdlc):
        self.mode, self.wait = "wait", {"kind": "frh", "mod": mod, "until": None}
        return "async"

    def _answer(self):
        self.call = "up"

    def _exec_line(self, line):
        if line in ("ATH0", "ATZ"):
            self._hangup()

    def _hangup(self):
        self.offhook, self.call, self.mode, self.wait = False, None, "cmd", None
        self._cmds.append("at=2 hangup")

    def _result(self, word):
        self.out.append(word)

    def _note(self, what, **kw):
        self.log.append(what)

    def _queue_tx(self):
        self.mode, self.wait = "wait", {"kind": "tx"}
        self._send_tx()

    def _send_tx(self):
        self._cmds.append("sent")

    def _tx_data(self, got):
        self.tx["data"] += got

    def _tx_start_time(self):
        return max(self.now, self.line_end)

    def _cmd(self, t, text):
        self._cmds.append(f"at={t} {text}")

    def _tx_done(self, t):
        self.done.append(t)
        self.mode, self.wait = "cmd", None

    def take_cmds(self):
        c, self._cmds = self._cmds, []
        return c

    def take_out(self):
        return b""

    def line_event(self, t, text):
        self.events.append(text)

    def unit_data(self, data, t):
        self.got += data

    def dte_in(self, data, now):
        self.typed += data

    def tick(self, now):
        self.now = max(self.now, now)

    def drop(self, now):
        self.call = None


class FakeUnit:
    station = "printer"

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

    def test_the_end_of_one_carrier_is_not_the_end_of_the_next(self):
        self.m.tick(1_700_000_000)
        self.m.mode, self.m.wait = "wait", {"kind": "tx"}
        self.m.line_event(1_900_000_000, "far v29-9600 off")
        self.assertNotIn("far v29-9600 off", self.m.events)
        self.m.line_event(3_000_000_000, "far v17-14400 off")
        self.assertEqual(self.m.events[-1], "far v17-14400 off")

    def test_old_frames_go_when_the_program_speaks(self):
        self.m.unit_frames.append("a late answer")
        self.m._send_tx()
        self.assertEqual(self.m.unit_frames, [])


class FlowControl(unittest.TestCase):
    def setUp(self):
        self.m = exchange.museum_modem(FakeModem)(number="1")

    def test_xoff_is_a_pause_and_not_a_key_that_ends_the_reception(self):
        self.m.mode = "wait"
        self.m.dte_in(b"\x13", 0)
        self.assertEqual(self.m.typed, b"")
        self.assertGreater(self.m.xoff_until, 0)
        self.m.dte_in(b"\x11", 0)
        self.assertEqual((self.m.typed, self.m.xoff_until), (b"", 0))

    def test_a_page_may_have_any_byte(self):
        self.m.mode = "data-tx"
        self.m.dte_in(b"\x13\x11", 0)
        self.assertEqual(self.m.typed, b"\x13\x11")


class SlowPrinter(unittest.TestCase):
    EOP = b"\xff\x13\x2f"

    def setUp(self):
        self.m = exchange.museum_modem(FakeModem)(number="1")

    def ask(self, frame, now):
        self.m.now, self.m.mode = now, "cmd"
        self.m.tx = {"kind": "fth", "mod": "v21", "frames": [frame]}
        self.m._queue_tx()

    def test_a_repeat_waits_for_the_answer_instead_of_covering_it(self):
        self.ask(self.EOP, 0)
        self.ask(self.EOP, 1_400_000_000)
        self.assertEqual((self.m._cmds, self.m.wait["kind"], self.m.out), (["sent"], "held", []))
        self.m.unit_frames.append("MCF")
        self.m.tick(1_500_000_000)
        self.assertEqual((self.m.out, self.m.mode, self.m.unit_frames), (["OK"], "cmd", ["MCF"]))

    def test_a_line_begins_as_its_program_left_the_modem(self):
        modem = unittest.mock.Mock()
        cfg = {"name": "suse64", "station": "suse64", "number": "1", "socket": "/x"}
        exchange.ModemLine(cfg | {"left_as": "E0S0=1"}, lambda number: modem, None)
        modem.dte_in.assert_called_once_with(b"ATE0S0=1\r", 0)
        modem.take_out.assert_called_once_with()  # its OK is not for the guest

    def test_the_connect_of_an_answer_can_wait_for_the_tone(self):
        for late, wait in ((False, 0.0), (True, 3.0)):
            self.m.late_connect, self.m.xoff_until = late, 0.0
            self.m.now, self.m.line_end, self.m.call = 0, 3 * exchange.NS, "ringing-in"
            with unittest.mock.patch("time.monotonic", return_value=100.0):
                self.m._answer()
            self.assertEqual(self.m.xoff_until, 100.0 + wait if late else 0.0)

    def test_a_command_said_twice_is_no_part_of_the_frame(self):
        for heard in (b"AT+FTH=3\r", b"AT+FTH=3\rAT+FTH=3\r", b""):
            self.m._asked = None
            self.ask(heard + self.EOP, 0)
            self.assertEqual(self.m.tx["frames"], [self.EOP])

    def test_a_line_of_one_page_says_so(self):
        for one_page, said in ((False, 0x4F), (True, 0x2F)):
            self.m.one_page, self.m._asked = one_page, None
            self.ask(b"\xff\x13\x4f", 0)
            self.assertEqual(self.m._asked[0][0][2], said)

    def test_a_patient_line_says_ok_when_the_answer_comes(self):
        for patient, frame, held in ((0, self.EOP, False), (12, self.EOP, True), (12, b"\xff\x13\xfa", False)):
            self.m.patient, self.m._asked, self.m.done = patient, None, []
            self.ask(frame, 0)
            self.m.mode, self.m.wait = "wait", {"kind": "tx"}
            self.m._tx_done(1)
            self.assertEqual((self.m.mode, self.m.done), ("wait", []) if held else ("cmd", [1]))

    def test_the_wait_has_an_end(self):
        self.ask(self.EOP, 0)
        self.ask(self.EOP, 1)
        self.m.wait["till"] = 0
        self.m.tick(2)
        self.assertEqual(self.m.out, ["OK"])

    def test_a_question_nobody_answered_is_asked_again(self):
        self.ask(self.EOP, 0)
        self.ask(self.EOP, 6_000_000_000)
        self.assertEqual(self.m._cmds, ["sent", "sent"])

    def test_the_same_words_after_an_answer_are_a_new_question(self):
        self.ask(self.EOP, 0)
        self.m.stats["frames_in"] = 1
        self.ask(self.EOP, 1)
        self.assertEqual(self.m._cmds, ["sent", "sent"])


class Rings(unittest.TestCase):
    def test_s1_counts_them_while_it_rings(self):
        m = exchange.museum_modem(FakeModem)(number="1")
        m.call, m.rings = "ringing-in", 3
        m.tick(0)
        self.assertEqual(m.s[1], 3)
        m.call = "up"
        m.tick(1)
        self.assertEqual(m.s[1], 0)

    def test_a_reset_between_two_rings_does_not_end_the_call(self):
        m = exchange.museum_modem(FakeModem)(number="1")
        for command in ("ATH0", "ATZ"):
            m.call, m.offhook = "ringing-in", False
            m._exec_line(command)
            self.assertEqual((m.call, m._cmds), ("ringing-in", []))
        m._hangup()  # the exchange's own: the serial line is gone
        self.assertIsNone(m.call)
        m.call, m.offhook = "up", True
        m._exec_line("ATH0")
        self.assertIsNone(m.call)


class DialInParts(unittest.TestCase):
    def setUp(self):
        self.m = exchange.museum_modem(FakeModem)(number="1")

    def test_magic_cap_dials_in_two_commands(self):
        self.m._dial("T 555-0150;")
        self.assertEqual((self.m.out, self.m.mode, self.m.call, self.m._cmds), (["OK"], "cmd", None, []))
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
        self.dir = os.path.realpath(tmp.name)
        cls = exchange.museum_modem(FakeModem)

        def dial(name):
            return door.connect(f"{self.dir}/{name.removeprefix('line:')}")

        self.lines = [
            exchange.ModemLine({"name": n, "station": n, "number": f"408 555 {k}"}, cls, dial)
            for n, k in (("a", "0101"), ("b", "0102"))
        ]
        self.unit = FakeUnit()
        self.leased = []
        self.memory = exchange.memory_lines({"station": "printer", "number": self.unit.number})
        self.ex = exchange.Exchange(self.unit, self.memory + self.lines, self.leased.append)
        self.ex.up = True
        for ln in self.lines:
            self.addCleanup(lambda ln=ln: isinstance(ln.conn, socket.socket) and ln.conn.close())
        self.addCleanup(self.ex.sel.close)

    def test_a_call_reaches_the_printer_and_holds_the_station_awake(self):
        a = self.lines[0]
        a.modem._dial("T5550150")
        self.ex.pump(a)
        self.assertIs(a.patch, self.memory[0].patch)
        self.assertEqual((self.unit.sent, self.ex.owner), ([], None))
        self.ex.refresh_leases()
        self.assertEqual(sorted(self.leased), ["a", "printer"])

    def test_a_call_that_never_ends_lets_the_machine_sleep_after_an_hour(self):
        a = self.lines[0]
        a.modem._dial("T5550150")
        self.ex.pump(a)
        with unittest.mock.patch.object(exchange.time, "monotonic") as clock:
            for minute in range(180):
                clock.return_value = 1e6 + minute * 60
                self.ex.refresh_leases()
                self.assertEqual("a" in self.ex.awake, minute <= 60, minute)

    def test_the_second_caller_gets_busy_and_cannot_touch_the_line(self):
        a, b = self.lines
        a.modem._dial("T5550150")
        self.ex.pump(a)
        b.modem._dial("T5550150")
        self.ex.pump(b)
        self.assertEqual((b.modem.out, b.patch), (["BUSY"], None))
        b.modem._hangup()
        self.ex.pump(b)
        self.assertEqual((self.unit.sent, a.patch.over), ([], False))

    def test_the_memory_calls_the_printer_while_it_takes_another_fax(self):
        a, (taker, giver) = self.lines[0], self.memory
        giver.modem.take(Fax([Page(b"", b"x")]))
        a.modem._dial("T5550150")
        self.ex.pump(a)
        self.ex.poll_keepers()
        self.assertIs(self.ex.owner, giver)
        self.assertEqual(self.unit.sent, ["at=0 ring 0 cng"])
        self.assertIsNotNone(taker.patch)

    def test_our_own_end_is_no_try_of_a_fax(self):
        fax = Fax([Page(b"", b"x")])
        self.memory[1].modem.take(fax)
        self.ex.poll_keepers()
        self.ex.stopping = True
        self.ex.lose_unit(OSError("the door is gone"))
        self.assertEqual((fax.tries, fax.busy), (0, 0))

    def test_a_full_memory_is_busy(self):
        for _ in range(exchange.BOX):
            self.memory[1].modem.take(Fax([Page(b"", b"x")]))
        a = self.lines[0]
        a.modem._dial("T5550150")
        self.ex.pump(a)
        self.assertEqual(a.modem.out, ["BUSY"])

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
                qemu.bind(os.path.join(self.dir, a.name))
                qemu.listen(1)
                self.ex.connect_serials()
                self.assertIsNotNone(a.conn)
                qemu.accept()[0].close()
            os.unlink(os.path.join(self.dir, a.name))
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
        self.assertEqual(sorted(self.leased), ["b", "printer"])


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

    def test_a_test_signal_and_hdlc_frames_are_taken_whole(self):
        self.a._tx_data(bytes(2701))
        self.assertIsNone(self.a._page)
        self.a.is_hdlc = lambda data: ["a frame"]
        self.start()
        self.a._tx_data(b"\x7e" * 9000)
        self.assertEqual((self.a._page, self.a.full()), (None, False))
        self.end()
        self.assertEqual(self.a._cmds, ["sent"])

    def test_a_lost_call_ends_the_page_at_once(self):
        self.run_for(3, bytearray(b"\x55" * 60000), 11000)
        self.a.call = "lost"
        self.assertFalse(self.a.full())  # the machine must get rid of the rest
        self.a._tx_data(b"\x55" * 9000)
        self.end()
        self.assertEqual((self.a.out, self.a.mode, self.a._page), (["NO CARRIER"], "cmd", None))


class StationToStation(unittest.TestCase):
    setUp = Calls.setUp

    def test_a_station_can_call_another(self):
        a, b = self.lines
        b.conn, far = socket.socketpair()
        self.addCleanup(far.close)
        a.modem._dial("T5550102")
        self.ex.pump(a)
        self.assertIs(a.patch, b.patch)
        self.assertEqual((self.unit.sent, self.ex.owner), ([], None))
        self.ex.refresh_leases()
        self.assertEqual(sorted(self.leased), ["a", "b"])
        a.patch._zero -= 1_000_000_000
        self.ex.poll_patches()
        self.assertEqual(b.modem.events, ["state dialling -> ringback"])
        a.modem._hangup()
        self.ex.poll_patches()
        self.ex.poll_patches()
        self.assertEqual((a.patch, b.patch), (None, None))

    def test_a_machine_ahead_of_the_line_is_not_read(self):
        a = self.lines[0]
        a.conn, guest = socket.socketpair()
        self.addCleanup(guest.close)
        for full in (False, True, True, False):
            a.modem.full = lambda full=full: full
            self.ex.hear()
            self.assertEqual(a.conn in {k.fileobj for k in self.ex.sel.get_map().values()}, not full)
        self.ex.close_serial(a)
        self.ex.hear()

    def test_a_station_that_is_off_is_not_connected(self):
        a = self.lines[0]
        a.modem._dial("T5550102")
        self.ex.pump(a)
        self.assertEqual((a.modem.out, a.patch), (["NO CARRIER"], None))


if __name__ == "__main__":
    unittest.main()
