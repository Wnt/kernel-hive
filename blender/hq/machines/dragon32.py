"""Dragon 32 (Dragon Data, 1982) for the station dragon32, on a Fidelity 14 inch colour television (tv_fidelity14.py), with its
external power supply, one joystick, aerial lead and mains leads. All sizes and their sources, part by part: dragon32.sources.md.

MEASURED   computer 324 W x 375 D x 95 H mm (Computer History Museum). SCALED: everything else on it, by one camera fit
           through six photos of the same machine; the fit gives 330.6 W at the seam and a key pitch of 19.05.

How the case comes apart (group "system"):
  panel_top   the upper half with its badge. Four screws in the corners underneath, behind the red seals, then straight
              up, 130 mm. The keyboard stays: it stands in the lower half and shows through the opening.
The sockets, the cartridge bay and the keyboard stay with the lower half. The room for the boards is bay "system".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import dragon32_art as prints
from machines import dragon32_case as case
from machines import dragon32_desk as desk
from machines import dragon32_ports as ports
from machines import paint, place
from machines import tv_fidelity14 as tv
from machines import tv_fidelity14_art as tvprints

try:
    from mathutils import Vector
except ImportError:
    Vector = None

AT_PC, AT_TV, AT_PSU, AT_STICK = (0, -375, 4.0), (0, 92, 0), (262, 40, 0), (-262, -262, 0)


def art(a):
    return prints.artwork(a, tvprints.pictures())


def materials(a):
    g, decals = {"grain": a}, f"{a}/dragon32_decals.png"
    return {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()} | tv.materials(a, decals) | {
        "case": pl.material("case", "#d0c8b2", 0.56, normal=0.22, **g),
        "smooth": pl.material("smooth", "#cec6b0", 0.42),
        "psucase": pl.material("psucase", "#e2dfd3", 0.55, normal=0.2, **g),
        "stickcase": pl.material("stickcase", "#1f2124", 0.6, normal=0.28, **g),
        "key": pl.material("key", "#ffffff", 0.36, tex=f"{a}/dragon32_keys.png"),
        "bar": pl.material("bar", "#26292c", 0.4),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=decals),
        "screen": pl.material("screen", "#1a2420", 0.12),
        "tube": pl.material("tube", "#2b3030", 0.12),
    }  # fmt: skip


def core(m):
    """Black body in place of the boards, so that no light shows through slots and seams."""
    p = [(28, 4), (150, 4), (366, 4), (366, 56), (325, 76), (172, 76), (158, 56), (110, 44), (28, 24)]
    a = geo.prism("fill_core", p, "x", -118, 88, m["void"])
    w = [(24, 32), (165, 57.5), (370, 57.5)]
    side = [geo.prism("fill_seam", [(y, z + h) for y, z in w for h in ()] or [(w[0][0], 24), (w[1][0], 45), (w[2][0], 45), w[2], w[1], w[0]], "x", s * 160.2, s * 160.8, m["void"]) for s in (-1, 1)]
    ends = [geo.box("fill_seam", (320, 0.5, 9), (0, y, z), m["void"], 0) for y, z in ((1.2, 22), (371.2, 47))]
    return [a, *side, *ends]


def far_box(m):
    k = m["case"]
    prof = [(-3.4, 11.5), (163, 31), (375.5, 31), (376.2, 53), (375, 60.2), (328.5, 88), (171.3, 88), (163.5, 77.1), (0, 41.7)]
    out = [geo.loft("f", [[Vector((s * 164.6, y, z)) for y, z in prof] for s in (-1, 1)], k)]
    out.append(geo.box("f", (278.6, 350, 40), (0, 197, 0), k, 0))
    out.append(geo.prism("f", [(151, 31), (155, 3), (269.8, 3), (273.6, 31)], "x", 138, 159.5, k))
    rows = [(-128, 122, 101, 119.6), (-136, 131, 82, 101), (-131, 136, 63, 82), (-131, 117, 43.5, 63), (-84, 68, 25.4, 43)]
    for x0, x1, y0, y1 in rows:
        b = geo.loft("f", [geo.xy(geo.rrect(x1 - x0 - 2 * i, y1 - y0 - 2 * i, 0.1, 1, (x0 + x1) / 2, (y0 + y1) / 2), z) for i, z in ((0, -1), (2.6, 7))], k, False)
        out.append(case.on_panel(b))
    return out


def far_rest(m):
    k = m["case"]
    psu = [geo.loft("f", [geo.xy(geo.rrect(desk.PW - 2 * i, desk.PD - 2 * i, 4, 1), z) for i, z in ((3, 0), (0, 18), (3, 44), (5, desk.PH))], k)]
    st = [geo.box("f", (67, 73, 34), (0, 36.4, 0), k, 0), geo.box("f", (36, 93, 25), (0, -46, 0), k, 0)]
    st.append(geo.move(geo.box("f", (8, 8, 46), (0, 36, 27), k, 0), (0, 0, 0)))
    return [*place(psu, AT_PSU), *place(st, AT_STICK)]


def build(a, arts):
    m = materials(a)
    top = [case.upper(m), *case.on_upper(m, arts)]
    base = [case.lower(m, ports.cutters()), *case.underside(m, arts), *case.posts(m), *ports.left_side(m), *ports.rear_side(m), *ports.cartridge(m), *core(m)]
    keys = case.keyboard(m, arts)
    words = case.labels(m)  # thin ridges: no room for them in the shadow bake
    for g in (top, base, keys, words):
        place(g, AT_PC)
    screen, glass, _ = tv.television(m, arts)
    place([*screen, glass], AT_TV)
    psu = place(desk.supply(m, arts), AT_PSU)
    stick = place(desk.joystick(m, arts), AT_STICK)
    wires = desk.cables(m, AT_PC, AT_TV, AT_PSU, AT_STICK)
    for g in (top, base, keys, screen, psu, stick, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        pl.bake_far = tv.bake_far
        return [*place(far_box(m), AT_PC), *place(tv.far(m), AT_TV), *far_rest(m)]

    x, y, z = AT_PC
    return {
        "groups": {"system": base, "keys": keys, "monitor": screen, "desk": [*psu, *stick], "cables": wires, "words": words},
        "glass": glass,
        "controls": tv.programme_lamp(screen, AT_TV),
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables", "words"),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "desk": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {"panel_top": {"of": "system", "parts": top, "pivot": (x, y + 187, z + 53), "move": (0, 0, 130), "order": 1}},
        "bays": {"system": ((x - 115, y + 132, z + 4), (x + 88, y + 352, z + 50))},
    }  # fmt: skip


from machines.dragon32_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
