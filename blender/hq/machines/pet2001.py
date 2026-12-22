"""Commodore PET 2001-8C: all-in-one with chiclet keyboard and built-in cassette unit (1977-79).

Sources and the state of every dimension: pet2001.sources.md. Origin: middle of the footprint.

How the case opens (nothing inside is modelled yet):
  order 1  panel_monback   rear sheet of the monitor, 3 screws: straight back 140 mm
  order 1  panel_cover     upper case, 4 screws through the side lugs: turns 46 degrees up about the
           panel_deck      piano hinge at the rear; keyboard, cassette unit and monitor stay on it,
           panel_monitor   so these three share the hinge, and monback keeps its slide on top of it
The white prop rod lies in the pan on the left; it holds the cover when it is up.
"""

import math
import sys

import commodore
import geo
import panels
import pipeline as pl
from machines import paint, pet2001_art
from machines import pet2001_case as case
from machines import pet2001_deck as dk
from machines import pet2001_rear as rear

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

HINGE, OPEN = (0, 474.0 + case.Y0, 136.0 + case.FEET), 46


def art(a):
    return pet2001_art.artwork(a)


def materials(a):
    g = {"grain": a}
    tex = f"{a}/pet_print.png"
    m = {
        "paint": pl.material("paint", "#dfe2da", 0.5, normal=0.16, **g),
        "pan": pl.material("pan", "#33333c", 0.55, normal=0.16, **g),
        "zinc": pl.material("zinc", "#cbcac2", 0.6, 0.1, normal=0.3, **g),
        "steel": pl.material("steel", "#c3c4c3", 0.32, 0.9),
        "rubber": pl.material("rubber", "#1d1d1e", 0.8),
        "bezel": pl.material("bezel", "#1b1b1f", 0.46, normal=0.32, **g),
        "black": pl.material("black", "#1e1e22", 0.45, normal=0.18, **g),
        "key_black": pl.material("key_black", "#161618", 0.26),
        "gloss": pl.material("gloss", "#ffffff", 0.16, tex=tex),
        "print": pl.material("print", "#ffffff", 0.32, tex=tex),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=tex),
        "deep": pl.material("deep", "#ffffff", 1.0, tex=tex),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/pet_keys.png"),
        "smoke": pl.material("smoke", "#101012", 0.08),
        "cord": pl.material("cord", "#c4c5c4", 0.45),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#343a38", 0.1),
    }
    p = m["smoke"].node_tree.nodes["Principled BSDF"]
    p.inputs["Alpha"].default_value = 0.6
    for n in ("print", "bezel"):
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.07 if n == "print" else 0.16
    m["deep"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.05
    m["smoke"].blend_method = "BLEND"
    for n, c in pet2001_art.SWATCH.items():
        m[n] = pl.material(n, c, 0.5)
    return m


def build(a, arts):
    m = materials(a)
    top = case.cover(m, [(-187.1, -56.9, 18.9, 167.4), (-35.6, 119.1, 63.4, 135.4), (136.4, 193.6, 63.7, 135.4)])
    knuckles, leaf = case.hinge(m)
    lid = [top, *case.cover_trim(m), *leaf, case.strip(m, arts)]
    base = case.pan(m)
    rear.openings(base)
    system = [base, *knuckles, case.lug(m, -1), case.lug(m, 1), *case.feet(m), *rear.tongues(m), *rear.fuse(m, arts), *rear.switch(m)]
    y = rear.REAR + 0.15
    system += [rear.label(m, arts, "rating", 51, 32, 2.4, (-90.6, y, 49.8), 0.6),
               rear.label(m, arts, "fusewarn", 56.5, 25, 1.6, (-144.6, y, 50.4), -0.6)]  # fmt: skip
    for x in (-163.5, 162.5):  # painted heads of the hinge rivets
        system.append(rear.lathe("head", [(3.2, y - 0.2), (2.9, y + 0.5), (1.6, y + 1.1)], x, 126.6, m["pan"], 14))
    for w, h, n, v in ((50, 53, "perf1", 379), (50, 200, "perf2", 216)):
        turned = n == "perf2"
        system.append(geo.decal("p", h if turned else w, w if turned else h, (-68, v, -0.1),
                                (0, 1, 0) if turned else (-1, 0, 0), (1, 0, 0) if turned else (0, 1, 0), m["plate"], arts[n][0]))  # fmt: skip
    for x, v in ((-179.6, 345), (-179.6, 415.6), (-92.5, 345.7), (-92.5, 415.8), (-55, 445), (-54, 110), (178.5, 444), (178.5, 266), (179, 111)):
        system.append(geo.cylinder("bolt", 3.6, -1.8, 0.2, "z", m["steel"], (x, v), 8, 0.4))
    rod = geo.tube("prop", [(-190, 70, 40), (-191, 74, 37), (-191, 220, 26), (-191, 380, 14), (-190, 386, 14)], 2.4, m["ivory"], 8, 3)
    system.append(rod)
    deck = [case.deck(o) for o in [*dk.keyboard(m, arts), *dk.cassette(m, arts)]]
    mon = [*case.cabinet(m), *case.bezel(m)]
    glass, edge = geo.crt_face(188, 139, case.GLASS["radius"], case.GLASS["apex"], case.GLASS["cz"], (156, 106), m["screen"], m["tube"], 12, corner=0)
    mon += [geo.prism("fill_tube", geo.rrect(200, 150, 14, 3, 0, 280), "y", case.MF + 29, case.MF + 30, m["void"])]
    back = case.rear_panel(m, arts)
    grommet, wire = rear.cord(m)
    system += grommet[:1]
    cables = [grommet[1], *wire]
    sets = (lid, system, deck, mon, back, cables, [glass, edge])
    for s in sets:
        case.desk(s)
        if s is not cables:
            solid, sw = [o for o in s if o not in (glass, edge)], {k: tuple(v) for k, v in arts["swatch"].items()}
            inner = ("void", "dark", "pcb", "gold")  # what lies in the shade behind openings must not shine
            commodore.swatch(solid, {k: v for k, v in sw.items() if k in inner}, m["deep"])
            commodore.swatch(solid, {k: v for k, v in sw.items() if k not in inner}, m["plate"])

    def far():
        """Low silhouette: pan, wedge, monitor, deck parts and cord."""
        mat = m["paint"]
        out = [geo.prism("f", [(8, 42), (28.5, 0), (470.2, 0), (470.2, 134), (300, 100)], "x", -197.4, 197.4, mat)]
        prof = [case.LB, case.LT, case.K, case.TOP, case.R, (476.5, 57.2), (469.0, 49.7)]
        prof = [(min(y, 470.0), z) for y, z in prof]
        out.append(case.wedge("f", prof[::-1], 0, mat))
        out.append(geo.box("f", (395, 6.4, 20), (0, 473.2, 136), mat, 0))
        for s in (-1, 1):
            out.append(geo.prism("f", [(s * case.lean(z), z) for z in (57.2, 156)] + [(s * 176, 156), (s * 190, 57.2)], "y", 470, 476.4, mat))
        L = [case.trap(t, d, r, 1, y) for t, d, r, y in ((1, 0, 3, case.MR), (0, 0, 3, case.MF), (0, 4.6, 3, case.MF), (0, 4.6, 3, case.MF + 2))]
        out += [geo.loft("f", L, mat, True, False), case.far_mask(mat)]
        out.append(geo.box("f", (230, 129, 26), (0, 300.5, 158), mat, 0))
        c = geo.loft("f", [[(-187, -v, -1), (-57, -v, -1), (-59, -v, h), (-185, -v, h)] for v, h in ((19, 1.2), (108, 14.5), (166, 12), (167, 5))], mat)
        out.append(case.deck(c))
        for f, _ in ((dk.MAIN, 11), (dk.PAD, 4)):
            out.append(case.deck(geo.box("f", (f[1] - f[0], f[3] - f[2], 6.5), ((f[0] + f[1]) / 2, -(f[2] + f[3]) / 2, -1), mat, 0)))
        for x in (-146, 146):
            for v in (104, 420):
                out.append(geo.cylinder("f", 13, -13, 1, "z", mat, (x, v), 8))
        out.append(geo.tube("f", [(-116, 474, 25), (-112, 508, -4), (-82, 556, -9), (-20, 584, -9), (40, 610, -9), (98, 563, -9), (40, 515, -9), (-18, 555, -9), (40, 611, -3), (-40, 612, 4)], 3.6, mat, 5, 2))
        return case.desk(out)

    # build.py finds the border of the tube in `groups` (near and far); only the case that opens has it on its panel
    opens = "--case" in sys.argv
    if opens:
        geo.one_surface([glass, edge])
    turn = {"pivot": HINGE, "axis": (1, 0, 0), "deg": -OPEN, "order": 1}
    r = math.radians(OPEN)
    kit = {
        "groups": {"system": system, "deck": [], "monitor": [] if opens else [edge], "cables": cables},
        "glass": glass, "ground": paint(m["paint"]), "far": far, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "deck": (1024, 1024), "monitor": (1024, 1024)},
        "planar": {"deck": ("key",)},
        "panels": {
            "panel_cover": {"of": "system", "parts": lid, **turn},
            "panel_deck": {"of": "deck", "parts": deck, **turn},
            "panel_monitor": {"of": "monitor", "parts": [*mon, edge] if opens else mon, **turn},
            "panel_monback": {"of": "monitor", "parts": back, **turn, "move": (0, 140 * math.cos(r), -140 * math.sin(r))},
        },
        "bays": {
            "system": ((-180, 40 + case.Y0, 3 + case.FEET), (180, 415 + case.Y0, 34 + case.FEET)),
            "rear": ((-180, 215 + case.Y0, 3 + case.FEET), (150, 415 + case.Y0, 128 + case.FEET)),
            "monitor": ((-100, 255 + case.Y0, 186 + case.FEET), (100, 425 + case.Y0, 335 + case.FEET)),
        },
    }  # fmt: skip
    if opens:  # the picture belongs to a panel too: let it ride with the monitor
        glass.data.transform(Matrix.Translation(-Vector(HINGE)))
        glass.location = HINGE
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, float(-OPEN)
        glass["axis"], glass["move"] = panels.gl(turn["axis"]), panels.gl((0, 0, 0))
    return kit
