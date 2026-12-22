"""Main board of the PET 2001 with everything on it, its regulators, chips and plugs. Where things are: pet2001_layout.py.
Built in the measuring frame of pet2001_case.py; `case.desk` sets the finished objects on the desk."""

import math

import bits
import geo
import pipeline as pl
from machines import pet2001_case as case
from machines import pet2001_inart as ia
from machines import pet2001_layout as lay

Z = lay.ZT
KEY_WIRES = ("#d8432f", "#e88a2e", "#e8d24a", "#3f9b4f", "#3b62b8", "#7d56a8", "#8c8c8c", "#e8e4d6", "#e6dfc2", "#7a4a2c",
             "#e8e4d6", "#d8432f", "#ece6c8", "#e88a2e", "#e8e4d6", "#e8d24a", "#ece6c8", "#8c8c8c", "#e8e4d6", "#262628")  # fmt: skip


def dye(ob, m, uv, col):
    """Give a plain shape one flat colour of the atlas."""
    ob.data.materials.clear()
    ob.data.materials.append(m["bits"])
    lay_ = pl.layer(ob.data, "art").data
    for i in range(len(lay_)):
        lay_[i].uv = uv[col]
    return ob


def outline():
    """Edge of the board, anticlockwise from the front left, with its tongues and their key slits."""
    pts = [(lay.X0, lay.Y0), (lay.X1, lay.Y0)]
    m, n = lay.MEMORY
    h = n * 2.54 / 2 + 1.2
    pts += [(lay.X1, m - h), (lay.SIDE, m - h), (lay.SIDE, m + h), (lay.X1, m + h), (lay.X1, lay.Y1)]
    for x0, x1, first, _, slits in lay.TONGUES:
        pts += [(x1, lay.Y1), (x1, lay.REAR)]
        for s in slits:
            x = first - 3.96 * (s - 0.5)
            pts += [(x + 0.55, lay.REAR), (x + 0.55, lay.Y1 + 1), (x - 0.55, lay.Y1 + 1), (x - 0.55, lay.REAR)]
        pts += [(x0, lay.REAR), (x0, lay.Y1)]
    m, n, p = lay.TAPE
    h = n * p / 2 + 0.6
    return [*pts, (lay.X0, lay.Y1), (lay.X0, m + h), (lay.X0 - 5.5, m + h), (lay.X0 - 5.5, m - h), (lay.X0, m - h)]


def board(m):
    ob = geo.prism("bits_board", outline(), "z", lay.ZB, lay.ZT, m["board"])
    ob.data.materials.append(m["solder"])
    art = pl.layer(ob.data, "art").data
    w, h = ia.BX1 - ia.BX0, ia.BY1 - ia.BY0
    for f in ob.data.polygons:
        f.material_index = 1 if f.normal.z < -0.5 else 0
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            art[li].uv = ((c.x - ia.BX0) / w, (c.y - ia.BY0) / h) if abs(f.normal.z) > 0.5 else (0.5, 0.004)
    return ob


def socket(k, rects, pins, wide):
    """Open chip socket: two rails with contacts and two cross bars."""
    ln = pins / 2 * 2.54
    u0, v0, u1, v1 = rects["rail"][0]
    v = v0 + (v1 - v0) * pins / 40
    for s in (-1, 1):
        x = s * (wide / 2 - 0.3)
        k.box(4.4 if wide > 12 else 3.6, ln + 0.6, 3.6, "socket", x)
        w = 2.1 if wide > 12 else 1.7
        k.quad(
            [(x - w, -ln / 2, 3.62), (x + w, -ln / 2, 3.62), (x + w, ln / 2, 3.62), (x - w, ln / 2, 3.62)],
            (u0, v0, u1, v),
        )
    for y in (-ln / 2 + 1, ln / 2 - 1):
        k.box(wide - 3, 2, 3.2, "socket", 0, y)


def chip(k, pins, wide, label):
    """The chip above its socket, legs at full length."""
    k.box = lambda *a, **kw: None  # Kit.dip would draw a closed socket of its own
    k.dip(pins, wide, label, socket=True)
    del k.box


def chips(m, uv, rects):
    out = {}
    white = uv | {"chip": uv["ceramic"]}
    for name, label, x, y, pins, wide, turn, _, body in lay.CHIPS:
        k = out.setdefault(name, bits.Kit(uv, rects))
        k.uv = white if body == "white" else uv
        chip(k.at(x, y, Z, turn), pins, wide, label)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def disc(k, dia, lean, col, th=2.4):
    """Ceramic disc like Kit.disc, in its own colour and with the lacquer running down on the leads."""
    keep, k.uv = k.uv, k.uv | {"disc": k.uv[col]}
    k.disc(dia, lean, th)
    k.uv = keep


def parts(m, uv, rects):
    """All that is soldered in."""
    k = bits.Kit(uv, rects)
    for _, _, x, y, pins, wide, turn, _, _ in lay.CHIPS:
        socket(k.at(x, y, Z, turn), rects, pins, wide)
    for label, x, y, pins, wide, turn in lay.LOGIC:
        k.at(x, y, Z, turn).dip(pins, wide, label if pins != 16 else "lsc")
    for i, (x, y, t) in enumerate(lay.RES):
        k.at(x, y, Z, 90 * t).axial(6.2, 1.15, 10.8, strip=f"res{(i * 7 + round(x)) % 4}", n=8)
    for x, y, d, col, turn, lean in lay.DISCS:
        disc(k.at(x, y, Z, turn), d, lean, col)
    for x, y, d in lay.POWER_DISCS:
        disc(k.at(x, y, Z, 180), d, 55, "amber")
    for y in lay.DIODES:
        k.at(-53.5, y, Z).axial(9.5, 2.7, 21, "chip", "diode", z=4.6, n=14)
        for s in (-1, 1):
            k.wire([(s * 5, 0, 4.6), (s * 9.6, 0, 4.6), (s * 10.5, 0, 0)], 0.6)
            k.at(-53.5 + s * 10.5, y, Z).tube([(2.2, 0), (1.6, 0.6), (0.6, 1.1)], "solder", "z", 10)
            k.at(-53.5, y, Z)
    for x, y, d, h, col in lay.CANS:
        k.at(x, y, Z).can(d, h, col)
    for x, y in lay.SCREWS:
        k.at(x, y, Z).tube([(4.2, 0), (4.2, 0.6)], "plate", "z", 14)
        k.screw(3.0, 0.6, 1.8)
    # headers: their pins stay when the plug comes off
    for (x, y, n), p, turn, col in (
        (lay.KEYS, 2.54, 0, "black"),
        (lay.VIDEO, 2.54, 90, "black"),
        (lay.SUPPLY, 3.96, 0, "nylon"),
    ):
        k.at(x, y, Z, turn).box(n * p, 2.5 if p < 3 else 6, 2.4 if p < 3 else 3.2, col)
        for i in range(n):
            k.box(0.65 if p < 3 else 1.1, 0.65 if p < 3 else 1.1, 9 if p < 3 else 12, "pin", (i - (n - 1) / 2) * p)
    # clip-on coolers over small transistors
    for y in lay.CLIPS:
        k.at(-33, y, Z)
        k.tube([(2.4, 3), (2.4, 8)], "transistor", "z", 10)
        k.box(9, 1.2, 9, "clip", 0, -5, 3.4)
        k.box(9, 1.2, 9, "clip", 0, 5, 3.4)
        for s in (-1, 1):
            k.box(1.2, 10, 6, "clip", s * 3.6, 0, 4.4)
            k.box(5, 1.2, 9, "clip", s * 6, -2.6 * s, 3.4)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 3), (q, 0, -0.2)], 0.25)
    k.at(*lay.LED, Z, 20, 24).tube([(2.5, 2), (2.5, 6.4), (1.9, 8), (0.8, 8.8)], "led", "z", 14)
    for s in (-1.2, 1.2):
        k.wire([(s, 0, 2), (s, 0, -0.6)], 0.25)
    x, y = lay.XTAL  # the crystal leans over on its leads
    k.at(x, y, Z, 41, 0, -42).box(5.6, 11, 14.5, "plate", z=2.6, taper=0.6)
    k.box(6.6, 12, 1, "plate", z=1.8, floor=True)
    for s in (-2.4, 2.4):
        k.wire([(0, s, 2), (0, s, -2.6)], 0.25)
    k.at(*lay.BEAD, Z).tube([(0.6, 0.6), (2.0, 2), (2.3, 4), (1.4, 6.2), (0.4, 7)], "greenbead", "z", 10)
    return k.make("bits_parts", m["bits"])


def regulators(m, uv, rects):
    """Four black sheets bent to a U, each with its regulator screwed flat on the floor of the U."""
    k = bits.Kit(uv, rects)
    x0, x1 = lay.SINK_X
    cx, w, t, z = (x0 + x1) / 2, x1 - x0, 1.6, Z + 0.5
    for rear, front in lay.SINKS:
        k.at(0, 0, z)
        k.box(w, rear - front, t, "sheet", cx, (rear + front) / 2, floor=True)
        for y in (rear - t / 2, front + t / 2):
            k.box(w, t, lay.SINK_H, "sheet", cx, y)
        y = rear - 4.6  # screw through the tab, body in front of it, legs into the slot of the sheet
        k.at(-55.5, y, z + t)
        k.box(10.2, 6.4, 1.3, "plate", 0, 0)
        k.screw(2.7, 1.3, 1.9)
        k.box(10.2, 9.2, 4.5, "transistor", 0, -7.8, taper=0.3)
        k.box(12, 7, 0.06, "black", 0, -16.6)
        for q in (-2.54, 0, 2.54):
            k.wire([(q, -12, 2.6), (q, -15.6, 2.6), (q, -17, -1.6)], 0.5)
        k.at(-57, front + 6, z + t).tube([(1.9, 0), (1.7, 0.7), (0.8, 1.1)], "pin", "z", 12)
    return k.make("bits_regulators", m["bits"])


# --- plugs -------------------------------------------------------------------------


def comb(k, n, p, d, h, col, z=2.6):
    """Plug housing over a row of pins, with the slots of its contacts along both sides and stubs of its wires on top."""
    k.box(n * p + 0.6, d, h, col, z=z, floor=True)
    for i in range(n):
        x = (i - (n - 1) / 2) * p
        for s in (-1, 1):
            k.box(p * 0.36, 0.1, h * 0.42, "black", x, s * (d / 2 + 0.03), z + h * 0.42)


def plugs(m, uv, rects):
    out = {}
    k = bits.Kit(uv, rects)
    x, y, n = lay.KEYS
    comb(k.at(x, y, Z), n, 2.54, 6.4, 12.5, "redconn")
    out["plug_keyboard"] = k
    k = bits.Kit(uv, rects)
    x, y, n = lay.VIDEO
    comb(k.at(x, y, Z, 90), n, 2.54, 6.0, 12.5, "redconn")
    out["plug_video"] = k
    k = bits.Kit(uv, rects)
    x, y, n = lay.SUPPLY
    comb(k.at(x, y, Z), n, 3.96, 9.5, 15, "nylon", 3.4)
    out["plug_power"] = k
    # edge plug of the cassette unit: pushed on the left tongue, its lead comes out of a black sleeve
    k = bits.Kit(uv, rects)
    y, n, p = lay.TAPE
    k.at(lay.X0 - 12.4, y, lay.ZB + 0.8)
    k.box(22, n * p + 3, 12.5, "nylon", 0, 0, -6.2, taper=0.6, floor=True)
    for i in range(n):
        k.box(12, 1.6, 0.12, "tan", -2, (i - (n - 1) / 2) * p, 6.3)
    for i, col in enumerate(("red", "orangewire", "greenbead", "white", "blue", "black")):
        a = (i - 2.5) * p
        k.wire([(-10.5, a, 0), (-17, a * 0.8, 0.6), (-25, a * 0.25, 1.4), (-31, a * 0.1, 1.6)], 0.75, col, 6)
    k.tube([(4.0, -46), (4.2, -44), (4.2, -29), (3.4, -28)], "sleeve", "x", 14)
    out["plug_tape"] = k
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def supports(m, uv):
    """What stays in the pan: hexagon pillars under the two screws, nylon posts, nuts of the feet."""
    k = bits.Kit(uv)
    for x, y in lay.SCREWS:
        k.at(x, y, 0).tube([(3.6, 1.2), (3.6, lay.ZB - 0.05)], "plate", "z", 6)
    for x, y in lay.POSTS:
        k.at(x, y, 0).tube(
            [
                (3.4, 1.2),
                (3.4, lay.ZB - 0.1),
                (1.7, lay.ZB),
                (1.7, lay.ZT + 0.6),
                (2.5, lay.ZT + 1),
                (2.2, lay.ZT + 3),
                (0.7, lay.ZT + 5),
            ],
            "nylon",
            "z",
            10,
        )
    for x in (-146, 146):
        for y in (104, 420):
            k.at(x, y, 0).tube([(4.4, 1.2), (4.4, 4.2)], "plate", "z", 6)
            k.tube([(2.0, 4.2), (2.0, 7.0), (1.4, 7.6)], "pin", "z", 10)
    return k.make("bits_supports", m["bits"])


def build(m, uv, rects):
    """{part: [objects]} on the desk."""
    out = {"mainboard": [board(m), parts(m, uv, rects)], "regulators": [regulators(m, uv, rects)]}
    out |= chips(m, uv, rects) | plugs(m, uv, rects) | {"supports": [supports(m, uv)]}
    for obs in out.values():
        case.desk(obs)
    return out


def at(x, y, z):
    """Point of the measuring frame on the desk."""
    return (x, y + case.Y0, z + case.FEET)


def unit(*v):
    n = math.hypot(*v)
    return tuple(c / n for c in v)
