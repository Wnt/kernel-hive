"""Xerox 8010 processor cabinet. Own frame: x from the middle, y from the front (0) to the rear, z from the floor.

Covers as in 600P84227 figure 4-1: top cover (1), rear cover (3), side covers (7), front cover (15), round a sheet frame
on four castors. Openings and controls scaled from gallery photo 01 by a homography of the front; see star8010.sources.md.
"""

import geo
from parts import mark

W, H, D = 304.8, 635.0, 647.7  # 12 x 25 x 25.5 in
BODY = 575.0  # y of the upper rear wall; below BUMP the rear cover stands out to D
SIDE_END = 541.5  # where the side covers meet the rear cover
SKIRT, LEG, SILL, FOOT = 590.0, 556.0, 409.0, 60.0  # z: lid's edge, lid's front legs, window sill, foot of the covers
WIN = (231.0, 196.0)  # window, from the sill up
BUMP = 395.0
WALL = 3.0
HINGE = 410.0  # z of the maintenance panel, whose open flap lies out over the sill
PANEL_IN = 9.0  # and how far it stands behind the face; both found by laying the model over photo 01
IN = 20.0  # how far the drive and the panel stand back in the window
TAB = 17.0  # the tab of the front cover stands this far behind its face: gallery photo 01 does not show it
PANEL = 530.0  # y of the connector plate
JACKS = {"keyboard": (-70, 330), "display": (5, 330), "power": (90, 200)}  # x, z on that plate


def tray(name, x0, x1, y0, y1, z0, z1, r, mat, edges=6):
    """Upright rounded box, plan corners r, top edge r too."""
    ob = geo.prism(name, geo.rrect(x1 - x0, y1 - y0, r, edges, (x0 + x1) / 2, (y0 + y1) / 2), "z", z0, z1, mat)
    return ob


def slab(x, y, z, r=0.0, mat=None, name="s", seg=2):
    """Box from three (low, high) pairs."""
    return geo.box(name, (x[1] - x[0], y[1] - y[0], z[1] - z[0]), ((x[0] + x[1]) / 2, (y[0] + y[1]) / 2, z[0]), mat, r, seg)


def window(d0, d1, grow=0.0, name="s", mat=None):
    pts = geo.rrect(WIN[0] + 2 * grow, WIN[1] + 2 * grow, 5 + grow, 4, 0, SILL + WIN[1] / 2)
    return geo.prism(name, pts, "y", d0, d1, mat)


def lid(m):
    c, w = m["case"], W / 2
    ob = tray("lid", -w, w, 0, BODY, 480, H, 5, c)
    geo.bevel(ob, 5, 3, 50)
    geo.cut(ob, [slab((-w + WALL, w - WALL), (WALL, BODY - WALL), (400, H - WALL))], c)
    geo.cut(ob, [slab((-400, 400), (-50, 800), (400, LEG))], c)
    geo.cut(ob, [slab((-400, 400), (24, 800), (300, SKIRT))], c)
    geo.cut(ob, [window(-20, 40)], c)
    return [ob]


def front(m, arts):
    c, w = m["case"], W / 2
    ob = tray("front", -w, w, 0, 60, FOOT, 700, 5, c)
    geo.cut(ob, [slab((-w + WALL, w - WALL), (WALL, 90), (FOOT + WALL, 800))], c)
    geo.cut(ob, [slab((-400, 400), (24.2, 90), (0, 800))], c)
    geo.cut(ob, [slab((-400, 400), (-50, 90), (LEG - 0.8, 900))], c)
    geo.cut(ob, [window(-20, 40)], c)
    geo.bevel(ob, 0.7, 1, 60)
    parts = [ob, slab((-64, 64), (TAB, TAB + 2), (44, FOOT + 2), 0.4, c, "fronttab", 1)]
    for x in (-50, 50):
        parts += stud(m, (x, TAB, 52), -1)
    parts.append(mark(m, arts, "plate", 13.6, (-W / 2 + 35 + 50.5, -0.12, 364)))
    return parts


def stud(m, at, way):
    """Quarter-turn stud, item 10: a round slotted head."""
    x, y, z = at
    return [geo.cylinder("stud", 5.2, y, y + way * 1.8, "y", m["steel"], (x, z), 14, 0.5),
            slab((x - 3.8, x + 3.8), sorted((y + way * 1.75, y + way * 1.95)), (z - 0.6, z + 0.6), 0, m["dark"], "slot")]  # fmt: skip


def side(m, s):
    """Flat cover with the slotted skirt between the castors."""
    c, x = m["case"], s * W / 2
    pts = [(24.6, FOOT), (118, FOOT), (118, 16), (478, 16), (478, FOOT), (SIDE_END, FOOT), (SIDE_END, SKIRT - 0.8), (24.6, SKIRT - 0.8)]
    ob = geo.prism("sidecover", pts, "x", x, x - s * WALL, c)
    geo.cut(ob, [geo.prism("s", geo.rrect(5.5, 36, 2.6, 2, 130 + 14 * i, 38), "x", x - 9, x + 9, None) for i in range(25)], c)
    geo.bevel(ob, 0.7, 1, 60)
    return [ob]


def rear(m):
    """The deep rear cover: vents above, below them a hood open at the bottom, where the cables leave."""
    c, w = m["case"], W / 2
    y0 = SIDE_END + 0.5
    ob = tray("rearcover", -w, w, y0 - 30, D, 40, BUMP, 6, c)
    geo.bevel(ob, 5, 2, 50)
    up = tray("rearcover", -w, w, y0 - 30, BODY, 300, SKIRT - 0.8, 5, c)
    geo.cut(ob, [slab((-w + WALL, w - WALL), (300, D - WALL), (0, BUMP - WALL))], c)
    geo.cut(ob, [slab((-400, 400), (300, y0), (0, 900))], c)
    geo.cut(up, [slab((-400, 400), (300, 900), (0, BUMP - WALL))], c)
    geo.cut(up, [slab((-w + WALL, w - WALL), (300, BODY - WALL), (0, SKIRT - 0.8 - WALL))], c)
    geo.cut(up, [slab((-400, 400), (300, y0), (0, 900))], c)
    geo.cut(ob, [slab((-w + WALL, w - WALL), (300, BODY - WALL), (BUMP - 9, 900))], c)
    for z in (532, 446):  # two bands of upright slots between flat ribs
        geo.cut(up, [geo.prism("s", geo.rrect(6.5, 62, 3.2, 2, (i - 7.5) * 17, z), "y", 560, 590, None) for i in range(16)], c)
    parts = [ob, up, slab((-w + 3.2, w - 3.2), (BODY - 9, BODY - 8), (BUMP + 2, SKIRT - 5), 0, m["void"], "fill_vent")]
    for z in (489, 402):
        parts.append(slab((-w + 5, w - 5), (BODY - 0.6, BODY + 1.2), (z - 1, z + 1), 0.6, c, "rib", 1))
    for s in (-1, 1):  # flanges beside the cable opening in the floor of the hood
        parts.append(slab(sorted((s * (w - 3), s * (w - 38))), (y0, D - 3), (40, 43), 0, c, "rearfloor"))
        parts += stud(m, (s * 104, D - 0.1, 128), 1)
    return parts


def castor(m, x, y):
    k = m["rubber"]
    out = [geo.cylinder("wheel", 25, x + s * 4, x + s * 19, "x", k, (y, 25), 24, 3) for s in (-1, 1)]
    out.append(geo.cylinder("hub", 15, x - 4.5, x + 4.5, "x", m["dark"], (y, 30), 16))
    out.append(geo.cylinder("stem", 5.5, 28, 64, "z", m["steel"], (x, y), 10))
    return out


def chassis(m):
    """Plain sheet frame. Its inner shelves are left for the opened version."""
    s, w = m["steel"], W / 2 - WALL - 1.2
    parts = [slab((-w, w), (9, PANEL), (62, 64), 0, s, "pan"), slab((-w, w), (62, PANEL), (SKIRT + 6, SKIRT + 7.5), 0, s, "deck")]
    for sx in (-1, 1):
        for y in (9, PANEL - 20):
            parts.append(slab(sorted((sx * w, sx * (w - 14))), (y, y + 18), (64, SKIRT + 6), 0, s, "post"))
    # the lower front sheet, with the cable window seen in figures 4-1 and 4-2
    parts.append(slab((-w, w), (9, 10.2), (64, SILL - 8), 0, s, "frontsheet"))
    # connector plate: PENDING, its true layout is in no picture we have
    parts.append(slab((-w, w), (PANEL, PANEL + 1.2), (64, SKIRT + 6), 0, s, "connectorplate"))
    for x in (-118, 118):
        for y in (62, 508):
            parts += castor(m, x, y)
    return parts


def bar(m, x, y, z, name="lip", r=0.8, mat="black"):
    return slab(x, y, z, r, m[mat], name, 2)


def bay_frame(m):
    """Black surround of the window, flush with the covers."""
    k = m["black"]
    ob = window(1.2, 58, -0.5, "surround", k)
    geo.cut(ob, [geo.prism("s", geo.rrect(WIN[0] - 9, WIN[1] - 7, 3, 3, 0, SILL + WIN[1] / 2), "y", -10, 90, None)], k)
    geo.cut(ob, [slab((-111, 111), (-10, 90), (SILL - 9, SILL + 9))], k)  # open at the foot, where the flap lies
    geo.bevel(ob, 0.6, 1, 60)
    x = (-111, 111)
    return [ob, slab((-113, 113), (54, 55), (410, 603), 0, m["void"], "fill_window"),
            bar(m, x, (IN, IN + 6), (553, 604)),  # blank above the drive
            bar(m, x, (IN - 3, IN + 4), (550.5, 553.5)),
            bar(m, x, (IN, IN + 6), (458, 483)),  # blank below it
            bar(m, x, (IN - 3, IN + 4), (480.5, 483.5)),
            bar(m, x, (IN - 3, IN + 4), (455.5, 458.5))]  # fmt: skip


def floppy(m):
    """8 in drive, half height, round its own origin: middle of the front, foot of the bezel."""
    k = m["black"]
    x = (-109, 109)
    parts = [bar(m, x, (0, 8), (-6, 27)), bar(m, x, (0, 8), (43, 56)), bar(m, x, (8, 12), (20, 50), "slotback", 0, "void")]
    parts += [bar(m, x, (-2.2, 4), (27, 29.5)), bar(m, x, (-2.2, 4), (43, 45.5))]
    parts += [bar(m, (-109, -99), (1, 9), (28, 44)), bar(m, (99, 109), (1, 9), (28, 44))]
    grip = geo.prism("s", geo.rrect(45, 13, 4, 3, 0, 12), "y", -6, 6, None)
    geo.cut(parts[0], [grip], k)
    parts.append(bar(m, (-25, 25), (-5.5, 7), (35, 43.5), "latch", 1.6))
    parts.append(bar(m, (-23, 23), (-7, -4), (34, 36.4), "latch", 0.9))
    return parts


def maintenance(m, arts):
    """Maintenance panel with its flap folded down, round the middle of its foot."""
    k = m["black"]
    x = (-111, 111)
    parts = [bar(m, x, (6, 12), (0, 48)), bar(m, x, (-3, 8), (40, 48), "lip", 1.4)]  # back and brow
    parts += [bar(m, (-97, -31), (2.5, 7), (6, 32), "bezel", 1.0)]
    parts.append(mark(m, arts, "digits", 21.5, (-64, 2.3, 19)))
    parts.append(bar(m, (-24, 99), (2.5, 7), (4.5, 15.5), "bezel", 0.8))
    parts.append(mark(m, arts, "label", 9, (37.5, 2.3, 10)))
    parts.append(slab((-24, 99), (5.6, 6.4), (17, 38), 0, m["void"], "recess"))
    for px in (-7.5, 12.5):  # B RESET and ALT B
        parts.append(slab((px - 5, px + 5), (0.5, 9), (21, 31), 1.0, m["dark"], "button"))
    parts.append(slab((56, 85), (3.2, 9), (18.5, 34.5), 0.8, m["dark"], "rockerframe"))
    rock = [(9, 20.5), (2.6, 20.5), (3.6, 26.5), (2.0, 32.5), (9, 32.5)]  # pressed at 1
    parts.append(geo.prism("rocker", rock, "x", 58, 83, m["dark"], 0.4, 1))
    for px in (-106, 106):  # fixing screws beside the hinge
        parts.append(geo.cylinder("screw", 2.4, 4.6, 7, "y", m["dark"], (px, 12), 10))
    flap = [(8, 2.4), (8, 0.4), (-28.5, -2.2), (-29.5, -0.2)]
    parts.append(geo.prism("flap", flap, "x", -110.5, 110.5, m["dark"], 0.7, 2))
    return parts


def d_plug(m, x, z, long=True):
    """D-type plug on the connector plate, its hood drawn in toward the cable, two jackscrews at the sides: item 8 of
    600P84229 figure 4-1 (display, 25-way size) and item 10 of figure 4-3 (keyboard, 15-way size)."""
    y, f = PANEL + 1.2, (26.5, 23.5) if long else (19.6, 16.7)  # half the flange, screw from the middle
    k = m["rubber"]
    b = f[1] - 3.6
    plan = [(x - b, y + 4), (x + b, y + 4), (x + b, y + 21), (x + 7.5, y + 33), (x + 7.5, y + 39), (x - 7.5, y + 39), (x - 7.5, y + 33), (x - b, y + 21)]
    if not long:
        plan = [(x - b, y + 4), (x + b, y + 4), (x + b, y + 34), (x - b, y + 34)]
    parts = [slab((x - f[0], x + f[0]), (y, y + 4), (z - 6.2, z + 6.2), 1.0, m["steel"], "dflange", 1),
             geo.prism("hood", plan, "z", z - 7.5, z + 7.5, k, 1.2)]  # fmt: skip
    for s in (-1, 1):
        parts.append(geo.cylinder("jackscrew", 2.6, y + 4, y + 17, "y", m["steel"], (x + s * f[1], z), 10, 0.4))
    return parts


def gland(m, x, z):
    """Where the mains cord goes into the plate: plain round bush, ESTIMATE."""
    y = PANEL + 1.2
    return [geo.cylinder("gland", 9, y, y + 5, "y", m["rubber"], (x, z), 16, 1), geo.cylinder("gland", 6.2, y + 5, y + 16, "y", m["rubber"], (x, z), 16, 1)]


def cabinet(m, arts):
    """(fixed parts, {panel: parts})."""
    fixed = [*chassis(m), *bay_frame(m)]
    for ob in floppy(m):
        fixed.append(geo.move(ob, (0, IN + 1, 492)))
    for ob in maintenance(m, arts):
        fixed.append(geo.move(ob, (0, PANEL_IN, HINGE)))
    return fixed, {"panel_top": lid(m), "panel_left": side(m, -1), "panel_right": side(m, 1), "panel_front": front(m, arts),
                   "panel_rear": rear(m)}  # fmt: skip
