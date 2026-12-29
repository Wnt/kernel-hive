"""Tests for what the web door answers when the corpus lacks something. No network beyond loopback."""

import http.client
import os
import sys
import tempfile
import threading
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import proxy  # noqa: E402


class MissTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.spool = os.path.join(tmp.name, "spool")
        site = os.path.join(tmp.name, "corpus", "www.example.museum")
        os.makedirs(site)
        os.makedirs(self.spool)
        with open(os.path.join(site, "here.css"), "w") as fh:
            fh.write("B { color: red }")
        self.server = proxy.ProxyServer(
            ("127.0.0.1", 0), os.path.dirname(site), ["search.retronet"], ("127.0.0.1", 1), self.spool
        )
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)

    def ask(self, path, method="GET"):
        con = http.client.HTTPConnection(*self.server.server_address, timeout=5)
        self.addCleanup(con.close)
        con.request(method, path, headers={"Host": "www.example.museum"})
        answer = con.getresponse()
        return answer.status, answer.getheader("Content-Type"), answer.read()

    def test_missing_page_gets_the_notice(self):
        status, ctype, body = self.ask("/gone.html")
        self.assertEqual((status, ctype), (404, "text/html"))
        self.assertIn(b"Not in the Museum's Internet", body)

    def test_missing_style_sheet_or_script_never_gets_a_page(self):
        # Netscape 4 shows the answer in place of the page that asked for it
        for path, want in (("/gone.css", "text/css"), ("/GONE.JS?x=1", "application/x-javascript")):
            status, ctype, body = self.ask(path)
            self.assertEqual((status, ctype, body), (404, want, proxy.PART_MISS_BODY))
            self.assertNotIn(b"<", body)

    def test_head_has_no_body(self):
        self.assertEqual(self.ask("/gone.css", "HEAD"), (404, "text/css", b""))

    def test_missing_part_is_still_journalled(self):
        self.ask("/gone.css")
        with open(os.path.join(self.spool, proxy.MISS_JOURNAL)) as fh:
            self.assertIn("/gone.css", fh.read())

    def test_present_style_sheet_is_served(self):
        self.assertEqual(self.ask("/here.css"), (200, "text/css", b"B { color: red }"))


if __name__ == "__main__":
    unittest.main()
