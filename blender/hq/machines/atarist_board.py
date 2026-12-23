"""Main board of the open Atari 1040STF with everything on it. Places: atarist_layout.py; pictures: atarist_inart.py.
ESTIMATE: heights of the small parts, the course of the leads above the board, the length of the solder joints."""

import math

import bits
import geo
import pipeline as pl
from machines import atarist_inart as pictures
from machines import atarist_layout as lay

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

X, Y, ZT, ZU = lay.X, lay.Y, lay.ZT, lay.ZU
RAM = [c for c in pictures.all_chips() if c[7] and c[7][0] == lay.MOT]


def disc(x, y, r, z0, z1, n=16):
    return geo.cylinder("k", r, z0, z1, "z", None, (x, y), n)


def slab(m, uv):
    """The bare board; both faces take their picture from the place, seen from above."""
    ob = geo.prism("bits_board", [(X(x), Y(y)) for x, y in lay.OUTLINE], "z", ZU, ZT, m["board"])
    geo.cut(ob, [disc(X(x), Y(y), r, 0, 30, 14) for x, y, r, _ in lay.HOLES])
    x, y, w, h = lay.OVAL
    geo.cut(ob, [geo.prism("k", geo.rrect(w / lay.KX, h / lay.KY, w / lay.KX / 2.01, 5, X(x), Y(y)), "z", 0, 30, None)])
    ob.data.materials.clear()
    for n in ("board", "under", "bits"):
        ob.data.materials.append(m[n])
    art = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.material_index = 0 if f.normal.z > 0.5 else 1 if f.normal.z < -0.5 else 2
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            art[li].uv = (
                ((lay.px(c.x) - lay.LEFT) / lay.W, 1 - lay.py(c.y) / lay.H) if f.material_index < 2 else uv["pcbedge"]
            )
    return ob


def seat(k, x, y, turned):
    return k.at(X(x), Y(y), ZT, -90 if turned else 0)


def pad(k, w, d, col, x=0.0, y=0.0, z=0.05):
    """Flat metal seen from above only: one face."""
    n = k._add([(x + a * w / 2, y + b * d / 2, z) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    k.poly([n, n + 1, n + 2, n + 3], col)


def lead_part(k, ln, r, span, look):
    """Resistor, diode or bead lying along x: hundreds of them, so each lead is a ridge of two faces a length."""
    z, strip = r + 0.35, look if look.startswith("res_") else None
    keep = k.m
    k.m = keep @ Matrix.Translation((0, 0, z))
    h = ln / 2
    prof = [(r * 0.6, -h), (r, -h + r * 0.4), (r, h - r * 0.4), (r * 0.6, h)]
    k.tube(prof, "resistor" if strip else look, "x", 6, strip)
    k.m = keep
    for s in (-1, 1):
        way = ((s * h * 0.95, z), (s * (span / 2 - 0.4), z), (s * span / 2, 0.0))
        n = k._add([(x + s * up, y, zz + up) for x, zz in way for y, up in ((-0.33, 0), (0, 0.3), (0.33, 0))])
        for i in (0, 3):
            for q in (0, 1):
                f = [n + i + q, n + i + 3 + q, n + i + 4 + q, n + i + 1 + q]
                k.poly(f if s > 0 else f[::-1], "pin")


def dip_socket(k, pins, wide):
    ln = pins / 2 * 2.54 + 0.6
    for s in (-1, 1):
        k.box(3.4, ln, 3.6, "socket", x=s * wide / 2)
        k.box(wide - 3.4, 2.4, 3.0, "socket", y=s * (ln / 2 - 1.2))
        for i in range(pins // 2):
            pad(k, 1.3, 1.4, "pin", s * wide / 2, (i - (pins // 2 - 1) / 2) * 2.54, 3.65)


def square_socket(k):
    for s in (-1, 1):
        k.box(2.1, 28.6, 5.0, "socket", x=s * 13.25)
        k.box(24.4, 2.1, 5.0, "socket", y=s * 13.25)
        for i in range(17):
            a = (i - 8) * 1.27
            k.box(0.55, 0.5, 3.4, "pin", x=a, y=s * 11.95, z=1.0)
            k.box(0.5, 0.55, 3.4, "pin", x=s * 11.95, y=a, z=1.0)
    k.box(24.4, 24.4, 0.9, "socket")


def square_chip(k, label):
    k.box(23.0, 23.0, 1.9, "chip", z=1.5, floor=True, taper=-0.35)
    k.box(23.7, 23.7, 1.9, "chip", z=3.4, top=label, taper=0.35)
    for s in (-1, 1):
        for i in range(17):
            a = (i - 8) * 1.27
            k.box(0.7, 0.3, 2.3, "pin", x=a, y=s * 11.55, z=1.3)
            k.box(0.3, 0.7, 2.3, "pin", x=s * 11.55, y=a, z=1.3)


def lying(k, x, y, ln, dia, turn, col):
    r = dia / 2
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    k.at(X(x), Y(y), ZT + r + 0.3, turn)
    h = ln / 2
    k.tube(
        [
            (r * 0.86, -h, "captop"),
            (r, -h + 0.5),
            (r, -h + 2.0),
            (r * 0.93, -h + 2.7),
            (r, -h + 3.4),
            (r, h - 0.5),
            (r * 0.8, h),
        ],
        col,
        "x",
        14,
        "can_" + col,
    )
    k.at()
    for q in (-1, 1):
        a, b = q * h * 0.98, q * (h + 4)
        k.wire(
            [
                (X(x) + a * c, Y(y) + a * s, ZT + r + 0.3),
                (X(x) + (b - q) * c, Y(y) + (b - q) * s, ZT + r * 0.8),
                (X(x) + b * c, Y(y) + b * s, ZT - 0.2),
            ],
            0.35,
        )


def twist(k, way, z, turns=11.0):
    """Two insulated leads wound round one another along the way."""
    pts = [Vector((X(x), Y(y), z)) for x, y in way]
    path = []
    for i in range(len(pts) - 1):
        a, b, c, d = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        n = max(2, round((c - b).length / 3.0))
        path += [
            0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            for t in (j / n for j in range(n))
        ]
    path.append(pts[-1])
    run = 0.0
    lines = ([], [])
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        run += (p - path[max(i - 1, 0)]).length
        side = Vector((-d.y, d.x, 0))
        end = min(i, len(path) - 1 - i)
        for q, line in zip((0, math.pi), lines, strict=True):
            a = run / turns * math.tau / 2 + q
            line.append(
                p
                + side * 1.0 * math.cos(a)
                + Vector((0, 0, 0.9 * math.sin(a) - (z - ZT) * (1.0 if end == 0 else 0.4 if end == 1 else 0)))
            )
    k.at()
    for line, col in zip(lines, ("wirered", "wireblue"), strict=True):
        k.wire(line, 0.95, col, 10)


def leads(k):
    """Data ribbon and power lead of the disk drive, from the board up to the drive's rear."""
    x, y, _, h, _ = lay.HEADERS["J5"]
    k.at(X(x), Y(y), ZT).box(6.4, h / lay.KY, 8.0, "socket", taper=0.2)
    y0, w = Y(y), 43.0
    way = [
        (X(x) + 1, 20.2),
        (X(x) + 7, 21.6),
        (X(x) + 18, 21.0),
        (50, 23.0),
        (57, 30.0),
        (62, 34.5),
        (70, 35.2),
        (74, 35.0),
    ]
    shift = [0, 0, -4, -9, -13, -15, -16, -16]
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    for d in (0.0, 0.9):
        for (a, sa), (b, sb) in zip(zip(way, shift, strict=True), zip(way[1:], shift[1:], strict=True), strict=False):
            q = [
                (a[0], y0 + sa - w / 2, a[1] + d),
                (b[0], y0 + sb - w / 2, b[1] + d),
                (b[0], y0 + sb + w / 2, b[1] + d),
                (a[0], y0 + sa + w / 2, a[1] + d),
            ]
            t = [(u1, v0), (u1, v1), (u0, v1), (u0, v0)]
            k.at()
            n = k._add(q if d else q[::-1])
            k.poly([n, n + 1, n + 2, n + 3], t if d else t[::-1])
    k.at(77.0, y0 - 16, 30.6).box(6.4, 46.0, 7.2, "socket", taper=0.2, floor=True)
    x, y, *_ = lay.HEADERS["J4"]
    k.at(X(x), Y(y), ZT).box(4.6, 11.0, 7.5, "header")
    for i, col in enumerate(("wireblue", "black", "black", "wirered")):
        s = (1.5 - i) * 1.9
        e = [
            Vector((X(x), Y(y) + s, ZT + 7)),
            Vector((-40, 233 + s, 21.5)),
            Vector((-10, 222 + s, 18)),
            Vector((16, 209 + s, 18)),
            Vector((34, 207 + s, 21)),
            Vector((46, 216 + s, 30)),
            Vector((52, 236 + s, 38)),
            Vector((62, 254 + s, 38)),
            Vector((72, 256 + s, 34)),
        ]
        k.at().wire(geo_curve(e), 0.75, col, 5)
    k.at(76.4, 256, 29.6).box(8.4, 11.0, 7.0, "header", taper=0.3, floor=True)


def geo_curve(p, per=4):
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        out += [
            0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            for t in (j / per for j in range(per))
        ]
    return [*out, p[-2]]


def sockets(k):
    """What stands behind the openings of the case; their faces are the closed machine's own."""
    for x, z, w in ((196.2, 18.8, 39), (127.4, 18.5, 39), (72.4, 19.6, 31)):
        n = 13 if w > 35 else 10
        k.at(x, 283.0, ZT).box(w, 9.2, z + 6 - ZT, "din", taper=0.2)
        for i in range(n):
            a = (i - (n - 1) / 2) * 2.77
            k.at().wire([(x + a, 278.6, ZT + 4.0), (x + a, 276.8, ZT + 3.4), (x + a, 276.2, ZT - 0.2)], 0.4)
        for s in (-1, 1):
            k.at(x + s * (w / 2 + 3.6), 284.6, ZT).box(6.0, 6.0, z + 4.4 - ZT, "tin")
            k.at(x + s * (w / 2 + 3.6), 284.6, z + 4.4).tube([(2.2, 0), (2.2, 0.9)], "gold", "z", 10)
    for x, z in ((31, 23.8), (-53, 20.8)):
        k.at(x, 279.4, ZT).box(20.0, 16.4, z + 9.2 - ZT, "din", taper=0.3)
        for i in range(4):
            k.at(x + (i - 1.5) * 4.4, 270.6, ZT).box(1.6, 1.4, 6.0, "pin", taper=0.2)
    for y in (268.2, 244.4):
        k.at(-211.4, y, ZT).box(14.6, 19.0, 23.0, "din", taper=0.4)
        for s in (-1, 0, 1):
            k.at(-203.2, y + s * 5, ZT).box(1.6, 1.2, 9.0 if s else 15.0, "copper" if not s else "pin")
    for i in range(20):
        a = 201.9 + (i - 9.5) * 2.0
        for x, z in ((-196.4, 20.0), (-200.4, 16.6)):
            k.at().wire([(-206.4, a, z), (x - 1.2, a, z - 0.6), (x, a, z - 2.2), (x, a, ZT - 0.2)], 0.36)
    k.at(X(62), 277.0, ZT).box(6.0, 15.0, 7.6, "header", taper=0.3)
    for a in (0, 4):
        k.at(X(62), 273.5 + a, ZT + 7.6).box(2.2, 2.0, 0.3, "red")


def pillars(k):
    """What carries the disk drive: three black sleeves for its screws and a metal column, each on a tinned collar."""
    for i, (x, y, *_) in enumerate(lay.HOLES[4:8]):
        h = lay.DRIVE[4] - 0.1 - ZT
        k.at(X(x), Y(y), ZT)
        k.tube([(4.4, 0), (4.4, 0.7), (3.3, 0.9)], "tin", "z", 14)
        if i == 1:
            k.tube([(3.2, 0.5), (3.2, h - 0.8), (2.6, h)], "gold", "z", 14)
        else:
            k.tube([(3.2, 0.5), (3.2, h), (1.7, h), (1.7, 0.0)], "socket", "z", 14)


def fixed(m, uv, rects):
    """All that stays on the board when the chips are drawn."""
    k = bits.Kit(uv, rects)
    drawn = {r for refs in lay.PARTS.values() for r in refs}
    for ref, x, y, pins, wide, turned, socket, lines in lay.CHIPS:
        seat(k, x, y, turned)
        if ref in drawn:
            dip_socket(k, pins, wide) if socket else [
                pad(k, 1.2, 1.2, "solder", s * wide / 2, (i - (pins // 2 - 1) / 2) * 2.54)
                for s in (-1, 1)
                for i in range(pins // 2)
            ]
        else:
            k.dip(pins, wide, "ic_" + ref if lines else None)
    for _, x, y, _ in lay.PLCC:
        square_socket(k.at(X(x), Y(y), ZT))
    for x, y, span, along, look, ln, r in lay.AXIAL:
        k.at(X(x), Y(y), ZT, 90 * along)
        lead_part(k, ln, r, span / (lay.KY if along else lay.KX), look)
    for x, y, ln, along in lay.PACKS:
        k.at(X(x), Y(y), ZT, 90 * along).box(ln, 2.2, 6.6, "rpack", z=1.0, taper=0.6, floor=True)
        for i in range(round(ln / 2.54)):
            k.box(0.5, 0.3, 1.2, "pin", x=(i - (round(ln / 2.54) - 1) / 2) * 2.54)
    for c in lay.CANS:
        lying(k, *c)
    for x, y, dia, h, col in lay.STANDING:
        k.at(X(x), Y(y), ZT).can(dia, h, col)
    for x, y, w, h, t in lay.CRYSTALS:
        turned = h > w
        k.at(X(x), Y(y), ZT, 90 if turned else 0)
        a, b = (h / lay.KY, w / lay.KX) if turned else (w / lay.KX, h / lay.KY)
        k.box(a, b, 3.8, "crystal", z=0.3, taper=0.3)
        k.label("y_" + t, a - 1.0, b - 0.8, z=4.13)
    for x, y, rz in lay.TRANSISTORS:
        k.at(X(x), Y(y), ZT, rz)
        k.tube([(2.3, 2.0), (2.3, 6.6)], "transistor", "z", 10)
        for q in (-1.27, 0, 1.27):
            k.wire([(q * 1.3, 0, -0.2), (q, 0, 2.2)], 0.25)
    x, y, w, h, n = lay.HEADERS["J9"]
    k.at(X(x), Y(y), ZT).box(1.2, h / lay.KY, 6.5, "socket", x=-1.6)
    k.box(4.4, h / lay.KY, 2.4, "socket")
    for i in range(n):
        k.box(0.7, 0.7, 7.2, "pin", y=(i - (n - 1) / 2) * 2.54)
    x, y, w, h, n = lay.HEADERS["J10"]
    k.at(X(x), Y(y), ZT).box(w / lay.KX, 1.2, 8.0, "header", y=2.2)
    k.box(w / lay.KX, 5.6, 3.0, "header")
    for i in range(n):
        k.box(0.8, 0.8, 7.0, "pin", x=(i - (n - 1) / 2) * 2.54)
    sockets(k)
    pillars(k)
    leads(k)
    twist(k, lay.WIRE_A, ZT + 6.6)
    twist(k, lay.WIRE_B, ZT + 4.0)
    for x, y, rx, ry in lay.GLUE:  # blobs of hot glue hold the twisted leads
        k.at(X(x), Y(y), ZT)
        r = min(rx, ry) / lay.KX
        k.tube([(r, 0), (r * 0.96, 2.0), (r * 0.7, 4.6), (r * 0.3, 5.8)], "glue", "z", 14)
    seen = set()
    for x, y in pictures.pads():  # solder joints underneath
        spot = (round(x / 7), round(y / 7))
        if spot not in seen:
            seen.add(spot)
            n = k.at(X(x), Y(y), ZU)._add([(-0.9, -0.6, 0), (0.9, -0.6, 0), (0, 1.0, 0), (0, 0, -1.3)])
            for i in range(3):
                k.poly([n + (i + 1) % 3, n + i, n + 3], "solder")
    return k.make("bits_fixed", m["bits"], 65)


def chips(m, uv, rects):
    """{part id: [object]} of the chips that are drawn from the board."""
    out = {}
    by = {c[0]: c for c in lay.CHIPS}
    for part, refs in lay.PARTS.items():
        k = bits.Kit(uv, rects)
        for r in refs:
            _, x, y, pins, wide, turned, socket, lines = by[r]
            seat(k, x, y, turned).dip(pins, wide, "ic_" + r if lines else None, False, 3.6 if socket else 0.0)
        out[part] = [k.make("bits_" + part, m["bits"], 65)]
    for part, (ref, x, y, _) in zip(("ic_glue", "ic_mmu"), lay.PLCC, strict=True):
        k = bits.Kit(uv, rects)
        square_chip(k.at(X(x), Y(y), ZT), "ic_" + ref)
        out[part] = [k.make("bits_" + part, m["bits"], 65)]
    k = bits.Kit(uv, rects)
    for _, x, y, pins, wide, _, _, lines in RAM:
        k.at(X(x), Y(y), ZT).dip(pins, wide, "ram_" + lines[1][3:])
    out["ram"] = [k.make("bits_ram", m["bits"], 65)]
    return out


def shifter_box(m):
    """Tin frame round the Shifter (stays on the board) and its lid with two spring slots."""
    x0, x1, y1, y0, h = X(lay.BOX[0]), X(lay.BOX[1]), Y(lay.BOX[2]), Y(lay.BOX[3]), lay.BOX[4]
    t, z = 0.5, ZT + 0.05

    def wall(a, b, c, d, z0, z1):
        return geo.box("tin", (b - a, d - c, z1 - z0), ((a + b) / 2, (c + d) / 2, z0), m["tin"], 0)

    frame = [
        wall(x0, x1, y0, y0 + t, z, z + h - 1),
        wall(x0, x1, y1 - t, y1, z, z + h - 1),
        wall(x0, x0 + t, y0, y1, z, z + h - 1),
        wall(x1 - t, x1, y0, y1, z, z + h - 1),
    ]
    top = z + h - 0.4
    lid = wall(x0 - 0.8, x1 + 0.8, y0 - 0.8, y1 + 0.8, top - 0.6, top)
    mid, new = (y0 + y1) / 2, []
    for x in (x0 + 27, x1 - 27):
        geo.cut(lid, [geo.box("k", (11, 40, 6), (x, mid, top - 3), None, 0)])
        flap = geo.box("flap", (7.4, 38.0, 0.5), (x, mid + 0.9, top - 0.5), m["tin"], 0)
        geo.move(flap, rot=(4, 0, 0), about=(x, mid + 20, top - 0.5))
        new.append(flap)
    skirt = [
        wall(x0 - 0.8, x1 + 0.8, y0 - 0.8, y0 - 0.3, top - 4.5, top),
        wall(x0 - 0.8, x1 + 0.8, y1 + 0.3, y1 + 0.8, top - 4.5, top),
        wall(x0 - 0.8, x0 - 0.3, y0, y1, top - 4.5, top),
        wall(x1 + 0.3, x1 + 0.8, y0, y1, top - 4.5, top),
    ]
    a, b, c, d = lay.BARE  # low tinned frame of the empty modulator place
    a, b, c, d = X(a), X(b), Y(d), Y(c)
    low = [
        wall(a, b, c, c + 1.4, ZT, ZT + 0.5),
        wall(a, a + 1.4, c, d, ZT, ZT + 0.5),
        wall(b - 1.4, b, c, d, ZT, ZT + 0.5),
    ]
    return [*frame, *low], [lid, *new, *skirt]
