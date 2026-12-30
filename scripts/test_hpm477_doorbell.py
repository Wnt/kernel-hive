"""What wakes the paused printer (streamhost/stations/hpm477/doorbell.py)."""

from __future__ import annotations

import os
import socket
import struct
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "streamhost" / "stations" / "hpm477"))

import doorbell  # noqa: E402

UNIT, PC = socket.inet_aton("10.99.0.50"), socket.inet_aton("10.99.0.77")
MAC, PC_MAC = b"\2\0\0\0\0\1", b"\2\0\0\0\0\2"


def arp(target: bytes, op: int = 1) -> bytes:
    return b"\xff" * 6 + PC_MAC + struct.pack("!HHHBBH", 0x0806, 1, 0x0800, 6, 4, op) + PC_MAC + PC + bytes(6) + target


def tcp(to: bytes, port: int, data: bytes = b"") -> bytes:
    ip = struct.pack("!BBHHHBBH", 0x45, 0, 40 + len(data), 0, 0, 64, 6, 0) + PC + to
    return MAC + PC_MAC + b"\x08\x00" + ip + struct.pack("!HHIIBBHHH", 999, port, 0, 0, 0x50, 2, 0, 0, 0) + data


class Kind(unittest.TestCase):
    def kind(self, frame: bytes, iface: str = "up0"):
        return doorbell.kind(frame, iface, "up0", UNIT, 31477)

    def test_what_comes_from_outside(self):
        self.assertEqual(self.kind(tcp(UNIT, 9100)), "packet")
        self.assertIsNone(self.kind(tcp(PC, 9100)))
        self.assertIsNone(self.kind(tcp(UNIT, 9100), "tap0"))
        self.assertEqual(self.kind(arp(UNIT)), "arp")
        self.assertIsNone(self.kind(arp(PC)))
        self.assertIsNone(self.kind(arp(UNIT, op=2)))
        self.assertIsNone(self.kind(b""))

    def test_the_front_end_rings_for_a_post_only(self):
        here = socket.inet_aton("127.0.0.1")
        self.assertEqual(self.kind(tcp(here, 31477, b"POST /api/key HTTP/1.1"), "lo"), "post")
        self.assertIsNone(self.kind(tcp(here, 31477, b"GET /api/state HTTP/1.1"), "lo"))
        self.assertIsNone(self.kind(tcp(here, 80, b"POST / HTTP/1.1"), "lo"))
        self.assertIsNone(self.kind(tcp(here, 31477), "lo"))

    def test_the_arp_answer_names_the_printer(self):
        a = doorbell.arp_answer(arp(UNIT), MAC, UNIT)
        self.assertEqual((a[:6], a[6:12], a[20:22]), (PC_MAC, MAC, b"\0\2"))
        self.assertEqual((a[22:28], a[28:32], a[32:38], a[38:42]), (MAC, UNIT, PC_MAC, PC))


class Ring(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.lease = Path(folder.name) / "wake" / "p.lease"
        self.now, self.status, self.asked, self.said = 1000.0, "paused", [], []
        self.bell = doorbell.Bell(
            self.lease, self.ask, clock=lambda: self.now, wall=lambda: self.now, log=self.said.append
        )

    def ask(self, command: str):
        self.asked.append(command)
        if self.status == "gone":
            raise OSError("no socket")
        if command == "cont":
            self.status = "running"
        return [{"status": self.status}]

    def someone_touches(self, when: float):
        self.lease.parent.mkdir(exist_ok=True)
        self.lease.touch()
        os.utime(self.lease, (when, when))

    def test_a_packet_wakes_it_and_holds_the_lease(self):
        self.bell.ring("a packet")
        self.assertEqual(self.status, "running")
        self.assertTrue(self.lease.exists())

    def test_a_running_printer_is_left_alone(self):
        self.status = "running"
        self.bell.ring("a packet")
        self.assertNotIn("cont", self.asked)

    def test_a_pause_that_crosses_the_first_packet_is_undone(self):
        self.status = "running"
        self.bell.ring("a packet")
        self.status = "paused"
        self.now += 1.5
        self.bell.ring("a packet")
        self.assertEqual(self.status, "running")

    def test_a_long_job_is_not_a_long_questioning(self):
        for _ in range(60_000):
            self.bell.ring("a packet")
            self.now += 0.001
        self.assertLess(len(self.asked), 20)

    def test_somebody_elses_lease_wakes_it(self):
        self.bell.look_at_lease()
        self.assertEqual(self.asked, [])
        self.someone_touches(self.now)
        self.bell.look_at_lease()
        self.assertEqual(self.status, "running")

    def test_an_old_lease_does_not(self):
        self.someone_touches(self.now - 100)
        self.bell.look_at_lease()
        self.assertEqual(self.status, "paused")

    def test_a_wake_up_that_failed_is_tried_again(self):
        self.someone_touches(self.now)
        self.status = "gone"
        self.bell.look_at_lease()
        self.status = "paused"
        self.now += 1.1
        self.bell.look_at_lease()
        self.assertEqual(self.status, "running")


if __name__ == "__main__":
    unittest.main()
