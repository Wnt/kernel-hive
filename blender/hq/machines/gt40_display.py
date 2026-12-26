"""GT40 display: VR14-LC monitor in its moulded cover, black mask, 12-inch tube, control panel and light pen.

Desk frame of the set: x right, y from the lower front edge of the cover (0) to the rear, z from the
desk top, millimetres. Sizes and their proof: gt40.sources.md.
"""

import math

import geo
from machines import gt40_live as live
from parts import mark, wide

# --- cover ---------------------------------------------------------------------------------------
Z0, Z1 = 153.4, 450.9  # the display stands 133.4 high on the processor and is 317.5 tall with its plinth
HW0, HW1 = 250.8, 229.5  # half widths at the bottom and at the top
DEPTH, LEAN, REAR_LEAN = 565.2, 12.5, 0.067
SEAM = 191.0  # parting line of the two cover mouldings
WALL = 4.0
SLIT = (-80.0, 86.0, 532.0, 560.0)  # x and y of the cord slot in the floor of the cover (rear photo)

# --- the tube: every number of the curved screen is here and nowhere else --------------------------
CX, CZ = -70.5, 302.0  # middle of the tube
OPEN_W, OPEN_H, OPEN_R = 241.0, 205.0, 40.0  # what the mask leaves visible, corner radius
BOW_X, BOW_Z = 3.0, 10.0  # how much the sides of the opening bulge
GLASS_W, GLASS_H = 250.0, 214.0  # the glass runs on behind the mask
RADIUS = 500.0  # spherical face, ESTIMATE for a 12-inch 70-degree tube
APEX = 66.0  # depth of the middle of the glass
RASTER = (214.4, 171.5)  # lit picture: 171.5 high as in the manual, 5:4 like the station's picture

FLOOR = 72.0  # depth of the flat bottom of the dished mask
CHASSIS = (408.0, 254.0, 90.0, 496.0, 178.0)  # VR14 box: width, height, front, rear, underside

# --- control panel, millimetres from the left and the top of its white outline (62 x 186) -----------
PX, PZ = 102.5, 398.5
PLATE = FLOOR + 5.0


def slope(z):
    return (z - Z0) * math.tan(math.radians(LEAN))


def corners(pts, seg=6):
    """[(x, z, r), ...] -> outline with every corner an arc of radius r."""
    out = []
    n = len(pts)
    for i, (x, z, r) in enumerate(pts):
        p = geo.Vector((x, z))
        a = (geo.Vector(pts[i - 1][:2]) - p).normalized()
        b = (geo.Vector(pts[(i + 1) % n][:2]) - p).normalized()
        if r <= 0:
            out.append((x, z))
            continue
        ang = a.angle(b)
        c = p + (a + b).normalized() * (r / math.sin(ang / 2))
        d = r / math.tan(ang / 2)
        s, e = p + a * d - c, p + b * d - c
        a0 = math.atan2(s.y, s.x)
        t = (math.atan2(e.y, e.x) - a0 + math.pi) % (2 * math.pi) - math.pi
        out += [(c.x + r * math.cos(a0 + t * k / seg), c.y + r * math.sin(a0 + t * k / seg)) for k in range(seg + 1)]
    return out


def turned(name, steps, at, mat, axis="y", n=12):
    """Lathe part along +y (or z): steps are (radius, position); far cheaper than a bevelled cylinder."""
    loops = []
    for r, q in steps:
        ring = [(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        loops.append(geo.xz(ring, q) if axis == "y" else geo.xy(ring, q))
    return geo.loft(name, loops, mat, cap0=False)


def head(m, x, z, y, r=3.4, out=1):
    """Round screw head with its cross slot, on a wall that faces the rear."""
    return [turned("screw", ((r, y - 0.2), (r, y + 0.8), (r * 0.72, y + 1.9)), (x, z), m["steel"], n=12),
            geo.box("slot", (r * 1.1, 0.3, 0.7), (x, y + 1.85, z - 0.35), m["dark"], 0),
            geo.box("slot", (0.7, 0.3, r * 1.1), (x, y + 1.85, z - r * 0.55), m["dark"], 0)]  # fmt: skip


def section(d, seg=6):
    """Outline of the cover moved in by d."""
    k = (HW0 - HW1) / (Z1 - Z0)
    lo, hi = Z0 + d, Z1 - d

    def hw(z):
        return HW0 - (z - Z0) * k - d

    return corners([(-hw(lo), lo, 27 - d), (hw(lo), lo, 27 - d), (hw(hi), hi, 25 - d), (-hw(hi), hi, 25 - d)], seg)


def cover(m):
    def front(d, y):
        return [geo.Vector((x, slope(z) + y, z)) for x, z in section(d)]

    def rear(d, y):
        return [geo.Vector((x, DEPTH - (z - Z0) * REAR_LEAN - y, z)) for x, z in section(d)]

    loops = [front(0, 1.4), front(0.4, 0.4), front(1.4, 0), front(WALL - 1, 0), front(WALL, 1), rear(WALL, 22), rear(WALL, 1), rear(WALL - 1, 0),
             rear(1.4, 0), rear(0.4, 0.4), rear(0, 1.4)]  # fmt: skip
    shell = geo.loft("cover", loops, m["case"], closed=True)
    # slot in the floor, near the rear edge: coil and power cords go down through it
    geo.cut(shell, [geo.box("s", (SLIT[1] - SLIT[0], SLIT[3] - SLIT[2], 20), ((SLIT[0] + SLIT[1]) / 2, (SLIT[2] + SLIT[3]) / 2, Z0 - 8), None, 0)])
    low, high = geo.halve(shell, "z", SEAM, 0.7)
    low.name, high.name = "cover_low", "cover_high"
    for ob in (low, high):  # dark inside, as in the rear photo; the floor and the last 22 mm at the rear stay light
        ob.data.materials.append(m["panel"])
        dark = len(ob.data.materials) - 1
        for p in ob.data.polygons:
            x, y, z = p.center
            back = max(c.y + (c.z - Z0) * REAR_LEAN for c in (ob.data.vertices[v].co for v in p.vertices))
            inward = p.normal.x * x + p.normal.z * (z - 300) < 0 and abs(p.normal.y) < 0.5
            if inward and back < DEPTH - 18 and not p.normal.z > 0.6:
                p.material_index = dark
    out = [low, high]
    # behind the hairline between the mouldings
    for s in (-1, 1):
        x = s * (HW0 - (SEAM - Z0) * (HW0 - HW1) / (Z1 - Z0) - WALL - 0.6)
        out.append(geo.box("joint", (1.0, 540, 14), (x, 290, SEAM - 7), m["case"], 0))
        # rail of the lower moulding, seen at the open rear
        out.append(geo.box("rail", (13, 500, 12), (x - s * 7, 305, SEAM + 1), m["case"], 1.5, 1))
        out.append(geo.box("railgap", (6, 2, 6), (x - s * 7, 556, SEAM + 4), m["dark"], 0))
        # slotted channel at 45 degrees in the lower corner, and a flat strip on the floor beside it
        c0 = geo.Vector((s * 229.0, Z0 + 19.5))
        u, v = geo.Vector((-s, 1)).normalized(), geo.Vector((-s, -1)).normalized() * -1  # into the cover, along the channel's width
        chan = [(-6.5, -7), (-6.5, 5), (-4.5, 5), (-4.5, -4.6), (4.5, -4.6), (4.5, 5), (6.5, 5), (6.5, -7)]
        out.append(geo.prism("corner_rail", [tuple(c0 + v * p + u * q) for p, q in chan], "y", 60, 551, m["case"]))
        out.append(geo.prism("corner_gap", [tuple(c0 + v * p + u * q) for p, q in ((-4.4, -4.5), (4.4, -4.5), (4.4, 2), (-4.4, 2))], "y", 62, 547, m["void"]))
        out.append(geo.box("floor_strip", (34, 490, 1.8), (s * 199, 306, Z0 + WALL - 0.2), m["case"], 0))
        out.append(geo.box("tab", (21, 2.4, 20), (s * 199, 541, 424), m["tab"], 0.4, 1))
        out.append(geo.box("tab", (21, 40, 2.4), (s * 199, 522, 443), m["tab"], 0.4, 1))
        out.append(geo.cylinder("hole", 2.4, 542.0, 543.6, "y", m["dark"], (s * 199, 432), 12))
    return out


def plinth(m):
    y0, y1 = 10.0, 529.0
    pts = geo.rrect(455.4, y1 - y0, 10, 4, 0, (y0 + y1) / 2)
    return [geo.prism("plinth", pts, "z", 133.4, Z0 + 0.3, m["black"])]


# --- mask -------------------------------------------------------------------------------------------


def opening(grow=0.0):
    """Edge of the mask round the glass: rounded rectangle with bulging sides."""
    w, h = OPEN_W + 2 * grow, OPEN_H + 2 * grow
    out = []
    for x, z in geo.rrect_n(w - 2 * BOW_X, h - 2 * BOW_Z, OPEN_R - BOW_Z + grow, 6, 8):
        out.append((x + (BOW_X * (1 - (2 * z / h) ** 2)) * (1 if x > 0 else -1) * min(1, abs(x) / (w * 0.3)),
                    z + (BOW_Z * (1 - (2 * x / w) ** 2)) * (1 if z > 0 else -1) * min(1, abs(z) / (h * 0.3))))  # fmt: skip
    return [(x + CX, z + CZ) for x, z in out]


def ridge(grow):
    """The step round the opening: as wide as `grow` at the sides and the top, under half of it at the bottom."""
    k = (OPEN_H / 2 + 0.45 * grow) / (OPEN_H / 2 + grow)
    return [(x, z if z > CZ else CZ + (z - CZ) * k) for x, z in opening(grow)]


def cast(pts, angles):
    """The outline sampled where rays from the middle of the tube meet it, so that loops of any shape match."""
    out = []
    n = len(pts)
    for a in angles:
        c, s = math.cos(a), math.sin(a)
        best = 0.0
        for i in range(n):
            x0, z0 = pts[i][0] - CX, pts[i][1] - CZ
            x1, z1 = pts[(i + 1) % n][0] - CX, pts[(i + 1) % n][1] - CZ
            u0, u1 = x0 * -s + z0 * c, x1 * -s + z1 * c  # distance from the ray's line
            if (u0 <= 0 <= u1 or u1 <= 0 <= u0) and u0 != u1:
                t = u0 / (u0 - u1)
                best = max(best, (x0 + (x1 - x0) * t) * c + (z0 + (z1 - z0) * t) * s)
        out.append((CX + best * c, CZ + best * s))
    return out


def tray(grow=0.0):
    """Outline of the flat bottom of the dish; its right end holds the control panel."""
    g = grow
    return corners([(-206 - g, 194 - g, 16 + g), (180 + g, 194 - g, 13 + g), (180 + g, 418 + g, 40 + g), (-206 - g, 418 + g, 46 + g)], 6)


def dish(ang, steps):
    """Wall of the dish from inside the rim to the flat floor, as loops. The bend is wide at the top and the sides and
    tight along the lower crease and in the two diagonal creases that run from it to the corners of the cover."""
    rim, bend, hole = (cast(p, ang) for p in (section(WALL + 6.4), tray(), ridge(10)))
    loops = [[] for _ in range(steps + 1)]
    for (ax, az), (bx, bz), (hx, hz) in zip(rim, bend, hole, strict=True):
        a = geo.Vector((ax, min(slope(az) + 2.0, FLOOR - 0.5), az))
        b, h = geo.Vector((bx, FLOOR, bz)), geo.Vector((hx, FLOOR, hz))
        t = max(0.0, min(1.0, (bz - 196) / 60))
        t = t * t * (3 - 2 * t)
        out = 0.2 + 0.6 * t  # share of the wall taken by the bend
        p0, p2 = b.lerp(a, out), b + (h - b) * min(0.85, 9 / max((h - b).length, 1e-3))
        for k in range(steps + 1):
            q = k / steps
            loops[k].append(p0 * (1 - q) ** 2 + b * 2 * q * (1 - q) + p2 * q * q)
    return loops


def mask(m):
    ang = set()
    for pts in (section(5), tray(), opening()):
        for x, z in pts:
            ang.add(round(math.atan2(z - CZ, x - CX) * 44) / 44)
    ang = sorted(ang)

    def loop(pts, depth):
        return [geo.Vector((x, depth(x, z), z)) for x, z in cast(pts, ang)]

    def rim(d):
        return lambda x, z: min(slope(z) + d, FLOOR - 0.5)

    def flat(y):
        return lambda x, z: y

    def glass(d):
        return lambda x, z: geo.tube_y(x - CX, z, CZ, APEX, RADIUS) + d

    loops = [
        loop(section(WALL + 0.5), rim(6)),
        loop(section(WALL + 0.5), rim(2.2)),
        loop(section(WALL + 1.2), rim(1.2)),
        loop(section(WALL + 4.6), rim(1.0)),
        loop(section(WALL + 6.4), rim(2.0)),
        *dish(ang, 5),
        loop(ridge(9), flat(FLOOR + 0.1)),
        loop(ridge(7.6), flat(FLOOR + 1.0)),
        loop(ridge(6.4), flat(FLOOR + 2.6)),
        loop(opening(2.2), flat(FLOOR + 2.9)),
        loop(opening(0.7), flat(FLOOR + 3.6)),
        loop(opening(0), flat(FLOOR + 5.0)),
        loop(opening(0), glass(1.5)),
        loop(opening(3), glass(4.0)),
        loop(tray(-3), flat(FLOOR + 3)),
        loop(tray(5), flat(FLOOR + 1.5)),
    ]
    ob = geo.loft("mask", loops, m["mask"], closed=True)
    hole = geo.rrect(72, 196, 13, 6, PX + 31, PZ - 93)
    geo.cut(ob, [geo.prism("s", hole, "y", FLOOR - 12, FLOOR + 14, None)])
    return [ob]


def tube(m):
    parts = geo.crt_face(GLASS_W, GLASS_H, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 12)
    for p in parts:
        geo.move(p, (CX, 0, 0))
    return parts


# --- control panel and pen ----------------------------------------------------------------------------


def at(u, v):
    """Millimetres right of and below the upper left corner of the white outline."""
    return PX + u, PZ - v


JACK = (14.6, 168.0)
PEN = (49.5, 36.5, 171.0)  # x, upper and lower end of the barrel; it stands tip down
PEN_R, PEN_Y = 3.9, PLATE - 14.0


def controls(m, arts):
    out = [geo.box("plate", (76, 2, 200), (PX + 31, PLATE + 1, PZ - 193), m["panel"], 0)]
    for s in (-1, 1):  # closes the joint between the mask and the plate
        out.append(geo.box("rim", (4, 6, 204), (PX + 31 + s * 38, PLATE - 1, PZ - 195), m["mask"], 0))
        out.append(geo.box("rim", (80, 6, 4), (PX + 31, PLATE - 1, PZ - 95 + s * 100), m["mask"], 0))
    out.append(mark(m, arts, "control", 66.0, (PX + 31, PLATE - 0.2, PZ - 93), (0, 0, 1), (-1, 0, 0)))
    # long fluted knob on a metal nut, its smooth front with a light index
    x, z = at(15.5, 59.4)
    out.append(geo.cylinder("knobnut", 7.4, PLATE - 2.6, PLATE, "y", m["steel"], (x, z), 6, 0.3))
    n = 44
    turn = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]

    def ring(r, y, cut=0.0):
        return [geo.Vector((x + (r - cut * (i % 2)) * c, y, z + (r - cut * (i % 2)) * s)) for i, (c, s) in enumerate(turn)]

    y = PLATE - 3.2
    out.append(geo.loft("knob", [ring(7.4, y, 0.8), ring(7.8, y - 13.5, 0.8), ring(7.3, y - 14.6), ring(6.4, y - 16.6), ring(5.2, y - 17.2)], m["knob"]))
    out.append(geo.box("pointer", (1.0, 0.5, 6.2), (x, y - 17.3, z - 5.4), m["ring"], 0))
    out.append(geo.cylinder("setscrew", 1.2, x - 7.9, x - 7, "x", m["steel"], (y - 4.5, z), 6))
    # the lamp: a long red lens in a dark knurled ring
    p = at(14.0, 93.0)
    out.append(turned("lampnut", ((5.6, PLATE), (5.6, PLATE - 3.4), (4.6, PLATE - 4.0)), p, m["dark"], n=16))
    out += live.tag("lamp_monitor", turned("lamp", ((4.1, PLATE - 3), (4.1, PLATE - 10.2), (3.2, PLATE - 12.0), (1.6, PLATE - 12.6)), p, m["lens"], n=10))
    x, z = at(*JACK)
    out.append(geo.cylinder("jacknut", 7.6, PLATE - 2.4, PLATE, "y", m["steel"], (x, z), 6, 0.4))
    out.append(geo.cylinder("jack", 5.6, PLATE - 4.6, PLATE, "y", m["steel"], (x, z), 20, 0.4))
    out.append(geo.cylinder("jackhole", 3.4, PLATE - 4.9, PLATE - 4, "y", m["void"], (x, z), 12))
    # two-jawed spring clip
    x, z = at(49.5, 112.5)
    out.append(geo.box("clip", (18, 1.6, 21), (x, PLATE - 0.8, z - 10.5), m["black"], 0.3, 1))
    for s in (-1, 1):
        arm = [(8.4, PLATE - 1), (8.4, PEN_Y + 4), (3.2, PEN_Y + 3.2), (3.2, PEN_Y + 2.4), (6.2, PEN_Y + 0.5), (6.2, PLATE - 1)]
        out.append(geo.prism("jaw", [(x + s * a, b) for a, b in arm], "z", z - 10, z + 10, m["black"]))
        lip = [(6.2, PLATE - 1), (6.2, PEN_Y - 2.0), (7.0, PEN_Y - 2.8), (9.0, PEN_Y - 2.8), (9.6, PEN_Y - 2.0), (9.6, PLATE - 1)]
        out.append(geo.prism("jaw", [(x + s * a, b) for a, b in lip], "z", z - 10.5, z + 10.5, m["grey"]))
    return out


def pen(m):
    """Tip down in the clip, its cord leaving at the top, as in the three photos of real machines."""
    x = PX + PEN[0]
    top, low = PZ - PEN[1], PZ - PEN[2]
    a = (x, PEN_Y)

    def lathe(name, steps, mat, n):
        return turned(name, steps, a, m[mat], "z", n)

    return [
        lathe("pen", ((2.6, low - 0.6), (PEN_R, low + 0.8), (PEN_R, top - 5.0), (PEN_R - 0.25, top - 4.7), (PEN_R - 0.25, top - 4.2), (PEN_R, top - 3.9), (PEN_R, top - 0.5), (PEN_R - 0.6, top)), "steel", 18),
        geo.cylinder("pentip", 2.3, low - 3.4, low, "z", m["dark"], a, 14),
        lathe("penboot", ((2.5, top - 1), (2.4, top + 14), (1.9, top + 27), (1.6, top + 27.6)), "sleeve", 10),
    ]


PEN_END = (PX + PEN[0], PEN_Y, PZ - PEN[1] + 27)
JACK_AT = (PX + JACK[0], PLATE, PZ - JACK[1])

# --- rear of the monitor: u, v are pixels of drawing sheet 34 (0.219 mm each), seen from behind -------------

K = 0.219
RY = CHASSIS[3]


def U(u):
    return -(u - 1006) * K


def V(v):
    return CHASSIS[4] + (1256 - v) * K


BACK = ((-1, 0, 0), (0, 0, 1))
KBD, INP = (1246, 215), (1246, 341)
OUT_U = 776  # the outlets, from the rear photo: 0.815 of the plate width from its outer edge
LOWSOCK = (OUT_U, 838)
BOX = (152.0, 291.0, 116.0, 93.0, 46.0)  # power control box: x middle, top, width, height, how far it stands out


def screw(m, u, v, r=3.6):
    return head(m, U(u), V(v), RY, r)


def bnc(m, u, v):
    p = (U(u), V(v))
    out = [turned("bncnut", ((7.4, RY), (7.4, RY + 2.3), (6.6, RY + 2.7)), p, m["steel"], n=6),
           turned("bnc", ((4.8, RY + 2), (4.8, RY + 14.6), (4.4, RY + 15), (3.8, RY + 15), (3.8, RY + 9)), p, m["steel"], n=12),
           turned("bncin", ((2.9, RY + 8), (2.9, RY + 14.2)), p, m["dark"], n=10),
           turned("bncpin", ((0.9, RY + 14), (0.9, RY + 14.6)), p, m["brass"], n=6)]  # fmt: skip
    out.append(geo.box("bayonet", (13.4, 1.8, 1.8), (p[0], RY + 11, p[1] - 0.9), m["steel"], 0))
    return out


def ribbon(m, arts, u, v, w, art_name):
    """Amphenol ribbon receptacle with its two wire bails."""
    x, z = U(u), V(v)
    out = [geo.box("ribbon", (w + 18, 1.6, 12), (x, RY + 0.8, z - 6), m["steel"], 0.3, 1),
           geo.box("ribbon", (w + 2.4, 9, 11), (x, RY + 5, z - 5.5), m["steel"], 1.2, 1),
           mark(m, arts, art_name, 9, (x, RY + 9.62, z), *BACK)]  # fmt: skip
    for s in (-1, 1):
        q = x + s * (w / 2 + 6)
        out.append(geo.tube("bail", [(q, RY + 2, z - 5), (q + s * 2, RY + 8, z - 6.5), (q + s * 1, RY + 15, z - 4), (q - s * 1, RY + 17, z),
                                     (q + s * 1, RY + 15, z + 4), (q + s * 2, RY + 8, z + 6.5), (q, RY + 2, z + 5)], 0.7, m["steel"], 5, 2))  # fmt: skip
    return out


def fuse(m, u, v):
    p = (U(u), V(v))
    return [geo.cylinder("fusenut", 8.8, RY, RY + 2.4, "y", m["dark"], p, 6),
            geo.cylinder("fuse", 6.4, RY + 2, RY + 15, "y", m["dark"], p, 18, 1.0),
            geo.box("fuseslot", (8, 0.5, 1.4), (p[0], RY + 14.8, p[1] - 0.7), m["void"], 0)]  # fmt: skip


def rear(m, arts):
    w, h, y0, y1, z0 = CHASSIS
    box = geo.box("chassis", (w, y1 - y0 - 1.2, h), (0, (y0 + y1 - 1.2) / 2, z0), m["alu"], 0.8, 1)
    left = geo.box("psu", (U(75) - U(935), 1.2, h), ((U(75) + U(935)) / 2, y1 - 0.6, z0), m["alu"], 0.4, 1)
    right = geo.box("rpanel", (U(937) - U(1937), 1.2, h), ((U(937) + U(1937)) / 2, y1 - 0.6, z0), m["alu"], 0.4, 1)
    slot = (U(1960), U(1560), V(535), V(140))
    size = (slot[1] - slot[0], 30, slot[3] - slot[2])
    mid = ((slot[0] + slot[1]) / 2, y1 - 14, slot[2])
    geo.cut(right, [geo.box("s", size, mid, None, 0)])
    geo.cut(box, [geo.box("s", (size[0] + 6, 60, size[2] + 6), (mid[0], y1 - 28, slot[2] - 3), None, 0)], m["void"])
    out = [box, left, right]
    # circuit cards behind the opening: handles and one regulator board edge
    out.append(geo.box("cardback", (size[0] + 4, 1, size[2] + 4), (mid[0], y1 - 17, slot[2] - 2), m["void"], 0))
    for u0, u1, z0_, z1_, c, y in ((1623, 1681, 373, 403, "tag", 8), (1623, 1642, 357, 372, "tag", 9), (1702, 1712, 357, 411, "knob", 11), (1712, 1756, 380, 398, "knob", 12),
                                   (1860, 1909, 355, 409, "grey", 7)):  # fmt: skip
        out.append(geo.box("card", (abs(U(u1) - U(u0)), 3, z1_ - z0_), ((U(u0) + U(u1)) / 2, y1 - y, z0_), m[c], 0))
    for zc in (399, 384, 369):  # contacts of the connector on the outer card
        out.append(geo.box("cardslot", (5, 0.4, 9), (U(1885), y1 - 5.4, zc - 5), m["void"], 0))
    for u, v in ((145, 210), (571, 210), (145, 598), (571, 598), (1457, 1213), (1873, 1217)):
        out += screw(m, u, v)
    for u, v in ((1628, 632), (1785, 632), (1628, 808), (1785, 808)):  # flush rivets, hardly seen
        out.append(turned("rivet", ((3.5, RY - 0.2), (3.5, RY + 0.25), (3.0, RY + 0.4)), (U(u), V(v)), m["alu"], n=10))
    out += screw(m, OUT_U, 496, 4.8)
    for v in (636, 838):
        p = (U(OUT_U), V(v))
        out.append(turned("outlet", ((18, y1), (18, y1 + 4.3), (17.3, y1 + 5), (15.4, y1 + 5), (14.8, y1 + 4.6)), p, m["bake"], n=22))
        out.append(mark(m, arts, "socket", 22, (p[0], y1 + 4.75, p[1]), *BACK))
        for s in (-1, 1):
            out.append(geo.box("ear", (12, 1.5, 9), (p[0] + s * 21, y1 + 0.75, p[1] - 4.5), m["steel"], 0.6, 1))
            out += head(m, p[0] + s * 22.5, p[1], y1 + 1.4, 2.8)
    for u in (1036, 1449):
        for v in (173, 262):
            out += bnc(m, u, v)
    for u in (1017, 1102, 1187):
        out += bnc(m, u, 1097)
    out += ribbon(m, arts, *KBD, 24, "amph14") + ribbon(m, arts, *INP, 36, "amph24")
    for u, v in ((775, 1035), (722, 1137), (833, 1135)):
        out += fuse(m, u, v)
    # fan: grained black cap with a round dome
    x0, x1, zt, zb = U(967), U(1527), V(380), V(965)
    cx, cz = (x0 + x1) / 2, V(652)
    out.append(geo.box("fancap", (x0 - x1, 5, zt - zb), (cx, y1 + 2.5, zb), m["black"], 3.5, 2))
    rings = [[geo.Vector((cx + r * math.cos(t), y1 + q, cz + r * math.sin(t))) for t in (2 * math.pi * i / 40 for i in range(40))]
             for r, q in ((42, 4), (41, 6), (33, 15.5), (31, 17.4), (28, 18.2))]  # fmt: skip
    out.append(geo.loft("fancap", rings, m["black"]))
    for su in (1010, 1484):
        for sv in (425, 920):
            out += head(m, U(su), V(sv), y1 + 4.9, 3.4)
    # power control box, screwed over the lower left part
    bx, bt, bw, bh, bd = BOX
    flange = 310.5  # only a narrow strip shows above the box
    out.append(geo.box("pcbox", (bw, bd, bh), (bx, y1 + bd / 2, bt - bh), m["alu"], 1.6, 2))
    out.append(geo.box("pcflange", (bw - 6, 1.4, flange - bt + 3), (bx, y1 + 0.7, bt - 3), m["alu"], 0.3, 1))
    for s in (-1, 1):
        out += head(m, bx + 5 + s * 43.5, flange - 3.6 - 0.4, y1 + 1.3, 3.6)
    out.append(geo.box("mate", (13, 17, 14), (bx - bw / 2 - 6, y1 + 30, bt - 52), m["dark"], 0.8, 1))
    out.append(geo.box("mate", (24, 17, 11), (bx - 14, y1 + 30, bt - bh - 10), m["dark"], 0.8, 1))
    y = y1 + 0.12
    text = [("yin", 1040, 118, 2.4), ("xin", 1449, 118, 2.4), ("inp", 1246, 283, 2.4), ("vac", OUT_U, 738, 2.8), ("zin", 1017, 1035, 2.4),
            ("zsel", 1150, 1025, 2.4), ("zdir", 1110, 1165, 2.4), ("line", 849, 1062, 2.4), ("ten", 777, 1090, 2.2), ("pos", 722, 1200, 2.2),
            ("neg", 833, 1200, 2.2), ("plus", 985, 165, 3.6), ("minus", 985, 262, 3.6), ("plus", 1505, 165, 3.6), ("minus", 1505, 262, 3.6),
            ("kbd", 1246, 160, 2.4)]  # fmt: skip
    for n, u, v, hh in text:
        hh = {"minus": 0.8}.get(n, hh)
        out.append(mark(m, arts, n, hh, (U(u), y, V(v)), *BACK))
    out.append(wide(m, arts, "plate_vr", 72, (U(1665), y + 0.1, V(1150)), *BACK))
    return out


FAR_BACK = 330.0


def bare(ob, *dirs, only=None):
    """Drops the faces that look along `dirs` and that nobody can see: they would only take room from the far texture."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    if only:
        gone = [f for f in bm.faces if f.normal.dot(geo.Vector(only)) < 0.9]
    else:
        gone = [f for f in bm.faces if any(f.normal.dot(geo.Vector(d)) > 0.99 for d in dirs)]
    geo.bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def far(m):
    """Silhouette pieces for the far version."""
    c = m["case"]
    lip = WALL + 5
    ring = [[geo.Vector((x, (slope(z) if f else DEPTH - (z - Z0) * REAR_LEAN), z)) for x, z in section(d, 2)] for d, f in ((0, 1), (lip, 1), (WALL, 0), (0, 0))]
    ring.insert(2, [geo.Vector((x, FAR_BACK, z)) for x, z in section(WALL, 2)])  # the skin inside runs only as far as a rear view can see
    shell = geo.loft("f", [*ring[2:], *ring[:2]], c, cap0=False, cap1=False)
    back = geo.prism("f", section(WALL, 2), "y", FAR_BACK - 1, FAR_BACK, c)
    bare(back, only=(0, 1, 0))
    edge = opening()
    round_ = sorted(math.atan2(z - CZ, x - CX) for x, z in (*section(lip, 2), *edge))
    # keep the points that carry the round corners, thin out the straight runs
    ang = [round_[0]]
    for a in round_[1:]:
        x, z = cast(edge, [a])[0]
        corner = abs(x - CX) > OPEN_W / 2 - 42 and abs(z - CZ) > OPEN_H / 2 - 46
        if a - ang[-1] > (0.075 if corner else 0.24):
            ang.append(a)
    for x, z in section(lip, 1)[:4]:  # the lower corners of the cover must stay too, or the skin cuts across the rim
        a = math.atan2(z - CZ, x - CX)
        if min(abs(a - b) for b in ang) > 0.03:
            ang.append(a)
    for x in (-206, 180):  # so must the two diagonal creases of the mask
        a = math.atan2(196 - CZ, x - CX)
        ang = [b for b in ang if abs(a - b) > 0.05] + [a]
    ang.sort()
    lips = [geo.Vector((x, slope(z) + 1.4, z)) for x, z in cast(section(lip, 3), ang)]
    walls = dish(ang, 2)
    rings = [lips, *walls, *([geo.Vector((x, y, z)) for x, z in cast(opening(1), ang)] for y in (FLOOR + 1, FLOOR + 24))]
    bowl = geo.loft("f", rings, c, cap0=False, cap1=False)
    if sum(p.normal.y * p.area for p in bowl.data.polygons) > 0:  # an open skin may face backwards, and the bake would then start inside the cover
        bowl.data.flip_normals()
    w, h, y0, y1, z0 = CHASSIS
    out = [shell, back, bowl, bare(geo.box("f", (w, y1 - FAR_BACK, h), (0, (FAR_BACK + y1) / 2, z0), c, 0), (0, -1, 0), (0, 0, -1)),
           bare(geo.box("f", (455, 519, 20), (0, 269.5, 133.4), c, 0), (0, 0, 1), (0, 0, -1))]  # fmt: skip
    fan = ((U(967) + U(1527)) / 2, V(652))
    out.append(turned("f", ((43, RY + 5), (32, RY + 19)), fan, c, n=12))
    bx, bt, bw, bh, bd = BOX
    out.append(bare(geo.box("f", (bw, bd, bh), (bx, RY + bd / 2, bt - bh), c, 0), (0, -1, 0)))
    out.append(bare(geo.box("f", (2 * PEN_R, 2 * PEN_R, 139), (PX + PEN[0], PEN_Y, PZ - 175), c, 0), (0, 1, 0)))
    return out
