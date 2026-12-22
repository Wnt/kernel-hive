"""MGT SAM Coupé (1989, 512K, two disk drives) for the station samcoupe, with its power supply and TV modulator, on a
Fidelity 14 inch colour television (tv_fidelity14.py). All sizes and their sources, part by part: sam.sources.md.

MEASURED   computer 438 W x 260 D x 81 H mm.
Connection: the supply has a lead with a 6-pin DIN plug for POWER. It brings 5 V and 12 V, and takes picture and sound
back to the modulator inside the supply; from there an aerial lead goes to the television.

How the case comes apart (group "system"):
  panel_drive_left, panel_drive_right   the two disk drives with their fronts: four screws each in the dimples
              underneath, then forward (-y), 60 mm.
  panel_top   the white top with wedge, ledge, flanks, feet and the blank cover: six screws underneath, then straight
              up, 110 mm.
  panel_keyboard   the keys on their black plate (group "keys"): held in the top, they rise with it.
The black steel tray with all the sockets stays. The room for the main board is bay "system".
"""

import functools

import geo
import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines import sam_art as prints
from machines import sam_case as case
from machines import sam_ports as ports
from machines import sam_psu as psu
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV, AT_PSU = (0, -330, 0), (0, 10, 0), (-265, 40, 0)


def art(a):
    return prints.artwork(a, tvprints.pictures())


def materials(a):
    g = {"grain": a}
    decals = f"{a}/sam_decals.png"
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#d9d6cd", 0.55, normal=0.2, **g),
        "psu": pl.material("psu", "#c6c9c6", 0.55, normal=0.3, **g),
        "tray": pl.material("tray", "#18181b", 0.5, normal=0.12, **g),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/sam_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }


def far_box(m):
    k, c = m["case"], case
    out = [geo.box("f", (2 * c.HW, c.D, c.TOP - c.LOW), (0, c.D / 2, c.LOW), k, 0)]
    x0, y0, z0 = c.EDGE
    x1, y1, z1 = c.CREST
    x2, y2 = c.FOOT
    out.append(geo.hull("f", [(-x0, y0, 38), (x0, y0, 38), (x2, y2, 38), (-x2, y2, 38)], [(-x0, y0, z0), (x0, y0, z0), (x1, y1, z1), (-x1, y1, z1)], k))
    out.append(c.on_slope(geo.box("f", (2 * c.KX - 4, c.S1 - c.S0 - 5, 9.5), (0, (c.S0 + c.S1) / 2 - 1, -2.5), k, 0)))
    for s in (-1, 1):
        for y in (39.8, 213.2):  # half round feet with a dome
            def ring(r, z, s=s, y=y):
                return [(s * (c.HW - 0.5 + u * r), y + s * v * r, z) for u, v in ((0, -1), (0.71, -0.71), (1, 0), (0.71, 0.71), (0, 1))]

            out.append(geo.hull("f", ring(12.9, 0), ring(12.9, 9), k))
            out.append(geo.hull("f", ring(12.9, 9), ring(7.5, 15), k))
    return out


def build(a, arts):
    m = materials(a)
    base = [*case.tray(m, ports.openings()), *ports.rear(m, arts), *ports.under(m, arts)]
    top = [case.deck(m), case.wedge(m), case.frame(m), case.middle(m), *case.feet(m), *case.marks(m, arts)]
    left = place(case.drive(m), (-case.STRIP_X, 0, case.LOW + 0.3))
    right = place(case.drive(m), (case.JOINT + 0.25, 0, case.LOW + 0.3))
    keys = [case.caps(m, arts), case.bed(m)]
    for g in (base, top, left, right, keys):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    supply = place(psu.supply(m, arts), AT_PSU)
    wires = psu.cables(m, AT_PC, AT_TV, AT_PSU)
    for g in (base, top, left, right, keys, screen, supply, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        pl.bake_far = functools.partial(pl.bake_far, size=2048)  # so that FIDELITY and SAM coupé stay legible
        return [*place(far_box(m), AT_PC), *place(tv.far(m), AT_TV), *place(psu.far(m), AT_PSU)]

    x, y, z = AT_PC
    up = {"pivot": (x, y + 130, z + 38), "move": (0, 0, 110), "order": 2}
    out = {"of": "system", "move": (0, -60, 0), "order": 1}
    return {
        "groups": {"system": base, "keys": [], "monitor": screen, "psu": supply, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "psu": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_drive_left": {**out, "parts": left, "pivot": (x - 136, y, z + 23)},
            "panel_drive_right": {**out, "parts": right, "pivot": (x + 136, y, z + 23)},
            "panel_top": {**up, "of": "system", "parts": top},
            "panel_keyboard": {**up, "of": "keys", "parts": keys},
        },
        "bays": {"system": ((x - 205, y + 24, z + 11.5), (x + 205, y + 240, z + 34))},
    }
