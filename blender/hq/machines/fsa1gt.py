"""Panasonic FS-A1GT, MSX turbo R (Japan, 1992), for the station msxturbor. It stands before a Fidelity 14 inch colour
television (tv_fidelity14.py): a British set that takes the place of a Japanese monitor, not one sold with it. All
sizes and their sources, part by part: fsa1gt.sources.md.

SCALED     418 W x 292 D x 87 H mm, from photos through one camera fit, set by a key pitch of 19.05 mm.

How the case comes apart (group "system"; a video of a real one being opened shows it, five screws underneath):
  panel_top   the upper moulding in one piece: deck with the block round PAUSE, dark front strip with its switches,
              hump, comb and lid. It lifts off as an empty frame, 120 mm.
  panel_slot  flap of the upper cartridge slot: hinged at its rear edge to the upper moulding: swings up and rises with it.
The keys on their black plate, the power switch, the socket panel, the collar of the rear slot and the drive's shutter
stay on the lower half. The room for the boards, the drive and the power supply is bay "system".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import fsa1gt_art as prints
from machines import fsa1gt_case as case
from machines import fsa1gt_keys as keyset
from machines import fsa1gt_live as live
from machines import fsa1gt_mouse as mouse
from machines import fsa1gt_ports as ports
from machines import paint, place
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV = (0, -250, 0), (0, 40, 0)
AT_MOUSE, YAW = (334, -268, 0), 5


def art(a):
    return prints.artwork(a, tvprints.pictures(), tvprints.SWATCH)


def materials(a):
    g = {"grain": a}
    decals, legends = f"{a}/fsa1gt_decals.png", f"{a}/fsa1gt_keys.png"
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#81878c", 0.56, normal=0.16, **g),
        "strip": pl.material("strip", "#26272c", 0.42, normal=0.03, **g),
        "mouse": pl.material("mouse", "#434c51", 0.42, normal=0.12, **g),
        "base": pl.material("base", "#5f6468", 0.6, normal=0.16, **g),
        "window": pl.material("window", "#ffffff", 0.14, tex=decals),
        "keyw": pl.material("keyw", "#d8d2bd", 0.55, tex=legends),
        "keyg": pl.material("keyg", "#a5a8a9", 0.55, tex=legends),
        "stepg": pl.material("stepg", "#a5a8a9", 0.55, tex=legends),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }  # fmt: skip


def far_box(m):
    k = m["case"]
    a = []  # the hump falls away at both ends: its section is lofted through them, or the bake misses the dark strip there
    prof = ((66, 8, 0), (88, 51, 0), (95, 82, 12.4), (102, 86, 12.4), (123, 82, 7.4), (131, 76, 4.5), (140, 65, 0), (206, 65, 0), (207, 8, 0))
    a.append(geo.loft("f", [[(x, y, z - drop * case.fall(x)) for y, z, drop in prof] for x in (-206, -193, -180, -165, 165, 180, 193, 206)], k))
    a.append(geo.loft("f", [geo.xy(geo.rrect(401, 152, (20, 0.2, 0.2, 20), 2, 0, -5.5), z) for z in (4, lambda x, y: case.deck_z(y))], k))
    u, (x, y) = prints.U, prints.KEY0
    px, py = x + prints.PAD_AT[0] * u, y + prints.PAD_AT[1] * u
    rows = [(x, y, 15 * u, u), (x, y + u, 15 * u, u), (x, y + 2 * u, 15 * u, u), (x, y + 3 * u, 15 * u, u), (x + 2.25 * u, y + 4 * u, 12.75 * u, u)]
    rows += [(px, py + i * u, 4 * u, u) for i in range(4)] + [(110, 21, 72, 25), (133, 11, 26, 46)]
    rows += [(prints.FN_X[i], -72.4, prints.FN_X[j] + prints.FN_W - prints.FN_X[i], 13.2) for i, j in ((0, 4), (5, 6), (7, 9))]
    for i, (x, y, w, h) in enumerate(rows):  # one block a row: the bake prints the keys on it
        q = [(x + 1, -(y + 1)), (x + w - 1, -(y + 1)), (x + w - 1, -(y + h - 1)), (x + 1, -(y + h - 1))]
        z = 8.6 if i < 9 else 5.0
        a += case.on_deck([geo.loft("f", [geo.xy(q, 0), geo.xy(q, z)], k, False)])
    return a


def build(a, arts):
    m = materials(a)
    top = [*case.deck(m), *case.deck_marks(m, arts), *case.hump(m), *case.strip(m, arts), *case.rear(m), *case.lid_marks(m, arts), *case.flank_marks(m, arts), *live.shaft(m)]
    base = [*case.lower(m, arts), *ports.rear(m, arts), *ports.sides(m, arts)]
    slot = case.door(m)
    keys = keyset.keys(m, arts)
    for g in (top, base, slot, keys):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    hand = place(mouse.mouse(m, arts), AT_MOUSE, YAW)
    wires = [*ports.cables(m, AT_PC, AT_TV), *mouse.lead(m, (AT_PC[0] + case.HALF + 0.4, AT_PC[1] + case.JOY[0], 16.4), AT_MOUSE, YAW)]
    for g in (top, base, slot, screen, wires, hand):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(far_box(m), AT_PC), *place(tv.far(m), AT_TV), *place(mouse.far(m), AT_MOUSE, YAW)]

    x, y, z = AT_PC
    return {
        "controls": live.controls(top, base, slot, AT_PC) | tv.programme_lamp(screen, AT_TV),
        "groups": {"system": base, "keys": keys, "monitor": screen, "mouse": hand, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "mouse": (512, 512)},
        "planar": {"keys": ("keyw", "keyg")},
        "panels": {
            "panel_slot": {"of": "system", "parts": slot, "pivot": (x, y + 181.6, z + 64.6), "axis": (1, 0, 0), "deg": -92, "move": (0, 0, 120), "order": 1},
            "panel_top": {"of": "system", "parts": top, "pivot": (x, y + 60, z + 10), "move": (0, 0, 120), "order": 1},
        },
        "bays": {"system": ((x - 180, y + 100, z + 11), (x + 180, y + 180, z + 45))},
    }


from machines.fsa1gt_open import open_art, open_kit  # noqa: E402,F401
