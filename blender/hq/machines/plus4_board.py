"""Main board of the Commodore Plus/4 with everything on it, for plus4_open.py. Places: plus4_layout.py; pictures: plus4_inart.py.
Frame of the machine (mm): x from the middle, y = 0 at the front edge, z = 0 under the case.
ESTIMATE: heights of the parts, bodies behind the rear sockets, the inside of the two switches."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import plus4_inart as pictures
from machines import plus4_layout as lay

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

ZB, X, Y = lay.ZB, lay.X, lay.Y
BACK = 186.6  # the sockets hang over the board's rear edge up to here


def slab(name, pts, z0, z1, holes, uv, m, top, under, edge):
    """Plate with holes; both faces take their picture from the place, seen from above."""
    ob = geo.prism(name, pts, "z", z0, z1, m[top])
    geo.cut(ob, [geo.cylinder("h", r, z0 - 2, z1 + 2, "z", None, (x, y), 14) for x, y, r in holes], m[top])
    ob.data.materials.clear()
    for n in (top, under, "bits"):
        ob.data.materials.append(m[n])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.material_index = 0 if f.normal.z > 0.5 else 1 if f.normal.z < -0.5 else 2
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            at[li].uv = uv(c.x, c.y) if f.material_index < 2 else edge
    return ob


def rear_edge(tongues=True):
    """The rear edge of the board from right to left: opening of the user port with its tongues, notch of the expansion port."""
    cx, p, tip, root = lay.USER
    u0, u1 = lay.USER_NOTCH
    n0, n1, nd = lay.NOTCH
    out = [(u1, lay.REAR), (u1, root)]
    for a, b in reversed(lay.TONGUES) if tongues else ():
        lo, hi = cx + a * p, cx + b * p
        out += [(hi, root), (hi, tip - 0.6), (hi - 0.7, tip), (lo + 0.7, tip), (lo, tip - 0.6), (lo, root)]
    return [*out, (u0, root), (u0, lay.REAR), (n1, lay.REAR), (n1, nd), (n0, nd), (n0, lay.REAR)]


def board(m, uv):
    x0, x1, y0, y1 = X(0), X(lay.W), Y(lay.H), lay.REAR
    pts = [(x0, y0), (x1, y0), (x1, y1), *rear_edge(), (x0, y1)]

    def at(x, y):
        return lay.px(x) / lay.W, min(1 - lay.py(y) / lay.H, 0.999)

    return slab(
        "bits_board",
        pts,
        lay.Z0,
        ZB,
        [(X(x), Y(y), 1.9) for x, y in [*lay.BOARD_SCREWS, lay.COVERED]],
        at,
        m,
        "board",
        "under",
        uv["pcbedge"],
    )


def loop(k, a, b, h):
    """Bent lead from the top of a standing part over to its own hole."""
    q = [
        (a[0] + (b[0] - a[0]) * s, a[1] + (b[1] - a[1]) * s, ZB + h + e)
        for s, e in ((0, -0.3), (0.12, 0.9), (0.45, 1.5), (0.82, 0.9), (1, -1.0))
    ]
    k.at().wire([*q, (*b, ZB - 0.2)], 0.3)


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


def between(k, x0, y0, x1, y1):
    """Origin half way between two pads, x along the line; returns their distance."""
    a, b = (X(x0), Y(y0)), (X(x1), Y(y1))
    k.at((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, ZB, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))
    return math.dist(a, b)


def disc(k, x0, y0, x1, y1, dia, lean, col="disc"):
    between(k, x0, y0, x1, y1)
    was, k.uv["disc"] = k.uv["disc"], k.uv[col]
    k.disc(dia, lean, 2.4)
    k.uv["disc"] = was


def lying(k, x0, x1, y, dia, pad0, pad1, look):
    """Electrolytic on its side, its leads bent down into the board."""
    r, a, b, y = dia / 2, X(x0), X(x1), Y(y)
    big = look == "big"
    k.at(0, y, ZB + r + 0.2)
    e = 1.4 if big else 0.7
    k.tube(
        [
            (r * 0.86, a, "black"),
            (r, a + 0.3),
            (r, a + e),
            (r * 0.93, a + 1.9 * e),
            (r, a + 2.8 * e),
            (r, b - 0.5),
            (r * 0.88, b, "captop"),
        ],
        "bluecan",
        "x",
        20 if big else 12,
        "l_" + look,
    )
    for q, end in ((X(pad0), a), (X(pad1), b)):
        k.wire([(end, 0, 0), (q + 0.4 * (1 if end > q else -1), 0, 0), (q, 0, -r - 0.4)], 0.4 if big else 0.3)


def toroid(k, x, y):
    """Choke of the 9 V supply: a ring on edge, wound with three strands."""
    x, y, r, d = X(x), Y(y), 7.4, 8.2
    k.at(x, y, ZB + r + 0.4).tube(
        [(3.2, -d / 2 + 0.8), (6.6, -d / 2 + 0.8), (6.6, d / 2 - 0.8), (3.2, d / 2 - 0.8)], "black", "y", 20
    )
    for i in range(24):
        k.at(x, y, ZB + r + 0.4, 0, 15 * i).box(
            1.45, d, 4.4, ("winding", "white", "teal", "winding")[i % 4], z=3.0, taper=0.25, floor=True
        )
    for s in (-1, 1):
        k.at(x + 4 * s, y - 4.4, ZB).wire([(0, 0, -0.2), (0, 0, 1.5), (0, 1.0, 2.4)], 0.45, "winding")


def power_parts(k):
    """Rear right corner: rectifier, fuse, choke, film capacitors, regulating transistor, the two switches."""
    x, y, s = lay.BRIDGE
    k.at(X(x), Y(y), ZB)
    for a in (-1, 1):
        for b in (-1, 1):
            k.wire([(a * 5.4, b * 5.4, -0.2), (a * 5.4, b * 5.4, 4.2)], 0.5)
    k.box(s, s, 6.2, "chip", z=4.0, top="bridge", taper=0.2, floor=True)
    k.tube([(1.9, 10.2), (1.9, 10.23)], "void", "z", 12)
    x0, x1, y = lay.FUSE
    a, b, z = X(x0), X(x1), 5.2
    k.at(0, Y(y), ZB + z)
    k.tube(
        [(2.6, a + 1.4), (2.6, a + 7.6), (2.4, a + 7.6, "glass"), (2.4, b - 7.6), (2.6, b - 7.6), (2.6, b - 1.4)],
        "pin",
        "x",
        14,
    )
    for q in (a + 4.4, b - 4.4):  # spring clips
        k.at(q, Y(y), ZB)
        k.box(5.6, 6.4, 0.6, "plate", z=0.6, floor=True)
        for s in (-1, 1):
            k.at(q, Y(y) + s * 3.0, ZB, 0, 0, -s * 4).box(5.6, 0.4, 8.0, "plate", z=0.6)
    toroid(k, *lay.TOROID)
    for x, y, ln, th, h, turned in lay.FILM:
        k.at(X(x), Y(y), ZB, turned).box(ln, th, h, "orange", z=0.6, taper=0.35, floor=True)
        for s in (-1, 1):
            k.wire([(s * ln * 0.38, 0, -0.2), (s * ln * 0.38, 0, 1.0)], 0.3)
    x, y = (f(q) for f, q in zip((X, Y), lay.DRIVER, strict=True))
    k.at(x - 9.5, y, ZB + 0.3).box(9.2, 10.2, 4.4, "transistor", top="driver", taper=0.3, floor=True)
    k.at(x - 17.4, y, ZB + 0.3).box(6.8, 10.2, 1.3, "plate", floor=True)
    k.tube([(1.8, 1.3), (1.8, 1.34)], "void", "z", 12)
    for q in (-2.54, 0, 2.54):
        k.at(x, y + q, ZB).wire([(-5.0, 0, 2.8), (-1.2, 0, 2.8), (0, 0, 1.4), (0, 0, -0.2)], 0.42)
    # power switch and reset key behind their openings in the case
    k.at(129.0, 150.0, ZB).box(14.6, 14.4, 13.4, "black", taper=0.3)
    k.box(14.6, 14.4, 0.6, "plate", z=13.4)
    k.box(9.6, 10.4, 1.2, "white", z=14.0, taper=0.4)
    k.at(X(lay.SWITCH2[0]) + 1.0, 132.0, ZB).box(12.0, 12.0, 6.4, "black", taper=0.3)
    k.box(8.0, 8.0, 0.5, "plate", z=6.4, taper=0.5)
    k.box(5.0, 3.0, 3.0, "socket", x=4.4, z=0.4, floor=True)


def small_parts(m, uv, rects):
    """All that is soldered to the board and stays there."""
    k = Kit(uv, rects)
    for x0, y0, x1, y1, look in lay.AXIAL:
        span = between(k, x0, y0, x1, y1)
        if look == "bead":
            k.axial(5.6, 1.8, span, "bead")
        elif look == "diode":
            k.axial(4.2, 0.95, span, strip="a_diode", n=6)
        elif look.startswith("coil"):
            k.axial(9.0, 2.0, span, strip="a_" + look)
        else:
            k.axial(6.4, 1.2, span, strip="a_" + look)
    for x0, y0, x1, y1 in lay.STANDING:
        a, b = (X(x0), Y(y0)), (X(x1), Y(y1))
        k.at(*a, ZB + 0.5).tube([(1.5, 0), (1.8, 0.3), (1.8, 5.7), (1.5, 6.0)], "bead", "z", 8)
        loop(k, a, b, 6.3)
    for q in lay.DISCS:
        disc(k, *q)
    for q in lay.GREEN_DISCS:
        disc(k, *q, "discgreen")
    for q in lay.LYING:
        lying(k, q[0], q[2], q[1], *q[4:])
    for x, y, dia, h, way, lean, look in lay.CANS:
        r = dia / 2
        lift = r * math.sin(math.radians(lean)) + 0.4
        k.at(X(x), Y(y), ZB + lift, way, lean).can(
            dia, h, {"navy": "navy", "grey": "capgrey"}.get(look, "bluecan"), None if look == "grey" else "l_" + look, 0
        )
        for s in (-1.2, 1.2):
            k.at(X(x), Y(y), ZB, way).wire([(0, s, -0.2), (0, s, lift + 0.5)], 0.25)
    for x, y, rz in lay.TRANSISTORS:
        transistor(k, X(x), Y(y), rz)
    for x, y, ln, turned, col in lay.SIPS:
        k.at(X(x), Y(y), ZB, 90 * turned).box(
            ln, 2.0, 5.4, "sip" if col == "red" else "chip", z=0.9, taper=0.35, floor=True
        )
        n = 8 if turned else 6
        for i in range(n):
            k.box(0.5, 0.3, 1.1, "pin", x=(i - (n - 1) / 2) * 2.54)
    x, y0, y1, n = lay.HEADER
    a, b = Y(y1), Y(y0)
    k.at(X(x), (a + b) / 2, ZB).box(4.2, b - a + 4.0, 5.4, "black", taper=0.2)
    for i in range(n):
        k.box(1.5, 1.2, 0.03, "void", y=(i / (n - 1) - 0.5) * (b - a), z=5.4)
    for name, label, turn in (("Y2", "y2", 90), ("Y1", "y1", 90)):
        x0, x1, y0, y1, h = lay.CRYSTALS[name]
        w, d = (x1 - x0) / lay.PXMM, (y1 - y0) / lay.PXMM
        k.at(X((x0 + x1) / 2), Y((y0 + y1) / 2), ZB).box(w, d, h - 0.6, "crystalgrey", z=0.3, floor=True)
        k.box(w, d, 0.6, "crystalgrey", z=h - 0.3, taper=0.7)
        k.at(X((x0 + x1) / 2), Y((y0 + y1) / 2), ZB, turn).label(label, d * 0.8, w * 0.72, z=h + 0.32)
    k.at(X(lay.TRIMMER[0]), Y(lay.TRIMMER[1]), ZB).box(6.6, 6.6, 4.2, "yellow", taper=0.3)
    k.tube([(2.4, 4.2), (2.3, 5.2)], "brass", "z", 14)
    k.box(3.6, 0.7, 0.03, "void", z=5.2)
    power_parts(k)
    done = set()
    for x, y in [*pictures.pads(), *lay.CAN_TABS]:  # solder joints underneath
        q = (round(x / 9), round(y / 9))
        if q not in done and lay.py(lay.REAR) < y:
            done.add(q)
            k.at(X(x), Y(y), lay.Z0, 0, 180).tube([(0.85, 0), (0.3, 0.95)], "solder", "z", 4)
    for c in lay.CHIPS:  # sockets stay on the board
        if c[7]:
            ln, w = c[4] / 2 * 2.54, 15.24
            k.at(X(c[2]), Y(c[3]), ZB)
            for s in (-1, 1):
                k.box(3.2, ln + 0.6, 3.6, "socket", x=s * w / 2)
                k.box(w - 3.2, 2.2, 3.0, "socket", y=s * (ln / 2 - 0.8))
                for i in range(c[4] // 2):
                    k.box(1.3, 1.5, 0.05, "pin", x=s * w / 2, y=-ln / 2 + 1.27 + i * 2.54, z=3.6)
    return k.make("bits_small", m["bits"])


def video_shield(m, uv, rects):
    """Tinned walls soldered round the video chip and its clock, open at the top."""
    x0, x1, y0, y1, h = lay.CAN
    a, b, c, d = X(x0), X(x1), Y(y1), Y(y0)
    cx, cy, w, dp = (a + b) / 2, (c + d) / 2, b - a, d - c
    k = Kit(uv, rects)
    k.at(cx, cy, ZB)
    for s in (-1, 1):
        k.box(w, 0.5, h - 1.0, "tinplate", y=s * (dp / 2 - 0.25), z=0.4, floor=True)
        k.box(0.5, dp - 1.0, h - 1.0, "tinplate", x=s * (w / 2 - 0.25), z=0.4, floor=True)
        k.box(w, 1.6, 0.3, "tinplate", y=s * (dp / 2 - 0.8), z=h - 0.9, floor=True)
    for x, y in lay.CAN_TABS[1:]:
        k.at(min(max(X(x), a + 0.3), b - 0.3), min(max(Y(y), c + 0.3), d - 0.3), ZB).box(
            1.6, 1.6, 0.8, "solder", taper=0.5
        )
    return k.make("bits_fence", m["tinbits"])


def video_lid(m, uv, rects):
    """Lid of that shield: rows of holes, a skirt cut into tabs, and the copper strip that takes the heat of the video chip."""
    x0, x1, y0, y1, h = lay.CAN
    a, b, c, d = X(x0), X(x1), Y(y1), Y(y0)
    cx, cy, w, dp = (a + b) / 2, (c + d) / 2, b - a + 0.9, d - c + 0.9
    k = Kit(uv, rects)
    z = h - 0.3
    k.at(cx, cy, ZB).box(w, dp, 0.5, "tinplate", z=z, top="canlid")
    q = [(-w / 2, dp / 2, z), (w / 2, dp / 2, z), (w / 2, -dp / 2, z), (-w / 2, -dp / 2, z)]
    u0, v0, u1, v1 = rects["canunder"][0]
    k.quad(q, (u0, v1, u1, v0))
    for n, along in ((8, True), (3, False)):
        ln = (w if along else dp) / n
        for i in range(n):
            t = (i - (n - 1) / 2) * ln
            for s in (-1, 1):
                if along:
                    k.box(ln - 1.6, 0.4, 4.6, "tinplate", x=t, y=s * (dp / 2 - 0.2), z=z - 4.6, floor=True)
                else:
                    k.box(0.4, ln - 1.6, 4.6, "tinplate", x=s * (w / 2 - 0.2), y=t, z=z - 4.6, floor=True)
    top = [k.make("bits_canlid", m["tinbits"])]
    k = Kit(uv, rects)
    foot, hold, y, wide = X(1106), X(880), Y(738), 13.0
    low = 4.35  # just above the video chip
    way = [
        (foot + 7, low + 0.7),
        (foot + 6, low),
        (foot - 6, low),
        (foot - 9.5, low + 1.4),
        (hold + 8.5, z - 1.4),
        (hold + 6.5, z - 0.1),
        (hold - 6, z - 0.1),
    ]
    k.at(0, y, ZB)
    for off, back in ((0.0, True), (-0.3, False)):
        n = k._add([(px, s * wide / 2, pz + off) for px, pz in way for s in (-1, 1)])
        for i in range(len(way) - 1):
            f = [n + 2 * i, n + 2 * i + 1, n + 2 * i + 3, n + 2 * i + 2]
            k.poly(f if back else f[::-1], "copper")
    k.at(foot, y, ZB + low - 0.32, 0, 180).tube([(4.8, 0), (4.4, 0.03)], "paste", "z", 18)
    for x, yy in ((905, 672), (855, 724), (905, 776)):
        k.at(X(x), Y(yy), ZB + z - 0.42, 0, 180).tube([(1.5, 0), (1.2, 0.5)], "brass", "z", 10)
    return [*top, k.make("bits_spreader", m["tinbits"])]


def modulator(m, uv, rects, obs):
    """Tin box on its side wall towards the case, with the aerial socket and the channel switch."""
    x0, x1, y0, y1, h = lay.MODULATOR
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2
    k = Kit(uv, rects)
    k.at(cx, cy, ZB).box(w - 0.8, d - 0.8, h - 0.5, "tinplate", z=0.3, floor=True)
    k.box(w, d, 0.6, "tinplate", z=h - 0.6, top="modlid", floor=True)
    for n, along in ((4, True), (5, False)):
        ln = (w if along else d) / n
        for i in range(n):
            t = (i - (n - 1) / 2) * ln
            for s in (-1, 1):
                if along:
                    k.box(ln - 1.4, 0.4, 4.4, "tinplate", x=t, y=s * (d / 2 - 0.2), z=h - 5.0, floor=True)
                elif s > 0 or i != 3:  # the aerial socket sits there
                    k.box(0.4, ln - 1.4, 4.4, "tinplate", x=s * (w / 2 - 0.2), y=t, z=h - 5.0, floor=True)
    for x, y in ((130, 300), (125, 748)):
        k.at(X(x), min(max(Y(y), y0 + 0.4), y1 - 0.4), lay.Z0 - 1.2).box(3.4, 0.6, 3.4, "tinplate", floor=True)
    for i in range(5):  # feed-through leads on the inner side
        k.at(x1 + 0.6, y0 + 9 + i * 5.2, ZB)
        k.tube([(1.2, -0.7), (1.2, 0.3)], "cream", "x", 10)
        k.wire([(-0.4, 0, 0), (1.2, 0, 0), (2.2, 0, -0.2)], 0.3)
    k.at(x0 - 0.05, 134.6, ZB + 5.6).box(0.5, 8.6, 5.6, "plate", z=-2.8)
    out = k.make("bits_modulator", m["tinbits"])
    for o in obs:  # the socket's sleeve reaches back to the box
        for v in o.data.vertices:
            if v.co.x > -141.0:
                v.co.x = x0 + 0.3
    return [out, *obs]


def socket_bodies(m, uv, obs):
    """The closed model's socket faces with their black bodies on the board behind them."""
    for o in obs:
        for v in o.data.vertices:
            v.co.y = max(v.co.y, BACK - 0.2)
    k = Kit(uv)
    front = 172.0
    for x, w, z0, z1 in (
        (125.2, 17.4, 0, 14.6),
        (99.0, 18.6, 0, 14.6),
        (-127.7, 18.6, 0, 14.6),
        (78.0, 14.0, 0, 10.6),
        (-85.6, 14.0, 0, 10.6),
        (-101.4, 14.0, 0, 10.6),
    ):
        k.at(x, (front + BACK) / 2, ZB + z0 + 0.05).box(w, BACK - front, z1 - 1.0, "socket", floor=True)
        for s in (-1, 1):  # a groove runs along the top
            k.box(w * 0.4, BACK - front, 1.0, "socket", x=s * w * 0.3, z=z1 - 1.0, taper=0.3)
        k.at(x, BACK - 0.9, ZB + 0.05).box(w + 2.6, 1.6, z1 + 0.5, "socket", floor=True)
        for i in range(4):  # flat bent legs
            k.at(x + (i - 1.5) * w / 5.2, front - 1.4, ZB, 0, 0, -18).box(1.5, 0.35, 7.2, "pin", z=-0.2, floor=True)
    return [*obs, k.make("bits_sockets", m["bits"])]


def expansion(m, uv, rects, obs):
    """Edge socket of the expansion port in its tin tunnel."""
    k = Kit(uv, rects)
    x, y0, y1 = -40.0, 158.6, 168.9
    k.at(x, (y0 + y1) / 2, ZB).box(56.0, y1 - y0 - 0.1, 9.8, "black", z=0.05, taper=0.2, floor=True)
    for i in range(25):
        for y in (345, 400):
            q = x + (i - 12) * 1.98
            z = 3.0 if y == 345 else 6.2
            k.at(q, 0, ZB).wire(
                [(0, y0 + 0.3, z), (0, Y(y) + 0.5, z), (0, Y(y), z - 0.6), (0, Y(y), -0.2)], 0.22, "goldpin"
            )
    black = k.make("bits_edgesocket", m["bits"])
    k = Kit(uv, rects)
    w, h, a, b = 60.8, 13.4, 163.6, 187.6
    k.at(x, (a + b) / 2, ZB)
    k.box(w, b - a, 0.5, "tinplate", z=h, top="portlid", floor=True)
    for s in (-1, 1):
        k.box(0.5, b - a, h, "tinplate", x=s * (w / 2 - 0.25), z=0.05, floor=True)
        k.box(6.0, 0.5, 3.0, "tinplate", x=s * (w / 2 - 3.2), y=-(b - a) / 2 + 0.3, z=h - 3.0, floor=True)
    return [black, k.make("bits_tunnel", m["tinbits"]), *obs]


def chips(m, uv, rects):
    """{part id: objects}; the chips without an id stay on the board."""
    kits = {}
    for name, _, x, y, pins, wide, across, socket, lines in lay.CHIPS:
        name = {"ic_kbport": "ic_port", "ic_func2": "ic_func", "ic_func1": "ic_func"}.get(name, name)
        k = kits.setdefault(name, Kit(uv, rects))
        k.at(X(x), Y(y), ZB, -90 * across).dip(
            pins, 15.24 if wide else 7.62, "f_" + "|".join(lines), False, 3.6 if socket else 0.0
        )
    return {n: [k.make("bits_" + (n or "logic"), m["bits"])] for n, k in kits.items()}


def bottom_shield(m, uv, rects):
    """Tinned plate under the board, a blue film on top of it."""
    x0, x1, y0, y1 = X(0) + 1.0, X(lay.W) - 1.0, Y(lay.H) + 1.0, lay.REAR - 1.0
    cx, p, _, root = lay.USER
    u0, u1 = cx - 6.4 * p, cx + 6.4 * p
    n0, n1, nd = lay.NOTCH
    pts = [
        (x0, y0),
        (x1, y0),
        (x1, y1),
        (u1, y1),
        (u1, root),
        (u0, root),
        (u0, y1),
        (n1, y1),
        (n1, nd),
        (n0, nd),
        (n0, y1),
        (x0, y1),
    ]
    z = lay.PLATE_Z
    r = rects["plate"][0]

    def at(x, y):
        return r[0] + (r[2] - r[0]) * (x - x0) / (x1 - x0), r[1] + (r[3] - r[1]) * (y - y0) / (y1 - y0)

    holes = [(X(x), Y(y), 4.0) for x, y in lay.BOARD_SCREWS]
    plate = slab("bits_plate", pts, z - 0.6, z, holes, at, m, "tinbits", "tinbits", uv["tinplate"])
    fx0, fx1, fy0, fy1 = x0 + 6, x1 - 6, y0 + 7, 160.0
    film = geo.prism("film", [(fx0, fy0), (fx1, fy0), (fx1, fy1), (fx0, fy1)], "z", z + 0.05, z + 0.3, m["film"])
    geo.cut(
        film,
        [geo.cylinder("h", 7.5, z - 2, z + 3, "z", None, (X(x), Y(y)), 16) for x, y in lay.BOARD_SCREWS],
        m["film"],
    )
    k = Kit(uv, rects)
    k.at(141.9, 70.0, z).box(0.3, 74.0, 12.6, "cream", floor=True)  # paper between the board and the right-hand wall
    return [plate, film, k.make("bits_paper", m["bits"])]


def board_screws(m, uv):
    """Five screws, and the copper springs that two of them press down: they earth the keyboard's plate."""
    k = Kit(uv)
    for x, y in lay.BOARD_SCREWS:
        z = ZB + (0.4 if (x, y) in lay.CLIPS else 0.05)
        k.at(X(x), Y(y), z).tube([(3.3, 0), (3.3, 0.9), (2.7, 1.9), (1.0, 2.2)], "plate", "z", 14)
        for w, d in ((3.2, 0.6), (0.6, 3.2)):
            k.box(w, d, 0.03, "void", z=2.2)
        k.at(X(x), Y(y), z, 0, 180).tube(
            [(1.5, 0), *((1.5 if i % 2 else 1.2, i * 0.6) for i in range(1, 12)), (0.3, 7.6)], "plate", "z", 8
        )
    for x, y in lay.CLIPS:
        cy = Y(y)
        way = [
            (cy + 5, 0.1),
            (cy - 5, 0.1),
            (cy - 12.4, 0.1),
            (cy - 14.2, 0.9),
            (cy - 14.6, 2.6),
            (cy - 13.4, 4.4),
            (cy - 10.4, 5.4),
            (cy - 7.0, 5.2),
            (cy - 4.6, 4.0),
        ]
        k.at(X(x), 0, ZB)
        for off, up in ((0.25, True), (0.0, False)):
            pts = []
            for i, (py, pz) in enumerate(way):
                q, r = way[max(i - 1, 0)], way[min(i + 1, len(way) - 1)]
                n = Vector((0, r[1] - q[1], -(r[0] - q[0]))).normalized() * off
                pts += [(s * 4.6, py + n.y, pz + n.z) for s in (-1, 1)]
            n = k._add(pts)
            for i in range(len(way) - 1):
                f = [n + 2 * i, n + 2 * i + 2, n + 2 * i + 3, n + 2 * i + 1]
                k.poly(f if not up else f[::-1], "copper")
    return [k.make("bits_boardscrews", m["tinbits"])]
