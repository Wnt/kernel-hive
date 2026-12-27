"""Dell Dimension XPS T500: front bezel, removable cover and fixed shell. Local frame: x 0 the middle
of the bezel, y 0 its foremost point, z 0 the desk. The rear panel is in xpst_rear.py,
the foot and the underside in xpst_base.py.

Every place on the front was solved from six photos at once (xpst.sources.md): FZ turns the measured
"millimetres below the bezel's top edge" into heights.
"""

import math
import sys

import commodore as cbm
import geo
import ports
from commodore import rounded

from machines import xpst_art as print_art
from machines import xpst_base as base
from machines import xpst_live as live

# Only the versions that open are hollow. In the closed one no eye reaches the inner walls, but seen edge-on, close
# behind the skin, they came through it on screen as short black dashes.
HOLLOW = "--case" in sys.argv or "--open" in sys.argv

TOP, FOOT = 433.0, 24.0  # bezel
BW, R = 81.0, 469.0  # half width; plan radius of the bowed front
BACK = 30.0  # rear plane of the bezel
D, SHEET = 444.5, 430.0  # rear edge of the shell; face of the steel rear panel
SL, SR = -64.7, 63.5  # seams along the top
SIDE_L, SIDE_R = -82.0, 91.0
WALL = 27.4  # the raised panel's right wall
RD = 16.0  # depth of the recess round the raised panel
BAY = (-74.8, 74.0, 418.0, 332.4)  # 5.25 in opening: x0, x1, top, bottom
STEP_X, BAY2 = 28.0, 278.7
SLOT = (-65.3, 19.2, TOP - 185.5, TOP - 180.1)  # diskette slot behind its mouth: x0, x1, bottom, top
FLAP_HINGE = (-23.0, 9.2, SLOT[3])  # upper edge of the flap, at its back


def rooms():
    """Cutters of the rooms for the tray and the diskette. The closed model is solid behind its skin, so whatever stands
    there has to be opened; the hollow versions need none of it."""
    if HOLLOW:
        return []
    x0, x1, z0, z1 = SLOT
    return [
        geo.box("c", (142, 172, 26.4), (-0.8, 12.5 + 86, BAY[2] - 26.6), None, 0),
        geo.box("c", (x1 - x0 + 5, 60, z1 - z0 + 5), ((x0 + x1) / 2, 14.5 + 30, z0 - 2.5), None, 0),
    ]


def fz(d):
    return TOP - d


def yf(x):
    return R - math.sqrt(R * R - x * x)


def bowed(x0, x1, n=10):
    return [x0 + (x1 - x0) * i / n for i in range(n + 1)]


def recess(n=9):
    """Cutter of the sunken L right of and below the raised panel: two sloping faces that meet in a diagonal."""
    bm = geo.bmesh.new()
    z1, z0, zt = fz(364.5), FOOT + 1.2, fz(230.3)
    xl, xr = -77.6, 79.4

    def v(x, y, z):
        return bm.verts.new((x, y, z))

    top = [v(x, yf(x) + RD, z1) for x in bowed(xl, WALL, n)]
    low = [v(x, yf(x) + 0.1, z0) for x in bowed(xl, xr, n)]
    right = [v(xr, yf(xr) + 0.1, zt), low[-1]]
    inner = [v(WALL, yf(WALL) + RD, zt), top[-1]]
    fronts = {}

    def fr(p):
        if p not in fronts:
            fronts[p] = v(p.co.x, -6, p.co.z)
        return fronts[p]

    for i in range(n):
        bm.faces.new((top[i], top[i + 1], low[i + 1], low[i]))
    bm.faces.new((inner[0], right[0], right[1], inner[1]))
    ring = [*low, right[0], inner[0], *reversed(top)]
    for i, p in enumerate(ring):
        q = ring[(i + 1) % len(ring)]
        bm.faces.new((p, q, fr(q), fr(p)))
    bm.faces.new([fr(p) for p in ring])
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    return geo._link("cut", bm, None)


def cone(x, z, r0, r1, depth, y=None):
    y = yf(x) if y is None else y
    n = 40 if r0 > 10 else 28 if r0 > 5 else 16
    return geo.loft(
        "c",
        [geo.xz(ports.circle(q, n, x, z), yy) for q, yy in ((r0 + 0.25, y - 0.6), (r0, y), (r1, y + depth), (r1, 16))],
        None,
    )


def floppy_cutter():
    """Slot mouth with the finger scallops above and below, narrowing to the slot six millimetres in."""
    zc, xc, h = fz(182.8), -22.8, 18.0
    a = [i / 8 for i in range(9)]

    def loop(hw, hh, up, down, y, x0, x1):
        arc = [1 - 0.985 * (2 * t - 1) ** 2 for t in a]
        p = [
            (x0, zc - hh),
            *[(xc - hw + 2 * hw * t, zc - hh - down * q) for t, q in zip(a, arc, strict=True)],
            (x1, zc - hh),
        ]
        p += [
            (x1, zc + hh),
            *[(xc + hw - 2 * hw * t, zc + hh + up * q) for t, q in zip(a, arc, strict=True)],
            (x0, zc + hh),
        ]
        return [geo.Vector((x, min(yf(x) + y, 7.0) if y < 5 else y, z)) for x, z in p]

    return geo.loft("c", [loop(h, 5.0, 4.8, 8.2, -0.8, -71.4, 24.9), loop(h, 4.8, 4.6, 7.8, 0.0, -71.0, 24.5), loop(h, 3.6, 1.6, 2.4, 3.4, -67.5, 21.0),
                          loop(h, 2.7, 0.0, 0.0, 7.6, -65.3, 19.2), loop(h, 2.7, 0.0, 0.0, 16, -65.3, 19.2)], None)  # fmt: skip


def bezel(m, arts):
    mat = m["beige"]
    xs = bowed(-BW, BW, 18)
    plan = [(x, yf(x)) for x in xs] + [(BW, BACK), (-BW, BACK)]
    ob = geo.prism("bezel", plan, "z", FOOT, TOP, mat, 1.8, 3)
    # hollow from behind, except where the recess comes in
    cav = [(-77.5, 80.5), (WALL - 4, 80.5), (WALL - 4, fz(224)), (77.5, fz(224)), (77.5, TOP - 5), (-77.5, TOP - 5)]
    if HOLLOW:
        geo.cut(ob, [geo.prism("c", cav, "y", 10.5, BACK + 2, None)], mat)
    geo.cut(ob, base.intakes(yf), m["dark"])
    x0, x1, z1, z0 = BAY
    open_ = [(x0, BAY2), (STEP_X, BAY2), (STEP_X, z0), (x1, z0), (x1, z1), (x0, z1)]
    geo.cut(ob, [geo.prism("c", ports.rounded(open_, 0.8, 1), "y", -4, 14, None), recess(), floppy_cutter()], mat)
    # vent slots in the wall of the raised panel, their ends cut on a slant
    vents = []
    for i in range(7):
        zc, y = fz(240.5 + 18.6 * i), yf(WALL)
        vents.append(
            geo.prism(
                "c",
                [(y + 5.2, zc - 8.4), (y + 13.6, zc - 6.2), (y + 13.6, zc + 7.8), (y + 5.2, zc + 5.6)],
                "x",
                20,
                WALL + 1.5,
                None,
            )
        )
    geo.cut(ob, vents, m["void"])
    ex, ez = 5.4, fz(194.6)
    lens = [
        (ex + 5.35 * math.copysign(abs(math.cos(t)) ** 0.8, math.cos(t)), ez + 2.8 * math.sin(t))
        for t in [2 * math.pi * i / 24 for i in range(24)]
    ]
    holes = [cone(-24.5, fz(229.4), 11.8, 8.3, 3.2), cone(-25.4, fz(267.3), 7.8, 5.0, 2.6), cone(-51.3, fz(194), 2.8, 1.15, 1.5),
             cone(-25.3, fz(250.6), 3.0, 1.2, 1.5), geo.prism("c", lens, "y", -4, 14 if HOLLOW else 15, None)]  # fmt: skip
    geo.cut(ob, holes, mat)
    if not HOLLOW:
        geo.cut(ob, rooms(), m["void"])
    geo.shade(ob, math.radians(24))
    return [ob, *fillers(m), *buttons(m, arts, lens), *badge(m, arts)]


def panel(name, x0, x1, z0, z1, mat, inset=0.9):
    """Blank cover following the bow of the front."""
    pts = [(x, yf(x) + inset) for x in bowed(x0, x1, 8)] + [(x1, 13), (x0, 13)]
    return geo.prism(name, pts, "z", z0, z1, mat, 0.6, 2)


def fillers(m):
    g = 0.5
    x0, x1, _z1, z0 = BAY
    s = fz(127.3)
    out = [panel("blank5", x0 + g, x1 - g, z0 + g, fz(57.8) - g, m["beige"]), panel("blank3", x0 + g, STEP_X - g, s + g, z0 - g, m["beige"]),
           panel("blank3", x0 + g, STEP_X - g, BAY2 + g, s - g, m["beige"])]  # fmt: skip
    # nothing but dark behind the joints
    if not HOLLOW:
        behind = geo.box("shadow", (x1 - x0, 0.6, 85), (0, 13.2, z0 + 0.3), m["void"], 0)
        geo.cut(behind, rooms()[:1], m["void"])
        return [
            *out,
            behind,
            geo.box("shadow", (STEP_X - x0, 0.6, z0 - BAY2), ((x0 + STEP_X) / 2, 13.2, BAY2 + 0.2), m["void"], 0),
        ]
    out.append(geo.box("fill_shadow", (x1 - x0 + 2, 1, 139), (0, 14.5, BAY2 - 0.5), m["void"], 0))
    out.append(geo.box("fill_shadow", (98, 1, 150), (-26.5, 14.6, 81), m["void"], 0))
    out.append(geo.box("fill_shadow", (0.4, 4.0, 150), (WALL - 4.4, 12.6, 80.6), m["void"], 0))
    return out


def disc(m, x, z, r, y0, key="beige", dome=0.9, n=24):
    y = yf(x) + y0
    prof = ((r, y + 9), (r, y + 0.7), (r - 0.3, y + 0.2), (r - 0.9, y), (r * 0.55, y - dome * 0.7), (r * 0.2, y - dome))
    ob = geo.loft("button", [geo.xz(ports.circle(q, n, x, z), yy) for q, yy in prof], m[key], False, True)
    geo.shade(ob, math.radians(40))
    return ob


def buttons(m, arts, lens):
    out = []
    x, z, rt, up = -24.5, fz(229.4), (1, 0, 0), (0, 0, 1)
    out.append(disc(m, x, z, 7.75, 0.9, n=36))
    y = yf(x) - 0.13
    out.append(geo.decal("d_parc", 16, 16, (x, y, z), rt, up, m["decal"], arts["parc"][0]))
    out += live.tag("lamp_power", geo.box("bar", (1.8, 0.5, 7.6), (x, y + 0.14, z - 3.4), m["baroff"], 0.2, 1))
    out.append(geo.cylinder("gap", 8.6, yf(x) + 3.6, yf(x) + 4.2, "y", m["void"], (x, z), 40))
    x, z = -25.4, fz(267.3)
    out.append(geo.cylinder("gap", 5.3, yf(x) + 2.9, yf(x) + 3.5, "y", m["void"], (x, z), 20))
    out.append(disc(m, x, z, 4.45, 0.4, dome=0.7))
    out.append(geo.decal("d_reset", 9, 9, (x, yf(x) - 0.38, z), rt, up, m["decal"], arts["reset"][0]))
    cx, cz = 5.4, fz(194.6)

    def lp(k, y):
        return [geo.Vector((cx + (a - cx) * k, y, cz + (b - cz) * k)) for a, b in lens]

    e = geo.loft("eject", [lp(0.93, 12), lp(0.93, -1.2), lp(0.86, -2.2), lp(0.6, -3.0)], m["beige"], False, True)
    geo.shade(e, math.radians(40))
    out += live.tag("button_fd0", e)
    for x, z, name in ((-51.3, fz(194), "lamp_fd0"), (-25.3, fz(250.6), "lamp_hd")):
        out += live.tag(name, geo.cylinder("lamp", 1.2, yf(x) + 2.4, yf(x) + 4, "y", m["dark"], (x, z), 12))
    out.append(geo.decal("d_disk", 4.6, 5.6, (-13.3, yf(13.3) - 0.05, fz(251)), rt, up, m["decal"], arts["disk"][0]))
    return out


def badge(m, arts):
    """Raised Dell letters with bright sides, the silver name plate and the three stickers."""
    w, x0, zt = 32.0, -26.5 - 16.0, fz(314) + 4.3
    k = w / 1000
    out = []
    for name, pts in (("D", print_art.D_OUT), ("E", print_art.E_OUT), ("L", print_art.L1), ("L", print_art.L2)):
        o = [(x0 + a * k, zt - b * k) for a, b in pts]
        y = yf(x0 + sum(p[0] for p in pts) / len(pts) * k)
        lp = [[geo.Vector((x, yy, z)) for x, z in q] for q, yy in ((o, y + 0.5), (o, y - 1.0), (inset(o, 0.4), y - 1.7))]
        if name != "D":
            out.append(geo.loft("letter", lp, m["silver"], False, True))
            face = [
                geo.Vector((x, y - 1.73, z)) for x, z in inset([(x0 + a * k, zt - b * k) for a, b in reach(pts)], 0.42)
            ]
            out.append(geo.face("letterf", face, (0, -1, 0), m["blue"]))
            continue
        i = [(x0 + a * k, zt - b * k) for a, b in print_art.D_IN]
        d = geo.loft("letter", lp, m["silver"], True, True)
        eye = [[geo.Vector((x, yy, z)) for x, z in q] for q, yy in ((i, y + 3), (i, y - 1.0), (inset(i, -0.42), y - 1.75), (inset(i, -0.42), y - 3))]
        geo.cut(d, [geo.loft("c", eye, None)], m["silver"])
        out.append(d)
        f = geo.prism("letterf", inset(o, 0.42), "y", y - 1.73, y - 1.6, m["blue"])
        geo.cut(f, [geo.prism("c", inset(i, -0.46), "y", y - 3, y + 3, None)], m["blue"])
        out.append(f)
    cz, rt, up = fz(327.2), (1, 0, 0), (0, 0, 1)

    def bent(name, w, h, xc, zc, lift):
        q = 8

        def at(u, v):
            x = xc + u * w
            return geo.Vector((x, yf(x) - lift, zc + v * h))

        ob = geo.wrap_decal("p_" + name, at, m["plate"], arts[name][0], q, 1)
        return ob

    # the plate lies in a shallow seat, whose edge shows as a thin dark joint
    row = [(x, yf(x) - 0.06) for x in (-26.4 + 16.45 * (i / 4 - 1) for i in range(9))]
    out.append(geo.prism("seat", [*row, (row[-1][0], row[-1][1] + 1), (row[0][0], row[0][1] + 1)], "z", cz - 5.85, cz + 5.85, m["groove"]))
    out.append(bent("badge", 32.4, 11.2, -26.4, cz, 0.12))
    out.append(bent("intel", 19, 25.4, -62.3, fz(348.6), 0.1))
    out.append(bent("windows", 19, 25.4, 10.6, fz(349.6), 0.1))
    # the round one: a fan cut to a circle
    xc, zc, rr = -26.6, fz(349.4), 12.4
    ob = rounded(m, arts, "europe", 2 * rr, 2 * rr, rr - 0.05, (xc, 0, zc), rt, up)
    for v in ob.data.vertices:
        v.co.y = yf(v.co.x) - 0.16
    out.append(ob)
    return out


def reach(pts):
    """The face of the E runs on into its neighbours, whose bright edges would else cut it off."""
    return [(a - 14 if a < 263 else a + 14 if a > 611 else a, b) for a, b in pts] if pts is print_art.E_OUT else pts


def inset(pts, d):
    """The outline moved inwards by d, for either winding."""
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True))
    s, out, n = (1 if area > 0 else -1), [], len(pts)
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        u = geo.Vector((p[0] - a[0], p[1] - a[1])).normalized()
        v = geo.Vector((b[0] - p[0], b[1] - p[1])).normalized()
        n1, n2 = geo.Vector((-u.y, u.x)), geo.Vector((-v.y, v.x))
        q = (n1 + n2) / max(0.35, 1 + n1.dot(n2))
        out.append((p[0] + s * d * q.x, p[1] + s * d * q.y))
    return out


def drives(m, arts):
    """DVD-ROM drive of the period in the top bay, and the floppy drive behind the slot."""
    out, rt, up = [], (1, 0, 0), (0, 0, 1)
    x0, x1, z1, _ = BAY
    z0, xm = fz(57.8) + 0.5, (x0 + x1) / 2
    y = 2.6
    mat = m["drive"]
    face = geo.box("dvd", (x1 - x0 - 1.4, 26, z1 - z0 - 1.2), (xm, y + 14.6, z0 + 0.4), mat, 0.5, 1)
    front = geo.box("dvd", (135, 6, 39.6), (xm - 0.4, y + 3, z0 + 1.6), mat, 0.7, 2)
    zt = z1 - 4.8  # top of the tray
    geo.cut(
        front, [geo.prism("c", geo.rrect(134.2, 20.2, 1.0, 2, xm - 0.4, zt - 10.1), "y", y - 2, y + 5, None)], m["void"]
    )
    jx, zl = xm - 57, z1 - 32.4
    wx = xm - 35
    geo.cut(front, [geo.prism("c", ports.circle(3.5, 20, jx, zl), "y", y - 2, y + 5, None), geo.prism("c", geo.rrect(16.4, 4.6, 0.6, 1, wx, zl - 0.6), "y", y - 2, y + 5, None),
                    geo.prism("c", geo.rrect(17.8, 6.8, 0.5, 1, xm + 50.4, zl), "y", y - 2, y + 5, None)], m["void"])  # fmt: skip
    door = geo.box("tray", (132.8, 6, 18.8), (xm - 0.4, y + 2.4, zt - 19.5), mat, 0.8, 2)
    cbm.paint(door, m["doorback"], lambda f: f.normal.y > 0.9)
    out += [face, front, *live.tag("tray_cd", door)]
    if not HOLLOW:  # the opening goes right through, with the tray and its closed box behind it
        opening = geo.rrect(134.2, 20.2, 1.0, 2, xm - 0.4, zt - 10.1)
        press = geo.rrect(17.8, 6.8, 0.5, 1, xm + 50.4, zl)  # room behind the eject button
        for ob in (face, front):
            geo.cut(
                ob,
                [geo.prism("c", opening, "y", y - 2, y + 40, None), geo.prism("c", press, "y", y - 2, y + 7.5, None)],
                m["void"],
            )
        moving, still = live.tray(m, y + 5.4, zt - 20.2)
        # the tray's dark underside, seen through its slot
        moving.append(geo.box("fill_tray", (44, 104, 0.8), (0, y + 97, zt - 18.6), m["well"], 0))
        for ob in (*moving, *still):
            geo.move(ob, (xm - 0.4, 0, 0))
        out += [*still, *live.tag("tray_cd", *moving)]
    out += live.tag("button_cd", geo.box("ejectd", (16.9, 6, 5.9), (xm + 50.4, y + 2.3, zl - 2.95), mat, 0.7, 2))
    n = 34
    rim = [[geo.Vector((wx + (q - 0.35 * (i % 2)) * math.cos(2 * math.pi * i / n), y + 6.2 + (q - 0.35 * (i % 2)) * math.sin(2 * math.pi * i / n), zl - 0.6 + dz)) for i in range(n)]
           for q, dz in ((8.6, -1.9), (8.9, -1.5), (8.9, 1.5), (8.6, 1.9))]  # fmt: skip
    out.append(geo.loft("volume", rim, m["wheel"]))
    ring = [
        (ports.circle(3.45, 20), y - 0.35),
        (ports.circle(2.3, 20), y - 0.35),
        (ports.circle(1.8, 20), y + 0.2),
        (ports.circle(1.8, 20), y + 4),
    ]
    out.append(ports.turned("jackd", ring, m["black"], jx, zl))
    out.append(geo.cylinder("jackv", 1.85, y - 0.12, y + 0.4, "y", m["void"], (jx, zl), 12))
    out += live.tag("lamp_cd", geo.box("busy", (4.4, 0.6, 2.7), (xm + 31.5, y - 0.02, zl - 1.4), m["ledoff"], 0.2, 1))
    out.append(geo.cylinder("pinhole", 0.6, y - 0.03, y + 0.4, "y", m["void"], (xm + 64.2, zl + 3.4), 10))
    f = y - 0.06
    for name, x, z, h in (
        ("disc", xm - 55, zt - 9.4, 8.6),
        ("dvd", xm + 2, zt - 11, 10.4),
        ("phones", jx, zl + 5.6, 3.6),
        ("wedge", wx, zl + 4.2, 2.2),
        ("eject", xm + 50.4, zl + 4.9, 2.1),
    ):
        r, asp = arts[name]
        d = -0.66 if name in ("disc", "dvd") else 0.0
        ob = geo.decal("d_" + name, h * asp, h, (x, f + d, z), rt, up, m["decal"], r)
        out += live.tag("tray_cd", ob) if name in ("disc", "dvd") else [ob]
    # floppy: black mouth, pale flap with its two lower corners cut away
    zc, y = fz(182.8), 8.4
    fdd = geo.box("fdd", (101, 20, 25), (-22.9, y + 13, zc - 13), m["dark"], 0.4, 1)
    out.append(fdd)
    if not HOLLOW:  # room for a diskette
        x0, x1, z0, z1 = SLOT
        holes = [
            geo.box("c", (x1 - x0, 40, z1 - z0), ((x0 + x1) / 2, y + 13, z0), None, 0),
            geo.box("c", (12, 8, 6.4), (5.4, 11, fz(194.6) - 3.2), None, 0),
        ]
        geo.cut(fdd, holes, m["void"])
        out += live.slot(m, x0, x1, z0, z1, 30.0, 72.0)
    flap = [
        (-63.6, zc - 1.1),
        (-49, zc - 1.1),
        (-47.6, zc - 2.5),
        (1.5, zc - 2.5),
        (3, zc - 1.1),
        (17.6, zc - 1.1),
        (17.6, zc + 2.7),
        (-63.6, zc + 2.7),
    ]
    ob = geo.prism("flap", flap, "y", y - 0.4, FLAP_HINGE[1], mat, 0.2, 1)
    cbm.paint(ob, m["doorback"], lambda f: f.normal.y > 0.9)
    out += live.tag("flap_fd0", ob)
    return out


# --- shell -----------------------------------------------------------------


def outline(k=0.0):
    """Section of the shell, seen from the front; the fixed right side stands proud and starts lower."""
    z0 = 27.0
    return [
        (SIDE_L + k, z0 + k),
        (SIDE_R - k, z0 + k),
        (SIDE_R - k, TOP - 13 - k),
        (82 - k, TOP - 13 - k),
        (82 - k, TOP - k),
        (SIDE_L + k, TOP - k),
    ]


def lip_opening():
    """What the lips leave open at the rear, as measured from behind (u to the right, z up)."""
    left = [
        (-11, 2),
        (-11, 112),
        (-14.5, 113.5),
        (-18.4, 117),
        (-18.8, 122),
        (-18.4, 127),
        (-14.5, 130.5),
        (-10, 132),
        (-9.5, 145),
        (-7.6, 300),
        (-5.6, 336),
        (-8, 344),
        (-12, 352),
        (-13.4, 362),
        (-13.6, 396),
    ]
    right = [(134.5, 396)]
    right += [
        (87.4 + 49.5 * math.cos(math.radians(a)), 357 + 49.5 * math.sin(math.radians(a)))
        for a in (20, 5, -10, -25, -38, -48)
    ]
    right += [(114.5, 311), (112, 306), (112, 294.5)]
    right += [
        (83.8 + 47.5 * math.cos(math.radians(a)), 254 + 47.5 * math.sin(math.radians(a)))
        for a in (46, 32, 16, 0, -16, -32, -48, -62)
    ]
    right += [(104.5, 206), (103.4, 150), (104, 60), (106, 2)]
    pts = [(64 - u, z + 27) for u, z in [*left, *right]]
    return ports.rounded(pts, 2.5, 2)


def shell(m):
    """(removable cover, fixed parts): one moulding cut along its seams."""
    mat = m["beige"]
    r = [(outline()[i], q) for i, q in enumerate((2.0, 2.0, 5.0, 1.0, 3.5, 3.5))]
    pts = round_each([p for p, _ in r], [q for _, q in r], 4)
    y0 = BACK + 0.6
    ob = geo.prism("shell", pts, "y", y0, D, mat, 1.0, 2)
    geo.cut(ob, [geo.prism("c", lip_opening(), "y", SHEET - 3, D + 3, None)], mat)
    if HOLLOW:
        geo.cut(ob, [geo.prism("c", outline(2.6), "y", y0 - 2, SHEET - 1.4, None)], mat)
    else:  # only the dark room behind the holes of the rear sheet
        geo.cut(ob, [geo.prism("c", inset(lip_opening(), 0.6), "y", 396, SHEET - 1.4, None)], m["void"])
    geo.cut(ob, base.grille(), m["void"])
    if not HOLLOW:
        geo.cut(ob, rooms(), m["void"])
    if not HOLLOW:  # step between the strip behind the bezel and the lip of the proud side
        geo.cut(ob, [geo.box("c", (3.6, 9, TOP - 45), (86.2, 27.7, 29.5), None, 0)], mat)
    # ring mark in the middle of either side
    yc, zc = (y0 + D) / 2, 237.0
    for x, s in ((SIDE_L, 1), (SIDE_R, -1)):
        n = 40
        rings = [
            [
                geo.Vector((x + s * d, yc + q * math.cos(2 * math.pi * i / n), zc + q * math.sin(2 * math.pi * i / n)))
                for i in range(n)
            ]
            for q, d in ((15.3, -1), (15.3, 0.7), (14.2, 0.7), (14.2, -1))
        ]
        geo.cut(ob, [geo.loft("c", rings, None, closed=True)], mat)
    # finger slot in the cover's lip
    kx, kz = 64 - 137.4, 312.4 + 27
    geo.cut(ob, [geo.prism("c", geo.rrect(6.4, 20, 3.1, 4, kx, kz), "y", D - 9, D + 3, None)], m["void"])
    g = 0.3
    # what comes off: the side, the strip of the top left of the seam, and the whole lip at the rear
    low = [(-200, -20), (SL, -20), (SL, 428.4), (-39, 428.4), (-39, 500), (-200, 500)]
    high = [(-200, -20), (SL, -20), (SL, 428.4), (SL, 460), (SL, 500), (-200, 500)]
    cover_zone = geo.loft("s", [geo.xy(low, -10), geo.xy(low, 422), geo.xy(high, 422), geo.xy(high, 600)], None)
    fixed, cover = geo.part(ob, cover_zone, mat)
    seam = [
        geo.box("s", (g * 2, 420, 30), (SR, y0 + 200, TOP - 9), None, 0),
        geo.box("s", (0.7, 420, 30), (SL - 0.1, y0 + 200, TOP - 9), None, 0),
    ]
    edge = mat if HOLLOW else m["void"]
    geo.cut(fixed, seam, edge)
    releases(cover, m)
    for o in (fixed, cover):
        geo.shade(o, math.radians(28))
    # raised step along the rear of the top
    hump = geo.hull("hump", [(-33, 408, TOP - 1), (SR - 2, 408, TOP - 1), (SR - 2, D - 0.6, TOP - 1), (-33, D - 0.6, TOP - 1)],
                    [(-31, 414, 436.9), (SR - 4, 414, 436.9), (SR - 4, D - 1.4, 436.9), (-31, D - 1.4, 436.9)], mat, 0.8, 2)  # fmt: skip
    geo.cut(cover, [geo.box("s", (0.6, 420, 30), (SL, y0 + 200, TOP - 9), None, 0)], edge)
    # joint across the strip: laid on, as a cut there split the rounded edge into slivers
    joint = geo.box("joint", (13.4, 0.7, 0.4), (SL - 7.0, 318, TOP - 0.37), m["void"], 0)
    return [cover, joint], [fixed, hump, *(strip(m) if HOLLOW else [])]


def round_each(poly, radii, seg):
    out = []
    n = len(poly)
    for i, p in enumerate(poly):
        a, b, r = geo.Vector(poly[i - 1]), geo.Vector(poly[(i + 1) % n]), radii[i]
        q = geo.Vector(p)
        s, e = q + (a - q).normalized() * r, q + (b - q).normalized() * r
        for j in range(seg + 1):
            t = j / seg
            c = (1 - t) ** 2 * s + 2 * t * (1 - t) * q + t * t * e
            out.append((c.x, c.y))
    return out


def releases(cover, m):
    """Latches at both rear corners of the cover: a seam cuts the corner free, a scoop leads the finger to it and a
    slot along the edge lets the plastic give."""
    a, b = SIDE_L - 1, SIDE_L + 1.8

    def side(pts):
        return geo.prism("c", pts, "x", a, b, None)

    for up in (False, True):

        def z(d, up=up):  # height above the lower corner, or below the upper one
            return TOP - d if up else 27 + d

        w = 1.0 if up else 1.4
        cuts = [([(D + 1, z(17)), (432.4, z(17)), (432.4, z(9)), (432.4 + w, z(9)), (432.4 + w, z(17 - w)), (D + 1, z(17 - w))], "groove"),
                ([(434.2, z(9.6)), (431, z(5.6)), (435.4, z(-1)), (441.6, z(-1)), (439.6, z(4))], "beige"),
                ([(431.6, z(-1)), (431.6, z(4.4)), (424, z(2.4)), (414, z(0.8)), (404, z(0.1)), (404, z(-1))], "beige")]  # fmt: skip
        for pts, key in cuts:
            geo.cut(cover, [side(pts)], m[key])
        geo.cut(cover, [side(geo.rrect(27, 1.7 if up else 2.6, 0.8, 2, 417.5, z(6.2)))], m["groove"])


def strip(m):
    """Right of the bezel: a pale strip flush behind it, a step, and the floor of the gap before the proud side's lip."""
    z0, z1 = 27.6, TOP - 14.5
    out = [geo.box("strip", (5.2, 6, z1 - z0), (82.0, 34.0, z0), m["beige"], 0.6, 1)]
    out.append(geo.box("strip", (6.0, 3, z1 - z0), (86.0, 36.2, z0), m["beige"], 0))
    return out


def frame(m):
    """Bare steel box that is left when the cover is off."""
    if not HOLLOW:
        return []
    y0, y1 = BACK + 3, SHEET - 1.2
    w = y1 - y0
    out = [
        geo.box("wall", (1.2, w, 402), (80.5, (y0 + y1) / 2, 27.6), m["steel"], 0),
        geo.box("roof", (159, w, 1.2), (1, (y0 + y1) / 2, 428.4), m["steel"], 0),
    ]
    face = geo.box("fwall", (163, 1.4, 401), (-0.8, y0 + 0.7, 28), m["steel"], 0)
    x0, x1, z1, z0 = BAY
    holes = [geo.prism("c", [(x0 + 1, z0 + 1), (x1 - 1, z0 + 1), (x1 - 1, z1 - 1), (x0 + 1, z1 - 1)], "y", y0 - 3, y0 + 6, None),
             geo.prism("c", [(x0 + 1, 236), (STEP_X, 236), (STEP_X, z0 - 5), (x0 + 1, z0 - 5)], "y", y0 - 3, y0 + 6, None)]  # fmt: skip
    geo.cut(face, holes, m["steel"])
    for z in (300, 120):  # the edges the cover hooks on to
        out.append(geo.box("rail", (1.4, w - 20, 9), (-77.6, (y0 + y1) / 2, z + 119 if z > 200 else 30), m["steel"], 0))
    return [*out, face]


def far(mat, dark):
    n = 4
    plan = [(x, yf(x)) for x in bowed(-BW, BW, n)] + [(SIDE_R, 31), (SIDE_R, D), (SIDE_L, D), (SIDE_L, 31)]
    ob = geo.prism("f", plan, "z", 24, TOP, mat)
    geo.cut(ob, [recess(3)], mat)
    geo.cut(
        ob,
        [
            geo.prism(
                "c",
                [
                    (64 - u, z + 27)
                    for u, z in (
                        (-9, 3),
                        (-8, 345),
                        (-13, 355),
                        (-13, 395),
                        (134, 395),
                        (134, 330),
                        (104, 300),
                        (128, 270),
                        (128, 235),
                        (104, 200),
                        (105, 3),
                    )
                ],
                "y",
                SHEET,
                D + 5,
                None,
            )
        ],
        dark,
    )
    ends = (base.Y0, (base.Y0 + base.Y1) / 2, base.Y1)
    pts = [(base.XC + base.half(y), y) for y in ends] + [(base.XC - base.half(y), y) for y in reversed(ends)]
    return [ob, geo.prism("f", pts, "z", 0, 22, mat)]
