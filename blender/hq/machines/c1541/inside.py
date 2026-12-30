"""The inside of the Commodore 1541 as separate parts, for openable.py.

SCALED     main board: see layout.py. Order of the units, screws and steps: Commons
           "Commodore-64-1541-Floppy-Drive-03.jpg" to "-07.jpg" (shield, board, chassis,
           transformer, mechanism), "-Part-01.jpg" to "-Part-03.jpg" (mechanism from above,
           from the front and from below), "-Transformer.jpg"; all Evan-Amos, public domain.
ESTIMATED  heights and depths of those units (read off pictures taken at an angle, tied to the
           149 mm front of the mechanism and the 242 mm board), wall thickness, cable runs.
The drive shown has the Newtronics/Mitsumi D500 mechanism with a lever, as our front has.
"""

import math

import bits
from machines.c64 import desk as c64
from machines.c1541 import layout as lay
import commodore as cbm
import geo
import openable as op
import pipeline as pl

ZB = 65.0  # top of the main board: the serial sockets sit 10.7 mm above it
F, B = -cbm.DD / 2, cbm.DD / 2
CX0, CX1, CY0, CY1 = -83.6, 77.0, -166.0, 176.0  # chassis
S, D = lay.side, lay.deep
STEPS = ["Remove the screws", "Lift the lid off", "Take the shield off", "Lift out the main board", "Lift the chassis out of the base",
         "Take out the mechanism, transformer and mains inlet", "Take the mechanism apart", "Pull the chips"]  # fmt: skip
POSTS = [(sx * 89, y) for sx in (-1, 1) for y in (-168, 168)]


def open_art(a):
    from machines.c1541 import art as c1541_art

    return c1541_art.artwork(a)


def materials(a):
    return {
        **c64.materials(a),
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/c1541_board.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/c1541_inside.png"),
        "zinc": pl.material("zinc", "#ffffff", 0.38, 0.72, tex=f"{a}/c1541_zinc.png"),
        "alu": pl.material("alu", "#b4b6b7", 0.46, 0.72),
        "sheet": pl.material("sheet", "#a8b0ae", 0.48),
    }


def clouds(ob, mm=170.0):
    """Lay the zinc picture over a sheet part from the side each face looks to."""
    lay_ = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        n = f.normal
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay_[li].uv = (
                (c.y / mm, c.z / mm + 0.3)
                if abs(n.x) > 0.6
                else (c.x / mm, c.z / mm)
                if abs(n.y) > 0.6
                else (c.x / mm, c.y / mm)
            )
    return ob


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1)


# --- steel -------------------------------------------------------------------------


def chassis(m):
    t = 1.2
    zt = ZB - 1.8
    side = [
        (CY0, 8),
        (CY1, 8),
        (CY1, zt - 3),
        (-62, zt - 3),
        (-66, zt),
        (-92, zt),
        (-96, zt - 3),
        (-140, zt - 3),
        (-150, 38),
        (CY0, 38),
    ]
    out = []
    for x in (CX0, CX1 - t):
        ob = geo.prism("wall", side, "x", x, x + t, m["zinc"])
        holes = [(150, 30, 26), (100, 36, 24), (45, 36, 24), (-12, 40, 26), (-70, 36, 22)]
        geo.cut(
            ob,
            [
                geo.prism("h", geo.rrect(w, 17 if w < 38 else 20, 3.5, 3, y, h), "x", x - 3, x + 4, None)
                for y, w, h in holes
            ],
            m["zinc"],
        )
        geo.cut(
            ob,
            [geo.prism("h", geo.rrect(7, 5, 1, 2, y, 54), "x", x - 3, x + 4, None) for y in (125, 72, 15, -40)],
            m["zinc"],
        )
        out.append(ob)
        s = 1 if x < 0 else -1
        for y in (166, 60, -58, -84, -118):  # tabs that carry board, shield and mechanism
            x1 = x + (t if s > 0 else 0)
            out.append(
                slab(
                    "tab",
                    min(x1, x1 + s * 11),
                    max(x1, x1 + s * 11),
                    y - 7,
                    y + 7,
                    zt - (4.2 if y > -62 else 1.2),
                    zt - (3 if y > -62 else 0),
                    m["zinc"],
                )
            )
    back = slab("back", CX0 + t, CX1 - t, CY1 - t, CY1, 8, zt - 3, m["zinc"])
    geo.cut(back, [geo.box("h", (30, 9, 20), (20.9, CY1, 21.2), None, 0), geo.box("h", (17.4, 9, 29.4), (61.4, CY1, 21.3), None, 0),
                   geo.cylinder("h", 10.2, CY1 - 5, CY1 + 5, "y", None, (-24, 37), 24), geo.box("h", (30, 9, 14), (-60, CY1, 30), None, 0)], m["zinc"])  # fmt: skip
    floor = slab("floor", CX0 + t, CX1 - t, 26, CY1 - t, 8, 8 + t, m["zinc"])
    geo.cut(
        floor,
        [
            geo.prism("h", geo.rrect(3, 34, 1.4, 3, x, y), "z", 5, 12, None)
            for y in (55, 145)
            for x in range(-66, 67, 12)
        ],
        m["zinc"],
    )
    out += [back, floor, slab("rail", CX0 + t, CX1 - t, CY0, CY0 + 16, 8, 8 + t, m["zinc"])]
    return [clouds(o) for o in out]


def shield(m):
    """Perforated cover: staggered holes, 10 across and 17 rows along."""
    y0, y1, zt, t = -146.0, 94.0, 87.5, 1.0
    prof = [
        (CX0 - 1.4, 50),
        (CX0 - 1.4, zt - 1.6),
        (CX0 + 0.2, zt),
        (CX1 - 0.2, zt),
        (CX1 + 1.4, zt - 1.6),
        (CX1 + 1.4, 50),
    ]
    inner = [
        (CX1 + 0.4, 50),
        (CX1 + 0.4, zt - 2),
        (CX1 - 0.6, zt - t),
        (CX0 + 0.6, zt - t),
        (CX0 - 0.4, zt - 2),
        (CX0 - 0.4, 50),
    ]
    ob = geo.prism("can", prof + inner, "y", y0, y1, m["zinc"])
    holes = []
    for j in range(17):
        for i in range(9 if j % 2 else 10):
            x = (CX0 + CX1) / 2 + (i - (4 if j % 2 else 4.5)) * 15.4
            holes.append(geo.cylinder("h", 5.0, zt - 5, zt + 4, "z", None, (x, y1 - 12 - j * 13.2), 10))
    geo.cut(ob, holes, m["zinc"])
    geo.cut(
        ob,
        [
            geo.prism(
                "h",
                [(y0 - 5, 40), (y0 - 5, 63), (y0 + 74, 63), (y0 + 80, 70), (y1 - 42, 70), (y1 - 36, 40)],
                "x",
                -120,
                120,
                None,
            )
        ],
        m["zinc"],
    )
    return [clouds(ob)]


# --- main board --------------------------------------------------------------------


def board(m, uv, rects):
    x0, x1, y0, y1 = S(lay.BH), S(0), D(lay.BW), D(0)
    ob = geo.prism(
        "bits_board", geo.rrect(x1 - x0, y1 - y0, 1, 2, (x0 + x1) / 2, (y0 + y1) / 2), "z", ZB - 1.6, ZB, m["board"]
    )
    uvs = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            uvs[li].uv = ((y1 - c.y) / (y1 - y0), 1 - (x1 - c.x) / (x1 - x0)) if f.normal.z > 0.5 else (0.62, 0.72)
    k = bits.Kit(uv, rects)

    def at(px, py, dz=0.0, rz=0.0, ry=0.0, rx=0.0):
        return k.at(S(py), D(px), ZB + dz, rz, ry, rx)

    for i, (x, y, d, t) in enumerate(lay.DISCS):
        at(x, y, 0, 0 if t else 90).disc(d, 34 + i * 37 % 30)
    for i, (x, y, d, h) in enumerate(lay.CANS):
        at(x, y, 0, i * 77, 0, (i * 13 % 9) - 4).can(d, h, "sky")
    for i, (x, y) in enumerate(lay.BLUES):
        at(x, y, 0, i * 40, 14).tube([(2.2, 1), (3.0, 1.4), (3.0, 4.2), (2.2, 4.8)], "inductor", "z", 14)
    for x, y in lay.BEADS:
        at(x, y).tube([(0.7, 1), (1.8, 2.2), (2.2, 4), (1.6, 6), (0.5, 7)], "navy", "z", 10)
    for i, (kind, x, y, t) in enumerate(lay.AXIAL):
        at(x, y, 0, 0 if t else 90)
        if kind in "rg":
            k.axial(6.4, 1.2, 12, strip=f"res{(x + y) % 4}" if kind == "r" else "resg")
        elif kind == "b":
            k.axial(6.0, 1.7, 9, "bead")
        else:
            k.axial(5.0, 1.2 if kind == "k" else 0.95, 12, strip="diodek" if kind == "k" else "diode")
    for i, (x, y) in enumerate(lay.TO92):
        at(x, y, 0, i * 50).tube([(2.3, 2.6), (2.3, 7.2)], "transistor", "z", 10)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 2.6), (q, 0, -0.2)], 0.25)
    for x, y, n in lay.HEADERS:
        at(x, y).box(5.0, n * 2.54, 3.2, "white")
        for i in range(n):
            at(x + (i - (n - 1) / 2) * 2.54 * lay.PXMM, y, 3.2).box(0.7, 0.7, 5.6, "pin")
    at(165, 58).box(10, 17, 4, "white")  # P1: transformer
    for i in range(4):
        at(165 + (i - 1.5) * 31, 58, 4).box(1.2, 1.2, 7, "pin")
    for y in (150, 332):  # bridge rectifiers on edge
        at(48, y).box(21, 6, 17, "black", z=1, taper=0.4)
    for x, y, r, h, turn, st in ((232, 505, 9.4, 22.6, 90, "cap16"), (208, 902, 11.4, 21.6, 0, "cap25")):
        at(x, y, r + 0.6, turn).tube(
            [
                (r * 0.9, -h),
                (r, -h + 0.9),
                (r, -h + 2),
                (r * 0.94, -h + 2.8),
                (r, -h + 3.6),
                (r, h - 0.8),
                (r * 0.9, h),
            ],
            "capgrey",
            "x",
            22,
            st,
        )
        for s in (-1, 1):
            k.wire([(s * h, 0, 0), (s * (h + 3), 0, 0), (s * (h + 4.6), 0, -r - 0.8)], 0.45)
    at(1363, 190).box(13, 20, 5, "crystal", z=0.4, taper=0.5, top="xtal")
    at(75, 852).box(41, 14, 21, "black", taper=0.2)  # the double serial socket
    for x, y in lay.SCREWS:
        at(x, y).screw()
    heatsink(k, at)
    return [ob, k.make("bits_fixed", m["bits"])]


def heatsink(k, at):
    at(575, 160, 4).box(39, 70, 2.2, "sink", floor=True)
    for i in range(5):
        at(345 + i * 95, 338, 4).box(1.6, 10, 21, "sink")
        at(345 + i * 95, 338, 4).box(6, 10, 1.6, "sink")
    for x in (296, 842):
        for y in (45, 135, 260):
            at(x, y, 4).box(9.5, 1.6, 21, "sink")
    for x, name in ((437, "reg12"), (727, "reg5")):
        y = 185
        at(x, y, 6.2)
        n = k._add(
            [
                (a, b, z)
                for z in (0, 1.8)
                for a, b in (
                    (-19, -3.4),
                    (-6, -12.6),
                    (6, -12.6),
                    (19, -3.4),
                    (19, 3.4),
                    (6, 12.6),
                    (-6, 12.6),
                    (-19, 3.4),
                )
            ]
        )
        k.poly([n + 8 + i for i in range(8)], "plate")
        for i in range(8):
            j = (i + 1) % 8
            k.poly([n + i, n + j, n + 8 + j, n + 8 + i], "plate")
        k.tube([(10.4, 1.8), (10.4, 3), (9.6, 3.4), (9.6, 8), (8.8, 8.6)], "plate", "z", 24)
        k.label(name, 11, 11, z=8.65)
        for s in (-1, 1):
            at(x, y + s * 15 * lay.PXMM, 8).screw(2.6, 0, 1.8)


def chips(m, uv, rects):
    out = {}
    for name, ref, x, y, pins, wide, _ in lay.CHIPS:
        k = out.setdefault(name, bits.Kit(uv, rects))
        k.at(S(y), D(x), ZB).dip(pins, 15.24 if wide else 7.62, ref)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


# --- mechanism ---------------------------------------------------------------------

HUB = (-4.0, -112.0)
MOTOR = (-50.0, -16.0)


def frame(m, uv, rects):
    """Cast frame: floor with a rim, two stepped sides."""
    plan = [(-73, -174), (73, -174), (73, -52), (66, -46), (66, 16), (-70, 16), (-70, -46), (-73, -52)]
    ob = geo.prism("cast", plan, "z", 24, 28, m["alu"], 0.5, 1)
    geo.cut(ob, [geo.prism("h", q, "z", 20, 34, None) for q in (
        [(-13, -86), (20, -86), (20, -16), (-13, -16)], [(34, -60), (58, -60), (58, -30), (40, -30)], [(28, 0), (58, 0), (58, 10), (28, 10)],
        geo.rrect(44, 44, 21.5, 6, *MOTOR), geo.rrect(30, 30, 14.6, 6, *HUB))], m["alu"])  # fmt: skip
    out = [ob]
    for s in (-1, 1):
        x0, x1 = (69, 73) if s > 0 else (-73, -69)
        out.append(geo.prism("rim", [(-174, 16), (-52, 16), (-52, 49), (-174, 49)], "x", x0, x1, m["alu"], 0.5, 1))
        x0, x1 = (62, 66) if s > 0 else (-70, -66)
        out.append(geo.prism("rim", [(-52, 20), (16, 20), (16, 38), (-52, 38)], "x", x0, x1, m["alu"], 0.5, 1))
    out.append(slab("rim", -70, 66, 12, 16, 20, 38, m["alu"], 0.5))
    # cast bridge over the head
    ring = geo.prism("bridge", [(-20, -90), (28, -90), (28, 4), (-20, 4)], "z", 45, 51, m["alu"], 0.7, 1)
    geo.cut(ring, [geo.prism("h", [(-12, -84), (20, -84), (20, -14), (-12, -14)], "z", 40, 60, None)], m["alu"])
    out += [
        ring,
        *(slab("leg", x - 3, x + 3, y - 3, y + 3, 27, 46, m["alu"], 0.4) for x in (-17, 25) for y in (-86, 0)),
    ]
    # painted sheet over the front with a cut corner, and the arm with the clamp for the disk
    top = [(-68, -173), (69, -173), (69, -108), (56, -96), (24, -96), (24, -140), (-68, -140)]
    sheet = geo.prism("sheet", top, "z", 49, 50.2, m["sheet"], 0.25, 1)
    geo.cut(sheet, [geo.cylinder("h", 4, 40, 60, "z", None, (50, -106), 20)], m["sheet"])
    arm = geo.prism("arm", [(-27, -134), (19, -134), (19, -90), (-27, -90)], "z", 53, 54.4, m["steel"], 0.4, 1)
    out += [sheet, arm, slab("arm", -62, -27, -138, -132, 51, 55, m["steel"], 0.4)]
    k = bits.Kit(uv, rects)
    k.at(*HUB, 54.4).tube(
        [(8, 0), (8, 0.8), (6.4, 0.8), (6.4, 0.3), (3.4, 0.3), (3.4, 1.6), (1.4, 1.6, "navy"), (1.4, 1.7)],
        "plate",
        "z",
        24,
    )
    k.at(*HUB, 30).tube([(25, 0), (25, 5), (21, 5.6), (19, 23)], "steelgrey", "z", 28)
    k.at(46, -152, 50.3, 180).label("mitsumi", 44, 19)
    k.at(-46, -160, 48).tube(
        [(3.4, -12), (3.4, 6), (2.4, 6, "brass"), (2.4, 12, "brass")], "black", "y", 12
    )  # shaft of the lever
    k.at(-46, -150, 44).box(16, 8, 12, "steelgrey", taper=0.5)
    for x, y, r in ((40, -66, 8.5), (38, -38, 6)):  # band rollers
        k.at(x, y, 28).tube(
            [(r, 0), (r, 9), (r * 0.8, 9.4), (r * 0.4, 9.4, "pin"), (r * 0.4, 11, "pin")],
            "brass" if r > 8 else "plate",
            "z",
            18,
        )
    for x, y, z in (
        (-66, -170, 50.2),
        (64, -168, 50.2),
        (64, -118, 50.2),
        (22, -4, 51),
        (-16, -4, 51),
        (58, 4, 28),
        (-62, 4, 28),
        (12, -96, 54.4),
        (-22, -96, 54.4),
    ):
        k.at(x, y, z).screw(2.6, 0, 1.6)
    for x, y in (
        (56, -150),
        (-58, -150),
        (58, -76),
        (-30, -160),
        (-58, -70),
        (-62, 8),
        (22, -66),
    ):  # bosses under the floor
        k.at(x, y, 13).tube([(3.2, 0), (3.6, 11.2)], "steelgrey", "z", 10)
    for s in (-1, 1):  # head rails
        k.at(4 + s * 11, -49, 38).tube([(1.6, -40), (1.6, 40)], "pin", "y", 8)
    return [*out, k.make("bits_frame", m["bits"])]


def head(m, uv):
    k = bits.Kit(uv)
    k.at(4, -46, 34).box(24, 22, 7, "darkarm", floor=True, taper=0.6)
    k.at(4, -50, 41).box(13, 42, 5, "darkarm", floor=True, taper=1.2)
    k.at(4, -66, 41).tube([(8.2, 0), (8.2, 5.2), (7, 6)], "darkarm", "z", 20)
    k.at(4, -66, 47).tube([(2.4, 0), (2.4, 0.4)], "black", "z", 12)
    k.at(4, -40, 46).box(26, 4, 3, "darkarm")
    k.at(4, -68, 32).tube([(3.4, -2.4), (4.2, -1.6), (4.2, 4)], "white", "z", 14)
    k.at(0, 0, 0).wire([(4, -28, 45), (4, -8, 53), (18, 2, 54), (32, 8, 44), (30, 14, 38)], 1.3, "black", 6)
    return [k.make("bits_head", m["bits"])]


def servo(m, uv, rects):
    """Speed control of the drive motor, on brown phenolic board."""
    z = 52.0
    pts = [(-68, -126), (-30, -126), (-30, -84), (-24, -80), (-24, -46), (-60, -46), (-66, -56)]
    k = bits.Kit(uv, rects)
    n = k._add([(x, y, h) for h in (z, z + 1.5) for x, y in pts])
    q = len(pts)
    k.poly([n + q + i for i in range(q)], "amber")
    k.poly([n + i for i in reversed(range(q))], "amber")
    for i in range(q):
        j = (i + 1) % q
        k.poly([n + i, n + j, n + q + j, n + q + i], "amber")
    t = z + 1.5
    k.at(-61, -80, t + 0.05).label("servo", 5.4, 36)
    k.at(-47, -100, t).dip(14, 7.62)
    k.at(-40, -118, t).box(8, 8, 7, "blue", taper=0.3)
    k.tube([(2.6, 7.0), (2.6, 7.5)], "yellow", "z", 12)
    k.at(-54, -114, t).tube([(3, 1), (4.6, 2.4), (4.6, 6), (3, 7.4)], "orange", "z", 14)
    k.at(-36, -98, t).box(8, 5, 7, "yellow", taper=0.5)
    k.at(-50, -62, t).box(10, 4.4, 15, "greenpart", taper=0.2)
    for i, (x, y) in enumerate(((-34, -88), (-32, -106), (-33, -76), (-58, -100), (-58, -92))):
        k.at(x, y, t).can(5, 8, "navy" if i > 2 else "cap")
    for i, (x, y, rz) in enumerate(
        ((-46, -80, 30), (-40, -72, 90), (-34, -64, 90), (-52, -76, 0), (-45, -88, 0), (-31, -56, 0), (-42, -54, 0))
    ):
        k.at(x, y, t, rz).axial(
            8 if i < 2 else 6.4, 1.9 if i < 2 else 1.2, 13, strip="resg" if i < 2 else f"res{i % 4}"
        )
    for x, y in ((-64, -122), (-28, -50), (-62, -56)):
        k.at(x, y, t).screw(2.6, 0, 1.6)
    for x, y in ((-66, -116), (-33, -122), (-28, -82), (-60, -52)):
        k.at(x, y, 49).tube([(1.8, 0), (1.8, 3)], "plate", "z", 8)
    return [k.make("bits_servo", m["bits"])]


def motor(m, uv, rects):
    k = bits.Kit(uv, rects)
    k.at(*MOTOR, 22).tube([(19, 0), (20, 0.8), (20, 9)], "black", "z", 28)
    k.at(*MOTOR, 31).m = (
        k.m @ bits.Matrix.Rotation(math.radians(-90), 4, "Y") @ bits.Matrix.Rotation(math.radians(90), 4, "X")
    )
    k.at(*MOTOR, 31).tube([(20, 0), (20, 14)], "paper", "z", 28)
    for i in range(28):  # printed band once round
        a0, a1 = math.tau * i / 28, math.tau * (i + 1) / 28
        u0, v0, u1, v1 = rects["copal"][0]
        ua, ub = u0 + (u1 - u0) * i / 28, u0 + (u1 - u0) * (i + 1) / 28
        r = 20.06
        k.quad([(r * math.cos(a0), r * math.sin(a0), 0.6), (r * math.cos(a1), r * math.sin(a1), 0.6), (r * math.cos(a1), r * math.sin(a1), 13.4),
                (r * math.cos(a0), r * math.sin(a0), 13.4)], (ua, v0, ub, v1))  # fmt: skip
    k.at(*MOTOR, 45).tube(
        [(20, 0, "gilt"), (20, 2, "gilt"), (19, 3, "gilt"), (11, 3.4), (10, 8), (8.4, 9), (5, 9), (5, 7, "black")],
        "plate",
        "z",
        28,
    )
    for i, c in enumerate(("wred", "yellow", "wblue", "yellow")):
        a = 1.9 + i * 0.28
        x, y = MOTOR
        k.at().wire(
            [
                (x + 11 * math.cos(a), y + 11 * math.sin(a), 48.5),
                (x + 13 * math.cos(a), y - 8, 57 + i),
                (-52 + i * 5, -48, 55),
            ],
            0.6,
            c,
            5,
        )
    k.at(*MOTOR, 12).tube([(3.4, 0), (4.2, 0.6), (4.2, 5), (3.4, 5.6), (1.6, 10)], "brass", "z", 14)
    return [k.make("bits_motor", m["bits"])]


def stepper(m, uv, rects):
    """Below the frame: stepper motor, flywheel and belt."""
    k = bits.Kit(uv, rects)
    k.at(24, -24, 11).tube(
        [(31, 0, "gilt"), (33.5, 0.6, "gilt"), (33.5, 11, "gilt"), (30, 12.6, "gilt")], "motorplate", "z", 36
    )
    k.at(24, -24, 10.8).tube([(31, 0), (31, 0.3)], "motorplate", "z", 36)
    k.at(24, -24, 10.7, 20, 180).label("stepper", 44, 17)
    for s in (-1, 1):
        k.at(24, -24, 21, 35).box(9, 15, 1.4, "brass", x=s * 37, floor=True)
        k.at(24, -24, 21, 35).box(3, 3, 2, "solder", x=s * 40, z=-2, floor=True)
    fly = bits.Kit(uv, rects)
    fly.at(*HUB, 11).tube([(27, 0), (28.6, 0.8), (28.6, 8), (27, 8.8)], "steelgrey", "z", 40)
    fly.at(*HUB, 10.6).tube([(5.4, -0.6), (5.4, 0.6), (24, 0.6, "alu"), (24, 0.8)], "plate", "z", 32)
    # belt round flywheel and motor pulley: outer tangents
    (x0, y0), (x1, y1), r0, r1 = HUB, MOTOR, 29.0, 4.6
    d, th = math.dist(HUB, MOTOR), math.atan2(y1 - y0, x1 - x0)
    b = math.acos((r0 - r1) / d)
    pts = [
        (
            x0 + r0 * math.cos(th + b + (math.tau - 2 * b) * i / 24),
            y0 + r0 * math.sin(th + b + (math.tau - 2 * b) * i / 24),
        )
        for i in range(25)
    ]
    pts += [(x1 + r1 * math.cos(th - b + 2 * b * i / 6), y1 + r1 * math.sin(th - b + 2 * b * i / 6)) for i in range(7)]
    fly.at()
    mid = [sum(c) / len(pts) for c in zip(*pts, strict=True)]
    inner = [(x + (mid[0] - x) * 0.035, y + (mid[1] - y) * 0.035) for x, y in pts]
    n = fly._add(
        [(x, y, z) for z in (13, 17) for x, y in pts] + [(x, y, 13) for x, y in inner] + [(x, y, 17) for x, y in inner]
    )
    q = len(pts)
    for i in range(q):
        j = (i + 1) % q
        fly.poly([n + i, n + j, n + q + j, n + q + i], "belt")
        fly.poly([n + 3 * q + i, n + 3 * q + j, n + 2 * q + j, n + 2 * q + i], "belt")
        fly.poly([n + j, n + i, n + 2 * q + i, n + 2 * q + j], "belt")
        fly.poly([n + q + i, n + q + j, n + 3 * q + j, n + 3 * q + i], "belt")
    return [k.make("bits_stepper", m["bits"])], [fly.make("bits_fly", m["bits"])]


# --- power -------------------------------------------------------------------------


def transformer(m, uv):
    k = bits.Kit(uv)
    y = 92.0
    k.at(-4, y, 21.2).box(97.4, 79.4, 27, "coreedge")
    for i in range(16):
        k.at(-4, y, 21 + i * 1.75).box(98, 80, 1.25, "lam", floor=i == 0)
    for z0, h in ((48.9, 10), (12, 9)):
        k.at(-4, y, z0).box(46, 52, h - 3 if z0 > 30 else h, "winding", floor=True)
        if z0 > 30:
            k.at(-4, y, z0 + h - 3).box(46, 52, 3, "winding", taper=4)
        k.at(-4, y, z0)
        for s in (-1, 1):
            k.at(-4, y + s * 27.5, z0).box(54, 2.6, h + 1.4, "bobbin", floor=True)
    for sx in (-1, 1):
        k.at(-4 + sx * 40, y, 9.4).box(17, 92, 11.6, "steelgrey", floor=True)
        for sy in (-1, 1):
            k.at(-4 + sx * 41, y + sy * 33, 48.9).tube([(5, 0), (5, 0.8)], "brass", "z", 14)
            k.screw(3.4, 0.8, 2.4)
    for i, c in enumerate(("worange", "wblue", "wblue", "worange", "wgreen")):
        k.at().wire(
            [(4 + i * 3, y + 28, 52), (16 + i * 4, y + 44, 56), (44 + i * 2, y + 50, 50), (58 + i, y + 52, 56)],
            1.1,
            c,
            6,
        )
    return [k.make("bits_transformer", m["bits"])]


def inlet(m, uv, front):
    k = bits.Kit(uv)
    k.at(20.9, 160, 17).box(46, 24, 28, "plate", floor=True, taper=0.6)
    k.at(20.9, 173.5, 14).box(52, 1.4, 34, "plate", floor=True)
    k.at(20.9, 175.4, 21.5).box(27, 0.8, 18, "black", floor=True)
    k.at(61.4, 166, 21.5).box(15, 22, 28, "black", floor=True)
    for x in (-24.0,):
        k.at(x, 175, 37).tube([(7.4, 0), (7.4, -24), (5.4, -25), (5.4, -31)], "black", "y", 18)
        k.at(x, 172, 37).tube([(12.4, 0), (12.4, -3)], "brass", "y", 6)
    x = 20.9
    for i, (c, pts) in enumerate((
        ("black", [(x - 12, 148, 32), (x - 20, 136, 42), (-20, 138, 44), (-24, 145, 38)]), ("black", [(x + 10, 148, 30), (48, 138, 40), (58, 150, 36), (60, 156, 34)]),
        ("wgreen", [(x, 148, 38), (x - 4, 138, 50), (-40, 142, 40), (-52, 160, 12)]), ("black", [(-24, 146, 34), (0, 136, 36), (40, 140, 28), (62, 156, 28)]),
        ("white", [(x + 14, 148, 24), (x + 10, 140, 20), (x, 138, 16)]))):  # fmt: skip
        k.at().wire(pts, 1.3, c, 6)
    return [*front, k.make("bits_inlet", m["bits"])]


# --- the kit -----------------------------------------------------------------------


def case(m, arts):
    """The closed drive's pieces, sorted by what they are fixed to."""
    lid, base, power, socket, front = [], [], [], [], []
    where = {
        "shell": lid, "p_b1541": lid, "rim": lid, "d_emblem": lid, "p_rear1541": lid, "tray": base, "core": base, "foot": base,
        "led": base, "ledr": base, "face": front, "busy": front, "hub": front, "paddle": front, "dinring": socket, "dingroove": socket,
        "dinface": socket, "dinpins": socket,
    }  # fmt: skip
    for o in cbm.drive1541(m, arts, hollow=True):
        n = o.name.split(".")[0]
        if n == "inlet":  # the raised pad is moulded half on each shell
            low, high = geo.halve(o, "z", cbm.DP, 0.5)
            base.append(low)
            lid.append(high)
        else:
            where.get(n, power).append(o)
    for o in base:  # the lip and the edge of the base are open above inlet and fuse, so that the chassis lifts out
        n = o.name.split(".")[0]
        if n in ("tray", "core"):
            geo.cut(o, [geo.box("t", (19.8, 16, 8), (-24, B, 37), None, 0)], m["fd"])
        if n == "core":
            geo.cut(o, [geo.box("t", (29.4, 16, 8), (20.9, B, 37), None, 0)], m["fd"])
    for x, y in POSTS:
        base.append(geo.cylinder("post", 5.2, 5, cbm.DP - 0.6, "z", m["fd"], (x, y), 16))
        lid.append(geo.cylinder("post", 4.6, cbm.DP + 0.4, 92, "z", m["fd"], (x * 0.985, y * 0.985), 14))
    for x, y in ((-60, 110), (60, 110), (-60, -110), (60, -110), (0, 160)):
        base.append(geo.cylinder("post", 4, 5, 8, "z", m["fd"], (x, y), 14))
    return lid, base, power, socket, front


def open_kit(a, arts):
    m = materials(a)
    uv, rects = arts["in_uv"], arts["in"]
    lid, base, power, socket, front = case(m, arts)
    k = bits.Kit(uv)
    for x, y in POSTS:
        k.at(x, y, 4.6, 0, 180).screw(3.2, 0, 2)
        k.at(x, y, 4.6).tube([(1.6, 0), (1.6, 24), (0.4, 27)], "pin", "z", 10)
    screws = k.make("bits_screws", m["bits"])
    stp, fly = stepper(m, uv, rects)
    p1 = (S(58), D(165), ZB + 5)
    k = bits.Kit(uv)
    k.at(*p1).box(9, 17, 9, "white", floor=True, taper=0.3)
    plug1 = k.make("bits_plug", m["bits"])
    k = bits.Kit(uv)
    for x, y, n in lay.HEADERS[2:4]:
        k.at(S(y), D(x), ZB + 3.6).box(6, n * 2.54 + 1.6, 8, "white", floor=True, taper=0.3)
    plug2 = k.make("bits_plug2", m["bits"])
    ic = chips(m, uv, rects)
    pcb = [*board(m, uv, rects), *socket]
    mains = inlet(m, uv, power)
    mech = [*front, *frame(m, uv, rects)]
    for g in (lid, base, pcb, mains, mech):
        cbm.swatch(g, arts["swatch"], m["flat"])
    P, up = op.Part, op.move
    parts = [
        P("base", "Base", base, ao=(1024, 1024), note="Screw posts in the corners, the power lamp at the front."),
        P("screws_base", "Case screws", [screws], [up(1, (0, 0, -38), (0.4, 1))], note="Four screws from below hold the two halves together."),
        P("panel_lid", "Lid", lid, [up(2, (0, 0, 372))], ao=(1024, 1024), note="Upper half of the case, with ribs over the hot end at the back."),
        P("shield", "Shield", shield(m), [up(3, (0, 0, 292))], ao=(1024, 512), note="Perforated steel over the electronics. It keeps radio noise in and lets heat out."),
        P("mainboard", "Main board", pcb, [up(4, (0, 0, 178), (0.3, 1))], ao=(1024, 1024), mates=(),
          note="ASSY 250442, from 1984. The drive is a computer of its own: processor, memory and operating system."),
        P("chassis", "Chassis", chassis(m), [up(5, (0, 0, 78))], ao=(1024, 1024), note="Zinc-plated steel frame that carries everything inside."),
        P("drive_mech", "Disk mechanism", mech, [up(6, (0, -40, 0), (0, 0.3)), up(6, (0, -190, 0), (0.2, 1))], "chassis", ao=(1024, 1024),
          note="Mitsumi D500 for 5¼-inch disks. Turn the lever to clamp the disk."),
        P("transformer", "Transformer", transformer(m, uv), [up(6, (0, 0, 62), (0.1, 0.45)), up(6, (0, -52, 0), (0.35, 0.62))], "chassis", note="Turns mains voltage into 9 and 16 volts. It is why the drive runs warm."),
        P("power_inlet", "Mains inlet, switch and fuse", mains,
          [up(6, (0, -40, 0), (0.42, 0.6)), up(6, (0, 0, 58), (0.6, 0.8)), up(6, (0, 100, 0), (0.77, 1))], "chassis", note="The metal box behind the inlet filters noise from the mains."),
        P("board_servo", "Motor control board", servo(m, uv, rects), [up(7, (0, 0, 62))], "drive_mech", note="Keeps the disk turning at 300 revolutions a minute."),
        P("motor_spindle", "Drive motor", motor(m, uv, rects), [up(7, (0, 0, 74))], "drive_mech", note="Copal LC-177. Turns the disk through a rubber belt."),
        P("head", "Read and write head", head(m, uv), [up(7, (0, 0, 50), (0.1, 0.9))], "drive_mech", note="Slides on two rails over 35 tracks. One side of the disk only."),
        P("motor_stepper", "Stepper motor", stp, [up(7, (0, 0, -44))], "drive_mech", note="Moves the head from track to track, 1.8 degrees a step."),
        P("flywheel", "Flywheel and belt", fly, [up(7, (0, 0, -58), (0.1, 1))], "drive_mech", note="Its weight smooths out the speed of the disk."),
        P("cable_power", "Transformer plug", [plug1], [up(4, (0, 0, 12), (0, 0.18)), up(4, (42, 6, -20), (0.15, 0.4)), up(5, (0, 0, 78))], note="Brings the low voltages of the transformer to the board."),
        P("cable_drive", "Mechanism plugs", [plug2], [up(4, (0, 0, 12), (0, 0.18)), up(4, (-36, 0, -20), (0.15, 0.4)), up(5, (0, 0, 78)), up(6, (0, -120, 0), (0.2, 1))], note="They join the drive mechanism to the circuit board."),
    ]  # fmt: skip
    names = {
        "ic_cpu": ("6502 CPU", 34, "The same kind of processor as in the computer, at 1 MHz."),
        "ic_via": ("6522 VIA (two)", 26, "Input and output: the serial bus, the motors and the head."),
        "ic_array": ("Disk controller gate array", 34, "Turns pulses from the head into bytes and back."),
        "ic_rom": ("DOS ROMs", 26, "The disk operating system, 16 KB in two chips."),
        "ram": ("2 KB RAM", 34, "Buffers for disk sectors."),
        "ic_logic": ("Support logic", 14, "Clock, bus drivers, and amplifiers for the signal from the head."),
    }
    for n, (en, dz, note) in names.items():
        parts.append(P(n, en, ic[n], [up(8, (0, 0, dz))], "mainboard", note=note))
    many = [
        "#b0302a",
        "#d2b63a",
        "#2f8a52",
        "#d87440",
        "#1c1c1e",
        "#7a4a30",
        "#b0302a",
        "#d2b63a",
        "#2f8a52",
        "#d87440",
        "#1c1c1e",
        "#7a4a30",
    ]
    cables = [
        {"wires": ["#d67440", "#284296", "#284296", "#d67440"], "r": 1.0, "a": op.end("transformer", (60, 144, 56), (0.7, 0.3, 0.4), (0.5, 1.2, 0)),
         "b": op.end("cable_power", (p1[0], p1[1], p1[2] + 9), (0.2, 0, 1), (0, 3.6, 0))},
        {"wires": many, "r": 0.65, "a": op.end("drive_mech", (-60, 10, 40), (-0.2, 0.7, 0.6), (1.0, 0.5, 0)),
         "b": op.end("cable_drive", (S(1147), D(1280), ZB + 11.6), (-0.3, 0, 1), (0, 3.4, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["drive", "cables"], "cables": cables, "at": c64.AT_DRIVE,
            "motions": [up(1, (0, 0, 55), (0, 0.5))]}  # fmt: skip
