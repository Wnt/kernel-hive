"""The two-button wheel mouse of the set, in its own frame: middle at 0, 0, the buttons towards +Y, z 0 the desk.

Shape and joints are read off the maker's pictures of the same mouse from the left rear; no print shows on it there, so none is
drawn. Its size is an ESTIMATE. Sources: prius330j.sources.md.
"""

import math

import geo

from machines.deskproen_kit import curve, ribbon, tree

L, W, HIGH = 118.0, 62.0, 38.0
HALF = curve(
    [
        (-59, 0.1),
        (-58.2, 7),
        (-55, 14.5),
        (-48, 22),
        (-36, 28),
        (-18, 31),
        (4, 30.6),
        (24, 29.2),
        (42, 27.8),
        (52, 26),
        (57, 22),
        (59, 14),
    ]
)
CREST = curve(
    [(-59, 10), (-54, 16.5), (-44, 25), (-30, 32.6), (-14, 37), (0, 38), (16, 35.6), (34, 29.4), (50, 22), (59, 17)]
)
YS = [-59, -58.6, -57.2, -55, -51, -45, -37, -27, -15, -3, 9, 20, 30, 39, 47, 53, 56.6, 58.4, 59]
JOINT = 6.0
# seam of the lower shell on both flanks (y, z): from the nose over the thumb's side down to the joint near the desk
ARC = [
    (58, 12.6),
    (54, 14.6),
    (47, 17.2),
    (38, 19.4),
    (28, 20.4),
    (18, 19.8),
    (9, 17.2),
    (2, 13.4),
    (-4, 9.4),
    (-9, 7.0),
    (-15, JOINT),
    (-25, JOINT),
    (-36, JOINT),
    (-46, JOINT),
    (-53, JOINT),
    (-57.4, JOINT),
]
WHEEL = 32.0
CROSS = 13.0


def mouse(m, arts):
    plan = [(HALF(y), y) for y in YS] + [(-HALF(y), y) for y in reversed(YS)]

    def ring(k, h):
        return [geo.Vector((x * k, y * k, 2.2 + (CREST(y * k) - 2.2) * h)) for x, y in plan]

    ks = [
        (0.955, 0.0),
        (0.98, 0.08),
        (0.994, 0.15),
        (1.0, 0.24),
        (0.997, 0.42),
        (0.98, 0.58),
        (0.945, 0.71),
        (0.885, 0.815),
        (0.79, 0.895),
        (0.65, 0.95),
        (0.46, 0.982),
        (0.24, 0.997),
        (0.05, 1.0),
    ]
    body = geo.loft("mouse", [ring(*q) for q in ks], m["pale"], False, True)
    geo.shade(body, math.radians(60))
    base = geo.loft(
        "mousebase",
        [[geo.Vector((x * 0.93, y * 0.93, 0.8)) for x, y in plan], ring(0.955, 0.0)],
        m["pale"],
        True,
        False,
    )
    t = tree(body)
    down = geo.Vector((0, 0, -1))

    def drop(x, y):
        return t.ray_cast(geo.Vector((x, y, 90)), down)[0]

    def flank(s, y, z):
        hit = t.ray_cast(geo.Vector((s * 80, y, z)), geo.Vector((-s, 0, 0)))[0]
        return hit or t.find_nearest(geo.Vector((s * HALF(y), y, z)))[0]

    def seam(pts, k=3, w=0.55, up=0.2):
        path = [a.lerp(b, i / k) for a, b in zip(pts, pts[1:], strict=False) for i in range(k)] + [pts[-1]]
        at = [t.find_nearest(q)[:2] for q in path]
        rows = []
        for i, (q, nor) in enumerate(at):
            along = at[min(i + 1, len(at) - 1)][0] - at[max(i - 1, 0)][0]
            side = along.cross(nor).normalized() * w / 2
            rows.append([t.find_nearest(q + side * s)[0] + nor * up for s in (-1, 1)])
        return ribbon("mline", rows, m["seam"])

    nose = [t.ray_cast(geo.Vector((x, 95, 12.4)), geo.Vector((0, -1, 0)))[0] for x in (-12, -6, 0, 6, 12)]
    arcs = {s: [flank(s, *q) for q in ARC] for s in (-1, 1)}
    out = [body, base, seam([*reversed(arcs[-1]), *nose, *arcs[1]], 4)]
    out.append(seam([drop(x, CROSS + 3.0 * (x / 27) ** 2) for x in range(-27, 28, 6)] + [drop(27, CROSS + 3)]))
    out[-1].name = "mcross"
    out.append(seam([drop(0, y) for y in (CROSS, 18, WHEEL - 10)]))
    out.append(seam([drop(0, y) for y in (WHEEL + 10, 48, 54, 57)]))
    # wheel in its oval opening
    z = drop(0, WHEEL).z
    lean = (drop(0, WHEEL + 7).z - drop(0, WHEEL - 7).z) / 14
    turn = [(math.cos(math.tau * i / 22), math.sin(math.tau * i / 22)) for i in range(22)]
    hole = [
        [drop(a * c, WHEEL + d * s) + geo.Vector((0, 0, 0.1)) for c, s in turn]
        for a, d in ((5.4, 10.4), (4.4, 8.6), (2.6, 5.4), (0.9, 2.2))
    ]
    out.append(geo.loft("wheelhole", hole, m["dark"], False, True))
    tilt = math.degrees(math.atan(lean))
    tyre = geo.cylinder("mwheel", 10.4, -3.4, 3.4, "x", m["wheel"], (0, 0), 28, 1.2)
    out.append(geo.move(tyre, (0, WHEEL, z - 6.8), (tilt, 0, 0)))
    out.append(geo.cylinder("mboot", 3.4, L / 2 - 5, L / 2 + 6, "y", m["cable"], (0, 9.0), 14, 0.6))
    for x, y in ((-15, 45), (15, 45), (-15, -40), (15, -40)):
        out.append(geo.cylinder("mpad", 4, 0, 1.4, "z", m["rubber"], (x, y), 12, 0))
    return out


NOSE = (0.0, L / 2 + 5, 9.0)


def far(k):
    ys = [-59, -55, -42, -10, 25, 50, 59]
    plan = [(max(HALF(y), 3), y) for y in ys] + [(-max(HALF(y), 3), y) for y in reversed(ys)]
    ring = lambda q, h: [geo.Vector((x * q, y * q, 1 + (CREST(y * q) - 1) * h)) for x, y in plan]  # noqa: E731
    return [geo.loft("f", [ring(0.96, 0), ring(1, 0.35), ring(0.9, 0.8), ring(0.5, 0.98)], k, False, True)]


__all__ = ["NOSE", "far", "mouse"]
