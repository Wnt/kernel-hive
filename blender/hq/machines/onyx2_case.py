"""Cap, corner posts, door, side covers, frame and foot of the Onyx2 rack. Heights from commons photo onyx2-origin2000 (rectified on
SGI's size), the plan and the rear from figures 2-1 and 2-2 of SGI's owner's guide."""

import geo

from machines.onyx2_shape import DEEP, bow, plan, quarter, rear_quarter, ring_of, slab, wall, xs

CAP = (1782.0, 1850.0)
FOOT = 45.0
DOOR = (240.0, 14.0, 1781.0)  # its inner edge, foot and top
HINGE = (362.0, 104.0)  # line the door turns on
CAPD = 20.0  # the cap stands this far behind the display console


def cap(m):
    p = m["cap"]
    z0, z1 = CAP
    st = [(2, z0), (0, z0 + 2), (0, z1 - 14), (1.5, z1 - 8), (5, z1 - 3), (11, z1)]
    body = geo.loft("cap", [geo.xy(squeeze(plan(i, 0.0, 30.0)), z) for i, z in st], p)
    # four slats across the front: three grooves that follow the bow, running out before the corners
    grooves = []
    for z in (1797, 1815.5, 1834):
        x = 297
        q = xs(-x, x, 30)
        grooves.append(geo.prism("s", [(a, CAPD + bow(a) - 6) for a in q] + [(a, CAPD + bow(a) + 13 * min(1, (x - abs(a)) / 24 + 0.02)) for a in q[::-1]], "z", z, z + 4.2, None))
    geo.cut(body, grooves, m["dark"])
    geo.cut(body, [slab("s", -286, 286, 100, 892, z1 - 20, z1 + 5, None)], m["dark"])
    for s in (-1, 1):  # three-sided dimples at the corners
        for y, w in ((CAPD + 74, 1), (DEEP - 66, -1)):
            tri = [(s * 352, y - w * 14), (s * 350, y + w * 52), (s * 338, y + w * 60), (s * 262, y - w * 18), (s * 268, y - w * 30), (s * 330, y - w * 30)]
            geo.cut(body, [geo.prism("s", tri, "z", z1 - 3.5, z1 + 5, None)], m["dark"])
    geo.cut(body, [slab("s", s * 366, s * 374, 494, 496.5, z0 - 2, z1 + 2, None) for s in (-1, 1)], m["black"])
    out = [body]
    n, a, b = 23, 104.0, 888.0
    pitch = (b - a) / n
    for i in range(n):  # louvres of the lid, each leaning forward
        y = a + pitch * i
        out.append(geo.prism("cap_louvre", [(y, z1 - 12), (y + pitch * 0.7, z1 - 2.5), (y + pitch * 0.7, z1 - 0.8), (y + pitch * 0.58, z1 - 0.6), (y, z1 - 8)], "x", -284, 284, p))
        if 2 < i < n - 3:  # rows of small openings
            for x in (-150, -50, 50, 150):
                out.append(slab("cap_hole", x - 5, x + 5, y + pitch * 0.74, y + pitch * 0.92, z1 - 7, z1 - 5, m["black"]))
    return out


def squeeze(pts):
    """The cap is a little shallower than the rack: its front starts at CAPD."""
    return [(x, y + CAPD * max(0.0, 1 - y / 400)) for x, y in pts]


def post(name, pts, z0, z1, mat, r=1.2):
    return geo.prism(name, pts, "z", z0, z1, mat, 0)


def posts(m):
    s = m["silver"]
    out = [post("post", ring_of(4, 11, 298, 118, 44, -1, step=30), FOOT, CAP[0] + 1, s)]
    for q in (3.2,):  # rib along its edge
        out.append(slab("post_edge", -300.5, -293, 44 + bow(296) + 5, 44 + bow(296) + 24, FOOT, CAP[0], m["dark"], 0.8, 1))
    for side in (-1, 1):
        out.append(post("post", rear_quarter(3, 12, 292, 116, side), FOOT, CAP[0] + 1, s))
        out.append(slab("post_edge", side * 284, side * 293, DEEP - 60, DEEP - 24, FOOT, CAP[0], s, 0.8, 1))
        for x in (300, 312):
            out.append(slab("post_groove", side * x, side * (x + 3), DEEP - bow(x, 25) - 3.2, DEEP - bow(x, 25) - 2.0, FOOT + 2, CAP[0] - 2, m["dark"]))
    # behind the door the frame shows: post with two channels
    out += [slab("post_right", 300, 346, 122, 170, FOOT, CAP[0], m["steelpaint"], 1.5, 1), slab("post_right", 243, 262, 122, 150, FOOT, CAP[0], m["steelpaint"], 1, 1)]
    out += [slab("post_right", 236, 346, 170, 174, FOOT, CAP[0], m["dark"])]
    return out


def door(m):
    """Curved extrusion that covers the cable channel at the right, as high as the rack."""
    s = m["silver"]
    x0, z0, z1 = DOOR
    outer, inner = quarter(-1, x0, 102, step=16), quarter(7, x0, 102, step=16)
    pts = [(-x, y + 26) for x, y in outer + inner[::-1]]
    out = [geo.prism("door", pts, "z", z0, z1, s, 1.2, 2)]
    for x in (x0 + 3, x0 + 62, x0 + 104):  # ribs inside
        out.append(slab("door_rib", x - 2, x + 2, 26 + bow(x) + 6, 26 + bow(x) + 17, z0 + 4, z1 - 4, s))
    for z in (430, 1560):
        out += [slab("door_hinge", 316, 357, 84, 104, z - 24, z + 24, m["steel"], 1.5, 1), geo.cylinder("door_hinge", 6, z - 30, z + 30, "z", m["steel"], (351, 110), 12)]
    return out


def hinges(m):
    out = []
    for z in (430, 1560):
        out += [slab("hinge_arm", 262, 344, 112, 121, z - 20, z + 20, m["alu"], 1.5, 1), slab("hinge_arm", 264, 304, 96, 114, z - 7, z + 7, m["black"], 1.5, 1)]
        out += [geo.cylinder("hinge_bolt", 5, 108.5, 112, "y", m["steel"], (x, z + d), 10) for x in (276, 326) for d in (-12, 12)]
    return out


def side(m, s):
    """Cover of one side: a plain sheet between the posts."""
    x0, x1 = sorted((s * 358, s * 366))
    return [slab("side_cover", x0, x1, 164, 872, 58, 1780, m["side"], 2.5, 2), slab("side_strip", *sorted((s * 354, s * 363)), 162, 874, 48, 58, m["dark"])]


def frame(m):
    """Base, corner feet, the four punched rails, cross bars."""
    p, k = m["side"], m["foot"]
    out = [slab("base", -344, 344, 80, 940, 20, 32, m["edge"], 1, 1)]
    for s in (-1, 1):
        out += [slab("base_rail", s * 352, s * 364, 150, 880, 8, 46, k, 2, 1)]
        out.append(geo.prism("foot", corner(s, False), "z", 0, FOOT if s < 0 else DOOR[1] - 1, k, 3, 2))  # the door hangs over the right one
        out.append(geo.prism("foot", corner(s, True), "z", 0, FOOT, k, 3, 2))
        for y0 in (190, 868):  # rails
            out += [slab("rail", s * 226, s * 252, y0, y0 + 3, 32, 1780, m["zinc"]), slab("rail", s * 250, s * 253, y0, y0 + 34, 32, 1780, m["zinc"])]
        for z in (700, 1190, 1768):
            out.append(slab("cross_bar", s * 256, s * 296, 150, 930, z - 12, z + 12, m["zinc"], 1, 1))
    for y0, y1, z in ((60, 76, 6), (60, 76, 18), (60, 76, 30)):  # grille between the feet, front and rear
        out.append(wall("base_grille", -300, 236, z, z + 5, 42, 60, k, 0.6))
        out.append(geo.loft("base_grille", [[(x, DEEP - 12 - bow(x, 25), z), (x, DEEP - 12 - bow(x, 25), z + 5), (x, DEEP - 30 - bow(x, 25), z + 5), (x, DEEP - 30 - bow(x, 25), z)] for x in xs(-290, 290)], k))
    out += [slab("head_bar", -300, 300, 100, 130, 1772, 1784, m["dark"]), slab("head_bar", -290, 290, 930, 960, 1766, 1784, m["dark"])]
    return out


def corner(s, rear):
    a, b = quarter(1, 292, 128, 25.0 if rear else 40.0), [(-296, 128), (-292, 100)]
    pts = a + b
    if rear:
        return [(-s * x, DEEP - y) for x, y in pts]
    return [(-s * x, y + 30 * (1 - y / 200)) for x, y in pts]


def rail_holes(m, arts):
    out = []
    for s in (-1, 1):
        for z in range(130, 1780, 178):
            out.append(geo.decal("d_holes", 8, 178, (s * 239, 871.25, z), (-1, 0, 0), (0, 0, 1), m["decal"], arts["holes"][0]))
    return out
