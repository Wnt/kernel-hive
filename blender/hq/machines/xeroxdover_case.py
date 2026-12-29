"""Covers of the Xerox Dover: picture frames, front doors, side and rear covers, plinth, casters, the two top covers, tray, feeder, cables.

Objects stand in the floor frame of xeroxdover_layout.py. Each function returns objects; those named bits_... keep flat shading.
"""

import math

import geo
from machines import xeroxdover_layout as lay
from machines.ibm5160_boards import Kit
from machines.xerox8044_case import bar, plate, slab

Y = lay.Y
X0, X1 = lay.BX
FZ0, FZ1 = lay.FRAME_Z


def span(a, b):
    return Y(a), Y(b)


def rect(x0, x1, z0, z1, r, seg=4):
    return geo.rrect(x1 - x0, z1 - z0, r, seg, (x0 + x1) / 2, (z0 + z1) / 2)


def picture_frame(name, y0, y1, mat, hole):
    """A frame like that of a picture round the front or the rear, y0 its outer face."""
    s = 1 if y1 > y0 else -1
    hx0, hx1, hz0, hz1 = hole

    def out(i, y, r=9):
        return geo.xz(rect(X0 + i, X1 - i, FZ0 + i, FZ1 - i, r), y)

    def inn(i, y, r=5):
        return geo.xz(rect(hx0 - i, hx1 + i, hz0 - i, hz1 + i, r), y)

    loops = [
        out(0, y1),
        out(0, y0 + 4 * s),
        out(1.2, y0 + 1.2 * s),
        out(4, y0),
        inn(2, y0),
        inn(0.6, y0 + 0.6 * s),
        inn(0, y0 + 2 * s),
        inn(0, y1),
    ]
    return geo.loft(name, loops, mat, closed=True)


def body(m, arts):
    """Frames, side covers, rear with its two doors, deck rails."""
    d = lay.FRAME_D
    rear = (X0 + 14, X1 - 14, 408.0, 1028.0)
    out = [
        picture_frame("frame_front", Y(0), Y(d), m["case"], lay.HOLE),
        picture_frame("frame_rear", Y(lay.REAR), Y(lay.REAR - d), m["case"], rear),
    ]
    ys = (Y(d) + 1.5, Y(lay.REAR - d) - 1.5)
    out.append(slab("side_right", (X1 - 5, X1 - 1.5), ys, (FZ0 + 2, FZ1 - 2), m["case"], 1.2, 2))
    # left cover: an L, low under the tray and tall behind it
    a, b = ys
    t0, t1 = Y(lay.TRAY_D[0]), Y(lay.TRAY_D[1])
    low = lay.TRAY_Z[0] - 8
    ob = geo.prism(
        "side_left", [(a, FZ0 + 2), (b, FZ0 + 2), (b, FZ1 - 2), (a, FZ1 - 2)], "x", X0 + 1.5, X0 + 5, m["case"], 1.2, 2
    )
    geo.cut(ob, [slab("c", (X0 - 5, X0 + 12), (t0 - 3, t1 + 3), (low, 1014), None)])
    out.append(ob)
    k = Kit(arts)
    # deck rails of yellow passivated steel, with slots at the left
    for x0, x1 in ((X0 + 6, X0 + 30), (X1 - 26, X1 - 6)):
        plate(k, (x0, x1), (Y(d), Y(lay.REAR - d)), (FZ1 - 16, FZ1 - 13), "chromate")
        plate(
            k,
            (x0 if x0 < 0 else x1 - 3, x0 + 3 if x0 < 0 else x1),
            (Y(d), Y(lay.REAR - d)),
            (FZ1 - 60, FZ1 - 16),
            "chromlow",
        )
    for i in range(6):
        k.at(X0 + 18, Y(100 + 105 * i), FZ1 - 13).box(7, 20, 0.2, "seam")
    plate(k, (X0 + 14, X1 - 14), (Y(lay.REAR - d) - 8, Y(lay.REAR - d)), (FZ1 - 40, FZ1 - 13), "chromate")
    # rubber seal of the left cover's opening
    plate(k, (X0 + 0.8, X0 + 7), (t0 - 3, t1 + 3), (low - 1, low + 3), "seam")
    # stop behind the upper edge of the doors, baffle over the C transport
    plate(k, (X0 + 14, X1 - 14), (Y(d) - 6, Y(d) - 1), (1012, 1036), "dark")
    plate(k, (X0 + 22, X0 + 24), (t0, t1), (916, 1026), "innerlow")
    # hinges of the top covers
    hy, hz = Y(lay.HINGE[0]), lay.HINGE[1]
    for x in (X0 + 90, lay.SPLIT - 90, lay.SPLIT + 70, X1 - 90):
        k.at(x, hy + 4.4, hz - 4.6).tube([(3.6, -34), (3.6, 34)], "steel", "x", 10)
        plate(k, (x - 34, x + 34), (hy - 14, hy - 1), (FZ1 - 3, FZ1 + 1.5), "steel")
        plate(k, (x - 34, x + 34), (Y(lay.REAR) - 0.2, Y(lay.REAR) + 2.4), (FZ1 - 26, FZ1 + 2), "steel")
    # lock of the right cover
    k.at(X1 - 1.6, Y(690), 930).tube([(9, 0), (9, 1.4), (7.4, 2)], "alu", "x", 16)
    k.at(X1 + 0.3, Y(690), 930).box(0.4, 1.6, 7, "seam")
    out.append(k.make("bits_body", m["sheet"]))
    return out + rear_doors(m, arts)


def quad(k, pts, rect_or_col):
    k.at()
    if rect_or_col in k.rects:
        k.quad(pts, rect_or_col)
    else:
        n = k._add(pts)
        k.poly([n + i for i in range(len(pts))], rect_or_col)


def rear_doors(m, arts):
    """Two rear doors in the rear frame; the one with the vents has the cooling blowers behind it. Seen from behind it is the left one."""
    y0, y1 = Y(lay.REAR - 14), Y(lay.REAR - 8)
    hx0, hx1 = X0 + 16, X1 - 16
    mid = 80.0
    out, k = [], Kit(arts)
    for a, b in ((hx0, mid - 1.2), (mid + 1.2, hx1)):
        out.append(slab("rear_door", (a, b), (y0, y1), (424, 1012), m["case"], 1.6, 2))
        for z0, z1 in ((411, 424), (1012, 1025)):
            plate(k, (a, b), (y0, y1 + 1.5), (z0, z1), "alu")
    y = y1 + 0.35
    w = hx1 - mid

    def vent(x0, x1, z0, z1):
        u0, v0, u1, v1 = k.rects["vent"][0]
        r = (u0, v0, u0 + (u1 - u0) * (x1 - x0) / 260, v0 + (v1 - v0) * (z1 - z0) / 180)
        k.at().quad([(x1, y, z0), (x0, y, z0), (x0, y, z1), (x1, y, z1)], r)

    for x0, x1, z0, z1 in (
        (mid + 30, mid + 30 + w * 0.4, 820, 980),
        (hx1 - 30 - w * 0.36, hx1 - 30, 820, 980),
        (mid + 30, mid + 30 + w * 0.4, 650, 790),
        (hx1 - 30 - w * 0.36, hx1 - 30, 650, 790),
        (mid + 130, mid + 130 + w * 0.45, 470, 600),
    ):
        vent(x0, x1, z0, z1)
    for x in (mid - 26, mid + 26):
        k.at(x, y1, 720).tube([(11, 0), (11, 2), (9, 3)], "alu", "y", 16)
        k.at(x, y1 + 3.2, 720).box(14, 0.6, 2.2, "seam", z=-1.1)
    out.append(k.make("bits_rear", m["sheet"]))
    return out


def door(m, arts, side):
    """Front door: blue panel between two bright rails; inside a flanged grey sheet, at the left with a pocket for papers."""
    x0, x1, z0, z1 = lay.DOOR
    a, b = (x0, lay.DOOR_SPLIT - 1.3) if side < 0 else (lay.DOOR_SPLIT + 1.3, x1)
    y0, y1 = Y(lay.DOOR_D), Y(lay.DOOR_D + 22)
    zt, zb = z1 - lay.RAIL[0], z0 + lay.RAIL[1]
    panel = slab("door", (a + 0.6, b - 0.6), (y0, y0 + 3), (zb, zt), m["blue"], 1.0, 2)
    k = Kit(arts)
    # rails: a hollow and a lip as in the photo
    for z, s, h in ((zt, 1, lay.RAIL[0]), (zb, -1, lay.RAIL[1])):
        for p, q, dy, col in ((0, 0.12, -1.6, "white"), (0.12, 0.34, 1.0, "alu"), (0.34, 1.0, 3.0, "steel")):
            c, d = sorted((z + s * h * p, z + s * h * q))
            plate(k, (a, b), (y0 + dy, y1), (c, d), col)
    # inner sheet with flanges, in a material without baked shade: the bake of a shut door leaves blotches there
    n = Kit(arts)
    plate(n, (a + 6, b - 6), (y1 - 3, y1 - 1), (zb, zt), "inner")
    for c, d in ((a, a + 6), (b - 6, b)):
        plate(n, (c, d), (y0 + 3, y1), (zb, zt), "innerlow")
    mid = (a + b) / 2
    if side < 0:
        plate(n, (mid - 170, mid + 170), (y1 - 1, y1 + 13), (470, 474), "inner")
        prof = [
            (mid - 170, 470),
            (mid + 170, 470),
            (mid + 170, 700),
            (mid + 70, 700),
            (mid, 640),
            (mid - 70, 700),
            (mid - 170, 700),
        ]
        bar(n, prof, y1 + 11, y1 + 13, "inner")
        for x in (mid - 170, mid + 168):
            plate(n, (x, x + 2), (y1 - 1, y1 + 11), (470, 700), "innerlow")
    if side < 0:  # sealing strip behind the gap of the two doors
        plate(k, (b - 5, b + 2.2), (y1 + 0.5, y1 + 2), (z0, z1), "seam")
    free = b if side < 0 else a
    for z in (500, 930):  # catches at the free edge
        s = -side
        plate(k, tuple(sorted((free - s * 34, free - s * 8))), (y1 - 1, y1 + 10), (z, z + 30), "steel")
    for z in (520, 900):  # hinge leaves
        x = a if side < 0 else b
        plate(k, tuple(sorted((x, x - side * 24))), (y1 - 1, y1 + 2), (z, z + 46), "steeldark")
    return [panel, k.make("bits_door", m["sheet"]), n.make("bits_door_in", m["inside"])]


def plinth(m, arts):
    """Lower covers, base casting with four legs, casters."""
    x0, x1, z0, z1 = lay.PLINTH
    y0, y1 = span(*lay.PLINTH_D)
    out = [
        slab("low_front", (x0, x1), (y0, y0 + 3), (z0, z1 + 1), m["navy"], 1.4, 2),
        slab("low_rear", (x0, x1), (y1 - 3, y1), (z0, z1 + 1), m["navy"], 1.4, 2),
        slab("low_left", (x0, x0 + 3), (y0 + 3.6, y1 - 3.6), (z0, z1 + 1), m["navy"], 0.8, 1),
        slab("low_right", (x1 - 3, x1), (y0 + 3.6, y1 - 3.6), (z0, z1 + 1), m["navy"], 0.8, 1),
    ]
    k = Kit(arts)
    y = y1 + 0.4
    u0, v0, u1, v1 = k.rects["vent"][0]
    k.at().quad(
        [(-330, y, 230), (-530, y, 230), (-530, y, 330), (-330, y, 330)],
        (u0, v0, u0 + (u1 - u0) * 0.77, v0 + (v1 - v0) * 0.55),
    )
    plate(k, (x0 + 4, x1 - 4), (y0 + 4, y1 - 4), (z0 + 4, z0 + 6), "dark")
    r = lay.WHEEL
    for i, (x, d) in enumerate(lay.CASTERS):
        turn = (28, -8, -20, 35)[i]
        k.at(x, Y(d), z0 - 2).tube([(27, -13), (27, -6), (34, -4), (34, 5)], "steel", "z", 18)
        k.at(x, Y(d), 0, turn)
        for s in (-1, 1):
            n = k._add([(s * 17, -20, 110), (s * 17, 26, 110), (s * 17, 38, 34), (s * 17, 18, 24)])
            for f in ([n, n + 1, n + 2, n + 3], [n + 3, n + 2, n + 1, n]):
                k.poly(f, "steel")
        k.at(x, Y(d), 0, turn)
        k.box(34, 46, 4, "steel", y=3, z=107, floor=True)
        keep = k.m
        k.m = keep @ geo.Matrix.Translation((0, 26, r))
        k.tube([(r * 0.5, -13), (r - 4, -13), (r, -9), (r, 9), (r - 4, 13), (r * 0.5, 13)], "tyre", "x", 22)
        k.tube([(r * 0.5, -14), (r * 0.5, 14)], "steeldark", "x", 14)
        k.tube([(5, -21), (5, 21)], "alu", "x", 10)
        k.m = keep
    out.append(k.make("bits_casters", m["sheet"]))
    return out


def lid(m, arts, side):
    """Top cover, shut. A pan of sheet metal open below, two crossed flat bars, the latch bar and, at the right, a strip of foam."""
    x0, x1 = (X0, lay.SPLIT - 1.5) if side < 0 else (lay.SPLIT + 1.5, X1)
    yh = Y(lay.HINGE[0])
    y0, y1 = yh - lay.LID_L, yh
    z0, h = lay.LID_Z, lay.LID_H

    def ring(i, z, r, front=0.0):
        return geo.xy(
            geo.rrect(x1 - x0 - 2 * i, y1 - y0 - 2 * i - front, r, 4, (x0 + x1) / 2, (y0 + y1 + front) / 2), z0 + z
        )

    t = 2.4
    loops = [ring(t, h - t, 6), ring(t, 2.4, 6), ring(15, 2.4, 3), ring(15, 0, 3), ring(1, 0, 7), ring(0, 1, 8)]
    loops += [ring(i, h - 12 + q, 8 + i * 0.2) for i, q in ((0, 0), (0.9, 4.6), (3.5, 8.5), (7.4, 11.1), (12, 12))]
    pan = geo.loft("lid", loops, m["lid"])
    pan.data.flip_normals()  # an open pan: the loft takes its inside for the outside
    k = Kit(arts)
    top = z0 + h - t

    def at(x, along, down=0.0):  # `along` from the hinge
        return (x, yh - along, top - down)

    cross = ((-582, 0, 45, 735), (0, -582, 45, 735)) if side < 0 else ((106, 585, 172, 732), (585, 106, 172, 732))
    for i, (xa, xb, s0, s1) in enumerate(cross):
        k.at()
        a, b = geo.Vector(at(xa, s0, 3 + 3 * i)), geo.Vector(at(xb, s1, 3 + 3 * i))
        k.poly_bar(a, b, 30, 3, "bracket")
    xa, xb = (x0 + 60, x1 - 26) if side < 0 else (x0 + 34, x1 - 22)
    plate(k, (xa, xb), (yh - 791, yh - 770), (z0 + 34, z0 + 38), "chromate")
    plate(k, (xa, xb), (yh - 791, yh - 788), (z0 + 38, z0 + 52), "chromlow")
    for x in (xa + 16, xb - 16):
        plate(k, (x - 9, x + 9), (yh - 800, yh - 786), (z0 + 30, top), "steel")
        k.at(x, yh - 780, z0 + 26).tube([(6, 0), (6, 4), (3.4, 6), (3.4, 14)], "alu", "z", 12)
    for i in range(3):
        k.at(x0 + (x1 - x0) * (0.12 + 0.38 * i), y0 + 8, z0).tube(
            [(3.4, -1.8), (4.2, -1.2), (4.2, 0.2)], "seam", "z", 10
        )
    if side < 0:
        plate(k, (x0 + 4, x0 + 44), (yh - 716, yh - 694), (top - 16, top - 13), "bracket")
        k.at()
        k.wire(
            [(x0 + 22, yh - 705, top - 16), (x0 + 40, yh - 420, top - 30), (x0 + 80, yh - 60, z0 + 24)], 0.7, "steel"
        )
    else:
        plate(
            k, (x0 + 4, x1 - 4), (yh - 124, yh - 63), (top - 1.6, top - 0.2), "foam"
        )  # the console comes up against it
    # stud of the gas spring
    along, up = lay.STRUT_BALL
    x = lay.STRUTS[0 if side < 0 else 1]
    k.at(x - 14, yh - along, z0 + up).tube([(3, 0), (3, 9), (5.5, 11), (5.5, 16)], "alu", "x", 10)
    plate(k, (x - 17, x - 13), (yh - along - 12, yh - along + 12), (z0 + up - 10, top), "bracket")
    return [pan, k.make("bits_lid", m["sheet"])]


def tray(m, arts):
    """Receiving tray: two padded side panels, the floor that slopes up towards the machine, its low end lip, the cross bar."""
    x0, x1 = lay.TRAY_X
    z0, z1 = lay.TRAY_Z
    d0, d1 = lay.TRAY_D
    t = lay.TRAY_T
    out = []
    zm, h, xm, w = (z0 + z1) / 2, z1 - z0, (x0 + x1) / 2, x1 - x0
    for a, b in ((d0, d0 + t), (d1 - t, d1)):
        ya, yb = span(a, b)

        def ring(i, y, r):
            return geo.xz(geo.rrect(w - 2 * i, h - 2 * i, r, 5, xm, zm), y)

        # a frame with an inset cover on either side
        loops = [
            ring(13, ya + 1.2, 6),
            ring(12, ya + 1.2, 6),
            ring(11, ya, 7),
            ring(3.5, ya, 13),
            ring(1, ya + 1, 15),
            ring(0, ya + 3.5, 16),
        ]
        loops += [
            ring(0, yb - 3.5, 16),
            ring(1, yb - 1, 15),
            ring(3.5, yb, 13),
            ring(11, yb, 7),
            ring(12, yb - 1.2, 6),
            ring(13, yb - 1.2, 6),
        ]
        out.append(geo.loft("tray_side", loops, m["case"]))
    k = Kit(arts)
    ya, yb = Y(d0 + t) + 1.0, Y(d1 - t) - 1.0
    (xa, za), (xb, zb) = lay.slope(0), lay.slope(lay.FLOOR_L)
    (xc, zc), (xd, zd) = lay.slope(0, -2.0), lay.slope(lay.FLOOR_L, -2.0)
    k.at()
    u0, v0, u1, v1 = k.rects["floor"][0]
    n = k._add([(xa, ya, za), (xb, ya, zb), (xb, yb, zb), (xa, yb, za)])
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    n = k._add([(xc, ya, zc), (xd, ya, zd), (xd, yb, zd), (xc, yb, zc)])
    k.poly([n + 3, n + 2, n + 1, n], "traylow")
    n = k._add([(xb, ya, zb), (xb, yb, zb), (xd, yb, zd), (xd, ya, zd)])
    k.poly([n + 3, n + 2, n + 1, n], "traylow")
    # low lip across the open end, notched in the middle for a hand
    ym = lay.SHEET_Y
    lip = [
        (ya, z0 + 4),
        (yb, z0 + 4),
        (yb, za + 40),
        (ym + 88, za + 40),
        (ym + 62, za + 7),
        (ym - 62, za + 7),
        (ym - 88, za + 40),
        (ya, za + 40),
    ]
    for x, flip in ((xa - 3.0, True), (xa - 0.6, False)):
        n = k._add([(x, y, z) for y, z in lip])
        k.poly([n + i for i in (reversed(range(8)) if flip else range(8))], "tray")
    n = k._add([(xa - 3.0, y, z) for y, z in lip] + [(xa - 0.6, y, z) for y, z in lip])
    for i in range(8):
        j = (i + 1) % 8
        k.poly([n + i, n + j, n + 8 + j, n + 8 + i], "traylow")
    plate(k, (xa - 3, x1 + 2), (ya, yb), (z0 + 3, z0 + 5), "traylow")
    # carriers of the floor on both panels, with three nuts, and the bar near the machine
    for y, s in ((ya, 1), (yb, -1)):
        for i in range(3):
            x, z = lay.slope(60 + 44 * i, -9)
            k.at(x, y - 1.0 * s, z).tube(sorted([(4.6, 0.0), (4.6, 5.0 * s)], key=lambda q: q[1]), "steel", "y", 6)
    plate(k, (x1 - 26, x1 - 21), (ya, yb), (z1 - 74, z1 - 36), "steel")
    plate(k, (x1 - 21, x1 - 14), (ya, yb), (z1 - 74, z1 - 71), "steel")
    for d in (d0 + t + 40, d1 - t - 60):  # rails on which the tray hangs in the machine
        plate(k, (x1 - 21, x1 + 60), (Y(d), Y(d) + 20), (z1 - 66, z1 - 62), "steel")
    out.append(k.make("bits_tray", m["sheet"]))
    out.append(pile(m, arts))
    return out


def pile(m, arts):
    """A few blank sheets under the last one."""
    k = Kit(arts)
    h = lay.PAPER[1] / 2
    for i, (dx, dy, tw) in enumerate(((0.0, 1.6, 0.4), (2.2, -2.4, -0.5), (-0.4, 0.8, 0.2))):
        up0 = 0.6 + i * lay.PILE / 3
        up1 = up0 + lay.PILE / 3 - 0.3
        a, b = 8 + dx, 8 + dx + lay.PAPER[0]
        pts = [
            (a, -h, up0),
            (b, -h, up0),
            (b, h, up0),
            (a, h, up0),
            (a, -h, up1),
            (b, -h, up1),
            (b, h, up1),
            (a, h, up1),
        ]
        c, s = math.cos(math.radians(tw)), math.sin(math.radians(tw))
        q = []
        for t, y, up in pts:
            t, y = 116 + (t - 116) * c - y * s, (t - 116) * s + y * c
            x, z = lay.slope(t, up)
            q.append((x, lay.SHEET_Y + dy + y, z))
        k.at()
        n = k._add(q)
        for f in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            k.poly([n + j for j in f], "paperwhite")
    return k.make("bits_pile", m["sheet"])


def feeder(m, arts):
    """Paper feeder at the right end: front and rear housings, hood, the open end with the paper stack, chute below, the unilever."""
    x0, x1 = lay.FEED_X
    z0, z1 = lay.FEED_Z
    d0, d1 = lay.FEED_D
    t = lay.FEED_T
    hood = 96.0
    out = [
        geo.box("feed_front", (x1 - x0, t, z1 - z0), ((x0 + x1) / 2, Y(d0 + t / 2), z0), m["case"], 3.0, 3),
        geo.box("feed_rear", (x1 - x0, 120, z1 - z0), ((x0 + x1) / 2, Y(d1 - 60), z0), m["case"], 3.0, 3),
        geo.prism(
            "feed_hood",
            [
                (x0, z1 - hood),
                (x1 - 34, z1 - hood),
                (x1 - 1, z1 - hood + 30),
                (x1 - 1, z1 - 4),
                (x1 - 5, z1 - 0.6),
                (x0, z1 - 0.6),
            ],
            "y",
            Y(d0 + t) + 0.8,
            Y(d1 - 120) - 0.8,
            m["case"],
            1.2,
            2,
        ),
        geo.prism("feed_chute", lay.CHUTE, "y", *span(*lay.CHUTE_D), m["case"], 2.0, 2),
    ]
    k = Kit(arts)
    ya, yb = Y(d0 + t), Y(d1 - 120)
    # inside: wall to the machine, floor, tray plate, stack, guides
    plate(k, (x0, x0 + 3), (ya, yb), (z0 + 2, z1 - hood), "innerlow")
    plate(k, (x0, x1 - 6), (ya, yb), (z0, z0 + 3), "steeldark")
    ym, h = lay.SHEET_Y, lay.PAPER[1] / 2
    base, high = 318.0, 178.0
    plate(k, (x0 + 5, x1 - 14), (ya + 12, yb - 12), (base - 4, base), "steel")
    sx0, sx1 = x0 + 6, x1 - 16 + 14  # the long edge of the sheets looks out to the right
    sx1 = sx0 + min(lay.PAPER[0], sx1 - sx0)
    k.at((sx0 + sx1) / 2, ym, base).box(sx1 - sx0, 2 * h, high, "paperwhite")
    u0, v0, u1, v1 = k.rects["pile"][0]
    k.at().quad(
        [
            (sx1 + 0.2, ym - h, base),
            (sx1 + 0.2, ym + h, base),
            (sx1 + 0.2, ym + h, base + high),
            (sx1 + 0.2, ym - h, base + high),
        ],
        (u0, v0, u1, v1),
    )
    for s in (-1, 1):
        y = ym + s * (h + 4)
        plate(k, (x0 + 30, x1 - 4), tuple(sorted((y, y + 2 * s))), (z0 + 14, z1 - hood), "steel")
        plate(k, (x1 - 8, x1 - 5), tuple(sorted((y + 2 * s, y + 26 * s))), (z0 + 14, z1 - hood), "steel")
    # sensing bar, snubbers and the sniffer that lifts the top sheet
    plate(k, (x0 + 40, x0 + 52), (ym - 60, ym + 60), (base + high + 4, base + high + 7), "alu")
    for y in (-46, 46):
        plate(k, (x0 + 20, x0 + 90), (ym + y - 14, ym + y + 14), (base + high + 12, base + high + 34), "steeldark")
        k.at(x0 + 55, ym + y, base + high + 2).tube([(9, 0), (11, 4), (6, 10)], "rubber", "z", 12)
    k.at(x0 + 70, 0, z1 - hood - 12).tube([(6, ya), (6, yb)], "alu", "y", 10)
    # unilever for the paper length
    x, d, w, foot, high = lay.UNILEVER
    plate(k, (x - w / 2 - 5, x + w / 2 + 5), (Y(d) - 60, Y(d) + 60), (foot - 0.6, foot + 0.2), "seam")
    plate(k, (x - w / 2, x + w / 2), (Y(d) - 4, Y(d) + 4), (foot - 2, foot + high), "polyblack")
    plate(k, (x - 2, x + 7), (Y(d) - 4.6, Y(d) - 4), (foot + 22, foot + 46), "yellowcap")
    # quarter-turn studs of the front cover, latch on the outer side
    for x, z in ((x0 + 43, 333), (x1 - 62, 393)):
        k.at(x, Y(d0), z).tube([(8, -1.2), (8, 0)], "alu", "y", 14)
        k.at(x, Y(d0) - 1.4, z).box(11, 0.4, 1.8, "seam", z=-0.9)
    plate(k, (x1 - 0.5, x1 + 5), (Y(d0 + 12), Y(d0 + 30)), (536, 560), "steel")
    out.append(k.make("bits_feeder", m["sheet"]))
    return out


def cables(m):
    """Mains lead and the lead to the Alto: the manual has the mains come in through the base casting; both places are an ESTIMATE."""
    y = Y(lay.PLINTH_D[1])
    a = geo.tube(
        "cord_mains",
        [
            (330, y - 30, 160),
            (330, y + 14, 150),
            (336, y + 60, 60),
            (352, y + 90, 9.5),
            (420, y + 120, 9.5),
            (500, y + 112, 9.5),
        ],
        7.5,
        m["cord"],
        8,
        5,
    )
    b = geo.tube(
        "cord_alto",
        [
            (-250, y - 30, 160),
            (-250, y + 14, 150),
            (-256, y + 54, 60),
            (-270, y + 82, 8.5),
            (-330, y + 112, 8.5),
            (-420, y + 104, 8.5),
        ],
        6.5,
        m["cord"],
        8,
        5,
    )
    return [a, b]


def far(m, arts):
    """Shell for the distance: same outlines, no inside."""
    W0, W1 = X0, X1
    s = slab
    yf, yr = Y(0), Y(lay.REAR)
    out = [s("f", (W0, W1), (yf, yr), (FZ0, FZ1), m["case"])]
    hx0, hx1, hz0, hz1 = lay.HOLE
    geo.cut(out[0], [s("c", (hx0, hx1), (yf - 5, yf + lay.DOOR_D + 1), (hz0, hz1), None)])
    t0, t1 = Y(lay.TRAY_D[0] + lay.TRAY_T), Y(lay.TRAY_D[1] - lay.TRAY_T)
    geo.cut(out[0], [s("c", (W0 - 5, W0 + 60), (t0, t1), (lay.TRAY_Z[0], 1000), None)])
    x0, x1, z0, z1 = lay.PLINTH
    y0, y1 = span(*lay.PLINTH_D)
    out.append(s("f", (x0, x1), (y0, y1), (z0, z1 + 2), m["navy"]))
    a, b, zb, zt = lay.DOOR[0], lay.DOOR[1], lay.DOOR[2] + lay.RAIL[1], lay.DOOR[3] - lay.RAIL[0]
    for p, q in ((a, lay.DOOR_SPLIT - 1.5), (lay.DOOR_SPLIT + 1.5, b)):
        out.append(s("f", (p, q), (Y(lay.DOOR_D), Y(lay.DOOR_D) + 4), (zb, zt), m["blue"]))
    yh = Y(lay.HINGE[0])
    for p, q in ((X0, lay.SPLIT - 1.5), (lay.SPLIT + 1.5, X1)):
        out.append(s("f", (p, q), (yh - lay.LID_L, yh), (lay.LID_Z, lay.H), m["lid"], 7, 1))
    fx0, fx1 = lay.FEED_X
    fz0, fz1 = lay.FEED_Z
    d0, d1 = lay.FEED_D
    t = lay.FEED_T
    box = s("f", (fx0, fx1), span(d0, d1), (fz0, fz1), m["case"])
    geo.cut(box, [s("c", (fx0 + 30, fx1 + 5), (Y(d0 + t), Y(d1 - 120)), (fz0 + 6, fz1 - 90), None)])
    out += [box, geo.prism("f", lay.CHUTE, "y", *span(*lay.CHUTE_D), m["case"])]
    tx0, tx1 = lay.TRAY_X
    for p, q in ((lay.TRAY_D[0], lay.TRAY_D[0] + lay.TRAY_T), (lay.TRAY_D[1] - lay.TRAY_T, lay.TRAY_D[1])):
        out.append(
            geo.prism(
                "f",
                geo.rrect(tx1 - tx0, lay.TRAY_Z[1] - lay.TRAY_Z[0], 14, 2, (tx0 + tx1) / 2, sum(lay.TRAY_Z) / 2),
                "y",
                *span(p, q),
                m["case"],
            )
        )
    k = Kit(arts)
    for lo, hi in ((lay.DOOR[2], zb), (zt, lay.DOOR[3])):
        plate(k, (a, b), (Y(lay.DOOR_D) + 1, Y(lay.DOOR_D) + 6), (lo, hi), "alu")
    (xa, za), (xb, zb2) = lay.slope(0), lay.slope(lay.FLOOR_L)
    k.at()
    n = k._add([(xa, t0, za), (xb, t0, zb2), (xb, t1, zb2), (xa, t1, za)])
    k.poly([n, n + 1, n + 2, n + 3], "tray")
    k.poly([n + 3, n + 2, n + 1, n], "traylow")
    plate(k, (xa - 3, xa), (t0, t1), (lay.TRAY_Z[0], za + 36), "tray")
    h = lay.PAPER[1] / 2
    plate(k, (fx0 + 31, fx1 - 6), (lay.SHEET_Y - h, lay.SHEET_Y + h), (318, 496), "paperwhite")
    for x, d in lay.CASTERS:
        k.at(x, Y(d) + 20, lay.WHEEL).tube([(lay.WHEEL, -12), (lay.WHEEL, 12)], "tyre", "x", 10)
        plate(k, (x - 20, x + 20), (Y(d) - 20, Y(d) + 24), (70, 124), "steel")
    x, d, w, foot, high = lay.UNILEVER
    plate(k, (x - w / 2, x + w / 2), (Y(d) - 4, Y(d) + 4), (foot, foot + high), "polyblack")
    out.append(k.make("f", m["sheet"]))
    return out
