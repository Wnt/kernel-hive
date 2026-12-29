#!/usr/bin/env python3
"""The Nokia 9300's line: pages on a socket in, a fax to the printer's memory out."""

import os
import socket
import sys
import tempfile
import unittest
from functools import partial
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import door  # noqa: E402
import exchange  # noqa: E402
from faxend import dcs_mod  # noqa: E402
from pagemodem import EOL, t4  # noqa: E402
from patch import Patch  # noqa: E402
from test_exchange import FakeUnit  # noqa: E402

WHITE = "010011011" + "00110101"  # 1728 white dots


class Clock:
    t = 1000.0

    def __call__(self):
        return self.t


def bits(data):  # lowest bit first, as on the line
    return "".join(f"{b:08b}"[::-1] for b in data)


def packed(text):
    text += "0" * (-len(text) % 8)
    return bytes(int(text[i : i + 8], 2) for i in range(0, len(text), 8))


def page(lines, fine=1):
    data = b"".join(len(x).to_bytes(2, "little") + x for x in lines)
    return f"PAGE {fine} 0 {len(data)}\n".encode() + data


class PageTest(unittest.TestCase):
    def test_every_line_has_one_eol_whether_it_brought_one_or_not(self):
        out = bits(t4([packed("0000" + EOL + WHITE), packed(WHITE)]))
        self.assertTrue(out.startswith(EOL + WHITE))
        self.assertEqual(out.count(EOL + WHITE), 2)
        self.assertIn(EOL * 6, out)


class LineTest(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.dir.cleanup)
        path = os.path.join(self.dir.name, "fax.sock")
        self.phone = socket.socket(socket.AF_UNIX)
        self.phone.bind(path)
        self.phone.listen(1)
        self.addCleanup(self.phone.close)
        cfg = {"name": "nokia9300", "station": "nokia9300", "number": "", "kind": "pages", "socket": path}
        cfg["defaults"] = {"sender": "Nokia 9300"}
        self.line = exchange.modem_line(cfg, None, lambda name: door.connect(path))
        self.clock = self.line.modem.clock = Clock()
        self.unit = FakeUnit()
        self.memory = exchange.memory_lines({"station": "printer", "number": self.unit.number})
        self.memory[0].modem.clock = self.clock
        self.ex = exchange.Exchange(self.unit, [*self.memory, self.line], lambda station: None)
        self.ex.up = True
        self.ex.connect_serials()
        self.conn = self.phone.accept()[0]
        self.conn.settimeout(2)
        self.addCleanup(self.conn.close)
        self.addCleanup(lambda: self.line.conn and self.line.conn.close())

    def says(self, data):
        while data:
            self.conn.sendall(data[:1000])
            data = data[1000:]
            self.ex.serial(self.line)

    def later(self, seconds):
        self.clock.t += seconds
        self.line.modem.tick(0)
        self.ex.pump(self.line)

    def hears(self):
        return self.conn.recv(100).decode()

    def hand_over(self, *pages):
        self.says(b"DIAL 5550150\n")
        self.later(4)
        self.assertEqual(self.hears(), "CONNECT\n")
        for p in pages:
            self.says(p)
            self.assertEqual(self.hears(), "OK\n")
        self.says(b"END\n")
        self.assertEqual(self.hears(), "OK\n")

    def test_a_fax_for_the_printer(self):
        self.hand_over(page([packed(WHITE)] * 1200))
        fax = self.line.modem.outbox[0]
        self.assertEqual((fax.number, len(fax.pages), dcs_mod(fax.pages[0].dcs)), ("5550150", 1, "v29-9600"))
        self.assertIn(b"0039 aikoN", fax.sender)

    def test_it_goes_to_the_printers_memory(self):
        self.hand_over(page([packed(WHITE)] * 1200))
        sent = self.line.modem.outbox[0]
        kept = []
        self.memory[1].modem.take = kept.append
        with mock.patch.object(exchange, "Patch", partial(Patch, clock=lambda: int(self.clock.t * 1e9))):
            for _ in range(800):
                self.clock.t += 0.1
                self.ex.poll_keepers()
                self.ex.poll_patches()
        self.assertEqual([p.data for f in kept for p in f.pages], [p.data for p in sent.pages])

    def test_two_pages(self):
        self.hand_over(page([packed(WHITE)] * 40), page([packed(WHITE)] * 40, fine=0))
        first, second = self.line.modem.outbox[0].pages
        self.assertEqual((first.dcs[4] & 0x40, second.dcs[4] & 0x40), (0x40, 0))

    def test_a_number_nobody_has(self):
        self.says(b"DIAL 112\n")
        self.assertEqual(self.hears(), "NO CARRIER\n")
        self.says(b"DROP\n")
        self.assertEqual(self.line.modem.outbox, [])

    def test_a_caller_that_hangs_up_sends_nothing(self):
        self.says(b"DIAL 5550150\n")
        self.later(4)
        self.says(page([packed(WHITE)]) + b"DROP\n")
        self.assertEqual((self.line.modem.outbox, self.line.modem.offhook), ([], False))

    def test_a_fax_outlives_the_phone_that_sent_it(self):
        self.hand_over(page([packed(WHITE)]))
        self.conn.close()
        self.ex.serial(self.line)
        self.assertIsNone(self.line.conn)
        self.assertEqual(len(self.line.modem.outbox), 1)

    def test_nonsense_ends_the_connection_only(self):
        self.says(b"PAGE 1 0 99999999\n")
        self.ex.poll_keepers()
        self.assertIsNone(self.line.conn)
        self.assertEqual(self.line.modem.outbox, [])


if __name__ == "__main__":
    unittest.main()
