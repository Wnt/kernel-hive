"""Where everything inside the Onyx rack sits: slots, and the parts of six boards. No Blender, no Pillow: artwork and model
both read these tables, so a part always stands on its own printed pads.

Each board is listed in the pixels of ONE photo; its four corners give the map to millimetres (9U card, 367 x 400 mm).
a runs from the ejector edge to the connectors, h upwards, both from the lower corner at the ejectors.
Photos and what is an estimate: onyx.sources.md, "Inside".
"""

W, H = 400.0, 367.0
PITCH = 20.32  # one VME slot; an Ebus board takes two, and cages 1 and 2 use them in turn from both sides
MID = (647.0, 651.0)  # depth of the midplane
BOARD_Z = 768.0
REAR_EDGE, FRONT_EDGE = 1063.0, 195.0  # depth of the ejector edge of a board in cage 2 and in cage 1
SEGMENTS = ((15, 112), (135, 235), (257, 355))  # h of the three connectors of a slot, from the photo of the GE12
POWER_X = (-26.0, -63.0, -136.0, -171.0)  # system controller, 512T, 303, 303 in cage 1


def slot_x(n):
    """Slots 1 to 21, counted from the viewer's right at the front and from the left at the rear."""
    return 203.2 - PITCH * (n - 1)


def solve(m, v):
    """Gauss elimination for the eight numbers of a homography."""
    n = len(v)
    m = [[*row, b] for row, b in zip(m, v)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(m[r][i]))
        m[i], m[p] = m[p], m[i]
        for r in range(n):
            if r != i:
                f = m[r][i] / m[i][i]
                m[r] = [x - f * y for x, y in zip(m[r], m[i])]
    return [m[i][n] / m[i][i] for i in range(n)]


class Board:
    def __init__(self, name, corners, a0=0.0, a1=W):
        """corners: pixels of (a0, top), (a1, top), (a1, bottom), (a0, bottom)."""
        self.name, self.w, self.h = name, W, H
        rows, rhs = [], []
        for (x, y), (a, h) in zip(corners, ((a0, H), (a1, H), (a1, 0), (a0, 0))):
            rows += [[x, y, 1, 0, 0, 0, -a * x, -a * y], [0, 0, 0, x, y, 1, -h * x, -h * y]]
            rhs += [a, h]
        self.k = solve(rows, rhs)
        self.parts, self.cans, self.prints = [], [], []

    def mm(self, x, y):
        k = self.k
        q = k[6] * x + k[7] * y + 1
        return (k[0] * x + k[1] * y + k[2]) / q, (k[3] * x + k[4] * y + k[5]) / q

    def box(self, x0, y0, x1, y1):
        """Middle and size in mm of a rectangle in the photo."""
        q = [self.mm(x, y) for x, y in ((x0, y0), (x1, y0), (x0, y1), (x1, y1))]
        mean = lambda i, j, n: (q[i][n] + q[j][n]) / 2  # noqa: E731  the photos are oblique: opposite sides are averaged
        turned = abs(q[0][0] - q[1][0]) < abs(q[0][0] - q[2][0])  # photo lying on its side
        s, t = ((0, 1), (2, 3)) if turned else ((0, 2), (1, 3))
        u, v = ((0, 2), (1, 3)) if turned else ((0, 1), (2, 3))
        a, c, b, d = mean(*s, 0), mean(*t, 0), mean(*u, 1), mean(*v, 1)
        lo, hi = max(0.5, min(b, d)), min(H - 0.5, max(b, d))
        return (a + c) / 2, (lo + hi) / 2, abs(a - c), hi - lo

    def put(self, kind, boxes, up, z=0.0):
        self.parts += [(kind, *self.box(*q), up, z) for q in boxes]

    def mm_put(self, kind, spots, w, d, up, z=0.0):
        """Small parts placed straight in millimetres, from the oblique photos of the rack's own boards."""
        self.parts += [(kind, a, h, w, d, up, z) for a, h in spots]

    def flat(self, kind, boxes):
        """Only printed: chips a millimetre high and empty places."""
        self.prints += [(kind, *self.box(*q)) for q in boxes]

    def can(self, spots, dia, up, col="canwhite", z=0.0):
        self.cans += [(*self.mm(*q), dia, up, col, z) for q in spots]


def grid(xs, ys, w, h):
    return [(x - w / 2, y - h / 2, x + w / 2, y + h / 2) for y in ys for x in xs]


def ge12():
    b = Board("ge12", ((68, 38), (852, 38), (852, 740), (68, 742)), 10, 392)
    b.put("sinkd", [(538, 105, 705, 262), (118, 313, 282, 468), (330, 330, 492, 485), (548, 555, 705, 712)], 10)
    b.put("sinkb", [(702, 270, 800, 350), (666, 366, 766, 448), (702, 462, 800, 540)], 9)
    b.flat("bare", [(160, 133, 255, 228), (368, 133, 465, 222), (166, 575, 262, 670), (374, 575, 470, 670)])
    b.flat(
        "empty",
        grid((122, 178, 230, 330, 385, 440), (92, 537), 42, 36)
        + grid((122, 330), (142, 188, 240, 592, 638, 690), 38, 38),
    )
    b.flat(
        "so",
        grid((722, 768), (570, 600, 632, 662), 38, 24)
        + grid((718, 756, 803), (198, 234), 36, 12)
        + grid((625, 648, 680), (300, 325, 350), 20, 20),
    )
    b.flat(
        "chip",
        grid((155, 205, 340, 390, 440), (292,), 40, 34)
        + grid((575, 623), (90,), 14, 34)
        + grid((540, 580, 625, 660), (535,), 30, 28),
    )
    b.can([(688, 76), (775, 78), (715, 148), (786, 147), (411, 276), (477, 308), (531, 283), (671, 278), (291, 337), (294, 438), (394, 500), (535, 498),
           (580, 434), (791, 372), (811, 473), (811, 501), (716, 697), (786, 696)], 9.5, 9)  # fmt: skip
    b.bar = 504
    return b


def rm6():
    b = Board("rm6", ((62, 22), (888, 40), (892, 748), (66, 752)), 10, 392)
    b.put(
        "sinkp",
        [
            (x, y0, x + 64, y1)
            for y0, y1 in ((90, 172), (262, 345), (440, 518), (605, 690))
            for x in (122, 198, 276, 353, 430)
        ],
        9,
    )
    b.put("sinkp", [(540, 88, 630, 162), (540, 258, 630, 332), (535, 442, 618, 524), (537, 602, 630, 676)], 9)
    b.put(
        "sinkb",
        [
            (638, a, 724, c)
            for a, c in ((58, 124), (133, 198), (207, 270), (278, 342), (446, 505), (515, 575), (588, 648), (660, 720))
        ],
        9,
    )
    b.put("sinkb", [(537, 358, 636, 438), (668, 350, 768, 430)], 10)
    b.flat("chip", grid((158, 230, 316, 390, 475), (69, 197, 240, 371, 412, 540, 580, 706), 58, 34))
    rows = (77, 112, 150, 187, 224, 259, 297, 332, 457, 493, 530, 565, 603, 636, 673, 706)
    b.flat("so", grid((745,), rows, 22, 14) + grid((840,), rows[1::2], 20, 16))
    b.can([(x, y) for x in (270, 430) for y in (69, 197, 240, 371, 414, 541, 586, 710)] + [(97, 69), (97, 453), (99, 711), (542, 67), (542, 195), (542, 220), (538, 565),
          (538, 588), (538, 710)] + [(x, y) for x in (775, 801) for y in rows] + [(825, 142), (847, 142), (847, 187), (823, 214), (847, 209), (833, 265), (821, 404), (822, 461), (821, 578)], 8.5, 9)  # fmt: skip
    b.bar = 520
    return b


def dg4():
    b = Board("dg4", ((146, 76), (970, 74), (974, 806), (164, 812)), 10, 392)
    b.put("sinkp", [(206, 116, 297, 178), (210, 206, 294, 266), (210, 296, 298, 357), (216, 382, 300, 443), (190, 575, 256, 655), (272, 575, 340, 655), (196, 660, 256, 716),
          (275, 660, 342, 716), (360, 660, 420, 716)], 9)  # fmt: skip
    b.flat(
        "chip",
        grid((325,), (130, 230, 330, 432), 40, 30)
        + grid((388,), (128, 230, 330, 430), 40, 38)
        + [(645, 460, 706, 520)],
    )
    b.flat("empty", grid((325, 388), (180, 278, 382, 482), 40, 38))
    b.flat("bare", grid((466, 547, 666, 747, 824, 902), (607,), 66, 64))
    b.flat("empty", grid((470, 550, 668, 748, 826, 902), (682,), 60, 62))
    b.flat(
        "so",
        grid((447, 480, 512), range(120, 436, 21), 25, 15)
        + grid((556,), range(120, 340, 21), 25, 15)
        + grid((440,), (462, 484, 506, 528), 26, 15)
        + grid((352, 376, 400), (524, 560), 17, 30),
    )
    b.flat("tant", grid((905, 935), range(125, 200, 24), 18, 12) + grid((915,), (300, 330, 360), 14, 12))
    b.flat(
        "so",
        grid((743, 773, 803, 848, 878, 905), (460, 503), 16, 28)
        + grid((765, 792, 820), (402,), 16, 24)
        + grid((637,), (360, 415), 22, 24)
        + grid((190,), (244, 330), 18, 24),
    )
    b.flat("so", grid((460, 500, 545, 580, 650, 700, 750, 800, 850, 905), (735, 768), 30, 16))
    b.can([(187, 122), (187, 184), (184, 376), (184, 440), (428, 108), (430, 550), (424, 770), (867, 152), (869, 430), (869, 552), (939, 550)] + [(x, 210) for x in (867, 893, 921)] +
          [(x, y) for y in (303, 330, 357) for x in (869, 893, 916, 941)], 8, 9)  # fmt: skip
    b.bar = 612
    return b


def mc3():
    """The photo has the ejector edge at the top and the lower edge of the board at the left."""
    b = Board("mc3", ((612, 52), (608, 690), (25, 692), (22, 50)), 0, 398)
    b.put("fins", [(92, 57, 300, 156)], 26)
    b.put("steel", [(312, 165, 332, 588)], 3.4, 24)
    b.mm_put("red", [(130, 189), (15, 178), (15, 168), (22, 160), (46, 14), (56, 10), (46, 24)], 7, 6, 6)
    b.mm_put("copper", [(38, 12)], 5, 20, 5)
    b.mm_put("maroon", [(180, 200)], 22, 8, 7)
    b.mm_put("white", [(106, 206), (118, 206), (172, 206), (186, 206), (240, 204), (296, 204)], 9, 4, 8)
    b.mm_put("violet", [(183, 325), (324, 325), (183, 120), (324, 120), (183, 40), (324, 40)], 3, 50, 5)
    b.put(
        "pga",
        [(40, 590, 138, 680), (144, 590, 238, 680), (304, 594, 398, 680), (404, 586, 498, 678), (506, 584, 602, 676)],
        4.5,
    )
    for ys in ((173, 187, 201, 216), (270, 285, 301, 319), (371, 387, 404, 421), (482, 498, 515, 532)):
        for i, y in enumerate(ys):  # the first socket of each group stands free and shows its brown contacts
            b.put("simm" if i else "simm1", [(x0, y - 3, x1, y + 3) for x0, x1 in ((30, 268), (372, 604))], 27)
    b.flat(
        "so",
        [
            (x - 9, y - 14, x + 9, y + 14)
            for y in (245, 345, 445, 555)
            for x0 in (44, 385)
            for x in (x0 + 23.5 * i for i in range(10))
        ],
    )
    b.flat("so", grid((280, 294, 344, 356), range(200, 580, 26), 9, 16))
    b.can([(75, 102), (34, 146), (75, 141), (315, 96), (345, 98), (315, 143), (302, 172), (374, 143)], 12, 15)
    return b


def ip25():
    b = Board("ip25", ((45, 30), (700, 92), (655, 755), (55, 808)), 0, 398)
    b.put("fins", [(70, 112, 203, 243), (75, 306, 205, 437), (75, 500, 215, 745)], 27)
    b.put("alu", [(205, 60, 415, 213), (440, 75, 628, 222), (218, 628, 425, 798), (437, 608, 625, 750)], 27)
    b.put("bar", [(415, 95, 440, 760)], 9, 18)
    b.put("bar", [(215, 215, 612, 230), (258, 597, 612, 612)], 9, 9)
    b.put("lidded", [(322, 330, 390, 412), (440, 330, 500, 412), (322, 432, 390, 512), (440, 428, 500, 508)], 4)
    b.put("dip", [(228, 380, 318, 415), (228, 430, 318, 465), (492, 378, 570, 412), (494, 428, 570, 460)], 8)
    b.put("pga", [(628, 128, 680, 205), (622, 238, 675, 312), (606, 535, 655, 612), (603, 635, 652, 712)], 4.5)
    b.put("pgab", [(612, 368, 668, 462)], 4.5)
    b.put("red", [(x - 5, y - 5, x + 5, y + 5) for x, y in ((66, 256), (84, 254), (152, 250), (70, 292), (92, 294), (122, 297), (170, 294), (62, 442), (72, 480), (104, 462), (128, 482), (178, 463),
                  (78, 486), (62, 104), (165, 92), (182, 92), (76, 762), (165, 770), (178, 758), (52, 175), (50, 392))], 6)  # fmt: skip
    b.put("white", [(x - 6, y - 5, x + 6, y + 5) for x, y in ((90, 268), (108, 250), (132, 262), (100, 104), (152, 104), (130, 462), (78, 462), (190, 772), (56, 345), (56, 372), (56, 385))], 6)  # fmt: skip
    b.flat(
        "so",
        grid((345, 465), (243, 575), 74, 9)
        + grid((225,), (260, 578), 34, 34)
        + grid((570,), (270, 558), 28, 30)
        + grid((515, 545), (325, 355, 490), 26, 18)
        + grid((90, 130, 165), (52, 80), 20, 10),
    )
    b.can(
        [
            (275, 248),
            (275, 290),
            (278, 328),
            (277, 503),
            (275, 545),
            (278, 582),
            (527, 260),
            (527, 295),
            (530, 525),
            (130, 272),
            (165, 274),
        ],
        18,
        17,
    )
    b.can(
        [
            (115, 102),
            (175, 105),
            (95, 452),
            (119, 450),
            (142, 450),
            (165, 450),
            (142, 477),
            (165, 477),
            (88, 482),
            (112, 480),
            (187, 450),
            (187, 476),
        ],
        11,
        12,
        "canpurple",
    )
    b.flat("tant", grid((330, 372, 440, 500), (308, 522), 18, 12) + grid((600,), (262, 338, 350), 16, 12))
    return b


def io4():
    """Ejector edge at the top of the photo, the board's lower edge at the left. Three circuit boards in one slot pair: the I/O
    board itself, a SCSI mezzanine (z 18) and the VCAM (z 18) near the connectors."""
    b = Board("io4", ((985, 78), (1000, 1130), (20, 1135), (22, 58)), 0, 398)
    up = 18.0
    b.decks = [b.box(22, 60, 512, 800), b.box(15, 805, 1000, 1105)]
    b.put("pgag", [(232, 418, 393, 575)], 4.5, up)
    b.put("pgag", [(778, 675, 925, 800)], 4.5)
    b.put("pgab", [(625, 675, 765, 800)], 4.5)
    b.put("pgab", [(608, 893, 748, 1040)], 4.5, up)
    b.put("bar", [(22, 190, 55, 775), (470, 190, 512, 775)], 12, up)
    b.put("bar", [(56, 395, 469, 412), (75, 808, 940, 826)], 8, up)
    b.put("bar", [(514, 575, 920, 592)], 8)
    b.put("comb", [(794, 352, 962, 404), (794, 448, 962, 502)], 14)  # two black combs, the regulator lies between them
    b.put("adapt", [(159, 78, 450, 154)], 2, up + 12)  # small boards that carry the sockets of the cables
    b.put("adaptred", [(522, 81, 640, 170)], 2, 12)
    b.put("adapt", [(643, 81, 842, 170)], 2, 12)
    b.put("plug", [(95, 48, 160, 80), (196, 38, 332, 72), (340, 50, 440, 80)], 12, up + 3)
    b.put("plug", [(522, 62, 610, 92), (668, 62, 828, 94)], 12, 14)
    b.flat(
        "chip",
        [(143, 312, 222, 388), (262, 312, 332, 388), (380, 312, 450, 388), (662, 305, 735, 375), (412, 500, 460, 545)],
    )
    b.flat(
        "tant",
        grid((99, 140, 390, 432), (241,), 28, 26)
        + grid((68, 99, 146, 185, 225, 264, 304, 348, 388, 428), (282,), 26, 26),
    )
    b.flat(
        "so",
        grid((99, 140, 180, 220, 260, 300, 345, 395, 435), (165, 205), 20, 34)
        + grid((182, 220, 260, 300, 345), (243,), 20, 34)
        + grid((106, 145, 180, 210), (470,), 22, 54)
        + grid((104, 142, 184), (535, 610), 18, 60),
    )
    b.flat(
        "so",
        grid((560, 603, 645, 688, 732, 775, 818), (188, 238), 34, 22)
        + grid((680,), (460, 480, 500, 520, 540, 558), 74, 10)
        + grid((535, 578), (660, 735), 30, 34),
    )
    b.flat(
        "so",
        grid((870, 905, 940, 965), (912, 962), 26, 18)
        + grid((785, 830, 880, 930), (1030, 1068), 38, 28)
        + grid((445, 490, 510, 550, 575, 608), (1080,), 32, 22)
        + grid((525, 570), (990,), 34, 24)
        + grid((825, 905), (845,), 60, 20),
    )
    b.can([(420, 428), (218, 628), (420, 626), (135, 690), (118, 312), (350, 308)], 11, 11, z=up)
    b.can([(792, 525), (922, 535), (698, 616), (962, 745)], 17, 16)
    b.can([(112, 880), (145, 878), (112, 912), (145, 915), (238, 872), (270, 888), (238, 908), (270, 915), (404, 918), (404, 965), (404, 995), (404, 1028), (385, 1088), (460, 922), (568, 872), (584, 845),
           (62, 1062), (95, 1062), (128, 1066), (160, 1066), (45, 1090), (78, 1090), (110, 1092), (142, 1094), (212, 1030), (212, 1055), (792, 878), (928, 880), (968, 826), (974, 1065), (750, 1062), (728, 1084)], 11, 11, z=up)  # fmt: skip
    b.put(
        "red",
        [
            (x - 11, y - 12, x + 11, y + 12)
            for x, y in (
                (362, 928),
                (306, 995),
                (370, 995),
                (306, 1050),
                (370, 1050),
                (62, 982),
                (104, 996),
                (176, 980),
                (232, 996),
                (538, 875),
            )
        ],
        9,
        up,
    )
    b.put("copper", [(38, 885, 80, 915), (165, 878, 205, 918), (62, 1018, 90, 1044), (165, 1010, 195, 1040)], 10, up)
    b.put("to3", [(388, 850, 452, 930)], 7, up)
    b.put("to3", [(812, 392, 930, 462)], 12, 4)
    return b


def boards():
    return {b.name: b for b in (mc3(), ip25(), io4(), ge12(), rm6(), dg4())}


def sled_x(n):
    """Left edge of bay n = 0..7 of a SCSI box."""
    return -213.0 + n * 53.0


DRIVES = ((1, 0), (2, 0), (2, 1), (2, 6), (2, 7))  # (box, bay) of the five sleds in the photo
BOXES = {1: (550.0, 730.0), 2: (360.0, 540.0)}
SCSI_PLANE = 452.0  # depth of the SCSI backplane
