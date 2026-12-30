"""Commodore MPS-803 dot matrix printer (1984) in the brown-beige of the Commodore 64, with the tractor unit TU-803 and fan-fold paper.

Origin on the desk under the middle of the footprint, front -Y, millimetres. Measures and what they rest on: layout.py and
sources.md. Case 334 wide, 200 deep, 94 high; 130 high with the tractor unit.

The paper for a live printout is the node `paper`: 241.3 mm wide and 268 mm long along its curve, from the slot over the pin wheels and
down behind the printer. Its first UV set is clean 0..1: u from left to right; in Blender v runs from the slot (0) to the end that
came out first (1), which glTF turns round. spec.json repeats the slot as `paper_out`.
"""

import bits
import geo
import openable
import pipeline as pl
from commodore import din_plug, swatch
from machines import paint
from machines.mps803 import art as mps803_art, case as mps803_case, mech as mps803_mech, tractor as mps803_tractor
from machines.mps803 import layout as lay
from machines.mps803 import open as opened


def art(a):
    return mps803_art.artwork(a, lay)


def open_art(a):
    return opened.open_art(a)


def open_kit(a, arts):
    kit = build(a, arts)
    kit["groups"]["paper"] = [kit.pop("glass")]  # a part like any other here
    return opened.kit(a, arts, openable.closed(kit, "printer", "paper"))


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#b6ada0", 0.56, normal=0.35, **g),
        "knob": pl.material("knob", "#242426", 0.5, normal=0.25, **g),
        "steel": pl.material("steel", "#c4c5c4", 0.3, 0.9),
        "smoke": pl.material("smoke", "#17181b", 0.12),
        "lens": pl.material("lens", "#4e1717", 0.3),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/mps_print.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/mps_decals.png", blend=True),
        "paper": pl.material("paper", "#f4f3ee", 0.85),
        "leaf": pl.material("leaf", "#f1f0ea", 0.85),
        "void": pl.material("void", "#09090a", 0.8),
        "socket": pl.material("socket", "#38393c", 0.5),
        "cable": pl.material("cable", "#2b2e31", 0.5),
    }
    m["smoke"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.62
    m["smoke"].blend_method = "BLEND"
    p = m["leaf"].node_tree.nodes["Principled BSDF"].inputs  # thin paper lets light through: no black gap between two sheets
    p["Emission Color"].default_value, p["Emission Strength"].default_value = (0.9, 0.88, 0.82, 1), 0.13
    return m


def web(k, path, half, col, lift=0.0, flip=False):
    """Sheet of paper along a path of (y, z), seen from one side; `lift` moves it off the path."""
    n = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = ((b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2) ** 0.5
        q = (p[0] - (b[1] - a[1]) / d * lift, p[1] + (b[0] - a[0]) / d * lift)
        n.append(k._add([(-half, *q), (half, *q)]))
    for a, b in zip(n, n[1:], strict=False):
        k.poly([a, b, b + 1, a + 1] if flip else [a, a + 1, b + 1, b], col)


def sheet(m, n=44):
    pts = lay.sheet(n)

    def at(u, v):
        return (u * lay.PAPER, *pts[round((v + 0.5) * n)])

    return geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, n)


def leaves(m):
    """The paper that is not printed on by the hall: the back of the printout, the piece at the platen and the way in."""
    half = lay.PAPER / 2
    back = bits.Kit({"leaf": (0.5, 0.5)})
    web(back, lay.sheet(44), half, "leaf", -0.3, True)
    web(back, lay.web(), half, "leaf")
    k = bits.Kit({"leaf": (0.5, 0.5)})
    web(k, lay.supply(), half, "leaf")
    web(k, lay.supply(), half, "leaf", -0.3, True)
    return [back.make("bits_back", m["leaf"], 60), k.make("bits_leaf", m["leaf"], 60)]


def cables(m):
    """Serial lead to the left, where the C64's drive stands, and the mains lead straight back."""
    y, z = lay.PORTS[3] + 6.4, lay.DINS[2]
    x = lay.DINS[0]
    out = din_plug(m, x, y, z)
    y += 34
    out.append(geo.tube("lead", [(x, y - 1, z), (x - 6, y + 14, 12), (x - 34, y + 31, 4), (x - 90, y + 44, 3.1), (-220, 210, 3.1), (-275, 262, 3.1), (-318, 300, 3.1)], 3.0, m["cable"], 8, 6))
    cx, cz = lay.CORD
    out.append(geo.tube("mains", [(cx, 98, cz), (cx, 118, cz - 1), (cx + 1, 142, 9), (cx + 3, 172, 3.8), (cx + 4, 212, 3.7), (cx + 2, 250, 3.7)], 3.6, m["cable"], 10, 6))
    return out


def build(a, arts):
    m = materials(a)
    case, mech, tu = mps803_case, mps803_mech, mps803_tractor
    lid = case.lid(m, arts)
    lens, key = case.lamp(m), case.key(m, arts)
    doors = {s: tu.holder(m, s) for s in (-1, 1)}
    parts = [
        *case.body(m, arts), *mech.knob(m), *mech.platen(m, arts), *mech.lever(m), *mech.carriage(m, arts), *mech.works(m, arts), *mech.ribbon(m, arts), *mech.guide(m, arts),
        *tu.frame(m), *tu.drive(m, arts), tu.cheek(m, -1), tu.cheek(m, 1), *tu.feeder(m, arts, -1), *tu.feeder(m, arts, 1),
        *lid, lens, key, *doors[-1], *doors[1],
    ]  # fmt: skip
    case.tilted(parts)
    parts += [*case.base(m, arts), *leaves(m)]
    cords = cables(m)
    swatch([o for o in [*parts, *cords] if o is not lens], {n: p for n, p in arts["flat"].items() if n != "knob"}, m["print"])
    ps, pt = tu.pivot()
    edge = lay.SHADE[-1]

    def far():
        return far_shell(m)

    def at(x, s, t):
        return (x, *lay.desk(s, t))

    kx, ks = lay.KEY[:2]
    push = lay.desk(0, -1.0)
    controls = {
        "lamp_power": {"of": "printer", "parts": [lens], "at": at(*lay.LAMP[:2], -0.6), "on": "#ff2436"},
        "button_paper": {"of": "printer", "parts": [key], "at": at(kx, ks, 0), "press": (0, push[0], push[1] - lay.RISE)},
        "lid_top": {"of": "printer", "parts": lid, "at": at(0, edge[0] + 0.9, edge[1] + 0.3), "name": "Top cover",
                    "open": {"axis": (1, 0, 0), "deg": -50, "move": (0, -19 * lay.C, -19 * lay.S), "time": 0.8}},
        **{f"flap_paper_{n}": {"of": "printer", "parts": doors[s], "at": at(0, ps, pt), "name": f"{w} paper holder", "open": {"axis": (1, 0, 0), "deg": -70, "time": 0.3}}
           for s, n, w in ((-1, "l", "Left"), (1, "r", "Right"))},
    }  # fmt: skip
    return {
        "groups": {"printer": parts, "cables": cords}, "glass": sheet(m), "ground": paint(m["case"]), "far": far, "controls": controls,
        "ao_size": {"printer": (2048, 2048), "cables": (512, 512)}, "far_size": 2048, "far_cables": True, "under": 30,
    }  # fmt: skip


def far_shell(m):
    """Plain shell for the far version: base, body, window, tractor unit, the unprinted paper and the two leads."""
    c, w, i = m["case"], lay.SIDE, lay.IN
    low, rim = lay.BAND
    s = mps803_case.slab

    body = [
        s("f", (-w, w), (lay.SEAM, 57), (rim, 0), c, 0), s("f", (-w, w), (57, lay.BACK), (rim, -7), c, 0), s("f", (-w - 0.6, w + 0.6), (lay.FRONT, lay.SEAM), (low, 0), c, 2.5, 1),
        s("f", (-140, 140), (57, lay.ROOF), (-7, 0), c, 0), s("f", (-w, w), (lay.SEAM, lay.REAR), (low, rim), c, 0),
        geo.prism("f", [(lay.SHADE[0][0], -2), *lay.SHADE[1:], (lay.SHADE[-1][0], -2)], "x", -i, i, m["smoke"]),
        geo.prism("f", lay.TROUGH[1:] + [(98, 1), (80, 1)], "x", -126, 126, c),
        geo.cylinder("f", 3.4, -127, 127, "x", m["steel"], lay.SHAFT, 6), geo.cylinder("f", lay.WHEEL, -17, -6, "x", m["knob"], lay.SHAFT, 14),
        geo.cylinder("f", lay.KNOB[3], lay.KNOB[0], lay.KNOB[2], "x", m["knob"], lay.PLATEN[:2], 16),
    ]  # fmt: skip
    for sx in (-1, 1):
        for n in range(6):
            y = lay.FINS[2] + n * 6.48
            body.append(s("f", sorted((sx * 140.2, sx * 164.4)), (y, y + 4.2), (-8, 4.2), c, 0))
        body.append(s("f", sorted((sx * 134.2, sx * 141)), (57, 94), (-8, 0.6), c, 0))
        x0, x1, nose = lay.CHEEK_X
        body.append(geo.loft("f", [[(sx * x0, *p) for p in lay.CHEEK], [(sx * (nose if p[0] < 60 else x1), *p) for p in lay.CHEEK]], c))
        body.append(geo.cylinder("f", lay.WHEEL + 5.6, *sorted((sx * lay.HOLDER[0], sx * lay.HOLDER[1])), "x", m["knob"], (lay.SHAFT[0], lay.SHAFT[1]), 14))
    mps803_case.tilted(body)
    a, b = lay.desk(-90.4, low), lay.desk(93.0, low)
    base = [(-158, -81.5, 1), (158, -81.5, 1), (158, 94.5, 1), (-158, 94.5, 1)], [(-160, *a), (160, *a), (160, *b), (-160, *b)]
    body.append(geo.hull("f", *base, c))
    k = bits.Kit({"leaf": (0.5, 0.5)})
    half = lay.PAPER / 2
    web(k, lay.sheet(14), half, "leaf", -1.6, True)
    web(k, lay.supply(8), half, "leaf")
    body.append(k.make("f", m["leaf"], 60))
    x, y = lay.DINS[0], lay.PORTS[3]
    body.append(geo.cylinder("f", 8.4, y, y + 27, "y", m["cable"], (x, lay.DINS[2]), 8))
    body.append(geo.tube("f", [(x, y + 26, 20), (x - 34, y + 71, 3.5), (-220, 210, 3.1), (-318, 300, 3.1)], 3.0, m["cable"], 4, 3))
    cx, cz = lay.CORD
    body.append(geo.tube("f", [(cx, 92, cz), (cx + 1, 142, 9), (cx + 4, 200, 3.7), (cx + 2, 250, 3.7)], 3.6, m["cable"], 4, 3))
    return body



