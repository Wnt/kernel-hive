"""Bounded, shared reads of the trace store: what an admin page may cost the server.

On 2026-12-26 one open of /admin/observability held a core for 397 seconds. The
query walked 1.5 million trace rows three times, inside the lock that also takes
in every tab's spans. So the two reads that can grow with the store go through
here:

* each runs on its own read-only connection, outside the intake's lock (the store
  is in WAL mode, so neither waits for the other);
* each has READ_SECS, and is then interrupted: `TooSlow`, an error on the page that says so;
* the same question asked again while it is being answered, by a reload or a
  second tab, waits for that answer. A failure is kept for a while too, so
  reloading does not start the work over.
"""

from __future__ import annotations

import contextlib
import sqlite3
import threading
import time
from collections.abc import Callable, Iterator
from pathlib import Path

READ_SECS = 10.0
#: How many different heavy reads may run at once. The rest wait their turn.
AT_ONCE = 2
FAILURE_KEPT_SECS = 30.0
#: SQLite calls back after this many virtual-machine steps: well under a millisecond.
STEPS = 10_000


class TooSlow(Exception):
    """The read was stopped at its time limit."""


@contextlib.contextmanager
def bounded(path: Path, seconds: float) -> Iterator[sqlite3.Cursor]:
    """A read-only cursor whose statements stop when `seconds` have passed."""
    end = time.monotonic() + seconds
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        db.set_progress_handler(lambda: time.monotonic() > end, STEPS)
        yield db.cursor()
    except sqlite3.OperationalError as e:
        if "interrupted" in str(e):
            raise TooSlow(f"stopped after {seconds:g} s") from e
        raise
    finally:
        db.close()


class _Answer:
    def __init__(self) -> None:
        self.done = threading.Event()
        self.value: dict = {}
        self.error: Exception | None = None
        self.until = 0.0


class SharedReads:
    """One run per question at a time, and its answer for everyone who asked."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._answers: dict[tuple, _Answer] = {}
        self._turn = threading.BoundedSemaphore(AT_ONCE)

    def ask(self, key: tuple, read: Callable[[], dict], keep_secs: float = 0.0) -> dict:
        with self._lock:
            now = time.monotonic()
            for k in [k for k, a in self._answers.items() if a.done.is_set() and a.until <= now]:
                del self._answers[k]
            answer = self._answers.get(key)
            mine = answer is None
            if answer is None:
                answer = self._answers[key] = _Answer()
        if mine:
            keep = keep_secs
            try:
                with self._turn:
                    answer.value = read()
            except Exception as e:  # handed to every waiter below, this one included
                answer.error, keep = e, FAILURE_KEPT_SECS
            answer.until = time.monotonic() + keep
            answer.done.set()
        else:
            answer.done.wait()
        if answer.error is not None:
            raise answer.error
        return answer.value
