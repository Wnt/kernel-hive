"""Tests for era_mend: what a page misses, and which capture is taken. No network."""

import contextlib
import io
import json
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import era_mend as em  # noqa: E402

GIF = b"GIF89a..."


class FakeArchive(em.Archive):
    """Answers from a table instead of the network."""

    def __init__(self, table):
        super().__init__(0)
        self.table, self.asked = table, []

    def _once(self, path):
        self.asked.append(path)
        return self.table.get(path, (404, None, b""))


class MendTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = tmp.name
        os.makedirs(os.path.join(self.root, "www.a.example/pics"))
        self.put("sites.json", json.dumps([{"host": "www.a.example", "captured": "19980601000000"}]).encode())
        self.put("www.a.example/pics/there.gif", GIF)
        self.put(
            "www.a.example/index.html",
            b"<!-- <img src=old.gif> --><img src='pics/there.gif'><img src=/pics/gone.gif>"
            b"<img src=http://ad.doubleclick.net/x.gif><body background=bg.jpg>",
        )

    def put(self, rel, body):
        with open(os.path.join(self.root, rel), "wb") as handle:
            handle.write(body)

    def test_missing_skips_comments_ads_and_what_is_there(self):
        self.assertEqual(
            em.missing(self.root, "http://www.a.example/"),
            ["http://www.a.example/pics/gone.gif", "http://www.a.example/bg.jpg"],
        )

    def test_an_error_page_is_no_picture_and_the_next_capture_is_taken(self):
        url = "http://www.a.example/pics/gone.gif"
        archive = FakeArchive(
            {
                f"/web/19980601id_/{url}": (302, f"https://web.archive.org/web/19980605000000id_/{url}", b""),
                f"/web/19980605000000id_/{url}": (200, None, b"<html>not here"),
                "/cdx/search/cdx?url=http%3A%2F%2Fwww.a.example%2Fpics%2Fgone.gif"
                "&to=20001231&filter=statuscode:200&fl=timestamp&limit=200": (
                    200,
                    None,
                    b"20000101000000\n19970101000000\n",
                ),
                f"/web/19970101000000id_/{url}": (200, None, GIF),
            }
        )
        self.assertEqual(em.fetch(archive, url, "19980601", "20001231"), ("19970101000000", GIF))

    def test_a_capture_after_the_last_day_is_not_taken(self):
        url = "http://www.a.example/bg.jpg"
        archive = FakeArchive({f"/web/19980601id_/{url}": (302, f"/web/20050101000000id_/{url}", b"")})
        archive.table[f"/web/20050101000000id_/{url}"] = (200, None, GIF)
        self.assertIsNone(em.fetch(archive, url, "19980601", "20001231"))

    def test_a_limit_stops_everything(self):
        for answer in (
            (429, None, b""),
            (503, None, b""),
            (200, None, b"<title>Internet Archive: Temporarily Offline"),
        ):
            archive = FakeArchive({"/x": answer})
            with self.assertRaises(em.Stop):
                archive.get("/x")
            self.assertEqual(len(archive.asked), 1)

    def test_store_makes_folders_and_never_replaces_or_leaves_the_host(self):
        self.assertTrue(em.store(self.root, "http://www.b.example/new/x.gif", GIF))
        self.assertFalse(em.store(self.root, "http://www.b.example/new/x.gif", b"other"))
        self.assertFalse(em.store(self.root, "http://www.b.example/../www.a.example/evil.gif", GIF))

    def test_a_page_loses_a_base_on_another_host_only(self):
        url = "http://www.b.example/wsg/"
        self.assertTrue(
            em.store(self.root, url, b"<BASE HREF=http://hp997.b.example:80/wsg/index.html><img src=a.gif>")
        )
        with open(os.path.join(self.root, "www.b.example/wsg/index.html"), "rb") as handle:
            self.assertEqual(handle.read(), b"<img src=a.gif>")
        self.assertEqual(em.missing(self.root, url), ["http://www.b.example/wsg/a.gif"])
        own = b'<base href="http://www.b.example/x/">'
        self.assertEqual(em.without_foreign_base(url, own), own)

    def test_a_section_takes_the_nearest_capture_of_what_the_corpus_lacks(self):
        archive = FakeArchive({})
        archive.section = lambda *_: {
            "http://www.a.example/": "19980601000000",
            "http://www.a.example/new.html": "19970101000000",
            "http://www.a.example/bad.gif": "19970101000000",
        }
        for name, body in (("new.html", b"<p>new"), ("bad.gif", b"<html>no")):
            archive.table[f"/web/19970101000000id_/http://www.a.example/{name}"] = (200, None, body)
        with contextlib.redirect_stdout(io.StringIO()) as out:
            got = em.section(archive, self.root, "http://www.a.example/", "19970101", "20001231", False)
        self.assertEqual((got, len(archive.asked)), (1, 2))
        self.assertIn("not found http://www.a.example/bad.gif", out.getvalue())

    def test_the_list_of_a_section_drops_the_port_and_queries(self):
        archive = FakeArchive({})
        archive.get = lambda _path: (
            "",
            b"19961221103647 http://www.a.example:80/a.html\n19970219081717 http://www.a.example/a.html\n"
            b"19970219081717 http://www.a.example/b.cgi?x=1\n",
        )
        self.assertEqual(
            archive.section("http://www.a.example/", "19970301", "20001231"),
            {"http://www.a.example/a.html": "19970219081717"},
        )

    def test_dry_run_asks_nothing(self):
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            self.assertEqual(em.main(["--root", self.root, "--dry-run", "http://www.a.example/"]), 0)
        self.assertIn("2 missing", out.getvalue())
        self.assertIn("0 request(s)", out.getvalue())


if __name__ == "__main__":
    unittest.main()
