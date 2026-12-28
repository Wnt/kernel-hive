"""One IBM 729 tape unit, 29 x 34 x 69 in: covers, front door with its sliding window, operator's panel, reels, rollers and vacuum columns.

Heights and widths of the front are measured from two photos (tape_ibm7094.sources.md). x is from the unit's middle, front -Y.
"""

import math

import geo
from machines import tape_ibm7094_art as art
from machines import tape_ibm7094_run as run
from machines.ibm7094_kit import K, box, mark

W, D, H = 368.3, 431.8, 1752.6  # half width, half depth, height
F = -D
BASE = 105
DECK = F + 130
HEAD = (1637, 1741)  # white header of the door
STRIP = (-209, 205, 1661, 1714)  # operator's panel
BAR = (1169, 1183)
WINDOW = 424  # travel of the sliding glass
HUBS = (-146, 146, 1485)
REEL = 133.4  # 10 1/2 in
TAPE = DECK - 46  # front edge of the tape, on the reels as in the columns
REELS = TAPE - 5  # front of the reels


def disc(k, name, x, y, z, r, n=40):
    """Round printed face looking to the front."""
    u0, v0, u1, v1 = k.rects[name][0]
    pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    a = k._add([(x + r * c, y, z + r * s) for c, s in pts])
    k.poly(
        [a + i for i in range(n)], [(u0 + (u1 - u0) * (0.5 + c / 2), v0 + (v1 - v0) * (0.5 + s / 2)) for c, s in pts]
    )


def cabinet(m, arts, mat, cx):
    """Frame, covers, base: {part: [objects]}."""
    x0, x1 = cx - W, cx + W
    k = K(arts, mat)
    for x in (x0 + 5, x1 - 30):
        for y in (F + 42, D - 32):
            k.slab(x, x + 25, y, y + 25, 100, H - 12, "frame")
        for z in (100, 700, H - 40):
            k.slab(x, x + 25, F + 67, D - 32, z, z + 25, "frame")
    for z in (100, H - 40):
        for y in (F + 42, D - 32):
            k.slab(x0 + 30, x1 - 30, y, y + 25, z, z + 25, "frame")
    k.slab(x0 + 30, x1 - 30, F + 67, D - 32, 100, 104, "void")
    k.slab(x0 + 14, x1 - 14, F + 30, D - 12, 66, 100, "black")
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.slab(cx + sx * 290 - 20, cx + sx * 290 + 20, sy * 330 - 26, sy * 330 + 26, 56, 66, "frame")
            k.at(cx + sx * 290, sy * 330, 32).tube([(32, -13), (32, 13)], "rubber", "x", 16)
            k.at()
    out = {"frame": [k.out("frame_metal")]}
    out["top"] = [box("top", x0, x1, F + 2, D, H - 10, H, m["side"], 2.0)]
    for s, n in ((-1, "side_left"), (1, "side_right")):
        a, b = sorted((cx + s * (W - 4), cx + s * W))
        out[n] = [box(n, a, b, F + 40, D, 96, H - 12, m["side"], 1.0)]
    k = K(arts, mat)
    k.on((cx, D - 1, 0), (-1, 0, 0))
    for a, b in ((-362, 106), (109, 362)):
        k.slab(a, b, 100, H - 14, -6, 0, "side", 1.0)
    k.slab(70, 84, 860, 990, 0, 7, "trim", 1.5, floor=False)
    for i in range(12):
        k.slab(-300, 40, 180 + 16 * i, 187 + 16 * i, 0, 0.6, "void", floor=False)
    out["rear_door"] = [k.out("rear_door")]
    return out


def front_door(arts, mat, glass, cx):
    """Door in its aluminium trim, hinged at the right: white header and sides, clear middle."""
    k = K(arts, mat)
    k.on((cx, F, 0))
    for s in (-1, 1):
        a, b = sorted((s * (W - 18), s * W))
        k.slab(a, b, BASE, H - 12, -38, 0, "trim", 1.5)
        a, b = sorted((s * 206, s * (W - 18)))
        k.slab(a, b, BASE + 21, BAR[0] - 1, -13, -2, "white", 0.8)
        a, b = sorted((s * 322, s * (W - 18)))
        k.slab(a, b, BAR[1], HEAD[0], -30, -21, "black")
    k.slab(18 - W, W - 18, HEAD[1], H - 12, -38, 0, "trim", 1.5)
    k.slab(18 - W, W - 18, BASE, BASE + 20, -38, 0, "trim", 1.5)
    k.slab(18 - W, W - 18, *BAR, -14, 0, "bar", 1.2)
    a, b, c, d = STRIP
    for x0, x1, z0, z1 in ((18 - W, a, *HEAD), (b, W - 18, *HEAD), (a, b, HEAD[0], c), (a, b, d, HEAD[1])):
        k.slab(x0, x1, z0, z1, -12, -2, "white")
    k.slab(-78, 78, 1121, 1163, -5, 0, "black")
    k.label("badge", 155, 42, 0, 1142, 0.3)
    door = k.out("door_metal")
    g = K({"flat": {"g": (0.5, 0.5)}, "rects": {}}, glass)
    g.on((cx, F, 0))
    g.slab(-206, 206, BASE + 20, BAR[0], -9, -6, "g")
    return [door, g.out("door_glass")]


def window(arts, mat, glass, cx):
    """Sliding glass with its handle bar."""
    g = K({"flat": {"g": (0.5, 0.5)}, "rects": {}}, glass)
    g.on((cx, F, 0))
    g.slab(-346, 346, BAR[0] + 4, HEAD[0] + 3, -19, -16, "g")
    k = K(arts, mat)
    k.on((cx, F, 0))
    k.slab(-214, 214, 1617, 1633, -16, -9, "bar", 0.8, floor=False)
    k.slab(-214, 214, 1611, 1617, -16, -1, "bar", 1.0, floor=False)
    return [g.out("window_glass"), k.out("window_bar")]


def panel(m, arts, mat, cx, n):
    """Operator's panel: address wheel, seven lights and five keys. Returns its objects, lamps marked."""
    a, b, c, d = STRIP
    y = F + 13
    k = K(arts, mat)
    k.on((cx, y, 0))
    k.slab(a + 1, b - 1, c + 1, d - 3, -90, 0, "black")
    k.slab(-193, -142, 1665, 1668, 0, 5, "steel", 0.8, floor=False)
    out = []
    lamp = K(arts, mat)
    lamp.on((cx, y, 0))
    lamp.slab(-187, -148, 1671, 1711, 0, 1.2, "band", floor=False)
    out.append(mark(lamp.out("caps_band"), f"lamp_drive_{n}_address_power"))
    words = K({"flat": {}, "rects": arts["legend"]}, m["legend"])
    words.on((cx, y, 0))
    words.label(str(n), 38, 38, -167.5, 1690, 1.6)
    for i in range(5):
        x = -51 + 56.5 * i
        k.slab(x - 25, x + 25, 1665, 1685, 0, 5, "white", 1.0, floor=False)
        k.label(f"key_{i}", 48, 18, x, 1675, 5.2)
    for name, (_, col, half, colour) in art.CAPS.items():
        x, w = -51 + 56.5 * col + half * 13, 24 if half else 50
        q = K(arts, mat)
        q.on((cx, y, 0))
        q.slab(x - w / 2, x + w / 2, 1690, 1710, 0, 2.5, colour, 0.6, floor=False)
        out.append(mark(q.out("caps_lamp"), f"lamp_drive_{n}_{name}"))
        words.label(name, w, 20, x, 1700, 2.8)
    return [k.out("panel_op"), words.out("words_op"), *out]


def reels(arts, mat, cx):
    """File reel of clear plastic at the left, white machine reel at the right, each on a hub with a square latch."""
    out = []
    for i, x in enumerate(HUBS[:2]):
        k = K(arts, mat)
        col = "reelwhite" if i else "clear"
        k.at(cx + x, 0, HUBS[2]).tube([(REEL, REELS), (REEL, REELS + 2.5)], col, "y", 40)
        k.tube([(REEL, REELS + 20), (REEL, REELS + 23)], col, "y", 40)
        k.tube([(run.PACKS[i], REELS + 2), (run.PACKS[i], REELS + 20)], "tapeedge", "y", 32)
        k.at()
        disc(k, "reel_white" if i else "reel_clear", cx + x, REELS - 0.3, HUBS[2], REEL)
        h = K(arts, mat)
        h.at(cx + x, 0, HUBS[2]).tube([(46, REELS - 14), (49, REELS - 11), (49, DECK)], "steel", "y", 28)
        h.at()
        disc(h, "hub", cx + x, REELS - 14.3, HUBS[2], 46, 28)
        out.append(([k.out(f"reel_{i}")], [h.out(f"hub_{i}")]))
    return out


def transport(arts, mat, cx):
    """Deck with hubs' neighbours: rollers, capstans, head and columns."""
    k = K(arts, mat)
    k.at(cx)
    k.slab(-338, 338, DECK, DECK + 12, 1125, 1640, "deck")
    k.slab(-206, 206, DECK, DECK + 12, 128, 1125, "deck2")
    for s in (-1, 1):
        for (x, z, r), col in ((run.OUTER, "steel"), (run.GUIDE, "steel"), (run.IDLER, "rubber")):
            k.at(cx + s * x, 0, z)  # the tape runs between two flanges
            f = 2.5 if col == "steel" else 0
            r -= 0.5  # clear of the tape on it
            rim = [(r - 3, DECK - 53), (r + f, DECK - 52), (r + f, DECK - 48), (r, DECK - 47)] if f else [(r, DECK - 52)]
            back = [(r, DECK - 32), (r + f, DECK - 31), (r + f, DECK - 28), (r - 4, DECK - 27)] if f else [(r, DECK - 28)]
            k.tube([*rim, *back, (r - 4, DECK)], col, "y", 16)
            k.tube([(r - 3.5, DECK - 53.6), (r - 3.5, DECK - 53)], "black", "y", 16)
        k.at(cx + s * 108, 0, 1337).tube([(10, DECK - 52), (13, DECK - 50), (13, DECK)], "rubber", "y", 12)
        k.tube([(9.5, DECK - 52.6), (9.5, DECK - 52)], "steel", "y", 12)
        k.at(cx + s * 135, 0, 1287).tube([(9.5, DECK - 49), (9.5, DECK)], "steel", "y", 12)  # drive capstan
        k.at(cx + s * 97, 0, 1275, ry=-s * 45)  # arm of the prolay idler
        k.slab(-5, 5, DECK - 60, DECK - 54, -22, 19, "steel", 1)
        k.at(cx)
        for a, b, z in ((183, 202, 1300), (103, 121, 1262)):
            p, q = sorted((s * a, s * b))
            k.slab(p, q, DECK - 46, DECK, 165, z, "bar", 1.0)
        p, q = sorted((s * 121, s * 183))
        k.slab(p, q, DECK - 6, DECK, 165, 1150, "column")
        k.slab(p, q, DECK - 30, DECK, 1150, 1225, "deck2")
        k.slab(p, q, DECK - 40, DECK - 6, 165, 178, "black")
        for z in run.HOLES:
            k.at(cx + s * 152, 0, z).tube([(4, DECK - 6.4), (4, DECK - 6)], "void", "y", 12)
        k.at(cx)
        for z in (420, 950):
            p, q = sorted((s * 106, s * 116))
            k.slab(p, q, DECK - 53, DECK - 46, z, z + 62, "bar", 1.0)
    k.slab(-202, 202, DECK - 46, DECK, 128, 165, "deck2")
    # head: two dark covers with a light outline and the works between them
    for w, z0, z1, y in ((55, 1148, 1279, 64), (52, 1322, 1375, 60)):
        k.slab(-w, w, DECK - y, DECK, z0, z1, "deck2", 1.0)
        for a, b, c, d in (
            (-w, w, z1 - 3, z1),
            (-w, w, z0, z0 + 3),
            (-w, 3 - w, z0 + 3, z1 - 3),
            (w - 3, w, z0 + 3, z1 - 3),
        ):
            k.slab(a, b, DECK - y - 0.8, DECK - y, c, d, "bar")
    k.slab(-56, 56, DECK - 33, DECK, 1284, 1318, "black")
    k.slab(-40, 40, DECK - 48, DECK - 33, 1288, 1300, "steel", 1.0)
    for x in (-46, -20, 20, 46):
        k.slab(x - 7, x + 7, DECK - 50, DECK - 33, 1303, 1316, "steel", 1.5)
    k.slab(-24, 24, DECK - 26, DECK, 1440, 1530, "black", 3)
    k.at(cx - 258, 0, 1325).tube([(5, DECK - 10), (5, DECK)], "steel", "y", 12)
    k.at()
    return [k.out("transport")]


def tape(arts, mat, cx):
    """The half-inch tape: from the file reel to its first roller, from there to the last one, and to the machine reel. The hall draws
    it anew as it runs (`runs`, docs/lab/HQ-LIVE-PARTS.md)."""
    path = run.path()
    # each reel takes its end along when it is taken off, cut just clear of the roller
    a, b = (tuple(q + (p - q) * 0.2 for p, q in zip(*ends, strict=True)) for ends in (path[:2], path[:-3:-1]))
    return [strip(arts, mat, cx, part) for part in ([path[0], a], [a, *path[1:-1], b], [b, path[-1]])]


def strip(arts, mat, cx, path):
    k = K(arts, mat)
    for (xa, za), (xb, zb) in zip(path, path[1:], strict=False):
        n = k._add(
            [(cx + xa, TAPE, za), (cx + xb, TAPE, zb), (cx + xb, TAPE + run.WIDE, zb), (cx + xa, TAPE + run.WIDE, za)]
        )
        k.poly([n, n + 1, n + 2, n + 3], "tape")
        # an edge towards the viewer, so that the loop reads from the front
        f = run.EDGE / 2 / (math.hypot(xb - xa, zb - za) or 1)
        dx, dz = -(zb - za) * f, (xb - xa) * f
        n = k._add(
            [(cx + x + q * dx, TAPE, z + q * dz) for x, z, q in ((xa, za, -1), (xb, zb, -1), (xb, zb, 1), (xa, za, 1))]
        )
        k.poly([n, n + 1, n + 2, n + 3], "taperim")
    return k.out("tape")


def blue_cover(m, cx):
    return [box("bluecover", cx - 97, cx + 97, DECK - 50, DECK - 44, 167, 1147, m["blue"], 1.5, 2)]


def service(arts, mat, cx):
    """What the open door shows beside the columns: service panel, clutch adjustments and column switches."""
    k = K(arts, mat)
    k.at(cx)
    k.slab(-334, -206, DECK + 40, DECK + 46, 128, 1125, "deck2")
    k.slab(206, 334, DECK + 40, DECK + 46, 128, 1125, "deck2")
    for x, name, w, h, z in ((-270, "ce", 116, 130, 760), (270, "clutch", 100, 160, 800)):
        k.slab(x - w / 2 - 3, x + w / 2 + 3, DECK, DECK + 40, z - h / 2 - 3, z + h / 2 + 3, "sheet")
        k.on((cx + x, DECK - 0.4, z))
        k.label(name, w, h)
        k.at(cx)
    for s in (-1, 1):
        for z in (330, 600, 1000):
            a, b = sorted((s * 208, s * 238))
            k.slab(a, b, DECK - 30, DECK + 10, z - 60, z + 60, "sheet", 1.5)
            k.slab(a + 8, b - 8, DECK - 34, DECK - 30, z - 20, z + 20, "black")
    k.at()
    return [k.out("service")]


def far(m, c):
    out = []
    for cx in (-750, 0, 750):
        out.append(box("f", cx - W, cx + W, F + 78, D, 66, H, c))
        # the reels are drawn on a flat front of the deck, just before the hubs
        out.append(box("f", cx - W + 20, cx + W - 20, F + 62, F + 78, BAR[1], HEAD[0], c))
        for s in (-1, 1):
            a, b = sorted((cx + s * (W - 6), cx + s * W))
            out.append(box("f", a, b, F + 38, F + 78, 96, H, c))
        out.append(box("f", cx - W, cx + W, F + 38, F + 78, H - 10, H, c))
        for s in (-1, 1):
            a, b = sorted((cx + s * 206, cx + s * W))
            out.append(box("f", a, b, F, F + 38, BASE, BAR[1], c))
            a, b = sorted((cx + s * (W - 20), cx + s * W))
            out.append(box("f", a, b, F, F + 38, BAR[1], H, c))
        out.append(box("f", cx - W + 20, cx + W - 20, F, F + 38, HEAD[0], H, c))
        out.append(box("f", cx - 206, cx + 206, F, F + 38, BASE, BASE + 20, c))
        for sx in (-1, 1):
            for sy in (-1, 1):
                out.append(geo.cylinder("f", 32, cx + sx * 290 - 13, cx + sx * 290 + 13, "x", c, (sy * 330, 32), 6))
    return out
