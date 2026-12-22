"""STM1 mouse, plugs and cables of the Atari 1040STF set."""

import math

import geo
from machines.atarist_case import bar
from machines.atarist_ports import dee, mark, pic
from ultra_ports import chamfer

try:
    from mathutils import Vector
except ImportError:
    Vector = None

SEAM_Y = 17.0


def circle(q, x, y, z, n=14):
    return [Vector((x + q * math.cos(i * math.tau / n), y + q * math.sin(i * math.tau / n), z)) for i in range(n)]


def ringed(name, at, rows, mat, n=10):
    """Turned part along +y from `at`: rows of (y, radius)."""
    x0, y0, z0 = at
    return geo.loft(name, [[Vector((x0 + r * math.cos(i * math.tau / n), y0 + y, z0 + r * math.sin(i * math.tau / n))) for i in range(n)] for y, r in rows], mat)


def relief(y0, y1, r0, r1, n=6):
    """Rows of a ribbed strain relief."""
    out, st = [], (y1 - y0) / n
    for i in range(n):
        r, y = r0 + (r1 - r0) * i / (n - 1), y0 + i * st
        out += [(y, r), (y + st * 0.55, r), (y + st * 0.56, r * 0.66), (y + st * 0.99, r * 0.66)]
    return out


def mouse(m, arts):
    """Palm end -y, cable end +y, on its pads at z 0."""
    c = m["mouse"]
    rect = lambda w, y0, y1, r: geo.rrect(w, y1 - y0, r, 2, 0, (y0 + y1) / 2)  # noqa: E731
    top = lambda x, y: 16.6 - (SEAM_Y - y) * 0.092  # noqa: E731
    low = geo.loft("mlow", [geo.xy(rect(56, -41.5, 46, 1.5), 0.8), geo.xy(rect(60.6, -45, 49, 2), 3.4), geo.xy(rect(60.6, -45, 49, 2), 9)], c)
    side = [(-45, 8.9), (49, 8.9), (49, 10.2), (SEAM_Y, top(0, SEAM_Y) - 0.4), (-45, top(0, -45) - 0.4)]
    mid = geo.prism("mlow", side, "x", -30.3, 30.3, c)
    fill = geo.prism("mfill", [(-44, 9.5), (48.5, 9.5), (16.9, 32)], "x", -28.5, 28.5, m["void"])
    palm = bar("mtop", [(-50, 10.4), (SEAM_Y - 0.35, 16.6), (SEAM_Y - 0.35, 34.2), (-48.6, 20.4)], 31, c, 2.6)
    out = [low, mid, fill, palm]
    for s in (-1, 1):
        half = bar("mbutton", [(SEAM_Y + 0.35, 16.6), (50, 10.4), (49.2, 22.4), (SEAM_Y + 0.35, 34.2)], 15.35, c, 1.6)
        out.append(geo.move(half, (s * 15.65, 0, 0)))
    up = Vector((0, 65.25, 13.8)).normalized()
    out.append(mark(m, arts, "i_fuji", Vector((0, -39.6, 22.4)) + Vector((0, -up.z, up.y)) * 0.12, (1, 0, 0), up))
    out.append(ringed("mrelief", (0, 48.5, 13.4), [*relief(0, 17, 7.1, 4.3), (19, 2.3)], c))
    for x, y in ((-20.4, 38), (20.4, 38), (-20.4, -32), (20.4, -32)):
        out.append(geo.loft("mpad", [circle(6.4, x, y, 0.9), circle(6.4, x, y, 0)], m["pad"], False, True))
    r, u = (-1, 0, 0), (0, 1, 0)
    out.append(pic(m, arts, "moulabel", [Vector((x, y, 0.74)) for x, y in geo.rrect(45.5, 13.8, 1, 2, 0, 23)], (0, 23, 0.74), r, u))
    hole = geo.loft("mhole", [circle(8.3, 0, -7.5, 0.7, 16)], m["void"], True, False)
    ball = geo.loft("mball", [circle(6.8, 0, -7.5, 0.66), circle(5, 0, -7.5, 0.3), circle(2.4, 0, -7.5, 0.1)], m["ball"], False, True)
    if hole.data.polygons[0].normal.z > 0:
        hole.data.flip_normals()
    out += [hole, ball, mark(m, arts, "ballring", (0, -7.5, 0.76), r, u)]
    out += [mark(m, arts, "grip", (x, -7.5, 0.72), r, u) for x in (-13, 13)]
    out += [pic(m, arts, "cross", circle(2.4, x, 42.6, 0.74, 10), (x, 42.6, 0.74), r, u) for x in (-13, 13)]
    return out


def mouse_plug(m, arts):
    """Moulded DE-9 plug, mating face at the origin looking +y, body towards -y."""
    c = m["mouse"]
    nose = dee(0, 0, 16.3, 7.6, 2.0, True)
    out = [geo.loft("dnose", [geo.xz(nose, 0), geo.xz(nose, -8.5)], c, False, False), pic(m, arts, "db9f", geo.xz(nose, 0.0), (0, 0, 0), (1, 0, 0), (0, 0, -1))]
    rr = lambda w, h, y: geo.xz(geo.rrect(w, h, 1.6, 2), -y)  # noqa: E731
    rows = [(20.8, 12.6, 8), (20.8, 12.6, 21)]
    for i in range(5):
        y = 21.6 + i * 2.0
        rows += [(19.4, 11.2, y), (19.4, 11.2, y + 0.7), (20.6, 12.4, y + 0.8), (20.6, 12.4, y + 1.9)]
    rows += [(20.2, 12.2, 37.5), (18.6, 10.8, 39)]
    out.append(geo.loft("dbody", [rr(*r) for r in rows], c))
    out.append(mark(m, arts, "i_fujis", (0, -34.6, 6.32), (-1, 0, 0), (0, -1, 0)))
    tail = ringed("dtail", (0, 0, 0), [*relief(0, 15, 4.4, 3.6, 5), (17, 2.3)], c, 8)
    return [*out, geo.move(tail, (0, -38.5, 0), (0, 0, 180))]


def video_plug(m):
    """13-pin DIN plug, mating face at the origin looking -y, body towards +y."""
    rows = [(8.2, 6.6), (8.2, 7.4), (9.0, 8.0), (28, 8.6), (28.6, 9.4)]
    for i in range(7):
        rows += [(29 + i * 1.8, 9.4), (29.9 + i * 1.8, 9.4), (30.0 + i * 1.8, 8.8), (30.7 + i * 1.8, 8.8)]
    rows += [(42, 9.4), (44.6, 8.8), (46.6, 6.2), (47, 4.4), *relief(47.2, 66, 4.0, 3.5, 7), (68, 3.4)]
    return [ringed("vbody", (0, 0, 0), rows, m["cord"], 18), ringed("vshell", (0, 0, 0), [(0, 5.9), (0, 6.6), (8.6, 6.6)], m["steel"], 18)]


def c13(m, mat="power"):
    """Mains plug: mating face at the origin looking -y (into the inlet), body towards +y."""
    rr = lambda w, h, r, y: geo.xz(geo.rrect(w, h, r, 3), y)  # noqa: E731
    nose = geo.loft("c13n", [geo.xz(chamfer(0, 0, 23.6, 16.0, 4.6, 1.2), y) for y in (-10, 1)], m[mat])
    rows = [(27.4, 20.4, 3, 0.4), (28.4, 21.4, 3.4, 1.2), (28.4, 21.4, 3.4, 16), (25.5, 19.4, 5, 24), (17, 15.5, 6, 32)]
    for i in range(5):
        y = 33 + i * 3.4
        w = 13.6 - i * 0.9
        k = min(6, w / 2 - 0.3)
        rows += [(w, w, k, y), (w, w, k, y + 1.9), (w - 3, w - 3, k - 1.5, y + 2.0), (w - 3, w - 3, k - 1.5, y + 3.3)]
    return [nose, geo.loft("c13", [rr(*r) for r in rows], m[mat])]


def far_mouse(m):
    return [geo.loft("f", [[Vector((x, y, z)) for y, z in ((-49, 1), (49, 1), (49, 22), (SEAM_Y, 34), (-49, 20.4))] for x in (-31, 31)], m["mouse"])]
