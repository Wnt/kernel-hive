"""What visitors do in the museum, one line per deed: when, which visit, what, at what.

A deed has a name from WHAT, the machine, room or page it was done at, and how many
times. There is no field for what was in it: a fax, a printed page, a message to the
chat partner or a page of the old web is one more of its kind and nothing else.

Two sources. `said` reads what an open page tells of itself with its `/visit` beat. The
rest happens on the box, where no visitor is known: `lab_events.py` sees it at a machine,
and `Visits.at_machine` gives it to the visitor who used that machine last.

The rest of the file is the arithmetic of the admins' page over those lines.
"""

from __future__ import annotations

import re
from collections import Counter

#: From the page -> the most one beat may say of it.
SAID = {
    "page": 1,  # a page of the site was opened
    "metres": 2000,  # walked in the hall
    "room": 1,  # walked into a room
    "look": 1,  # stood in front of a machine for more than a second
    "card": 1,  # read a machine's card
    "guide": 1,  # took a paper guide
    "apart": 1,  # took a machine apart
    "part": 200,  # touched one of its parts
    "sit": 1,  # sat down at a machine in the hall
    "find": 1,  # opened the list of machines
}
#: Seen by the server itself, or on the box.
DONE = ("at", "input", "reset", "print", "sheet", "fax", "faxed", "web", "chat")
WHAT = (*SAID, *DONE)
#: The hall is looked into, and not only walked through.
EXPLORED = frozenset(("look", "card", "guide", "apart", "find", "sit"))
#: What the machines do with each other.
BEYOND = frozenset(("print", "fax", "web", "chat"))
#: One beat of a page tells of at most so many deeds, none older than this.
MOST = 40
OLDEST_SECS = 120
_OF = re.compile(r"[a-z0-9/._-]{0,40}")
#: Where a deed takes one, for the paths. The others happen where one is already.
_PLACE = {"at": "machine", "card": "card", "guide": "guide", "apart": "apart", "find": "find", "look": "look"}
_PLACE.update({k: k for k in BEYOND})
_PAGES = {"/": "hall", "/museum": "hall", "/grid": "grid", "/fleet": "fleet", "/about": "about"}
PATH_STEPS = 6
TOP = 12


def said(raw: object) -> list[tuple[int, str, str, int]]:
    """The `did` of a beat, [[seconds ago, what, at what, how many]], as far as it makes sense."""
    out = []
    for row in raw[:MOST] if isinstance(raw, list) else []:
        if not isinstance(row, list) or len(row) != 4:
            continue
        ago, what, of, n = row
        if not isinstance(what, str) or what not in SAID or not isinstance(of, str) or not _OF.fullmatch(of):
            continue
        if any(isinstance(v, bool) or not isinstance(v, int) for v in (ago, n)) or n < 1:
            continue
        out.append((max(0, min(ago, OLDEST_SECS)), what, of, min(n, SAID[what])))
    return out


def by_kind(rows: list[tuple], who_of: dict[int, str]) -> list[dict]:
    """What was done, by how many visitors, how often, and where most.
    `rows` are (t, visit, what, of, n)."""
    people: dict[str, set] = {}
    times: Counter = Counter()
    where: dict[str, dict[str, list]] = {}
    for _t, visit, what, of, n in rows:
        who = who_of[visit]
        people.setdefault(what, set()).add(who)
        times[what] += n
        if of:
            row = where.setdefault(what, {}).setdefault(of, [set(), 0])
            row[0].add(who)
            row[1] += n
    out = []
    for what in WHAT:
        if what not in people:
            continue
        of = [{"name": k, "visitors": len(p), "times": n} for k, (p, n) in where.get(what, {}).items()]
        of.sort(key=lambda r: (-r["visitors"], -r["times"], r["name"]))
        out.append({"what": what, "visitors": len(people[what]), "times": times[what], "of": of[:TOP]})
    return out


def _place(what: str, of: str) -> str:
    if what == "page":
        return "" if of.startswith("/os/") else _PAGES.get(of, "other")
    return _PLACE.get(what, "")


def _most(counts: Counter) -> list[tuple]:
    return sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))


def paths(rows: list[tuple]) -> dict:
    """The most common ways through the museum, and what visits ended with."""
    walked: dict[int, list[str]] = {}
    for _t, visit, what, of, _n in rows:
        place = _place(what, of)
        steps = walked.setdefault(visit, [])
        if place and (not steps or steps[-1] != place):
            steps.append(place)
    walked = {k: v for k, v in walked.items() if v}
    ways = Counter(tuple(v[:PATH_STEPS]) for v in walked.values())
    more = {tuple(v[:PATH_STEPS]) for v in walked.values() if len(v) > PATH_STEPS}
    ends = Counter(v[-1] for v in walked.values())
    return {
        "visits": len(walked),
        "ways": [{"steps": list(k), "more": k in more, "visits": n} for k, n in _most(ways)[:TOP]],
        "ends": [{"name": k, "visits": n} for k, n in _most(ends)],
    }


def loyalty(visits: list[tuple[str, int, int]], earlier: dict[str, int]) -> dict:
    """How many of the visitors came more than once. `visits` are (visitor, start, last)
    of the time looked at, `earlier` is visitor -> when their visit before that ended."""
    times: Counter = Counter()
    gaps = {"day": 0, "days": 0, "week": 0}
    last: dict[str, int] = dict(earlier)
    back = set()
    for who, start, end in sorted(visits, key=lambda v: v[1]):
        times[who] += 1
        if who in last:
            back.add(who)
            away = start - last[who]
            gaps["day" if away < 86400 else "days" if away < 3 * 86400 else "week"] += 1
        last[who] = max(end, last.get(who, 0))
    return {
        "visitors": len(times),
        "back": len(back),
        "gaps": gaps,
        "visitsEach": {
            "1": sum(n == 1 for n in times.values()),
            "2": sum(n == 2 for n in times.values()),
            "3-5": sum(3 <= n <= 5 for n in times.values()),
            "6+": sum(n >= 6 for n in times.values()),
        },
    }
