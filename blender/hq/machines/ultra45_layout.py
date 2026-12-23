"""Where everything sits on the system board of the Sun Ultra 45 and in its tower, read off Sun's own photo of the open machine,
square on (System Handbook, Ultra45_leftopen_zoom.jpg, 1100 x 875). Board places are given in that photo's pixels.

The case's outline gives 1.8025 pixels a mm at the open side. The rear sockets, whose heights are known from the rear photo, give
1.722 at the board, 176 mm further in, and put the axis of the lens at row 378. The five slots then land on the five slot covers
of the rear within 1 mm. Frame of the board: a mm from its rear edge towards the front, h mm up from its lower edge.
Sources: ultra45.sources.md, "Inside".
"""

import random

K, X0, Y0 = 1.722, 97.0, 700.0
W, H = 279.3, 367.6
AT = (73.5, 254.8, 67.2)  # rear lower corner of the component side, in the upright case
AXES = ((0, 0, -1), (-1, 0, 0), (0, 1, 0))  # rows of the frame: a runs to the front, h up, height towards the open side


def at(px, py, high=0.0):
    """Place on the board, mm, of a point seen `high` mm above it: what stands higher is nearer the camera, and larger."""
    k = K + 0.000457 * high
    return (553 - X0) / K + (px - 553) / k, (Y0 - 378) / K - (py - 378) / k


def near(px, py, x=-82.0):
    """y and z in the upright case of a point at depth x."""
    k = 1.8025 - (x + 102.5) * 0.000457
    return -(px - 553) / k, 255.8 - (py - 378) / k


SCREWS = (
    (114, 76),
    (225, 111),
    (225, 274),
    (225, 437),
    (114, 456),
    (150, 629),
    (388, 686),
    (495, 110),
    (495, 437),
    (562, 376),
    (562, 671),
)
# capacitors: x, y, diameter, height, turn of the coloured mark (None: plain can)
CANS = (
    *((x, y, 8.0, 8.0, t) for x, y, t in ((206, 99, 90), (267, 181, 90), (267, 203, 90), (271, 228, 90), (242, 275, 180), (257, 275, 180), (453, 181, 180), (453, 226, 180), (451, 250, 180), (452, 326, 180),
      (450, 341, 180), (450, 356, 180), (514, 171, 90), (513, 205, 90), (513, 247, 90), (511, 306, 90), (516, 338, 90), (511, 371, 90), (510, 403, 180), (510, 418, 180), (205, 420, 90), (194, 439, 180), (158, 457, 180),
      (436, 570, 90), (473, 589, 180), (533, 586, 90))),
    *((x, y, 5.0, 6.0, None) for x, y in ((109, 123), (106, 112), (129, 292), (129, 309), (129, 342), (128, 359), (173, 505), (188, 505), (183, 543), (207, 578), (168, 613), (185, 613), (159, 647), (186, 646), (274, 647),
      (462, 483), (514, 219), (550, 224), (556, 290), (540, 316), (543, 339), (544, 391), (544, 474), (544, 486), (519, 494), (533, 494))),
    (533, 208, 10.0, 14.0, None), (201, 535, 10.0, 14.0, None), (547, 548, 10.0, 14.0, None),
)  # fmt: skip
# wound rings standing on edge: x, y, length across the ring, width, along h, core
COILS = (
    *((x, y, 14.5, 6.6, 0, "green") for x, y in ((203, 83), (168, 408), (205, 453), (183, 469), (130, 474), (517, 387), (459, 572), (451, 598), (538, 567))),
    *((x, y, 14.5, 6.6, 1, "green") for x, y in ((206, 127), (515, 133), (531, 181), (525, 310), (513, 460), (502, 572))), (529, 157, 9.0, 6.6, 0, "green"),
    *((x, y, 17.0, 7.6, 1, "gold") for x, y in ((468, 175), (468, 212), (468, 245), (464, 305), (469, 344), (464, 379))),
)  # fmt: skip
# power transistors: x, y, side of the bright tab: n (up in the photo), s, e, w
FETS = (
    *((x, y, "n") for y in (172, 208, 245) for x in (487, 499)), *((x, y, "n") for y in (304, 343, 380) for x in (484, 496)), (192, 105, "n"), (192, 127, "n"), (246, 153, "e"), (251, 260, "e"), (188, 425, "e"), (193, 418, "s"), (142, 460, "e"), (153, 473, "w"),
    (234, 519, "e"), (257, 519, "e"), (134, 597, "s"), (412, 580, "n"), (437, 555, "s"), (434, 583, "e"), (359, 594, "s"), (415, 603, "n"), (537, 508, "n"), (518, 562, "s"), (518, 588, "s"), (514, 441, "s"),
)  # fmt: skip
# chips: x, y, wide, high (pixels), height mm, sides with legs (x left and right, y above and below, b both, "" none), print
CHIPS = (
    (185, 189, 25, 25, 2.6, "b", "plcc"), (168, 226, 28, 28, 2.6, "b", ""), (188, 257, 33, 17, 1.2, "", "flash"), (189, 273, 24, 12, 1.4, "x", ""), (238, 225, 12, 14, 1.2, "x", ""), (133, 106, 14, 15, 1.2, "x", ""),
    (287, 526, 26, 15, 1.1, "y", ""), (295, 592, 13, 23, 1.1, "x", ""), (320, 592, 8, 13, 1.1, "x", ""), (316, 605, 8, 9, 1.1, "x", ""), (131, 233, 13, 22, 2.4, "", ""), (531, 234, 9, 9, 1.0, "b", ""), (533, 367, 9, 9, 1.0, "b", ""),
    (380, 603, 10, 10, 1.0, "b", ""), (150, 432, 10, 10, 1.0, "b", ""), (114, 634, 10, 11, 1.0, "b", ""), (322, 533, 9, 8, 1.4, "y", ""), (530, 665, 32, 26, 1.2, "", "flash"), (220, 533, 8, 8, 1.4, "y", ""), (250, 533, 8, 8, 1.4, "y", ""),
    (242, 170, 16, 14, 1.2, "", "blank"), (248, 199, 11, 11, 1.4, "", "blank"), (152, 278, 7, 14, 1.4, "x", ""), (117, 654, 21, 8, 1.4, "y", ""), (201, 142, 13, 6, 1.6, "", ""), (155, 256, 24, 9, 1.4, "", ""), (268, 253, 11, 10, 1.4, "y", ""),
    *((x, y, 9, 6, 1.4, "", "") for y in (156, 193, 230) for x in (486, 497)), *((x, y, 9, 6, 1.4, "", "") for y in (326, 366) for x in (487, 498)), (328, 505, 10, 7, 1.4, "", ""), (145, 497, 13, 6, 1.4, "", ""), (490, 400, 13, 7, 1.6, "", ""),
    (494, 413, 14, 7, 1.6, "", ""), (155, 394, 12, 7, 1.6, "", ""), (174, 394, 13, 7, 1.6, "", ""), (131, 579, 13, 6, 1.6, "", ""), (150, 580, 14, 6, 1.6, "", ""), (118, 592, 14, 8, 1.6, "", ""), (118, 599, 14, 6, 1.6, "", ""),
    (484, 570, 10, 6, 1.6, "", ""), (485, 579, 10, 6, 1.6, "", ""), (490, 591, 13, 6, 1.6, "", ""), (548, 283, 8, 10, 1.6, "", ""), (415, 688, 13, 6, 1.6, "", ""), (223, 578, 12, 6, 1.6, "", ""), (360, 488, 12, 6, 1.6, "", ""),
)  # fmt: skip
CRYSTALS = ((147, 105, 5, 15), (234, 187, 15, 5), (193, 235, 5, 14), (229, 245, 15, 5), (310, 577, 15, 6))
BGA = {"uli": (476, 520, 51, 47), "sas": (505, 628, 45, 39)}  # x, y, substrate, body (pixels)
# finned coolers of the bridge chips: x, y, wide, high, rows, columns, colour, way of the wire clip
SINKS = (
    (217, 334, 73, 70, 17, 6, "sinkblack", "x"),
    (133, 541, 65, 64, 20, 8, "sinklight", ""),
    (386, 532, 74, 73, 21, 6, "sinklight", "y"),
    (434, 645, 74, 73, 21, 6, "sinklight", "y"),
)
# slots: x of the ends, y, kind
SLOTS = (
    (168, 335, 490, "pcie"),
    (168, 335, 558, "pcie"),
    (168, 264, 594, "pcie"),
    (160, 380, 629, "pcix"),
    (160, 380, 664, "pcix"),
)
DIMMS = (
    (84, 0),
    (99, 1),
    (120, 0),
    (136, 1),
    (412, 1),
    (427, 0),
    (448, 1),
    (464, 0),
)  # y, blue or black; processor 0 above
DIMM_X, DIMM_L = 361, 133.35
CPUS = ((143, 266, 153, 268), (276, 398, 279, 394))  # y of the cooler's ends and of its foot plate
COOLER_X = (305, 390, 420)  # rear edge of the cap, seam to the fan, front of the fan
FOOT_X = (283, 437)
BATTERY, NVRAM = (140, 191), (166, 90, 17, 44)
MEZZ, FIELD = (199, 162, 62, 11), (214, 397, 42, 7)
HEADERS = (
    (210, 209, 1, 8),
    (128, 258, 5, 2),
    (143, 228, 2, 3),
    (273, 316, 2, 9),
    (153, 319, 1, 2),
    (273, 350, 1, 9),
    (436, 520, 2, 9),
    (209, 235, 1, 3),
)  # x, y, columns, rows
# sockets on the front edge: y of the ends, kind; the plugs are pulled off towards the front
EDGE = {
    "j3": (73, 122),
    "j11": (126, 236),
    "fan1": (238, 248),
    "fan2": (250, 260),
    "j20": (262, 292),
    "p2": (295, 362),
    "p1": (388, 476),
    "usb2": (480, 504),
    "j36": (522, 547),
    "j42": (559, 657),
}
P5 = (495, 690)
STAMPS = (
    (148, 592, 1),
    (151, 608, 1),
    (162, 592, 0),
    (151, 661, 1),
    (388, 664, 1),
    (434, 687, 1),
)  # inspection stickers, in a printed ring or not
RINGS = ((137, 653),)
WORDS = ((262, 685, "SUN MICROSYSTEMS", 2.0, 0), (128, 641, "J2", 1.6, 0), (437, 497, "J40", 1.5, 0), (560, 119, "J3", 1.8, 0), (557, 180, "J11", 1.8, 90), (556, 276, "J20", 1.8, 90), (552, 328, "J22", 1.8, 90), (552, 430, "J28", 1.8, 90),
         (552, 534, "J36", 1.8, 90), (550, 608, "J42", 1.8, 90), (500, 678, "J45", 1.8, 0), (360, 71, "CPU0 DIMM", 1.8, 0), (360, 474, "CPU1 DIMM", 1.8, 0), (346, 478, "PCI-E2", 1.6, 0), (346, 572, "PCI-E1", 1.6, 0),
         (284, 592, "PCI-E0", 1.6, 90), (270, 618, "PCI-X1", 1.6, 0), (270, 675, "PCI-X0", 1.6, 0))  # fmt: skip


def boxes():
    """Areas in pixels that larger parts cover; the drawing scatters no small parts there."""
    out = []

    def add(x, y, w, h):
        out.append((x - w / 2 - 1.5, y - h / 2 - 1.5, x + w / 2 + 1.5, y + h / 2 + 1.5))

    for x, y in SCREWS:
        add(x, y, 16, 16)
    for x, y, d, _, _ in CANS:
        add(x, y, d * K, d * K)
    for x, y, a, b, up, _ in COILS:
        add(x, y, *((b * K, a * K) if up else (a * K, b * K)))
    for x, y, _ in FETS:
        add(x, y, 15, 15)
    for q in (*CHIPS, *CRYSTALS, *SINKS):
        add(*q[:4])
    for x, y, a, _ in BGA.values():
        add(x, y, a, a)
    for a, b, y, _ in SLOTS:
        add((a + b) / 2, y, b - a + 4, 16)
    for y, _ in DIMMS:
        add(DIMM_X, y, 254, 14)
    for _, _, a, b in CPUS:
        add(360, (a + b) / 2, 154, b - a)
    add(*BATTERY, 36, 36)
    add(*NVRAM)
    add(*MEZZ)
    add(*FIELD)
    for x, y, a, b in HEADERS:
        add(x, y, a * 4.4, b * 4.4)
    for a, b in EDGE.values():
        add(570, (a + b) / 2, 30, b - a)
    for x, y, _ in STAMPS:
        add(x, y, 14, 14)
    for y0, y1 in ((136, 162), (174, 230), (241, 297), (308, 334), (348, 374), (386, 442)):
        add(107, (y0 + y1) / 2, 40, y1 - y0)
    add(120, 612, 50, 18)
    add(275, 609, 32, 10)
    add(*P5, 26, 12)
    add(360, 146, 150, 12)
    add(360, 402, 150, 8)
    return out


def small():
    """Chip capacitors, resistors and the like, in short rows: (x, y, wide, high, colour) in pixels. Where they lie thickly follows
    the photo, the single places are drawn by lot, always the same way."""
    rng, taken, out = random.Random("chicago"), boxes(), []
    kinds = (
        (2.8, 1.5, "tan"),
        (2.8, 1.5, "chip"),
        (3.4, 2.0, "tan"),
        (2.8, 1.5, "tan"),
        (5.0, 2.8, "chip"),
        (3.6, 3.4, "chip"),
    )
    fields = ((100, 72, 235, 300, 1.0), (235, 142, 282, 300, 1.0), (100, 300, 180, 480, 1.0), (180, 372, 300, 480, 0.8), (438, 142, 560, 400, 1.0), (488, 70, 520, 140, 1.0), (488, 400, 562, 480, 1.0),
              (100, 480, 560, 700, 0.8), (110, 575, 160, 640, 1.0))  # fmt: skip
    for x0, y0, x1, y1, thick in fields:
        for _ in range(int((x1 - x0) * (y1 - y0) * thick / 26)):
            a, b, c = kinds[min(5, int(rng.triangular(0, 6, 0.6)))]
            if rng.random() < 0.5:
                a, b = b, a
            x, y, along = rng.uniform(x0, x1), rng.uniform(y0, y1), rng.random() < 0.5
            for i in range(rng.choice((1, 2, 3, 4, 6, 8))):
                p = (x + i * (a + 1.1), y) if along else (x, y + i * (b + 1.1))
                q = (p[0] - a / 2 - 0.4, p[1] - b / 2 - 0.4, p[0] + a / 2 + 0.4, p[1] + b / 2 + 0.4)
                if (
                    q[0] < 99
                    or q[2] > 576
                    or q[1] < 69
                    or q[3] > 698
                    or any(q[0] < t[2] and q[2] > t[0] and q[1] < t[3] and q[3] > t[1] for t in taken)
                ):
                    break
                taken.append(q)
                out.append((*p, a, b, c))
    return out
