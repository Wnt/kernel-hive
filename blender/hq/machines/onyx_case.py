"""Rack of the Onyx: frame, side skins, top, base, rear door. Outside from rack-ronyx.jpg, rear door from SGI's drawings."""

import geo

from machines.onyx_shape import W, hinge_door, pan, slab

SEAMS = (18, 395, 804, 1203, 1575)
SKIN = (237, 1157)  # depth of the side skins
REAR = (1161, 1178)  # rear frame


def skins(m, side):
    """Four covers on one side, bottom first. side -1 is the viewer's left."""
    out = []
    for i, (a, b) in enumerate(zip(SEAMS, SEAMS[1:])):
        z0, z1 = a + (2 if i else 0), b - (2 if i < 3 else 0)
        out.append([pan(f"side_{'left' if side < 0 else 'right'}_{i + 1}", *SKIN, z0, z1, side * W, 18, m["paint"], "x", side, 1.5, 3.0, 4.0)])
    return out


def ring(m, y0, y1, inner, base):
    """Welded frame that a door closes on: posts in two parts, head and foot."""
    p, out = m["paint"], []
    for s in (-1, 1):
        out += [slab("frame_post", s * 286.5, s * W, y0, y1, 18, 1575, p, 3), slab("frame_post", s * inner, s * 285.5, y0 + 2, y1, 18, 1575, p, 1.5)]
    out += [slab("frame_head", -inner - 1, inner + 1, y0 + 2, y1, 1488, 1575, p, 1.5), slab("frame_foot", -inner - 1, inner + 1, y0 + 2, y1, 18, base, p, 1.5)]
    return out


def frame(m):
    p, g = m["paint"], m["grey"]
    out = ring(m, 150, 235, 242, 50) + ring(m, *REAR, 243, 62)
    for s in (-1, 1):
        for y in (240, 1106):
            out.append(slab("rail", s * 296, s * 320, y, y + (32 if y < 500 else 48), 26, 1558, p, 1))
        for z in SEAMS[1:4]:
            out.append(slab("rail", s * 297, s * 319, 273, 1105, z - 14, z + 14, p, 1))
        out += [slab("cage_side", s * 229, s * 230.5, 232, 647, 52, 1486, g), slab("cage_side", s * 229, s * 230.5, 651, 1098, 199, 1486, g)]
        out.append(slab("cage_post", s * 222.5, s * 241.5, 153, 231, 51, 1487, g, 1))
        out.append(slab("cage_post", s * 230.5, s * 242.5, 1100, 1128, 199, 1487, g, 1))
    for s in (-1, 1):
        out.append(slab("cage_post", s * 215, s * 229, 1101, 1112, 200, 1486, g))
    out.append(slab("shelf_plate", -110, 214, 234, 238, 316, 354, g))
    out.append(slab("base", -340, 340, 236, 1143, 18, 24, p))
    out.append(slab("cage_middle", -228, 228, 648, 650, 195, 1486, g))
    for x in (-222, 232):
        for y in (185, 1140):
            out += [geo.cylinder("foot", 15, 0, 7, "z", m["steel"], (x, y), 20), geo.cylinder("foot", 5.5, 6, 19, "z", m["steel"], (x, y), 12)]
    return out


def top(m):
    """Lid with the screen the blowers exhaust through."""
    p = m["paint"]
    x0, y0, y1 = 236, 300, 1080
    out = [slab("top", -W, -x0, 150, 1178, 1575.4, 1580, p, 1.5), slab("top", x0, W, 150, 1178, 1575.4, 1580, p, 1.5),
           slab("top", -x0 - 1, x0 + 1, 150, y0, 1575.4, 1580, p, 1.5), slab("top", -x0 - 1, x0 + 1, y1, 1178, 1575.4, 1580, p, 1.5)]  # fmt: skip
    out.append(slab("top_screen", -x0 - 4, x0 + 4, y0 - 4, y1 + 4, 1573.6, 1575, m["meshk"]))
    return out


def rear_door(m):
    p = m["paint"]
    out = [pan("rear_door", -W, W, 205, 1572, 1220, 36, p, sign=1, t=2.5, r=5, corner=6)]
    cuts = (225, 525, 595, 1255, 1325, 1550)  # the strip at the hinges stops at both castings
    out += [slab("rear_door_foam", 319, 333, 1178.5, 1217, a, b, m["foam"]) for a, b in zip(cuts[::2], cuts[1::2])]
    for x in (-326, -150, 0, 150):
        out.append(slab("rear_door_foam", x - 7, x + 7, 1206 if abs(x) < 300 else 1178.5, 1217, 225, 1550, m["foam"]))
    for z in (560, 1290):
        out += hinge_door(m, 1, z)
    return out


def fills(m):
    """Black stand-in for everything inside; dropped in the version that opens."""
    v = m["black"]
    return [slab("fill_core", -294, 294, 241, 1096, 30, 1560, v), slab("fill_side", -324, 324, 240, 1096, 26, 1560, v)]
