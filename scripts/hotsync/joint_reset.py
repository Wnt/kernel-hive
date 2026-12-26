#!/usr/bin/env python3
"""Puts the PalmPilot and its PC back together, so that no memo waits on one for the other.

reset-tile.sh hands a reset of either machine to this first, so that the Restore button and
the reset after an hour (idle_reset.py) both come here. Machines that have not synced since
their last reset are independent, and only the one asked for is put back. After a sync both
are, with the cable cut from before the first until after the second. When one of them
fails, the cable stays cut, and the next reset of either tries both again.

Usage: joint_reset.py has STATION            exit 0 when the station is an end of the cable
       joint_reset.py reset STATION SCRIPT   SCRIPT is reset-tile.sh
"""

from __future__ import annotations

import fcntl
import json
import os
import subprocess
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from cable import State  # noqa: E402

CONFIG = os.environ.get("KH_CABLE", os.path.join(os.path.dirname(os.path.abspath(__file__)), "cable.json"))
RESET_S = 85  # each; ops_server.py gives the two together 180 s
SETTLE_S = 0.3  # the cable drops what it had read before the cut
AWAKE_S = 20.0  # how long the partner is kept awake for its reset (idle.rs: a lease lasts 90 s)
LEASE_TTL = 90.0
WAKE_S = 3.0


def config() -> dict:
    with open(CONFIG, encoding="utf-8") as f:
        return json.load(f)


def partners(cfg: dict) -> dict[str, str]:
    a, b = (e["station"] for e in cfg["ends"].values())
    return {a: b, b: a}


def running(cfg: dict, station: str) -> bool:
    """A stopped station starts from its golden: nothing to put back. When in doubt, it runs."""
    if cfg.get("rig"):
        return True
    got = subprocess.run(
        ["systemctl", "is-active", f"streamhost@{station}.service"], capture_output=True, text=True, check=False
    )
    return got.stdout.strip() != "inactive"


def wake(cfg: dict, station: str) -> None:
    """A paused emulator would be restarted instead of restored. Its daemon wakes it."""
    lease = os.path.join(cfg["lease_dir"], f"{station}.lease")
    try:
        with open(lease, "a", encoding="ascii"):
            then = time.time() - LEASE_TTL + AWAKE_S
            os.utime(lease, (then, then))
    except OSError:
        return
    time.sleep(WAKE_S)


def reset(station: str, script: str, cfg: dict | None = None) -> int:
    cfg = cfg or config()
    state = State(cfg["state_dir"])
    os.makedirs(cfg["state_dir"], exist_ok=True)
    lock = os.open(os.path.join(cfg["state_dir"], "lock"), os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    with open(lock, "r+", encoding="ascii") as held:
        fcntl.flock(held, fcntl.LOCK_EX)
        state.cut()
        time.sleep(SETTLE_S)
        both = state.joined() is not None
        partner = partners(cfg)[station]
        todo = [station]
        if both and running(cfg, partner):
            wake(cfg, partner)
            todo.append(partner)
        env = {**os.environ, "KH_JOINT": "1"}
        codes = [
            subprocess.run(["/bin/bash", script, s], env=env, timeout=RESET_S, check=False).returncode for s in todo
        ]
        if any(codes) and both:
            print(f"reset {station}: the HotSync cable stays cut until both machines are put back", file=sys.stderr)
            return next(c for c in codes if c)
        state.clear()
        return codes[0]


if __name__ == "__main__":
    if sys.argv[1] == "has":
        sys.exit(0 if sys.argv[2] in partners(config()) else 1)
    sys.exit(reset(sys.argv[2], sys.argv[3]))
