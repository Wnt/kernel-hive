"""What a public visitor may reach before they have signed in.

The LAN listener is untouched by any of this: it keeps the open, tokenless
behaviour every lab script and the live Playwright suite depend on. Only the
loopback listener that the edge tunnel is wired to runs through this gate.

The default is deny. A path is reachable without a session only by being named
here, so adding a route to the server cannot silently publish it.
"""

from __future__ import annotations

from urllib.parse import quote

# Server-side feature reach (serve/probes.py). Two names for one module: the
# serving process puts `scripts/serve` on sys.path, the unit-test runner works
# from `scripts/`. probes.py aliases itself into both so the counters cannot
# split. A missing module must not stop the fence from working, so the last
# resort is a no-op — the call-site gate, not the import, is what proves the
# probe is wired.
try:
    from probes import hit
except ImportError:  # pragma: no cover - import shape only
    try:
        from serve.probes import hit
    except ImportError:

        def hit(_probe: str) -> None:
            """No probes module in this deployment; the fence still works."""


# Spans (serve/tracing.py); see the note on the same import in signal_route.py.
try:
    import tracing
except ImportError:  # pragma: no cover - import shape only
    from serve import tracing

try:
    from . import audience
except ImportError:  # pragma: no cover - imported as a bare module by the CI tests
    import audience

#: The open collection (audience.Collection), which asks the visitor sign-in
#: switch on every request. None until the serving process sets it: closed.
COLLECTION = None

# Reachable with no session: the login page and the auth API itself, plus the
# health probe the deploy scripts poll. Everything else needs a session.
# /link is open because a device arrives there with nothing but a code — it
# is the sign-in path for a device that has no passkey yet.
# /manifest.webmanifest and /sw.js are open because a browser judges the app
# INSTALLABLE by fetching the manifest and its icons WITHOUT credentials (a
# <link rel="manifest"> and the icon reads carry no session cookie); behind the
# gated tunnel they would 401 and Chrome would never offer "Install". None of it
# is private — the app's name, its caching worker, and the museum's mark.
# The two walk-in routes ledger §3 marks `public` are open here because they
# have to be: a stranger with no account polls `/walkin/state` to learn whether
# the plane is open at all, and `/walkin/signup` is how they get an account in
# the first place. Neither leaks anything — the state doc is a switch position
# and a free/size count, and signup is refused unless the switch is at Open.
# The rest of `/walkin/*` (claim, release, reset, manifest) needs a session and
# is deliberately NOT here (PREFLIGHT.md B4).
#
# `/` is open, and it is THE inversion of the funnel (LANDING-REDESIGN-CONTRACT).
# It used to redirect a session-less browser to /login, which meant the first
# thing the museum ever showed a stranger was a form asking them to make a
# passkey for a machine they had not seen. The 3D museum is now the front
# door for everyone — stranger, walk-in and invited — and a front door that 302s
# is not one. What it publishes is the app shell: the same bundle /assets/
# already serves unauthenticated, and every route it CALLS is still fenced.
OPEN_PATHS = frozenset(
    {
        "/",
        # The 3D museum and the 2D collection: both are the app shell, as `/` is.
        # A stranger walks through every room; the screens show published
        # stills, and every live machine stays behind /signal/.
        "/museum",
        "/grid",
        "/healthz",
        "/login",
        "/link",
        "/favicon.ico",
        "/manifest.webmanifest",
        "/sw.js",
        # The landing page itself. A stranger arrives signed out BY DEFINITION,
        # so gating it redirects the entire walk-in audience to /login and no
        # one ever reaches signup. The page shows the closed notice when the
        # switch is not Open, so this is safe at every switch position.
        "/walkin",
        # The exhibits view. It was gated while the projection it reads was
        # gated too; both /walkin/manifest.json and /poster-docs.json are public
        # now, so the page has nothing left to protect and a stranger browsing
        # the museum's placards is the point. /walkin/play/<os> stays gated —
        # that one needs an account and a clone.
        "/walkin/exhibits",
        # The projection (brief 5.3) and the curatorial prose it pairs with.
        # Both are exhibition data by construction — the projection is an
        # allowlist, and a signed-out caller owns no clone, so it carries no
        # signalEndpoint at all.
        "/walkin/manifest.json",
        "/poster-docs.json",
        "/walkin/state",
        "/walkin/signup",
        "/walkin/signup/begin",
        "/walkin/signup/finish",
        # The museum's own lineup, and the boot-replay index that annotates it.
        # Operator's call, 2026-09-14: "just publish the full json, its contents
        # is not a secret."
        #
        # It is not. `gallery-manifest.json` is stamped PUBLIC DATA ONLY by its
        # own generator (`stations-registry.py generate`) and is rendered from
        # `registry/stations/*.json`, every row of which is committed to a
        # public GitHub repo. What it carries is placards: names, years,
        # lineage, blurbs, era software. The one field that looks like an
        # address, `signalEndpoint`, is the PATH `/signal/<id>.json` — and that
        # document, which holds the cert hash and the ticket material, stays
        # gated. A path is not a key.
        #
        # Gating it bought nothing and cost something real: an anonymous
        # visitor's landing page fetched it, was refused, and recovered through
        # `/walkin/manifest.json` — so every stranger's first load carried a red
        # 401 in the console for a refusal that was expected, and the museum
        # kept two documents answering "what is in the collection".
        #
        # Soft-hidden stations (`listed: false` — the dark-launched ones) are
        # still not ON DISPLAY: they carry that flag in the manifest and the SPA
        # filters them out of the grid client-side, exactly as it always has.
        # They were never secret either — a soft hide is "not in the lineup yet",
        # and such a station must stay resolvable at its own URL by design.
        "/gallery-manifest.json",
        "/boot/index.json",
        # About: who keeps the museum, how to reach them, and what a rights holder
        # can ask for. The release notes are drawn on the same page.
        "/about",
        "/release-notes.json",
        # What search engines ask for first (serve/search_pages.py).
        "/robots.txt",
        "/sitemap.xml",
    }
)
# /ui/ is the sign-in and people-management page bundle. It is open in full,
# including admin.js: that file describes an API surface which is documented in
# the repo anyway, and every call it makes is authorized server-side. Keeping
# the rule "the login UI is open" simple beats a per-asset list that will drift.
# /assets/ is the SPA bundle, and it is open because the walk-in landing page IS
# the SPA: a stranger arrives signed out, so refusing the bundle serves them the
# HTML shell with a 401 script and stylesheet — a white page, which is exactly
# what shipped on 2026-08-25. What this publishes is application code, already
# served to every signed-in visitor and readable in a public repo; it publishes
# no data, because every route the bundle CALLS is still gated (the full-fleet
# manifest, the fleet table, station signaling, /admin, /clientcmd*).
# /posters/ holds the captured exhibit stills. The walk-in landing page and its
# exhibits view are built from them, and they are published art, not data.
# /boot/ holds the boot-replay videos the index above names, plus their posters
# and thumbnail sprites. Publishing the index while gating the media it points
# at would list films nobody may watch; these are recordings of a guest booting,
# the same picture the landing page already streams live to strangers.
# /hall/ is the 3D museum's building and machines: models, light and a tour file
# made in this repo (publish-hall.py). Static files, with nothing live in them.
OPEN_PREFIXES = ("/auth/", "/ui/", "/assets/", "/posters/", "/boot/", "/hall/")

# Refused outright on this listener: the command ENQUEUE. Nothing a browser can
# reach may issue a command to the server side. `clientcmd.sh` posts to
# https://127.0.0.1:8443 on the box and is unaffected; a UI session — on a
# phone, on the LAN, or through the edge tunnel — gets a flat 404.
#
# This deliberately gives up issuing commands FROM a phone, which this comment
# used to defend. It does NOT give up debugging a phone, and that distinction is
# the whole point: a phone session is the TARGET. It polls, receives the
# operator's command and reports back, so touch and stylus bugs are as reachable
# as they ever were — more so, because every authenticated session now polls
# rather than only an admin's own tab. The only thing removed is the phone as a
# SOURCE of commands, which is exactly what was asked for.
BLOCKED_PREFIXES: tuple[str, ...] = ("/clientcmd/admin",)

# The command plane is split BY DIRECTION, and the halves are not merely gated
# differently — they are reachable from different places.
#
# The POLL (GET /clientcmd) is the read half: a tab asking "is there a command
# for me?". ANY authenticated gallery session may poll, because remote debugging
# has to work for every visitor, always — the session that fails is exactly the
# one worth reaching, and it is never an operator's own tab. Polling confers no
# authority: it READS the operator's queue, and a tab acts on a command only
# when that command is addressed to it. So the poll is in WALKIN_PATHS below,
# which every signed-in role reaches.
#
# The ENQUEUE (POST /clientcmd/admin) is the write half, and it is in
# BLOCKED_PREFIXES above: unreachable from any browser at all. Issuing a command
# is a box-side act, authenticated by the operator token over loopback.
#
# There is no list of admin-only paths: an admin reaches everything that is not
# blocked, and every other role only what its allowlist names (audience.py).


def is_blocked(path: str) -> bool:
    # Probed HERE rather than at the three call sites, because this predicate is
    # the whole rule and a caller that forgot to probe would be indistinguishable
    # from a refusal that never happens. The counter costs nothing on the common
    # answer: it is inside the `if`, so an ordinary request pays one `startswith`
    # exactly as it always did.
    if path.startswith(BLOCKED_PREFIXES):
        hit("auth.gate.blocked")
        return True
    return False


#: The per-station landing addresses, `/walkin/<station>`.
#:
#: `/` claims whichever machine the broker has (`routes.py`: "a station picked
#: uniformly at random among enabled pools"), so the front door used to be a
#: DIFFERENT station on every load — a refresh handed the visitor a machine they
#: had not chosen and took away the one they were using. The landing page now
#: rewrites itself to this address as soon as a machine is on screen, and this
#: address claims that station on the way back in (spa/src/landing/stationUrl.ts).
#:
#: They are open for exactly the reason `/` is: a stranger arrives signed out by
#: definition, and an address that 302s to /login is not a front door. What they
#: publish is the app shell and nothing else — the same bytes `/` already serves
#: to the same caller. Every route the page then CALLS stays fenced, `/walkin/play/<os>`
#: and `/walkin/claim` included, which is why this is a per-station exact match
#: and not a `/walkin/` prefix.
#:
#: Kept as a literal, and pinned to registry/walkin/*.json by test_gate_walkin.py
#: so enabling a fourth station cannot quietly leave its landing page behind a
#: login form.
WALKIN_LANDING_STATIONS = frozenset({"os2warp", "rhapsody", "win311"})

_WALKIN_LANDING_PREFIX = "/walkin/"


def is_walkin_landing(path: str) -> bool:
    """`/walkin/<station>` for a station the door offers, and nothing deeper."""
    if not path.startswith(_WALKIN_LANDING_PREFIX):
        return False
    return path[len(_WALKIN_LANDING_PREFIX) :] in WALKIN_LANDING_STATIONS


def is_open(path: str) -> bool:
    return path in OPEN_PATHS or path.startswith(OPEN_PREFIXES) or is_walkin_landing(path) or in_collection(path)


def in_collection(path: str) -> bool:
    """Part of the collection, while it is open to visitors without an account."""
    return COLLECTION is not None and COLLECTION.allows(path)


def viewer_allows(path: str) -> bool:
    """Whether an invited visitor may reach `path`: the open set, everything a
    walk-in has, and the viewer's own list. Anything else is refused."""
    if is_blocked(path):
        return False
    if is_open(path) or path in WALKIN_PATHS or path.startswith(WALKIN_PREFIXES):
        return True
    return audience.viewer_extra(path)


def wants_html(accept_header: str | None) -> bool:
    """Whether to answer a signed-out request with the login PAGE rather than a
    401. A browser navigating to the gallery should land on the login screen;
    the SPA's own fetches should get a status code they can act on."""
    return "text/html" in (accept_header or "")


# ---- the walk-in role ------------------------------------------------------
#
# A walk-in is an anonymous stranger with an account (WALKIN-BRIEF.md §5), so
# their fence is an ALLOWLIST and its default is deny — the opposite way round
# from the signed-in gate above, where "authenticated is enough". A route added
# to the server is invisible to walk-ins until it is named here.

# Exact paths a walk-in may reach beyond the open set. `/account` is theirs:
# managing their own passkeys is not an operator power.
WALKIN_PATHS = frozenset(
    {
        "/",
        "/index.html",
        "/account",
        "/walkin",
        "/walkin/state",
        "/walkin/signup",
        "/walkin/claim",
        "/walkin/engage",
        "/walkin/release",
        "/walkin/reset",
        "/walkin/manifest.json",
        "/walkin/exhibits",
        # The curatorial prose. A static document with no live field in it.
        "/poster-docs.json",
        # Telemetry in, aggregate counter out. Debugging a broken stream has to
        # work for the visitor whose stream is broken (STREAM-DEBUGGING.md), and
        # a walk-in is exactly the session nobody can reach any other way.
        "/clientlog",
        # The command POLL — the READ half of the client-debug plane
        # (clientcmd-admin-security.md). Polling confers no authority: a tab
        # only acts on a command addressed to it, and the enqueue half,
        # /clientcmd/admin, stays box-side and BLOCKED for every public role.
        # Without this a walk-in whose stream never painted logged rows but
        # could not be listed by `clientcmd.sh sessions` or answer an `eval` —
        # the iPad walk-in of 2026-09-08, whose Safari bug the plane existed
        # to inspect, was the one session it could not reach.
        "/clientcmd",
        "/usage",
        # Feature-reach counters. A walk-in exercises a DIFFERENT set of the UI
        # than an invited visitor does — the whole walk-in plane, and none of
        # the fleet table — so leaving them out would make exactly the surface
        # built for strangers look unused. It carries no identity to leak
        # (serve/analytics.py stores none) and the report it feeds is read-only.
        "/analytics",
        # Stream-health SAMPLES in, nothing out. Listed for the reason
        # `/clientlog` is listed, only more sharply: a walk-in on a station
        # whose picture is breaking up is the single session whose vitals are
        # worth having, and it is the session nobody can reach any other way.
        # Reads are admin-only behind /auth/vitals/*, so this grants a stranger
        # the ability to report on their own stream and to see nothing.
        "/vitals",
        # Span INGEST only. Reading a trace back needs an admin session and a
        # different route entirely (/auth/traces/*), so a walk-in can report the
        # journey that just failed them and can see nothing.
        "/traces",
    }
)
# Prefixes: the SPA bundle, the museum's own art, and the poster heroes —
# captured stills already published to the webroot.
#
# /staging/ is a per-session PREVIEW of the same bundle (scripts/dev/stage.sh):
# static files only (static_files.py), every API call it makes is root-relative
# and fenced by this same allowlist. Listed so a walk-in guest can review a
# fix on the staged UI before it lands — the iPad Safari session of 2026-09-08
# was a walk-in, and the staged bundle carrying its fix answered 401 to it.
WALKIN_PREFIXES = ("/assets/", "/posters/", "/walkin/play/", "/fonts/", "/staging/")

# The exhibition fields, named to KEEP (brief §5.3). Built as an allowlist so a
# field added to the registry later is invisible to walk-ins until somebody
# deliberately exposes it. `id` is here as the join key the SPA needs to reach
# the poster and hero for a row; it is already public in the poster index.
WALKIN_MANIFEST_FIELDS = (
    "id",
    "displayName",
    "year",
    "era",
    "eraLabel",
    "lineage",
    "arch",
    # The placard's era-facts table (spa/src/ui/ExhibitPoster.tsx) prints RAM,
    # and an 8-bit machine's memory only reads correctly in KB. Both are
    # exhibition facts already public in the gallery manifest.
    "ramMB",
    "ramKB",
    "notes",
    "blurb",
    "eraSoftware",
    "iconicApps",
    "periodBrowser",
    "accent",
)


# ---- the anonymous visitor -------------------------------------------------
#
# A stranger with NO account at all, driving a real machine on their intro-time
# budget (auth/anon.py BUDGET_SECONDS). Their fence is the tightest one here: an allowlist with
# no prefixes whatsoever, holding only the routes the landing page cannot work
# without. It is deliberately NOT `WALKIN_PATHS`, which has grown to cover a
# signed-up walk-in's whole plane — the account page, the staged-bundle preview,
# the command poll, the span ingest. Every one of those is defensible for
# somebody who registered and is defensible for nobody who has not.
#
# What a stranger gets, and why each one is here:
#   /walkin/claim, /walkin/release   drive a machine, and switch machines.
#                                    Switching IS release+claim (contract §
#                                    "Switching stations"), so both are needed.
#   /walkin/engage                   report the first touch ON THEIR OWN clone.
#                                    A stranger's intro time does not start until
#                                    this arrives, so refusing it here would
#                                    leave every anonymous visitor's clock
#                                    stopped and every cell held to the window.
#                                    It names a clone the broker checks against
#                                    the caller's own session and can do nothing
#                                    to anyone else's.
#   /clientlog, /vitals              WRITE-ONLY ingests whose read-back is
#                                    admin-only (see their entries above). The
#                                    hero stream on the landing page is the most
#                                    breakage-prone session in the museum and the
#                                    one nobody can reach any other way; without
#                                    these, a stranger's broken stream is
#                                    invisible to STREAM-DEBUGGING.md.
# Everything else a stranger touches — the landing page, the bundle, the
# posters, /walkin/state, /walkin/signup, the manifest projection — is in
# OPEN_PATHS/OPEN_PREFIXES already and needed no widening at all.
#
# NOT granted, each on purpose: /walkin/reset (a fresh machine is not something
# an anonymous visitor needs; switching covers it), /account (they have none),
# /clientcmd (the debug poll), /usage, /analytics, /traces, /staging/,
# /walkin/play/, and every admin surface.
ANON_PATHS = frozenset(
    {
        "/walkin/claim",
        "/walkin/engage",
        "/walkin/release",
        "/clientlog",
        "/vitals",
    }
)


def anon_allows(path: str, own_signal: str | None = None, ended_signal: str | None = None) -> bool:
    """Whether an anonymous stranger may reach `path`.

    Same shape as `walkin_allows` and the same one interactive surface — their
    OWN clone's signaling document and the webrtc offer under it — over a much
    shorter allowlist. There are no prefixes: a stranger reaches no directory of
    ours except the ones already public to the whole internet.
    """
    hit("auth.gate.anon")
    if is_blocked(path):
        return False
    if own_signal and (path == own_signal or path.startswith(_webrtc_prefix(own_signal))):
        hit("auth.gate.anonOwn")
        return True
    if ended_signal and path == ended_signal:
        # READ-ONLY, and one document wide. The reap clears `own_signal`, so
        # without this the stranger whose intro time just ran out is refused
        # 401 on their own clone and never reaches the 410 `session-end`
        # document that would tell them to register — the conversion moment the
        # whole walk-in plane exists for. Matched EXACTLY, never as a prefix:
        # the webrtc offer under it stays refused, because a session that has
        # ended may explain itself and may not negotiate media.
        hit("auth.gate.anonEnded")
        return True
    if path.startswith("/signal/") or path.startswith("/webrtc/"):
        return in_collection(path)
    if is_open(path):
        return True
    return path in ANON_PATHS


def walkin_allows(path: str, own_signal: str | None = None, ended_signal: str | None = None) -> bool:
    """Whether a `walkin` session may reach `path`.

    `own_signal` is the signaling path of the visitor's OWN clone, minted by
    their claim. It is the only interactive surface a walk-in ever gets: every
    other station's signaling — and the fleet index that would enumerate them —
    is refused here rather than filtered downstream.
    """
    hit("auth.gate.walkin")
    if is_blocked(path):
        return False
    # The two branches below are the ONLY interactive surface a walk-in is ever
    # granted, so they are what separates "a stranger reached the landing page"
    # from "a stranger reached a machine". Probed as one fact, not two: the
    # signaling document and the webrtc offer under it are one visitor doing one
    # thing, and counting them apart would read as twice the reach.
    if own_signal and path == own_signal:
        hit("auth.gate.walkinOwn")
        return True
    if own_signal and path.startswith(_webrtc_prefix(own_signal)):
        hit("auth.gate.walkinOwn")
        return True
    if ended_signal and path == ended_signal:
        # The 410 seam, exactly as in `anon_allows`: one document, read-only,
        # never the webrtc prefix beside it.
        hit("auth.gate.walkinEnded")
        return True
    if path.startswith("/signal/") or path.startswith("/webrtc/"):
        return in_collection(path)
    if is_open(path):
        return True
    return path in WALKIN_PATHS or path.startswith(WALKIN_PREFIXES)


def _webrtc_prefix(own_signal: str) -> str:
    """`/signal/walkin-os2warp-3.json` -> `/webrtc/walkin-os2warp-3/`."""
    clone = own_signal[len("/signal/") : -len(".json")]
    return f"/webrtc/{clone}/"


def allows(path: str, user: dict | None, own_signal: str | None = None, ended_signal: str | None = None) -> bool:
    """The role fence. Every role but `admin` is an allowlist; an unknown role,
    or none, has only the open set."""
    # ATTRIBUTES ON THE REQUEST SPAN, NOT A CHILD SPAN OF THEIR OWN. This
    # decision is a dict lookup and a `startswith`; a span for it would be a
    # zero-millisecond row in every public flame graph, adding a bar and no
    # information. What is worth having is WHICH branch answered, on the span
    # that is already there — a 403 in a trace is otherwise indistinguishable
    # from a 403 in the access log. The ROLE is recorded and the user is NOT:
    # a role is a policy fact, an id is an identity, and traces.py refuses
    # `enduser.id` at intake for exactly this reason.
    span = tracing.current()
    role = (user or {}).get("role") or "anonymous"
    span.attr("kh.auth.role", role)
    if user and user.get("role") == "anon":
        allowed = anon_allows(path, own_signal, ended_signal)
        span.attr("kh.auth.decision", "allow" if allowed else "deny")
        return allowed
    if user and user.get("role") == "walkin":
        allowed = walkin_allows(path, own_signal, ended_signal)
        span.attr("kh.auth.decision", "allow" if allowed else "deny")
        return allowed
    # Reached only for a GATED path on the PUBLIC listener — `is_open` has
    # already short-circuited the login page, the bundle and the posters, and
    # the LAN listener never enters the gate at all. So this is not a request
    # counter: it is "the invited plane was used", against which the walk-in
    # counts above are readable.
    if role == "admin":
        hit("auth.gate.invited")
        allowed = not is_blocked(path)
    elif role == "viewer":
        hit("auth.gate.invited")
        allowed = viewer_allows(path)
    else:
        allowed = is_open(path) and not is_blocked(path)
    span.attr("kh.auth.decision", "allow" if allowed else "deny")
    return allowed


def landing_for(user: dict | None, asked: str = "") -> str:
    """Where to send a browser that was refused an HTML page. A walk-in belongs
    on the walk-in landing page, not on the invited plane's login screen, and an
    invited visitor, who has signed in already, at the front door.

    A STRANGER is deliberately not special-cased here, even though `/` is now
    their front door: this redirect only ever fires for a GATED page, and the
    honest answer to "you asked for /admin signed out" is still the login form.
    A stranger reaching the museum asks for `/`, which is open, and never
    arrives here at all. `asked` is the request target they were refused; the login
    page returns them to it (authui/common.js `afterSignIn` decides whether it may).
    """
    if not user:
        return f"/login?next={quote(asked, safe='/')}" if asked else "/login"
    return "/walkin" if user.get("role") == "walkin" else "/"


def walkin_manifest(entries: list[dict], own: dict | None = None) -> dict:
    """Project the gallery manifest down to what a walk-in may see.

    Two rules, both from brief §5.3. The fields are named to KEEP, never
    deleted to hide. And `signalEndpoint`/`transport` — the interactive
    surface — survive for exactly one row: the station the visitor holds a
    clone of, carrying the CLONE's endpoint, not the museum station's.

    `own` is `{"station": …, "clone": …, "signalEndpoint": …, "transport": …}`
    or None for a visitor who has not claimed anything yet.
    """
    playable = (own or {}).get("station")
    rows = []
    for entry in entries:
        # Dark-launched exhibits are not public yet, walk-ins included.
        if entry.get("listed") is False:
            continue
        row = {key: entry[key] for key in WALKIN_MANIFEST_FIELDS if key in entry}
        if playable and entry.get("id") == playable:
            row["signalEndpoint"] = own["signalEndpoint"]
            row["transport"] = own.get("transport", "streamhost")
            row["clone"] = own.get("clone", "")
            row["playable"] = True
        rows.append(row)
    return {"_projection": "walk-in allowlist; exhibition fields only", "entries": rows}
