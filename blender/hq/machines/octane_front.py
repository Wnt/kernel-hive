"""Octane: what the door covers (drive bays, vent grid, power and reset, the door's folding arm), the light bar, the release
buttons, and the steel chassis under the plastic. Places read from DOOR, sizes in octane.sources.md."""

import math

import geo
from parts import mark

from machines import octane_case as case
from machines import octane_shape as s

INSET, ROUND, CORNER_X = 4.6, 4.0, 112.0  # what lies behind the door: how deep, its rounded edge, where its corner starts
BACK = -281.0  # the recess's rear wall
X0, X1 = -76.0, 77.0  # its sides
TOP = 385.0
FLOOR = 249.0
BAYS = ((341.4, 36.4), (295.4, 36.6))  # lower edge and height of the two openings
SWITCH = -291.0  # plate with the switches
ARM_TOP = 361.4
VENT = (-6, 7.34, 7.3, 288.5, 5.1, 5.0)  # middle, pitch across and down, height of the first row, a hole's size (RECESS)
LEDGE = 19.0  # depth of the clear bar, bare when the door is open (DOOR)


def ledge(x):
    """The clear bar is deep at the left and runs out thin at the right end (RECESS, DOOR)."""
    return LEDGE - 13.5 * s.smooth((x - 40) / 96)


def recess(m, arts):
    """The bezel's inner front, part of the same moulding: frame, closed recess, frames of the two drive bays, vents."""
    t = m["teal"]
    f = s.inner
    out = []
    # band over the opening, with the roof's front strip behind the door's own
    xs = case.lerp(s.STEP - 0.5, CORNER_X, 13)  # as far as the rounded corner, whose section it shares there
    level = [s.roof(x, -290, False) - INSET for x in xs]
    band = [[(x, f(x, z), z) for x in xs] for z in (TOP, 388, 391)] + [[(x, f(x, z - ROUND), z - ROUND) for x, z in zip(xs, level, strict=True)]]
    roof = [band[-1]]
    for a in (0.5, 1.05, math.pi / 2):
        roof.append([(x, p[1] + ROUND * (1 - math.cos(a)), z - ROUND * (1 - math.sin(a))) for x, z, p in zip(xs, level, band[-1], strict=True)])
    first = roof[-1]
    for q in (0.4, 1.0):
        ys = [p[1] + (s.door_back(max(x, s.STEP)) + 9 - p[1]) * q for x, p in zip(xs, first, strict=True)]
        roof.append([(x, y, s.roof(x, y, False) - INSET + (1.5 * q if x < 100 else 0)) for x, y in zip(xs, ys, strict=True)])
    band = case.skin("bezel_band", [band, roof], t, 2.5, 40, (0, -1, 0))
    out.append(geo.box("bezel_strip_stop", (9, 24, 10), (s.STEP + 0.5, -276, 385), t, 0))  # closes the joint to the left strip
    geo.cut(band, [geo.box("s", (19.4, 40, 8.0), (32.5, -306, 390.0), None, 0.8, 1)], m["tealin"])
    out.append(band)
    out.append(geo.box("bezel_lock_pocket", (24, 1, 12), (32.5, -292, 388), m["black"], 0))
    side = [[(x, f(x, z) + 0.15, z) for x in (s.STEP + 1.2, -84, X0 + 0.2)] for z in (374, 380, TOP + 1)]
    out.append(case.skin("bezel_band", [side], t, 0, 32, (0, -1, 0)))
    # right of the opening: the front comes down to the arm's slot, the switches lie deeper
    low = case.lerp(ARM_TOP, TOP, 3)
    out.append(case.skin("bezel_brow", [[[(x, f(x, z), z) for x in (X1, 90, 104, CORNER_X)] for z in low], [[(x, f(x, ARM_TOP) + d, ARM_TOP) for x in (X1, 90, 104, 118.5)] for d in (0, 14)]], t, 0, 32, (0, -1, 0)))
    zj = case.lerp(s.BAR + 4, ARM_TOP, 5)
    g = [[(x, f(x, z), z) for x in (118.5, 126, 130.9)] + [(130.9 + ROUND * math.sin(a), f(130.9, z) + ROUND * (1 - math.cos(a)), z) for a in (0.5, 1.05, 1.57)] + [(134.9, s.side_seam(z) - 2, z)] for z in zj]
    out.append(case.skin("bezel_jamb", [g, [[(118.5, SWITCH + 3, z) for z in zj], [(118.5, f(118.5, z), z) for z in zj]]], t, 0, 32, (0.4, -1, 0)))
    out.append(corner(t))
    # walls of the opening
    edge = case.lerp(X0, X1, 8)
    out.append(case.skin("bezel_soffit", [[[(x, f(x, TOP), TOP) for x in edge], [(x, BACK, TOP) for x in edge]]], t, 0, 32, (0, 0, -1)))
    zz = case.lerp(FLOOR - 6, TOP, 6)
    out.append(case.skin("bezel_wall", [[[(X0, s.strip(X0, z), z) for z in zz], [(X0, BACK, z) for z in zz]]], t, 0, 32, (1, 0, 0)))
    zu = sorted({*zz, ARM_TOP, ARM_TOP + 0.1})
    out.append(case.skin("bezel_wall", [[[(X1, f(X1, z) if z > ARM_TOP else -299, z) for z in zu], [(X1, BACK, z) for z in zu]]], t, 0, 32, (-1, 0, 0)))
    # the ledge behind the light bar
    lx = [s.STEP + 0.6, *case.lerp(X0, 44, 6), 60, X1 - 0.1, X1 + 0.1, 100, 118, 133]
    rows = [[(x, s.main(x, s.BAR) + ledge(x) + d, z) for x in lx] for d, z in ((-1, s.BAR + 0.6), (1, s.BAR + 4.0))]
    rows += [[(x, (BACK if x > X0 - 1 else s.strip(x, 250) + 0.5) + (0 if x < X1 else -8), FLOOR - 2.5 + (3.5 if x > 50 else 0)) for x in lx]]
    out.append(case.skin("bezel_ledge", [rows], t, 0, 32, (0, -0.3, 1)))
    # rear wall: one sheet with the two bays and the grid; round the bays a raised frame, 4 mm wide at the sides
    wall = geo.box("bezel_back", (X1 - X0 + 2, 2.6, TOP - FLOOR + 8), ((X0 + X1) / 2, BACK + 1.3, FLOOR - 7), t, 0)
    a, b = [[(x, y, z) for x, z in ((-58.6 + i, 292.6 + i), (46.6 - i, 292.6 + i), (46.6 - i, TOP - 0.2), (-58.6 + i, TOP - 0.2))] for y, i in ((BACK + 0.2, 0), (BACK - 3.4, 1.6))]
    frame = geo.hull("bezel_bay_frame", a, b, t, 0)
    bays = [((-6, BACK + 1, z), (98.4, 14, h)) for z, h in BAYS]
    geo.cut(frame, [geo.box("s", size, at, None, 0) for at, size in bays], t)
    cuts = [geo.box("s", size, at, None, 0) for at, size in bays]
    lips = []  # each hole has a slanting lip under it
    for r in range(6):
        for c in range(14):
            if r == 5 and c > 12:
                continue
            x, z = VENT[0] + VENT[1] * (c - 6.5), VENT[3] - VENT[2] * r - VENT[5] / 2
            cuts.append(geo.box("s", (VENT[4], 9, VENT[5]), (x, BACK + 1, z), None, 0))
            a, b, e = [[(x + q * w, y, zz) for q in (-1, 1)] for w, y, zz in ((VENT[4] / 2, BACK + 0.4, z), (3.5, BACK - 1.1, z - 1.6), (3.5, BACK, z - 1.9))]
            lips.append(geo.face("bezel_lip", [a[0], a[1], b[1], b[0]], (0, -1, 1), t))
            lips.append(geo.face("bezel_lip", [b[0], b[1], e[1], e[0]], (0, -1, -1), t))
            lips += [geo.face("bezel_lip", [a[q], b[q], e[q]], (2 * q - 1, -0.3, 0), t) for q in (0, 1)]
    geo.cut(wall, cuts, m["tealin"])
    out += [wall, frame]
    out.append(geo.join(lips, "bezel_lip"))
    out.append(geo.box("bezel_shade", (114, 1, 47), (-6, BACK + 8, 242), m["black"], 0))  # it is black behind every opening
    out.append(geo.box("fill_vent", (112, 1, 97), (-6, BACK + 9, 289), m["black"], 0))
    return out


def corner(mat):
    """The upper right corner behind the door: closed and rounded like the door's own, 4.6 mm inside it (DOOR)."""
    inset = INSET
    back = [*[-242.0] * 4, -243.0, -244.5, -246.5, -249.0, -252.0, -252.0, -252.0]  # under the roof as far as the first slot
    turn = [math.pi / 2 - s.SLOPE, 1.12, 0.84, 0.58, 0.34, 0.15, 0.0]

    def rim(y):
        zr = s.roof(s.EDGE, y)
        cz, r = zr - s.R * math.cos(s.SLOPE), s.R - inset
        top = [(x, s.roof(x, y) - inset) for x in (112, 119)]
        return [*top, *((s.W - s.R + r * math.cos(t), cz + r * math.sin(t)) for t in turn), (s.W - inset, 368), (s.W - inset, ARM_TOP)]

    def shrunk(d):  # the outline of the front, d mm inside the rim
        return [(max(CORNER_X, x - d * u), z - d * v) for (x, z), (u, v) in zip(rim(-290), ways, strict=True)]

    ways = [(0, 1), (0, 1), *((math.cos(t), math.sin(t)) for t in turn), (1, 0), (1, 0)]
    # the face is a fan from the point where brow, jamb and corner meet, so that no two of them lie on each other
    rows = [[(x, s.inner(x, z), z) for x, z in ((CORNER_X + (x - CORNER_X) * k, ARM_TOP + (z - ARM_TOP) * k) for x, z in shrunk(ROUND))] for k in (0.02, 0.35, 0.7)]
    core = [(x + (112 - x) * 0.8, z + (360 - z) * 0.8) for x, z in rim(-290)]
    for a in (0, 0.5, 1.05, math.pi / 2):
        rows.append([(x, s.inner(x, z) + ROUND * (1 - math.cos(a)), z) for x, z in shrunk(ROUND * (1 - math.sin(a)))])
    first = rows[-1]
    for q in (0.12, 0.5, 1.0):
        rows.append([(x, p[1] + (e - p[1]) * q, z) for p, e, (x, z) in zip(first, back, rim(-290 + 46 * q), strict=True)])
    rows.append([(x, e, z) for e, (x, z) in zip(back, core, strict=True)])
    return case.skin("bezel_corner", [rows], mat, 0, 40, (0.5, -0.3, 1))


def lockbar(m):
    """End of the zinc lockbar in its slot over the bays: a bent strap, 1.6 mm proud of the band."""
    y = s.inner(32.5, 394) - 1.6
    prof = [(y + 9, 390.8), (y + 1.4, 390.8), (y + 0.3, 391.6), (y, 392.8), (y, 395.6), (y + 0.4, 396.7), (y + 1.6, 397.2), (y + 9, 397.2)]
    ob = geo.prism("lockbar", prof, "x", 23.6, 41.4, m["steel"])
    geo.shade(ob, math.radians(50))
    return [ob]


def blanks(m):
    """The two blank panels of the drive bays."""
    out = []
    for n, (z, h) in zip(("blank_upper", "blank_lower"), BAYS, strict=True):
        out.append(geo.box(n, (97.6, 2.4, h - 1.0), (-6, BACK + 4.2, z + 0.5), m["blank"], 0.5, 1))
        out.append(geo.box(n + "_flange", (101.6, 1.0, h + 3.0), (-6, BACK + 6.4, z - 1.5), m["black"], 0))  # closes the slit round it
    return out


def switches(m, arts):
    """Teal plate with the domed power button, the reset hole and their signs."""
    y = SWITCH
    plate = geo.box("bezel_switch_plate", (41.0, 3, ARM_TOP - 244), (97.8, y + 1.5, 245), m["teal"], 0.8, 2)
    geo.cut(plate, [geo.cylinder("s", 10.6, y - 2, y + 9, "y", None, (98.4, 303), 32)], m["tealin"])
    geo.cut(plate, [geo.cylinder("s", 5.8, y - 2, y + 9, "y", None, (98.2, 271.4), 24)], m["tealin"])
    ring = [geo.xz([(98.4 + r * math.cos(2 * math.pi * i / 32), 303 + r * math.sin(2 * math.pi * i / 32)) for i in range(32)], yy)
            for r, yy in ((12.6, y - 0.05), (12.0, y - 0.8), (11.0, y - 0.9), (10.6, y - 0.1))]  # fmt: skip
    collar = geo.loft("bezel_switch_ring", ring, m["teal"], False, False)
    dome = [geo.xz([(98.4 + r * math.cos(2 * math.pi * i / 28), 303 + r * math.sin(2 * math.pi * i / 28)) for i in range(28)], yy)
            for r, yy in ((10.0, y + 4), (10.0, y - 0.4), (9.0, y - 1.3), (6.5, y - 2.0), (3.2, y - 2.4))]  # fmt: skip
    power = geo.loft("power_button", dome, m["button"], False, True)
    out = [plate, collar, power, geo.cylinder("reset_button", 4.0, y + 7, y + 8.4, "y", m["dark"], (98.2, 271.4), 14)]  # it lies in the dark of its hole
    out.append(geo.box("bezel_shade", (42, 1, 114), (98.7, y + 8.6, 246), m["black"], 0))
    out.append(mark(m, arts, "power", 5.0, (98.4, y - 0.12, 320.5)))
    out.append(mark(m, arts, "reset", 5.0, (98.2, y - 0.12, 283.0)))
    return out


def arm(m):
    """The solid grey plate that carries the door (DOOR, m-2, m-12): two prongs from the recess's right edge, cut out round the
    switches, then a full plate as far as the door. No photo shows it with the door shut: ESTIMATE, folded into the recess."""
    y0, y1 = -299.4, -297.2
    z0, z1 = 245.4, 360.6
    r = 4.0

    def at(d, z):  # d = distance from the hinge edge
        return (X1 - 0.6 - d, z)

    q = [0, 0.5, 1.05, math.pi / 2]
    c = 41.0
    pts = [at(0, z0 + 1.2), at(1.2, z0), at(94, z0), at(96, z0 + 2), at(96, z1 - 2), at(94, z1), at(1.2, z1), at(0, z1 - 1.2), at(0, z1 - 4.9)]
    pts += [at(c - r + r * math.sin(a), z1 - 4.9 - r + r * math.cos(a)) for a in q]
    pts += [at(c - r + r * math.cos(a), z0 + 5.0 + r - r * math.sin(a)) for a in q]
    pts.append(at(0, z0 + 5.0))
    plate = geo.prism("door_arm", pts, "y", y0, y1, m["base"], 0.6, 1)
    pin = geo.cylinder("door_arm_pin", 5.2, z0 - 3.4, z0 + 0.2, "z", m["base"], (at(58, 0)[0], y0 + 2), 14, 0)
    return [plate, pin]


ARM_PIVOT = (X1 - 0.6, -298.3)


def light_bar(m, fine=True):
    """Clear acrylic across the whole front. Shut, only its edge shows: dark, with a thin bright line along its lower side."""
    xs = case.lerp(s.seam(s.BAR) + 0.3, 136.8, 18 if fine else 8)

    def slab(name, d0, d1, z0, z1, mat):
        f = [(x, s.main(x, s.BAR) + d0) for x in xs]
        loop = f + [(x, s.main(x, s.BAR) + (d1 or ledge(x))) for x in reversed(xs)]
        return geo.loft(name, [geo.xy(loop, z0), geo.xy(loop, z1)], mat)

    b = s.BAR
    out = [slab("light_bar", 0.5, 1.6, b - 0.75, b + 0.75, m["bar"])]
    out += [slab("light_bar_line", 0.3, 1.0, z, z + 0.4, m["clear"]) for z in (b - 1.15, b + 0.75)]
    return [slab("light_bar_body", 1.4, None, b - 1.1, b + 1.1, m["clear"]), *out] if fine else out


def release(m):
    """The bezel's two release buttons, on the rolled edge over the first slot, one a side."""
    out = []
    for sd in (-1, 1):
        zr = s.roof(sd * s.EDGE, -207)
        st = [(-222.5, 0.4, 1.0), (-217, 2.6, 4.2), (-209, 4.4, 6.6), (-200, 5.2, 7.8), (-194, 5.4, 8.0)]
        loops = [geo.xz(geo.rrect(5.0 + w, h, 0.45 * h, 2, sd * (s.W - 10.0), zr - 6.6), y) for y, w, h in st]
        out.append(geo.loft("release_button", loops, m["teal"]))
    return out


def chassis(m, arts):
    """The steel box under the cover: sides, top, front sheet, and the vent mesh that shows through the slots."""
    ys = (-250.0, -8.0)
    out = []
    side = [(132.0, 32.0), (132.0, 366.5), (131.2, 367.5)]
    for sd in (-1, 1):
        g = [[(sd * x, y, z) for x, z in side] for y in ys]
        out.append(case.skin("chassis_side", [g], m["zinc"], 1.0, 32, (sd, 0, 0)))
        a, b = (sd * 131.0, 367.5), (sd * 104.0, 389.0)
        ob = case.skin("chassis_mesh", [[[(a[0], y, a[1]) for y in ys], [(b[0], y, b[1]) for y in ys]]], m["mesh"], 0, 32, (sd, 0, 1))
        _tile(ob, ys, arts)
        out.append(ob)
    top = [[(x, y, 389.0) for x in (-103.5, 103.5)] for y in ys]
    out.append(case.skin("chassis_top", [top], m["zinc"], 1.0, 32, (0, 0, 1)))
    front = geo.box("chassis_front", (264, 1.0, 336), (0, ys[0], 32), m["zinc"], 0)
    geo.cut(front, [geo.box("s", (112, 6, 98), (-6, ys[0], 292), None, 0)], m["zinc"])
    out.append(front)
    out.append(geo.box("chassis_floor", (262, 242, 1.0), (0, -129, 32), m["zinc"], 0))
    return out


def _tile(ob, ys, arts):
    """The mesh strip samples its own drawing; it repeats along the depth."""
    import pipeline as pl

    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            lay[li].uv = ((c.y - ys[0]) / 32.0, (c.z - 369.5) / 19.5 * 1.04)
