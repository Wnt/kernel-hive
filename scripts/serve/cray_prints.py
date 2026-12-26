"""GET /cray/prints and /cray/prints/<id> — what the museum's Cray has printed.

The Cray's keeper (scripts/cray/cray-machine.py) cuts the line printer's output
into one file a printout under /run/kh-cray/print, `<ms>-<dataset>.txt`, and keeps
the last 40. The hall's Gould 5000 shows them (spa/src/museum/hall/gould.ts).

    /cray/prints         {"prints": [{"id": "1798283796165-JMANDEL", "size": 165145}, ...]}, oldest first
    /cray/prints/<id>    the printout as the printer got it: text, form feeds, and lines
                         of 1,056 characters that are rows of dots

The list is read at most once per LIST_S for all callers. A printout never
changes, so a browser may keep it. The gate is that of /print-activity: the
consoles are shared, and whoever may sit at them may read what they print.
"""

from __future__ import annotations

import gzip
import json
import os
import re
import threading
import time

try:
    import mfp_route
except ImportError:  # pragma: no cover - import shape only
    from serve import mfp_route

FOLDER = os.environ.get("CRAY_PRINTS", "/run/kh-cray/print")
PREFIX = "/cray/prints"
NEWEST = 10
LIST_S = 0.7
SIZE_MAX = 4_000_000  # a job that prints on and on
LIMIT = (3.0, 15.0)
_ID = re.compile(r"[0-9]{13}-[A-Z0-9$%@]{1,8}\Z")

mfp_route.LIMITS.setdefault("cray-prints", LIMIT)

_lock = threading.Lock()
_listed: tuple[float, str, list] = (float("-inf"), "", [])


def prints(folder=None) -> list[dict]:
    """The newest printouts, oldest first; none while the machine is off."""
    global _listed
    folder = folder or FOLDER
    with _lock:
        now = time.monotonic()
        if _listed[1] == folder and now - _listed[0] < LIST_S:
            return _listed[2]
        found = []
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    if entry.name.endswith(".txt") and _ID.match(entry.name[:-4]):
                        found.append({"id": entry.name[:-4], "size": entry.stat().st_size})
        except OSError:
            found = []
        found = sorted(found, key=lambda one: one["id"])[-NEWEST:]
        _listed = (now, folder, found)
        return found


def _send(handler, code, body, ctype, kept=False):
    packed = "gzip" in (handler.headers.get("Accept-Encoding") or "")
    if packed:
        body = gzip.compress(body, 6, mtime=0)
    handler.send_response(code)
    handler.send_header("Content-Type", ctype)
    handler.send_header("Content-Length", str(len(body)))
    handler.send_header("Vary", "Accept-Encoding")
    handler.send_header("X-Content-Type-Options", "nosniff")
    handler.send_header("Cache-Control", "private, max-age=86400" if kept else "no-store")
    if packed:
        handler.send_header("Content-Encoding", "gzip")
    handler.end_headers()
    if handler.command != "HEAD":
        handler.wfile.write(body)


def dispatch(handler, path, auth, session_token, buckets=None):
    """Answers a path at or under PREFIX."""
    who, err = mfp_route._who(handler, auth, session_token)
    if err:
        return mfp_route._reply(handler, *err)
    if not (buckets or mfp_route.BUCKETS).allow(who, "cray-prints"):
        return mfp_route._rate_limited(handler)
    if path == PREFIX:
        return _send(handler, 200, json.dumps({"prints": prints()}).encode(), "application/json")
    wanted = path[len(PREFIX) + 1 :]
    if not _ID.match(wanted):
        return mfp_route._reply(handler, 404, {"error": "no such printout"})
    try:
        with open(os.path.join(FOLDER, f"{wanted}.txt"), "rb") as f:
            text = f.read(SIZE_MAX)
    except OSError:
        return mfp_route._reply(handler, 404, {"error": "no such printout"})
    # latin-1 has a character for every byte, so nothing a job printed is an error.
    return _send(handler, 200, text.decode("latin-1").encode(), "text/plain; charset=utf-8", kept=True)
