"""Whose turn it is at a station: one player at a time, an hour each, then the line.

Pure bookkeeping, no HTTP and no knowledge of accounts: a visitor is an opaque
string, a station is its id. serve/capacity.py is the half that talks to browsers.

Two rules, each asked on every call so that an admin can move either at run time:

  * `turns_on()`: one visitor plays a station at a time, for TURN_SECS at most.
    Everybody else waits in a line. Whoever comes to the front has OFFER_SECS to
    press the button that starts their hour, so a forgotten tab holds nobody up.
  * `no_room(station)`: the host has no room for more running guests, and this one is
    not running. A station that nobody is using gets no new player and so stays paused.
    A station in use goes on, also from one player to the next in its line.

An open page says it is still there every few seconds. One that has been silent for
ABSENT_SECS has left. When a turn ends the visitor is marked, and gets a new turn
only by asking for it: a page that reconnects by itself must not take a second hour.
A player who fell silent finds the rest of the same turn, unless somebody else has
played since. Until then their stream may still be running; the next player's coming
ends it (session_ticket.rs), so two never play at once.

A turn is kept for good only once its page has shown the machine's picture. One that has
had none for PICTURE_SECS goes to whoever asks next: a robot, or a browser whose network
lets no stream through, would else keep people waiting for up to an hour. Time in a hidden
tab does not count, and with nobody else there the page may go on trying.

A `shared` station (the printer) has no turns: everybody uses it together.

With both rules off this only knows who is playing what, which is what lets either
rule start with the visitors who are already here.
"""

from __future__ import annotations

import threading
import time
from collections.abc import Callable

TURN_SECS = 60 * 60
OFFER_SECS = 60
#: Added until the page has heard of its offer: a background tab asks once a minute.
OFFER_UNHEARD_SECS = 60
#: A background tab's timers run about once a minute.
ABSENT_SECS = 90
#: Long enough for a page that has to change to the other transport (spa/src/three/transportRoute.ts).
PICTURE_SECS = 30
#: A page that says it closes may only be reloading. It keeps its place this long.
RETURN_SECS = 20
#: How long an ended turn is remembered.
OVER_SECS = 2 * 60 * 60
MAX_LINE = 50
#: Places in one line for one network address: a household or a class, not a script.
MAX_LINE_PER_ADDRESS = 8
MAX_PLAYERS = 1000


class _Station:
    def __init__(self):
        self.players: dict[str, float] = {}  # visitor -> last heard of, in order of arrival
        self.exempt: set[str] = set()  # the players who are admins
        self.holder: str | None = None
        self.until = 0.0
        #: Since when the holder looks at a page without a picture; None once there was one.
        self.dark: float | None = None
        self.dark_hidden = False  # ... but the tab is hidden, and the time stands still
        self.offered: str | None = None
        self.offer_until = 0.0
        self.offer_heard = False
        self.offer_seen = 0.0  # when the page with the offer was last heard of
        self.left: dict[str, float] = {}  # players who fell silent -> the end of their turn
        self.line: dict[str, list] = {}  # visitor -> [last heard of, address], in order
        self.over: dict[str, tuple[str, float]] = {}  # visitor -> (ended | missed, when)

    def empty(self) -> bool:
        return not (self.players or self.holder or self.offered or self.line or self.over or self.left)


class Turns:
    def __init__(
        self,
        turns_on: Callable[[], bool],
        no_room: Callable[[str], bool],
        clock: Callable[[], float] = time.time,
        shared: frozenset = frozenset(),
    ):
        self._turns_on = turns_on
        self._shared = shared
        self._no_room = no_room
        self._clock = clock
        self._lock = threading.Lock()
        self._stations: dict[str, _Station] = {}

    def _on(self, station: str) -> bool:
        return station not in self._shared and self._turns_on()

    # ---- what a visitor's page asks ----------------------------------------

    def ask(
        self, station: str, visitor: str, *, join=False, exempt=False, address="", picture=None, hidden=False
    ) -> dict:
        """The page is open, or connecting. `join` is the visitor's own press. `picture`:
        whether the page has shown the machine yet; None from a request that cannot tell."""
        now = self._clock()
        with self._lock:
            s = self._stations.setdefault(station, _Station())
            on = self._on(station)
            self._sweep(s, now, on)
            if on and not exempt and s.holder != visitor and self._in_vain(s, now):
                s.players.pop(s.holder, None)
                s.holder = None
                self._sweep(s, now, on)
            out = self._answer(station, s, visitor, now, on, join, exempt, address)
            if s.holder == visitor and picture is not None:
                self._looked(s, now, picture, hidden)
            if s.empty():
                del self._stations[station]
            return out

    def leave(self, station: str, visitor: str) -> None:
        with self._lock:
            s = self._stations.get(station)
            if s is None:
                return
            heard = self._clock() - ABSENT_SECS + RETURN_SECS
            if visitor in s.players:
                s.players[visitor] = min(s.players[visitor], heard)
            if visitor == s.offered:
                s.offer_seen = min(s.offer_seen, heard)
            if visitor in s.line:
                s.line[visitor][0] = min(s.line[visitor][0], heard)

    def plays(self, station: str, visitor: str, *, exempt=False) -> bool:
        """Whether this visitor may act on the station now. Changes nothing."""
        now = self._clock()
        with self._lock:
            on = self._on(station)
            s = self._stations.get(station)
            if s is not None:
                self._sweep(s, now, on)
            if exempt:
                return True
            if on:
                return s is not None and s.holder == visitor
            return bool(s and s.players) or not self._no_room(station)

    def awake(self, station: str) -> bool:
        """Whether somebody is playing it, so that one more viewer wakes nothing."""
        with self._lock:
            s = self._stations.get(station)
            if s is not None:
                self._sweep(s, self._clock(), self._on(station))
            return bool(s and s.players)

    # ---- the rules ----------------------------------------------------------

    def _answer(self, station, s, visitor, now, on, join, exempt, address) -> dict:
        if exempt:
            s.players[visitor] = now
            s.exempt.add(visitor)
            return self._free(s, visitor)
        if not on:
            if s.players or not self._no_room(station):
                if visitor in s.players or len(s.players) < MAX_PLAYERS:
                    s.players[visitor] = now
                return self._free(s, visitor)
            return {"state": "resting"}
        if s.holder == visitor:
            s.players[visitor] = now
            return self._playing(s, now)
        if s.offered == visitor:
            if join:
                return self._start(s, visitor, now)
            s.offer_seen = now
            if not s.offer_heard:
                s.offer_heard, s.offer_until = True, now + OFFER_SECS
            return {"state": "ready", "secondsLeft": _secs(s.offer_until - now)}
        if visitor in s.line:
            s.line[visitor][0] = now
            return self._waiting(s, visitor, now)
        mark = s.over.get(visitor)
        if mark and not join:
            return {"state": "over", "reason": mark[0], "waiting": len(s.line), "inUse": bool(s.holder or s.offered)}
        if not (s.holder or s.offered or s.line):
            if not s.players and self._no_room(station):
                return {"state": "resting"}
            return self._start(s, visitor, now)
        same = sum(1 for _, where in s.line.values() if address and where == address)
        if len(s.line) >= MAX_LINE or same >= MAX_LINE_PER_ADDRESS:
            return {"state": "full", "waiting": len(s.line)}
        s.over.pop(visitor, None)
        s.line[visitor] = [now, address]
        return self._waiting(s, visitor, now)

    @staticmethod
    def _looked(s, now, picture, hidden) -> None:
        """What the holder's page says of its picture. The first one settles it for this turn."""
        if picture:
            s.dark = None
        elif s.dark is not None and s.dark_hidden and not hidden:
            s.dark = now
        s.dark_hidden = hidden

    @staticmethod
    def _in_vain(s, now) -> bool:
        return bool(s.holder) and s.dark is not None and not s.dark_hidden and now - s.dark >= PICTURE_SECS

    @staticmethod
    def _free(s, visitor) -> dict:
        """`others`: who else is at it now, for a page that would change what they all see."""
        others = sum(1 for v in s.players if v != visitor)
        return {"state": "free"} | ({"others": others} if others else {})

    def _start(self, s, visitor, now) -> dict:
        s.offered = None
        s.over.pop(visitor, None)
        s.holder, s.until = visitor, s.left.get(visitor, now + TURN_SECS)
        s.dark, s.dark_hidden = now, False
        s.left.clear()
        s.players = {v: t for v, t in s.players.items() if v in s.exempt}
        s.players[visitor] = now
        return self._playing(s, now)

    @staticmethod
    def _playing(s, now) -> dict:
        waiting = len(s.line) + (1 if s.offered else 0)
        return {"state": "playing", "until": s.until, "secondsLeft": _secs(s.until - now), "waiting": waiting}

    @staticmethod
    def _waiting(s, visitor, now) -> dict:
        ahead = list(s.line).index(visitor)
        # The longest it can take: everybody ahead uses all of their time.
        wait = ahead * (TURN_SECS + OFFER_SECS)
        if s.holder:
            wait += s.until - now
        elif s.offered:
            wait += s.offer_until - now + TURN_SECS
        place = ahead + 1 + (1 if s.offered else 0)
        return {"state": "waiting", "place": place, "waiting": len(s.line), "atMostSeconds": _secs(wait)}

    def _sweep(self, s, now, on) -> None:
        """Everything that time alone changes."""
        gone = [v for v, t in s.players.items() if now - t > ABSENT_SECS]
        for v in gone:
            del s.players[v]
            s.exempt.discard(v)
        if not on:
            s.holder = s.offered = None
            s.line.clear()
            s.over.clear()
            s.left.clear()
            return
        for v in [v for v, (t, _) in s.line.items() if now - t > ABSENT_SECS]:
            del s.line[v]
        if s.holder and (now >= s.until or s.holder not in s.players):
            s.left[s.holder] = s.until
            s.players.pop(s.holder, None)
            s.holder = None
        for v in [v for v, until in s.left.items() if now >= until]:
            s.over[v] = ("ended", s.left.pop(v))
        for v in [v for v, (_, t) in s.over.items() if now - t > OVER_SECS]:
            del s.over[v]
        if s.offered and (now >= s.offer_until or now - s.offer_seen > ABSENT_SECS):
            s.over[s.offered] = ("missed", now)
            s.offered = None
        if s.holder or s.offered:
            return
        if s.line:
            s.offered = next(iter(s.line))
            s.offer_seen = s.line.pop(s.offered)[0]
            s.offer_heard, s.offer_until = False, now + OFFER_SECS + OFFER_UNHEARD_SECS
            return
        # Turns were just switched on: whoever came first plays on, with a whole hour.
        first = next((v for v in s.players if v not in s.exempt), None)
        if first:
            self._start(s, first, now)

    # ---- for the admin page, and across a restart ---------------------------

    def summary(self) -> dict:
        now = self._clock()
        with self._lock:
            rows = []
            for name, s in list(self._stations.items()):
                self._sweep(s, now, self._on(name))
                if s.empty():
                    del self._stations[name]
                    continue
                waiting = len(s.line) + (1 if s.offered else 0)
                if s.players or waiting:
                    left = _secs(s.until - now) if s.holder else None
                    rows.append({"station": name, "players": len(s.players), "waiting": waiting, "secondsLeft": left})
            rows.sort(key=lambda r: (-r["waiting"], -r["players"], r["station"]))
            return {
                "stations": rows,
                "inUse": sum(1 for r in rows if r["players"]),
                "players": sum(r["players"] for r in rows),
                "waiting": sum(r["waiting"] for r in rows),
            }

    def dump(self) -> dict:
        with self._lock:
            return {
                name: {
                    "players": list(s.players),
                    "exempt": sorted(s.exempt),
                    "holder": s.holder,
                    "until": s.until,
                    "picture": s.dark is None,
                    "offered": s.offered,
                    "line": [[v, row[1]] for v, row in s.line.items()],
                    "left": dict(s.left),
                    "over": {v: list(row) for v, row in s.over.items()},
                }
                for name, s in self._stations.items()
            }

    def load(self, doc: dict) -> None:
        """The stations of a server that has just stopped. Their pages have
        ABSENT_SECS from now to say that they are still open."""
        now = self._clock()
        with self._lock:
            for name, row in doc.items():
                s = _Station()
                s.players = dict.fromkeys(row["players"], now)
                s.exempt = set(row["exempt"])
                s.holder, s.until = row["holder"], float(row["until"])
                s.dark = None if row.get("picture", True) else now
                s.offered, s.offer_until, s.offer_seen = row["offered"], now + OFFER_SECS, now
                s.left = {v: float(until) for v, until in row.get("left", {}).items()}
                s.line = {v: [now, address] for v, address in row["line"]}
                s.over = {v: (str(why), float(at)) for v, (why, at) in row["over"].items()}
                self._stations[name] = s


def _secs(value: float) -> int:
    return max(0, round(value))
