"""VAX-11/780 cabinets: sheet metal common to both. Cabinet frame: x from the outer left edge (0) to the viewer's
right, y from the front edge of the end panels (0) to the rear (762), z up from the floor, millimetres.
What was measured, scaled or estimated: sources.md."""

import math

import geo
import pipeline as pl
from parts import mark

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

TOP, DEPTH, END = 1530.0, 762.0, 20.0  # top of the end panels; their thickness
CPU_W, EXP_W = 1181.0, 692.0
DOOR0, DOOR1, DOOR_Y = 109.0, 1423.0, 11.0  # front doors: lower edge, upper edge, face
SLOT, PITCH = 7.1, 12.7
JOINT = 6.0  # dark line between a door and the end panel beside it
UPPER, LOWER = ((1319.0, 1370.5), (1260.0, 1311.5)), ((727.5, 779.0), (668.0, 719.5))  # slot rows, z
BASE0, BASE1, BASE_Y = 59.0, 108.0, 42.0
COVER0, COVER1, COVER_Y = 1482.5, 1525.5, 17.0  # blue front edge of the top cover
STRIP0, STRIP1, STRIP_Y = 1433.0, 1478.0, 21.0
LOGO_Z = 1456.0  # middle height of the word marks and of the control panel


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#cbc8c0", 0.5, normal=0.5, **g),
        "blue": pl.material("blue", "#3a6fac", 0.42, normal=0.5, **g),
        "smoke": pl.material("smoke", "#4a4a50", 0.5),
        "char": pl.material("char", "#55585f", 0.5, normal=0.5, **g),
        "black": pl.material("black", "#131316", 0.6, normal=0.6, **g),
        "zinc": pl.material("zinc", "#b3aa86", 0.45, 0.6),
        "olive": pl.material("olive", "#4a4632", 0.5, 0.3),
        "gap": pl.material("gapside", "#15140f", 0.7),
        "steel": pl.material("steel", "#b8b8ba", 0.34, 0.9),
        "void": pl.material("vaxvoid", "#030303", 1.0),
        "plain": pl.material("plain", "#ffffff", 0.45, tex=f"{a}/vax780_plain.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/vax780_decals.png", blend=True),
        "table": pl.material("table", "#33251f", 0.45, normal=0.4, **g),
    }
    from machines.vax780_racks import art as vax780_art

    for n, c in vax780_art.PLAIN.items():
        m["p_void" if n == "void" else n] = pl.material("p_" + n, "#%02x%02x%02x" % c, 0.45)
    return m


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def rod(name, rad, y0, y1, x, z, mat, n=16, r=0.0):
    pts = [(x + rad * math.cos(math.tau * i / n), z + rad * math.sin(math.tau * i / n)) for i in range(n)]
    return geo.prism(name, pts, "y", y0, y1, mat, r, 1)


def columns(mid, n, pitch=PITCH):
    return [mid + (i - (n - 1) / 2) * pitch for i in range(n)]


def pan(name, x0, x1, z0, z1, rows, mat, depth=25.0, wall=1.5, r=3.0, lip=12.0, arc=3):
    """Sheet-metal tray, face at y = 0 looking to -y, with slots cut through the sheet. rows = [(z low, z high,
    [slot middles])]; the slots end in half circles of 2 x `arc` segments. wall = 0 leaves out the thickness of the sheet at
    the slots (dark sheets, where it cannot be told); its shadowed part under the upper end is always left out.
    The edge is rolled back to `depth`, then in by `lip`."""
    bm, seen = bmesh.new(), {}

    def v(p):
        k = tuple(round(c, 3) for c in p)
        if k not in seen:
            seen[k] = bm.verts.new(k)
        return seen[k]

    def f(pts):
        vs = []
        for p in pts:
            q = v(p)
            if not vs or q is not vs[-1]:
                vs.append(q)
        if vs[0] is vs[-1]:
            vs.pop()
        bm.faces.new(vs)

    a0, a1, b0, b1, h = x0 + r, x1 - r, z0 + r, z1 - r, SLOT / 2
    bow = [(h * math.sin(t), h - h * math.cos(t)) for t in (math.pi / 2 * i / arc for i in range(arc + 1))]

    def half(x, s, lo, hi):
        q = [(a, lo + b) for a, b in bow] + [(a, hi - b) for a, b in reversed(bow)]
        return [(x + s * a, 0, z) for a, z in q]

    side, low, last = [], b0, []

    def edge(z, xs):
        return [(x, 0, z) for x in xs]

    for lo, hi, xs in sorted(rows):
        side += [lo, hi]
        f([(a0, 0, low), *edge(low, last), (a1, 0, low), (a1, 0, lo), *reversed(edge(lo, xs)), (a0, 0, lo)])
        f([(a0, 0, lo), *half(xs[0], -1, lo, hi), (a0, 0, hi)])
        for p, q in zip(xs, xs[1:], strict=False):
            f([*half(p, 1, lo, hi), *reversed(half(q, -1, lo, hi))])
        f([*half(xs[-1], 1, lo, hi), (a1, 0, hi), (a1, 0, lo)])
        for x in xs if wall else ():
            ring = [*half(x, 1, lo, hi), *reversed(half(x, -1, lo, hi))]
            for i, p in enumerate(ring):
                q = ring[(i + 1) % len(ring)]
                if p == q or min(p[2], q[2]) >= hi - h - 0.01 and p[0] != q[0]:
                    continue
                f([p, q, (q[0], wall, q[2]), (p[0], wall, p[2])])
        low, last = hi, xs
    f([(a0, 0, low), *edge(low, last), (a1, 0, low), (a1, 0, b1), (a0, 0, b1)])
    rim = [(a0, b0, -1, -1), (a1, b0, 1, -1), *((a1, z, 1, 0) for z in side), (a1, b1, 1, 1), (a0, b1, -1, 1),
           *((a0, z, -1, 0) for z in reversed(side))]  # fmt: skip
    prof = [(r * math.sin(t), r * (1 - math.cos(t))) for t in (math.pi / 6 * i for i in range(4))]
    prof += [(r, depth), (r - lip, depth)]
    for (o0, y0), (o1, y1) in zip(prof, prof[1:], strict=False):
        for i, p in enumerate(rim):
            q = rim[(i + 1) % len(rim)]
            f([(p[0] + p[2] * o0, y0, p[1] + p[3] * o0), (q[0] + q[2] * o0, y0, q[1] + q[3] * o0),
               (q[0] + q[2] * o1, y1, q[1] + q[3] * o1), (p[0] + p[2] * o1, y1, p[1] + p[3] * o1)])  # fmt: skip
    for e in bm.faces:
        e.normal_update()
    return _open_sheet(name, bm, mat)


def _open_sheet(name, bm, mat):
    """Like geo._link; an open sheet's normals are settled by its largest face, which must look to -y."""
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    big = max(bm.faces, key=lambda q: q.calc_area())
    if big.normal.y > 0:
        bmesh.ops.reverse_faces(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob)
    return ob


def end_panel(m, side):
    """20 mm tray with a rounded outline and edge; `side` -1 lies at x 0..20, +1 mirrored about x = 0."""
    out = []

    def ring(inset, x):
        w, h = DEPTH - 2 * inset, TOP - 100 - 2 * inset
        rs = [max(q - inset, 1) for q in (28, 30, 30, 28)]
        return geo.yz(geo.rrect(w, h, rs, 8, DEPTH / 2, 100 + h / 2 + inset), x if side < 0 else -x)

    r = 6.0
    loops = [ring(r * (1 - math.sin(t)), r * (1 - math.cos(t))) for t in (math.pi / 8 * i for i in range(5))]
    loops += [ring(0, END), ring(14, END), ring(14, END - 1.5), ring(1.5, END - 1.5), ring(1.5, 2)]
    out.append(geo.loft("endpanel", loops, m["cream"]))
    for z in (300, 800, 1300):  # hat rails inside
        a, b = (2, END - 1) if side < 0 else (1 - END, -2)
        out.append(slab("endrail", a, b, 62, DEPTH - 62, z, z + 40, m["cream"]))
    a, b = (END - 1.6, END - 0.05) if side < 0 else (0.05 - END, 1.6 - END)  # the inner face, seen in the recess over the ledge
    out.append(slab("endface", a, b, 13, STRIP_Y + 8, 1425.5, 1512, m["cream"]))
    return out


def cover(m, x0, x1):
    """Blue top: a sheet with a rounded front edge and a folded rear one; lugs beneath."""
    f, b, t = COVER_Y, DEPTH - 6, 1.5
    top = COVER1

    def path(i):
        r = 9 - i
        arc = [(f + 9 - r * math.sin(q), top - 9 + r * math.cos(q)) for q in (math.pi / 2 * (1 - k / 5) for k in range(6))]
        return [(f + 6, COVER0 + i), (f + i, COVER0 + i), *arc, (b - i, top - i), (b - i, 1505)]

    pts = path(0) + path(t)[::-1]
    ob = geo.prism("cover", pts, "x", x0, x1, m["blue"])
    out = [ob]
    for x in (x0 + 90, x1 - 90):
        for y in (90, DEPTH - 90):
            out.append(slab("lug", x - 12, x + 12, y - 8, y + 8, top - 20, top - t, m["zinc"]))
    return out


def header(m, x0, x1, gap0, gap1, cov0, cov1, end=None):
    """Smoked strip between the cover's edge and a sloping blue ledge, on a blue sheet-metal channel that shows as a narrow lip
    over the strip; dark square near the right end.
    x0, x1: the end panels' inner faces. The strip stops gap0 and gap1 short of them and the cover cov0 and cov1, black
    behind; the ledge does not."""
    s0, s1, e = x0 + gap0, x1 - gap1, end or x1
    k = m["black"]
    y, z = STRIP_Y, STRIP0  # the ledge from behind: a low riser, a groove, a slope of 10 mm, the front face
    ledge = [(y + 4, z - 8.2), (y + 4, z + 0.6), (y - 0.9, z + 0.6), (y - 1.3, z), (y - 1.3, z - 0.8), (y - 1.9, z - 0.8), (y - 9.8, z - 3.3), (y - 10.7, z - 3.9),
             (y - 11, z - 4.8), (y - 11, z - 7.4), (y - 10.4, z - 8.2)]  # fmt: skip
    out = [slab("strip", s0, s1, STRIP_Y, STRIP_Y + 4, STRIP0 - 2, STRIP1, m["smoke"]),
           slab("lip", s0, s1, STRIP_Y - 2.5, STRIP_Y + 4, STRIP1 - 0.4, STRIP1 + 2.2, m["blue"], 0.8, 1),
           geo.prism("ledge", ledge, "x", x0 + 0.4, e - 0.4, m["blue"]),
           slab("headback", x0 + 0.4, e - 0.4, STRIP_Y + 4, STRIP_Y + 6, STRIP0 - 7, COVER1 - 4, k),
           slab("headback", x0 + 0.4, e - 0.4, STRIP_Y + 6, STRIP_Y + 40, STRIP0 - 7, STRIP0 - 5, k)]  # fmt: skip
    for a, b in ((x0 + 0.4, x0 + cov0 - 0.4), (x1 - cov1 + 0.4, x1 - 0.4)):  # the slits beside the cover and the strip are black
        if b - a > 2:
            out.append(slab("headside", a, b, COVER_Y + 4, COVER_Y + 6, COVER0, COVER1 - 6, m["void"]))
            out.append(slab("headside", a, b, STRIP_Y + 1.5, STRIP_Y + 3.5, STRIP0, COVER0, m["void"]))
    for a, b in ((x0 + 0.4, x0 + 24), (x1 - 24, x1 - 0.4)):  # seen from above through the slit beside the cover
        out.append(slab("headside", a, b, STRIP_Y + 6, DEPTH - 14, 1500.5, 1501.5, k))
    out.append(slab("patch", s1 - 35, s1 - 14, STRIP_Y - 0.8, STRIP_Y + 1, (STRIP0 + STRIP1) / 2 - 9.5, (STRIP0 + STRIP1) / 2 + 9.5, k, 0.4, 1))
    return out


def joint(x0, x1, z0=BASE1, z1=STRIP0 - 7, rear=False):
    """Black strip behind the line between a door and an end panel; it reaches into the panel's hollow side."""
    y0, y1 = (DEPTH - 37, DEPTH - 34) if rear else (30, 33)
    return (x0, x1, y0, y1, z0, z1)


def latch(m, x, z):
    """Flush lever: plated frame, dark well along the top and down the sides, lever."""
    y, s = DOOR_Y, m["steel"]
    out = []
    w, h = 33.0, 76.0
    loops = [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, max(3 - i, 0.6), 2, x, z), y - d) for i, d in ((0, 0), (0, 1.0), (0.6, 1.6), (4, 1.6), (4, -5))]
    out.append(geo.loft("latch", loops, s, cap0=False, cap1=False))
    out.append(slab("latchwell", x - w / 2 + 3, x + w / 2 - 3, y - 0.5, y + 1, z - h / 2 + 3, z + h / 2 - 3, m["matt"]))
    # one flat plate that fills the frame, its narrower tongue at the top: only the U round the tongue is dark
    prof = [(y + 3, z + 28), (y - 0.6, z + 27), (y - 1.4, z + 24), (y - 1.4, z + 6), (y + 3, z + 6)]
    out.append(geo.prism("lever", prof, "x", x - 10, x + 10, s))
    out.append(slab("lever", x - 12.7, x + 12.7, y - 1.4, y + 3, z - h / 2 + 4.0, z + 8, s, 0.8, 1))
    return out


def lock(m, arts, x, z, y=DOOR_Y, sgn=1):
    out = [rod("lock", 11, y - 2.4, y + 1, x, z, m["steel"], 28, 1.2), rod("lock", 7.4, y - 3.6, y, x, z, m["steel"], 24, 0.6)]
    # its face is round like the plug: a square picture would show its corners
    (u0, v0, u1, v1), _ = arts["lock"]
    ring = [(x + 7.2 * math.cos(math.tau * i / 24), z + 7.2 * math.sin(math.tau * i / 24)) for i in range(24)]
    face = geo.face("d_lock", [(a, y - 3.75, b) for a, b in ring], (0, -1, 0), m["decal"])
    uv, me = pl.layer(face.data, "art").data, face.data
    for lp in me.loops:
        a, _, b = me.vertices[lp.vertex_index].co
        uv[lp.index].uv = (u0 + (u1 - u0) * (0.5 + (a - x) / 20), v0 + (v1 - v0) * (0.5 + (b - z) / 20))
    out.append(face)
    return out


def window(m, arts, x0, x1, z0, z1, y, guard=True):
    """Inside of a slotted field: a black frame, at the rear round an expanded-metal guard."""
    b = m["black"]
    out = [slab("winframe", x0 - 14, x1 + 14, y, y + 4, z0 - 14, z0, b), slab("winframe", x0 - 14, x1 + 14, y, y + 4, z1, z1 + 14, b),
           slab("winframe", x0 - 14, x0, y, y + 4, z0, z1, b), slab("winframe", x1, x1 + 14, y, y + 4, z0, z1, b)]  # fmt: skip
    if not guard:
        return out
    (u0, v0, u1, v1), _ = arts["mesh"]
    fu, fv = min(1, (x1 - x0) / 500), min(1, (z1 - z0) / 150)
    n = max(1, round((z1 - z0) / 150))
    for i in range(n):
        h = (z1 - z0) / n
        rect = (u0, v0, u0 + (u1 - u0) * fu, v0 + (v1 - v0) * min(1, fv if n == 1 else h / 150))
        out.append(geo.decal("guard", x1 - x0, h, ((x0 + x1) / 2, y + 1.5, z0 + h * (i + 0.5)), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    return out


def front_door(m, arts, x0, x1, n, mid, latch_x=None):
    """A full-height door with two slotted fields; `mid` is the middle of its slots."""
    xs = columns(mid, n)
    rows = [(lo, hi, xs) for lo, hi in (*UPPER, *LOWER)]
    out = geo_shift([pan("door", x0, x1, DOOR0, DOOR1, rows, m["cream"])], DOOR_Y)
    a, b = xs[0] - 9, xs[-1] + 9
    for (_, hi), (lo, _) in (UPPER, LOWER):
        out += window(m, arts, a, b, lo - 7, hi + 7, DOOR_Y + 5, False)
    for z in (1075, 380):  # stiffeners across the inside
        out.append(slab("stiffener", x0 + 5, x1 - 5, DOOR_Y + 1.6, DOOR_Y + 20, z, z + 52, m["cream"]))
    if latch_x is not None:
        out += latch(m, latch_x, TOP - 369) + latch(m, latch_x, 372) + lock(m, arts, latch_x, TOP - 429)
        out.append(slab("bolt", latch_x - 14, latch_x + 14, DOOR_Y + 2, DOOR_Y + 24, TOP - 445, TOP - 330, m["steel"], 1, 1))
        out.append(slab("bolt", latch_x - 14, latch_x + 14, DOOR_Y + 2, DOOR_Y + 24, 335, 410, m["steel"], 1, 1))
    return out


def geo_shift(parts, y):
    for p in parts:
        geo.move(p, (0, y, 0))
    return parts


def frame(m, arts, w, x0, x1, bare=False):
    """Zinc-plated frame: posts, head and foot rails, drilled rack rails; black base, channels, feet and casters.
    bare: no end panel on the right; that side, seen in the gap between the cabinets, is near black but for the front edge."""
    z, k, out = m["zinc"], m["black"], []
    lo, hi = BASE1 - 14, 1500.0
    for s, x in ((1, x0 + 2), (-1, x1 - 2)):
        side = m["gap"] if bare and s < 0 else z

        def bar(a, b, y0, y1, z0, z1, r=0.0, mat=None):
            p, q = sorted((x + s * a, x + s * b))  # noqa: B023
            out.append(slab("post", p, q, y0, y1, z0, z1, mat or side, r, 1))  # noqa: B023

        edge = 4 if side is not z else 0
        for y0, y1 in ((46, 48), (706, 708)):  # rack rails, front and rear
            bar(edge, 52, y0, y1, lo, hi, 0, z)
        if edge:
            bar(0, edge, 46, 48, lo, hi, 0, m["olive"])
            bar(0, edge, 706, 708, lo, hi)
            out.append(slab("fill_gap", x1 - 26, x1 - 6.2, 45, 45.9, lo + 2, 1499, side))
            out.append(slab("fill_gap", x1 - 1.6, x1 - 1, 48.5, 706, lo + 2, 1476, side))
        for y0, y1 in ((48, 118), (636, 706)):
            bar(0, 2, y0, y1, lo, hi)
        bar(2, 32, 440, 530, lo, hi, 1.5)
        bar(-1, 24, 47, 707, hi - 58, hi, 1.5)
        bar(-1, 24, 47, 707, lo - 2, lo + 88, 1.5)
        for y0, y1 in ((36, 44), (710, 722)):  # panel hangers at the corners
            for a, b in ((lo + 22, lo + 80), (hi - 52, hi - 6)):
                bar(0, 3, y0, y1, a, b, 1, k)
        rect, asp = arts["holes"]
        if bare and s < 0:  # the right front rack rail stands inside the frame: its holes are 465.1 (19 in rack) from the left rail's
            xh, a, b = x0 + 2 + 42 + 465.1, 340.0, 1396.0
            out.append(slab("post", xh - 9, xh + 33, 46, 48, a - 22, hi - 46, z))
            out.append(slab("post", xh + 31, xh + 33, 48, 118, a - 22, hi - 46, z))
            for lo_, hi_ in ((UPPER[1][0], UPPER[0][1]), (LOWER[1][0], LOWER[0][1])):  # it must not shine through the closed door's slots
                out.append(slab("fill_post", xh - 11, xh + 35, 44.4, 45.6, lo_ - 10, hi_ + 10, m["void"]))
            u0, v0, u1, v1 = rect
            rect = (u0, v0, u0 + (u1 - u0) * (b - a) / 1290, v1)
        else:
            xh, a, b = x + s * 42, lo + 95, lo + 95 + 1290
        out.append(geo.decal("holes", b - a, 1290 / asp, (xh, 45.8, (a + b) / 2), (0, 0, 1), (-1, 0, 0), m["decal"], rect))
    for y0, y1 in ((46, 70), (684, 708)):
        out.append(slab("rail", x0 + 54, x1 - 54, y0, y1, hi - 46, hi, z))
        a, b = (108, 138) if bare and y0 < 100 else (lo, lo + 24)
        out.append(slab("rail", x0 + 54, x1 - 54, y0, y1, a, b, z))
    out.append(slab("floor", x0 + 54, x1 - 54, 70, 684, lo, lo + 2, z))
    out.append(slab("base", x0 - 4, x1 + 4 if x1 < w else w - 6, BASE_Y, BASE_Y + 3, BASE0, BASE1, k))
    for x in (x0 + 26, x1 - 30):
        for y0, y1 in ((BASE_Y + 3, 730),):
            out.append(slab("sidebase", x - 24, x + 28, y0, y1, BASE0 + 4, BASE1 - 14, k))
        for y, ya, yb in ((56, 26, 120), (724, 660, 752)):
            out.append(slab("channel", x - 36, x + 36, ya if y > 400 else 45, yb, 30, BASE0 + 6, k, 2, 1))
            out.append(geo.cylinder("stem", 6, 14, 60, "z", m["steel"], (x, y), 8))
            prof = [(15, 0), (24, 3), (25, 12), (19, 19), (10, 22)]
            loops = [[geo.Vector((x + r * math.cos(math.tau * i / 16), y + r * math.sin(math.tau * i / 16), h)) for i in range(16)] for r, h in prof]
            out.append(geo.loft("foot", loops, k))
        for y in (175, 590):
            out.append(geo.cylinder("caster", 36, x - 14, x + 14, "x", m["rubber"], (y, 36), 20))
            out.append(slab("fork", x - 19, x + 19, y - 22, y + 22, 60, 68, m["steel"]))
            for d in (-19, 16):
                out.append(slab("fork", x + d, x + d + 3, y - 14, y + 14, 26, 62, m["steel"]))
    return out


def rocker_holes():
    """Cutters for the two rockers' openings in the strip."""
    from machines.vax780_racks import art as va

    return [slab("c", x - 7.8, x + 7.8, STRIP_Y - 3, STRIP_Y + 9, LOGO_Z - 18.8, LOGO_Z + 15.8, None) for x in va.SWITCH]


def rocker(m, x, z, y, down):
    """Ivory rocker filling its opening; `down`: the upper half is pressed in and the lower one stands out. Its front face is as
    wide as the body in the middle and narrows toward both ends, so that the sides are bevelled there."""
    out = [slab("housing", x - 7.7, x + 7.7, y + 3, y + 4.2, z - 17.2, z + 17.2, m["ink"])]
    s = -1 if down else 1
    # along the rocker, from the end that stands out: place, half width of the body and of its front face, how far that stands out
    path = [(16.4, 7.1, 6.6, 1.2), (15.6, 7.1, 6.2, 2.4), (11.0, 7.1, 3.9, 8.0), (10.0, 7.1, 3.9, 8.1), (5.0, 7.1, 5.4, 5.4), (0.0, 7.1, 6.9, 3.3),
            (-8.0, 6.2, 5.9, 1.7), (-16.4, 5.0, 4.6, 0.8)]  # fmt: skip
    loops = [[geo.Vector((x + a, y - b, z + s * t)) for a, b in ((-v, -3), (-v, 0.2), (-w, p), (w, p), (v, 0.2), (v, -3))] for t, v, w, p in path]
    out.append(geo.loft("rocker", loops, m["ivory"]))
    return out


def controls(m, arts):
    """Console control panel and the word marks on the CPU strip."""
    from machines.vax780_racks import art as va

    y, zc = STRIP_Y, LOGO_Z
    e = 0.15
    out = [mark(m, arts, "digital", va.BLOCK / arts["digital"][1], (102 + va.BLOCK / 2, y - e, zc))]
    w = 252 * va.K
    x = 102 + (304 - 42) * va.K + w / 2
    # the plate photo: the word spans 23..69, the blocks 13.5..79.5
    out.append(mark(m, arts, "vax", w / arts["vax"][1], (x, y - e, zc + 0.5 * va.K)))
    for n, (a, b) in va.LEGENDS.items():
        (u0, v0, u1, v1), _ = arts[n]
        d = 3 * (u1 - u0) / (b - a)  # 3 mm less at each end: at a distance the neighbour in the atlas bleeds into the edge
        out.append(mark(m, {n: ((u0 + d, v0, u1 - d, v1), (b - a - 6) / va.STRIP)}, n, va.STRIP, ((a + b) / 2, y - e, zc)))
    for i, sx in enumerate(va.SWITCH):
        out += rocker(m, sx, zc - 1.5, y, i == 0)
    for n, lx in va.LAMPS:
        z = zc + va.LAMP_Z
        out.append(rod("lampring", 5.0, y - 0.25, y + 1, lx, z, m["ink"], 18))  # the dark line round the lens
        prof = [(4.7, 0), (4.6, 3.0), (3.9, 3.5)]  # a cap with a rounded rim
        loops = [[geo.Vector((lx + r * math.cos(math.tau * i / 12), y - d, z + r * math.sin(math.tau * i / 12))) for i in range(12)] for r, d in prof]
        lens = geo.loft("lens_" + n.lower(), loops, m["lens_green" if n in ("RUN", "POWER") else "lens_red"], cap0=False)
        out.append(lens)
    k = va.KEY
    prof = [(10.4, -0.5), (10.3, 1.6), (8.9, 4.9), (8.3, 5.5), (7.6, 5.6), (7.1, 5.2), (6.9, 4.2)]  # turned collar round a sunk barrel
    loops = [[geo.Vector((k + r * math.cos(math.tau * i / 32), y - d, zc + r * math.sin(math.tau * i / 32))) for i in range(32)] for r, d in prof]
    out += [geo.loft("key", loops, m["steel"]), mark(m, arts, "barrel", 13.6, (k, y - 4.35, zc))]
    return out
