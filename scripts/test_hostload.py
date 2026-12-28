"""The host's meters (serve/hostload.py), fed with made-up readings: nothing here loads anything."""

from __future__ import annotations

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))

import hostload  # noqa: E402


class Host:
    """A host whose load is set by hand."""

    def __init__(self):
        self.t = 1_000_000.0
        self.cpu, self.io, self.memory, self.wait = 0.0, 0.0, 0.0, 0.0
        self.waited = self.ran = 0.0
        self.totals = dict.fromkeys(hostload.TOTALS, 0)

    def clock(self):
        return self.t

    def read(self):
        machines = {"machines_waited": int(self.waited), "machines_ran": int(self.ran)} if self.wait is not None else {}
        return {
            **{k: int(v) for k, v in self.totals.items()},
            "memory_used": 50.0,
            **dict.fromkeys(hostload.MACHINES),
            **machines,
        }

    def run(self, secs, load, after=lambda: None, step=10):
        for _ in range(int(secs / step)):
            self.t += step
            self.totals["ticks"] += step * 1600
            self.totals["busy"] += step * 1600 * self.cpu / 100
            self.totals["cpu_some"] += step * 1e4 * self.cpu / 2
            self.totals["io_some"] += step * 1e4 * self.io
            self.totals["io_full"] += step * 1e4 * self.io / 2
            self.waited += step * 1e4 * (self.wait or 0)
            self.ran += step * 1e4 * (100 - (self.wait or 0))
            load.sample()
            after()


class TestReading(unittest.TestCase):
    def test_the_kernels_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            proc = Path(tmp)
            (proc / "pressure").mkdir()
            line = "{} avg10=0.00 avg60=0.00 avg300=0.00 total={}\n"
            (proc / "pressure" / "cpu").write_text(line.format("some", 5) + line.format("full", 0))
            for name, a, b in (("io", 7, 6), ("memory", 4, 3)):
                (proc / "pressure" / name).write_text(line.format("some", a) + line.format("full", b))
            (proc / "stat").write_text("cpu  10 1 20 100 30 2 3 4 8 1\ncpu0 1 1 1 1 1 1 1 1 1 1\n")
            (proc / "meminfo").write_text("MemTotal: 1000 kB\nMemFree: 10 kB\nMemAvailable: 250 kB\n")
            got = hostload.read(proc)
        want = {"cpu_some": 5, "io_some": 7, "io_full": 6, "memory_some": 4, "memory_full": 3}
        self.assertEqual(got, {**want, "ticks": 170, "busy": 40, "memory_used": 75.0})

    def test_the_machines_own_groups(self):
        with tempfile.TemporaryDirectory() as tmp:
            root, now = Path(tmp), [0.0]
            machines = hostload.Machines(root, clock=lambda: now[0])

            def put(name, waited, ran):
                group = root / name
                group.mkdir(parents=True, exist_ok=True)
                (group / "cpu.pressure").write_text(f"some avg10=0.00 avg60=0.00 avg300=0.00 total={waited}\n")
                (group / "cpu.stat").write_text(f"usage_usec {ran}\nuser_usec 1\n")

            irix, clone = (
                "system.slice/system-streamhost.slice/streamhost@irix.service",
                "walkin.slice/walkin@1.service",
            )
            put(irix, 5000, 9000)
            self.assertEqual(machines.read(), {"machines_waited": 0, "machines_ran": 0})
            put(irix, 5100, 9300)
            put(clone, 70, 70)
            self.assertEqual(machines.read(), {"machines_waited": 100, "machines_ran": 300})
            put(irix, 10, 20)  # started again
            put(clone, 80, 90)
            (root / "walkin.slice" / "stopping.service").mkdir()
            self.assertEqual(machines.read(), {"machines_waited": 110, "machines_ran": 320})

            # Ten seconds: one at work, one asleep, and one that wants to work but gets no core.
            for name in ("busy", "asleep", "starved"):
                put(f"walkin.slice/{name}.service", 0, 0)
            machines.read()
            now[0] = 10.0
            put("walkin.slice/busy.service", 200_000, 1_000_000)
            put("walkin.slice/asleep.service", 100_000, 90_000)
            put("walkin.slice/starved.service", 9_000_000, 50_000)
            self.assertEqual(machines.read(), {"machines_waited": 9_200_110, "machines_ran": 1_050_320})

    def test_what_the_machines_wait(self):
        def wait(waited, ran, secs=10):
            return hostload._machines_wait(
                dict.fromkeys(hostload.MACHINES, 0), {"machines_waited": waited, "machines_ran": ran}, secs
            )

        self.assertEqual(wait(3e6, 7e6), 30)
        self.assertLess(wait(1000, 0), 1, "all of them stand still")
        self.assertIsNone(wait(-1, 5))


class TestLoad(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = Path(self.tmp.name) / "hostload.db"
        self.host = Host()
        self.load = self.open()

    def open(self):
        return hostload.HostLoad(self.path, reader=self.host.read, clock=self.host.clock)

    def test_shares_are_true_averages(self):
        self.assertIsNone(self.load.now())
        self.host.cpu, self.host.io = 40, 12
        self.host.run(120, self.load)
        got = self.load.now()
        self.assertEqual((got["cpu_used"], got["cpu_some"], got["io_some"], got["io_full"]), (40, 20, 12, 6))
        self.assertIsNone(self.load.ten_minutes())
        self.host.run(500, self.load)
        self.host.cpu = 100
        self.host.run(300, self.load)
        self.assertEqual(self.load.now()["cpu_used"], 100)
        self.assertEqual(self.load.ten_minutes()["cpu_used"], 70)

    def test_the_guard_closes_within_a_minute_and_does_not_flap(self):
        full = hostload.Saturation(self.load, lambda: 40)

        def run(secs, wait):
            self.host.wait = wait
            self.host.run(secs, self.load, full.update)

        run(20, 90)
        self.assertFalse(full.is_full(), "too little is known yet")
        run(600, 5)
        run(10, 100)
        self.assertFalse(full.is_full(), "one bad moment")
        run(20, 5)
        self.assertFalse(full.is_full())
        run(600, 5)
        run(40, 80)
        self.assertTrue(full.is_full())
        run(600, 30)
        self.assertTrue(full.is_full(), "30 is not far enough below 40")
        run(180, 10)
        self.assertTrue(full.is_full(), "not for long enough")
        run(60, 10)
        self.assertFalse(full.is_full())
        run(600, 30)
        self.assertFalse(full.is_full())
        run(60, 90)
        self.assertTrue(full.is_full())
        self.host.t += 90
        full.update()
        self.assertFalse(full.is_full(), "old readings say nothing about now")

    def test_a_host_whose_machines_have_no_group(self):
        self.host.wait = None
        full = hostload.Saturation(self.load, lambda: 40)
        self.host.cpu = 100
        self.host.run(600, self.load, full.update)
        self.assertFalse(full.is_full())
        self.assertIsNone(self.load.now()["machines_wait"])

    def test_readings_from_before_the_machines_had_a_column(self):
        self.host.run(600, self.load)
        for column in hostload.MACHINES:
            self.load._db.execute(f"ALTER TABLE load DROP COLUMN {column}")
        self.load._db.commit()
        self.load = self.open()
        self.host.wait = 20
        self.assertIsNone(self.load.now()["machines_wait"])
        self.host.run(120, self.load)
        self.assertEqual(self.load.now()["machines_wait"], 20)
        self.assertIsNone(self.load.history(1)["points"][0]["machines_wait"])

    def test_the_ten_minutes_go_on_across_a_restart_of_the_server(self):
        self.host.cpu = 95
        self.host.run(1200, self.load)
        self.load = self.open()
        self.host.run(20, self.load)
        self.assertAlmostEqual(self.load.ten_minutes()["cpu_used"], 95, places=1)

    def test_history(self):
        self.host.io = 10
        self.host.run(6 * 3600, self.load, step=30)
        self.host.t += 3600  # the server was down
        self.host.io = 30
        self.host.run(3600, self.load, step=30)
        for hours in (1, 6, 12, 24, 48):
            got = self.load.history(hours)
            self.assertLessEqual(len(got["points"]), hostload.POINTS)
            self.assertEqual(got["to"] - got["from"], hours * 3600)
            times = [p["t"] for p in got["points"]]
            self.assertEqual(times, sorted(times))
        self.assertEqual({p["io_some"] for p in self.load.history(1)["points"]}, {30})
        day = self.load.history(24)["points"]
        gaps = [b["t"] - a["t"] for a, b in zip(day, day[1:], strict=False)]
        self.assertGreater(max(gaps), 3000)
        self.assertEqual({p["io_some"] for p in day}, {10, 30})

    def test_two_days_are_kept(self):
        self.host.run(60 * 3600, self.load, step=60)
        oldest = self.load._db.execute("SELECT min(ts), count(*) FROM load").fetchone()
        self.assertGreaterEqual(oldest[0], self.host.t - hostload.KEEP_SECS)
        self.assertLess(oldest[1], 49 * 60 + 2)

    def test_a_restart_of_the_host_is_a_gap(self):
        self.host.cpu = 50
        self.host.run(900, self.load)
        self.host.totals = dict.fromkeys(hostload.TOTALS, 0)
        self.host.run(20, self.load)
        self.assertIsNone(self.load.ten_minutes())
        self.host.run(600, self.load)
        self.assertEqual(self.load.ten_minutes()["cpu_used"], 50)


if __name__ == "__main__":
    unittest.main()
