"""The two switches for a full museum, and the load guard's limit.

  * `turns`: one visitor at a time on a machine, an hour each (serve/turns.py).
  * `guard`: no new machines while those running wait for a core `waitLimit` percent of
    the time they want one, over a minute (serve/hostload.py).

Both are off until an admin moves them at /admin/capacity, while the server runs.
Like the visitor sign-in switch they live in auth-state.json, so a restart keeps
them, and are held in memory because every connection asks for them.
"""

from __future__ import annotations

from .service import AuthError
from .store import iso, now

AUDIT_KEEP = 50
WAIT_LIMIT = 30
WAIT_LIMITS = range(5, 96)


class Limits:
    def __init__(self, store):
        self.store = store
        block = store.snapshot().get("limits")
        block = block if isinstance(block, dict) else {}
        limit = block.get("waitLimit")
        self._now = {
            "turns": block.get("turns") is True,
            "guard": block.get("guard") is True,
            "waitLimit": limit if type(limit) is int and limit in WAIT_LIMITS else WAIT_LIMIT,
        }

    def turns(self) -> bool:
        return self._now["turns"]

    def guard(self) -> bool:
        return self._now["guard"]

    def wait_limit(self) -> int:
        return self._now["waitLimit"]

    def status(self) -> dict:
        return dict(self._now)

    def change(self, admin: dict, asked: dict) -> dict:
        """Any of the three, by name; what is not named stays as it is."""
        new = {}
        for name in ("turns", "guard"):
            if name in asked:
                if not isinstance(asked[name], bool):
                    raise AuthError(f"{name} must be true or false")
                new[name] = asked[name]
        if "waitLimit" in asked:
            limit = asked["waitLimit"]
            if type(limit) is not int or limit not in WAIT_LIMITS:
                raise AuthError(f"the limit is a whole number from {WAIT_LIMITS[0]} to {WAIT_LIMITS[-1]}")
            new["waitLimit"] = limit
        if not new:
            raise AuthError("nothing to change")
        with self.store.mutate() as doc:
            block = doc.get("limits")
            audit = block.get("audit") if isinstance(block, dict) else None
            audit = audit if isinstance(audit, list) else []
            after = {**self._now, **new}
            entry = {"at": iso(now()), "admin": admin["id"], "to": new}
            doc["limits"] = {**after, "audit": [*audit, entry][-AUDIT_KEEP:]}
        self._now = after
        return self.status()
