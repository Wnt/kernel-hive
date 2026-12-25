"""The museum's numbers on other sites: YouTube views, likes and comments, GitHub stars and forks.

They are sums that the services give of themselves. None of them says who looked, so they
stand beside the visitor counts and are never joined to them. What ties a video to its
visitors is the address of the front page in its description (links.py).

`Reader` asks the sites once an hour. It runs inside the operations service, because the web
server may not call out of the house (kh-gallery-prepare.sh). `Outside` is the web server's
half: it keeps the readings over time, so that the admins' page can show what came when.
Nothing of a visitor goes out: the requests are this server's own.

  YouTube  with a key in KEYS, the Data API v3: every public video, with its comments.
           Without one, the channel's public feed: its 15 newest videos, no comments.
           A video counts when its title or description names one of the museum's hosts.
  GitHub   the public API, which needs no key.

KEYS is a file on the box, {"youtube_api_key": "..."}, for root alone, and read again every
hour. It is not in the repository, and the web server never sees it.
"""

from __future__ import annotations

import json
import os
import re
import sqlite3
import sys
import threading
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime
from pathlib import Path
from urllib.parse import urlencode

CHANNEL = os.environ.get("YOUTUBE_CHANNEL", "UCs4CUmLLjW7XXeJ4oB69f9Q")
REPO = os.environ.get("GITHUB_REPO", "Wnt/kernel-hive")
EVERY_SECS = 3600.0
AGENT = "museum-statistics/1"
API = "https://www.googleapis.com/youtube/v3"
_NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}
_NS["media"] = "http://search.yahoo.com/mrss/"
MAX_ANSWER = 4 << 20
KEYS = Path(os.environ.get("OUTSIDE_KEYS", "/etc/kh/outside-keys.json"))

_SCHEMA = """
CREATE TABLE IF NOT EXISTS thing(
  id TEXT PRIMARY KEY, kind TEXT NOT NULL, title TEXT NOT NULL, link TEXT NOT NULL, published INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS reading(
  id TEXT NOT NULL, what TEXT NOT NULL, t INTEGER NOT NULL, value INTEGER NOT NULL,
  PRIMARY KEY(id, what, t)) WITHOUT ROWID;
"""


def fetch(url: str) -> bytes:
    request = urllib.request.Request(url, headers={"User-Agent": AGENT})
    with urllib.request.urlopen(request, timeout=20) as answer:
        return answer.read(MAX_ANSWER)


def _stamp(text: str) -> int:
    return int(datetime.fromisoformat(text.replace("Z", "+00:00")).timestamp())


def _numbers(**raw) -> dict[str, int]:
    """A video may hide a number; then there is none, which is not a zero."""
    return {k: int(v) for k, v in raw.items() if v is not None}


def from_feed(xml: bytes) -> list[dict]:
    out = []
    for entry in ET.fromstring(xml).findall("a:entry", _NS):
        group = entry.find("media:group", _NS)
        views = group.find("media:community/media:statistics", _NS)
        likes = group.find("media:community/media:starRating", _NS)
        out.append(
            {
                "id": entry.findtext("yt:videoId", "", _NS),
                "title": entry.findtext("a:title", "", _NS),
                "words": group.findtext("media:description", "", _NS) or "",
                "published": _stamp(entry.findtext("a:published", "", _NS)),
                "now": _numbers(
                    views=views.get("views") if views is not None else None,
                    likes=likes.get("count") if likes is not None else None,
                ),
            }
        )
    return out


def from_api(key: str, get) -> list[dict]:
    """The channel's public videos: one unit of the day's 10 000 per 50 of them, twice."""

    def ask(what: str, **args) -> dict:
        return json.loads(get(f"{API}/{what}?{urlencode({**args, 'key': key, 'maxResults': 50})}"))

    uploads = "UU" + CHANNEL[2:]
    ids, page = [], ""
    while True:
        more = {"pageToken": page} if page else {}
        got = ask("playlistItems", part="contentDetails", playlistId=uploads, **more)
        ids += [item["contentDetails"]["videoId"] for item in got.get("items", [])]
        page = got.get("nextPageToken", "")
        if not page or len(ids) >= 500:
            break
    out = []
    for at in range(0, len(ids), 50):
        for item in ask("videos", part="snippet,statistics", id=",".join(ids[at : at + 50])).get("items", []):
            about, numbers = item["snippet"], item.get("statistics", {})
            out.append(
                {
                    "id": item["id"],
                    "title": about["title"],
                    "words": about.get("description", ""),
                    "published": _stamp(about["publishedAt"]),
                    "now": _numbers(
                        views=numbers.get("viewCount"),
                        likes=numbers.get("likeCount"),
                        comments=numbers.get("commentCount"),
                    ),
                }
            )
    return out


def link_in(words: str, hosts: tuple[str, ...]) -> str:
    """The front page's address in a description: `<host>/start` -> 'start'."""
    got = re.search(rf"(?:{'|'.join(map(re.escape, hosts))})" + r"/([a-z][a-z0-9-]{1,23})(?![\w/-])", words, re.I)
    return got.group(1).lower() if got else ""


class Reader:
    """What the sites say now. A site that does not answer leaves its last numbers standing."""

    def __init__(self, hosts: tuple[str, ...], keys: Path = KEYS, get=fetch, clock=time.time):
        self._hosts = hosts
        self._keys = keys
        self._get = get
        self._clock = clock
        self._things: dict[str, list[dict]] = {}
        self._said: dict[str, dict] = {}

    def _key(self) -> str:
        try:
            return str(json.loads(self._keys.read_text()).get("youtube_api_key") or "")
        except FileNotFoundError:
            return ""

    def _youtube(self) -> tuple[str, list[dict]]:
        key = self._key()
        feed = f"https://www.youtube.com/feeds/videos.xml?channel_id={CHANNEL}"
        videos = from_api(key, self._get) if key else from_feed(self._get(feed))
        ours = [v for v in videos if any(host in f"{v['title']} {v['words']}".lower() for host in self._hosts)]
        return "api" if key else "feed", [
            {
                "id": f"youtube:{v['id']}",
                "kind": "video",
                "title": v["title"][:200],
                "link": link_in(v["words"], self._hosts),
                "published": v["published"],
                "now": v["now"],
            }
            for v in ours
        ]

    def _github(self) -> tuple[str, list[dict]]:
        doc = json.loads(self._get(f"https://api.github.com/repos/{REPO}"))
        now = _numbers(stars=doc["stargazers_count"], forks=doc["forks_count"], watchers=doc.get("subscribers_count"))
        about = {"id": f"github:{REPO}", "kind": "repo", "title": REPO, "now": now}
        link = link_in(doc.get("homepage") or "", self._hosts)
        return "api", [{**about, "link": link, "published": _stamp(doc["created_at"])}]

    def read(self) -> None:
        for site, ask in (("youtube", self._youtube), ("github", self._github)):
            try:
                by, things = ask()
                self._things[site] = things
                self._said[site] = {"by": by, "at": int(self._clock()), "problem": ""}
            except Exception as exc:  # noqa: BLE001 - told on the admins' page; the next hour asks again
                # Never the address asked: the key is in it.
                why = f"HTTP {exc.code}" if isinstance(exc, urllib.error.HTTPError) else type(exc).__name__
                before = self._said.get(site, {"by": "", "at": 0})
                self._said[site] = {**before, "problem": why}
                sys.stderr.write(f"[ops] {site} not read: {why}\n")

    def latest(self) -> dict:
        return {"sites": dict(self._said), "things": dict(self._things)}

    def run(self) -> None:
        while True:
            self.read()
            time.sleep(EVERY_SECS)


class Outside:
    """The readings over time."""

    def __init__(self, path):
        self._lock = threading.Lock()
        self._db = sqlite3.connect(str(path), check_same_thread=False)
        self._db.executescript(_SCHEMA)
        self._sites: dict[str, dict] = {}

    def take(self, latest: dict) -> None:
        """`Reader.latest`, as often as one likes: a number is kept when it changed."""
        with self._lock, self._db:
            for site, things in latest["things"].items():
                before = self._sites.get(site, {}).get("at")
                if (at := latest["sites"][site]["at"]) != before:
                    for thing in things:
                        self._keep(thing, at)
            self._sites = latest["sites"]

    def _keep(self, thing: dict, now: int) -> None:
        q = self._db.execute
        name, published = thing["id"], thing["published"]
        counting = q("SELECT min(t) FROM reading").fetchone()[0]
        q(
            "INSERT INTO thing VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET"
            " title = excluded.title, link = excluded.link",
            (name, thing["kind"], thing["title"], thing["link"], published),
        )
        for what, value in thing["now"].items():
            last = q(
                "SELECT value FROM reading WHERE id = ? AND what = ? ORDER BY t DESC LIMIT 1", (name, what)
            ).fetchone()
            if last is None and counting is not None and counting < published < now:
                # Published since the counting began: all of it is new.
                q("INSERT OR IGNORE INTO reading VALUES(?,?,?,0)", (name, what, published))
            if last is None or last[0] != value:
                q("INSERT OR REPLACE INTO reading VALUES(?,?,?,?)", (name, what, now, value))

    def report(self, start: int, step: int, now: int) -> dict:
        with self._lock:
            things = self._db.execute("SELECT id, kind, title, link, published FROM thing").fetchall()
            rows = self._db.execute("SELECT id, what, t, value FROM reading ORDER BY t").fetchall()
        readings: dict[tuple[str, str], list] = {}
        for name, what, t, value in rows:
            readings.setdefault((name, what), []).append((t, value))
        kinds = {name: kind for name, kind, *_ in things}
        gained: dict[str, dict[int, int]] = {}
        out = {
            name: {"id": name, "kind": kind, "title": title, "link": link, "published": published}
            | {"now": {}, "gained": {}}
            for name, kind, title, link, published in things
        }
        for (name, what), series in readings.items():
            before = [v for t, v in series if t < start]
            value = before[-1] if before else series[0][1]
            out[name]["now"][what] = series[-1][1]
            out[name]["gained"][what] = series[-1][1] - value
            bars = gained.setdefault(what, {})
            for t, v in series:
                if t >= start:
                    at = start + (t - start) // step * step
                    bars[at] = bars.get(at, 0) + v - value
                    value = v
        return {
            "things": sorted(out.values(), key=lambda o: (kinds[o["id"]] != "video", -o["published"])),
            "points": [
                {"t": t, **{what: max(0, bars.get(t, 0)) for what, bars in gained.items()}}
                for t in range(start, now + 1, step)
            ],
            "since": min((r[2] for r in rows if r[3]), default=None),
            "sites": self._sites,
        }
