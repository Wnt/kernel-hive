"""What stands round the logic board of the NeXTstation Color: supply, fan, diskette drive, hard disk, their leads.

Frame of the slab: x from its middle, y from its front edge, z from the desk. Places: `next_layout`.
"""

import math

import geo
from machines.indy import boards as ib
from machines.next import layout as lay
from machines.lisa.boards import smooth

V = geo.Vector


def flat(k, rect, a, b, z, turn=0):
    """Picture `rect` lying at height z in the box a..b (x, y). turn: quarter turns of its words, anticlockwise."""
    (x0, y0), (x1, y1) = a, b
    q = [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    k.quad(q[turn:] + q[:turn], rect)


def ribbon(k, name, path, axis, width, piece=(0, 1)):
    """Flat cable along `path`, its wires side by side along `axis`; both sides show."""
    pts = smooth([V(p) for p in path], 5)
    (u0, v0, u1, v1), w = k.rects[name][0], V(axis) * width / 2
    n = len(pts) - 1
    va, vb = v0 + (v1 - v0) * piece[0], v0 + (v1 - v0) * piece[1]
    for i, (p, q) in enumerate(zip(pts, pts[1:], strict=False)):
        a, b = va + (vb - va) * i / n, va + (vb - va) * (i + 1) / n
        lift = (q - p).cross(w).normalized() * 0.35
        for s in (1, -1):
            c = [p - w + lift * s, p + w + lift * s, q + w + lift * s, q - w + lift * s]
            uv = [(u0, a), (u1, a), (u1, b), (u0, b)]
            if s > 0:
                c, uv = c[::-1], uv[::-1]
            m = k._add(c)
            k.poly([m, m + 1, m + 2, m + 3], uv)


def lead(k, pts, r, col, n=5, per=5):
    k.wire(smooth([V(p) for p in pts], per), r, col, n)


# --- power supply ----------------------------------------------------------------


def supply(m, arts, inlet):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    box = geo.box("supply", (w, d, z1 - z0), (cx, cy, z0), m["zinc"], 0.8, 2)
    geo.cut(box, [geo.box("s", (34, 21, 26.5), (-141, y1 - 8, 27.2), None, 0)], m["zinc"])  # the inlet stands here
    k = ib.loose(arts)
    for i in range(4):  # louvres at the rear
        x = x0 + 13 + i * 15.2
        flat(k, "louvre", (x - 2.6, y1 - 50), (x + 2.6, y1 - 12), z1 + 0.05)
    k.box(w - 1, 1.2, 0.5, "silver", cx, y1 - 5, z1)
    for x in (x0 + 16, x1 - 16):
        k.box(12, 6, 0.4, "chip", x, y1 - 3.2, z1 + 0.01)
        k.box(8, 7.4, 0.8, "silver", x, y1 - 3.6, z1 + 0.02)
    ib.screw(k, -143.5, 306, z1, 4.2, 1.0)
    flat(k, "supply", (-161, 170), (-123, 254), z1 + 0.12, 3)
    # the wall towards the board is open in a long window: the supply's own green board shows
    flank = x1 + 0.06
    for a, b, za, zb, col in ((176, 336, 33, 53, "chip"), (182, 330, 35, 44, "green")):
        k.quad([(flank, a, za), (flank, b, za), (flank, b, zb), (flank, a, zb)], col)
        flank += 0.05
    for i in range(18):
        k.box(0.8, 1.6, 1.6, "silver", x1 + 0.2, 187 + i * 8, 36.4 + (i % 3) * 2)
    # front end: green tongue with gold-plated corners, two screws, the mouth of the cable
    k.box(w - 6, 11.4, 1.6, "teal", cx, y0 - 5.4, 34, floor=True)
    k.quad([(x0 + 2, y0 - 0.1, 28), (x1 - 2, y0 - 0.1, 28), (x1 - 2, y0 - 0.1, 57), (x0 + 2, y0 - 0.1, 57)], "teal")
    for x in (x0 + 9, x1 - 9):
        k.box(8, 8, 0.1, "gold", x, y0 - 5.6, 35.6)
        ib.screw(k, x, y0 - 5.6, 35.7, 3.4, 2.4)
        k.box(9, 1.4, 14, "clamp", x, y0 - 1.0, 35.6)
    k.box(17, 4, 15, "sleeve", -146, y0 - 2.1, 36.5, floor=True)  # mouth of the cable
    return [box, k.make("bits", m["print"]), *inlet]


HARNESS = [
    (-146, 136, 43),
    (-145, 127, 46),
    (-132, 115, 50.5),
    (-110, 111, 52.5),
    (-94, 113, 51),
    (-83, 116, 45),
    (-76, 116.3, 39),
]


def harness(m, arts):
    """Cable of the supply in its black sleeve, tied twice, to the twelve-way plug on the board."""
    k = ib.loose(arts)
    x, y, w, d = lay.POWER
    top = lay.TOP + 11.3
    k.box(w - 1, d - 1.4, 13, "header", x, y - 0.4, top, floor=True)
    k.box(9, 2, 9, "header", x, y - d / 2 - 0.4, top + 1)
    cols = (
        "ywire",
        "kwire",
        "rwire",
        "ywire",
        "kwire",
        "rwire",
        "orange",
        "bwire",
        "wbrown",
        "rwire",
        "kwire",
        "ywire",
    )
    pts = smooth([V(p) for p in HARNESS], 5)
    for i, c in enumerate(cols):
        t = 2 * math.pi * i / 12
        o = V((0, math.cos(t) * 3.2, math.sin(t) * 3.2))
        u, v = x + (i % 4 - 1.5) * 7.2, y + (i // 4 - 1) * 5.2
        lead(
            k,
            [pts[21] + o, pts[25] + o * 1.3 + V((1, 0, 2)), (u - 4, v, top + 22), (u, v, top + 17), (u, v, top + 12)],
            1.15,
            c,
        )
        o = V((math.cos(t) * 3.4, 0, math.sin(t) * 3.4))
        lead(k, [(-146 + o.x * 1.2, 137.0, 43 + o.z * 1.1), pts[3] + o, pts[8] + V((0, o.x, o.z))], 1.15, c, 4, 3)
    sleeve = geo.tube("sleeve", [pts[i] for i in (4, 9, 13, 17, 22)], 5.4, m["print"], 12, 5)
    ib.swatch(sleeve, arts["sleeve"])
    for i in (9, 19):
        a, b = pts[i], pts[i + 1]
        tie = geo.tube(
            "tie", [a, a + (b - a).normalized() * 1.4, a + (b - a).normalized() * 2.8], 5.9, m["print"], 12, 2
        )
        ib.swatch(tie, arts["white"])
        k.box(4, 4, 3.4, "white", a.x, a.y, a.z + 5)
        sleeve = geo.join([sleeve, tie], "sleeve")
    return [sleeve, k.make("bits", m["print"])]


# --- fan ---------------------------------------------------------------------------


def fan(m, arts):
    x, y, side, t, z = lay.FAN
    frame = geo.prism("frame", geo.rrect(side, side, 4, 3, x, y), "z", z, z + t, m["print"])
    geo.cut(frame, [geo.cylinder("s", 37.6, z - 1, z + t + 1, "z", None, (x, y), 40)], m["print"])
    waist = geo.prism("s", geo.rrect(side + 8, side + 8, 1, 1, x, y), "z", z + 4.4, z + t - 4.4, None)
    geo.cut(waist, [geo.cylinder("s", 39.6, z, z + t, "z", None, (x, y), 40)], None)  # corners between the flanges
    geo.cut(frame, [waist], m["print"])
    ib.swatch(frame, arts["fan"])
    k = ib.loose(arts)
    k.at(x, y, z)
    k.tube(
        [
            (17.6, 4),
            (17.6, t - 3.6),
            (16.4, t - 2.4),
            (5.4, t - 2.4, "brass"),
            (5.0, t - 1.9),
            (1.6, t - 1.9, "chip"),
            (1.2, t - 2.2),
        ],
        "fanhub",
        n=28,
    )
    k.tube([(20, 1), (20, 3.6), (3, 3.8)], "fan", n=20)
    for i in range(4):  # struts under the motor
        a = math.radians(20 + 90 * i)
        c, s = math.cos(a), math.sin(a)
        k.wire([(19 * c, 19 * s, 2), (38.4 * c, 38.4 * s, 2)], 1.5, "fan", 4)
    for i in range(7):
        a0 = 2 * math.pi * i / 7
        rows = []
        for r, lean, sweep in ((17, 0.40, 0.0), (24, 0.37, -0.06), (31, 0.34, -0.14), (36.4, 0.32, -0.22)):
            row = []
            for u in (-1, 0, 1):  # leading edge high, trailing edge low, hollow in between
                a = a0 + sweep + u * lean
                row.append((r * math.cos(a), r * math.sin(a), 11 + u * 6.6 - (1 - abs(u)) * 1.4))
            rows.append(row)
        for off, flip in ((0.5, False), (-0.5, True)):
            n = k._add([(p[0], p[1], p[2] + off) for row in rows for p in row])
            for j in range(3):
                for u in range(2):
                    q = [n + 3 * j + u, n + 3 * j + 3 + u, n + 3 * j + 4 + u, n + 3 * j + 1 + u]
                    k.poly(q[::-1] if flip else q, "fan")
    h = lay.FAN_SCREW
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.at(x + sx * h, y + sy * h, z + t)
            if sx == sy:
                k.at()
                ib.screw(k, x + sx * h, y + sy * h, z + t, 3.5, 2.0)
            else:
                k.tube([(2.1, 0.0), (2.0, 0.05)], "black", n=12)
    k.at()
    # twisted lead with its red plug
    px, py = lay.FAN_PLUG[0] - lay.SHIFT, lay.FAN_PLUG[1]
    run = smooth(
        [
            V(p)
            for p in (
                (-103, 92, 53),
                (-96.5, 86, 47),
                (-94.6, 74, 36),
                (-87, 57, 21),
                (-77, 38, 17),
                (-62, 32, 18),
                (-53, 37, 25),
                (px, py, 25),
            )
        ],
        6,
    )
    for j, col in enumerate(("rwire", "bwire")):
        pts = [
            p
            + V(
                (
                    math.cos(i * 0.8 + j * math.pi),
                    math.sin(i * 0.8 + j * math.pi),
                    0.5 * math.sin(i * 0.8 + j * math.pi),
                )
            )
            * 0.8
            for i, p in enumerate(run)
        ]
        k.wire(pts, 0.75, col, 5)
    k.box(6, 4.6, 8, "red", px, py, lay.TOP + 6.2, floor=True)
    return [frame, k.make("bits", m["print"])]


# --- diskette drive ------------------------------------------------------------------


def diskette(m, arts):
    """Sony 2.88 MB drive in its bent bracket. Its mouth looks to the right, through the slot of the lid."""
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    top = geo.box("drivetop", (w - 3, d, 12), (cx - 1.5, cy, z1 - 12), m["zinc"], 0.9, 2)
    # pressed outline: two broad lands with a tongue between them
    k = ib.loose(arts)
    a, b, y2, y3 = x0 + 48, x1 - 34, y0 + 7, y1 - 7
    e, g = y0 + 34, y1 - 35
    line = [(a, y2), (b, y2), (b, y3), (a, y3), (a, g), (a + 49, g), (a + 49, e), (a, e)]
    for p, q in zip(line, line[1:] + line[:1], strict=True):
        long = abs(p[0] - q[0]) > abs(p[1] - q[1])
        sx, sy = (abs(p[0] - q[0]) + 1, 1.0) if long else (1.0, abs(p[1] - q[1]) + 1)
        k.box(sx, sy, 0.35, "clamp", (p[0] + q[0]) / 2, (p[1] + q[1]) / 2, z1, taper=0.35)
    k.box(w - 6, d - 1.2, z1 - z0 - 13, "clamp", cx - 3, cy, z0 + 1)
    for s in (-1, 1):  # openings in its sides
        for i in range(3):
            k.box(18, 0.1, 5, "chip", x0 + 30 + i * 42, cy + s * (d / 2 - 0.55), z0 + 4)
    # black mouth: frame, flap, dark slot below the flap, the latch
    f = x1 - 3
    k.box(6, d, z1 - z0 - 0.6, "header", f, cy, z0)
    face = x1 + 0.02
    for ya, yb, za, zb, col in (
        (y0 + 5, y1 - 5, z1 - 9.2, z1 - 2.0, "sigma"),
        (y0 + 7, y1 - 7, z1 - 10.6, z1 - 9.4, "black"),
        (y1 - 34, y1 - 8, z0 + 7, z1 - 11.4, "black"),
        (y1 - 27, y1 - 18, z1 - 14, z1 - 11.6, "clamp"),
    ):
        k.quad([(face, ya, za), (face, yb, za), (face, yb, zb), (face, ya, zb)], col)
        face += 0.02
    for ya, yb, za, zb in (
        (y0 + 5, y0 + 66, z0 + 9, z0 + 11.4),
        (y0 + 5, y0 + 9, z0 + 1, z0 + 9),
        (y0 + 20, y0 + 24, z0 + 1, z0 + 9),
        (y0 + 35, y0 + 39, z0 + 1, z0 + 9),
        (y0 + 62, y0 + 66, z0 + 1, z0 + 9),
        (y0 + 62, y1 - 5, z0 + 0.6, z0 + 2.4),
        (y1 - 9, y1 - 5, z0 + 1, z0 + 11),
    ):
        k.box(0.7, yb - ya, zb - za, "clamp", x1 + 0.35, (ya + yb) / 2, za)
    k.box(1.4, 6, 2.6, "clamp", x1 + 0.4, y0 + 50, z0 + 5)
    # two spring plates on top, each a frame with two bars across its window
    for ya, yb, way in ((y0 + 1, y0 + 43.4, 1), (y0 + 54.6, y1 - 1, -1)):
        xa, xb, z = x1 - 21, x1 - 0.6, z1 + 0.02
        mid = (ya + yb) / 2
        k.box(4.4, yb - ya, 0.6, "alloy", xa + 2.2, mid, z)
        k.box(3.4, yb - ya, 0.6, "alloy", xb - 1.7, mid, z)
        n = 4
        for i in range(n):
            u = ya + 2.4 + i * (yb - ya - 4.8) / (n - 1)
            k.box(xb - xa - 7, 4.6, 0.6, "alloy", (xa + xb) / 2 + 0.5, u, z)
        for i in range(3):
            k.at(xa + 2.2, ya + 6 + i * (yb - ya - 12) / 2, z + 0.6)
            k.tube([(1.1, 0), (0.7, 0.4)], "silver", n=8)
        k.at()
        k.box(1.6, 7, 1.6, "alloy", xb + 0.4, mid - way * 6, z - 1.2)
    flat(k, "date", (x0 + 1.5, y0 + 1), (x0 + 14.5, y0 + 29), z1 + 0.08, 1)
    flat(k, "code", (x0 + 16, y0 + 1), (x0 + 25, y0 + 41), z1 + 0.08, 1)
    # rear end: board, motor can, plug
    k.box(1.2, d - 6, 8, "green", x0 + 0.4, cy, z0 + 2)
    k.at(x0 + 1, y1 - 34, z0 + 9, ry=-90)
    k.tube([(11, 0), (11, 2.4), (8, 3.2)], "clamp", n=20)
    k.at()
    # bracket: bent sheet under the drive, one foot in front of the board, one at the right
    p = m["bracket"]
    plate = geo.box("bracket", (w - 8, d + 3, 1.4), (cx - 2, cy + 0.6, z0 - 1.6), p, 0)
    feet = [geo.box("bracket", (w - 30, 1.4, z0 - 6.8), (cx + 4, y0 - 1.6, 5.2), p, 0), geo.box("bracket", (w - 30, 5, 1.4), (cx + 4, y0 - 3.8, 5.2), p, 0),
            geo.box("bracket", (1.4, d - 14, z0 - 7), (182.6, cy, 5.4), p, 0), geo.box("bracket", (w - 24, 1.4, 11), (cx, y1 + 1.4, z0 - 1.6), p, 0)]  # fmt: skip
    ib.screw(k, 72, y0 - 4.2, 6.6, 2.0, 1.6)
    return [top, plate, *feet, k.make("bits", m["print"])]


def diskette_ribbon(m, arts):
    """Black 34-way cable: out of the drive to the left, folded at a slant, forward, and back under to its header."""
    k = ib.loose(arts)
    x0, _, y0, _, z0, _ = lay.DRIVE
    hx, hy = lay.BOARD.place(*lay.FLOPPY[:2])
    w, z = 43.2, 37.0
    xa, xb = hx - w / 2, hx + w / 2  # the wires' places at the header
    ya, yb = y0 + 1, y0 + 1 + w
    u0, v0, u1, v1 = arts["ribbon_floppy"]

    def sheet(pts, uv, up):
        q = [(*p, z + (0.4 if up else -0.4)) for p in pts]
        n = k._add(q if up else q[::-1])
        k.poly(list(range(n, n + len(q))), uv if up else uv[::-1])

    def at(across, along):
        return u0 + (u1 - u0) * across, v0 + (v1 - v0) * along

    # upper leaf, seen from above: from the drive to the slanted fold
    leaf = [(x0 - 2, ya), (x0 - 2, yb), (xb, yb), (xa, ya)]
    uv = [at(1, 0.96), at(0, 0.96), at(0, 0.42), at(1, 0.02)]
    for up in (True, False):
        sheet(leaf, uv, up)
    # lower leaf from the fold forward, then round and back to the plug, wire bundles of six
    n = 8
    for i in range(n):
        a, b = i / n, (i + 1) / n
        xm = xa + w * (a + b) / 2
        fold = ya + w * (a + b) / 2
        path = [
            (xm, fold, z - 1),
            (xm, (fold + 17) / 2 + 2, z - 1.2),
            (xm, 18.4, z - 2.5),
            (xm, 15.4, z - 6),
            (xm, 18, z - 10),
            (xm, 28, z - 11.5),
            (xm, hy - 3, z - 11),
        ]
        pts = smooth([V(p) for p in path], 3)
        for j, (p, q) in enumerate(zip(pts, pts[1:], strict=False)):
            slant = V((0, w / n / 2 if not j else 0, 0))  # the first piece follows the fold
            lift = (q - p).cross(V((1, 0, 0))).normalized() * 0.35
            for s in (1, -1):
                half = V((w / n / 2, 0, 0))
                c = [p - half - slant + lift * s, p + half + slant + lift * s, q + half + lift * s, q - half + lift * s]
                t = [at(1 - a, 0.3), at(1 - b, 0.3), at(1 - b, 0.34), at(1 - a, 0.34)]
                if s > 0:
                    c, t = c[::-1], t[::-1]
                c0 = k._add(c)
                k.poly([c0, c0 + 1, c0 + 2, c0 + 3], t)
    k.box(46, 6, 11, "header", hx, hy, lay.TOP + 5, floor=True)
    k.box(47, 7.4, 3, "header", hx, hy, lay.TOP + 16.2)
    k.box(9, w + 3, 7.4, "header", x0 - 4.4, (ya + yb) / 2, z - 3.6, floor=True)
    return [k.make("bits", m["print"])]


# --- hard disk ---------------------------------------------------------------------------


def disk(m, arts):
    """Seagate ST1480N in its bent bracket, on the plate that also carries it clear of the board."""
    x0, x1, y0, y1, z0, z1 = lay.DISK
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    c = 13.0
    out = []
    lid = [
        (x0 + 4, y0 + c),
        (x0 + c, y0 + 3),
        (x1 - c, y0 + 3),
        (x1 - 4, y0 + c),
        (x1 - 4, y1 - c - 6),
        (x1 - c, y1 - 4),
        (x0 + c, y1 - 4),
        (x0 + 4, y1 - c - 6),
    ]
    for name, za, zb, off, r in (("hda", z0 + 8, z1 - 5, 0, 0.6), ("hdalid", z1 - 5, z1, 1.2, 1.2)):
        q = [(cx + (x - cx) * (1 - off / 48), cy + (y - cy) * (1 - off / 66)) for x, y in lid]
        body = geo.prism(name, ports_rounded(q, 4), "z", za, zb, m["print"], r, 2)
        out.append(ib.swatch(body, arts["hddblack"]))
    k = ib.loose(arts)
    flat(k, "disk", (cx - 24, y0 + 30), (cx + 36, y0 + 122), z1 + 0.06, 3)
    for x, y in ((cx - 34, y0 + 22), (cx + 34, y0 + 16), (cx - 36, y1 - 32), (cx - 36, cy - 6)):
        r = k.rects["seal"][0]
        ring = [(math.cos(math.radians(22.5 * i)) / 2, math.sin(math.radians(22.5 * i)) / 2) for i in range(16)]
        n = k._add([(x + 13 * c, y + 13 * s, z1 + 0.08) for c, s in ring])
        k.poly(
            list(range(n, n + 16)),
            [(r[0] + (0.5 - s) * (r[2] - r[0]), r[1] + (0.5 + c) * (r[3] - r[1])) for c, s in ring],
        )
    for x, y in (
        (cx - 40, y0 + 18),
        (cx + 40, y0 + 18),
        (cx - 41, y1 - 26),
        (cx + 41, y1 - 26),
        (cx, y0 + 9),
        (cx - 41, cy + 6),
        (cx + 41, cy + 6),
        (cx, y1 - 9),
    ):
        ib.screw(k, x, y, z1 - 0.2, 2.6, 1.0)
    # electronics under the disk: green board at the bottom, a blue one above it at the rear
    k.box(w - 4, d - 3, 1.6, "green", cx, cy, z0 + 1.4, floor=True)
    k.box(w - 9, 30, 1.6, "boardblue", cx, y0 + 17, z0 + 6, floor=True)
    for i in range(14):
        k.box(4.4, 3.4, 2, "chip", x0 + 12 + (i % 7) * 13, y0 + 7 + (i // 7) * 13, z0 + 7.6)
    for i in range(8):
        k.box(7, 9, 2.4, "chip", x0 + 12 + i * 11, y1 - 12, z0 + 3)
    k.box(68, 7, 8, "header", cx + 13, y1 - 2.4, z0 + 1.6, floor=True)
    k.box(23, 9, 9, "white", cx - 36, y1 - 3, z0 + 1.6, floor=True)
    # plate with pressed groove, holes at the right end, lug and screw at the left
    pz = z0 - 1.8
    plate = geo.box("plate", (w - 2, 100, 1.4), (cx, cy - 2, pz), m["zinc"], 0)
    holes = [
        geo.cylinder(
            "s", 2.2, pz - 2, pz + 4, "z", None, (x1 - 9 - 5.5 * (j % 2) - 5.5 * (j // 5 % 2), cy - 44 + j * 6.2), 10
        )
        for j in range(14)
    ]
    geo.cut(plate, holes, m["zinc"])
    out += [
        plate,
        geo.box("plate", (14, 13, 1.4), (x0 - 5, 218, pz - 1.5), m["zinc"], 0),
        geo.box("plate", (1.4, 13, 2.9), (x0 + 1.4, 218, pz - 1.5), m["zinc"], 0),
    ]
    k.box(54, 5, 0.9, "clamp", cx - 6, cy - 2, pz - 0.9, floor=True, taper=0.4)
    ib.screw(k, lay.SCREW_HOLE[0] - lay.SHIFT, 218, pz - 0.1, 3.4)
    for y in (cy - 34, cy + 20):  # hooks into the rim of the tray
        k.box(8, 16, 1.2, "clamp", x1 + 1.6, y, pz + 0.1)
    # stepped cheeks at front and rear end of the bracket, with upright ears
    for y, s in ((y0 + 0.6, -1), (y1 - 24, 1)):
        k.box(w + 1, 1.4, 17, "alloy", cx, y, z0)
        for x in (x0 + 8, x1 - 8):
            k.box(17, 1.4, 25, "alloy", x, y, z0)
            k.box(9, 1.4, 34, "alloy", x + (3.4 if x > cx else -3.4), y, z0)
            k.at(x, y + s * 0.7, z0 + 12, rx=-90 * s)
            k.tube([(2.9, 0), (2.6, 1.1), (1.2, 1.4)], "silver", n=12)
            k.at()
    for x in (x0 + 0.4, x1 - 0.4):
        k.box(1.4, d - 26, 8, "alloy", x, cy - 12, z0 - 0.4)
    return [*out, k.make("bits", m["print"])]


def ports_rounded(q, r):  # outline either way round
    import ports

    return ports.rounded(q[::-1] if _area(q) < 0 else q, r)


def _area(q):
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1], strict=True))


def disk_leads(m, arts):
    """Grey 50-way ribbon to the SCSI header, and the four wires that feed the disk."""
    k = ib.loose(arts)
    x, y = lay.BOARD.place(*lay.SCSI[:2])
    _, _, _, y1, z0, _ = lay.DISK
    z, w = lay.TOP, 62.6
    path = [
        (x, y1 + 6, z0 + 6),
        (x, y1 + 9.4, z0 + 9),
        (x, y1 + 9.2, z0 + 20),
        (x, y1 + 13, z0 + 27),
        (x, y1 + 21, z0 + 28),
        (x, y1 + 27, z0 + 23),
        (x, y1 + 25, z + 21),
        (x, y + 2, z + 19.5),
    ]
    ribbon(k, "ribbon_disk", path, (1, 0, 0), w)
    for yy, h, zz in ((y, 11, z + 5), (y, 3, z + 16.2)):
        k.box(66, 6 if h > 5 else 7.6, h, "header", x, yy, zz, floor=True)
    k.box(66, 7, 9, "header", x - 1, y1 + 4.4, z0 + 1.2, floor=True)
    px, py, _, _ = lay.DISK_POWER
    px -= lay.SHIFT
    k.box(6.4, 20.4, 13, "header", px, py, z + 5, floor=True)
    for i, c in enumerate(("kwire",) * 4):
        v = py + (i - 1.5) * 5.08
        u = 98 - 8 + i * 5.08
        lead(
            k,
            [
                (px, v, z + 17),
                (px, v + 1, z + 26),
                (px + 5, y1 + 11 + i, z + 31),
                (u - 8, y1 + 14 + i, z + 27),
                (u, y1 + 11, z0 + 8),
                (u, y1 + 3, z0 + 6),
            ],
            1.1,
            c,
        )
    k.box(21, 8, 8.4, "white", 97.6, y1 + 5.4, z0 + 1.8, floor=True)
    return [k.make("bits", m["print"])]
