"""Who a route is for, beyond the open set and the walk-in's own fence.

`gate.py` is the fence; this is the data two of its branches read:

  * the VIEWER allowlist. An invited visitor reaches what is named here, what is
    open, and what a walk-in reaches. A route added to the server is therefore
    closed to every role but `admin` until somebody names it, and
    scripts/test_route_audience.py fails until somebody has decided.
  * the open COLLECTION: what a visitor with no session reaches while the
    visitor sign-in switch (collection.py) is on. Off by default.
"""

from __future__ import annotations

import json
import re
import sys
import threading
import time
from pathlib import Path

#: Exact paths, beyond gate.OPEN_PATHS and gate.WALKIN_PATHS.
VIEWER_PATHS = frozenset(
    {
        # Client-side routes of the SPA, and the documents they are drawn from.
        "/fleet",
        "/fleet-table.json",
        "/museum2",
        # The tab's own reports in; reading them back is admin-only.
        "/coverage",
        "/logs",
        # The museum's shared totals, and who is printing on hpm477.
        "/usage/stations.json",
        "/print-activity",
        "/cray/prints",
        # Whose turn it is at a station (serve/capacity.py).
        "/turn",
        "/visit",
    }
)
#: Every feature of the emulated printer is for every invited visitor (mfp_route.py).
VIEWER_PREFIXES = ("/os/", "/mfp/", "/restore/", "/cray/prints/")

#: What the open collection adds beside the listed stations themselves. A list of
#: its own, not the viewer's: a route named for invited people does not reach
#: the whole internet until somebody names it here too.
GUEST_PATHS = frozenset(
    {
        "/index.html",
        "/museum2",
        "/fleet",
        "/fleet-table.json",
        "/usage/stations.json",
        "/print-activity",
        "/cray/prints",
        # The tab's own reports in, and the poll that lets a broken tab be debugged.
        "/clientlog",
        "/vitals",
        "/clientcmd",
        "/usage",
        "/analytics",
        "/traces",
        "/logs",
        "/coverage",
        # Whose turn it is at a station.
        "/turn",
        "/visit",
    }
)
#: `/walkin/play/<os>` is a published address; the app sends it on to `/os/<os>`.
GUEST_PREFIXES = ("/walkin/play/", "/cray/prints/")
#: The page of a station whose place another one took: the app sends it on to the
#: successor (spa/src/data/moved.ts). The page only, not the old station's stream.
MOVED_PAGES = frozenset({"/os/irix"})

# One station's stream: its page, its signalling document and its WebRTC offer.
# The index of all of them is not one station's.
_ID = "([a-z0-9][a-z0-9-]*)"
_STATION_STREAM = re.compile(rf"/(?:os/{_ID}|signal/{_ID}\.json|webrtc/{_ID}/offer)")
# What else a listed station has: its reset, and the printer's hardware plane.
_STATION_EXTRA = re.compile(rf"/(?:restore/{_ID}|mfp/{_ID}/.+)")
_REVIEW_DRAFTS = re.compile(r"/drafts-[0-9a-f]+/[A-Za-z0-9._-]*")


def station_of(path: str) -> str | None:
    """The station whose stream this path is, or None."""
    m = _STATION_STREAM.fullmatch(path)
    station = m.group(m.lastindex) if m else None
    return None if station == "index" else station


def viewer_extra(path: str) -> bool:
    """The viewer's own part of the allowlist (gate.viewer_allows is the whole)."""
    return (
        path in VIEWER_PATHS
        or path.startswith(VIEWER_PREFIXES)
        or station_of(path) is not None
        or _REVIEW_DRAFTS.fullmatch(path) is not None
    )


class Collection:
    """What a caller with no session may use while `is_open()` answers true.

    The stations are exactly the rows of the published gallery manifest that are
    on display: a station with `listed: false`, a rig that is only in tiles.json,
    a walk-in clone and `/signal/index.json` are not in it. An unreadable
    manifest is no stations. Beside them, GUEST_PATHS and nothing else.
    """

    CHECK_SECS = 5.0

    def __init__(self, manifest: Path, is_open):
        self._is_open = is_open
        self._manifest = Path(manifest)
        self._lock = threading.Lock()
        self._checked = -self.CHECK_SECS
        self._stamp = None
        self._ids: frozenset = frozenset()

    def _stations(self) -> frozenset:
        with self._lock:
            now = time.monotonic()
            if now - self._checked < self.CHECK_SECS:
                return self._ids
            self._checked = now
            try:
                st = self._manifest.stat()
                stamp = (st.st_mtime_ns, st.st_size)
                if stamp != self._stamp:
                    self._ids = listed_stations(json.loads(self._manifest.read_text()))
                    self._stamp = stamp
            except (OSError, ValueError, AttributeError, TypeError) as exc:
                sys.stderr.write(f"[serve] anonymous collection is empty: {type(exc).__name__}: {exc}\n")
                self._ids, self._stamp = frozenset(), None
            return self._ids

    def allows(self, path: str) -> bool:
        if not self._is_open():
            return False
        if path in GUEST_PATHS or path in MOVED_PAGES or path.startswith(GUEST_PREFIXES):
            return True
        extra = _STATION_EXTRA.fullmatch(path)
        station = extra.group(extra.lastindex) if extra else station_of(path)
        return station is not None and station in self._stations()


def listed_stations(manifest: dict) -> frozenset:
    """Ids of the exhibits on display that have a stream of their own."""
    return frozenset(
        e["id"]
        for e in manifest.get("entries", [])
        if e.get("listed") is not False and e.get("signalEndpoint") == f"/signal/{e['id']}.json"
    )
