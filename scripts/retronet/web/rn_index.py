"""rn_index — build and query a tiny inverted index over the retronet corpus.

The corpus is a tree of static, already-downgraded HTML at
``/data/retronet/corpus/<host>/<path>`` (a directory serves its ``index.html``).
This module walks it, pulls the title + visible text out of every page with the
stdlib HTML parser, and builds an in-memory inverted index that ranks documents
for a query. No third-party anything: it runs inside the offline gateway CT,
which has Python 3 and nothing else.

Everything an era browser eventually sees (title, snippet, the ``http://<host>/``
URL a page lives at) is derived here; the rendering lives in ``rn_render``.
"""

from __future__ import annotations

import os
import re
from array import array
from collections import Counter
from dataclasses import dataclass, field
from html.parser import HTMLParser

# Corpus pages are Latin-1 by construction (era-press downgrades to it), so we
# decode as Latin-1 — it never raises — and tokenise over ASCII letters/digits
# plus the lowercase Latin-1 accented range. Accents are not folded; a period
# engine did not either.
_TOKEN_RE = re.compile(r"[0-9a-zß-ÿ]+")
_WS_RE = re.compile(r"\s+")
_INDEX_NAMES = ("index.html", "index.htm")
_HTML_EXTS = (".html", ".htm")
_SKIP_TAGS = {"script", "style"}
# Block-level tags whose boundaries must not glue two words together.
_MAX_BYTES = 1_500_000  # era pages are tiny; refuse to slurp a stray huge file.

# Ranking weights. A title hit is worth several body hits, and a word repeated past
# the cap says nothing more. The bonus for each different query term is larger than
# one term can score by itself: a page with "sun" 300 times and no "fire" must not
# come before the page that has both.
_TITLE_BOOST = 5
_TF_CAP = 50
_DISTINCT_BONUS = 100


def tokenize(text: str) -> list[str]:
    """Lowercase, then split into indexable tokens."""
    return _TOKEN_RE.findall(text.lower())


def _collapse(text: str) -> str:
    return _WS_RE.sub(" ", text).strip()


class _Extractor(HTMLParser):
    """Pull the <title>, a meta description and the visible text out of a page.

    ``convert_charrefs`` is on (the default), so entities arrive already decoded
    in ``handle_data`` and we never see ``&amp;`` in the token stream.
    """

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.title_parts: list[str] = []
        self.body_parts: list[str] = []
        self.meta_desc = ""
        self._depth_skip = 0
        self._in_title = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag in _SKIP_TAGS:
            self._depth_skip += 1
        elif tag == "title":
            self._in_title = True
        elif tag == "meta":
            a = {k.lower(): (v or "") for k, v in attrs}
            if a.get("name", "").lower() == "description" and a.get("content"):
                self.meta_desc = a["content"]
        # Any tag boundary is a word boundary: keep "one</td><td>two" from
        # becoming "onetwo".
        self.body_parts.append(" ")

    def handle_endtag(self, tag: str) -> None:
        if tag in _SKIP_TAGS and self._depth_skip:
            self._depth_skip -= 1
        elif tag == "title":
            self._in_title = False
        self.body_parts.append(" ")

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        elif self._depth_skip == 0:
            self.body_parts.append(data)

    def result(self) -> tuple[str, str, str]:
        return (
            _collapse("".join(self.title_parts)),
            _collapse("".join(self.body_parts)),
            _collapse(self.meta_desc),
        )


def extract(html: str) -> tuple[str, str]:
    """Return ``(title, visible_text)`` for one HTML string.

    Falls back to a meta description for the body when the page has no real
    text, and to the title when even that is empty, so every page contributes
    *something* searchable.
    """
    parser = _Extractor()
    try:
        parser.feed(html)
        parser.close()
    except Exception:
        # A malformed era page must never take the whole indexer down.
        pass
    title, body, desc = parser.result()
    if not body:
        body = desc or title
    return title, body


def _decode(raw: bytes) -> str | None:
    """A page's bytes as text, or None for a file that is no page.

    Some hosts serve a download from an address that ends like a page; indexed, its bytes
    make one-letter "words" by the thousand and it wins every search for "c++" or "os/2".
    """
    if raw[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return raw.decode("utf-16", "replace")
    if raw.count(b"\0") > len(raw) // 100:
        return None
    return raw.decode("latin-1")


def url_for(host: str, relpath: str) -> str:
    """The corpus URL a page is reachable at through the proxy.

    ``about.html`` -> ``http://host/about.html``; a directory's ``index.html``
    -> ``http://host/`` (or ``http://host/sub/``), matching how the proxy maps a
    trailing-slash request back onto ``index.html``.
    """
    parts = [p for p in relpath.split(os.sep) if p]
    is_index = bool(parts) and parts[-1].lower() in _INDEX_NAMES
    if is_index:
        parts = parts[:-1]
    path = "/".join(parts)
    if is_index:
        return f"http://{host}/{path}/" if path else f"http://{host}/"
    return f"http://{host}/{path}"


@dataclass
class Doc:
    doc_id: int
    host: str
    url: str
    title: str
    text: str


@dataclass
class Index:
    corpus_root: str
    docs: list[Doc] = field(default_factory=list)
    # token -> doc_id, body term-frequency, doc_id, body term-frequency, ...
    # Packed: with a dict per token the index took 884 MB, not 367, and a rebuild holds two
    # indexes at once, which starved the gateway's DNS of memory for minutes (2026-12-24).
    postings: dict[str, array[int]] = field(default_factory=dict)
    # token -> set(doc_id) where the token appears in the title
    title_index: dict[str, set[int]] = field(default_factory=dict)

    @property
    def n_docs(self) -> int:
        return len(self.docs)

    def freqs(self, tok: str) -> dict[int, int]:
        """The documents with ``tok`` in the body, and how often each has it."""
        packed = self.postings.get(tok, ())
        return dict(zip(packed[::2], packed[1::2], strict=True))

    def _add(self, host: str, url: str, title: str, text: str) -> None:
        doc_id = len(self.docs)
        self.docs.append(Doc(doc_id, host, url, title, text))
        for tok, tf in Counter(tokenize(text)).items():
            self.postings.setdefault(tok, array("I")).extend((doc_id, tf))
        for tok in set(tokenize(title)):
            self.title_index.setdefault(tok, set()).add(doc_id)


def build_index(corpus_root: str) -> Index:
    """Walk the corpus and return a fresh :class:`Index`.

    Tolerates an absent or empty corpus: the result simply has no documents,
    and every query against it is an honest "nothing matched".
    """
    idx = Index(corpus_root=corpus_root)
    if not corpus_root or not os.path.isdir(corpus_root):
        return idx
    for host in sorted(os.listdir(corpus_root)):
        host_dir = os.path.join(corpus_root, host)
        if not os.path.isdir(host_dir):
            continue
        for dirpath, _dirs, files in os.walk(host_dir):
            for name in sorted(files):
                if not name.lower().endswith(_HTML_EXTS):
                    continue
                full = os.path.join(dirpath, name)
                try:
                    if os.path.getsize(full) > _MAX_BYTES:
                        continue
                    with open(full, "rb") as fh:
                        html = _decode(fh.read())
                except OSError:
                    continue
                if html is None:
                    continue
                title, text = extract(html)
                relpath = os.path.relpath(full, host_dir)
                url = url_for(host, relpath)
                idx._add(host, url, title or url, text)
    return idx


# --- querying ---------------------------------------------------------------

# One item of a query: an optional sign, then a quoted phrase or a bare word. A phrase
# whose closing quote is missing, or was typed as an apostrophe, runs to the end of the
# line: the opening quote alone says what was meant. Curly quotes count as plain ones.
# A sign counts only where a term could start: the pluses of "c++" and the hyphen of
# "x-ray" belong to the word. A plus may stand apart ("+ sun"); a minus alone is a dash.
_ITEM_RE = re.compile(r'(?:(?<!\S)(\+\s*|-))?(?:"([^"]*)(?:"|$)|([^\s"]+))')
_CURLY_QUOTES = dict.fromkeys(map(ord, "\u201c\u201d\u201e\u201f"), '"')

# A term is what must stand in a page as whole words, side by side: one word, or several
# for a phrase. "tcp/ip" is such a term too, without quotes.
Term = tuple[str, ...]


def term_pattern(term: Term) -> str:
    """The regex source for a term: whole words in order, whatever stands between them.

    The check of what stands before comes after the first word, not in front of it: a
    pattern that begins with plain letters is searched several times faster.
    """
    word = r"0-9a-z\u00df-\u00ff"
    first, *rest = map(re.escape, term)
    return f"{first}(?<![{word}]{first})" + "".join(f"[^{word}]+{w}" for w in rest) + f"(?![{word}])"


@dataclass
class Query:
    required: list[Term] = field(default_factory=list)  # +term, "a phrase"
    optional: list[Term] = field(default_factory=list)  # bare term
    excluded: list[Term] = field(default_factory=list)  # -term, -"a phrase"

    @property
    def positive(self) -> list[Term]:
        return self.required + self.optional

    @property
    def is_empty(self) -> bool:
        return not self.positive


def parse_query(raw: str) -> Query:
    """Parse an AltaVista-ish query: +/- before a word or a "quoted phrase"."""
    q = Query()
    for sign, phrase, word in _ITEM_RE.findall(raw.translate(_CURLY_QUOTES)):
        term = tuple(tokenize(phrase or word))
        if not term:
            continue
        if sign == "-":
            group = q.excluded
        elif sign or phrase:
            group = q.required
        else:
            group = q.optional
        if term not in group:
            group.append(term)
    return q


@dataclass
class Hit:
    doc: Doc
    score: int


@dataclass
class _Matches:
    """Where one term occurs: how often in each body, and in which titles."""

    freqs: dict[int, int]
    titles: set[int]

    @property
    def docs(self) -> set[int]:
        return self.freqs.keys() | self.titles


def _match(idx: Index, term: Term) -> _Matches:
    if len(term) == 1:
        return _Matches(idx.freqs(term[0]), idx.title_index.get(term[0], set()))
    # Only the pages that have every word are read for the words side by side.
    rx = re.compile(term_pattern(term))
    titles = set.intersection(*(idx.title_index.get(tok, set()) for tok in term))
    bodies = set.intersection(*(set(idx.postings.get(tok, ())[::2]) for tok in term))
    counts = {i: sum(1 for _ in rx.finditer(idx.docs[i].text.lower())) for i in bodies}
    return _Matches(
        {i: n for i, n in counts.items() if n},
        {i for i in titles if rx.search(idx.docs[i].title.lower())},
    )


def _score(doc_id: int, wanted: list[_Matches]) -> int:
    score = 0
    for m in wanted:
        tf = m.freqs.get(doc_id, 0)
        in_title = doc_id in m.titles
        if tf or in_title:
            score += _DISTINCT_BONUS + min(tf, _TF_CAP) + (_TITLE_BOOST if in_title else 0)
    return score


def search(idx: Index, raw_query: str) -> list[Hit]:
    """Rank the corpus for ``raw_query``; best first."""
    q = parse_query(raw_query)
    if q.is_empty:
        return []
    required = [_match(idx, t) for t in q.required]
    optional = [_match(idx, t) for t in q.optional]
    found = set.intersection(*(m.docs for m in required)) if required else set().union(*(m.docs for m in optional))
    for t in q.excluded:
        found -= _match(idx, t).docs
    ranked = [(_score(i, required + optional), idx.docs[i]) for i in found]
    # Stable, deterministic order: score, then URL.
    ranked.sort(key=lambda r: (-r[0], r[1].url))
    return [Hit(doc, score) for score, doc in ranked]


def make_snippet(doc: Doc, q: Query, length: int = 160) -> str:
    """The window of body text that shows the most of what was asked for.

    Terms are left un-marked: rendering decides how to emphasise. A required term counts
    double, so a search for +fire shows the "fire" and not only the first "sun".
    """
    text = doc.text
    if not text:
        return ""
    low = text.lower()
    spots = sorted(
        (m.start(), m.end(), n) for n, term in enumerate(q.positive) for m in re.finditer(term_pattern(term), low)
    )
    if not spots:
        return text[:length] + ("..." if len(text) > length else "")
    lead = length // 3
    best, pos = -1, 0
    for i, (start, _end, _n) in enumerate(spots):
        seen = set()
        for _s, e, n in spots[i:]:
            if _s > start + length - lead:
                break
            if e <= start + length - lead:
                seen.add(n)
        worth = sum(2 if n < len(q.required) else 1 for n in seen)
        if worth > best:
            best, pos = worth, start
    start = max(0, pos - lead)
    end = min(len(text), start + length)
    return ("..." if start else "") + text[start:end] + ("..." if end < len(text) else "")
