"""GET /print-activity?station=<id> — is this station printing on hpm477, and is its page out?

The printer's own front end knows (emulator delivery station-6, E6): `/api/state`
→ `printing` lists the jobs being received, waiting in the printer or printing
now, and `/api/jobs` every job with its state and the serials of its pages,
each with the SENDER, the source address of the connection. On the retronet
that is the sending station's own address, which print_senders.py maps to the
station id through the registry (labhost's own 10.99.0.1 maps to nothing).

This route answers ONE station's newest jobs:

    {"printer": "hpm477", "jobs": [{"key", "state", "proto", "sides", "pages", "opened"}...],
     "jammed": bool, ["offline": true]}

`key` is unique across restarts of the unit (the front end numbers its jobs
afresh each launch); `state` is the front end's: receiving, waiting, printing,
done, no-pages, lost; `pages` is how many pages of the job are out. Nothing a
guest wrote (user, host, job name) is in this answer. The SPA polls it every
few seconds on the page of a station that prints (spa/src/ui/print/) and turns
it into the notice.

The front end is asked at most once per SNAPSHOT_S for all callers together.

WHO. The same gate as /mfp and /signal: on the public listener a session whose
role is `viewer` or `admin`, or any visitor while the collection needs no
account (mfp_route._who); on the LAN listener anyone. Each
caller has a token bucket of its own.
"""

from __future__ import annotations

import json
import re
import threading
import time

try:
    import mfp_route
    import print_senders
except ImportError:  # pragma: no cover - import shape only
    from serve import mfp_route, print_senders

PRINTER = "hpm477"
LIMIT = (2.0, 10.0)  # tokens per second, burst: a poll every few seconds, a few tabs
SNAPSHOT_S = 0.7
UPSTREAM_TIMEOUT = 5.0
JOBS_MAX = 5  # the newest jobs of the station answered
OPEN_STATES = ("receiving", "waiting", "printing")
STATES = OPEN_STATES + ("done", "no-pages", "lost", "unknown")
_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")
_STAMP = re.compile(r"[0-9T:.-]{1,32}\Z")

# Its own class in /mfp's token buckets: one limiter, one place that bounds memory.
mfp_route.LIMITS.setdefault("print-activity", LIMIT)


def merge(jobs_doc, state_doc) -> tuple[list[dict], bool, bool]:
    """(jobs, jammed, offline) from the front end's /api/jobs and /api/state, either None when it did not
    answer. A job in `state.printing` takes its state from there (it is the fresher of the two)."""
    jobs: dict[int, dict] = {}
    for j in (jobs_doc or {}).get("jobs") or [] if isinstance(jobs_doc, dict) else []:
        if isinstance(j, dict) and type(j.get("id")) is int:
            jobs[j["id"]] = dict(j)
    printing = (state_doc or {}).get("printing") if isinstance(state_doc, dict) else None
    for p in printing or []:
        if isinstance(p, dict) and type(p.get("id")) is int:
            jobs[p["id"]] = {**jobs.get(p["id"], {}), **p}
    engine = (state_doc or {}).get("engine") if isinstance(state_doc, dict) else None
    jammed = bool(isinstance(engine, dict) and engine.get("jammed"))
    offline = jobs_doc is None and state_doc is None
    return [jobs[k] for k in sorted(jobs)], jammed, offline


def answer(jobs: list[dict], jammed: bool, offline: bool, station: str, senders=None) -> dict:
    """The pure half: one station's newest jobs, in the shape the SPA reads."""
    s = senders or print_senders.SENDERS
    out = []
    for j in jobs:
        if s.station(j.get("sender")) != station:
            continue
        opened = j.get("opened") if isinstance(j.get("opened"), str) and _STAMP.match(j["opened"]) else ""
        pages = j.get("pages") if isinstance(j.get("pages"), list) else []
        sides = j.get("sides") if type(j.get("sides")) is int else 0
        out.append(
            {
                "key": f"{opened}#{j['id']}",
                "state": j.get("state") if j.get("state") in STATES else "unknown",
                "proto": j.get("proto") if j.get("proto") in ("raw", "lpd", "ipp") else None,
                "sides": sides,
                "pages": len(pages),
                "opened": opened or None,
            }
        )
    doc = {"printer": PRINTER, "jobs": out[-JOBS_MAX:], "jammed": jammed, "seq": 0, "events": []}
    if offline:
        doc["offline"] = True
    return doc


class Snapshot:
    """The front end's jobs and state, fetched at most once per SNAPSHOT_S for every caller."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._at = None
        self._val = ([], False, True)

    def get(self, port: int | None):
        with self._lock:
            now = self._clock()
            if self._at is not None and now - self._at < SNAPSHOT_S:
                return self._val
            self._at = now
            self._val = merge(_get(port, "/api/jobs"), _get(port, "/api/state"))
            return self._val


def _get(port, path):
    if port is None:
        return None
    try:
        code, data = mfp_route._fetch(port, "GET", path, timeout=UPSTREAM_TIMEOUT, cap_kind="jobs")
        return json.loads(data) if code == 200 else None
    except (OSError, ValueError):
        return None


SNAPSHOT = Snapshot()


def dispatch(handler, auth, session_token, qs, tiles_loader, snapshot=None, buckets=None):
    """Answer GET /print-activity. `qs` is the parsed query string (parse_qs)."""
    who, err = mfp_route._who(handler, auth, session_token)
    if err:
        return mfp_route._reply(handler, *err)
    station = (qs.get("station") or [""])[0]
    if not _STATION.match(station):
        return mfp_route._reply(handler, 400, {"error": "station= is required"})
    since_raw = (qs.get("since") or [None])[0]  # an older page's cursor: accepted, no longer used
    if since_raw is not None and (not since_raw.isdigit() or len(since_raw) > 16):
        return mfp_route._reply(handler, 400, {"error": "since must be a sequence number"})
    if not (buckets or mfp_route.BUCKETS).allow(who, "print-activity"):
        return mfp_route._rate_limited(handler)
    port = mfp_route._port_for(PRINTER, tiles_loader())
    jobs, jammed, offline = (snapshot or SNAPSHOT).get(port)
    return mfp_route._reply(handler, 200, answer(jobs, jammed, offline, station))
