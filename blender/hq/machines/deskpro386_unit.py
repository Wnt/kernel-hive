"""Compaq Deskpro 386s/20 system unit: front moulding, sheet cover, base pan, drive fronts, switch.

Local frame: x 0 in the middle, y 0 the front face, z 0 the desk. Sizes and sources: deskpro386.sources.md.
"""

import math

try:
    import bmesh
except ImportError:  # the art stage runs outside Blender
    bmesh = None

import commodore as cbm
import geo
from commodore import plate

from machines import deskpro386_live as live

W, D, H = 401.0, 375.0, 149.0
Z0, SEAM, REAR = 21.4, 21.0, 369.0  # lower edge of the case, joint behind the front, end of the cover
T, FRONT = 2.5, 4.2  # wall of the moulding at the sides and at the face
FOOT = 3.0  # the feet reach this far below z 0; the unit is placed that much higher
DY = 3.4  # the drive fronts lie this far behind the face
WIDE = 147.9  # drive fronts
FD_AT = (-37.1, DY, 110.4)  # lower left corner of the diskette drive
GROOVES = (54.0, 124.5)  # middle heights


def rolled(side, face, deep, q, bent=None):
    """Loop at turn q of a front edge: 0 the face, 1 the side. Each point has its own depth; where `bent` is 1 the edge is a flat slope."""
    s, c, out = 1 - math.sin(q * math.pi / 2), 1 - math.cos(q * math.pi / 2), []
    for k, ((ax, az), (bx, bz), d) in enumerate(zip(side, face, deep, strict=True)):
        e = bent[k] if bent else 0
        u, v = s + (1 - q - s) * e, c + (q - c) * e
        out.append(geo.Vector((ax + (bx - ax) * u, d * v, az + (bz - az) * u)))
    return out


def upright(k, seg=4):
    """How much point k of a rounded rectangle looks up (1) or down (-1)."""
    n = seg + 1
    return math.sin(math.radians(-90 + 90 * (k // n) + 90 / seg * (k % n)))


def ring(q, inset=0.0):
    """Case outline at turn q of the front edge. Top edge 10, bottom 8, sides 4."""
    zc, h = (Z0 + H) / 2, H - Z0
    side = geo.rrect(W - 2 * inset, h - 2 * inset, max(5 - inset, 0.6), 4, 0, zc)
    face = geo.rrect(W - 8, h - 18, 1.6, 4, 0, zc - 1)
    n = [upright(k) for k in range(len(side))]
    return rolled(side, face, [4 + (6 if v > 0 else 4) * v * v for v in n], q)


def flat(lp, y):
    for p in lp:
        p.y = y
    return lp


def slab(x0, x1, z0, z1, r, ys, grow=(0,), seg=4):
    """Rounded opening as a cutter: outline at the depths `ys`, grown by `grow`."""
    lps = [
        geo.xz(geo.rrect(x1 - x0 + 2 * g, z1 - z0 + 2 * g, r + g, seg, (x0 + x1) / 2, (z0 + z1) / 2), y)
        for y, g in zip(ys, grow, strict=True)
    ]
    return geo.loft("s", lps, None)


def bezel(m, arts):
    k = m["case"]
    loops = [ring(q / 5) for q in range(6)]
    loops += [
        flat(ring(1), SEAM - 0.5),
        flat(ring(1, 0.5), SEAM),
        flat(ring(1, T), SEAM),
        flat(ring(1, T), FRONT + 4),
        flat(ring(1, T + 5), FRONT),
    ]
    ob = geo.loft("bezel", loops, k)
    geo.shade(ob, math.radians(28))
    # the faintly sunken field round the switch, then the opening with its bevelled rim
    geo.cut(ob, [slab(115.6, 192, 32, 138, 4, (-3, 0, 0.5), (1.2, 1.2, 0))], k)
    geo.cut(ob, [slab(-37.3, 111.0, 35.7, 136.8, 3.4, (-3, 0, 2.8, 9), (3.2, 3.2, 0, 0))], k)
    geo.cut(ob, [slab(-181, -95.5, 79, 106, 13.4, (-3, 0, 1.2, 2.6), (0.5, 0.5, 0, -0.4), 7)], k)
    geo.cut(ob, [groove(s, lo, z) for s, lo in ((-1, 54), (1, 128.5)) for z in GROOVES], k)
    slits = [
        geo.box("s", (b - a, 12, 1.1), ((a + b) / 2, 2, z + 1.1), None, 0)
        for z in GROOVES
        for a, b in ((-173, -139), (-135.5, -101), (-97, -62))
    ]
    geo.cut(ob, slits, m["void"])
    # switch recess: its floor lies behind the face plate, in a pocket of its own
    x0, x1, z0, z1 = 128.0, 189.0, 77.0, 107.0
    pocket = geo.box("pocket", (x1 - x0 + 5, 5.0, z1 - z0 + 5), ((x0 + x1) / 2, FRONT + 2.48, z0 - 2.5), k, 0)
    cutters = [
        slab(x0, x1, z0, z1, 5, (-3, 0.5, 0.8, 1.7, 4.0, 4.9, 5.2), (1.8, 1.8, 1.3, 0.8, 0.5, 0.2, -0.6), 5)
        for _ in range(2)
    ]
    hole = [slab(141.6, 171.4, 80.1, 104.9, 5, (-3, 20), (0, 0), 4) for _ in range(2)]
    for body in (ob, pocket):
        geo.cut(body, [cutters.pop()], k)
        geo.cut(body, [hole.pop()], k)
    out = [ob, pocket]
    # badge: the plate stands on the floor of its recess
    pl = geo.loft(
        "badge",
        [
            geo.xz(geo.rrect(78.2 - 2 * i, 20.4 - 2 * i, 10 - i, 7, -137, 92.75), y)
            for i, y in ((0, 3), (0, 1.3), (0.5, 0.8))
        ],
        m["steel"],
        False,
        True,
    )
    out += [
        pl,
        cbm.rounded(
            m | {"plate": m["badge"]}, arts, "unit", 77.2, 19.4, 9.5, (-137, 0.75, 92.75), (1, 0, 0), (0, 0, 1)
        ),
    ]
    # lamps
    out += live.tag("lamp_power", slab_part("lamp", 130.4, 136.4, 82.8, 85.2, 1.15, 5.4, 4.4, m["led"]))
    out += live.tag("lamp_hd", slab_part("lamp", 131.5, 137.5, 52.8, 55.2, 1.15, 3.0, 1.7, m["led"]))
    rect = arts["s_disk"][0]
    out.append(geo.decal("sign", 4, 6.4, (135.5, 0.44, 46.6), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out + skirt(m)


def groove(s, lo, z, r=2.25):
    """Cutter of one groove: a round end at x = lo, along the face, round the corner and back along the side."""
    path = [(lo + r * (1 - math.cos(a)), 2.4, 0, -1, r * math.sin(a)) for a in (0.03, 0.4, 0.8, 1.2, math.pi / 2)]
    cx = W / 2 - 5.5
    path += [
        (cx + 4 * math.sin(a), 6.4 - 4 * math.cos(a), math.sin(a), -math.cos(a), r)
        for a in (math.pi / 16 * i for i in range(9))
    ]
    path += [(W / 2 - 1.5, 11.5 - r + r * math.sin(a), 1, 0, r * math.cos(a)) for a in (0.0, 0.4, 0.8, 1.2, 1.54)]
    lps = []
    for x, y, nx, ny, h in path:
        lps.append(
            [geo.Vector((s * (x + nx * d), y + ny * d, z + q * h)) for d, q in ((0, -1), (0, 1), (8, 1), (8, -1))]
        )
    return geo.loft("s", lps, None)


def shed(ob, hidden):
    """Far version: drop the faces nobody sees, so that the texture's room goes to the ones that show. hidden(centre, normal)."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if hidden(f.calc_center_median(), f.normal)], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def slab_part(name, x0, x1, z0, z1, r, back, front, mat, seg=3, edge=0.25):
    """Small raised face: from `back` to `front` (smaller y), its edge rounded."""
    q = [(0, back), (0, front + edge), (edge, front)]
    lps = [
        geo.xz(geo.rrect(x1 - x0 - 2 * i, z1 - z0 - 2 * i, max(r - i, 0.05), seg, (x0 + x1) / 2, (z0 + z1) / 2), y)
        for i, y in q
    ]
    return geo.loft(name, lps, mat, False, True)


def skirt(m):
    """Set-back comb under the front, open at the bottom."""
    y0, z0, z1 = 8.0, 6.0, Z0 + 1
    pts = [(-187, z1), (-183.5, z0), (183.5, z0), (186.5, z1)]

    def tooth(x):
        return [(x - 1.25, 4), (x + 1.25, 4), (x + 1.25, 16.3), (x + 0.6, 17.1), (x - 0.6, 17.1), (x - 1.25, 16.3)]

    ob = geo.prism("skirt", pts, "y", y0, y0 + 2.4, m["case"])
    geo.cut(ob, [geo.prism("s", tooth(-178.3 + 6.38 * i), "y", y0 - 6, y0 + 6, None) for i in range(46)], m["case"])
    ends = [
        geo.prism(
            "skirtend", [(s * 187, z1), (s * 183.5, z0), (s * 181, z0), (s * 184.5, z1)], "y", y0 + 2.4, SEAM, m["case"]
        )
        for s in (-1, 1)
    ]
    return [ob, *ends]


def cover(m):
    """Painted sheet: top and two sides, a wrap open below; it slides under the edge of the front."""
    zc, h = (Z0 + H - 0.4) / 2, H - 0.4 - Z0
    w = W - 0.8
    a = [(w / 2 - 9, Z0), *geo.rrect(w, h, [1.5, 4, 4, 1.5], 4, 0, zc), (-w / 2 + 9, Z0)]
    b = [(w / 2 - 9, Z0 + 1), *geo.rrect(w - 2, h - 2, [0.6, 3, 3, 0.6], 4, 0, zc), (-w / 2 + 9, Z0 + 1)]
    ob = geo.prism("cover", a + b[::-1], "y", SEAM + 0.7, REAR, m["paint"])
    neck = [
        geo.xz(geo.rrect(w - i, h - i, 3, 4, 0, zc), y)
        for y, i in ((SEAM - 1.5, 1.4), (SEAM + 2, 1.4), (SEAM + 2, 4.4), (SEAM - 1.5, 4.4))
    ]
    return [ob, geo.loft("joint", neck, m["void"], False, False, True)]


def base(m, arts):
    """Galvanised pan with its feet, three domes, the perforated strip and the type label."""
    a, b = SEAM + 1.5, REAR + 0.5
    out = [geo.box("pan", (374, b - a, 1.0), (0, (a + b) / 2, 8.6), m["zinc"], 0)]
    out += [geo.box("panside", (1.0, b - a, 14.5), (s * 187, (a + b) / 2, 8.6), m["zinc"], 0) for s in (-1, 1)]
    out.append(geo.box("panlip", (374, 1.0, 14), (0, a, 8.6), m["zinc"], 0))
    for x in (-162, 162):
        for y in (43, 335):
            out.append(geo.cylinder("foot", 17.5, -FOOT, 8.8, "z", m["rubber"], (x, y), 28))
    for x, y in ((-118, 180), (102, 72), (102, 285)):
        lps = [
            geo.xy([(x + r * math.cos(t * math.pi / 8), y + r * math.sin(t * math.pi / 8)) for t in range(16)], z)
            for r, z in ((9, 8.7), (7.5, 6.9), (4, 5.4), (1.2, 5.0))
        ]
        out.append(geo.loft("dome", lps, m["zinc"], False, True))
    down = 8.54
    out.append(plate(m, arts, "perf", 290, 46, (160.5, 185, down), (0, -1, 0), (-1, 0, 0)))
    out.append(plate(m, arts, "baselabel", 105, 78, (2, 292, down), (1, 0, 0), (0, -1, 0)))
    return out


# --- what shows in the front opening: origin at the lower left corner of a face, looking to -y ---


def finish(ob, mat):
    ob.data.materials.clear()
    ob.data.materials.append(mat)
    return ob


SOFT = (-3, 0, 0.22, 0.85, 1.1)  # depths of a sunken field with a broad soft edge


def blank(m, w, h, rec):
    """Blank panel with its sunken field `rec` = x0, x1, z0, z1."""
    k = m["drive"]
    ob = geo.box("blank", (w, 12, h), (w / 2, 6, 0), k, 0.35, 2)
    geo.cut(ob, [slab(*rec, 1.2, SOFT, (1.9, 1.9, 1.35, 0.5, 0), 4)], k)
    return [ob]


def diskette(m):
    """3.5 in drive front: stepped field with the door in it, slot, lamp, button."""
    w, h, k = WIDE, 26.2, m["drive"]
    ob = geo.box("fd", (w, 14, h), (w / 2, 7, 0), k, 0.35, 2)
    geo.cut(ob, [slab(31.5, 91.5, 3.4, 40, 1.2, (-3, 0, 0.26, 1.0, 1.3), (1.7, 1.7, 1.2, 0.45, 0), 4)], k)
    geo.cut(ob, [slab(27, 118, 15.6, 20.4, 0.5, (-3, 1.3, 6), (0.6, 0.3, 0), 1)], k)
    geo.cut(ob, [slab(58, 86, 12.0, 21.8, 0.5, (-3, 1.3, 8), (0.2, 0.2, 0), 1)], k)
    geo.cut(ob, [slab(94, 111, 3.9, 10.1, 3.0, (-3, 6), (0, 0), 5)], m["void"])
    door = geo.prism("door", [(2.6, 12.7), (2.1, 21.7), (5.2, 21.7), (5.2, 12.7)], "x", 58.15, 85.85, k)
    flap = geo.box("flap", (88.5, 1, 4.4), (72.85, 5.2, 15.8), k, 0)  # a dark gap at its left end
    works = live.flap(m, ob, [door, flap])
    works += live.tag("lamp_fd0", slab_part("lamp", 38.2, 44.8, 5.9, 8.1, 1.0, 3, 1.0, m["led"]))
    button = slab_part("button", 94.9, 110.1, 4.7, 9.3, 2.25, 6, -0.7, k, 5, 0.5)
    return [ob, *works, *live.tag("button_fd0", button)]


def drives(m):
    out = []
    x = FD_AT[0]
    for parts, z in (
        (diskette(m), FD_AT[2]),
        (blank(m, WIDE, 28.4, (32, 91.5, 3.2, 25.0)), 79.8),
        (blank(m, WIDE, 41.7, (32, 91.5, 5.2, 37.6)), 35.9),
    ):
        for p in parts:
            geo.move(p, (x, DY, z))
        out += parts
    for z in (77.6, 108.2):  # half-domes on the lower edge of each gap
        out += [geo.cylinder("nub", 1.35, DY + 0.4, DY + 5, "y", m["drive"], (nx, z - 0.1), 14) for nx in (-14.5, 86.5)]
    out.append(geo.box("fill_drives", (152, 4, 108), (37, DY + 16, 31), m["void"], 0))
    live.room(out[-1], *FD_AT)
    out.append(geo.box("fill_slits", (120, 2, 84), (-116, 14, 46), m["void"], 0))
    out.append(geo.box("fill_skirt", (300, 1, 14.8), (-34, 14.6, 6.1), m["void"], 0))
    return out


def switch(m, arts, y=0.0):
    """Rocker in its black frame: 29 x 24 mm, 0 depressed on the right (off position is O)."""
    cx, cz = 156.5, 92.5
    q = [(0, 14, 5.0), (0, 2.6, 5.0), (0.9, 1.6, 4.4), (1.9, 1.6, 3.6), (2.2, 6, 3.4)]
    lps = [geo.xz(geo.rrect(28.8 - 2 * i, 23.8 - 2 * i, r, 5, cx, cz), y + d) for i, d, r in q]
    frame = geo.loft("swframe", lps, m["black"], False, False)
    well = geo.box("swwell", (25, 1, 20), (cx, y + 6, cz - 10), m["void"], 0)
    # ESTIMATE: no photo shows what holds the switch when the cover is off
    hold = [geo.box("swbody", (24, 9, 19), (cx, y + 18.6, cz - 9.5), m["black"], 0.6, 1), geo.box("swplate", (44, 1.0, 98), (cx, y + 23.6, 9), m["zinc"], 0),
            geo.box("swfoot", (44, 10, 1.0), (cx, y + 28.6, 9.6), m["zinc"], 0)]  # fmt: skip
    return [frame, well, *hold, *rocker(m, arts, cx, y + 0.2, cz, 23.2, 18.6, 20, 6)]


def rocker(m, arts, cx, y, cz, w, h, sw, sh):
    """Rocker of two flat faces that meet in an upright ridge; the right one (I) lies pushed in. y: the ridge."""
    out = []
    for s, fall in ((-1, 0.05), (1, 0.17)):
        lps = []
        for i, d in ((0, 6), (0, 0.8), (0.4, 0.25), (1.0, 0)):
            pts = [p for p in geo.rrect(w - 2 * i, h - 2 * i, 3.3 - i, 5, cx, cz) if (p[0] - cx) * s > 0]
            pts += [(cx, cz + h / 2 - i), (cx, cz - h / 2 + i)]
            pts.sort(key=lambda p: math.atan2(p[1] - cz, p[0] - cx - s * w / 4))
            lps.append([geo.Vector((px, y + d + (0 if d == 6 else abs(px - cx) * fall), pz)) for px, pz in pts])
        out.append(geo.loft("rocker", lps, m["rocker"], False, True))
        u0, v0, u1, v1 = arts["switch"][0]
        mid = (u0 + u1) / 2
        rect = (u0, v0, mid, v1) if s < 0 else (mid, v0, u1, v1)
        out.append(
            geo.decal(
                "signs",
                sw / 2,
                sh,
                (cx + s * sw / 4, y + sw / 4 * fall - 0.08, cz),
                (1, s * fall, 0),
                (0, 0, 1),
                m["decal"],
                rect,
            )
        )
    return out
