"""Sinclair QL (1984, British version) for the station sinclairql, with the QL monitor, its power supply, a
Microdrive cartridge and the leads. All sizes and their sources, part by part: ql.sources.md.

PUBLISHED  computer 472 W x 138 D x 46 H mm with its feet.

How the case comes apart (group "system"):
  panel_expansion  the plate over the expansion slot in the left end: slides out to the left, 60 mm.
  panel_top        the upper half with the drive housing, ribbed end and rear lettering. Eight screws underneath and
                   four more in the flange, then straight up, 90 mm.
  panel_keys       the keyboard on its plate (group "keys"): it hangs in the upper half and rises with it.
The sockets, the drives and the reset button stay with the lower half. The room for the board is bay "system"; the
drives' own place, right of x = 325, is not in it.
"""

import geo
import pipeline as pl
from commodore import paint as paint_faces
from commodore import swatch
from machines import paint, place
from machines import ql_art as prints
from machines import ql_case as case
from machines import ql_monitor as mon
from machines import ql_ports as ports

AT_PC, AT_MON, AT_PSU, AT_CART = (-236, -330, 2.5), (0, -118, 0), (318, -40, 0), (292, -262, 0)
SHINY, DEAD = ("steel", "led", "amber"), ("void",)


def art(a):
    return prints.artwork(a)


def materials(a):
    g = {"grain": a}
    decals = f"{a}/ql_decals.png"
    m = {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | {
        "case": pl.material("case", "#1d1e20", 0.55, normal=0.3, **g),
        "gloss": pl.material("gloss", "#0e0e10", 0.28),
        "key": pl.material("key", "#ffffff", 0.36, tex=f"{a}/ql_keys.png"),
        "skirt": pl.material("skirt", "#191a1c", 0.6),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=decals),
        "shiny": pl.material("shiny", "#ffffff", 0.3, tex=decals),
        "dead": pl.material("dead", "#ffffff", 1.0, tex=decals),
        "screen": pl.material("screen", "#161a1b", 0.12),
        "tube": pl.material("tube", "#20272a", 0.12),
    }
    m["dead"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.05
    # the desk would shade the underside to black, and it is there to be looked at with the machine turned over
    m["under"] = m["case"].copy()
    m["under"].name = "under"
    m["under"]["noao"] = True
    return m


def slabs():
    """Key blocks of the far version, in key pitches: x from, x to, row from, row to."""
    ks = [(x, x + w, r) for _, x, r, w in prints.keys()]
    f, main = [q for q in ks if q[1] <= 0], [q for q in ks if q[1] > 0]
    span = lambda s, r0, r1: (min(q[0] for q in s if r0 <= q[2] < r1), max(q[1] for q in s if r0 <= q[2] < r1), r0, r1)  # noqa: E731
    return span(f, 0, 5), span(main, 0, 1), span(main, 1, 5)


def far_box(m):
    c, k = m["case"], case
    b = lambda *q: k.bx(*q, c, 0, "f")  # noqa: E731
    out = [b(0, k.HX0 + 1, 0, 138, 21, k.DECK), b(k.HX0, k.DX1, 0, 138, 21, k.LEDGE), b(k.HX0, k.DX1, k.HY1, 138, 21, k.DECK), b(k.HX0, k.W, 13.5, 127.2, 21, k.ROOF)]
    x0, x1, y0, y1 = k.BASE
    lp = lambda i, z: geo.xy([(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)], z)  # noqa: E731
    out.append(geo.loft("f", [lp(1.6, 0), lp(0, 21.5)], c))
    # three slabs under the baked keytops: the function keys, the top row, the other four rows
    for kx0, kx1, r0, r1 in slabs():
        q = lambda i, z, e=(kx0, kx1, r0, r1): geo.xy([(k.KX + e[0] * k.P + i, k.KY - e[3] * k.P + i), (k.KX + e[1] * k.P - i, k.KY - e[3] * k.P + i), (k.KX + e[1] * k.P - i, k.KY - e[2] * k.P - i), (k.KX + e[0] * k.P + i, k.KY - e[2] * k.P - i)], z)  # noqa: E731
        out.append(geo.loft("f", [q(0.4, k.DECK - 0.2), q(1.6, 41.8)], c, False))
    return out


def far_small(m):
    c = m["case"]
    psu = [ports.bx(-56, 56, -42, 42, 0, 60, c, 0, "f"), ports.bx(-17, 18, -44.4, 44.4, 0.5, 62, c, 0, "f")]
    return [*place(psu, AT_PSU), *place([ports.bx(-17, 17, 0, 44, 0.6, 6.4, c, 0, "f")], AT_CART, 14)]


def build(a, arts):
    m = materials(a)
    top = [*case.upper(m, arts), *case.drives(m)]  # what shows in the slots hangs in the housing
    base = [*case.lower(m, arts), *ports.sockets(m, arts), *case.fills(m)]
    low = base[0]
    keys, cover = case.keyboard(m, arts), case.expansion_cover(m)
    for g in (top, base, keys, cover):
        place(g, AT_PC)
    screen, glass, ends = mon.monitor(m, arts)
    place([*screen, glass], AT_MON)
    psu = place(ports.supply(m, arts), AT_PSU) + place(ports.cartridge(m, arts), AT_CART, 14)
    ends = [tuple(p + q for p, q in zip(e, AT_MON, strict=True)) for e in ends]
    wires = ports.cables(m, AT_PC, AT_PSU, ends)
    uv = arts["swatch"]
    for g in (top, base, keys, screen, psu, wires):
        swatch(g, {n: v for n, v in uv.items() if n not in SHINY + DEAD}, m["plate"])
        swatch(g, {n: uv[n] for n in SHINY}, m["shiny"])
        swatch(g, {n: uv[n] for n in DEAD}, m["dead"])
    paint_faces(low, m["under"], lambda f: f.center.z < 4.2 and f.normal.z < -0.25)

    def far():
        return [*place(far_box(m), AT_PC), *place(mon.far(m), AT_MON), *far_small(m)]

    x, y, z = AT_PC
    c = (x + 236, y + 69, z + 21)
    return {
        "groups": {"system": base, "keys": [], "monitor": screen, "psu": psu, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "psu": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_expansion": {"of": "system", "parts": cover, "pivot": (x + 13, y + 65, z + 11), "move": (-60, 0, 0), "order": 1},
            "panel_top": {"of": "system", "parts": top, "pivot": c, "move": (0, 0, 90), "order": 2},
            "panel_keys": {"of": "keys", "parts": keys, "pivot": c, "move": (0, 0, 90), "order": 2},
        },
        "bays": {"system": ((x + 20, y + 18, z + 3), (x + 325, y + 115, z + 30))},
    }
