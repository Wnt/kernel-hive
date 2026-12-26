"""Measures of the Commodore MPS-803 printer with the TU-803 tractor unit, for both Pythons: no Blender, no Pillow.

What they rest on: mps803.sources.md. Two frames, both in millimetres with x to the viewer's right:
  desk   y to the rear, z up; the origin on the desk under the middle of the footprint
  body   (x, s, t): the upper half of the case is a box tilted by TILT on a wedge; s runs along its top to the rear, t stands on it.
         t = 0 is the top of the case. `desk(s, t)` gives the desk's (y, z).
"""

import math

TILT, RISE = 7.15, 78.1
C, S = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))


def desk(s, t):
    return s * C - t * S, RISE + s * S + t * C


def body(y, z):
    return y * C + (z - RISE) * S, -y * S + (z - RISE) * C


# --- case, body frame unless said otherwise ----------------------------------------------------
W = 334.0  # over the front cover
SIDE = 166.2  # half width of the body
FRONT, SEAM, REAR = -101.6, -93.2, 95.8  # front face, joint of the front cover, foot of the rear wall
BAND = (-54.4, -44.0)  # the rim of the base under the body cover
SKIRT = -10.6  # how far the sides of the top cover reach down
EDGE = 38.0  # joint between top cover and body cover
ROOF = 66.0  # rear edge of the body cover's flat top, over the paper slot
SHELF = -6.5  # floor behind it, on which the paper lies
BACK = 93.6  # upper edge of the rear wall
MID = 134.0  # half width of that shelf
FINS = (140.2, 164.6, 57.4, 94.0, 4.2, -11.2)  # x, x, s, s, top, foot
FOOT = 2.0

# --- top cover ---------------------------------------------------------------------------------
IN = 137.0  # half width of the centre plate
PLATE = (-86.0, -9.5)
RIBS = (-18.6, -9.8)
STRIP = (-76.6, -56.7)
SHADE = [(-9.5, -0.9), (-4.0, 0.6), (1.0, 1.5), (20.0, 1.7), (26.5, 3.8), (32.4, 3.9)]  # profile of the smoked window
LENS = [-125.0 + 20.6 * i for i in range(13)]  # the marks on it
LAMP = (88.6, -64.9, 4.6, 1.4)  # x, s, width, depth
KEY = (121.4, -66.6, 21.6, 10.6)
GRIP = (-77.5, -58.5)  # finger notches in the skirts

# --- mechanism ---------------------------------------------------------------------------------
PLATEN = (39.0, -18.0, 13.0)
KNOB = (-157.6, -150.4, -143.8, 22.0, 17.0)  # x, x, x, rim, gear
LEVER = (146.4, 9.2, 30.0, 50.0)  # x, width, s, s
CAPS = ((-131.0, -119.8), (119.8, 131.0))  # the two holes for the hooks of the tractor unit
BAR = (18.0, -23.0, 3.2)
BELT = (4.5, -21.0)
RAIL = (-7.5, -20.0)
HEAD = -22.0  # x of the print head
DECK = -12.0
POCKET = (-150.0, -14.0, -46.0, -8.5)  # x, x, s, s of the hollow for the ribbon cassette
MECH = (-152.0, 160.5, -8.4, 37.6)
CASSETTE = (-147.6, -17.0, -44.6, -2.0, -28.0, -11.6)

# --- tractor unit TU-803 -----------------------------------------------------------------------
SHAFT = (62.0, 26.0)
WHEEL = 16.2  # eight pins half an inch apart
ROD = (70.5, 28.0)
PIN = 114.3  # 9 inches between the rows of holes of 9.5-inch paper
HOLDER = (99.0, 125.8)
CHEEK = [(90.0, 5.2), (91.2, 38.0), (88.0, 45.0), (73.0, 45.0), (64.0, 42.8), (50.0, 32.0), (35.5, 15.6), (27.0, 10.2), (25.0, 8.2), (25.0, 5.4)]
CHEEK_X = (128.6, 149.0, 143.2)
TROUGH = [(41.0, 12.5), (43.0, 6.4), (50.0, 5.4), (52.0, 3.4), (74.0, 3.4), (78.5, 9.0), (79.5, 16.4), (92.5, 11.2), (98.0, 7.6), (100.2, 2.6), (100.6, -1.4)]
GUIDES = [-89.0, -44.5, 0.0, 44.5, 89.0]
HOOKS = (125.3, 17.0, -15.2)  # x, width, depth t of the slot in the rear wall

# --- rear and side, desk frame -----------------------------------------------------------------
PORTS = (-57.0, 24.7, 33.0, 90.6)  # x, x, top, y of its floor
DINS = (-44.0, -20.4, 20.2)
SWITCHES = ((-0.7, "LPI"), (13.6, "DEVICE"))
CORD = (141.6, 20.6)
PLACE = (570.0, 0.0)  # x, y from the origin of the C64 set: clear of its disk drive, on the same desk
LABEL = (35.7, 132.9, 3.2, 26.4)
POWER = (31.2, 59.9, 6.4, 22.5)  # y, y, z, z on the right side

# --- paper -------------------------------------------------------------------------------------
PAPER = 241.3
REACH = 268.0  # what the node `paper` shows, along the curve


def bezier(a, b, c, d, n):
    out = []
    for i in range(n + 1):
        t = i / n
        k = ((1 - t) ** 3, 3 * t * (1 - t) ** 2, 3 * t * t * (1 - t), t**3)
        out.append(tuple(sum(w * p[j] for w, p in zip(k, (a, b, c, d), strict=True)) for j in (0, 1)))
    return out


def length(path):
    return sum(math.dist(p, q) for p, q in zip(path, path[1:], strict=False))


def even(path, n):
    """The same path in n steps of one length."""
    total, out, run, i = length(path), [path[0]], 0.0, 0
    for k in range(1, n):
        want = total * k / n
        while run + math.dist(path[i], path[i + 1]) < want:
            run += math.dist(path[i], path[i + 1])
            i += 1
        f = (want - run) / math.dist(path[i], path[i + 1])
        out.append(tuple(p + (q - p) * f for p, q in zip(path[i], path[i + 1], strict=True)))
    return [*out, path[-1]]


def tangent():
    """The straight run between platen and pin wheels, both touched on the front: points on each (s, t)."""
    (ps, pt, pr), (ws, wt) = PLATEN, SHAFT
    pr, wr = pr + 0.2, WHEEL + 0.4
    a = math.atan2(wt - pt, ws - ps) - math.asin((wr - pr) / math.dist((ps, pt), (ws, wt)))
    n = (-math.sin(a), math.cos(a))
    return (ps + n[0] * pr, pt + n[1] * pr), (ws + n[0] * wr, wt + n[1] * wr), a


def web():
    """From the print line up to the slot (desk frame)."""
    (_, _, a), (ps, pt, pr) = tangent(), PLATEN
    lead = [math.pi + (a - math.pi / 2) * i / 5 for i in range(6)]
    arc = [(ps + (pr + 0.2) * math.cos(q), pt + (pr + 0.2) * math.sin(q)) for q in lead]
    return [desk(*q) for q in [*arc, slot()]]


def slot():
    p, q, _ = tangent()
    f = (1.2 - p[1]) / (q[1] - p[1])
    return p[0] + (q[0] - p[0]) * f, 1.2


def sheet(n=44):
    """The printout from the slot over the pin wheels and down behind the printer to the desk, in even steps (desk frame)."""
    _, q, a = tangent()
    r, turn = WHEEL + 0.4, []
    a0, a1 = a + math.pi / 2, math.radians(66)
    for i in range(13):
        w = a0 + (a1 - a0) * i / 12
        turn.append((SHAFT[0] + r * math.cos(w), SHAFT[1] + r * math.sin(w)))
    start = [desk(*p) for p in [slot(), *turn]]
    y, z = start[-1]
    d = math.radians(-24 + TILT)
    lo, hi = y + 60, y + 300
    for _ in range(40):  # how far to the rear it lands follows from its length
        end = (lo + hi) / 2
        fall = bezier((y, z), (y + 62 * math.cos(d), z + 62 * math.sin(d)), (end - 60, 2.4), (end, 2.4), 60)
        lo, hi = (end, hi) if length([*start, *fall[1:]]) < REACH else (lo, end)
    return even([*start, *fall[1:]], n)


def supply(n=22):
    """The fan-fold paper on its way in: from the stack on the floor, which is left out, over the rear edge into the slot (desk frame)."""
    a, b = desk(62.0, -4.6), desk(94.0, -5.4)
    return even([a, *bezier(b, desk(116.0, -4.0), (146.0, 1.0), (240.0, 1.0), 40)], n)


# --- inside the base, desk frame ----------------------------------------------------------------
BOARD = (-105.0, -62.0, 11.6)  # lower left corner and upper face
BOARD_CUT = (97.0, 62.0)  # the L: its front part is this wide and this deep
TRAFO = (42.0, -42.0, 9.0)
FILTER = (121.0, -54.0, 9.0)


def board():
    """The board B48W 005-2, places in pixels of the photograph of the bare base."""
    from machines.ibm5160_layout import Board

    w, h = 157.0, 150.0
    b = Board("mps", w, h, [(250, 640, 0, 0), (815, 640, w, 0), (815, 100, w, h), (250, 100, 0, h)])
    b.dip(510, 262, 30, "D7811G", 0, 19.0)
    b.dip(323, 168, 16, "TD62308AP", 0)
    b.dip(735, 168, 16, "TD62308AP", 0)
    b.dip(650, 230, 14, "HC04", 0)
    b.dip(698, 338, 16, "TD62308AP", 0)
    b.dip(750, 338, 16, "TD62308AP", 0)
    b.many("resistor", [(388 + 17 * i, 140) for i in range(3)], 90)
    b.many("resistor", [(622, 150 + 13 * i) for i in range(9)], 0)
    b.many("resistor", [(690, 150 + 13 * i) for i in range(10)], 0)
    b.many("resistor", [(x, 376 + 14 * i) for x in (382, 436, 490, 532) for i in range(5)], 0)
    b.many("resistor", [(272 + 14 * i, 545) for i in range(4)], 90)
    b.many("resistor", [(332 + 14 * i, 214) for i in range(3)], 90)
    b.many("tantblue", [(546, 205), (581, 207), (572, 354), (318, 349), (405, 349), (505, 349), (346, 380), (450, 180)], 0)
    b.many("transistor", [(285, 425), (305, 425), (325, 425), (735, 270), (750, 270)], 0)
    return b
