"""Which station sent a print job: a retronet address -> station id, from the registry.

The printer's front end (emulator delivery station-6, E6) names the SENDER of
every job and page by the source address of its connection. On the retronet
that is the sending station's own address (registry `retronet.address`). This
module turns it into the station id, for /print-activity (who is printing) and
for the /mfp route's job and page records (the sheet viewer's "Sent by").

labhost's own 10.99.0.1 (the /mfp print button, the launcher's readiness probe)
and any address no registry row carries map to nothing.

The registry is read from KH_REGISTRY (default: the box's checkout,
/data/kernel-hive/registry/stations), at most every REREAD_S seconds, and only
again when a file in it changed.
"""

from __future__ import annotations

import json
import os
import re
import threading
import time
from pathlib import Path

REGISTRY = Path(os.environ.get("KH_REGISTRY", "/data/kernel-hive/registry/stations"))
REREAD_S = 30.0
_ADDR = re.compile(r"\d{1,3}(\.\d{1,3}){3}\Z")


def load_registry(directory: Path) -> dict[str, str]:
    """retronet address -> station id, for every row that has one. The printer
    (a row with an `mfp` block) is left out: it does not print to itself."""
    by_ip: dict[str, str] = {}
    for f in sorted(directory.glob("*.json")):
        try:
            row = json.loads(f.read_text())
        except (OSError, ValueError):
            continue
        rn = row.get("retronet") if isinstance(row, dict) else None
        if not isinstance(rn, dict) or row.get("mfp"):
            continue
        addr, sid = rn.get("address"), row.get("id")
        if isinstance(addr, str) and _ADDR.match(addr) and isinstance(sid, str):
            by_ip[addr] = sid
    return by_ip


class Senders:
    def __init__(self, directory: Path | None = None, clock=time.monotonic):
        self._dir = directory
        self._clock = clock
        self._lock = threading.Lock()
        self._at = None
        self._key = None
        self._map: dict[str, str] = {}

    def _stamp(self, d: Path):
        try:
            return tuple(sorted((f.name, f.stat().st_mtime_ns, f.stat().st_size) for f in d.glob("*.json")))
        except OSError:
            return None

    def table(self) -> dict[str, str]:
        d = self._dir or REGISTRY
        now = self._clock()
        with self._lock:
            if self._at is None or now - self._at >= REREAD_S:
                self._at = now
                key = self._stamp(d)
                if key != self._key:
                    self._key, self._map = key, load_registry(d)
            return self._map

    def station(self, addr) -> str | None:
        return self.table().get(addr) if isinstance(addr, str) else None


SENDERS = Senders()


def annotate(doc, senders: Senders | None = None, depth: int = 0):
    """Add `station` beside every string `sender` in a JSON document from the
    front end (/api/jobs, /api/pages, /api/state, /api/take). In place; returns doc."""
    s = senders or SENDERS
    if depth > 4:
        return doc
    if isinstance(doc, dict):
        if isinstance(doc.get("sender"), str):
            doc["station"] = s.station(doc["sender"])
        for v in doc.values():
            if isinstance(v, (dict, list)):
                annotate(v, s, depth + 1)
    elif isinstance(doc, list):
        for v in doc:
            if isinstance(v, (dict, list)):
                annotate(v, s, depth + 1)
    return doc
