#!/usr/bin/env python3
"""era_mend -- fetch the pictures that single corpus pages are missing, or one section of a site.

The crawl looks for a picture near the date of its page. When archive.org has it only from
another date, or has a "not found" from that date, the page keeps a hole: a menu without its
buttons. This goes back for the pages it is given, picture by picture, and takes the nearest
capture that really is a picture.

It makes one request at a time over one connection, with a pause between them, and stops at
the first sign that archive.org wants less. It writes only files that are missing.

A page that the corpus lacks is fetched first. With --section, everything archive.org has below
the given addresses is fetched: pages, pictures, styles and scripts, each from the capture
nearest to the date.

  era_mend.py [--section] [--root DIR] [--date YYYYMMDD] [--until YYYYMMDD] [--pause S] [--dry-run] URL...

Run it on labhost, where the corpus is mounted. Standard library only.
"""

from __future__ import annotations

import argparse
import http.client
import json
import os
import re
import sys
import time
from datetime import datetime
from urllib.parse import quote, urljoin, urlsplit

import corpus_completeness as cc

ARCHIVE = "web.archive.org"
AGENT = "era-mend/1.0"
MAX_BYTES = 8_000_000
PICTURES = (b"GIF8", b"\xff\xd8\xff", b"\x89PNG", b"BM", b"#define")
ASSETS = (
    *cc.ASSET_PATTERNS,
    r"<link[^>]+?href\s*=\s*[\"']?([^\"'>\s]+\.css)",
    r"<script[^>]+?src\s*=\s*[\"']?([^\"'>\s]+)",
)


class Stop(Exception):
    """archive.org is limiting us or is away: ask nothing more."""


class Archive:
    def __init__(self, pause: float) -> None:
        self.pause = pause
        self.conn: http.client.HTTPSConnection | None = None
        self.requests = 0

    def _once(self, path: str) -> tuple[int, str | None, bytes]:
        """One request. A connection the other end closed in the meantime is opened once more."""
        for fresh in (False, True):
            if self.conn is None or fresh:
                self.conn = http.client.HTTPSConnection(ARCHIVE, timeout=60)
            try:
                self.conn.request("GET", path, headers={"User-Agent": AGENT, "Accept": "*/*"})
                resp = self.conn.getresponse()
                return resp.status, resp.getheader("Location"), resp.read(MAX_BYTES + 1)
            except (http.client.HTTPException, OSError) as err:
                self.conn.close()
                if fresh:
                    raise Stop(f"no connection: {err!r}") from err
        raise AssertionError

    def get(self, path: str) -> tuple[str, bytes] | None:
        """(final path, body), or None when archive.org does not have it."""
        for _hop in range(5):
            time.sleep(self.pause)
            self.requests += 1
            status, where, body = self._once(path)
            if status == 429 or status >= 500 or b"<title>Internet Archive: Temporarily Offline" in body[:400]:
                raise Stop(f"HTTP {status} on {path}")
            if status in (301, 302, 307, 308) and where:
                path = re.sub(r"^https?://web\.archive\.org(:\d+)?", "", where)
                continue
            return (path, body) if status == 200 and len(body) <= MAX_BYTES else None
        return None

    def raw(self, stamp: str, url: str) -> tuple[str, bytes] | None:
        """(capture date, the bytes as they were) of the capture nearest to a date."""
        got = self.get(f"/web/{stamp}id_/{quote(url, safe='/:?=&%~+,;@!$()*')}")
        found = got and re.match(r"/web/(\d{14})", got[0])
        return (found.group(1), got[1]) if got and found else None

    def captures(self, url: str, until: str) -> list[str]:
        """The dates of the captures that answered 200."""
        got = self.get(
            f"/cdx/search/cdx?url={quote(url, safe='')}&to={until}&filter=statuscode:200&fl=timestamp&limit=200"
        )
        return re.findall(r"^\d{14}$", got[1].decode("ascii", "replace"), re.M) if got else []

    def section(self, url: str, date: str, until: str) -> dict[str, str]:
        """{address: date of the capture nearest to a date} of everything below an address."""
        got = self.get(
            f"/cdx/search/cdx?url={quote(url, safe='')}&matchType=prefix&to={until}&filter=statuscode:200"
            "&filter=mimetype:(text%7Cimage%7Capplication/x-javascript).*&fl=timestamp,original&limit=20000"
        )
        found: dict[str, list[str]] = {}
        for line in got[1].decode("ascii", "replace").splitlines() if got else []:
            stamp, _, address = line.partition(" ")
            if re.fullmatch(r"\d{14}", stamp) and "?" not in address:
                found.setdefault(re.sub(r"^(https?://[^/:]+):80(?=/)", r"\1", address), []).append(stamp)
        return {address: nearest(stamps, date)[0] for address, stamps in found.items()}


def is_page(url: str) -> bool:
    path = urlsplit(url).path.lower()
    return not path or path.endswith(("/", ".html", ".htm", ".shtml", ".txt"))


def is_wanted(url: str, body: bytes) -> bool:
    if is_page(url):
        return bool(body.strip())
    if urlsplit(url).path.lower().endswith((".css", ".js")):
        return not body.lstrip()[:200].lower().startswith((b"<!doc", b"<html"))
    return body.startswith(PICTURES)


def nearest(stamps: list[str], date: str) -> list[str]:
    def day(stamp: str) -> datetime:
        return datetime.strptime(stamp[:8], "%Y%m%d")

    return sorted(stamps, key=lambda s: abs((day(s) - day(date)).days))


def fetch(archive: Archive, url: str, date: str, until: str) -> tuple[str, bytes] | None:
    got = archive.raw(date, url)
    if got and got[0][:8] <= until and is_wanted(url, got[1]):
        return got
    for stamp in nearest(archive.captures(url, until), date)[:3]:
        got = archive.raw(stamp, url)
        if got and got[0][:8] <= until and is_wanted(url, got[1]):
            return got
    return None


def place(root: str, url: str) -> str:
    """The corpus file of an address."""
    parts = urlsplit(url)
    path = parts.path + ("index.html" if parts.path.endswith("/") or not parts.path else "")
    return os.path.join(root, (parts.hostname or "").lower(), path.lstrip("/"))


def without_foreign_base(url: str, body: bytes) -> bytes:
    """A page whose <base> names another host loses that line.

    HP's pages name the web server they came from, a host the retronet does not have, and
    then every link and picture of the page would go there."""

    def keep(tag: re.Match[bytes]) -> bytes:
        host = re.search(rb"https?://([^/:\"'>\s]+)", tag[0], re.I)
        return b"" if host and host[1].decode("ascii", "replace").lower() != urlsplit(url).hostname else tag[0]

    return re.sub(rb"<base\b[^>]*\bhref[^>]*>", keep, body, flags=re.I) if is_page(url) else body


def missing(root: str, page: str) -> list[str]:
    """The URLs of the pictures, styles and scripts a page asks for and the corpus lacks."""
    text = cc.read_text(place(root, page)) or ""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    base = re.search(r"<base[^>]+?href\s*=\s*[\"']?([^\"'>\s]+)", text, re.I)
    urls: dict[str, None] = {}
    for pattern in ASSETS:
        for ref in re.findall(pattern, text, re.I):
            url = urljoin(base.group(1) if base else page, ref).split("#")[0]
            host = urlsplit(url).hostname or ""
            if not host or "." not in host or cc.AD_HOST.search(host):
                continue
            if not cc.present(root, host, urlsplit(url).path):
                urls[url] = None
    return list(urls)


def store(root: str, url: str, body: bytes) -> bool:
    host = (urlsplit(url).hostname or "").lower()
    if not host.strip("."):
        return False
    home = os.path.join(root, host)
    dest = os.path.normpath(place(root, url))
    if not dest.startswith(home + os.sep) or os.path.exists(dest):
        return False
    owner = os.stat(root)
    try:
        folder = os.path.dirname(dest)
        new = []
        while not os.path.isdir(folder):
            new.append(folder)
            folder = os.path.dirname(folder)
        for path in reversed(new):
            os.mkdir(path, 0o755)
            os.chown(path, owner.st_uid, owner.st_gid)
        with open(dest, "wb") as out:
            out.write(without_foreign_base(url, body))
        os.chown(dest, owner.st_uid, owner.st_gid)
        os.chmod(dest, 0o644)
    except OSError as err:
        print(f"  cannot write {dest}: {err}")
        return False
    return True


def section(archive: Archive, root: str, page: str, date: str, until: str, dry_run: bool) -> int:
    wanted = archive.section(page, date, until)
    lacking = {u: stamp for u, stamp in wanted.items() if not os.path.exists(place(root, u))}
    print(f"{page} ({date}): archive.org has {len(wanted)}, the corpus lacks {len(lacking)}", flush=True)
    fetched = 0
    for url, stamp in lacking.items():
        if dry_run:
            print(f"  {stamp[:8]} {url}")
            continue
        got = archive.raw(stamp, url)
        if got and got[0][:8] <= until and is_wanted(url, got[1]) and store(root, url, got[1]):
            fetched += 1
        else:
            print(f"  not found {url}", flush=True)
    return fetched


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--root", default="/data/vms/retronet-corpus")
    ap.add_argument("--date", help="what the captures should be near to; the site's own capture date if not given")
    ap.add_argument("--until", default="20001231", help="take no capture after this day")
    ap.add_argument("--pause", type=float, default=2.0)
    ap.add_argument("--section", action="store_true", help="fetch everything archive.org has below the addresses")
    ap.add_argument("--dry-run", action="store_true", help="list what is missing, ask archive.org nothing")
    ap.add_argument("pages", nargs="+")
    a = ap.parse_args(argv)

    with open(os.path.join(a.root, "sites.json"), encoding="utf-8") as handle:
        sites = json.load(handle)
    dates = {s["host"]: s.get("captured") for s in (sites["sites"] if isinstance(sites, dict) else sites)}
    archive, tried, got_all = Archive(a.pause), set(), 0
    try:
        for page in a.pages:
            date = (a.date or dates.get(urlsplit(page).netloc) or "19980601")[:8]
            if a.section:
                got_all += section(archive, a.root, page, date, a.until, a.dry_run)
                continue
            if not os.path.isfile(place(a.root, page)) and not a.dry_run:
                got = fetch(archive, page, date, a.until)
                got_all += bool(got) and store(a.root, page, got[1])
            urls = [u for u in missing(a.root, page) if u not in tried]
            print(f"{page} ({date}): {len(urls)} missing", flush=True)
            for url in urls:
                tried.add(url)
                if a.dry_run:
                    print(f"  {url}")
                    continue
                got = fetch(archive, url, date, a.until)
                done = bool(got) and store(a.root, url, got[1])
                got_all += done
                print(f"  {got[0][:8] if done else 'not found':>9} {url}", flush=True)
    except Stop as stop:
        print(f"STOPPED, archive.org wants a pause: {stop}")
        return 3
    finally:
        print(f"{got_all} fetched, {archive.requests} request(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
