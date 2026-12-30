"""The covers of the IBM z14 (FC 0160): the faceted front doors with their slits of blue mesh, and the louvred rear doors.

Both front doors carry the same relief. Its corners were solved from three photographs (ibmz14_layout.V); the plans of both covers are
IBM's own drawing. In here the depth is counted outwards from the plane of the frame."""

import geo

from machines.ibmz14 import layout as lay
from machines.ibmz14.pic import ibm_bars
from machines.ibmz14.shape import slab, wall, world

Z0, Z1 = 46.0, 2006.0  # the inner door


def _v(p):
    x, z, d = lay.V[p]
    return geo.Vector((x, d, z))


def _inset(pts, by):
    """The polygon with every edge moved `by` mm inwards in its own plane."""
    n = len(pts)
    nor = (pts[1] - pts[0]).cross(pts[2] - pts[0]).normalized()
    mid = sum(pts, geo.Vector()) / n
    out = []
    for i, p in enumerate(pts):
        a, b = (p - pts[i - 1]).normalized(), (pts[(i + 1) % n] - p).normalized()
        na, nb = nor.cross(a), nor.cross(b)
        na, nb = (-na if na.dot(mid - p) < 0 else na), (-nb if nb.dot(mid - p) < 0 else nb)
        m = (na + nb).normalized()
        out.append(p + m * by / max(m.dot(na), 0.12))
    return out


def facets(frame, m):
    """Twelve plates with a bright chamfer, a dark sheet behind their joints, and the mesh sunk between them."""
    polys, mesh = [], []
    for names in lay.FACETS:
        p = [_v(n) for n in names]
        nor = (p[1] - p[0]).cross(p[2] - p[0]).normalized()
        nor = nor if nor.y > 0 else -nor
        face, rim = _inset(p, 2.2), [q - nor * 1.3 for q in _inset(p, 0.9)]
        low = [q - nor * 16 for q in rim]
        polys.append((face, nor))
        mid = sum(p, geo.Vector()) / 3
        for i in range(3):
            j = (i + 1) % 3
            side = (face[i] + face[j]) / 2 - mid
            polys.append(([face[i], face[j], rim[j], rim[i]], nor + side.normalized() * 0.3, 1))
            polys.append(([rim[i], rim[j], low[j], low[i]], side, 2))
        polys.append(([q - nor * 11 for q in p], nor, 2))
    for a, b, c, d in lay.SLITS:  # a and c are the inner corners of the bent slit: two triangles along a-c
        q = {n: _v(n) - geo.Vector((0, 13, 0)) for n in (a, b, c, d)}
        mesh.append(([q[a], q[b], q[c]], (0, 1, 0)))
        mesh.append(([q[a], q[c], q[d]], (0, 1, 0)))
    return [
        wall("facets", frame, polys, m["char"], trim=(m["zx_seam"], m["zx_void"])),
        wall("mesh_blue", frame, mesh, m["hex"]),
    ]


def body(frame, m):
    """The slab the facets lie on, and the inner door with its sloping flanks."""
    x0, x1, x2, dc = lay.SLAB
    lo, hi = lay.V["BL"][1], lay.V["TL"][1]
    rim = lay.V["TL"][2] - 1.5
    c = 1.6  # joint between the relief and the chamfered edge
    out = [
        ([(x0, 97, lo), (x0, rim, lo), (x0, rim, hi), (x0, 97, hi)], (-1, 0, 0)), ([(x2, 97, lo), (x2, dc, lo), (x2, dc, hi), (x2, 97, hi)], (1, 0, 0)),
        ([(x1 + c, rim, lo), (x2, dc, lo), (x2, dc, hi), (x1 + c, rim, hi)], (1, 1, 0)), ([(x1, rim - 6, lo), (x1 + c, rim, lo), (x1 + c, rim, hi), (x1, rim - 6, hi)], (-1, 1, 0), 1),
        ([(x0, 97, hi), (x0, rim, hi), (x1 + c, rim, hi), (x2, dc, hi), (x2, 97, hi)], (0, 0, 1)), ([(x0, 97, lo), (x0, rim, lo), (x1 + c, rim, lo), (x2, dc, lo), (x2, 97, lo)], (0, 0, -1)),
    ]  # fmt: skip
    (a, da), (b, db), (e, de), (f, df) = lay.BASE
    (p0, p1, p2), (q0, q1, q2) = lay.POCKET
    q0 = e + 10
    free = frame == "z"  # the free edge with the latch: right for Z, left for A
    flip = (lambda pts: pts) if free else (lambda pts: [(lay.W - x, d, z) for x, d, z in pts])
    look = 1 if free else -1
    slope = lambda x: de + (df - de) * (x - e) / (f - e)  # noqa: E731
    n = geo.Vector((de - df, f - e, 0)).normalized()  # outward normal of the free slope
    s = lambda x, z, sink=0.0: (x - n.x * sink, slope(x) - n.y * sink, z)  # noqa: E731
    hole = [(p0, p1), (p0, p2), (q0, q2), (q0, q1)]
    ring = [s(x, z) for x, z in hole]
    deep = [s(x, z, 13) for x, z in hole]
    lap = [
        ([s(e, Z0), s(f, Z0), s(f, p1), ring[0], ring[3], s(e, q1)], (look, 1, 0)), ([s(e, Z1), s(f, Z1), s(f, p2), ring[1], ring[2], s(e, q2)], (look, 1, 0)),
        ([s(e, q1), ring[3], ring[2], s(e, q2)], (look, 1, 0)), ([s(f, p1), ring[0], ring[1], s(f, p2)], (look, 1, 0)), (deep, (look, 1, 0)),
    ]  # fmt: skip
    mid = sum((geo.Vector(q) for q in deep), geo.Vector()) / 4
    for i in range(4):
        j = (i + 1) % 4
        to = mid - (geo.Vector(ring[i]) + geo.Vector(ring[j])) / 2
        lap.append(([ring[i], ring[j], deep[j], deep[i]], (look * to.x, to.y, to.z)))
    lap.append(([(e, de, Z0), (e, de, Z1), (b, db, Z1), (b, db, Z0)], (0, 1, 0)))
    lap.append(([(a, da, Z0), (b, db, Z0), (b, db, Z1), (a, da, Z1)], (-look, 1, 0)))
    for z, up in ((Z0, -1), (Z1, 1)):
        lap.append(([(a, da, z), (b, db, z), (e, de, z), (f, df, z)], (0, 0, up)))
    out += [(flip([tuple(q) for q in pts]), way, *more) for pts, way, *more in lap]
    return [
        wall("door_body", frame, out, m["char"], trim=(m["zx_void"],)),
        slab("door_flange", frame, 2, lay.W - 2, -14, -2, Z0 - 4, Z1 + 3, m["char"], 1.5),
    ]


def inside(frame, m):
    """What an open front door shows: a steel frame with three panels of woven wire."""
    out = []
    wire = []
    bars = [(60, 684)]
    zs = [118, 700, 1330, 1960]
    for z0, z1 in zip(zs, zs[1:]):
        wire.append(
            ([(70, -1.0, z0 + 16), (680, -1.0, z0 + 16), (680, -1.0, z1 - 16), (70, -1.0, z1 - 16)], (0, -1, 0))
        )
    out.append(wall("door_wire", frame, wire, m["wire"]))
    for z in zs:
        out.append(slab("door_bar", frame, *bars[0], -2, 8, z - 14, z + 14, m["char"], 1.5, seg=1))
    for x in (56, 674):
        out.append(slab("door_bar", frame, x, x + 20, -2, 8, zs[0] - 14, zs[-1] + 14, m["zx_trim"], 1.5, seg=1))
    return out


def latch(frame, m, sheet):
    """Paddle and lock in the pocket."""
    (e, de), (f, df) = lay.BASE[2:]
    x = 688.0
    free = frame == "z"
    ang = geo.math.degrees(geo.math.atan2(de - df, f - e))
    n = geo.Vector((de - df, f - e, 0)).normalized()
    d = de + (df - de) * (x - e) / (f - e)
    x, d = x - n.x * 12.4, d - n.y * 12.4
    wx, wy, _ = world(frame, x if free else lay.W - x, d, 0)
    sheet.at(wx, wy, 1022, ang if free else -ang)
    sheet.proud(-17, 17, -46, 46, -2.5, 0, sheet.rects["latch"][0])
    sheet.proud(-10, 10, -12, 38, -5, -2.5, sheet.bit("latch", (34, 92), (7, 34, 27, 84)))


def ibm_mark(frame, m):
    """The chromed mark on the upper right plate, 90 x 36 mm, standing 3 mm clear of it."""
    a, b, c = (_v(n) for n in ("TR", "R1", "Ap"))
    nor = (b - a).cross(c - a).normalized()
    nor = nor if nor.y > 0 else -nor
    on = lambda x, z: geo.Vector((x, a.y - (nor.x * (x - a.x) + nor.z * (z - a.z)) / nor.y, z))  # noqa: E731
    out, h = [], 36.0
    for piece in ibm_bars():
        base = [on(443 + u * h, 1763 + v * h) for u, v in piece]
        top = [q + nor * 3.2 for q in base]
        out.append((top, nor))
        mid = sum(base, geo.Vector()) / 4
        for i in range(4):
            j = (i + 1) % 4
            out.append(([base[i], base[j], top[j], top[i]], (base[i] + base[j]) / 2 - mid))
    return [wall("mark_ibm", frame, out, m["zx_bright"])]


def z_mark(frame, m):
    """The light Z on the lower left plate of the other door, 52 x 70 mm."""
    a, b, c = (_v(n) for n in ("L2", "C", "BL"))
    nor = (b - a).cross(c - a).normalized()
    nor = nor if nor.y > 0 else -nor
    on = lambda x, z: geo.Vector((x, a.y - (nor.x * (x - a.x) + nor.z * (z - a.z)) / nor.y, z)) + nor * 0.8  # noqa: E731
    shapes = [
        [(0, 70), (52, 70), (52, 57), (0, 57)],
        [(38, 57), (52, 57), (17, 13), (0, 13)],
        [(0, 13), (52, 13), (52, 0), (0, 0)],
    ]
    return [wall("mark_z", frame, [([on(170 + x, 184 + z) for x, z in s], nor) for s in shapes], m["zx_white"])]


def front(frame, m, sheet):
    latch(frame, m, sheet)
    return (
        facets(frame, m)
        + body(frame, m)
        + inside(frame, m)
        + (ibm_mark(frame, m) if frame == "a" else z_mark(frame, m))
    )


# --- rear ---------------------------------------------------------------------------------------------------------------------------
LOUVRES, STEP = 12, 142.0


def rear(frame, m):
    """Hood with a flat outer face, sloping flanks, twelve louvres that run round its edges, and the grip in one flank.
    Drawn as IBM's "upward airflow" picture has it and then turned upside down, the "downward" one: that puts the grip on the viewer's
    left, opposite the hinge of IBM's plan."""
    x0, x1, x2, x3 = 24, 217, 527, 722
    d0, d1 = 23, lay.REAR
    lo, hi = 36.0, 2008.0
    k = 26 / (x1 - x0)  # how far a louvre runs into the flanks
    xa, xb, da = x1 - 26, x2 + 26, d1 - (d1 - d0) * k
    polys = [([(x0, d0, lo), (xa, da, lo), (xa, da, hi), (x0, d0, hi)], (-1, 1, 0))]
    g0, g1, h0, h1 = 640, 700, 905, 1155  # the grip
    on = lambda x: d1 + (d0 - d1) * (x - x2) / (x3 - x2)  # noqa: E731
    f = lambda x, z, s=0.0: (x, on(x) - s, z)  # noqa: E731
    polys += [([f(xb, lo), f(x3, lo), f(x3, h0), f(xb, h0)], (1, 1, 0)), ([f(xb, h1), f(x3, h1), f(x3, hi), f(xb, hi)], (1, 1, 0)), ([f(xb, h0), f(g0, h0), f(g0, h1), f(xb, h1)], (1, 1, 0)),
              ([f(g1, h0), f(x3, h0), f(x3, h1), f(g1, h1)], (1, 1, 0)), ([(g0, on(g1), h0), f(g1, h0), f(g1, h1), (g0, on(g1), h1)], (0, 1, 0)), ([f(g0, h0), (g0, on(g1), h0), (g0, on(g1), h1), f(g0, h1)], (1, 0, 0), 1),
              ([f(g0, h0), f(g1, h0), (g0, on(g1), h0)], (0, 0, 1)), ([f(g0, h1), f(g1, h1), (g0, on(g1), h1)], (0, 0, -1), 1)]  # fmt: skip
    top = hi - 60
    bars = (
        [(lo, top - LOUVRES * STEP)]
        + [(top - i * STEP - 28, top - i * STEP) for i in range(LOUVRES - 1, 0, -1)]
        + [(top, hi)]
    )
    bars[0] = (lo, bars[1][0] - (STEP - 28))
    for a, b in bars:
        for p, q, w in (
            ((xa, da), (x1, d1), (-1, 1, 0)),
            ((x1, d1), (x2, d1), (0, 1, 0)),
            ((x2, d1), (xb, da), (1, 1, 0)),
        ):
            polys.append(([(*p, a), (*q, a), (*q, b), (*p, b)], w))
    for (_, b), (c, _) in zip(bars, bars[1:]):  # each opening: a floor that falls inwards, a dark back, dark ends
        rim = [(xa, da), (x1, d1), (x2, d1), (xb, da)]
        back = [(xa + 6, 70), (xb - 6, 70)]
        polys.append(([(*q, b) for q in rim] + [(*back[1], b - 36), (*back[0], b - 36)], (0, 0.3, 1)))
        polys.append(([(*q, c) for q in rim] + [(*back[1], c - 36), (*back[0], c - 36)], (0, 0, -1), 1))
        polys.append(([(*back[0], b - 36), (*back[1], b - 36), (*back[1], c - 36), (*back[0], c - 36)], (0, 1, 0), 1))
        for q, r, w in ((rim[0], back[0], 1), (rim[3], back[1], -1)):
            polys.append(([(*q, b), (*r, b - 36), (*r, c - 36), (*q, c)], (w, 0, 0), 1))
    for z, up in ((lo, -1), (hi, 1)):
        polys.append(([(x0, d0, z), (x1, d1, z), (x2, d1, z), (x3, d0, z)], (0, 0, up)))
    polys = [([(lay.W - x, d, lo + hi - z) for x, d, z in pts], (-w[0], w[1], -w[2]), *more) for pts, w, *more in polys]
    out = [
        wall("rear_hood", frame, polys, m["char"], True, (m["zx_void"],)),
        slab("rear_flange", frame, 2, lay.W - 2, -d0, -3, 30, hi + 3, m["char"], 1.5, True),
    ]
    wire = [
        ([(60, 1.0, a), (690, 1.0, a), (690, 1.0, b), (60, 1.0, b)], (0, -1, 0)) for a, b in ((138, 1000), (1030, 1940))
    ]
    out.append(wall("rear_wire", frame, wire, m["wire"], True))
    for a, b, c, d, mat in (
        (40, 709, 104, 138, "char"),
        (40, 709, 1000, 1030, "zx_blue2"),
        (40, 709, 1940, 1980, "char"),
        (40, 60, 104, 1940, "zx_trim"),
        (690, 709, 104, 1940, "zx_trim"),
    ):
        out.append(slab("rear_bar", frame, a, b, -3, 7, c, d, m[mat], 1.5, True, 1))
    return out
