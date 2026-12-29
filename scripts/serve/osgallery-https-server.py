#!/usr/bin/env python3
"""osgallery-https-server.py

Single-origin HTTPS server for the Kernel Hive SPA that gives the browser a
SECURE CONTEXT (required for WebTransport / WebCodecs) and, from the SAME
ORIGIN, the per-tile streamhost signaling JSON.

Serves:
  GET /                         -> SPA index.html (dist)
  GET /assets/... , /*.png ...  -> static files from WEBROOT (SPA build)
  GET /<client-route>           -> SPA fallback to index.html (no dot in path)
  GET /signal/<tile>.json       -> {"host","udpPort","certHashB64"} read LIVE
                                   from the tile's streamhost cert-hash file, so
                                   cert ROTATION is picked up with no restart.
  POST /webrtc/<tile>/offer     -> platform non-trickle SDP proxy; every tile in
                                   SIGNAL_CONFIG is routed to one generic bridge.
  GET /signal/index.json        -> list of configured tiles + their udpPort
  GET/POST /walkin/*            -> the walk-in plane (walkin_plane.py): the public
                                   pool state, passkey signup, and ONE private
                                   clone per visitor. Absent — every route 404s
                                   into the SPA fallback — unless WALKIN_REGISTRY
                                   names a directory. Who may reach it is the
                                   /admin switch's answer, floored by WALKIN_OPEN.
  POST /turn                    -> whose turn it is at a station, for the page that has
                                   it open (capacity.py; the switches: /admin/capacity)
  GET /healthz                  -> "ok"
  POST /restore/<osId>          -> reset ONE tile to its golden fixture (no token —
                                   LAN-gated + non-destructive): runs reset-tile.sh <osId>,
                                   which does a live QMP `loadvm golden` or a
                                   cold-boot restart per golden-manifest.json.
                                   Wired to StreamView's "Restore to golden" button.
  POST /clientlog               -> untokened browser telemetry sink, open to EVERY session
                                   (the visitor whose stream failed is the one whose
                                   telemetry matters most). Body is one
                                   JSON event object or an ARRAY of events; each
                                   is appended as one JSONL line (+srvTs, +ip) to
                                   CLIENTLOG (clientlog.jsonl). Retention is a
                                   ROLLING WINDOW (CLIENTLOG_RETENTION_SECS,
                                   default 36 h) pruned by age, with
                                   CLIENTLOG_MAX as a runaway size backstop.
  GET  /clientcmd?since=<seq>   -> command polling for ANY authenticated gallery
                                   session (the READ half). Every visitor tab
                                   registers and is reachable, so any session can
                                   be debugged. Re-reads CLIENTCMD (clientcmd.json)
                                   fresh per request, returns only cmds seq > since.
                                   Polling reads the queue; it confers nothing.
  POST /clientcmd/admin         -> enqueue a command (the WRITE half) — BOX-SIDE
                                   ONLY: refused outright on the public listener
                                   (auth/gate.py BLOCKED_PREFIXES) and, on this
                                   one, requires a LOOPBACK peer plus a valid
                                   X-Admin-Token (CLIENTCMD_TOKEN, read fresh per
                                   request). No UI session can issue a command.
                                   Atomic tmp+replace write, queue trimmed to the
                                   last 100 cmds. Every accepted command is
                                   appended to CLIENTCMD_AUDIT. The eval command
                                   runs arbitrary JavaScript in the targeted
                                   browser and needs no further opt-in — set
                                   OSG_ADMIN_EVAL=0 to disable it.

Everything is TLS-wrapped with a cert the user's Chrome trusts (the local CA
leaf from gen-local-ca.sh). CORS is permissive so a throwaway test page on
another localhost origin can also read /signal/*.json during bring-up.

Config: a tiles JSON file (SIGNAL_CONFIG), mapping tile-id -> deploy info. WebRTC
is deliberately NOT configured here: it is a platform capability for every key.
  {
    "reactos": { "udpPort": 4433, "hashFile": "/data/vms/streamhost/run951/cert_hash_b64.txt" },
    "win95": { "udpPort": 54091, "hashFile": "/data/vms/streamhost/stations/win95/cert_hash_b64.txt" }
  }

Env (all optional except paths):
  WEBROOT        dir of the built SPA (contains index.html)         [required]
  SIGNAL_CONFIG  path to tiles JSON                                  [required]
  BIND_IP        listen address                       (default 0.0.0.0)
  PORT           listen port                           (default 8443)
  CERT           TLS cert (leaf or fullchain) PEM                    [required]
  KEY            TLS private key PEM                                 [required]
  SIGNAL_HOST    host value put in signaling JSON      (default 192.0.2.10)
  WEBRTC_BRIDGE_UPSTREAM one generic loopback bridge base (default http://127.0.0.1:18080)
  WEBRTC_ICE_SERVERS_FILE platform ICE JSON (default <server dir>/webrtc-ice-servers.json)
  CLIENTLOG      telemetry JSONL path        (default <server dir>/clientlog.jsonl)
  CLIENTLOG_MAX  size backstop in bytes                       (default 67108864)
  CLIENTLOG_RETENTION_SECS rolling telemetry window in seconds   (default 129600)
  CLIENTCMD      command queue JSON path      (default <server dir>/clientcmd.json)
  CLIENTCMD_TOKEN admin token file    (default <server dir>/pki/clientcmd.token)
  CLIENTCMD_AUDIT issued-command audit trail (default <server dir>/clientcmd-audit.jsonl)
  USAGE_STATS    interaction-counter file     (default <server dir>/usage-stats.json)
  OSG_ADMIN_EVAL set to 0 to DISABLE arbitrary-JS eval commands   (default on)
  WALKIN_REGISTRY registry/walkin dir     (default /data/kernel-hive/registry/walkin)
  WALKIN_REPO    repo root the launcher paths resolve against (default /data/kernel-hive)
  WALKIN_TICK_SECS pool watchdog interval in seconds               (default 15)
  WALKIN_OPEN    walk-in env FLOOR; unset/0 = closed whatever the switch says
  WALKIN_ARP_PRIME override the plane's ARP-priming template (default: clone.py's
                 `wi-clonecell prime`); NEVER set it empty — that disables priming

The route bodies live beside their config/globals in dedicated modules
(static_files.py, webrtc.py, clientlog.py, clientcmd.py, restore.py,
signal_route.py, mfp_route.py, usage.py, config.py) — this file is the HTTP handler skeleton
(auth gating) plus do_GET/do_POST dispatch to them; what holds for every
request and response, whatever the route, is http_guard.py.
"""

import contextlib
import ipaddress
import json
import ssl
import sys
import threading
from http.server import ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, unquote, urlparse

# The auth package sits beside this file, which systemd starts by absolute path
# rather than as a module, so its directory is not on sys.path by default.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import capacity  # noqa: E402  (/turn: whose turn it is, and the load guard)
import clientcmd  # noqa: E402
import clientlog  # noqa: E402
import deploy_hint  # noqa: E402
import hosts  # noqa: E402  (the museum's addresses, and which of them send on)
import http_guard  # noqa: E402  (framing, path, origin and header rules for every request)
import loadtest  # noqa: E402  (our own load tests are not visitors)
import logsink  # noqa: E402
import mfp_route  # noqa: E402  (/mfp/<station>/ hardware plane)
import ops_client  # noqa: E402  (what needs more rights than this process has)
import print_activity_route  # noqa: E402  (/print-activity: who is printing on hpm477)
import restore  # noqa: E402
import search_pages  # noqa: E402  (robots.txt, the sitemap, each page's own words, 404)
import signal_route  # noqa: E402
import static_files  # noqa: E402
import station_access  # noqa: E402  (who may use each machine: /admin/machines)
import station_prints  # noqa: E402  (/prints/<station>: what its own printer put on paper)
import station_sounds  # noqa: E402  (/sounding/<station>: whether its synthesizer plays now)
import telemetry_routes  # noqa: E402
import telemetry_stores  # noqa: E402  (the /analytics + /coverage + /traces group)
import tracing_http  # noqa: E402  (request spans into TRACES; docs/lab/TRACE-CONTEXT.md)
import usage  # noqa: E402
import visit_feeds  # noqa: E402  (the deeds seen on the box, and other sites' numbers)
import walkin_plane  # noqa: E402  (the walk-in seams; contract ledger §3.1)
import webrtc  # noqa: E402
from auth import audience, gate, operator_routes  # noqa: E402  (box-side /auth/invite/issue)
from auth import routes as auth_routes  # noqa: E402
from auth.service import AuthService  # noqa: E402
from config import (  # noqa: E402
    AUTH_PAGES,
    AUTH_STATE,
    BIND_IP,
    CERT,
    KEY,
    OSG_ADMIN_EVAL,
    OUTSIDE_DB,
    PORT,
    PUBLIC_BIND,
    PUBLIC_HOST,
    PUBLIC_ORIGIN,
    PUBLIC_PORT,
    SIGNAL_CONFIG,
    SIGNAL_HOST,
    STREAM_KEY_FILE,
    WEBROOT,
)
from static_files import MIME  # noqa: E402

# Both filled in by main() when the public listener is enabled; the request
# handlers reach them as module globals.
AUTH = None
STREAM_KEY = b""
CAPACITY = capacity.Capacity()
STATIONS = station_access.StationAccess()
# The four telemetry stores and the sink that writes to one of them, built as a
# group by serve/telemetry_stores.py — the same seam, and for the same reason,
# as the route group in telemetry_routes.py: this file sits on the 600-line hard
# cap and a fourth pillar did not fit.
USAGE, ANALYTICS, COVERAGE, TRACES, LOGS, TELEMETRY = telemetry_stores.build(SIGNAL_HOST or "labhost")


# The deploy trigger (docs/lab/CONTINUOUS-DEPLOY-PROPOSAL.md §1.1). Its entire
# side effect is bumping one file's mtime; it runs no git operation, spawns no
# process, and CANNOT say what to deploy. The signing keys are the operations
# service's alone (ops_server.py). Without that service there are none, and an
# unarmed receiver answers 503 to everything.
DEPLOY_HINT = ops_client.RemoteHints() if ops_client.enabled() else deploy_hint.HintReceiver(keys={})


class H(http_guard.GuardedHandler):
    server_version = "osgallery-https/1.0"

    def do_HEAD(self):
        self.do_GET()

    def _public_gate(self, path: str) -> bool:
        """Public listener only: decide whether this request may proceed.

        Returns True to continue into the ordinary routing. Anything else has
        already been answered here.
        """
        if gate.is_blocked(path):
            self._send(404, json.dumps({"error": "not found"}), MIME[".json"], cache=False)
            return False
        if gate.is_open(path):
            return True
        session_user = AUTH.user_for_token(auth_routes.session_token(self))
        # A caller with NO session is no longer automatically nobody: since the
        # landing redesign a stranger may be driving a machine on an anonymous
        # intro-time budget, and `visitor_for` turns their cookie into a synthetic
        # `role='anon'` user (walkin_plane.py). Everything below is unchanged for
        # everyone else.
        user = walkin_plane.visitor_for(AUTH, self, session_user)
        # Every role but admin is an allowlist (auth/gate.py, auth/audience.py). A
        # walk-in's and a stranger's one interactive surface is their OWN clone,
        # so the gate is told which clone that is.
        # `ended_signal` is the 410 seam: the reap that ends a stranger's intro
        # time also clears `own_signal`, so without it the fence refuses them
        # their own clone 401 and the "your time is up — register" document is
        # unreachable for the only role that needs it.
        if user and gate.allows(path, user, walkin_plane.own_signal(user), walkin_plane.ended_signal(user)):
            return True
        if gate.wants_html(self.headers.get("Accept")):
            # A browser typing the hostname in should land on a page it can act
            # on, not a bare 401 — and for a walk-in that page is the walk-in
            # landing, never the invited plane's login screen.
            to = gate.landing_for(session_user, self.path)
            self._send(302, "", "text/plain", cache=False, extra={"Location": to})
            return False
        # `session_user`, NOT `user`: a synthetic anonymous visitor is not a
        # signed-in one, and answering 403 to a caller who has never signed in
        # would tell every unauthenticated fetch in the SPA the wrong thing.
        code, message = (403, "not yours") if session_user else (401, "sign in first")
        self._send(code, json.dumps({"error": message}), MIME[".json"], cache=False)
        return False

    def _require_session(self, surface: str) -> bool:
        """Authenticate the READ half of the command plane: the poll a tab makes.

        Remote debugging must work for EVERY session, always — the visitor whose
        stream is broken is exactly the one worth reaching, and they are never an
        operator. So any authenticated gallery session may poll, and every visitor
        while the collection needs no account. The LAN listener
        stays open exactly as it has always been (it is the lab's own network and
        every lab script depends on it), which makes the poll behave precisely
        like /clientlog: untokened on LAN, session-gated on the public edge.

        This grants no authority: the poll answers only the commands addressed to
        the calling tab (clientcmd.addressed_to). Issuing
        one remains _require_box_side's job, and that is box-side only.
        """
        if not self.public:
            return True
        if clientcmd._clientcmd_token_ok(self.headers.get("X-Admin-Token")):
            return True
        if AUTH and (AUTH.collection.is_open() or AUTH.user_for_token(auth_routes.session_token(self))):
            return True
        self._send(401, json.dumps({"error": "sign in first"}), MIME[".json"], cache=False)
        return False

    def _admin_identity(self):
        """Who authorized this enqueue, for the audit record — never a secret.

        Returns a short string or None if the request is not authorized. The
        operator token is NEVER echoed: only the fact that a valid one was
        presented, and the loopback peer it came from.
        """
        if not self._peer_is_loopback():
            return None
        if clientcmd._clientcmd_token_ok(self.headers.get("X-Admin-Token")):
            return f"token@{self.client_address[0] if self.client_address else 'local'}"
        return None

    def _peer_is_loopback(self) -> bool:
        """Whether this request came from the box itself.

        MUST NOT be used on the public listener, and refuses to be: that
        listener is bound to loopback with the edge tunnel proxying into it, so
        EVERY peer there is 127.0.0.1 and this would answer True for a visitor
        on the other side of the world. On the LAN listener the peer is real.
        The enqueue path is 404'd on the public listener before routing anyway
        (gate.BLOCKED_PREFIXES); this is the belt to that braces.
        """
        if self.public:
            return False
        peer = self.client_address[0] if self.client_address else ""
        try:
            return ipaddress.ip_address(peer).is_loopback
        except ValueError:
            return False

    def _require_box_side(self, surface: str) -> bool:
        """Guard the ENQUEUE: it is a box-side act, not a browser-reachable one.

        Two independent conditions, both required. The peer must be loopback —
        so nothing a browser can reach, on any listener, can issue a command —
        and the operator token must be presented as defence in depth. The public
        listener never gets here at all: gate.BLOCKED_PREFIXES 404s the path
        before routing. `clientcmd.sh` posts to https://127.0.0.1:8443, so the
        operator's workflow is unchanged.
        """
        if self._admin_identity() is not None:
            return True
        client = self.client_address[0] if self.client_address else "unknown"
        reason = "non-loopback peer" if not self._peer_is_loopback() else "bad/missing token"
        sys.stderr.write(f"[serve] {surface} DENIED ({reason}, peer={client})\n")
        self._send(404, json.dumps({"error": "not found"}), MIME[".json"], cache=False)
        return False

    def do_POST(self):
        path = unquote(urlparse(self.path).path)
        # POST /kh/deploy-hint — the deploy trigger (§1.1). MUST be dispatched
        # BEFORE `_public_gate`: authorisation here is write access to the REPO,
        # proved by the HMAC over the raw body, not a visitor session. GitHub
        # has no cookie, so behind the gate every delivery is 401 — which is
        # exactly what happened on the first real ping, while the LAN listener
        # (where `self.public` is false and the gate never runs) answered 202
        # and made the route look correct. The comment on the misplaced version
        # already claimed "outside the public gate"; the code did not do it.
        # Verify this route on the PUBLIC listener or you have tested nothing.
        if path == "/kh/deploy-hint":
            return deploy_hint.handle_post(self, DEPLOY_HINT)

        # Every write below is a gallery page's own, or (LAN) a script's.
        if not http_guard.same_origin(self.headers, self.public):
            return self._send(403, json.dumps({"error": "bad origin"}), MIME[".json"], cache=False)

        if self.public:
            if auth_routes.dispatch(self, path, "POST", AUTH, hosts.origin(self.headers)):
                return
            if not self._public_gate(path):
                return
            if walkin_plane.dispatch(self, path, "POST", AUTH, hosts.origin(self.headers)):
                return

        if STATIONS.refuses(self, path):
            return None
        if path == "/turn":
            return CAPACITY.handle(self, AUTH)
        if path == "/visit":
            return CAPACITY.visit(self, AUTH)
        if CAPACITY.refuses(self, AUTH, path):
            return self._send(423, json.dumps({"error": "not your turn"}), MIME[".json"], cache=False)

        # Platform WebRTC signaling: every known station routes to the ONE
        # generic bridge by station id (see webrtc.handle_offer).
        if path.startswith("/webrtc/") and path.endswith("/offer"):
            tile = path[len("/webrtc/") : -len("/offer")].strip("/")
            return webrtc.handle_offer(self, tile, signal_route.load_tiles)

        if loadtest.drops(self, path):
            return None

        if path.startswith("/mfp/"):
            if (unit := path.split("/")[2]) in signal_route.load_tiles():
                ops_client.used(unit)
                CAPACITY.touched(self, AUTH, unit)
            return mfp_route.dispatch(self, path, "POST", AUTH, auth_routes.session_token, signal_route.load_tiles)

        # POST /clientlog — untokened LAN/VPN telemetry sink (clientlog.handle_post).
        if path == "/clientlog":
            return clientlog.handle_post(self)

        # POST /usage — one tab's click/keystroke tally (serve/usage.py).
        if path == "/usage":
            # The public listener has already required a session (_public_gate);
            # here we additionally require the report to have been sent BY the
            # gallery, so no other site can spend a visitor's cookie inflating
            # their score. The LAN listener has neither notion and needs neither.
            if self.public and self.headers.get("Origin") != hosts.origin(self.headers):
                return self._send(403, json.dumps({"error": "bad origin"}), MIME[".json"], cache=False)
            user = AUTH.user_for_token(auth_routes.session_token(self)) if (self.public and AUTH) else None
            return usage.handle_post(
                self, USAGE, user["id"] if user else None, also=lambda body: CAPACITY.used(self, user, body)
            )

        # The analytics plane's routes, as a group (serve/telemetry_routes.py).
        if telemetry_routes.dispatch(self, path, "POST", TELEMETRY, hosts.origin(self.headers)):
            return

        if path == "/clientcmd/admin":  # enqueue a command for polling UI tabs.
            if not self._require_box_side("clientcmd enqueue"):
                return
            return clientcmd.handle_admin_post(self, self._admin_identity())
        if path == "/auth/invite/issue":  # box-side viewer invite mint; same gate as above.
            return operator_routes.handle_issue_invite(self, AUTH)

        # POST /restore/<osId> — reset ONE station to its golden fixture.
        if path.startswith("/restore/"):
            osid = path[len("/restore/") :].strip("/")
            if self.public:
                CAPACITY.was_reset(self, AUTH, osid)
            return restore.handle_restore(self, osid)

        return self._send(404, json.dumps({"error": "not found"}), MIME[".json"], cache=False)

    def do_GET(self):
        path = unquote(urlparse(self.path).path)
        if self.public:
            if hosts.answer(self, path, lambda: AUTH.user_for_token(auth_routes.session_token(self))):
                return
            if auth_routes.dispatch(self, path, "GET", AUTH, hosts.origin(self.headers)):
                return
            if CAPACITY.door.leads(path):  # the front page under another name (links.py)
                return static_files.serve_static(self, "/")
            # Firefox completes a typed /admin to /admin/, which the app would answer with the museum.
            if path.endswith("/") and path.rstrip("/") in AUTH_PAGES:
                return self._send(302, "", "text/plain", cache=False, extra={"Location": path.rstrip("/")})
            if search_pages.answer(self, path, gate.is_open):
                return
            if search_pages.missing(path, gate, signal_route.load_tiles):
                if gate.wants_html(self.headers.get("Accept")) and "." not in path:
                    return static_files.serve_static(self, "/", 404)
                return self._send(404, json.dumps({"error": "not found"}), MIME[".json"], cache=False)
            if not self._public_gate(path):
                return
            if walkin_plane.dispatch(self, path, "GET", AUTH, hosts.origin(self.headers)):
                return
            if path in AUTH_PAGES or path.startswith("/ui/"):
                return static_files.serve_auth_ui(self, path)

        if STATIONS.refuses(self, path):
            return None
        if path == "/healthz":
            return self._send(200, "ok\n", "text/plain", cache=False)

        # GET /clientcmd?since=<seq> — authenticated operator-tab command polling.
        if path == "/clientcmd":
            if not self._require_session("clientcmd poll"):
                return
            qs = parse_qs(urlparse(self.path).query)
            return clientcmd.handle_poll(self, qs)

        # GET /usage/stations.json — per-station totals, no identities in it.
        if path == "/usage/stations.json":
            return usage.serve_stations(self, USAGE)

        if telemetry_routes.dispatch(self, path, "GET", TELEMETRY, hosts.origin(self.headers)):
            return

        if path.startswith("/mfp/"):
            return mfp_route.dispatch(self, path, "GET", AUTH, auth_routes.session_token, signal_route.load_tiles)
        if path.startswith(station_prints.PREFIX):
            return station_prints.dispatch(self, path, AUTH, auth_routes.session_token)
        if path.startswith(station_sounds.PREFIX):
            return station_sounds.dispatch(self, path, AUTH, auth_routes.session_token)
        if path == "/print-activity":
            qs = parse_qs(urlparse(self.path).query)
            return print_activity_route.dispatch(self, AUTH, auth_routes.session_token, qs, signal_route.load_tiles)

        if path == "/signal/index.json":
            return signal_route.serve_index(self)

        if path.startswith("/signal/") and path.endswith(".json"):
            tile = path[len("/signal/") : -len(".json")]
            admitted = CAPACITY.admit(self, AUTH, tile)
            if not admitted.ok:
                return self._send(423, json.dumps(admitted.answer), MIME[".json"], cache=False)
            return signal_route.serve_tile(self, tile, STREAM_KEY, admitted)

        # ---- static UI ----
        return static_files.serve_static(self, path)

    def log_message(self, fmt, *args):
        # Through the sink: it stamps the timestamp this file has never had, and
        # decides (not by default) whether to store it — see logsink.access.
        logsink.access(self.address_string(), (fmt % args).translate(self._control_char_table))


class Server(ThreadingHTTPServer):
    # The stdlib's queue of five new connections drops the sixth of a burst for a second.
    request_queue_size = 1024


class PublicH(H):
    """The edge-facing handler: same routes, no implicit trust. See auth/gate.py."""

    public = True


tracing_http.install(H, TRACES)  # one visit one trace; static is NOT traced (tracing_http.route_of)


def _bind_collection(auth):
    """The visitor sign-in switch (auth/collection.py), asked on every request."""
    gate.COLLECTION = audience.Collection(WEBROOT / "gallery-manifest.json", auth.collection.is_open)
    mfp_route.GUESTS = auth.collection.is_open


def _bind_stations(auth):
    """Who may use each machine (auth/machines.py)."""
    STATIONS.start(auth)
    auth_routes.bind_stations(STATIONS)
    CAPACITY.closed = STATIONS.closed


def _bind_capacity(auth):
    """The two switches for a full museum (auth/limits.py) and the host's meters."""
    CAPACITY.start(auth.limits)
    auth_routes.bind_capacity(CAPACITY)
    walkin_plane.HOST_FULL = CAPACITY.host_full
    visit_feeds.start(CAPACITY.door, OUTSIDE_DB)


def _start_public_listener():
    """Bring up the loopback listener the edge tunnel proxies to, if configured.

    Returns the server (already serving on its own thread) or None. Any failure
    here is fatal rather than degraded: a public listener that came up WITHOUT
    its auth state would be an open gallery, which is worse than no gallery.
    """
    global AUTH, STREAM_KEY
    if not PUBLIC_PORT:
        return None
    if not PUBLIC_HOST:
        sys.stderr.write("[serve] FATAL: PUBLIC_PORT is set but PUBLIC_HOST is empty\n")
        sys.exit(1)

    AUTH = AuthService(AUTH_STATE, rp_id=hosts.PASSKEY_HOST, rp_name="OS gallery", origin=PUBLIC_ORIGIN, usage=USAGE)
    AUTH.ceremonies.allow(hosts.origins())
    token = AUTH.ensure_bootstrap()
    if token:
        # Printed once, to the server log, because it is the only way in until
        # somebody redeems it. It is stored as a hash, so this is genuinely the
        # last chance to read it.
        sys.stderr.write(f"[serve] BOOTSTRAP TOKEN (one-time, admin): {token}\n")

    try:
        STREAM_KEY = STREAM_KEY_FILE.read_bytes().strip()
    except OSError:
        STREAM_KEY = b""
    if not STREAM_KEY:
        sys.stderr.write(
            f"[serve] WARNING: no stream-ticket key at {STREAM_KEY_FILE} — public signaling will omit the\n"
            "[serve]          session ticket, and every station will refuse every session.\n"
        )

    _bind_collection(AUTH)
    _bind_capacity(AUTH)
    _bind_stations(AUTH)
    srv = Server((PUBLIC_BIND, PUBLIC_PORT), PublicH)
    threading.Thread(target=srv.serve_forever, daemon=True, name="public-listener").start()
    sys.stderr.write(
        f"[serve] public listener http://{PUBLIC_BIND}:{PUBLIC_PORT}/ -> {PUBLIC_ORIGIN} "
        f"(auth state {AUTH_STATE}, ticket {'on' if STREAM_KEY else 'OFF'}, "
        f"visitors {'need no account' if AUTH.collection.is_open() else 'sign in'})\n"
    )
    return srv


def main():
    if not (WEBROOT / "index.html").is_file():
        sys.stderr.write(f"[serve] FATAL: no index.html under WEBROOT={WEBROOT}\n")
        sys.exit(1)
    _start_public_listener()
    walkin_plane.start(AUTH)
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx.load_cert_chain(certfile=CERT, keyfile=KEY)
    httpd = Server((BIND_IP, PORT), H)
    httpd.socket = ctx.wrap_socket(httpd.socket, server_side=True)
    # The per-boot delimiter this append-mode log file has never had; the trap
    # it closes is written up in serve/logsink.py.
    logsink.boot_banner(
        f"https://{SIGNAL_HOST}:{PORT}/  webroot={WEBROOT}  "
        f"signal={SIGNAL_CONFIG}  admin_eval={'ON' if OSG_ADMIN_EVAL else 'off'}"
    )
    with contextlib.suppress(KeyboardInterrupt):
        httpd.serve_forever()


if __name__ == "__main__":
    main()
