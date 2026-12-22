"""What stands on the VIC-20's main board: the board itself, small parts, chips, the sheets over the power supply and the
connectors, all at the places in vic20_layout.py. Desk mm; vic20_open.py puts the parts together and moves them.
"""

import math

import bits
import geo
import pipeline as pl
from machines import vic20_layout as lay
from machines import vic20_ports as ports
from machines.vic20_layout import PXMM, ZB, X, Y

CX, CY = lay.AT
MATS, UV, RECTS = {}, {}, {}


def materials(a):
    return {
        "board": pl.material("board", "#ffffff", 0.4, tex=f"{a}/vic20_board.png"),
        "bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/vic20_inside.png"),
        "sink": pl.material("sink", "#2a282b", 0.42, 0.35),
        "foil": pl.material("foil", "#c9c8c6", 0.3, 0.85),
        "card": pl.material("card", "#a49b87", 0.8),
        "case": pl.material("case_in", "#cfc7b2", 0.55, normal=0.2, grain=a),
        "dark": pl.material("frame", "#1d1c1d", 0.42),
    }


def kit():
    return bits.Kit(UV, RECTS)


def made(k, name):
    return k.make("bits_" + name, MATS["bits"])


# --- main board ---------------------------------------------------------------


def board():
    ob = geo.prism("bits_board", [(X(x), Y(y)) for x, y in reversed(lay.BOARD)], "z", ZB - lay.THICK, ZB, MATS["board"])
    tools = [
        geo.box("t", ((x1 - x0) / PXMM, (y1 - y0) / PXMM, 6), (X((x0 + x1) / 2), Y((y0 + y1) / 2), ZB - 4), None, 0)
        for x0, y0, x1, y1 in lay.CUTOUTS
    ]
    tools += [geo.cylinder("t", r / PXMM, ZB - 4, ZB + 2, "z", None, (X(x), Y(y)), 20) for x, y, r in lay.HOLES]
    geo.cut(ob, tools)
    ob.name = "bits_board"
    art = pl.layer(ob.data, "art").data
    w, h = lay.BW[1] - lay.BW[0], lay.BH[1] - lay.BH[0]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            u = ((c.x - CX - 0.3) * PXMM + 1173 - lay.BW[0]) / w
            v = ((98.0 + CY - c.y) * PXMM + 25 - lay.BH[0]) / h
            if f.normal.z > 0.5:
                art[li].uv = (u, 1 - v / 2)
            elif f.normal.z < -0.5:
                art[li].uv = (u, 0.5 - v / 2)
            else:
                art[li].uv = (0.93, 1 - 0.36 / 2)
    return ob


def at(k, x, y, z=ZB, *turn):
    return k.at(X(x), Y(y), z, *turn)


def small_parts():
    k = kit()
    for i, (kind, _, x, y, turned) in enumerate(lay.AXIAL):
        at(k, x, y, ZB, 90 * turned)
        if kind == "r":
            k.axial(6.4, 1.2, 13.6, strip=f"res{i % 4}")
        elif kind == "b":
            k.axial(6.6, 1.7, 13.6, "ferrite")
        elif kind == "d":
            k.axial(5.0, 1.1, 13.6, strip="diode")
        elif kind == "g":
            k.axial(8.6, 1.9, 13.6, strip="coilg")
    for i, (_, x, y, turned, dia) in enumerate(lay.DISCS):
        at(k, x, y, ZB, 90 * turned).disc(dia, 24 + i * 37 % 40)
    for i, (_, x, y, dia, h, col) in enumerate(lay.CANS):
        at(k, x, y, ZB, i * 77, 0, (i * 13 % 9) - 4).can(dia, h, col)
    for x, y, turn in lay.TO92:
        at(k, x, y, ZB, turn).tube([(2.3, 2.6), (2.3, 7.2)], "transistor", "z", 12)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 2.6), (q, 0, -0.2)], 0.25)
    for x, y, col in lay.TRIMMERS:
        at(k, x, y).tube([(4.4, 0.4), (4.4, 4.6), (3.9, 5.0), (3.4, 5.0, "ivory"), (3.4, 5.5, "ivory")], col, "z", 16)
        k.box(5.4, 1.0, 0.04, "white", z=5.5)
    x, y = lay.CRYSTAL
    at(k, x, y).box(10.6, 4.4, 12.4, "crystal", z=0.6, taper=0.4)
    x, y = lay.Q1  # flat power transistor, its tab to the left
    at(k, x + 4, y, ZB + 0.3, 90).box(10.2, 15.6, 1.3, "plate", y=4.4)
    at(k, x + 4, y, ZB + 0.3, 90).tube([(1.8, 1.31), (1.8, 1.33)], "darkgreen", "z", 12)
    k.v[-24:] = [v + geo.Vector((-9.4, 0, 0)) for v in k.v[-24:]]
    at(k, x + 4, y, ZB + 0.3, 90)
    n = k._add(
        [
            (-5.1, -4.8, 1.3),
            (5.1, -4.8, 1.3),
            (5.1, 4.4, 1.3),
            (-5.1, 4.4, 1.3),
            (-4.8, -4.5, 4.6),
            (4.8, -4.5, 4.6),
            (4.8, 4.1, 4.6),
            (-4.8, 4.1, 4.6),
        ]
    )
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], "transistor")
    u0, v0, u1, v1 = RECTS["d880"][0]
    k.poly([n + 4, n + 5, n + 6, n + 7], [(u0, v1), (u0, v0), (u1, v0), (u1, v1)])
    for q in (-2.54, 0, 2.54):
        k.wire([(q, -4.6, 2.4), (q, -8.6, 2.4), (q, -9.2, -0.4)], 0.45)
    return [made(k, "small")]


def power_parts():
    """Fuse, choke, rectifier, the large capacitor and the plug headers."""
    k = kit()
    x, y, ln, dia = lay.C39
    r, h = dia / 2, ln / 2
    at(k, x, y, ZB + r + 0.4, 90)
    k.tube(
        [
            (r * 0.8, -h, "chip"),
            (r, -h + 0.6),
            (r, -h + 1.8),
            (r * 0.94, -h + 2.6),
            (r, -h + 3.4),
            (r, h - 0.6, "capgrey"),
            (r * 0.8, h, "chip"),
        ],
        "capgrey",
        "x",
        24,
        "cap4700",
    )
    k.tube([(r * 0.8, -h - 0.05), (r * 0.8, -h + 0.1)], "chip", "x", 24)
    for s, end in ((-1, 26.4), (1, 26.0)):
        k.wire([(s * h, 0, 0), (s * (end - 1.2), 0, 0), (s * end, 0, -1.4), (s * end, 0, -r - 0.6)], 0.5)
    x, y = lay.FUSE
    at(k, x, y, ZB + 6.4, 90).tube(
        [(2.6, -10, "pin"), (2.6, -4.6), (2.5, 4.6, "pin"), (2.6, 10, "pin")], "glass", "x", 14
    )
    for s in (-1, 1):
        at(k, x, y + s * 46).box(8.2, 5.6, 0.5, "bronze")
        for e in (-1, 1):
            k.box(0.6, 5.6, 8.4, "bronze", x=e * 3.2, z=0.5)
            k.box(1.2, 5.6, 1.4, "bronze", x=e * 3.6, z=8.2)
    x, y = lay.CHOKE  # ring standing on edge, two windings
    ring, n = [], 16
    for i in range(n + 1):
        a = math.tau * i / n
        ring.append((0, 5.4 * math.cos(a), 7.6 + 5.4 * math.sin(a)))
    at(k, x, y, ZB, -8).wire(ring, 1.7, "toroid", 8)
    for i in range(18):  # two windings; the core is bare at the top and the bottom
        a = math.radians((-58 + i * 14.5) if i < 9 else (122 + (i - 9) * 14.5))
        c, s = math.cos(a), math.sin(a)
        loop = [
            (2.3 * math.cos(b), (5.4 + 2.3 * math.sin(b)) * c, 7.6 + (5.4 + 2.3 * math.sin(b)) * s)
            for b in (math.tau * j / 8 for j in range(9))
        ]
        k.wire(loop, 0.55, "coil", 5)
    at(k, x, y).wire([(0, 12, 0), (1, 10, 5), (4, 6, 9), (9, 3, 6), (10.6, 3, -0.2)], 0.45, "coil")
    k.wire([(0, -11, 0), (1, -9, 4), (6, -11, 3), (10.6, -12, -0.2)], 0.45, "coil")
    x, y = lay.BRIDGE
    at(k, x, y).box(19.2, 19.2, 6.6, "black", z=5.4, taper=0.4)
    k.box(14.6, 14.6, 0.05, "paste", z=12.0)
    k.tube([(2.4, 12.05), (2.4, 12.1)], "black", "z", 14)
    for a in (-1, 1):
        for b in (-1, 1):
            k.wire([(a * 7.1, b * 7.1, 5.6), (a * 7.1, b * 7.1, -0.4)], 0.65)
    header(k, *lay.CN1, 0)
    header(k, *lay.CN2, 0)
    x, y = lay.CN3  # lies down, its three pins point to the rear
    at(k, x, y).box(10.4, 5.0, 5.4, "ivory")
    k.box(8.0, 9.0, 1.2, "ivory", y=6.8)
    for q in (-2.54, 0, 2.54):
        k.wire([(q, 2.4, 3.0), (q, 11.6, 3.0)], 0.36)
    x, y = lay.KEYHEADER
    at(k, x, y).box(4.6, 50.8, 2.6, "socket")
    for i in range(20):
        k.box(0.64, 0.64, 6.2, "pin", y=(i - 9.5) * 2.54, z=2.6)
    # regulator's two sockets and the insulators under the lugs of the tray stay on the board
    for q in (547, 612):
        at(k, 1712, q).tube([(1.5, 0), (1.5, 0.9), (0.8, 0.9, "black"), (0.8, 0.7, "black")], "pin", "z", 10)
    for q in lay.TRAY["lugs"]:
        at(k, q, 490).box(10.6, 20, 0.7, "fibre")
    return [made(k, "power")]


def header(k, x, y, turn):
    """Two-pin plug header with its latch."""
    at(k, x, y, ZB, turn).box(8.0, 5.6, 3.2, "ivory")
    k.box(5.0, 1.0, 9.0, "ivory", y=-2.6, z=0.2)
    for q in (-1.27, 1.27):
        k.box(0.64, 0.64, 8.4, "pin", x=q, z=3.2)


def sockets():
    k = kit()
    for _, _, x, y, pins, wide, turn, socket, _ in lay.CHIPS:
        ln, w = pins / 2 * 2.54, 15.24 if wide else 7.62
        at(k, x, y, ZB, turn)
        for s in (-1, 1):
            if socket:
                k.box(3.4, ln + 0.6, 3.6, "socket", x=s * w / 2)
                k.box(w - 3.4, 2.4, 3.0, "socket", y=s * (ln / 2 - 0.9))
                for i in range(pins // 2):
                    k.box(1.1, 1.3, 0.05, "pin", x=s * w / 2, y=-ln / 2 + 1.27 + i * 2.54, z=3.6)
    return made(k, "sockets")


def chips():
    out = {}
    for part, ref, x, y, pins, wide, turn, socket, _ in lay.CHIPS:
        k = out.setdefault(part, kit())
        at(k, x, y, ZB, turn).dip(pins, 15.24 if wide else 7.62, ref, False, 3.6 if socket else 0)
    return {n: [made(k, n)] for n, k in out.items()}


# --- sheets over the power supply -----------------------------------------------


def sheet(name, path, x0, x1, t, tools=(), mat="sink"):
    """Bent sheet: `path` is (row px, mm over the board) of its lower face, run from column x0 to x1 (px)."""
    low = [geo.Vector((Y(p), ZB + z)) for p, z in path]
    high = []
    for i, p in enumerate(low):
        a = (p - low[i - 1]).normalized() if i else None
        b = (low[i + 1] - p).normalized() if i + 1 < len(low) else None
        a, b = a or b, b or a
        n = geo.Vector((a.y, -a.x)) + geo.Vector((b.y, -b.x))
        n.normalize()
        high.append(p + n * (t / max(n.dot(geo.Vector((a.y, -a.x))), 0.5)))
    ob = geo.prism(name, [tuple(p) for p in low + high[::-1]], "x", X(x0), X(x1), MATS[mat])
    for group in tools:
        geo.cut(ob, group)
    geo.shade(ob, math.radians(34))
    return ob


def hole(x0, y0, x1, y1, r=0.0):
    w, h = (x1 - x0) / PXMM, (y1 - y0) / PXMM
    at_ = (X((x0 + x1) / 2), Y((y0 + y1) / 2))
    if r:
        return geo.prism("t", geo.rrect(w, h, r, 4, *at_), "z", ZB - 8, ZB + 45, None)
    return geo.box("t", (w, h, 60), (*at_, ZB - 8), None, 0)


def bore(x, y, mm):
    return geo.cylinder("t", mm, ZB - 8, ZB + 45, "z", None, (X(x), Y(y)), 18)


def upper_sink():
    s = lay.UPPER
    y0, y1 = s["y"]
    x0, x1 = s["x"]
    r0, r1, low = s["roll"]
    top, z = s["z"], s["low"]
    roll = [
        (y1 + (low - y1) * math.sin(math.pi / 2 * i / 7), z + (top - z) * math.cos(math.pi / 2 * i / 7))
        for i in range(8)
    ]
    path = [
        (y0 - 1, top - 3.0),
        (y0, top - 0.6),
        (y0 + 4, top),
        *roll,
        (low + 8, z),
        (s["bend"], z),
        (s["bend"] + 18, z + 2.6),
        (s["end"], z + 2.6),
    ]
    n0, n1, wide = s["neck"]
    w0, w1 = s["wide"]
    big = 2600
    ob = sheet("sink_a", path, x0, x1, 1.2, [
        [hole(1000, y1 + 1, r0, low + 4), hole(r1, y1 + 1, big, low + 4)],
        [hole(1000, low + 2, n0, wide), hole(n1, low + 2, big, wide)],
        [hole(1000, wide - 2, w0, 1000), hole(w1, wide - 2, big, 1000)],
        [hole(a, q - 12, b, q + 12, 2.0) for q in s["rows"] for a, b in s["slots"]] + [bore(1636, 578, 2), bore(1812, 578, 2), bore(1712, 547, 3), bore(1712, 612, 3)],
    ])  # fmt: skip
    return [ob]


def lower_sink():
    s = lay.LOWER
    y0, y1 = s["y"]
    x0, x1 = s["x"]
    z, f = s["z"], s["foot"]
    path = [(y0, z), (s["bend"], z), (s["bend"] + 24, f), (s["end"], f)]
    sx, sy = s["step"]
    a, b, n = s["slot_x"]
    c, d = s["slot_y"]
    r = 60
    corner = [
        (X(sx), Y(y0 - 30)),
        *[
            (X(sx + r - r * math.cos(math.radians(q))), Y(sy - r + r * math.sin(math.radians(q))))
            for q in (0, 22, 45, 68, 90)
        ],
        (X(2400), Y(sy)),
        (X(2400), Y(y0 - 30)),
    ]
    front = [
        (X(1200), Y(y1)),
        *[
            (X(s["leg"] - r + r * math.sin(math.radians(q))), Y(y1 + r - r * math.cos(math.radians(q))))
            for q in (0, 22, 45, 68, 90)
        ],
        (X(s["leg"]), Y(1200)),
        (X(1200), Y(1200)),
    ]
    slots = [hole(a + (b - a) * i / (n - 1) - 12, c, a + (b - a) * i / (n - 1) + 12, d, 2.0) for i in range(n)]
    ob = sheet("sink_b", path, x0, x1, 1.2, [
        [geo.prism("t", corner, "z", ZB, ZB + 40, None)],
        [geo.prism("t", front, "z", ZB, ZB + 40, None)],
        [*slots, hole(*s["window"])],
    ])  # fmt: skip
    k = kit()
    at(k, *lay.BRIDGE, ZB + z + 1.2).tube([(3.1, 0), (3.1, 2.2), (0, 2.2)], "plate", "z", 6)
    k.tube([(1.5, 2.2), (1.5, 4.4), (0, 4.4)], "plate", "z", 12)
    tab = geo.box("tab", (1.2, 9, 5.4), (X(x1) - 0.6, Y(812), ZB + z - 5.2), MATS["sink"], 0.3, 1)
    return [ob, tab, made(k, "nut")]


def tray():
    s = lay.TRAY
    y0, y1 = s["y"]
    x0, x1 = s["x"]
    z = s["z"]
    ob = sheet("tray", [(y0, z), (y1, z)], x0, x1, 1.0)
    out = [ob]
    for x in (x0 + 3, x1 - 3):
        out.append(
            geo.box("wall", (1.0, (y1 - y0) / PXMM, z - 0.8), (X(x), Y((y0 + y1) / 2), ZB + 0.8), MATS["sink"], 0)
        )
    for x in s["lugs"]:
        path = [(y1 - 4, z), (y1 + 4, z), (y1 + 14, z - 2), (y1 + 40, 3.2), (y1 + 52, 1.0), (s["lug_end"], 1.0)]
        out.append(sheet("lug", path, x - 28, x + 28, 1.0, [[bore(x, 497, 1.9)]]))
    k = kit()
    a, b, c, d = s["pad"]
    at(k, (a + c) / 2, (b + d) / 2, ZB + 11).box((c - a) / PXMM, (d - b) / PXMM, z - 11, "felt", floor=True)
    for x in s["lugs"]:
        at(k, x, 497, ZB + 2.0).screw(2.7, 0, 1.6)
    return [*out, made(k, "tray")]


def regulator():
    """TO-3 can: oval flange, cap, two leads and its two screws."""
    x, y = X(lay.TO3[0]), Y(lay.TO3[1])
    z = ZB + lay.UPPER["low"] + 1.3
    pts = []
    for a in range(0, 360, 12):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        pts.append((c, s))
    hull = []
    for cx, r in ((15.0, 4.3), (0.0, 12.9), (-15.0, 4.3)):
        hull += [(x + cx + r * c, y + r * s) for c, s in pts]
    k = kit()
    ring = convex(hull)
    n = k._add([(px - k.m.translation.x, py - k.m.translation.y, z + q) for q in (0, 1.5) for px, py in ring])
    m = len(ring)
    for i in range(m):
        j = (i + 1) % m
        k.poly([n + i, n + j, n + m + j, n + m + i], "plate")
    k.poly([n + m + i for i in range(m)], "plate")
    k.poly([n + i for i in reversed(range(m))], "plate")
    k.at(x, y, z + 1.5).tube([(10.6, 0), (10.6, 0.5), (9.9, 0.7), (9.9, 6.0), (9.2, 6.9), (7.6, 7.2)], "plate", "z", 28)
    k.label("lm323", 9.4, 4.4, z=7.22)
    for s in (-1, 1):
        k.at(x + s * 15, y, z + 1.5).screw(2.6, 0, 1.6)
        k.at(X(1712), y + s * 5.45, 0).tube([(0.55, ZB - 3.4), (0.55, z)], "pin", "z", 8)
    return [made(k, "vr1")]


def convex(pts):
    pts = sorted(set((round(a, 4), round(b, 4)) for a, b in pts))
    out = []
    for run in (pts, pts[::-1]):
        half = []
        for p in run:
            while (
                len(half) > 1
                and (half[-1][0] - half[-2][0]) * (p[1] - half[-2][1])
                - (half[-1][1] - half[-2][1]) * (p[0] - half[-2][0])
                <= 0
            ):
                half.pop()
            half.append(p)
        out += half[:-1]
    return out


# --- connectors -----------------------------------------------------------------


def cartridge():
    """44-contact edge socket, blue-green; its bent leads go into two rows of holes."""
    s = lay.CART
    k = kit()
    x0, x1 = s["x"]
    b0, b1 = s["body"]
    y0, y1 = s["y"]
    h = s["h"]
    yb, d = Y(y0), (y1 - y0) / PXMM
    cx = (b0 + b1) / 2
    k.at(X(cx), yb - d / 2, ZB + 0.3).box((b1 - b0) / PXMM, d, h - 0.3, "teal", floor=True)
    for a, b in ((x0, b0), (b1, x1)):
        k.at(X((a + b) / 2), yb - 4.5, ZB + 0.3).box((b - a) / PXMM, 9.0, h - 0.3, "teal", floor=True)
        k.at(X((a + b) / 2), Y(s["ear"]) + 3.2, ZB + 0.3).box((b - a) / PXMM, 6.4, h * 0.55, "teal")
        k.tube([(1.7, h * 0.55), (1.7, h * 0.55 + 0.03)], "black", "z", 12)
    p0, step, rows = s["pins"]
    mid = ZB + h / 2 + 0.2
    k.at(X(cx), yb + 0.02, mid - 1.4).box(89, 0.12, 2.8, "black", floor=True)
    for i in range(22):
        x = X(p0 + step * i)
        for e, row in ((1, rows[1]), (-1, rows[0])):
            k.at(x, yb + 0.06, mid + e * 2.3 - 1.1).box(2.4, 0.1, 2.2, "chip", floor=True)
            k.at(x, yb + 0.1, mid + e * 1.6 - 1.2).box(0.8, 0.14, 2.4, "bronze", floor=True)
            a = yb - d + 0.4
            k.at().wire(
                [
                    (x, a, mid + e * 2.0),
                    (x, Y(row) + 1.4, mid + e * 2.0),
                    (x, Y(row), mid + e * 2.0 - 1.4),
                    (x, Y(row), ZB - 2.2),
                ],
                0.5,
            )
    return [made(k, "cart")]


def side_bodies():
    """What stands on the board behind the side panel."""
    k = kit()
    b = lay.SIDE

    def body(name, h, col, z=0.0, taper=0.0, trim=(0, 0)):
        x0, x1, y0, y1 = b[name]
        x1 = min(x1, 2324)
        k.at(X((x0 + x1) / 2), Y((y0 + y1) / 2), ZB + z).box(
            (x1 - x0) / PXMM - trim[0], (y1 - y0) / PXMM - trim[1], h, col, taper=taper, floor=True
        )

    body("port", 11.6, "black", 0.3, 0.3, (0, 12))
    body("port", 2.0, "black", 0.3)
    for i in range(9):
        x = X(2243 + (i % 2) * 14)
        k.at(0, 0, 0).wire(
            [(X(2262), Y(562 + i * 7), ZB + 5), (x, Y(562 + i * 7), ZB + 5), (x, Y(562 + i * 7), ZB - 0.6)], 0.3
        )
    for y in (505, 654):
        at(k, 2262, y, ZB + 2.3).screw(2.6, 0, 1.6)
    body("switch", 10.2, "black", 0.3)
    x0, x1, y0, y1 = b["switch"]
    k.at(X(2300), Y((y0 + y1) / 2), ZB + 0.2).box(6.4, 13.4, 10.6, "bronze")
    for y in (397, 438):
        k.at().wire([(X(2270), Y(y), ZB + 5), (X(2240), Y(y), ZB + 4.4), (X(2232), Y(y), ZB - 0.6)], 0.5, "pin")
    body("inlet", 19.0, "black", 0.3, 0.5)
    x0, _, y0, y1 = b["inlet"]
    k.at(X(x0) - 3.2, Y((y0 + y1) / 2), ZB + 0.3).box(6.4, 21, 14.4, "black", taper=0.3)
    for y in (154, 245):
        k.at(X(2268), Y(y), ZB).box(2.4, 0.8, 9, "pin")
    # feet of the panel reach under the edge of the board
    out = [made(k, "side")]
    for (x, y), (y0, y1) in zip(lay.FEET, ((270, 336), (672, 736)), strict=True):
        x0, x1 = X(x) - 6.2, CX + ports.XF - 1.0
        out.append(
            geo.box(
                "foot",
                (x1 - x0, (y1 - y0) / PXMM, 1.0),
                ((x0 + x1) / 2, Y((y0 + y1) / 2), ZB - lay.THICK - 1.05),
                MATS["sink"],
                0,
            )
        )
    return out


def din_bodies():
    k = kit()
    y0, y1 = lay.DIN["y"]
    w = lay.DIN["w"]
    for x in (ports.VIDEO, ports.SERIAL):
        x += CX
        back = ports.REAR + CY - 8.8  # up to the closed model's black face
        front = Y(y0 + 50)
        k.at(x, (front + back) / 2, ZB + 0.3).box(w, back - front, 17.4, "black", floor=True)
        # ivory carrier of the contacts: two side walls, a pair of ribs and three feet at the front
        end = Y(y1)
        ln, mid = front - end, (front + end) / 2
        for q in (-w / 2 + 0.9, w / 2 - 0.9):
            k.at(x + q, mid, ZB).box(1.4, ln, 9.0, "ivory")
        for q in (-1.5, 1.5):
            k.at(x + q, mid, ZB).box(1.1, ln, 7.6, "ivory")
        for q in (-w / 2 + 1.9, 0, w / 2 - 1.9):
            k.at(x + q, end + 1.9, ZB).box(3.6, 3.8, 5.6, "ivory")
        k.at(x, end + 1.4, ZB).box(w - 1, 1.8, 3.4, "ivory")
        for q in (-1, 1):  # sprung contacts
            k.at(x, 0, ZB)
            k.wire([(q * 3.0, front, 7.4), (q * 4.4, mid, 5.2), (q * 5.6, end + 2.4, 1.0)], 0.55)
            k.wire([(q * 6.6, front, 8.4), (q * 6.2, mid + 1, 6.4), (q * 4.0, end + 2.6, 1.2)], 0.55)
        for i in range(6):
            k.at(x + (i - 2.5) * 3.7, Y(104 + (i % 2) * 14), 0).wire([(0, 0, ZB + 1), (0, 0, ZB - 0.6)], 0.4)
    return [made(k, "din")]
