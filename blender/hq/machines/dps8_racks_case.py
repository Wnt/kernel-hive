"""The DPS 8/70M cabinet from outside: doors with pressed louvres, operator strip, end panels, top with its grille,
trims, hinges, castors. Cabinet frame of dps8_racks_layout.py. A sheet is drawn in its own axes: u along, v up, d out."""

import geo
import pipeline as pl
from machines import dps8_racks_art as print_art
from machines import dps8_racks_layout as lay
from parts import mark

try:
    import bpy
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
except ImportError:
    bpy = Vector = tessellate_polygon = None

SKIN = 1.2


def materials(a):
    g = {"grain": a}
    m = {
        "white": pl.material("dr_white", "#e6e2dc", 0.5, normal=0.45, **g),
        "door": pl.material("dr_door", "#1a1b20", 0.36, normal=0.4, **g),
        "steel": pl.material("dr_metal", "#c4c5c2", 0.36, 0.8),
        "louvre": pl.material("dr_louvre", "#1a1b20", 0.7, normal=0.4, **g),
        "shade": pl.material("dr_shade", "#08080a", 0.95),
        "decal": pl.material("dr_decal", "#ffffff", 0.5, tex=f"{a}/dps8_racks_decals.png", blend=True),
        "print": pl.material("dr_print", "#ffffff", 0.48, tex=f"{a}/dps8_racks_print.png"),
    }
    m["lettering"] = pl.material("dr_lettering", "#ffffff", 0.48, tex=f"{a}/dps8_racks_print.png", blend=True)  # blended: the bake leaves it out
    m["louvre"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.3  # or the strips shine straight on
    m["shade"].use_backface_culling = True  # black from outside only: from inside an open door one sees out through the louvres
    m["print"]["flat"] = pl.srgb("#1a1a1c")[:3]
    for n, c in print_art.FLAT.items():  # stand-ins; swatch() turns them all into `print`
        m[n[3:]] = pl.material(n, c, 0.48)
    return m


INKED = ("latch", "number", "dps8", "rules")


class Sheet:
    """Faces by their corners and a rough outward direction, so that open sheets keep the right side out."""

    def __init__(self, place):
        self.place, self.at, self.vs, self.fs = place, {}, [], []
        self.zero = place(0, 0, 0)
        self.slot, self.ms = 0, []  # material of the faces being added

    def add(self, pts, out):
        p = []
        for q in pts:
            v = self.place(*q)
            k = tuple(round(c, 3) for c in v)
            if k not in self.at:
                self.at[k] = len(self.vs)
                self.vs.append(v)
            if self.at[k] not in p:
                p.append(self.at[k])
        if len(p) < 3:
            return
        n = Vector((0, 0, 0))
        for i in range(1, len(p) - 1):
            n += (self.vs[p[i]] - self.vs[p[0]]).cross(self.vs[p[i + 1]] - self.vs[p[0]])
        if n.length < 1e-6:
            return
        self.ms.append(self.slot)
        self.fs.append(p if n.dot(self.place(*out) - self.zero) > 0 else p[::-1])

    def ring(self, a, b, outs):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            self.add([a[i], a[j], b[j], b[i]], outs(i))

    def build(self, name, *mats):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.vs, [], self.fs)
        for m in mats:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", self.ms)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        geo.shade(ob)
        return ob


def front(x, y, z):
    return Vector((x, -z, y))


def rear(x, y, z):
    return Vector((x, lay.D + z, y))


def flank(s):
    return lambda u, v, d: Vector((s * (lay.HALF + lay.END + d), u, v))


def plane(s, groups, hole, d, out):
    """Flat ring between an outline, given as its corner groups BR TR TL BL, and a square hole."""
    u0, u1, v0, v1 = hole
    c = [(u1, v0, d), (u1, v1, d), (u0, v1, d), (u0, v0, d)]
    for i, g in enumerate(groups):
        for a, b in zip(g, g[1:], strict=False):
            s.add([a, b, c[i]], out)
        s.add([g[-1], groups[(i + 1) % 4][0], c[(i + 1) % 4], c[i]], out)


def louvres(s, u0, u1, top, n, lean=3.2):
    """Strips at one step, each leaning out at its lower edge, with an open slot of 5.5 mm above it."""
    prof = [(5.5, 0.0), (8.5, lean / 2), (lay.STEP - 0.6, lean)]
    lip = lean - 1.2
    for i in range(n):
        v = top - i * lay.STEP
        for (p, d), (q, e) in zip(prof, prof[1:], strict=False):
            s.add([(u0, v - p, d), (u1, v - p, d), (u1, v - q, e), (u0, v - q, e)], (0, 0.3, 1))
        low = v - lay.STEP
        s.add([(u0, low + 0.6, lean), (u1, low + 0.6, lean), (u1, low, lip), (u0, low, lip)], (0, -1, 0))
        s.add([(u0, v - 5.5, 0), (u1, v - 5.5, 0), (u1, v - 6, -4.5), (u0, v - 6, -4.5)], (0, 1, 0))
        for u, o in ((u0, -1), (u1, 1)):
            s.add([(u, v - 5.5, 0), (u, v - 8.5, lean / 2), (u, low + 0.6, lean), (u, low, lip), (u, low, 0)], (o, 0, 0))


def backing(at, m, holes, both=False):
    """What makes the slots dark: a sheet drawn from outside only, on a door; on an end panel from both sides."""
    out = []
    for u0, u1, v0, v1 in holes:
        for d, o in ((-5, 1), (-6, -1))[: 1 + both]:
            s = Sheet(at)
            s.add([(u0 - 4, v0 - 4, d), (u1 + 4, v0 - 4, d), (u1 + 4, v1 + 4, d), (u0 - 4, v1 + 4, d)], (0, 0, o))
            out.append(s.build("dark", m["shade"]))
    return out


def pan(s, u0, u1, v0, v1, depth, holes, r=3.0, back=24.0, dark=0):
    """Folded sheet: rounded front edge, walls, a flange behind, inner skin. One hole, or two side by side."""
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2

    def loop(inset, d):
        q = geo.rrect(u1 - u0 - 2 * inset, v1 - v0 - 2 * inset, max(r + 1 - inset, 0.4), 2, cu, cv)
        return [(x, z, d) for x, z in q]

    def side(i, k=1.0):
        a = [(1, 0), (0, 1), (-1, 0), (0, -1)][(i // 3) % 4] if i % 3 == 2 else [(1, -1), (1, 1), (-1, 1), (-1, -1)][i // 3]
        return (a[0] * k, a[1] * k, 0.4 * k)

    edge = [loop(i, -d) for i, d in geo.edge_arc(r, 3)]
    rings = [*edge, loop(0, -depth)]
    for n, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
        s.slot = dark if n >= 2 else 0  # the gap between two doors stays dark
        s.ring(a, b, side)
    s.slot = 0
    inner = [loop(0, -depth), loop(back, -depth)]
    s.ring(*inner, lambda i: (0, 0, -1))
    s.ring(inner[1], loop(back, -depth + SKIN), lambda i: tuple(-q for q in side(i)))
    s.ring(loop(back, -depth + SKIN), loop(SKIN, -depth + SKIN), lambda i: (0, 0, 1))
    s.ring(loop(SKIN, -depth + SKIN), loop(SKIN, -SKIN), lambda i: tuple(-q for q in side(i)))
    for lp, d, out in ((edge[0], 0.0, (0, 0, 1)), (loop(SKIN, -SKIN), -SKIN, (0, 0, -1))):
        g = [lp[i : i + 3] for i in range(0, 12, 3)]
        if len(holes) == 1:
            plane(s, g, holes[0], d, out)
        else:
            top, bot = [(cu, lp[5][1], d)], [(cu, lp[0][1], d)]
            plane(s, [g[0], g[1], top, bot], holes[1], d, out)
            plane(s, [bot, top, g[2], g[3]], holes[0], d, out)
    for h in holes:
        c = [(h[1], h[2]), (h[1], h[3]), (h[0], h[3]), (h[0], h[2])]
        for i, o in enumerate(((-1, 0, 0), (0, -1, 0), (1, 0, 0), (0, 1, 0))):
            a, b = c[i], c[(i + 1) % 4]
            s.add([(*a, 0), (*b, 0), (*b, -SKIN), (*a, -SKIN)], o)


def door(m, side, behind=False):
    """side -1 left, 1 right, as seen from the front; the rear doors are the same parts mirrored."""
    a, b, z0, z1, depth = lay.DOOR
    u0, u1 = sorted((side * a, side * b))
    l0, l1 = lay.LOUV[side > 0]
    s = Sheet(rear if behind else front)
    hole = (l0, l1, lay.LOUV_TOP - lay.LOUV_N * lay.STEP, lay.LOUV_TOP)
    pan(s, u0, u1, z0, z1, depth, [hole], dark=1)
    s.slot = 2
    louvres(s, l0, l1, lay.LOUV_TOP, lay.LOUV_N, 1.3)
    out = [s.build("door", m["door"], m["shade"], m["louvre"]), *backing(s.place, m, [hole])]
    at = s.place
    if side > 0:  # bright strip with screws down the free edge, lapping behind the other door (open-02)
        for name, d, t, mat in (("lap", depth, 1.0, "shade"), ("edgestrip", depth + 1.0, 2.0, "steel")):
            c = at(6, z0 + 14, -d - t / 2)
            out.append(geo.box(name, (38, t, z1 - z0 - 28), c, m[mat], 0))
        for i in range(7):
            c = at(14, z0 + 50 + i * (z1 - z0 - 100) / 6, -depth - 3.0)
            y = sorted((c.y, at(0, 0, -depth - 5.0).y))
            out.append(geo.cylinder("stripscrew", 4.5, *y, "y", m["frame"], (c.x, c.z), 8))
        for u in () if behind else (84, 288):  # two shallow ribs from the box down to the louvres (open-02)
            out.append(geo.box("rib", (8, 3, 725), at(u, 635.5, -depth - 1.5), m["door"], 0))
    if side < 0:  # flush latches near the slit, a long lever and its finger piece: only their grooves show
        h0, h1 = lay.HANDLE
        dark, lit = Sheet(at), Sheet(at)
        for v0, v1 in lay.HANDLES:
            cut = v0 + (v1 - v0) * 0.26
            for x0, x1, b0, b1 in ((h0 - 1, h0, v0 - 1, v1 + 1), (h1, h1 + 1, v0 - 1, v1 + 1), (h0 - 1, h1 + 1, v0 - 2, v0), (h0 - 1, h1 + 1, v1, v1 + 2), (h0, h1, cut - 1, cut + 1)):
                dark.add([(x0, b0, 0.25), (x1, b0, 0.25), (x1, b1, 0.25), (x0, b1, 0.25)], (0, 0, 1))
            for b in (v0 - 2.7, v1 - 0.7, cut - 1.7):  # the upper edge under each groove catches a little light
                lit.add([(h0, b, 0.25), (h1, b, 0.25), (h1, b + 0.7, 0.25), (h0, b + 0.7, 0.25)], (0, 0, 1))
        out += [dark.build("latch", m["void"]), lit.build("latch", m["edgelight"])]
    # hinge: a lug on the door, one on the frame, a pin between them
    x = side * (lay.HALF - 20)
    for z in (z0 + 4, z1 - 12):
        c = at(x, z, 0)
        out.append(lug(c.x, c.y, 4, 1 if behind else -1, z, m["frame"]))
    return out


def lug(x, face, back, o, z, mat):
    """Hinge plate, 18 wide with a round end about the pin, 18 before the door face; o is -1 at the front, 1 at the rear."""
    pts = [(x + 9 * a, face + o * (18 + 9 * b)) for a, b in unit(12)[:7]]
    return geo.prism("lug", [*pts, (x - 9, face - o * back), (x + 9, face - o * back)], "z", z, z + 6, mat)


def slab(at, name, u0, u1, v0, v1, d, mat, r=0.6):
    """Low plate standing d proud of a door's face, its front edges eased."""
    s = Sheet(at)
    o = [(u1, v0), (u1, v1), (u0, v1), (u0, v0)]
    i = [(u1 - r, v0 + r), (u1 - r, v1 - r), (u0 + r, v1 - r), (u0 + r, v0 + r)]
    outs = ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))
    for k in range(4):
        j = (k + 1) % 4
        s.add([(*o[k], 0), (*o[j], 0), (*o[j], d - r), (*o[k], d - r)], outs[k])
        s.add([(*o[k], d - r), (*o[j], d - r), (*i[j], d), (*i[k], d)], (outs[k][0], outs[k][1], 0.8))
    s.add([(*p, d) for p in i], (0, 0, 1))
    return s.build(name, mat)


def ink(name, glyphs, spot, mat):
    """Lettering as flat meshes; spot(x, y) puts a point of the drawing (y down) on the cabinet."""
    s = Sheet(lambda x, y, z: Vector((x, y, z)))
    for outline, holes in glyphs:
        loops = [[spot(x, y) for x, y in c] for c in (outline, *holes)]
        flat = [p for lp in loops for p in lp]
        for t in tessellate_polygon(loops):
            s.add([tuple(flat[i]) for i in t], (0, -1, 0))
    return s.build(name, mat)


def ribbon(s, pts, w, spot):
    """Closed line of width w along pts, mitred."""
    n = len(pts)
    a, b = [], []
    for i, p in enumerate(pts):
        q = Vector((p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])).normalized()
        r = Vector((pts[(i + 1) % n][0] - p[0], pts[(i + 1) % n][1] - p[1])).normalized()
        t = Vector((-q.y - r.y, q.x + r.x)).normalized()
        k = w / 2 / max(t.dot(Vector((-q.y, q.x))), 0.4)
        a.append((p[0] + t.x * k, p[1] + t.y * k))
        b.append((p[0] - t.x * k, p[1] - t.y * k))
    for i in range(n):
        j = (i + 1) % n
        s.add([tuple(spot(*c)) for c in (a[i], a[j], b[j], b[i])], (0, -1, 0))


def strip(m, arts, side, word, number, lit):
    """Decorative panel (left door) or operator's panel (right door), with everything on it."""
    p0, p1 = lay.PLATE
    u0 = p0 if side > 0 else -p1
    z0, z1 = lay.STRIP
    d = 3.6
    out = [slab(front, "strip", u0, u0 + p1 - p0, z0, z1, d, m["soft"], 0.8)]

    wide = lay.K * (lay.WIDE if side > 0 else 1.0)

    def spot(x, y, up=0.35):
        return Vector((u0 + x * wide, -d - up, z1 - y * lay.K))

    s = Sheet(lambda x, y, z: Vector((x, y, z)))

    def rule(xa, xb, ya, yb):
        s.add([tuple(spot(*c)) for c in ((xa, ya), (xb, ya), (xb, yb), (xa, yb))], (0, -1, 0))

    t = 0.65
    l1, l2 = lay.LINES
    w = (p1 - p0) / lay.K
    if side < 0:
        k = 0.3
        glyphs = [lay.letter(c) for c in word]
        x = lay.word_start(word)
        for y in (l1, l2):
            rule(5, x - 4, y - t, y + t)
            rule(434, w - 0.5, y - t, y + t)
        rule(5, 5 + 2 * t, l1, l2)
        y0 = (l1 + l2) / 2 - lay.CAP * k / 2
        for (o, holes), gw in glyphs:
            for c in (o, *holes):
                ribbon(s, [(x + a * k, y0 + b * k) for a, b in c], 1.35, spot)
            x += gw * k + 1.8
        g, gw = lay.letter(number)
        k, slim = 0.335, 0.27
        o, *holes = ([(a * slim / k, b) for a, b in c] for c in (g[0], *g[1]))
        glyph = lay.shift((o, holes), 413.5 - gw * slim / 2, (l1 + l2) / 2 - lay.CAP * k / 2, k)
        out.append(ink("number", [glyph], spot, m["red" if number == "B" else "letter"]))
    else:
        e = (p1 - p0) / wide - 2
        rule(0.5, e, l1 - t, l1 + t)
        rule(0.5, lay.GAP[0], l2 - t, l2 + t)
        rule(lay.GAP[1], e, l2 - t, l2 + t)
        rule(e - 2 * t, e, l1, l2)
        out.append(mark(m, arts, "legends", 31.0 * wide, spot(190 + 117, 27.5)))
        for i, x in enumerate(lay.LAMPS):
            c = spot(x, lay.LAMP_Y, 0)
            out.append(geo.cylinder("bezel", 3.6, c.y - 0.9, c.y + 0.2, "y", m["void"], (c.x, c.z), 14))
            red = i < 2
            col = m[("lampred" if red else "green") if lit(i) else ("dimred" if red else "dim")]
            rings = [geo.xz([(c.x + q * a, c.z + q * b) for a, b in unit(12)], c.y - e) for q, e in ((2.3, 0.5), (2.2, 1.9), (1.5, 2.8), (0.5, 3.2))]
            out.append(geo.loft("lamp", rings, col, cap0=False))
        for x0, x1, y0, y1 in (lay.STOP, lay.KEYS):
            out.append(slab(lambda u, v, e: front(u, v, e + d), "keyframe", u0 + x0 * wide, u0 + x1 * wide, z1 - y1 * lay.K, z1 - y0 * lay.K, 1.6, m["void"], 0.5))
        for x0, x1, col in lay.CAPS:
            out.append(geo.box("key", (x1 - x0, 6.5, 20), (u0 + (x0 + x1) / 2 * wide, -d - 1.9, z1 - 65.4), m[col[3:]], 1.3, 2))
    out.append(s.build("rules", m["rule"]))
    return out


def unit(n):
    import math

    return [(math.cos(math.tau * i / n), math.sin(math.tau * i / n)) for i in range(n)]


def badge(m):
    """The blue panel with DPS 8, on the CPU's right door."""
    p0, p1 = lay.PLATE
    z0, z1 = lay.BLUE
    return [slab(front, "blue", p0, p1, z0, z1, 3.0, m["blue"], 0.5),
            ink("dps8", lay.dps8(), lambda x, y: Vector((p0 + x * lay.WIDE * lay.K, -3.35, z1 - y * lay.K)), m["ink"])]  # fmt: skip


def top(m):
    """Roof sheet with folded front and rear edges and the exhaust slots; one a cabinet."""
    w = lay.HALF - 0.6
    s = Sheet(lambda x, y, z: Vector((x, y, z)))
    f, h = lay.TRIM, lay.H
    prof = [(f + 22, h - 31), (f + 1.2, h - 31), (f, h - 29.8), (f, h - 4), (f + 1.2, h - 1.2), (f + 4, h)]
    outs = [(0, 0, -1), (0, -1, -1), (0, -1, 0), (0, -1, 0.5), (0, -0.5, 1)]
    for (p, q), o in zip(zip(prof, prof[1:], strict=False), outs, strict=True):
        s.add([(-w, *p), (w, *p), (w, *q), (-w, *q)], o)
        s.add([(-w, lay.D - p[0], p[1]), (w, lay.D - p[0], p[1]), (w, lay.D - q[0], q[1]), (-w, lay.D - q[0], q[1])], (0, -o[1], o[2]))
    x0, x1, y0, y1, n = lay.GRILLE
    a, b = f + 4, lay.D - f - 4
    step = (x1 - x0) / n
    up = (0, 0, 1)
    for q in ([(-w, a), (w, a), (w, y0), (-w, y0)], [(-w, y1), (w, y1), (w, b), (-w, b)], [(-w, y0), (x0, y0), (x0, y1), (-w, y1)], [(x1, y0), (w, y0), (w, y1), (x1, y1)]):
        s.add([(*p, h) for p in q], up)
    for i in range(n):
        c = x0 + step * (i + 0.5)
        l, r = c - 5, c + 5
        for u, v in ((x0 + step * i, l), (r, x0 + step * (i + 1))):
            s.add([(u, y0, h), (v, y0, h), (v, y1, h), (u, y1, h)], up)
        s.add([(l, y0, h), (l, y1, h), (l, y1, h - 9), (l, y0, h - 9)], (1, 0, 0))
        s.add([(r, y0, h), (r, y1, h), (r, y1, h - 9), (r, y0, h - 9)], (-1, 0, 0))
        s.add([(l, y0, h), (r, y0, h), (r, y0, h - 9), (l, y0, h - 9)], (0, 1, 0))
        s.add([(l, y1, h), (r, y1, h), (r, y1, h - 9), (l, y1, h - 9)], (0, -1, 0))
    return [s.build("roof", m["white"]), geo.box("fill_roof", (854, 580, 2), (0, (y0 + y1) / 2, h - 24), m["void"], 0)]


def end_panel(m, s):
    p = Sheet(flank(s))
    holes = [(a, b, lay.VENT_TOP - lay.VENT_N * lay.STEP, lay.VENT_TOP) for a, b in lay.VENTS]
    pan(p, lay.TRIM, lay.D - lay.TRIM, lay.FOOT, lay.H, lay.END - 2, holes, 4.0, 18)
    for a, b in lay.VENTS:
        louvres(p, a, b, lay.VENT_TOP, lay.VENT_N)
    return [p.build("endpanel", m["white"]), *backing(p.place, m, holes, True)]


def chassis(m):
    """Frame of square tube, seal over the doors, lower trims, frame lugs of the hinges, castors, levelling pads."""
    h, k = lay.HALF, m["frame"]
    out = []

    def bar(x0, x1, y0, y1, z0, z1, mat=k, n="frame", r=0.0):
        out.append(geo.box(n, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1))

    for s in (0, 1):
        def yy(a, b, s=s):
            return (lay.D - b, lay.D - a) if s else (a, b)

        for x in (-1, 1):
            bar(*sorted((x * (h - 48), x * h)), *yy(66, 114), 127, 1809)  # posts touch, or light shows between two cabinets
        bar(1 - h, h - 1, *yy(66, 114), 127, 177)
        bar(1 - h, h - 1, *yy(66, 114), 1781, 1809)
        bar(2 - h, h - 2, *yy(17, 114), 1810, 1822)
        t = lay.TRIM
        c = [(t + 3, 90), (t + 50, 90), (t + 50, 105), (t + 48.4, 105), (t + 48.4, 91.6), (t + 3.7, 91.6), (t + 1.6, 93.7), (t + 1.6, 119.3), (t + 3.7, 121.4), (t + 54, 121.4),
             (t + 54, 123), (t + 3, 123), (t, 120), (t, 93)]  # fmt: skip
        if s:
            c = [(lay.D - y, z) for y, z in c]
        out.append(geo.prism("trim", c, "x", 0.6 - h, h - 0.6, m["white"]))
        for x in (-1, 1):
            c = x * (h - 20)
            for z in (124.4, 1809.6):
                out.append(lug(c, lay.D * s, 62, 1 if s else -1, z, k))
            for z0, z1 in ((130, 138.5), (1801, 1810)):
                yc = sum(yy(-19, -17)) / 2
                out.append(geo.cylinder("pin", 5, z0, z1, "z", m["frame"], (c, yc), 8))
    for x in (-1, 1):
        bar(*sorted((x * (h - 48), x * (h - 1))), 114, lay.D - 114, 127, 177)
        for y in (lay.CASTOR[1], lay.D - lay.CASTOR[1]):
            cx = x * lay.CASTOR[0]
            bar(cx - 24, cx + 24, y - 24, y + 24, 80, 127, n="fork")
            out.append(geo.cylinder("wheel", 38.5, cx - 15, cx + 15, "x", m["cap"], (y + 14, 38.5), 18, 2))
            out.append(geo.cylinder("hub", 14, cx - 17, cx + 17, "x", m["steel"], (y + 14, 38.5), 12))
        for y in (lay.PAD[1], lay.D - lay.PAD[1]):
            cx = x * lay.PAD[0]
            out.append(geo.cylinder("stem", 6, 9, 127, "z", m["frame"], (cx, y), 6))
            out.append(geo.cylinder("pad", 18.5, 0, 9, "z", m["frame"], (cx, y), 12))
    out.append(geo.box("floor", (2 * h - 100, lay.D - 230, 3), (0, lay.D / 2, 129), k, 0))
    return out
