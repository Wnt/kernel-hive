"""One answer of a unit's GET /api/state, shared by every page that asks within a moment.

The emulator's front end takes 1-2 s to answer /api/state (it checks its supervisor with a `ps` per
look), and every open page polls it. Asked once per page, the front end answered each page later and
later: on hpm477 (2026-12-20) answers took 15-17 s, and a freshly opened page waited over a minute for
its first one, so it never learned the printer was on (no panel keys, the screen covered as "starting").

Here one request per unit goes upstream at a time. A caller that arrives while it runs waits for it and
takes its answer; an OK answer then serves every caller for FRESH_S. An action (any POST to the unit)
drops it, so the page's read after the action sees the unit after it.
"""

from __future__ import annotations

import threading
import time

FRESH_S = 1.0


class StateCache:
    def __init__(self, fetch, clock=time.monotonic, fresh_s=FRESH_S):
        self._fetch = fetch  # port -> (status, bytes); may raise OSError
        self._clock = clock
        self._fresh = fresh_s
        self._lock = threading.Lock()
        self._slots: dict[int, dict] = {}

    def _slot(self, port):
        with self._lock:
            return self._slots.setdefault(port, {"lock": threading.Lock(), "t": 0.0, "answer": None})

    def get(self, port):
        """-> (status, bytes) of the unit's /api/state. Raises OSError only when this caller's own fetch did."""
        slot = self._slot(port)
        asked = self._clock()
        with slot["lock"]:
            answer, done = slot["answer"], slot["t"]
            # An answer that came in after this caller asked (it waited for it) serves it, whatever it was.
            if answer is not None and (done > asked or (answer[0] == 200 and asked - done < self._fresh)):
                return answer
            try:
                answer = self._fetch(port)
            except OSError:
                slot["answer"] = (502, b'{"error": "the unit\'s front end is not answering"}')
                slot["t"] = self._clock()
                raise
            slot["answer"], slot["t"] = answer, self._clock()
            return answer

    def drop(self, port):
        """The unit was acted on: the next caller asks it again."""
        slot = self._slot(port)
        slot["answer"] = None
