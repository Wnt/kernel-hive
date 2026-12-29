#!/usr/bin/env python3
"""Two SoundModem lines, with a machine that speaks sound on each: a fax goes from one to the
other. Needs libspandsp2t64 and numpy; runs faster than real time."""

import os
import random
import socket
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import door  # noqa: E402
import exchange  # noqa: E402
import pump  # noqa: E402
from faxend import ANY_FAX, Fax, Page, Receiver, Sender, can, dcs_mod, stretched, with_mod  # noqa: E402
from outgoing import DIS_ECM  # noqa: E402
from patch import Patch  # noqa: E402
from soundmodem import SoundModem  # noqa: E402
from test_exchange import FakeUnit  # noqa: E402

STEP = 144  # 20 ms
DCS = bytes.fromhex("ff138300467800")  # V.29 at 9600
CFR, MCF, EOP, DCN, MPS, RTN = (bytes.fromhex("ff13" + x) for x in ("84", "8c", "2f", "fb", "4f", "4c"))

OFF = "far v21 off delivered=35 dropped=0"  # as the printer's line says it


class Clock:
    t = 0.0

    def __call__(self):
        return self.t


def some_page(seed=3, lines=120):
    """Lines of random bits without long zeros, each closed by an EOL."""
    rnd = random.Random(seed)
    return b"".join(bytes(rnd.choice((0x55, 0x5A, 0xB6, 0xFF)) for _ in range(60)) + b"\0\x80" for _ in range(lines))


def bits(data):
    return "".join(f"{x:08b}"[::-1] for x in data)


class Machine:
    """The software modem inside the machine, on the other side of the sound."""

    def __init__(self, line, clock):
        self.line, self.clock = line, clock
        self.up, self.end, self.busy = False, None, False
        self.said = []

    def lift(self):
        self.sp, self.li = pump.Speaker(), pump.Listener()
        self.up = True

    def send(self, fax):
        self.end = Sender(self, self.clock, fax)

    def receive(self):
        self.end = Receiver(self, self.clock, ANY_FAX, "communicator")

    # what a fax end asks of its line
    def frames(self, frames):
        c = self.sp.start("v21", True, lead=37)
        for f in frames:
            c.add_frame(f)
        c.finish()

    def fast(self, mod, short, data):
        c = self.sp.start(mod, False, short and mod.startswith("v17"))
        c.add_data(data)
        c.finish()

    def expect(self, mod, short):
        self.li.expect(mod, short)

    def hangup(self):
        self.up = False

    def step(self):
        if self.up:
            self.line.dte_in(self.sp.read(STEP).astype(">i2").tobytes(), 0)
        out = self.line.take_out()
        for what, v in self.li.write(pump.np.frombuffer(out, ">i2")) if out and self.up else []:
            if what == "frame":
                self.said.append(v)
            if self.end is None:
                continue
            if what in ("frame", "data"):
                getattr(self.end, what)(v)
            elif what == "off" and v != "v21":
                self.end.fast_off()
        if self.up and self.end:
            busy = self.sp.carrier is not None
            if self.busy and not busy:
                self.end.sent()
            self.busy = self.sp.carrier is not None
            self.end.tick()


class FrameTest(unittest.TestCase):
    def test_speeds(self):
        self.assertEqual(dcs_mod(DCS), "v29-9600")
        self.assertEqual(dcs_mod(ANY_FAX), "")
        for mod in ("v17-14400", "v29-7200", "v27-4800", "v27-2400"):
            self.assertEqual(dcs_mod(with_mod(DCS, mod)), mod)
        self.assertFalse(can(ANY_FAX, "v17-14400"))
        self.assertTrue(can(ANY_FAX, "v27-4800"))
        self.assertEqual(with_mod(DCS, "v29-9600"), DCS)


class LineTimeTest(unittest.TestCase):
    def test_short_lines_get_their_time(self):
        eol = "000000000001"
        page = eol + "1011" + eol + "10" * 200 + eol + eol + eol
        page += "0" * (-len(page) % 8)
        data = bytes(int(page[i : i + 8][::-1], 2) for i in range(0, len(page), 8))
        self.assertEqual(stretched(data, "v29-9600", 0), data)
        got = bits(stretched(data, "v29-9600", 20))
        self.assertTrue(got.startswith(eol + "1011" + "0" * 176 + eol + "10" * 200 + eol + eol + eol))


class Said:
    """The voice of a fax end under test: what it says, and it is said at once."""

    def __init__(self):
        self.all = []

    def frames(self, frames):
        self.all.append(frames[-1])

    def fast(self, mod, short, data):
        self.all.append(data)

    def expect(self, mod, short):
        pass

    def hangup(self):
        self.all.append("hangup")


class LostPageTest(unittest.TestCase):
    def setUp(self):
        self.clock, self.out = Clock(), Said()

    def test_a_page_that_did_not_come_is_not_confirmed(self):
        r = Receiver(self.out, self.clock, ANY_FAX, "x")

        def hears(what, *args):
            self.clock.t += 5
            getattr(r, what)(*args)
            r.sent()
            return self.out.all[-1]

        def train():
            hears("frame", DCS)
            r.data(bytes(1800))
            self.assertEqual(hears("fast_off"), CFR)

        train()
        self.assertEqual(hears("frame", MPS), RTN)
        self.assertEqual(r.fax.pages, [])
        train()
        r.data(some_page(1))
        hears("fast_off")
        self.assertEqual(hears("frame", MPS), MCF)
        self.assertEqual(hears("frame", MPS), MCF)  # it did not hear us: not another page
        self.assertEqual(hears("frame", EOP), RTN)  # the second page is missing
        train()
        r.data(some_page(2))
        hears("fast_off")
        self.assertEqual(hears("frame", EOP), MCF)
        self.assertEqual([p.data for p in r.fax.pages], [some_page(1), some_page(2)])

    def test_a_page_that_was_refused_is_sent_again(self):
        s = Sender(self.out, self.clock, Fax([Page(DCS, some_page())]))
        s.frame(ANY_FAX)
        for _ in range(2):
            self.assertEqual(self.out.all[-1], DCS)
            s.sent()
            s.sent()
            s.frame(CFR)
            self.assertEqual(self.out.all[-1], some_page())
            s.sent()
            s.sent()
            self.assertFalse(s.done)
            s.frame(RTN)
        s.sent()
        s.sent()
        s.frame(CFR)
        s.sent()
        s.sent()
        s.frame(MCF)
        self.assertTrue(s.done)

    def test_a_lost_answer_to_the_test_signal(self):
        """It greets and tests again, three times, and does not wait for ever."""
        clock = Clock()
        s = Sender(self.out, clock, Fax([Page(DCS, some_page())]))
        s.frame(ANY_FAX)
        for _ in range(3):
            s.sent()
            s.sent()
            clock.t += 5
            s.tick()
            self.assertEqual(self.out.all[-1], DCS)
            self.assertFalse(s.over)
        s.sent()
        s.sent()
        clock.t += 5
        s.tick()
        self.assertTrue(s.over)


class WhiteLineTest(unittest.TestCase):
    def test_nothing_follows_a_white_line(self):
        eol, white = "000000000001", "01001101100110101"
        page = eol + white + "0001001101" + eol + "1011" + eol
        page += "0" * (-len(page) % 8)
        data = bytes(int(page[i : i + 8][::-1], 2) for i in range(0, len(page), 8))
        self.assertTrue(bits(stretched(data, "v29-9600", 0)).startswith(eol + white + eol + "1011" + eol))


class CallTest(unittest.TestCase):
    def call(self, pages, mod):
        """a dials b; both machines are the software modem, b's a little slower than the wall."""
        clock = Clock()
        a, b = SoundModem("5550001", clock=clock), SoundModem("5550002", clock=clock)
        ma, mb = Machine(a, clock), Machine(b, clock)
        ma.lift()
        fax = Fax([Page(with_mod(DCS, mod), p) for p in pages])
        wire, waits = None, 0
        for i in range(int(200 / 0.02)):
            clock.t += 0.02
            if i == 50:
                a._digits, a._last_digit = "5550002", a.near_s()
                ma.send(fax)
            ma.step()
            if b.ringing_since is not None and b.rings >= 2 and not mb.up:
                mb.lift()
                mb.receive()
            waits += 1
            if waits % 4:  # three quarters of real time
                mb.step()
            for line in (a, b):
                for cmd in line.take_cmds():
                    if " reach " in cmd:
                        line.reached(True)
                        continue
                    wire = wire or Patch(a, b, clock=lambda: int(clock.t * 1e9))
                    wire.command(line, cmd)
            if wire:
                wire.advance()
            else:
                a.tick(0)
            if mb.end and mb.end.over and not b.offhook:
                break
        self.assertEqual((a.faxes(), b.faxes(), a.call, b.call), (0, 0, None, None))
        return mb.end.fax.pages

    def test_a_fax_goes_through(self):
        for mod in ("v29-9600", "v27-4800"):
            with self.subTest(mod):
                (got,) = self.call([some_page()], mod)
                self.assertEqual(got.dcs, with_mod(DCS, mod))
                self.assertIn(bits(some_page()[:4000]), bits(got.data))

    def test_two_pages(self):
        got = self.call([some_page(1), some_page(2)], "v29-9600")
        self.assertEqual(len(got), 2)
        self.assertIn(bits(some_page(2)[:4000]), bits(got[1].data))


class LineTest(unittest.TestCase):
    """The line in the exchange: its socket, its bell, and a printer that wants to call it."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        self.servers = []
        for name in ("phone.sock", "ctl.sock"):
            s = socket.socket(socket.AF_UNIX)
            s.bind(os.path.join(self.dir.name, name))
            s.listen(1)
            s.settimeout(2)
            self.servers.append(s)
            self.addCleanup(s.close)
        cfg = {
            "name": "datarover",
            "station": "datarover",
            "number": "408 555 0184",
            "kind": "sound",
            "socket": os.path.join(self.dir.name, "phone.sock"),
            "bell": {"path": os.path.join(self.dir.name, "ctl.sock"), "port": ":PHONE_RING", "field": "Bell"},
        }
        paths = {"line:datarover": cfg["socket"], "bell:datarover": cfg["bell"]["path"]}
        self.line = exchange.modem_line(cfg, None, lambda name: door.connect(paths[name]))
        self.unit = FakeUnit(dialled="555-0184")
        self.memory = exchange.memory_lines({"station": "printer", "number": self.unit.number})
        self.ex = exchange.Exchange(self.unit, [*self.memory, self.line], lambda station: None)
        self.ex.connect_serials()
        self.machine = self.servers[0].accept()[0]
        self.addCleanup(self.machine.close)
        self.addCleanup(lambda: self.line.conn and self.line.conn.close())
        self.addCleanup(self.line.modem.bell.close)

    def unit_says(self, *events):
        line = self.ex.owner
        for text in events:
            line.modem.line_event(0, text)
        self.ex.pump(line)

    def test_a_fax_from_the_printer(self):
        """The exchange takes it whole, and calls the machine when the printer has hung up."""
        line, delivery = self.memory[2], self.memory[3].modem
        clock = line.modem.clock = Clock()
        self.ex.unit_dialled(0)
        self.assertIs(self.ex.owner, line)
        clock.t += 5
        line.modem.tick(0)
        self.ex.pump(line)
        sent = self.unit.sent
        connect = next(i for i, c in enumerate(sent) if "set answer connect" in c)
        self.assertIn("set answer-after-ms", sent[connect - 1])
        self.assertIn("tone 2100", sent[connect + 1])  # without it the printer never listens
        self.assertIn("tone off", sent[connect + 2])
        self.assertIn(DIS_ECM.hex(), sent[-1])
        at = [int(c.split()[0][3:]) for c in (sent[connect + 1], sent[connect + 2], sent[-1])]
        self.assertGreaterEqual(at[1] - at[0], 2_600_000_000)
        self.assertGreater(at[2], at[1])
        self.unit_says(OFF, "tx on v21 hdlc=1 cts=0", "tx frame " + DCS.hex(), "tx off v21")
        self.unit_says("tx on v29-9600 hdlc=0 cts=0")
        line.modem.unit_data(bytes(1800), 0)
        self.unit_says("tx off v29-9600")
        self.assertTrue(self.unit.sent[-1].endswith("v21 " + CFR.hex()))
        self.unit_says(OFF, "tx on v29-9600 hdlc=0 cts=0")
        line.modem.unit_data(some_page(), 0)
        self.unit_says("tx off v29-9600", "tx on v21 hdlc=1 cts=0", "tx frame " + EOP.hex(), "tx off v21")
        self.assertTrue(self.unit.sent[-1].endswith("v21 " + MCF.hex()))
        self.unit_says(OFF, "tx on v21 hdlc=1 cts=0", "tx frame " + DCN.hex(), "tx off v21")
        self.assertTrue(self.unit.sent[-1].endswith("hangup"))
        self.assertIsNone(self.ex.owner)
        self.assertFalse(line.engaged())
        self.assertEqual([(f.number, f.pages) for f in delivery.outbox], [("408 555 0184", [Page(DCS, some_page())])])
        self.line.modem.inbox.append(delivery.outbox.pop())  # that call is CallTest's
        self.ex.poll_keepers()
        self.ex.poll_keepers()
        keys = self.servers[1].accept()[0]
        self.assertEqual(keys.recv(100), b"1 KEY 0 :PHONE_RING Bell\n2 KEY 1 :PHONE_RING Bell\n")
        self.machine.sendall(bytes(96))  # it lifts the receiver
        self.ex.serial(self.line)
        self.assertEqual(keys.recv(100), b"3 KEY 0 :PHONE_RING Bell\n")
        keys.close()

    def test_a_fax_for_the_printer(self):
        """The memory calls it. It draws the page before it answers: the question comes again, not the page."""
        giver = self.memory[1]
        m = giver.modem
        m.clock = Clock()
        self.ex.up, sent = True, self.unit.sent
        m.take(Fax([Page(DCS, some_page())]))
        self.ex.poll_keepers()
        self.assertIs(self.ex.owner, giver)
        self.assertTrue(sent[-1].endswith("ring 0 cng"))
        self.unit_says("answered in ringback", "tx on v21 hdlc=1 cts=0", "tx frame " + ANY_FAX.hex(), "tx off v21")
        self.assertTrue(sent[-1].endswith("v21 " + DCS.hex()))
        self.unit_says(OFF)
        self.assertTrue(sent[-1].endswith("hs v29-9600 zeros:1800"))
        self.unit_says(OFF.replace("v21", "v29-9600"), "tx on v21 hdlc=1 cts=0", "tx frame " + CFR.hex(), "tx off v21")
        self.assertTrue(sent[-1].endswith(some_page().hex()))
        self.unit_says(OFF.replace("v21", "v29-9600"))
        self.assertTrue(sent[-1].endswith("v21 " + EOP.hex()))
        self.unit_says(OFF)
        m.tick(26 * 10**9)
        self.ex.pump(giver)
        self.assertEqual(sum(c.endswith(EOP.hex()) for c in sent), 2)
        self.unit_says(OFF, "tx on v21 hdlc=1 cts=0", "tx frame " + MCF.hex(), "tx off v21")
        self.assertTrue(sent[-1].endswith("v21 " + DCN.hex()))
        self.unit_says(OFF)
        self.assertTrue(sent[-1].endswith("hangup"))
        self.assertIsNone(self.ex.owner)
        self.assertEqual(m.faxes(), 0)

    def test_a_number_nobody_has_is_busy_and_goes_nowhere(self):
        m = self.line.modem
        self.machine.sendall(bytes(96))
        self.ex.serial(self.line)
        self.assertEqual(m.speaker.tone, "dial")
        m._digits, m._last_digit = "15551234567", -10.0
        self.machine.sendall(bytes(96))
        self.ex.serial(self.line)
        self.assertEqual((m.speaker.tone, self.unit.sent, self.line.patch), ("busy", [], None))

    def test_a_busy_line_is_tried_for_long(self):
        clock = self.line.modem.clock = Clock()
        m = self.line.modem
        m.outbox.append(Fax([Page(DCS, some_page())], number="4085550150"))
        self.memory[0].modem.call = "up"  # somebody else is on the phone
        tries = 0
        while m.outbox:
            tries += 1
            self.ex.poll_keepers()
            self.assertLess(tries, 100)
            clock.t += 51
        self.assertEqual(tries, 20)
        self.assertGreater(clock.t, 900)

    def test_pages_that_arrived_are_not_sent_again(self):
        m = self.line.modem
        m.outbox.append(Fax([Page(DCS, some_page(n)) for n in (1, 2, 3)], number="1"))
        m.call, m.far = "up", Sender(Said(), m.clock, m.outbox[0])
        m.far.at = 2
        m.line_event(0, "hook on")
        self.assertEqual([p.data for p in m.outbox[0].pages], [some_page(3)])

    def test_a_fault_in_the_sound_ends_that_call_only(self):
        """Its line is plugged in again, and the exchange goes on."""

        def broken(*_):
            raise ValueError("no such sound")

        m = self.line.modem
        self.machine.sendall(bytes(96))
        self.ex.serial(self.line)
        m.listener.write = broken
        self.machine.sendall(bytes(96))
        self.ex.serial(self.line)
        self.assertTrue(m.broken)
        self.ex.poll_keepers()
        self.assertEqual((m.broken, m.offhook, self.line.conn), (False, False, None))
        self.line.next_try = 0.0
        self.ex.connect_serials()
        self.assertIsNotNone(self.line.conn)
        self.ex.owner, m.call, m.far = self.line, "up", Receiver(Said(), Clock(), ANY_FAX, "x")
        m.far.data = broken
        m.unit_data(b"x", 0)
        self.ex.pump(self.line)
        self.assertTrue(self.unit.sent[-1].endswith("hangup"))
        self.assertIsNone(self.ex.owner)

    def test_a_sound_line_that_cannot_start_leaves_the_others(self):
        self.assertEqual(exchange.modem_lines([{"name": "x", "kind": "sound"}], None, None), [])

    def test_a_fax_of_the_printer_is_handed_over_without_a_call(self):
        delivery, pages = self.memory[3].modem, [Page(DCS, some_page(n)) for n in (1, 2)]
        delivery.take(Fax(list(pages), b"tsi", tries=2), "408 555 0184")
        self.ex.poll_keepers()
        (fax,) = self.line.modem.inbox
        self.assertEqual((fax.pages, fax.sender, fax.tries), (pages, b"tsi", 0))
        self.assertEqual((delivery.call, delivery.outbox, self.line.patch), (None, [], None))
        self.ex.poll_keepers()
        self.assertIsNotNone(self.line.modem.ringing_since)

    def test_a_full_line_is_offered_the_fax_again(self):
        delivery, m = self.memory[3].modem, self.line.modem
        clock = delivery.clock = Clock()
        m.inbox += [Fax([Page(DCS, b"x")], again=1e12) for _ in range(exchange.BOX)]
        delivery.take(Fax([Page(DCS, some_page())]), "408 555 0184")
        self.ex.poll_keepers()
        self.assertEqual((len(m.inbox), len(delivery.outbox), delivery.outbox[0].busy), (exchange.BOX, 1, 1))
        m.inbox.pop()
        clock.t += 51
        self.ex.poll_keepers()
        self.assertEqual((len(m.inbox), delivery.outbox), (exchange.BOX, []))

    def test_a_fax_for_the_printer_is_handed_to_its_memory(self):
        self.line.modem.outbox.append(Fax([Page(DCS, some_page())], number="5550150"))
        self.ex.poll_keepers()
        (fax,) = self.memory[1].modem.outbox
        self.assertEqual((fax.number, fax.pages), (self.unit.number, [Page(DCS, some_page())]))
        self.assertEqual(self.line.modem.outbox, [])

    def test_a_machine_that_is_gone_ends_its_call(self):
        m = self.line.modem
        self.machine.sendall(bytes(96))
        self.ex.serial(self.line)
        m.call = "up"
        self.machine.close()
        self.ex.serial(self.line)
        self.assertIsNone(m.call)
        self.ex.poll_keepers()
        self.assertIsNone(self.line.conn)


if __name__ == "__main__":
    unittest.main()
