"""GET /prints/<station> and below: what a machine's own printer has put on paper.

The 3D hall shows it on the printer that stands with the machine
(spa/src/museum/hall/paperwork.ts). A printout is one entry of the station's folder,
named `<ms>-<NAME>`: a text file `.txt`, or a folder of pages `1.png`, `2.png`...
The Cray's keeper writes its own (scripts/cray/cray-machine.py), those of all other
machines come from scripts/prints/keeper.py. A machine's second printer is <station>.<printer>.

    /prints/<station>             {"prints": [{"id": "1798283796165-JMANDEL", "size": 165145},
                                              {"id": "1798283796999-LETTER", "pages": 2}]}, oldest first
    /prints/<station>/<id>        a text as the printer got it, with form feeds; for the Cray's, lines
                                  of 1,056 characters are rows of dots
    /prints/<station>/<id>/<n>    page n of the others, a PNG

A list is read at most once per LIST_S for all callers. A printout never changes, so a
browser may keep it. The gate is that of /print-activity: the machines are shared, and
whoever may sit at one may read what it prints. One that is closed to the caller
(station_access.py) keeps its paper to itself too.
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

ROOT = os.environ.get("STATION_PRINTS", "/run/kh-prints")
#: Machines that keep their printouts elsewhere.
ELSEWHERE = {"crayconsole": os.environ.get("CRAY_PRINTS", "/run/kh-cray/print")}
PREFIX = "/prints/"
NEWEST = 10
LIST_S = 0.7
SIZE_MAX = 4_000_000  # a job that prints on and on
#: A room can have several printers, and each is asked every three seconds.
LIMIT = (6.0, 30.0)
_PATH = re.compile(r"/prints/([a-z0-9][a-z0-9-]*(?:\.[a-z0-9]+)?)(?:/([0-9]{13}-[A-Z0-9$%@]{1,8})(?:/([1-9][0-9]?))?)?")
_ID = re.compile(r"[0-9]{13}-[A-Z0-9$%@]{1,8}")

mfp_route.LIMITS.setdefault("station-prints", LIMIT)

_lock = threading.Lock()
_listed: dict[str, tuple[float, list]] = {}


def folder_of(station: str) -> str:
    return ELSEWHERE.get(station) or os.path.join(ROOT, station)


def _entry(entry) -> dict | None:
    if entry.name.endswith(".txt") and _ID.fullmatch(entry.name[:-4]):
        return {"id": entry.name[:-4], "size": entry.stat().st_size}
    if _ID.fullmatch(entry.name) and entry.is_dir(follow_symlinks=False):
        return {"id": entry.name, "pages": len(os.listdir(entry.path))}
    return None


def prints(station: str) -> list[dict]:
    """The newest printouts, oldest first; none while the machine is off."""
    folder = folder_of(station)
    with _lock:
        now = time.monotonic()
        at, found = _listed.get(folder, (float("-inf"), []))
        if now - at < LIST_S:
            return found
        found = []
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    try:
                        found.append(_entry(entry))
                    except OSError:  # put away meanwhile
                        continue
        except OSError:
            # Not remembered: any name can be asked for, and few are machines that print.
            return []
        found = sorted(filter(None, found), key=lambda one: one["id"])[-NEWEST:]
        _listed[folder] = (now, found)
        return found


def _text(body: bytes) -> str:
    """The keeper writes UTF-8, the Cray's latin-1: that has a character for every byte, so nothing
    a job printed is an error."""
    try:
        return body.decode()
    except UnicodeDecodeError as error:
        cut = error.reason == "unexpected end of data" and len(body) == SIZE_MAX
        return body[: error.start].decode() if cut else body.decode("latin-1")


def _send(handler, body, ctype, kept=False):
    packed = ctype != "image/png" and "gzip" in (handler.headers.get("Accept-Encoding") or "")
    if packed:
        body = gzip.compress(body, 6, mtime=0)
    handler.send_response(200)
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
    """Answers a path under PREFIX."""
    who, err = mfp_route._who(handler, auth, session_token)
    if err:
        return mfp_route._reply(handler, *err)
    if not (buckets or mfp_route.BUCKETS).allow(who, "station-prints"):
        return mfp_route._rate_limited(handler)
    asked = _PATH.fullmatch(path)
    if not asked:
        return mfp_route._reply(handler, 404, {"error": "no such printout"})
    station, wanted, page = asked.groups()
    if not wanted:
        return _send(handler, json.dumps({"prints": prints(station)}).encode(), "application/json")
    try:
        with open(os.path.join(folder_of(station), wanted, f"{page}.png") if page
                  else os.path.join(folder_of(station), f"{wanted}.txt"), "rb") as f:  # fmt: skip
            body = f.read(SIZE_MAX)
    except OSError:
        return mfp_route._reply(handler, 404, {"error": "no such printout"})
    if page:
        return _send(handler, body, "image/png", kept=True)
    return _send(handler, _text(body).encode(), "text/plain; charset=utf-8", kept=True)
