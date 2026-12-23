"""The two modules of the SGI Octane as solids: system module with its processor, memory and strap; carrier of the XIO
boards with the graphics.

Built lying down in the frame of `octane_layout`: x along the rear plate, y 0 at the plate and positive towards the
front of the machine, z up from the bare side.
"""

import math

import geo
import indy_boards as ib
import pipeline as pl
from machines import octane_layout as lay
from machines.o2_boards import picture, pin_sink

Z = lay.IP30.at[2]
ZG = lay.GFX.at[2]


def materials(a, m):
    m["ink"] = m["print"] = pl.material(
        "ink", "#ffffff", 0.5, tex=f"{a}/octane_inside.png", shine=f"{a}/octane_shine.png"
    )
    m["zinc"] = pl.material("zinc", "#c2c8c7", 0.36, 0.62, grain=a, normal=0.05, speck=f"{a}/galv.png")
    m["bay"] = pl.material("bay", "#1b1d20", 0.55, grain=a, normal=0.5)
    m["alu"] = pl.material("alu", "#a9abab", 0.38, 0.7)
    m["smoke"] = pl.material("smoke", "#3a3c40", 0.14)
    m["smoke"].node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.4
    m["smoke"].blend_method = "BLEND"
    return m


def _box(out, mat):
    def box(size, at, r=0.0):
        out.append(geo.box("sheet", size, at, mat, r, 1))

    return box


def lip(k, x0, x1, z, y, n):
    """Row of oval openings along the folded edge of a rear plate."""
    p = (x1 - x0 - 4) / n
    for i in range(n):
        x = x0 + 2 + (i + 0.5) * p
        k.box(p * 0.55, 6.4, 0.05, "black", x, y, z)
        k.box(p * 0.55, 1.1, 0.12, "silver", x, y, z)


# --- system module -----------------------------------------------------------------


def carrier(m, arts):
    """Bright sheet under the board, its rails, the rear plate's inner face, black bar and smoked cover at the front."""
    w, tall = lay.PLATE
    out = []
    box = _box(out, m["zinc"])
    box((w - 4, 206, 1), (w / 2, 106, 1))
    for x in (1.6, w - 1.6):
        box((1.2, 232, 15), (x, 118, 1))
    box((w, 1, tall), (w / 2, 1.4, 0))
    box((w, 13, 1), (w / 2, 7.4, tall - 1))
    box((60, 12, 1), (34, 9, 40))
    b = _box(out, m["bay"])
    b((w - 2, 5, 34), (w / 2, 238, 2), 0.4)
    b((w - 30, 12, 3), (w / 2, 232, 33), 0.4)
    for x in (28, 118, 206, 292):
        b((14, 9, 9), (x, 236, 36), 0.4)
    c = geo.box("cover", (w - 12, 24, 1), (w / 2, 216, 33.6), m["smoke"], 0, 1)
    k = ib.loose(arts)
    lip(k, 0, w, tall, 7, 66)
    picture(k, "warning", (90, 217, 34.7), (118, 0, 0), (0, 11, 0), 0.06)
    for i in range(30):  # springs along both edges of the plate
        for x, s in ((0.6, -1), (w - 0.6, 1)):
            if i % 15 == 0:
                k.box(1.2, 1.6, 5, "spring", x + s * 0.4, 5, 6 + i * 1.6, floor=True)
    for x in (12, 310):
        k.at(x, 243, 12, rx=-90)
        k.tube([(3, 0), (3, 4), (2, 7)], "silver", n=12)
    k.at()
    return [*out, c, k.make("bits", m["print"])]


def cam(k, m, x, y, z, turn=0.0):
    """Carrier of a compression connector: cream block, silver cam that pulls the two halves together, two screws."""
    k.box(36, 7, 15, "cream", x, y - 7.5, z)
    k.box(36, 6, 6, "cream", x, y + 6, z)
    for s in (-1, 1):
        k.box(5, 20, 15, "cream", x + s * 15.5, y, z)
    k.box(16, 14, 9, "cream", x + 2, y + 1, z)
    k.box(38, 4.6, 9, "contact", x, y + 13, z + 1)
    pts = [(9 * math.cos(a), 9 * math.sin(a)) for a in (math.radians(d) for d in range(-110, 71, 12))]
    pts += [(1, 15), (-8, 22), (-12, 20), (-9, 12), (-10, 4)]
    ob = geo.prism("cam", pts, "z", 0, 1.6, m["alu"])
    geo.move(ob, (x - 2, y - 1, z + 15), (0, 0, turn))
    k.at(x - 2, y - 1, z + 16.6)
    k.tube([(3.2, 0), (3.2, 0.7), (2, 0.9)], "chip", n=16)
    for s in (-1, 1):
        k.at(x + s * 14, y - 11.4, z)
        k.tube([(3.4, 0), (3.4, 2.6), (2.6, 3.2)], "silver", n=14)
    k.at()
    return ob


def system_board(m, arts):
    f, u = ib.Face(arts, lay.IP30, "system"), ib.Face(arts, lay.IP30, "pcb", True)
    k, at = f.k, f.b.place
    out = [f.plate(m, u)]
    f.smalls("oct_ip30")
    f.parts(lay.PARTS)
    for x, y, r in lay.ROUND:
        k.at(*at(x, y), Z)
        k.tube([(r, 0), (r, 4), (r - 0.6, 4.6)], "chip", n=22)
    k.at()
    x, y, w, h, tall = lay.DALLAS
    f.block(x, y, w, h, tall, 1, 0.3)
    for i in range(12):
        for s in (-1, 1):
            k.box(1.1, 0.4, 5, "silver", *at(x + (i - 5.5) * 2.54, y + s * (h / 2 + 0.6)), Z)
    x, y, w, h, tall = lay.PROM
    for s in (-1, 1):
        cx, cy = at(x + s * 7.4, y)
        k.box(3.2, h, tall, "header", cx, cy, Z)
        for i in range(16):
            k.box(1.3, 1.1, 0.08, "silver", cx, cy + (i - 7.5) * 2.54, Z + tall)
            k.box(1.8, 1.2, 0.5, "silver", cx + s * 2.4, cy + (i - 7.5) * 2.54, Z)
    for dy in (-h / 2 + 2, h / 2 - 5):
        k.box(12, 4, tall - 1, "header", *at(x, y + dy), Z)
    for x, y in lay.EDGE:
        cx, cy = at(x, y)
        k.box(23, 5, 17, "cream", cx, cy + 5, Z)
        k.box(23, 10, 3, "cream", cx, cy - 2.4, Z)
        for i in range(8):
            k.box(1.0, 10, 13, "cream", cx - 11 + i * 1.9, cy - 2.4, Z + 3)
            if i < 7:
                k.box(0.8, 9.6, 12, "silver", cx - 10.05 + i * 1.9, cy - 2.4, Z + 3)
        for dx in (4.6, 9.2):
            k.box(4, 9, 14, "tin", cx + dx, cy - 1, Z + 3, taper=0.3)
            k.box(4, 3, 6, "tin", cx + dx, cy - 6.4, Z)
    for (x, y), t in zip(lay.CAMS, (0, 70), strict=True):
        out.append(cam(k, m, *at(x, y), Z, t))
    x, y, w, h = lay.POWER
    cx, cy = at(x, y)
    k.box(w, h, 8, "cream", cx, cy, Z)
    for s in (-1, 1):
        k.box(1.6, h, 15, "cream", cx + s * (w / 2 - 0.8), cy, Z)
        for i in range(4):
            k.box(3.2, 1.6, 0.1, "amber", cx + s * 2.4, cy + (i - 1.5) * 2.8, Z + 8)
    for q in lay.POSTS:
        k.at(*at(*q), Z)
        k.tube([(3.6, 0), (3.6, 23), (3, 23.6), (1.6, 23.6), (1.6, 20)], "alloy", n=20)
    k.at()
    for x, y in lay.REGS:
        cx, cy = at(x, y)
        k.box(10, 1.4, 15, "silver", cx, cy + 1.6, Z + 3, floor=True)
        k.box(10, 3.6, 9, "black", cx, cy - 0.8, Z + 3)
        for i in (-1, 0, 1):
            k.box(0.8, 0.5, 3, "silver", cx + i * 2.54, cy - 0.6, Z)
    y0, y1 = lay.SOCKET_Y
    cy, ln = at(0, (y0 + y1) / 2)[1], y1 - y0
    for x in lay.SOCKETS:
        cx = at(x, 0)[0]
        for s in (-1, 1):
            k.box(3.8, ln - 10, 9.6, "header", cx + s * 2.9, cy, Z)
            for i in range(24):
                if i not in (7, 16):
                    k.box(1.2, 3.8, 0.05, "tan", cx + s * 2.2, cy + (i - 11.5) * 5.6, Z + 9.6)
        k.box(2, ln - 10, 3, "black", cx, cy, Z)
        k.box(9.6, 8, 16, "header", cx, cy - ln / 2 + 3, Z, taper=0.3)
        k.box(9.6, 9, 5, "header", cx, cy + ln / 2 - 3, Z)
        for s in (-1, 1):
            k.box(2.6, 8, 20, "cream", cx + s * 2.6, cy + ln / 2 - 1, Z, taper=0.3)
    x, y, w, h, nx, ny, tall = lay.SINK_1
    f.block(x, y, w, h, 3, 0)
    pin_sink(k, *at(x, y), Z + 3, w - 1, h - 1, nx, ny, tall, "finblack", 2, 0.5)
    # bright sink of the memory controller: two flights of fins, the right one lower
    x, y, w, h = lay.SINK_2
    cx, cy = at(x, y)
    k.box(w, h, 4, "fin", cx, cy, Z + 4)
    for i in range(16):
        v = cy + (i - 7.5) * h / 16
        k.box(w * 0.46, 1.5, 31, "fin", cx - w * 0.27, v, Z + 8, taper=0.1)
        k.box(w * 0.42, 1.5, 24, "fin", cx + w * 0.28, v, Z + 8, taper=0.1)
        k.box(w * 0.14, 1.5, 27, "fin", cx + w * 0.02, v, Z + 8, taper=0.1)
    cx, cy = at(*lay.JACK[:2])
    k.box(*lay.JACK[2:], 13, "tin", cx, cy, Z)
    # behind the sockets of the rear plate: serial, keyboard and mouse, parallel, SCSI, optical; the last two under the processor
    for x, w, d, tall in ((296, 28, 12, 30), (270, 15, 12, 30), (243, 46, 10, 14), (172, 66, 9, 14), (117, 22, 10, 22)):
        k.box(w, d, tall, "header" if w > 40 else "tin", x, 8, Z)
    for x, w, tall in ((74, 44, 36), (30, 34, 12)):
        k.box(w, 2.6, tall, "header", x, 3.2, Z)
    f.screws([(4, 4), (306, 4), (4, 202), (306, 202), (197, 188)], 3)
    return [*out, f.make(m)]


def processor(m, arts):
    """R10000 module: its board, seen only along the rear edge, under a black sink held by four big socket screws."""
    k, at = ib.loose(arts), lay.IP30.place
    x, y, w, h = lay.SINK_CPU
    cx, cy = at(x, y)
    z = Z + 11
    k.box(w - 4, h + 12, 1.6, "deep", cx, cy - 6, z)
    k.box(w - 8, 2, 0.8, "copperframe", cx, cy - h / 2 - 1.6, z + 1.6)
    k.box(w, h, 5, "finblack", cx, cy, z + 1.6)
    n = 22
    holes = [(*at(*q), 9.4, 9.4) for q in lay.CPU_BOLTS] + [(*at(*q), 8, 5) for q in lay.CPU_SCREWS]
    for i in range(n):
        v = cy + (i - (n - 1) / 2) * (h - 2) / (n - 1)
        cuts = sorted((a - r, a + r) for a, b, r, t in holes if abs(v - b) < t)
        a = cx - w / 2
        for c, d in [*cuts, (cx + w / 2, 0)]:
            if c - a > 2:
                k.box(c - a, 1.7, 24, "finblack", (a + c) / 2, v, z + 6.6)
            a = d
    for q in lay.CPU_BOLTS:
        k.at(*at(*q), z + 6.6)
        k.tube([(8, 0), (8, 2)], "white", n=28)
        k.tube([(6, 2), (6, 11), (5.4, 11.6), (3, 11.6), (3, 6)], "alloy", n=24)
    for q in lay.CPU_SCREWS:
        ib.screw(k, *at(*q), z + 6.6, 3.6)
    x, y = at(17, 203)
    k.box(20, 7, 9, "chip", x, y, z - 8)
    for i in range(6):
        k.at(x - 3 + i * 1.3, y, z - 4, rz=20)
        k.box(0.8, 7.6, 5.4, ("red", "green", "tan")[i % 3])
    k.at()
    k.box(40, 5, 8, "header", at(60, 0)[0], y, z - 8)
    for i in range(16):
        k.box(1, 1, 1.2, "silver", at(42 + i * 2.4, 0)[0], y - 2, z + 1.6)
    k.box(7, 6, 5, "chip", at(84, 0)[0], y, z + 1.6)
    for q in ((4, 200), (110, 199)):
        ib.screw(k, *at(*q), z + 1.6, 3)
    return [k.make("bits", m["print"])]


def memory(m, arts, i):
    k = ib.loose(arts)
    x = lay.IP30.place(lay.SOCKETS[i], 0)[0]
    w, h = lay.DIMM
    z, y0 = Z + 3, lay.IP30.place(0, sum(lay.SOCKET_Y) / 2)[1] - w / 2 + 1
    w2 = w - 8
    k.box(1.3, w2, h, "deep", x, y0 + w / 2, z, floor=True)
    a = 4 / w
    for s in (-1, 1):
        o, u = ((x + 0.65, y0 + 4, z), (0, w2, 0)) if s > 0 else ((x - 0.65, y0 + 4 + w2, z), (0, -w2, 0))
        picture(k, "dimm", o, u, (0, 0, h), 0.02, (a, 0, 1 - a, 1))
        for c in range(9):
            t = 11 + c * 16
            y, zc = (y0 + t if s > 0 else y0 + w - t), z + h - 15
            k.box(1.2, 10.4, 19, "chip", x + s * 1.25, y, zc - 9.5, floor=True)
            part = ((t - 5.2) / w, (h - 24.5) / h, (t + 5.2) / w, (h - 5.5) / h)
            picture(k, "dimm", (x + s * 1.85, y - s * 5.2, zc - 9.5), (0, s * 10.4, 0), (0, 0, 19), 0.02, part)
    return [k.make("bits", m["print"])]


def strap(m):
    """Plate over the memory: it hooks into the rail and keeps the modules in their sockets."""
    x0, x1, y0, y1 = lay.STRAP
    a, b = lay.IP30.place(x0, y0), lay.IP30.place(x1, y1)
    n, prof = 10, []
    for i in range(n + 1):
        t = i / n
        prof.append((a[0] + t * (b[0] - a[0]), Z + 39 + 4 * (1 - (2 * t - 1) ** 2)))
    low = [(x, z - 1.1) for x, z in reversed(prof)]
    ob = geo.prism("strap", [*prof, *low], "y", b[1], a[1], m["alu"])
    out = [ob]
    for y in (b[1] + 6, a[1] - 6):
        out.append(geo.box("strap", (1.1, 9, 28), (b[0] - 0.4, y, Z + 11), m["alu"], 0, 1))
    out.append(geo.box("strap", (1.1, a[1] - b[1], 5), (a[0] + 0.5, (a[1] + b[1]) / 2, Z + 35), m["alu"], 0, 1))
    return out


# --- carrier of the XIO boards ------------------------------------------------------


def xio(m, arts):
    """Sheet with room for two boards on each side: graphics in slot A, black covers over D, B and C."""
    h = lay.HALF
    w = 2 * h + 2
    out = []
    box = _box(out, m["zinc"])
    box((w, 210, 1.2), (w / 2, 107, -0.6))
    b = _box(out, m["bay"])
    k = ib.loose(arts)
    for s, half in ((1, 0), (1, 1), (-1, 0), (-1, 1)):
        x = h / 2 + half * (h + 2)

        def put(dx, dy, z, x=x, s=s):
            k.at(x + dx, dy, s * z, ry=0 if s > 0 else 180)

        z = 2 if s > 0 else -28
        box((h - 0.6, 1, 26), (x, 1.4, z))
        box((h - 0.6, 11, 1), (x, 6.6, 27 if s > 0 else -28))
        put(0, 0, 28)
        lip(k, -h / 2, h / 2, 0, 7, 34)
        if (s, half) == (1, 1):
            continue
        b((148, 192, 15), (x, 109, 5 if s > 0 else -20), 1.4)
        b((40, 18, 6), (x, 212, 8 if s > 0 else -14), 0.8)
        for dx in (-15, 15):
            b((2.4, 14, 13), (x + dx, 226, 5 if s > 0 else -18), 0.4)
        put(0, 0, 0)
        for dx, dy in ((-68, 172), (68, 172), (-68, 80), (68, 80)):
            k.box(4.4, 4.4, 1.1, "silver", dx, dy, 19.8, taper=1)
        k.box(82, 58, 0.3, "chip", 0, 50, 19.9, taper=0.3)
        for dx, dy in (
            (-70, 188),
            (70, 188),
            (-70, 140),
            (70, 140),
            (-32, 140),
            (32, 140),
            (0, 96),
            (-70, 50),
            (70, 50),
        ):
            put(dx, dy, 20)
            k.tube([(4.4, 0), (4.4, 0.15)], "chip", n=20)
    for x in (8, w / 2, w - 8):  # pins that find the frontplane
        k.at(x, 208, 3, rx=-90)
        k.tube([(3, 0), (3, 12), (1.6, 17)], "alloy", n=12)
    k.at()
    return [*out, k.make("bits", m["print"])]


def lever(m, arts):
    """Bar that slides out of the carrier; its ends push the module out of the frontplane."""
    w = 2 * lay.HALF + 2
    plate = geo.prism("lever", [(28, -3), (28, 34), (w - 28, 34), (w - 28, -3)], "z", 1.0, 2.2, m["zinc"])  # fmt: skip
    k = ib.loose(arts)
    picture(k, "lever_ad", (44, 2, 2.2), (230, 0, 0), (0, 26, 0), 0.05)
    for x in (34, w - 34):
        for y in (4, 14):
            k.at(x, y, 2.2)
            k.tube([(2.6, 0), (2.2, 0.8)], "alloy", n=14)
    k.at()
    return [plate, k.make("bits", m["print"])]


def graphics(m, arts):
    """The graphics board in slot A, built at its own corner; `octane_inside` puts it on the carrier."""
    f, u = ib.Face(arts, lay.GFX, "graphics"), ib.Face(arts, lay.GFX, "sea", True)
    k, at = f.k, f.b.place
    out = [f.plate(m, u)]
    f.smalls("oct_gfx")
    f.parts(lay.GFX_PARTS)
    for x, y, w, h in lay.STRIPS:
        f.block(x, y, w, h, 3.4, 0.2, 0.3)
    for a, b in lay.GFX_FINGERS:
        cx, cy = at((a + b) / 2, 0)
        k.box(b - a, 5, 1.6, "gold", cx, cy + 2.4, ZG - 1.6)
    out.append(cam(k, m, *at(*lay.GFX_CAM), ZG, 180))
    x0, x1, y0, y1 = lay.GFX_SINK
    y = y0 + 1.6
    while y < y1:
        rows = [(x0, x1)]
        cut = next(((a, b) for a, b, d in sorted(lay.GFX_NOTCH, key=lambda q: q[0]) if y < d), None)
        if cut:
            rows = [(x0, cut[0]), (cut[1], x1)]
        if 50 < y < 59:
            rows = [(x0 + 8, x1 - 11)]
        for a, b in rows:
            cx, cy = at((a + b) / 2, y)
            k.box(b - a, 1.2, 12, "finblack", cx, cy, ZG + 7)
            k.box(b - a, 4.1, 3, "finblack", cx, cy - 1.2, ZG + 4)
        y += 4.1
    for x, y, w, h in ((44, 90, 36, 36), (104, 90, 36, 36), (74, 50, 30, 30)):
        f.block(x, y, w, h, 4, 0)
    f.screws(lay.GFX_SCREWS, 2.8)
    for x, w, tall in ((24, 18, 11), (70, 36, 12)):  # behind the 9-pin and 13W3 sockets
        k.box(w, 9, tall, "header", x, 7.4, ZG)
    return [*out, f.make(m)]
