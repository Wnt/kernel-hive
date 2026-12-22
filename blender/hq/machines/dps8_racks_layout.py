"""Measures of the DPS 8/70M cabinets and the outlines of their lettering. Pure Python: used by the artwork and by the model.

Cabinet frame in millimetres: x to the viewer's right from the slit between the two front doors, y from the face of the front
doors (0) to that of the rear doors (D), z up from the floor. How each figure was found: dps8_racks.sources.md.
"""

import math

H, D, END = 1854.0, 826.0, 33.0  # height, depth over the closed doors, end panel: Site Preparation Manual DU34-00
PITCH = 1030 - 2 * END  # a cabinet is 1030 wide with both its end panels; bolted together they lose the ones between
K = H / 1867  # the photos were solved with the height taken as 1867: every measure taken from them is multiplied by this
HALF = PITCH / 2
DOOR = (2.0, 478.0, 134.0, 1807.0, 50.0)  # inner edge, outer edge, bottom, top, depth
TRIM = 12.0  # white trim and end panels lie this far behind the door faces
FOOT = 87.0  # lower edge of the end panels
PLATE = (7.0, 473.7)  # strips and blue panel, measured from the slit
WIDE = 470 / 463  # what sits on a right-hand plate was measured with the plate taken as 463 wide, not 470
STRIP = (1471.7, 1557.1)
BLUE = (827.2, 1440.9)
STEP = 18.92  # of the louvres
LOUV = [(-428.0, -179.7), (46.7, 295.9)]  # left and right door
LOUV_TOP, LOUV_N = 611.7, 24
VENTS = [(121.7, 365.0), (461.0, 704.3)]  # end panel, along y
VENT_TOP, VENT_N = 1561.1, 71
GRILLE = (-413.0, 413.0, 163.0, 710.0, 26)
HANDLE = (-58.6, -38.7)
HANDLES = [(1693.1, 1776.5), (197.6, 281.0)]
CASTOR, PAD = (406.0, 106.0), (463.0, 72.0)  # x either side; y of a castor's fork and of a pad, behind the door faces
CABINETS = (("iom", -PITCH, "IOM", "0"), ("mmu", 0.0, "MMU", "0"), ("cpu", PITCH, "CPU", "B"))

# operator strip and blue panel, from the plate's left and top edge, in the millimetres of the photo solution: times K on the model
LAMPS = [202.5, 223, 243, 264, 285, 326, 362, 382]
LAMP_Y = 24.5
LINES = (10.0, 31.5)  # the two white rules
GAP = (349.0, 390.0)  # break in the lower rule over POWER
STOP = (308.0, 341.0, 43.5, 68.0)
KEYS = (349.0, 413.0, 43.5, 68.0)
CAPS = ((311.5, 337.5, "dr_orange"), (352, 370.5, "dr_orange"), (372, 390.5, "dr_cap"), (392, 410.5, "dr_cap"))

# --- outlines -----------------------------------------------------------------


def arc(cx, cy, rx, ry, a, b, n=8, sq=2.0):
    """From angle a to b in degrees, y down, clockwise on the page when b > a. sq > 2 squares the curve."""
    out = []
    for i in range(n + 1):
        t = math.radians(a + (b - a) * i / n)
        c, s = math.cos(t), math.sin(t)
        out.append((cx + rx * math.copysign(abs(c) ** (2 / sq), c), cy + ry * math.copysign(abs(s) ** (2 / sq), s)))
    return out


def rr(x0, y0, x1, y1, tl=0.0, tr=0.0, br=0.0, bl=0.0, n=7, sq=2.25):
    out = []
    for r, cx, cy, a in ((tl, x0 + tl, y0 + tl, 180), (tr, x1 - tr, y0 + tr, 270), (br, x1 - br, y1 - br, 0), (bl, x0 + bl, y1 - bl, 90)):
        out += arc(cx, cy, r, r, a, a + 90, n, sq) if r else [(cx, cy)]
    return out


def dps8():
    """[(outline, holes)] on the blue panel, in mm before K, traced from front-01 and front-02 squared up."""
    t, b = 24.0, 99.3
    d = (rr(22.5, t, 121.7, b, 0, 27, 27, 0), [rr(45, 42.3, 101, 81.6, 0, 11, 11, 0)])
    p = ([(128.3, t), *arc(195, t + 24, 24, 24, 270, 360, 7, 2.25), *arc(195, 82.6 - 24, 24, 24, 0, 90, 7, 2.25), (151, 82.6), (151, b), (128.3, b)],
         [rr(151, 43, 197.5, 65, 0, 9, 9, 0)])  # fmt: skip
    s = [(315.5, 50.5), (294, 50.5), *arc(288, 48.6, 6, 5.8, 0, -90, 4), *arc(253.5, 49.4, 6.7, 6.6, 270, 90, 8), *arc(297, 76, 20.3, 20, 270, 360, 7, 2.2),
         *arc(297, 79.3, 20.3, 20, 0, 90, 7, 2.2), *arc(246, 79.3, 20.6, 20, 90, 180, 7, 2.2), (225.4, 76.6), (247, 76.6),
         *arc(252, 77.5, 5, 4.6, 180, 90, 4), *arc(290, 76.8, 5.6, 5.3, 90, -90, 8), *arc(246, 51.2, 20.6, 20.3, 90, 180, 7, 2.2),
         *arc(246, t + 20, 20.6, 20, 180, 270, 7, 2.2), *arc(296, t + 19, 19.5, 19, 270, 360, 7, 2.2)]  # fmt: skip
    m = 397.0
    half = [*arc(m + 21.5, t + 20, 21, 20, 270, 360, 7, 2.2), *arc(m + 26, 50, 16.5, 12.4, 0, 62, 4), *arc(m + 25, 74.8, 18.4, 13, -62, 0, 4),
            *arc(m + 22, b - 20, 21.4, 20, 0, 90, 7, 2.2)]  # fmt: skip
    e = [*half, *[(2 * m - x, y) for x, y in reversed(half)]]
    return [d, p, (s, []), (e, [rr(m - 23.2, 41.6, m + 23.2, 55.6, 7, 7, 7, 7, 4), rr(m - 23.2, 70.2, m + 23.2, 85, 7.4, 7.4, 7.4, 7.4, 4)])]


CAP = 75.3  # the letters below: height; the same face as DPS 8, at 0.3 on the strips


def shift(glyph, dx, dy=0.0, k=1.0):
    o, holes = glyph
    f = [[(x * k + dx, y * k + dy) for x, y in c] for c in (o, *holes)]
    return f[0], f[1:]


def letter(c):
    """(glyph, width) at the size of DPS 8."""
    h = CAP
    if c == "P":
        return shift(dps8()[1], -128.3, -24), 90.7
    if c == "I":
        return ([(0, 0), (22, 0), (22, h), (0, h)], []), 22
    if c == "O":
        return (rr(0, 0, 96, h, 27, 27, 27, 27, 6), [rr(21, 18.3, 75, 57, 10, 10, 10, 10, 4)]), 96
    if c == "0":
        return (rr(0, 0, 76, h, 25, 25, 25, 25, 6), [rr(21, 17, 55, 58.3, 9, 9, 9, 9, 4)]), 76
    if c == "U":
        return ([(0, 0), (22, 0), *arc(32, 47, 10, 10, 180, 90, 4), *arc(60, 47, 10, 10, 90, 0, 4), (70, 0), (92, 0),
                 *arc(65, h - 27, 27, 27, 0, 90, 6, 2.25), *arc(27, h - 27, 27, 27, 90, 180, 6, 2.25)], []), 92  # fmt: skip
    if c == "C":
        return ([*arc(27, 27, 27, 27, 180, 270, 6, 2.25), *arc(63, 25, 26, 25, 270, 360, 6, 2.25), (89, 28), (67, 28), *arc(58, 27, 9, 8.7, 0, -90, 4),
                 *arc(31, 27.3, 10, 9, 270, 180, 4), *arc(31, 48, 10, 9, 180, 90, 4), *arc(58, 48.3, 9, 8.7, 90, 0, 4), (67, 47.3), (89, 47.3),
                 *arc(63, h - 25, 26, 25, 0, 90, 6, 2.25), *arc(27, h - 27, 27, 27, 90, 180, 6, 2.25)], []), 89  # fmt: skip
    if c == "M":
        return ([(0, 0), (34, 0), (60, 47), (86, 0), (120, 0), (120, h), (99, h), (99, 21), (69.5, h), (50.5, h), (21, 21), (21, h), (0, h)], []), 120
    if c == "B":
        return ([(0, 0), *arc(62, 18.5, 18, 18.5, 270, 360, 5, 2.2), *arc(64, 24, 16, 13, 0, 68, 4), *arc(63, 54, 20, 18, -62, 0, 4),
                 *arc(63, h - 20, 20, 20, 0, 90, 5, 2.2), (0, h)], [rr(21, 16, 60, 29.5, 0, 6, 6, 0, 4), rr(21, 45, 62, 59.5, 0, 7, 7, 0, 4)]), 83  # fmt: skip
    raise ValueError(c)


def word_start(word):
    """Where IOM, MMU or CPU begins, from the left edge of the left-hand plate."""
    return 392 - sum(letter(c)[1] * 0.3 for c in word) - 1.8 * (len(word) - 1)


# --- panels inside the left doors ----------------------------------------------
# Drawn in the pixels of the manual's figures. t: text (x, y, words, height, anchor); s: toggle switches; b: boxes;
# k: round push buttons; o: lamps; w: thumbwheels (x0, y0, x1, y1, digit); c: coaxial sockets; bar: white title bars.
SIZES = ("32 K", "64 K", "128 K", "256 K", "512 K", "1 M", "2 M", "4 M")


def cpu_panel():
    rows = (200, 285, 368, 456)
    p = {"frame": (70, 45, 1055, 1115), "size": (328.0, 356.0), "b": [(88, 119, 1035, 500), (88, 516, 812, 744), (825, 516, 1036, 742), (87, 760, 1036, 920),
         (87, 938, 380, 1102), (397, 937, 540, 1100), (556, 936, 707, 1100), (724, 935, 867, 1098), (883, 935, 1036, 1098), (142, 627, 474, 711)],
         "bar": [(88, 62, 1035, 103)], "w": [(149 + 81 * i, 634, 220 + 81 * i, 705, "3") for i in range(4)],
         "s": [(x, y) for y in rows for x in (232, 326, 422, 613, 848, 949)] + [(871, 645)] + [(354 + 66.4 * i, 869) for i in range(9)]
         + [(187, 1040), (256, 1040), (324, 1040), (502, 1040), (673, 1040)], "k": [(795, 1036), (956, 1036)], "o": [(987, 645)], "c": []}  # fmt: skip
    t = [(103, 82, "CONFIGURATION", 17, "l", 1), (110, 139, "PORTS", 13, "l"), (327, 139, "ASSIGNMENT", 13, "m"), (619, 137, "INTERLACE", 13, "m"), (901, 133, "ENABLE", 13, "m"),
         (850, 160, "PORT", 12, "m"), (949, 160, "INIT", 12, "m"), (104, 541, "STORE SIZE", 13, "l"), (305, 577, "PORTS", 12, "m"), (584, 536, "POSITION", 13, "m"),
         (739, 536, "SIZE", 13, "m"), (933, 534, "PROCESSOR", 13, "m"), (872, 600, "TEST", 13, "m"), (875, 688, "NORMAL", 12, "m"), (985, 600, "BUSY", 13, "m"),
         (110, 785, "PROCESSOR FAULT BASE ADDRESS", 13, "l"), (108, 959, "PROCESSOR NUMBER", 13, "l"), (469, 959, "MODE", 13, "m"), (634, 958, "ALARM", 13, "m"),
         (797, 956, "INIT CLEAR", 13, "m"), (957, 955, "EXECUTE", 13, "m"), (418, 1025, "GCOS", 12, "l"), (418, 1048, "VMS", 12, "l"), (572, 1021, "ENABLE", 12, "l"),
         (572, 1050, "DISABLE", 12, "l"), (310, 858, "1", 12, "m"), (310, 882, "0", 12, "m"), (144, 1025, "1", 12, "m"), (144, 1049, "0", 12, "m")]  # fmt: skip
    for i, (y, c) in enumerate(zip(rows, "ABCD", strict=True)):
        t += [(112, y + 6, c, 13, "l"), (138, y - 6, "1", 12, "m"), (138, y + 18, "0", 12, "m"), (573, y - 26, "2 WORD", 12, "r"), (555, y - 4, "OFF", 12, "r"), (573, y + 18, "4 WORD", 12, "r"),
              (744, y - 12, "ON", 12, "l"), (744, y + 10, "OFF", 12, "l"), (184 + 81.5 * i, 608, c, 13, "m")]  # fmt: skip
    t += [(x, 170, c, 12, "m") for x, c in ((232, "0"), (322, "1"), (424, "2"))]
    t += [(586, 571 + 21.6 * i, str(i), 11, "m") for i in range(8)] + [(753, 571 + 22.4 * i, s, 11, "r") for i, s in enumerate(SIZES)]
    t += [(352 + 66.4 * i, 835, str(i + 6), 12, "m") for i in range(9)]
    for x, s in ((210, "2"), (280, "1"), (352, "0")):
        t += [(x, 1010, "2", 12, "m"), (x + 10, 1002, s, 8, "m")]
    return p | {"t": t, "l": [(320, 809, 515, 809), (533, 809, 710, 809), (732, 809, 918, 809)]}


def iom_panel():
    p = {"frame": (558, 597, 840, 1100), "size": (328.0, 585.0), "b": [(572, 619, 831, 730), (572, 740, 699, 824), (703.5, 782.5, 763, 823.5),
         (570, 832, 831, 942), (569, 975, 654, 1027), (658, 975, 778, 1027), (782, 975, 831, 1027), (569, 1036, 654, 1088), (658, 1036, 778, 1088), (782, 1036, 831, 1088),
         (586, 778, 651, 806)], "bar": [(572, 603, 831, 616), (572, 954, 831, 967)], "w": [(588 + 16 * i, 780, 601 + 16 * i, 804, "3") for i in range(4)],
         "s": [(x, y) for y in (647, 671, 693, 716) for x in (613, 636, 659, 713, 758, 782)] + [(735, 762), (777, 762), (741, 804)]
         + [(626 + 15.5 * i, y) for y, n in ((869, 6), (898, 6), (924, 7)) for i in range(n)] + [(779, 924), (795, 924), (611, 1005), (610, 1066), (625, 1066), (640, 1066), (733, 1065)]
         + [(686 + 15.4 * i, 1005) for i in range(6)], "poly": [(704.5, 739), (831.5, 739), (831.5, 823.5), (768, 823.5), (768, 775.5), (704.5, 775.5)], "k": [(798, 804), (805, 1003), (805, 1064)], "o": [(803, 762)], "c": [], "l": []}  # fmt: skip
    t = [(579, 609.5, "IOM CONFIGURATION", 5.4, "l", 1), (579, 960.5, "BOOTLOAD", 5.4, "l", 1), (580, 625, "PORTS", 4, "l"), (636, 628, "ASSIGNMENT", 3.4, "m"), (704, 628, "INTERLACE", 3.4, "m"),
         (770, 628, "ENABLE", 3.4, "m"), (758, 636, "PORT", 3.2, "m"), (782, 636, "INIT", 3.2, "m"), (579, 745, "STORE SIZE", 4, "l"), (619, 757, "PORTS", 3.4, "m"), (665, 757, "POSITION", 3, "m"),
         (690, 757, "SIZE", 3, "m"), (712, 745, "IOM", 4, "l"), (713, 759, "TEST", 3, "l"), (707, 766, "NORMAL", 3, "l"), (757, 759, "PROGRAM", 3, "m"), (757, 766, "MANUAL", 3, "m"),
         (803, 754, "BUSY", 3.2, "m"), (799, 783, "INITIALIZE", 3.2, "m"), (713, 789, "ALARM", 4, "l"), (708, 800, "DISABLE", 3, "l"), (708, 807, "ENABLE", 3, "l"), (578, 838, "BASE ADDRESS", 4, "l"),
         (578, 981, "BOOT SOURCE", 4, "l"), (573, 1002, "CARD-TAB", 3, "l"), (573, 1008, "TAPE-DISK", 3, "l"), (666, 981, "CHANNEL SELECT", 4, "l"), (806, 981, "SYSTEM INIT", 3.8, "m"),
         (574, 1042, "SCU PORT NUMBER", 4, "l"), (666, 1042, "OPERATING MODE", 4, "l"), (806, 1042, "BOOTLOAD", 3.8, "m"), (720, 1058, "PAGED", 3, "r"), (720, 1065, "EXTENDED", 3, "r"),
         (720, 1072, "STANDARD", 3, "r"), (787.5, 911, "IOM NUMBER", 3, "m")]  # fmt: skip
    t += [(x, 636.5, c, 3, "m") for x, c in ((613, "0"), (636, "1"), (659, "2"))]
    for x, y in ((616, 869), (616, 898), (616, 924), (596.5, 1066)):
        t += [(x, y - 4, "1", 3, "m"), (x, y + 4, "0", 3, "m")]
    for y, c in ((647, "A"), (671, "B"), (693, "C"), (716, "D")):
        t += [(583, y, c, 3.6, "l"), (594, y - 4, "1", 3, "l"), (594, y + 4, "0", 3, "l"), (704, y - 6, "2 WORD", 3, "r"), (704, y, "OFF", 3, "r"), (704, y + 6, "4 WORD", 3, "r"),
              (738, y - 3, "ON", 3, "l"), (738, y + 4, "OFF", 3, "l")]  # fmt: skip
    t += [(594.5 + 16 * i, 773, c, 3.4, "m") for i, c in enumerate("ABCD")]
    t += [(668, 764 + 7 * i, str(i), 2.8, "m") for i in range(8)] + [(696, 764 + 7 * i, s, 2.8, "r") for i, s in enumerate(SIZES)]
    t += [(626 + 15.5 * i, y - 13, str(q + i), 3, "m") for y, q, n in ((869, 6, 6), (898, 12, 6), (924, 12, 6)) for i in range(n)]
    t += [(717 + 13.4 * i, y - 13, str(18 + i), 3, "m") for y, n in ((898, 6), (924, 4)) for i in range(n)]  # more numbers than switches, as drawn
    t += [(579, y, s, 3, "l") for y, s in ((862, "FAULT"), (868, "INTERRUPT"), (874, "BASE"), (895, "IOM"), (901, "BASE"), (921, "INTERRUPT"), (927, "BASE"))]
    t += [(686 + 15.4 * i, 992, str(i), 3.2, "m") for i in range(6)]
    return p | {"t": t}


def scu_panel():
    p = {"frame": (278, 560, 545, 1063), "size": (248.0, 467.2), "b": [(287, 592, 413, 656), (425, 591, 473, 655), (485, 590, 533, 655), (287, 667, 445, 727), (457, 666, 534, 796),
         (288, 738, 445, 797), (288, 809, 402, 940), (413, 808, 479, 939), (490, 807, 535, 938), (289, 987, 361, 1053), (373, 986, 535, 1052)],
         "bar": [(287, 570, 535, 585), (287, 962, 535, 979)], "w": [(465, 709, 489, 747, "7"), (307, 873, 335, 909, "0"), (355, 873, 383, 909, "4")],
         "s": [(310 + 13.6 * i, 627) for i in range(8)] + [(458, 627), (518, 627)] + [(309 + 14 * i, 704) for i in range(7)] + [(311, 772)] + [(339 + 13.7 * i, 772) for i in range(7)]
         + [(429 + 14 * i, 846) for i in range(4)] + [(444, 896), (471, 896), (521, 870)], "k": [(315, 1026), (503, 1025)],
         "o": [(345, 1026), (390, 1025), (405, 1025), (421, 1025), (437, 1025), (465, 1025)], "c": [], "l": []}  # fmt: skip
    t = [(297, 577.5, "SCU CONFIGURATION", 6, "l", 1), (297, 970.5, "SCU MAINTENANCE", 6, "l", 1), (295, 599, "PORT ENABLE", 4.4, "l"), (433, 598, "ALARM", 4.4, "l"), (493, 597, "PANEL", 4.4, "l"),
         (291, 622, "ON", 3.4, "l"), (291, 630, "OFF", 3.4, "l"), (428, 622, "ENABLE", 3.2, "l"), (428, 629, "DISABLE", 3.2, "l"), (490, 622, "TEST", 3.2, "l"), (488, 629, "NORMAL", 3.2, "l"),
         (295, 674, "CYCLIC PRIORITY", 4.4, "l"), (291, 699, "ON", 3.4, "l"), (291, 707, "OFF", 3.4, "l"), (461, 673, "LWR STORE SIZE", 4, "l"), (501, 700, "POS", 3.2, "m"), (522, 700, "SIZE", 3.2, "m"),
         (296, 745, "NON-EXISTENT ADDRESS", 4.4, "l"), (291, 768, "ON", 3.4, "l"), (291, 776, "OFF", 3.4, "l"), (325, 768, "1", 3.4, "m"), (325, 776, "0", 3.4, "m"), (296, 815, "MASK/PORT ASSIGNMENT", 4.2, "l"),
         (321, 916, "MASK A", 3.6, "m"), (369, 916, "MASK B", 3.6, "m"), (421, 814, "STORE", 4.4, "l"), (498, 814, "MODE", 4.4, "l"), (414.5, 834, "ON", 2.8, "l"), (414.5, 839.5, "LINE", 2.8, "l"), (414.5, 849, "OFF", 2.8, "l"), (414.5, 854.5, "LINE", 2.8, "l"),
         (446, 884, "INTERLACE  LWR STORE", 3, "m"), (492, 857, "PROGRAM", 3, "l"), (492, 880, "MANUAL", 3, "l"), (297, 993, "INITIALIZE", 4.4, "l"), (382, 993, "STATUS", 4.4, "l")]  # fmt: skip
    t += [(310 + 13.6 * i, 615, str(i), 3.2, "m") for i in range(8)] + [(309 + 14 * i, 692, f"{i}/{i + 1}", 3, "m") for i in range(7)]
    t += [(339 + 13.7 * i, 759, str(i + 2), 3.2, "m") for i in range(7)] + [(429 + 14 * i, 832, s, 3.2, "m") for i, s in enumerate(("A", "A1", "B", "B1"))]
    t += [(501, 709 + 6.2 * i, str(i), 3, "m") for i in range(8)] + [(529, 709 + 6.2 * i, s, 3, "r") for i, s in enumerate(SIZES)]
    t += [(x, 1015, s, 3, "m") for x, s in ((390, "ADD"), (405, "I/O"), (421, "BUSY"), (437, "MARG"), (465, "STEP"))]
    return p | {"t": t}


def syndrome_panel():
    p = {"frame": (638, 335, 988, 695), "size": (248.0, 255.0), "b": [(650, 347, 977, 683)], "bar": [], "w": [],
         "s": [(690, 519), (732, 519), (775, 519), (818, 519), (886, 518), (934, 518)], "k": [(863, 456), (934, 456)],
         "o": [(x, 391) for x in (691, 719, 748, 775, 804, 830, 859, 887)] + [(x, 455) for x in (691, 720, 749, 776, 804)],
         "c": [(x, y) for y in (578, 639) for x in (689, 772, 855, 934)],
         "l": [(691, 369, 757, 369), (815, 369, 887, 369), (817, 381, 817, 403), (735, 445, 735, 467), (762, 445, 762, 467), (691, 485, 715, 485), (795, 485, 818, 485),
               (691, 537, 731, 537), (780, 537, 818, 537), (689, 550, 788, 550), (838, 550, 936, 550), (689, 611, 783, 611), (834, 611, 936, 611)]}  # fmt: skip
    t = [(787, 368, "SYNDROME", 6, "m"), (706, 432, "BD SEL", 6, "m"), (749, 434, "SECT", 5.4, "m"), (749, 443, "SEL", 5.4, "m"), (863, 415, "MEMORY", 6, "m"), (863, 426, "CLEAR", 6, "m"),
         (934, 415, "SYNDROME", 6, "m"), (934, 426, "RESET", 6, "m"), (755, 480, "REFR OSC SEL", 6, "m"), (755, 491, "EXTERNAL", 6, "m"), (755, 538, "NORMAL", 6, "m"), (813, 550, "EXT REF", 6, "m"),
         (808, 611, "OUTPUT", 6, "m")]  # fmt: skip
    t += [(x, 380, str(i + 1), 6, "m") for i, x in enumerate((691, 719, 748, 775, 804, 830, 859, 887))]
    t += [(x, 443, s, 6, "m") for x, s in ((691, "1"), (720, "0"), (776, "1"), (804, "0"))]
    t += [(x, 503, s, 6, "m") for x, s in ((690, "0"), (732, "1"), (775, "2"), (818, "3"), (886, "2"), (934, "1"))]
    t += [(x, y, str(i), 6, "m") for y in (600, 661) for i, x in enumerate((689, 772, 855, 934))]
    return p | {"t": t}


PANELS = {"cpu": cpu_panel, "iom": iom_panel, "scu": scu_panel, "syn": syndrome_panel}
