"""A machine nobody has used for an hour goes back to its golden, once.

Runs inside the operations service (ops_server.py), over every station that has a
checkpoint (golden-manifest.json), and uses the gallery's own reset, reset-tile.sh.

Used means input: a key, a click, a movement of the pointer, a touch. Only looking on
does not count, so a page left open does not keep a machine from its reset. The station's
daemon keeps the time of the last input as the mtime of `<station>.input` in WAKE_DIR
(streamhost/src/last_input.rs); the printer's doors, trays and jobs are added here. The
reset removes the file, so a machine is put back once after use, not every hour.

One machine at a time, the longest unused first, GAP_SECS apart, and none while the
host's CPU is busy. Left alone are a machine that is out of use (WITHDRAWN) or stopped,
since a reset would start it, and one that somebody drives from outside the gallery (a
live wake lease). A machine that was paused is paused again by its daemon afterwards.
The PalmPilot and its PC count as one machine after a sync: they are put back together
(scripts/hotsync/joint_reset.py), an hour after the last use of either.

Nothing is owed after a reboot of the host: every guest then starts from its golden. A
restart of this service forgets only the count of failed tries.

LOG has one line per reset, and one when a machine is given up until its next use.
"""

from __future__ import annotations

import json
import os
import time
import urllib.request
from pathlib import Path

import hostload

IDLE_SECS = float(os.environ.get("OPS_IDLE_RESET_SECS", "3600"))  # 0 = off
WAKE_DIR = Path(os.environ.get("OPS_WAKE_DIR", "/run/streamhost/wake"))
STATIONS = Path(os.environ.get("OPS_STATIONS", "/data/vms/streamhost/stations"))
LOG = Path(os.environ.get("OPS_IDLE_RESET_LOG", "/data/vms/streamhost/serve/idle-reset.log"))
CABLE = Path(os.environ.get("OPS_CABLE", "/data/kernel-hive/scripts/hotsync/cable.json"))
TICK_SECS = 15.0
GAP_SECS = 20.0
#: Below the load guard's own limit (90): resets give way before visitors do.
BUSY_PERCENT = 80.0
TRIES = 3
RETRY_SECS = 600.0
LOG_MAX = 1 << 20

#: idle.rs LEASE_TTL. A lease is written this much short of it, so it lapses by itself
#: soon after the reset and the daemon pauses the guest again.
LEASE_TTL = 90.0
LEASE_SECS = 20.0
WAKE_SECS = 12.0


def _mtime(path: Path) -> float | None:
    try:
        return path.stat().st_mtime
    except OSError:
        return None


class IdleReset:
    def __init__(self, stations, reset, runs, withdrawn, idle=None, clock=time.time, sleep=time.sleep):
        self._stations = stations  # () -> {station: its loopback MFP port, or None}
        self._reset = reset  # station -> {"rc", "detail"}
        self._runs = runs  # station -> whether its unit is active
        self._withdrawn = withdrawn  # station -> whether it is out of use
        self.idle = IDLE_SECS if idle is None else idle
        self._clock = clock
        self._sleep = sleep
        self._failed: dict = {}  # station -> (the use it was for, tries, when)
        self._load = None
        self._busy = False

    # -- when a machine was last used ----------------------------------------

    def used(self, station: str, at: float | None = None) -> None:
        """Somebody used it, in a way its daemon does not see."""
        path = WAKE_DIR / f"{station}.input"
        when = self._clock() if at is None else at
        if (_mtime(path) or 0.0) < when:
            path.touch(mode=0o644)
            os.utime(path, (when, when))

    def due(self) -> list[str]:
        """The machines to put back, the longest unused first."""
        now = self._clock()
        out = []
        together = joined_stations()
        for station, port in self._stations().items():
            if port:
                self._note_printer(station, port)
            last = _mtime(WAKE_DIR / f"{station}.input")
            if last is not None and station in together:
                last = max(_mtime(WAKE_DIR / f"{s}.input") or 0.0 for s in together)
            if last is None or now - last < self.idle or self._driven(station) or self._withdrawn(station):
                continue
            use, tries, when = self._failed.get(station, (None, 0, 0.0))
            if use == last and (tries >= TRIES or now - when < RETRY_SECS):
                continue
            out.append((last, station))
        return [station for _, station in sorted(out)]

    def _driven(self, station: str) -> bool:
        lease = _mtime(WAKE_DIR / f"{station}.lease")
        return lease is not None and self._clock() - lease < LEASE_TTL

    def _note_printer(self, station: str, port: int) -> None:
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/events?since=0", timeout=5) as answer:
                last = last_print(json.load(answer))
        except (OSError, ValueError, KeyError, TypeError, AttributeError):
            return
        if last:
            self.used(station, last)

    # -- one round -------------------------------------------------------------

    def host_busy(self) -> bool | None:
        """Over the time since the last round; None when there was none."""
        row = {"ts": self._clock(), **hostload.read()}
        share = hostload.between(self._load, row) if self._load else None
        self._load = row
        return share["cpu_used"] >= BUSY_PERCENT if share else None

    def round(self) -> str | None:
        """Put back at most one machine; which one."""
        busy, due = self.host_busy(), self.due()
        if busy is None:
            return None
        if due and busy != self._busy:
            self._busy = busy
            _log(f"{len(due)} waiting: the host is busy" if busy else "the host has room again")
        if busy:
            return None
        for station in due:
            if self._runs(station):
                self._put_back(station)
                return station
        return None

    def _put_back(self, station: str) -> None:
        path = WAKE_DIR / f"{station}.input"
        last = _mtime(path)
        self._wake(station)
        if last is None or _mtime(path) != last:
            return  # used again, or put back by somebody else, in these seconds
        idle, began = self._clock() - last, time.monotonic()
        try:
            got = self._reset(station)
        except RuntimeError as exc:  # somebody's Restore is running
            got = {"rc": None, "detail": str(exc)}
        what = f"{station}: unused for {idle / 60:.0f} min, reset in {time.monotonic() - began:.1f} s"
        detail = " | ".join(got["detail"].splitlines())
        if got["rc"] == 0:
            self._failed.pop(station, None)
            _log(f"{what}: {detail}")
            return
        use, tries, _ = self._failed.get(station, (None, 0, 0.0))
        tries = tries + 1 if use == last else 1
        self._failed[station] = (last, tries, self._clock())
        _log(f"{what}: FAILED (rc {got['rc']}, try {tries} of {TRIES}): {detail}")
        if tries == TRIES:
            _log(f"{station}: given up until somebody uses it again")

    def _wake(self, station: str) -> None:
        """An emulator frozen by a signal cannot restore in-process, and would be restarted
        instead, which costs far more. Let its daemon wake it first."""
        env = _env(STATIONS / station / "station.env")
        if not _in_process(env) or not _frozen(env.get("SH_IDLE_PAUSE_PIDFILE", "")):
            return
        lease = WAKE_DIR / f"{station}.lease"
        lease.touch(mode=0o600)
        then = time.time() - LEASE_TTL + LEASE_SECS
        os.utime(lease, (then, then))
        until = time.monotonic() + WAKE_SECS
        while _frozen(env["SH_IDLE_PAUSE_PIDFILE"]) and time.monotonic() < until:
            self._sleep(0.5)

    def run(self) -> None:
        if self.idle <= 0:
            _log("off")
            return
        _log(f"on: a machine is put back {self.idle / 60:g} min after its last use")
        while True:
            self._sleep(TICK_SECS)
            try:
                if self.round():
                    self._sleep(GAP_SECS)
            except Exception as exc:  # noqa: BLE001 - one bad round must not end the rest
                _log(f"round: {type(exc).__name__}: {exc}")
                self._sleep(60.0)


def joined_stations() -> set[str]:
    """The ends of the HotSync cable, while they hold the same visitor's memos."""
    try:
        cable = json.loads(CABLE.read_text())
        if (Path(cable["state_dir"]) / "joined").exists():
            return {end["station"] for end in cable["ends"].values()}
    except (OSError, ValueError, KeyError):
        pass
    return set()


def last_print(events) -> float | None:
    """When the printer last moved paper, by its front end's events. What a launch says of
    itself (a start, and the slots it cancels) is nobody's use, nor is what came before."""
    events = [e["event"] for e in events]
    began = max((e["wall"] for e in events if e.get("dir") == "start"), default=0.0)
    walls = [e["wall"] for e in events if e["wall"] > began and e.get("event") != "slot-cancelled"]
    return max(walls, default=None)


def _env(path: Path) -> dict:
    try:
        lines = path.read_text(errors="replace").splitlines()
    except OSError:
        return {}
    return dict(line.split("=", 1) for line in lines if "=" in line and not line.startswith("#"))


def _in_process(env: dict) -> bool:
    """Whether reset-tile.sh would restore this station through its control socket."""
    if env.get("SH_MAME_RESET_INPROCESS") == "0":
        return False
    mame = env.get("MAME_NATIVE_DRIVER") and env.get("MAME_NATIVE_CHECKPOINT") != "0"
    return bool(env.get("SH_RESET_INPROCESS_CHECKPOINT") or mame)


def _frozen(pidfile: str) -> bool:
    try:
        pid = int(Path(pidfile).read_text())
        return Path(f"/proc/{pid}/stat").read_text().rpartition(")")[2].split()[0] == "T"
    except (OSError, ValueError, IndexError):
        return False


def _log(message: str) -> None:
    if (LOG.stat().st_size if LOG.exists() else 0) > LOG_MAX:
        os.replace(LOG, f"{LOG}.1")
    with LOG.open("a") as out:
        out.write(f"{time.strftime('%Y-%m-%d %H:%M:%S%z')} {message}\n")
