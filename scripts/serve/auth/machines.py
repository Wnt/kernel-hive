"""Who may use each machine: everyone, invited visitors only, or nobody.

A machine that is not open to a visitor stays in the hall and in the collection as
a picture and a card; serve/station_access.py keeps it from being used. An admin
moves one at /admin/machines while the server runs. Like the other switches this
lives in auth-state.json, so a restart keeps it, and is held in memory because
every request for a station asks for it.
"""

from __future__ import annotations

from .service import AuthError
from .store import iso, now

EVERYONE, INVITED, NOBODY = POSITIONS = ("everyone", "invited", "nobody")
#: Where a machine stands until an admin has moved it. Not named: everyone.
DEFAULTS = {"craystation": INVITED, "crayconsole": INVITED, "win11": INVITED}
#: The roles an invitation gives. A walk-in signed up without one.
INVITED_ROLES = ("viewer", "admin")
AUDIT_KEEP = 200


class MachineAccess:
    def __init__(self, store):
        self.store = store
        block = store.snapshot().get("machines")
        moved = block.get("moved") if isinstance(block, dict) else None
        self._moved = {}
        for station, row in moved.items() if isinstance(moved, dict) else ():
            to = row.get("to") if isinstance(row, dict) else None
            # What cannot be read is closed, not open.
            at = str(row.get("at", "")) if isinstance(row, dict) else ""
            self._moved[station] = {"to": to if to in POSITIONS else NOBODY, "at": at}

    def of(self, station: str) -> str:
        row = self._moved.get(station)
        return row["to"] if row else DEFAULTS.get(station, EVERYONE)

    def moved_at(self, station: str) -> str:
        return self._moved.get(station, {}).get("at", "")

    def restricted(self) -> dict:
        """Station id -> its position, for those that are not open to everyone."""
        moved = self._moved
        return {s: to for s in sorted({*DEFAULTS, *moved}) if (to := self.of(s)) != EVERYONE}

    def refusal(self, station: str, user: dict | None) -> str:
        """The position that keeps this caller out, or "" when nothing does."""
        to = self.of(station)
        if to == NOBODY or (to == INVITED and (user or {}).get("role") not in INVITED_ROLES):
            return to
        return ""

    def change(self, admin: dict, station: str, to) -> None:
        if to not in POSITIONS:
            raise AuthError(f"the position must be one of: {', '.join(POSITIONS)}")
        with self.store.mutate() as doc:
            block = doc.get("machines")
            audit = block.get("audit") if isinstance(block, dict) else None
            audit = audit if isinstance(audit, list) else []
            at, was = iso(now()), self.of(station)
            after = {**self._moved, station: {"to": to, "at": at}}
            if POSITIONS.index(to) > POSITIONS.index(was):
                self._moved = after  # it is closed even if the write below fails
            entry = {"at": at, "admin": admin["id"], "station": station, "to": to}
            doc["machines"] = {"moved": after, "audit": [*audit, entry][-AUDIT_KEEP:]}
        self._moved = after
