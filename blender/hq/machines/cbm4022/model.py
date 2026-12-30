"""Commodore 4022 Tractor Printer (1980), the 80-column dot matrix printer of the 4000 and 8000 series, with its wire paper rest and fan-fold paper.

Origin on the desk under the middle of the footprint, front -Y, millimetres. Case 380 wide, 320 deep, 100 high. Measures and what they
rest on: layout.py and sources.md.

The paper for a live printout is the node `paper`: 241.3 mm wide and 279.4 mm long along its curve, from the slot behind the window over
the wire rest. Its first UV set is clean 0..1: u from left to right; in Blender v runs from the slot (0) to the end that came out first
(1), which glTF turns round. spec.json repeats the slot as `paper_out`.
"""

import math

import bits
import geo
import openable
import pipeline as pl
from commodore import swatch
from machines import paint
from machines.cbm4022 import art as cbm4022_art, case as cbm4022_case, mech as cbm4022_mech
from machines.cbm4022 import layout as lay
from machines.cbm4022 import open as opened
from machines.cbm8032 import kit
from machines.shared.cbm8050 import receptacle
from machines.mps803.model import web


def art(a):
    return cbm4022_art.artwork(a, lay)


def open_art(a):
    return opened.open_art(a)


def open_kit(a, arts):
    kit_ = build(a, arts)
    kit_["groups"]["paper"] = [kit_.pop("glass")]  # a part like any other here
    return opened.kit(a, arts, openable.closed(kit_, "printer", "paper"))


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#d9d5c6", 0.54, normal=0.35, **g),
        "cover": pl.material("cover", "#1d1c1f", 0.5, normal=0.45, **g),
        "knob": pl.material("knob", "#202022", 0.5, normal=0.25, **g),
        "key": pl.material("key", "#dedacb", 0.45),
        "steel": pl.material("steel", "#c4c5c4", 0.3, 0.9),
        "wire": pl.material("wire", "#8d8e8e", 0.3, 0.9),
        "smoke": pl.material("smoke", "#171514", 0.1),
        "smoke_far": pl.material("smoke_far", "#565350", 0.25),
        "lens": pl.material("lens", "#5a1414", 0.3),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/cbm4022_print.png"),
        "paper": pl.material("paper", "#f4f3ee", 0.85),
        "leaf": pl.material("leaf", "#f1f0ea", 0.85),
        "cable": pl.material("cable", "#2a2a2c", 0.5),
    }
    m["smoke"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.6
    m["smoke"].blend_method = "BLEND"
    p = m["leaf"].node_tree.nodes["Principled BSDF"].inputs  # thin paper lets light through: no black gap between two sheets
    p["Emission Color"].default_value, p["Emission Strength"].default_value = (0.9, 0.88, 0.82, 1), 0.13
    for n in ("black", "void", "gold", "dark", "ivory", "steel2", "beige", "gear"):  # these end up on the print sheet, see `swatch`
        m[n] = pl.material(n, "#808080", 0.5)
    return m


def sheet(m, n=44):
    pts = lay.sheet(n)

    def at(u, v):
        return (lay.MID + u * lay.PAPER, *pts[round((v + 0.5) * n)])

    return geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, n)


def leaves(m):
    """The paper that is not printed on by the hall: the back of the printout, the piece in the printer and the way in."""
    half = lay.PAPER / 2
    way, turn = lay.halves()
    out = []
    for name, sheets in (("bits_back", ((lay.sheet(44), -0.3, True), (lay.web(), 0.0, False), (lay.web(), -0.3, True))), ("bits_leaf", ((way, 0.0, False), (way, -0.3, True))), ("bits_turn", ((turn, 0.0, False), (turn, -0.3, True)))):
        k = bits.Kit({"leaf": (0.5, 0.5)})
        k.at(lay.MID)
        for path, lift, flip in sheets:
            web(k, path, half, "leaf", lift, flip)
        out.append(k.make(name, m["leaf"], 60))
    return out


MAINS = [(0, 206, 0), (1, 222, -3), (3, 244, -13), (5, 266, -15.7), (4, 310, -15.8)]


def cables(m):
    """IEEE-488 lead with its stacking plug, off to the left where the disk drive stands, and the mains lead straight back."""
    cx, cz = lay.IEEE
    y = lay.D / 2 + 10.0

    def lp(w, h, r, d):
        return geo.xz(geo.rrect(w, h, r, 2, cx, cz), d)

    out = [geo.loft("ieeehood", [lp(33, 11.6, 4, y - 4), lp(33, 11.6, 4, y + 1.6), lp(60, 18, 2.4, y + 1.8), lp(61.6, 19.6, 3, y + 2.8), lp(61.6, 19.6, 3, y + 20), lp(60, 18, 2.6, y + 21)], m["beige"])]
    out += receptacle(m, cx, cz, y + 20.5, y + 28, m["beige"])
    for s in (-1, 1):
        out.append(kit.lathe("thumb", [(2.6, y - 1), (2.6, y + 20), (4.6, y + 20.6), (4.8, y + 21.4), (4.8, y + 31), (4.2, y + 31.6), (2.4, y + 31.6), (2.2, y + 29.4)], cx + s * 23.5, cz, m["steel2"], 14))
    c = [(math.cos(math.tau * i / 14), math.sin(math.tau * i / 14)) for i in range(14)]
    out.append(geo.loft("ieeeneck", [[(cx - x, y + 11.4 + r * p, cz + r * q) for p, q in c] for x, r in ((29, 8.2), (36, 7.8), (50, 5.9), (51, 5.2))], m["beige"]))
    out.append(geo.tube("lead", [(cx - 48, y + 11.4, cz), (cx - 62, y + 12.4, cz - 1.6), (cx - 84, y + 22, 7.4), (cx - 104, y + 50, 4.6), (cx - 118, y + 92, 4.6), (cx - 130, y + 140, 4.6)], 4.5, m["cable"], 10, 6))
    ix, iz = lay.INLET
    y = lay.D / 2 + 2.4
    lp = [geo.xz(geo.rrect(w, h, r, 3, ix, iz), d) for w, h, r, d in ((27.6, 20.4, 3, y - 3), (28.4, 21, 3, y + 1), (28.4, 21, 3, y + 20), (22, 17, 5, y + 28), (11, 11, 5, y + 32), (9.4, 9.4, 4.5, y + 44))]
    out.append(geo.loft("mainsplug", lp, m["black"]))
    out.append(geo.tube("mains", [(ix + a, b, iz + c) for a, b, c in MAINS], 3.7, m["cable"], 10, 6))
    return out


def build(a, arts):
    m = materials(a)
    case, mech = cbm4022_case, cbm4022_mech
    lid, lens, key = case.cover(m), case.lamp(m), case.key(m, arts)
    doors = {s: mech.holder(m, s) for s in (-1, 1)}
    parts = [
        *case.lower(m, arts), *case.upper(m, arts), *lid, lens, key, *case.knob(m), *case.rest(m), *mech.frame(m, arts), *mech.platen(m, arts), *mech.head(m, arts), *mech.ribbon(m, arts),
        *mech.works(m, arts), *mech.shaft(m, arts), *mech.feeder(m, arts, -1), *mech.feeder(m, arts, 1), *doors[-1], *doors[1], *leaves(m),
    ]  # fmt: skip
    cords = cables(m)
    plain = {n: p for n, p in arts["flat"].items() if n != "knob"}
    swatch([o for o in [*parts, *cords] if o is not lens], plain, m["print"])
    hy, hz = lay.HINGE
    py, pz = mech.pivot()
    controls = {
        "lamp_ready": {"of": "printer", "parts": [lens], "at": (lay.LAMP[0], lay.LAMP[1], lay.H + 2.3), "on": "#ff2a1c"},
        "button_paper": {"of": "printer", "parts": [key], "at": (*lay.KEY[:2], lay.H + 2.6), "press": (0, 0, -1.2)},
        "lid_top": {"of": "printer", "parts": lid, "at": (0, hy, hz), "name": "Paper cover", "open": {"axis": (1, 0, 0), "deg": lay.SWING, "time": 0.9}},
        **{f"flap_paper_{n}": {"of": "printer", "parts": doors[s], "at": (lay.MID + s * lay.PIN, py, pz), "name": f"{w} paper holder", "open": {"axis": (1, 0, 0), "deg": -75, "time": 0.3}, "behind": "lid_top"}
           for s, n, w in ((-1, "l", "Left"), (1, "r", "Right"))},
    }  # fmt: skip
    return {
        "groups": {"printer": parts, "cables": cords}, "glass": sheet(m), "ground": paint(m["case"]), "far": lambda: far_shell(m), "controls": controls,
        "ao_size": {"printer": (2048, 2048), "cables": (512, 512)}, "far_size": 2048, "far_cables": True, "under": 30,
    }  # fmt: skip


def far_shell(m):
    """Plain shell for the far version: two halves, rails, cover, knob, rest, the unprinted paper and the two leads."""
    c, s = m["case"], cbm4022_case.slab
    w, d = lay.W / 2, lay.D / 2
    fy = cbm4022_case.front_y
    (ra, rb), (x0, x1, _, y1) = lay.RAIL, lay.OPEN
    g0, g1 = lay.SEAM

    def quad(x, ya, yb, za, zb):
        return [(-x, ya, za), (x, ya, za), (x, yb, zb), (-x, yb, zb)]

    out = [geo.hull("f", quad(w - 11, -d + 11, d - 2, 2, 2), quad(w, -d, d, g0, g1), c), geo.hull("f", quad(w, -d, d, g0, g1), quad(w - 1.8, fy(76), d - 0.8, 76, 76), c)]
    top = lay.H - 0.2
    for a, b in ((-w + 2.4, ra), (rb, w - 2.4)):
        out.append(geo.hull("f", [(a, -d + 1.8, 76), (b, -d + 1.8, 76), (b, d - 0.8, 76), (a, d - 0.8, 76)], [(a, fy(top) + 2, top), (b, fy(top) + 2, top), (b, d - 2, top), (a, d - 2, top)], c))
    out.append(s("f", (ra - 1, rb + 1), (y1 - 6, d - 1.4), (76, lay.DECK), c))
    f0 = lay.PANE[2]
    out.append(geo.prism("f", [(fy(80), 80), (fy(95), 95), (fy(95) + 4, top), (f0, top), (f0, 80)], "x", x0, x1, m["cover"]))
    out += [s("f", (a, b), (f0, y1), (90, top), m["cover"]) for a, b in ((x0, lay.PANE[0]), (lay.PANE[1], x1))]
    out.append(geo.hull("f", [(lay.PANE[0], f0, 92), (lay.PANE[1], f0, 92), (lay.PANE[1], y1, 92), (lay.PANE[0], y1, 92)], [(lay.PANE[0], f0, 98.4), (lay.PANE[1], f0, 98.4), (lay.PANE[1], y1, 96.2), (lay.PANE[0], y1, 96.2)], m["smoke_far"]))
    out.append(s("f", (lay.KEY[0] - 6.5, lay.KEY[0] + 6.5), (lay.KEY[1] - 6.5, lay.KEY[1] + 6.5), (98, lay.H + 2.6), c))
    kx, k1, k2, r, g = lay.KNOB
    out += [geo.cylinder("f", r, k1, k2, "x", m["knob"], lay.SHAFT, 18), geo.cylinder("f", g, kx - 4, k1, "x", m["knob"], lay.SHAFT, 8)]
    y0, z0 = lay.BAR
    q, r = lay.GRID, 1.3
    for x in lay.WIRES:
        out.append(geo.tube("f", [(x, 52, 90), (x, y0, z0 - 1), (x, lay.GRID_Y[0], q), (x, lay.GRID_Y[2], q)], r, m["wire"], 3, 1))
    a, b = lay.REST
    out += [geo.cylinder("f", r, a, b, "x", m["wire"], p, 3) for p in ((y0, z0 - 3), (lay.GRID_Y[1], q - 2), (lay.GRID_Y[2], q - 2))]
    out.append(geo.tube("f", [(a, lay.GRID_Y[2], q), (a, *lay.UP), (b, *lay.UP), (b, lay.GRID_Y[2], q)], r, m["wire"], 3, 1))
    k = bits.Kit({"leaf": (0.5, 0.5)})
    k.at(lay.MID)
    half = lay.PAPER / 2
    web(k, lay.sheet(14), half, "leaf", -1.2, True)
    web(k, lay.supply(10)[:11], half, "leaf")
    web(k, lay.supply(10)[:11], half, "leaf", -0.5, True)
    out.append(k.make("f", m["leaf"], 60))
    cx, cz = lay.IEEE
    out += [geo.box("f", (61, 32, 19), (cx, d + 18, cz - 9.5), m["cable"], 0), geo.box("f", (28, 38, 20), (lay.INLET[0], d + 17, lay.INLET[1] - 10), m["cable"], 0)]
    y = d + 10
    out.append(geo.tube("f", [(cx - 28, y + 11.4, cz), (cx - 84, y + 22, 7.4), (cx - 104, y + 50, 4.6), (cx - 130, y + 140, 4.6)], 4.5, m["cable"], 4, 3))
    out.append(geo.tube("f", [(lay.INLET[0] + p, q, lay.INLET[1] + r) for p, q, r in MAINS], 3.7, m["cable"], 4, 2))
    return out
