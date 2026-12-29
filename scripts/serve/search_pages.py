"""What a search engine, a link preview or a reader without JavaScript gets of the museum.

The app is one HTML file that draws everything itself. On the public listener that file
goes out with the title, the description, the picture and the text of the page that was
asked for, and three answers go with it:

  * `/robots.txt`: every page may be read; what connects to a machine may not (`_NOT_FOR_ROBOTS`).
    A robot that draws the page would otherwise take a visitor's turn at the machine;
  * `/sitemap.xml`: the public pages and every machine on display. One with `listed: false`
    is not in it, and its page asks not to be indexed;
  * a page there is none of is a 404. A person still gets the app with it, which opens
    the museum.

The words are the museum's own: `gallery-manifest.json` and `poster-docs.json`, read again
when they change. spa/src/data/pageTitle.ts writes the same titles as one walks about.
"""

from __future__ import annotations

import json
import os
import re
import sys
import threading
from functools import lru_cache
from html import escape
from pathlib import Path

import links
from config import PUBLIC_ORIGIN, WEBROOT

NAME = "The Kernel Hive"
#: spa/public/assets/share/hall.jpg
PICTURE = ("/assets/share/hall.jpg", "The hall of the museum, with old computers on round tables")

#: path -> (title, description)
PAGES = {
    "/": (
        f"{NAME}, a computer museum in your browser",
        "Walk through a 3D computer museum, sit down at a machine and use it. "
        "The computers run live, from 1959 to today, and no account is needed.",
    ),
    "/grid": (
        f"All machines · {NAME}",
        "Every computer in the museum on one page, grouped by decade. Pick one and use it in your browser.",
    ),
    "/about": (
        f"About the museum · {NAME}",
        f"Who keeps {NAME}, how to reach them, and what is new.",
    ),
}
#: Other addresses of a page -> the one to list.
_SAME = {"/museum": "/", "/museum2": "/", "/walkin": "/", "/index.html": "/", "/os/irix": "/os/indyr4400"}

#: Never a script, a picture or a document of the page: a robot that may not load those
#: sees an empty museum. The beats that count robots (/visit, /clientlog) stay open as well.
_NOT_FOR_ROBOTS = ("/signal/", "/webrtc/", "/turn", "/walkin/claim", "/walkin/play/", "/restore/", "/mfp/")

_TITLE = re.compile(rb"<title>.*?</title>", re.DOTALL)
_DESCRIPTION = re.compile(rb'<meta name="description" content="[^"]*"\s*/?>')
_ROOT = b'<div id="root"></div>'


class _Document:
    """One rendered JSON document of the webroot; {} while it cannot be read."""

    def __init__(self, name: str):
        self._name = name
        self._lock = threading.Lock()
        self._stamp: tuple | None = None
        self._doc: dict = {}

    def read(self) -> dict:
        path = Path(WEBROOT) / self._name
        with self._lock:
            try:
                st = path.stat()
                stamp = (str(path), st.st_mtime_ns, st.st_size)
                if stamp != self._stamp:
                    doc = json.loads(path.read_text())
                    self._doc, self._stamp = (doc if isinstance(doc, dict) else {}), stamp
            except (OSError, ValueError) as exc:
                sys.stderr.write(f"[serve] {self._name} unread: {type(exc).__name__}\n")
                self._doc, self._stamp = {}, None
            return self._doc


_MANIFEST = _Document("gallery-manifest.json")
_POSTERS = _Document("poster-docs.json")


def _stations() -> dict[str, dict]:
    return {e["id"]: e for e in _MANIFEST.read().get("entries", [])}


def _listed(entry: dict | None) -> bool:
    return entry is not None and entry.get("listed") is not False


def _station(path: str) -> str:
    return path[len("/os/") :] if path.startswith("/os/") else ""


# ---- which pages there are ---------------------------------------------------


@lru_cache(maxsize=1)
def _known_firsts(gate) -> frozenset:
    return links.first_parts(gate)


def missing(path: str, gate, tiles) -> bool:
    """Whether the museum has nothing at this address, for anybody.

    An address that somebody may use is never missing: the gate says who. `tiles()` names
    the stations that run without being in the collection."""
    parts = path.split("/")
    first = parts[1] if len(parts) > 1 else ""
    if path == "/":
        return False
    if first == "os":
        stations = _stations()
        wanted = "/".join(parts[2:]).rstrip("/")
        return bool(stations) and wanted not in stations and wanted not in tiles()
    if not first or first.startswith("."):
        return True
    return first.split(".")[0] not in _known_firsts(gate) and not os.path.exists(os.path.join(WEBROOT, first))


# ---- robots.txt and sitemap.xml ------------------------------------------------


def _robots() -> str:
    rules = "".join(f"Disallow: {path}\n" for path in _NOT_FOR_ROBOTS)
    return f"User-agent: *\n{rules}\nSitemap: {PUBLIC_ORIGIN}/sitemap.xml\n"


def _sitemap(is_open) -> str:
    machines = [f"/os/{name}" for name, entry in _stations().items() if _listed(entry)]
    urls = "".join(f"<url><loc>{escape(PUBLIC_ORIGIN + p)}</loc></url>\n" for p in (*PAGES, *machines) if is_open(p))
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'
    )


def answer(handler, path: str, is_open) -> bool:
    """The two documents for robots. Whether this was one of them."""
    if path == "/robots.txt":
        body, kind = _robots(), "text/plain; charset=utf-8"
    elif path == "/sitemap.xml":
        body, kind = _sitemap(is_open), "application/xml; charset=utf-8"
    else:
        return False
    handler._send(200, body, kind, extra={"Cache-Control": "public, max-age=3600"})
    return True


# ---- the page itself -------------------------------------------------------------


def canonical(path: str) -> str:
    return _SAME.get(path, path)


def _words(runs) -> str:
    return "".join(r.get("text") or _words(r.get("children", [])) for r in runs)


def _of_station(entry: dict) -> tuple[str, str, str, str, str]:
    """Title, description, picture, what the picture shows, and the page's text."""
    name, year = entry["displayName"], entry.get("year")
    title = f"{name} ({year}) · {NAME}" if year else f"{name} · {NAME}"
    note = _POSTERS.read().get("posters", {}).get(entry["id"], {})
    shown = next(iter(note.get("images", [])), {})
    picture, alt = shown.get("src") or PICTURE[0], shown.get("alt") or (PICTURE[1] if not shown else name)
    said = entry.get("blurb") or PAGES["/"][1]
    facts = "".join(f"<li>{escape(str(k))}: {escape(str(v))}</li>" for k, v in note.get("facts", []))
    story = "".join(f"<p>{escape(_words(b['runs']))}</p>" for b in note.get("blocks", []) if b.get("runs"))
    text = f"<h1>{escape(name)}</h1><p>{escape(said)}</p><ul>{facts}</ul>{story}"
    return title, said, picture, alt, text


def _of_page(path: str) -> tuple[str, str, str, str, str]:
    title, said = PAGES.get(path, (NAME, PAGES["/"][1]))
    text = f"<h1>{escape(title)}</h1><p>{escape(said)}</p>"
    if path == "/grid":
        rows = (
            f'<li><a href="/os/{escape(name)}">{escape(e["displayName"])}</a> {escape(str(e.get("year") or ""))}</li>'
            for name, e in _stations().items()
            if _listed(e)
        )
        text += f"<ul>{''.join(rows)}</ul>"
    return title, said, *PICTURE, text


def dress(page: bytes, path: str) -> bytes:
    """index.html with the words of the page at `path`; the same bytes if that cannot be done."""
    try:
        return _dress(page, canonical(path))
    except Exception as exc:  # noqa: BLE001 - a wrong word in a document must not close the museum
        sys.stderr.write(f"[serve] page goes out plain: {type(exc).__name__}: {exc}\n")
        return page


def _dress(page: bytes, path: str) -> bytes:
    entry = _stations().get(_station(path))
    title, said, picture, alt, text = _of_station(entry) if _listed(entry) else _of_page(path)
    tags = {
        "og:site_name": NAME,
        "og:type": "website",
        "og:title": title,
        "og:description": said,
        "og:url": PUBLIC_ORIGIN + path,
        "og:image": PUBLIC_ORIGIN + picture,
        "og:image:alt": alt,
    }
    head = f'<meta name="description" content="{escape(said)}" />'
    head += "".join(f'<meta property="{k}" content="{escape(v)}" />' for k, v in tags.items())
    head += '<meta name="twitter:card" content="summary_large_image" />'
    if _station(path) and not _listed(entry):
        head += '<meta name="robots" content="noindex" />'
    # The opening picture covers the page and only a script takes it away.
    plain = "<style>#intro{display:none}html,body{height:auto;overflow:auto}</style>"
    ways = '<p><a href="/">The museum</a> · <a href="/grid">All machines</a> · <a href="/about">About</a></p>'
    body = f"<noscript>{plain}{text}{ways}<p>The museum itself needs JavaScript.</p></noscript>"
    page = _DESCRIPTION.sub(b"", page, count=1)
    page = _TITLE.sub(lambda _: f"<title>{escape(title)}</title>{head}".encode(), page, count=1)
    return page.replace(_ROOT, _ROOT + body.encode(), 1)
