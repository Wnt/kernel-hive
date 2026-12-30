"""Commodore CBM 8032: all-in-one with business keyboard and 12 inch green tube (1980), CBM 8050 dual drive beside it.

Sources and the state of every dimension: sources.md. Origin: middle of the computer's footprint; the drive stands
DRIVE mm to the right of it as its own group.

How the case opens (the inside is in open.py):
  order 1  panel_shell    rear shell of the monitor, 2 screws at the neck: straight back 300 mm (estimate)
  order 1  panel_cover    upper case: turns 46 degrees up about the piano hinge at the rear, held by the prop rod;
           panel_deck     keyboard and monitor front with the tube stay on it, so all of them share the hinge
           panel_monitor
  order 2  panel_prop     the rod lies in the pan on the left; its rear end swings 75 degrees up to the cover (estimate)
"""

import math
import sys

import commodore
import geo
import panels
import pipeline as pl
from machines import paint
from machines.cbm8032 import art as cbm8032_art
from machines.shared import cbm8050
from machines.cbm8032 import case
from machines.cbm8032 import keys as kb
from machines.cbm8032 import kit
from machines.cbm8032 import monitor as mon
from machines.cbm8032 import rear

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

HINGE, OPEN = (0, case.HY + case.Y0, case.HZ + case.FEET), 46
DRIVE = 468.0


def art(a):
    return cbm8032_art.artwork(a)


def materials(a):
    g = {"grain": a}
    tex = f"{a}/cbm_print.png"
    m = {
        "paint": pl.material("paint", "#d9d5c6", 0.52, normal=0.3, **g),
        "pan": pl.material("pan", "#2b2d36", 0.5, normal=0.16, **g),
        "bezel": pl.material("bezel", "#1d1f25", 0.5, normal=0.5, **g),
        "smooth": pl.material("smooth", "#1b1d23", 0.36),
        "black": pl.material("black", "#1c1c20", 0.45, normal=0.14, **g),
        "steel": pl.material("steel", "#c3c4c3", 0.32, 0.9),
        "rubber": pl.material("rubber", "#1d1d1e", 0.8),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=tex),
        "deep": pl.material("deep", "#ffffff", 1.0, tex=tex),
        "key": pl.material("key", "#ffffff", 0.36, tex=f"{a}/cbm_keys.png"),
        "cord": pl.material("cord", "#2a2a2c", 0.5),
        "screen": pl.material("screen", "#323e39", 0.1),
        "tube": pl.material("tube", "#39443f", 0.1),
    }
    m["deep"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.05
    for n, c in cbm8032_art.SWATCH.items():
        m[n] = pl.material(n, c, 0.5)
    return m


def build(a, arts):
    m = materials(a)
    knuckles, leaves = kit.hinge(m, 29, case.HY, case.HZ)
    leaves.append(geo.box("leaf", (366, 0.8, 16), (0, case.HY - 2.6, case.HZ - 1), m["pan"], 0))
    lid = [*case.cover(m, kb.wells()), *leaves, case.strip(m, arts), *case.pedestal(m)]
    base = case.pan(m)
    rear.openings(base[0])
    system = [*base, *knuckles, *case.feet(m), *rear.tongues(m), *rear.fittings(m, arts), *rear.bottom(m, arts)]
    prop = [geo.tube("prop", [(-196, 60, 40), (-196.5, 64, 39.6), (-196.5, 220, 26.8), (-196.5, 372, 14.4), (-195.5, 378, 14)], 2.4, m["steel"], 8, 3)]
    deck = [case.deck(o) for o in [*kb.keys(m, arts), *kb.plate(m)]]
    glass, tube = mon.tube(m)
    front = [*mon.front(m), *mon.mask(m), *tube]
    shell = mon.shell(m, arts)
    drive = cbm8050.drive(m, arts)
    plug, sock = cbm8050.plug(m)
    cbm8050.place(plug, DRIVE)
    for o in drive:
        geo.move(o, (DRIVE, 0, 0))

    def here(p):  # from the drive's measuring frame to the computer's
        return (p[0] + DRIVE, p[1] + cbm8050.Y0 - case.Y0, p[2] + cbm8050.FEET - case.FEET)

    cables = rear.cables(m, here(sock), here(cbm8050.INLET))
    for s in (lid, system, deck, front, shell, cables, prop, [glass]):
        case.desk(s)
    cables += plug
    sw = {k: tuple(v) for k, v in arts["swatch"].items()}
    shade = ("void", "dark", "pcb", "gold", "edge", "inner")  # what lies behind openings must not shine
    for s in (lid, system, deck, front, shell, cables, drive):
        solid = [o for o in s if not o.name.startswith("tube_edge")]
        commodore.swatch(solid, {k: v for k, v in sw.items() if k in shade}, m["deep"])
        commodore.swatch(solid, {k: v for k, v in sw.items() if k not in shade}, m["plate"])

    turn = {"pivot": HINGE, "axis": (1, 0, 0), "deg": -OPEN, "order": 1}
    r = math.radians(OPEN)
    fl = case.FEET
    kit_ = {
        "controls": cbm8050.controls(drive, DRIVE),
        "groups": {"system": system, "deck": [], "monitor": [], "drive": drive, "cables": cables},
        "glass": glass, "ground": paint(m["paint"]), "far": lambda: far(m), "far_cables": True, "far_size": 2048, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "deck": (1024, 1024), "monitor": (1536, 1536), "drive": (1024, 1024)},
        "planar": {"deck": ("key",)},
        "panels": {
            "panel_cover": {"of": "system", "parts": lid, **turn},
            "panel_deck": {"of": "deck", "parts": deck, **turn},
            "panel_monitor": {"of": "monitor", "parts": front, **turn},
            "panel_prop": {"of": "system", "parts": prop, "pivot": (-196, 60 + case.Y0, 40 + case.FEET), "axis": (1, 0, 0), "deg": 75, "order": 2},
            "panel_shell": {"of": "monitor", "parts": shell, **turn, "move": (0, 300 * math.cos(r), -300 * math.sin(r))},
        },
        "bays": {
            "system": ((-185, 30 + case.Y0, 3 + fl), (190, 425 + case.Y0, 40 + fl)),
            "rear": ((-185, 215 + case.Y0, 3 + fl), (185, 425 + case.Y0, 92 + fl)),
            "monitor": ((-110, 300 + case.Y0, 190 + fl), (110, 440 + case.Y0, 340 + fl)),
        },
    }  # fmt: skip
    if "--case" in sys.argv:  # the picture belongs to a panel too: let it ride with the monitor
        glass.data.transform(Matrix.Translation(-Vector(HINGE)))
        glass.location = HINGE
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, float(-OPEN)
        glass["axis"], glass["move"] = panels.gl(turn["axis"]), panels.gl((0, 0, 0))
    return kit_


def far(m):
    """Low silhouette: pan, cover, keys, monitor, drive and the cables."""
    mat = m["paint"]
    out = [geo.prism("f", [(8, 44), (18.5, 0), (case.REAR, 0), (case.REAR, 98)], "x", -202.6, 202.6, mat)]
    prof = [case.LB, case.LT, case.K, case.TOP, case.R, case.CB]
    out.append(case.wedge("f", prof[::-1], 0, mat))
    lp = [mon.section(t, d, 4, 1) for t, d in ((1, 0), (0, 0))]
    s0 = mon.TUBE[1]

    def cut(w, h, r, dy):  # chamfered opening of the well, eight corners like the rings of the case
        pts = [(-w / 2, s0 - h / 2), (w / 2, s0 - h / 2), (w / 2, s0 + h / 2), (-w / 2, s0 + h / 2)]
        return [mon.frame(mon.FRONT) @ Vector((x, dy, z)) for x, z in kit.round_poly(pts, r, 1)]

    lp += [cut(266, 214, 21, 1.4), cut(252, 200, 16, 24), cut(250, 198, 16, 44)]
    out.append(geo.loft("f", lp, mat))
    out.append(geo.box("f", (305, 196, 36), (0, 348.5, 122), mat, 0))
    out.append(mon.on(geo.hull("f", [(-51, 0, 77), (51, 0, 77), (51, 0, 157), (-51, 0, 157)], [(-39, 48, 90), (39, 48, 90), (39, 48, 144), (-39, 48, 144)], mat), mon.BACK))
    for x0, x1, v0, v1 in ((-185, 110.5, 78, 152), (133, 190, 78, 152), (kb.SPACE[0], kb.SPACE[1], 153, 173)):
        pts = [[(x0, -v1, -1), (x1, -v1, -1), (x1, -v0, -1), (x0, -v0, -1)], [(x0 + 3, -v1 + 3, 12.5), (x1 - 3, -v1 + 3, 12.5), (x1 - 3, -v0 - 2, 12.5), (x0 + 3, -v0 - 2, 12.5)]]
        out.append(case.deck(geo.hull("f", *pts, mat)))
    out += [geo.cylinder("f", 13, -13, 1, "z", mat, (x, y), 4) for x in (-150, 150) for y in (100, 417)]
    dz = cbm8050.FEET - case.FEET
    x, _, z = cbm8050.SOCKET
    x, y, z = x + DRIVE, cbm8050.ry(z) + 9 + cbm8050.Y0 - case.Y0, z + dz
    out.append(geo.box("f", (62, 20, 20), (x, y + 11.4, z - 10), mat, 0))
    r = rear.REAR
    out.append(geo.box("f", (74.4, 10.6, 13.4), (rear.IEEE, r + 6, 7.7), mat, 0))
    out.append(geo.hull("f", *([(rear.IEEE + a, d, b) for a, b in ((-w, 7.4), (w, 7.4), (w, 21.4), (-w, 21.4))] for w, d in ((27, r + 9), (13, r + 34))), mat))
    sock = (x + 49, y + 11.4, z)  # the leads take the very path of the near ones, or the bake misses them
    out.append(geo.tube("f", [*rear.ieee_path((rear.IEEE, r + 39, 14.4), sock), (x + 29, y + 11.4, z)], 5.2, mat, 3, 2))
    out.append(geo.tube("f", [(-115, r + 4, 28.5), *rear.mains_path((-115, r + 45, 28.5))], 4.8, mat, 3, 1))
    out.append(geo.box("f", (30, 26, 24), (-216, 559, -12.6), mat, 0))
    case.desk(out)
    d = cbm8050.far(mat)
    for o in d:
        geo.move(o, (DRIVE, 0, 0))
    return out + d


from machines.cbm8032.open import open_art, open_kit  # noqa: E402, F401
