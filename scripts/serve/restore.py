"""POST /restore/<osId> — reset ONE station to its golden fixture.

Non-destructive (reset-tile.sh only loadvm-restores or cold-boots; it never runs
savevm), so the exhibit's "Restore to golden" button works for every signed-in
visitor, for everybody while the collection needs no account, and, on the LAN,
for every script. RESTORE_ENABLE is the operator's off-lever; the allowed-osId
set (golden-manifest keys) bounds which stations it can touch.

One reset per station at a time, everywhere. On the public listener also: the
gallery's own Origin, a budget per address, and a pause between two resets of
the same station, because a reset interrupts whoever else is watching it.

The caller learns whether it worked. The script's own output goes to the log,
and to the operator's token over loopback (`clientcmd.sh restore`).
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
import time

import http_guard
import mfp_route
import ops_client
from clientip import client_ip
from config import GOLDEN_MANIFEST, RESET_SCRIPT, RESTORE_ENABLE
from static_files import MIME

# Spans (serve/tracing.py); see the note on the same import in signal_route.py.
try:
    import tracing
except ImportError:  # pragma: no cover - import shape only
    from serve import tracing


# A budget per address, in /mfp's token buckets: one limiter bounds the memory.
mfp_route.LIMITS.setdefault("restore-ip", (0.05, 5.0))
#: Seconds between two public resets of one station.
STATION_PAUSE_SECS = 15.0


class Turns:
    """Whose turn it is: at most one reset per station, and a pause after it."""

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._busy: set = set()
        self._done: dict = {}

    def take(self, osid: str, pause: float) -> bool:
        with self._lock:
            last = self._done.get(osid)
            if osid in self._busy or (last is not None and self._clock() - last < pause):
                return False
            self._busy.add(osid)
            return True

    def give(self, osid: str) -> None:
        with self._lock:
            self._busy.discard(osid)
            self._done[osid] = self._clock()


TURNS = Turns()


def _restore_osids() -> set:
    """The osIds the button may restore = keys of golden-manifest.json."""
    try:
        return set(json.loads(GOLDEN_MANIFEST.read_text()).get("tiles", {}).keys())
    except Exception as e:
        sys.stderr.write(f"[serve] golden manifest unreadable: {e}\n")
        return set()


def _reply(handler, code, obj, extra=None):
    return handler._send(code, json.dumps(obj), MIME[".json"], cache=False, extra=extra)


def _slow_down(handler, osid, secs):
    return _reply(handler, 429, {"ok": False, "osId": osid, "error": "try again shortly"}, {"Retry-After": str(secs)})


def handle_restore(handler, osid):
    if not RESTORE_ENABLE:
        return _reply(handler, 403, {"error": "restore disabled"})
    if handler.public and not http_guard.same_origin(handler.headers, True, required=True):
        return _reply(handler, 403, {"error": "bad origin"})
    if not osid or osid not in _restore_osids():
        return _reply(handler, 404, {"error": "unknown osId", "osId": osid})
    if not RESET_SCRIPT.is_file():
        sys.stderr.write(f"[serve] restore {osid}: no reset script at {RESET_SCRIPT}\n")
        return _reply(handler, 500, {"error": "restore unavailable"})
    if handler.public:
        peer = handler.client_address[0] if handler.client_address else None
        address = client_ip(peer, handler.headers.get("X-Forwarded-For"))
        if not mfp_route.BUCKETS.allow(address, "restore-ip"):
            return _slow_down(handler, osid, 20)
    if not TURNS.take(osid, STATION_PAUSE_SECS if handler.public else 0.0):
        return _slow_down(handler, osid, int(STATION_PAUSE_SECS))
    try:
        return _reset(handler, osid)
    finally:
        TURNS.give(osid)


def _run_reset(osid) -> tuple[int, str]:
    """The reset itself: by the operations service where there is one."""
    if ops_client.enabled():
        out = ops_client.restore(osid)
        if out["rc"] is None:
            raise subprocess.TimeoutExpired(str(RESET_SCRIPT), 180)
        return out["rc"], out["detail"]
    proc = subprocess.run(["/bin/bash", str(RESET_SCRIPT), osid], capture_output=True, text=True, timeout=180)
    return proc.returncode, (proc.stdout or proc.stderr or "").strip()


def _reset(handler, osid):
    # A visitor pressed "Restore to golden" and is now watching a black tile.
    # This span is the only place that says which of the two things happened —
    # a `loadvm` measured in a second or two, or a cold boot measured in
    # minutes — and it says it per station, which is what turns "restore feels
    # slow" into a golden worth recapturing. The subprocess OUTPUT is
    # deliberately not an attribute: it is arbitrary text from a shell script,
    # and a span may not carry that. The return code is the whole verdict.
    with tracing.child("serve.restore.reset", {"kh.station": osid}) as span:
        try:
            # reset-tile.sh handles loadvm (fast) and restart (cold-boot, slow);
            # give it room. It prints one status line and exits 0 on success.
            rc, detail = _run_reset(osid)
            ok = rc == 0
            span.end("ok" if ok else "error", {"kh.restore.rc": rc})
            sys.stderr.write(f"[serve] restore {osid}: rc={rc} {detail}\n")
            out = {"ok": ok, "osId": osid}
            if handler._admin_identity() is not None:
                out["detail"] = detail
            return _reply(handler, 200 if ok else 500, out)
        except subprocess.TimeoutExpired:
            span.end("error", {"error.type": "resetTimedOut"})
            return _reply(handler, 504, {"ok": False, "osId": osid, "error": "reset timed out"})
        except Exception as e:
            span.record_exception(e)
            span.end("error")
            sys.stderr.write(f"[serve] restore {osid}: {type(e).__name__}: {e}\n")
            return _reply(handler, 500, {"ok": False, "osId": osid, "error": "restore failed"})
