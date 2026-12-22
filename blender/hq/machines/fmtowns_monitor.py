"""FM TOWNS 14 inch display (a Trinitron, upright glass curved sideways only). Local frame: x 0 in the middle, y 0 the front
corners, z 0 the lower front edge, which stands LIFT above the desk. Outer size from Fujitsu's display manual, the front, stand
and sides from photos of five desk sets. The rear is in no photo: a plain estimate (fmtowns.sources.md)."""

import math

import geo
import ports

from machines.fmtowns_tower import dec

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, D, BOW, LIFT = 363.0, 317.0, 392.0, 14.0, 45.0
RISE = 30.0  # the underside climbs this much towards the rear
CREASE, SLIM = 78.0, 6.0  # each side turns inwards behind the crease, by SLIM at the rear
RASTER = (284.0, 213.0)  # the still has a black border of its own: its lit part comes out 258 mm wide
CZ, RAD, APEX = 163.0, 600.0, 2.0  # picture tube
VIDEO, CORD = (70.0, 96.0), (-92.0, 84.0)  # rear: socket and mains cord


def face_y(x, bow=BOW):
    return -bow * (1 - (2 * x / W) ** 2)


def flank(y):
    """Half width of the cabinet at depth y."""
    return W / 2 - SLIM * max(0.0, y - CREASE) / (D - CREASE)


def ring(w, h, r, cz, y, bow=0.0, tube=0.0):
    pts = geo.rrect_n(w, h, r, 4, 8, 0, cz)
    return [Vector((x, y + (face_y(x, bow) if bow else 0) + tube * geo.tube_y(x, 0, 0, APEX, RAD, 0), z)) for x, z in pts]


def on_face(m, arts, name, x, z, w=None, mat="decal"):
    k = 2 * BOW * 2 * x * 2 / W / W
    return dec(m, arts, name, (x, face_y(x) - 0.25, z), (1, k, 0), w=w, mat=mat)


def shell(m):
    low = lambda y: RISE * max(0.0, y - 16) / (D - 16)  # noqa: E731

    def full(y, i=0.0, top=6.0, bow=0.0):
        z0, z1 = low(y) + i, H - i
        return ring(2 * flank(y) - 2 * i, z1 - z0, [6, top, top, 6], (z0 + z1) / 2, y, bow)

    loops = [ring(282, 210, 5, CZ, -0.5, 0, 1), ring(343, 227, 6, 171, 1.4, BOW), ring(345, 229, 7, 171, 0, BOW)]
    loops += [ring(W - 2 * a, H - 2 * a, [6, 9, 9, 6], H / 2, 13 * b, BOW) for a, b in ((5.6, 0.0), (3.4, 0.1), (1.7, 0.27), (0.5, 0.58), (0.0, 1.0))]
    loops += [full(16, 0, 9, BOW), full(34, 0, 9), full(CREASE, 0, 7.6), full(D - 6, 0, 5), full(D - 2, 1.6, 5), full(D, 5.8, 5)]
    ob = geo.loft("cabinet", loops, m["body"], False, True)
    geo.shade(ob, math.radians(26))
    lines = [geo.box("t", (0.9, D, 4), (s * 150, 82 + D / 2, H - 1.4), None, 0) for s in (-1, 1)]
    geo.cut(ob, lines, m["groove"])
    return ob


def monitor(m, arts):
    glass, edge = geo.crt_face(288, 216, RAD, APEX, CZ, RASTER, m["screen"], m["tube"], 14, 0.0)
    out = [shell(m), edge]
    # joint above the lower bezel
    n = 12
    xs = [-W / 2 + 6 + (W - 12) * i / n for i in range(n + 1)]
    strip = [[Vector((x, face_y(x) - 0.25, z)) for x in xs] for z in (40.6, 41.4)]
    out.append(geo.loft("joint", [[a, b, b + Vector((0, 0.6, 0)), a + Vector((0, 0.6, 0))] for a, b in zip(*strip, strict=True)], m["groove"], False, False))
    out.append(on_face(m, arts, "townsmon", -148, 23.0, 41))
    out.append(on_face(m, arts, "t_POWER", 151.4, 23.9, 12.6))
    for name, x in (("e_turn", 62), ("e_sun", 90), ("e_half", 117)):
        out.append(on_face(m, arts, name, x, 11.0))
    out.append(on_face(m, arts, "e_oldfujitsu", -159, H - 23))
    out.append(geo.loft("lamp", [geo.xz(ports.circle(r, 10, 141.4, 24.0), face_y(141) - q) for r, q in ((1.3, -0.4), (1.3, 0.3), (0.8, 0.6))], m["lampon"], False, True))
    tilt = lambda pts, q: [Vector((x, face_y(x) - q, z)) for x, z in pts]  # noqa: E731
    st = lambda i: geo.rrect(28 - 2 * i, 9 - 2 * i, 4.2 - i, 4, 150, 14.6)  # noqa: E731
    out.append(geo.loft("button", [tilt(st(0), -0.4), tilt(st(0), 0.8), tilt(st(0.5), 1.4), tilt(st(1.4), 1.6)], m["dark"], False, True))
    out.append(geo.loft("buttongap", [tilt(st(-0.8), -0.3), tilt(st(-0.8), 0.12)], m["black"], False, True))
    # louvres in the top
    for s in (-1, 1):
        for y in (267, 341):
            out += [geo.decal("louvre", 63.5, 74, (s * 69.5 + q, y, H + 0.05), (1, 0, 0), (0, 1, 0), m["plate"], arts["louvre"][0]) for q in (-31.75, 31.75)]
    out.append(dec(m, arts, "towns", (flank(272) + 0.1, 272, 135.5), (-SLIM / (D - CREASE), 1, 0), w=144))
    out.append(dec(m, arts, "towns", (-flank(218) - 0.1, 218, 135.5), (-SLIM / (D - CREASE), -1, 0), w=144))
    return out + back(m, arts, out[0]) + foot(m), glass


def back(m, arts, ob):
    """Estimate: a plain rear wall with air slots, the video socket, the fixed mains cord and a label."""
    slots = [geo.prism("t", geo.rrect(112, 4, 1.9, 2, s * 66, 262 - 11 * i), "y", D - 3, D + 4, None) for i in range(7) for s in (-1, 1)]
    vx, vz = VIDEO
    slots.append(geo.box("t", (52, 16, 22), (vx, D, vz - 11), None, 0))
    geo.cut(ob, slots, m["black"])
    lin = tuple(ports.dsub(m, arts, 15, vx, vz, D - 7.4, "da15"))
    plate = geo.box("vplate", (51.6, 0.6, 21.6), (vx, D - 7.8, vz - 10.8), m["zinc"], 0)
    cx, cz = CORD
    boot = ports.grip("grommet", [(18, 18, 4, D - 2), (18, 18, 4, D + 2), (13, 13, 6, D + 3), *ports.relief(11, D + 3.2, D + 24, 3, 8.6)], m["black"], cx, cz)
    back = (-1, 0, 0)
    return [*lin, plate, boot, dec(m, arts, "e_VIDEO IN", (vx, D + 0.05, vz + 17), back), dec(m, arts, "monlabel", (0, D + 0.05, 152), back, mat="plate")]


def plinth(z):
    """Half width and front and rear depth of the stand at height z: it tapers downwards."""
    t = max(0.0, -z / LIFT)
    return 152.5 - 17 * t, 10 + 16 * t, 300 - 16 * t


def foot(m):
    """The tall tapering stand with its ribbed front; how deep it runs is an estimate."""
    ring = lambda z: geo.xy([(-plinth(z)[0], plinth(z)[1]), (plinth(z)[0], plinth(z)[1]), (plinth(z)[0], plinth(z)[2]), (-plinth(z)[0], plinth(z)[2])], z)  # noqa: E731
    out = [geo.loft("stand", [ring(-LIFT), ring(1), ring(27)], m["dark"], True, False)]
    (w0, a0, _), (w1, a1, _) = plinth(2 - LIFT), plinth(1)
    quad = lambda x0, x1, d: [Vector((x * w, a - d, z)) for x, w, a, z in ((x0, w0, a0, -LIFT + 2), (x1, w0, a0, -LIFT + 2), (x1, w1, a1, 1), (x0, w1, a1, 1))]  # noqa: E731
    out.append(geo.loft("standback", [quad(-0.965, 0.965, 0.15), quad(-0.965, 0.965, 0.2)], m["black"], False, True))
    n = 29
    for i in range(n):  # ribs, about 10 mm apart
        c = (i - (n - 1) / 2) * 1.93 / n
        out.append(geo.loft("rib", [quad(c - 0.0175, c + 0.0175, 0.1), quad(c - 0.015, c + 0.015, 2.4)], m["dark"], False, True))
    return out


def far(m):
    pts = lambda w, h, cz, y, bow, tube=0.0: [Vector((x, y + (face_y(x, bow) if bow else 0) + tube * geo.tube_y(x, 0, 0, APEX, RAD, 0), z)) for x, z in geo.rrect_n(w, h, 0.5, 1, 4, 0, cz)]  # noqa: E731
    cab = geo.loft("f", [pts(282, 210, CZ, -0.5, 0, 1), pts(344, 228, 171, 0, BOW), pts(W - 8, H - 8, H / 2, 0, BOW), pts(W, H, H / 2, 10, BOW), pts(2 * flank(D), H - RISE, (H + RISE) / 2, D, 0)], m["body"], False, True)
    ring = lambda z: geo.xy([(s * plinth(z)[0], plinth(z)[i]) for s, i in ((-1, 1), (1, 1), (1, 2), (-1, 2))], z)  # noqa: E731
    return [cab, geo.loft("f", [ring(-LIFT), ring(20)], m["dark"], True, False)]
