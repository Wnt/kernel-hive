"""17-inch display of the 8010: front moulding, picture tube, rear cover, fixed base.
Own frame: x from the middle, y from the middle of the front (0) to the rear, z from the desk.
Shape after 600P84229 figure 4-1; sizes from a camera fitted to the brochure photo (star8010.sources.md)."""

import geo
from parts import mark

W, H, D = 403.0, 356.0, 355.6  # front moulding; 16 in over the radii; the whole display is 18 in high, 14 in deep
TOTAL = 457.2
CZ = TOTAL - H / 2  # height of the picture's middle
# --- picture tube, all in one place -----------------------------------------------
GLASS = (346.0, 270.0)  # the tube's face, running on behind the lip
OPEN = (327.0, 254.0, 23.0)  # visible glass: width, height, corner radius
RASTER = (332.0, 259.0)  # runs under the lip on every side, as in the brochure; the usable 12.8 x 10 in (325 x 254) is what shows
RADIUS = 690.0  # mm, the glass, a sphere
APEX = 24.0  # y of the middle of the glass
# ------------------------------------------------------------------------------------
FACE_R = 750.0  # the front moulding is a slice of a sphere too
WELL = (360.0, 283.0, 11.0, -3.0)  # width, height, corner, middle below CZ
BACK = 76.0  # y of the joint between the front moulding and the rear cover


def bow(x, z):
    return (x * x + z * z) / (2 * FACE_R)


def ring(w, h, r, y, dz=0.0, n=8, seg=8):
    """Rounded rectangle standing at depth y, a number or a function of (x, z)."""
    pts = geo.rrect_n(w, h, r, seg, n, 0, dz)
    return [geo.Vector((x, y(x, z) if callable(y) else y, CZ + z)) for x, z in pts]


def bezel(m, arts):
    c = m["case"]
    loops = [ring(W - 5, H - 5, 24, BACK), ring(W - 0.8, H - 0.8, 26, lambda x, z: 0.45 * BACK + 0.55 * (bow(x, z) + 9))]
    for i, a in reversed(geo.edge_arc(9, 4)):
        loops.append(ring(W - 2 * i, H - 2 * i, 27 - i, lambda x, z, a=a: bow(x, z) + a))
    w, h, r, dz = WELL
    for i, a in geo.edge_arc(2.5, 2):
        loops.append(ring(w + 2 * i, h + 2 * i, r + i, lambda x, z, a=a: bow(x, z) + a, dz))

    def lip(x, z):
        return geo.tube_y(x, z, 0, APEX, RADIUS)

    for t in (0.35, 0.7, 0.93):  # the sloping wall of the well, hollowed a little at its foot
        def at(x, z, t=t):
            a, b = bow(x, z) + 2.5, lip(x, z) - 1.5
            return a + (b - a) * (t + 0.10 * t * (1 - t) * 4)

        loops.append(ring(w + (OPEN[0] - w) * t, h + (OPEN[1] - h) * t, r + (OPEN[2] - r) * t, at, dz * (1 - t)))
    loops.append(ring(*OPEN, lambda x, z: lip(x, z) - 0.7))
    loops.append(ring(*OPEN, lambda x, z: lip(x, z) + 3.0))
    ob = geo.loft("bezel", loops, c, False, False)
    x, z = -122.0, 156.0

    def on(u, v):
        px, pz = x + u * 101, z + v * 13.6
        return geo.Vector((px, bow(px, pz) - 0.12, CZ + pz))

    return [ob, geo.wrap_decal("d_plate", on, m["decal"], arts["plate"][0], 8, 1)]


def tube(m):
    return geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 12)


def rear_cover(m):
    c = m["case"]
    # y, less at the sides, less at the top, less below, corner
    steps = [(BACK + 0.8, 0, 0, 0, 22), (200, 0, 1, 0, 22), (300, 0.5, 4, 0.5, 24), (322, 1, 6, 1, 26), (335, 3, 9.5, 2.5, 28),
             (345, 7, 15.5, 5, 30), (352, 13, 23, 9, 32), (D, 24, 35, 16, 34)]  # fmt: skip
    w, h = W - 6, H - 6

    def loops(wall):
        out = []
        for y, s, t, b, r in steps:
            pts = geo.rrect(w - 2 * (s + wall), h - t - b - 2 * wall, [7, r, r, 7], 5, 0, (b - t) / 2)
            out.append([geo.Vector((x, y - (wall if y > 330 else 0), CZ + z)) for x, z in pts])
        return out

    ob = geo.loft("rearcover", loops(0), c)
    room = loops(2.5)
    room[0] = [p + geo.Vector((0, -4, 0)) for p in room[0]]
    geo.cut(ob, [geo.loft("s", room, None)], c)
    top = CZ + h / 2
    pocket = geo.rrect(322, 360, 14, 4, 0, 92 + 180)
    geo.cut(ob, [geo.prism("s", pocket, "z", top - 2.4, top + 30, None)], c)
    # a wall under the sunk field, thinner than the case
    geo.cut(ob, [geo.prism("s", geo.rrect(7, 62, 3.4, 2, (i - 5) * 17.7, 137), "z", top - 14, top + 9, None) for i in range(11)], c)
    low = CZ - h / 2
    geo.cut(ob, [geo.prism("s", geo.rrect(13, 7, 1.5, 1, (i - 3.5) * 22, 300), "z", low - 9, low + 9, None) for i in range(8)], c)
    parts = [ob]
    parts.append(geo.box("fill_top", (330, 236, 2), (0, 214, top - 11), m["void"], 0))
    parts.append(geo.loft("fill_joint", [ring(W - 12, H - 12, 20, BACK - 3), ring(W - 12, H - 12, 20, BACK + 6)], m["void"], False, False))
    # acorn nut that holds the cover, low in the middle of the rear
    parts.append(geo.cylinder("nutwasher", 6.2, D - 9.0, D + 0.8, "y", m["steel"], (0, CZ - 128), 16))
    parts.append(geo.cylinder("nut", 4.6, D, D + 6.5, "y", m["steel"], (0, CZ - 128), 6, 1.6))
    return parts


FOOT = (310.0, 250.0, 165.0)  # width, depth, y of its middle
TRAY = (354.0, 160.0, 62.0)  # width, depth, height of its underside
OUTLET = (0.0, FOOT[2] + FOOT[1] / 2 - 2, 26.0)  # where the display cable leaves


def base(m):
    """Foot with drawn-in sides and on it the wider, straight-sided tray that carries the display: item D of figure 4-1.
    The tray is what the brochure shows under the display."""
    c = m["case"]
    w, d, y = FOOT
    prof = [(4, 4, 6, 12), (0, 0, 15, 14), (7, 12, 52, 14), (9, 15, 58, 14), (14, 21, 62.5, 12)]
    ob = geo.loft("foot", [geo.xy(geo.rrect(w - 2 * i, d - 2 * j, r, 5, 0, y), z) for i, j, z, r in prof], c)
    geo.cut(ob, [geo.cylinder("s", 5.6, OUTLET[1] - 12, OUTLET[1] + 20, "y", None, (OUTLET[0], OUTLET[2]), 16)], m["dark"])
    top = geo.prism("basetray", geo.rrect(TRAY[0], TRAY[1], 5, 3, 0, y), "z", TRAY[2], TOTAL - H + 5, c, 1.2)
    feet = [geo.cylinder("rubberfoot", 9, 0, 6.5, "z", m["rubber"], (sx * 132, y + sy * 102), 14, 1.2) for sx in (-1, 1) for sy in (-1, 1)]
    return [ob, top, *feet]


def lever(m):
    """Brightness lever under the left end of the front moulding (610E12460 page 3-2; items 5 to 7)."""
    z = TOTAL - H
    return [geo.box("lever", (12, 24, 7), (-168, 58, z - 5.5), m["dark"], 2.2, 2),
            geo.box("leverplate", (34, 26, 2.0), (-168, 66, z + 0.4), m["dark"], 0.5, 1)]  # fmt: skip


def display(m, arts):
    glass, edge = tube(m)
    back = geo.box("fill_tube", (300, 60, 230), (0, 130, CZ - 115), m["void"], 0)
    return glass, [edge, *bezel(m, arts), *rear_cover(m), *base(m), *lever(m), back]
