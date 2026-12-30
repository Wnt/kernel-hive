"""Measures and small helpers shared by the p5 550Q files. Millimetres; origin on the floor under the middle of the 533 x 201 x 779 mm
body, front -Y. `X(q)` turns a place counted from the left edge of the front, as read off the photograph, into x."""

import math

import geo
import pipeline as pl

W, H, D = 201.0, 533.0, 779.0  # IBM's measures
HALF = W / 2
FRONT, BACK = -D / 2, D / 2
DOOR = 45.0  # thickness of the door
COVER = FRONT + DOOR + 1.0  # face of the front cover
SIDE = COVER + 55.0  # joint between the front cover and the side covers
HOOD = BACK - 76.5  # joint between the side covers and the rear hood
REAR = HOOD - 4.0  # face of the chassis' rear sheet
ROOF = 477.0  # top of the body behind the cap
FLOOR = 12.0  # underside of the body
MEDIA = COVER + 9.0  # face of the drives and the disk carriers


def X(q):
    return q - HALF


def rear(px, py):
    """x and z of a place on IBM's drawing iphau721, 0.593 mm to the pixel."""
    return -(px - 568.5) * 0.593, (983 - py) * 0.593


def slab(name, x0, x1, z0, z1, y0, y1, mat, r=0.0, seg=1):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def rect(x0, x1, z0, z1, r=0.0, seg=2):
    if not r:
        return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    return geo.rrect(x1 - x0, z1 - z0, r, seg, (x0 + x1) / 2, (z0 + z1) / 2)


def disc(x, z, r, n=16, a=0.0):
    return [(x + r * math.cos(2 * math.pi * i / n + a), z + r * math.sin(2 * math.pi * i / n + a)) for i in range(n)]


def plug(pts, y0, y1):
    """Cutter through a front plane."""
    return geo.prism("c", pts, "y", y0, y1, None)


def turned(name, x, z, stations, mat, n=16, cap0=True, cap1=False):
    """Round part on the front plane: (radius, y) from its face backwards."""
    return geo.loft(name, [geo.xz(disc(x, z, r, n), y) for r, y in stations], mat, cap0, cap1)


def arc_bar(name, x0, x1, z0, z1, y, bow, t, mat, n=8, flat=0.0):
    """Bar along x that bows `bow` towards the front between its ends at depth y; `flat` is the share kept straight."""
    loops = []
    for i in range(n + 1):
        u = i / n
        k = min(1.0, math.sin(math.pi * u) / math.cos(math.pi * flat / 2)) if flat else math.sin(math.pi * u)
        x, f = x0 + (x1 - x0) * u, y - bow * k
        loops.append(
            [geo.Vector((x, f, z0)), geo.Vector((x, f, z1)), geo.Vector((x, f + t, z1)), geo.Vector((x, f + t, z0))]
        )
    return geo.loft(name, loops, mat)


def hexes(x0, x1, z0, z1, cols, r=2.9):
    """Middles of a staggered field of holes."""
    px = (x1 - x0) / (cols - 1)
    pz = px * 2 / math.sqrt(3)
    out = []
    for c in range(cols):
        z = z0 + (pz / 2 if c % 2 else 0)
        while z <= z1 + 0.01:
            out.append((x0 + px * c, z))
            z += pz
    return out, r


def holes(ob, field, y0, y1, inner, n=6):
    """Cut the field through `ob`."""
    at, r = field
    geo.cut(ob, [plug(disc(x, z, r, n, math.pi / 6 if n == 6 else 0), y0, y1) for x, z in at], inner)
    return ob


def tinted(ob, arts, name):
    """All of `ob` in the plain colour `name` of the print sheet: for lamps, which keep the sheet's material."""
    for d in pl.layer(ob.data, "art").data:
        d.uv = arts["swatch"][name]
    return ob
