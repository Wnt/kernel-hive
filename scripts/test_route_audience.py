"""Every route the public listener can answer, and who may reach it.

The table below is the museum's access policy in one place, checked against
`serve/auth/gate.py`. The second half reads the route literals out of the
server's and the SPA's own source: a route that is not in the table fails here,
so adding one means deciding who it is for. Until then the fence itself keeps it
closed to every role but `admin`.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SERVE = ROOT / "scripts" / "serve"
sys.path.insert(0, str(SERVE))
sys.path.insert(0, str(SERVE / "auth"))

import gate  # noqa: E402

# auth/walkin.py must not stand in front of the walkin package for a later suite.
sys.path.remove(str(SERVE / "auth"))

audience = gate.audience

NOBODY, ADMIN, VIEWER, WALKIN, ANON = "nobody", "admin", "viewer", "walkin", "anon"
#: From the narrowest audience to the widest; each one includes those before it.
#: `open` needs no session; `anon` is a stranger with an intro-time budget.
LEVELS = (NOBODY, ADMIN, VIEWER, WALKIN, ANON, "open")

# route (a concrete path of it) -> audience
ROUTES = {
    # -- the app shell and the pages in it
    "/": "open",
    "/index.html": WALKIN,
    "/museum": "open",
    "/museum2": VIEWER,
    "/grid": "open",
    "/os/win95": VIEWER,
    "/fleet": VIEWER,
    "/about": VIEWER,
    "/walkin": "open",
    "/walkin/exhibits": "open",
    "/walkin/os2warp": "open",
    "/walkin/play/os2warp": WALKIN,
    "/admin": ADMIN,
    "/admin/walkin": ADMIN,
    "/admin/observability": ADMIN,
    # -- the sign-in pages; every /auth/* call authorizes itself (auth/routes.py)
    "/login": "open",
    "/link": "open",
    "/account": WALKIN,
    "/ui/login.js": "open",
    "/auth/state": "open",
    "/auth/invite/issue": "open",  # box-side only: here auth/routes.py answers it, with a refusal
    # -- published files
    "/assets/index-abcdefgh.js": "open",
    "/posters/win95/desktop.webp": "open",
    "/boot/index.json": "open",
    "/boot/haiku/boot.mp4": "open",
    "/hall/0123456789ab/hall.glb": "open",
    "/favicon.ico": "open",
    "/manifest.webmanifest": "open",
    "/sw.js": "open",
    "/gallery-manifest.json": "open",
    "/poster-docs.json": "open",
    "/release-notes.json": VIEWER,
    "/fleet-table.json": VIEWER,
    "/staging/some-session/": WALKIN,
    "/drafts-0123abcd/": VIEWER,
    "/drafts-0123abcd/trailer.mp4": VIEWER,
    # -- the machines
    "/signal/win95.json": VIEWER,
    "/signal/index.json": ADMIN,
    "/webrtc/win95/offer": VIEWER,
    "/restore/win95": VIEWER,
    "/mfp/hpm477/api/state": VIEWER,
    "/print-activity": VIEWER,
    # -- the walk-in plane
    "/walkin/state": "open",
    "/walkin/signup": "open",
    "/walkin/signup/begin": "open",
    "/walkin/signup/finish": "open",
    "/walkin/manifest.json": "open",
    "/walkin/claim": ANON,
    "/walkin/engage": ANON,
    "/walkin/release": ANON,
    "/walkin/reset": WALKIN,
    # -- a tab's own reports in
    "/clientlog": ANON,
    "/vitals": ANON,
    "/clientcmd": WALKIN,
    "/usage": WALKIN,
    "/analytics": WALKIN,
    "/traces": WALKIN,
    "/logs": VIEWER,
    "/coverage": VIEWER,
    # -- reports out
    "/usage/stations.json": VIEWER,
    "/analytics/report.json": ADMIN,
    "/coverage/report.json": ADMIN,
    # -- operations
    "/healthz": "open",
    "/kh/deploy-hint": ADMIN,  # answered before the gate, by HMAC (deploy_hint.py)
    "/clientcmd/admin": NOBODY,
    # -- never routes: what a stray file or an unnamed route gets
    "/tiles.json": ADMIN,
    "/gallery-manifest.json.presync-1": ADMIN,
    "/some-new-route": ADMIN,
    "/signal/win95": ADMIN,
    "/drafts-0123abcd": ADMIN,
}

USERS = {
    ADMIN: {"id": "a", "role": "admin"},
    VIEWER: {"id": "v", "role": "viewer"},
    WALKIN: {"id": "w", "role": "walkin"},
    ANON: {"id": "anon:x", "role": "anon"},
}


def reaches(path: str, who: str) -> bool:
    if who == "open":
        return gate.is_open(path) and not gate.is_blocked(path)
    return gate.allows(path, USERS[who])


class TestTheTable(unittest.TestCase):
    def test_every_route_has_exactly_the_audience_the_table_says(self):
        for path, widest in ROUTES.items():
            for who in LEVELS[1:]:
                with self.subTest(path=path, who=who):
                    self.assertEqual(reaches(path, who), LEVELS.index(who) <= LEVELS.index(widest))

    def test_a_role_nobody_defined_has_only_the_open_set(self):
        for user in (None, {"id": "x"}, {"id": "x", "role": "editor"}):
            self.assertTrue(gate.allows("/grid", user))
            for path in ("/fleet", "/signal/win95.json", "/clientlog", "/admin"):
                self.assertFalse(gate.allows(path, user), (path, user))


class TestTheCollection(unittest.TestCase):
    """OSG_ANON_COLLECTION: the listed stations, and nothing beside them."""

    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()
        self.manifest = Path(self.dir.name) / "gallery-manifest.json"
        rows = [
            {"id": "win95", "signalEndpoint": "/signal/win95.json"},
            {"id": "android", "signalEndpoint": "/signal/android.json", "listed": False},
            {"id": "riscos"},
        ]
        self.manifest.write_text(json.dumps({"entries": rows}))

    def tearDown(self):
        gate.COLLECTION = None
        self.dir.cleanup()

    def test_it_is_closed_unless_the_server_opens_it(self):
        self.assertIsNone(gate.COLLECTION)

    def test_open_it_adds_the_listed_streams_and_only_those(self):
        before = {p: [reaches(p, w) for w in LEVELS[1:]] for p in ROUTES}
        gate.COLLECTION = audience.Collection(self.manifest)
        streams = ("/os/win95", "/signal/win95.json", "/webrtc/win95/offer")
        for path in streams:
            for who in LEVELS[1:]:
                self.assertTrue(reaches(path, who), (path, who))
        for path in set(ROUTES) - set(streams):
            self.assertEqual([reaches(path, w) for w in LEVELS[1:]], before[path], path)
        for path in (
            "/signal/android.json",
            "/webrtc/android/offer",
            "/signal/riscos.json",
            "/signal/walkin-os2warp-3.json",
            "/signal/index.json",
            "/webrtc/win95/offer/x",
            "/restore/win95",
        ):
            for who in ("open", ANON, WALKIN):
                self.assertFalse(reaches(path, who), (path, who))

    def test_an_unreadable_manifest_is_an_empty_collection(self):
        self.manifest.write_text("{")
        gate.COLLECTION = audience.Collection(self.manifest)
        self.assertFalse(reaches("/signal/win95.json", "open"))


# ---- completeness: the table against the source ---------------------------------

SERVER_SOURCES = ("osgallery-https-server.py", "telemetry_routes.py", "walkin/routes.py", "walkin_plane.py")
_LITERAL = re.compile(r"""path(?:\.startswith\(|\s*==\s*|\s+in\s+)(\(?[^\n:)]*)""")
_WALKIN_LISTS = re.compile(r"_PATHS = \(([^)]*)\)")
_STRING = re.compile(r'"(/[^"]*)"')


def server_routes() -> set[str]:
    found = set()
    for name in SERVER_SOURCES:
        text = (SERVE / name).read_text()
        for pattern in (_LITERAL, _WALKIN_LISTS):
            for m in pattern.finditer(text):
                found.update(_STRING.findall(m.group(1)))
    # auth/routes.py answers /auth/* itself, and one route outside it.
    text = (SERVE / "auth" / "routes.py").read_text()
    found.update(p for m in _LITERAL.finditer(text) for p in _STRING.findall(m.group(1)) if not p.startswith("/auth/"))
    return found - {"/walkin/"}


def spa_routes() -> set[str]:
    text = (ROOT / "spa" / "src" / "App.tsx").read_text()
    return {p.split(":")[0] for p in re.findall(r'path="(/[^"]*)"', text)}


class TestNothingIsMissing(unittest.TestCase):
    def named(self, route: str) -> bool:
        return route in ROUTES or (route.endswith("/") and any(p.startswith(route) for p in ROUTES))

    def test_every_route_in_the_source_has_an_audience(self):
        server, spa = server_routes(), spa_routes()
        # The extraction itself must keep working, or this test proves nothing.
        self.assertLessEqual({"/clientcmd", "/restore/", "/signal/index.json", "/walkin/claim", "/vitals"}, server)
        self.assertLessEqual({"/", "/os/", "/admin/walkin"}, spa)
        missing = sorted(r for r in server | spa if not self.named(r))
        self.assertEqual(missing, [], "add each to ROUTES above with the audience it is for")


if __name__ == "__main__":
    unittest.main()
