"""GET /mfp/<station>/api/events?since=N&wait=S — the engine's page and jam events (emulator delivery station-6).

The front end's own `/api/events`: each event has `wall`, the host time (epoch
seconds) the front end read it, at most 0.4 s after it happened; `wait` holds
the request up to S s (the front end's cap: 25) until an event comes. Read only.
Routed by mfp_route.py to the same viewers and admins as the rest of /mfp.

Bounds:
  * `since` and `wait` are decimal integers (nothing else in the query); wait is
    capped at EVENTS_WAIT_MAX;
  * a long-poll holds one thread of the HTTPS server (ThreadingHTTPServer: a
    thread per connection, no pool) and one of the front end's for its whole
    wait, so at most EVENTS_WAITERS wait at once, and EVENTS_WAITERS_PER_CALLER
    per caller; a request past either bound is answered at once, as wait=0;
  * the front end's `since` answers its whole lifetime (up to 20000 events), so
    the answer is cut to the newest EVENTS_MAX, re-serialised, never proxied.
"""

from __future__ import annotations

import json
import re
import threading

try:
    import mfp_route
except ImportError:  # pragma: no cover - import shape only
    from serve import mfp_route

EVENTS_WAIT_MAX = 25
EVENTS_MAX = 500
EVENTS_WAITERS = 16
EVENTS_WAITERS_PER_CALLER = 2
_EVENTS_QS = re.compile(r"[0-9]{1,12}\Z")


class Waiters:
    """How many /api/events long-polls wait right now, in all and per caller."""

    def __init__(self):
        self._lock = threading.Lock()
        self._all = 0
        self._by: dict = {}

    def enter(self, who) -> bool:
        with self._lock:
            if self._all >= EVENTS_WAITERS or self._by.get(who, 0) >= EVENTS_WAITERS_PER_CALLER:
                return False
            self._all += 1
            self._by[who] = self._by.get(who, 0) + 1
            return True

    def leave(self, who):
        with self._lock:
            self._all -= 1
            n = self._by.get(who, 1) - 1
            if n:
                self._by[who] = n
            else:
                self._by.pop(who, None)

    def count(self):
        with self._lock:
            return self._all


WAITERS = Waiters()


def parse_events_qs(qs):
    """`since=N&wait=S` (both optional, decimal integers) -> ((since, wait), error)."""
    since, wait = 0, 0
    for part in qs.split("&") if qs else ():
        key, _, val = part.partition("=")
        if key not in ("since", "wait"):
            return None, f"unknown parameter {key!r}"
        if not _EVENTS_QS.match(val):
            return None, f"{key} must be a whole number"
        if key == "since":
            since = int(val)
        else:
            wait = min(int(val), EVENTS_WAIT_MAX)
    return (since, wait), None


def answer(handler, port, who, buckets, waiters=None):
    """The engine's page and jam events with host times (front end /api/events, station-6), read only."""
    waiters = waiters or WAITERS
    got, err = parse_events_qs(handler.path.partition("?")[2])
    if err:
        return mfp_route._reply(handler, 400, {"error": err})
    since, wait = got
    if not buckets.allow(who, "events"):
        return mfp_route._rate_limited(handler)
    waiting = wait > 0 and waiters.enter(who)
    if not waiting:
        wait = 0
    try:
        code, data = mfp_route._fetch(
            port,
            "GET",
            f"/api/events?since={since}&wait={wait}",
            timeout=mfp_route.UPSTREAM_TIMEOUT + wait,
            cap_kind="events",
        )
    except OSError:
        return mfp_route._reply(handler, 502, {"error": "the unit's front end is not answering"})
    finally:
        if waiting:
            waiters.leave(who)
    if code != 200:
        return handler._send(code, data, mfp_route.JSON, cache=False)
    try:
        events = json.loads(data)
    except ValueError:
        events = None
    if not isinstance(events, list):
        return mfp_route._reply(
            handler, 502, {"error": "the unit's front end answered something that is not a list of events"}
        )
    return mfp_route._reply(handler, 200, events[-EVENTS_MAX:])
