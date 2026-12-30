"""System board of the Sun Ultra 45 with its steel tray, and what comes off it: processors, coolers, memory, NVRAM, battery.

Board frame: a mm from the rear edge to the front, h mm up, height towards the open side (ultra45_layout.AXES). Heights of
parts are estimates, as the only square photo shows them from straight above. Sources: sources.md, "Inside".
"""

import math

import geo

from machines.gateway import boards as gateway_boards
from machines.ultra45 import layout as lay
from machines.dc5800.units import dye
from machines.gateway.boards import sheet
from machines.ultra45.case import pierced

PORTS = ((387.9, 15.0, 13.0, 27.0, "ink"), (358.8, 31.0, 10.0, 18.0, "serial"), (319.8, 31.0, 10.0, 18.0, "serial"), (289.2, 13.6, 14.0, 16.4, "steel"), (266.3, 13.6, 14.0, 16.4, "steel"), (235.5, 32.0, 18.5, 16.4, "steel"))  # fmt: skip

BANKS = ((0, 1, 2, 3), (4, 5, 6, 7))  # memory slots of each processor


def Kit(arts, frame=((0, 0, 0), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))):
    return gateway_boards.Kit({"gwin": arts["xt"]}, frame)


def onboard(arts):
    return Kit(arts, (lay.AT, lay.AXES))


def spot(a, h, z=0.0):
    """Place in the upright case of a point on the board."""
    return (lay.AT[0] - z, lay.AT[1] - a, lay.AT[2] + h)


def mm(px, lay=lay):
    return px / lay.K


# --- small parts --------------------------------------------------------------------------------------


def coil(k, x, y, ln, wide, up, core, lay=lay):
    """Wound ring standing on edge."""
    k.at(*lay.at(x, y), 0, 90 if up else 0)
    r = ln / 2 - 0.7
    keep = k.m.copy()
    k.m = keep @ geo.Matrix.Translation((0, 0, r + 0.8))
    w = wide / 2 - 0.7
    k.tube(
        [
            (r * 0.45, -w + 0.4, "ink"),
            (r * 0.5, -w, core),
            (r * 0.94, -w),
            (r, -w + 0.5),
            (r, w - 0.5),
            (r * 0.94, w),
            (r * 0.5, w, "ink"),
            (r * 0.45, w - 0.4, "ink"),
        ],
        core,
        "y",
        14,
    )
    more = (14, -14, 42, -42, 166, 194, 138, 222) if core == "grey" else ()  # the close windings of dark coils
    for deg in (0, 28, -28, 180, 208, 152, *more):
        c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        k.wire(
            [
                (c * q, v, s * q)
                for q, v in ((r * 0.5, -w - 0.2), (r + 0.5, -w - 0.3), (r + 0.5, w + 0.3), (r * 0.5, w + 0.2))
            ],
            0.55,
            "lace",
            4,
        )
    k.m = keep


def discretes(k, lay=lay):
    for x, y, dia, h, turn in lay.CANS:
        k.at(*lay.at(x, y, h), 0)
        r = dia / 2
        k.box(dia * 0.98, dia * 0.98, 1.1, "ink", z=0.1)
        if dia > 9:
            k.tube([(r, 1), (r, h - 0.6), (r * 0.9, h, "cap")], "ink", "z", 14)
        else:
            k.tube([(r * 0.94, 1), (r, 1.8), (r, h - 0.5), (r * 0.9, h)], "cap", "z", 9)
        if turn is not None:  # coloured half of the top
            q = [math.radians(turn - 70 + 140 * i / 5) for i in range(6)]
            n = k._add([(r * 0.88 * math.cos(t), r * 0.88 * math.sin(t), h + 0.04) for t in q])
            k.poly([n + i for i in range(6)], "violet")
    for x, y, a, b, up, core in lay.COILS:
        coil(k, x, y, a, b, up, core, lay)
    for x, y, side in lay.FETS:
        k.at(*lay.at(x, y), 0, {"n": 0, "s": 180, "e": -90, "w": 90}[side])
        k.box(6.2, 5.6, 2.2, "chip", y=-0.7, z=0.15, taper=0.15)
        k.box(5.4, 1.6, 0.6, "tin", y=2.8, z=0.1)
        for i in (-1, 1):
            k.box(0.9, 1.8, 0.5, "tin", x=i * 2.2, y=-4.2, z=0.05)
    for x, y, a, b, h, sides, name in lay.CHIPS:
        k.at(*lay.at(x, y), 0)
        a, b = mm(a, lay), mm(b, lay)
        legs = 1.4 if sides else 0
        k.box(
            a - (legs if sides in "xb" and sides else 0),
            b - (legs if sides in "yb" and sides else 0),
            h,
            "chip",
            z=0.12,
            taper=0.12,
        )
        if name:
            k.label(name, a * 0.72, b * 0.72, z=h + 0.16)
        n = "legs20" if max(a, b) > 11 else "legs8"
        for deg, ln, half in ((0, a, b), (180, a, b), (90, b, a), (-90, b, a)):
            if (deg in (0, 180) and sides in ("y", "b")) or (deg in (90, -90) and sides in ("x", "b")):
                k.at(*lay.at(x, y), 0, deg)
                q = [
                    (-ln / 2 + 0.5, -half / 2 - 0.5, 0.07),
                    (ln / 2 - 0.5, -half / 2 - 0.5, 0.07),
                    (ln / 2 - 0.5, -half / 2 + legs / 2, h * 0.6),
                    (-ln / 2 + 0.5, -half / 2 + legs / 2, h * 0.6),
                ]
                k.quad(q, n)
    for x, y, a, b in lay.CRYSTALS:
        k.at(*lay.at(x, y), 0).box(mm(a, lay), mm(b, lay), 3.2, "crystal", z=0.1, taper=0.5)
    for n, (x, y, a, b) in lay.BGA.items():
        k.at(*lay.at(x, y), 0).box(mm(a, lay), mm(a, lay), 1.0, "boardgreen", z=0.5)
        k.box(mm(b, lay), mm(b, lay), 1.1, "chip", z=1.5, taper=0.8, top=n if n == "uli" else None)
        if n == "sas":
            k.at(*lay.at(x, y), 2.62).coin(8.6, 0.02, "sas", 24)
    for x, y, a, b in lay.HEADERS:
        k.at(*lay.at(x, y), 0).box(a * 2.54, b * 2.54, 2.4, "ink", z=0.05)
        for i in range(a):
            for j in range(b):
                k.box(0.64, 0.64, 6.0, "gilt", (i - (a - 1) / 2) * 2.54, (j - (b - 1) / 2) * 2.54, 2.4)
    x, y, a, b = lay.MEZZ
    k.at(*lay.at(x, y), 0).box(mm(a, lay), mm(b, lay), 5.4, "ink", z=0.1)
    k.box(mm(a, lay) - 5, 1.6, 0.1, "steeld", z=5.5)
    for x, y in lay.SCREWS:
        k.at(*lay.at(x, y), 0).tube(
            [(4.0, 0.05), (4.0, 1.0), (3.4, 2.0), (1.6, 2.5), (1.4, 1.6, "ink")], "tin", "z", 14
        )


def sinks(k):
    """Finned coolers of the bridge chips, held by wire clips; the clip's course over the black one is seen on the photo."""
    for x, y, w, t, rows, cols, col, clip in lay.SINKS:
        h = 22.0 if col == "sinkblack" else 11.0
        a, b = mm(w), mm(t)
        k.at(*lay.at(x, y, h), 0)
        k.box(a * 0.86, b * 0.86, 2.4, "chip", z=0.2)
        k.box(a, b, 2.6, col, z=2.6, floor=True)
        px, py = a / cols, b / rows
        for i in range(cols):
            for j in range(rows):
                k.box(px * 0.62, py * 0.5, h - 5.2, col, (i - (cols - 1) / 2) * px, (j - (rows - 1) / 2) * py, 5.2)
        q = (a, b) if clip == "x" else (b, a)
        if clip:
            pts = [
                (-q[0] / 2 - 3, 3, 0.4),
                (-q[0] / 2 - 2, 0, h - 4),
                (-q[0] / 2 + 4, 0, 7.4),
                (q[0] / 2 - 4, 0, 7.4),
                (q[0] / 2 + 2, 0, h - 4),
                (q[0] / 2 + 3, -3, 0.4),
            ]
            k.wire(pts if clip == "x" else [(v, u, z) for u, v, z in pts], 0.8, "pin", 5)


def sockets(k):
    for x0, x1, y, kind in lay.SLOTS:
        a0, h = lay.at(x0, y)
        a1, _ = lay.at(x1, y)
        k.at((a0 + a1) / 2, h, 0)
        ln = a1 - a0
        if kind == "pcix":
            k.box(ln, 8.6, 15.0, "slotgreen", z=0.1, top="s:pcix")
        else:
            k.box(ln, 7.6, 11.2, "ivory", z=0.1, top="s:pcie" if ln > 70 else "s:short")
            if ln > 70:  # retention latch at the front end
                k.box(5.0, 6.0, 9.0, "white", ln / 2 + 2.6, 0, 0.2)
                k.box(9.0, 3.0, 2.4, "white", ln / 2 + 7.0, 0, 7.0, floor=True)
    dimm_slots(k)
    for i in range(2):  # processor sockets, two pale strips beside each, bushes for the cooler's screws
        a, h = cpu_mid(i)
        k.at(a, h, 0).box(54, 54, 3.0, "ink", z=0.2)
        k.label("socket", 52, 52, z=3.24)
        for s in (-1, 1):
            k.box(74, 3.4, 2.4, "ivory", 0, s * 30.6, 0.2)
        for x, y in foot_screws(i):
            k.at(*lay.at(x, y), 0).tube([(3.0, 0.1), (3.0, 5.6), (1.6, 5.6), (1.5, 3.0, "ink")], "tin", "z", 12)


def dimm_slots(k, lay=lay):
    for y, blue in lay.DIMMS:
        a, h = lay.at(lay.DIMM_X, y)
        k.at(a, h, 0).box(
            130.0, 6.8, 7.0, "slotblue" if blue else "slotblack", z=0.1, top="s:blue" if blue else "s:black"
        )
        for s in (-1, 1):
            k.box(7.4, 7.0, 9.0, "slotblue" if blue else "slotblack", s * 69.0, 0, 0.1)
            k.box(4.6, 5.0, 12.4, "white", s * 70.4, 0, 8.0)
            k.box(2.0, 5.0, 4.0, "white", s * 72.6, 0, 16.0, floor=True)


def foot_screws(i):
    return [(x, y) for x in (290, 431) for y in ((178, 243), (303, 369))[i]]


def edge_body(k, lay=lay, pin="copper"):
    """Draws a socket on the front edge, its mouth to the front."""
    a = lay.W

    def body(n, deep, high, col, top=None, over=0.0, pins=0.0):
        y0, y1 = lay.EDGE[n]
        h = (lay.at(0, y0)[1] + lay.at(0, y1)[1]) / 2
        ln = (y1 - y0) / lay.K
        k.at(a - deep / 2 + over, h, 0).box(deep, ln, high, col, z=0.3, floor=True)
        if top:  # mouth, looking to the front
            x, z0, z1 = a + over + 0.06, 1.0, high - 0.6
            k.at().quad(
                [
                    (x, h - ln / 2 + 0.6, z0),
                    (x, h + ln / 2 - 0.6, z0),
                    (x, h + ln / 2 - 0.6, z1),
                    (x, h - ln / 2 + 0.6, z1),
                ],
                top,
            )
        if pins:
            for i in range(int(ln / pins)):
                for z in (3.4, 7.6):
                    b = h + (i - (int(ln / pins) - 1) / 2) * pins
                    k.at(a - deep + over - 1.5, b, z).box(3.4, 0.9, 0.9, pin, floor=True)
                    k.at(a - deep + over - 3.0, b, 0).box(0.9, 0.9, z + 0.8, pin)
        return h, ln

    return body


def edge(k):
    """Sockets along the front edge; the plugs' own latches are left out."""
    body = edge_body(k)
    body("j3", 9, 9.6, "ink", "j3", 0, 2.4)
    body("j11", 8.6, 9.6, "ink", "j11")
    body("j20", 9, 10.6, "ink", "p6", 0, 4.2)
    body("p2", 6, 11.6, "white", "p9", 0, 4.2)
    body("p1", 6, 11.6, "white", "p12", 0, 4.2)
    body("usb2", 9, 9.0, "white", "p6")
    body("j36", 9, 8.6, "ink", "p6")
    body("j42", 11, 9.0, "grey", "j42")
    for n in ("fan1", "fan2"):
        y0, y1 = lay.EDGE[n]
        x, h = lay.at(566, (y0 + y1) / 2)
        k.at(x, h, 0).box(8.0, 5.6, 5.0, "white", z=0.2)
    k.at(*lay.at(*lay.P5), 0).box(13, 6, 7.0, "white", z=0.2)


def ports(k, sockets=PORTS):
    """Bodies behind the plate at the rear; their faces belong to the closed model."""
    for z, wide, deep, high, col in sockets:
        k.at(deep / 2 - 0.9, z - lay.AT[2], 0).box(deep + 0.6, wide, high, col, z=0.3, taper=0.1)
        if col == "serial":
            k.at(deep + 1.2, z - lay.AT[2], 0).box(3.0, wide - 7, high - 5, "ink", z=0.3)
        if col == "ink":
            for i in (-1, 1):
                k.at(deep / 2 - 0.9, z - lay.AT[2] + i * 7.6, 0).box(deep - 3, 0.3, high - 4, "tin", z=1)


def tray(m, arts):
    """Steel sheet that carries the board, with the lifting handles above and below."""
    x, out = 78.4, []

    def yz(px, py):
        a, h = lay.at(px, py)
        return lay.AT[1] - a, lay.AT[2] + h

    y0, z0, z1 = lay.AT[1], lay.AT[2] - 0.6, lay.AT[2] + lay.H - 1
    front = [yz(655, 696), yz(655, 236), yz(618, 90), yz(582, 72)]
    outline = [(y0, z0), (front[0][0], z0), *front[1:3], (front[3][0], z1), (y0, z1)]
    ya, za = yz(615, 434)
    slot = geo.rrect(24, 108, 11.5, 6, ya, za)
    ob = pierced("btray", outline[::-1], [slot], "x", x - 1, -1, m["galv"], 1.0)
    out.append(ob)
    rimmed = geo.loft(
        "bslot",
        [
            [(x - 1 - d, *p) for p in geo.rrect(24 + 2 * q, 108 + 2 * q, 11.5 + q, 6, ya, za)]
            for q, d in ((2.2, 0), (1.4, 1.2), (0, 1.2), (0, -0.9))
        ],
        m["galv"],
        False,
        False,
    )
    out.append(dye(rimmed, arts, m, "lime"))
    ys = front[1][0]
    out.append(geo.box("blip", (2, 1.0, z1 - 90 - z0), (x - 2, ys + 0.5, z0), m["galv"], 0))
    for z, up in ((z0 - 1.0, -1), (z1 - 0.6, 1)):  # handles, folded towards the open side
        pts = [(72.8, 83), (72.8, 203), (30, 201), (-24, 194), (-31, 187), (-31, 99), (-24, 92), (30, 85)]
        h = geo.prism("bhandle", pts, "z", z, z + 1.0, m["galv"])
        geo.cut(
            h,
            [geo.prism("c", geo.rrect(19, w, 9, 5, x, 143), "z", z - 3, z + 4, None) for x, w in ((-14, 70), (32, 78))],
        )
        out.append(h)
    return out


def board(m, arts):
    k = onboard(arts)
    sheet(k, "board", [(0, 0), (lay.W, 0), (lay.W, lay.H), (0, lay.H)], (0, 0, lay.W, lay.H))
    discretes(k)
    sinks(k)
    sockets(k)
    edge(k)
    ports(k)
    holder(k)
    for p in lay.SCREWS:  # stand-offs under the board
        k.at(*lay.at(*p), -4.0).tube([(3.2, 0), (3.2, 2.4)], "tin", "z", 8)
        k.at(*lay.at(*p), -6.6).tube([(2.6, 0), (3.6, 0.7), (3.6, 1.4)], "tin", "z", 10)
    # prints on the tray
    a, h = lay.at(612, 166)
    k.at(a - 1, h + 1, -3.8).label("latchtext", 19, 27)
    return [k.make("bits_board", m["inside"]), *tray(m, arts)]


# --- what comes off ------------------------------------------------------------------------------------


def latch(m, arts):
    """Round latch with the Sun mark that locks the tray; its handle points down when locked."""
    k = onboard(arts)
    a, h = lay.at(609, 248)
    k.at(a, h, -3.4).tube([(15.4, 0), (15.4, 3.4), (14.6, 4.2)], "pale", "z", 32)
    k.box(13, 30, 2.4, "pale", 6.5, -15.6, 1.6, taper=0.5)  # clears the folded front edge of the tray when turned
    k.at(a, h, -3.4).box(15, 15, 0.05, "pale", z=4.2, top="disc")
    k.at(a, h, -4.6).tube([(5, 0), (5, 1.4)], "steeld", "z", 12)
    return k.make("bits_latch", m["inside"]), spot(a, h)


def cpu_mid(i):
    _, _, y0, y1 = lay.CPUS[i]
    a0, h1 = lay.at(lay.FOOT_X[0], y0)
    a1, h0 = lay.at(lay.FOOT_X[1], y1)
    return (a0 + a1) / 2, (h0 + h1) / 2


def processor(m, arts, i):
    """UltraSPARC IIIi module: carrier under a bare gold-coloured lid. Its pads are an estimate."""
    k = onboard(arts)
    a, h = cpu_mid(i)
    k.at(a, h, 3.5).box(52, 52, 2.4, "pcbg", taper=0.2)
    k.box(49, 49, 2.2, "gilt", z=2.4, taper=0.3, top="ihs")
    n = k._add([(-26, -26, 0), (26, -26, 0), (26, 26, 0), (-26, 26, 0)])
    u0, v0, u1, v1 = k.rects["lands"][0]
    k.poly([n + 3, n + 2, n + 1, n], [(u0, v1), (u1, v1), (u1, v0), (u0, v0)])
    return [k.make("bits_cpu", m["inside"])]


def cooler(m, arts, i):
    """Finned cooler under a folded cover with a pressed oval, a fan with a ring guard on its front, and a foot plate with four screws."""
    k = onboard(arts)
    y0, y1, _, _ = lay.CPUS[i]
    top = 76.0
    a0, h1 = lay.at(lay.COOLER_X[0], y0, top)
    a1, h0 = lay.at(lay.COOLER_X[1], y1, top)
    a2, _ = lay.at(lay.COOLER_X[2], y1, top)
    am, hm = cpu_mid(i)
    hc, wide = (h0 + h1) / 2, h1 - h0 - 0.8
    p0, q1 = lay.at(lay.FOOT_X[0], lay.CPUS[i][2])
    p1, q0 = lay.at(lay.FOOT_X[1], lay.CPUS[i][3])
    k.at((p0 + p1) / 2, (q0 + q1) / 2, 8.4).box(p1 - p0, q1 - q0, 5.0, "steel", floor=True)
    for x, y in foot_screws(i):
        k.at(*lay.at(x, y), 13.4).tube(
            [(3.4, 0), (3.4, 1.2), (2.4, 2.2), (1.4, 2.3), (1.3, 1.6, "ink")], "tin", "z", 12
        )
    k.at((a0 + a1) / 2, hc, 13.4).box(a1 - a0, wide - 2, 3.0, "tin", floor=True)
    n = 26
    for j in range(n):
        q = (j + 0.5) / n
        out = 3.6 * abs(math.sin(math.tau * q)) ** 0.6  # rear edge of the fins in two bows
        x0 = a0 - out + 1.0
        k.at((x0 + a1) / 2, hc + (q - 0.5) * (wide - 3), 16.0).box(a1 - x0, 0.5, top - 18, "steeld", floor=False)
    # cover: roof and two short sides
    k.at((a0 + a1) / 2, hc, 0)
    ln = a1 - a0
    k.box(ln, wide, 0.8, "plate", z=top - 0.8, floor=True)
    for s in (-1, 1):
        k.box(ln, 0.8, top - 14.2, "plate", y=s * (wide / 2 - 0.4), z=13.4, floor=True)
    # oval pressed into the roof
    ov = [(p[0] + 6, p[1]) for p in geo.rrect(mm(28) - 1.4, mm(90), 6.6, 5)]
    rows = []
    for d, z in ((0, 0.03), (1.1, 1.0), (2.4, 1.0), (3.4, 0.25)):
        rows.append(k._add([(6 + (x - 6) * (1 - d / 8), y * (1 - d / 27), top + z) for x, y in ov]))
    c = len(ov)
    for u, v in zip(rows, rows[1:], strict=False):
        for q in range(c):
            k.poly([u + q, u + (q + 1) % c, v + (q + 1) % c, v + q], "plate")
    k.poly([rows[-1] + q for q in range(c)], "plate")
    metal = k.make("bits_cooler", m["inmetal"])
    k = onboard(arts)
    hz = top - wide / 2 - 1.0
    k.at(a1 + 0.2, hc, hz, 0, 90).fan(wide, a2 - a1 - 0.4, wide / 2 - 2.6, 14.0, 9, 1)
    k.at(a2 + 1.4, hc, hz, 0, 90)  # guard: four rings on a cross, held at the fan's corners
    for r in (10, 17, 24, 31):
        k.wire(
            [(r * math.cos(math.tau * j / 24), r * math.sin(math.tau * j / 24), 0) for j in range(25)], 0.55, "steel", 4
        )
    c = wide / 2 - 4.5
    for s in (-1, 1):
        k.wire([(-c, -s * c, 0.9), (c, s * c, 0.9)], 0.6, "steel", 4)
    # lead to its header on the front edge
    y = lay.EDGE["fan1" if i == 0 else "fan2"]
    ax, ah = lay.at(566, (y[0] + y[1]) / 2)
    start = (a2 - 5, hc + (-20 if i == 0 else 22), top - 3)
    for j, c in enumerate(("wyellow", "blue", "leadgreen")):
        o = (j - 1) * 1.5
        mid = [
            (a2 + 12, start[1] + o + (-10 if i == 0 else 8), 60),
            ((a2 + ax) / 2 + 8, (start[1] + ah) / 2 + o, 38),
            (ax - 14, ah + o, 24),
            (ax, ah + o, 17),
        ]
        k.at().lead([(start[0], start[1] + o, start[2]), *mid, (ax, ah + o, 10.6)], 0.65, c, 5, 4)
    k.at(ax, ah, 5.4).box(7.0, 5.0, 5.4, "white", floor=True)
    return [metal, k.make("bits_coolerfan", m["inside"])]


def memory(m, arts, slots, lay=lay):
    k = onboard(arts)
    for i in slots:
        a, h = lay.at(lay.DIMM_X, lay.DIMMS[i][0])
        k.at(a, h, 4.0, 0, 0, 90)  # x along the slot, y away from the board
        base = k.m.copy()
        n = k._add([(x, y, z) for z in (-0.65, 0.65) for x, y in ((-66.7, 0), (66.7, 0), (66.7, 30.5), (-66.7, 30.5))])
        for p, q in ((3, 2), (1, 2), (0, 3)):
            e = [n + p, n + q, n + q + 4, n + p + 4]
            k.poly(e if (p, q) != (1, 2) else e, "boardgreen")
            k.poly(e[::-1], "boardgreen")
        for s, face in ((1, "dimm1"), (-1, "dimm0")):
            k.m = base @ geo.Matrix.Rotation(math.pi if s < 0 else 0, 4, "Y")
            k.label(face, 133.4, 30.5, 0, 15.25, 0.66)
            for j in range(9):
                if s > 0 and 2 < j < 6:
                    continue  # the label and the registers sit there
                k.box(10.0, 12.6, 1.1, "chip", -56 + 14 * j, 13.8, 0.7, taper=0.1)
            if s > 0:
                for x in (-14, 14):
                    k.box(13, 6.2, 1.1, "chip", x, 14.0, 0.7, taper=0.1)
    return [k.make("bits_ram", m["inside"])]


def nvram(m, arts):
    """Memory of the machine's settings on its small carrier, with a yellow label."""
    k = onboard(arts)
    x, y, a, b = lay.NVRAM
    k.at(*lay.at(x, y, 12), 0).box(mm(a), mm(b), 4.4, "ink", z=0.4)
    k.box(mm(a) - 0.8, mm(b) - 0.8, 7.0, "chip", z=4.8, taper=0.3)
    k.box(mm(a) - 2.0, mm(b) - 2.2, 0.06, "chip", z=11.8, top="nvram")
    return [k.make("bits_nvram", m["inside"])]


def battery(m, arts, lay=lay):
    k = onboard(arts)
    k.at(*lay.at(*lay.BATTERY), 2.8).tube([(9.6, 0), (10.0, 0.3), (10.0, 2.7), (9.6, 3.0)], "cap", "z", 28)
    k.coin(9.5, 3.03, "battery", 28)
    return [k.make("bits_battery", m["inside"])]


def holder(k, lay=lay):
    """Black ring of the battery, on the board."""
    k.at(*lay.at(*lay.BATTERY), 0).tube([(11.4, 0.1), (11.4, 4.6), (10.4, 4.6), (10.4, 2.6)], "ink", "z", 28)
    k.box(5, 1.2, 6.0, "tin", y=11.2, z=0.2)
