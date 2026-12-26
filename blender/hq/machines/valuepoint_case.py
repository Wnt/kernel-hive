"""System unit of the IBM PS/ValuePoint 6384 (/D case): front moulding, sheet cover, drives, chassis.

Local frame: x 0 in the middle, y 0 the foremost plane of the front, z 0 the desk. Positions on the front
are written as measured in the rectified photo, from the left edge: X() turns them into the frame.
Sources: valuepoint.sources.md.
"""

import math

import commodore as cbm
import geo

from machines import valuepoint_live as live

W, D, H = 404.0, 420.0, 147.0  # outer size
SEAM = 17.0  # the front moulding ends and the sheet cover begins
SHELF0, SHELF1, FLOOR = 73.0, 90.0, 14.0  # the shelf climbs from z SHELF0 at y 0 to SHELF1 at the recess floor
RIB = 25.5  # top of the bottom strip
FACE = D - 2.0  # outer plane of the rear sheet
FACE525, FACE35 = FLOOR - 1.0, FLOOR + 2.4  # depth of the two drive fronts
UPPER, LOWER, FDD = (240.0, 386.5, 94.0, 137.0), (241.0, 389.0, 28.0, 71.0), (133.5, 230.0, 109.0, 134.0)


def X(u):
    return u - W / 2


def slab(u0, u1, z0, z1, y0, y1, r=0.0, mat=None, name="s"):
    pts = geo.rrect(u1 - u0, z1 - z0, max(r, 0.01), 3 if r else 0, X((u0 + u1) / 2), (z0 + z1) / 2) if r else [
        (X(u0), z0), (X(u1), z0), (X(u1), z1), (X(u0), z1)]  # fmt: skip
    return geo.prism(name, pts, "y", y0, y1, mat)


def bezel(m, arts):
    """Front moulding: high block on the left, recess with its sloped shelf, pillar on the right, ribbed foot."""
    mat = m["pearl"]
    ob = slab(0, W, 3.0, H - 1, 0, SEAM - 0.8, 0, mat, "bezel")
    big = 60
    # the recess, its left wall and its shelf sloping back: open to the top and to the right
    k = big / FLOOR
    front = [(X(107) - 22 * k, -big, SHELF0 - 17 * k), (X(W) + 90, -big, SHELF0 - 17 * k), (X(W) + 90, -big, H + 90), (X(107) - 22 * k, -big, H + 90)]
    back = [(X(129), FLOOR, SHELF1), (X(W) + 90, FLOOR, SHELF1), (X(W) + 90, FLOOR, H + 90), (X(129), FLOOR, H + 90)]
    geo.cut(ob, [geo.hull("s", front, back, None)])
    geo.cut(ob, [slab(-5, W + 5, -5, RIB, -5, 5.5)])
    geo.bevel(ob, 0.9, 2, 25)
    post = [(0, 9), (77, 82), (150.5, 155.5), (240.5, 245.5), (314, 319), (390, W)]
    parts = [ob]
    # hollow behind
    geo.cut(ob, [slab(2.6, 105, RIB + 3, H - 3.6, 2.6, 40)])
    geo.cut(ob, [slab(104, W - 2.6, RIB + 3, SHELF0 - 6, 2.6, 40)])
    geo.cut(ob, [slab(2.6, W - 2.6, 5.4, RIB + 3.2, 8.2, 40)])
    for u0, u1, z0, z1 in (UPPER, LOWER, FDD):
        geo.cut(ob, [slab(u0, u1, z0, z1, -5, 40, 0.5)])
    for a, b in post:
        parts.append(geo.box("rib", (b - a - 0.02, SEAM - 4, RIB - 1.6), (X((a + b) / 2), 2.4 + (SEAM - 4) / 2, 1.6), mat, 0.6, 1))
    pil = [(X(387.6), FLOOR + 0.5), (X(391), 6.5), (X(W), 6.5), (X(W), SEAM - 0.8), (X(387.6), SEAM - 0.8)]
    parts.append(geo.prism("pillar", pil, "z", 76, H - 1, mat, 0.8, 2))
    parts.append(geo.box("lockcap", (24.5, 10, 0.5), (X(58.7), 7.6, H - 1.25), mat, 0.2, 1))
    parts.append(geo.box("fill_lockgap", (25.3, 10.8, 0.12), (X(58.7), 7.6, H - 1.06), m["dark"], 0))
    parts += marks(m, arts) + controls(m, arts)
    return parts


def decal(m, arts, name, w, h, u, z, y):
    return geo.decal("d_" + name, w, h, (X(u), y, z), (1, 0, 0), (0, 0, 1), m["decal"], arts[name][0])


def marks(m, arts):
    """Capsule badge in its seat, the processor sticker and the model number."""
    x, z, out = X(29.5), 117.5, []
    seat = [geo.xz(geo.rrect(34.9 - 2 * i, 25.5 - 2 * i, 12.7 - i, 9, x, z), y) for i, y in ((0, -0.06), (0.44, -0.06), (0.45, 0.4))]
    out.append(geo.loft("bseat", seat, m["dark"], False, False))
    out.append(cbm.rounded(m, arts, "vp_badge", 34, 24.6, 12.2, (x, -0.12, z), (1, 0, 0), (0, 0, 1)))
    out.append(decal(m, arts, "vp_intel", 28, 24, 25.0, 62.5, -0.1))
    out.append(decal(m, arts, "vp_466", 36, 8, 36.0, 13.6, 5.4))
    return out


def controls(m, arts):
    """Key lock, moulded signs, two lamps and the power button on the foot of the front."""
    y, out = 5.5, []
    x, z = X(277), 14.6

    out.append(geo.cylinder("lockring", 7.8, y - 0.7, y + 0.5, "y", m["lockface"], (x, z), 28))  # flat plain face
    out.append(geo.cylinder("keyhole", 2.1, y - 0.76, y - 0.5, "y", m["void"], (x, z), 14))
    out.append(geo.box("keyway", (3.6, 0.2, 1.7), (x + 2.8, y - 0.66, z - 0.75), m["void"], 0))
    for name, u, w, v in (("lock", 291.6, 9, 16.6), ("disk", 330.4, 8.2, 17.6), ("power", 346.3, 8.2, 17.6)):
        out.append(decal(m, arts, "vp_s_" + name, w, w, u, v, y - 0.1))
    for u, name in ((330.4, "lamp_hd"), (346.3, "lamp_power")):
        out.append(slab(u - 3.4, u + 3.4, 7.8, 11.4, y - 0.05, y + 1, 0, m["void"], "lampgap"))
        out += live.tag(name, slab(u - 3.0, u + 3.0, 8.2, 11.0, y - 0.35, y + 1, 0, m["ledoff"], "lamp"))
    out.append(slab(360.7, 386.0, 6.6, 22.4, y - 0.06, y + 1, 0.8, m["void"], "butgap"))
    but = slab(361.3, 385.4, 7.2, 21.8, y - 3.0, y + 2, 1.0, m["button"], "button")
    geo.bevel(but, 0.6, 2)
    dish = geo.rrect(15.4, 6.2, 3.05, 5, X(373.4), 14.5)
    inner = geo.rrect(12.6, 3.6, 1.75, 5, X(373.4), 14.5)
    geo.cut(but, [geo.loft("s", [geo.xz(dish, y - 6), geo.xz(dish, y - 3.02), geo.xz(inner, y - 1.9)], None)])
    geo.shade(but, math.radians(35))
    out.append(but)
    return out


def blank(m):
    """Cover of the empty lower bay: plain plate with a stepped rim."""
    u0, u1, z0, z1 = LOWER

    def lp(i, y, r):
        return geo.xz(geo.rrect(u1 - u0 - 2 * i, z1 - z0 - 2 * i, r, 3, X((u0 + u1) / 2), (z0 + z1) / 2), y)

    loops = [lp(0.45, 12, 0.8), lp(0.45, 0.9, 0.8), lp(0.75, 0.6, 0.8), lp(2.3, 0.6, 0.8), lp(2.35, 1.3, 0.8), lp(2.75, 1.3, 0.8), lp(2.8, 0.35, 0.8), lp(3.1, 0.05, 0.8)]
    ob = geo.loft("blank", loops, m["pearl"], True, True)
    geo.shade(ob, math.radians(26))
    return [ob]


def metal_body(ob, y, mat):
    """The drive behind its plastic front is bare metal: seen only with the cover off."""
    ob.data.materials.append(mat)
    for f in ob.data.polygons:
        if max(ob.data.vertices[i].co.y for i in f.vertices) > y + 100:
            f.material_index = len(ob.data.materials) - 1


def drive525(m):
    """5.25 inch diskette drive: plate with one straight slot between two bevels, finger wells, lamp and lever."""
    y, a = FACE525, m["beige"]
    u0, u1, z0, z1 = UPPER
    ob = slab(u0 + 0.9, u1 - 0.9, z0 + 0.9, z1 - 0.9, y, y + 150, 0, a, "fd525")
    geo.cut(ob, [slab(u0 + 3, u1 - 3, z0 + 3, z1 - 3, y + 14, y + 200)])
    geo.bevel(ob, 0.5, 2, 60)
    low, top, deep = 117.4, 119.7, y + 3.4  # the slot's edges, at one depth from end to end
    lip = [(y - 1, low - 4.5), (y, low - 3.5), (deep, low), (deep, top), (y, top + 2.0), (y - 1, top + 2.6)]
    geo.cut(ob, [geo.prism("s", lip, "x", X(245), X(383.5), None)])
    for s, z in ((1, top), (-1, low)):  # finger wells above and below the slot
        far, near = z + s * 12.5, z - s * 0.6
        front = [(X(294.5), y - 1, near), (X(336), y - 1, near), (X(336), y - 1, far + s * 1.0), (X(294.5), y - 1, far + s * 1.0)]
        back = [(X(297), deep, near), (X(333.5), deep, near), (X(333.5), y + 0.6, far), (X(297), y + 0.6, far)]
        geo.cut(ob, [geo.hull("s", front, back, None)])
    geo.cut(ob, [slab(245.4, 383.1, low, top, y - 2, y + 15)], m["void"])
    rest = live.notch(m, ob, y)
    metal_body(ob, y, m["zinc"])
    way = live.mouth(m, (X(245.4), X(383.1), low, top), y + 13.6, y + 26.6)  # deeper, the far bake (40 mm) would lose the slot
    lamp = geo.cylinder("fdlamp", 1.6, y - 0.4, y + 1, "y", m["ledoff"], (X(275), 125.2), 14, 0.3)
    return [ob, way, *rest, *live.lever(m, y), *live.tag("lamp_fd1", lamp)]


def drive35(m):
    """3.5 inch diskette drive, deep in its opening: one flap over the full width, lower in the middle, and a sloped finger well."""
    y, a = FACE35, m["beige"]
    u0, u1, z0, z1 = FDD
    ob = slab(u0 + 0.8, u1 - 0.8, z0 + 1.1, z1 - 0.9, y, y + 140, 0, a, "fd35")
    geo.cut(ob, [slab(u0 + 3, u1 - 3, z0 + 3, z1 - 3, y + 14, y + 200)])
    geo.bevel(ob, 0.3, 1, 60)
    # the body's upper edge: a bevelled shelf, higher at both ends, where the flap is higher too
    for a0, a1, back in ((137.5, 227.5, 127.6), (155.6, 208.8, 126.1)):
        f = [(y - 1, 124.6), (y, 125.0), (y + 3.6, back), (y + 3.6, 131.3), (y - 1, 131.3)]
        geo.cut(ob, [geo.prism("s", f, "x", X(a0), X(a1), None)])
    geo.cut(ob, [geo.prism("s", [(X(170.6), 131.0), (X(202), 131.0), (X(201.4), 135), (X(174.4), 135)], "y", y - 1, y + 3.6, None)])
    well = [[(X(p), y - 1, q) for p, q in ((172.6, 113.6), (202.4, 113.6), (202.4, 126), (172.6, 126))],
            [(X(p), yy, q) for p, q, yy in ((173.6, 114.2, y + 0.2), (201.6, 114.2, y + 0.2), (201.6, 126, y + 4.4), (178.2, 126, y + 4.4))]]  # fmt: skip
    geo.cut(ob, [geo.hull("s", *well, None)])
    room = [(y + 1.8, 130.9), (y + 3.2, 130.9), (y + 3.2, 126.2), (y + 15, 126.2), (y + 15, 132.2), (y + 1.8, 132.2)]
    geo.cut(ob, [geo.prism("s", room, "x", X(137.7), X(227.3), None)], m["void"])  # room for the flap, the way in
    metal_body(ob, y, m["zinc"])
    edge = [(138, 128.0), (155.8, 128.0), (157.6, 126.5), (206.6, 126.5), (208.6, 128.0), (227, 128.0), (227, 131.1), (201.6, 131.1), (200.9, 132.9), (174.2, 132.9), (171.2, 131.1), (138, 131.1)]
    flap = geo.prism("flap", [(X(p), q) for p, q in edge], "y", y + 1.9, y + 3.2, a)
    lamp = slab(147.6, 152.8, 115.2, 117.6, y - 0.05, y + 1, 0, m["ledoff"], "fdlamp")
    out = [ob, live.mouth(m, (X(137.6), X(226.5), 126.2, 130.6), y + 13.6, y + 46), *live.tag("flap_fd0", flap), *live.tag("lamp_fd0", lamp)]
    out.append(slab(u0 + 0.05, u1 - 0.05, z0 + 0.05, z1 - 0.05, y + 5.4, y + 6, 0, m["void"], "fill_fd35"))  # the dark gap round the drive
    geo.cut(out[-1], [slab(137.7, 227.3, 126.2, 132.2, y + 4, y + 8)], m["void"])
    out.append(slab(202.6, 215.8, 111.3, 117.3, y - 0.05, y + 1, 0, m["void"], "ejgap"))
    out += live.tag("button_fd0", geo.box("eject", (12.2, 6, 5.0), (X(209.2), y + 0.4, 111.8), a, 0.4, 2))
    return out


VENT0, VPITCH, VN = 319.0, 288.0 / 58, 59  # distance of the first slot from the rear, pitch, count
VROWS = ((22.0, 51.6), (57.2, 86.6), (92.2, 121.6))


def cover(m):
    """Sheet cover: one folded sheet over the top and both sides, 177 slots in its left side."""
    mat, t = m["sheet"], 1.2

    def prof(i, r):
        h, w = H - i, W / 2 - i
        arc = [(w - r + r * math.sin(math.radians(a)), h - r + r * math.cos(math.radians(a))) for a in (0, 22, 45, 68, 90)]
        return arc

    outer, inner = prof(0, 2.6), prof(t, 1.4)
    z0 = 3.4
    half = [*outer, (W / 2, z0), (W / 2 - 13, z0), (W / 2 - 13, z0 + t), (W / 2 - t, z0 + t), *reversed(inner)]
    pts = [*[(-x, z) for x, z in reversed(outer)], *half, *[(-x, z) for x, z in inner]]
    pts += [(-W / 2 + t, z0 + t), (-W / 2 + 13, z0 + t), (-W / 2 + 13, z0), (-W / 2, z0)]
    ob = geo.prism("cover", pts, "y", SEAM + 0.6, D, mat)
    cuts = []
    for a, b in VROWS:
        for i in range(VN):
            y, w = D - VENT0 + VPITCH * i, 1.05
            p = [(y - w, a), (y + w, a), (y + w, b), (y - w, b)]
            cuts.append(geo.prism("s", p, "x", -W / 2 - 3, -W / 2 + 3, None))
    geo.cut(ob, cuts, m["void"])  # seen from the front only the walls of the slots show
    return [ob]


def chassis(m):
    """Bottom tray with its feet, the front frame behind the moulding, and black stand-ins inside."""
    s, out = m["zinc"], []
    out.append(geo.box("tray", (W - 5, D - SEAM - 6, 1.0), (0, (SEAM + D) / 2 + 1, 2.2), s, 0))
    for x in (-1, 1):
        out.append(geo.box("traywall", (1.0, D - SEAM - 6, 16), (x * (W / 2 - 3), (SEAM + D) / 2 + 1, 2.2), s, 0))
    frame = slab(3, W - 3, 5, H - 3, SEAM + 3, SEAM + 4, 0, s, "frontframe")
    geo.cut(frame, [slab(a - 2, b + 2, c - 1.5, d + 1.5, SEAM, SEAM + 9) for a, b, c, d in (UPPER, FDD, LOWER)])
    out.append(frame)
    for x, y in ((-168, 60), (168, 60), (-168, 372), (168, 372)):
        ring = [[geo.Vector((x + r * math.cos(2 * math.pi * i / 12), y + r * math.sin(2 * math.pi * i / 12), z)) for i in range(12)] for r, z in ((13.6, 2.3), (12.6, 1.5), (10.4, 1.5), (9.8, 2.3))]
        out.append(geo.loft("stamping", ring, s, False, False))
        out.append(geo.cylinder("foot", 8.2, 0, 2.4, "z", m["rubber"], (x, y), 16))
    out.append(geo.box("fill_side", (0.4, 330, 118), (-W / 2 + 4.0, 250, 14), m["void"], 0))
    return out


def far(mat):
    """Silhouette solids: block, stepped front."""
    top = geo.prism("f", [(X(0), 2), (X(W), 2), (X(W), H), (X(0), H)], "y", SEAM - 3, D, mat)
    low = slab(0, W, RIB, SHELF0, 0.5, SEAM, 0, mat, "f")
    foot = slab(0, W, 2, RIB + 0.1, 3.5, SEAM, 0, mat, "f")
    left = geo.hull("f", [(X(0), 0.5, SHELF0 - 0.1), (X(107), 0.5, SHELF0 - 0.1), (X(129), SEAM, SHELF0 - 0.1), (X(0), SEAM, SHELF0 - 0.1)],
                    [(X(0), 0.5, H - 1), (X(107), 0.5, H - 1), (X(129), SEAM, H - 1), (X(0), SEAM, H - 1)], mat)  # fmt: skip
    shelf = geo.prism("f", [(0.5, SHELF0 - 0.1), (SEAM, SHELF0 - 0.1), (SEAM, SHELF1)], "x", X(107), X(W), mat)
    pillar = slab(388, W, 74, H - 1, 6.5, SEAM, 0, mat, "f")
    return [top, low, foot, left, shelf, pillar]
