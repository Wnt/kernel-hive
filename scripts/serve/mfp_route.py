"""/mfp/<station>/... — the hardware plane of a station that is a piece of
office equipment (the HP M477 printer, `hpm477`; docs/lab/HPM477-STATION-BRIEF.md §4).

The panel's picture and touch ride the ordinary stream. Everything else — doors,
trays, paper, jams, the output bin and its page images — is the unit's own
front end: one loopback HTTP process per unit with NO authentication of its
own. This module is the only way a browser reaches it, and it is NOT a proxy:

  * a per-endpoint ALLOWLIST (below) — anything not named is 404, whatever the
    front end happens to serve. Every PRINTER feature is routed; the unrouted
    ones are controls of the emulator/harness, not of the printer
    (`/api/shutdown` ends the unit for everyone, `/api/pace` retimes the
    emulator and so every other station's printing, `/device/` is the front
    end's own page).
    `api/activity` is not the front end's: this module derives it, read-only,
    from the front end's events and state (mfp_activity.py, the mechanism
    events behind the page's printer sounds);
  * every POST body is parsed, validated key by key (mfp_bodies.py), and the upstream gets a
    FRESHLY SERIALISED copy of the validated dict, never the caller's bytes;
  * the response is forwarded as a fixed content type with a size cap, not the
    upstream's headers;
  * a token bucket per (session, endpoint class) — touch/key snappy, the rest
    progressively tighter, print and scan tightest; on the public listener the
    classes that move paper also have one per address, whatever the session.

WHO. Operator decision 2026-12-20: every feature of the emulated printer is
open to every invited visitor. The public gate (auth/gate.py) has already
refused the walk-in and anon roles, which have no business here; this module
re-checks and accepts only `viewer` and `admin`, with the same endpoints for
both, and any visitor while the collection needs no account (GUESTS), counted
by address. On the LAN listener, which has no sessions, every routed endpoint is open
like the rest of the LAN. There is no operator-only tier.

WHERE. The upstream port is read, per request, from the station's row in the
signaling document (`tiles.json`, the same file `/signal/<tile>.json` reads):
`mfpPort`. `DEFAULT_PORTS` backs it for a station whose registry row does not
carry the field yet. The host is always 127.0.0.1.

SCANNER (emulator delivery station-5, E4). The scanner takes documents from a
curated library of six generated originals (no uploads, operator Q5): the
front end lists them (`api/originals`, previews `originals/<name>.png`), puts
one on the glass (`api/glass`) or 1..50 in the feeder (`api/feeder`
`documents`), and scans to the browser (`api/scan` dest `browser`; the images
are `scans/<file>.jpg`, the list `api/scans`) or makes a copy at the panel
(dest `copy`; the pages come out into the bin). Destinations are copy and
scan-to-browser only (operator Q6): folder and e-mail are not routed. Every
document name is checked against the fixed library here as well as upstream.

WRITTEN SHEETS (harness station-14). `api/lay` puts one of the unit's own printed
pages on the glass or into the feeder with what the visitor wrote on it: the
page's file name and the strokes of two pens as whole numbers, never a picture.
The unit draws them and names the original (`sheet-N-pNNNNNN`).
A sheet of another machine's printer (harness station-16), or one the unit has
forgotten, goes to `api/paper/glass` or `api/paper/feeder` as the rows of its
picture, compressed (`sheet-N-paper`). It is no more than `api/print` lets a
visitor put on this printer's paper; the hall sends only what a visitor holds.

JOBS (emulator delivery station-6, E6). `api/jobs` lists the print jobs with
their SENDER (the source address of the connection), protocol and what the job
says about itself (`user`, `host`, `name`); `api/pages`, `api/take` and
`api/state` (`printing`) carry the same fields. All of it is the sending
guest's own claim: untrusted text, which the page escapes and cuts. This module
re-serialises those four answers and adds `station` beside every `sender`: the
registry id of the station at that retronet address (print_senders.py), or
null.

STATE. `api/state` is slow upstream and every page polls it: one request per unit
at a time, its answer shared for a moment, dropped by any action
(mfp_state_cache.py).

EVENTS. `api/events?since=N&wait=S`, the engine's page and jam events with a
host time, long-polled: mfp_events.py (its waiters are bounded).

PRINT. A unit on the retronet (its registry `retronet.planes` lists `print`) has no
raw-9100 forward in its front end, so `api/print` goes to the printer itself:
TCP to `printAddr:9100` (emitted into tiles.json by the generator), the validated
bytes, a half-close, and 202. A unit without `printAddr` still goes through its
front end.
"""

from __future__ import annotations

import contextlib
import hashlib
import http.client
import json
import re
import socket
import threading
import time

try:
    import mfp_activity
    import mfp_events
    import mfp_state_cache
    import print_senders
    import tracing
    from clientip import client_ip
    from mfp_bodies import GET_ALLOWED, JSON_CAPS, ORIGINAL_PNG, POST_ALLOWED, WRITTEN_PNG
except ImportError:  # pragma: no cover - import shape only
    from serve import mfp_activity, mfp_events, mfp_state_cache, print_senders, tracing
    from serve.clientip import client_ip
    from serve.mfp_bodies import GET_ALLOWED, JSON_CAPS, ORIGINAL_PNG, POST_ALLOWED, WRITTEN_PNG

JSON = "application/json"

#: station id -> loopback port, for rows that predate the `mfpPort` field.
DEFAULT_PORTS = {"hpm477": 31477}

_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")
_PAGE_FILE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\.png\Z")
# The front end's scan files: scan-<4+ digits>-<page>.jpg (frontend.py scan(): 'scan-%04d' + scanpull's -<n>).
_SCAN_FILE = re.compile(r"scan-[0-9]{4,8}-[0-9]{1,3}\.jpg\Z")
JSON_CAP = 1024  # a validated body is a handful of small keys; the larger ones: mfp_bodies.JSON_CAPS
PRINT_CAP = 4 << 20  # raw printer data (PostScript/PCL/PCLm...)
PAPER_CAP = 8 << 20  # the picture of a sheet for the scanner: more than a page of A4 takes, however little it shrinks
RESPONSE_CAPS = {"json": 256 << 10, "png": 16 << 20, "jpg": 32 << 20, "events": 8 << 20, "jobs": 1 << 20}
UPSTREAM_TIMEOUT = 15.0
# The answers that carry a job's sender: re-serialised with `station` added (print_senders.annotate).
SENDER_DOCS = ("api/jobs", "api/pages", "api/state", "api/take")
PRINT_PORT = 9100

# ---- rate limits: class -> (tokens per second, burst) -------------------------
LIMITS = {
    "get": (30.0, 60.0),
    "touch": (10.0, 20.0),
    "hw": (2.0, 8.0),
    "scan": (0.2, 3.0),  # one scan at a time upstream (409 otherwise); a first one takes ~45-60 s
    "print": (0.2, 3.0),  # up to 4 MiB a job
    "activity": (4.0, 12.0),  # the sound feed: a poll every ~0.7 s while the page is visible
    "events": (4.0, 12.0),  # a long-poll answers at the next event; a client re-asks at once
    # per address, over all its sessions: a household, not one tab
    "hw-ip": (4.0, 16.0),
    "scan-ip": (0.4, 6.0),
    "print-ip": (0.4, 6.0),
}


class Buckets:
    """Token buckets keyed by (who, class); bounded, clock injectable for tests."""

    MAX_KEYS = 4096

    def __init__(self, clock=time.monotonic):
        self._clock = clock
        self._lock = threading.Lock()
        self._state: dict = {}

    def allow(self, who: str, cls: str) -> bool:
        rate, burst = LIMITS[cls]
        now = self._clock()
        with self._lock:
            if len(self._state) > self.MAX_KEYS:  # drop the buckets that have refilled anyway
                self._state = {k: v for k, v in self._state.items() if v[0] < LIMITS[k[1]][1] or now - v[1] < 60}
            tokens, last = self._state.get((who, cls), (burst, now))
            tokens = min(burst, tokens + (now - last) * rate)
            if tokens < 1.0:
                self._state[(who, cls)] = (tokens, now)
                return False
            self._state[(who, cls)] = (tokens - 1.0, now)
            return True


BUCKETS = Buckets()


# ---- plumbing -----------------------------------------------------------------
def _reply(handler, code, obj):
    handler._send(code, json.dumps(obj), JSON, cache=False)


def _port_for(station, tiles):
    info = tiles.get(station)
    if not isinstance(info, dict):
        return None
    port = info.get("mfpPort", DEFAULT_PORTS.get(station))
    return port if type(port) is int and 1024 <= port <= 65535 else None


def _print_addr(station, tiles):
    """The retronet address of a unit whose print plane is reachable directly (tiles.json `printAddr`)."""
    addr = (tiles.get(station) or {}).get("printAddr")
    return addr if isinstance(addr, str) and re.fullmatch(r"\d{1,3}(\.\d{1,3}){3}", addr) else None


def _send_raw(addr, data):
    """Raw printer data to the unit's own port 9100, then half-close: the unit takes the job as `nc` would."""
    with socket.create_connection((addr, PRINT_PORT), timeout=UPSTREAM_TIMEOUT) as s:
        s.sendall(data)
        s.shutdown(socket.SHUT_WR)


def _fetch(port, method, upstream_path, body=None, ctype="json", timeout=UPSTREAM_TIMEOUT, cap_kind=None):
    """One bounded request to the unit's front end -> (status, bytes)."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout)
    try:
        headers = {"Connection": "close"}
        if body is not None:
            headers["Content-Type"] = "application/json" if ctype == "json" else "application/octet-stream"
        conn.request(method, upstream_path, body=body, headers=headers)
        resp = conn.getresponse()
        ext = upstream_path.rsplit(".", 1)[-1]
        cap = RESPONSE_CAPS[cap_kind or (ext if ext in ("png", "jpg") else "json")]
        data = resp.read(cap + 1)
        if len(data) > cap:
            return 502, b'{"error": "upstream response too large"}'
        return resp.status, data
    finally:
        conn.close()


STATE = mfp_state_cache.StateCache(lambda port: _fetch(port, "GET", "/api/state"))


def GUESTS() -> bool:  # noqa: N802 - a seam the server replaces, named like BUCKETS
    """Whether a visitor needs no account (auth/collection.py, set by the server)."""
    return False


def _who(handler, auth, session_token):
    """-> (rate key, error) for this caller. error is (code, text) or None."""
    if handler.public:
        token = session_token(handler)
        user = auth.user_for_token(token) if auth and token else None
        if (user or {}).get("role") not in ("viewer", "admin"):
            if GUESTS():  # no session of their own to count by: the address is the key
                return f"guest:{_address(handler)}", None
            return None, (403, "not yours") if user else (401, "sign in first")
        return hashlib.sha256(token.encode()).hexdigest()[:16], None
    return (handler.client_address[0] if handler.client_address else "unknown"), None


def _address_allows(handler, cls, buckets):
    if not handler.public or f"{cls}-ip" not in LIMITS:
        return True
    return buckets.allow(_address(handler), f"{cls}-ip")


def _address(handler):
    peer = handler.client_address[0] if handler.client_address else None
    return client_ip(peer, handler.headers.get("X-Forwarded-For"))


def _read_raw(handler, cap):
    if "chunked" in (handler.headers.get("Transfer-Encoding") or "").lower():
        return None, (411, "chunked transfer coding not supported; send Content-Length")
    try:
        n = int(handler.headers.get("Content-Length") or 0)
    except ValueError:
        return None, (411, "bad Content-Length")
    if n <= 0:
        return None, (411, "Content-Length required")
    if n > cap:
        # Drain (bounded) so the close after our 413 is orderly, not a mid-upload reset.
        with contextlib.suppress(OSError):
            handler.rfile.read(min(n, 2 * cap))
        return None, (413, f"body exceeds {cap} bytes")
    raw = b""
    while len(raw) < n:
        chunk = handler.rfile.read(min(65536, n - len(raw)))
        if not chunk:
            return None, (400, "short body")
        raw += chunk
    return raw, None


def dispatch(handler, path, method, auth, session_token, tiles_loader, buckets=None):
    """Answer /mfp/<station>/<endpoint>. `path` is the already-decoded URL path."""
    buckets = buckets or BUCKETS
    parts = path.split("/", 3)  # "", "mfp", station, rest
    station, rest = (parts[2], parts[3]) if len(parts) == 4 else ("", "")
    if not _STATION.match(station) or not rest:
        return _reply(handler, 404, {"error": "not found"})
    who, err = _who(handler, auth, session_token)
    if err:
        return _reply(handler, *err)
    tiles = tiles_loader()
    port = _port_for(station, tiles)
    if port is None:
        return _reply(handler, 404, {"error": "no hardware plane for this station"})
    span = tracing.current()
    span.attr("kh.station", station)
    span.attr("kh.mfp.endpoint", rest if rest.startswith("api/") else "pages")

    if method in ("GET", "HEAD") and rest == "api/activity":
        return _activity(handler, station, port, who, buckets)
    if method in ("GET", "HEAD") and rest == "api/events":
        return mfp_events.answer(handler, port, who, buckets)
    if method in ("GET", "HEAD"):
        kind = _get_kind(rest)
        if kind is None:
            return _reply(handler, 404, {"error": "not found"})
        if not buckets.allow(who, "get"):
            return _rate_limited(handler)
        try:
            if rest == "api/state":  # every page polls it, and it is slow: one shared answer (mfp_state_cache.py)
                code, data = STATE.get(port)
            else:
                code, data = _fetch(port, "GET", "/" + rest, cap_kind=kind if kind == "jobs" else None)
        except OSError:
            return _reply(handler, 502, {"error": "the unit's front end is not answering"})
        if code == 200 and rest in SENDER_DOCS:
            data = _with_stations(data)
        ctype = {"png": "image/png", "jpg": "image/jpeg"}.get(kind, JSON) if code == 200 else JSON
        return handler._send(code, data, ctype, cache=False)

    spec = POST_ALLOWED.get(rest)
    if method != "POST" or spec is None:
        return _reply(handler, 404, {"error": "not found"})
    cls, validate = spec
    if not buckets.allow(who, cls) or not _address_allows(handler, cls, buckets):
        return _rate_limited(handler)
    if validate is None:
        raw, err = _read_raw(handler, PRINT_CAP if rest == "api/print" else PAPER_CAP)
        if err:
            return _reply(handler, *err)
        payload, ctype = raw, "raw"
        addr = _print_addr(station, tiles) if rest == "api/print" else None
        if addr:  # on the retronet: the front end has no raw forward, so go to the printer's own port
            try:
                _send_raw(addr, raw)
            except OSError:
                return _reply(handler, 502, {"error": "the printer's print port is not answering"})
            return _reply(handler, 202, {"accepted": len(raw)})
    else:
        body, err = handler.read_json_body(JSON_CAPS.get(rest, JSON_CAP))
        if err:
            return _reply(handler, *err)
        try:
            clean = validate(body)
        except ValueError as e:
            return _reply(handler, 400, {"error": str(e)})
        payload, ctype = json.dumps(clean).encode(), "json"
    try:
        code, data = _fetch(port, "POST", "/" + rest, payload, ctype)
    except OSError:
        return _reply(handler, 502, {"error": "the unit's front end is not answering"})
    finally:
        STATE.drop(port)
    if code == 200 and rest in SENDER_DOCS:
        data = _with_stations(data)
    return handler._send(code, data, JSON, cache=False)


def _with_stations(data):
    """A front end answer that names senders, re-serialised with `station` beside each `sender`."""
    try:
        doc = json.loads(data)
    except ValueError:
        return b'{"error": "the unit\'s front end answered something that is not JSON"}'
    return json.dumps(print_senders.annotate(doc)).encode()


def _activity(handler, station, port, who, buckets):
    """The printer's mechanism events (mfp_activity.py): read-only, a closed vocabulary derived here from the
    front end's /api/events and /api/state."""
    since, err = mfp_activity.parse_since(handler.path.partition("?")[2])
    if err:
        return _reply(handler, 400, {"error": err})
    if not buckets.allow(who, "activity"):
        return _rate_limited(handler)

    def fetch_state():
        try:
            code, data = STATE.get(port)  # the pages' shared answer (mfp_state_cache.py)
            return json.loads(data) if code == 200 else None
        except (OSError, ValueError):
            return None

    def fetch_events(since, wait):
        try:
            code, data = _fetch(
                port, "GET", f"/api/events?since={int(since)}&wait={int(wait)}", timeout=UPSTREAM_TIMEOUT + wait,
                cap_kind="events",
            )  # fmt: skip
            return json.loads(data) if code == 200 else None
        except (OSError, ValueError):
            return None

    return _reply(handler, 200, mfp_activity.tracker(station, fetch_state, fetch_events).ask(since))


def _get_kind(rest):
    """The content kind of an allowlisted GET, or None. Files by strict name only."""
    kind = GET_ALLOWED.get(rest)
    if kind:
        return kind
    head, _, name = rest.partition("/")
    if head == "pages" and _PAGE_FILE.match(name) and ".." not in name:
        return "png"
    if head == "originals" and (ORIGINAL_PNG.match(name) or WRITTEN_PNG.match(name)):
        return "png"
    if head == "scans" and _SCAN_FILE.match(name):
        return "jpg"
    return None


def _rate_limited(handler):
    handler._send(429, json.dumps({"error": "slow down"}), JSON, cache=False, extra={"Retry-After": "1"})
