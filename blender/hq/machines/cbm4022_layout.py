"""Measures of the Commodore 4022 Tractor Printer, for both Pythons: no Blender, no Pillow. Millimetres, x to the viewer's right,
y to the rear, z up; the origin on the desk under the middle of the footprint. What they rest on: cbm4022.sources.md."""

import math

W, D, H = 380.0, 320.0, 100.0

# --- case --------------------------------------------------------------------------------------
SEAM = (29.0, 38.0)  # height of the joint between the two halves, at the front and at the rear
FOOT = 2.0
TOP = 3.0  # how far the walls lean in at the top
EDGE = 5.0
SKIN = 2.6
RAIL = (-162.0, 114.0)  # inner edges of the two rails, at the sunken deck behind
DECK = 87.5
OPEN = (-174.0, 145.0, -160.0, 50.0)  # the paper cover: x, x, front, rear edge
FRAME = (57.6, 80.4)  # light frame round the badge, on the front
BADGE = (-167.0, 139.0, 62.4, 75.2)
PANEL = (147.6, 180.4, -134.0, -22.6)  # black panel on the right rail
KEY = (164.4, -119.0, 13.0, 13.0)
LAMP = (164.4, -118.6, 6.0, 2.6)
VENT_R = (127.0, 65.0, 151.0, 21)  # inner end, y, y, number of slots
VENT_L = (-173.0, 62.0, 146.0, 20)
VENT_LOW = 71.0


def seam(y):
    return SEAM[0] + (SEAM[1] - SEAM[0]) * (y / D + 0.5)


# --- paper cover -------------------------------------------------------------------------------
PANE = (-156.0, 115.0, -70.0)  # x, x, front edge; its rear edge is the cover's
PANE_Z = (98.4, 96.2)  # front, rear, upper face
HINGE = (-133.0, 88.0)
SWING = 118.0

# --- mechanism ---------------------------------------------------------------------------------
MID = -24.0  # middle of the paper's way
PLATEN = (2.0, 45.0, 14.0)
SHAFT = (-22.0, 75.0)  # of the pin wheels and the knob
WHEEL = 18.2  # nine pins half an inch apart
PIN = 114.3  # 9 inches between the rows of holes of 9.5-inch paper
KNOB = (189.0, 197.6, 217.0, 26.0, 11.0)  # x of hub, wheel and end, radii
PLATES = (-168.0, 122.0)
FLOOR = 11.0
RODS = ((-38.0, 27.0, 5.0), (-86.0, 27.0, 5.0))
BELT = (-62.0, 21.0)
HEAD = -110.0  # x of the print head: home is at the far left
CARTRIDGE = (-152.0, 112.0, -138.0, -96.0, 41.0, 57.0)
ARMS = ((-160.0, -143.0), (103.0, 120.0), -34.0)  # x, x of the two arms and how far back they reach
LABEL = (49.0, 104.0, -131.0, -103.0)

# --- rear, seen from behind from left to right -------------------------------------------------
INLET = (146.0, 19.5)
FUSE = (107.0, 21.0)
SWITCH = (76.0, 20.0)
IEEE = (-95.0, 19.5)
PLATE_AT = (28.0, 19.0, 62.0, 22.0)

# --- wire paper rest ---------------------------------------------------------------------------
REST = (-158.0, 110.0)
WIRES = [REST[0] + (REST[1] - REST[0]) * i / 5 for i in range(6)]
WIRE = 1.25
BAR = (167.0, 104.0)
GRID = 71.0  # height of the flat part behind
GRID_Y = (181.0, 283.0, 385.0)
UP = (393.0, 97.0)

# --- paper -------------------------------------------------------------------------------------
PAPER = 241.3
REACH = 279.4  # one page of 11 inches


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


def arc(at, r, a0, a1, n):
    return [(at[0] + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), at[1] + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


SLOT = (OPEN[3] - 1.0, 92.6)  # where the printout comes out under the rear edge of the window


def tangent():
    """Straight run from the platen to the pin wheels, both touched on the front: two points and its angle in degrees."""
    (ps, pt, pr), (ws, wt) = PLATEN, SHAFT
    pr, wr = pr + 0.3, WHEEL + 0.4
    a = math.atan2(wt - pt, ws - ps) - math.asin((wr - pr) / math.dist((ps, pt), (ws, wt)))
    n = (-math.sin(a), math.cos(a))
    return (ps + n[0] * pr, pt + n[1] * pr), (ws + n[0] * wr, wt + n[1] * wr), math.degrees(a)


def web():
    """The paper inside: from the print line up over the pin wheels to the slot."""
    p, q, a = tangent()
    lead = arc(PLATEN[:2], PLATEN[2] + 0.3, 180, a + 90, 5)
    over = arc(SHAFT, WHEEL + 0.4, a + 90, 89, 14)
    return [*lead[:-1], p, q, *over[1:], SLOT]


def sheet(n=44):
    """The printout from the slot over the rest's bar and down on its flat part, in even steps."""
    y, z = BAR[0], BAR[1] + WIRE + 0.4
    first = bezier(SLOT, (90, 93.0), (y - 34, z - 1.2), (y, z), 16)
    low = GRID + WIRE + 0.5
    fall = bezier((y, z), (y + 18, z + 0.6), (y + 26, low), (y + 58, low), 24)
    path = [*first, *fall[1:]]
    return even([*path, (path[-1][0] + REACH - length(path), low)], n)


def halves(n=40):
    """The blank paper cut in two where it leaves the deck: the way in, and the piece round the platen that comes out with it."""
    path = supply(n)
    i = next(i for i, (y, z) in enumerate(path) if y < 46 and z < 90)
    return path[: i + 1], path[i:]


def supply(n=40):
    """Blank paper on its way in: from the desk up behind the case, over the deck, under the wires and round the platen."""
    ps, pt, pr = PLATEN
    up = bezier((290.0, 1.0), (222.0, 1.0), (196.0, 34.0), (174.0, 62.0), 14)
    over = bezier((174.0, 62.0), (164.0, 76.0), (166.0, DECK + 0.9), (150.0, DECK + 0.7), 10)
    down = bezier((52.0, DECK + 0.7), (34.0, DECK), (ps + pr + 5, 66.0), (ps + pr + 0.4, pt), 12)
    return [*even([*up, *over[1:]], n // 2), *down, *arc((ps, pt), pr + 0.4, 0, -180, 12)[1:]]


# --- under the case ----------------------------------------------------------------------------
BOARD = (-176.0, 58.0, 13.0)
TRAFO = (104.0, 96.0, 6.0)
FILTER = (163.0, 112.0, 6.0)
PF_MOTOR = (124.0, 26.0, 47.0)  # paper feed
TAIL = (-118.0, 24.0)  # socket of the mechanism's cable, behind the platen
CR_MOTOR = (151.0, -101.0, 40.0)  # carriage


def board():
    """The circuit board. Its parts are named on drawing 4022022/4022032; their places are an ESTIMATE."""
    from machines.ibm5160_layout import Board

    w, h = 236.0, 94.0
    b = Board("cbm4022", w, h, [(0, 0, 0, 0), (1, 0, 1, 0), (1, 1, 1, 1), (0, 1, 0, 1)])
    b.dip(120, 66, 28, "6504", 90, 15.24)
    b.dip(166, 66, 40, "6532", 90, 15.24)
    b.dip(120, 40, 40, "6532", 90, 15.24)
    b.dip(176, 40, 40, "6522", 90, 15.24)
    b.dip(74, 66, 24, "2364 ROM", 90, 15.24)
    for i, t in enumerate(("7406", "7406", "7406", "7406", "74LS04", "74LS00", "74LS14")):
        b.dip(52 + 26 * i, 20, 14, t, 90)
    b.dip(74, 46, 14, "74177", 90)
    b.dip(74, 34, 16, "74LS42", 90)
    b.dip(224, 18, 8, "LM555", 90)
    b.many("resistor", [(48 + 14 * i, 30) for i in range(3)], 0)
    b.many("resistor", [(22, 40 + 4.2 * i) for i in range(11)], 0)
    b.many("resistor", [(38, 40 + 4.2 * i) for i in range(8)], 0)
    b.many("transistor", [(22 + 11 * i, 8) for i in range(16)], 0)
    b.many("tantblue", [(100, 54), (146, 54), (200, 54), (60, 54), (100, 28), (150, 28)], 0)
    b.bits.append(("crystal", 196, 84, 90, {}))
    return b
