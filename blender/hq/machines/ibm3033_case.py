"""IBM 3278 covers, front casting, picture tube and stand.

Machine frame: x to the viewer's right, y from the face of the black panel (0) to the rear (533), z up from the
desk, millimetres. Sizes and what proves them: ibm3033.sources.md.
"""

import math

import geo
import pipeline as pl
from machines.vt100_case import round_off
from parts import mark

WALL = 3.0
REAR = 533.0
FOOT = 13.0  # the covers end this high above the desk
STAND = 148.0  # front of the stand
SEAM = 170.0  # side covers wrap onto the top up to here
POST = 177.0  # and show this post beside the front cover
CZ, RADIUS, APEX = 330.0, 620.0, 1.5
RASTER = (268.0, 201.0)  # the real field is 266.7 x 203.2; this keeps the station's 4:3 picture in shape
PC = 324.5  # middle of the black panel


def dark_key(a):
    """Same atlas as "key"; "flat" tells the far bake what lies behind the prints on these caps."""
    m = pl.material("keydark", "#ffffff", 0.38, tex=f"{a}/ibm3033_keys.png")
    m["flat"] = list(pl.srgb("#303236")[:3])
    return m


def materials(a):
    g = {"grain": a}
    return {
        "case": pl.material("case", "#d6d0bd", 0.55, normal=0.85, **g),
        "rim": pl.material("rim", "#dfdacb", 0.5, normal=0.4, **g),
        "panel": pl.material("panel", "#1d1e21", 0.62, normal=0.4, **g),
        "key": pl.material("key", "#ffffff", 0.38, tex=f"{a}/ibm3033_keys.png"),
        "keydark": dark_key(a),
        "dark": pl.material("dark", "#17181a", 0.42),
        "void": pl.material("void", "#050505", 1.0),
        "chrome": pl.material("chrome", "#b5a566", 0.36, 0.75),  # yellow-chromated steel
        "cast": pl.material("cast", "#8f9190", 0.5, 0.6),
        "steel": pl.material("steel", "#c2c1ba", 0.32, 0.9),
        "decal": pl.material("decal", "#ffffff", 0.55, tex=f"{a}/ibm3033_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.42, tex=f"{a}/ibm3033_decals.png"),
        "screen": pl.material("screen", "#1b2320", 0.12),
        "tube": pl.material("tube", "#27302c", 0.13),
        **{n: pl.material(n, "#ffffff", 0.6 if n in ("red", "ledoff", "blue") else 0.45) for n in ("red", "ledoff", "blue", "white", "disc", "slate", "gold", "zinc", "ferrule", "braid")},
    }  # fmt: skip


# --- outlines ----------------------------------------------------------------------


def table(pts, t):
    """Straight-line reading of [(t, v), ...], held at the ends."""
    if t <= pts[0][0]:
        return pts[0][1]
    for (a, u), (b, v) in zip(pts, pts[1:], strict=False):
        if t <= b:
            return u + (v - u) * (t - a) / (b - a)
    return pts[-1][1]


def smooth(pts, t, n=5, d=16.0):
    return sum(table(pts, t + d * (i - n // 2)) for i in range(n)) / n


SIDE_TOP = [(0, 478.5), (68, 477.5), (177, 465), (304, 448), (422, 430), (533, 408)]
BACK = [(13, 466), (166, 501), (304, 520), (410, 533)]
CROWN = 6.5


def top(y):
    return smooth(SIDE_TOP, y)


def back(z):
    return smooth(BACK, z, 7, 14.0)


def barrel(w, h, r, cx, cz, kx, kz, seg=5, n=8):
    """Rounded rectangle whose four sides bow outward by kx (sides) and kz (top, bottom)."""
    out = []
    for x, z in geo.rrect_n(w, h, r, seg, n):
        bx = math.copysign(kx * (1 - min(1, abs(2 * z / h)) ** 2), x) * min(1, abs(2 * x / w)) ** 6
        bz = math.copysign(kz * (1 - min(1, abs(2 * x / w)) ** 2), z) * min(1, abs(2 * z / h)) ** 6
        out.append((cx + x + bx, cz + z + bz))
    return out


def panel_line(d, r=8.0):
    """Outline of the black panel, d mm outside it."""
    return barrel(368 + 2 * d, 286 + 2 * d, r + max(d, 0), 0, PC, 9.0, 7.6)


def section(y, less):
    """Cross section of the covers at y, as if they went straight down to the foot."""
    t = min(1.0, max(0.0, y - 8) / 110.0)
    t = t * t * (3 - 2 * t)
    hw, kx = 193.5 + 9.0 * t, 8.6 * (1 - t) + 0.7 * t
    zt = top(y)
    r = 19.0 - 13.0 * min(1.0, y / 420.0)
    w, lo = hw - less, FOOT - 8.0 - less
    h = zt - less - lo
    pts = geo.rrect_n(2 * w, h, [1.0, max(r - less, 1.5), max(r - less, 1.5), 1.0], 5, 12)
    res = []
    for x, z in pts:
        zz = lo + h / 2 + z
        q = max(-1.0, min(1.0, (zz - PC) / 151.0))
        bx = math.copysign(kx * (1 - q * q), x) * min(1, abs(x / w)) ** 6
        bz = CROWN * (1 - min(1, abs(x / w)) ** 2) if z > 0 else 0.0
        bz *= max(0.0, min(1.0, (z / (h / 2)))) ** 6
        res.append((x + bx, zz + bz))
    return res


def body(less, mat, start=8.5):
    """The covers as one block: sections from the front to the leaning rear wall."""
    loops = []
    for y in (start, 14, 24, 40, 60, 85, 118, 160, 210, 265, 320, 375, 420):
        loops.append([geo.Vector((x, y, z)) for x, z in section(y, less)])
    for f in (0.35, 0.7, 1.0):
        lp = []
        for x, z in section(420 + (REAR - 420) * f, less):
            lp.append(geo.Vector((x, 420 + (back(z) - less - 420) * f, z)))
        loops.append(lp)
    return flat(geo.loft("body", loops, mat))


def flat(ob):
    """Triangles only: the bent quads of these lofts make the boolean lose whole walls."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    geo.bmesh.ops.triangulate(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def edge(y):
    """Half the width of the covers at their lower edge, and the radius of the corner there."""
    t = min(1.0, max(0.0, y - 8) / 110.0)
    t = t * t * (3 - 2 * t)
    return 193.5 + 9.0 * t, 16.0 - 8.0 * t


def under(up, x):
    """Side outline of what is cut away in front of the stand: below the casting, down the front cover.
    Towards the flank it draws in on an arc; the arc ends at 55 degrees, so the cut never runs along the flank."""
    bow = -7.0 * (1 - min(1.0, abs(x) / 185.0) ** 2)
    q = round_off([(-40, 172, 0), (0, 172, 0), (40, 157.3, 0), (80, 144.0, 0), (STAND, 122.5, 30), (STAND, -30, 0), (-40, -30, 0)], 8)
    fine = [q[0]]
    for a, b in zip(q, q[1:], strict=False):  # short steps, so that the arc runs evenly
        k = max(1, round(math.dist(a, b) / 24)) if b != q[-1] else 1
        fine += [(a[0] + (b[0] - a[0]) * i / k, a[1] + (b[1] - a[1]) * i / k) for i in range(1, k + 1)]
    q = fine
    out, n = [], len(q)
    for i, (y, z) in enumerate(q):
        if i == n - 1:
            out.append(geo.Vector((x, y, z)))
            continue
        a, b = q[max(i - 1, 0)], q[min(i + 1, n - 2)]
        ty, tz = b[0] - a[0], b[1] - a[1]
        k = math.hypot(ty, tz)
        ny, nz = -tz / k, ty / k  # into the machine
        w, r = edge(y)
        w, r = w - up, max(r - up, 2.0)
        d, lim = max(abs(x) - (w - r), 0.0), r * math.sin(math.radians(55))
        lift = r - math.sqrt(r * r - min(d, lim) ** 2) + max(d - lim, 0) * math.tan(math.radians(55))
        lift = min(lift, 40.0) + up
        out.append(geo.Vector((x, y + ny * lift, z + nz * lift + bow * max(0.0, 1 - max(y, 0) / 110.0) * nz)))
    return out


def undercut(up):
    side = [174, 178, 181, 184, 187, 189.5, 192, 194.5, 197, 199.5, 202, 205, 212]
    mid = [150, 100, 50]
    xs = [-x for x in reversed(side)] + [-x for x in mid] + [0] + [x for x in reversed(mid)] + side
    return flat(geo.loft("s", [under(up, x) for x in xs], None))


def slab(x0, x1, y0, y1, z0, z1):
    return geo.box("s", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def twin(ob):
    new = ob.copy()
    new.data = ob.data.copy()
    geo.bpy.context.collection.objects.link(new)
    return new


def piece(ob, core, mat, *away, keep=None):
    """A hollow piece of the solid `ob`: without the boxes `away`, or only what lies in `keep`."""
    new = twin(ob)
    for box in away:
        geo.cut(new, [box], mat)
    if keep:
        rest, new = geo.part(new, keep, mat)
        geo.bpy.data.objects.remove(rest)
    if core:
        geo.cut(new, [twin(core)], mat)
    return new


def over(x, y):
    """How much higher the top stands at x than at its edge."""
    t = min(1.0, max(0.0, y - 8) / 110.0)
    return CROWN * (1 - (x / (193.5 + 9.0 * t * t * (3 - 2 * t))) ** 2)


def l_cover(mat, half):
    """Top and rear in one L-shaped moulding, swept from side to side with its wall."""
    ys = [8.5, 14, 24, 40, 60, 85, 118, 160, 210, 265, 320, 375, 420, 460, 500]
    yr = back(top(530))
    zs = [390, 350, 304, 260, 210, 166, REARCUT + 0.5]
    loops = []
    for i in range(15):
        x = half * (-1 + 2 * i / 14)
        up = [(y, top(y) + over(x, y)) for y in ys]
        zr = top(yr) + over(x, yr)
        up += [(yr - 4.0, top(yr - 4) + over(x, yr)), (yr - 1.4, zr - 1.0), (yr - 0.3, zr - 3.4)]
        down = [(back(z), z) for z in zs]
        inner = [(a - WALL, b) for a, b in reversed(down)] + [(yr - WALL - 0.4, zr - 7)] + [(y, z - WALL) for y, z in reversed(up[:-2])]
        loops.append([geo.Vector((x, y, z)) for y, z in up + down + inner])
    return geo.loft("topcover", loops, mat)


def rear_plate(mat, half):
    zs = [REARCUT - 0.5, 100, 70, 40, FOOT]
    out = [(back(z), z) for z in zs]
    pts = out + [(y - WALL, z) for y, z in reversed(out)]
    return geo.prism("rearplate", pts, "x", -half, half, mat)


SLOTS = [(-167 + 5.96 * i) for i in range(57)]
REARCUT = 111.0


GRILLE = (161.0, 262.0, 524.0)  # opening in the rear half of the top: half width, front, rear


def grille(m):
    """Slatted panel in the top: 54 slots from front to rear, over a lattice of cross bars."""
    c, (w, y0, y1) = m["case"], GRILLE
    ys = [y0 - 0.5, 315, 370, 420, 470, y1 + 0.5]
    parts, n, pitch = [], 54, 5.96
    for i in range(n + 1):
        x = pitch * (i - n / 2)
        a, b = (x - 1.45, x + 1.45) if 0 < i < n else (min(x, -w - 0.5), x + 1.45) if i == 0 else (x - 1.45, w + 0.5)
        loops = []
        for y in ys:
            z = [top(y) + over(q, y) - 1.0 for q in (a, b)]
            loops.append([geo.Vector((a, y, z[0] - 5)), geo.Vector((a, y, z[0])), geo.Vector((b, y, z[1])), geo.Vector((b, y, z[1] - 5))])
        parts.append(geo.loft("slat", loops, c))
    y = y0 + 3
    while y < y1 - 2:
        xs = (-w, -60, 60, w)
        loops = []
        for x in xs:
            z = top(y) + over(x, y) - 6.0
            loops.append([geo.Vector((x, y - 1.0, z)), geo.Vector((x, y, z + 0.9)), geo.Vector((x, y + 1.0, z))])
        parts.append(geo.loft("crossbar", loops, c))
        y += 5.2
    return parts


def covers(m):
    """Side covers, L-shaped top and rear cover, front cover, plate at the lower rear."""
    c = m["case"]
    ob = body(0, c)
    geo.cut(ob, [undercut(0)], c)
    geo.cut(ob, [slab(-300, 300, -10, 600, -40, FOOT)], c)  # open below
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.25)
    bm.to_mesh(ob.data)
    bm.free()
    geo.bevel(ob, 2.6, 3, 60)
    core = body(WALL, None, 0.0)
    geo.cut(core, [undercut(WALL)])
    # each cover: its share of the solid block first, hollowed after, with its half of the gap
    big, e = 700, 0.5
    front = piece(ob, core, c, keep=slab(-POST + 1.5, POST - 1.5, -20, STAND + 12, -20, 175))
    left = piece(ob, core, c, slab(-POST, big, -20, STAND + 13, -20, 176), slab(-SEAM - 0.4, big, -20, big, 170, big), slab(-SEAM - 0.4, big, STAND + 12, big, -21, 171))
    right = piece(ob, core, c, slab(-big, POST, -20, STAND + 13, -20, 176), slab(-big, SEAM + 0.4, -20, big, 170, big), slab(-big, SEAM + 0.4, STAND + 12, big, -21, 171))
    cap, plate = l_cover(c, SEAM - e), rear_plate(c, SEAM - e)
    for x in (ob, core):
        geo.bpy.data.objects.remove(x)
    left.name, right.name, cap.name, plate.name = "side_l", "side_r", "topcover", "rearplate"
    geo.cut(cap, [slab(-GRILLE[0], GRILLE[0], GRILLE[1], GRILLE[2], 380, 520)], c)
    # grille in the slope of the front cover, one slot after the other from side to side
    geo.cut(front, [geo.box("s", (3.4, 46, 80), (x, 91, 100), None, 0) for x in SLOTS], c)
    return left, right, cap, front, plate


def shadows(m):
    """Black stand-ins behind the openings: a sheet under the grille in the top, slivers down the rear seams."""
    w, y0, y1 = GRILLE
    loops = []
    for i in range(9):
        y = y0 - 1 + (y1 - y0 + 1) * i / 8
        line = [(x, top(y) + over(x, y) - 11.5) for x in (-w - 1, -80, 0, 80, w + 1)]
        loops.append([geo.Vector((x, y, z)) for x, z in line] + [geo.Vector((x, y, z - 1)) for x, z in reversed(line)])
    out = [geo.loft("fill_grille", loops, m["void"])]
    zs = [FOOT + 0.5, 40, 70, 100, 166, 210, 260, 304, 350, 390, 402]
    pts = [(back(z) - 0.9, z) for z in zs] + [(back(z) - 9, z) for z in reversed(zs)]
    out += [geo.prism("fill_seam", pts, "x", s * (SEAM - 0.05) - 0.42, s * (SEAM - 0.05) + 0.42, m["void"]) for s in (-1, 1)]
    pts = [(back(z) - WALL - 0.6, z) for z in zs] + [(back(z) - WALL - 2, z) for z in reversed(zs)]
    y = back(REARCUT) - WALL
    out.append(geo.box("fill_rail", (2 * SEAM, 1.2, 16), (0, y - 1.6, REARCUT - 8), m["void"], 0))
    return out + [geo.prism("fill_strip", pts, "x", s * SEAM - 6, s * SEAM + 6, m["void"]) for s in (-1, 1)]


def lock(m):
    """Raised ring with its plug low on the right flank (parts catalogue Fig 1, items 6 and 5A)."""
    y, z = 146.0, 227.0
    ring = geo.cylinder("lockring", 12.6, 198.0, 204.6, "x", m["case"], (y, z), 32, 1.0)
    geo.cut(ring, [geo.cylinder("s", 9.0, 202.4, 210.0, "x", None, (y, z), 28)], m["case"])
    return [ring, geo.cylinder("lockplug", 8.7, 200.0, 204.2, "x", m["steel"], (y, z), 28, 1.8)]


# --- casting, panel and tube ---------------------------------------------------------


OPEN = (294.0, 230.0, 331.0)  # opening in the panel at its corners: width, height, middle; its sides bow outward
LIP = (270.0, 208.0, 330.5)  # what is seen of the glass, bowed on all four sides


def casting(m):
    """White rim: the edge of the aluminium casting that carries the tube."""
    at = lambda d, y, r=8.0: geo.xz(panel_line(d, r), y)  # noqa: E731
    loops = [at(7.0, 40), at(7.6, 8.0), at(8.3, 7.6), at(8.6, 5.5), at(8.6, 1.5), at(7.8, -1.0), at(6.0, -2.4),
             at(3.6, -2.7), at(1.8, -2.0), at(0.7, -0.4), at(0.4, 1.4), at(0.4, 40)]  # fmt: skip
    return geo.loft("rim", loops, m["rim"], closed=True)


def tube_at(x, z):
    return geo.tube_y(x, z, CZ, APEX, RADIUS)


def opening(d, y, seg=5, n=8, r=13.0):
    return [geo.Vector((x, y, z)) for x, z in barrel(OPEN[0] + 2 * d, OPEN[1] + 2 * d, max(r + d, 2), 0, OPEN[2], 4.8, 0.6, seg, n)]


def lip(d, off, seg=5, n=8):
    """Line `d` outside the visible edge of the glass, `off` behind its surface."""
    return [geo.Vector((x, tube_at(x, z) + off, z)) for x, z in barrel(LIP[0] + 2 * d, LIP[1] + 2 * d, 13.0 + d, 0, LIP[2], 6.0, 5.0, seg, n)]


def panel(m):
    """Black face with its funnel; the inner lip follows the curve of the glass."""
    out = [geo.xz(panel_line(d), y) for d, y in ((0, 14), (0, 0.8), (-0.8, 0.0))]
    loops = [*out, opening(2.2, 0.0), opening(0.9, 0.35), opening(0, 1.4), lip(0.4, -1.6), lip(0, -0.5), lip(2.4, 4), opening(4, 14)]
    return geo.loft("panel", loops, m["panel"], closed=True)


def carrier(m):
    """What holds the display up once the covers are off: two cast brackets on a pressed pan. Simplified from photos of the inside."""
    prof = [(14, 218), (14, 176), (60, 181), (232, 186), (232, 191), (74, 214)]
    parts = [geo.prism("bracket", prof, "x", *sorted((s * 178.5, s * 184.5)), m["cast"], 0.8, 1) for s in (-1, 1)]
    parts.append(geo.box("pan", (357, 100, 2.4), (0, 184, 186), m["chrome"], 0.6, 1))
    parts += [geo.box("upright", (2.4, 30, 172), (s * 176, 217, 14.5), m["chrome"], 0.6, 1) for s in (-1, 1)]
    return parts


def tube(m):
    return geo.crt_face(290, 227, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 10)


def flat_mark(m, arts, name, h, x, y, z):
    return mark(m, arts, name, h, (x, y, z))


def controls(m, arts, pan):
    """What sits in the black face. x and z of every item come from the three-photo fit."""
    d, parts = m["dark"], []
    # left: window of the two lights, the recess of the mains switch, the model plate
    geo.cut(pan, [slab(-185.8, -166.8, -5, 0.6, 360.3, 386.3)], m["panel"])
    parts.append(flat_mark(m, arts, "lights", 26, -176.3, 0.45, 373.3))
    rec = geo.prism("s", geo.rrect(19, 64.5, 5, 5, -176.3, 298), "y", -5, 7, None)
    geo.cut(pan, [rec], m["panel"])
    parts.append(geo.cylinder("lamp", 2.7, -1.2, 6.9, "y", m["ledoff"], (-179.9, 325.0), 12))
    for n, x in (("1", -180.8), ("2", -171.8)):  # lights 1 and 2 behind their window
        parts.append(geo.cylinder("lens_" + n, 1.25, 0.1, 0.4, "y", m["ledoff"], (x, 378.35), 12))
    prof = [(6.9, 308.5), (-0.8, 308.5), (1.6, 291.5), (-4.6, 274.5), (6.9, 274.5)]  # pressed at the top: on
    rock = geo.prism("rocker", prof, "x", -181.6, -170.0, m["red"], 0.7, 2)
    parts.append(rock)
    n = 24
    up = [geo.Vector((0, -0.8 + 2.4 * i / n * 2 if i <= n // 2 else 1.6 - 6.2 * (i - n // 2) / (n // 2), 308.5 - 34 * i / n)) for i in range(n + 1)]
    parts.append(geo.wrap_decal("d_rocker", lambda u, v: (-175.8 + 11.6 * u, up[round((0.5 - v) * n)].y - 0.12, 291.5 + 34 * v),
                                m["decal"], arts["rocker"][0], 1, n))  # fmt: skip
    geo.cut(pan, [slab(-181.3, -155.3, -5, 0.6, 216.7, 238.2)], m["panel"])
    parts.append(flat_mark(m, arts, "model", 21.5, -168.3, 0.45, 227.45))
    # top: the badge
    parts.append(geo.box("badge", (25.5, 1.4, 15), (0, 0.1, 451.5), d, 0.4, 2))
    parts.append(flat_mark(m, arts, "badge", 15, 0, -0.65, 459))
    # right: blank window, module with two rockers, two knobs
    x = 169.6
    geo.cut(pan, [slab(x - 9.25, x + 9.25, -5, 0.8, 332.0, 359.5)], m["panel"])
    parts.append(geo.box("blank", (17.7, 1.0, 26.7), (x, 0.55, 332.4), m["panel"], 0.3, 1))
    geo.cut(pan, [slab(x - 9.25, x + 9.25, -5, 0.6, 277.3, 331.3)], m["panel"])
    parts.append(flat_mark(m, arts, "module", 54, x, 0.45, 304.3))
    for z in (317.6, 289.4):
        prof = [(0.6, z + 5.8), (-1.6, z + 5.6), (-2.2, z + 1.5), (-3.8, z - 4.6), (-3.4, z - 5.6), (0.6, z - 5.8)]
        parts.append(geo.prism("switch", prof, "x", x - 5.6, x + 5.6, m["blue"], 0.4, 2))
        parts.append(geo.box("shade", (12.4, 0.5, 13.4), (x, 0.4, z - 7.2), m["void"], 0))
    for name, z in (("contrast", 243.6), ("bright", 217.0)):
        kx = 165.0
        parts.append(geo.cylinder("collar", 8.4 if name == "contrast" else 7.0, -5.0 if name == "contrast" else -1.6, 1.0, "y", d, (kx, z), 28, 0.8))
        parts.append(geo.cylinder("knob", 6.1, -18.0, 0.0, "y", d, (kx, z), 28, 0.7))
        parts.append(flat_mark(m, arts, name, 11.4, kx + 0.07, -18.12, z + 0.05))
        # (the print is a hair off centre: a ray through the very middle slips between two faces, and the far bake finds no knob)
        if name == "contrast":  # the lever for the volume of the alarm
            parts.append(geo.box("lever", (4.2, 3.4, 5.5), (kx - 5.2, -2.4, z + 6.0), d, 1.0, 2))
    return parts


# --- stand ------------------------------------------------------------------------------


def stand(m, arts):
    """Feet, base sheet with the cable opening, latch of the front cover, plates at the rear."""
    parts = []
    for x in (-184, 184):
        for y in (166, 420):
            parts.append(geo.box("foot", (26, 26, FOOT + 3), (x, y, 0), m["dark"], 1.5, 2))
    base = geo.box("base", (392, 296, 1.2), (0, 312, FOOT + 1), m["chrome"], 0)
    geo.cut(base, [slab(-178, -127, 150, 226, 5, 25)], m["chrome"])
    parts.append(base)
    return parts


def rear_plates(m, arts):
    away = {"right": (-1, 0, 0), "up": (0, 0.09, 0.995)}
    y = back(353) + 0.12
    return [mark(m, arts, "nameplate", 14, (136, y, 353), **away)]
