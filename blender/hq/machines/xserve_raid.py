"""Apple Xserve RAID (SFP version, January 2004 to February 2008) on its own: a 3U storage unit with fourteen drives, two RAID controllers,
two cooling modules, two power supplies and two cache batteries. It stands in the desk rack under an Xserve; the rack belongs to the server.

Frame: that of the Xserve modules, see xserve_raid_kit.py. SCALED from Apple's own photos and drawings; sources and estimates:
xserve_raid.sources.md. The cover's screws sit in the side walls; it slides back and lifts off. The drive modules and all lamps are live
parts (xserve_raid_live.py).
"""

import math

import commodore as cbm
import pipeline as pl

from machines import merge, paint
from machines import xserve_raid_art as drawn
from machines import xserve_raid_front as front
from machines import xserve_raid_live as live
from machines import xserve_raid_rear as rear
from machines.xserve_raid_kit import B, EAR, FACE, H, SKIN, SWATCH, THICK, TOP, WALL, F, block, dep, disc, fix, geo, tag

SCREWS = tuple(40 + 56 * i for i in range(8))  # d of the cover's screws in either wall
BZ = (0.0, TOP)


def art(a):
    return drawn.artwork(a)


def materials(a):
    m = {
        "alu": pl.material("alu", "#dfe1e2", 0.36, 0.62, grain=a, normal=0.05),
        "lid": pl.material("lid", "#c3c8cb", 0.42, 0.55, grain=a, normal=0.06),
        "steel": pl.material("steel", "#dcdedd", 0.34, 0.5),
        "sheet": pl.material("sheet", "#ffffff", 0.42, 0.12, tex=f"{a}/raid_sheet.png"),
        "matt": pl.material("matt", "#ffffff", 0.95, tex=f"{a}/raid_sheet.png"),
        "decal": pl.material("decal", "#ffffff", 0.4, tex=f"{a}/raid_decals.png", blend=True),
    }
    for n, c in SWATCH.items():
        m[n] = pl.material(n, c, 0.4)
    return m | {"tin_": m["steel"], "print": m["sheet"]}


def body(m):
    """Bottom housing: floor and both side walls with their rounded rear corners, and the ears behind the bezel."""
    k, out = m["lid"], []
    r = 7.0
    top, y0, y1 = TOP - 0.9, dep(THICK), B
    arc = [math.pi / 2 * i / 4 for i in range(5)]
    side = [(y0, 0.0)] + [(y1 - r + r * math.sin(t), r - r * math.cos(t)) for t in arc]
    side += [(y1 - r + r * math.cos(t), top - r + r * math.sin(t)) for t in arc] + [(y0, top)]
    for s in (-1, 1):
        out.append(geo.prism("wall", side, "x", s * WALL, s * (WALL - SKIN), k))
        for d in SCREWS:
            pts = [
                geo.yz(disc(dep(d), 122.0, q, 10), s * x)
                for q, x in ((2.8, WALL - 0.1), (2.8, WALL + 0.35), (2.0, WALL + 0.7))
            ]
            out.append(fix(geo.loft("wall_screw", pts, m["nickel"], False, True), (0, dep(d), 122.0)))
        out.append(block("ear", s * (WALL + 1.6), s * (EAR - 1.2), dep(THICK), dep(9.8), 2.0, H - 2.0, k))
        out.append(block("ear_wall", s * WALL, s * (WALL + 1.5), dep(THICK), dep(34), 2.0, 118.0, k, 0.3))
    out.append(block("floor", -WALL + SKIN, WALL - SKIN, dep(THICK), B - 8, 0.0, 1.2, k))
    return tag(out, "chassis")


def cover(m):
    """Flat top plate whose flanges go down inside the walls."""
    x, z, t = WALL - 0.4, TOP, 1.0
    i = WALL - SKIN - 0.15
    q = [
        (-x, z - 0.8),
        (-x + 0.5, z),
        (x - 0.5, z),
        (x, z - 0.8),
        (i, z - 0.85),
        (i, z - 14),
        (i - t, z - 14),
        (i - t, z - t),
        (-i + t, z - t),
        (-i + t, z - 14),
        (-i, z - 14),
        (-i, z - 0.85),
    ]
    out = [geo.prism("cover", q, "y", dep(THICK + 0.3), B - 2.0, m["lid"])]
    out.append(block("cover_lip", -i + 1.1, i - 1.1, B - 3.0, B - 2.0, TOP - 2.6, TOP - 0.6, m["lid"]))
    return tag(out, "cover")


def far_solids(m):
    k = m["alu"]
    out = [block("f", -WALL, WALL, dep(THICK), FACE, 0, TOP, k), block("f", -EAR, EAR, F, dep(THICK), 0, H, k)]
    return out + [block("f", s * WALL, s * (WALL - 1.6), FACE, B, 0, TOP, k) for s in (-1, 1)]


def build(a, arts):
    m = materials(a)
    parts, drives, lamps = front.front(m, arts)
    more, back = rear.rear_side(m, arts)
    parts += more + body(m)
    lamps |= back
    lid = cover(m)
    pits = {n: arts["swatch"][n] for n in ("black", "dark", "sock", "fan", "pcb")}
    cbm.swatch(parts, pits, m["matt"])
    for group in (parts, lid, *(q for q, _ in drives)):
        cbm.swatch(group, arts["swatch"], m["sheet"])
    for q, _ in drives:
        merge(q, [(m["matt"], m["sheet"])])
    loose = [o for q, lens in drives for o in [*q, *lens]]
    return {
        "groups": {"unit": parts + lid + loose + list(lamps.values())},
        "ground": paint(m["alu"]), "far": lambda: far_solids(m), "under": 20, "ao_size": {"unit": (2048, 2048)},
        "panels": {"panel_cover": {"of": "unit", "parts": lid, "pivot": (0, 0, TOP), "move": (0, 30, 180), "order": 1}},
        "controls": live.controls(lamps, drives),
    }  # fmt: skip


from machines.xserve_raid_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
