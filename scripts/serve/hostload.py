"""How long the host's work waits for CPU, disk and memory: now, and over two days.

The numbers are the kernel's own pressure stall information (/proc/pressure), which
is also what Proxmox draws: `some` is the share of time in which at least one task
stood waiting for the resource, `full` the share in which nothing else ran either.
Beside them, how much CPU and memory is in use. All of it is world-readable in
/proc, so the web server needs no rights it did not have.

Both kinds of number are kept as the kernel's running totals and turned into a share
only between two readings, so a chart point is the true average of its interval and
not a sample of an average. One reading a minute is stored (HOSTLOAD_DB), 48 hours.

`machines_wait` is about the machines alone, from the control group each runs in: of the
time they wanted a core, the share they stood waiting for one. At 30 % they get 70 % of
the speed they ask for. Only machines at work count: a sleeping one wakes for some
microseconds at a time and waits about as long for each, and with nearly two hundred of
them that was four fifths of all the waiting while the machines in use hardly waited.

`Saturation` answers the load guard's question from that: did the machines wait too much
over the last minute? How busy the CPU is does not tell it: a build that takes every idle
core fills the host too, and the pressure of the whole host counts the build's own waits.
"""

from __future__ import annotations

import sqlite3
import sys
import threading
import time
from collections import deque
from pathlib import Path

SAMPLE_SECS = 10
STORE_SECS = 60
KEEP_SECS = 49 * 3600
WINDOW_SECS = 600
#: The guard closes on a minute at its limit, and opens again once every minute of the
#: last three was under this share of it: a machine that has just been let in must not shut the door for the next.
GUARD_SECS = 60
RELEASE_SECS = 180
RELEASE_SHARE = 0.6
#: Less than this is not a minute yet; a reading older than this says nothing about now.
GUARD_KNOWN_SECS = 30
#: A gap in the readings longer than this is drawn as a gap.
MAX_GAP_SECS = 300
POINTS = 240

#: Running totals: microseconds of waiting, and clock ticks.
TOTALS = ("cpu_some", "io_some", "io_full", "memory_some", "memory_full", "busy", "ticks")
#: Totals of the machines alone, microseconds; None for readings from before they were kept.
MACHINES = ("machines_waited", "machines_ran")
MACHINE_GROUPS = ("system.slice/system-streamhost.slice/*.service", "walkin.slice/*.service")
#: Machines that hardly run say nothing about a crowd: below this much of one core, all together.
MACHINES_IDLE = 0.05
#: A machine is at work when it ran for this share of a core since the last reading, or when it
#: stood waiting for this share of the time: one that gets no core at all must not look asleep.
AT_WORK_RAN = 0.03
AT_WORK_WAITED = 0.3
LEVELS = ("memory_used",)  # percent, as it was at the reading
PRESSURES = TOTALS[:5]
COLUMNS = ("ts", *TOTALS, *LEVELS, *MACHINES)


def _stalled(path: Path) -> dict:
    """The running totals of one of the kernel's pressure files, by kind."""
    rows = (line.split() for line in path.read_text().splitlines())
    return {kind: int(dict(f.split("=") for f in fields)["total"]) for kind, *fields in rows}


def read(proc: Path = Path("/proc")) -> dict:
    out: dict = {}
    for name in ("cpu", "io", "memory"):
        for kind, total in _stalled(proc / "pressure" / name).items():
            if f"{name}_{kind}" in PRESSURES:
                out[f"{name}_{kind}"] = total
    # user nice system idle iowait irq softirq steal; guest time is inside user.
    ticks = [int(n) for n in (proc / "stat").read_text().split("\n", 1)[0].split()[1:9]]
    out["ticks"] = sum(ticks)
    out["busy"] = out["ticks"] - ticks[3] - ticks[4]
    memory = dict(line.split(":", 1) for line in (proc / "meminfo").read_text().splitlines())
    total, free = (int(memory[k].split()[0]) for k in ("MemTotal", "MemAvailable"))
    out["memory_used"] = 100.0 * (total - free) / total
    return out


class Machines:
    """The machines' running totals, summed. A machine that was started again begins at zero,
    so what is added is each one's own step since the last reading, if it was at work then."""

    def __init__(self, cgroup: Path = Path("/sys/fs/cgroup"), clock=time.monotonic):
        self._cgroup = cgroup
        self._clock = clock
        self._at = clock()
        self._last: dict[Path, tuple[int, int]] = {}
        self._waited = self._ran = 0

    def read(self) -> dict:
        now, at = {}, self._clock()
        micros, self._at = (at - self._at) * 1e6, at
        for group in (g for pattern in MACHINE_GROUPS for g in self._cgroup.glob(pattern)):
            try:
                ran = int((group / "cpu.stat").read_text().split(None, 2)[1])
                now[group] = (_stalled(group / "cpu.pressure")["some"], ran)
            except (OSError, ValueError, KeyError, IndexError):
                continue  # it has just gone
        for group, (waited, ran) in now.items():
            was = self._last.get(group)
            if not was or waited < was[0] or ran < was[1]:
                continue
            waited, ran = waited - was[0], ran - was[1]
            if ran >= AT_WORK_RAN * micros or waited >= AT_WORK_WAITED * micros:
                self._waited += waited
                self._ran += ran
        self._last = now
        return dict(zip(MACHINES, (self._waited, self._ran), strict=True))


def _machines_wait(a: dict, b: dict, secs: float) -> float | None:
    steps = [b[k] - a[k] if a.get(k) is not None and b.get(k) is not None else -1 for k in MACHINES]
    if min(steps) < 0:
        return None  # not kept then, or this server began again in between
    return 100.0 * steps[0] / max(sum(steps), MACHINES_IDLE * secs * 1e6)


def between(a: dict, b: dict) -> dict | None:
    """The shares, in percent, over the time from reading `a` to reading `b`."""
    secs, ticks = b["ts"] - a["ts"], b["ticks"] - a["ticks"]
    if secs <= 0 or ticks <= 0 or any(b[k] < a[k] for k in TOTALS):
        return None  # the host was restarted in between
    out = {k: min(100.0, (b[k] - a[k]) / (secs * 1e4)) for k in PRESSURES}
    out["cpu_used"] = 100.0 * (b["busy"] - a["busy"]) / ticks
    out["memory_used"] = b["memory_used"]
    out["machines_wait"] = _machines_wait(a, b, secs)
    return {k: v if v is None else round(v, 2) for k, v in out.items()}


class HostLoad:
    def __init__(self, path: Path | None, reader=None, clock=time.time):
        machines = Machines()
        self._read = reader or (lambda: {**read(), **machines.read()})
        self.clock = clock
        self._lock = threading.Lock()
        self._recent: deque = deque()
        self._stored = 0.0
        self._db = None
        if path is None:
            return
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.execute("PRAGMA journal_mode=WAL")
        columns = ", ".join(f"{c} REAL{'' if c in MACHINES else ' NOT NULL'}" for c in COLUMNS[1:])
        self._db.execute(f"CREATE TABLE IF NOT EXISTS load(ts REAL PRIMARY KEY, {columns})")
        have = {row[1] for row in self._db.execute("PRAGMA table_info(load)")}
        for column in MACHINES:
            if column not in have:
                self._db.execute(f"ALTER TABLE load ADD COLUMN {column} REAL")
        self._db.commit()
        # The guard's ten minutes go on across a restart of this server.
        self._recent.extend(self._rows(clock() - WINDOW_SECS - STORE_SECS))

    def _rows(self, since: float) -> list[dict]:
        if self._db is None:
            return [r for r in self._recent if r["ts"] >= since]
        got = self._db.execute(f"SELECT {', '.join(COLUMNS)} FROM load WHERE ts >= ? ORDER BY ts", (since,))
        return [dict(zip(COLUMNS, row, strict=True)) for row in got]

    def sample(self) -> None:
        row = {"ts": self.clock(), **self._read()}
        with self._lock:
            # A clock set back must not leave readings from the future in front.
            while self._recent and self._recent[-1]["ts"] >= row["ts"]:
                self._recent.pop()
            self._recent.append(row)
            # One reading from before the window is what the window is measured from.
            while len(self._recent) > 2 and self._recent[1]["ts"] <= row["ts"] - WINDOW_SECS:
                self._recent.popleft()
            if self._db is not None and not 0 <= row["ts"] - self._stored < STORE_SECS:
                self._stored = row["ts"]
                marks = ", ".join("?" * len(COLUMNS))
                self._db.execute(f"INSERT OR REPLACE INTO load VALUES({marks})", [row[c] for c in COLUMNS])
                self._db.execute("DELETE FROM load WHERE ts < ?", (row["ts"] - KEEP_SECS,))
                self._db.commit()

    def now(self) -> dict | None:
        """The last minute."""
        return self._share(60)

    def waiting(self) -> float | None:
        """How much the machines waited for a core over the last minute, percent; None while it is not known."""
        with self._lock:
            if len(self._recent) < 2 or self.clock() - self._recent[-1]["ts"] > GUARD_SECS:
                return None
            if self._recent[-1]["ts"] - self._recent[0]["ts"] < GUARD_KNOWN_SECS - 1:
                return None
        share = self._share(GUARD_SECS)
        return share and share["machines_wait"]

    def ten_minutes(self) -> dict | None:
        """The last ten minutes, or None while they are not all known."""
        with self._lock:
            if not self._recent or self.clock() - self._recent[-1]["ts"] > MAX_GAP_SECS:
                return None
            if self._recent[-1]["ts"] - self._recent[0]["ts"] < WINDOW_SECS - 1:
                return None
        return self._share(WINDOW_SECS)

    def _share(self, secs: float) -> dict | None:
        with self._lock:
            if len(self._recent) < 2:
                return None
            last = self._recent[-1]
            first = next((r for r in reversed(self._recent) if last["ts"] - r["ts"] >= secs - 1), self._recent[0])
            return between(first, last)

    def history(self, hours: int) -> dict:
        """At most POINTS intervals of equal length, oldest first; an interval the
        server was not there to read is missing."""
        now = self.clock()
        step = max(STORE_SECS, hours * 3600 / POINTS)
        start = now - hours * 3600
        with self._lock:
            rows = self._rows(start - step)
        points, first = [], None
        for row in rows:
            if first is not None and row["ts"] - first["ts"] > max(MAX_GAP_SECS, 2 * step):
                first = None
            if first is None:
                first = row
            elif row["ts"] - first["ts"] >= step - 5:
                share = between(first, row)
                if share and row["ts"] > start:
                    points.append({"t": round(row["ts"]), **share})
                first = row
        return {"hours": hours, "stepSeconds": round(step), "from": round(start), "to": round(now), "points": points}


class Saturation:
    """The load guard's answer: whether the host has no core left for another machine."""

    def __init__(self, load: HostLoad, limit):
        self._load = load
        self._limit = limit
        self._full = False
        self._pressed = 0.0  # when a minute was last over the share that opens it

    def update(self) -> None:
        wait, limit, now = self._load.waiting(), self._limit(), self._load.clock()
        if wait is None:
            self._full = False
        elif wait >= limit:
            self._full, self._pressed = True, now
        elif wait >= limit * RELEASE_SHARE:
            self._pressed = now
        elif not 0 <= now - self._pressed < RELEASE_SECS:
            self._full = False

    def is_full(self) -> bool:
        return self._full


def run(load: HostLoad, after) -> None:
    """Reads for as long as the server runs; `after` is called after each reading."""

    def loop():
        failed = ""
        while True:
            try:
                load.sample()
                after()
                failed = ""
            except Exception as exc:  # noqa: BLE001 - the meter must not stop at one bad reading
                if failed != type(exc).__name__:
                    failed = type(exc).__name__
                    sys.stderr.write(f"[serve] host load unread: {failed}: {exc}\n")
            time.sleep(SAMPLE_SECS)

    threading.Thread(target=loop, daemon=True, name="host-load").start()
