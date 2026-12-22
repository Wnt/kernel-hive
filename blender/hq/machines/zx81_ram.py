"""Sinclair 16K RAM pack, on the edge connector of the ZX81. Millimetres; x = 0 its middle, y = 0 the face with the
marks, rear +y, z = 0 its underside. Sizes and their sources: zx81.sources.md."""

import geo
from machines import zx81_art as prints
from machines import zx81_case as case

W, D, H, WALL = 76.0, 29.7, 77.2, 2.3
CX = 4.9  # middle of the connector
AT = (36.7, 175.5, 1.3)  # in the frame of the computer
FOOT = 10.6  # lower edge of the face


def part(z):
    """Depth at which the two halves meet: the parting line leans, the front half is the deeper one at the top."""
    return 11.7 + 3.3 * z / H


def shell(name, y0, y1, face, mat, inset=0.0):
    """Half a box: its round-edged end at `face`, open at the other end when inset. y0 or y1 may be a function of the height."""
    def lp(i, y):
        pts = geo.rrect(W - 2 * i - 2 * inset, H - 2 * i - 2 * inset, max(1.8 - inset - i * 0.4, 0.3), 3, 0, H / 2)
        return [q for x, z in pts for q in geo.xz([(x, z)], y(z) if callable(y) else y)]

    s = 1 if face == y0 else -1
    if inset:
        far = y1 if face == y0 else y0
        return geo.loft(name, [lp(0, face + s * WALL), lp(0, (lambda z: far(z) + s * 5) if callable(far) else far + s * 5)], mat)
    r = 1.5
    round_ = [lp(i, face + s * v) for i, v in geo.edge_arc(r, 3)]
    return geo.loft(name, [*round_, lp(0, y1 if face == y0 else y0)], mat)


def pin(m, x, z, y, s, rad=2.2):
    """Screw head sunk in a face that looks to s (-1 front, 1 rear)."""
    a, b = sorted((y - s * 1.1, y - s * 0.5))
    p = [geo.cylinder("ramscrew", rad, a, b, "y", m["screw"], (x, z), 14, 0.25)]
    return p + [geo.box("cross", (u, 0.14, v), (x, y - s * 0.44, z - v / 2), m["void"], 0) for u, v in ((rad * 1.3, 0.6), (0.6, rad * 1.3))]


def dome(m, x, z):
    """Domed screw head standing on the front face."""
    ring = [geo.xz([(x + r * c, z + r * s) for c, s in geo.rrect(2, 2, 1, 4)], y) for r, y in ((2.75, 0.2), (2.75, -0.35), (2.45, -0.85), (1.7, -1.25), (0.8, -1.4))]
    p = [geo.loft("ramscrew", ring, m["screw"], False)]
    return p + [geo.box("cross", (u, 0.3, v), (x, -1.32, z - v / 2), m["void"], 0) for u, v in ((2.0, 0.55), (0.55, 2.0))]


def front(m, arts):
    ob = shell("ramfront", 0, lambda z: part(z) - 0.06, 0, m["case"])
    geo.cut(ob, [shell("t", 0, part, 0, None, WALL)], m["case"])
    geo.cut(ob, [geo.box("t", (14, 14.0, FOOT + 2), (-W / 2 + 4.3, 0, -2), None, 0)], m["case"])  # notch beside the connector
    geo.cut(ob, [geo.box("t", (23.3, 14.0, FOOT - 2.2), (24.0, 0, 2.2), None, 0)], m["case"])  # the connector's room; the side wall stays closed
    p = [ob, geo.box("ramskirt", (W - 1.0, 2.0, FOOT + 2.0), (0, 8.0, 0.3), m["case"], 0)]
    p.append(geo.box("ramlip", (62.0, 6.4, 2.45), (4.0, -1.2, 0), m["case"], 0.5, 2))
    # connector: a block with one long mouth, 23 ways above and below, the key at the third
    x0, y0, z0 = CX - 30.15, -15.7, 2.4
    b = geo.box("edgeblock", (60.3, 19.7, 10.0), (CX, y0 + 9.85, z0), m["black"], 0.3, 1)
    first = CX - 11 * 2.54
    ways = [first + i * 2.54 for i in range(23) if i != 2]
    geo.cut(b, [geo.box("t", (1.8, 6, 6.8), (x, y0 + 2, z0 + 1.6), None, 0) for x in ways], m["void"])
    geo.cut(b, [geo.box("t", (58.4, 16, 2.2), (CX, y0 + 1, z0 + 3.9), None, 0)], m["void"])
    p.append(b)
    p.append(geo.box("key", (1.4, 7, 2.6), (first + 2 * 2.54, y0 + 4.2, z0 + 3.7), m["black"], 0))
    for x in ways:  # leaf springs above and below the mouth
        for s in (-1, 1):
            zs = [z0 + 5 + s * q for q in (2.9, 1.0, 1.35, 2.9)]
            pts = [(y0 + 0.5, zs[0]), (y0 + 1.9, zs[1]), (y0 + 4.6, zs[2]), (y0 + 4.6, zs[3])]
            p.append(geo.prism("way", pts, "x", x - 0.6, x + 0.6, m["gold"]))
    for x in (-30.0, 29.8):
        p += dome(m, x, 18.3)
    p.append(geo.move(case.rim_line(m, arts, 33.9, (-34.6, 69.2, 0.05)), (0, 0, 0), (90, 0, 0)))
    for name, key, z in (("ramsinclair", "sinclair_ram", 69.2), ("ram16", "ram16", 61.1)):
        k = m["case"] if key != "ram16" else m["red"]
        p.append(geo.move(case.raised(name, arts[key], (-34.6, z, 0.12), 0.5, k, k, 0.05 if key == "ram16" else 0.09), (0, 0, 0), (90, 0, 0)))
    return p


def rear(m, arts):
    ob = shell("ramrear", lambda z: part(z) + 0.06, D, D, m["case"])
    geo.cut(ob, [shell("t", part, D, D, None, WALL)], m["case"])
    geo.cut(ob, [geo.cylinder("t", 2.6, D - 1.2, D + 1, "y", None, (x, 71.6), 18) for x in (-32.6, 32.6)], m["case"])
    geo.cut(ob, [geo.box("t", (20, 1.2, 6), (0, part(z + 3), z), None, 0) for z in (-3, H - 3)], m["void"])
    p = [ob]
    for x in (-32.6, 32.6):
        p += pin(m, x, 71.6, D - 0.0, 1)
    w, h = prints.RAMBACK
    p.append(geo.decal("d_ramback", w, h, (0, D + 0.05, 5.5 + h / 2), (-1, 0, 0), (0, 0, 1), m["decal"], arts["ramback"][0]))
    for x in (-28.8, 28.8):  # two ribs on the rear half, reaching 1.7 mm under the front one; blunt, a little sloped
        f = [(x + a, y, 0.3) for a, y in ((-0.8, 10.0), (0.8, 10.0), (0.8, 21.8), (0.35, 22.6), (-0.35, 22.6), (-0.8, 21.8))]
        p.append(geo.hull("ramrib", [(a, b if b < 20 else b - 1.0, -2.0) for a, b, _ in f], [(a, b, 0.3 if b > 12 else -0.05) for a, b, _ in f], m["case"]))
    lip = [[q for x, z in geo.rrect(W - 2 * i, H - 2 * i, 1, 2, 0, H / 2) for q in geo.xz([(x, z)], part(z) + e)] for i, e in ((WALL + 0.1, 3), (WALL + 0.1, -1.6), (WALL + 1, -1.6), (WALL + 1, 3))]
    p.append(geo.loft("ramliner", lip, m["case"], closed=True))
    return p


def far_box(m):
    return [geo.box("f", (W, D, H), (0, D / 2, 0), m["case"], 0)]


