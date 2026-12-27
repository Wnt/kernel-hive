"""Covers of the Xerox 8044 printer: top cover with console, front door, side and rear covers, output bin, cassettes, what stands behind the door.

Each function returns objects in the floor frame of xerox8044_layout.py. Objects named fill_<what> only hide the emptiness of the closed model.
"""

import math

import geo
from machines import xerox8044_layout as lay
from machines.ibm5160_boards import Kit

W, D, T = lay.W, lay.D, lay.SIDE_T


def slab(name, x, y, z, mat, r=0.0, seg=2):
    return geo.box(
        name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0]), mat, r, seg
    )


def bar(k, prof, y0, y1, col):
    """Solid bar along y from an outline (x, z), counter-clockwise seen from the front."""
    k.at()
    a, b = (k._add([(x, y, z) for x, z in prof]) for y in (y0, y1))
    n = len(prof)
    for i in range(n):
        j = (i + 1) % n
        k.poly([a + i, a + j, b + j, b + i][::-1], col)
    k.poly([a + i for i in range(n)], col)
    k.poly([b + i for i in reversed(range(n))], col)


def plate(k, x, y, z, col):
    """Box by its three ranges."""
    k.at((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0]).box(x[1] - x[0], y[1] - y[0], z[1] - z[0], col, floor=True)


def field(arts, name, places):
    """Texture places in one picture of the sheet, from fractions of its width and height."""
    u0, v0, u1, v1 = arts["xt"]["rects"][name][0]
    return [(u0 + (u1 - u0) * u, v0 + (v1 - v0) * v) for u, v in places]


# --- top cover -------------------------------------------------------------------------------


def top(m, arts):
    """(objects, {lamp: object}): the top cover, its console with keys, flip cards, two lamps and the code L1 in the window."""

    def prof(i):
        return [
            (-D + i, lay.LID - 2 * i),
            (D - i, lay.LID - 2 * i),
            (D - i, lay.H - i),
            (lay.RIDGE, lay.H - i),
            (-D + i, lay.LIP - i),
        ]

    lid = geo.prism("top", prof(0), "x", -W, W, m["case"], 4.0, 3)
    geo.cut(lid, [geo.prism("c", prof(3.0), "x", -W + 3, W - 3, None)])
    n, y, p, z0, z1 = lay.SLOTS_LID
    geo.cut(lid, [slab("s", (-W - 5, -W + 8), (y + p * i - 2.4, y + p * i + 2.4), (z0, z1), None) for i in range(n)])
    x, y0, y1 = lay.ACCESS  # joint round the toner cover, which runs over the right edge
    geo.cut(lid, [slab("c", (x, W + 5), (y0 - 0.7, y0 + 0.7), (lay.LID - 5, lay.H + 5), None)])
    geo.cut(lid, [slab("c", (x, W + 5), (y1 - 0.7, y1 + 0.7), (lay.LID - 5, lay.H + 5), None)])
    geo.cut(lid, [slab("c", (x - 0.7, x + 0.7), (y0, y1), (lay.H - 1.6, lay.H + 5), None)])
    x0, x1, y0, y1 = lay.CONSOLE
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    long = (y1 - y0) / math.cos(math.radians(lay.TILT))
    tilt = (lay.TILT, 0, 0)
    well = geo.prism("c", geo.rrect(x1 - x0, long, 5, 3), "z", -1.2, 6, None)
    geo.move(well, (xm, ym, lay.slope(ym)), tilt)
    geo.cut(lid, [well])

    k = Kit(arts)

    def on(x, y, up=0.0):
        s, c = math.sin(math.radians(lay.TILT)), math.cos(math.radians(lay.TILT))
        return k.at(x, y - s * up, lay.slope(y) + c * up, 0, 0, lay.TILT)

    on(xm, ym, -1.0)
    outline = geo.rrect(x1 - x0 - 1, long - 1, 4.6, 3)
    a = k._add([(px, py, 0) for px, py in outline])
    k.poly(
        list(range(a, a + 16)),
        field(arts, "console", [(px / (x1 - x0 - 1) + 0.5, py / (long - 1) + 0.5) for px, py in outline]),
    )
    a0, a1, b0, b1 = lay.WINDOW
    on((a0 + a1) / 2, (b0 + b1) / 2, -1.0).box(a1 - a0, (b1 - b0) * 1.02, 0.5, "window")
    for name, (x, y) in lay.KEYS.items():
        on(x, y, -1.0).box(lay.KEY + 1.4, lay.KEY + 1.4, 0.15, "seam")
        on(x, y, -0.9).box(lay.KEY, lay.KEY, 2.2, "keyside", top="key_" + name, taper=0.5)
    for x, y in lay.LAMPS.values():
        on(x, y, -0.9)
        k.tube([(3.7, 0), (3.7, 0.35), (3.1, 0.35)], "keyside", "z", 12)
    # flip cards: a pad on a base plate
    x0, x1, y0, y1 = lay.CARDS
    long = (y1 - y0) / math.cos(math.radians(lay.TILT))
    on((x0 + x1) / 2, (y0 + y1) / 2, 0.0).box(x1 - x0, long, 2.0, "lever", floor=True)
    for i in range(6):
        k.box(
            x1 - x0 - 2 - i * 0.3,
            long - 2 - 0.8 * i,
            0.8,
            ("flip", "fliplow")[i % 2],
            y=0.4 * i,
            z=2.0 + i,
            top="card" if i == 5 else None,
            floor=True,
        )
    # the seam under the cover is black to its full length in P, so a dark return stands behind its edge
    rim = slab("top_return", (-W + 3.5, W - 3.5), (-D + 3.5, lay.DOOR_BACK), (lay.DOOR_TOP + 0.6, lay.LID + 1), m["dark"])
    out = [lid, rim, k.make("top_console", m["sheet"])]
    live = {}
    for name, (x, y) in lay.LAMPS.items():
        k = Kit(arts)
        on(x, y, -0.6).tube([(3.0, 0), (2.9, 0.9), (1.7, 1.6)], "lampoff", "z", 9)
        live[name] = [k.make(name, m["sheet"], 60)]
    k = Kit(arts)
    on((a0 + a1) / 2, (b0 + b1) / 2, -0.42)
    for x, y, w, h in (
        (-10, -5.6, 7, 1.6),
        (-13, -2.8, 1.6, 5),
        (-13, 2.8, 1.6, 5),
        (9, -2.8, 1.6, 5),
        (9, 2.8, 1.6, 5),
    ):
        x, w = x * 0.8, w * 0.9
        n = k._add(
            [(x - w / 2, y - h / 2, 0), (x + w / 2, y - h / 2, 0), (x + w / 2, y + h / 2, 0), (x - w / 2, y + h / 2, 0)]
        )
        k.poly([n, n + 1, n + 2, n + 3], "segoff")
    live["lamp_warming"] = [k.make("lamp_warming", m["sheet"])]
    out += [o for v in live.values() for o in v]
    out.append(slab("fill_top", (-W + 4, W - 4), (-D + 6, D - 6), (lay.LID + 1, lay.LIP - 7), m["dark"]))
    return out, live


# --- front door --------------------------------------------------------------------------------


def door(m, arts):
    """The front door: one moulding with a deep recess, open at the red panel, which has a stepped hole for the cassettes."""
    zm, h = (lay.Z0 + lay.DOOR_TOP) / 2, lay.DOOR_TOP - lay.Z0
    rw, r0, r1 = lay.RECESS
    fw, f0, f1 = lay.FLOOR
    t = lay.THICK

    def ring(half, z0, z1, y, r):
        return geo.xz(geo.rrect(2 * half, z1 - z0, r, 5, 0, (z0 + z1) / 2), y)

    def edge(i, y, r):
        return geo.xz(geo.rrect(2 * (W - i), h - 2 * i, r, 5, 0, zm), y)

    loops = [edge(0, lay.DOOR_BACK, 3), edge(0, -D + 5, 3), edge(1.4, -D + 1.4, 4), edge(5, -D, 6)]
    loops += [
        ring(rw + 7, r0 - 7, r1 + 7, -D, 26),
        ring(rw + 2, r0 - 2, r1 + 2, -D + 1.6, 23),
        ring(rw - 2, r0 + 3, r1 - 5, -D + 6, 21),
    ]
    loops += [
        ring(fw + 5, f0 - 5, f1 + 7, lay.DEEP - 5, 12),
        ring(fw, f0, f1, lay.DEEP - 1, 8),
        ring(fw, f0, f1, lay.DEEP + 3, 8),
    ]
    loops += [
        ring(fw + 8, f0 - 8, f1 + 9, lay.DEEP - 1, 14),
        ring(rw + 4, r0 - 4, r1 + 3, -D + 7, 24),
        ring(rw + 8, r0 - 8, r1 + 8, -D + t, 26),
    ]
    loops += [edge(t + 3, -D + t, 5), edge(t, lay.DOOR_BACK, 3)]
    shell = geo.loft("door", loops, m["case"], closed=True)
    n, x, p, w, z0, z1 = lay.GRILLE
    slots = [
        geo.prism("s", geo.rrect(w, z1 - z0, 1.6, 1, x + p * i, (z0 + z1) / 2), "y", -D - 6, lay.DEEP + 12, None)
        for i in range(n)
    ]
    geo.cut(shell, slots)
    k = Kit(arts)
    zy = [(lay.GRILLE[4] - 8, lay.DEEP + 4.5), (lay.GRILLE[5] + 8, -D + 26)]  # black foam behind the grille
    a = k._add([(sx, y, z) for z, y in zy for sx in (-196, 196)])
    k.poly([a, a + 1, a + 3, a + 2], "bindark")
    k.poly([a, a + 2, a + 3, a + 1], "bindark")
    hole = lay.HOLE
    y0, y1 = lay.DEEP, lay.DEEP + 2.6
    out = [shell]
    red = geo.prism("door_red", geo.rrect(2 * fw - 0.6, f1 - f0 - 0.6, 7.6, 3, 0, (f0 + f1) / 2), "y", y0, y1, None)
    geo.cut(red, [geo.prism("c", hole, "y", y0 - 9, y1 + 9, None)])
    out.append(painted(red, arts, "red", m["sheet"]))
    x0, x1, z0, z1 = lay.STRIP
    k.at()
    y = -D - 0.35
    k.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], "strip")
    c = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    for (p0, q0), (p1, q1) in zip(c, [*c[1:], c[0]], strict=True):
        n = k._add([(p0, y, q0), (p1, y, q1), (p1, -D, q1), (p0, -D, q0)])
        k.poly([n + 3, n + 2, n + 1, n], "strip")
    # inside of the door, figure 2-18: a stiffening sheet below, catches at the free edge
    prof = [(-250, 60), (250, 60), (250, 150), (205, 150), (150, 205), (60, 205), (20, 250), (-215, 250), (-250, 215)]
    bar(k, prof, -D + t + 0.3, lay.DOOR_BACK - 6, "innerlight")
    for z in (250, 700):
        plate(k, (W - 20, W - 6), (lay.DOOR_BACK - 26, lay.DOOR_BACK - 4), (z, z + 30), "steelgrey")
    out.append(k.make("door_small", m["sheet"]))
    return out


def painted(ob, arts, col, mat):
    """Give a boolean's result one flat colour of the printed sheet."""
    me = ob.data
    lyr = me.uv_layers.get("art") or me.uv_layers.new(name="art")
    for q in lyr.data:
        q.uv = arts["xt"]["patch"][col]
    me.materials.clear()
    me.materials.append(mat)
    for p in me.polygons:
        p.material_index = 0
    return ob


# --- sides and rear ------------------------------------------------------------------------------


def pan(name, s, m):
    """Side cover: a sheet with its edges turned in."""
    y0, y1 = lay.SIDE_Y
    x0, x1 = sorted((s * W, s * (W - T)))
    ob = slab(name, (x0, x1), (y0, y1), (lay.Z0, lay.DOOR_TOP), m["case"], 2.5, 2)
    a, b = sorted((s * (W - 2), s * (W - T - 5)))
    geo.cut(ob, [slab("c", (a, b), (y0 + 2, y1 - 2), (lay.Z0 + 2, lay.DOOR_TOP - 2), None)])
    return ob


def studs(k, places, axis, at, s, r=6.0):
    """Quarter-turn fasteners with their slot."""
    for p, z in places:
        k.at(at, p, z) if axis == "x" else k.at(p, at, z)
        prof = [(r, 0), (r, 1.0 * s), (r - 1, 1.5 * s)]
        k.tube(prof if s > 0 else [(r - 1, -1.5), (r, -1.0), (r, 0)], "fastener", axis, 16)
        d = (0.3, 7.6, 1.4) if axis == "x" else (7.6, 0.3, 1.4)
        o = {"x": s * 1.45, "z": -0.7} if axis == "x" else {"y": s * 1.45, "z": -0.7}
        k.box(*d, "seam", floor=True, **o)


def left(m, arts):
    """Left cover with the output bin of the first build (B1): opening, louvred ramp, dark tray, inner wall with the exit slot."""
    y0, y1, z0, z1 = lay.OPENING
    ym, zm = (y0 + y1) / 2, (z0 + z1) / 2
    cover = pan("left", -1, m)
    geo.cut(cover, [geo.prism("c", geo.rrect(y1 - y0, z1 - z0, 9, 4, ym, zm), "x", -W - 9, -W + 30, None)])
    n, y, p, a, b = lay.SLOTS_SIDE
    geo.cut(cover, [slab("s", (-W - 5, -W + 9), (y + p * i - 2.4, y + p * i + 2.4), (a, b), None) for i in range(n)])

    def ring(out, x, r):
        return geo.yz(geo.rrect(y1 - y0 + 2 * out, z1 - z0 + 2 * out, r, 4, ym, zm), x)

    frame = [
        ring(8, -W + 0.5, 17),
        ring(8, -W - 1.0, 17),
        ring(7, -W - 1.6, 16),
        ring(1, -W - 1.6, 10),
        ring(0, -W - 1.0, 9),
        ring(0, -W + T, 9),
        ring(1.5, -W + T, 10),
        ring(1.5, -W + 0.5, 10),
    ]
    out = [cover, geo.loft("left_frame", frame, m["case"], closed=True)]
    k = Kit(arts)
    rx1, rz1 = lay.RAMP[1]
    lip = [(-W + 1.5, z0 + 0.3), (rx1, rz1), (rx1, rz1 - 3), (-W + 1.5, z0 - 2.7)]
    ramp = geo.prism("bin_ramp", lip, "y", y0 - 1, y1 + 1, m["case"])
    g = math.atan2(rz1 - z0, rx1 + W)
    cuts = []
    for i in range(22):
        c = slab("s", (-26, 25), (-2.7, 2.7), (-12, 12), None)
        cuts.append(geo.move(c, (-236.0, y0 + 24 + 19.0 * i, z0 + (W - 236.0) * math.tan(g)), (0, -math.degrees(g), 0)))
    geo.cut(ramp, cuts)
    out.append(ramp)
    tb = lay.EDGE[1] - 3
    out.append(slab("bin_wall", (rx1 - 2, rx1), (y0 - 1, y1 + 1), (rz1 - 2, lay.tray(rx1) - 4), m["case"]))
    for y, s in ((y0, -1), (y1, 1)):  # light end walls as far as the ramp goes
        prof = [(-W + 3, z0 - 1), (rx1, rz1 - 1), (rx1, z1 + 1.5), (-W + 3, z1 + 1.5)]
        out.append(geo.prism("bin_end", prof, "y", *sorted((y + s * 0.2, y + s * 2.0)), m["case"]))
    n = k._add(
        [(x, y, z) for y in (y0, y1) for x, z in ((-W + 6, z0 - 9), (rx1, rz1 - 11))]
    )  # black behind the louvres
    k.poly([n, n + 1, n + 3, n + 2], "bindark")
    k.poly([n, n + 2, n + 3, n + 1], "bindark")
    ex = lay.EXIT
    plate(k, (-W + T, ex), (y0 - 1.8, y1 + 1.8), (z1 + 1.5, z1 + 4), "bindark")
    for y, s in ((y0, -1), (y1, 1)):
        prof = [(rx1 - 1, lay.tray(rx1) - 9), (ex, lay.tray(ex) - 9), (ex, z1 + 2), (rx1 - 1, z1 + 2)]
        bar(k, prof, *sorted((y + s * 0.4, y + s * 1.8)), "bindark")
    ze = lay.tray(ex)
    plate(k, (ex, ex + 2), (y0 - 1.8, y1 + 1.8), (ze - 9, ze + 3), "bindark")
    plate(k, (ex, ex + 2), (y0 - 1.8, y1 + 1.8), (ze + 13, z1 + 4), "bindark")
    k.at(ex + 6, 0, ze + 16).tube([(3, y0 + 4), (3, y1 - 4)], "alu", "y", 8)  # exit rolls: ESTIMATE
    for y in (-150, -45, 80, 185):
        k.at(ex + 6, 0, ze + 16).tube([(8.4, y - 9), (9, y - 8), (9, y + 8), (8.4, y + 9)], "rubber", "y", 14)
    # tray: outer edge with a hand notch, a finger and a set-back front part, as both pictures show it
    x0 = lay.EDGE[0]
    plan = [
        (x0, y1 - 1),
        (x0, 2),
        (x0 + 5, -4),
        (x0 + 38, -8),
        (x0 + 38, -28),
        (x0 + 6, -32),
        (x0 + 1, -38),
        (x0 + 1, -62),
        (x0 + 6, -70),
        (x0 + 34, -78),
        (x0 + 34, y0 + 1),
        (ex - 1, y0 + 1),
        (ex - 1, y1 - 1),
    ]
    t = geo.loft("bin_tray", [[geo.Vector((x, y, lay.tray(x) - d)) for x, y in plan] for d in (0.0, lay.THICK)], None)
    out.append(painted(t, arts, "binbrown", m["sheet"]))
    for a, b in ((3, y1 - 1),):
        bar(
            k,
            [(x0, tb + 3), (x0 + 2, tb + 3), (x0 + 2, lay.tray(x0) + 3.4), (x0, lay.tray(x0) + 3.0)],
            a,
            b,
            "binbrown",
        )
    for y in (y0 + 1, y1 - 3):  # end cheeks, rising inwards
        bar(
            k,
            [
                (x0 + 1, lay.tray(x0)),
                (ex - 2, lay.tray(ex)),
                (ex - 2, lay.tray(ex) + 14),
                (x0 + 24, lay.tray(x0) + 22),
                (x0 + 1, lay.tray(x0) + 3),
            ],
            y,
            y + 2,
            "binbrown",
        )
    studs(k, [(235, 92), (-235, 92)], "x", -W, -1)
    out.append(k.make("bin_small", m["sheet"]))
    y0, y1, z0, z1 = -270, 288, 772, 832
    out.append(slab("fill_left", (-W + 3, -W + 5), (y0, y1), (z0, z1), m["dark"]))
    return out


def right(m, arts):
    k = Kit(arts)
    studs(k, [(235, 92), (-235, 92)], "x", W, 1)
    return [pan("right", 1, m), k.make("right_small", m["sheet"])]


def rear(m, arts):
    """Rear cover after figure 2-6: two hand grips, square grille, bumpers, fasteners, cable notch."""
    y0, y1 = lay.REAR_Y
    ob = slab("rear", (-W, W), (y0, y1), (lay.Z0, lay.DOOR_TOP), m["case"], 2.5, 2)
    geo.cut(ob, [slab("c", (-W + 2, W - 2), (y0 - 5, y1 - 2), (lay.Z0 + 2, lay.DOOR_TOP - 2), None)])
    xm, w, h = lay.NOTCH
    geo.cut(
        ob,
        [
            geo.prism(
                "c", geo.rrect(w, h + 40, (0.1, 24, 24, 0.1), 6, xm, lay.Z0 + (h - 40) / 2), "y", y0 - 9, y1 + 9, None
            )
        ],
    )
    a, b, c, d = lay.MESH
    geo.cut(ob, [slab("c", (a, b), (y1 - 9, y1 + 9), (c, d), None)])
    grips = [(-255, -201), (201, 255)]
    geo.cut(ob, [slab("c", (*g,), (y1 - 9, y1 + 9), (715, 810), None) for g in grips])
    k = Kit(arts)
    for i in range(15):
        x = a + (i + 0.5) * (b - a) / 15
        z = c + (i + 0.5) * (d - c) / 15
        plate(k, (x - 1.4, x + 1.4), (y1 - 2.4, y1 - 0.4), (c, d), "innerlight")
        plate(k, (a, b), (y1 - 3.0, y1 - 1.0), (z - 1.4, z + 1.4), "innerlight")
    for i, (p, q) in enumerate(grips):  # cups with a pull on the inner side
        for r in ((p, p + 1.5), (q - 1.5, q)):
            plate(k, r, (y0 + 1, y1 - 1), (715, 810), "strip")
        for r in ((715, 716.5), (808.5, 810)):
            plate(k, (p, q), (y0 + 1, y1 - 1), r, "strip")
        plate(k, (p, q), (y0 + 1, y0 + 2.5), (715, 810), "strip")
        x = q - 17 if i == 0 else p + 3
        plate(k, (x, x + 14), (y1 - 5, y1 - 1), (717, 808), "lever")
    for x, z in ((-196, 112), (196, 112)):
        k.at(x, y1, z).tube([(13, 0), (13, 3), (10, 7), (5, 8)], "rubber", "y", 16)
    studs(k, [(-246, 66), (246, 66)], "y", y1, 1)
    return [ob, k.make("rear_small", m["sheet"])]


# --- cassettes -----------------------------------------------------------------------------------


def cassette(m, arts, i):
    """Paper cassette: tray with its walls, a stack of paper, a front with a paler label field."""
    (x0, x1, z0, z1), *_ = lay.TRAYS[i]
    y0, y1 = lay.TRAY_Y
    front = geo.prism(
        "cassette_front",
        geo.rrect(x1 - x0, z1 - z0, (1.5, 8, 1.5, 1.5), 3, (x0 + x1) / 2, (z0 + z1) / 2),
        "y",
        y0,
        y0 + 7,
        None,
        1.0,
        1,
    )
    k = Kit(arts)
    a, b, c, d = lay.TAB
    y = y0 - 0.25
    n = k._add(
        [
            (x0 + x, y, z0 + z)
            for x, z in ((a, c), (b, c), (b, d - 7), (b - 2, d - 2), (b - 7, d), (a + 7, d), (a + 2, d - 2), (a, d - 7))
        ]
    )
    round8 = ((a, c), (b, c), (b, d - 7), (b - 2, d - 2), (b - 7, d), (a + 7, d), (a + 2, d - 2), (a, d - 7))
    k.poly(
        [n + j for j in range(8)], field(arts, f"size{i}", [((x - a) / (b - a), (z - c) / (d - c)) for x, z in round8])
    )
    ya = y0 + 7
    plate(k, (x0 + 2, x1 - 2), (ya, y1), (z0 + 1, z0 + 3), "red")
    for x in (x0 + 2, x1 - 4):
        plate(k, (x, x + 2), (ya, y1), (z0 + 3, z1 - 3), "red")
    plate(k, (x0 + 4, x1 - 4), (y1 - 2, y1), (z0 + 3, z1 - 3), "red")
    long = (279.4, 355.6)[i]
    xm, yb = (x0 + x1) / 2, y1 - 8
    p, r, zt = lay.PAPER[0] / 2, yb - long, z0 + 26
    c = [(xm - p, r), (xm + p, r), (xm + p, yb), (xm - p, yb)]
    k.at()
    for (a0, b0), (a1, b1) in zip(c, [*c[1:], c[0]], strict=True):
        k.quad([(a0, b0, z0 + 3.1), (a1, b1, z0 + 3.1), (a1, b1, zt), (a0, b0, zt)], "pile")
    n = k._add([(*q, zt) for q in c])
    k.poly([n, n + 1, n + 2, n + 3], "stackpaper")
    plate(k, (xm - 30, xm + 30), (r - 4, r - 1.5), (z0 + 3, z1 - 5), "steelgrey")
    plate(k, (x0 + 2, x1 - 2), (ya, y0 + 112), (z1 - 3, z1 - 1.5), "seam")  # lid over the front end
    for s in (-1, 1):  # corner snubbers that hold the sheets down
        plate(k, (xm + s * (p - 9) - 10, xm + s * (p - 9) + 10), (yb - 14, yb + 2), (zt + 0.4, zt + 1.4), "steelgrey")
    return [painted(front, arts, "red", m["sheet"]), k.make("cassette_body", m["sheet"])]


# --- behind the door -------------------------------------------------------------------------------


def frontplate(m, arts):
    """Front plate of the frame after figures 2-16 and 2-18: main switch, print counter, interlock, latches, cassette selector."""
    f = lay.FP
    ob = slab("frontplate", (-W + T, W - T), (f, f + 3), (62, 832), None)
    x0, x1, z0, z1 = lay.ENGINE
    cx = [
        (x - (4 if x < 0 else -4), z + s)
        for (x, z), s in zip([(-130, 490), (-77, 383), (187, 383), (136, 490)], (-1, 0, 0, -1), strict=True)
    ]
    hole = [cx[0], (-134, 440), (-81, 440), (-81, 381), (191, 381), (191, 432), (140, 432), cx[3]]
    wide = [
        (x + (-4 if x < 0 else 4), z + (4 if z > 480 or z == 432 else -4)) for x, z in hole
    ]  # the black field below hides the edge of the plate
    geo.cut(ob, [geo.prism("c", wide, "y", f - 9, f + 9, None)])
    z0 += 4  # a bridge of plate stays between cassettes and engine
    geo.cut(
        ob,
        [
            geo.prism(
                "c",
                [(x0, z0), (x1, z0), (x1, z1), (40, z1), (30, z1 + 26), (-60, z1 + 26), (-70, z1), (x0, z1)],
                "y",
                f - 9,
                f + 9,
                None,
            )
        ],
    )
    a, b, c, d = lay.PSU
    geo.cut(ob, [slab("c", (a - 2, b + 2), (f - 9, f + 9), (c - 2, d + 2), None)])
    out = [painted(ob, arts, "innerlight", m["sheet"])]
    k = Kit(arts)
    plate(k, (-W + T + 1, W - T - 1), (f - 34, f), (742, 830), "innerlight")
    g = f - 34
    plate(k, (-139, 230), (g - 2, g), (752, 820), "inner")  # raised field with plates that cannot be read
    for x, w, c in ((-30, 44, "flip"), (14, 128, "flip"), (146, 60, "fliplow")):
        plate(k, (x, x + w), (g - 2.6, g - 2), (766 if w != 60 else 762, 806 if w != 60 else 794), c)
    plate(k, (-250, -222), (g - 1.5, g), (757, 797), "keyside")  # main switch: a rocker in its frame
    n = k.at(-236, g - 1.5, 777, 0, 0, 90)
    n.box(17, 28, 7, "black", taper=2.5)
    k.box(1.4, 9, 0.2, "white", y=7, z=7.0)
    plate(k, (-212, -176), (g - 3, g), (762, 792), "black")  # print counter
    plate(k, (-206, -182), (g - 3.4, g - 3), (770, 784), "flip")
    plate(k, (-208, -178), (g - 6, g), (742, 754), "steelgrey")  # interlock
    for x, z in ((-218, 590), (222, 590), (148, 650)):  # plates round the fixing holes
        plate(k, (x - 13, x + 13), (f - 0.8, f), (z - 13, z + 13), "black")
        k.at(x, f - 0.8, z).tube([(7, -0.5), (7, 0)], "innerlight", "y", 16)
    for z in (300, 320, 340):  # louvres, figure 2-18
        plate(k, (-150, 60), (f - 5, f), (z, z + 7), "innerlight")
    x0, x1, y0, z, t = lay.LEVER  # cassette selector, turned aside as in the photo
    bar(k, [(x0, z), (x1, z), (x1, z + t), (x0, z + t)], y0, f - 4, "lever")
    k.at((x0 + x1) / 2, 0, z + t / 2).tube([(4.6, f - 6), (4.6, f + 40)], "steelgrey", "y", 12)
    n = k.at()._add(
        [(x, f - 1.2, z) for x, z in ((-160, 356), (212, 356), (212, 499), (-160, 499))]
        + [(x, f - 1.2, z) for x, z in hole]
    )
    for face in (
        (0, 1, 8, 7),
        (0, 7, 6, 5),
        (0, 5, 4, 3),
        (1, 2, 9, 8),
        (2, 10, 9),
        (2, 11, 10),
        (2, 3, 4, 11),
    ):  # black round the cassettes
        k.poly([n + i for i in face], "bindark")
    out.append(k.make("frontplate_small", m["sheet"]))
    out.append(slab("fill_engine", (-140, 137), (f + 34, f + 36), (486, 702), m["dark"]))
    # sleeve of the cassettes: dark, closed all round, open at the front
    w = [
        (hx, hz)
        for hx, hz in (
            (-134.5, 491),
            (-134.5, 440),
            (-81.5, 440),
            (-81.5, 380.5),
            (191.5, 380.5),
            (191.5, 432.5),
            (140.5, 432.5),
            (140.5, 491),
        )
    ]
    out.append(geo.loft("fill_well", [geo.xz(w, f + 2), geo.xz(w, 130)], m["dark"], cap0=False))
    geo_flip(out[-1])
    q = Kit(arts)
    for s in (-1, 1):  # dark strips behind the joints at the corners
        a, b = sorted((s * (W - 17.5), s * (W - 3)))
        plate(q, (a, b), (-290.5, lay.SIDE_Y[0] - 1.5), (62, 832), "seam")
        plate(q, (a, b), (lay.SIDE_Y[1] + 0.6, lay.REAR_Y[0] - 0.6), (62, 832), "seam")
    out.append(q.make("fill_seams", m["sheet"]))
    return out


def geo_flip(ob):
    """Turn the faces of an open box inwards: it is seen from inside."""
    ob.data.flip_normals()


# --- frame, castors, cables ---------------------------------------------------------------------------


def base(m, arts):
    """Floor pan, castors with the locks of the front pair, cable strain reliefs."""
    k = Kit(arts)
    plate(k, (-W + T + 1, W - T - 1), (lay.FP, lay.SIDE_Y[1] - 2), (57, 62), "steelgrey")
    for x, y in lay.CASTERS:
        s = 1 if x > 0 else -1
        k.at(x, y, 28)
        for a, b in ((-23, -5), (5, 23)):
            k.tube([(23, a), (27, a + 1.5), (28, a + 4), (28, b - 4), (27, b - 1.5), (23, b)], "tyre", "x", 24)
        for a, b in ((-24.2, -23), (23, 24.2)):
            k.tube([(18, a), (18, b)], "steelgrey", "x", 20)
        k.at(x, y, 28).tube([(7, 0), (7, 26)], "steelgrey", "z", 12)
        plate(k, (x - 22, x + 22), (y - 22, y + 22), (52, 57), "steelgrey")
        if y < 0:  # lever: push down to lock
            plate(k, (x - 8, x + 8), (y - 26, y - 6), (54, 57), "steelgrey")
            plate(k, (x - 8 * s - 5, x - 8 * s + 5), (y - 25, y - 22), (56, 84), "steelgrey")
    return [k.make("base_small", m["sheet"])]


def cables(m):
    """Interface cable and mains cord out of the notch in the rear cover; they end short. Their places are ESTIMATE."""
    x = lay.NOTCH[0]
    out = []
    for dx, r, side in ((-11, 6.2, -26), (12, 4.6, 34)):
        pts = [
            (x + dx, 268, 74),
            (x + dx, 296, 71),
            (x + dx, 326, 62),
            (x + dx + side * 0.2, 350, 38),
            (x + dx + side * 0.5, 368, 14),
            (x + dx + side, 398, r + 0.3),
            (x + dx + 1.7 * side, 432, r + 0.3),
        ]
        out.append(geo.tube("cable", pts, r, m["dark"], 10, 5))
    return out


def fills(m, arts):
    """Blocks that keep the empty case dark in the closed model."""
    out = [slab("fill_rim", (-W + 5, W - 5), (-289, 318), (lay.DOOR_TOP - 5, lay.LID + 0.8), m["dark"])]
    out.append(slab("fill_rear", (-W + 8, W - 8), (lay.REAR_Y[0] - 3, lay.REAR_Y[0] + 5), (112, 828), m["dark"]))
    out.append(slab("fill_core", (-W + T + 3, W - T - 3), (-180, 296), (63, 372), m["dark"]))
    return out
