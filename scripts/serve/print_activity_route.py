"""GET /print-activity?station=<id>&since=<seq> — is this station printing on hpm477?

The events come from hpm477-print-activity (scripts/retronet/hpm477_print_activity.py),
which watches the printer's retronet tap and writes its recent events to one
JSON document. This route reads that document (re-parsed only when its mtime
changes) and answers ONE station's events newer than `since`:

    {"printer": "hpm477", "seq": <latest seq>, "events": [{seq, phase, job,
     station, proto, started_at, [ended_at, bytes, how]}...]}

A call without `since` answers the latest seq and no events: a page that opens
after a job started does not replay it. The SPA polls this every few seconds on
a station page whose station prints (spa/src/ui/print/).

WHO. The same gate as /mfp and /signal: on the public listener a session whose
role is `viewer` or `admin` (mfp_route._who), on the LAN listener anyone. Each
caller has a token bucket of its own.
"""

from __future__ import annotations

import json
import os
import re
import threading
from pathlib import Path

try:
    import mfp_route
except ImportError:  # pragma: no cover - import shape only
    from serve import mfp_route

JSON = "application/json"
EVENTS = Path(os.environ.get("PRINT_ACTIVITY_FILE", "/run/hpm477-print-activity/events.json"))
FILE_CAP = 1 << 20
LIMIT = (2.0, 10.0)  # tokens per second, burst: a poll every few seconds, a few tabs
_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")


class _Cache:
    def __init__(self):
        self._lock = threading.Lock()
        self._key = None
        self._doc = {"seq": 0, "events": []}

    def read(self, path: Path) -> dict:
        try:
            st = path.stat()
        except OSError:
            return {"seq": 0, "events": [], "offline": True}
        key = (st.st_mtime_ns, st.st_size)
        with self._lock:
            if key != self._key:
                doc = None
                if st.st_size <= FILE_CAP:
                    try:
                        doc = json.loads(path.read_bytes())
                    except (OSError, ValueError):
                        doc = None
                if not isinstance(doc, dict) or not isinstance(doc.get("events"), list):
                    doc = {"seq": 0, "events": []}
                self._key, self._doc = key, doc
            return self._doc


CACHE = _Cache()
# Its own class in /mfp's token buckets: one limiter, one place that bounds memory.
mfp_route.LIMITS.setdefault("print-activity", LIMIT)


def answer(doc: dict, station: str, since: int | None) -> dict:
    """The pure half: one station's events after `since`."""
    seq = doc.get("seq") if type(doc.get("seq")) is int else 0
    out = {"printer": "hpm477", "seq": seq, "events": []}
    if doc.get("offline"):
        out["offline"] = True
    if since is None:
        return out
    out["events"] = [
        e
        for e in doc.get("events", [])
        if isinstance(e, dict) and e.get("station") == station and type(e.get("seq")) is int and e["seq"] > since
    ]
    return out


def dispatch(handler, auth, session_token, qs, path: Path | None = None, buckets=None):
    """Answer GET /print-activity. `qs` is the parsed query string (parse_qs)."""
    who, err = mfp_route._who(handler, auth, session_token)
    if err:
        return mfp_route._reply(handler, *err)
    station = (qs.get("station") or [""])[0]
    if not _STATION.match(station):
        return mfp_route._reply(handler, 400, {"error": "station= is required"})
    since_raw = (qs.get("since") or [None])[0]
    since = None
    if since_raw is not None:
        if not since_raw.isdigit() or len(since_raw) > 16:
            return mfp_route._reply(handler, 400, {"error": "since must be a sequence number"})
        since = int(since_raw)
    if not (buckets or mfp_route.BUCKETS).allow(who, "print-activity"):
        return mfp_route._rate_limited(handler)
    return mfp_route._reply(handler, 200, answer(CACHE.read(path or EVENTS), station, since))
