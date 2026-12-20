"""/mfp/<station>/... — the hardware plane of a station that is a piece of
office equipment (the HP M477 printer, `hpm477`; docs/lab/HPM477-STATION-BRIEF.md §4).

The panel's picture and touch ride the ordinary stream. Everything else — doors,
trays, paper, jams, the output bin and its page images — is the unit's own
front end: one loopback HTTP process per unit with NO authentication of its
own. This module is the only way a browser reaches it, and it is NOT a proxy:

  * a per-endpoint ALLOWLIST (below) — anything not named is 404, whatever the
    front end happens to serve (`/api/shutdown`, `/api/events`, `/api/line`,
    `/api/scan` and `/device/` are deliberately unrouted);
  * every POST body is parsed, validated key by key, and the upstream gets a
    FRESHLY SERIALISED copy of the validated dict, never the caller's bytes;
  * the response is forwarded as a fixed content type with a size cap, not the
    upstream's headers;
  * a token bucket per (session, endpoint class) — touch/key snappy, the rest
    progressively tighter.

WHO. The public gate (auth/gate.py) has already refused the walk-in and anon
roles, which have no business here; this module re-checks and accepts only
`viewer` (visitor endpoints) and `admin` (all of them). On the LAN listener,
which has no sessions, the visitor endpoints are open like the rest of the LAN
and the admin ones need the box-side operator token on a loopback peer — the
same bar as `/clientcmd/admin`.

WHERE. The upstream port is read, per request, from the station's row in the
signaling document (`tiles.json`, the same file `/signal/<tile>.json` reads):
`mfpPort`. `DEFAULT_PORTS` backs it for a station whose registry row does not
carry the field yet. The host is always 127.0.0.1.
"""

from __future__ import annotations

import contextlib
import hashlib
import http.client
import json
import re
import threading
import time

try:
    import tracing
except ImportError:  # pragma: no cover - import shape only
    from serve import tracing

JSON = "application/json"

#: station id -> loopback port, for rows that predate the `mfpPort` field.
DEFAULT_PORTS = {"hpm477": 31477}

_STATION = re.compile(r"[a-z0-9][a-z0-9-]{0,40}\Z")
_PAGE_FILE = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]{0,127}\.png\Z")
JSON_CAP = 1024  # a validated body is a handful of small keys
PRINT_CAP = 4 << 20  # raw printer data, admin only
RESPONSE_CAPS = {"json": 256 << 10, "png": 16 << 20}
UPSTREAM_TIMEOUT = 15.0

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


def _phone(b, admin):
    _only(b, ("cord", "hangup", "ring", "cng") if admin else ("cord", "hangup"))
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


def _pace(b):
    _only(b, ("pace", "restart"))
    pace = b.get("pace", "auto")
    if pace is not None and pace != "auto":
        pace = _int(pace, 0, 32, "pace")
    out = {"pace": pace}
    if "restart" in b:
        out["restart"] = _bool(b["restart"], "restart")
    return out


def _snmp(b):
    _only(b, ("s",), ("s",))
    s = b["s"]
    if type(s) not in (int, float) or not 0 <= s <= 120:
        raise ValueError("s must be a number of seconds 0..120")
    return {"s": s}


# name -> (class, validator). "visitor" bodies take (body); admin-capable take (body, admin).
GET_VISITOR = {"api/state": "json", "api/pages": "json", "api/screen.png": "png"}
POST_VISITOR = {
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
    "api/phone": ("hw", None),  # needs the role: see _validate
    "api/take": ("hw", lambda b: _only(b, ()) and {}),
    "api/feeder": ("hw", lambda b: {"sheets": _int(_only(b, ("sheets",)).get("sheets", 1), 0, FEEDER_MAX, "sheets")}),
}
POST_ADMIN = {
    "api/power": ("admin", lambda b: {"on": _bool(_only(b, ("on",), ("on",))["on"], "on")}),
    "api/jam": ("admin", _jam),
    "api/supplies": (
        "admin",
        lambda b: {"profile": _enum(_only(b, ("profile",), ("profile",))["profile"], SUPPLY_PROFILES, "profile")},
    ),
    "api/pace": ("admin", _pace),
    "api/snmp": ("admin", _snmp),
    "api/print": ("admin", None),  # raw bytes, handled separately
}

# ---- rate limits: class -> (tokens per second, burst) -------------------------
LIMITS = {"get": (30.0, 60.0), "touch": (10.0, 20.0), "hw": (2.0, 8.0), "admin": (1.0, 4.0)}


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


def _fetch(port, method, upstream_path, body=None, ctype="json"):
    """One bounded request to the unit's front end -> (status, bytes)."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=UPSTREAM_TIMEOUT)
    try:
        headers = {"Connection": "close"}
        if body is not None:
            headers["Content-Type"] = "application/json" if ctype == "json" else "application/octet-stream"
        conn.request(method, upstream_path, body=body, headers=headers)
        resp = conn.getresponse()
        cap = RESPONSE_CAPS["png" if upstream_path.endswith(".png") else "json"]
        data = resp.read(cap + 1)
        if len(data) > cap:
            return 502, b'{"error": "upstream response too large"}'
        return resp.status, data
    finally:
        conn.close()


def _who(handler, auth, session_token):
    """-> (rate key, is_admin, error) for this caller. error is (code, text) or None."""
    if handler.public:
        token = session_token(handler)
        user = auth.user_for_token(token) if auth and token else None
        if not user:
            return None, False, (401, "sign in first")
        if user.get("role") not in ("viewer", "admin"):
            return None, False, (403, "not yours")
        return hashlib.sha256(token.encode()).hexdigest()[:16], user["role"] == "admin", None
    peer = handler.client_address[0] if handler.client_address else "unknown"
    return peer, handler._admin_identity() is not None, None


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
    who, admin, err = _who(handler, auth, session_token)
    if err:
        return _reply(handler, *err)
    port = _port_for(station, tiles_loader())
    if port is None:
        return _reply(handler, 404, {"error": "no hardware plane for this station"})
    span = tracing.current()
    span.attr("kh.station", station)
    span.attr("kh.mfp.endpoint", rest if rest.startswith("api/") else "pages")

    if method in ("GET", "HEAD"):
        kind = GET_VISITOR.get(rest)
        if rest.startswith("pages/") and _PAGE_FILE.match(rest[6:]) and ".." not in rest:
            kind = "png"
        if kind is None:
            return _reply(handler, 404, {"error": "not found"})
        if not buckets.allow(who, "get"):
            return _rate_limited(handler)
        try:
            code, data = _fetch(port, "GET", "/" + rest)
        except OSError:
            return _reply(handler, 502, {"error": "the unit's front end is not answering"})
        ctype = "image/png" if kind == "png" and code == 200 else JSON
        return handler._send(code, data, ctype, cache=False)

    spec = POST_VISITOR.get(rest) or POST_ADMIN.get(rest)
    if method != "POST" or spec is None:
        return _reply(handler, 404, {"error": "not found"})
    cls, validate = spec
    if rest in POST_ADMIN and not admin:
        return _reply(handler, 403, {"error": "operator only"})
    if not buckets.allow(who, cls):
        return _rate_limited(handler)
    if rest == "api/print":
        raw, err = _read_raw(handler, PRINT_CAP)
        if err:
            return _reply(handler, *err)
        payload, ctype = raw, "raw"
    else:
        body, err = handler.read_json_body(JSON_CAP)
        if err:
            return _reply(handler, *err)
        try:
            clean = _phone(body, admin) if rest == "api/phone" else validate(body)
        except ValueError as e:
            return _reply(handler, 400, {"error": str(e)})
        payload, ctype = json.dumps(clean).encode(), "json"
    try:
        code, data = _fetch(port, "POST", "/" + rest, payload, ctype)
    except OSError:
        return _reply(handler, 502, {"error": "the unit's front end is not answering"})
    return handler._send(code, data, JSON, cache=False)


def _rate_limited(handler):
    handler._send(429, json.dumps({"error": "slow down"}), JSON, cache=False, extra={"Retry-After": "1"})
