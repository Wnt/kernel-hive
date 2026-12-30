"""LA36 covers and stand: housing with the keyboard bay, hinged printer cover with its cowl, clear window, pan, columns,
feet, modesty panel, rear door.

Machine frame: x to the viewer's right, y from the front lip (0) to the rear (610), z up from the floor, millimetres.
Sizes: sources.md."""

import math

import geo
import pipeline as pl
from machines.la36 import art as la36_art
from machines.vt100.case import round_off
from parts import mark

HALF, REAR = 349.25, 610.0
BASE, LIP, DECK, CROWN = 687.0, 726.0, 780.5, 8.5
WALL = 3.5
FLOOR0, FLOOR_Z = 21.6, 730.0  # front edge of the key panel
SLOPE = 0.2329
TILT = math.degrees(math.atan(SLOPE))
COS, SIN = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
PANEL = (251.6, 111.6)  # half its width, its height up the slope
SEAM = (309.5, 240.0, 514.0)  # cover: half width, front edge, rear edge
SLOT, SLOT_Y = 219.0, 488.0  # between the hinges the cover ends at the cowl
MOUTH = (222.0, 286.0)  # opening for the paper: half width, front edge
COL = (292.0, 317.5, 240.0, 586.0)  # column: x inside, outside, y front, rear
PAN = 668.0
SHAFT = (343.0, 820.0)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#dad6ca", 0.52, normal=0.7, **g),
        "black": pl.material("black", "#1b1b1e", 0.62, normal=1.0, **g),
        "bezel": pl.material("bezel", "#353539", 0.5, normal=0.8, **g),
        "steel": pl.material("steel", "#d6d3c9", 0.32, 0.8),
        "plain": pl.material("plain", "#ffffff", 0.48, tex=f"{a}/la36_plain.png"),
        "key": pl.material("key", "#ffffff", 0.36, tex=f"{a}/la36_keys.png"),
        "paper": pl.material("paper", "#ffffff", 0.85, tex=f"{a}/la36_paper.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/la36_decals.png", blend=True),
        "window": pl.material("window", "#ffffff", 0.08, tex=f"{a}/la36_window.png", blend=True),
        "void": pl.material("void", "#030303", 1.0),
    }
    for n, c in la36_art.FLAT.items():
        m[n[2:]] = pl.material(n, "#%02x%02x%02x" % c, 0.48)
    return m


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def crown(x):
    return CROWN * max(0.0, 1 - (x / 345) ** 2)


def lay(ob):
    """From the flat (x, up the slope from the panel's front edge, height) onto the floor of the bay."""
    return geo.move(ob, (0, FLOOR0, FLOOR_Z), (TILT, 0, 0))


def on_floor(x, v, h=0.0):
    return (x, FLOOR0 + v * COS - h * SIN, FLOOR_Z + v * SIN + h * COS)


def body(less=0.0, low=BASE, n=14):
    """The housing as one solid, `less` inside its real outside, in `n` strips across the crown."""
    d = less
    prof = [(d, low), (6.5 + d, LIP - d * 0.7), (120, 760.4 - d), (150, 768.8 - d), (172, 774.3 - d), (195, 778 - d), (222, 780 - d), (260, DECK - d),
            (420, DECK - d), (601 - d, DECK - d), (REAR - d, low)]  # fmt: skip
    rise = [0, 0, 0.55, 0.75, 0.9, 0.97, 1, 1, 1, 1, 0]
    loops = []
    for i in range(n + 1):
        x = -HALF + 2 * HALF * i / n
        lp = []
        for (y, z), k in zip(prof, rise, strict=True):
            half = HALF - d - max(0, z - BASE) * 0.07
            lp.append(geo.Vector((x / HALF * half, y, z + k * crown(x))))
        loops.append(lp)
    return geo.loft("housing", loops, None)


def cover_outline(grow=0.0):
    x, y0, y1 = SEAM[0] + grow, SEAM[1] - grow, SEAM[2] + grow
    r = 11 + grow
    pts = [(-x + 6, y1, r), (-x, y0, r), (x, y0, r), (x - 6, y1, r), (SLOT + grow, y1, 1), (SLOT + grow, SLOT_Y + grow, 1), (-SLOT - grow, SLOT_Y + grow, 1),
           (-SLOT - grow, y1, 1)]  # fmt: skip
    return round_off(pts, 4)


def plate(name, x0, x1, y, r, mat):
    return geo.prism(name, geo.rrect(x1 - x0, y[1] - y[0], r, 3, (x0 + x1) / 2, (y[0] + y[1]) / 2), "z", 760, 870, mat)


def housing(m):
    """(housing, cover deck), both hollow."""
    c = m["cream"]
    ob = body()
    ob.data.materials.append(c)
    geo.bevel(ob, 6.5, 3, 40)
    # keyboard bay: floor in one plane, the walls leaning out a little
    lo = [(-283, 169, -4), (283, 169, -4), (299, 4, -4), (-299, 4, -4)]
    up = [(-293, 180.5, 60), (293, 180.5, 60), (303, 0, 60), (-303, 0, 60)]
    bay = geo.loft("s", [[geo.Vector((x, y, FLOOR_Z + (y - FLOOR0) * SLOPE)) for x, y, _ in lo], [geo.Vector((x, y, 800 + (y - 100) * SLOPE)) for x, y, _ in up]], None)
    geo.cut(ob, [bay], c)
    geo.bevel(ob, 2.2, 2, 34)
    core = body(WALL, BASE - 20)
    geo.cut(core, [slab("s", -330, 330, -50, 205, BASE + 6, 900, None)])  # stay clear of the bay's floor
    geo.cut(ob, [core], c)
    hole = geo.prism("s", [(x, y) for x, y in geo.rrect(2 * PANEL[0], PANEL[1], 5, 4, 0, PANEL[1] / 2)], "z", -60, 60, None)
    geo.cut(ob, [lay(hole)], c)
    ob, deck = geo.part(ob, geo.prism("s", cover_outline(), "z", 760, 900, None), c)
    geo.cut(ob, [geo.prism("s", cover_outline(1.6), "z", 760, 900, None)], c)
    ob.name, deck.name = "housing", "cover"
    return ob, deck


def cowl_block(name, x0, x1, prof, c, inside=True):
    ob = geo.prism(name, prof, "x", x0, x1, c)
    geo.bevel(ob, 2.6, 3, 30)
    if inside:
        ys, zs = [p[0] for p in prof], [p[1] for p in prof]
        cy = (min(ys) + max(ys)) / 2
        q = [(cy + (y - cy) * (1 - 6 / (max(ys) - min(ys)) * 1.2), z - 3 if z > min(zs) + 1 else z - 8) for y, z in prof]
        geo.cut(ob, [geo.prism("s", q, "x", x0 + 2.5, x1 - 2.5, None)], c)
    return ob


def cover(m, deck):
    """The cover: deck, two end blocks, the beam the paper runs over, the step the knob's shaft leaves through."""
    c = m["cream"]
    geo.cut(deck, [plate("s", -MOUTH[0], MOUTH[0], (MOUTH[1], 372), 3, None)], c)
    geo.cut(deck, [slab("s", -266, 266, 371, 478, 760, 900, None)], c)
    geo.cut(deck, [slab("s", 233, 266, 316, 374, 760, 900, None)], c)
    geo.cut(deck, [geo.prism("s", [(-301, 328), (-267, 328), (-267, 316), (-236, 316), (-236, 374), (-267, 374), (-267, 359), (-301, 359)], "z", 760, 900, None)], c)
    way = [(SHAFT[0] - 8.6, SHAFT[1] + 3), (SHAFT[0] - 4, SHAFT[1] + 7.6), (SHAFT[0] + 4, SHAFT[1] + 7.6), (SHAFT[0] + 8.6, SHAFT[1] + 3), (SHAFT[0] + 2, 770), (SHAFT[0] - 22, 770)]  # the shaft stays behind when the cover swings up
    # the deck runs down towards the paper: a shallow step where the window's foot lies
    foot = [(254, 797), (254, 784.7), (262, 782.7), (290, 782.3), (290, 797)]
    geo.cut(deck, [geo.prism("s", foot, "x", -MOUTH[0] - 2, MOUTH[0] + 2, None)], c)
    ledge = [(252, 784.9), (262, 782.6), (287, 782.2), (287, 779.6), (262, 779.8), (252, 781.8)]
    parts = [deck, geo.prism("cowl_ledge", ledge, "x", -MOUTH[0] - 3, MOUTH[0] + 3, c)]
    side = [(306, 779), (326, 851), (480, 851), (490, 779)]
    for x0, x1 in ((-273, -230.5), (229, 272)):
        end = cowl_block("cowl_end", x0, x1, side, c)
        if x0 < 0:
            geo.cut(end, [geo.prism("s", way, "x", x0 - 5, x1 + 5, None)], c)
        parts.append(end)
    beam = [(366, 776), (376, 842.5), (381, 847), (466, 847), (471, 844), (486, 780), (482, 780), (468, 842), (464, 844), (383, 844), (379, 841), (369.5, 776)]
    b = geo.prism("cowl_beam", beam, "x", -231.5, 230, c)
    parts.append(b)
    step = cowl_block("cowl_step", -305.5, -272, [(321, 779), (326, 834), (359, 834), (366, 779)], c)
    geo.cut(step, [geo.prism("s", way, "x", -320, -260, None)], c)
    parts.append(step)
    return parts


def window(m, arts):
    """Clear print window: sloping front, top that rests on the beam, narrow cheeks, three ribs, foot with the column scale."""
    w = m["window"]
    t = 2.4
    foot, top, back = (287.0, 789.0), (324.0, 855.5), (388.0, 850.6)

    def bent(low, high):
        lp = []
        for x0, y, z in ((-low, *foot), (-high, *top)):
            lp.append([geo.Vector((x0, y, z)), geo.Vector((-x0, y, z)), geo.Vector((-x0, y - t, z + 0.7)), geo.Vector((x0, y - t, z + 0.7))])
        return geo.loft("window", lp, w)

    parts = [bent(221, 231)]
    parts.append(geo.prism("window", [top, back, (back[0], back[1] + t), (top[0] - t, top[1] + t)], "x", -228.5, 227, w))
    parts.append(geo.prism("window", [(foot[0], foot[1]), (258, 784.6), (258, 786.4), (foot[0] - t, foot[1] + 2)], "x", -221, 221, w))
    sheets = list(parts)
    for x in (-230.4, 226.0):
        parts.append(geo.prism("window", [(foot[0] + 1, foot[1] + 4), (top[0], top[1]), (326, 851), (298, 792)], "x", x, x + 2.4, w))
    for x in (-112, -5.2, 100):
        parts.append(geo.prism("window", [(foot[0] - t, foot[1] + 3), (top[0] - t, top[1] + t), back, (back[0], back[1] + t + 1.6), (top[0] - t - 1.4, top[1] + t + 1.6), (foot[0] - t - 1.6, foot[1] + 3)], "x", x - 0.7, x + 0.7, w))
    # polished edges and the bend, where the clear sheet shows as a bright line
    for half, y, z in ((221, foot[0] - 1.2, foot[1] + 0.6), (221, 258, 785.5), (229.5, top[0] - 1.6, top[1] + 1.2), (228, back[0], back[1] + 1.3)):
        parts.append(slab("window", -half, half - 1.5, y - 0.7, y + 0.7, z - 0.7, z + 0.9, w))
    for x in (-238, 233):
        parts.append(slab("window", x - 5, x + 5, 281, 293, 784, 794, w, 1.5, 2))
    for ob in parts:
        lay_uv = pl.layer(ob.data, "art").data
        for lp in lay_uv:
            lp.uv = (0.25 if ob in sheets else 0.75, 0.5)
    q = geo.Vector((0, 29, 4.4)).normalized()
    parts.append(mark(m, arts, "scale", 9, (0, 270, 788.6), (1, 0, 0), q))
    return parts


def stand(m, arts):
    """Pan, columns with their leg tubes, levelling feet, modesty panel and the shallow cabinet behind it."""
    k = m["black"]
    parts = []
    rims = [(HALF - 19, 20, REAR - 26, PAN), (HALF - 5, 6, REAR - 8, BASE - 1.5), (HALF - 5, 6, REAR - 8, BASE - 0.3)]
    pan = geo.loft("pan", [geo.xy([(-x, y0), (x, y0), (x, y1), (-x, y1)], z) for x, y0, y1, z in rims], k)
    slot = slab("s", -205, 205, 326, 350, PAN - 9, BASE + 9, None)
    geo.cut(pan, [slot], m["dark"])
    parts.append(pan)
    x0, x1, y0, y1 = COL
    for s in (-1, 1):
        a, b = sorted((s * x0, s * x1))
        col = slab("column", a, b, y0, y1, 49.6, PAN + 0.5, k, 1.2, 2)
        slots = []
        for z in (595.5, 537.5):
            for i in range(14):
                y = 413 + i * 7.1
                slots.append(slab("s", s * x1 - 3, s * x1 + 3, y, y + 3.6, z, z + 44, None))
        geo.cut(col, slots, m["dark"])
        parts.append(col)
        # front post: a square tube proud of the skin, as its bright edge shows
        parts.append(slab("post", a - 0.4, b + 0.4, y0 - 0.6, y0 + 25, 49.6, PAN + 0.3, k, 1.6, 2))
        leg = slab("leg", a, b, 66, 588, 24.2, 49.6, k, 1.6, 2)
        mid = (a + b) / 2
        geo.cut(leg, [slab("s", mid - 10.4, mid + 10.4, 50, 96, 26.5, 47.3, None)], m["dark"])
        parts.append(leg)
        for y in (92, 562):
            parts.append(geo.loft("foot", [geo.xy(geo.rrect(2 * r, 2 * r, r - 0.01, 4, mid, y), z) for r, z in ((17, 0), (18, 1.2), (18, 3.4), (12, 8.5), (7, 11.5))], m["zinc"]))
            parts.append(geo.cylinder("stem", 4.7, 10, 25, "z", m["steel"], (mid, y), 12))
    parts.append(slab("modesty", -x0, x0, 364, 366, 311, PAN + 0.4, k, 0.6, 1))
    parts.append(slab("cabfloor", -x0, x0, 365, 575, 311, 313, k))
    parts.append(slab("fill_cabinet", -x0 + 1, x0 - 1, 380, 566, 320, PAN - 2, m["void"]))
    up, right = (0, 0, 1), (1, 0, 0)
    parts.append(mark(m, arts, "fuse1", 26, (-219, 363.7, 420), right, up))
    parts.append(mark(m, arts, "fuse2", 23.5, (222, 363.7, 508), right, up))
    for x, z in ((-240, 338), (258, 457)):
        parts.append(geo.cylinder("fusecap", 7.2, 351, 364.5, "y", m["ink"], (x, z), 20, 1.0))
        parts.append(geo.cylinder("fusenut", 9.6, 360.5, 364.5, "y", m["zinc"], (x, z), 6))
        parts.append(slab("fuseslot", x - 5, x + 5, 350.7, 351.2, z - 0.8, z + 0.8, m["dark"]))
    for x, z in ((-214, 470), (262, 484), (262, 336), (-262, 640), (262, 640)):
        parts.append(geo.cylinder("screw", 3.4, 362.4, 364.5, "y", m["zinc"], (x, z), 10))
    return parts


def rear(m, arts):
    """Drop-down door between the columns, its channel edges, latches, pivots; cable plate under the cabinet; rating plate."""
    k = m["black"]
    x0 = COL[0] - 1.5
    z0, z1 = 315.0, 664.0
    door = slab("door", -x0, x0, 566, 587, z0, z1, k, 2.2, 2)
    geo.cut(door, [slab("s", -x0 + 26, x0 - 26, 584.5, 600, z0 + 26, z1 - 26, None)], k)
    parts = [door]
    for x in (-235, 235):
        parts.append(slab("latch", x - 11, x + 11, 586.5, 589, z1 - 21, z1 - 7, m["zinc"], 0.8, 1))
        parts.append(geo.cylinder("latchpin", 3.2, 588, 591, "y", m["steel"], (x, z1 - 14), 14, 0.6))
        parts.append(geo.cylinder("pivot", 5, 586, 590, "y", m["zinc"], (x * 1.19, z0 + 13), 6))
    parts.append(slab("cableplate", -262, -186, 470, 512, 308.5, 311, m["zinc"], 0.6, 1))
    for x in (-243, -210):
        parts.append(geo.cylinder("grommet", 11, 303, 311, "z", m["rubber"], (x, 491), 18, 1.5))
    parts.append(mark(m, arts, "rating", 40, (170, 584.2, 612), (-1, 0, 0), (0, 0, 1)))
    return parts
