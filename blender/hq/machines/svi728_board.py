"""The two boards of the Spectravideo SVI-728 with everything on them, for svi728_open.py. Places: svi728_layout.py; pictures:
svi728_inart.py. Frame of the machine (mm): x from the middle, y = 0 at the front edge, z = 0 under the case.
ESTIMATE: heights of the parts, the bodies behind the connector faces, the housing of the cartridge slot below its rim."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import svi728_inart as pictures
from machines import svi728_layout as lay

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

Z0, ZB, X, Y, RX, RY = lay.Z0, lay.ZB, lay.X, lay.Y, lay.RX, lay.RY


def slab(name, pts, z0, z1, tools, uv, m, top, under, edge):
    """Plate with holes; both faces take their picture from the place, seen from above."""
    ob = geo.prism(name, pts, "z", z0, z1, m["bits"])
    if tools:
        geo.cut(ob, tools, m["bits"])
    ob.data.materials.clear()
    for n in (top, under, "bits"):
        ob.data.materials.append(m[n])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        i = f.material_index = 0 if f.normal.z > 0.5 else 1 if f.normal.z < -0.5 else 2
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = uv(c.x, c.y, i) if i < 2 else edge
    return ob


def holes(at, r, z0, z1, n=14):
    return [geo.cylinder("h", r, z0, z1, "z", None, q, n) for q in at]


def main_slab(m, uv):
    def at(x, y, _):
        return min(max((x + 183.2) * 10 / lay.W, 0.0005), 0.9995), min(
            max(1 - (203.4 - y) * 10 / lay.H, 0.0005), 0.9995
        )

    tools = holes([(X(x), Y(y)) for x, y in [*lay.SCREWS, *lay.STANDOFFS]], 1.8, Z0 - 2, ZB + 2)
    for x0, y0, x1, y1 in lay.SLOTS:
        tools.append(
            geo.box("t", ((x1 - x0) / 10, (y1 - y0) / 10, 6), (X((x0 + x1) / 2), Y((y0 + y1) / 2), Z0 - 2), None, 0)
        )
    return slab(
        "bits_board", [(X(x), Y(y)) for x, y in lay.OUTLINE], Z0, ZB, tools, at, m, "board", "under", uv["pcbedge"]
    )


def rf_slab(m, uv, sheet):
    def at(x, y, side):
        u0, v0, u1, v1 = sheet[("rf_top", "rf_under")[side]]
        s, t = (x - 51.4) * 10 / lay.RW, 1 - (202.3 - y) * 10 / lay.RH
        return u0 + (u1 - u0) * min(max(s, 0.002), 0.998), v0 + (v1 - v0) * min(max(t, 0.002), 0.998)

    tools = holes([(RX(x), RY(y)) for x, y in lay.R_SCREWS], 1.8, Z0 - 2, ZB + 2)
    return slab(
        "bits_rfboard",
        [(RX(x), RY(y)) for x, y in lay.R_OUTLINE],
        Z0,
        ZB,
        tools,
        at,
        m,
        "boards",
        "boards",
        uv["phenol"],
    )


# --- small parts, the same for both boards -----------------------------------------------------------


def between(k, a, b):
    """Origin half way between two holes, x along the line; returns their distance."""
    k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZB, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return math.dist(a, b)


def transistor(k, x, y, rz=0):
    k.at(x, y, ZB, rz)
    pts = [(2.4 * math.cos(t), 2.4 * math.sin(t)) for t in (math.radians(-35 + 250 * i / 8) for i in range(9))]
    n = k._add([(px, py, q) for q in (2.4, 7.0) for px, py in pts])
    for i in range(9):
        j = (i + 1) % 9
        k.poly([n + i, n + j, n + 9 + j, n + 9 + i], "transistor")
    k.poly([n + 9 + i for i in range(9)], "transistor")
    for q in (-1.27, 0, 1.27):
        k.wire([(q * 1.4, 0, -0.2), (q, 0, 2.6)], 0.25)


def disc(k, x, y, rz, dia, lean):
    """Ceramic capacitor on two leads, leaning over."""
    k.at(x, y, ZB, rz)
    for s in (-1, 1):
        k.wire([(s * 2.5, 0, -0.2), (s * 2.1, 0.2, 2.1)], 0.3)
    r, a = dia / 2, math.radians(lean)
    k.at(x, y, ZB, rz)
    k.m = k.m @ Matrix.Translation((0, 0, 1.6)) @ Matrix.Rotation(-a, 4, "X") @ Matrix.Translation((0, 0, dia * 0.45))
    k.tube([(r * 0.7, -1.1), (r, -0.35), (r, 0.35), (r * 0.7, 1.1)], "disc", "y", 11)


def common(k, fx, fy, axial, discs, cans, transistors):
    for x0, y0, x1, y1, look in axial:
        span = between(k, (fx(x0), fy(y0)), (fx(x1), fy(y1)))
        k.axial(5.4 if look != "diode" else 4.6, 1.15, span, strip="a_" + look, n=6)
    for x, y, along, dia, lean in discs:
        disc(k, fx(x), fy(y), 90 * along, dia, lean)
    for x, y, dia, h, col, lean, way in cans:
        r = dia / 2
        lift = r * math.sin(math.radians(lean)) + 0.3
        k.at(fx(x), fy(y), ZB + lift, way, lean)
        strip = {"cap": "l_cap", "navy": "l_navy", "capgrey": "l_capgrey", "bluecan": "l_bluecan"}.get(col)
        if col == "coil":  # choke and capacitor in blue shrink sleeve
            k.tube([(r * 0.8, 0.2), (r, 0.9), (r, h - 0.9), (r * 0.82, h, "black" if lean else "white")], col, "z", 14)
        else:
            if dia < 8 and strip != "l_capgrey":
                strip = "s" + strip[1:]
            n = 26 if dia > 12 else 14
            k.tube(
                [(r * 0.9, 0), (r, 0.5), (r * 0.93, 1.3), (r, 1.9), (r, h - 0.5), (r * 0.86, h, "captop")],
                col,
                "z",
                n,
                strip,
            )
        for s in (-0.2, 0.2):
            k.at(fx(x), fy(y), ZB).wire([(s * dia, 0, -0.2), (s * dia, 0, lift + 0.4)], 0.28)
    for x, y, rz in transistors:
        transistor(k, fx(x), fy(y), rz)


def solder(k, at, fx, fy, screws, r=0.85):
    """Joints underneath; none beside the posts the board stands on."""
    done = set()
    for x, y in at:
        q = (round(x / 9), round(y / 9))
        if q not in done and min(math.dist((x, y), s) for s in screws) > 58:
            done.add(q)
            k.at(fx(x), fy(y), Z0, 0, 180)
            n = k._add(
                [*[(r * math.cos(a), r * math.sin(a), 0) for a in (math.tau * i / 5 for i in range(5))], (0, 0, 1.0)]
            )
            for i in range(5):
                k.poly([n + i, n + (i + 1) % 5, n + 5], "solder")


def lump(k, x, y, z, w, d, h, col, rz=0.0):
    """Blob of glue: a low dome on an oval."""
    k.at(x, y, z, rz)
    rings = [
        k._add(
            [(w / 2 * q * math.cos(a), d / 2 * q * math.sin(a), h * e) for a in (math.tau * i / 12 for i in range(12))]
        )
        for q, e in ((1, 0), (0.94, 0.5), (0.68, 0.88), (0.3, 1))
    ]
    for a, b in zip(rings, rings[1:], strict=False):
        for i in range(12):
            j = (i + 1) % 12
            k.poly([a + i, a + j, b + j, b + i], col)
    k.poly([rings[-1] + i for i in range(12)], col)


def screws(places, uv, m, z, length, name):
    """Round-headed cross-slot screws, heads on z."""
    k = Kit(uv)
    for x, y in places:
        k.at(x, y, z).tube([(2.9, 0), (2.9, 0.8), (2.2, 1.7), (0.9, 2.1)], "steel", "z", 10)
        for w, d in ((2.8, 0.6), (0.6, 2.8)):
            k.box(w, d, 0.03, "void", z=2.1)
        k.at(x, y, z, 0, 180).tube(
            [(1.45, 0), *((1.45 if i % 2 else 1.15, i * 1.0) for i in range(1, round(length))), (0.3, length)],
            "steel",
            "z",
            6,
        )
    return k.make(name, m["tinbits"])


# --- main board ---------------------------------------------------------------------------------------


def main_parts(m, uv, rects):
    k = Kit(uv, rects)
    common(k, X, Y, lay.AXIAL, lay.DISCS, lay.CANS, lay.TRANSISTORS)
    x0, y0, x1, y1 = lay.RELAY  # relay in a clear cover: its works show
    k.at(X((x0 + x1) / 2), Y((y0 + y1) / 2), ZB)
    w, d = (x1 - x0) / 10, (y1 - y0) / 10 + 3.4
    k.box(w, d, 1.6, "black", z=0.2)
    k.box(w - 0.6, d - 0.6, 9.4, "relay", z=1.8, taper=0.3)
    k.box(4.2, d - 0.5, 6.0, "copper", x=-1.0, z=3.2)
    k.box(1.0, d - 0.4, 7.2, "steel", x=3.6, z=2.8)
    k.box(5.0, d - 2, 0.05, "goldpin", x=2.6, z=11.2)
    x, y = lay.TRIMMER
    k.at(X(x), Y(y), ZB).box(6.4, 6.8, 4.0, "yellow", z=0.3, taper=0.4)
    k.tube([(2.0, 4.3), (1.9, 4.9)], "brass", "z", 12)
    k.box(2.8, 0.6, 0.03, "void", z=4.9)
    x, y = lay.CRYSTAL
    k.at(X(x), Y(y), ZB, 90).box(9.4, 3.4, 4.0, "crystal", z=0.2, taper=0.8, floor=True)
    # edge connector of the cartridge slot, two rows of springs in a slot
    x0, x1, y0, y1 = lay.EDGE
    cx, cy, w = X((x0 + x1) / 2), Y((y0 + y1) / 2), (x1 - x0) / 10 + 6.6
    k.at(cx, cy, ZB)
    for s in (-1, 1):
        k.box(w, 3.4, 20.6, "black", y=s * 3.0, z=0.2, floor=True)
        k.box(3.0, 2.6, 20.6, "black", x=s * (w / 2 - 1.5), z=0.2)
        for i in range(25):
            k.box(1.2, 0.5, 5.0, "goldpin", x=(i - 12) * 2.54, y=s * 1.2, z=15.4)
    k.box(w - 6, 2.6, 0.1, "void", z=14.8)
    # header of the expansion port behind its closed-model face
    x0, x1, _, _ = lay.HEADER
    k.at(-14.2, 195.3, ZB).box(68.6, 9.2, 11.6, "socket", z=0.1, floor=True)
    for i in range(25):
        for z, y in ((3.0, 188.0), (7.6, 185.6)):
            k.at(16.1 - 2.54 * i, 0, ZB).wire(
                [(0, 190.9, z), (0, y + 0.5, z), (0, y, z - 0.6), (0, y, -0.1)], 0.25, "pin"
            )
    # housings of the joystick sockets, of the round cassette socket and of the printer socket
    for y in lay.JOY:
        k.at(-181.6, Y(y), ZB).box(8.4, 31.0, 14.4, "socket", z=0.05, taper=0.3, floor=True)
        k.at(-172.6, Y(y), ZB).box(9.8, 20.6, 13.0, "socket", z=0.05, taper=0.4, floor=True)
        k.box(9.8, 5.0, 14.6, "socket", y=0, z=0.05, taper=0.3)
    k.at(-157.8, 192.0, ZB).box(20.6, 17.6, 21.4, "socket", z=0.05, taper=0.4, floor=True)
    for x in (-163.4, -157.8, -152.2):
        k.at(x, 182.4, ZB, 0, 0, -20).box(2.6, 1.0, 13.0, "black", z=0.2, floor=True)
    k.at(-112.7, 202.4, ZB).box(33.0, 6.6, 15.4, "socket", z=0.1, floor=True)
    k.at(-112.7, 195.4, ZB).box(25.0, 7.4, 13.0, "black", z=0.6, taper=0.3, floor=True)
    for s in (-1, 1):
        k.at(-112.7 + s * 17.6, 194.0, ZB).box(8.0, 23.0, 1.6, "black", z=0.05)
        k.box(6.4, 0.8, 11.0, "tinplate", y=11.0, z=1.6)
        k.box(6.0, 7.0, 0.7, "tinplate", y=6.4, z=1.7)
    for i in range(7):  # the leads of the printer socket come down in front of it
        k.at(-112.7 + (i - 3) * 2.16, 0, ZB).wire(
            [(0, 192.0, 11.6), (0, 189.4, 11.4), (0, 188.6, 9.6), (0, 188.4, -0.2)], 0.45, "pin"
        )
    for x, y in lay.STANDOFFS:  # threaded posts under the shield
        z = lay.shield_z(Y(y)) - 0.1 - ZB
        k.at(X(x), Y(y), ZB).tube([(2.9, 0), (2.9, z), (1.5, z, "void"), (1.5, z)], "brass", "z", 6)
    # flat lead of the keyboard: bare ends and white hot glue
    for x, y in pictures.flat_pads():
        k.at(X(x), Y(y), ZB).wire([(0, 0, -0.2), (0, 0, 4.4)], 0.35)
    x0, x1, y, _ = lay.FLAT
    for i in range(5):  # long runs of glue that flow into each other
        lump(
            k,
            X(x0 + 85 + i * (x1 - x0 - 160) / 4),
            Y(y) + 0.6,
            ZB,
            25.0,
            6.6 + (i % 2) * 0.9,
            3.6,
            "hotglue",
            (i % 3 - 1) * 1.5,
        )
    lump(k, X(x1 + 26), Y(y) + 3.0, ZB, 11.0, 13.0, 3.0, "hotglue")
    glue(k, lay.P13, lay.P14, X, Y, 1.0)
    lump(k, X(2230), Y(1246), ZB, 7.5, 6.0, 2.4, "solder")  # the earth lead
    for s, _ in ((lay.SCREWS[3], 0), (lay.SCREWS[4], 1), (lay.STANDOFFS[1], 2)):
        lump(k, X(s[0]) + 3.2, Y(s[1]) - 2.6, ZB, 7.4, 5.4, 0.45, "lacquer", 40)
    solder(k, pictures.pads(), X, Y, [*lay.SCREWS, *lay.STANDOFFS])
    return k.make("bits_small", m["bits"])


def glue(k, wide, narrow, fx, fy, side):
    """Yellow glue over the ends of the leads that join the boards."""
    for x, ys in (wide, narrow):
        a, b = fy(ys[-1]) - 2, fy(ys[0]) + 2
        for i in range(3):
            lump(k, fx(x) + side * 0.6, a + (b - a) * (i + 0.5) / 3, ZB, 5.8, (b - a) / 1.7, 2.2, "glue")


def chips(m, uv, rects):
    """{part id: objects}; the chips without an id stay on the board."""
    kits = {}
    for name, _, x, y, pins, wide, lying, lines in lay.CHIPS:
        k = kits.setdefault(name, Kit(uv, rects))
        k.at(X(x), Y(y), ZB, 90 * lying).dip(pins, 15.24 if wide else 7.62, "f_" + "|".join(lines) + str(pins))
        if name == "ic_vdp":  # heat plate, two strings of yellow glue over it
            k.at(X(x), Y(y), ZB + 4.2).box(51.6, 13.8, 3.6, "alu", top="heat", taper=0.2, floor=True)
            for dx, lean in ((-15.6, 7), (15.0, -9)):
                k.at(X(x) + dx, Y(y), ZB + 7.75, lean).box(3.2, 14.6, 0.9, "glue", taper=0.7)
                for s in (-1, 1):
                    k.at(X(x) + dx + s * (-0.9 if lean > 0 else 1.1), Y(y) + s * 7.4, ZB + 3.0).box(
                        4.0, 1.8, 5.2, "glue", taper=0.6, floor=True
                    )
    return {n: [k.make("bits_" + (n or "logic"), m["bits"])] for n, k in kits.items()}


def slot_housing(m, plain):
    """Open tub round the cartridge connector: floor with an opening, four walls, spring blocks at the ends, a clip in front."""
    x0, x1, y0, y1 = lay.SLOT
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    z, top, c = 24.0, 58.0, m["case"]
    ob = geo.prism("slotcase", geo.rrect(w, d, 1.6, 2, cx, cy), "z", z - 2.0, top, c)
    geo.cut(ob, [geo.prism("t", geo.rrect(w - 4.0, d - 4.0, 0.8, 2, cx, cy), "z", z, top + 5, None)], c)
    ex, ey = X((lay.EDGE[0] + lay.EDGE[1]) / 2), Y((lay.EDGE[2] + lay.EDGE[3]) / 2)
    geo.cut(ob, [geo.box("t", (71.4, 10.4, 9), (ex, ey, z - 5), None, 0)], c)
    geo.cut(ob, [geo.cylinder("t", 3.4, z - 5, z + 4, "z", None, (x0 + 22, cy - 1.0), 18)], c)
    geo.cut(ob, [geo.box("t", (34, 6, 9), (x0 + 32, y0, top - 5.0), None, 0)], c)  # the front wall is lower on the left
    p = [ob]
    for s, x in ((1, x0 + 2), (-1, x1 - 2)):  # stops for the cartridge
        for y in (cy - 7, cy + 4):
            p.append(geo.box("rib", (7.0, 1.6, 17), (x + s * 3.4, y, z - 0.1), c, 0))
    p.append(geo.box("rib", (1.6, 9, 22), (x1 - 14, cy + 8.6, z - 0.1), c, 0))
    clip = geo.box("clip", (10.6, 9.4, 15), (-1.4, y0 - 4.6, 20.0), c, 0.4, 1)
    geo.cut(clip, [geo.box("t", (7.0, 6.2, 20), (-1.4, y0 - 5.0, 21.6), None, 0)], c)
    p.append(clip)
    for q in lay.SLOTS[:2]:  # feet through the board; the rear wall stands beside the expansion header
        x, y = X((q[0] + q[2]) / 2), Y((q[1] + q[3]) / 2)
        p.append(geo.box("foot", (2.4, 7.4, z - Z0 - 0.4), (x, y, Z0 - 0.6), c, 0))
    plain(p)
    return p


# --- power and video board ---------------------------------------------------------------------------


def rf_parts(m, uv, rects):
    k = Kit(uv, rects)
    common(k, RX, RY, lay.R_AXIAL, lay.R_DISCS, lay.R_CANS, lay.R_TRANSISTORS)
    for _, x, y, pins, _, turn, lines in lay.R_CHIPS:
        k.at(RX(x), RY(y), ZB, 90 * turn).dip(pins, 7.62, "f_" + "|".join(lines) + str(pins))
    for x, y in lay.R_DIODES:  # rectifiers on bowed leads
        k.at(RX(x), RY(y), ZB).axial(6.0, 1.5, 9.0, "transistor", z=2.6, n=8)
        k.at(RX(x) + 2.2, RY(y), ZB + 2.6).tube([(1.53, 0), (1.53, 0.7)], "capgrey", "x", 8)
    for a, b in lay.R_LINKS:
        n = between(k, (RX(a[0]), RY(a[1])), (RX(b[0]), RY(b[1])))
        k.wire([(-n / 2, 0, -0.2), (-n / 2 + 0.4, 0, 0.6), (n / 2 - 0.4, 0, 0.6), (n / 2, 0, -0.2)], 0.3)
    for x, y in lay.R_COILS:
        k.at(RX(x), RY(y), ZB).box(8.8, 4.8, 6.0, "clear", z=0.3, taper=0.6, floor=True)
    x, y = lay.R_CAN
    k.at(RX(x), RY(y), ZB).box(8.0, 8.2, 11.4, "tinplate", z=0.2, taper=0.2, floor=True)
    k.tube([(2.3, 11.6), (2.3, 11.63)], "void", "z", 14)
    k.tube([(1.7, 11.63), (1.7, 11.66)], "carbon", "z", 12)
    x, y = lay.R_CRYSTAL
    k.at(RX(x), RY(y), ZB, 90).box(10.8, 4.4, 12.4, "crystal", z=0.3, taper=0.6, floor=True)
    x, y = lay.R_TRIMMER
    k.at(RX(x), RY(y), ZB).tube([(3.7, 0.6), (3.7, 3.4), (2.2, 3.4, "brass"), (2.2, 4.0)], "yellow", "z", 14)
    k.box(3.0, 0.6, 0.03, "void", z=4.0)
    for x, y, rz in lay.R_POTS:  # open trimming resistors
        k.at(RX(x), RY(y), ZB, rz).box(8.0, 9.4, 1.6, "tinplate", z=1.8, taper=0.6, floor=True)
        k.tube([(3.3, 3.4), (3.0, 4.4)], "steel", "z", 14)
        k.box(3.8, 0.8, 0.03, "void", z=4.4)
        for dx, dy in ((-2.5, -2.6), (2.5, -2.6), (0, 2.6)):
            k.wire([(dx, dy, -0.2), (dx, dy, 2.0)], 0.5)
    x, y = lay.R_TAB
    k.at(RX(x), RY(y), ZB, 180, 0, 34).box(7.8, 3.0, 8.0, "transistor", z=2.4, taper=0.3, floor=True)
    k.box(8.4, 1.0, 14.4, "alu2", y=1.6, z=2.0, floor=True)
    k.at(RX(x), RY(y), ZB)
    for s in (-1, 0, 1):
        k.wire([(s * 2.4, 0, -0.2), (s * 2.4, 0.4, 3.4)], 0.4)
    # bodies of the power inlet and of the switch
    x0, y0, x1, y1 = lay.INLET
    k.at(RX(x0) + 6.0, 160.6, ZB).box(12.0, 25.0, 15.0, "socket", z=0.05, taper=0.3, floor=True)
    k.at(RX(x0) + 14.4, 160.6, ZB).box(5.0, 27.4, 16.4, "socket", z=0.05, taper=0.3, floor=True)
    x0, y0, x1, y1 = lay.SWITCH
    k.at(RX(x0) + 10.6, 129.9, ZB).box(6.0, 22.4, 13.6, "tinplate", z=0.05, taper=0.2, floor=True)
    k.at(RX(x0) + 14.8, 129.9, ZB).box(2.4, 21.4, 12.6, "socket", z=0.5)
    for i in range(3):  # tags of the switch, bent down
        k.at(0, 129.9 + (i - 1) * 7.0, ZB)
        for z in (4.0, 9.4):
            k.wire(
                [(RX(x0) + 7.8, 0, z), (RX(x0) + 1.0 + z * 0.3, 0, z), (RX(x0) + 0.2 + z * 0.3, 0, -0.2)], 0.65, "pin"
            )
    glue(k, lay.P1, lay.P2, RX, RY, -1.0)
    for i in (1, 3):
        x, y = lay.R_SCREWS[i]
        lump(k, RX(x) - 2.6, RY(y) - 3.2, ZB, 7.4, 5.4, 0.45, "lacquer")
    x, y = lay.R_SCREWS[3]  # threaded post on that screw's place carries a corner of the shield
    z = lay.shield_z(RY(y)) - 0.1 - ZB
    k.at(RX(x), RY(y), ZB).tube([(2.9, 0), (2.9, z), (1.5, z, "void"), (1.5, z)], "brass", "z", 6)
    solder(k, pictures.rf_pads(), RX, RY, lay.R_SCREWS, 1.0)
    return k.make("bits_rfsmall", m["bits"])


def phonos(m, uv, obs):
    """Bracket and body of the two stacked phono sockets behind their closed-model faces."""
    x0, y0, x1, y1 = lay.PHONO
    k = Kit(uv)
    k.at(66.1, 194.0, ZB).box(11.6, 15.0, 25.4, "socket", z=0.05, taper=0.3, floor=True)
    for s in (-1, 1):
        k.box(0.5, 17.6, 24.0, "tinplate", x=s * 6.4, z=0.05, floor=True)
    k.box(13.2, 8.0, 0.5, "tinplate", y=4.0, z=25.6, floor=True)
    return [k.make("bits_phonos", m["tinbits"]), *obs]


def modulator(m, uv, rects, obs):
    """Tin box with a pressed-on lid; the aerial socket sits in its rear wall."""
    x0, y0, x1, y1 = lay.MODULATOR
    a, b, c, d, h = RX(x0), RX(x1), RY(y1), RY(y0), 17.6
    k = Kit(uv, rects)
    w, dp = b - a, d - c
    k.at((a + b) / 2, (c + d) / 2, ZB).box(w - 0.8, dp - 0.8, h - 0.5, "tinplate", z=0.4, floor=True)
    k.box(w, dp, 0.6, "tinplate", z=h - 0.6, top="modlid", floor=True)
    for n, along in ((7, True), (4, False)):
        ln = (w if along else dp) / n
        for i in range(n):
            t = (i - (n - 1) / 2) * ln
            for s in (-1, 1):
                if along:
                    k.box(ln - 1.2, 0.4, 3.6, "tinplate", x=t, y=s * (dp / 2 - 0.2), z=h - 4.2, floor=True)
                else:
                    k.box(0.4, ln - 1.2, 3.6, "tinplate", x=s * (w / 2 - 0.2), y=t, z=h - 4.2, floor=True)
    k.at(87.6, 0, 18.5).tube([(4.6, d - 0.6), (4.6, 203.6)], "tinplate", "y", 18)
    for x, y in ((290, 100), (290, 300), (936, 100), (936, 300)):  # lugs through the board
        k.at(RX(x), RY(y), Z0 - 1.0).box(0.5, 3.0, 3.0, "tinplate", floor=True)
    for x in (330, 420, 700, 860):  # feed-through leads in front
        k.at(RX(x), c - 0.6, ZB).wire([(0, 0.6, 4), (0, -0.6, 4), (0, -1.0, 3.0), (0, -1.0, -0.2)], 0.35)
    return [k.make("bits_modulator", m["tinbits"]), *obs]


def regulators(m, uv, rects):
    """T5 and T10: they lie on the heat sink plate, their leads bent over from the front edge of the board."""
    k = Kit(uv, rects)
    z = lay.SINK["z"] + 0.9
    for x, name in zip(lay.REGULATORS, ("regulator", "regulator2"), strict=True):
        cx = RX(x)
        k.at(cx, 61.6, z).box(10.0, 9.0, 3.4, "transistor", z=1.0, top=name, taper=0.3, floor=True)
        k.at(cx, 58.6, z)
        k.box(10.0, 15.2, 1.1, "alu2", floor=True)
        for s in (-1, 0, 1):
            k.at(cx + s * 2.5, 0, 0).wire(
                [(0, 65.8, z + 2.2), (0, 70.6, z + 2.0), (0, 72.6, z + 0.6), (0, 73.3, ZB - 0.2)], 0.5
            )
    return k.make("bits_regulators", m["bits"])


__all__ = [
    "chips",
    "main_parts",
    "main_slab",
    "modulator",
    "phonos",
    "regulators",
    "rf_parts",
    "rf_slab",
    "screws",
    "slot_housing",
]
