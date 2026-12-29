"""Tests for the search engine's query language: +word, -word and "a phrase"."""

import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import rn_index as ri  # noqa: E402
import rn_render as rr  # noqa: E402

PAGES = {
    "both": ("Sun Fire servers", "The Sun Fire V120 is a small server."),
    "apart": ("Fire drill", "The sun was high. Nobody had a fire engine, a V120 or a map."),
    "longer": ("News", "Sun fires at the enterprise. The sunshine misunderstood fireworks."),
    "sun-only": ("Sun", "sun " * 300),
    "tcp": ("Networking", "TCP/IP for everyone"),
    "tcp-apart": ("Notes", "ip addresses, then tcp"),
}


class SearchTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls._tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls._tmp.cleanup)
        for host, (title, body) in PAGES.items():
            cls.write(host, f"<title>{title}</title><body>{body}</body>".encode("latin-1"))
        cls.write("download", b"<title>Sun fire</title>" + b"\0\x01c+" * 200)
        cls.write("wide", "<title>Wide</title>lighthouse".encode("utf-16"))
        cls.idx = ri.build_index(cls._tmp.name)

    @classmethod
    def write(cls, host, raw):
        os.makedirs(os.path.join(cls._tmp.name, host))
        with open(os.path.join(cls._tmp.name, host, "index.html"), "wb") as handle:
            handle.write(raw)

    def found(self, query):
        return [h.doc.host for h in ri.search(self.idx, query)]

    def test_plus_requires_the_word(self):
        self.assertEqual(set(self.found("+sun +fire")), {"both", "apart"})
        self.assertEqual(set(self.found("+fire sun")), {"both", "apart"})
        self.assertEqual(set(self.found("+ fire")), {"both", "apart"})

    def test_minus_excludes_a_word_or_a_phrase(self):
        self.assertEqual(set(self.found("fire -v120")), set())
        self.assertEqual(self.found('fire -"sun fire"'), ["apart"])
        self.assertEqual(self.found("fire -sun-fire"), ["apart"])

    def test_a_lone_dash_excludes_nothing(self):
        self.assertEqual(self.found("sun - fire"), self.found("sun fire"))

    def test_phrase_is_whole_words_side_by_side(self):
        for query in ('"sun fire"', '+"sun fire"', '"Sun  FIRE"', "\u201csun fire\u201d"):
            self.assertEqual(self.found(query), ["both"], query)

    def test_phrase_does_not_run_from_the_title_into_the_text(self):
        self.assertEqual(self.found('"drill the"'), [])

    def test_phrase_without_its_closing_quote(self):
        for query in ('+sun "fire v120', "+sun \"fire v120'"):
            self.assertEqual(self.found(query), ["both"], query)

    def test_word_with_punctuation_is_a_phrase(self):
        for query in ("+tcp/ip", "tcp/ip"):
            self.assertEqual(self.found(query), ["tcp"], query)

    def test_a_page_with_every_word_comes_before_one_with_a_word_many_times(self):
        self.assertEqual(self.found("sun fire")[0], "both")
        self.assertLess(self.found("sun fire").index("apart"), self.found("sun fire").index("sun-only"))

    def test_a_download_is_not_a_page_and_utf16_is(self):
        self.assertNotIn("download", self.found("sun"))
        self.assertEqual(self.found("lighthouse"), ["wide"])

    def test_nothing_asked_nothing_found(self):
        for query in ("", '"', "+", "-", "-sun", '""'):
            self.assertEqual(self.found(query), [], query)

    def test_signs_inside_a_word_belong_to_it(self):
        self.assertEqual(ri.parse_query("c++ x-ray"), ri.Query(optional=[("c",), ("x", "ray")]))


class ShownTest(unittest.TestCase):
    def test_snippet_shows_the_required_word_not_only_the_first(self):
        text = "sun " + "and so on " * 60 + "a fire engine"
        doc = ri.Doc(0, "h", "http://h/", "t", text)
        self.assertIn("fire", ri.make_snippet(doc, ri.parse_query("sun +fire")))

    def test_only_whole_words_are_bold(self):
        shown = rr.mark_terms("misunderstood <Sun> & Sun's fire", ri.parse_query('sun "s fire" amp'))
        self.assertEqual(shown, "misunderstood &lt;<b>Sun</b>&gt; &amp; <b>Sun</b>'<b>s fire</b>")


if __name__ == "__main__":
    unittest.main()
