"""How many visitors the museum has, where they come from and what they use.

Coarse on purpose, for the admin page at /admin/visitors:

  * a visitor is a hash of their account or of the guest cookie (capacity.py), never
    a name. Their address is looked up in the offline database (geo.py) for the
    country, and is not stored;
  * a visit is one visitor without a pause of half an hour: when, the country, the
    kind of device, the site they came from (its host name only);
  * per quarter of an hour, visit and machine: seconds, clicks, key presses. How many,
    never which.

What feeds it: `POST /visit`, once a minute from an open page that is looked at;
`/turn`, every few seconds from a page at a machine; and the click and key counts of
`/usage`. Only the public listener counts, so the home network is not in it. Admins
and automated browsers are kept apart, as `kind`, and left out of every figure.
"""

from __future__ import annotations

import hashlib
import re
import sqlite3
import statistics
import threading
import time

import geo

SLOT_SECS = 900
NEW_VISIT_SECS = 1800
#: A page is "here now" this long after it was last heard, and no silence counts for more.
HERE_SECS = 90
KEEP_SECS = 400 * 24 * 3600
#: hours on the page -> length of one bar
RANGES = {6: 900, 12: 900, 24: 1800, 48: 3600, 168: 3 * 3600, 720: 12 * 3600}
TOP = 15
STATION_RE = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
_HOST = re.compile(r"[a-z0-9]([a-z0-9.-]{0,60}[a-z0-9])?")
_ROBOT = re.compile(r"bot|crawl|spider|headless|preview|facebookexternalhit|curl|python", re.I)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS visit(
  id INTEGER PRIMARY KEY, visitor TEXT NOT NULL, kind TEXT NOT NULL, start INTEGER NOT NULL, last INTEGER NOT NULL,
  country TEXT NOT NULL, device TEXT NOT NULL, source TEXT NOT NULL, waited INTEGER NOT NULL DEFAULT 0);
CREATE INDEX IF NOT EXISTS visit_last ON visit(last);
CREATE INDEX IF NOT EXISTS visit_who ON visit(visitor, last);
CREATE TABLE IF NOT EXISTS act(
  slot INTEGER NOT NULL, visit INTEGER NOT NULL, station TEXT NOT NULL,
  secs INTEGER NOT NULL, clicks INTEGER NOT NULL, keys INTEGER NOT NULL,
  PRIMARY KEY(slot, visit, station)) WITHOUT ROWID;
"""


def device_of(agent: str) -> str:
    if re.search(r"iPad|Tablet|Android(?!.*Mobile)", agent):
        return "tablet"
    return "phone" if re.search(r"iPhone|Mobile|Android", agent) else "computer"


def kind_of(role: str, agent: str, said: object) -> str:
    if role == "admin":
        return "admin"
    return "robot" if said == "probe" or not agent or _ROBOT.search(agent) else "visitor"


def host_of(said: object, own: str) -> str:
    """The site a visitor came from, as its page names it; '' for none and for this one."""
    host = said.lower().removeprefix("www.") if isinstance(said, str) else ""
    return host if _HOST.fullmatch(host) and host != own else ""


class Visits:
    def __init__(self, path, clock=time.time):
        self._clock = clock
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=NORMAL")
        self._db.executescript(_SCHEMA)
        self._swept = 0.0
        #: visitor -> [visit, last heard, at which machine, when last at one]
        self._here: dict[str, list] = {}

    def seen(self, who: str, *, kind, country, device, source="", station="", waiting=False, counts=None) -> None:
        """One sign of life. `counts` is {station: (clicks, keys)}."""
        now = int(self._clock())
        visitor = hashlib.sha256(who.encode()).hexdigest()[:16]
        with self._lock:
            here = self._here.get(visitor) or self._stored(visitor)
            if here is None or now - here[1] > NEW_VISIT_SECS:
                row = (visitor, kind, now, now, country, device, source)
                sql = "INSERT INTO visit(visitor, kind, start, last, country, device, source) VALUES(?,?,?,?,?,?,?)"
                here = [self._db.execute(sql, row).lastrowid, now, "", 0]
            visit, last, at, at_time = here
            slot = now // SLOT_SECS * SLOT_SECS
            passed = max(0, min(now - last, HERE_SECS))
            if counts is None:
                # The page's own minute beat runs beside the machine's: it is still the machine.
                place = station or (at if now - at_time < HERE_SECS else "")
                self._add(slot, visit, place, passed, 0, 0)
                here[2:] = [station, now] if station else [at, at_time]
            for name, (clicks, keys) in (counts or {}).items():
                self._add(slot, visit, name, 0, clicks, keys)
            here[1] = now if counts is None else last
            self._db.execute(
                "UPDATE visit SET last = ?, waited = max(waited, ?),"
                " kind = CASE WHEN kind = 'visitor' THEN ? ELSE kind END,"
                " source = CASE WHEN source = '' THEN ? ELSE source END WHERE id = ?",
                (now, int(waiting), kind, source, visit),
            )
            self._here[visitor] = here
            if now - self._swept > 3600:
                self._sweep(now)
            self._db.commit()

    def _stored(self, visitor: str) -> list | None:
        """A visit from before this server started."""
        row = self._db.execute(
            "SELECT id, last FROM visit WHERE visitor = ? ORDER BY last DESC LIMIT 1", (visitor,)
        ).fetchone()
        return [row[0], row[1], "", 0] if row else None

    def _add(self, slot, visit, station, secs, clicks, keys) -> None:
        self._db.execute(
            "INSERT INTO act VALUES(?,?,?,?,?,?) ON CONFLICT DO UPDATE SET"
            " secs = secs + excluded.secs, clicks = clicks + excluded.clicks, keys = keys + excluded.keys",
            (slot, visit, station, secs, clicks, keys),
        )

    def _sweep(self, now: int) -> None:
        self._swept = now
        self._here = {k: v for k, v in self._here.items() if now - v[1] <= NEW_VISIT_SECS}
        self._db.execute("DELETE FROM visit WHERE last < ?", (now - KEEP_SECS,))
        self._db.execute("DELETE FROM act WHERE slot < ?", (now - KEEP_SECS,))

    def report(self, hours: int) -> dict:
        step = RANGES[hours]
        now = int(self._clock())
        start = (now - hours * 3600) // step * step + step
        with self._lock:
            q = self._db.execute
            since = q("SELECT min(start) FROM visit").fetchone()[0]
            visits = q(
                "SELECT id, visitor, kind, start, last, country, device, source, waited FROM visit WHERE last >= ?",
                (start,),
            ).fetchall()
            acts = q("SELECT slot, visit, station, secs, clicks, keys FROM act WHERE slot >= ?", (start,)).fetchall()
            here = [v for v in self._here.values() if now - v[1] <= HERE_SECS]
        guests = {v[0]: v for v in visits if v[2] == "visitor"}
        bars = {t: [set(), set(), 0, 0] for t in range(start, now + 1, step)}
        stations: dict[str, list] = {}
        for slot, visit, station, secs, clicks, keys in acts:
            if visit not in guests:
                continue
            who = guests[visit][1]
            bar = bars.get(slot // step * step)
            if bar:
                bar[0].add(who)
                bar[2] += clicks
                bar[3] += keys
            if station:
                if bar:
                    bar[1].add(who)
                row = stations.setdefault(station, [set(), 0, 0, 0])
                row[0].add(who)
                row[1:] = [row[1] + secs, row[2] + clicks, row[3] + keys]
        rows = list(guests.values())
        lengths = [v[4] - v[3] for v in rows]
        return {
            "hours": hours,
            "stepSeconds": step,
            "from": start,
            "to": now,
            "since": since,
            "now": {
                "visitors": sum(v[0] in guests for v in here),
                "atMachines": sum(v[0] in guests and now - v[3] <= HERE_SECS for v in here),
            },
            "totals": {
                "visitors": len({v[1] for v in rows}),
                "visits": len(rows),
                "atMachines": len({w for s in stations.values() for w in s[0]}),
                "medianSeconds": round(statistics.median(lengths)) if lengths else 0,
                "clicks": sum(b[2] for b in bars.values()),
                "keys": sum(b[3] for b in bars.values()),
                "waited": sum(v[8] for v in rows),
            },
            "points": [
                {"t": t, "visitors": len(b[0]), "atMachines": len(b[1]), "clicks": b[2], "keys": b[3]}
                for t, b in bars.items()
            ],
            "countries": _count(rows, 5),
            "devices": _count(rows, 6),
            "sources": _count(rows, 7),
            "stations": sorted(
                (
                    {"name": n, "visitors": len(s[0]), "seconds": s[1], "clicks": s[2], "keys": s[3]}
                    for n, s in stations.items()
                ),
                key=lambda r: (-r["visitors"], -r["seconds"], r["name"]),
            ),
            "leftOut": {k: len({v[1] for v in visits if v[2] == k}) for k in ("admin", "robot")},
        }


def _count(rows, column: int) -> list[dict]:
    """The most common values of a column, by visitors; '' is unknown."""
    who: dict[str, set] = {}
    for v in rows:
        who.setdefault(v[column], set()).add(v[1])
    out = [{"name": k, "visitors": len(s)} for k, s in who.items()]
    return sorted(out, key=lambda r: (-r["visitors"], r["name"]))[:TOP]


# ---- HTTP glue: `who` is capacity.py's visitor of this request -------------------


class Door:
    """Who a request is from, turned into a `seen`. Never fails the request."""

    def __init__(self, store: Visits | None, own_host: str):
        self.store = store
        self.own_host = own_host.removeprefix("www.")

    def note(self, handler, who, role: str, address: str, said: dict | None = None, **more) -> None:
        if self.store is None:
            return
        said = said or {}
        agent = handler.headers.get("User-Agent") or ""
        try:
            self.store.seen(
                who,
                kind=kind_of(role, agent, said.get("as")),
                country=geo.country_code(address) or "",
                device=device_of(agent),
                source=host_of(said.get("from"), self.own_host),
                **more,
            )
        except sqlite3.Error as exc:
            handler.log_error("visit not counted: %s", exc)

    def report(self, body: dict) -> tuple[int, dict]:
        if self.store is None:
            return 503, {"error": "visitor counts unavailable"}
        hours = body.get("hours")
        if hours not in RANGES:
            return 400, {"error": "no such range"}
        return 200, self.store.report(hours)


def counts_of(body: object) -> dict:
    """The /usage report's own shape, as {station: (clicks, keys)}; usage.py has the limits."""
    import usage  # noqa: PLC0415 - it is the other reader of the same body

    raw = body.get("stations") if isinstance(body, dict) else None
    out = {}
    for name, row in list(raw.items())[: usage.MAX_STATIONS_PER_REPORT] if isinstance(raw, dict) else []:
        if isinstance(row, dict) and STATION_RE.fullmatch(name):
            pair = (usage.clamp(row.get("clicks")), usage.clamp(row.get("keys")))
            if any(pair):
                out[name] = pair
    return out
