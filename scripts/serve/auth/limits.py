"""The two switches for a full museum, and the load guard's limit.

  * `turns`: one visitor at a time on a machine, an hour each (serve/turns.py).
  * `guard`: no new machines while the host's CPU has been over `cpuLimit` percent
    for ten minutes on average (serve/hostload.py).

Both are off until an admin moves them at /admin/capacity, while the server runs.
Like the visitor sign-in switch they live in auth-state.json, so a restart keeps
them, and are held in memory because every connection asks for them.
"""

from __future__ import annotations

from .service import AuthError
from .store import iso, now

AUDIT_KEEP = 50
CPU_LIMIT = 90
CPU_LIMITS = range(50, 101)


class Limits:
    def __init__(self, store):
        self.store = store
        block = store.snapshot().get("limits")
        block = block if isinstance(block, dict) else {}
        limit = block.get("cpuLimit")
        self._now = {
            "turns": block.get("turns") is True,
            "guard": block.get("guard") is True,
            "cpuLimit": limit if type(limit) is int and limit in CPU_LIMITS else CPU_LIMIT,
        }

    def turns(self) -> bool:
        return self._now["turns"]

    def guard(self) -> bool:
        return self._now["guard"]

    def cpu_limit(self) -> int:
        return self._now["cpuLimit"]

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
        if "cpuLimit" in asked:
            limit = asked["cpuLimit"]
            if type(limit) is not int or limit not in CPU_LIMITS:
                raise AuthError(f"the CPU limit is a whole number from {CPU_LIMITS[0]} to {CPU_LIMITS[-1]}")
            new["cpuLimit"] = limit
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
