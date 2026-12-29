"""A full museum: turns at the machines, the load guard, and the host's meters.

This is the half that talks to browsers. The rules are in turns.py, the numbers in
hostload.py, and the switches in auth/limits.py; both are off by default, and then
every request here is answered as if this file did not exist.

  POST /turn {station, do: here|join|leave}
      An open station page says it is there, and is told what it may do:
      free | playing | waiting | ready | over | resting | full (turns.py), or invited |
      nobody when the machine is closed to the caller (station_access.py).
  GET /signal/<station>.json, POST /webrtc/<station>/offer, POST /restore/<station>
      are refused (423) to a visitor the rules keep out. `?watch=1` on the first is
      the 3D hall's picture of a machine one walks past: it takes no turn, wakes
      nothing under the load guard, and its session takes no input.
  POST /auth/capacity/{status,history,limits,visitors,visits,links}
      the admin page (dispatched, and fenced to admins, by auth/routes.py).

A visitor is their account, or a random cookie while the collection needs none.
Deleting the cookie makes a new visitor, who stands at the end of the line. An admin
always gets in and takes nobody's turn. The LAN listener knows no visitors and keeps
nobody out.

The page ends its own hour, and the station closes the session a moment later
whatever the page does (`until` in the ticket, session_ticket.rs). On the WebRTC
fallback the station stops the input at that time; the picture ends with the page.
"""

from __future__ import annotations

import json
import os
import re
import secrets
import sys
import time
from dataclasses import dataclass, field
from http.cookies import CookieError, SimpleCookie
from urllib.parse import parse_qs, urlparse

import hostload
import hosts
import loadtest
import mfp_route
import signal_route
import station_sounds
import visits
from auth import audience, gate
from auth import routes as auth_routes
from clientip import client_ip
from config import HOSTLOAD_DB, TURNS_STATE, VISITS_DB, WEBROOT
from links import Links
from static_files import MIME
from turns import Turns

VISIT_COOKIE = "osg_visit"
VISIT_SECS = 7 * 24 * 3600
_VISIT = re.compile(r"[A-Za-z0-9_-]{22}")
#: The page gets this long to say goodbye before the station closes the session.
CUT_SECS = 20
#: How long a passer-by's picture may run before it is asked for again.
WATCH_SECS = 600
HOURS = (6, 12, 24, 48)
#: Whether an admin can switch the turns on. False until every station runs the daemon that
#: ends a session at the end of its turn, and when the next player comes.
TURNS_READY = True
#: The printer is used by everybody together (docs/lab/HPM477-STATION-BRIEF.md).
SHARED = frozenset({"hpm477"})
_ACTS = re.compile(r"/(?:restore/([a-z0-9][a-z0-9-]*)|webrtc/([a-z0-9][a-z0-9-]*)/offer)")

mfp_route.LIMITS.setdefault("turn-ip", (4.0, 80.0))


@dataclass
class Admission:
    ok: bool = True
    until: int = 0
    view: bool = False
    answer: dict = field(default_factory=dict)


@dataclass
class _Visitor:
    id: str
    exempt: bool
    role: str = "guest"
    #: A Set-Cookie header, when the browser had none yet.
    cookie: str = ""


class Capacity:
    def __init__(self, load: hostload.HostLoad | None = None, state=TURNS_STATE):
        self.limits = None
        self.load = load
        self.saturation = None
        self.turns = Turns(self._turns_on, self.no_room, shared=SHARED)
        self.door = visits.Door(None, hosts.ours())
        self._state = state
        #: What keeps a caller from a machine altogether (serve/station_access.py).
        self.closed = lambda _handler, _station: ""
        self._saved = ""

    def start(self, limits, run=hostload.run) -> None:
        self.limits = limits
        if self.load is None:
            self.load = hostload.HostLoad(HOSTLOAD_DB)
        self.door.store = visits.Visits(VISITS_DB, before=hosts.PASSKEY_HOST)
        self.door.links = Links(limits.store, gate, WEBROOT)
        self.saturation = hostload.Saturation(self.load, limits.wait_limit)
        self._restore()
        run(self.load, self._after_reading)

    def _turns_on(self) -> bool:
        return self.limits is not None and self.limits.turns()

    def host_full(self) -> bool:
        return self.limits is not None and self.limits.guard() and self.saturation.is_full()

    def no_room(self, station: str) -> bool:
        """Whether the load guard keeps this station asleep. One that is heard playing is awake
        already, kept so by those who listen to it in the hall: sitting down at it wakes nothing."""
        return self.host_full() and not station_sounds.sounding(station)

    def _after_reading(self) -> None:
        self.saturation.update()
        self._save()

    # ---- across a restart ----------------------------------------------------

    def _save(self) -> None:
        text = json.dumps(self.turns.dump())
        if text == self._saved:
            return
        tmp = self._state.with_suffix(".tmp")
        fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
        with os.fdopen(fd, "w") as out:
            out.write(text)
        os.replace(tmp, self._state)
        self._saved = text

    def _restore(self) -> None:
        try:
            # After a longer stop than this nobody is still at a machine.
            if time.time() - self._state.stat().st_mtime < 3600:
                self.turns.load(json.loads(self._state.read_text()))
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
            sys.stderr.write(f"[serve] turns not carried over: {type(exc).__name__}: {exc}\n")

    # ---- who ------------------------------------------------------------------

    @staticmethod
    def _visit_id(handler) -> str:
        try:
            morsel = SimpleCookie(handler.headers.get("Cookie") or "").get(VISIT_COOKIE)
        except CookieError:
            return ""
        return morsel.value if morsel and _VISIT.fullmatch(morsel.value) else ""

    def new_visit(self, handler) -> str:
        """The Set-Cookie header for a guest who has none, or ""."""
        return "" if self._visit_id(handler) else _cookie(secrets.token_urlsafe(16))

    def _visitor(self, handler, user) -> _Visitor:
        if user:
            return _Visitor(f"user:{user['id']}", user["role"] == "admin", user["role"])
        visit = self._visit_id(handler)
        if visit:
            return _Visitor(f"guest:{visit}", False)
        visit = secrets.token_urlsafe(16)
        return _Visitor(f"guest:{visit}", False, cookie=_cookie(visit))

    @staticmethod
    def _user(handler, auth):
        return auth.user_for_token(auth_routes.session_token(handler))

    # ---- what a visitor asks ---------------------------------------------------

    def handle(self, handler, auth) -> None:
        """POST /turn. The caller has passed the gate."""

        def reply(code, obj, extra=None):
            handler._send(code, json.dumps(obj), MIME[".json"], cache=False, extra=extra)

        body, err = handler.read_json_body(1024)
        if err:
            return reply(err[0], {"error": err[1]})
        station, do = (body.get("station"), body.get("do")) if isinstance(body, dict) else (None, None)
        if not isinstance(station, str) or do not in ("here", "join", "leave"):
            return reply(400, {"error": "expected a station and what to do"})
        if not handler.public or self.limits is None:
            return reply(200, {"state": "free"})
        address = _address(handler)
        if not mfp_route.BUCKETS.allow(address, "turn-ip"):
            return reply(429, {"error": "try again shortly"}, {"Retry-After": "5"})
        user = self._user(handler, auth)
        path = f"/signal/{station}.json"
        if (
            audience.station_of(path) != station
            or not gate.allows(path, user)
            or station not in signal_route.load_tiles()
        ):
            return reply(404, {"error": "unknown station"})
        if shut := self.closed(handler, station):
            return reply(200, {"state": shut})
        who = self._visitor(handler, user)
        if do == "leave":
            self.turns.leave(station, who.id)
            return reply(200, {"state": "left"})
        out = self.turns.ask(
            station,
            who.id,
            join=do == "join",
            exempt=who.exempt,
            address=address,
            # A page from before it was asked says nothing, and keeps its turn as it did.
            picture=body.get("picture") is not False,
            hidden=body.get("hidden") is True,
        )
        out.pop("until", None)
        plays = out["state"] in ("free", "playing")
        if not (plays and body.get("hidden")):
            waits = out["state"] == "waiting"
            self.door.note(handler, who.id, who.role, address, station=station if plays else "", waiting=waits)
        return reply(200, out, {"Set-Cookie": who.cookie} if who.cookie else None)

    def visit(self, handler, auth) -> None:
        """POST /visit {from, via, came, hall, did, as}: a page is open and looked at (serve/visits.py)."""
        body, err = handler.read_json_body(4096)
        if err or not isinstance(body, dict):
            return handler._send(400, json.dumps({"error": "expected an object"}), MIME[".json"], cache=False)
        cookie = ""
        if handler.public and self.limits is not None and mfp_route.BUCKETS.allow(_address(handler), "turn-ip"):
            who = self._visitor(handler, self._user(handler, auth))
            cookie = who.cookie
            self.door.note(handler, who.id, who.role, _address(handler), body)
        extra = {"Set-Cookie": cookie} if cookie else None
        said = {"ok": True, "counted": False} if loadtest.is_test(handler.headers) else {"ok": True}
        return handler._send(200, json.dumps(said), MIME[".json"], cache=False, extra=extra)

    def used(self, handler, user, body: dict) -> None:
        """The clicks and key presses of a /usage report, beside usage.py's own totals."""
        counts = visits.counts_of(body)
        if handler.public and self.limits is not None and counts:
            who = self._visitor(handler, user)
            # Without the cookie it would be a visitor of its own.
            if not who.cookie:
                self.door.note(handler, who.id, who.role, _address(handler), counts=counts)

    def touched(self, handler, auth, station: str) -> bool:
        """Something was done to the printer (its panel, a door, its print button) or to a machine's reset."""
        if not handler.public or self.door.store is None or loadtest.is_test(handler.headers):
            return False
        who = self._visitor(handler, self._user(handler, auth))
        return not who.cookie and self.door.store.touched(who.id, station)

    def was_reset(self, handler, auth, station: str) -> None:
        """A visitor put a machine back to its beginning."""
        if self.touched(handler, auth, station):
            self.door.store.at_machine(station, "reset", 1, int(time.time()))

    def admit(self, handler, auth, station: str) -> Admission:
        """Whether this caller gets the station's signaling document, and for how long."""
        if not handler.public or self.limits is None or station.startswith("walkin-"):
            return Admission()
        if parse_qs(urlparse(handler.path).query).get("watch") == ["1"]:
            if not self.turns.awake(station) and self.no_room(station):
                return Admission(ok=False, answer={"error": "resting", "state": "resting"})
            if not self._turns_on() or station in SHARED:
                return Admission()
            return Admission(until=int(time.time()) + WATCH_SECS, view=True)
        if station not in signal_route.load_tiles():
            return Admission()  # the 404 is the signal route's to give
        who = self._visitor(handler, self._user(handler, auth))
        got = self.turns.ask(station, who.id, exempt=who.exempt, address=_address(handler))
        if got["state"] == "free":
            return Admission()
        if got["state"] == "playing":
            return Admission(until=int(got["until"]) + CUT_SECS)
        return Admission(ok=False, answer={"error": "not your turn", **got})

    def refuses(self, handler, auth, path: str) -> bool:
        """Whether an act on a station (its reset, the fallback's offer) is kept from this caller."""
        if not handler.public or self.limits is None:
            return False
        act = _ACTS.fullmatch(path)
        station = act.group(act.lastindex) if act else ""
        if not station or station.startswith("walkin-"):
            return False
        who = self._visitor(handler, self._user(handler, auth))
        return not self.turns.plays(station, who.id, exempt=who.exempt)

    # ---- the admin page ----------------------------------------------------------

    def admin(self, leaf: str, user: dict, body: dict) -> tuple[int, dict]:
        if leaf == "limits":
            if not TURNS_READY and body.get("turns"):
                return 409, {"error": "this switch is not ready for use yet"}
            self.limits.change(user, body)
            self.saturation.update()
        elif leaf == "visitors":
            return self.door.report(body)
        elif leaf == "visits":
            return self.door.visits(body)
        elif leaf == "links":
            return self.door.change_links(user, body)
        elif leaf == "history":
            hours = body.get("hours")
            return (200, self.load.history(hours)) if hours in HOURS else (400, {"error": "no such range"})
        elif leaf != "status":
            return 404, {"error": "no such endpoint"}
        return 200, {
            **self.limits.status(),
            "turnsReady": TURNS_READY,
            "hostFull": self.saturation.is_full(),
            "now": self.load.now(),
            "waiting": self.load.waiting(),
            "opensBelow": round(self.limits.wait_limit() * hostload.RELEASE_SHARE),
            "tenMinutes": self.load.ten_minutes(),
            "live": self.turns.summary(),
        }


def _address(handler) -> str:
    peer = handler.client_address[0] if handler.client_address else None
    return client_ip(peer, handler.headers.get("X-Forwarded-For"))


def _cookie(visit: str) -> str:
    return f"{VISIT_COOKIE}={visit}; Path=/; Max-Age={VISIT_SECS}; HttpOnly; Secure; SameSite=Lax"
