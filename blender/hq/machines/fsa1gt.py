"""Panasonic FS-A1GT, MSX turbo R (Japan, 1992), for the station msxturbor. It stands before a Fidelity 14 inch colour
television (tv_fidelity14.py): a British set that takes the place of a Japanese monitor, not one sold with it. All
sizes and their sources, part by part: fsa1gt.sources.md.

SCALED     418 W x 292 D x 87 H mm, from photos through one camera fit, set by a key pitch of 19.05 mm.

How the case comes apart (group "system"; the screws are an ESTIMATE, no photo shows the underside):
  panel_top   the upper mouldings in one piece: deck, dark front strip, hump and rear block. Screws underneath, then
              straight up, 120 mm.
  panel_keys  the keys (group "keys"): they are fixed under the deck and rise with it.
  panel_slot  flap of the upper cartridge slot: hinged at its rear edge, swings up.
Sockets, drive shutter and feet stay with the lower half. The room for the boards is bay "system".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import fsa1gt_art as prints
from machines import fsa1gt_case as case
from machines import fsa1gt_keys as keyset
from machines import fsa1gt_ports as ports
from machines import paint, place
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV = (0, -250, 0), (0, 40, 0)


def art(a):
    return prints.artwork(a, tvprints.pictures(), tvprints.SWATCH)


def materials(a):
    g = {"grain": a}
    decals, legends = f"{a}/fsa1gt_decals.png", f"{a}/fsa1gt_keys.png"
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#81878c", 0.56, normal=0.16, **g),
        "strip": pl.material("strip", "#26272c", 0.42, normal=0.1, **g),
        "base": pl.material("base", "#4b5054", 0.6, normal=0.16, **g),
        "window": pl.material("window", "#ffffff", 0.14, tex=decals),
        "keyw": pl.material("keyw", "#d3d2cc", 0.55, tex=legends),
        "keyg": pl.material("keyg", "#a5a8a9", 0.55, tex=legends),
        "keyd": pl.material("keyd", "#73797f", 0.55, tex=legends),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }  # fmt: skip


def far_box(m):
    k = m["case"]
    prof = [(66, 8), (88, 51), (95, 82), (102, 86), (123, 82), (131, 76), (140, 65), (206, 65), (207, 8)]
    a = [geo.prism("f", prof, "x", -206, 206, k)]
    a.append(geo.loft("f", [geo.xy(geo.rrect(401, 152, (20, 0.2, 0.2, 20), 2, 0, -5.5), z) for z in (4, lambda x, y: case.deck_z(y))], k))
    for _, row, x, y, w, h, _w in prints.keys():
        c = [(x + 1 + u * (w - 2), -(y + 1 + v * (h - 2))) for u, v in ((0, 0), (1, 0), (1, 1), (0, 1))]
        b = geo.loft("f", [geo.xy(c, 0), geo.xy(c, 8.6)], k, False)
        a += case.on_deck([b])
    for x in prints.FN_X:
        a += case.on_deck([geo.loft("f", [geo.xy(geo.rrect(24.6, 12, 0.1, 1, x + 12.7, 66), z) for z in (0, 5)], k, False)])
    return a


def build(a, arts):
    m = materials(a)
    top = [*case.deck(m), *case.deck_marks(m, arts), *case.hump(m), *case.strip(m, arts), *case.rear(m), *case.lid_marks(m, arts)]
    base = [*case.lower(m), *ports.rear(m, arts), *ports.sides(m, arts)]
    held = [o for o in base if o.name.startswith(("swback", "switch", "grip"))]  # the power switch hangs in the flank
    top += held
    base = [o for o in base if o not in held]
    slot = case.door(m)
    keys = keyset.keys(m, arts)
    for g in (top, base, slot, keys):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    wires = ports.cables(m, AT_PC, AT_TV)
    for g in (top, base, slot, screen, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(far_box(m), AT_PC), *place(tv.far(m), AT_TV)]

    x, y, z = AT_PC
    up = {"pivot": (x, y + 60, z + 10), "move": (0, 0, 120), "order": 2}
    return {
        "groups": {"system": base, "keys": [], "monitor": screen, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024)},
        "planar": {"keys": ("keyw", "keyg", "keyd")},
        "panels": {
            "panel_slot": {"of": "system", "parts": slot, "pivot": (x, y + 181.6, z + 64.6), "axis": (1, 0, 0), "deg": 92, "order": 1},
            "panel_top": {"of": "system", "parts": top, **up},
            "panel_keys": {"of": "keys", "parts": keys, **up},
        },
        "bays": {"system": ((x - 180, y + 100, z + 11), (x + 180, y + 180, z + 45))},
    }
