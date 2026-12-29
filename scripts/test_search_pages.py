"""The museum for search engines and link previews (scripts/serve/search_pages.py)."""

import json
import os
import re
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

SERVE = Path(__file__).resolve().parent / "serve"
sys.path.insert(0, str(SERVE))
sys.path.insert(0, str(SERVE / "auth"))
for _name in ("WEBROOT", "SIGNAL_CONFIG", "CERT", "KEY"):
    os.environ.setdefault(_name, "unused-in-tests")

import gate  # noqa: E402
import links  # noqa: E402
import search_pages  # noqa: E402
import static_files  # noqa: E402

# auth/walkin.py must not stand in front of the walkin package for a later suite.
sys.path.remove(str(SERVE / "auth"))

SITE = "https://museum.example.com"
INDEX = (Path(__file__).resolve().parents[1] / "spa" / "index.html").read_bytes()
STATIONS = [
    {"id": "win95", "displayName": "Windows 95", "year": 1995, "blurb": 'The one with "Start" & more.'},
    {"id": "secret", "displayName": "Not Yet", "year": 2000, "listed": False},
    {"id": "bare", "displayName": "No Note", "year": 1980},
]
NOTE = {
    "facts": [["Memory", "256 MB"]],
    "images": [{"src": "/posters/win95/desktop.webp", "alt": "A desktop"}],
    "blocks": [
        {
            "kind": "paragraph",
            "runs": [
                {"kind": "text", "text": "Sold at <midnight>, "},
                {"kind": "emphasis", "children": [{"kind": "text", "text": "they say"}]},
            ],
        }
    ],
}


class Handler:
    public = True
    command = "GET"

    def __init__(self):
        self.headers = {}

    def _send(self, code, body, ctype, cache=True, extra=None):
        self.code, self.ctype, self.extra = code, ctype, extra or {}
        self.body = body if isinstance(body, str) else body.decode()


class SearchPagesTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        (self.root / "index.html").write_bytes(INDEX)
        (self.root / "drafts-0123abcd").mkdir()
        (self.root / "gallery-manifest.json").write_text(json.dumps({"entries": STATIONS}))
        (self.root / "poster-docs.json").write_text(json.dumps({"posters": {"win95": NOTE}}))
        for module in (search_pages, static_files):
            for name, value in (("WEBROOT", self.root), ("PUBLIC_ORIGIN", SITE)):
                patch = mock.patch.object(module, name, value)
                patch.start()
                self.addCleanup(patch.stop)

    def page(self, path, code=200):
        handler = Handler()
        static_files.serve_static(handler, path, code)
        return handler

    def answer(self, path):
        handler = Handler()
        self.assertTrue(search_pages.answer(handler, path, lambda _path: True))
        return handler

    def missing(self, path):
        return search_pages.missing(path, gate, lambda: {"rig": {}})

    def test_robots_may_read_pages_and_their_files_and_not_connect(self):
        body = self.answer("/robots.txt").body
        barred = re.findall(r"^Disallow: (.*)$", body, re.M)
        self.assertIn(f"Sitemap: {SITE}/sitemap.xml", body)
        self.assertTrue(any("/signal/win95.json".startswith(b) for b in barred))
        for path in (
            *("/", "/grid", "/about", "/os/win95", "/assets/index-abcdefgh.js", "/posters/win95/desktop.webp"),
            *("/hall/0123456789ab/aula.json", "/boot/index.json", "/gallery-manifest.json", "/poster-docs.json"),
            *("/auth/state", "/walkin/state", "/visit", "/clientlog", *(f"/{link}" for link in links.DEFAULTS)),
        ):
            self.assertFalse([b for b in barred if path.startswith(b)], path)

    def test_the_sitemap_has_what_is_on_display(self):
        found = re.findall(r"<loc>(.*?)</loc>", self.answer("/sitemap.xml").body)
        self.assertEqual(found, [SITE + p for p in ("/", "/grid", "/about", "/os/win95", "/os/bare")])
        handler = Handler()
        search_pages.answer(handler, "/sitemap.xml", lambda path: not path.startswith("/os/"))
        self.assertNotIn("/os/", handler.body)

    def test_a_machine_has_its_own_words(self):
        body = self.page("/os/win95").body
        self.assertIn("<title>Windows 95 (1995) · The Kernel Hive</title>", body)
        self.assertEqual(body.count("<title>"), 1)
        self.assertEqual(body.count('<meta name="description"'), 1)
        self.assertIn('content="The one with &quot;Start&quot; &amp; more."', body)
        self.assertIn(f'<meta property="og:image" content="{SITE}/posters/win95/desktop.webp" />', body)
        self.assertIn("<p>Sold at &lt;midnight&gt;, they say</p>", body)
        self.assertIn('<div id="root"></div><noscript>', body)
        self.assertNotIn("noindex", body)
        self.assertIn(search_pages.PICTURE[0], self.page("/os/bare").body)

    def test_a_hidden_machine_is_not_told_of(self):
        self.assertIn('<meta name="robots" content="noindex" />', self.page("/os/secret").body)
        for path in ("/os/secret", "/grid", "/"):
            self.assertNotIn("Not Yet", self.page(path).body)

    def test_the_other_pages(self):
        self.assertIn('<a href="/os/win95">Windows 95</a> 1995', self.page("/grid").body)
        front = self.page("/")
        self.assertIn(search_pages.PAGES["/"][0], front.body)
        self.assertEqual(front.extra["Link"], f'<{SITE}/>; rel="canonical"')
        self.assertEqual(self.page("/os/irix").extra["Link"], f'<{SITE}/os/indyr4400>; rel="canonical"')

    def test_the_file_and_the_server_say_the_same(self):
        title, said = search_pages.PAGES["/"]
        self.assertIn(f"<title>{title}</title>".encode(), INDEX)
        self.assertIn(f'<meta name="description" content="{said}" />'.encode(), INDEX)
        share = Path(__file__).resolve().parents[1] / "spa" / "public" / search_pages.PICTURE[0].lstrip("/")
        self.assertTrue(share.is_file())

    def test_the_home_network_gets_the_file_as_it_is(self):
        handler = Handler()
        handler.public = False
        static_files.serve_static(handler, "/os/win95")
        self.assertNotIn("Windows 95", handler.body)

    def test_an_unreadable_document_leaves_the_page_working(self):
        (self.root / "gallery-manifest.json").write_text("{")
        self.assertIn('<div id="root"></div>', self.page("/os/win95").body)
        self.assertFalse(self.missing("/os/win95"))

    def test_nothing_is_there(self):
        for path in ("/no-such-page", "/os/nothing", "/os/", "/os/win95/more", "/wp-login.php", "/.env", "//x"):
            self.assertTrue(self.missing(path), path)
        for path in (
            *("/", "/grid", "/grid/", "/about", "/fleet", "/museum", "/os/win95", "/os/secret", "/os/rig"),
            *("/login", "/link", "/account", "/admin", "/admin/visitors", "/auth/state", "/ui/login.js"),
            *("/walkin", "/walkin/os2warp", "/walkin/play/win95", "/signal/win95.json", "/drafts-0123abcd/a.mp4"),
            *("/staging/x/", "/sw.js", "/robots.txt", "/prints/win95", "/healthz", "/fonts/a.woff2", "/turn"),
        ):
            self.assertFalse(self.missing(path), path)

    def test_a_404_still_brings_the_app(self):
        page = self.page("/", 404)
        self.assertEqual(page.code, 404)
        self.assertIn('<div id="root"></div>', page.body)
        self.assertNotIn("Link", page.extra)


if __name__ == "__main__":
    unittest.main()
