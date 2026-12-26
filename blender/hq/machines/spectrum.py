"""Sinclair ZX Spectrum 48K (1982, rubber keys) for the station zxspectrum, on a Fidelity 14 inch colour television
(tv_fidelity14.py), with its UK 1400 power supply, aerial lead and mains leads. All sizes and their sources, part by
part: spectrum.sources.md.

MEASURED   computer 233 W x 144 D x 30 H mm.

How the case comes apart (group "system"):
  panel_top   the upper half, with the metal faceplate, the marks and (in the real machine) the rubber keys. Five
              screws underneath, then straight up, 90 mm.
  panel_keys  the rubber keys on their mat (group "keys"): they lie in the upper half and rise with it.
The sockets stay with the lower half. The room for the main board is bay "system".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines import spectrum_art as prints
from machines import spectrum_case as case
from machines import spectrum_ports as ports
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

AT_PC, AT_TV, AT_PSU = (0, -290, 1.9), (0, -48, 0), (238, 10, 0)


def art(a):
    return prints.artwork(a, tvprints.pictures())


def materials(a):
    g = {"grain": a}
    decals = f"{a}/spectrum_decals.png"
    return {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": tv.finer(pl.material("case", "#1b1b1d", 0.6, normal=0.3, **g), 1.8),
        "gloss": pl.material("gloss", "#161618", 0.3),
        "face": pl.material("face", "#ffffff", 0.42, tex=f"{a}/spectrum_plate.png"),
        "key": pl.material("key", "#ffffff", 0.62, tex=f"{a}/spectrum_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }


def far_box(m):
    k = m["case"]
    up = [case.section(lambda z, y=y: y, case.top(y) + e, r, 0.05, low=7.2, n=2) for y, r, e in ((0, 7, -1), (2, 7, 0.5), (case.FOOT, 7, 0.5), (case.CREST, 6.5, 0), (case.D, 6.5, 0))]
    out = [geo.loft("f", up, k), geo.box("f", (222, 138, 9), (0, 75, 0), k, 0)]
    for _, x, y, w in prints.keys():
        z = case.top(y)
        b = geo.loft("f", [geo.xy([(x + u * (w - i) / 2, y + v * (prints.KH - i) / 2) for u, v in ((1, -1), (1, 1), (-1, 1), (-1, -1))], q) for i, q in ((0, z), (2, z + 5.2))], k, False)
        out.append(b)
    return out


def far_psu(m):
    return [geo.loft("f", [geo.xy(geo.rrect(ports.PW - i, ports.PD - i, 4, 1), z) for i, z in ((0, 1), (1, 16), (6, ports.PH))], m["case"])]


def bake_far(highs, far, art_dir):
    """The red print over the sockets and the resistors behind the edge slot would leave red specks on the rear."""

    def red(c, name):
        x, y, z = c.x - AT_PC[0], c.y - AT_PC[1], c.z - AT_PC[2]
        if not name.startswith(("decal", "plate")) or abs(x) > 117:
            return False
        return (143.7 < y < 146 and 18 < z < 30) or (10 < x < 74 and 135 < y < 138 and 7.4 < z < 10)

    return tv.bake_far(highs, far, art_dir, drop=red)


def build(a, arts):
    m = materials(a)
    top = [case.upper(m), case.faceplate(m), *case.marks(m, arts)]
    base = [*case.lower(m), *ports.rear(m, arts), *ports.underside(m, arts)]
    # the print over the sockets sits on the upper half
    print_ = [o for o in base if o.name.startswith(("d_9V", "d_MIC", "d_EAR", "d_TV"))]
    base = [o for o in base if o not in print_]
    top += print_
    keys = case.rubber(m, arts)
    for g in (top, base, keys):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    psu = place(ports.supply(m, arts), AT_PSU)
    wires = ports.cables(m, AT_PC, AT_TV, AT_PSU)
    for g in (top, base, keys, screen, psu, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        pl.bake_far = bake_far
        return [*place(far_box(m), AT_PC), *place(tv.far(m), AT_TV), *place(far_psu(m), AT_PSU)]

    x, y, z = AT_PC
    return {
        "groups": {"system": base, "keys": [], "monitor": screen, "psu": psu, "cables": wires},
        "glass": glass,
        "controls": tv.programme_lamp(screen, AT_TV),
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "psu": (512, 512)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_top": {"of": "system", "parts": top, "pivot": (x, y + 72, z + 12), "move": (0, 0, 90), "order": 1},
            "panel_keys": {"of": "keys", "parts": keys, "pivot": (x, y + 72, z + 12), "move": (0, 0, 90), "order": 1},
        },
        "bays": {"system": ((x - 105, y + 12, z + 4.4), (x + 105, y + 126, z + 18))},
    }


from machines.spectrum_open import open_art, open_kit  # noqa: E402, F401
