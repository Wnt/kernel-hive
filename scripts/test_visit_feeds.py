"""What the visitor counts hear from the box (serve/lab_events.py) and from other sites (serve/outside.py)."""

import json
import sys
import tempfile
import unittest
import urllib.error
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "serve"))
import lab_events
import outside
import visit_feeds

EXCHANGE = {
    "modems": [
        {"name": "magiccap-out", "station": "magiccap"},
        {"name": "win95", "station": "win95"},
        {"name": "datarover", "station": "datarover", "kind": "sound"},
        {"name": "nokia9300", "station": "nokia9300", "kind": "pages"},
    ]
}


class Senders:
    def station(self, address):
        return {"10.99.0.22": "macosx"}.get(address)


class LabEventsTest(unittest.TestCase):
    def test_a_fax_is_a_call_and_the_pages_that_arrived(self):
        read = lab_events.Phone(EXCHANGE).read
        got = []
        for row in (
            {"kind": "call", "line": "magiccap-out", "to": "408 555 0150", "dialled": "5550150"},
            {"kind": "modem", "line": "magiccap-out", "what": "dial", "number": "5550150"},
            {"kind": "modem", "line": "magiccap-out", "what": "rx frame", "frame": "ff0320ad00", "bad": False},
            {"kind": "modem", "line": "magiccap-out", "what": "rx frame", "frame": "ff138c", "bad": False},
            {"kind": "modem", "line": "win95", "what": "tx frames", "frames": ["ff138c"]},
            {"kind": "call-end", "line": "magiccap-out"},
            {"kind": "modem", "line": "datarover", "what": "dialled", "number": "5550150"},
            {"kind": "call", "line": "datarover", "to": "408 555 0150"},
            {"kind": "modem", "line": "datarover", "what": "fax delivered", "number": "5550150"},
            {"kind": "modem", "line": "nokia9300", "what": "dialled", "number": "5550184"},
            {"kind": "handed-over", "line": "nokia9300", "to": "408 555 0184", "dialled": "5550184"},
            {"kind": "modem", "line": "nokia9300", "what": "fax delivered", "number": "5550184"},
            {"kind": "printer-dialled", "dialled": "5550195", "rings": "win95"},
            {"kind": "modem", "line": "win95", "what": "tx frames", "frames": ["ff138c"]},
        ):
            got += read(json.dumps(row))
        self.assertEqual(
            got,
            [
                ("magiccap", "fax", 1),
                ("magiccap", "faxed", 1),
                ("datarover", "fax", 1),
                ("datarover", "faxed", 1),
                ("nokia9300", "fax", 1),
                ("nokia9300", "faxed", 1),
                ("hpm477", "fax", 1),
                ("hpm477", "faxed", 1),
            ],
        )
        self.assertEqual(read("Started kh-phone"), [])

    def test_a_page_of_the_old_web(self):
        web = lab_events.Web(Senders())
        line = 'retronet-proxy {} {} - "GET {} HTTP/1.0" {} -'
        self.assertEqual(web.read(line.format("10.99.0.22", "www.apple.com", "/a/b.html", 200)), [("macosx", "web", 1)])
        self.assertEqual(len(web.read(line.format("10.99.0.22", "search.retronet", "/?q=x.gif", 200))), 1)
        for not_one in (
            ("10.99.0.22", "www.apple.com", "/a.gif", 200),
            ("10.99.0.22", "www.apple.com", "/a.html", 404),
            ("10.99.0.22", "cb.icq.com", "/x", 200),
            ("10.99.0.99", "www.apple.com", "/", 200),
        ):
            self.assertEqual(web.read(line.format(*not_one)), [])

    def test_a_message_to_the_chat_partner(self):
        chat = lab_events.Chat({"98980": "win98se"})
        at = "2026-12-24 22:01:18,861 retronet.oscar INFO "
        self.assertEqual(chat.read(at + "<- 98980: hello"), [("win98se", "chat", 1)])
        self.assertEqual(chat.read(at + "-> 98980: hello"), [])
        self.assertEqual(chat.read(at + "presence: 98980 ONLINE"), [])

    def test_a_job_is_counted_once_and_a_fax_that_came_in_is_not(self):
        printer = lab_events.Printer(Senders())
        old = {"id": 1, "opened": "a", "state": "done", "pages": [1], "sender": None}
        self.assertEqual(printer.read({"jobs": [old]}), [])
        new = {"id": 2, "opened": "b", "state": "printing", "pages": [2], "sender": "10.99.0.22"}
        self.assertEqual(printer.read({"jobs": [old, new]}), [])
        new = {**new, "state": "done", "pages": [2, 3]}
        fax = {"id": 3, "opened": "c", "state": "done", "pages": [4], "sender": None, "log": {"app": "Fax"}}
        self.assertEqual(printer.read({"jobs": [old, new, fax]}), [("macosx", "print", 1), ("macosx", "sheet", 2)])
        self.assertEqual(printer.read({"jobs": [old, new, fax]}), [])
        self.assertEqual(printer.read(None), [])

    def test_the_rows_reach_the_store_once_also_over_a_restart(self):
        events = lab_events.LabEvents(lambda: None, clock=lambda: 100)
        token = "one"
        taken = []

        class Store:
            def at_machine(self, *row):
                taken.append(row)
                return True

        def call(_method, known, seq, **_):
            return {"token": token, "rows": events.since(seq if known == token else 0)}

        feed = visit_feeds.LabFeed(Store(), call)
        events.add([("win95", "fax", 1)])
        self.assertEqual((feed.tick(), feed.tick()), (1, 0))
        events, token = lab_events.LabEvents(lambda: None, clock=lambda: 200), "two"
        events.add([("irix", "web", 1)])
        self.assertEqual(feed.tick(), 1)
        self.assertEqual(taken, [("win95", "fax", 1, 100), ("irix", "web", 1, 200)])


HOST = "museum.example.com"
FEED = """<?xml version="1.0"?><feed xmlns:yt="http://www.youtube.com/xml/schemas/2015"
 xmlns:media="http://search.yahoo.com/mrss/" xmlns="http://www.w3.org/2005/Atom">
 <entry><yt:videoId>AAA</yt:videoId><title>Tour</title><published>1970-01-01T00:10:00+00:00</published>
 <media:group><media:description>See https://museum.example.com/start now</media:description><media:community>
 <media:starRating count="{likes}"/><media:statistics views="{views}"/></media:community></media:group></entry>
 <entry><yt:videoId>BBB</yt:videoId><title>Greenhouse</title><published>1970-01-01T00:10:00+00:00</published>
 <media:group><media:description>Sun</media:description></media:group></entry></feed>"""
REPO = {
    "stargazers_count": 3,
    "forks_count": 0,
    "homepage": f"https://{HOST}/welcome",
    "created_at": "1970-01-01T00:00:00Z",
}


class OutsideTest(unittest.TestCase):
    def setUp(self):
        self.now = 10_000
        self.numbers = {"views": 100, "likes": 2}
        self.asked = []
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.keys = Path(self.tmp.name) / "keys.json"
        self.reader = outside.Reader((HOST,), self.keys, self.get, lambda: self.now)
        self.o = outside.Outside(":memory:")

    def read(self):
        self.reader.read()
        for _ in range(2):  # asked for more often than it changes
            self.o.take(json.loads(json.dumps(self.reader.latest())))

    def get(self, url):
        self.asked.append(url)
        if "github" in url:
            return json.dumps(REPO).encode()
        if "feeds" in url:
            return FEED.format(**self.numbers).encode()
        if "playlistItems" in url:
            return b'{"items": [{"contentDetails": {"videoId": "AAA"}}]}'
        about = {"title": "Tour", "description": f"{HOST}/start", "publishedAt": "1970-01-01T00:10:00Z"}
        return json.dumps(
            {"items": [{"id": "AAA", "snippet": about, "statistics": {"viewCount": "7", "commentCount": "4"}}]}
        ).encode()

    def test_what_was_gained_and_when(self):
        self.read()
        self.now += 3600
        self.numbers = {"views": 130, "likes": 1}
        self.read()
        got = self.o.report(10_000 - 1800, 1800, self.now)
        video, repo = got["things"]
        self.assertEqual((video["title"], video["link"], repo["link"]), ("Tour", "start", "welcome"))
        self.assertEqual((video["now"], video["gained"]), ({"views": 130, "likes": 1}, {"views": 30, "likes": -1}))
        self.assertEqual(repo["now"], {"stars": 3, "forks": 0})
        self.assertEqual([p["views"] for p in got["points"]], [0, 0, 0, 30])
        self.assertEqual(got["since"], 10_000)

    def test_a_key_brings_the_comments(self):
        self.keys.write_text('{"youtube_api_key": "sekret"}')
        self.read()
        self.assertEqual(self.o.report(9000, 900, self.now)["things"][0]["now"], {"views": 7, "comments": 4})
        self.assertFalse(any("feeds" in url for url in self.asked))

    def test_a_site_that_does_not_answer_never_tells_the_key(self):
        def refuse(url):
            raise urllib.error.HTTPError(url, 403, "no", {}, None)

        self.keys.write_text('{"youtube_api_key": "sekret"}')
        self.reader._get = refuse
        self.read()
        got = json.dumps(self.o.report(9000, 900, self.now))
        self.assertIn("HTTP 403", got)
        self.assertNotIn("sekret", got)

    def test_a_video_from_after_the_counting_began_is_all_new(self):
        about = {"kind": "video", "title": "x", "link": "", "now": {"views": 5}}
        site = {"by": "feed", "problem": ""}
        self.o.take({"sites": {"y": {**site, "at": 500}}, "things": {"y": [{**about, "id": "old", "published": 1}]}})
        self.o.take({"sites": {"y": {**site, "at": 900}}, "things": {"y": [{**about, "id": "new", "published": 600}]}})
        got = {t["id"]: t["gained"]["views"] for t in self.o.report(100, 100, 1000)["things"]}
        self.assertEqual(got, {"old": 0, "new": 5})

    def test_the_address_in_a_description(self):
        for words, link in (
            (f"https://{HOST}/go (clickable)", "go"),
            (f"{HOST}/go/deeper", ""),
            (HOST, ""),
            (f"{HOST}/start.", "start"),
        ):
            self.assertEqual(outside.link_in(words, (HOST,)), link)


if __name__ == "__main__":
    unittest.main()
