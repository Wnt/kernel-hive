"""The front page's other addresses: one for each public link, so that the visitor
counts (visits.py) can tell which link somebody followed.

`/begin` answers with the front page, exactly as `/` does. The addresses and their
names are an admin's to add at /admin/visitors, while the server runs; like the
switches they live in auth-state.json. DEFAULTS holds until the first change.

An address never opens anything: the server answers it with the front page before the
gate and the routes are asked (osgallery-https-server.py), so one that has the name of
a later route hides that route and does not publish it. `taken` keeps today's apart.
"""

from __future__ import annotations

import re
import time
from pathlib import Path

AUDIT_KEEP = 50
MOST = 100
_LINK = re.compile(r"[a-z][a-z0-9-]{1,23}")
NAME_MAX = 60

#: address -> what the link is
DEFAULTS = {
    # The first two are typed by hand from plain text, so they are the shortest.
    "go": "YouTube Short, description",
    "hi": "YouTube Short, comment",
    "start": "YouTube video, description",
    "intro": "YouTube channel, links",
    "brief": "GitHub README",
    "welcome": "GitHub repository, website field",
    "begin": "Free",
    "enter": "Free",
    "explore": "Free",
    "discover": "YouTube Short on the fax",
    "hello": "Free",
}

#: First parts of addresses that mean something else, beside those the gate names.
_ROUTES = frozenset(
    {
        "admin",
        "analytics",
        "api",
        "app",
        "auth",
        "clientcmd",
        "coverage",
        "drafts",
        "fonts",
        "index",
        "kh",
        "login",
        "logout",
        "logs",
        "mfp",
        "os",
        "print-activity",
        "restore",
        "robots",
        "signal",
        "sitemap",
        "staging",
        "tiles",
        "traces",
        "turn",
        "usage",
        "visit",
        "vitals",
        "webrtc",
    }
)


class LinkError(Exception):
    """What an admin asked for cannot be done; the text is for them."""


def link_of(path: object) -> str:
    """'/Begin/' -> 'begin'; '' for what cannot be an address of ours."""
    link = path.strip("/").lower() if isinstance(path, str) else ""
    return link if _LINK.fullmatch(link) else ""


def taken(link: str, gate, webroot: Path | None = None) -> bool:
    """Whether the museum uses `/link` or anything below it already. `gate` is auth/gate.py."""
    return link in first_parts(gate) or (webroot is not None and (webroot / link).exists())


def first_parts(gate) -> frozenset:
    """The first part of every address the museum uses for something, without its suffix."""
    audience = gate.audience
    paths = (gate.OPEN_PATHS, gate.OPEN_PREFIXES, gate.WALKIN_PATHS, gate.WALKIN_PREFIXES, gate.ANON_PATHS)
    paths += (audience.VIEWER_PATHS, audience.VIEWER_PREFIXES, audience.GUEST_PATHS, audience.GUEST_PREFIXES)
    return _ROUTES | {p.split("/")[1].split(".")[0] for group in paths for p in group}


def _name(said: object) -> str:
    name = " ".join(said.split()) if isinstance(said, str) else ""
    if not name or len(name) > NAME_MAX or not name.isprintable():
        raise LinkError(f"a name has 1 to {NAME_MAX} characters")
    return name


class Links:
    def __init__(self, store, gate, webroot: Path | None = None):
        self.store = store
        self.gate = gate
        self.webroot = webroot
        block = store.snapshot().get("links")
        named = block.get("named") if isinstance(block, dict) else None
        self._now = dict(named) if isinstance(named, dict) else dict(DEFAULTS)

    def all(self) -> dict[str, str]:
        return dict(self._now)

    def leads(self, path: str) -> bool:
        return link_of(path) in self._now

    def change(self, admin: dict, asked: dict, used) -> None:
        """{do: add|name|remove, link, name}. `used(link)`: whether a visitor has come by it."""
        do, link = asked.get("do"), link_of(asked.get("link"))
        if not link:
            raise LinkError("an address has 2 to 24 letters, digits or hyphens, and starts with a letter")
        after = dict(self._now)
        if do == "add":
            if link in after:
                raise LinkError(f"/{link} is on the list already")
            if taken(link, self.gate, self.webroot):
                raise LinkError(f"the museum uses /{link} for something else")
            if len(after) >= MOST:
                raise LinkError(f"there are {MOST} addresses, which is the most")
            after[link] = _name(asked.get("name"))
        elif link not in after:
            raise LinkError(f"/{link} is not on the list")
        elif do == "name":
            after[link] = _name(asked.get("name"))
        elif do == "remove":
            if used(link):
                raise LinkError(f"visitors have come by /{link}, so it stays: a published link must keep working")
            del after[link]
        else:
            raise LinkError("expected add, name or remove")
        with self.store.mutate() as doc:
            block = doc.get("links")
            audit = block.get("audit") if isinstance(block, dict) else None
            audit = audit if isinstance(audit, list) else []
            at = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
            entry = {"at": at, "admin": admin["id"], "do": do, "link": link, "name": after.get(link, "")}
            doc["links"] = {"named": after, "audit": [*audit, entry][-AUDIT_KEEP:]}
        self._now = after
