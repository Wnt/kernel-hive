"""Rear covers of the drives and the plain far silhouette of the whole string."""

import geo
from machines.dasd_ibm3350 import layout as lay
from machines.dasd_ibm3350.case import END, K
from machines.ibm7094.kit import box

F, D = lay.F, lay.D


def rear(m, arts, p, n):
    """Top rear cover of drive n with its long slot."""
    a = lay.LEFT[n] + 4
    b = a + 525.5
    pts = ((90, 1100), (90, 1181), (400, 1181), (425, 1160), (425, 900), (90, 900))
    o = geo.prism("rear", pts, "x", a, b, m["white"])
    geo.bevel(o, 5, 2, 25)
    geo.cut(o, [box("c", a + 6, b - 6, 95, 417, 880, 1159, m["under"])], m["under"])
    c = lay.middle(n)
    slot = geo.rrect(446, 44, 14, 4, c, 1085)
    geo.cut(o, [geo.loft("c", [geo.xz(slot, 412), geo.xz(slot, 440)], m["trim"])], m["trim"])
    k = K(arts, p)
    k.on((c, 418.5, 1085), (-1, 0, 0)).label("grille", 440, 40)
    k.at()
    k.slab(c - 222, c + 222, 415, 424, 1081, 1087, "white")
    return [o, k.out(f"bits_rear_{n}")]


def rear_door(m, arts, p, n):
    a, b = lay.LEFT[n] + 4, lay.LEFT[n] + lay.PITCH - 3
    z0, z1 = lay.REAR_Z
    o = box("rear_door", a, b, D - 27, D, z0, z1, m["blue"], 2.5, 2)
    geo.cut(o, [box("c", a + 4, b - 4, D - 60, D - 4, z0 + 4, z1 - 4, m["blue"])])
    return [o]


def opening(a, rect, r, y0, y1, mat):
    x0, x1, z0, z1 = rect
    pts = geo.rrect(x1 - x0, z1 - z0, r, 4, a + (x0 + x1) / 2, (z0 + z1) / 2)
    return geo.loft("c", [geo.xz(pts, y0), geo.xz(pts, y1)], mat)


def far(m, c):
    out = [geo.prism("f", END, "x", *sorted((s * lay.MODULE, s * lay.W)), c) for s in (-1, 1)]
    out.append(box("f", -lay.MODULE, lay.MODULE, F + 70, D - 40, 0, 100, c))
    out.append(box("f", -lay.MODULE, lay.MODULE, lay.DOOR + 16, D - 6, 100, 886, c))
    top = (
        (-383, 886),
        (-425, 890),
        (-425, 1097),
        (-359, 1125),
        (-11, 1152),
        (84, 1172),
        (90, 1181),
        (405, 1181),
        (425, 1160),
        (425, 886),
    )
    window = (28, 504, 905, 1092)
    for n in range(4):
        a = lay.LEFT[n]
        door = box("f", a + 4, a + lay.PITCH - 3, lay.DOOR, lay.DOOR + 16, *lay.DOOR_Z, c)
        if n == 1:  # the switches stand behind the opening of the door
            geo.cut(door, [opening(a, lay.POWER, 9, lay.DOOR - 5, lay.DOOR + 30, c)], walls=False)
        out.append(door)
        out.append(box("f", a + 4, a + lay.PITCH - 3, D - 6, D, *lay.REAR_Z, c))
        cover = geo.prism("f", top, "x", a + 4, a + 529.5, c)
        geo.cut(cover, [opening(a, window, 26, F - 20, F + 25, c)], walls=False)
        out += [cover, box("f", a + 24, a + 508, F + 33, F + 36, 900, 1098, c)]  # the glass, deeper in
        x, y, z, t, w, h = lay.PANEL
        side = ((-353, 1112), (-353, 1121), (-271, 1181), (-215, 1181), (-10, 1149), (-10, 1112))
        out.append(geo.prism("f", side, "x", a + x - 9, a + x + w + 6, c))
    return out
