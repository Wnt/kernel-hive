"""Atari SM124 monochrome monitor, version of 1987 with the slanted badge. Own frame: x right,
y = depth from the foremost point of the bezel, z above the desk; stands on its own feet.
`monitor(m, arts)` returns (parts, screen glass) and `far(m)` a coarse body.
Materials used: cab, black, void, seam, cream, rubber, screwred, green, steel, decal, prints, tube, screen.
`arts` is the dict of atarist_art.artwork. Sizes: atarist.sources.md.
"""

import math

import geo
from machines.atarist_case import block, slab
from machines.atarist_ports import inlet_at, mark, pic

try:
    from mathutils import Vector
except ImportError:
    Vector = None

HW = 162.5
RASTER = (196.4, 119.5)
RADIUS, APEX, CZ, LEAN = 505.0, 9.0, 154.0, 5.0  # the tube: glass radius, depth and height of its middle, degrees it leans back
VIDEO = (14.0, 276.0, 50.5)  # where the captive cable leaves
EDGE, GAP = 4.0, 0.65  # rounding of the front edge, half the seam behind the bezel
MAINS = (68.5, 273.3, 51.0)


def face(x, z):
    """Depth of the gently bowed bezel front."""
    return 1.0 + 21 * max(0.0, (z - 33) / 240) ** 2 + 4 * (x / 155) ** 2


def glass(x, z):
    """Depth of the leaning tube's face."""
    return geo.tube_y(x, z, CZ, APEX, RADIUS) + (z - CZ) * math.tan(math.radians(LEAN))


def seam(z):
    return 27 + 21 * (z - 25) / 257


def back(z):
    return 107 + 15 * (z - 24) / 251


def rear(z):
    return 298 + 9 * (z - 43) / 192


def outline(hw, z0, z1, r, y, n=6, seg=7):
    return [Vector((x, y(x, z) if y.__code__.co_argcount > 1 else y(z), z)) for x, z in geo.rrect_n(2 * hw, z1 - z0, r, seg, n, 0, (z0 + z1) / 2)]


def front(q, d):
    """Outline of the bezel's front, q mm in from its edge and d mm behind the face."""
    return outline(158.2 - q, 28 + q, 279.4 - q, 20.5 - q, lambda x, z: face(x, z) + d)


def bezel(m, arts):
    loops = [outline(HW - 2.4, 27.4, 279.6, 19.6, lambda z: seam(z) - GAP), outline(HW, 25, 282, 22, lambda z: seam(z) - GAP)]
    for i in range(5):  # a tight edge, EDGE mm round, between the tapering rim and the nearly flat face
        a = math.radians(11 + 79 * i / 4)
        q, d = EDGE * (1 - math.cos(a)), EDGE * (1 - math.sin(a))
        loops.append(front(q, d))
    loops.append(front(EDGE + 6, 0))
    loops += [
             outline(119.6, 65.6, 241.4, 9, face), outline(118, 67.2, 239.8, 8, lambda x, z: face(x, z) + 1.0), outline(112.8, 72, 236.2, 8, lambda x, z: glass(x, z) - 3.6), outline(111.8, 73, 235.2, 9, lambda x, z: glass(x, z) - 2.8)]  # fmt: skip
    ob = geo.loft("bezel", loops, m["cab"], False, False)
    inner = geo.loft("surround", [loops[-1], outline(108.8, 76, 232.2, 14, lambda x, z: glass(x, z) + 1)], m["black"], False, False)
    screen, edge = geo.crt_face(232, 172, RADIUS, 0, 0, RASTER, m["screen"], m["tube"], 14)
    for g in (screen, edge):
        geo.move(g, (0, APEX, CZ), (-LEAN, 0, 0))
    lens = [Vector((x, face(x, z) - 0.25, z)) for x, z in ((98.6, 50.9), (103.9, 50.9), (103.9, 53.3), (98.6, 53.3))]
    out = [ob, inner, edge, geo.loft("led", [lens, [p + Vector((0, 2, 0)) for p in lens]], m["green"])]
    rect, w, h = arts["p"]["smbadge"]
    out.append(geo.wrap_decal("d_smbadge", lambda u, v: (-71 + u * w, face(-71 + u * w, 52.5 + v * h) - 0.22, 52.5 + v * h), m["decal"], rect, 10, 2))
    return out, screen


def box(m, arts):
    """Front box with the wheels and, behind it, the narrower tapering body."""
    loops = [outline(HW - 2.4, 27.4, 279.6, 19.6, lambda z: seam(z) + GAP), outline(HW, 25, 282, 22, lambda z: seam(z) + GAP),
             outline(HW - 0.6, 24.2, 276, 21, lambda z: back(z) - 2.6), outline(HW - 1.6, 25.2, 275, 20, lambda z: back(z) - 0.7), outline(HW - 3.4, 27, 273.2, 18.5, back)]  # fmt: skip
    ob = geo.loft("box", loops, m["cab"])
    cuts = [slab(s * (20 + 5.15 * i) - 1.35, s * (20 + 5.15 * i) + 1.35, 112, 130, 261.4, 267.4) for s in (-1, 1) for i in range(21)]
    cuts += [slab(148.5, 158, 112, 130, 224, 234), slab(-158, -148.5, 112, 130, 224, 234)]
    geo.cut(ob, cuts, m["void"])
    line = geo.loft("seam", [outline(HW - 0.7, 25.7, 281.3, 21.3, y) for y in (lambda z: seam(z) + 1.2, lambda z: seam(z) - 1.2)], m["seam"], False, False)
    out = [ob, line]
    for name, z in (("Brightness", 138.6), ("Contrast", 101.6), ("On/Volume", 64.6)):
        out.append(wheel(m, back(z) - 0.5, z))
        pocket = [(x, back(q) + 0.1, q) for x, q in ((144.8, z - 15.4), (158.4, z - 15.4), (158.4, z + 15.4), (144.8, z + 15.4))]
        out.append(geo.face("pocket", pocket, (0, 1, 0), m["void"]))
        w = arts["p"]["w_" + name][1]
        out.append(mark(m, arts, "w_" + name, (HW + 0.12 - 0.35, back(z) - 5.5 - w / 2, z + 3.4), (0, 1, 0), (0, 0, 1)))
    return out


def wheel(m, y, z, r=14.0, n=72):
    """Finely knurled wheel; only the half that shows behind the box is made."""

    def row(q, x, cut=0.0):
        out = []
        for i in range(n + 1):
            a, p = math.pi * (i / n - 0.5) * 1.06, q - cut * (i % 2)
            out.append(Vector((x, y + p * math.cos(a), z + p * math.sin(a))))
        return out

    ob = geo.loft("wheel", [row(r, 146, 0.6), row(r, 158.9, 0.6), row(r - 0.9, 159.8)], m["cream"], False, True)
    geo.shade(ob, math.radians(20))
    return ob


def body(m):
    a, b = 146.0, 145.2
    loops = [outline(a, 33, 257, 12, lambda z: back(z) - 4, 1), outline(b, 42.6, 236.4, 11, lambda z: rear(z) - 4, 1), outline(b - 1.2, 43.8, 235.4, 10, lambda z: rear(z) - 1.2, 1), outline(b - 3.8, 46.4, 232.8, 8.5, rear, 1)]
    ob = geo.loft("body", loops, m["cab"])
    geo.cut(ob, [geo.hull("k", [(-112, 312, 20), (112, 312, 20), (112, 312, 104), (-112, 312, 104)], [(-101, 270, 20), (101, 270, 20), (101, 270, 95), (-101, 270, 95)], None, 0)])
    return ob


def rear_parts(m, arts):
    ob = body(m)
    slots = [slab(s * (23.4 + 5.5 * i) - 1.95, s * (23.4 + 5.5 * i) + 1.95, rear(z0) - 5, 320, z0, z0 + 13.6) for z0 in (180.5, 198.6, 216.7) for s in (-1, 1) for i in range(21)]
    geo.cut(ob, slots, m["void"])
    side = [slab(-160, -141, 184.6 + 4.4 * i, 187.0 + 4.4 * i, z, z + 7) for i in range(16) for z in (141, 153.4, 165.8, 178.2, 190.6, 203)]
    geo.cut(ob, side, m["void"])
    at = lambda x, z, d=0.0: Vector((x, rear(z) + d, z))  # noqa: E731
    up = at(0, 1) - at(0, 0)
    lo, hi = 110.6, 175.4
    rec = geo.rrect(244.4, hi - lo, 2.5, 3, 0, (lo + hi) / 2)
    geo.cut(ob, [geo.loft("k", [[at(x, z, -0.8) for x, z in rec], [at(x, z, 5) for x, z in rec]], None)])
    lab = [at(x, z, -0.72) for x, z in geo.rrect(241.6, hi - lo - 1.6, 2, 3, 0, (lo + hi) / 2)]
    out = [ob, pic(m, arts, "smrating", lab, at(0, (lo + hi) / 2, -0.72), (-1, 0, 0), up)]
    # the stand, whose rear wall carries the connectors
    window = lambda: [geo.prism("k", geo.rrect(31.2, 22.2, 2.3, 3, MAINS[0], MAINS[2]), "y", 256, 290, None)]  # noqa: E731
    geo.cut(ob, window())
    stand = geo.hull("stand", [(-138, 34, 3), (138, 34, 3), (138, 272.4, 3), (-138, 272.4, 3)], [(-140, 36, 34), (140, 36, 34), (140, 272.8, 46), (-140, 272.8, 46)], m["cab"], 1.2, 2)
    panel = block("panel", -101.3, 101.3, 262, 273, 5, 96, m["cab"])
    for q in (stand, panel):
        geo.cut(q, window())
    out += [stand, panel]
    for x in (-105, 105):
        for y in (62, 240):
            ring = lambda q, z, x=x, y=y: [Vector((x + q * math.cos(i * math.tau / 14), y + q * math.sin(i * math.tau / 14), z)) for i in range(14)]  # noqa: E731
            out.append(geo.loft("foot", [ring(9.5, 3.4), ring(9, 1), ring(7.5, 0)], m["rubber"], False, True))
    out += inlet_at(m, *MAINS)
    x, y, z = VIDEO[0], 273, VIDEO[2]
    sq = lambda w, r, d: geo.xz(geo.rrect(w, w, r, 3, x, z), y + d)  # noqa: E731
    out.append(geo.loft("gland", [sq(22, 3, -1), sq(22, 3, 1.4), sq(21, 2.8, 2), sq(18.4, 2.4, 2), sq(17.4, 2.2, 0.8), sq(15, 2, 0.8), sq(9, 3.5, 3.4)], m["black"], False, True))
    screw = [Vector((68.5 + 4.6 * math.cos(i * math.tau / 14), 0, 76 + 4.6 * math.sin(i * math.tau / 14))) for i in range(14)]
    out.append(geo.loft("rscrew", [[p + Vector((0, 272, 0)) for p in screw], [p + Vector((0, 273.5, 0)) for p in screw]], m["screwred"]))
    out.append(pic(m, arts, "cross", [p + Vector((0, 273.6, 0)) for p in screw][::2], (68.5, 273.6, 76), (-1, 0, 0), (0, 0, 1)))
    for n, px in (("m_Power", 68.5), ("m_Video", 14)):
        out.append(mark(m, arts, n, (px, 273.08, 31), (-1, 0, 0), (0, 0, 1)))
    return out


def monitor(m, arts):
    front, screen = bezel(m, arts)
    return [*front, *box(m, arts), *rear_parts(m, arts)], screen


def far(m):
    c = m["cab"]
    k = (4, 2)
    # the opening follows the real one ring by ring, so that its dark edge bakes where it belongs
    a = geo.loft("f", [outline(108.4, 76.4, 231.8, 13, lambda x, z: glass(x, z) + 4, *k), outline(111.8, 73, 235.2, 9, lambda x, z: glass(x, z) - 2.8, *k), outline(118.8, 66.4, 240.6, 8.5, lambda x, z: face(x, z) + 0.4, *k),
                       outline(156.8, 29.4, 278, 19.4, lambda x, z: face(x, z) + 0.4, *k), outline(158.4, 27.8, 279.6, 20.5, lambda x, z: face(x, z) + 3.4, *k), outline(HW, 25, 282, 22, seam, *k), outline(HW - 1, 24.8, 275.4, 20.5, lambda z: back(z) - 0.8, *k)], c, False, True)  # fmt: skip
    # the rear body ends in the plane of the connectors; its upper part and two cheeks reach further back
    b = geo.loft("f", [outline(146, 33, 257, 8, lambda z: back(z) - 4, 1, 1), outline(145.1, 41.4, 238.8, 8, lambda z: 272.8, 1, 1)], c)
    out = [a, b, geo.loft("f", [outline(145.1, 97, 238.8, 8, lambda z: 272.6, 1, 1), outline(145, 97, 236, 8, rear, 1, 1)], c)]
    for x0, x1, z0, z1 in ((-145, -109, 43, 105), (109, 145, 43, 105)):
        out.append(geo.hull("f", [(x0, 272, z0), (x1, 272, z0), (x1, 272, z1), (x0, 272, z1)], [(x0, rear(z0), z0), (x1, rear(z0), z0), (x1, rear(z1), z1), (x0, rear(z1), z1)], c))
    return [*out, geo.hull("f", [(-140, 34, 1), (140, 34, 1), (140, 273, 1), (-140, 273, 1)], [(-140, 34, 40), (140, 34, 40), (140, 273, 48), (-140, 273, 48)], c)]


def far_lines(m):
    """The seam behind the bezel, broad enough for the far version's texture; only for its bake."""
    return [geo.loft("line", [outline(HW + 0.1, 24.9, 282.1, 22, lambda z, d=d: seam(z) + d) for d in (-1.0, 1.0)], m["seam"], False, False)]
