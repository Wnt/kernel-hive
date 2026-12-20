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
    `api/activity` is not the front end's: this module derives it, read-only
    (mfp_activity.py, the mechanism events behind the page's printer sounds);
  * every POST body is parsed, validated key by key, and the upstream gets a
    FRESHLY SERIALISED copy of the validated dict, never the caller's bytes;
  * the response is forwarded as a fixed content type with a size cap, not the
    upstream's headers;
  * a token bucket per (session, endpoint class) — touch/key snappy, the rest
    progressively tighter, print and scan tightest.

WHO. Operator decision 2026-12-20: every feature of the emulated printer is
open to every invited visitor. The public gate (auth/gate.py) has already
refused the walk-in and anon roles, which have no business here; this module
re-checks and accepts only `viewer` and `admin`, with the same endpoints for
both. On the LAN listener, which has no sessions, every routed endpoint is open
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

JOBS (emulator delivery station-6, E6). `api/jobs` lists the print jobs with
their SENDER (the source address of the connection), protocol and what the job
says about itself (`user`, `host`, `name`); `api/pages`, `api/take` and
`api/state` (`printing`) carry the same fields. All of it is the sending
guest's own claim: untrusted text, which the page escapes and cuts. This module
re-serialises those four answers and adds `station` beside every `sender`: the
registry id of the station at that retronet address (print_senders.py), or
null.

EVENTS. `api/events?since=N&wait=S` is the engine's page and jam events with a
host time (`wall`); `wait` holds the request up to S s (at most 25) until one
comes. The front end's `since` answers its whole lifetime, so the answer is cut
to the newest EVENTS_MAX events. A long-poll holds one of this server's threads
(ThreadingHTTPServer: a thread per connection, no pool) and one of the front
end's for its whole wait, so at most EVENTS_WAITERS of them wait at once, and at
most EVENTS_WAITERS_PER_CALLER per caller; a request past either bound is
answered at once, as if it had asked wait=0.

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
    import print_senders
    import tracing
except ImportError:  # pragma: no cover - import shape only
    from serve import mfp_activity, print_senders, tracing

JSON = "application/json"

#: station id -> loopback port, for rows that predate the `mfpPort` field.
DEFAULT_PORTS = {"hpm477": 31477}

_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")
_PAGE_FILE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\.png\Z")
# The front end's scan files: scan-<4+ digits>-<page>.jpg (frontend.py scan(): 'scan-%04d' + scanpull's -<n>).
_SCAN_FILE = re.compile(r"scan-[0-9]{4,8}-[0-9]{1,3}\.jpg\Z")
JSON_CAP = 1024  # a validated body is a handful of small keys
PRINT_CAP = 4 << 20  # raw printer data (PostScript/PCL/PCLm...)
FEEDER_JSON_CAP = 4096  # 50 documents with a back each
RESPONSE_CAPS = {"json": 256 << 10, "png": 16 << 20, "jpg": 32 << 20, "events": 8 << 20, "jobs": 1 << 20}
UPSTREAM_TIMEOUT = 15.0
# /api/events (station-6): the front end's own cap on wait, the newest events answered, the waiters at once.
EVENTS_WAIT_MAX = 25
EVENTS_MAX = 500
EVENTS_WAITERS = 16
EVENTS_WAITERS_PER_CALLER = 2
_EVENTS_QS = re.compile(r"[0-9]{1,12}\Z")
# The answers that carry a job's sender: re-serialised with `station` added (print_senders.annotate).
SENDER_DOCS = ("api/jobs", "api/pages", "api/state", "api/take")
PRINT_PORT = 9100

# Keys of the front end (frontend.py DOORS / KEYS / JAM_*) — mirrored, not imported.
KEYS = ("back", "home", "help", "key2", "key4")
DOORS = ("front", "rear", "lower-right", "upper-left")
JAM_LOCS = (
    "input1",
    "input2",
    "input3",
    "registr2drum",
    "drum2fuser",
    "fuser2output",
    "paperoutput1",
    "duplexreverse",
    "duplexfeed",
    "duplexpickup",
)
JAM_KINDS = {
    "pickup": ("before-pick",),
    "registration": ("mid-transport",),
    "fuser": ("mid-transport", "after-fuser"),
    "output": ("mid-transport", "after-fuser"),
    "duplex": ("mid-transport", "after-fuser"),
    "door": ("before-pick", "mid-transport", "after-fuser"),
}
SUPPLY_PROFILES = ("ready-a4", "toner-low")
FEEDER_MAX = 50
# The scanner's library (frontend originals.py; NOTES station-5 §B): fixed, no uploads.
ORIGINALS = ("chart", "letter", "table", "drawing", "photo", "target")
_ORIGINAL_PNG = re.compile(r"({})\.png\Z".format("|".join(ORIGINALS)))
SCAN_SOURCES = ("glass", "feeder")
SCAN_COLORS = ("color", "grey")
SCAN_RES = (75, 200, 300)


# ---- body validators: each returns the clean dict or raises ValueError --------
def _int(v, lo, hi, name):
    if type(v) is not int or not lo <= v <= hi:  # bool is an int subclass: refuse it
        raise ValueError(f"{name} must be an integer {lo}..{hi}")
    return v


def _bool(v, name):
    if type(v) is not bool:
        raise ValueError(f"{name} must be true or false")
    return v


def _enum(v, options, name):
    if not isinstance(v, str) or v not in options:
        raise ValueError(f"{name} must be one of {', '.join(options)}")
    return v


def _only(body, allowed, required=()):
    if not isinstance(body, dict):
        raise ValueError("body must be a JSON object")
    extra = sorted(set(body) - set(allowed))
    if extra:
        raise ValueError(f"unknown key {extra[0]!r}")
    for k in required:
        if k not in body:
            raise ValueError(f"missing {k!r}")
    return body


def _touch(b):
    _only(b, ("x", "y", "x2", "y2"), ("x", "y"))
    if ("x2" in b) != ("y2" in b):
        raise ValueError("x2 and y2 go together")
    out = {"x": _int(b["x"], 0, 479, "x"), "y": _int(b["y"], 0, 271, "y")}
    if "x2" in b:
        out["x2"], out["y2"] = _int(b["x2"], 0, 479, "x2"), _int(b["y2"], 0, 271, "y2")
    return out


def _phone(b):
    _only(b, ("cord", "hangup", "ring", "cng"))
    out = {}
    for k in ("cord", "hangup", "cng"):
        if k in b:
            out[k] = _bool(b[k], k)
    if "ring" in b:
        out["ring"] = _int(b["ring"], 0, 20, "ring")
    if not out:
        raise ValueError("nothing to do")
    return out


def _jam(b):
    _only(b, ("kind", "page", "point"))
    kind = _enum(b.get("kind", "output"), tuple(JAM_KINDS), "kind")
    out = {"kind": kind, "page": _int(b.get("page", 1), 1, 99, "page")}
    if "point" in b:
        out["point"] = _enum(b["point"], JAM_KINDS[kind], "point")
    return out


def _snmp(b):
    _only(b, ("s",), ("s",))
    s = b["s"]
    if type(s) not in (int, float) or not 0 <= s <= 120:
        raise ValueError("s must be a number of seconds 0..120")
    return {"s": s}


def _original(v, name):
    return _enum(v, ORIGINALS, name)


def _glass(b):
    _only(b, ("original",), ("original",))
    return {"original": None if b["original"] is None else _original(b["original"], "original")}


def _feeder(b):
    """{"sheets": N} (N sheets of the default image; 0 takes the document out) or
    {"documents": [NAME | {"front": NAME, "back": NAME}, ...]} (1..50, first fed first)."""
    _only(b, ("sheets", "documents"))
    if "documents" not in b:
        return {"sheets": _int(b.get("sheets", 1), 0, FEEDER_MAX, "sheets")}
    if "sheets" in b:
        raise ValueError("sheets or documents, not both")
    docs = b["documents"]
    if not isinstance(docs, list) or not 1 <= len(docs) <= FEEDER_MAX:
        raise ValueError(f"documents must be a list of 1..{FEEDER_MAX}")
    out = []
    for d in docs:
        if isinstance(d, dict):
            _only(d, ("front", "back"), ("front",))
            sheet = {"front": _original(d["front"], "front")}
            if d.get("back") is not None:
                sheet["back"] = _original(d["back"], "back")
            out.append(sheet)
        else:
            out.append(_original(d, "document"))
    return {"documents": out}


def _scan(b):
    """{"dest": "copy"} (a copy at the panel) or a scan to the browser:
    {"dest": "browser", "source", "color", "res", "duplex"} (defaults: glass, color, 75, false: the front end's)."""
    _only(b, ("dest", "source", "color", "res", "duplex"), ("dest",))
    dest = _enum(b["dest"], ("browser", "copy"), "dest")
    if dest == "copy":
        _only(b, ("dest",))
        return {"dest": "copy"}
    out = {
        "dest": "browser",
        "source": _enum(b.get("source", "glass"), SCAN_SOURCES, "source"),
        "color": _enum(b.get("color", "color"), SCAN_COLORS, "color"),
        "res": b.get("res", 75),
        "duplex": _bool(b.get("duplex", False), "duplex"),
    }
    if type(out["res"]) is not int or out["res"] not in SCAN_RES:
        raise ValueError("res must be one of 75, 200, 300")
    if out["duplex"] and out["source"] != "feeder":
        raise ValueError("duplex needs source feeder")
    return out


# name -> (class, validator)
GET_ALLOWED = {
    "api/state": "json",
    "api/pages": "json",
    "api/line": "json",
    "api/screen.png": "png",
    "api/originals": "json",
    "api/scans": "json",
    "api/jobs": "jobs",
}
POST_ALLOWED = {
    "api/touch": ("touch", _touch),
    "api/key": ("touch", lambda b: {"key": _enum(_only(b, ("key",), ("key",))["key"], KEYS, "key")}),
    "api/door": (
        "hw",
        lambda b: {
            "name": _enum(_only(b, ("name", "open"), ("name", "open"))["name"], DOORS, "name"),
            "open": _bool(b["open"], "open"),
        },
    ),
    "api/tray": (
        "hw",
        lambda b: {
            "tray": _int(_only(b, ("tray", "out"), ("out",)).get("tray", 2), 2, 2, "tray"),
            "out": _bool(b["out"], "out"),
        },
    ),
    "api/paper": (
        "hw",
        lambda b: {
            "tray": _int(_only(b, ("tray", "level"), ("tray", "level"))["tray"], 1, 2, "tray"),
            "level": _int(b["level"], 0, 100, "level"),
        },
    ),
    "api/remove": (
        "hw",
        lambda b: {"what": _enum(_only(b, ("what",)).get("what", "all"), ("all",) + JAM_LOCS, "what")},
    ),
    "api/phone": ("hw", _phone),
    "api/take": ("hw", lambda b: _only(b, ()) and {}),
    "api/feeder": ("hw", _feeder),
    "api/glass": ("hw", _glass),
    "api/power": ("hw", lambda b: {"on": _bool(_only(b, ("on",), ("on",))["on"], "on")}),
    "api/jam": ("hw", _jam),
    "api/supplies": (
        "hw",
        lambda b: {"profile": _enum(_only(b, ("profile",), ("profile",))["profile"], SUPPLY_PROFILES, "profile")},
    ),
    "api/snmp": ("hw", _snmp),
    "api/scan": ("scan", _scan),
    "api/print": ("print", None),  # raw bytes, handled separately
}

# ---- rate limits: class -> (tokens per second, burst) -------------------------
LIMITS = {
    "get": (30.0, 60.0),
    "touch": (10.0, 20.0),
    "hw": (2.0, 8.0),
    "scan": (0.2, 3.0),  # one scan at a time upstream (409 otherwise); a first one takes ~45-60 s
    "print": (0.2, 3.0),  # up to 4 MiB a job
    "activity": (4.0, 12.0),  # the sound feed: a poll every ~0.7 s while the page is visible
    "events": (4.0, 12.0),  # a long-poll answers at the next event; a client re-asks at once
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


def _who(handler, auth, session_token):
    """-> (rate key, error) for this caller. error is (code, text) or None."""
    if handler.public:
        token = session_token(handler)
        user = auth.user_for_token(token) if auth and token else None
        if not user:
            return None, (401, "sign in first")
        if user.get("role") not in ("viewer", "admin"):
            return None, (403, "not yours")
        return hashlib.sha256(token.encode()).hexdigest()[:16], None
    return (handler.client_address[0] if handler.client_address else "unknown"), None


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
        return _events(handler, port, who, buckets)
    if method in ("GET", "HEAD"):
        kind = _get_kind(rest)
        if kind is None:
            return _reply(handler, 404, {"error": "not found"})
        if not buckets.allow(who, "get"):
            return _rate_limited(handler)
        try:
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
    if not buckets.allow(who, cls):
        return _rate_limited(handler)
    if rest == "api/print":
        raw, err = _read_raw(handler, PRINT_CAP)
        if err:
            return _reply(handler, *err)
        payload, ctype = raw, "raw"
        addr = _print_addr(station, tiles)
        if addr:  # on the retronet: the front end has no raw forward, so go to the printer's own port
            try:
                _send_raw(addr, raw)
            except OSError:
                return _reply(handler, 502, {"error": "the printer's print port is not answering"})
            return _reply(handler, 202, {"accepted": len(raw)})
    else:
        body, err = handler.read_json_body(FEEDER_JSON_CAP if rest == "api/feeder" else JSON_CAP)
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


class Waiters:
    """How many /api/events long-polls wait right now, in all and per caller."""

    def __init__(self):
        self._lock = threading.Lock()
        self._all = 0
        self._by: dict = {}

    def enter(self, who) -> bool:
        with self._lock:
            if self._all >= EVENTS_WAITERS or self._by.get(who, 0) >= EVENTS_WAITERS_PER_CALLER:
                return False
            self._all += 1
            self._by[who] = self._by.get(who, 0) + 1
            return True

    def leave(self, who):
        with self._lock:
            self._all -= 1
            n = self._by.get(who, 1) - 1
            if n:
                self._by[who] = n
            else:
                self._by.pop(who, None)

    def count(self):
        with self._lock:
            return self._all


WAITERS = Waiters()


def parse_events_qs(qs):
    """`since=N&wait=S` (both optional, decimal integers) -> ((since, wait), error)."""
    since, wait = 0, 0
    for part in qs.split("&") if qs else ():
        key, _, val = part.partition("=")
        if key not in ("since", "wait"):
            return None, f"unknown parameter {key!r}"
        if not _EVENTS_QS.match(val):
            return None, f"{key} must be a whole number"
        if key == "since":
            since = int(val)
        else:
            wait = min(int(val), EVENTS_WAIT_MAX)
    return (since, wait), None


def _events(handler, port, who, buckets, waiters=None):
    """The engine's page and jam events with host times (front end /api/events, station-6), read only."""
    waiters = waiters or WAITERS
    got, err = parse_events_qs(handler.path.partition("?")[2])
    if err:
        return _reply(handler, 400, {"error": err})
    since, wait = got
    if not buckets.allow(who, "events"):
        return _rate_limited(handler)
    waiting = wait > 0 and waiters.enter(who)
    if not waiting:
        wait = 0
    try:
        code, data = _fetch(
            port, "GET", f"/api/events?since={since}&wait={wait}", timeout=UPSTREAM_TIMEOUT + wait, cap_kind="events"
        )
    except OSError:
        return _reply(handler, 502, {"error": "the unit's front end is not answering"})
    finally:
        if waiting:
            waiters.leave(who)
    if code != 200:
        return handler._send(code, data, JSON, cache=False)
    try:
        events = json.loads(data)
    except ValueError:
        events = None
    if not isinstance(events, list):
        return _reply(handler, 502, {"error": "the unit's front end answered something that is not a list of events"})
    return _reply(handler, 200, events[-EVENTS_MAX:])


def _activity(handler, station, port, who, buckets):
    """The printer's mechanism events (mfp_activity.py): read-only, derived here, never the front end's own log."""
    since, err = mfp_activity.parse_since(handler.path.partition("?")[2])
    if err:
        return _reply(handler, 400, {"error": err})
    if not buckets.allow(who, "activity"):
        return _rate_limited(handler)

    def fetch_state():
        try:
            code, data = _fetch(port, "GET", "/api/state")
            return json.loads(data) if code == 200 else None
        except (OSError, ValueError):
            return None

    return _reply(handler, 200, mfp_activity.tracker(station, fetch_state).ask(since))


def _get_kind(rest):
    """The content kind of an allowlisted GET, or None. Files by strict name only."""
    kind = GET_ALLOWED.get(rest)
    if kind:
        return kind
    head, _, name = rest.partition("/")
    if head == "pages" and _PAGE_FILE.match(name) and ".." not in name:
        return "png"
    if head == "originals" and _ORIGINAL_PNG.match(name):
        return "png"
    if head == "scans" and _SCAN_FILE.match(name):
        return "jpg"
    return None


def _rate_limited(handler):
    handler._send(429, json.dumps({"error": "slow down"}), JSON, cache=False, extra={"Retry-After": "1"})
