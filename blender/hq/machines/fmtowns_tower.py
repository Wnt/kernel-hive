"""FM TOWNS Model 2F, the tower: mouldings, side covers, drives, CD bay and controls.

Local frame: x 0 in the middle, y 0 at the front face, z 0 the lower edge of the case. x runs to the viewer's right in a
front view. The numbers come from a camera solution over six photos of the followed unit (fmtowns.sources.md).
"""

import math

import geo
import pipeline as pl
import ports

from machines import fmtowns_live as live

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

W, D, H, T = 144.0, 405.0, 323.0, 2.5
STEP = 227.0  # joint between the two front mouldings
P0, P1, Q0, Q1 = 19.7, 387.0, 24.0, 297.0  # opening of a side cover: y, z
FS, RS = 31.0, 376.0  # joints of the top cover
G = 0.28  # half a joint
GP = 1.3  # wide joint round a side cover
CDX, CDZ, RING, HUB = -1.7, 147.2, 52.5, 25.6
DRIVES, DRIVE_Y = (271.1, 240.5), 10.6  # lower edges of the diskette drives 0 and 1, depth of their faces
WELL = 25.2  # floor of the CD well


# --- small helpers, used by all files of this machine -----------------------


def dec(m, arts, name, at, right=(1, 0, 0), up=(0, 0, 1), w=None, mat="decal"):
    rect, aw, ah = arts[name]
    k = w / aw if w else 1.0
    return geo.decal("d_" + name, aw * k, ah * k, at, right, up, m[mat], rect)


def recess(name, hole, y0, y1, mat, floor=None, x=0.0, z=0.0, back=False):
    """Lining of a hole: walls from depth y0 to y1 and, with `floor`, its bottom in that material."""
    out = [geo.loft(name, [geo.xz(ports.at(hole, x, z), y0), geo.xz(ports.at(hole, x, z), y1)], mat, False, False)]
    flip(out[0])
    if floor:
        out.append(geo.face(name + "_floor", [(a + x, y1, b + z) for a, b in hole], (0, 1 if back else -1, 0), floor))
    return out


def flip(ob):
    ob.data.flip_normals()
    return ob


def keep(ob, cutter, cheek):
    """A copy of `ob`, cut down to what lies inside `cutter` (consumed); sawn faces take the material `cheek`."""
    other = ob.copy()
    other.data = ob.data.copy()
    bpy.context.collection.objects.link(other)
    cutter.data.materials.clear()
    other.data.materials.append(cheek)
    for mat in other.data.materials:  # same slots on both sides
        cutter.data.materials.append(mat)
    for p in cutter.data.polygons:
        p.material_index = len(other.data.materials) - 1
    mod = other.modifiers.new("c", "BOOLEAN")
    mod.object, mod.operation, mod.solver = cutter, "INTERSECT", "EXACT"
    geo.apply_mods(other)
    bpy.data.objects.remove(cutter)
    geo.shade(other)
    return other


def arc(cy, cz, r, a, b, n=4):
    return [(cy + r * math.cos(math.radians(a + (b - a) * i / n)), cz + r * math.sin(math.radians(a + (b - a) * i / n))) for i in range(n + 1)]


def stadium(w, h, x=0.0, z=0.0, n=6):
    return geo.rrect(w, h, h / 2 - 0.01, n, x, z)


# --- the case ---------------------------------------------------------------


def body(m, inset=0.0):
    """The whole outer skin, closed; `inset` gives the same shape again, smaller."""
    i = inset

    def ring(y, side, top, low, r):
        w = W - 2 * side - 2 * i
        z0, z1 = low + i, H - top - i
        r = max(0.6, r - i)
        return [Vector((x, y, z)) for x, z in geo.rrect(w, z1 - z0, [min(r, 4), r, r, min(r, 4)], 5, 0, (z0 + z1) / 2)]

    n, front, rear = 5, [], []
    for k in range(n + 1):
        a = math.pi / 2 * k / n
        c, s = 1 - math.sin(a), 1 - math.cos(a)
        front.append((s, 4.5 * c, 9.5 * c, 4.5 * c, 7.0))
        rear.append((s, 4.5 * c, 9.5 * c, 4.5 * c, 7.0))
    loops = [ring(i + s * max(1.0, 9.5 - i), a, b, c, r) for s, a, b, c, r in front]
    loops += [ring(FS - 1, 0, 0, 0, 4.0), ring(FS + 6, 0, 0, 0, 2.6), ring(RS - 6, 0, 0, 0, 2.6), ring(RS + 1, 0, 0, 0, 4.0)]
    loops += [ring(D - i - s * max(1.0, 9.5 - i), a, b, c, r) for s, a, b, c, r in rear[::-1]]
    return geo.loft("case", loops, m["body"])


def mouldings(m):
    """front_low, front_up, top, bottom, rear: five shells sawn from one skin with real joints."""
    skin = body(m)
    geo.cut(skin, [body(m, T)])
    r, far = 6.0, 900.0
    a, b, c, d = P0 - GP, P1 + GP, Q0 - GP, Q1 + GP

    def saw(pts):
        return geo.prism("saw", pts, "x", -200, 200, None)

    tl, tr = arc(a + r, d - r, r, 180, 90), arc(b - r, d - r, r, 0, 90)
    bl, br = arc(a + r, c + r, r, 180, 270), arc(b - r, c + r, r, 0, -90)
    out = {
        "front_low": keep(skin, saw([(-9, -9), (FS + 1, -9), (FS + 1, c), *bl[::-1], (a, STEP - G), (-9, STEP - G)]), m["groove"]),
        "front_up": keep(skin, saw([(-9, STEP + G), (a, STEP + G), *tl, (FS - G, d), (FS - G, far), (-9, far)]), m["groove"]),
        "top": keep(skin, saw([(FS + G, d), (RS - G, d), (RS - G, far), (FS + G, far)]), m["groove"]),
        "bottom": keep(skin, saw([(FS + 1 + 2 * G, -9), (371 - G, -9), (371 - G, c), (FS + 1 + 2 * G, c)]), m["groove"]),
        "rear": keep(skin, saw([(far, far), (RS + G, far), (RS + G, d), *tr[::-1], *br, (371 + G, c), (371 + G, -9), (far, -9)]), m["groove"]),
    }
    bpy.data.objects.remove(skin)
    for n, ob in out.items():
        ob.name = n
    return out


def side(m, arts, s):
    """Side cover: flush rim, then four flat slopes up to a raised field. s = 1 is the speaker side."""
    x = s * W / 2
    y, z, w, h = (P0 + P1) / 2, (Q0 + Q1) / 2, P1 - P0, Q1 - Q0
    yb, zb, wb, hb = (51 + 355) / 2, (62 + 257) / 2, 304, 195
    lp = lambda a, b, r, cy, cz, xx: geo.yz(geo.rrect(a, b, r, 4, cy, cz), xx)  # noqa: E731
    up = s * 4.5
    loops = [lp(wb, hb, 0.6, yb, zb, x + up), lp(w - 1.2, h - 1.2, 5.6, y, z, x), lp(w - 0.2, h - 0.2, 6, y, z, x - s * 0.6), lp(w, h, 6, y, z, x - s * T),
             lp(w - 5, h - 5, 4, y, z, x - s * T), lp(wb - 2, hb - 2, 0.4, yb, zb, x + up - s * T)]  # fmt: skip
    ob = geo.loft("side", loops, m["body"])
    geo.shade(ob, math.radians(9))
    out = [ob]
    out.append(geo.box("fill_side", (1, 377, 284), (s * 67.6, y, z - 142), m["void"], 0))
    f = x + up + s * 0.05
    right = (0, s, 0)
    if s > 0:
        hole = [(1.35 * math.cos(math.pi / 3 * i), 1.35 * math.sin(math.pi / 3 * i)) for i in range(6)]
        tools = [geo.prism("t", ports.at(hole, 75.1 + 5.22 * i, 175.5 + 5.22 * j), "x", x - 6, x + 9, None) for i in range(11) for j in range(11)]
        geo.cut(ob, tools, m["dark"])
        geo.cut(ob, [geo.cylinder("t", 7.6, x - 6, x + 9, "x", None, (61, 70.4), 20)], m["dark"])
        out.append(geo.loft("reset", [geo.yz(ports.circle(q, 20, 61, 70.4), x + v) for q, v in ((6.9, -3), (6.9, 4.0), (6.3, 4.8), (4.5, 5.1))], m["smooth"], True, True))
        out.append(dec(m, arts, "e_RESET", (f, 61, 81.2), right))
    else:
        for yy in (61.7, 344.3):  # latches: push down, then the cover swings off
            well = geo.rrect(11.0, 28.4, 5.4, 4, yy, 278.0)
            geo.cut(ob, [geo.prism("t", well, "x", x - 9, x + 9, None)], m["dark"])
            tilt = 1.2
            lug = lambda w2, h2, d2: [Vector((x + s * (d2 + (z - 280.6) * -0.055 * tilt), yv, z)) for yv, z in geo.rrect(w2, h2, w2 / 2 - 0.05, 4, yy, 280.6)]  # noqa: B023, E731
            out.append(geo.loft("latch", [lug(10.2, 22.0, -2.5), lug(10.2, 22.0, 1.9), lug(9.0, 20.8, 2.9), lug(6.4, 18.2, 3.4)], m["body"], True, True))
            out.append(geo.loft("dimple", [geo.yz(ports.circle(q, 12, yy, 273.8), x + s * v) for q, v in ((1.9, 3.5), (1.5, 3.62))], m["smooth"], False, True))
            out.append(geo.box("wellfloor", (0.6, 12, 30), (x - s * 2.3, yy, 263), m["dark"], 0))
    out.append(dec(m, arts, "towns", (f, 203.8, 158.2), right))
    return out


# --- 3.5 inch drives ----------------------------------------------------------


def drive(m, n):
    """Front of drive `n` round its lower left corner, face at y 0, body behind it."""
    w, h = 101.6, 25.4
    ob = geo.box("bezel", (w, 9, h), (w / 2, 4.5, 0), m["drive"], 0.5, 2)
    cut = lambda x0, x1, z0, z1, d, mat="drive": geo.cut(ob, [geo.box("t", (x1 - x0, 2 * d, z1 - z0), ((x0 + x1) / 2, 0, z0), None, 0)], m[mat])  # noqa: E731
    cut(4.0, 97.4, 11.4, 19.4, 1.8)
    cut(33.0, 69.2, 10.9, 23.6, 1.8)
    # finger hollow below the slot: deep at the top, running out downwards
    geo.cut(ob, [geo.prism("t", [(-1, 11.6), (5.2, 11.6), (5.2, 10.4), (0.0, 1.9), (-1, 1.9)], "x", 33.0, 69.2, None)], m["drive"])
    p = [ob, *live.drive_slot(m, ob, n), geo.box("lip", (36.2, 2.4, 1.1), (51.1, 1.2, 19.3), m["drive"], 0.3, 1), geo.box("ledge", (36.2, 0.5, 0.7), (51.1, 1.7, 11.3), m["driveslot"], 0),
         geo.box(f"eject{n}", (11.4, 5, 6.4), (80.4, 1.3, 3.6), m["drive"], 0.5, 2), geo.box("ejectgap", (12.4, 0.3, 7.4), (80.4, -0.06, 3.1), m["driveslot"], 0),
         geo.box(f"led{n}", (5.4, 0.5, 2.7), (16.8, 0.0, 2.2), m["ledoff"], 0)]  # fmt: skip
    return p


# --- front ----------------------------------------------------------------------


def front_up(m, arts, ob):
    ox0, ox1, oz0, oz1 = -66.4, 61.4, 237.4, 302.4
    ix0, ix1, iz0, iz1, dp = -54.0, 53.8, 239.9, 298.0, 11.0

    def ring(x0, x1, z0, z1, y, r):
        return geo.xz(geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), y)

    geo.cut(ob, [geo.loft("t", [ring(ox0, ox1, oz0, oz1, -4, 2.4), ring(ox0, ox1, oz0, oz1, 5, 2.4)], None)], m["body"])
    p = [flip(geo.loft("funnel", [ring(ox0 - 0.6, ox1 + 0.6, oz0 - 0.6, oz1 + 0.6, -0.02, 3), ring(ox0 + 0.4, ox1 - 0.4, oz0 + 0.4, oz1 - 0.4, 0.5, 2.2), ring(ix0, ix1, iz0, iz1, dp, 0.8), ring(ix0, ix1, iz0, iz1, dp + 6, 0.8)], m["body"], False, False))]
    p.append(geo.box("bar", (101.8, 5, 4.7), (-2.0, dp + 3.4, 266.2), m["body"], 0.4, 1))
    p.append(geo.box("strip", (4.6, 1.2, 57.6), (51.5, dp + 0.7, 240.2), m["gdark"], 0))
    for s, z in (("0", 285.0), ("1", 253.2)):
        p.append(dec(m, arts, "t_" + s, (51.4, dp + 0.05, z)))
    p.append(dec(m, arts, "fujitsu", (-53.6, -0.05, 307.9)))
    return p, [geo.move(q, (-52.8, DRIVE_Y, z)) for n, z in enumerate(DRIVES) for q in drive(m, n)]


def door_outline(g=0.0):
    x0, x1, z0, z1, r = -66.2 + g, 62.2 - g, 74.9 + g, 196.4 - g, 61.6 - g
    half = math.degrees(math.acos((z1 - CDZ) / r))
    pts = [(x0, z0), (x1, z0), *arc(x1 - 3, z1 - 3, 3, 0, 90, 3)]
    pts += arc(CDX, CDZ, r, 90 - half, 90 + half, 18)
    return [*pts, *arc(x0 + 3, z1 - 3, 3, 90, 180, 3)]


def circle(r, n=64, a=0.0):
    return [(CDX + r * math.cos(2 * math.pi * i / n + a), CDZ + r * math.sin(2 * math.pi * i / n + a)) for i in range(n)]


def cd_bay(m, arts, ob):
    """The door is the machine's face: a frame with a smoked ring and a disc-shaped badge, hinged at its lower edge."""
    geo.cut(ob, [geo.prism("t", door_outline(-0.55), "y", -5, 8, None)], m["groove"])
    door = geo.prism("door", door_outline(), "y", 0.0, 3.0, m["body"])
    geo.cut(door, [geo.prism("t", circle(RING), "y", -2, 6, None)], m["body"])
    geo.bevel(door, 0.35, 1, 60)
    live.dark_back(door, m["smoked"])
    ring = lambda q, y: geo.xz(circle(q), y)  # noqa: E731
    p = [door, *live.door_inside(m)]
    p.append(geo.loft("hub", [ring(HUB, 3.0), ring(HUB, 0.35), ring(HUB - 0.35, 0.0)], m["body"], False, True))
    p.append(geo.loft("lens", [ring(RING + 0.3, 1.4), ring(RING - 0.4, 0.55), ring(HUB, 0.55)], m["smoke"], False, False))
    for d in pl.layer(p[-1].data, "art").data:
        u0, v0, u1, v1 = arts["smoke"][0]
        d.uv = ((u0 + u1) / 2, (v0 + v1) / 2)
    geo.shade(p[-1], math.radians(60))
    p.append(dec(m, arts, "towns", (-1.9, -0.05, 146.6), w=41.4))
    p[-1].name = "d_towns0"
    q = 46.6 + 4
    p.append(geo.decal("d_ring", q, q, (CDX + q / 2, 0.45, CDZ - q / 2), (1, 0, 0), (0, 0, 1), m["smoke"], arts["ring"][0]))  # one draw with the lens: ink stays on top
    p.append(dec(m, arts, "cd", (-45.4, -0.05, 87.6)))
    # behind the ring: black well, spindle and the laser sled of the open-door photo
    well = [flip(geo.loft("well", [geo.xz(door_outline(-0.25), 3.1), geo.xz(door_outline(-0.25), WELL)], m["black"], False, False)),
            geo.face("wellfloor", [(x, WELL, z) for x, z in door_outline(-0.25)], (0, -1, 0), m["black"])]  # fmt: skip
    spin = [geo.xz(ports.circle(r, 16, CDX, CDZ), y) for r, y in ((17, WELL), (17, 19), (14, 18), (14, 19.4), (7.4, 19.4), (7.4, 12), (5.5, 10.6), (2, 10.6))]
    sled = [(-20, -18), (6, -24), (36, -46), (44, -30), (22, 4), (14, 20), (-14, 20)]
    well += [geo.loft("spindle", spin, m["dark"], False, True), geo.prism("sled", ports.at(sled, CDX, CDZ), "y", 20.6, WELL, m["gdark"]),
             geo.cylinder("laser", 3.0, 18.4, 21, "y", m["gsteel"], (CDX + 21, CDZ - 17), 16, 0.4), live.spring(m)]  # fmt: skip
    return p, well


def button(m, w, h, x, z, mat, out=1.5, r=None):
    f = stadium if r is None else (lambda a, b, x, z: geo.rrect(a, b, r, 4, x, z))
    return geo.loft("button", [geo.xz(f(w, h, x, z), 4), geo.xz(f(w, h, x, z), -out + 0.9), geo.xz(f(w - 0.8, h - 0.8, x, z), -out + 0.2), geo.xz(f(w - 2.2, h - 2.2, x, z), -out)], m[mat], False, True)


def controls(m, arts, ob):
    pale = lambda n, x, z: dec(m, arts, "t_" + n, (x, -0.05, z))  # noqa: E731
    p, holes = [], []
    # OPEN button
    holes.append(ports.circle(7.2, 28, 47.0, 212.2))
    p.append(geo.loft("open", [geo.xz(ports.circle(r, 28, 47.0, 212.2), y) for r, y in ((6.2, 5), (6.2, -1.0), (5.7, -1.5), (4.9, -1.6))], m["dark"], False, True))
    p.append(pale("OPEN", 31.5, 212.2))
    # the label sheet with the level display: a satin panel let into the moulding
    holes.append(geo.rrect(129.6, 34.6, 0.6, 1, -1.9, 52.9))
    sheet = geo.prism("sheet", geo.rrect(129.1, 34.1, 0.5, 1, -1.9, 52.9), "y", 0.06, 2.6, m["smooth"])
    bar = geo.rrect(65.4, 1.9, 0.4, 1, 14.6, 61.6)
    wells = [stadium(36.4, 10.9, -4.2, 44.7, 8), stadium(31.4, 10.9, 41.2, 44.2, 8), bar]
    geo.cut(sheet, [geo.prism("t", q, "y", -3, 6, None) for q in wells], m["black"])
    p.append(sheet)
    p += [*live.level(m), *live.cd_window(m)]
    p += [pale("MIN", -26.1, 62.4), pale("MAX", 55.4, 60.9), pale("VOLUME", -4.4, 52.9), pale("POWER", 41.2, 52.1)]
    p += [dec(m, arts, "tri", (-19.9, 0.0, 62.2)), dec(m, arts, "tri", (49.4, 0.0, 61.2), (-1, 0, 0), (0, 0, -1))]
    p.append(geo.box("wellback", (94, 0.5, 14), (13, 5.15, 37.5), m["black"], 0))
    vol = button(m, 33.8, 8.4, -4.2, 44.7, "dark", 1.3)
    geo.cut(vol, [geo.box("t", (0.7, 6, 12), (-4.2, 0, 38), None, 0)])
    p += [vol, button(m, 28.8, 8.4, 41.2, 44.2, "dark", 1.3)]
    p[-1].name = "powerkey"
    p += [dec(m, arts, "chev", (-12.4, -1.34, 44.7)), dec(m, arts, "chev", (4.0, -1.34, 44.7), (-1, 0, 0), (0, 0, -1))]
    p.append(geo.loft("lamp", [geo.xz(ports.circle(r, 10, 30.7, 52.4), y) for r, y in ((1.15, 0.2), (1.15, -0.3), (0.7, -0.5))], m["lampoff"], False, True))
    # sockets
    vents = [geo.rrect(1.15, 4.8, 0.2, 1, -60.4 + 2.14 * i, 32.3) for i in range(6)]
    holes += vents
    kx, kz = -55.2, 14.3
    holes.append(ports.circle(6.4, 24, kx, kz))
    ring = [(5.8, 3), (5.8, 0.9), (5.2, 0.5), (4.8, 0.9), (4.8, 4.5)]
    p.append(geo.loft("dinring", [geo.xz(ports.circle(r, 24, kx, kz), y) for r, y in ring], m["steel"], False, False))
    p.append(geo.decal("dinface", 9.6, 9.6, (kx, 3.4, kz), (1, 0, 0), (0, 0, 1), m["print"], arts["minidin"][0]))
    for x in (-35.6, -20.0):
        holes.append(ports.circle(3.2, 12, x, 12.8))
        p.append(geo.loft("jack", [geo.xz(ports.circle(r, 12, x, 12.8), y) for r, y in ((3.15, 1), (3.15, -0.2), (2.6, -0.55), (2.0, -0.4), (1.8, 0.2), (1.8, 5))], m["steel"], False, True))
        p.append(geo.face("jackhole", [(a, 4, b) for a, b in ports.circle(1.8, 12, x, 12.8)], (0, -1, 0), m["void"]))
    p += [pale("KEYBOARD", -55.0, 25.1), pale("MIC", -35.5, 19.2), pale("PHONES", -20.0, 19.0), pale("PAD & MOUSE", 29.6, 24.9)]
    doors = [(13.2, 14.1), (46.8, 14.1)]
    for x, z in doors:
        holes.append(geo.rrect(26.6, 14.0, 0.8, 2, x, z))
        p.append(flip(geo.loft("portfunnel", [geo.xz(q, y) for q, y in ((geo.rrect(27.0, 14.4, 1.0, 2, x, z), -0.02), (geo.rrect(26.2, 13.6, 0.8, 2, x, z), 0.4), (geo.rrect(23.6, 10.2, 0.6, 2, x, z + 1.2), 3.6), (geo.rrect(23.6, 10.2, 0.6, 2, x, z + 1.2), 9))], m["body"], False, False)))
    p.append(geo.box("padflap", (23.2, 1.4, 9.9), (doors[0][0], 4.3, 10.3), m["flap"], 0.4, 1))
    p += live.pad_well(m, doors[0][0], 15.3)
    p.append(geo.box("flap", (23.4, 1.0, 10.0), (doors[1][0], 9.2, 10.3), m["black"], 0))
    geo.cut(ob, [geo.prism("t", q, "y", -6, 12, None) for q in holes], m["black"])
    p.append(geo.box("fill_front", (130, 0.6, 32), (0, 5.4, 5), m["black"], 0))
    geo.cut(p[-1], [geo.box("t", (24.4, 9, 11), (doors[0][0], 5.4, 9.8), None, 0)], m["black"])
    return p


# --- top and bottom -----------------------------------------------------------


def top(m, arts, ob):
    """Air slots, the hatch over the fixing screw, the lid of the memory card slot and the folding handle."""
    z = H + 0.04
    out = []
    slots = [geo.box("t", (114, 2.6, 9), (0, 57.6 + 6.1 * i, H - 6), None, 0) for i in range(6)]
    for s in slots:
        geo.bevel(s, 1.25, 3, 30)
    geo.cut(ob, slots, m["groove"])
    gap = lambda name, w, d, r, x, y, g, deep: [geo.prism(name, geo.rrect(w + 2 * g, d + 2 * g, r + g, 4, x, y), "z", H - deep, H + 5, None)]  # noqa: E731
    out += live.card_well(m, ob)
    out.append(geo.box("notch", (13, 1.0, 0.3), (-41.6, 339.9, H - 0.2), m["void"], 0))
    # handle: a bar in a well; it pops up on two arms when pushed at its front end
    geo.cut(ob, gap("t", 29.6, 187, 4, 0.6, 198.6, 1.1, 20), m["black"])
    out.append(geo.box("handlewell", (40, 196, 1.5), (0.6, 198.6, H - 21.6), m["black"], 0))
    hb = [geo.xy(geo.rrect(29.4 - 2 * i, 186.8 - 2 * i, 4 - i * 0.7, 4, 0.6, 198.6), zz) for i, zz in ((0, H - 17), (0, H - 1.2), (0.35, H - 0.4), (1.2, H - 0.05))]
    out.append(geo.loft("handle", hb, m["body"]))
    out.append(dec(m, arts, "e_PUSH", (0.6, 121.5, z), (-1, 0, 0), (0, -1, 0)))
    out.append(dec(m, arts, "e_chev", (0.6, 117.6, z)))
    out[-1].data.transform(turn_flat(0.6, 117.6, z))
    out.append(geo.cylinder("rivet", 1.5, H - 1, H + 0.12, "z", m["smooth"], (0.6, 198.6), 12))
    return out


def turn_flat(x, y, z):
    """Lay a print made for the front face onto the top."""
    from mathutils import Matrix

    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(-90), 4, "X") @ Matrix.Translation((-x, -y, -z))


def hatch(m):
    """Small cover over the screw of the front moulding; its tab points back."""
    x, y, w, d = 0, 38.2, 31.4, 13.6
    ob = geo.prism("hatch", geo.rrect(w, d, 0.4, 1, x, y), "z", H - 2.2, H, m["body"])
    geo.cut(ob, [geo.box("t", (8.6, 3, 9), (x, y + d / 2, H - 5), None, 0)], m["void"])
    return [ob]


def hatch_hole(m, ob):
    geo.cut(ob, [geo.prism("t", geo.rrect(32.0, 14.3, 0.5, 1, 0, 38.2), "z", H - 9, H + 5, None)], m["groove"])
    return [geo.box("hatchfloor", (36, 18, 1), (0, 40.5, H - 6), m["void"], 0)]


def bottom(m, ob):
    out = []
    tools = [geo.box("t", (9, 2.7, 14.6), (W / 2, 84.2 + 6.35 * i, 3.6), None, 0) for i in range(6)]
    tools += [geo.box("t", (9, 2.7, 14.6), (-W / 2, 84.2 + 6.35 * i, 3.6), None, 0) for i in range(6)]
    tools += [geo.cylinder("t", 3.6, W / 2 - 6, W / 2 + 4, "x", None, (182.6, 17.6), 18)]
    tools += [geo.box("t", (5, 22, 9), (52, y, -4), None, 0) for y in (94, 197, 319.5)]
    tools += [geo.box("t", (13, 12, 9), (x, 356, -4), None, 0) for x in (-60, 60)]
    geo.cut(ob, tools, m["black"])
    out.append(geo.box("fill_strip", (W - 7, 60, 15), (0, 102, 3.4), m["void"], 0))
    out.append(geo.box("fill_low", (W - 7, 300, 1), (0, 203, 21.2), m["void"], 0))
    down = (0, 0, -1)
    ring = lambda n, r, x, y: [(x + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n), -0.05) for i in range(n)]  # noqa: E731
    out += [geo.face("vent", ring(8, 1.7, x, y0 + 8.25 * i), down, m["void"]) for x in (-63, -55) for y0 in (141, 219) for i in range(5)]
    out += [geo.face("disc", ring(20, 10.4, 0, 197), down, m["groove"]), geo.face("disc", [(x, y, -0.1) for x, y, _ in ring(20, 9.9, 0, 197)], down, m["smooth"])]
    out += [geo.face("window", [(x + a, 356 + b, 3.0) for a, b in ((-7, -7), (7, -7), (7, 7), (-7, 7))], down, m["zinc"]) for x in (-60, 60)]
    for x in (-59.5, 59.5):
        out.append(geo.loft("foot", [geo.xy(ports.circle(r, 12, x, 43), zz) for r, zz in ((8, 0.4), (8, -2.0), (7, -2.8))], m["feet"], False, True))
        out.append(geo.loft("foot", [geo.xy(geo.rrect(9 - 2 * i, 18 - 2 * i, 4.4 - i, 4, x, 339), zz) for i, zz in ((0, 0.4), (0, -2.0), (0.9, -2.8))], m["smooth"], False, True))
    return out


def chassis(m):
    """Light grey sheet metal that carries the drives and the CD unit: a bulkhead behind the front, a shelf box round the drives and a
    window frame under each side cover."""
    k = m["chassis"]
    out = [geo.box("bulkhead", (133.6, 1, 280), (0, 27.5, 20), k, 0)]
    geo.cut(out[0], [geo.box("t", (94, 9, 9), (-2.1, 27.5, z + 10.7), None, 0) for z in DRIVES], k)
    outer, inner = geo.rrect(366, 280, 1, 1, 203, 160), geo.rrect(300, 240, 1, 1, 212, 161)
    for s in (-1, 1):
        a, b = s * 66.6, s * 67.2
        out.append(geo.loft("sideframe", [geo.yz(p, x) for p, x in ((outer, a), (outer, b), (inner, b), (inner, a))], k, False, False, True))
        out.append(geo.box("shelf", (0.8, 44, 60), (-2 + s * 52.0, 37.6 - 0.6, 240), k, 0))
    out += [geo.box("shelf", (104.8, 44, 0.8), (-2, 37, z), k, 0) for z in (239.4, 299.6)]
    out.append(geo.box("wellring", (124, 1.2, 124), (-2, 26.2, 74), k, 0))
    return out


def tower(m, arts):
    """Parts by moulding; `rear` is finished in fmtowns_rear."""
    s = mouldings(m)
    extra, drives = front_up(m, arts, s["front_up"])
    door, well = cd_bay(m, arts, s["front_low"])
    low = [s["front_low"], *door, *controls(m, arts, s["front_low"])]
    lid = [s["top"], *top(m, arts, s["top"]), *hatch_hole(m, s["top"])]
    return {"front_up": [s["front_up"], *extra], "inner": drives + well + chassis(m), "front_low": low, "top": lid, "hatch": hatch(m), "bottom": [s["bottom"], *bottom(m, s["bottom"])],
            "right": side(m, arts, 1), "left": side(m, arts, -1), "rear": [s["rear"]]}  # fmt: skip


def far_backing(m):
    """Seen by the far bake only: black behind the smoked ring, and the joint of the CD door at a width its pixels can show."""
    ring = geo.loft("ringback", [geo.xz(circle(q), 1.6) for q in (RING + 0.2, HUB - 0.2)], m["black"], False, False)
    joint = geo.loft("doorjoint", [geo.xz(door_outline(g), -0.08) for g in (-0.85, 0.45)], m["black"], False, False)
    for ob in (ring, joint):
        for p in ob.data.polygons:
            if p.normal.y > 0:
                p.flip()
    return [ring, joint]


def far(m):
    k = m["body"]
    ob = geo.loft("f", [geo.xz(geo.rrect(W - 2 * i, H - 2 * i, 5, 2, 0, H / 2), y) for i, y in ((4, 0), (0, 6), (0, D - 6), (4, D))], k)
    out = [ob, geo.box("f", (19.4, 22.4, 77), (-50.3, D + 10.8, 29), k, 0)]  # the terminator block stands out at the rear
    for s in (-1, 1):
        x = s * W / 2
        out.append(geo.loft("f", [geo.yz(geo.rrect(304, 195, 1, 1, 203, 159.5), x + s * 4.5), geo.yz(geo.rrect(366, 272, 1, 1, 203.3, 160.5), x - s * 0.5)], k, True, False))
    return out
