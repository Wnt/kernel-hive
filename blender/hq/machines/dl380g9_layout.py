"""Places inside the HP ProLiant DL380 Gen9 (dl380g9): plain data in millimetres, in the server's own frame (middle x = 0, front sheet
edge y = -339.7, underside z = 0). The system board follows a photo of board 729842 seen from above, laid flat and scaled with the rear
sockets of the closed model; the other units follow frames and spare part photos. Sources: dl380g9.sources.md, "Inside".
"""

import random

ZB = 3.4  # component side of the system board
BOX = (-214.0, -154.0, 211.0, 324.0)  # what the board's picture covers

OUTLINE = [(-213, -153), (210, -153), (210, 199), (141, 199), (134, 207), (134, 240), (125, 240), (125, 316), (98, 316), (98, 310), (59, 310), (59, 320),
           (-60, 320), (-60, 310), (-68, 310), (-68, 275), (-70, 275), (-70, 135), (-80, 135), (-80, 131), (-213, 131)]  # fmt: skip

# memory slots from left to right; first slot of a channel white, second black, third blue
DIMMS = [(-200, "w"), (-190, "k"), (-181, "b"), (-171, "w"), (-161, "k"), (-151, "b"), (-55, "b"), (-45, "k"), (-36, "w"), (-26, "b"), (-16, "k"), (-6, "w"),
         (3, "w"), (13, "k"), (22, "b"), (32, "w"), (42, "k"), (52, "b"), (148, "b"), (158, "k"), (166, "w"), (177, "b"), (187, "k"), (196, "w")]  # fmt: skip
DIMM_Y = (-102.0, 39.0)
FITTED = (-6, 196)  # one module for each processor, in its slot 12
CPUS = [(100.0, -15.0), (-103.0, -15.0)]  # processor 1, processor 2
HOLES = (28.0, 47.0)  # half distance of the cooler's four screws

FANS = [-165.0, -99.0, -33.0, 33.0, 99.0, 165.0]
FAN_PLUGS = [-139.0, -74.0, -9.0, 55.0, 119.0, 184.0]  # the ones the fans use
FAN_SPARE = [-154.0, -104.0, -45.0, 31.0, 91.0, 149.0, 198.0]
CAGE_Y = (-162.0, -104.0)

CANS = [(-124, -112, 8, 9), (-90, -112, 8, 9), (-133, -132, 8, 9), (-72, -132, 8, 9), (73, -112, 8, 9), (99, -112, 8, 9), (30, -133, 8, 9), (127, -133, 8, 9),
        (-204, 111, 8, 9), (-190, 80, 8, 9)]  # x, y, diameter, height  # fmt: skip
COILS = [(x, -87) for x in (-128, -116, -103, -90, 75, 87, 99, 111)] + [
    (x, -114) for x in (-152, -138, -59, -45, 40, 53, 136, 149)
]
TANTS = [(x, y - 10) for x, y in COILS]
SQUARES = [(-36, 268, 9), (202, 80, 10), (177, 92, 10)]  # grey coils
HOLDERS = [(-162, -122), (-129, -122), (-68, -122), (-35, -122), (28, -122), (63, -122), (124, -122), (158, -122)]
POSTS = [(-4, 150), (-42, 135), (72, 135), (-45, 85), (77, 64)]  # under the storage controller
SQUARE_POSTS = [(-140, 50), (-32, 50), (38, 50), (139, 50)]
RINGS = [(-54, 304), (83, 297), (81, 153)]
SCREWS = [(-94, 98), (122, 196), (203, 193), (47, 284)]
THUMB = (16.0, 182.0)
CAPTIVE = [(-117, -145), (69, -145)]
BATTERY = (-32.0, 197.0)

# x, y, wide, high, thick, picture
CHIPS = [(38, 245, 25, 25, 2.4, "ilo"), (39, 200, 23, 23, 2.2, "fpga"), (-8, 273, 17, 17, 1.6, "nic"), (-10, 300, 28, 15, 6, "mag"), (20, 300, 28, 15, 6, "mag"),
         (8, 246, 14, 9, 1.2, "mem"), (-43, 290, 7, 10, 1.6, "mem"), (73, 285, 9, 9, 1.4, "blankchip"), (73, 265, 6, 9, 1.4, "blankchip"), (-46, 269, 6, 6, 1.2, "blankchip"),
         (-30, 253, 6, 6, 1.2, "blankchip"), (-30, 229, 8, 7, 1.4, "blankchip"), (-30, 240, 8, 7, 1.4, "blankchip"), (152, 121, 9, 9, 1.4, "blankchip"), (174, 104, 7, 7, 1.4, "blankchip"),
         (-189, 66, 8, 8, 1.4, "blankchip"), (-183, -122, 8, 8, 1.4, "blankchip"), (-104, -115, 8, 8, 1.4, "blankchip"), (86, -115, 8, 8, 1.4, "blankchip"), (102, -124, 7, 7, 1.4, "blankchip"),
         (-19, -122, 8, 8, 1.4, "blankchip"), (6, -122, 8, 8, 1.4, "blankchip"), (173, -122, 8, 8, 1.4, "blankchip"), (-86, -147, 6, 8, 1.4, "blankchip"), (142, 182, 6, 6, 1.4, "blankchip"),
         (110, -132, 11, 6, 1.4, "blankchip"), (101, -146, 7, 9, 1.4, "blankchip"), (127, -146, 6, 9, 1.4, "blankchip")]  # fmt: skip
WHITE = [
    (1, 200, 8, 9),
    (140, 193, 8, 7),
    (60, 281, 6, 9),
    (69, 302, 5, 8),
    (128, 55, 9, 7),
    (-112, 56, 9, 7),
]  # white connectors and switches
# headers: x, y, wide, high, tall
HEADERS = [(-16, 223, 5, 23, 8), (-44, 288, 5, 12, 8), (182, 192, 22, 7, 6), (127, 121, 16, 8, 6), (166, 65, 6, 26, 9), (174, 65, 4, 16, 7), (183, 62, 7, 28, 8)]  # fmt: skip
SINK = (145.0, 162.0, 36.0, 35.0)  # chipset cooler
SAS = [(177, 165, "PORT1"), (197, 165, "PORT2")]
WORDS = [(99, -72, "PROCESSOR 1", 2.4, 0), (-103, -72, "PROCESSOR 2", 2.4, 0), (-46, 197, "SYSTEM BATTERY", 1.9, 90), (56, 182, "PRIMARY RISER", 1.9, 90), (-52, 97, "SECONDARY RISER", 1.9, 90),
         (30, 180, "SYSTEM FPGA", 1.9, 90), (53, 124, "STORAGE", 1.9, 90), (-160, 55, "Micro SD", 2.2, 90), (102, 180, "PCIE X40", 1.7, 90)]  # fmt: skip
LABELS = [(63, 215, 7, 62), (33, 153, 26, 6), (20, 70, 26, 22)]  # white labels, left blank


def boxes():
    """Areas that larger parts cover; no small parts are scattered there."""
    out = []

    def add(x, y, w, h, g=1.0):
        out.append((x - w / 2 - g, y - h / 2 - g, x + w / 2 + g, y + h / 2 + g))

    for x, _ in DIMMS:
        add(x, -32, 7.4, 146)
    for x, y in CPUS:
        add(x, y, 82, 108)
        add(x, 47, 92, 20)
    for x, y, d, _ in CANS:
        add(x, y, d, d)
    for x, y in COILS:
        add(x, y - 5, 9, 20)
    for q in (*CHIPS, *HEADERS, *WHITE, *LABELS, SINK):
        add(*q[:4])
    for x, y in (*HOLDERS, *SCREWS, *POSTS, *RINGS):
        add(x, y, 11, 11)
    for x, y in SQUARE_POSTS:
        add(x, y, 11, 11)
    for x, y in CAPTIVE:
        add(x, y, 15, 15)
    for x, y, a in SQUARES:
        add(x, y, a, a)
    for x, y, _ in SAS:
        add(x, y, 19, 25)
        add(x, 137, 19, 36)
    for x in (*FAN_PLUGS, *FAN_SPARE):
        add(x, -146, 9, 18)
    for x, y, t, mm, turn in WORDS:
        n = len(t) * mm * 0.75
        add(x, y, *((mm + 1, n) if turn else (n, mm + 1)))
    add(*THUMB, 26, 26)
    add(*BATTERY, 23, 25)
    add(-60, 185, 12, 222)
    add(95.5, 210, 12, 156)
    add(20.5, 124, 60, 9)
    add(-147, 112, 132, 64)
    add(-160, 75, 25, 17)
    add(-177, 54, 19, 16)
    add(127, 272, 16, 68)
    add(109, 312, 20, 26)
    add(50, 312, 22, 20)
    add(5, 316, 64, 16)
    add(-43, 321, 38, 8)
    add(0, 55, 300, 5)
    add(-169, -148, 20, 12)
    add(18, -149, 20, 12)
    add(-34, -148, 14, 12)
    add(-2, 72, 12, 22)
    return out


def inside(x, y, pts=OUTLINE):
    hit = False
    for (a, b), (c, d) in zip(pts, [*pts[1:], pts[0]], strict=True):
        if (b > y) != (d > y) and x < (c - a) * (y - b) / (d - b) + a:
            hit = not hit
    return hit


KINDS = ((1.7, 0.9, "tan"), (1.7, 0.9, "chip"), (2.2, 1.3, "tan"), (1.7, 0.9, "chip"), (3.4, 1.8, "chip"), (2.6, 2.4, "chip"))  # fmt: skip
# where small parts lie thickly on the photo: x0, y0, x1, y1, share
FIELDS = ((-210, -152, 208, -104, 1.0), (-210, 45, -150, 80, 0.8), (-55, 200, 60, 310, 0.8), (-52, 60, 90, 130, 0.3), (-52, 130, 90, 200, 0.5), (100, 60, 208, 135, 0.7),
          (105, 185, 208, 198, 0.8), (104, 205, 133, 300, 0.4), (62, 245, 90, 308, 0.7), (-145, -84, -62, -66, 0.6), (60, -84, 145, -66, 0.6), (104, 135, 124, 185, 0.4))  # fmt: skip


def small(fields=FIELDS, pts=OUTLINE, taken=None, seed="houston", per=5.0):
    """Chip capacitors and resistors in short rows: (x, y, wide, high, colour). Where they lie thickly follows the photo, the single
    places are drawn by lot, always the same way."""
    rng, taken, out = random.Random(seed), list(boxes() if taken is None else taken), []
    for x0, y0, x1, y1, thick in fields:
        for _ in range(int((x1 - x0) * (y1 - y0) * thick / per / 3)):
            a, b, c = KINDS[min(5, int(rng.triangular(0, 6, 0.6)))]
            if rng.random() < 0.5:
                a, b = b, a
            x, y, along = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.random() < 0.5
            for i in range(rng.choice((1, 2, 3, 4, 6))):
                p = (x + i * (a + 0.8), y) if along else (x, y + i * (b + 0.8))
                q = (p[0] - a / 2 - 0.3, p[1] - b / 2 - 0.3, p[0] + a / 2 + 0.3, p[1] + b / 2 + 0.3)
                if not all(inside(u, v, pts) for u in (q[0] - 1, q[2] + 1) for v in (q[1] - 1, q[3] + 1)):
                    break
                if any(q[0] < t[2] and q[2] > t[0] and q[1] < t[3] and q[3] > t[1] for t in taken):
                    break
                taken.append(q)
                out.append((*p, a, b, c))
    return out


# --- disk backplane: x and z in the machine, seen from the front -------------------------------------------

BP = (60.4, 5.0, 191.6, 82.0)
BP_Y = -216.0  # its front face
BP_X = [65.6 + 16.42 * i for i in range(8)]
BP_SOCKET = (18.5, 61.0)
BP_SLOT = (20.0, 58.0)

# --- riser: y and z in the machine, seen from the right ----------------------------------------------------

RISER_X = 95.5
RISER = [(136, 14), (138, 14), (138, 7), (186, 7), (186, 12), (189, 12), (189, 7), (283, 7), (283, 14), (320, 14), (320, 80), (136, 80)]  # fmt: skip
RISER_BOX = (136, 7, 320, 80)
RISER_SLOTS = [(196, 287, 73.4), (196, 287, 53.2), (229, 287, 33.0)]

# --- storage controller, on posts over the system board ----------------------------------------------------

CARD_Z = 13.4
CARD = [(-51, 57), (81, 57), (81, 127), (70, 135), (70, 156), (-51, 156)]
CARD_BOX = (-51, 57, 81, 156)
CARD_SCREWS = [(77, 64), (72, 129), (-45, 85), (-42, 135)]
CARD_SINK = (8.0, 83.5, 84.0, 44.0)  # x, y, wide, deep
CARD_PORTS = [(68, 93), (68, 113)]


def card_small():
    taken = [(-36, 60, 51, 107), (52, 82, 82, 126), (-10, 120, 52, 129), (3, 109, 40, 118)]
    taken += [(x - 7, y - 7, x + 7, y + 7) for x, y in CARD_SCREWS]
    return small(((-50, 58, 80, 155, 0.8),), CARD, taken, "p440ar", 6.0)
