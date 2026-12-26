"""Spectravideo SVI-728 (1984, MSX) for the station svi728, with its power supply, the aerial switch box from its
carton and a Fidelity 14 inch colour television (tv_fidelity14.py). All sizes and their sources: svi728.sources.md.

Marks that depend on the unit follow the one in the source table; other units differ in the socket colours.

MEASURED   computer 405 W x 215 D x 72 H mm (specifications printed on the carton).
SCALED     everything else on it, from photos solved together with that size.

How the case comes apart (group "system"):
  panel_top   the upper half with the hump, the marks and the keyboard. Six screws underneath (three along the
              front, three deep holes at the rear), then straight up, 110 mm.
  panel_keys  the keyboard (group "keys"): it is fixed in the upper half and rises with it.
The connectors stay with the lower half. The room for the main board is bay "system".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines import svi728_art as prints
from machines import svi728_case as case
from machines import svi728_live as live
from machines import svi728_ports as ports
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV, AT_PSU, AT_BOX = (0, -330, 2.8), (0, -48, 0), (290, -38, 0), (232, 152, 0)


def art(a):
    return prints.artwork(a, tvprints.pictures(), tvprints.SWATCH)


def unshaded(m):
    """Baked shading would turn thin parts in shallow openings black."""
    m["noao"] = True
    return m


def materials(a):
    g, decals = {"grain": a}, f"{a}/svi728_decals.png"
    return {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#cfcabd", 0.56, normal=0.24, **g),
        "blackcase": pl.material("blackcase", "#1a1a1c", 0.5, normal=0.3, **g),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/svi728_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=decals),
        "steel": pl.material("steel", "#b9bab8", 0.32, 0.85),
        "nickel": pl.material("nickel", "#b4b1a9", 0.3, 0.9),
        "tinbox": pl.material("tinbox", "#8f908b", 0.42, 0.75),
        "gap": pl.material("gap", "#060607", 0.6),
        "slat": unshaded(pl.material("slat", "#c6c1b3", 0.6)),
        "tinplate": unshaded(pl.material("tinplate", "#c9c9c5", 0.36, 0.25)),
        "dim": unshaded(pl.material("dim", "#4d483d", 0.7)),
        "dinface": unshaded(pl.material("dinface", "#5a5a60", 0.5)),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }


def far_box(m):
    k = m["case"]

    def profile(x, i=0.0):
        d = case.deck
        return geo.yz([(18 + i, i), (209 - i, i), (215 - i, 37), (214 - i, case.H - i), (case.CREST + i, case.H - i), (case.KINK, d(140) - i), (18.4, d(18) - i), (i, d(0) - i), (i, 24 + i)], x)

    out = [geo.loft("f", [profile(-202, 1.0), profile(-200), profile(200), profile(202, 1.0)], k)]
    slab = [geo.xy([(x, y) for x, y in ((-180, 19), (180, 19), (180, 131), (-180, 131))], lambda x, y, e=e: case.deck(y) + e) for e in (-1, 1.5)]
    out.append(geo.loft("f", slab, m["key"]))
    lay = pl.layer(out[-1].data, "art").data
    for q in lay:
        q.uv = FLAT
    return out


FLAT = (0.5, 0.002)  # the skirt colour that fills the atlas of the keys


def far_small(m):
    a = [geo.loft("f", [geo.xy(geo.rrect(ports.PW - i, ports.PD - i, 2, 1), z) for i, z in ((0, 1), (0, 63), (4, ports.PH))], m["blackcase"])]
    return a, [geo.box("f", (ports.BW, ports.BD, ports.BH), (0, 0, 0), m["tinbox"], 0)]


def build(a, arts):
    m = materials(a)
    top = [*case.upper(m), *case.plates(m, arts)]
    holes = [(c, m[n]) for c, n in ports.openings()]
    base = [*case.lower(m, holes), *ports.rear(m, arts), *ports.sides(m, arts), *case.underside(m, arts)]
    keys = case.keyboard(m, arts)
    for g in (top, base, keys):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    psu = place(ports.supply(m, arts), AT_PSU) + place(ports.switchbox(m, arts), AT_BOX)
    wires = ports.cables(m, AT_PC, AT_TV, AT_PSU, AT_BOX)
    flat = {n: uv for n, uv in arts["swatch"].items() if n not in ("steel", "nickel")}
    for g in (top, base, keys, screen, psu, wires):
        swatch(g, flat, m["plate"])

    def far():
        # the 0.6 mm parting line is as thin as a texel: a soft tone keeps it from breaking into black dashes
        m["gap"]["flat"] = [c * 0.5 for c in m["case"]["flat"]]
        b, c = far_small(m)
        return [*place(far_box(m), AT_PC), *place(tv.far(m), AT_TV), *place(b, AT_PSU), *place(c, AT_BOX)]

    x, y, z = AT_PC
    return {
        "controls": live.controls(top, keys, AT_PC, case.PANE[3]) | tv.programme_lamp(screen, AT_TV),
        "groups": {"system": base, "keys": [], "monitor": screen, "psu": psu, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "psu": (512, 512)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_top": {"of": "system", "parts": top, "pivot": (x, y + 107, z + 40), "move": (0, 0, 110), "order": 1},
            "panel_keys": {"of": "keys", "parts": keys, "pivot": (x, y + 107, z + 40), "move": (0, 0, 110), "order": 1},
        },
        "bays": {"system": ((x - 178, y + 26, z + 3.4), (x + 178, y + 196, z + 24))},
    }


from machines.svi728_open import open_art, open_kit  # noqa: E402,F401
