"""Two clocks behind the visitor counts: the deeds the operations service saw on the box
(lab_events.py), and the numbers of other sites that it reads every hour (outside.py)."""

from __future__ import annotations

import sys
import threading
import time

import ops_client
import outside

TICK_SECS = 10.0


class LabFeed:
    def __init__(self, store, call=ops_client.call):
        self._store = store
        self._call = call
        self._token = ""
        self._seq = 0

    def tick(self) -> int:
        """How many deeds were given to a visitor. Those nobody was there for are left out."""
        got = self._call("deeds", self._token, self._seq, timeout=10.0)
        if got["token"] != self._token:
            self._token, self._seq = got["token"], 0
        given = 0
        for seq, t, station, what, n in got["rows"]:
            given += self._store.at_machine(station, what, n, t)
            self._seq = seq
        return given


def _every(secs: float, name: str, act) -> None:
    def run() -> None:
        quiet = False
        while True:
            time.sleep(secs)
            try:
                act()
                quiet = False
            except Exception as exc:  # noqa: BLE001 - the next round asks again
                if not quiet:
                    sys.stderr.write(f"[serve] {name}: {type(exc).__name__}: {exc}\n")
                quiet = True

    threading.Thread(target=run, daemon=True, name=name).start()


def start(door, db) -> None:
    """On the box only: a development copy has no operations service and asks nobody."""
    if not ops_client.enabled() or door.store is None:
        return
    door.outside = outside.Outside(db)
    _every(TICK_SECS, "deeds", LabFeed(door.store).tick)
    _every(6 * TICK_SECS, "outside", lambda: door.outside.take(ops_client.call("outside", timeout=10.0)))
