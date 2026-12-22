"""FM TOWNS 14 inch display (a Trinitron, upright glass curved sideways only). Local frame: x 0 in the middle, y 0 the front
corners, z 0 the lower front edge, which stands LIFT above the desk. Outer size from Fujitsu's display manual, the front from one
photo of a desk set. The rear and the foot are in no photo: a plain estimate (fmtowns.sources.md)."""

import math

import geo
import ports

from machines.fmtowns_tower import dec

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, D, BOW, LIFT = 363.0, 317.0, 392.0, 14.0, 8.0
RISE = 30.0  # the underside climbs this much towards the rear
CZ, RAD, APEX = 163.0, 600.0, 2.0  # picture tube
VIDEO, CORD = (-70.0, 96.0), (92.0, 84.0)  # rear: socket and mains cord


def face_y(x, bow=BOW):
    return -bow * (1 - (2 * x / W) ** 2)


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
        return ring(W - 2 * i, z1 - z0, [6, top, top, 6], (z0 + z1) / 2, y, bow)

    loops = [ring(282, 210, 5, CZ, -0.5, 0, 1), ring(343, 227, 6, 171, 1.4, BOW), ring(345, 229, 7, 171, 0, BOW)]
    loops += [ring(W - 2 * a, H - 2 * a, [6, 9, 9, 6], H / 2, 13 * b, BOW) for a, b in ((5.6, 0.0), (3.4, 0.1), (1.7, 0.27), (0.5, 0.58), (0.0, 1.0))]
    loops += [full(16, 0, 9, BOW), full(34, 0, 9), full(D - 6, 0, 5), full(D - 2, 1.6, 5), full(D, 5.8, 5)]
    ob = geo.loft("cabinet", loops, m["body"], False, True)
    geo.shade(ob, math.radians(26))
    lines = [geo.box("t", (0.9, D, 4), (s * 150, 82 + D / 2, H - 1.4), None, 0) for s in (-1, 1)]
    geo.cut(ob, lines, m["groove"])
    return ob


def monitor(m, arts):
    glass, edge = geo.crt_face(288, 216, RAD, APEX, CZ, (270, 202.5), m["screen"], m["tube"], 14, 0.0)
    out = [shell(m), edge]
    # joint above the lower bezel
    n = 12
    xs = [-W / 2 + 6 + (W - 12) * i / n for i in range(n + 1)]
    strip = [[Vector((x, face_y(x) - 0.25, z)) for x in xs] for z in (51.6, 52.4)]
    out.append(geo.loft("joint", [[a, b, b + Vector((0, 0.6, 0)), a + Vector((0, 0.6, 0))] for a, b in zip(*strip, strict=True)], m["groove"], False, False))
    out.append(on_face(m, arts, "townsmon", -153, 9.6, 36))
    out.append(on_face(m, arts, "t_POWER", 149.6, 16.0, 12.0))
    out.append(on_face(m, arts, "e_knobs", 92, 9.0))
    out.append(geo.loft("lamp", [geo.xz(ports.circle(r, 10, 134.4, 15.4), face_y(134) - q) for r, q in ((1.3, -0.4), (1.3, 0.3), (0.8, 0.6))], m["lampon"], False, True))
    tilt = lambda pts, q: [Vector((x, face_y(x) - q, z)) for x, z in pts]  # noqa: E731
    st = lambda i: geo.rrect(28 - 2 * i, 7 - 2 * i, 3.4 - i, 4, 145, 6.6)  # noqa: E731
    out.append(geo.loft("button", [tilt(st(0), -0.4), tilt(st(0), 0.8), tilt(st(0.5), 1.4), tilt(st(1.4), 1.6)], m["dark"], False, True))
    # louvres in the top
    for s in (-1, 1):
        for y in (267, 341):
            out += [geo.decal("louvre", 63.5, 74, (s * 69.5 + q, y, H + 0.05), (1, 0, 0), (0, 1, 0), m["plate"], arts["louvre"][0]) for q in (-31.75, 31.75)]
    out.append(dec(m, arts, "towns", (W / 2 + 0.05, 294.5, 135.5), (0, 1, 0), w=129))
    out.append(dec(m, arts, "towns", (-W / 2 - 0.05, 294.5, 135.5), (0, -1, 0), w=129))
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


def foot(m):
    """Estimate: a low dark foot carries the cabinet, which the desk photo shows a finger's width off the table."""
    cy = 190
    rng = lambda r, z: geo.xy(ports.circle(r, 28, 0, cy), z)  # noqa: E731
    return [geo.loft("foot", [rng(112, -LIFT), rng(114, -LIFT + 1.5), rng(112, -LIFT + 4), rng(98, 4), rng(94, 19)], m["dark"], True, False)]


def far(m):
    pts = lambda w, h, cz, y, bow, tube=0.0: [Vector((x, y + (face_y(x, bow) if bow else 0) + tube * geo.tube_y(x, 0, 0, APEX, RAD, 0), z)) for x, z in geo.rrect_n(w, h, 0.5, 1, 4, 0, cz)]  # noqa: E731
    cab = geo.loft("f", [pts(282, 210, CZ, -0.5, 0, 1), pts(344, 228, 171, 0, BOW), pts(W - 8, H - 8, H / 2, 0, BOW), pts(W, H, H / 2, 10, BOW), pts(W, H - RISE, (H + RISE) / 2, D, 0)], m["body"], False, True)
    return [cab, geo.cylinder("f", 104, -LIFT, 12, "z", m["dark"], (0, 190), 12)]
