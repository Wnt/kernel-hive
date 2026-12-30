#!/usr/bin/env python3
"""kh-awake: a machine that prints stays awake until the paper is out.

A machine nobody watches is put to sleep after a minute, put back to its start state after an
hour, and restarted by a fleet rollout. This service sees who is printing and holds that machine's
wake lease, /run/streamhost/wake/<station>.lease, which all three respect. It asks no machine anything:

  * the printer hpm477 names the sender of every job it receives, holds or prints (its front end,
    /api/state). The sender and the printer are held.
  * an emulator writes what its guest prints into a file (sources/<station>.json, keeper.py). While
    that file grows, its machine is held.

One lease lasts 90 s, which covers the pauses between two pages. A machine is held for half an hour at
the most; then its printing has to end before it is held again. Only the printer is held to the end
of all its work: a job left in a paused printer would never come out. Faxes are the telephone exchange's
business (scripts/phone/exchange.py holds the same leases).
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import time
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / "serve")]  # python -I leaves it out
import print_senders  # noqa: E402

PRINTER = "hpm477"
POLL_S = 3.0
MOST_S = 1800.0
#: So long without a sign of printing, and the next one is a new printing.
QUIET_S = 60.0
#: Files of a "pages" folder that are looked at.
FILES = 2000
_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")


class Holder:
    """Who is at work, and for how long already."""

    def __init__(self, wake: Path, clock=time.monotonic, log=print):
        self.wake, self.clock, self.log = wake, clock, log
        self.began: dict[str, float] = {}
        self.seen: dict[str, float] = {}

    def at_work(self, stations: set[str]) -> None:
        now = self.clock()
        for station in [s for s, seen in self.seen.items() if now - seen > QUIET_S]:
            self.log(f"{station}: quiet after {self.seen[station] - self.began[station]:.0f} s")
            del self.seen[station], self.began[station]
        for station in sorted(stations):
            if station not in self.began:
                self.began[station] = now
                self.log(f"{station}: prints")
            elif station != PRINTER and self.seen[station] - self.began[station] < MOST_S <= now - self.began[station]:
                self.log(f"{station}: has printed for {MOST_S / 60:.0f} min, not held any more")
            self.seen[station] = now
            if station == PRINTER or now - self.began[station] < MOST_S:
                self.touch(station)

    def touch(self, station: str) -> None:
        try:
            self.wake.mkdir(parents=True, exist_ok=True)
            (self.wake / f"{station}.lease").touch(mode=0o600)
        except OSError as error:
            self.log(f"{station}: {error}")


class Papers:
    """The files the emulators print into. A console's log is not one: it grows for ever."""

    def __init__(self, folder: Path, stations: Path):
        self.files = []
        for path in sorted(folder.glob("*.json")):
            spec = json.loads(path.read_text())
            if spec["cut"] != "log":
                self.files.append((path.name.split(".")[0], stations / spec["file"], spec["cut"] == "pages"))
        self.last: dict[Path, tuple] = {}

    def growing(self) -> set[str]:
        out = set()
        for station, path, folder in self.files:
            state = self.pages(path) if folder else self.size(path)
            before = self.last.get(path)
            self.last[path] = state
            # Less than before, or another file: the machine was put back, and prints nothing.
            if before and state and before[0] == state[0] and state[1] > before[1]:
                out.add(station)
        return out

    @staticmethod
    def size(path: Path) -> tuple | None:
        try:
            seen = os.stat(path, follow_symlinks=False)
        except OSError:
            return None
        return seen.st_ino, seen.st_size

    @staticmethod
    def pages(path: Path) -> tuple | None:
        try:
            names = os.listdir(path)
        except OSError:
            return None
        return 0, len(names[:FILES])


def senders(state, table=None) -> set[str]:
    """The machines with a job in the printer, and the printer, from its front end's /api/state."""
    jobs = state.get("printing") if isinstance(state, dict) else None
    jobs = [job for job in jobs if isinstance(job, dict)] if isinstance(jobs, list) else []
    engine = state.get("engine") if isinstance(state, dict) else None
    if not jobs and not (isinstance(engine, dict) and engine.get("running")):
        return set()
    names = {(table or print_senders.SENDERS).station(job.get("sender")) for job in jobs}
    return {PRINTER} | {name for name in names if name and _STATION.match(name)}


def ask(url: str):
    try:
        with urllib.request.urlopen(url, timeout=2) as answer:
            return json.load(answer)
    except (OSError, ValueError):
        return None  # the printer is off, or starts


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sources", type=Path, default=HERE / "sources")
    parser.add_argument("--stations", type=Path, default=Path("/data/vms/streamhost/stations"))
    parser.add_argument("--wake", type=Path, default=Path("/run/streamhost/wake"))
    parser.add_argument("--printer", default="http://127.0.0.1:31477/api/state")
    options = parser.parse_args()
    papers = Papers(options.sources, options.stations)
    holder = Holder(options.wake, log=lambda text: print(text, flush=True))
    print(f"watching {PRINTER} and {len(papers.files)} emulated printers", flush=True)
    while True:
        holder.at_work(papers.growing() | senders(ask(options.printer)))
        time.sleep(POLL_S)


if __name__ == "__main__":
    main()
