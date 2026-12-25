"""What holds for EVERY request and EVERY response, before any route runs.

`GuardedHandler` is the base of the serving process's handlers. It owns the
framing (`_send`, body reading, keep-alive) and the rules that must not depend
on a route remembering them:

  * the path is refused when its decoded form is not the plain path the gate and
    the router reason about (`bad_target`);
  * a connection carries another request only after a plain GET/HEAD: anything
    that may have left bytes behind it, or that asked for another protocol, is
    the last request on its connection (`must_close`);
  * a browser-sent write comes from the gallery's own pages (`same_origin`);
  * every response carries the security headers, and every HTML document a
    Content-Security-Policy built from its own bytes (`page_policy`).

No CORS header is ever sent: the gallery's pages are same-origin with its API,
and no other site has any business reading it, on the LAN either.
"""

from __future__ import annotations

import base64
import contextlib
import hashlib
import json
import re
from http.server import BaseHTTPRequestHandler
from urllib.parse import unquote, urlsplit

import hosts
from config import OSG_ADMIN_EVAL, SIGNAL_HOST

# The path characters that make "the path" mean two things to two readers.
_ENCODED_SEPARATOR = re.compile(r"%(2f|5c)", re.IGNORECASE)
_CONTROL_OR_BACKSLASH = re.compile(r"[\x00-\x1f\x7f\\]")
_LOCAL_HOSTS = ("localhost", "127.0.0.1", "::1")
_HSTS = "max-age=31536000"


def bad_target(target: str) -> bool:
    """Whether a request target must be refused before anything looks at it."""
    try:
        raw = urlsplit(target).path
    except ValueError:
        return True
    if _ENCODED_SEPARATOR.search(raw):
        return True
    path = unquote(raw)
    if _CONTROL_OR_BACKSLASH.search(path):
        return True
    return any(part in (".", "..") for part in path.split("/"))


def must_close(command: str, headers) -> bool:
    """Whether this request has to be the last one on its connection."""
    if command not in ("GET", "HEAD"):
        return True
    return any(headers.get(name) is not None for name in ("Content-Length", "Transfer-Encoding", "Upgrade"))


def same_origin(headers, public: bool, required: bool = False) -> bool:
    """Whether a write was sent by the gallery itself.

    A browser names the sending page in `Origin` on every POST. A request
    without one is a script, which the LAN listener serves; `required` refuses
    it. On the LAN the page's host must be the host it was sent to, or this
    machine (the dev server's proxy)."""
    origin = headers.get("Origin")
    if origin is None:
        return not required
    if public:
        return origin == hosts.origin(headers)
    try:
        host = urlsplit(origin).hostname
        own = urlsplit(f"//{headers.get('Host') or ''}").hostname
    except ValueError:
        return False
    return bool(host) and (host == own or host in _LOCAL_HOSTS)


_INLINE_SCRIPT = re.compile(rb"<script(?![^>]*\ssrc\s*=)[^>]*>(.*?)</script\s*>", re.IGNORECASE | re.DOTALL)


def _script_hashes(html: bytes) -> str:
    """The CSP sources that allow exactly this document's own inline scripts."""
    hashes = []
    for m in _INLINE_SCRIPT.finditer(html.replace(b"\r\n", b"\n")):
        digest = base64.b64encode(hashlib.sha256(m.group(1)).digest()).decode()
        hashes.append(f"'sha256-{digest}'")
    return " ".join(dict.fromkeys(hashes))


def page_policy(html: bytes, path: str, public_host: str) -> str:
    """The Content-Security-Policy of one HTML document.

    Scripts: the gallery's own files, and the inline scripts that are in the
    served bytes, by hash. `wasm-unsafe-eval` is the 3D hall's mesh decoder.
    `unsafe-eval` is the operator's `clientcmd eval` (three/clientDebug.ts), so
    it follows OSG_ADMIN_EVAL and is never given to the admin pages or to the
    sign-in pages, which do not run that client.
    Connections: the gallery itself and the stations' WebTransport ports, under
    `public_host`, the address the page came from ('' on the LAN)."""
    plain = path in ("/login", "/link", "/account") or path == "/admin" or path.startswith(("/admin/", "/ui/"))
    evaluate = " 'unsafe-eval'" if OSG_ADMIN_EVAL and not plain else ""
    return "; ".join(
        (
            "default-src 'self'",
            f"script-src 'self' 'wasm-unsafe-eval'{evaluate} {_script_hashes(html)}".rstrip(),
            "style-src 'self' 'unsafe-inline'",
            "img-src 'self' data: blob:",
            "media-src 'self' data: blob:",
            "font-src 'self' data:",
            f"connect-src 'self' data: blob: https://{public_host or SIGNAL_HOST}:*",
            "worker-src 'self' blob:",
            "object-src 'none'",
            "base-uri 'none'",
            "form-action 'self'",
            "frame-ancestors 'self'",
        )
    )


#: A document that is not one of our pages but that a browser can still open as
#: one (an SVG): it may be drawn, and may run and load nothing.
_IMAGE_POLICY = "default-src 'none'; style-src 'unsafe-inline'; img-src data:; frame-ancestors 'self'; sandbox"


class GuardedHandler(BaseHTTPRequestHandler):
    # HTTP/1.1 = persistent connections. The grid fetches 60+ poster thumbnails
    # and a station page a dozen hashed assets; under HTTP/1.0 (the stdlib
    # default) every one of those was a fresh TCP + TLS handshake, which is
    # what made the grid visibly reload on every navigation. Every response
    # this server writes is Content-Length framed (_send, the 206/416 paths,
    # auth _reply), which is what keep-alive requires.
    protocol_version = "HTTP/1.1"
    # Headers and body are two writes. Without this the second waits 40 ms for the first to be
    # acknowledged, on every small answer.
    disable_nagle_algorithm = True
    # Reap idle keep-alive connections so parked threads don't accumulate.
    timeout = 75
    # Overridden by PublicH. Gates the auth check, the signaling rewrite and HSTS.
    public = False

    def parse_request(self):
        if not super().parse_request():
            return False
        if must_close(self.command, self.headers):
            self.close_connection = True
        if bad_target(self.path):
            self.close_connection = True
            self.path = "/"
            self._send(400, "bad request\n", "text/plain", cache=False)
            return False
        return True

    def end_headers(self):
        sent = b"".join(getattr(self, "_headers_buffer", [])).lower()
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "SAMEORIGIN")
        if self.public:
            self.send_header("Strict-Transport-Security", _HSTS)
        if self.close_connection and b"\nconnection:" not in sent:
            self.send_header("Connection", "close")
        super().end_headers()

    def _send(self, code, body, ctype, cache=True, extra=None):
        if isinstance(body, str):
            body = body.encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        if ctype.startswith("text/html"):
            # Permissions-Policy: explicitly grant the Fullscreen API to this origin.
            # The top-level document is allowed to use fullscreen by default, but
            # stating it makes the grant self-documenting and immune to any future
            # embedding/proxying that would otherwise disable it (the UI's Fullscreen
            # button requestFullscreen()s from a direct user gesture).
            self.send_header("Permissions-Policy", "fullscreen=(self)")
            path = unquote(urlsplit(self.path).path)
            host = hosts.served(self.headers) if self.public else ""
            self.send_header("Content-Security-Policy", page_policy(body, path, host))
        elif ctype.startswith("image/svg"):
            self.send_header("Content-Security-Policy", _IMAGE_POLICY)
        if not cache:
            self.send_header("Cache-Control", "no-store")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Allow", "GET, HEAD, POST, OPTIONS")
        self.send_header("Content-Length", "0")
        self.end_headers()

    def _read_json_body(self, cap):
        """Read + parse a JSON request body: returns (obj, None) on success or
        (None, (code, msg)) on failure. Content-Length is the ONLY supported
        framing — BaseHTTPRequestHandler does not decode chunked transfer
        coding, so chunked requests are rejected outright."""
        if "chunked" in (self.headers.get("Transfer-Encoding") or "").lower():
            return None, (411, "chunked transfer coding not supported; send Content-Length")
        try:
            n = int(self.headers.get("Content-Length") or 0)
        except ValueError:
            return None, (411, "bad Content-Length")
        if n <= 0:
            return None, (411, "Content-Length required")
        if n > cap:
            # Drain (bounded) before replying so the close after our 413 is
            # orderly instead of a mid-upload reset.
            with contextlib.suppress(OSError):
                self.rfile.read(min(n, 4 * cap))
            return None, (413, f"body exceeds {cap} bytes")
        raw = b""
        while len(raw) < n:
            chunk = self.rfile.read(n - len(raw))
            if not chunk:
                break
            raw += chunk
        try:
            return json.loads(raw.decode("utf-8")), None
        except Exception:
            return None, (400, "invalid JSON")

    def read_json_body(self, cap):
        """Public alias of _read_json_body for the route modules."""
        return self._read_json_body(cap)
