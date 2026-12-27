"""The HotSync cable carries bytes between two machines, and never one visitor's to the next."""

from __future__ import annotations

import contextlib
import json
import os
import socket
import sys
import tempfile
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE / "hotsync"), str(HERE / "serve")]
import cable  # noqa: E402
import idle_reset  # noqa: E402
import joint_reset  # noqa: E402


class Base(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.state = cable.State(tmp.name)
        self.cfg = {
            "rig": True,
            "state_dir": tmp.name,
            "lease_dir": tmp.name,
            "ends": {"palm": {"station": "palmos", "socket": "x"}, "pc": {"station": "palmpc", "socket": "y"}},
        }


class Carrying(Base):
    def setUp(self):
        super().setUp()
        self.leases = 0
        self.guest = {}
        self.who = {"palm": "1:1", "pc": "2:2"}
        self.addCleanup(setattr, cable, "process", cable.process)
        cable.process = lambda _s: self.dialling
        self.it = self.plug()

    def plug(self):
        it = cable.Cable(["palm", "pc"], self.dial, self.lease, self.state)
        self.addCleanup(lambda: [e.sock and e.sock.close() for e in it.ends])
        return it

    def dial(self, name):
        ours, theirs = socket.socketpair()
        self.addCleanup(theirs.close)
        theirs.settimeout(0.2)
        self.guest[name], self.dialling = theirs, self.who[name]
        return ours

    def lease(self):
        self.leases += 1

    def steps(self, n=4):
        for _ in range(n):
            self.it.step(0.01)

    def got(self, name):
        try:
            return self.guest[name].recv(1 << 20)
        except TimeoutError:
            return b""

    def test_both_ways_and_awake(self):
        self.steps()
        self.assertIsNone(self.state.joined())
        self.guest["palm"].sendall(b"\xbe\xef\xed")
        self.steps()
        self.assertEqual(self.got("pc"), b"\xbe\xef\xed")
        self.guest["pc"].sendall(b"memo")
        self.steps()
        self.assertEqual(self.got("palm"), b"memo")
        self.assertEqual(self.state.joined(), "1:1 2:2")
        self.assertEqual(self.leases, 1)

    def test_nothing_passes_a_cut_cable_nor_waits_behind_it(self):
        self.steps()
        self.state.cut()
        self.guest["palm"].sendall(b"old memo")
        self.steps()
        self.state.clear()
        self.steps()
        self.assertEqual(self.got("pc"), b"")

    def test_a_machine_that_began_anew_cuts_it(self):
        self.steps()
        self.guest["palm"].sendall(b"a")
        self.steps()
        self.guest["pc"].close()
        self.who["pc"] = "3:3"
        self.steps()
        self.it.ends[1].next_try = 0
        self.steps()
        self.assertTrue(self.state.is_cut())

    def test_the_cable_itself_may_begin_anew(self):
        self.steps()
        self.guest["palm"].sendall(b"a")
        self.steps()
        self.it = self.plug()
        self.steps()
        self.assertFalse(self.state.is_cut())
        self.who["palm"] = "9:9"
        self.it = self.plug()
        self.steps()
        self.assertTrue(self.state.is_cut())

    def test_what_waits_is_bounded(self):
        self.steps()
        self.guest["palm"].setblocking(False)
        sent = 0
        for _ in range(3000):
            with contextlib.suppress(BlockingIOError):
                sent += self.guest["palm"].send(b"x" * 4096)
            self.it.step(0)
        self.assertLessEqual(len(self.it.ends[1].held), cable.HELD_MAX + cable.CHUNK)
        self.assertLess(sent, 3000 * 4096)


class Resetting(Base):
    def setUp(self):
        super().setUp()
        self.addCleanup(setattr, joint_reset, "WAKE_S", joint_reset.WAKE_S)
        joint_reset.WAKE_S = 0
        self.script = self.dir / "reset.sh"
        self.script.write_text(
            f'cd {self.dir}\nls cut >>cuts && echo "$1 $KH_JOINT" >>resets\n[ "$1" != "$(cat bad 2>/dev/null)" ]\n'
        )

    def reset(self, station):
        return joint_reset.reset(station, str(self.script), self.cfg)

    def resets(self):
        return (self.dir / "resets").read_text().splitlines()

    def test_alone_when_they_never_synced(self):
        self.assertEqual(self.reset("palmpc"), 0)
        self.assertEqual(self.resets(), ["palmpc 1"])
        self.assertFalse(self.state.is_cut())

    def test_together_after_a_sync(self):
        self.state.join("1:1 2:2")
        self.assertEqual(self.reset("palmos"), 0)
        self.assertEqual(self.resets(), ["palmos 1", "palmpc 1"])
        self.assertIsNone(self.state.joined())
        self.assertFalse(self.state.is_cut())

    def test_the_cable_stays_cut_when_one_fails(self):
        self.state.join("1:1 2:2")
        (self.dir / "bad").write_text("palmpc")
        self.assertNotEqual(self.reset("palmos"), 0)
        self.assertTrue(self.state.is_cut())
        (self.dir / "bad").unlink()
        self.assertEqual(self.reset("palmpc"), 0)
        self.assertFalse(self.state.is_cut())

    def test_the_hour_counts_from_the_last_use_of_either(self):
        for name, value in {"WAKE_DIR": self.dir, "CABLE": self.dir / "cable.json"}.items():
            self.addCleanup(setattr, idle_reset, name, getattr(idle_reset, name))
            setattr(idle_reset, name, value)
        (self.dir / "cable.json").write_text(json.dumps(self.cfg))
        it = idle_reset.IdleReset(lambda: {"palmos": None, "palmpc": None}, None, None, lambda _s: False, idle=3600)
        now = time.time()
        it.used("palmos", now - 4000)
        it.used("palmpc", now - 60)
        self.assertEqual(it.due(), ["palmos"])
        self.state.join("1:1 2:2")
        self.assertEqual(it.due(), [])
        os.utime(self.dir / "palmpc.input", (now - 3700, now - 3700))
        self.assertEqual(sorted(it.due()), ["palmos", "palmpc"])


if __name__ == "__main__":
    unittest.main()
