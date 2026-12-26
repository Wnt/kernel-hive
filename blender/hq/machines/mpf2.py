"""Multitech Microprofessor II (MPF-II, 1982) for the station mpf2: the computer, its full-size keyboard FSK-MPF plugged into
the left side, its power supply PS-00A, and a Fidelity 14 inch television (tv_fidelity14.py) on the aerial lead.
All sizes and their sources, part by part: mpf2.sources.md.

MEASURED   computer 185 wide at the seam, 250 deep, 32 high (maker's brochure); keyboard 286 wide.
SCALED     computer 177.6 wide at the top face, keyboard 126 deep, supply 90 x 130 x 55 mm.
SCALED     rear plate, left side and underside, from straight photos of two other units.
ESTIMATE   how far the vents underneath reach outwards, the fourth screw, all lead routes.

How the case comes apart (group "system"):
  panel_top    the upper half, with the slots, the lamp's dome and the prints; screws from below, then straight up, 90 mm.
  panel_keys   key plate and keys (group "keys"): they hang in the upper half and rise with it.
  panel_front  the smoked front panel, out of its groove in the lower half: up, 60 mm, after the lid.
  panel_rear   the rear plate with its prints and the sockets standing in it: up, 60 mm, after the lid.
The room for the main board is bay "system". The board itself, the modulator and the darkness behind the openings are fill_ parts.
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import mpf2_art as prints
from machines import mpf2_case as case
from machines import mpf2_desk as desk
from machines import mpf2_live as live
from machines import paint, place
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints
from machines.mpf2_open import open_art, open_kit  # noqa: F401

AT_TV, AT_PC, AT_KB, AT_PSU = (0, 0, 0), (22, -350, 0), (-10, -488, 0), (186, -312, 0)

# the picture file ends at the first row and column of dots; on a PAL set these lie well inside the glass
RASTER = (252.0, 189.0)


def art(a):
    return prints.artwork(a, tvprints.pictures(), tvprints.SWATCH)


def materials(a):
    g = {"grain": a}
    decals = f"{a}/mpf2_decals.png"
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#c3bfaa", 0.52, normal=0.16, **g),
        "gloss": pl.material("gloss", "#17171b", 0.2),
        "keyplate": pl.material("keyplate", "#3b3c45", 0.5, normal=0.1, **g),
        "brown": pl.material("brown", "#625546", 0.55, normal=0.2, **g),
        "paint": pl.material("paint", "#c9c4b0", 0.45, normal=0.08, **g),
        "endblack": pl.material("endblack", "#232220", 0.4),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }  # fmt: skip


def build(a, arts):
    m = materials(a)
    top, base = case.halves(m, arts)
    keys, front, rear, base = case.keys(m, arts), case.front(m, arts), case.rear(m, arts), base + case.left(m, arts)
    fills = [o for o in rear if o.name.startswith("fill_")]
    rear = [o for o in rear if o not in fills]
    base += fills
    for g in (top, base, keys, front, rear):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts, raster=RASTER)  # the MPF-II leaves a border round its picture
    place([*screen, glass], AT_TV)
    kb, kbkeys = desk.keyboard(m, arts)
    kbd = place(kb + kbkeys, AT_KB)
    psu = place(desk.supply(m, arts), AT_PSU)
    wires = desk.cables(m, arts, AT_PC, AT_TV, AT_KB, AT_PSU)
    for g in (top, base, keys, front, rear, screen, kbd, psu, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(case.far(m), AT_PC), *place(tv.far(m), AT_TV), *place(desk.far_keyboard(m), AT_KB), *place(desk.far_supply(m), AT_PSU)]

    x, y, z = AT_PC
    mid = (x, y + 125, z + case.SEAM)
    return {
        "controls": live.controls(top, psu) | tv.programme_lamp(screen, AT_TV),
        "groups": {"system": base, "keys": [], "keyboard": kbd, "monitor": screen, "psu": psu, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (1024, 1024), "keyboard": (2048, 1024), "monitor": (1024, 1024), "psu": (512, 512)},
        "panels": {
            "panel_top": {"of": "system", "parts": top, "pivot": mid, "move": (0, 0, 90), "order": 1},
            "panel_keys": {"of": "keys", "parts": keys, "pivot": mid, "move": (0, 0, 90), "order": 1},
            "panel_front": {"of": "system", "parts": front, "pivot": (x, y + case.FRONT_AT, z), "move": (0, 0, 60), "order": 2},
            "panel_rear": {"of": "system", "parts": rear, "pivot": (x, y + case.REAR_AT, z), "move": (0, 0, 60), "order": 2},
        },
        "bays": {"system": ((x - 70, y + 11, z + 4.6), (x + 78, y + 226, z + 26.4))},
    }


__all__ = ["art", "build", "geo"]
