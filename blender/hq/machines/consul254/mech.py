"""Platen, paper bail, type basket and ribbon of the Consul 254."""

import math

import bits
import geo
from machines.consul254 import layout as lay
from parts import wide

N = 46  # type bars


def turn(at, a, r):
    """Point r from the platen's axis, a degrees round it (0 behind, 90 above, 180 in front)."""
    y, z = at
    return y + r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))


def path():
    """The sheet in (y, z) from the line being typed to its upper end: round the platen, up over the wire, bending back."""
    y, z, r = lay.PLATEN
    r += 0.5
    out = [turn((y, z), a, r) for a in range(180, lay.LEAVE - 1, -5)]
    a = lay.LEAVE - 90.0  # direction of travel, degrees above the horizontal
    p = out[-1]
    for i in range(34):
        step = 6
        if i > 6:
            a -= 1.75
        p = (p[0] + step * math.cos(math.radians(a)), p[1] + step * math.sin(math.radians(a)))
        out.append(p)
    return out


def length(pts=None):
    pts = pts or path()
    return sum(math.dist(a, b) for a, b in zip(pts, pts[1:], strict=False))


def paper(m):
    """One sheet, v even along its length: v = 0 at the typed line (Blender), 1 at the end that came out first."""
    pts = path()
    n = 40
    total = length(pts)

    def at(u, v):
        want, k = (v + 0.5) * total, 0
        while k < len(pts) - 2 and want > math.dist(pts[k], pts[k + 1]):
            want -= math.dist(pts[k], pts[k + 1])
            k += 1
        t = min(1, want / math.dist(pts[k], pts[k + 1]))
        return geo.Vector((u * lay.PAPER, *(p + (q - p) * t for p, q in zip(pts[k], pts[k + 1], strict=True))))

    return geo.wrap_decal("paper", at, m["paper"], (0, 0, 1, 1), 1, n)


def platen(m, arts):
    y, z, r = lay.PLATEN
    w = lay.PLATEN_HALF
    out = [geo.cylinder("platen", r, -w, w, "x", m["rubber"], (y, z), 40, 1)]
    k = bits.Kit(arts["flat"])
    k.at(0, y, z)
    k.tube([(6, -lay.COVER[1] - 3), (6, lay.COVER[1] + 3)], "bright", "x", 12)
    k.at()
    under = [turn((y, z), a, r + 0.5) for a in range(180, 290, 9)] + [(96, 142), (150, 118)]  # the rest of the sheet, round the platen and out behind
    q = lay.PAPER / 2
    for a, b in zip(under, under[1:], strict=False):
        n = k._add([(-q, *a), (q, *a), (q, *b), (-q, *b)])
        k.poly([n, n + 1, n + 2, n + 3], "white")
        k.poly([n + 3, n + 2, n + 1, n], "white")
    for s in (-1, 1):  # end plates of the carriage
        pts = [(38, 122), (38, 150), (52, 190), (100, 199), (120, 180), (120, 122)]
        n = [k._add([(s * x, *p) for p in pts]) for x in (164.2, 166)]
        k.poly(list(range(n[0], n[0] + 6)), "steel")
        k.poly(list(range(n[1], n[1] + 6)), "steel")
        for i in range(6):
            j = (i + 1) % 6
            k.poly([n[0] + i, n[0] + j, n[1] + j, n[1] + i], "steel")
    k.box(332, 5, 14, "bright", y=43, z=120)  # front rail
    k.box(332, 4, 6, "steel", y=39, z=127)
    k.box(332, 40, 6, "iron", y=80, z=116)
    for s in (-1, 1):
        k.at(s * 100, 40, 137).tube([(2.6, -26), (3.4, -25), (3.4, 25), (2.6, 26)], "steel", "x", 10)
        for i in range(12):
            k.at(s * 62 + (i - 6) * 1.7, 40, 137).tube([(3, 0), (3.8, 0.5), (3, 1)], "bright", "x", 8)
        k.at()
    out.append(k.make("carriage_iron", m["flat"]))
    for s in (-1, 1):  # clear holders that keep a card against the platen
        yy, zz = turn((y, z), 176, r + 3)
        x = s * 48
        out.append(wide(m, arts, "holder", 60, (x, yy - 1.5, zz + 3), (1, 0, 0), (0, 0.22, 1)))
        glass = geo.box("holder", (60, 1.2, 23), (x, yy - 0.5, zz - 8.5), m["clear"], 0.4, 1)
        geo.move(glass, (0, 0, 0), (-12, 0, 0), (0, yy, zz + 3))
        out.append(glass)
    return out


PIVOT = (98, 192)


def bail(m, arts):
    """The bar with the scale and two rubber rollers, and the bar over which the sheet is torn, on two bright arms."""
    out = []
    by, bz = 42, 171
    bar = geo.box("bail_bar", (322, 2, 8.4), (0, by, bz - 4.2), m["bright"], 0.6, 1)
    geo.move(bar, (0, 0, 0), (-32, 0, 0), (0, by, bz))
    out.append(bar)
    c, s = math.cos(math.radians(32)), math.sin(math.radians(32))
    out.append(wide(m, arts, "bail", 300, (0, by - 1.25 * c, bz + 1.25 * s), (1, 0, 0), (0, s, c)))
    for x in (-88, 88):
        out.append(geo.cylinder("bail_roller", 8.2, x - 12, x + 12, "x", m["black"], (by, bz), 20, 1.6))
    tear = [(52, 189.5), (54, 194.5), (58.5, 197.5), (65, 199), (64.4, 201.2), (57, 200), (52.4, 196), (50.4, 190)]
    out.append(geo.prism("bail_tear", tear, "x", -161, 161, m["bright"]))
    for sx in (-1, 1):
        arm = [(38, 166), (36, 175), (46, 194), (64, 204), (88, 205), (102, 197), (100, 186), (88, 194), (66, 196), (52, 188), (46, 172), (46, 167)]
        out.append(geo.prism("bail_arm", arm, "x", sx * 160.5, sx * 163.5, m["bright"], 0.8, 1))
    return out


def levers(m, arts):
    """Grey levers and keys on the covers: line spacing with its plate, tabulator and margin keys, release of the paper."""
    a, b = lay.COVER
    x = -(a + b) / 2
    out = [geo.box("top_key", (20, 17, 13), (x + 2, 86, 201), m["key"], 3, 2), geo.box("top_key", (20, 17, 13), (-x - 2, 92, 202), m["key"], 3, 2)]
    out.append(wide(m, arts, "steps", 12, (x + 7, 47.6, 191.4), (1, 0, 0), (0, 16, 12)))
    out.append(geo.prism("lever_steps", [(40, 188), (38, 197), (44, 202), (52, 199), (56, 194)], "x", x + 15, x + 20, m["key"], 1.2, 2))
    for s in (-1, 1):
        out.append(geo.prism("lever_margin", [(122, 200), (118, 212), (124, 217), (136, 209), (142, 200)], "x", s * 176, s * 190, m["key"], 2, 2))
    release = [geo.prism("release", [(100, 199), (92, 216), (96, 221), (103, 219), (112, 199)], "x", 196, 205, m["key"], 2, 2)]
    return out, release


def bars(m, arts):
    """The type basket: slotted segment, 46 bars lying back towards the typist, their heads in a row."""
    k = bits.Kit(arts["flat"])
    cx, cy, cz = lay.BASKET
    dn = geo.Vector(lay.DOWN)
    up = geo.Vector((0, dn.z, -dn.y))  # normal of the lying bars, away from the base
    c = geo.Vector((cx, cy, cz))
    ex = geo.Vector((1, 0, 0))

    def at(a, r, h):
        t = math.radians(a)
        return c + (ex * math.cos(t) + dn * math.sin(t)) * r + up * h

    lo, hi = 24, 156

    def ring(r0, r1, h0, h1, col, n=26):
        for i in range(n):
            a, b = (lo - 6 + (hi - lo + 12) * (i + q) / n for q in (0, 1))
            q = k._add([at(a, r0, h1), at(b, r0, h1), at(b, r1, h1), at(a, r1, h1), at(a, r0, h0), at(b, r0, h0), at(b, r1, h0), at(a, r1, h0)])
            for f in ((0, 1, 2, 3), (4, 5, 1, 0), (3, 2, 6, 7), (7, 6, 5, 4)):
                k.poly([q + j for j in f], col)

    ring(25, 33, -14, 2, "dull")
    ring(33, 48, -14, -3.5, "bar")
    ring(74, 80, -15, -6, "iron")
    ring(97, 103, -11, -4, "steel")
    for i in range(N + 1):
        a = lo - 1.5 + (hi - lo + 3) * i / N
        n = k._add([at(a - 0.6, 33, -3.3), at(a + 0.6, 33, -3.3), at(a + 0.42, 48, -3.3), at(a - 0.42, 48, -3.3)])
        k.poly([n, n + 1, n + 2, n + 3], "slot")
    for i in range(N):
        a = lo + (hi - lo) * i / (N - 1)
        for r0, r1, h0, h1, w, col in ((34, 97, -5, -1, 0.55, "steel"), (95, 105, -5, 3.5, 1.25, "bright"), (99, 106, 3.5, 5.4, 1.5, "dull")):
            t = math.radians(a)
            side = (-ex * math.sin(t) + dn * math.cos(t)) * w
            p = [at(a, r, h) + side * s for r in (r0, r1) for h in (h0, h1) for s in (-1, 1)]
            n = k._add(p)
            for f in ((2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3), (4, 6, 7, 5), (0, 1, 3, 2)):
                k.poly([n + j for j in f], col)
    for a in (40, 65, 90, 115, 140):
        p = at(a, 29, 2)
        k.at(*p, 0, 0, math.degrees(math.atan2(-up.y, up.z))).screw(2.4, 0, 1)
    k.at()
    # guide of the types and the ribbon at the typed line
    k.box(26, 2, 24, "iron", y=44, z=132)
    for s in (-1, 1):
        k.box(5, 3, 13, "bright", x=s * 5.5, y=42.5, z=152, taper=0.8)
        k.wire([(s * 15, 42, 150), (s * 13, 44, 172), (s * 8, 46, 178)], 0.8, "steel", 5)
        k.wire([(s * 60, 34, 140), (s * 40, 38, 158)], 1.4, "bright", 5)
    return [k.make("bits_basket", m["flat"], 30)]


def ribbon(m, arts):
    """Two spools with the ribbon and the arms that lead it to the typed line."""
    k = bits.Kit(arts["flat"])
    x0, y0, z0 = lay.SPOOL[1]
    for s in (-1, 1):
        k.at(s * x0, y0, z0)
        k.tube([(29, 0), (30.5, 0.4), (30.5, 1.2), (29, 1.6), (24, 1.7), (24, 13.6), (29, 13.7), (30.5, 14), (30.5, 14.8), (29, 15.2), (13, 15.2), (12, 14.4), (3, 14.4), (3, 17), (1.8, 18.2)], "black", "z", 30)
        k.tube([(2.6, 14.5), (2.6, 18), (1.6, 18.6)], "white", "z", 10)
        for i in range(5):
            t = math.radians(72 * i + 20)
            k.box(4, 4, 0.12, "deep", x=8 * math.cos(t), y=8 * math.sin(t), z=14.5)
        k.box(0.8, 40, 0.1, "iron", z=15.2)
        k.at(s * x0, y0, 96).tube([(4, 0), (4, 50)], "steel", "z", 10)
        k.at(s * 78, 24, 128).tube([(2.2, 0), (2.2, 34), (3.4, 34.2), (3.4, 36)], "bright", "z", 8)
        k.at(s * 84, 14, 126).box(20, 12, 3, "steel")
        k.at()
        path = [(s * (x0 - 5), y0 + 23.6), (s * 80, 26.8), (s * 40, 42), (0, 47)]
        for p, q in zip(path, path[1:], strict=False):
            n = k._add([(*p, 148.5), (*q, 148.5), (*q, 159.5), (*p, 159.5)])
            k.poly([n, n + 1, n + 2, n + 3], "ribbon")
            k.poly([n + 3, n + 2, n + 1, n], "ribbon")
    return [k.make("bits_ribbon", m["flat"], 35)]
