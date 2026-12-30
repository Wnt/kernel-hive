"""The Amiga 500's keyboard and disk drive as they are once taken out, with their plugs; used by open.py."""

import math

import bits
import geo
from machines.a500 import case as a500_case
from machines.a500 import layout as lay
from machines.a500.case import on, tilted

ZB = lay.ZB
KS = (12.4, 173.0)  # frame along the slope


def slab(name, pts, z, th, mat):
    return geo.prism(name, pts, "z", z, z + th, mat)


def upright(name, p, q, z0, z1, mat, th=0.6):
    """Wall from p to q in plan; z1 may be a pair: height at p and at q."""
    (x0, y0), (x1, y1) = p, q
    n = math.hypot(x1 - x0, y1 - y0)
    dx, dy = -(y1 - y0) / n * th, (x1 - x0) / n * th
    a, b = z1 if isinstance(z1, tuple) else (z1, z1)
    base = [(x0, y0), (x1, y1), (x1 + dx, y1 + dy), (x0 + dx, y0 + dy)]
    return geo.loft(
        name, [geo.xy(base, z0), [geo.Vector((x, y, z)) for (x, y), z in zip(base, (a, b, b, a), strict=True)]], mat
    )


FIELDS = [(-166, 16, 68, 14, 12, 12), (-162, -7, -9, -70, 11, 11)]  # holes: x range, y range, columns, rows


def keyboard(m, plates):
    """Black frame under the closed model's key plates, metal back with its small screws."""
    x0, x1 = -230.4, 229.8
    f = m["frame"]
    p = list(plates)
    for o in p:  # the closed model's plate runs on where the opened keyboard shows its controller board
        if max(v.co.y for v in o.data.vertices) > on(0, 140)[1] - 1:
            geo.cut(o, [tilted(geo.box("c", (40, 60, 8), (75, 153, -10), None, 0))], f)
    tray = [
        (x0, KS[0]),
        (x1, KS[0]),
        (x1, 161),
        (226.5, 161),
        (226.5, KS[1] - 4),
        (224.8, KS[1] - 4),
        (224.8, 122.8),
        (53.4, 122.8),
        (53.4, KS[1]),
        (x0, KS[1]),
    ]
    p.append(tilted(geo.prism("tray", tray, "z", -11.0, -6.6, f)))
    for s, at in (((459.6, 1.6, 6.2), (-0.3, KS[0] + 0.8, -11)), ((1.6, KS[1] - KS[0], 6.2), (x0 + 0.8, sum(KS) / 2, -11)), ((283.2, 1.6, 6.2), (-88.6, KS[1] - 0.8, -11)),
                  ((1.6, 148, 6.2), (x1 - 0.8, 86.4, -11)), ((171, 1.4, 5.4), (139, 123.4, -11))):  # fmt: skip
        p.append(tilted(geo.box("rim", s, at, f, 0.3, 1)))
    # metal back: ESTIMATE after two repair write-ups ("metal bottom", many small screws); its layout is not photographed
    back = geo.prism("back", geo.rrect(452, 154, 3, 3, -0.4, 92.6), "z", -12.2, -11.0, m["tin"])
    geo.cut(back, [geo.box("c", (173, 52, 4), (140, 149, -13.4), None, 0)], m["tin"])
    p.append(tilted(back))
    return p


def back_screws(k):
    for j, s in enumerate((20, 56, 92, 128, 162)):
        for i in range(9):
            x = -218 + i * 54.4 + (12 if j % 2 else 0)
            if s > 118 and x > 46 or x > 224:
                continue
            q = on(x, s, -12.2)
            k.at(*q, 0, 0, 180 + a500_case.SLOPE).tube([(2.4, 0), (2.4, 0.5), (1.8, 1.0)], "solder", "z", 10)
            k.box(2.2, 0.5, 0.05, "black", z=1.0)
            k.box(0.5, 2.2, 0.05, "black", z=1.0)


def key_board(uv, rects, mat):
    """Controller board of the keyboard (Mitsumi, 6570-036); places from the picture straight above it."""
    k = bits.Kit(uv, rects)
    X0, X1, S0, S1 = 55.0, 223.6, 124.6, 170.4

    def at(x, s, turn=0, h=-9.4):
        k.at(*on(x, s, h), 0, 0, a500_case.SLOPE)
        k.m = k.m @ bits.Matrix.Rotation(math.radians(turn), 4, "Z")
        return k

    at((X0 + X1) / 2, (S0 + S1) / 2, 0, -11).box(X1 - X0, S1 - S0, 1.6, "keypcb", floor=True)

    def u(px):  # noqa: E306
        return 56.5 + (px - 965) * (166.0 / 512)

    def v(py):
        return 169.6 - (py - 540) * (44.0 / 114)

    at(u(1080), v(580), 90).dip(40, 15.24, "kbd")
    at(u(1250), v(617), 90).dip(14, 7.62, "chipSN74LS38N")
    at(u(1352), v(618), 90).dip(14, 7.62, "chipMC1488P")
    at(u(1362), v(565), 180).dip(8, 7.62, "chipNE555P")
    at(u(1000), v(616)).label("mitsumi", 22, 4, 9, 0, 0.05)
    at(u(1127), v(643)).box(44, 6.4, 5.2, "white", taper=0.3)  # socket of the membrane's tail
    k.box(41, 5.4, 0.4, "teal", 0, -5.4, 1.2)
    for i in range(30):
        k.box(0.7, 5.6, 0.1, "solder", (i - 14.5) * 1.33, -5.4, 1.62)
    for i, (px, py, t) in enumerate(((1177, 588, 90), (1311, 567, 90), (1337, 588, 0), (1293, 616, 90), (1330, 643, 0), (1390, 585, 0), (1397, 610, 90), (1424, 565, 90), (1434, 565, 90),
                                     (1170, 636, 90), (1190, 643, 0))):  # fmt: skip
        at(u(px), v(py), t).axial(6.2, 1.15, 10, strip=f"res{i % 4}")
    for px, py, t in (
        (1043, 580, 90),
        (1163, 590, 90),
        (1208, 563, 0),
        (1282, 568, 0),
        (1277, 579, 0),
        (1260, 594, 0),
        (1212, 620, 90),
        (1286, 610, 90),
        (1306, 620, 90),
        (1415, 643, 0),
    ):
        at(u(px), v(py), t).wire([(-4, 0, 0), (-4, 0, 0.7), (4, 0, 0.7), (4, 0, 0)], 0.4, "solder")
    for px, py, col in ((1141, 609, "blue"), (1172, 570, "red"), (1329, 558, "red"), (1333, 597, "red"), (1213, 592, "amber"), (1220, 592, "amber"), (1395, 555, "amber"), (1396, 571, "amber"),
                        (1191, 584, "disc"), (1337, 560, "disc"), (1390, 620, "disc"), (1372, 632, "disc")):  # fmt: skip
        at(u(px), v(py)).tube([(1.4, 0.6), (2.5, 2.0), (2.5, 4.0), (1.2, 5.2)], col, "z", 10)
    for px in (1184, 1275):
        at(u(px), v(637 if px == 1184 else 644)).box(4.6, 3.6, 4.8, "transistor", z=1.4)
    at(u(1242), v(640)).box(7.6, 5.6, 3.2, "white")
    for s in (142.3, 134.0):  # clear bars that bring the light to the two slots of the top case
        at(209.4, s).box(17.6, 2.6, 4.4, "white", taper=0.2)
        k.box(4, 2.8, 3.2, "red" if s > 140 else "black", -10.6, 0)
    at(218.6, 164).box(8, 9, 0.8, "solder")
    for i in range(5):  # braided earth strap: rises from its pad and folds back over the rear edge
        q = (i - 2) * 1.5
        at(214, 160).wire(
            [
                (q - 1, 0, 0.8),
                (q - 0.6, 3, 2.4 + 0.3 * (i % 2)),
                (q, 7, 3.0),
                (q + 0.4, 10.4, 1.4 + 0.3 * (i % 2)),
                (q + 0.6, 12, -2),
            ],
            0.95,
            ("capgrey", "solder")[i % 2],
            6,
        )
    for i, c in enumerate(LEAD):  # the lead's wires where they are soldered in
        q = (i - 3.5) * 2.2
        at(174 + q, 164.4).wire([(0, 0, 0), (0, 0.3, 1.6), (0, 5.4, 1.5), (0, 8.4, -1.2)], 0.62, c, 6)
    return k.make("bits_keypcb", mat)


LEAD = ("black", "red", "amber", "wirered", "cream", "teal", "blue", "disc")
WIRES = ["#1c1c1e", "#c0392b", "#d9822b", "#8e2f2f", "#e2c23a", "#2f7f5b", "#2d4f9a", "#7a4b8a"]

# --- floppy drive ------------------------------------------------------------------

FD = (72.0, 222.0, 25.0, 127.6, 19.6, 49.5)


def drive(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = FD
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    tub = geo.box("tub", (x1 - x0, y1 - y0, 21), (cx, cy, z0 + 1.2), m["tin"], 0.6, 1)
    geo.cut(tub, [geo.box("c", (x1 - x0 - 8, y1 - y0 - 6, 4), (cx, cy, z0), None, 0)], m["void"])
    top = geo.prism("cover", geo.rrect(x1 - x0 + 1.0, y1 - y0 + 1.0, 1.2, 2, cx, cy), "z", 34, z1, m["tin"], 0.7, 2)
    ring = geo.prism("c", geo.rrect(61, 40, 5, 5, 136, 76.5), "z", z1 - 0.7, z1 + 2, None)
    geo.cut(ring, [geo.prism("c", geo.rrect(55.6, 34.6, 3.4, 5, 136, 76.5), "z", z1 - 3, z1 + 4, None)])
    geo.cut(top, [ring], m["press"])
    geo.cut(top, [geo.prism("c", geo.rrect(17, 16, 2, 4, 90.5, 57), "z", z1 - 6, z1 + 2, None)], m["void"])
    geo.cut(
        top,
        [
            geo.box("c", (0.5, 100, 2), (211, cy, z1 - 0.4), None, 0),
            geo.box("c", (0.5, 100, 2), (214.4, cy, z1 - 0.4), None, 0),
        ],
        m["tin"],
    )
    geo.cut(top, [geo.box("c", (6, 92, 4.6), (x1, 75, 40.4), None, 0)], m["void"])  # disk slot
    p = [tub, top]
    k = bits.Kit(uv, rects)
    k.at(136, 77.6, z1 + 0.06, 0).label("drive", 24.6, 13)
    # looking in through the square hole: board and parts
    k.at(90.5, 57, z1 - 5.9).box(15, 14, 0.4, "fdpcb")
    k.box(5, 7, 3, "black", -3, 1, 0.4)
    k.box(4, 3, 4, "plate", 3.6, 3, 0.4)
    # flank to the front: slots, tabs, guide pin
    k.at(cx, y0 - 0.55, 0)
    for u, w, z, h, c in (
        (-10, 24, 27, 2.0, "black"),
        (24, 6, 29, 5, "black"),
        (40, 18, 25, 1.6, "black"),
        (-45, 9, 26, 4, "dimple"),
        (58, 5, 24, 5, "dimple"),
    ):
        k.box(w, 0.2, h, c, u, 0, z)
    # left end: black 34-pin connector low, white 4-pin power connector at the rear
    k.at(x0 - 0.2, 53, z0 + 3).box(7.4, 49, 8.4, "black", -2.6)
    for i in range(17):
        for z in (2.6, 5.2):
            k.box(4, 0.7, 0.7, "gold", -6.0, (i - 8) * 2.54, z)
    k.at(x0 - 0.2, 87.6, z0 + 5).box(6, 12, 6, "white", -2.0)
    for i in range(4):
        k.box(4, 0.8, 0.8, "pin", -5.4, (i - 1.5) * 2.54, 2.6)
    # underneath: green board with the flat spindle motor (a later drive of the same kind shows it, so ESTIMATE for this one)
    k.at(cx, cy, z0 + 0.6, 0, 0, 180).box(x1 - x0 - 9, y1 - y0 - 7, 1.0, "fdpcb", z=-1.0)
    k.tube([(26, 0), (26, 1.2), (25, 1.6), (25.2, 1.6), (6, 1.6), (4.5, 2.2)], "plate", "z", 40)
    for i in range(12):
        a = math.radians(i * 30)
        k.box(3, 3, 0.05, "black", 18 * math.cos(a), 18 * math.sin(a), 1.62)
    for u, v, w, d, h in (
        (-48, 20, 14, 9, 1.6),
        (-50, -18, 11, 11, 1.6),
        (46, 24, 10, 7, 1.4),
        (48, -14, 7, 12, 1.4),
        (-28, 36, 8, 5, 1.2),
    ):
        k.box(w, d, h, "chip", u, v)
    for i in range(34):
        k.box(
            1.8,
            1.0,
            0.7,
            ("amber", "black", "solder")[i % 3],
            -60 + (i * 37) % 122,
            (-40, 39, -33)[i % 3] + (i * 7) % 5,
        )
    for u, v in ((-63, -42), (63, -42), (-63, 42), (63, 42), (0, 41)):
        k.at(cx + u, cy + v, z0 + 0.6, 0, 0, 180).screw(2.3, 0, 1.2)
    k.at(225, 281.5 - 165, 29).box(9, 5, 3, "plate")  # stem of the eject button
    p.append(k.make("bits_drive", m["bits"]))
    return p


# --- plugs ----------------------------------------------------------------------


def plugs(uv, rects, mat):
    fx, fy, n, _ = lay.HEADERS["FLOPPY"]
    cx = fx + (n - 1) * 1.27
    k = bits.Kit(uv, rects)
    k.at(cx, fy - 1.27, ZB + 3.0).box(n * 2.54 + 7, 5.8, 6.4, "black")
    k.box(n * 2.54 + 5, 5.2, 1.4, "ribbon", z=6.4)
    k.box(n * 2.54 + 7, 5.8, 2.6, "black", z=7.8)
    ribbon = k.make("bits_ribbon", mat)
    k = bits.Kit(uv, rects)
    px, py, n, _ = lay.HEADERS["POWER"]
    k.at(px + 3.81, py, ZB + 2.7).box(n * 2.54 + 1.6, 5.4, 7.4, "white")
    for i, c in enumerate(("wirered", "black", "black", "disc")):
        k.at(px + i * 2.54, py, ZB + 10).wire([(0, 0, -1), (0, 0, 3)], 0.6, c, 6)
    power = k.make("bits_power", mat)
    k = bits.Kit(uv, rects)
    qx, qy, n, _ = lay.HEADERS["KB"]
    k.at(qx + (n - 1) * 1.27, qy, ZB + 2.7).box(n * 2.54 + 1, 3.4, 10, "black")
    for i, c in enumerate(LEAD):  # the wires rise through the slot of the shield and bend to the front right
        k.at(qx + i * 2.54, qy, ZB + 12).wire(
            [(0, 0, 0), (0, 0, 8), (0.6, -0.5, 13), (2.6, -2.2, 17.4), (6.4, -5.4, 20)], 0.62, c, 6
        )
    return {"cable_drive": [ribbon, power], "cable_keyboard": [k.make("bits_kbplug", mat)]}


# --- everything -------------------------------------------------------------------
