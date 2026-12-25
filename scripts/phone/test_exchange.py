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
import threading
import unittest
import unittest.mock
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import exchange
import patch
import phonebook


class FakeModem:
    cng_stop = False

    def __init__(self, number=""):
        self.number, self.now, self.log = number, 0, []
        self.mode, self.wait, self.call, self.offhook = "cmd", None, None, False
        self.out, self.cmds, self.events = [], [], []
        self.s, self.rings = [0] * 16, 0
        self.stats = {"frames_in": 0}
        self.got, self.typed = bytearray(), bytearray()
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

    def _answer(self):
        self.call = "up"

    def _exec_line(self, line):
        if line in ("ATH0", "ATZ"):
            self._hangup()

    def _hangup(self):
        self.offhook, self.call, self.mode, self.wait = False, None, "cmd", None
        self.cmds.append("at=2 hangup")

    def _result(self, word):
        self.out.append(word)

    def _note(self, what):
        self.log.append(what)

    def _queue_tx(self):
        self.mode, self.wait = "wait", {"kind": "tx"}
        self._send_tx()

    def _send_tx(self):
        self.cmds.append("sent")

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

    def unit_data(self, data, t):
        self.got += data

    def dte_in(self, data, now):
        self.typed += data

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
        self.assertEqual((self.m.cmds, self.m.wait["kind"], self.m.out), (["sent"], "held", []))
        self.m.unit_frames.append("MCF")
        self.m.tick(1_500_000_000)
        self.assertEqual((self.m.out, self.m.mode, self.m.unit_frames), (["OK"], "cmd", ["MCF"]))

    def test_a_line_begins_as_its_program_left_the_modem(self):
        modem = unittest.mock.Mock()
        cfg = {"name": "suse64", "station": "suse64", "number": "1", "socket": "/x"}
        exchange.ModemLine(cfg | {"left_as": "E0S0=1"}, lambda number: modem)
        modem.dte_in.assert_called_once_with(b"ATE0S0=1\r", 0)
        modem.take_out.assert_called_once_with()  # its OK is not for the guest

    def test_the_connect_of_an_answer_can_wait_for_the_tone(self):
        for late, wait in ((False, 0.0), (True, 3.0)):
            self.m.late_connect, self.m.xoff_until = late, 0.0
            self.m.now, self.m.line_end, self.m.call = 0, 3 * exchange.NS, "ringing-in"
            with unittest.mock.patch("time.monotonic", return_value=100.0):
                self.m._answer()
            self.assertEqual(self.m.xoff_until, 100.0 + wait if late else 0.0)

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
        self.assertEqual(self.m.cmds, ["sent", "sent"])

    def test_the_same_words_after_an_answer_are_a_new_question(self):
        self.ask(self.EOP, 0)
        self.m.stats["frames_in"] = 1
        self.ask(self.EOP, 1)
        self.assertEqual(self.m.cmds, ["sent", "sent"])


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
            self.assertEqual((m.call, m.cmds), ("ringing-in", []))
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

    def test_a_station_that_is_off_is_not_connected(self):
        a = self.lines[0]
        a.modem._dial("T5550102")
        self.ex.pump(a)
        self.assertEqual((a.modem.out, a.patch), (["NO CARRIER"], None))


class PhoneBook(unittest.TestCase):
    HERE = os.path.dirname(os.path.abspath(__file__))

    def setUp(self):
        with open(os.path.join(self.HERE, "exchange.json"), encoding="utf-8") as f:
            self.cfg = json.load(f)

    def test_every_number_is_one_museum_machine(self):
        lines = [(m["station"], m["number"]) for m in self.cfg["modems"] if m["number"]]
        lines += [(self.cfg["printer"]["station"], self.cfg["printer"]["number"])]
        lines += self.cfg["reserved"].items()
        self.assertEqual(len({n for _, n in lines}), len(lines))
        self.assertEqual(len({s for s, _ in lines}), len(lines))
        for station, number in lines:
            self.assertRegex(number, r"^408 555 01\d\d$")  # the range nobody real can have
            row = os.path.join(self.HERE, "../../registry/stations", f"{station}.json")
            if station not in self.cfg["planned"]:
                self.assertTrue(os.path.exists(row), station)

    def test_the_paper_guides_have_the_same_numbers(self):
        guides = os.path.join(self.HERE, "../../spa/src/museum/manuals")
        lists = 0
        for station in {m["station"] for m in self.cfg["modems"]}:
            with open(os.path.join(guides, f"{station}.json"), encoding="utf-8") as f:
                pages = json.load(f)["pages"]
            for page in pages:
                if page["heading"] == "The museum's fax numbers":
                    keys = next(b["keys"] for b in page["blocks"] if "keys" in b)
                    self.assertEqual([tuple(k) for k in keys], phonebook.entries(self.cfg, station))
                    lists += 1
        self.assertGreater(lists, 10)

    def test_the_book_has_only_machines_that_answer(self):
        names = [t for t, _ in phonebook.entries(self.cfg, "win95")]
        self.assertEqual(names[0], "HP Printer")
        self.assertNotIn("Windows 95", names)
        self.assertEqual(len(names), len([m for m in self.cfg["modems"] if m.get("title")]))

    def test_a_printer_that_forgets_the_first_form_is_told_again(self):
        book, posts = {}, []

        class Page(BaseHTTPRequestHandler):
            def reply(self, text):
                self.send_response(200)
                self.end_headers()
                self.wfile.write(text.encode())

            def do_POST(self):
                form = urllib.parse.parse_qs(self.rfile.read(int(self.headers["Content-Length"])).decode())
                posts.append(form)
                if len(posts) > 1:
                    book[form["Entry_Num"][0]] = form["Fax_Number"][0]
                self.reply("")

            def do_GET(self):
                self.reply(" ".join(book.values()))

            def log_message(self, *a):
                pass

        srv = HTTPServer(("127.0.0.1", 0), Page)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        threading.Thread(target=srv.serve_forever, daemon=True).start()
        with unittest.mock.patch.object(phonebook.time, "sleep"):
            ok = phonebook.fill_printer(
                [("Magic Cap", "555-0197"), ("OS/2 Warp", "555-0140")],
                f"http://127.0.0.1:{srv.server_port}",
                10,
            )
        self.assertTrue(ok)
        self.assertEqual(book, {"1": "5550197", "2": "5550140"})


if __name__ == "__main__":
    unittest.main()
