"""Underside of the SGI O2's base, after two video frames from below laid flat with a solved camera (sources.md).

Own frame of case.py: x right seen from the front, y to the back, z up from the desk, millimetres. Seen from below with the rear up,
x runs to the left. FLOOR is the base's own bottom, PLATE the lower plate that hangs from it, 0 the desk the four pads stand on.
"""

import math
import os

import art as ar
import geo
import numpy as np
from sgi_art import cube_flat, wordmark

from machines.o2 import marks as o2_marks

FLOOR, PLATE, FLAP = 3.1, 1.6, 2.3
OUTLINE = [(94, 95), (-91, 95), (-91, 74), (-85.3, -88), (87, -88)]
FRONT = [(87, -88), (-85.3, -88), (-85.3, -115), (87, -115)]
PADS = [(66.2, 71), (-63.8, 70.4), (62.1, -69.8), (-60.6, -69.4)]
PAD = 27.6
WELLS = [(14.3, 55.1), (13.5, -77.6)]
CATCHES = [(-80.8, 72.4, -88.3, 57.5), (-80, 23, -86.7, 13.2), (-78.7, -22.3, -85.3, -31.7), (-77.4, -66.3, -84.4, -75.3)]
SLOTS = [(-62.7, 49.2, -88.5), (-62.6, 37.9, -88.7), (-61.2, -36.4, -85), (-60.8, -46.8, -85.4)]
LABELS = {"u_plate": (0.6, -0.8, 95.6, 70.4), "u_mark": (0.6, -48.4, 82.0, 24.2), "u_patent": (3, 86.8, 73.8, 14.4)}
INK, GROUND, PX = (226, 229, 232), (62, 68, 80), 7.7


HAN = "NotoSansJP.ttf"  # SIL OFL, from $HQ_FONTS as in c64/art.py


# --- print ---


def han_font(px):
    f = ar.ImageFont.truetype(os.path.join(os.environ.get("HQ_FONTS", ""), HAN), round(px))
    f.set_variation_by_axes([500])
    return f


def curve(p, n=12):
    """Catmull-Rom through traced points."""
    q = [p[0], *p, p[-1]]
    out = []
    for i in range(1, len(q) - 2):
        a, b, c, d = (np.array(v, float) for v in q[i - 1 : i + 3])
        for t in np.linspace(0, 1, n, endpoint=False):
            out.append(tuple(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)))
    return [*out, tuple(p[-1])]


ARCS = [
    [(150, 52), (230, 68), (330, 115), (410, 180), (440, 240), (425, 320), (370, 395), (280, 450), (170, 500), (62, 530)],
    [(48, 222), (110, 228), (165, 255), (188, 290), (175, 330), (130, 375), (58, 413)],
    [(48, 253), (95, 262), (125, 285), (128, 310), (105, 345), (55, 382)],
    [(1668, 70), (1560, 110), (1440, 170), (1340, 240), (1285, 310), (1272, 370), (1290, 430), (1350, 490), (1440, 530), (1560, 547), (1672, 550)],
    [(1678, 236), (1560, 275), (1440, 325), (1330, 385), (1283, 430), (1280, 465), (1310, 505), (1380, 520), (1480, 512), (1600, 495), (1675, 485)],
    [(1678, 266), (1580, 300), (1480, 350), (1425, 390), (1410, 420), (1430, 450), (1490, 468), (1580, 467), (1675, 455)],
]  # traced from the frame, 16.8 to the millimetre


class Plate:
    """A label drawn at twice its size, in the units it was traced in."""

    def __init__(self, w, h, box, radius, ground):
        self.k = 2 * PX * w / (box[2] - box[0])
        self.box, self.ground = box, ground
        self.size = (round(w * PX * 2), round(h * PX * 2))
        self.im = ar.Image.new("RGBA", self.size, (*ground, 255))
        self.d = ar.ImageDraw.Draw(self.im)
        self.radius = radius * self.k

    def at(self, x, y):
        return ((x - self.box[0]) * self.k, (y - self.box[1]) * self.k)

    def line(self, pts, w, ink=INK):
        self.d.line([self.at(*p) for p in pts], fill=ink, width=round(w * self.k), joint="curve")

    def text(self, x, y, s, h, spec="Nimbus Sans", anchor="lm", width=None, ink=INK):
        """One line, `h` high from em to em; `width` stretches it to the traced length."""
        f = han_font(h * self.k) if spec == HAN else ar.font(spec, h * self.k)
        n = self.d.textlength(s, font=f)
        pic = ar.Image.new("RGBA", (round(n) + 8, round(h * self.k * 1.5)), (*ink, 0))
        ar.ImageDraw.Draw(pic).text((4, pic.height / 2), s, font=f, fill=(*ink, 255), anchor="lm")
        if width:
            pic = pic.resize((round(width * self.k) + 8, pic.height), ar.Image.LANCZOS)
        px, py = self.at(x, y)
        px -= {"l": 4, "m": pic.width / 2, "r": pic.width - 4}[anchor[0]]
        self.im.alpha_composite(pic, (max(0, round(px)), round(py - pic.height / 2)))

    def paste(self, pic, x, y, h):
        """A picture, centred at x, y and `h` high."""
        h = round(h * self.k)
        pic = pic.resize((max(1, round(pic.width * h / pic.height)), h), ar.Image.LANCZOS)
        px, py = self.at(x, y)
        self.im.alpha_composite(pic, (round(px - pic.width / 2), round(py - h / 2)))

    def done(self):
        mask = ar.Image.new("L", self.size, 0)
        ar.ImageDraw.Draw(mask).rounded_rectangle((0, 0, self.size[0] - 1, self.size[1] - 1), self.radius, fill=255)
        self.im.putalpha(mask)
        return self.im.resize((self.size[0] // 2, self.size[1] // 2), ar.Image.LANCZOS)


def trim(pic):
    return pic.crop(pic.getchannel("A").getbbox())


def plate(polygons):
    """The large plate. The lines under the CSA mark, the text in the test mark's box and the tiny code at the lower right are not legible: left out."""
    p = Plate(95.6, 70.4, (58, 52, 1668, 1237), 60, GROUND)
    for a in ARCS:
        p.line(curve(a), 8)
    p.paste(trim(wordmark("Silicon", 200, INK)), 594, 180, 78)
    p.paste(trim(wordmark("Graphics", 200, INK)), 1170, 186, 94)
    p.paste(trim(cube_flat(300, INK)), 859, 180, 148)
    d, k = p.d, p.k
    for rx, ry, fill in ((165, 106, INK), (86, 58, GROUND)):
        x, y = p.at(867, 428)
        d.ellipse((x - rx * k, y - ry * k, x + rx * k, y + ry * k), fill=fill)
    two = max(o2_marks.O2, key=lambda c: min(x for x, _y in c))
    xs, ys = [x for x, _y in two], [y for _x, y in two]
    p.paste(trim(polygons([two], (min(xs) - 4, min(ys) - 4, max(xs) + 4, max(ys) + 4), INK)), 1116, 427, 66)
    p.text(867, 608, "Silicon Graphics, Inc.", 34, "Nimbus Sans:oblique", "mm", 350)
    p.text(375, 656, "2011 N. Shoreline Blvd.", 34, "Nimbus Sans:oblique", "lm", 396)
    p.text(812, 654, "Mountain View, CA  94039-7311", 34, "Nimbus Sans:oblique", "lm", 552)
    p.line([(58, 693), (1668, 688)], 8)
    p.line([(873, 690), (877, 1237)], 9)
    p.line([(873, 771), (1668, 771)], 7)
    p.text(1268, 728, "Model No.: CMN B014ANT180", 42, "Nimbus Sans:bold", "mm", 618)
    for i, (s, w) in enumerate((("This device complies with FCC Part 15,", 712), ("Canada DOC, Japan VCCI and European", 716), ("radio frequency emissions requirements.", 708), ("Refer to user manual for full information.", 672))):
        p.text(913, 831 + 44.5 * i, s, 36, "Nimbus Sans", "lm", w)
    p.text(1268, 1124, "Copyright 1996 Silicon Graphics, Inc.", 31, "Nimbus Sans", "mm", 530)
    p.text(1270, 1160, "All rights reserved", 31, "Nimbus Sans", "mm", 258)

    def arc(x, y, r, w, a, b):
        x, y = p.at(x, y)
        d.arc((x - r * k, y - r * k, x + r * k, y + r * k), a, b, fill=INK, width=round(w * k))

    arc(258, 782, 64, 21, 42, 318)  # CSA: SA within a C
    p.text(262, 783, "SA", 68, "Nimbus Sans Narrow:bold", "mm")
    arc(334, 787, 18, 4, 0, 360)
    p.text(334, 787, "R", 22, "Nimbus Sans", "mm")
    for x in (563, 683):  # CE: two arcs, the second with a bar
        arc(x, 789, 74, 25, 98, 262)
    p.line([(618, 789), (684, 789)], 24)
    p.text(148, 998, "VCCI", 48, "Nimbus Sans", "lm", 126)
    p.text(160, 1041, "Class 1", 32, "Nimbus Sans", "lm", 104)
    p.text(657, 990, "CISPR 22", 38, "Nimbus Sans", "lm", 168)
    p.text(677, 1033, "Class A", 36, "Nimbus Sans", "lm", 130)
    (a, b), (c, e) = p.at(314, 939), p.at(628, 1087)
    d.rounded_rectangle((a, b, c, e), 16 * k, outline=INK, width=round(8 * k))
    p.line([(471, 940), (475, 1086)], 8)
    p.line([(340, 1044), (392, 956), (444, 1044), (340, 1044), (392, 956)], 13)
    p.line([(475, 1002), (626, 1002)], 5)
    p.line([(475, 1024), (626, 1024)], 5)
    p.text(488, 1160, "Made in the USA", 52, "Nimbus Sans:bold", "mm", 426)
    return p.done()


def mark():
    """The plate below it: inspection mark without its number, warning to the user, C-tick."""
    p = Plate(82.0, 24.2, (188, 1240, 1552, 1642), 48, GROUND)
    d, k = p.d, p.k
    (a, b), (c, e) = p.at(212, 1276), p.at(1030, 1430)
    d.rectangle((a, b, c, e), outline=INK, width=round(8 * k))
    p.text(240, 1352, "檢磁", 124, HAN, "lm", 258)
    p.text(220, 1473, "警告使用者：", 46, HAN, "lm", 270)
    p.text(220, 1530, "這是甲類的資訊產品，在居住的環境中使用時，可能會造成射頻", 48, HAN, "lm", 1292)
    p.text(220, 1586, "干擾，在這種情況下，使用者會被要求採取某些適當的對策。", 48, HAN, "lm", 1290)
    x, y = p.at(1450, 1355)
    r = 71 * k
    d.ellipse((x - r, y - r, x + r, y + r), fill=INK)
    d.polygon([p.at(*q) for q in ((1432, 1326), (1452, 1326), (1456, 1352), (1530, 1296), (1536, 1312), (1464, 1376), (1440, 1386), (1430, 1372))], fill=GROUND)
    return p.done()


def patent():
    """White label. Its patent number is left out, and its last line, which is not legible."""
    p = Plate(73.8, 14.4, (60, 72, 1730, 415), 34, (232, 232, 226))
    ink = (112, 112, 104)
    p.text(182, 186, "This product is protected by U.S. Patent Number", 54, "Nimbus Sans", "lm", 1146, ink)
    p.text(150, 252, "as well as other U.S. Patents and Pending Patent Applications", 54, "Nimbus Sans", "lm", 1486, ink)
    return p.done()


def artwork(polygons):
    return {"u_plate": plate(polygons), "u_mark": mark(), "u_patent": patent()}


# --- mouldings ---


def flat(name, pts, z, mat):
    return geo.face(name, [(x, y, z) for x, y in pts], (0, 0, -1), mat)


def circle(x, y, r, n):
    return [(x + r * math.cos(math.tau * i / n), y + r * math.sin(math.tau * i / n)) for i in range(n)]


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def strips(name, pts, w, z, mat):
    """A thin joint drawn as flat strips along a line."""
    out = []
    for a, b in zip(pts, pts[1:], strict=False):
        n = geo.Vector((a[1] - b[1], b[0] - a[0])).normalized() * (w / 2)
        out.append(flat(name, [(a[0] + n.x, a[1] + n.y), (b[0] + n.x, b[1] + n.y), (b[0] - n.x, b[1] - n.y), (a[0] - n.x, a[1] - n.y)], z, mat))
    return out


def openings(ring):
    """The two holes in the tray behind the plate: under the system module, and at the corner by the AV module. `ring` is the floor's edge."""
    rim = [(p.x, p.y) for p in ring]
    c = geo.Vector((0, 20))
    rim = [tuple(c + (geo.Vector(p) - c) * 0.965) for p in rim]
    rim.sort(key=lambda p: math.atan2(p[1] - 20, p[0]))

    def edge(x):
        q = sorted(p for p in rim if p[1] > 85)
        return float(np.interp(x, [p[0] for p in q], [p[1] for p in q]))

    def side(s, y):
        q = sorted((p[1], abs(p[0])) for p in rim if p[0] * s > 60 and p[1] > 20)
        return s * float(np.interp(y, [a for a, _b in q], [b for _a, b in q]))

    big = [(0.4, 95.4), (side(1, 95.4), 95.4), *sorted([p for p in rim if p[1] > 97 and p[0] > 6], key=lambda p: -p[0]), (-3.5, edge(-3.5)), (-3.5, 122.6), (0.4, 122.6)]
    small = [(-81.2, 95.4), (-81.2, edge(-81.2)), *sorted([p for p in rim if p[1] > 78 and p[0] < -83], key=lambda p: -p[0]), (side(-1, 76.6), 76.6), (-91.2, 76.6), (-91.2, 95.4)]
    return big, small


def build(m, arts, ring):
    """Everything under the floor plate `ring` (its lower edge as points). Returns the parts and the cutters for the floor plate."""
    big, small = openings(ring)
    holes = [geo.prism("c", q, "z", -5, 5.6, None) for q in (big, small)]
    holes += [geo.box("c", (abs(x1 - x0), abs(y1 - y0), 10.6), ((x0 + x1) / 2, (y0 + y1) / 2, -5), None, 0) for x0, y0, x1, y1 in ((-11.1, 125.4, -19.9, 119.1), (-59.6, 122.4, -68.1, 116.2))]
    body = geo.loft("bottomplate", [geo.xy(OUTLINE, PLATE), geo.xy(OUTLINE, FLOOR + 0.1)], m["base"], True, False)
    geo.cut(body, [geo.cylinder("c", 9.2, -5, 2.9, "z", None, at, 18) for at in WELLS], m["void"])
    flap = geo.loft("frontplate", [geo.xy(FRONT, FLAP), geo.xy(FRONT, FLOOR + 0.1)], m["base"], True, False)
    out = [body, flap]
    out.append(flat("traydeck", [(86, 95.6), (0.6, 95.6), (0.6, 111), (68, 110)], 5.0, m["base"]))
    for x, y in WELLS:
        out.append(flat("post", circle(x, y, 5.5, 14), 2.8, m["base"]))
        out.append(geo.loft("screw", [geo.xy(circle(x, y, r, 10), z) for r, z in ((3.1, 2.75), (3.1, 2.2), (2.3, 1.8))], m["steel"], False, True))
        out.append(flat("screwslot", rect(x - 1.4, y - 0.35, x + 1.4, y + 0.35), 1.75, m["void"]))
        out.append(flat("screwslot", rect(x - 0.35, y - 1.4, x + 0.35, y + 1.4), 1.74, m["void"]))
    for x, y in PADS:
        h = PAD / 2
        c = [(h, -h + 2), (h, h - 2), (h - 2, h), (-h + 2, h), (-h, h - 2), (-h, -h + 2), (-h + 2, -h), (h - 2, -h)]
        out.append(geo.loft("pad", [[geo.Vector((x + a, y + b, z)) for a, b in c] for z in (0.0, PLATE + 0.05)], m["blk"], True, False))
        out.append(flat("padseat", rect(x - h - 0.7, y - h - 0.7, x + h + 0.7, y + h + 0.7), PLATE - 0.03, m["void"]))
    z = PLATE - 0.05
    for x0, y0, x1, y1 in CATCHES:
        out.append(flat("catch", rect(x0, y0, x1, y1), z, m["void"]))
        out.append(flat("catchmetal", rect(x0 - 0.5, y0 - 0.4, x0 - 2.2, y1 + 0.4), z - 0.04, m["steel"]))
    for i, (x0, y, x1) in enumerate(SLOTS):
        out.append(flat("slit", rect(x0, y - 0.95, x1, y + 0.95), z, m["void"]))
        if i < 2:
            out.append(flat("slitmetal", rect(x0 - 3, y - 0.5, x0 - 16, y + 0.5), z - 0.04, m["steel"]))
    z = FLOOR - 0.06
    for x0, x1 in ((-8.4, -22.7), (-56.3, -70.8)):  # the two raised guides behind the plate
        for x in (x0, x1):
            out += strips("seam", [(x, 95.2), (x, 117.5 if x0 > -20 else 114.5)], 0.5, z, m["void"])
    for q in ([(87.5, -87.2), (103, -87.6)], [(-86, -85.4), (-102.5, -85.8), (-102, -97), (-99.5, -105), (-93.5, -114.5), (-86, -120.2), (-79.6, -122.6), (-79.6, -115.2)],
              [(-77.6, -121), (-60, -125), (-36, -128.6), (0, -130.4), (36, -129), (60, -125.6), (85, -119)]):  # fmt: skip
        out += strips("seam", q, 0.9, z, m["void"])
    out += strips("seam", [(87, -88), (-85.3, -88)], 0.6, PLATE - 0.05, m["void"]) + strips("seam", [(85, -115.2), (-79, -115.2)], 0.35, z, m["void"])
    out += strips("seam", [(94.2, 95), (87.2, -88)], 0.4, z, m["void"]) + strips("seam", [(-91.2, 74), (-85.5, -88)], 0.4, z, m["void"])
    for n, (x, y, w, h) in LABELS.items():
        out.append(geo.decal("d_" + n, w, h, (x, y, PLATE - 0.12), (-1, 0, 0), (0, 1, 0), m["decal"], arts[n][0]))
    return out, holes
