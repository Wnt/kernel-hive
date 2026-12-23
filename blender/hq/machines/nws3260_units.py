"""What stands in the case of the NWS-3260 round its main board: tray fittings, metal frame with the SCSI ribbon,
supply APS-09, fan, hard disk, floppy drive, inner side of the top cover and the keyboard's plug.

Plan places are read off photos inside-02, -04, -06, -09, -10 and -13 (see nws3260.sources.md), squared up on the known
size of a drive or on the holes of the frame.  Heights and everything hidden in every photo are estimates.
"""

import math

import bits
import geo
from inside import cable, legs, plate, plated

from machines import nws3260_case as case
from machines import nws3260_layout as lay

ZB, ZF = lay.ZB, lay.ZF


def slab(k, pts, z0, z1, col, inset=0.0, top=True):
    """Upright prism over a plan outline that runs counter-clockwise; `inset` breaks its upper edge."""
    n, cx, cy = len(pts), sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    rows = [k._add([(x, y, z0) for x, y in pts]), k._add([(x, y, z1 - inset) for x, y in pts])]
    if inset:
        q = []
        for x, y in pts:
            d = math.hypot(x - cx, y - cy)
            q.append((x - (x - cx) / d * inset, y - (y - cy) / d * inset, z1))
        rows.append(k._add(q))
    for a, b in zip(rows, rows[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)
    if top:
        k.poly([rows[-1] + i for i in range(n)], col)


def strip(k, path, width, rect, side=(0, 1, 0), lift=0.45):
    """Flat ribbon cable, seen from both sides: `path` is the line of its first wire's edge, `side` its width direction."""
    k.at()
    u0, v0, u1, v1 = k.rects[rect][0]
    s = [c * width for c in side]
    for a, b in zip(path, path[1:], strict=False):
        d = [q - p for p, q in zip(a, b, strict=True)]
        n = (d[1] * side[2] - d[2] * side[1], d[2] * side[0] - d[0] * side[2], d[0] * side[1] - d[1] * side[0])
        ln = math.sqrt(sum(c * c for c in n)) or 1.0
        for o, turn in ((lift, 1), (-lift, -1)):
            e = [c / ln * o for c in n]
            q = [a, b, tuple(p + c for p, c in zip(b, s, strict=True)), tuple(p + c for p, c in zip(a, s, strict=True))]
            uv = [(u0, v1), (u1, v1), (u1, v0), (u0, v0)]
            i = k._add([tuple(p + c for p, c in zip(p3, e, strict=True)) for p3 in q])
            idx = [i, i + 1, i + 2, i + 3]
            k.poly(idx[::turn], uv[::turn])


def gold_screw(k, x, y, z, r=3.4):
    k.at(x, y, z).tube([(r + 1.6, 0), (r + 1.6, 0.5), (r, 0.6), (r, 1.2), (r * 0.62, 2.4)], "goldscrew", "z", 14)
    for w, d in ((r, 0.7), (0.7, r)):
        k.box(w, d, 0.05, "black", z=2.42)


def post(k, x, y, z0, z1, r=4.6, hole=True, foot=0.5):
    prof = [(r + foot, z0), (r, z1)]
    k.at(x, y).tube([*prof, (1.9, z1), (1.9, z1 - 4, "black")] if hole else prof, "plastic", "z", 16)


# --- tray ---------------------------------------------------------------------


def tray(m, uv, rects):
    k = bits.Kit(uv, rects)
    for i, (x, y, ln) in enumerate(lay.OVALS):  # tall posts that pass through the board
        # each stands at the front end of its slot: the board slides forward by the rest of it when it comes out
        x, y = lay.at(x, y - (1.6 if ln < 14 else (ln - 10.0) / 2))
        if ln < 14:
            post(k, x, y, 3.4, 21.2 if y < 0 else ZF - lay.FLAT - 0.1, 4.4 if i != 2 else 4.0)
        else:  # they taper: the board slides forward against them as it rises
            post(k, x, y, 3.4, ZF - lay.FLAT - 0.1, 3.7, foot=1.2)
    for x, y in lay.HOLES:  # short ones under its fixing holes
        post(k, *lay.at(x, y), 3.4, ZB - 1.7, 4.2)
    for x, y in lay.POSTS:  # posts of the top cover on the ledge at both sides
        post(k, x * 0.985, y, 22.0, 45.0, 5.2)
    # wall between the board and the expansion bay, with the bay's plain floor
    a, b, y0 = lay.X0 + 60.6, 165.5, lay.Y0 + 151.0
    out = [geo.box("pan", (b - a, 201 - y0, 0.6), ((a + b) / 2, (y0 + 201) / 2, 3.6), m["sheet"], 0)]
    k.at(a, (y0 + 200) / 2, 3.4).box(1.8, 200 - y0, 25, "plastic")
    for y in (105, 150, 188):
        k.at(b - 1, y, 3.4).box(2.0, 22, 21, "plastic")
    for x in (-52, 7, 77):  # clips along the front edge
        k.at(x, -77.0, 3.4).box(17, 1.8, 16.5, "plastic")
        k.box(8, 1.2, 2.0, "plastic", y=0.7, z=14.6)
    # nickel brackets that carry the keyboard: foot with two gold screws, standing tab with a hole
    for s in (-1, 1):
        x = s * 158.6
        k.at(x, -57.4, 12.0).box(11.5, 36, 1.4, "steel", floor=True, taper=0.2)
        k.at(x, -57.4, 3.4).box(9, 30, 8.6, "plastic")
        for y in (-47, -67.5):
            gold_screw(k, x, y, 13.4, 2.7)
        tab = [
            (-66, 12),
            (-75.8, 12),
            (-75.8, 30),
            *[(-71 - 4.8 * math.cos(t), 31 + 4.8 * math.sin(t)) for t in (math.pi * i / 10 for i in range(11))],
            (-66, 24),
        ]
        ob = geo.prism("bracket", tab, "x", s * 163.4 - 0.8, s * 163.4 + 0.8, m["steel"], 0.3, 1)
        geo.cut(ob, [geo.cylinder("h", 2.5, s * 163.4 - 4, s * 163.4 + 4, "x", None, (-71, 31), 14)])
        out.append(ob)
    return [*out, k.make("bits_tray", m["bits"])]


def display_cable(m, uv, rects):
    """Plug, white and blue leads and the white ferrite clamp they pass through, at the left front corner of the frame."""
    k = bits.Kit(uv, rects)
    x, y = lay.at(*lay.CN9[:2])
    k.at(x, y, ZB + 2.6).box(5.6, 50, 7, "white", floor=True, taper=0.2)
    cx, cy, z = lay.CLAMP
    k.at(cx, cy, z)
    slab(k, [(-9, -11), (9, -11), (9, 11), (-9, 11)], 0, 4, "nylon")
    for q in (-8.6, 8.6):
        k.box(18, 4.8, 15, "nylon", y=q, z=4)
    k.box(18, 22, 5, "nylon", z=19, taper=1.2)
    k.box(9, 14, 0.3, "white", z=24)
    k.at()
    for i in range(18):
        f = i / 17 - 0.5
        c = "wblue" if i % 3 == 1 else "white"
        h = z + 11 + (i % 3 - 1) * 2.4
        low = 45.4  # over the rail and the supply lead, below the floor of the recess
        path = [(cx - 10, cy + f * 11, h), (cx + 9, cy + f * 11, h), (cx + 20, cy + f * 17, low), (cx + 42, cy - 3 + f * 25, low), (x - 46, y + 66 + f * 25, low), (x - 4, y + 50 + f * 26, low - 2.4),
                (x + 10 - f * 6, y + 26 + f * 32, 35), (x + 1, y + f * 46, ZB + 14), (x, y + f * 46, ZB + 9)]  # fmt: skip
        cable(k, path, 0.95, c, 4, 3)
    return [k.make("bits_dcable", m["bits"])]


def power_leads(m, uv, rects):
    """Supply lead of the main board: from the middle connector of PW-4 to CN10, with the black tie."""
    k = bits.Kit(uv, rects)
    x, y = lay.at(*lay.CN10[:2])
    k.at(x, y - 0.4, ZB + 4.6).box(31, 5.6, 9, "nylon", floor=True, taper=0.2)
    px, py = lay.PW4[0] + 52.4, lay.PW4[2] + 6
    col = ["orange", "wyellow", "black", "wred", "brown", "orange", "wyellow", "black"]
    k.at()
    for i, c in enumerate(col):
        f = i - 3.5
        zt, g = lay.PW4[4], lay.PSU[2] - 2.6  # down in front of the box, then flat below the recess
        cable(k, [(px + f * 2.8, py, zt + 12), (px + f * 2.6, py - 4, zt + 15), (px - 1 + f * 2.4, g, zt + 8), (px - 3 + f * 2.2, g, 58), (px - 6 + f * 2.0, g - 1, 46.5), (px - 14 + f * 1.8, g - 10, 43.3),
                  (x + 26 + f * 1.8, y + 8, 43.6), (x + 9 + f * 2.6, y - 6, 43.4), (x + 2 + f * 3.4, y - 5.6, 37), (x + f * 3.96, y - 0.4, ZB + 13)], 1.05, c, 4, 3)  # fmt: skip
    # second lead: from CN202 down between supply and fan to the blue connector at the board's left edge
    x, y = lay.at(*lay.CN8[:2])
    k.at(x, y, ZB + 3).box(4, 12.4, 7, "switch", floor=True, taper=0.2)
    gx, cy = (lay.FAN[1] + lay.PSU[0]) / 2, lay.PW4[2] + 24
    for i, c in enumerate(("wyellow", "black", "orange", "brown", "wyellow", "wred", "black", "orange")):
        f = i - 3.5
        k.at()
        cable(k, [(lay.PW4[0] + 3, cy + f * 2.8, zt + 7), (lay.PW4[0] - 6, cy + f * 2.6, zt + 8), (gx + f * 0.3, cy - 5 + f * 2, zt - 8), (gx + f * 0.6, lay.PSU[2] + 4 + f, 50), (gx - 2 + f, lay.FRAME[2] + 8, 43.3),
                  (gx - 5 + f, lay.FRAME[2] - 8, 42.6), (x + 2, y + 3 + f * 1.3, 33), (x, y + f * 1.4, ZB + 9.6)], 1.0, c, 4, 3)  # fmt: skip
    return [k.make("bits_power", m["bits"])]


def disk_leads(m, uv, rects):
    """Four leads from the right-hand connector of PW-4 to the disk, behind its left end, with a cream plug."""
    k = bits.Kit(uv, rects)
    dx, dy, z = lay.DISK[0] - 6, lay.DISK[2] + 9, ZF + 7
    k.at(dx, dy, z).box(9, 21, 9.6, "natural2", floor=True, taper=0.4)
    k.at()
    sx, sy, sz = lay.PW4[0] + 102, lay.PW4[2] + 33, lay.PW4[4] + 13
    for i, c in enumerate(("wred", "black", "black", "brown")):
        f = i - 1.5
        cable(
            k,
            [
                (sx, sy + f * 2.6, sz),
                (sx + 9, sy + f * 2.4 + 2, sz + 4),
                (sx + 17 + f, sy + f * 2, sz + 1),
                (sx + 15 + f, sy - 10 + f, sz - 14),
                (dx - 2, dy + 16 + f * 3, z + 12),
                (dx, dy + f * 4.6, z + 9),
            ],
            1.0,
            c,
            6,
            4,
        )
    return [k.make("bits_dpower", m["bits"])]


# --- metal frame ----------------------------------------------------------------


def frame(m, uv, rects):
    s = m["sheet"]
    x0, x1, y0, y1 = lay.FRAME
    q = [
        (x0, y0),
        (x1, y0),
        (x1, y1),
        (-10, y1),
        (-10, y1 - 5),
        (-30, y1 - 5),
        (-30, y1),
        (x0 + 22, y1),
        (x0 + 22, lay.FAN[2] - 3),
        (x0, lay.FAN[2] - 3),
    ]
    ob = geo.prism("frame", q, "z", ZF - lay.FLAT, ZF, s)
    sx, sy = lay.at(*lay.CN6[:2])
    holes = [geo.cylinder("h", 12.5, ZF - 9, ZF + 9, "z", None, p, 28) for p in lay.ROUND if p[0] < 130]
    holes += [geo.box("c", (84, 17, 20), (sx + 2, sy, ZF - 10), None, 0)]
    tabs = ((-7, 87), (44, 193), (-117, 86), (88, 193))
    holes += [geo.box("c", (15, 17, 20), (x, y, ZF - 10), None, 0) for x, y in tabs]
    geo.cut(ob, holes)
    out = [ob]
    for x, y in tabs:  # each cut-out has a tab with a thread in it, a step lower
        out.append(geo.box("tab", (10, 13, 1.0), (x, y + (2 if y < 100 else -2), ZF - 2.6), s, 0.3, 1))
    # folded rail along the front, bent rear edge
    out += [
        geo.box("rail", (x1 - x0, 1.2, lay.RAIL), ((x0 + x1) / 2, y0 + 0.6, ZF - 0.6), s, 0.2, 1),
        geo.box("rail", (x1 - x0, 11, 1.2), ((x0 + x1) / 2, y0 - 4.6, ZF + lay.RAIL - 1.7), s, 0.3, 1),
    ]
    for a, b in ((x0 + 24, -78), (-60, -31), (-9, 62)):
        out.append(geo.box("rear", (b - a, 1.2, 8), ((a + b) / 2, y1 - 0.4, ZF - 0.6), s, 0.2, 1))
    k = bits.Kit(uv, rects)
    for x, y in ((-146, 84), (16, 82), (69, 194), (-112, 160)):
        gold_screw(k, x, y, ZF, 2.7)
    for x, y in tabs:
        k.at(x, y + (2 if y < 100 else -2), ZF - 1.6).tube([(1.5, 0), (1.5, 0.05)], "black", "z", 10)
    # black clip on the rail for the leads
    k.at(-88, 78.5, ZF + lay.RAIL - 1.0)
    cable(k, [(0, 3, 0), (-2, 4, 2), (0, -3, 4), (2, -8, 2), (0, -5, 0)], 1.5, "black", 7, 4)
    return [*out, k.make("bits_frame", m["bits"])]


def scsi_ribbon(m, uv, rects):
    """Fifty-way ribbon from CN6 through the slot in the frame, folded flat and led to the left end of the disk."""
    k = bits.Kit(uv, rects)
    x, y = lay.at(*lay.CN6[:2])
    k.at(x, y, ZB + 9.6).box(69, 7.6, 9, "ribbon", floor=True, taper=0.3)
    z = ZF + 0.8
    a, w = x - 31.5, 63.5
    strip(k, [(a, y, ZB + 18), (a, y, z), (a, y - 8, z)], w, "rib50", (1, 0, 0), 0.2)
    # the fold: a triangle, then the run to the right between supply and frame
    u0, v0, u1, v1 = k.rects["rib50"][0]
    k.at()
    n = k._add([(a, y - 8, z), (a + w, y - 8, z), (a, y - 8 - w, z)])
    k.poly([n + 2, n + 1, n], [(u0, v0), (u1, v0), (u0, v1)])
    dx = lay.DISK[0] - 5.5
    path = [
        (a, y - 8, z + 0.5),
        (dx - 4, y - 8, z + 0.5),
        (dx - 1.1, y - 8, z + 1.2),
        (dx - 0.4, y - 8, z + 5),
        (dx - 0.3, y - 8, z + 16),
    ]
    strip(k, path, w, "rib50", (0, -1, 0), 0.2)
    k.at(dx + 2.1, y - 8 - w / 2, z + 14).box(5.6, 69, 6.6, "ribbon", floor=True, taper=0.3)
    return [k.make("bits_ribbon", m["bits"])]


# --- power supply and fan ---------------------------------------------------------


def molex(k, x, y, z, ways, pitch, col, d=9.0, h=11.0, along=True, rz=0):
    """Plug housing with one opening for each wire."""
    k.at(x, y, z, rz)
    w = ways * pitch + 1.6
    k.box(w, d, h, col, floor=True, taper=0.3)
    k.box(w * 0.3, 1.4, h * 0.7, col, y=d / 2 + 0.4, z=h * 0.2)
    for i in range(ways):
        k.box(pitch * 0.62, d * 0.5, 0.05, "socket", x=(i - (ways - 1) / 2) * pitch, y=-d * 0.1, z=h)


def psu(m, uv, rects, br, inlet):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    s, cx, w = m["sheet"], (x0 + x1) / 2, x1 - x0
    ym = lay.PW4[3] + 1.5
    out = [
        geo.box("floor", (w, y1 - y0, 1.0), (cx, (y0 + y1) / 2, z0), s, 0),
        geo.box("roof", (w, ym - y0, 1.0), (cx, (y0 + ym) / 2, z1 - 1), s, 0.4, 1),
    ]
    out += [geo.box("side", (1.0, ym - y0, z1 - z0), (x, (y0 + ym) / 2, z0), s, 0) for x in (x0 + 0.5, x1 - 0.5)]
    out += [geo.box("lug", (12, 14, 1.0), (x, y0 - 5, z0), s, 0.3, 1) for x in (x0 + 14, x1 - 8)]
    # rear plate in two halves with a gap for the earth screw; the inlet has a raised surround
    ix, iz = case.INLET
    pl_ = []
    for a, b, h in ((x0, ix + 34, 88.0), (ix + 47, x1, 89.0)):
        pl_.append(geo.box("rearplate", (b - a, 1.2, h - z0), ((a + b) / 2, y1 - 0.6, z0), s, 0))
    pl_.append(geo.box("rearplate", (15, 1.2, 30), (ix + 40.5, y1 - 0.6, z0), s, 0))
    geo.cut(pl_[0], [geo.box("i", (30, 8, 23), (ix, y1, iz - 11.5), None, 0)])
    ring = [
        geo.xz(geo.rrect(w1, h1, 3, 4, ix, iz), y)
        for w1, h1, y in ((38, 32, y1 - 0.2), (36.4, 30, y1 + 1.6), (31.6, 25.6, y1 + 1.6), (31.6, 25.6, y1 - 1.0))
    ]
    pl_.append(geo.loft("surround", ring, s, False, False))
    k = bits.Kit(uv, rects)
    for u, face in ((cx, 0),):
        k.at(u, y0 - 0.06, (z0 + z1) / 2, face, 0, 90).label("perf", w - 2, 21)
    k.at(x1 + 0.06, (y0 + ym) / 2, (z0 + z1) / 2, 90, 0, 90).label("perfs", 44, 21)
    k.at((ix + 47 + x1) / 2, y1 + 0.1, 66, 180, 0, 90).label("psu_type", 50 if x1 - ix - 47 > 51 else x1 - ix - 49, 16)
    for x in (x0 + 14, x1 - 8):
        k.at(x, y0 - 7, z0 + 1).tube([(3.4, 0), (3.4, 0.6), (2.4, 0.7), (2.4, 2.2)], "steel", "z", 12)
    # open rear part: brown board, choke in black sleeve, coil, transformers, capacitors
    yb = (ym + y1) / 2
    k.at(cx, yb, z0 + 5).box(w - 6, y1 - ym - 4, 1.6, "phenol", floor=True)
    zb = z0 + 6.6
    k.at(ix + 1, yb + 2, zb + 27).tube(
        [(5, -14), (9.6, -13), (10.4, -6), (10.4, 6), (9.6, 13), (5, 14)], "black", "x", 18
    )
    k.at(ix + 1, yb + 2, zb).box(26, 13, 18, "socket")
    for i, (c, y) in enumerate((("wgreen", -7), ("wgreen", -3.4), ("wyellow", -5.2), ("white", 4.6), ("brown", 7))):
        k.at(ix + 1, yb + 2, zb + 27)
        cable(k, [(-13, y * 0.7, 0), (-20, y, -1), (-25, y * 1.2, -7), (-22, y, -17), (-18, y, -26)], 1.3, c, 6, 4)
        if i % 2:
            cable(k, [(13, y * 0.7, 0), (22, y, 2), (30, y + 2, -4), (39, 8, -5)], 1.2, c, 6, 4)
    ex = ix + 40.5
    gold_screw(k, ex, y1 - 6, z0 + 41, 3.2)
    k.at(ex, y1 - 6, z0 + 5).box(14, 10, 36, "steel")
    k.at(ix + 27, yb, zb).box(15, 24, 24, "socket", taper=0.4)
    k.box(15.4, 9, 24.4, "tan", taper=0.4)
    tx = ex + 21
    k.at(tx, yb + 6, zb).box(17, 18, 15, "socket")
    k.tube([(6.6, 15), (7.2, 16), (7.2, 30), (6.6, 31)], "orange", "z", 18)
    k.at(tx, yb - 9, zb).box(16, 13, 25, "orange", taper=0.3)
    k.box(16.6, 13.6, 7, "white", z=18, top="trafo")
    k.at(tx + 14, yb, zb).box(6.4, 20, 26, "crystal", top="trafo2")
    k.at(tx + 21, yb, zb).box(4, 34, 32, "steel")
    k.at(tx + 28, yb + 8, zb).tube([(4.6, 0), (5, 1), (5, 25), (4.4, 26)], "smdc", "z", 14)
    k.at(tx + 28, yb - 9, zb).tube([(4.4, 0), (5.4, 6), (5.4, 13), (3.4, 19)], "orange", "z", 14)
    molex(k, x1 - 9, yb + 2, zb, 3, 3.96, "nylon", 9, 27, rz=90)
    k.at(x0 + 9, yb - 4, zb).box(9, 28, 19, "nylon", taper=0.5)
    k.at(x0 + 20, yb - 5, zb).box(9, 19, 17, "capgrey", taper=0.3)
    for i in range(5):  # small upright parts by the wall
        k.at(x0 + 30 + i * 6.4, ym + 6 + i % 2 * 4, zb).tube(
            [(2.2, 0), (2.4, 9 + i % 3 * 3), (1.8, 10 + i % 3 * 3)],
            ("darkgreen", "black", "blue", "capgrey", "disc")[i],
            "z",
            10,
        )
    k.at(x0 + 1.6, yb, z0 + 1).box(2.0, y1 - ym - 4, 28, "copper")
    out += pl_ + inlet + small_board(m, k, br)
    return [*out, k.make("bits_psu", m["bits"])]


def small_board(m, k, br):
    """PW-4 on four posts above the box, with the connectors of all supply leads."""
    x0, x1, y0, y1, z = lay.PW4
    ob = plate(m, br, "pw4", "pw4", x0, x1, y0, y1, z)

    def at(u, v, h=0.0, rz=0):
        return k.at(x0 + u, y0 + v, z + h, rz)

    for u, v in ((9.8, 43.0), (11.6, 3.4), (88, 41.6), (90, 4.4)):
        at(u, v).screw(2.7, 0.1, 2.0)
        k.tube([(2.4, -4.4), (2.4, -1.6)], "steel", "z", 10)
    at(8.6, 24).box(18, 32, 11, "nylon", z=0.6, taper=0.4)
    k.box(9, 11, 2.0, "nylon", x=1, y=3, z=11.6, taper=0.4)
    for i in range(10):
        at(18.4, 11 + i * 2.6)
        k.wire([(0, 0, 5), (2.4, 0, 5), (2.8, 0, 0)], 0.42)
        at(94, 11 + i * 2.6)
        k.wire([(0, 0, 5), (-2.2, 0, 5), (-2.6, 0, 0)], 0.42)
    at(102, 33).box(15, 15, 11, "nylon", z=0.6, taper=0.4)
    k.box(8, 6, 2, "nylon", x=1, z=11.6, taper=0.4)
    at(100, 17).box(10, 15, 9, "nylon", z=0.6, taper=0.4)
    at(107.4, 4.2).box(9.4, 6, 6.6, "white", z=0.1, taper=0.2)
    for i in range(3):
        k.box(1.2, 3, 0.05, "socket", x=(i - 1) * 2.5, y=-0.4, z=6.72)
    at(30.2, 11.6).box(7.6, 12, 11, "switch", z=0.1, taper=0.2)
    at(77.4, 12.6).box(14.6, 12.4, 11, "switch", z=0.1, taper=0.2)
    for n, u in ((3, 30.2), (5, 77.4)):
        for i in range(n):
            at(u + (i - (n - 1) / 2) * 2.5, 15.4).box(1.3, 3.4, 0.05, "wblue", z=11.12)
    at(52.4, 9.4).box(33, 16, 9.4, "nylon", z=0.4, taper=0.4)
    k.box(8.4, 9, 2.4, "nylon", x=-0.6, y=0.4, z=9.8, taper=0.3)
    for dx, c in ((-3.6, "wred"), (2.6, "wblue")):
        k.at(x0 + 52.4 + dx, y0 + 13, z + 12.2).tube([(0.6, 0), (0.6, 0.1)], c, "z", 8)
    for i in range(10):
        at(38 + i * 3.2, 17.6).box(1.0, 1.6, 6, "pin", z=0.1)
    at(70, 38.6).box(22.4, 25.4, 13.6, "socket", z=0.4, top="tdk", taper=0.2)
    at(70, 24.0).box(22.4, 3.6, 10, "socket", z=0.4)
    at(44.5, 39.6)
    legs(k, 7, (6, 17.8), (9.3, 3.2), 2.4, 0.7, 0, 0.45, (1, 3))
    k.box(18.6, 6.3, 3.4, "chip", z=0.7, taper=0.25, top="logic")
    at(25.4, 43.2).can(6.3, 9, "black")
    at(50.2, 27.6).can(9.6, 15, "bluecan")
    at(30.2, 39.6).box(2.4, 5.4, 6, "blue", z=0.4, taper=0.6)
    at(30.4, 33.6).box(6, 2.6, 5, "socket", z=0.3)
    at(30.7, 24).box(6.6, 5.6, 6.6, "wgreen", z=0.3, taper=0.2)
    at(39.6, 24.6).box(4.8, 3.6, 4.8, "transistor", z=1.2, taper=0.2)
    at(107.8, 10.2).box(4, 2.6, 6, "blue", z=0.4, taper=0.6)
    return [ob]


def fan(m, uv, rects):
    """Fan on edge behind the louvre, held in a grey sheet bracket with one long opening on top."""
    x0, x1, y0, y1, z0, z1 = lay.FAN
    cx, cy, w, d, h = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, z1 - z0
    s = m["sheet"]
    top = geo.box("bracket", (w, d, 1.0), (cx, cy, z1 - 1), s, 0.3, 1)
    geo.cut(top, [geo.box("c", (w - 11, d - 12, 6), (cx, cy, z1 - 4), None, 2, 2)])
    out = [
        top,
        geo.box("bracket", (w, 1.0, h), (cx, y0 + 0.5, z0), s, 0),
        geo.box("bracket", (w, 1.0, h), (cx, y1 - 0.5, z0), s, 0),
    ]
    out.append(geo.box("foot", (9, 16, 1.0), (x1 + 4, y0 + 8, ZF + 0.1), s, 0.2, 1))
    k = bits.Kit(uv, rects)
    b = (h - 2) / 2
    k.at(cx, cy, z0 + 1 + b)
    for x in (x0 + 2, x1 - 2 - 3):  # square flanges, round barrel
        for a, c, e, f in (
            (0, b - 2.5, d - 3, 5),
            (0, -b + 2.5, d - 3, 5),
            (-(d - 3) / 2 + 2.5, 0, 5, 2 * b - 10),
            ((d - 3) / 2 - 2.5, 0, 5, 2 * b - 10),
        ):
            k.box(3, e, f, "black", x=x - cx + 1.5, y=a, z=c - f / 2, floor=True)
    r = b - 6.0
    n = 28
    for x, t in ((-w / 2 + 2.6, -1), (w / 2 - 2.6, 1)):
        rings = [
            k._add([(x, q * math.cos(a), q * math.sin(a)) for a in (2 * math.pi * i / n for i in range(n))])
            for q in (r, r + 5)
        ]
        for i in range(n):
            j = (i + 1) % n
            f = [rings[0] + i, rings[1] + i, rings[1] + j, rings[0] + j]
            k.poly(f[::t], "socket")
    k.tube([(r, -w / 2 + 2.6), (r, w / 2 - 2.6)], "socket", "x", n)
    k.tube([(r * 0.42, -8), (r * 0.42, 8), (r * 0.34, 9)], "cap", "x", 20)
    for i in range(7):  # blades
        a = 2 * math.pi * i / 7
        p = [
            k._add([(x, q * math.cos(a + t), q * math.sin(a + t)) for q in (r * 0.4, r * 0.95)])
            for x, t in ((-6, 0), (0, 0.2), (6, 0.5))
        ]
        for u, v in zip(p, p[1:], strict=False):
            k.poly([u, u + 1, v + 1, v], "cap")
            k.poly([v, v + 1, u + 1, u], "cap")
    for i in range(12):  # ribs of the housing under the bracket's opening
        k.at(cx, y0 + 9 + i * (d - 18) / 11, z1 - 4.6).box(w - 8, 1.4, 2.6, "black")
    for y in (y0 + 8, y1 - 8):
        k.at(x1 - 1, y, z1 - 12).tube([(1.4, 0), (1.4, 4), (0.9, 4.4)], "brass", "x", 10)
    k.at(x1 + 6, y1 - 12, z0 + 40).box(12, 6, 7, "switch", floor=True, taper=0.3)
    return [*out, k.make("bits_fan", m["bits"])]


# --- drives -------------------------------------------------------------------------


def hard_disk(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.DISK
    k = bits.Kit(uv, rects)
    cy = (y0 + y1) / 2
    k.at((x0 + x1) / 2, cy, z0)
    k.box(x1 - x0 - 4, y1 - y0 - 8, 4, "darkgreen", floor=True)
    k.box(x1 - x0 - 6, y1 - y0 - 1, 15, "cast", z=4, floor=True)
    k.box(x1 - x0 - 34, y1 - y0 - 6, 14, "hdd", z=18)
    k.at(x0, y0, 0)
    body = [(20, 1), (128, 1), (143, 12), (143, 88), (130, 100), (24, 100), (4, 80), (2, 40), (6, 22)]
    slab(k, body, z0 + 19, z1 - 6, "hdd")
    cover = [(16, 0.4), (23, 0.2), (30, 1.6), (38, 4), (48, 5.2), (58, 4.6), (68, 1.8), (75, 0.3), (133, 0.4), (143, 9), (146, 14), (146, 86), (135, 98.6), (129, 101.6),
             (22, 101.6), (17, 96), (10, 92.5), (4.5, 84), (1, 74), (-1.6, 60), (-1.4, 40), (0, 31), (3.4, 22)]  # fmt: skip
    slab(k, cover, z1 - 6.4, z1, "hdd", 0.8)
    for u, v in (
        (26.8, 98),
        (81.7, 98.6),
        (141.6, 87.6),
        (142.4, 15),
        (80.3, 3.2),
        (24.7, 3.6),
        (1.4, 31.6),
        (1.6, 73.4),
    ):
        k.at(x0 + u, y0 + v, z1 - 0.2).tube([(2.4, 0), (2.4, 0.9), (1.9, 1.6), (0.9, 1.6, "black")], "tin", "z", 14)
    for u, v in ((10.8, 88.6), (17.6, 3.6), (125.1, 99)):
        k.at(x0 + u, y0 + v, z1).tube([(1.9, 0), (1.9, 0.06)], "tin", "z", 12)
    k.at(x0 + 46.6, y0 + 51.6, z1 + 0.05, 90).label("hdd_type", 82, 56)
    for u, v in ((96.7, 85), (112.6, 34.4), (128.6, 16.3), (88.2, 9.6)):
        k.at(x0 + u, y0 + v, z1 + 0.06).label("seal", 11.4, 11.4)
    for u, v in ((112.8, 87), (111, 83.7), (114.7, 83.6)):
        k.at(x0 + u, y0 + v, z1).tube([(1.2, 0), (1.2, 0.08)], "tin", "z", 10)
    # aluminium rails with dark rubber mounts at the four corners, three feet with gold screws
    for u, s in ((3, -1), (143, 1)):
        for v in (9, 88):
            k.at(x0 + u, y0 + v, z0 + 12).box(9, 12, 13, "rubber", floor=True, taper=0.5)
            k.box(1.6, 15, 17, "cast", x=s * 5.0, z=-3, floor=True)
    for v in (-1.6, 103.2):
        k.at((x0 + x1) / 2, y0 + v, ZF + 3).box(150, 1.6, 12, "cast", floor=True)
    for u, v in ((16, 103.6), (107, 104), (107, -7)):
        q = min(y0 + v, 198.8)
        k.at(x0 + u, q, ZF + (3 if v > 0 else lay.RAIL - 0.4)).box(15, 10, 1.2, "cast", floor=True)
        gold_screw(k, x0 + u, q, ZF + (4.2 if v > 0 else lay.RAIL + 0.8), 2.7)
    return [k.make("bits_hdd", m["bits"])]


def floppy(m, uv, rects, bezel):
    x0, x1, y0, y1, z0, z1 = lay.FLOPPY
    s = m["champ"]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    can = geo.box("can", (x1 - x0 - 6, y1 - y0, z1 - z0 - 5), (cx - 3, cy, z0 + 5), s, 0.7, 2)
    fold = [(44.7, 96), (118, 96), (118, 6.6), (44.7, 6.6), (44.7, 35), (89.7, 35), (89.7, 67), (44.7, 67)]
    raised = [geo.prism("raised", [(x0 + u, y0 + v) for u, v in reversed(fold)], "z", z1 - 0.3, z1 + 0.6, s, 0.45, 1)]
    raised.append(
        geo.prism("raised", geo.rrect(10.6, 69, 1.6, 3, x0 + 130.6, y0 + 51.8), "z", z1 - 0.3, z1 + 0.6, s, 0.45, 1)
    )
    k = bits.Kit(uv, rects)
    k.at(cx, cy, z0).box(x1 - x0 - 3, y1 - y0 - 3, 5.2, "zincdark", floor=True)
    k.at(x1 - 3, cy, z0 - 0.2).box(5.9, y1 - y0 + 0.4, z1 - z0, "black", floor=True, taper=0.3)
    for v in (y0 - 0.7, y1 + 0.7):  # zinc rails with their screws
        k.at(cx + 8, v, z0 + 0.2).box(118, 1.2, 9, "steel", floor=True)
        for u in (-50, -8, 46):
            k.at(cx + 8 + u, v + (0.7 if v > cy else -0.7), z0 + 5).tube(
                [(1.9, 0), (1.9, 0.5 if v > cy else -0.5)], "tin", "y", 10
            )
    k.at(x0 + 8.8, y0 + 18, z1 + 0.06).label("fd_date", 15, 30)
    # ears: one over the frame's rail, one on the short post in front
    ez = ZF + lay.RAIL - 0.4
    k.at(x0 + 9, y1 + 4.4, ez).box(18, 9.6, 1.2, "steel", floor=True)
    gold_screw(k, x0 + 9, y1 + 5.2, ez + 1.2, 2.6)
    px, py = lay.at(*lay.OVALS[2][:2])
    k.at(px, (py - 5 + y0) / 2, 21.4).box(12, y0 - py + 5, 1.2, "steel", floor=True, taper=0.3)
    k.at(px, y0 - 0.8, 21.4).box(12, 1.2, 8, "steel", floor=True)
    gold_screw(k, px, py - 1, 22.6, 2.6)
    # ribbon: up from the header on the board, left below the drive, round and back into its left end
    hx, hy = lay.at(*lay.CN11[:2])
    k.at(hx, hy, ZB + 5.2).box(5.6, 46, 3.4, "socket", floor=True)
    z, w, e = z0 - 1.0, 43.2, x0 - 5
    ya = hy + w / 2
    k.at()
    path = [
        (hx, ya, z - 0.6),
        (hx - 4, ya, z),
        (e - 8, ya, z),
        (e - 15, ya, z + 0.6),
        (e - 19, ya, z + 4),
        (e - 19, ya, z + 8),
        (e - 14, ya, z + 11.4),
        (e - 6, ya, z + 11.8),
        (e + 1, ya, z + 11.8),
    ]
    strip(k, path, w, "rib34", (0, -1, 0), 0.2)
    k.at(x0 - 3.4, hy, z + 8.4).box(8, 48, 6.6, "ribbon", floor=True, taper=0.3)
    k.box(2, 40, 0.5, "white", z=6.6)
    plated([can, *raised], {"zinc": s}, 75.0)
    return [can, *raised, *bezel, k.make("bits_floppy", m["bits"])]
