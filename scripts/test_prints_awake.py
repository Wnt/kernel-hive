"""A machine that prints stays awake, and not for ever (scripts/prints/awake.py)."""

from __future__ import annotations

import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts" / "prints"))

import awake  # noqa: E402

TABLE = types.SimpleNamespace(station={"10.99.0.12": "nt4", "10.99.0.13": "../x"}.get)


class Folder(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)


class Hold(Folder):
    def setUp(self):
        super().setUp()
        self.now, self.said = 0.0, []
        self.holder = awake.Holder(self.root / "wake", clock=lambda: self.now, log=self.said.append)

    def held(self) -> bool:
        """Whether this round touched the lease."""
        lease = self.root / "wake" / "nt4.lease"
        fresh = lease.exists()
        lease.unlink(missing_ok=True)
        return fresh

    def pass_(self, seconds: float, prints: bool) -> list[float]:
        """The moments of the lease in so much time."""
        out, until = [], self.now + seconds
        while self.now < until:
            self.holder.at_work({"nt4"} if prints else set())
            if self.held():
                out.append(self.now)
            self.now += awake.POLL_S
        return out

    def test_a_printing_machine_is_held_all_the_time(self):
        self.assertEqual(len(self.pass_(600, True)), 200)
        self.assertEqual(self.pass_(600, False), [])

    def test_a_job_that_hangs_holds_it_for_half_an_hour_and_never_again(self):
        self.assertLess(self.pass_(86_400, True)[-1], awake.MOST_S)
        self.assertEqual(sum("not held any more" in line for line in self.said), 1)

    def test_the_printer_is_held_to_the_end_of_its_work(self):
        for _ in range(3000):
            self.holder.at_work({awake.PRINTER})
            self.now += awake.POLL_S
        lease = self.root / "wake" / f"{awake.PRINTER}.lease"
        lease.unlink()
        self.holder.at_work({awake.PRINTER})
        self.assertTrue(lease.exists())
        self.assertFalse(any("not held any more" in line for line in self.said))

    def test_the_next_job_holds_it_again(self):
        self.pass_(2 * awake.MOST_S, True)
        self.pass_(awake.QUIET_S + 10, False)
        self.assertEqual(len(self.pass_(300, True)), 100)

    def test_the_lease_is_fresh_even_if_it_was_there(self):
        lease = self.root / "wake" / "nt4.lease"
        lease.parent.mkdir()
        lease.touch()
        os.utime(lease, (1, 1))
        self.holder.at_work({"nt4"})
        self.assertGreater(lease.stat().st_mtime, 1e9)


class Files(Folder):
    def papers(self, **specs) -> awake.Papers:
        (self.root / "sources").mkdir()
        for name, spec in specs.items():
            (self.root / "sources" / f"{name.replace('_', '.')}.json").write_text(json.dumps(spec))
        return awake.Papers(self.root / "sources", self.root)

    def test_only_a_file_that_grows_counts(self):
        papers = self.papers(
            vax_lp={"file": "lp", "cut": "idle"}, vax={"file": "tty", "cut": "log"}, perq={"file": "p", "cut": "pages"}
        )
        self.assertEqual(papers.growing(), set())
        lp, tty = self.root / "lp", self.root / "tty"
        lp.write_text("old paper")
        tty.write_text("a")
        (self.root / "p").mkdir()
        self.assertEqual(papers.growing(), set())  # they were there before we looked
        tty.write_text("ab")
        self.assertEqual(papers.growing(), set())
        lp.write_text("old paper and new")
        self.assertEqual(papers.growing(), {"vax"})
        self.assertEqual(papers.growing(), set())
        (self.root / "p" / "1.png").touch()
        self.assertEqual(papers.growing(), {"perq"})
        lp.write_text("")  # put back
        self.assertEqual(papers.growing(), set())

    def test_the_museums_own_sources_can_be_read(self):
        papers = awake.Papers(awake.HERE / "sources", self.root)
        self.assertIn("cdc6600", [station for station, *_ in papers.files])
        self.assertEqual(papers.growing(), set())


class Printer(unittest.TestCase):
    def test_the_sender_and_the_printer_are_at_work(self):
        state = {"printing": [{"id": 1, "state": "receiving", "sender": "10.99.0.12"}], "engine": {"running": False}}
        self.assertEqual(awake.senders(state, TABLE), {"nt4", "hpm477"})

    def test_a_printer_that_prints_a_fax_is_at_work_alone(self):
        self.assertEqual(awake.senders({"printing": [], "engine": {"running": True}}, TABLE), {"hpm477"})

    def test_nothing_strange_becomes_a_file_name(self):
        state = {"printing": [{"sender": "10.99.0.13"}, {"sender": None}, 7]}
        self.assertEqual(awake.senders(state, TABLE), {"hpm477"})

    def test_a_printer_that_rests_or_is_off_holds_nobody(self):
        for state in ({"printing": [], "engine": {"running": False}}, None, [], {"printing": 3}):
            self.assertEqual(awake.senders(state, TABLE), set())


if __name__ == "__main__":
    unittest.main()
