#!/usr/bin/env python3
"""kh-prints: turns what the machines send their printers into printouts for the 3D hall.

An emulator writes what its guest prints into a file of the station's own directory. For
every `sources/<station>.json` this service watches such a file and lays finished printouts
in /run/kh-prints/<station>/, where scripts/serve/station_prints.py finds them. Nothing here
talks to a machine, so a mistake here cannot disturb one. A source says:

    file      path below the stations' directory
    cut       "idle": a printout ends when nothing has come for `idle` seconds
              "pages": `file` is a folder, and every new *.png in it a page. It is laid out at once,
              and one that comes within `idle` seconds of it is the same printout's next page
              "jobs": it ends with the page JES2 prints after a job, whose name it gets (jobs.py)
              "log": a console's paper, one text that grows; the last `lines` lines of it
    ends      "idle" only: a pattern that stands at the end of every printout; before it has come,
              no pause is an end
    longest   "idle" only: a printout ends after so many seconds, 300 if nothing is said
    as        "text", or the name of a module in as_pages/ whose pages(data) gives PNG files. If it has
              unfinished(data), an "idle" printout does not end while that says yes
    name      up to eight capitals, the second half of a printout's id
    code      how the file is written, "latin-1" if nothing is said. Printouts are UTF-8
    drop      "log" only: a pattern for lines that are not the machine's own
    carriage  true when the first column of a line moves the paper and is not printed
    skip      "jobs" only: kinds of job that are not a visitor's, such as "STC"

A machine with a second printer has a second file, `sources/<station>.<printer>.json`.

A file that shrank or was made anew means the machine was reset: its paper is taken away,
as one visitor's letters are not the next one's business.
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import re
import shutil
import stat
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))  # python -I leaves it out
import jobs  # noqa: E402

HERE = Path(__file__).resolve().parent
POLL_S = 0.4
KEPT = 10
MOST = 4_000_000  # bytes of one printout
#: A console's paper is written anew at most so often, and holds so many lines.
LOG_S, LOG_LINES = 1.0, 200
#: Longest that a printout may still be coming, where the source says nothing.
LONGEST_S = 300
#: Files of a "pages" folder that are looked at.
FILES = 2000
_LINE = re.compile(r"[^\n\f]+")
#: Signs that cannot be printed; what is left are Latin, Greek and Cyrillic letters, and symbols.
_NOT_PAPER = re.compile(r"[^\n\f\x20-\x7e\xa0-\xff\u0370-\u0482\u048a-\u052f\u2010-\u2027\u2030-\u205e\u2070-\u2bff]")


def clean(raw: bytes, code: str = "latin-1") -> str:
    """Text without bells and nulls. What a return brings to the same line lies over it."""
    text = raw.decode(code, "ignore").expandtabs(8)
    return _NOT_PAPER.sub("", _LINE.sub(overstruck, text) if "\r" in text else text)


def overstruck(line: re.Match) -> str:
    """A line printed over: twice the same is one, and an underline goes under what is there."""
    first, *over = line[0].split("\r")
    row = list(first)
    for text in over:
        for i, sign in enumerate(text[: len(row)]):
            if sign != " " and (sign != "_" or row[i] == " "):
                row[i] = sign
        row.extend(text[len(row) :])
    return "".join(row)


def carried(text: str) -> str:
    """Lines whose first column moved the paper: 1 to a new page, 0 and - past one line and two."""
    before = {"1": "\f", "0": "\n", "-": "\n\n"}
    return "\n".join(before.get(line[:1], "") + line[1:] for line in text.split("\n"))


class Source:
    def __init__(self, station: str, spec: dict, stations: Path, out: Path):
        self.station, self.out = station, out / station
        self.file = stations / spec["file"]
        self.cut, self.kind, self.name = spec["cut"], spec.get("as", "text"), spec["name"]
        self.idle = float(spec.get("idle", 2))
        self.longest = float(spec.get("longest", LONGEST_S))
        self.lines = int(spec.get("lines", LOG_LINES))
        self.code = spec.get("code", "latin-1")
        self.ends = re.compile(spec["ends"]) if spec.get("ends") else None
        self.skip = spec.get("skip", "")
        self.drop = re.compile(spec["drop"]) if spec.get("drop") else None
        self.carriage = bool(spec.get("carriage"))
        self.inode, self.at = None, 0
        self.data = b""
        self.began = self.grew = 0.0
        self.wrote, self.fresh = float("-inf"), False
        self.last = 0

    def look(self, now: float):
        """One look at the file."""
        try:
            # The emulator owns the directory: no link of its making is followed, no pipe waited for.
            fd = os.open(self.file, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
        except OSError:
            return
        with os.fdopen(fd, "rb") as f:
            seen = os.fstat(fd)
            if not stat.S_ISREG(seen.st_mode):
                return
            if self.inode != seen.st_ino or seen.st_size < self.at:
                self.anew(seen)
            if seen.st_size > self.at:
                f.seek(self.at)
                new = f.read(MOST)
                self.at += len(new)
                self.took(new, now)
        self.finish(now)

    def anew(self, seen):
        known = self.inode is not None
        self.inode, self.data = seen.st_ino, b""
        # What a printer got before this service started was shown then; a console goes on from its text.
        self.at = seen.st_size if not known and self.cut != "log" else 0
        if known:
            self.clear()

    def took(self, new: bytes, now: float):
        if not self.data:
            self.began = now
        self.data = (self.data + new)[-MOST:]
        self.grew, self.fresh = now, True

    def finish(self, now: float):
        if not self.data:
            return
        if self.cut == "log":
            if self.fresh and now - self.wrote >= LOG_S:
                self.wrote, self.fresh = now, False
                self.lay(self.log().encode(), keep=2)
        elif self.cut == "jobs":
            if self.fresh:
                self.fresh = False
                whole, self.data = jobs.cut(self.data, self.skip)
                for name, paper in whole:
                    self.print(paper, name)
        elif (
            now - self.began > self.longest or len(self.data) >= MOST or (now - self.grew >= self.idle and self.whole())
        ):
            data, self.data = self.data, b""
            self.print(data)

    def whole(self) -> bool:
        """Whether nothing in what has come speaks against the end of the page here."""
        if self.ends and not self.ends.search(self.data.decode(self.code, "ignore")):
            return False
        if self.kind == "text":
            return True
        try:
            unfinished = getattr(importlib.import_module(f"as_pages.{self.kind}"), "unfinished", None)
            return not (unfinished and unfinished(self.data))
        except Exception:  # noqa: BLE001 - print() says what is wrong with it
            return True

    def log(self) -> str:
        lines = clean(self.data, self.code).split("\n")
        if self.drop:
            lines = [line for line in lines if not self.drop.search(line)]
        self.data = self.data[-200_000:]
        return "\n".join(lines[-self.lines :])

    def print(self, data: bytes, name: str = ""):
        if self.kind == "text":
            text = clean(data, self.code)
            if self.carriage:
                text = carried(text)
            if text.strip():
                self.lay(text.encode(), name=name)
            return
        try:
            pages = importlib.import_module(f"as_pages.{self.kind}").pages(data)
        except Exception as error:  # noqa: BLE001 - what a visitor sent must not stop the others' printers
            print(f"{self.station}: {type(error).__name__}: {error}", file=sys.stderr, flush=True)
            return
        if pages:
            self.lay(pages)

    def lay(self, paper: bytes | list[bytes], keep=KEPT, name: str = "") -> Path:
        """Puts a finished printout where it is served from, all of it at once."""
        self.out.mkdir(parents=True, exist_ok=True)
        # Two in one millisecond, or a clock set back, must not change their order.
        self.last = max(self.last + 1, int(time.time() * 1000))
        name = f"{self.last}-{name or self.name}"
        half = self.out / f".{name}"
        if isinstance(paper, bytes):
            name += ".txt"
            half.write_bytes(paper)
        else:
            half.mkdir()
            for i, page in enumerate(paper[:99], 1):
                (half / f"{i}.png").write_bytes(page)
        laid = half.rename(self.out / name)
        for old in sorted(path for path in self.out.iterdir() if path.name[0] != ".")[:-keep]:
            remove(old)
        if self.cut != "log":
            print(f"{self.station}: {name}", flush=True)
        return laid

    def clear(self):
        if self.out.is_dir():
            for old in self.out.iterdir():
                remove(old)


class Pages(Source):
    """A printer whose emulator writes a file a page."""

    def __init__(self, station: str, spec: dict, stations: Path, out: Path):
        super().__init__(station, spec, stations, out)
        self.stations, self.way = stations, Path(spec["file"]).parts
        self.known: dict[str, int] = {}
        self.half: dict[str, int] = {}
        self.laid: Path | None = None

    def look(self, now: float):
        folder = self.open()
        if folder is None:
            return
        try:
            inode = os.fstat(folder).st_ino
            first = self.inode is None
            if inode != self.inode:
                self.inode, self.data, self.laid, self.known = inode, b"", None, {}
                if not first:
                    self.clear()
            for name in sorted(name for name in os.listdir(folder)[:FILES] if name.endswith(".png")):
                if name in self.known:
                    continue
                page = self.read(folder, name, wait=not first)
                if page is not None and not first:
                    self.add(page, now)
        finally:
            os.close(folder)

    def open(self) -> int | None:
        """The folder, with no link followed on the way from the stations' directory."""
        at = os.open(self.stations, os.O_RDONLY | os.O_DIRECTORY)
        for part in self.way:
            try:
                below = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=at)
            except OSError:
                return None
            finally:
                os.close(at)
            at = below
        return at

    def read(self, folder: int, name: str, wait: bool) -> bytes | None:
        """A new file, once it has stopped growing."""
        try:
            fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=folder)
        except OSError:
            return None
        with os.fdopen(fd, "rb") as f:
            seen = os.fstat(fd)
            if wait and stat.S_ISREG(seen.st_mode) and self.half.get(name) != seen.st_size:
                self.half[name] = seen.st_size
                return None
            self.half.pop(name, None)
            self.known[name] = seen.st_size
            return f.read(MOST) if stat.S_ISREG(seen.st_mode) else None

    def add(self, page: bytes, now: float):
        more = self.data and now - self.grew < self.idle and len(self.data) + len(page) <= MOST
        before = self.laid if more else None
        self.data = self.data + page if more else page
        self.grew, self.laid = now, None
        self.print(self.data)
        if before and self.laid:
            remove(before)

    def lay(self, paper: bytes | list[bytes], keep=KEPT):
        self.laid = super().lay(paper, keep)
        return self.laid


def remove(path: Path):
    if path.is_dir():
        shutil.rmtree(path, ignore_errors=True)
    else:
        path.unlink(missing_ok=True)


def sources(folder: Path, stations: Path, out: Path) -> list[Source]:
    specs = {path.stem: json.loads(path.read_text()) for path in sorted(folder.glob("*.json"))}
    return [
        (Pages if spec["cut"] == "pages" else Source)(station, spec, stations, out) for station, spec in specs.items()
    ]


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sources", type=Path, default=HERE / "sources")
    parser.add_argument("--stations", type=Path, default=Path("/data/vms/streamhost/stations"))
    parser.add_argument("--out", type=Path, default=Path("/run/kh-prints"))
    options = parser.parse_args()
    watched = sources(options.sources, options.stations, options.out)
    for source in watched:
        source.clear()
    print(f"watching {', '.join(source.station for source in watched) or 'nothing'}", flush=True)
    while True:
        for source in watched:
            source.look(time.monotonic())
        time.sleep(POLL_S)


if __name__ == "__main__":
    main()
