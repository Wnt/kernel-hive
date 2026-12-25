"""The visitor sign-in switch: does the listed collection need an account?

Off (the default): the museum as it has always been. A stranger gets a copy of a
walk-in machine for a while, and the collection itself is for signed-in people.
On: a visitor uses every listed station without signing in. Which routes that
means is `audience.Collection`; this is only the position of the switch.

An admin moves it at /admin/walkin while the server runs, and it takes effect at
the next request. It lives in auth-state.json, so a restart keeps it, and the
position is held in memory because every gated request asks for it. Admin routes
and sign-in for existing accounts are the same in both positions.

Closing it refuses every new page, stream and reconnect at once. It cannot cut a
stream that is already connected: a station checks its ticket once, at connect.
"""

from __future__ import annotations

from .service import AuthError
from .store import iso, now

AUDIT_KEEP = 50


class CollectionSwitch:
    def __init__(self, store):
        self.store = store
        block = store.snapshot().get("collection")
        self._open = isinstance(block, dict) and block.get("open") is True

    def is_open(self) -> bool:
        return self._open

    def set_open(self, admin: dict, value) -> dict:
        if not isinstance(value, bool):
            raise AuthError("open must be true or false")
        with self.store.mutate() as doc:
            block = doc.get("collection")
            audit = block.get("audit") if isinstance(block, dict) else None
            audit = audit if isinstance(audit, list) else []
            entry = {"at": iso(now()), "admin": admin["id"], "from": self._open, "to": value}
            doc["collection"] = {"open": value, "audit": [*audit, entry][-AUDIT_KEEP:]}
            if not value:
                self._open = False  # closing holds even if the write below fails
        self._open = value
        return self.status()

    def status(self) -> dict:
        return {"open": self._open}
