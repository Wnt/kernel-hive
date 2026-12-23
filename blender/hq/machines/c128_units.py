"""The Commodore 128's top shield, the back of its keyboard, the power lamp and what the two case halves have inside;
used by c128_open.py. SCALED from photographs of an opened machine through solved cameras unless marked ESTIMATE."""

import math

import bits
import geo
from machines import c128_case as cc
from machines import c128_layout as lay
from machines.a500_units import slab, upright

ZB = lay.ZB
WIRES = ["#1c1c1e", "#7a4a2a", "#b5302a", "#d9702b", "#e2c23a", "#2f7f5b", "#2d4f9a", "#74508c", "#96969a", "#dcdad2"]
LEAD = ("black", "brown", "wirered", "orangew", "yellow", "green2", "blue", "violet", "grey", "cream")


# --- top shield -------------------------------------------------------------------


def slope(y):
    """Height of the shield: level behind, falling to the front from its crease."""
    (yl, zl), c = lay.LOW, lay.CREASE
    return lay.TOP if y > c else lay.TOP - (c - y) * (lay.TOP - zl) / (c - yl)


def shield(m):
    t, th = m["tin"], 0.7
    y0, x0, x1 = lay.LOW[0], -199.0, 192.5
    level = slab("sheet", lay.SHIELD, lay.TOP, th, t)
    front = geo.loft(
        "sheet",
        [
            [geo.Vector((x, y, slope(y) + d)) for y, d in ((lay.CREASE, 0), (y0, 0), (y0, th), (lay.CREASE, th))]
            for x in (x0, x1)
        ],
        t,
    )
    tools = {True: [], False: []}
    for y, xs in lay.HOLES.items():
        for x in xs:
            tools[y > lay.CREASE].append(geo.cylinder("c", 4.3, slope(y) - 5, slope(y) + 5, "z", None, (x, y), 12))
    for (x, y), r in (((35, -17), 7), ((11.4, 41), 7.2)):
        tools[True].append(geo.cylinder("c", r, 20, 40, "z", None, (x, y), 20))
    tools[True].append(geo.prism("c", geo.rrect(36.5, 19.5, 9.6, 6, 149.4, 92.3), "z", 20, 40, None))
    tools[True].append(geo.box("c", (12, 20, 20), (171.6, 129, 20), None, 0))
    tools[False].append(geo.box("c", (20.8, 13, 40), (-170.4, -81.5, 0), None, 0))
    for x in (-199, 2, 199):
        tools[False].append(geo.box("c", (14 if x == 2 else 26, 30, 40), (x, -90, 0), None, 0))
    for a, b, c, d in lay.FINGERS:
        if d > lay.CREASE > c:  # one window runs across the crease
            tools[True].append(geo.box("c", (b - a, d - c, 30), ((a + b) / 2, (c + d) / 2, 10), None, 0))
            tools[False].append(geo.box("c", (b - a, d - c, 30), ((a + b) / 2, (c + d) / 2, 10), None, 0))
        else:
            tools[True].append(geo.box("c", (b - a, d - c, 30), ((a + b) / 2, (c + d) / 2, 10), None, 0))
    geo.cut(level, tools[True], t)
    geo.cut(front, tools[False], t)
    geo.cut(front, [geo.box("c", (31, 16, 40), (-48.5, -79, 0), None, 0)], t)  # wide foot of the window over U18
    p = [level, front]
    touch = ZB + 7.95  # just clear of a socketed chip's face
    for a, b, c, d in lay.FINGERS:  # the strip hangs from the rear edge of its window
        w, ln = (b - a) * 0.68, d - c
        run = [(d + 0.2, lay.TOP), (d - 0.36 * ln, touch), (c + 0.12 * ln, touch)]
        for (ya, za), (yb, zb) in zip(run, run[1:], strict=False):  # two flat pieces, so that the bend stays crisp
            side = [(ya, za), (yb, zb), (yb, zb + 0.6), (ya, za + 0.6)]
            p.append(geo.loft("finger", [[geo.Vector((x, y, z)) for y, z in side] for x in (a + 1.0, a + 1.0 + w)], t))
    p.append(upright("lip", (-189, y0), (-7, y0), slope(y0) - 1.0, slope(y0) + 0.5, t))
    p.append(upright("lip", (11, y0), (186, y0), slope(y0) - 1.0, slope(y0) + 0.5, t))
    zf = ZB + 0.75
    for x, y in lay.SCREWS:  # tabs bent down to the board, each under a screw
        rear = y > 0
        e = 138 if rear else -74.6
        z1 = slope(e) + 0.3
        p.append(upright("leg", (x - 5, e), (x + 5, e), zf, z1, t))
        p.append(
            geo.box(
                "tab",
                (8 if rear else 10, abs(y - e) + (1.6 if rear else 4.6), th),
                (x, (y + e) / 2 + (0.8 if rear else -2.3), zf),
                t,
                0,
            )
        )
        if rear and x > 180:
            p.append(geo.box("tab", (10, 3, th), (x, 137, lay.TOP), t, 0))
    p.append(upright("leg", (187.0, -74.6), (192.5, -74.6), zf, slope(-74.6) + 0.3, t))
    p.append(geo.box("tab", (18, 12, th), (196.4, -80.4, zf), t, 0))
    return p


def fixings(k, spots, z, r=3.6):
    """Screw heads with their threads."""
    for x, y in spots:
        k.at(x, y, z).tube([(0.6, -6.5), (1.4, -5.6), (1.4, 0)], "solder", "z", 8)
        k.tube([(r, 0), (r, 0.6), (r * 0.8, 1.7), (r * 0.5, 2.1)], "solder", "z", 14)
        for w, d in ((r, 0.8), (0.8, r)):
            k.box(w, d, 0.06, "black", z=2.1)


# --- keyboard ----------------------------------------------------------------------


def on_back(k, x, s, h, turn=0.0):
    """Local frame on the underside of the keyboard: z points out of it, x still to the right."""
    k.at(*cc.on_slope(x, s, h), 0, 0, 180 + cc.SLOPE)
    if turn:
        k.m = k.m @ bits.Matrix.Rotation(math.radians(turn), 4, "Z")
    return k


def plate(k, pts, z0, z1, col):
    """Flat plate of any outline (anticlockwise)."""
    n, c = k._add([(x, y, z) for z in (z0, z1) for x, y in pts]), len(pts)
    k.poly([n + c + i for i in range(c)], col)
    k.poly([n + i for i in reversed(range(c))], col)
    for i in range(c):
        j = (i + 1) % c
        k.poly([n + i, n + j, n + c + j, n + c + i], col)


BACK = -10.9  # the phenol board's outer face, across the key slope


def keyboard(m, uv, rects):
    """Under the closed model's caps and plate: the frame's rims and the brown board with all it carries."""
    f = m["frame"]
    p = [
        cc.tilted(geo.box("rail", (396, 10, 1.2), (0, -7.2, -9.2), f, 0)),
        cc.tilted(geo.box("rim", (396, 1.0, 4.4), (0, -2.6, -12.4), f, 0)),
    ]
    p += [
        cc.tilted(geo.box("rim", (160, 1.0, 3.6), (s * 93, -145.4, -12.8), f, 0)) for s in (-1, 1)
    ]  # clear of the bosses
    p += [cc.tilted(geo.box("rim", (1.0, 112, 3.6), (s * 203.5, -75, -12.8), f, 0)) for s in (-1, 1)]
    k = bits.Kit(uv, rects)
    k.at(0, *cc.RIDGE, 0, 0, cc.SLOPE)
    plate(k, [(x, -s) for x, s in lay.KEYBACK], BACK, -9.25, "phenol")
    for x, s in lay.KEYSCREWS:
        on_back(k, x, s, BACK).tube([(2.3, 0), (2.3, 0.5), (1.7, 1.2)], "solder", "z", 10)
        k.box(2.4, 0.5, 0.05, "black", z=1.2)
        k.box(0.5, 2.4, 0.05, "black", z=1.2)
    for x, s in lay.KEYTABS:  # tabs of the frame with the screws that hold it in the case
        on_back(k, x, s, -9.2).box(12, 10, 2.4, "black", taper=0.4)
        k.tube([(3.2, 2.4), (3.2, 3.0), (2.4, 4.0)], "solder", "z", 12)
        for w, d in ((3.4, 0.7), (0.7, 3.4)):
            k.box(w, d, 0.05, "black", z=4.0)
    for x, s in lay.LOCKS:
        on_back(k, x, s, BACK).box(15, 14, 1.6, "white", taper=0.6)
        k.box(4, 4, 0.8, "cream", 0, 0, 1.6)
        for u in (-4.6, 4.6):
            k.box(1.6, 0.6, 1.3, "solder", u, 4.4, 1.6)
    for x, s, ln in lay.JUMPERS:
        on_back(k, x, s, BACK).wire([(0, -ln / 2, 0), (0, -ln / 2, 0.8), (0, ln / 2, 0.8), (0, ln / 2, 0)], 0.4)
    on_back(k, -121, 60.6, BACK).label("kblabel", 24, 12, z=0.08)
    (cx, cs), (xa, xb, s1) = lay.CLIP, lay.LEADROW
    for i in range(25):  # the lead: a row of soldered wires that gather in the clip on the rear edge
        x, c = xa + (xb - xa) * i / 24, LEAD[i * 7 % 10]
        u, v = (i % 5 - 2) * 1.25, (i // 5) * 1.1
        on_back(k, 0, 0, BACK).wire(
            [
                (x, s1, -0.1),
                (x, s1 - 1, 1.0),
                ((x * 0.55 + (cx + u) * 0.45), 24, 1.6 + v * 0.35),
                (cx + u, cs + 3, 1.2 + v * 0.8),
                (cx + u, cs - 4, 1.2 + v * 0.8),
            ],
            0.6,
            c,
            4,
        )
    on_back(k, cx, cs + 1, BACK).box(9, 2.4, 0.9, "black")
    for u in (-4.6, 4.6):
        k.box(1.4, 2.4, 6.4, "black", u)
    k.box(10.6, 2.4, 1.2, "black", 0, 0, 6.4)
    p.append(k.make("bits_kbback", m["bits"]))
    return p


def leads(uv, rects, mat):
    """Plug of the keyboard lead, and the eyelet of the earth strap with the shield screw it sits under."""
    k = bits.Kit(uv, rects)
    x, y = lay.CN5
    k.at(x, y, ZB + 2.8).box(6.2, 33.4, 11, "black", 0, 0)
    for i in range(25):
        s = -1 if i < 13 else 1
        v = (i % 13 - (6 if i < 13 else 5.5)) * 2.54
        k.at(x + s * 1.4, y + v, ZB + 13.4).wire(
            [(0, 0, 0), (0, 0.2, 2.6), (-s * 0.5, 1.6, 5.6)], 0.6, LEAD[i * 7 % 10], 4
        )
    plug = k.make("bits_kbplug", mat)
    k = bits.Kit(uv, rects)
    ex, ey = lay.EARTH
    k.at(ex, ey, ZB + 1.55).tube([(4.6, 0), (4.6, 0.8)], "solder", "z", 16)
    fixings(k, [lay.EARTH], ZB + 2.4)
    k.at(ex + 1.4, ey + 6.6, ZB + 1.6).box(3.4, 6.4, 2.2, "solder", taper=0.4)
    return [plug], [k.make("bits_eyelet", mat)]


# --- power lamp --------------------------------------------------------------------


def lamp(uv, rects, mat):
    k = bits.Kit(uv, rects)
    on_back(k, -191.7, 4.6, -5.2).box(17.5, 9.4, 1.5, "ledgreen", floor=True)
    k.box(13.4, 3, 2.4, "red", 0, -1.6, -2.4)
    for i in range(3):
        k.box(1.6, 1.6, 0.9, "solder", (i - 1) * 2.54, 2.4, 1.5)
    return k.make("bits_lamp", mat)


def lamp_plug(uv, rects, mat):
    k = bits.Kit(uv, rects)
    x, y = lay.CN13
    k.at(x, y, ZB + 3.2).box(4.4, 8.6, 8.4, "white", taper=0.2)
    for i, c in enumerate(("wirered", "cream", "black")):
        k.at(x, y + (i - 1) * 2.54, ZB + 11).wire([(0, 0, 0), (0, 0, 3.4)], 0.6, c, 5)
    return k.make("bits_lampplug", mat)


# --- case --------------------------------------------------------------------------

FRONT = ((193.5, -147.0), (-2.0, -147.5), (-193.5, -147.0))
REAR = ((204.4, 152.6), (-204.4, 152.6))
MID = (11.0, 41.0)


def tower(m, x, y, z0, z1, r, bore=2.0, deep=9.0):
    o = geo.cylinder("post", r, z0, z1, "z", m["case"], (x, y), 20, 0.3)
    geo.cut(
        o,
        [
            geo.cylinder(
                "h",
                bore,
                z1 - deep if z1 > 30 and z0 < 20 else z0 - 1,
                z1 + 1 if z1 > 30 and z0 < 20 else z0 + deep,
                "z",
                None,
                (x, y),
                12,
            )
        ],
        m["void"],
    )
    return o


AERIAL = (-82.0, -52.0)  # the slot behind the aerial socket, left to right


def relieve(obs, m):
    """The walls thinned from the inside round the sockets, so that the board can be worked out of them; the outer lip, all that
    the closed machine shows, stays. SCALED round the aerial socket (dreamcast.nu, board photo), the other two ESTIMATE."""
    x0, x1 = AERIAL
    rear = [
        geo.box("c", (x1 - x0, 1.95, 24), ((x0 + x1) / 2, 160.175, 15), None, 0),  # aerial socket: open at the top
        geo.box("c", (43.4, 1.0, 22.6), (-4.0, 159.7, 10.4), None, 0),  # the two round sockets
    ]
    for o in obs:
        n = o.name.split(".")[0]
        if n == "lower":
            geo.cut(o, rear, m["case"])
        if n in ("lower", "panel"):
            geo.cut(
                o, [geo.box("c", (2.9, 140, 21.4), (202.45, 63, 5.0), None, 0)], m["case"]
            )  # behind the side sockets
            geo.cut(
                o, [geo.box("c", (1.8, 17.8, 21), (203.85, 103.1, 5.2), None, 0)], m["case"]
            )  # power switch, deeper
        if n == "lip":  # the tongue in the seam: this stretch of it stays with the upper case
            geo.cut(o, [geo.box("c", (x1 - x0, 5, 9), ((x0 + x1) / 2, 160.4, 31), None, 0)], m["seam"])
    return obs


def tongue(m):
    """The stretch of the seam's tongue over the aerial socket."""
    x0, x1 = AERIAL
    return geo.box("lip", (x1 - x0 - 0.1, 1.2, 3.0), ((x0 + x1) / 2, cc.REAR - 1.6, cc.PZ - 1.2), m["seam"], 0)


def base_inside(m):
    """Rear posts, stops for the board, ribs behind the front edge."""
    c = m["case"]
    p = [tower(m, x, y, 5.0, 34.2, 5.6, 2.2) for x, y in REAR]
    for x, y in (
        (-197, 136),
        (-197, -86),
        (60, -88),
        (-60, -88),
        (190, -88),
        (60, 128),
        (180, 128),
    ):  # ESTIMATE: hidden under the board
        p.append(geo.cylinder("stop", 3.4, 3.9, ZB - lay.TH - 1.1, "z", c, (x, y), 14))
    p.append(geo.box("rib", (380, 1.4, 2.6), (0, -137.6, 5.0), c, 0.3, 1))  # low rail between the front bosses
    for x in (-120, -52, 40, 108):
        for i in range(3):
            p.append(geo.box("rib", (1.4, 8, 2.0), (x + i * 4.2, -131, 4.1), c, 0.2, 1))
    for (x, y), r, z in [(MID, 2.35, 31.8), *((q, 1.9, 7.4) for q in FRONT)]:  # the screw holes are dark inside
        p.append(geo.cylinder("bore", r, z - 0.3, z, "z", m["void"], (x, y), 14))
    p.append(
        geo.box("ledge", (10.0, 137, 1.6), (208.4, 66.0, 27.3), c, 0)
    )  # roof of the recess the side sockets sit in
    return p


def lid_inside(m):
    """Three long ribs with cross ribs, six posts for the case screws, the holder of the lamp."""
    c = m["case"]
    top, low = 43.3, 37.4
    p = [geo.box("rib", (424, 1.6, top - low), (0, y, low), c, 0) for y in (130.6, 78.4, 27.6)]
    for x in (-117, 0, 117):
        for y0, y1 in ((27.6, 78.4), (78.4, 130.6), (130.6, 158)):
            p.append(
                geo.box("rib", (1.6, y1 - y0, top - low + (-1.6 if y1 > 150 else 0)), (x, (y0 + y1) / 2, low), c, 0)
            )
    p += [tower(m, x, y, 34.5, 43.4 if y < 150 else 40.6, 5.2) for x, y in (*REAR, MID)]
    for x, y in FRONT:
        z = cc.on_slope(0, (cc.RIDGE[0] - y) / math.cos(math.radians(cc.SLOPE)), 0)[2]
        p.append(tower(m, x, y, 9.0, z - 2.4, 4.6, 1.8, 4))
    for x in (-201.4, -182.0):
        p.append(cc.tilted(geo.box("holder", (1.4, 10, 5.4), (x, -6.0, -7.6), c, 0)))
    return p


def thread(uv, rects, spots, mat):
    """Threads for the case screws: (x, y, z of the head's upper face, length)."""
    k = bits.Kit(uv, rects)
    for x, y, z, length in spots:
        prof = [(1.3, 0)]
        for i in range(int(length / 1.4)):
            prof += [(1.2, i * 1.4 + 0.3), (1.7, i * 1.4 + 0.8)]
        k.at(x, y, z).tube([*prof, (1.1, length - 0.6), (0.2, length + 0.6)], "solder", "z", 8)
    return k.make("bits_thread", mat)
