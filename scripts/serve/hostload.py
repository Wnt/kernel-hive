"""How long the host's work waits for CPU, disk and memory: now, and over two days.

The numbers are the kernel's own pressure stall information (/proc/pressure), which
is also what Proxmox draws: `some` is the share of time in which at least one task
stood waiting for the resource, `full` the share in which nothing else ran either.
Beside them, how much CPU and memory is in use. All of it is world-readable in
/proc, so the web server needs no rights it did not have.

Both kinds of number are kept as the kernel's running totals and turned into a share
only between two readings, so a chart point is the true average of its interval and
not a sample of an average. One reading a minute is stored (HOSTLOAD_DB), 48 hours.

`Saturation` answers the load guard's question from the same readings: has the CPU
been busy for ten minutes on average? It is false until ten minutes are known.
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
#: The guard lets new machines in again this far below its limit, so it does not flap.
RELEASE_POINTS = 10
#: A gap in the readings longer than this is drawn as a gap.
MAX_GAP_SECS = 300
POINTS = 240

#: Running totals: microseconds of waiting, and clock ticks.
TOTALS = ("cpu_some", "io_some", "io_full", "memory_some", "memory_full", "busy", "ticks")
LEVELS = ("memory_used",)  # percent, as it was at the reading
PRESSURES = TOTALS[:5]
COLUMNS = ("ts", *TOTALS, *LEVELS)


def read(proc: Path = Path("/proc")) -> dict:
    out: dict = {}
    for name in ("cpu", "io", "memory"):
        for line in (proc / "pressure" / name).read_text().splitlines():
            kind, *fields = line.split()
            key = f"{name}_{kind}"
            if key in PRESSURES:
                out[key] = int(dict(f.split("=") for f in fields)["total"])
    # user nice system idle iowait irq softirq steal; guest time is inside user.
    ticks = [int(n) for n in (proc / "stat").read_text().split("\n", 1)[0].split()[1:9]]
    out["ticks"] = sum(ticks)
    out["busy"] = out["ticks"] - ticks[3] - ticks[4]
    memory = dict(line.split(":", 1) for line in (proc / "meminfo").read_text().splitlines())
    total, free = (int(memory[k].split()[0]) for k in ("MemTotal", "MemAvailable"))
    out["memory_used"] = 100.0 * (total - free) / total
    return out


def between(a: dict, b: dict) -> dict | None:
    """The shares, in percent, over the time from reading `a` to reading `b`."""
    secs, ticks = b["ts"] - a["ts"], b["ticks"] - a["ticks"]
    if secs <= 0 or ticks <= 0 or any(b[k] < a[k] for k in TOTALS):
        return None  # the host was restarted in between
    out = {k: min(100.0, (b[k] - a[k]) / (secs * 1e4)) for k in PRESSURES}
    out["cpu_used"] = 100.0 * (b["busy"] - a["busy"]) / ticks
    out["memory_used"] = b["memory_used"]
    return {k: round(v, 2) for k, v in out.items()}


class HostLoad:
    def __init__(self, path: Path | None, reader=read, clock=time.time):
        self._read = reader
        self._clock = clock
        self._lock = threading.Lock()
        self._recent: deque = deque()
        self._stored = 0.0
        self._db = None
        if path is None:
            return
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.execute("PRAGMA journal_mode=WAL")
        columns = ", ".join(f"{c} REAL NOT NULL" for c in COLUMNS[1:])
        self._db.execute(f"CREATE TABLE IF NOT EXISTS load(ts REAL PRIMARY KEY, {columns})")
        self._db.commit()
        # The guard's ten minutes go on across a restart of this server.
        self._recent.extend(self._rows(clock() - WINDOW_SECS - STORE_SECS))

    def _rows(self, since: float) -> list[dict]:
        if self._db is None:
            return [r for r in self._recent if r["ts"] >= since]
        got = self._db.execute(f"SELECT {', '.join(COLUMNS)} FROM load WHERE ts >= ? ORDER BY ts", (since,))
        return [dict(zip(COLUMNS, row, strict=True)) for row in got]

    def sample(self) -> None:
        row = {"ts": self._clock(), **self._read()}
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

    def ten_minutes(self) -> dict | None:
        """The last ten minutes, or None while they are not all known."""
        with self._lock:
            if not self._recent or self._clock() - self._recent[-1]["ts"] > MAX_GAP_SECS:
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
        now = self._clock()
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
    """The load guard's answer: whether the CPU has no room for another machine."""

    def __init__(self, load: HostLoad, limit):
        self._load = load
        self._limit = limit
        self._full = False

    def update(self) -> None:
        share = self._load.ten_minutes()
        if share is None:
            self._full = False
            return
        limit = self._limit()
        self._full = share["cpu_used"] >= (limit - RELEASE_POINTS if self._full else limit)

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
