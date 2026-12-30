"""Pictures for units.py: service sheet, disk, backplane, graphics card, cooler, processor.

Drawn from PC Watch's 2005 photos of the machine; no part of a photo is used. Serial numbers,
bar code values and date codes are left out or made up of plain bars.
"""

import random

import art
import sun_mark
from machines.ultra20 import ports_art as pa
from machines.ultra20.art import brand

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

INK, SILK = (52, 48, 46), (214, 224, 214)
CJK = "/System/Library/Fonts/Hiragino Sans GB.ttc"  # only this drawing step needs it


class Sheet:
    """Drawing board whose units are the pixels of the photo it is measured from."""

    def __init__(self, w, h, k, bg, at=(0, 0)):
        self.k, self.at = k, at
        self.im = Image.new("RGB", (round(w * k), round(h * k)), bg)
        self.d = ImageDraw.Draw(self.im)

    def p(self, x, y):
        return (x - self.at[0]) * self.k, (y - self.at[1]) * self.k

    def box(self, x0, y0, x1, y1, fill=None, line=None, r=0.0, w=1.0):
        self.d.rounded_rectangle((*self.p(x0, y0), *self.p(x1, y1)), r * self.k, fill, line, max(1, round(w * self.k)))

    def line(self, pts, c=INK, w=1.0):
        self.d.line([self.p(*q) for q in pts], c, max(1, round(w * self.k)), "curve")

    def poly(self, pts, fill=None, line=None, w=1.0):
        q = [self.p(*a) for a in pts]
        if fill:
            self.d.polygon(q, fill)
        if line:
            self.d.line([*q, q[0]], line, max(1, round(w * self.k)), "curve")

    def dot(self, x, y, r, fill=None, line=None, w=1.0):
        self.d.ellipse((*self.p(x - r, y - r), *self.p(x + r, y + r)), fill, line, max(1, round(w * self.k)))

    def text(self, x, y, s, px, c=INK, spec="Lato", anchor="lm", font=None):
        self.d.text(self.p(x, y), s, font=font or art.font(spec, max(5, px * self.k)), fill=c, anchor=anchor)

    def bars(self, x0, y0, x1, y1, seed=1, c=(24, 24, 26)):
        r, x = random.Random(seed), x0
        u = (x1 - x0) / 170
        while x < x1:
            a = r.choice((1, 1, 2, 3)) * u
            self.box(x, y0, min(x + a, x1), y1, c, w=0)
            x += a + r.choice((1, 2, 2, 3)) * u

    def paste(self, pic, x, y):
        a, b = self.p(x, y)
        self.im.paste(pic, (round(a - pic.width / 2), round(b - pic.height / 2)), pic if pic.mode == "RGBA" else None)


def service():
    """Sun ULTRA 20 WORKSTATION, Internal Component Map & Service Information."""
    s = Sheet(1122, 794, 1.05, (196, 197, 199), (120, 190))
    dark, mid, lite, lav, grn = (58, 50, 46), (120, 120, 122), (228, 229, 230), (128, 132, 190), (118, 196, 62)
    s.text(146, 222, "Sun ULTRA 20 WORKSTATION", 27, dark, "Lato:black")
    end = s.d.textlength("Sun ULTRA 20 WORKSTATION", font=art.font("Lato:black", 27 * s.k)) / s.k
    s.text(156 + end, 224, "Internal Component Map & Service Information", 21, dark, "Lato:bold")
    s.box(142, 258, 516, 296, dark)
    s.poly([(150, 292), (184, 292), (167, 262)], None, lite, 2)
    s.text(167, 281, "!", 20, lite, "Lato:black", "mm")
    s.text(349, 269, "MAKE SURE POWER IS SWITCHED OFF", 13, lite, "Lato:black", "mm")
    s.text(349, 285, "LEAVE DEVICE PLUGGED IN TO MAINTAIN SYSTEM GROUNDING", 10, lite, "Lato", "mm")
    s.box(132, 327, 279, 404, lite, dark, 5, 1.6)
    s.box(132, 327, 279, 339, dark, r=4)
    s.text(205, 333, "Tools Required", 9, lite, "Lato:bold", "mm")
    s.text(140, 356, "• Anti-static wrist strap", 7)
    s.text(140, 388, "• No. 2 Phillips screwdriver", 7)
    s.dot(236, 361, 20, (246, 246, 246), mid)
    s.dot(232, 362, 12, None, dark, 2.5)
    s.box(238, 384, 270, 393, (246, 246, 246), mid, 2)
    s.line([(208, 388), (238, 388)], mid, 2)
    for (x0, y0, x1, y1), title, cuts in (((130, 437, 494, 527), "PCI Card Insertion", (283, 379)),
                                          ((130, 545, 734, 637), "Memory Insertion", (337, 497, 606)),
                                          ((130, 655, 605, 746), "CPU Heatsink/Fan Removal", (316, 479))):  # fmt: skip
        s.box(x0 + 1, y0 - 13, x0 + 98 + 4 * len(title) // 3, y0 + 2, lav, r=3)
        s.dot(x0 + 9, y0 - 6, 5, lite)
        s.text(x0 + 20, y0 - 6, title, 9, (250, 250, 252), "Lato:bold")
        s.box(x0, y0, x1, y1, lite, dark, 2, 1.6)
        for i, x in enumerate((x0, *cuts)):
            if x != x0:
                s.line([(x, y0), (x, y1)], dark, 1.2)
            s.dot(x + 9, y0 + 9, 5, dark)
            s.text(x + 9, y0 + 9, str(i + 1), 8, lite, "Lato:bold", "mm")
    for i, t in enumerate(
        ("PCI-E x16", "32/33 PCI 1", "32/33 PCI 2", "32/33 PCI 3", "32/33 PCI 4", "PCI-E x1", "PCI-E x1")
    ):
        y = 446 + 11.6 * i
        s.text(186, y, t, 6.5, anchor="rm")
        s.box(202, y - 2, 202 + (64 if i == 0 else 54 if i < 5 else 19), y + 2, mid, dark, w=0.7)
    for x in (300, 398):
        for i in range(5):
            s.line([(x + 14 * i, 480), (x + 14 * i + 34, 522)], mid, 3)
        s.poly([(x, 478), (x, 452), (x + 60, 462), (x + 60, 484)], (206, 207, 208), dark)
    s.poly([(340, 462), (346, 462), (346, 474), (351, 474), (343, 486), (335, 474), (340, 474)], grn)
    s.poly([(462, 505), (472, 498), (470, 510), (480, 514), (466, 516)], grn)
    s.box(355, 440, 360, 478, mid, dark)
    s.poly([(432, 428), (438, 428), (484, 462), (484, 500), (436, 470)], (180, 182, 184), dark)
    s.box(130, 545, 337, 566, dark)
    s.poly([(140, 563), (158, 563), (149, 549)], None, lite, 1.5)
    s.text(166, 555, "IMPORTANT!", 9, lite, "Lato:bold")
    for i, t in enumerate(("• Memory modules MUST be installed and", "  removed in pairs.", "• Three DIMM configurations are not supported.",
                           "• Populate DIMM sockets 1 and 2 first, followed by", "  sockets 3 and 4.")):  # fmt: skip
        s.text(138, 577 + 11.4 * i, t, 8.2)
    for i in range(4):
        y, c = 574 + 14.6 * i, (150, 122, 168) if i == 2 else mid
        s.box(348, y - 2.6, 456, y + 2.6, c, dark, w=0.8)
        s.text(464, y, f"DIMM {4 - i}", 6.5)
    for x in (510, 640):
        s.poly([(x, 606), (x + 74, 572), (x + 84, 590), (x + 8, 628)], (206, 207, 208), dark)
        s.line([(x + 6, 614), (x + 78, 580)], mid, 3)
        for q in (x + 18, x + 56):
            s.poly([(q - 3, 566), (q + 3, 566), (q + 3, 580), (q + 7, 580), (q, 592), (q - 7, 580), (q - 3, 580)], grn)
    s.dot(714, 620, 13, lite, dark)
    s.text(714, 620, "click", 9, dark, "Lato:bold:italic", "mm")
    for x in (138, 330, 505):  # the cooler's square duct, three times
        s.poly([(x, 690), (x + 44, 680), (x + 50, 722), (x + 6, 734)], (150, 151, 153), dark)
        s.poly([(x, 690), (x + 24, 664), (x + 66, 658), (x + 44, 680)], (182, 183, 185), dark)
        s.poly([(x + 44, 680), (x + 66, 658), (x + 92, 676), (x + 84, 712), (x + 50, 722)], (206, 207, 208), dark)
    s.line([(200, 734), (236, 702), (258, 712)], dark, 1.5)
    s.dot(277, 716, 25, (246, 246, 246), dark, 1.5)
    s.box(268, 710, 288, 722, (206, 207, 208), dark)
    s.poly([(396, 700), (386, 694), (386, 698), (374, 698), (374, 704), (386, 704), (386, 708)], grn)
    s.poly([(536, 680), (524, 680), (524, 675), (508, 684), (524, 693), (524, 688), (536, 688)], grn)
    # wiring legend
    s.box(408, 788, 858, 981, None, dark, 3, 2)
    s.box(408, 788, 858, 808, dark, r=3)
    s.text(633, 798, "Wiring Legend", 10, lite, "Lato:bold", "mm")
    legend = ("Power Supply P4 to Optical Drive", "Optical Drive Analog Audio to Motherboard J9", "I/O Board J11 to Motherboard J8",
              "Power Supply P2 to Motherboard PW2", "Power Supply P1 to Motherboard PW1", "System Fan to Motherboard Fan 1",
              "Power Supply P5 to SATA Backplane", "Optical Drive to Motherboard PRI IDE", "I/O Board J3 to Motherboard USB 4",
              "SATA Backplane J4 to Motherboard SATA2", "SATA Backplane J2 to Motherboard SATA 1", "I/O Board J1 to Motherboard J41",
              "I/O Board J8 to Motherboard F1394 1 and F1394 2")  # fmt: skip
    for i, t in enumerate(legend):
        x, y = (430, 830 + 21 * i) if i < 7 else (638, 832 + 21 * (i - 7))
        s.dot(x, y, 7.5, (240, 240, 241), mid)
        s.text(x, y, str(i + 1), 8, anchor="mm")
        s.text(x + 13, y, t, 8.4)
    # the open tower with its call-outs
    s.poly([(853, 298), (1076, 292), (1138, 299), (1138, 550), (1078, 603), (860, 528)], (232, 233, 234), dark, 3)
    s.poly([(866, 312), (1060, 310), (1060, 590), (866, 520)], (208, 209, 211), dark, 1.5)
    s.line([(1076, 292), (1078, 603)], dark, 3)
    s.box(870, 318, 930, 358, (178, 179, 182), dark)
    s.box(1098, 316, 1128, 332, (170, 171, 174), dark)
    s.box(1104, 380, 1116, 396, (170, 171, 174), dark)
    s.box(886, 366, 936, 434, (150, 151, 153), dark)
    for r in (30, 22, 14, 6):
        s.dot(910, 398, r, None, dark, 2)
    for i in range(5):
        s.line([(950, 372 + 7 * i), (1024, 380 + 7 * i)], mid, 3)
        s.line([(872, 458 + 12 * i), (906, 462 + 12 * i)], dark, 1.4)
        s.line([(940, 470 + 9 * i), (984, 476 + 9 * i)], mid, 2.4)
    s.box(956, 402, 1000, 446, (120, 121, 124), dark, 4)
    s.box(1000, 402, 1056, 462, (190, 191, 194), dark)
    s.box(1004, 412, 1050, 428, (226, 227, 228), dark)
    s.box(1004, 434, 1050, 450, (226, 227, 228), dark)
    s.line([(960, 330), (990, 366), (1010, 372)], dark, 5)
    s.line([(1030, 462), (1030, 500), (1010, 530), (950, 520)], dark, 3)
    s.dot(1030, 336, 5, grn, dark)
    s.dot(1041, 351, 5, grn, dark)
    for x, y, t, pts in ((776, 261, "Optical Drive Release Lever", ((790, 261), (978, 262), (1028, 332))),
                         (776, 275, "I/O Board Release Thumbscrew", ((790, 275), (962, 278), (1038, 348))),
                         (776, 299, "Power Supply", ((790, 299), (826, 301), (912, 342))), (776, 329, "Memory", ((790, 329), (822, 331), (956, 380))),
                         (776, 365, "System Fan", ((790, 365), (818, 367), (884, 420))), (776, 420, "CPU Fan Module", ((790, 420), (830, 438), (960, 430))),
                         (708, 477, "PCI Express Card Slots", ((712, 478), (886, 450))), (828, 486, "PCI Card Slots", ((832, 486), (886, 478)))):  # fmt: skip
        s.text(x, y, t, 9.2, anchor="rm")
        s.line(pts, INK, 1.2)
    s.line([(712, 478), (806, 538), (888, 512)], INK, 1.2)
    for x, y, t, pts in ((1148, 408, "Hard Drives", ((1144, 408), (1052, 436))), (1158, 510, "CE Label", ((1152, 510), (1104, 506), (1074, 464))),
                         (1132, 521, "System Serial Number", ())):  # fmt: skip
        s.text(x, y, t, 9.2)
        if pts:
            s.line(pts, INK, 1.2)
    # wiring map
    for pts in (((866, 634), (1096, 634), (1096, 700), (1108, 700)), ((866, 650), (900, 650), (900, 688)), ((880, 640), (880, 864), (1124, 864), (1124, 838)),
                ((866, 660), (1030, 660), (1030, 720), (1126, 720)), ((1020, 740), (1126, 734)), ((1020, 842), (1140, 842)), ((930, 852), (930, 908), (1092, 908), (1092, 780), (1126, 780)),
                ((952, 852), (952, 884), (1078, 884), (1078, 764), (1126, 764)), ((1020, 812), (1080, 812), (1080, 660), (1106, 660))):  # fmt: skip
        s.line(pts, mid, 1.6)
    s.line([(866, 634), (926, 634), (926, 688)], dark, 5)
    s.line([(1096, 640), (1096, 696), (1106, 700)], dark, 3)
    s.box(797, 626, 866, 692, (236, 237, 238), dark)
    s.box(1108, 626, 1164, 703, (236, 237, 238), dark)
    s.box(797, 714, 853, 770, (236, 237, 238), dark)
    for r in (24, 18, 12, 6):
        s.dot(825, 742, r, None, dark, 3)
    s.box(1127, 710, 1163, 786, (244, 245, 246), dark)
    for i in range(4):
        s.box(1132, 716 + 17 * i, 1152, 727 + 17 * i, (206, 207, 208), mid)
    s.poly([(888, 688), (1020, 688), (1020, 852), (888, 852)], grn, dark, 1.6)
    s.box(938, 702, 1010, 718, mid)
    s.box(962, 722, 1004, 766, (198, 202, 200), dark)
    s.dot(983, 744, 17, None, dark, 2)
    for i in range(5):
        s.box(910, 774 + 12 * i, 954, 777 + 12 * i, (240, 244, 236))
    s.poly([(984, 780), (1000, 798), (984, 816), (968, 798)], (88, 150, 60), dark)
    s.box(908, 826, 924, 842, dark)
    s.box(890, 746, 903, 760, (236, 237, 238), dark)
    s.box(1113, 796, 1160, 838, grn, dark)
    s.box(1136, 806, 1156, 810, dark)
    for x, y, t in (
        (825, 700, "Power Supply"),
        (1190, 698, "Optical Drive"),
        (822, 778, "System Fan"),
        (1184, 778, "I/O Board"),
        (1192, 832, "SATA Backplane"),
    ):
        s.text(x, y, t, 7.4, anchor="mm")
    for x, y, n in ((1058, 626, 1), (1041, 646, 2), (1100, 732, 3), (889, 648, 4), (937, 677, 5), (862, 709, 6), (875, 768, 7),
                    (1092, 670, 8), (1010, 660, 9), (1072, 834, 10), (1060, 851, 11), (992, 884, 12), (1027, 905, 13)):  # fmt: skip
        s.dot(x, y, 8, (244, 244, 245), mid)
        s.text(x, y, str(n), 8, anchor="mm")
    s.paste(brand(round(62 * s.k), dark), 204, 946)
    s.text(1182, 996, "263-1838-01", 7, anchor="mm")
    return s.im


def fine_print(s, x0, y0, x1, rows, step, seed, c=(96, 96, 98), px=None):
    """Small text too small to read in the photo: grey word shapes, not letters."""
    r = random.Random(seed)
    for i in range(rows):
        x, y = x0, y0 + i * step
        end = x1 if i < rows - 1 else x0 + (x1 - x0) * 0.6
        while x < end:
            w = r.uniform(1.6, 5.2) * step * 0.28
            s.box(x, y - step * 0.2, min(x + w, end), y + step * 0.16, c)
            x += w + step * 0.28


def disk():
    """Seagate Barracuda 7200.8 label, 66 x 108 mm; the text runs across the drive."""
    s = Sheet(66, 108, 6.4, (238, 239, 238))
    k = (44, 46, 50)
    for i in range(4):  # the swirl of the mark
        s.d.arc(
            (*s.p(55 + i * 0.8, 3.4 + i * 0.8), *s.p(62.4 - i * 0.2, 10.8 + i * 0.2)), 150 - 18 * i, 380 - 12 * i, k, 4
        )
    s.text(54, 8.2, "Seagate", 4.8, k, "Lato:medium", "rm")
    s.text(4, 13.4, "Barracuda 7200.8", 3.4, k, "Nimbus Sans:bold")
    s.text(4, 17.8, "250 Gbytes", 3.4, k, "Nimbus Sans:bold")
    s.text(4, 22.2, "Model: ST3250823AS", 2.7, k, "Nimbus Sans")
    for i in range(5):
        fine_print(s, 4, 26.4 + 3.6 * i, 17, 1, 3.4, i)
        s.bars(18, 25 + 3.6 * i, 40, 27.6 + 3.6 * i, 7 + i)
    s.box(51, 13, 62, 20, None, k, 1, 0.5)
    s.text(56.5, 16.5, "SATA", 3.7, k, "Lato:black", "mm")
    s.poly([(43, 14), (49, 14), (46, 18.4)], k)
    for i, t in enumerate(("+5V 0.72A", "+12V 0.52A", "Product of Singapore")):
        s.text(62, 24 + 3.4 * i, t, 2.4, k, "Nimbus Sans", "rm")
    fine_print(s, 4, 48, 60, 3, 3.2, 11)
    fine_print(s, 4, 59.6, 62, 3, 3.2, 12)
    s.text(4, 72.4, "Installation Summary", 3.4, k, "Nimbus Sans:bold")
    s.line([(4, 75), (62, 75)], (140, 140, 142), 0.25)
    fine_print(s, 4, 78.4, 38, 6, 2.8, 13)
    for x, y in ((41, 78), (49, 82), (44, 87)):
        s.box(x, y, x + 11, y + 4.2, None, k, 0.8, 0.35)
    for x, t in ((8, "SP"), (18, "TUV"), (58, "N")):
        s.dot(x, 101, 3.4, None, k, 0.45)
        s.text(x, 101, t, 2.7, k, "Lato:black", "mm")
    for x, t in ((28.5, "UL"), (39, "CE"), (49, "C")):
        s.text(x, 101, t, 5.4, k, "Lato:black", "mm")
    return s.im


def lever():
    """Disk lever 69 mm wide: Sun's FRU label above the number stamped in the steel."""
    s = Sheet(67.4, 25.6, 12, (176, 179, 183))
    s.box(3.5, 2.6, 59, 9.2, (240, 240, 238), r=0.4)
    s.text(6.6, 4.5, "SunFRU PN: 540-6521-01     S/C: 250GB S01", 2.3, (30, 30, 32), "Lato:bold")
    s.bars(4.6, 5.9, 57.5, 8.7, 4)
    s.dot(7.4, 15.4, 2.0, (150, 153, 158), (206, 208, 211), 0.4)
    stamp = Sheet(48, 6, 12, (176, 179, 183))  # the number is stamped upside down
    for o, c in ((0.0, (214, 216, 219)), (0.22, (128, 131, 136))):
        stamp.text(1 + o, 3 + o, "340 3661 01 REV 50", 4.4, c, "Nimbus Sans")
    s.paste(stamp.im.rotate(180), 27, 15.4)
    s.line([(3, 21.4), (12, 21.4)], (214, 216, 219), 0.3)
    s.line([(55, 20.6), (62, 20.6)], (214, 216, 219), 0.3)
    return s.im


def backplane():
    """PWA-SATA BD.: 100 x 101 mm; coordinates are the photo's pixels, 4.54 a mm."""
    base, lo = (20, 138, 82), (14, 104, 62)
    s = Sheet(454, 459, 1.75, base, (133, 118))
    r = random.Random(3)
    for _ in range(170):
        s.dot(r.uniform(140, 580), r.uniform(125, 570), 1.5, lo)
    trace = (13, 84, 54)
    for pts in (((411, 196), (411, 300), (408, 334), (236, 362), (236, 376)), ((434, 196), (434, 334)), ((448, 200), (448, 276), (461, 292), (461, 334)),
                ((500, 196), (500, 334)), ((537, 164), (537, 560)), ((411, 356), (411, 560)), ((434, 356), (434, 560)), ((478, 356), (478, 560)),
                ((190, 432), (230, 404)), ((500, 356), (500, 560)), ((434, 166), (537, 166))):  # fmt: skip
        s.line(pts, trace, 3)
    s.line([(297, 402), (440, 402), (462, 374)], (150, 190, 160), 3)
    for x, y in ((152, 160), (567, 137)):
        s.dot(x, y, 19, (186, 190, 184))
    for x, y in ((190, 179), (537, 155)):
        s.box(x - 7, y - 7, x + 7, y + 7, (16, 70, 46), SILK)
        s.dot(x, y, 2.6, (200, 190, 150))
    s.box(180, 132, 325, 159, (238, 238, 234))
    s.bars(186, 137, 296, 154, 21)
    s.text(311, 150, "R50", 8, (40, 40, 42), "Lato:bold", "mm")
    s.box(184, 194, 328, 221, (238, 238, 234))
    s.bars(190, 200, 322, 215, 22)
    s.box(197, 326, 311, 355, (238, 238, 234))
    s.bars(203, 336, 305, 350, 23)
    s.paste(brand(round(52 * s.k), (236, 242, 234)), 236, 254)
    s.text(207, 297, "PWA-SATA BD.", 12, SILK)
    s.text(207, 311, "PCBA:411741400021-R", 9, SILK)
    for x, y, t in ((315, 245, "ATE"), (336, 312, "PASS")):
        s.dot(x, y, 17, (232, 204, 60))
        s.text(x, y - 5, t, 9, (70, 62, 30), "Lato:bold", "mm")
        s.text(x, y + 6, "PASS" if t == "ATE" else "", 9, (70, 62, 30), "Lato:bold", "mm")
    for y0, tag in ((183, "J1"), (346, "J3")):
        s.text(452, y0 - 22, tag, 9, SILK, anchor="mm")
        s.text(382, y0 - 14, "S1", 8, SILK, anchor="mm")
        s.text(416, y0 - 14, "S7", 8, SILK, anchor="mm")
        for x in range(376, 540, 8):  # solder tails
            if not 424 < x < 442:
                s.box(x - 1.4, y0 + 12, x + 1.4, y0 + 17, (190, 196, 186))
        for x, y in ((450, y0 + 21), (476, y0 + 21), (494, y0 + 21), (520, y0 + 21), (452, y0 + 33)):
            w = 7 if y < y0 + 30 else 11
            s.box(x - w, y - 5, x + w, y + 5, (206, 206, 196))
            s.box(x - w * 0.5, y - 4, x + w * 0.5, y + 4, (128, 108, 82))
    for x, y, t in ((474, 247, "TC1"), (566, 223, "TC2"), (566, 246, "TC3"), (566, 383, "TC6"), (566, 407, "TC9"), (438, 216, "C1"),
                    (262, 372, "U1"), (337, 388, "EC5"), (182, 424, "EC3")):  # fmt: skip
        s.text(x, y, t, 8, SILK, anchor="mm")
    s.box(236, 376, 297, 428, None, SILK, 0, 1.6)
    for i in range(3):
        s.box(218, 384 + 12 * i, 234, 391 + 12 * i, (206, 208, 200))
    for x, y in ((197, 520), (270, 505), (150, 500), (330, 520)):
        s.text(x, y, r.choice(("C7", "R12", "J4", "J2")), 9, SILK, anchor="mm")
    return s.im


GPU = (201, 104)


def parts(s, r, u0, u1, v0, v1, n):
    """Rows of chip capacitors and resistors with their silk outlines."""
    for _ in range(n):
        x, y, up = r.uniform(u0, u1), r.uniform(v0, v1), r.random() < 0.5
        w, h = (0.9, 1.8) if up else (1.8, 0.9)
        s.box(x - 0.35, y - 0.35, x + w + 0.35, y + h + 0.35, None, (190, 208, 192), 0, 0.12)
        s.box(x, y, x + w, y + h, (206, 208, 200))
        c = r.choice(((34, 33, 33), (120, 96, 66), (60, 58, 56)))
        s.box(x + (0 if up else 0.5), y + (0.5 if up else 0), x + w - (0 if up else 0.5), y + h - (0.5 if up else 0), c)


def gpu(back=False):
    """Both faces of the Quadro FX 1400, 201 x 104 mm from the bracket and the upper edge."""
    base = (24, 128, 88)
    s = Sheet(*GPU, 5.6, base)
    r = random.Random(12 if back else 11)
    for _ in range(60):  # bundles of parallel traces
        x, y, n, a = r.uniform(4, 190), r.uniform(4, 92), r.randint(4, 12), r.uniform(6, 26)
        way = r.choice(((1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7)))
        for i in range(n):
            o = 0.62 * i
            p = (x - way[1] * o, y + way[0] * o)
            s.line([p, (p[0] + way[0] * a, p[1] + way[1] * a)], (34, 146, 102) if i % 2 else (18, 106, 72), 0.22)
    for _ in range(620):
        s.dot(r.uniform(2, 199), r.uniform(2, 94), 0.28, (178, 188, 168))
    s.box(43, 93, 133, 104, (18, 104, 70))
    for x, y in ((195.6, 7.6), (196, 47.5), (196.4, 90.5)):
        s.dot(x, y, 2.6, (20, 40, 34), (206, 210, 198), 0.6)
    if back:
        for box in ((60, 20, 128, 70, 190), (136, 8, 194, 90, 130), (6, 8, 50, 90, 90)):
            parts(s, r, box[0], box[2], box[1], box[3], box[4])
        for x, y in ((78, 60), (108, 60), (145, 30), (160, 60)):
            s.box(x, y, x + 11, y + 9, None, SILK, 0, 0.2)
        s.text(96, 12, "nVIDIA", 9, SILK, "Lato:bold", "mm")
        s.bars(20, 84, 58, 90, 21)
        return s.im
    for box in ((14, 38, 14, 60, 170), (14, 34, 62, 92, 90), (60, 76, 3, 18, 14), (72, 130, 92, 98, 40), (136, 158, 84, 95, 16),
                (150, 196, 84, 95, 26), (170, 196, 26, 34, 12), (148, 158, 48, 60, 14), (178, 196, 60, 66, 10)):  # fmt: skip
        parts(s, r, *box)
    s.box(74, 0.6, 109, 9.4, base, SILK, 0, 0.5)
    s.text(78.5, 5, "FC", 6.5, SILK, "Lato:black", "mm")
    s.text(105, 5, "CE", 6, SILK, "Lato:black", "mm")
    for i, t in enumerate(
        ("NVIDIA CORPORATION", "MODEL: P260", "TESTED TO COMPLY", "WITH FCC STANDARDS", "FOR HOME OR OFFICE USE")
    ):
        s.text(91.5, 1.8 + 1.62 * i, t, 1.5, SILK, "Lato:bold", "mm")
    for x0, y0, x1, y1 in ((111.6, 3, 122.3, 13.7), (178.5, 3.8, 191.2, 16)):
        s.box(x0, y0, x1, y1, (212, 212, 204))
        for i in range(4):
            s.box(x0 + 11.4 + 1, y0 + 2.4 * i, x0 + 16, y0 + 1.6 + 2.4 * i, (212, 212, 204))
    s.box(180.8, 16.6, 194.5, 39.7, None, SILK, 0, 0.4)
    s.box(186, 20.5, 200, 33.5, None, SILK, 0, 0.4)
    for i in range(5):
        for j in range(2):
            s.dot(184 + 6.5 * j, 20.5 + 4 * i, 1.4, (206, 208, 196))
    s.dot(142.5, 8.4, 5.6, (222, 226, 220))
    s.box(141.2, 1.6, 143.8, 15.2, (110, 160, 130))
    s.box(138, 86.3, 155.8, 94.7, base, SILK, 0, 0.5)
    s.dot(142.6, 90.5, 2.9, SILK)
    s.line([(141.2, 90.4), (142.4, 91.9), (144.3, 88.8)], base, 0.6)
    s.text(150.4, 90.5, "N11071", 2.4, SILK, "Lato:bold", "mm")
    s.box(132.8, 61.5, 135.2, 87.7, base, SILK, 0, 0.3)
    for (x, y), t in zip(((82.4, 95.6), (87.5, 93.5), (103.8, 93.6)), ("Q", "QC", "030"), strict=True):
        s.dot(x, y, 2.5, (236, 200, 40))
        s.text(x, y, t, 1.9, (90, 70, 20), "Lato:bold", "mm")
    s.dot(115.6, 95.6, 3, None, SILK, 0.7)
    s.text(124.5, 95.6, "D33088", 2.7, SILK, "Lato:bold", "mm")
    s.text(178, 1.6, "P260 VER:20A", 1.9, SILK, "Lato:bold", "mm")
    s.box(16, 1.6, 40, 6, None, SILK, 0, 0.3)
    for i in range(12):
        s.dot(17.8 + 1.85 * i, 3.8, 0.55, (206, 196, 150))
    s.dot(6.6, 3.4, 2.6, None, SILK, 0.7)
    s.box(19.5, 53, 22.5, 72, (24, 60, 48), SILK, 1.5, 0.3)
    return s.im


def fingers(n):
    s = Sheet(n, 6.2, 11 if n < 20 else 9, (96, 80, 40))
    for i in range(n):
        s.box(i + 0.12, 0, i + 0.88, 5.7, (216, 176, 84))
    return s.im


def gmem():
    s = Sheet(12, 12, 14, (40, 38, 38))
    for i, t in enumerate(("Hynix  530", "HY5DU283222", "F-28     KOREA")):
        s.text(1.2, 2.6 + 2.7 * i, t, 1.6, (150, 146, 142), "Lato")
    s.text(1.4, 10.4, "• MADE IN KOREA", 1.2, (120, 116, 112), "Lato")
    return s.im


def nv_hub():
    """Clear hub of the card's fan: the motor's copper shows through."""
    s = Sheet(20, 20, 12, (92, 92, 90))
    s.dot(10, 10, 9.7, (128, 128, 124), (206, 206, 202), 0.9)
    s.dot(10, 10, 6.9, (90, 88, 86), (170, 170, 166), 0.5)
    for x, y in ((10, 5.4), (14.6, 10), (10, 14.6), (5.4, 10)):
        s.box(x - 1.4, y - 1.4, x + 1.4, y + 1.4, (190, 92, 74), r=0.7)
    s.dot(10, 10, 3, (120, 118, 114), (196, 194, 188), 0.4)
    s.dot(10, 10, 1, (222, 176, 160))
    return s.im


def nv_badge():
    """22.8 x 24.2 mm: green eye, name, blue field with Quadro FX."""
    f = pa.Face(22.8, 24.2, (238, 239, 242), 12)
    pa.eye(f, 0, 7.4, 1.5)
    f.text("nVIDIA.", 0, 1.8, 2.7, (40, 40, 42), "Lato:medium:italic")
    f.poly([(-12, -1.6), (12, -1.6), (12, -13), (-12, -13)], (36, 58, 160))
    f.d.ellipse((*f.q(-12.5, 0.4), *f.q(12.5, -3.4)), fill=(238, 239, 242))
    f.text("Quadro", 0, -5.4, 3.6, (244, 245, 248), "Lato:black")
    f.text("FX", 0, -9.4, 3.5, (244, 245, 248), "Lato:black:italic")
    return f.done()


def dvi_tail():
    s = Sheet(34, 9, 9, (236, 236, 230))
    for i in range(12):
        for j in range(3):
            s.box(4 + 2.2 * i, 1 + 2.6 * j, 5 + 2.2 * i, 2.6 + 2.6 * j, (170, 164, 140))
    return s.im


def lid():
    """Heat spreader of the Opteron 152; the lot number is left out."""
    s = Sheet(400, 400, 1, (188, 190, 191))
    k = (62, 62, 64)
    s.text(92, 36, "AMD Opteron", 26, k, "Lato:black:italic")
    s.text(270, 30, "TM", 9, k, "Lato:bold")
    for i, t in enumerate(("OSA152DAA5BN", "CABNE")):
        s.text(92, 62 + 19 * i, t, 18, k, "DejaVu Sans Mono")
    r = random.Random(4)
    for i in range(14):
        for j in range(14):
            if r.random() < 0.52 or i == 0 or j == 13:
                s.box(104 + 4 * i, 216 + 4 * j, 108 + 4 * i, 220 + 4 * j, k)
    s.text(200, 362, "ASSEMBLED IN MALAYSIA", 17, k, "DejaVu Sans Mono", "mm")
    side = Image.new("RGB", (150, 34), (188, 190, 191))
    d = ImageDraw.Draw(side)
    d.text((4, 18), "AMD", font=art.font("Lato:black", 20), fill=k, anchor="lm")
    d.text((56, 18), "© 2001 AMD", font=art.font("Lato", 15), fill=k, anchor="lm")
    s.im.paste(side.rotate(90, expand=True), (346, 150))
    return s.im


def cpu_pins():
    s = Sheet(35, 35, 10, (150, 120, 60))
    for i in range(29):
        for j in range(29):
            s.dot(0.9 + 1.18 * i, 0.9 + 1.18 * j, 0.36, (232, 200, 120))
    return s.im


def socket():
    """Socket 939 from above, 49 x 56 mm, with its moulded name and the grid under the processor."""
    s = Sheet(522, 596, 0.9, (226, 222, 206), (150, 2))
    lo, hi = (188, 183, 164), (240, 237, 224)
    for o, c in ((1.6, hi), (0, lo)):
        s.text(400 + o, 56 + o, "SOCKET 939", 40, c, "Lato:bold", "mm")
        s.text(190 + o, 40 + o, "AMP", 22, c, "Lato:bold", "mm")
    s.box(276, 28, 528, 82, None, lo, 2, 2)
    for x, y, a, b in ((240, 28, 270, 56), (532, 28, 562, 56), (155, 128, 172, 190), (155, 320, 172, 382), (155, 512, 172, 574), (628, 128, 644, 190),
                       (628, 320, 644, 382), (628, 512, 644, 574), (312, 94, 320, 122), (328, 94, 336, 122), (344, 94, 352, 122),
                       (448, 94, 456, 122), (464, 94, 472, 122), (480, 94, 488, 122)):  # fmt: skip
        s.box(x, y, a, b, (40, 36, 32))
    s.box(186, 134, 616, 578, (206, 201, 184), lo, 0, 2)
    for i in range(31):
        for j in range(31):
            if not (11 < i < 19 and 11 < j < 19):
                s.dot(198 + 13.5 * i, 150 + 13.7 * j, 3.6, (70, 60, 44))
    return s.im


def lotes():
    s = Sheet(66, 12, 7, (34, 34, 36))
    s.text(33, 6.4, "LOTES", 7, (14, 14, 15), "Lato:bold", "mm")
    s.text(32.8, 6.1, "LOTES", 7, (62, 62, 65), "Lato:bold", "mm")
    for x in (4, 62):
        s.dot(x, 6, 1.2, (12, 12, 13))
    return s.im


def perforation():
    """Lower front of the chassis from the inside: rounded square holes, 7.6 mm apart."""
    s = Sheet(144.4, 129.2, 4, (176, 179, 183))
    for i in range(19):
        for j in range(19):
            x, y = 3.8 + 7.6 * i, 3.8 + 7.6 * j
            s.box(x - 2.6, y - 2.6, x + 2.6, y + 2.6, (28, 28, 31), (206, 209, 212), 0.8, 0.3)
    return s.im


def psu():
    """AcBel API4PC01, in pixels of the photo; Chinese lines need a system font."""
    s = Sheet(374, 410, 1.6, (240, 241, 241), (252, 122))
    k = (36, 36, 40)

    def t(x, y, str_, px, spec="Nimbus Sans", anchor="lm"):
        try:
            f = art.ImageFont.truetype(CJK, round(px * 0.92 * s.k)) if any(ord(c) > 999 for c in str_) else None
        except OSError:
            return
        s.text(x, y, str_, px, k, spec, anchor, f)

    s.box(269, 156, 340, 192, k)
    s.box(271, 158, 300, 190, (240, 241, 241))
    t(272, 172, "Ac", 24, "Nimbus Sans:bold")
    s.text(303, 178, "Bel", 23, (240, 241, 241), "Nimbus Sans:bold")
    s.box(345, 150, 418, 187, None, k)
    s.poly([(352, 176), (374, 176), (363, 155)], None, k)
    for i, a in enumerate(("BAUART", "GEPRÜFT", "TYPE", "APPROVED")):
        t(382, 155 + 8 * i, a, 7)
    t(426, 164, "c", 14, "Lato:black")
    t(438, 158, "UL", 26, "Lato:black")
    t(476, 164, "us", 14, "Lato:black")
    s.dot(519, 158, 19, None, k, 2.6)
    t(519, 158, "N", 24, "Nimbus Sans:bold", "mm")
    t(588, 156, "CE", 40, "Lato:black", "mm")
    s.d.ellipse((*s.p(504, 180), *s.p(566, 228)), (92, 84, 110))
    s.text(534, 204, "CCC", 18, (214, 212, 220), "Lato:black", "mm")
    s.dot(594, 198, 18, None, k, 2.6)
    s.line([(580, 198), (608, 198)], k, 2.6)
    t(596, 224, "R33567", 10, anchor="mm")
    t(590, 256, "PCT", 24, "Lato:black", "mm")
    s.box(530, 291, 612, 334, None, k)
    s.poly([(538, 318), (562, 318), (550, 298)], None, k)
    s.dot(592, 312, 14, None, k, 2.4)
    t(592, 312, "S", 16, "Lato:black", "mm")
    for y, a in ((202, "开关电源（交换式電源供應器）"), (223, "MODEL 型号（型號）: API4PC01"), (243, "CUSTOMER ID : 470   REV : B"),
                 (263, "MITAC P/N : 471045900024"), (289, "SUN P/N : 300-1794-02"), (309, "AC INPUT 交流输入（交流輸入）:"),
                 (327, "100-240V~ 8A-4A, 50-60Hz"), (346, "DC OUTPUT 直流输出（直流輸出）:")):  # fmt: skip
        t(264, y, a, 16.5)
    for i, (a, b) in enumerate(
        (("+5V", "30A"), ("+3.3V", "30A"), ("+12V1", "18A"), ("+12V2", "16A"), ("-12V", "1.0A"), ("+5Vsb", "2.0A"))
    ):
        y = 366 + 21.6 * i
        t(308, y, a, 17)
        s.line([(366, y - 3), (404, y - 3)], k, 1)
        s.line([(366, y + 3), (404, y + 3)], k, 1)
        t(446, y, b, 17, anchor="rm")
    for x, y, a in (
        (456, 364, "152W MAX.(最大总功率152瓦)"),
        (456, 410, "276W MAX."),
        (456, 430, "最大总功率276瓦"),
        (540, 394, "378W MAX."),
        (540, 412, "最大总功率378瓦"),
    ):
        t(x, y, a, 12.5)
    s.line([(520, 376), (532, 376), (532, 420), (520, 420)], k, 1.4)
    s.dot(277, 407, 21, None, k, 1.6)
    t(277, 407, "HIPOT", 11, "Lato:bold", "mm")
    s.box(257, 440, 300, 470, None, k, 8, 1.4)
    t(278, 455, "CONT OK", 9, "Lato:bold", "mm")
    t(284, 495, "TOTAL 400W MAX. 最大总功率400瓦", 16.5)
    t(326, 516, "MADE IN CHINA 中国制造", 15.5)
    return s.im


def fru(lines, seed, w=88, h=204, idbar=False):
    """Upright bar code label beside the maker's plate."""
    s = Sheet(h, w, 1.5, (238, 238, 236) if not idbar else (206, 208, 222))
    s.bars(10, w * 0.5 if lines else 6, h * 0.62, w - 8, seed)
    for i, t in enumerate(lines):
        s.text(10, 13 + 15 * i, t, 13, (34, 34, 38), "Lato:bold")
    return s.im.rotate(90, expand=True)


def bar_label(w, h, seed, text=""):
    s = Sheet(w, h, 8, (238, 238, 236))
    s.bars(w * 0.06, h * 0.14, w * 0.94, h * (0.6 if text else 0.86), seed)
    if text:
        s.text(w / 2, h * 0.8, text, h * 0.26, (40, 40, 42), "Lato:bold", "mm")
    return s.im


def pictures():
    q = Image.LANCZOS
    return (
        ("gpuf", gpu()), ("gpu", gpu(True)), ("disk", disk()), ("spud", lever()), ("bkpln", backplane()), ("lid", lid().resize((300, 300), q)),
        ("cpupins", cpu_pins()), ("sock", socket()), ("lotes", lotes()), ("perf", perforation()), ("psu", psu()), ("fing11", fingers(11)),
        ("fing71", fingers(71)), ("gmem", gmem()), ("nvhub", nv_hub()), ("nvbadge", nv_badge()), ("dvitail", dvi_tail()),
        ("psufru", fru(("SunFRU PN:", "SC: PSU S01"), 31)), ("bar", fru((), 17, 36, 328, True)),
        ("fanbar", bar_label(46, 17, 19, "SunFRU PN: 370-7956").rotate(90, expand=True)), ("avcbar", bar_label(40, 9, 29)),
    )  # fmt: skip


def sun_end():
    """Moulded end of the disk lever: the raised diamond only."""
    im = Image.new("RGB", (160, 220), (104, 101, 103))
    for o, c in ((3, (72, 70, 72)), (0, (124, 121, 123))):
        logo = sun_mark.brand(108, c, part="diamond")
        im.paste(logo, (26 + o, 56 + o), logo)
    return im
