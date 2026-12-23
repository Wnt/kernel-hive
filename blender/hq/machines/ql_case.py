"""Sinclair QL: the two halves of the case, the keyboard and what the openings show. Millimetres;
x = 0 the left end of the keyboard half, 472 the ribbed right end; y = 0 the front edge, 138 the rear;
z = 0 the underside (the feet reach to -2.5). Sizes and their sources: ql.sources.md."""

import math

import geo
from machines import ql_art as prints
from machines.spectrum_case import raised
from parts import mark

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, D, WALL = 472.0, 138.0, 2.1
LIP, DECK, LEDGE, ROOF = 21.0, 37.5, 33.2, 43.5  # underside of the overhang, keyboard deck, ledge, drive housing
DX1 = 463.0  # right end of the deck
HX0, HX1, HY0, HY1 = 327.0, 451.0, 14.5, 126.8  # drive housing; the ribbed end follows on the right
P = prints.P
GROOVES = [HY1 - P * i for i in range(7)]
KX, KY = 38.1, GROOVES[1]  # rear left corner of the main block of keys
SLOTS = ((342.2, 375.7), (416.0, 449.3))  # Microdrives
BASE = (13.0, 461.5, 12.4, 133.2)
DRAFT = 1.6 / LIP
SER = {"SER1": 266.8, "SER2": 239.8, "CTL1": 213.0, "CTL2": 185.8}


def bx(x0, x1, y0, y1, z0, z1, mat=None, r=0.0, name="t", seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


# --- upper half --------------------------------------------------------------------


def key_field():
    """Outline of the main opening: the number row is longer than the others."""
    x0, x1, x2 = KX - 0.5, KX + 14.5 * P + 0.4, KX + 15 * P + 0.4
    y0, y1, y2 = KY - 5 * P - 0.4, KY - P, KY + 0.4
    return [(x0, y0), (x1, y0), (x1, y1), (x2, y1), (x2, y2), (x0, y2)]


def deck(m):
    lp = lambda i, z, r: geo.xy(geo.rrect(DX1 + 2 * i, D + 2 * i, r, 2, DX1 / 2, D / 2), z)  # noqa: E731
    ob = geo.loft("deck", [lp(0.5, LIP, 0.9), lp(0, DECK - 0.4, 0.7), lp(-0.12, DECK - 0.12, 0.6), lp(-0.4, DECK, 0.5)], m["case"])
    cut = lambda *t: geo.cut(ob, list(t), m["case"])  # noqa: E731
    cut(bx(HX0, 480, -5, HY0 + 5, LEDGE, 60))  # ledge before the drives; it runs on below the housing, whose own front closes the end
    cut(bx(WALL, DX1 - 2, 17, D - WALL, 0, DECK - 2.5))
    cut(bx(WALL, HX0 - 2.5, WALL, 17.4, 0, DECK - 2.5))
    cut(bx(HX0 - 3, DX1 - 2, WALL, 17.4, 0, LEDGE - 2.5))
    cut(bx(HX0 + 2, DX1 - 3, 17.6, HY1 - 2.5, 28, 60))  # under the housing
    fx = KX - 1.363 * P
    cut(bx(fx - 0.4, fx + P + 0.2, KY - 5 * P - 0.4, KY + 0.4, 28, 60), geo.prism("t", key_field(), "z", 28, 60, None))
    ell = [(-3, 10), (0.32, 10), (0.32, DECK - 0.35), (HX0 + 0.5, DECK - 0.35), (HX0 + 0.5, 60), (-3, 60)]
    cut(*(geo.prism("t", ell, "y", y - 0.3, y + 0.3, None) for y in GROOVES))
    n, x0, x1, w = 30, 330.0, 447.3, 1.95
    cut(*(bx(x0 + i * (x1 - x0 - w) / (n - 1), x0 + i * (x1 - x0 - w) / (n - 1) + w, D - WALL - 0.4, D + 3, 24.4, 60) for i in range(n)))
    cut(bx(371.8, 386.9, D - 4, D + 3, 10, 24.2), bx(322.3, 336.8, D - 4, D + 3, 10, 22.6))  # room for the RGB and UHF plugs
    cut(bx(12.0, 13.7, 5.1, 10.5, 30, 60))  # window of the power lamp
    cut(*(bx(x, x + 1.1, 7.0, 11.6, 28, 60) for x in (339.2, 408.6)))
    geo.shade(ob, math.radians(30))
    p = [ob, bx(12.02, 13.68, 5.12, 10.48, 34, DECK - 0.15, m["amber"], 0, "window")]
    p += [bx(x + 0.02, x + 1.08, 7.02, 11.58, 30, LEDGE + 0.05, m["led"], 0, "lamp") for x in (339.2, 408.6)]
    return p


def housing(m):
    """Cover of the two drives, one with the deck in the real moulding."""
    ob = bx(HX0, HX1 + 0.3, HY0, HY1, LEDGE - 0.6, ROOF, m["case"], 0.45, "housing")
    cut = lambda *t: geo.cut(ob, list(t), m["case"])  # noqa: E731
    cut(bx(HX0 + 2, HX1 + 5, HY0 + 2.2, HY1 - 2.2, 20, ROOF - 2.2))
    cut(*(bx(a, b, HY0 - 4, HY0 + 5, 20, 40.3) for a, b in SLOTS))
    cut(*(bx(a, b, HY1 - 5, HY1 + 4, DECK - 0.02, 40.7) for a, b in ((330.4, 352.7), (384.8, 398.6), (410.5, 429.0), (430.2, 440.8))))
    cut(*(bx(HX0 - 3, HX1 + 3, y - 0.3, y + 0.3, ROOF - 0.35, 60) for y in GROOVES[1:6]))
    # the rear face stands on the deck, whose top must not run through the openings
    geo.shade(ob, math.radians(30))
    return ob


def ribs(m):
    """Ribbed right end, 56 ribs over the top and down the end face, between two plain ends."""
    y0, y1, n, z1 = 12.5, 127.5, 56, ROOF - 0.55
    arc = lambda d, r, k=3: [(W - r + (r - d) * math.sin(a), z1 - r + (r - d) * math.cos(a)) for a in (math.pi / 2 * i / k for i in range(k + 1))]  # noqa: E731
    loops = []
    e = 1.5
    pitch = (y1 - y0 - 2 * e) / n
    for i in range(2 * n + 1):
        d = 0.0 if i % 2 else 0.62
        sec = [(HX1, z1 - d), *arc(d, 1.8), (W + 0.3 - d, LIP - 0.4), (W - 2.6, LIP - 0.4), (W - 2.6, z1 - 2.8), (HX1, z1 - 2.8)]
        loops.append(geo.xz(sec, y0 + e + i * pitch / 2))
    ob = geo.loft("ribs", loops, m["case"])
    geo.shade(ob, math.radians(20))
    p = [ob]
    end = [(HX1 - 1.5, LIP - 0.4), (W + 0.3, LIP - 0.4), *reversed(arc(0, 1.8)), (HX1 - 1.5, z1)]
    for a, b in ((y0, y0 + e + 0.02), (y1 - e - 0.02, y1)):
        p.append(geo.prism("ribend", end, "y", a, b, m["case"], 0.3, 1))
    return p


def upper(m, arts):
    p = [*deck(m), housing(m), *ribs(m)]
    p.append(raised("sinclair", arts["sinclair"], (12.0, 111.4, DECK + 0.14), 0.42, m["case"], m["gloss"]))
    p.append(raised("ql", arts["ql"], (434.6, 35.0, ROOF + 0.14), 0.42, m["case"], m["gloss"]))
    y = D + 0.52
    for s, x, z in (("NET", 450.6, 23.0), ("NET", 424.7, 23.0), ("POWER", 401.7, 22.9), ("RGB", 365.6, 22.9), ("UHF", 341.0, 22.9), *((s, x, 23.4) for s, x in SER.items()), ("ROM", 137.0, 24.0)):
        p.append(mark(m, arts, s, arts["h"][s], (x, y, z), (-1, 0, 0)))
    return p


# --- lower half ----------------------------------------------------------------------


def shell(name, mat, inset=0.0):
    x0, x1, y0, y1 = BASE[0] + inset, BASE[1] - inset, BASE[2] + inset, BASE[3] - inset

    def lp(i, z, front=0.0, r=0.8):
        return [Vector((x, y + (front if y < (y0 + y1) / 2 else 0), z)) for x, y in geo.rrect(x1 - x0 - 2 * i, y1 - y0 - 2 * i, r, 2, (x0 + x1) / 2, (y0 + y1) / 2)]

    if inset:
        return geo.loft(name, [lp(1.4, 2.3), lp(0, LIP + 6)], mat)
    return geo.loft(name, [lp(2.6, 0, 6.5), lp(2.0, 0.25, 4.5), lp(1.6, 1.4, 0.2), lp(0, LIP)], mat)


# openings of the rear: x0, x1, z0, z1
HOLES = {"net1": (444.4, 456.2, 5.9, LIP - 0.1), "net2": (418.4, 430.2, 5.9, LIP - 0.1), "power": (395.7, 407.9, 7.0, LIP - 0.1), "rgb": (371.8, 386.9, 8.4, 25), "uhf": (322.3, 336.8, 8.4, 25)}
FEET = [(x, y) for y in (123.7, 27.5) for x in (405.6, 219.7, 43.8)]
SCREWS = [(433.0, 119), (301.0, 117.6), (162.5, 116), (26.7, 115), (431.7, 31), (356.8, 31)]
SLIT = (32.5, 51.0, 109.2, 110.8)


def lower(m, arts):
    ob = shell("lower", m["case"])
    cut = lambda *t, inner="case": geo.cut(ob, list(t), m[inner])  # noqa: E731
    cut(shell("t", None, 2.2))
    cut(bx(5, 18, 18.0, 112.0, 2.6, 30))  # expansion slot, closed by its cover
    cut(*(bx(a, b, 126, 140, c, min(d, 30) if d < 22 else 30) for a, b, c, d in HOLES.values()))
    cut(*(bx(x - 7.4, x + 7.4, 126, 140, 14.0, LIP - 0.6) for x in SER.values()))
    cut(geo.prism("t", geo.rrect(54.8, 13.6, 6.75, 7, 137.6, 11.2), "y", 126, 140, None))
    n, x0, x1, w = 26, 321.5, 426.0, 1.95
    cut(*(bx(x0 + i * (x1 - x0 - w) / (n - 1), x0 + i * (x1 - x0 - w) / (n - 1) + w, 5, 17, 6.8, LIP - 0.4) for i in range(n)))
    cut(bx(455, 470, 103.7, 115.2, 9.6, LIP - 0.5))  # reset button
    # cover of the drive expansion: a joint round it
    cut(geo.prism("t", [(65.6, -2), (65.6, 12.6), (98.9, 12.6), (98.9, -2), (98.5, -2), (98.5, 12.2), (66.0, 12.2), (66.0, -2)], "x", 461.2 - 1.6, 470, None))
    cut(*(bx(448.2, 470, y, y + 0.4, -3, 0.4) for y in (65.6, 98.5)))
    cut(bx(447.8, 448.2, 65.6, 98.9, -3, 0.4))
    cut(*(geo.cylinder("t", 3.4, -3, 1.3, "z", None, q, 18) for q in SCREWS))
    cut(bx(*SLIT, -3, 5))
    ring = [geo.cylinder("t", r, -3, z, "z", None, (228, 70), 28) for r, z in ((8.2, 0.3),)]
    cut(*ring)
    geo.shade(ob, math.radians(30))
    p = [ob, geo.cylinder("disc", 7.9, 0.02, 1, "z", m["case"], (228, 70), 28), geo.cylinder("pip", 1.2, -0.2, 0.5, "z", m["steel"], (228, 70), 10)]
    # flange that closes the overhang from below
    out = lambda x0, x1, y0, y1, z: geo.xy(geo.rrect(x1 - x0, y1 - y0, 0.5, 1, (x0 + x1) / 2, (y0 + y1) / 2), z)  # noqa: E731
    o, i = (2.4, 460.8, 2.4, 135.7), (BASE[0] - 0.3, BASE[1] - 1.2, BASE[2] - 0.3, BASE[3] + 0.3)
    fl = geo.loft("flange", [out(*o, LIP + 0.4), out(*o, LIP + 1.9), out(*i, LIP + 1.9), out(*i, LIP + 0.4)], m["case"], closed=True)
    geo.cut(fl, [bx(a - 0.2, b + 0.2, 132, 140, 10, 40) for a, b, _, d in HOLES.values() if d > 22], m["case"])
    p += [fl, bx(460.0, 469.2, 14.3, 125.7, LIP - 0.2, LIP + 1.3, m["case"], 0, "flange")]
    for x, y in ((425.5, 7.2), (302.5, 7.2), (172, 7.2), (45, 7.2)):
        p += screw(m, x, y, LIP + 0.45, 2.0)
    for x, y in SCREWS:
        p += screw(m, x, y, 0.75, 2.6)
    for x, y in FEET:
        f = [[Vector((x + r * math.cos(a), y + r * math.sin(a), z)) for a in (2 * math.pi * k / 20 for k in range(20))] for r, z in ((1.9, 0.2), (1.9, -2.5), (5.0, -2.5), (5.75, -1.9), (5.75, 0.2))]
        p += [geo.loft("foot", f, m["rubber"], False, False), geo.cylinder("bore", 1.9, -0.9, 0.1, "z", m["void"], (x, y), 12)]
    b = [bx(456, 463.6, 105.0, 115.0, 9.8, 16.4, m["black"], 0.4, "reset", 1)]
    cover = geo.prism("romcover", geo.rrect(52.8, 11.6, 5.75, 7, 137.6, 11.2), "y", 129.4, 132.0, m["case"], 0.35, 2)
    p += [*b, geo.move(cover, rot=(math.degrees(math.atan(DRAFT)), 0, 0), about=(0, 132.0, 11.2))]
    p.append(mark(m, arts, "under", 28.0, (394.6, 94.5, -0.04), (-1, 0, 0), (0, 1, 0)))
    return p


def screw(m, x, y, z, r):
    """Cross-head screw looking down; its face at z."""
    p = [geo.cylinder("screw", r, z, z + 1.2, "z", m["steel"], (x, y), 14, 0.25)]
    return p + [geo.box("cross", (u, v, 0.1), (x, y, z - 0.03), m["void"], 0) for u, v in ((r * 1.25, r * 0.3), (r * 0.3, r * 1.25))]


def expansion_cover(m):
    """Plate over the expansion slot in the left end, flush with the sloping wall."""
    ob = bx(BASE[0], BASE[0] + 2.0, 18.25, 111.75, 2.9, LIP - 0.2, m["case"], 0.25, "cover", 1)
    for v in ob.data.vertices:
        v.co.x += (LIP - v.co.z) * DRAFT
    return [ob]


def fills(m):
    """What the vents, drive slots and wells would show of the inside: darkness."""
    p = [bx(18, 456, 18, 124, 2.8, 27, m["void"], 0, "fill_dark"), bx(HX0 + 4, HX1 + 8, 24, HY1 - 8, 26, ROOF - 3, m["void"], 0, "fill_housing")]
    p.append(bx(318, 456, 124.2, 124.6, 2.8, 34, m["void"], 0, "fill_rear"))
    p.append(bx(100, 456, 124.2, 124.6, 2.8, 22, m["void"], 0, "fill_ports"))
    return p


def drives(m):
    """The mouths of the drives: a floor, side guides and the roller seen in the slot."""
    p = []
    for a, b in SLOTS:
        p.append(bx(a - 0.5, b + 0.5, HY0 + 2.3, HY0 + 9.4, LEDGE - 2.2, LEDGE - 0.4, m["black"], 0, "sill"))
        for x0, x1 in ((a - 1.4, a + 1.2), (b - 1.2, b + 1.4)):
            p.append(bx(x0, x1, HY0 + 2.3, HY0 + 9.4, LEDGE - 0.4, 40.2, m["black"], 0, "guide"))
        p.append(geo.cylinder("roller", 2.2, LEDGE - 0.4, LEDGE + 2.2, "z", m["soft"], (a + 21.5, HY0 + 8.6), 12, 0))
    return p


# --- keyboard -------------------------------------------------------------------------

CAP, TOP, DISH, KN = 39.7, 42.4, 0.8, 22


def stadium(half, i, chord):
    """Round keytop, `half` its length less a radius; the rear side is cut straight. Inset by i."""
    r = prints.R - i
    out = []
    for k in range(KN):
        a = 2 * math.pi * (k + 0.5) / KN
        x, y = r * math.cos(a), min(r * math.sin(a), chord - i)
        out.append((x + math.copysign(half, x), y + prints.LIFT))
    return out


def ell(i, r):
    """ENTER, from the middle of its lower part; the upper part is one key wide."""
    from ports import rounded

    x0, x1, xm = -0.875 * P, 0.875 * P, -0.125 * P
    y0, y1, ym = -P / 2, 1.5 * P, P / 2
    pts = [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (xm + i, y1 - i), (xm + i, ym - i), (x0 + i, ym - i)]
    return rounded(pts, r, 3)


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    plain = arts["plain"]
    for (name, kx, row, w), rect in zip(prints.keys(), arts["keys"], strict=True):
        cx, cy = KX + (kx + w / 2) * P, KY - (row + 0.5) * P
        g = 0.32

        def rings(shape, zs, cx=cx, cy=cy):
            vs = [[bm.verts.new((cx + x, cy + y, z)) for x, y in shape(i)] for i, z in zs]
            n = len(vs[0])
            f = [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for a, b in zip(vs, vs[1:], strict=False) for j in range(n)]
            f.append(bm.faces.new(vs[-1]))
            return f

        if name == "ENTER":
            skirt = lambda i: ell(i, max(0.8 - i * 0.4, 0.2))  # noqa: E731
            disc, deep = (lambda i: ell(1.75 + i, max(5.6 - i, 0.6))), 7.0
        else:
            skirt = lambda i, w=w: geo.rrect(w * P - 2 * i, P - 2 * i, 0.5, 1)  # noqa: E731
            half = w * P / 2 - 1.7 - prints.R
            if name == "SPACE":
                disc = lambda i, h=half: stadium(h + 0.6, i + 1.0, 7.4)  # noqa: E731
            else:
                disc = lambda i, h=max(half, 0.001): stadium(h, i, prints.CHORD)  # noqa: E731
            deep = 6.0
        dish = {"SPACE": 0.35, "ENTER": 0.6}.get(name, DISH)
        base = rings(skirt, ((g, 32.5), (g, CAP - 0.55), (g + 0.55, CAP)))
        bowl = lambda i: TOP - dish * (1 - (1 - min(i / deep, 1)) ** 2)  # noqa: E731
        top = rings(disc, [(-0.25, CAP - 0.05), (0, TOP - 0.45), (0.12, TOP - 0.12), (0.45, TOP), *((i, bowl(i)) for i in ((1.1, 1.9, 2.8, 3.8, 4.9, 5.9, 6.7) if name == "ENTER" else (1.7, 3.6, deep - 0.6)))])
        for f in base:
            f.material_index = 1
            f.smooth = True
        x0, y0, x1, y1 = prints.top_box(name, w)
        for f in top:
            f.smooth = True
            for lp in f.loops:
                c = lp.vert.co
                if rect:
                    u, v = (min(max(q, 0), 1) for q in ((c.x - cx - x0) / (x1 - x0), (c.y - cy - y0) / (y1 - y0)))
                    lp[lay].uv = (rect[0] + (rect[2] - rect[0]) * u, rect[1] + (rect[3] - rect[1]) * v)
                else:
                    lp[lay].uv = plain
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    me.materials.append(m["skirt"])
    geo.shade(ob, math.radians(42))
    return ob


def keyboard(m, arts):
    x1 = KX + 15 * P
    return [caps(m, arts), bx(KX - 1.363 * P - 1.5, x1 + 2, KY - 5 * P - 2, KY + 2, 31.2, 32.4, m["black"], 0, "bed")]
