"""Who may use a machine, moved one machine at a time while the server runs.

The positions are auth/machines.py's; this is what they mean:

  invited   on the public listener the machine is refused (423) to a caller without
            an invitation, whatever the visitor sign-in switch says. Moving it here
            restarts the machine, which ends the sessions that are running.
  nobody    it is refused to admins and on the LAN as well, and stopped by the
            operations service (ops_server.py). That spends the tickets already
            handed out and leaves nothing for the other stations to connect to. A
            marker file keeps the unit from starting until the machine is put back,
            also after a reboot.

Refused are its signaling document, the WebRTC offer, its reset, what it printed
and the printer's hardware plane; POST /turn answers with the position (capacity.py), which is how a
page that is open at the machine learns of it. In either position there are no
walk-in copies of it. Its page, pictures, card and boot film stay. A page learns
what is closed to its visitor from /auth/state.

  POST /auth/stations/{status,access}   the admin page (fenced by auth/routes.py)
"""

from __future__ import annotations

import json
import re
import sys

import ops_client
import signal_route
import walkin_plane
from auth import routes as auth_routes
from auth.machines import EVERYONE, NOBODY, POSITIONS, MachineAccess
from static_files import MIME

_ID = "([a-z0-9][a-z0-9-]*)"
_USES = re.compile(
    rf"/(?:signal/{_ID}\.json|webrtc/{_ID}/offer|restore/{_ID}/?|prints/{_ID}(?:\.[a-z0-9]+)?(?:/.*)?|sounding/{_ID}|mfp/{_ID}/.*)"
)


class StationAccess:
    def __init__(self):
        self.machines = None
        self.auth = None

    def start(self, auth) -> None:
        self.auth = auth
        self.machines = MachineAccess(auth.store)
        walkin_plane.CLOSED_MACHINES = self.reapply

    def closed(self, handler, station: str) -> str:
        """The position that keeps this caller from the machine, or ""."""
        if self.machines is None:
            return ""
        if not handler.public:
            return NOBODY if self.machines.of(station) == NOBODY else ""
        return self.machines.refusal(station, self.auth.user_for_token(auth_routes.session_token(handler)))

    def closed_to(self, user) -> dict:
        """Station id -> position, for the machines this caller cannot use."""
        if self.machines is None:
            return {}
        return {s: to for s, to in self.machines.restricted().items() if self.machines.refusal(s, user)}

    def refuses(self, handler, path: str) -> bool:
        """Whether this request was for a machine closed to the caller, and is answered."""
        use = _USES.fullmatch(path)
        state = self.closed(handler, use.group(use.lastindex)) if use else ""
        if state:
            body = {
                "error": "this machine is not in use" if state == NOBODY else "for invited visitors",
                "state": state,
            }
            handler._send(423, json.dumps(body), MIME[".json"], cache=False)
        return bool(state)

    def reapply(self) -> None:
        """After either process has started again: the machines must agree with the positions."""
        for station, to in self.machines.restricted().items():
            self._apply(station, to, "stop" if to == NOBODY else "")

    @staticmethod
    def _apply(station: str, to: str, act: str) -> bool:
        """Move the machine and its copies. False: it did not happen."""
        steps = []
        if act and ops_client.enabled():
            steps.append(lambda: ops_client.call("station_unit", station, act, timeout=30.0))
        if walkin_plane.BROKER is not None:
            steps.append(lambda: walkin_plane.BROKER.set_withdrawn(station, to != EVERYONE))
        done = True
        for step in steps:
            try:
                step()
            except Exception as exc:  # noqa: BLE001 - told to the admin; the routes are closed either way
                sys.stderr.write(f"[serve] {station} to {to}: {type(exc).__name__}: {exc}\n")
                done = False
        return done

    # ---- the admin page ----------------------------------------------------------

    def admin(self, leaf: str, user: dict, body: dict) -> tuple[int, dict]:
        stations = {s for s in signal_route.load_tiles() if not s.startswith("walkin-")}
        problem = ""
        if leaf == "access":
            station, to = body.get("station"), body.get("access")
            # One that has left the collection since can still be put back.
            if not isinstance(station, str) or (station not in stations and not self.machines.moved_at(station)):
                return 404, {"error": "unknown station"}
            was = self.machines.of(station)
            self.machines.change(user, station, to)
            if not self._apply(station, to, _act(was, to)):
                problem = f"The new setting for {station} is in force, but the machine itself did not follow."
        elif leaf != "status":
            return 404, {"error": "no such endpoint"}
        units = self._units()
        rows = [
            {"id": s, "access": self.machines.of(s), "movedAt": self.machines.moved_at(s), "machine": units.get(s, "")}
            for s in sorted(stations | set(self.machines.restricted()))
        ]
        return 200, {"stations": rows, "problem": problem}

    @staticmethod
    def _units() -> dict:
        if not ops_client.enabled():
            return {}
        try:
            return ops_client.call("units", timeout=15.0)
        except ops_client.OpsError as exc:
            sys.stderr.write(f"[serve] {exc}\n")
            return {}


def _act(was: str, to: str) -> str:
    """What the move asks of the machine's unit; "" for nothing."""
    if to == NOBODY:
        return "stop"
    if was == NOBODY:
        return "start"
    return "restart" if POSITIONS.index(to) > POSITIONS.index(was) else ""
