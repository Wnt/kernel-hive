"""How many visitors the museum has, where they come from and what they use.

Coarse on purpose, for the admin page at /admin/visitors:

  * a visitor is a hash of their account or of the guest cookie (capacity.py), never
    a name. Their address is looked up in the offline database (geo.py) for the
    country, and is not stored;
  * a visit is one visitor without a pause of half an hour: when, the country, the
    kind of device, the site they came from (its host name only) or the front page's
    address they came by (links.py), which of the museum's own host names they used
    (hosts.py), and whether the 3D hall opened for them;
  * per quarter of an hour, visit and machine: seconds, clicks, key presses. How many,
    never which;
  * what a visit did, and when: walked, read a card, took a machine apart, sent a fax
    (deeds.py). That it happened and how often, never what was in it.

What feeds it: `POST /visit`, once a minute from an open page that is looked at;
`/turn`, every few seconds from a page at a machine; and the click and key counts of
`/usage`. Only the public listener counts, so the home network is not in it. Admins
and automated browsers are kept apart, as `kind`, and left out of every figure.
"""

from __future__ import annotations

import hashlib
import re
import sqlite3
import threading
import time

import deeds
import geo
import hosts
import loadtest
import visit_report
from links import LinkError, link_of

SLOT_SECS = 900
NEW_VISIT_SECS = 1800
#: A page is "here now" this long after it was last heard, and no silence counts for more.
HERE_SECS = 90
KEEP_SECS = 400 * 24 * 3600
#: hours on the page -> length of one bar
RANGES = {6: 900, 12: 900, 24: 1800, 48: 3600, 168: 3 * 3600, 720: 12 * 3600}
#: A fax or a print still belongs to a visitor who left the machine this long ago.
LEFT_SECS = 300
#: Deeds kept of one visit; a page that says more is not a person.
MOST_DEEDS = 5000
STATION_RE = re.compile(r"[a-z0-9][a-z0-9-]{0,39}")
_HOST = re.compile(r"[a-z0-9]([a-z0-9.-]{0,60}[a-z0-9])?")
_ROBOT = re.compile(r"bot|crawl|spider|headless|preview|facebookexternalhit|curl|python", re.I)

#: Columns that came after the first version, for a database from before them.
_LATER = {"via": "TEXT NOT NULL DEFAULT ''", "hall": "INTEGER NOT NULL DEFAULT 0", "host": "TEXT NOT NULL DEFAULT ''"}
_SCHEMA = """
CREATE TABLE IF NOT EXISTS visit(
  id INTEGER PRIMARY KEY, visitor TEXT NOT NULL, kind TEXT NOT NULL, start INTEGER NOT NULL, last INTEGER NOT NULL,
  country TEXT NOT NULL, device TEXT NOT NULL, source TEXT NOT NULL, waited INTEGER NOT NULL DEFAULT 0,
  via TEXT NOT NULL DEFAULT '', hall INTEGER NOT NULL DEFAULT 0, host TEXT NOT NULL DEFAULT '');
CREATE INDEX IF NOT EXISTS visit_last ON visit(last);
CREATE INDEX IF NOT EXISTS visit_who ON visit(visitor, last);
CREATE TABLE IF NOT EXISTS did(
  visit INTEGER NOT NULL, t INTEGER NOT NULL, what TEXT NOT NULL, of TEXT NOT NULL, n INTEGER NOT NULL,
  PRIMARY KEY(visit, t, what, of)) WITHOUT ROWID;
CREATE INDEX IF NOT EXISTS did_t ON did(t);
CREATE TABLE IF NOT EXISTS act(
  slot INTEGER NOT NULL, visit INTEGER NOT NULL, station TEXT NOT NULL,
  secs INTEGER NOT NULL, clicks INTEGER NOT NULL, keys INTEGER NOT NULL,
  PRIMARY KEY(slot, visit, station)) WITHOUT ROWID;
"""


def device_of(agent: str) -> str:
    # An app's own browser may name Android again at the end, after "Mobile".
    if re.search(r"iPad|Tablet|^(?!.*Mobile).*Android", agent):
        return "tablet"
    return "phone" if re.search(r"iPhone|Mobile|Android", agent) else "computer"


def kind_of(role: str, agent: str, said: object) -> str:
    if role == "admin":
        return "admin"
    return "robot" if said == "probe" or not agent or _ROBOT.search(agent) else "visitor"


def host_of(said: object, own: tuple[str, ...]) -> str:
    """The site a visitor came from, as its page names it; '' for none and for this one."""
    host = said.lower().removeprefix("www.") if isinstance(said, str) else ""
    return host if _HOST.fullmatch(host) and host not in own else ""


class Visits:
    def __init__(self, path, clock=time.time, before=""):
        """`before`: the one host name there was until they were told apart."""
        self._clock = clock
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.execute("PRAGMA journal_mode=WAL")
        self._db.execute("PRAGMA synchronous=NORMAL")
        self._db.executescript(_SCHEMA)
        there = {row[1] for row in self._db.execute("PRAGMA table_info(visit)")}
        for name in _LATER.keys() - there:
            self._db.execute(f"ALTER TABLE visit ADD COLUMN {name} {_LATER[name]}")
        if "host" not in there:
            self._db.execute("UPDATE visit SET host = ?", (before,))
            self._db.commit()
        self._swept = 0.0
        #: visitor -> [visit, last heard, at which machine, when last at one]
        self._here: dict[str, list] = {}
        #: station -> {visitor: [visit, when last there, when last using it]}
        self._at: dict[str, dict[str, list]] = {}
        #: visit -> how many deeds it has told of
        self._told: dict[int, int] = {}

    def seen(
        self,
        who: str,
        *,
        kind,
        country,
        device,
        source="",
        via="",
        host="",
        came="",
        hall=False,
        station="",
        waiting=False,
        counts=None,
        did=None,
    ) -> None:
        """One sign of life. `host` is the address it was sent to, `came` the one that sent
        the visitor on to it. `counts` is {station: (clicks, keys)}, `did` what deeds.said gives."""
        now = int(self._clock())
        visitor = hashlib.sha256(who.encode()).hexdigest()[:16]
        with self._lock:
            here = self._here.get(visitor) or self._stored(visitor)
            if here is None or now - here[1] > NEW_VISIT_SECS:
                row = (visitor, kind, now, now, country, device, source, host)
                names = "visitor, kind, start, last, country, device, source, host"
                sql = f"INSERT INTO visit({names}) VALUES(?,?,?,?,?,?,?,?)"
                here = [self._db.execute(sql, row).lastrowid, now, "", 0]
            visit, last, at, at_time = here
            slot = now // SLOT_SECS * SLOT_SECS
            passed = max(0, min(now - last, HERE_SECS))
            if counts is None:
                # The page's own minute beat runs beside the machine's: it is still the machine.
                place = station or (at if now - at_time < HERE_SECS else "")
                self._add(slot, visit, place, passed, 0, 0)
                here[2:] = [station, now] if station else [at, at_time]
                if station:
                    if station != at or now - at_time > HERE_SECS:
                        self._did(visit, now, "at", station, 1)
                    self._at.setdefault(station, {}).setdefault(visitor, [visit, 0, 0])[:2] = [visit, now]
            for name, (clicks, keys) in (counts or {}).items():
                self._add(slot, visit, name, 0, clicks, keys)
                self._at.setdefault(name, {}).setdefault(visitor, [visit, 0, 0])[::2] = [visit, now]
            self._tell(visit, now, did, counts)
            here[1] = now if counts is None else last
            self._db.execute(
                "UPDATE visit SET last = ?, waited = max(waited, ?), hall = max(hall, ?),"
                " kind = CASE WHEN kind = 'visitor' THEN ? ELSE kind END,"
                " source = CASE WHEN source = '' THEN ? ELSE source END,"
                " via = CASE WHEN via = '' THEN ? ELSE via END,"
                " host = CASE WHEN ? != '' THEN ? ELSE host END WHERE id = ?",
                (now, int(waiting), int(hall), kind, source, via, came, came, visit),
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
        for there in self._at.values():
            for visitor in [k for k, v in there.items() if now - max(v[1:]) > LEFT_SECS]:
                del there[visitor]
        live = {v[0] for v in self._here.values()}
        self._told = {k: n for k, n in self._told.items() if k in live}
        self._db.execute("DELETE FROM visit WHERE last < ?", (now - KEEP_SECS,))
        self._db.execute("DELETE FROM did WHERE t < ?", (now - KEEP_SECS,))
        self._db.execute("DELETE FROM act WHERE slot < ?", (now - KEEP_SECS,))

    def came_by(self, link: str) -> bool:
        with self._lock:
            return self._db.execute("SELECT 1 FROM visit WHERE via = ? LIMIT 1", (link,)).fetchone() is not None

    # -- what they did ------------------------------------------------------------

    def _did(self, visit: int, t: int, what: str, of: str, n: int) -> None:
        self._db.execute(
            "INSERT INTO did VALUES(?,?,?,?,?) ON CONFLICT DO UPDATE SET n = n + excluded.n", (visit, t, what, of, n)
        )

    def _tell(self, visit: int, now: int, did, counts) -> None:
        """The deeds of a beat, and the clicks and keys of a minute beside them."""
        if self._told.get(visit, 0) > MOST_DEEDS:
            return
        self._told[visit] = self._told.get(visit, 0) + len(did or ())
        for ago, what, of, n in did or ():
            self._did(visit, now - ago, what, of, n)
        for station, (clicks, keys) in (counts or {}).items():
            sql = "SELECT max(t) FROM did WHERE visit = ? AND what = 'input' AND of = ? AND t > ?"
            begun = self._db.execute(sql, (visit, station, now - 60)).fetchone()[0]
            self._did(visit, begun or now, "input", station, clicks + keys)

    def touched(self, who: str, station: str) -> bool:
        """A visitor used a machine in a way its stream does not tell: the printer in the hall, a reset.
        Whether it was somebody who is here."""
        visitor = hashlib.sha256(who.encode()).hexdigest()[:16]
        with self._lock:
            if here := self._here.get(visitor):
                self._at.setdefault(station, {})[visitor] = [here[0], 0, int(self._clock())]
            return here is not None

    def at_machine(self, station: str, what: str, n: int, t: int) -> bool:
        """Something happened at a machine (lab_events.py): it is the deed of who used it
        last, or of who was there last. Whether there was anybody."""
        with self._lock:
            there = [v for v in self._at.get(station, {}).values() if t - max(v[1:]) <= LEFT_SECS]
            if not there:
                return False
            visit = max(there, key=lambda v: (v[2], v[1]))[0]
            self._did(visit, t, what, station, n)
            self._db.commit()
            return True

    # -- the admins' page -----------------------------------------------------------

    def report(self, hours: int, links: dict[str, str] | None = None, way: tuple[str, str] | None = None) -> dict:
        step = RANGES[hours]
        now = int(self._clock())
        start = (now - hours * 3600) // step * step + step
        with self._lock:
            rows = visit_report.read(self._db.execute, start)
            here = [v for v in self._here.values() if now - v[1] <= HERE_SECS]
        bars = range(start, now + 1, step)
        here_now = {v[0] for v in here}, {v[0] for v in here if now - v[3] <= HERE_SECS}
        return {
            "hours": hours,
            "stepSeconds": step,
            "from": start,
            "to": now,
            **visit_report.shape(rows, bars, links or {}, way, *here_now),
        }

    def recent(self, hours: int, way: tuple[str, str] | None = None) -> list[dict]:
        now = int(self._clock())
        with self._lock:
            return visit_report.recent(self._db.execute, now - hours * 3600, way)

    def one(self, visit: int) -> dict | None:
        with self._lock:
            return visit_report.one(self._db.execute, visit)


# ---- HTTP glue: `who` is capacity.py's visitor of this request -------------------


class Door:
    """Who a request is from, turned into a `seen`. Never fails the request."""

    def __init__(self, store: Visits | None, own_hosts: tuple[str, ...], links=None):
        self.store = store
        #: The numbers of other sites (outside.py), once the server runs.
        self.outside = None
        #: The addresses of the front page (links.py), once the server runs.
        self.links = links
        #: The museum's own names, the main one first.
        self.own_hosts = own_hosts

    def note(self, handler, who, role: str, address: str, said: dict | None = None, **more) -> None:
        if self.store is None or loadtest.is_test(handler.headers):
            return
        said = said or {}
        agent = handler.headers.get("User-Agent") or ""
        try:
            self.store.seen(
                who,
                kind=kind_of(role, agent, said.get("as")),
                country=geo.country_code(address) or "",
                device=device_of(agent),
                source=host_of(said.get("from"), self.own_hosts),
                via=link_of(said.get("via")) if self.leads(said.get("via")) else "",
                host=hosts.served(handler.headers),
                came=hosts.sent_by(said.get("came")),
                hall=said.get("hall") is True,
                did=deeds.said(said.get("did")),
                **more,
            )
        except sqlite3.Error as exc:
            handler.log_error("visit not counted: %s", exc)

    def leads(self, path: object) -> bool:
        """Whether this path is one of the front page's own addresses."""
        return self.links is not None and self.links.leads(path)

    def change_links(self, admin: dict, body: dict) -> tuple[int, dict]:
        if self.store is None or self.links is None:
            return 503, {"error": "visitor counts unavailable"}
        try:
            self.links.change(admin, body, self.store.came_by)
        except LinkError as exc:
            return 400, {"error": str(exc)}
        return self.report(body)

    def report(self, body: dict) -> tuple[int, dict]:
        if self.store is None:
            return 503, {"error": "visitor counts unavailable"}
        hours = body.get("hours")
        if hours not in RANGES:
            return 400, {"error": "no such range"}
        doc = self.store.report(hours, self.links.all() if self.links else {}, way_of(body))
        if self.outside is not None:
            doc["outside"] = self.outside.report(doc["from"], doc["stepSeconds"], doc["to"])
        return 200, {**doc, "host": next(iter(self.own_hosts), "")}

    def visits(self, body: dict) -> tuple[int, dict]:
        """The visits of a range, or with `visit` everything about that one."""
        if self.store is None:
            return 503, {"error": "visitor counts unavailable"}
        if (visit := body.get("visit")) is not None:
            found = self.store.one(visit) if type(visit) is int and abs(visit) < 1 << 60 else None
            return (200, found) if found else (404, {"error": "no such visit"})
        hours = body.get("hours")
        if hours not in RANGES:
            return 400, {"error": "no such range"}
        return 200, {"hours": hours, "visits": self.store.recent(hours, way_of(body))}


def way_of(body: dict) -> tuple[str, str] | None:
    """The way in the admin looks at, {"way": {"link", "site"}}; None is all of them."""
    way = body.get("way")
    if not isinstance(way, dict):
        return None
    return str(way.get("link") or "")[:60], str(way.get("site") or "")[:62]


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
