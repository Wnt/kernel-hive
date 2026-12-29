"""Measures and small parts shared by the modules of the Xserve (Early 2008).

Server frame: middle x = 0, front of the bezel y = F, rear of the cover y = B, underside of the chassis z = 0, millimetres. x, z of the
front and the rear were read from the two scale drawings of Apple's User's Guide (January 2008, pages 6 and 8), whose zero is the foot of
the bezel: `UP` higher here. Rear drawings are seen from behind, so `rear(u)` turns their x round.
"""

import math

import geo
import pipeline as pl

from machines.dl380g9_kit import block, disc, hexagon, rect, sheet

W, D, H = 441.4, 762.0, 44.2
F, B = -D / 2, D / 2
UP = 3.0  # foot of the bezel over the underside
FLOOR = B - 1.6  # the chassis' own rear plate, behind the flange of the cover
SLOTS = B - 11.0  # the two covers of the expansion slots lie this deep
PITCH = 44.45

SWATCH = {
    # sockets and display, the names g5_ports and g5_display ask for
    "white": "#e9eae8", "pale": "#d5d8d9", "sock": "#33363a", "dark": "#141618", "black": "#08090a", "tongue": "#d8d9d6", "tongue_d": "#26282b",
    "gold": "#b99a55", "bright": "#d4d2cc", "pad": "#a9b0b8", "cable": "#e4e5e2",
    # the server
    "plastic": "#5b6468", "funnel": "#7e898d", "lever": "#5a6971", "inlet": "#34383b", "lens": "#1d2022", "lens_g": "#8fa695", "lens_c": "#b9bdbf",
    "nickel": "#cdc9bf", "zinc": "#b3b2ac", "tag": "#c3cbd0", "lilac": "#c9c8d6", "disk": "#c6c8c8", "fan": "#25282a", "cord": "#1c1d1f", "blank": "#26282b",
    "fcage": "#cfcfc9", "fccable": "#1d1e21", "washer": "#17181a", "under": "#eceded", "ball": "#8d9295", "side": "#dfe1e1",
}  # fmt: skip


def rear(u):
    return -u


def up(z):
    return z + UP


def ring(pts, y):
    return geo.xz(pts, y)


def geo_yz(pts, x):
    return geo.yz(pts, x)


def lathe(name, stations, mat, x, z, n=16, cap0=False, cap1=True):
    """Turned part along y: [(radius, y), ...]."""
    return geo.loft(name, [ring(disc(x, z, r, n), y) for r, y in stations], mat, cap0, cap1)


def pit(ob):
    """Walls that are looked at from inside."""
    ob.data.flip_normals()
    return ob


def well(name, pts, y0, y1, mat, floor=None):
    """Opening in the front plane from y0 to y1: walls that look inwards, and the floor."""
    s = 1 if y1 > y0 else -1
    wall = geo.loft(name, [ring(pts, y0), ring(pts, y1)], mat, False, False)
    c = [sum(p[i] for p in pts) / len(pts) for i in (0, 1)]
    f = max(wall.data.polygons, key=lambda p: p.area)
    if f.normal.x * (f.center.x - c[0]) + f.normal.z * (f.center.z - c[1]) > 0:
        wall.data.flip_normals()
    out = [wall]
    if floor:
        out.append(geo.face(name + "_floor", [(x, y1 - 0.02 * s, z) for x, z in pts], (0, -s, 0), floor))
    return out


KNURL = 5  # sides of a screw that one tile of the knurl covers


def knurled(name, m, arts, x, z, r, y0, y1, n=20):
    """Cylinder along y whose side carries the diamond knurl of the print sheet."""
    ob = geo.loft(name, [ring(disc(x, z, r, n), y0), ring(disc(x, z, r, n), y1)], m["print"], False, False)
    u0, v0, u1, v1 = arts["knurl"][0]
    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        a = math.atan2(p.center.z - z, p.center.x - x) % (2 * math.pi)
        k = int(a / (2 * math.pi) * n) % KNURL
        for li in p.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            q = math.atan2(c.z - z, c.x - x) % (2 * math.pi) / (2 * math.pi) * n
            far = (q - int(a / (2 * math.pi) * n)) % n  # 0 or 1
            s = (k + (1 if 0.5 < far < 1.5 else 0)) / KNURL
            t = (c.y - y0) / (y1 - y0)
            lay[li].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
    return ob


def thumbscrew(m, arts, x, z, y, s, name="thumbscrew"):
    """Captive screw with a knurled head; s = -1 looks to the front, 1 to the rear."""
    r = 6.13
    out = [lathe(name + "_neck", [(5.0, y), (5.0, y + s * 2.6)], m["nickel"], x, z, 20, False, False)]
    out.append(knurled(name + "_knurl", m, arts, x, z, r, y + s * 2.4, y + s * 13.4))
    out.append(lathe(name + "_foot", [(4.6, y + s * 2.4), (r, y + s * 2.4)], m["nickel"], x, z, 20, False, False))
    out.append(lathe(name + "_face", [(r, y + s * 13.4), (r - 0.5, y + s * 14.0)], m["steel"], x, z, 20, False, True))
    out.append(
        geo.decal("d_cross", 3.4, 3.4, (x, y + s * 14.06, z), (-s, 0, 0), (0, 0, 1), m["decal"], arts["phillips"][0])
    )
    for o in out[:4]:
        fix(o, (x, y + s * 7, z))
    return out


def fix(ob, mid):
    """Let every face look away from `mid`: lofts that run to the front come out inside out."""
    c = geo.Vector(mid)
    bad = sum((p.center - c).dot(p.normal) * p.area for p in ob.data.polygons)
    if bad < 0:
        ob.data.flip_normals()
    return ob


def swatch_uv(ob, m, arts, name):
    ob.data.materials.clear()
    ob.data.materials.append(m["sheet"])
    for lp in pl.layer(ob.data, "art").data:
        lp.uv = arts["swatch"][name]
    return ob


def hexes(x0, n, dx, zs, lo, hi, w=4.8, h=4.72):
    """Rows of punched hexagons cut off at the edge of their field."""
    out = []
    for i in range(n):
        for z in zs:
            p = hexagon(x0 + dx * i, z, w, h, lo, hi)
            if len(p) > 2:
                out.append(p)
    return out


def bent(name, pts, x0, x1, mat, t=1.0):
    """Sheet `t` thick bent along x; pts = (y, z) of its outer face."""
    line = [geo.Vector((0, y, z)) for y, z in pts]
    off = []
    for i, p in enumerate(line):
        a, b = line[max(i - 1, 0)], line[min(i + 1, len(line) - 1)]
        d = (b - a).normalized()
        off.append(p + geo.Vector((0, d.z, -d.y)) * t)
    poly = [(p.y, p.z) for p in line] + [(p.y, p.z) for p in reversed(off)]
    return geo.prism(name, poly, "x", x0, x1, mat)


def rounded_u(i, corners):
    """Outline of a flat part shrunk by `i`: corners (x, z, r, sx, sz, hollow) moved inwards along sx, sz."""
    out = []
    for x, z, r, sx, sz, hollow in corners:
        cx, cz = x + sx * r, z + sz * r
        q = max(r + i if hollow else r - i, 0.02)
        a = math.atan2(-sz, -sx)
        for k in range(6):
            t = a + (k / 5 - 0.5) * math.pi / 2 * (-1 if hollow else 1)
            out.append((cx + q * math.cos(t), cz + q * math.sin(t)))
    return out


__all__ = ["B", "D", "F", "FLOOR", "H", "PITCH", "SLOTS", "SWATCH", "UP", "W", "bent", "block", "disc", "fix", "geo_yz", "hexagon", "hexes", "knurled",
           "lathe", "pit", "rear", "rect", "ring", "rounded_u", "sheet", "swatch_uv", "thumbscrew", "up", "well"]  # fmt: skip
