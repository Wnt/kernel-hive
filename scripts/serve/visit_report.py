"""The figures of the admins' visitor pages, out of the tables that visits.py keeps.

`read` is the only part that runs under the store's lock. Everything counts visitors of
the kind `visitor`; admins and automated browsers are only summed up as left out.
"""

from __future__ import annotations

import statistics

import deeds

TOP = 15
RECENT = 200
LOG = 1500
#: visit columns, in the order `read` selects them
ID, WHO, KIND, START, LAST, COUNTRY, DEVICE, SOURCE, WAITED, HALL, VIA, HOST = range(12)
_COLUMNS = "id, visitor, kind, start, last, country, device, source, waited, hall, via, host"
_WAY = (
    "SELECT visitor, via, source FROM visit WHERE (via != '' OR source != '')"
    " AND visitor IN (SELECT visitor FROM visit WHERE last >= ?) ORDER BY id"
)


def read(q, start: int) -> dict:
    return {
        "since": q("SELECT min(start) FROM visit").fetchone()[0],
        "didSince": q("SELECT min(t) FROM did").fetchone()[0],
        "visits": q(f"SELECT {_COLUMNS} FROM visit WHERE last >= ?", (start,)).fetchall(),
        "brought": _brought(q, start),
        "acts": q("SELECT slot, visit, station, secs, clicks, keys FROM act WHERE slot >= ?", (start,)).fetchall(),
        "did": q(
            "SELECT t, visit, what, of, n FROM did WHERE t >= ? AND what != 'input' ORDER BY t", (start,)
        ).fetchall(),
        "earlier": dict(
            q(
                "SELECT visitor, max(last) FROM visit WHERE last < ?"
                " AND visitor IN (SELECT visitor FROM visit WHERE last >= ?) GROUP BY visitor",
                (start, start),
            )
        ),
    }


def _brought(q, start: int) -> dict[str, tuple[str, str]]:
    """What first brought each visitor, also when that was before this range."""
    out: dict[str, tuple[str, str]] = {}
    for who, via, site in q(_WAY, (start,)):
        out.setdefault(who, (via, "" if via else site))
    return out


def shape(rows: dict, bars_at: range, links: dict[str, str], way, here: set, at_machines: set) -> dict:
    step = bars_at.step
    everybody = [v for v in rows["visits"] if v[KIND] == "visitor"]
    brought = rows["brought"]
    ways = _ways(_steps(everybody, rows), brought, links)
    guests = {v[ID]: v for v in everybody if way is None or brought.get(v[WHO], ("", "")) == way}
    people = {k: v[WHO] for k, v in guests.items()}
    steps = _steps(guests.values(), rows)
    bars = {t: [set(), set(), 0, 0, {}] for t in bars_at}
    first = bars_at.start
    stations: dict[str, list] = {}
    for slot, visit, station, secs, clicks, keys in rows["acts"]:
        if visit not in guests:
            continue
        who = people[visit]
        bar = bars.get(first + (slot - first) // step * step)
        if bar:
            bar[0].add(who)
            bar[2] += clicks
            bar[3] += keys
        if station:
            if bar:
                bar[1].add(who)
            row = stations.setdefault(station, [set(), 0, 0, 0])
            row[0].add(who)
            row[1:] = [row[1] + secs, row[2] + clicks, row[3] + keys]
    did = [r for r in rows["did"] if r[1] in guests]
    for t, _visit, what, _of, n in did:
        if bar := bars.get(first + (t - first) // step * step):
            bar[4][what] = bar[4].get(what, 0) + n
    chosen = list(guests.values())
    lengths = [v[LAST] - v[START] for v in chosen]
    return {
        "since": rows["since"],
        "didSince": rows["didSince"],
        "now": {"visitors": len(here & guests.keys()), "atMachines": len(at_machines & guests.keys())},
        "totals": {
            "visitors": len(steps["arrived"]),
            "visits": len(chosen),
            "atMachines": len(steps["opened"]),
            "medianSeconds": round(statistics.median(lengths)) if lengths else 0,
            "clicks": sum(b[2] for b in bars.values()),
            "keys": sum(b[3] for b in bars.values()),
            "waited": sum(v[WAITED] for v in chosen),
        },
        "steps": {k: len(v) for k, v in steps.items()},
        "points": [
            {"t": t, "visitors": len(b[0]), "atMachines": len(b[1]), "clicks": b[2], "keys": b[3], "did": b[4]}
            for t, b in bars.items()
        ],
        "countries": _count(chosen, COUNTRY),
        "devices": _count(chosen, DEVICE),
        "hosts": _count(chosen, HOST),
        "ways": ways,
        "did": deeds.by_kind(did, people),
        "paths": deeds.paths(did),
        "loyalty": deeds.loyalty([(v[WHO], v[START], v[LAST]) for v in chosen], rows["earlier"]),
        "stations": sorted(
            (
                {"name": n, "visitors": len(s[0]), "seconds": s[1], "clicks": s[2], "keys": s[3]}
                for n, s in stations.items()
            ),
            key=lambda r: (-r["visitors"], -r["seconds"], r["name"]),
        ),
        "leftOut": {k: len({v[WHO] for v in rows["visits"] if v[KIND] == k}) for k in ("admin", "robot")},
    }


def _steps(visits, rows: dict) -> dict[str, set]:
    """How far they came: each step has the visitors who took it, whatever they left out before it."""
    who = {v[ID]: v[WHO] for v in visits}
    acts = [a for a in rows["acts"] if a[1] in who]
    did = [d for d in rows["did"] if d[1] in who]
    return {
        "arrived": set(who.values()),
        "hall": {v[WHO] for v in visits if v[HALL]},
        "explored": {who[d[1]] for d in did if d[2] in deeds.EXPLORED},
        "opened": {who[a[1]] for a in acts if a[2]},
        "used": {who[a[1]] for a in acts if a[4] or a[5]},
        "beyond": {who[d[1]] for d in did if d[2] in deeds.BEYOND},
    }


def _count(rows, column: int) -> list[dict]:
    """The most common values of a column, by visitors; '' is unknown."""
    who: dict[str, set] = {}
    for v in rows:
        who.setdefault(v[column], set()).add(v[WHO])
    out = [{"name": k, "visitors": len(s)} for k, s in who.items()]
    return sorted(out, key=lambda r: (-r["visitors"], r["name"]))[:TOP]


def _ways(steps: dict[str, set], brought: dict[str, tuple[str, str]], links: dict[str, str]) -> list[dict]:
    """How far the visitors of each way in came: every address of ours, the most common
    sites, and last those of whom neither is known. Each visitor is in one row."""
    found: dict[tuple[str, str], dict[str, int]] = {}
    for step, people in steps.items():
        for who in people:
            row = found.setdefault(brought.get(who, ("", "")), dict.fromkeys(steps, 0))
            row[step] += 1
    none = dict.fromkeys(steps, 0)
    direct = found.pop(("", ""), none)
    sites = sorted((k for k in found if not k[0]), key=lambda k: (-found[k]["arrived"], k))[:TOP]
    ours = [(link, "") for link in [*links, *sorted({k[0] for k in found} - {"", *links})]]
    return [
        {"link": link, "name": links.get(link, ""), "site": site, **found.get((link, site), none)}
        for link, site in ours + sites
    ] + [{"link": "", "name": "", "site": "", **direct}]


# ---- one visit after another --------------------------------------------------------


def _row(v, brought, nth: int) -> dict:
    link, site = brought.get(v[WHO], ("", ""))
    return {
        "id": v[ID],
        "start": v[START],
        "last": v[LAST],
        "country": v[COUNTRY],
        "device": v[DEVICE],
        "host": v[HOST],
        "link": link,
        "site": site,
        "hall": bool(v[HALL]),
        "nth": nth,
    }


def recent(q, start: int, way) -> list[dict]:
    """The newest visits, each with the machines it used and how much it did."""
    brought = _brought(q, start)
    out = []
    for v in q(f"SELECT {_COLUMNS} FROM visit WHERE last >= ? AND kind = 'visitor' ORDER BY start DESC", (start,)):
        if way is not None and brought.get(v[WHO], ("", "")) != way:
            continue
        nth = q("SELECT count(*) FROM visit WHERE visitor = ? AND id <= ?", (v[WHO], v[ID])).fetchone()[0]
        machines, inputs = q(
            "SELECT count(DISTINCT nullif(station, '')), coalesce(sum(clicks + keys), 0) FROM act WHERE visit = ?",
            (v[ID],),
        ).fetchone()
        did = {
            what: n
            for what, n in q("SELECT what, sum(n) FROM did WHERE visit = ? GROUP BY what", (v[ID],))
            if what not in ("input", "at", "page")
        }
        out.append({**_row(v, brought, nth), "machines": machines, "inputs": inputs, "did": did})
        if len(out) == RECENT:
            break
    return out


def one(q, visit: int) -> dict | None:
    """One visit from beginning to end. Whose it was is not said: only which of their visits."""
    v = q(f"SELECT {_COLUMNS} FROM visit WHERE id = ? AND kind = 'visitor'", (visit,)).fetchone()
    if v is None:
        return None
    all_of = [r[0] for r in q("SELECT id FROM visit WHERE visitor = ? ORDER BY id", (v[WHO],))]
    stations = q(
        "SELECT station, sum(secs), sum(clicks), sum(keys) FROM act WHERE visit = ? AND station != ''"
        " GROUP BY station ORDER BY 2 DESC",
        (visit,),
    ).fetchall()
    log = q("SELECT t, what, of, n FROM did WHERE visit = ? ORDER BY t LIMIT ?", (visit, LOG)).fetchall()
    return {
        **_row(v, _brought(q, v[START]), all_of.index(visit) + 1),
        "others": all_of,
        "stations": [dict(zip(("name", "seconds", "clicks", "keys"), s, strict=True)) for s in stations],
        "log": [dict(zip(("t", "what", "of", "n"), r, strict=True)) for r in log],
    }
