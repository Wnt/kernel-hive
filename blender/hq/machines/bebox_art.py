"""Printed matter of the BeBox, drawn with Pillow: badge, load bars, port lettering, label, contact faces.

The two letters of the Be mark are traced: the points below were read off a close-up of a badge (quarter pixels
of the still) and are straightened by the badge's own four corners. Small text uses Nimbus Sans and Nimbus Roman,
stand-ins for the real Helvetica and Times cuts. No serial numbers.
"""

import math
import random

import art
import ports

SWATCH = {"dark": "#17181b", "void": "#050506", "black": "#1d1e21", "gold": "#b9a265", "white": "#d8d6cc", "red": "#a82430",
          "rubber": "#26262a", "brass": "#c2a24e", "board": "#2f6b45", "lampoff": "#4b4a3e", "darkscrew": "#43454b", "rcacream": "#e4dcc2", "fanframe": "#b89d78", "blade": "#38231f", "groove": "#8f8c7d", "cord": "#c9c3b1", "cable": "#c6c2b0", "hood": "#b9b5a4", "mcord": "#b7b4a2", "seam": "#6a6557", "wellk": "#2a2926", "keyled": "#39452f", "bpanel": "#2c3349"}  # fmt: skip
CORNERS = ((136, 62), (1316, 118), (1306, 1400), (130, 1356))  # badge, clockwise from the top left
B_OUT = [(225, 306), (230, 299), (380, 303), (480, 308), (560, 316), (625, 332), (680, 362), (718, 402), (738, 450), (743, 495), (736, 545), (712, 590),
         (675, 620), (620, 643), (680, 670), (730, 706), (760, 750), (773, 810), (768, 870), (745, 925), (700, 965), (640, 990), (580, 1002), (520, 1005),
         (420, 1000), (225, 993), (222, 984), (265, 978), (295, 965), (312, 940), (318, 900), (320, 600), (318, 400), (312, 355), (295, 325), (265, 312)]  # fmt: skip
B_IN = [[(410, 385), (412, 362), (420, 348), (434, 340), (455, 338), (510, 342), (570, 358), (615, 392), (642, 435), (655, 490), (650, 540), (630, 585), (595, 612), (540, 624), (480, 626), (410, 622)],
        [(410, 654), (480, 655), (550, 665), (610, 695), (650, 740), (670, 790), (674, 835), (665, 885), (640, 930), (600, 958), (550, 971), (500, 974), (455, 971), (430, 964), (415, 949), (409, 925)]]  # fmt: skip
E_OUT = [(1190, 743), (1186, 690), (1167, 635), (1132, 586), (1085, 552), (1030, 537), (980, 538), (925, 558), (875, 602), (838, 665), (817, 740), (813, 820), (825, 895),
         (855, 960), (900, 1010), (955, 1035), (1010, 1040), (1065, 1030), (1115, 1000), (1160, 950), (1190, 905), (1211, 862), (1200, 855), (1185, 857), (1160, 890),
         (1130, 925), (1085, 952), (1040, 958), (1000, 950), (950, 915), (915, 860), (895, 795), (888, 732)]  # fmt: skip
E_IN = [[(893, 690), (905, 650), (930, 610), (965, 585), (1000, 580), (1040, 590), (1068, 620), (1083, 665), (1085, 697)]]
BAR = [[(208, 1028), (805, 1045), (803, 1173), (207, 1150)], [(805, 1045), (1218, 1060), (1218, 1186), (803, 1173)]]
# outlined mark sunk into the port bezel, pixels of a close-up (8.6 to the millimetre): wider and lower than the badge
M_LINES = [
    [(1489, 615), (1550, 615), (1580, 616), (1600, 621), (1615, 629), (1624, 640), (1628, 653), (1626, 668), (1618, 681), (1608, 689), (1599, 692.5), (1612, 697), (1623, 704),
     (1631, 714), (1636, 727), (1636, 739), (1632, 751), (1622, 763), (1608, 772), (1590, 777), (1570, 778), (1489, 779), (1489, 772), (1502, 770), (1511, 765), (1516, 755),
     (1516, 690), (1516, 640), (1514, 630), (1508, 624), (1498, 622), (1489, 622)],
    [(1541, 636), (1544, 627), (1552, 624), (1565, 624.5), (1580, 628), (1592, 636), (1601, 649), (1603, 660), (1599, 674), (1589, 684), (1575, 688.5), (1541, 689.5)],
    [(1541, 699.5), (1565, 699.5), (1582, 702), (1597, 711), (1606, 725), (1608, 738), (1604, 751), (1594, 761), (1580, 767), (1562, 768.5), (1549, 766), (1543, 758), (1541, 745)],
    [(1759, 710), (1758, 698), (1752, 684), (1741, 672), (1726, 665), (1711, 664), (1694, 670), (1680, 681), (1670, 697), (1666, 715), (1667, 735), (1673, 755), (1685, 769), (1700, 778),
     (1715, 780), (1733, 776), (1750, 764), (1761, 749), (1765, 740), (1759, 738), (1750, 750), (1738, 759), (1724, 763), (1711, 761), (1698, 751), (1689, 737), (1684, 722), (1683, 710.5)],
    [(1684, 702.5), (1735, 702.5), (1733, 690), (1724, 680), (1711, 675.5), (1699, 678), (1689, 687)],
    [(1492, 796), (1765, 796), (1765, 813), (1492, 813)]]  # fmt: skip
BEMARK = (34.0, 25.0)  # size of its picture, mm
# disc mark moulded in the CD door: outlines and strokes, pixels of a close-up of the same mark
D_LINES = [
    [(2585, 122), (2587, 117), (2592, 115), (2605, 115), (2606, 98), (2608, 97), (2617, 97), (2618, 99), (2617, 158), (2614, 161), (2588, 161), (2585, 155)],
    [(2597, 126), (2598, 123), (2600, 122), (2603, 123), (2605, 128), (2605, 149), (2603, 153), (2600, 154), (2598, 153), (2597, 149)],
    [(2623, 117), (2625, 115), (2635, 115), (2636, 117), (2635, 161), (2623, 161)],
    [(2643, 120), (2647, 115), (2668, 115), (2670, 117), (2670, 125), (2655, 125), (2652, 126), (2651, 129), (2654, 132), (2664, 132), (2669, 136), (2671, 142), (2671, 154), (2668, 160),
     (2664, 161), (2643, 161), (2642, 159), (2642, 151), (2658, 151), (2661, 148), (2661, 145), (2658, 143), (2649, 143), (2643, 138), (2642, 132)],
    [(2677, 122), (2682, 115), (2701, 115), (2706, 119), (2708, 125), (2708, 132), (2704, 134), (2700, 134), (2697, 131), (2696, 125), (2693, 122), (2689, 123), (2688, 127), (2688, 149),
     (2690, 154), (2693, 154), (2696, 150), (2696, 144), (2698, 142), (2706, 142), (2708, 145), (2708, 153), (2703, 160), (2700, 161), (2682, 161), (2677, 156)]]  # fmt: skip
D_STROKES = [
    [(2632, 98.5), (2629, 97), (2625, 98), (2624, 102), (2625, 106), (2629, 107.5), (2632, 106)], [(2637, 98), (2640, 96.5), (2644, 98), (2645, 102), (2643, 106.5), (2640, 107.5), (2637, 106), (2636, 102), (2637, 98)],
    [(2650, 107), (2650, 97.5), (2652, 97.5), (2656, 106), (2660, 97.5), (2662, 97.5), (2662, 107)], [(2668, 107), (2668, 97.5), (2674, 97.5), (2675, 100), (2674, 103), (2669, 103)],
    [(2679, 107), (2682, 97.5), (2683, 97.5), (2686, 107)], [(2680, 104), (2685, 104)], [(2698, 98.5), (2694, 97), (2690, 98), (2689, 102), (2690, 106), (2694, 107.5), (2698, 106)],
    [(2701, 97.5), (2709, 97.5)], [(2705, 97.5), (2705, 107)]]  # fmt: skip
DISC = (11.2, 6.2)  # picture size, mm; the mark is 10.2 wide on the production drive
BLUE, RED = (16, 52, 124), (182, 34, 36)


def smooth(p, turn=50):
    """Curve through the traced points; real corners stay sharp."""
    n, out = len(p), []

    def corner(i):
        a = math.atan2(p[i][1] - p[i - 1][1], p[i][0] - p[i - 1][0])
        b = math.atan2(p[(i + 1) % n][1] - p[i][1], p[(i + 1) % n][0] - p[i][0])
        return abs((math.degrees(b - a) + 180) % 360 - 180) > turn

    for i in range(n):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % n], p[(i + 2) % n]
        a, d = (b if corner(i) else a), (c if corner((i + 1) % n) else d)
        for s in range(6):
            t = s / 6
            out.append(tuple(0.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t**3) for k in (0, 1)))
    return out


def straight(p):
    """Still -> unit square of the badge (bilinear inverse, the badge is almost flat on)."""
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = CORNERS
    out = []
    for x, y in p:
        u = v = 0.5
        for _ in range(12):
            lx, rx = x0 + (x3 - x0) * v, x1 + (x2 - x1) * v
            u = (x - lx) / (rx - lx)
            ty, by = y0 + (y1 - y0) * u, y3 + (y2 - y3) * u
            v = (y - ty) / (by - ty)
        out.append((u, v))
    return out


def badge():
    w, h = 27.8, 28.2
    k, rnd = 60, random.Random(603)
    im = art.Image.new("RGB", (round(w * k), round(h * k)))
    d = art.ImageDraw.Draw(im)
    metal = [tuple(int(c + v) for c in (158, 159, 160)) for v in (rnd.gauss(0, 13) for _ in range(im.height))]
    for y in range(im.height):
        d.line((0, y, im.width, y), fill=metal[y])
    for _ in range(5000):  # short brush strokes
        x, y, v = rnd.randrange(im.width), rnd.randrange(im.height), rnd.randint(126, 194)
        d.line((x, y, x + rnd.randint(60, 420), y), fill=(v, v, v))
    plain = im.copy()

    def poly(p, ink):
        d.polygon([(u * im.width, v * im.height) for u, v in straight(p)], fill=ink)

    def hole(p):
        m = art.Image.new("L", im.size, 0)
        art.ImageDraw.Draw(m).polygon([(u * im.width, v * im.height) for u, v in straight(p)], fill=255)
        im.paste(plain, (0, 0), m)

    for o, inner, ink in ((B_OUT, B_IN, BLUE), (E_OUT, E_IN, RED)):
        poly(smooth(o), ink)
        for q in inner:
            hole(smooth(q))
    poly(BAR[0], BLUE)
    poly(BAR[1], RED)
    d.text((straight([(1130, 1150)])[0][0] * im.width, straight([(1130, 1150)])[0][1] * im.height), "TM", font=art.font("Nimbus Roman:bold", 2.05 * k), fill=(226, 224, 220), anchor="ms")
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def relief(draw, w, h, k=20):
    """Lettering sunk into the plastic of the port bezel: shaded upper edge, lit lower edge, dark floor."""
    s = 2
    size = (round(w * k * s), round(h * k * s))
    m = art.Image.new("L", size, 0)
    draw(art.ImageDraw.Draw(m), k * s, m)
    o = round(0.16 * k * s)
    out = art.Image.new("RGBA", size, (0, 0, 0, 0))
    for dx, dy, c, a in ((o * 0.6, o, (124, 132, 158), 215), (-o * 0.6, -o, (10, 11, 19), 185)):
        lay = art.Image.new("RGBA", size, (*c, 0))
        sh = art.Image.new("L", size, 0)
        sh.paste(m, (round(dx), round(dy)))
        lay.putalpha(sh.point(lambda v, a=a: v * a // 255))
        out = art.Image.alpha_composite(out, lay)
    face = art.Image.new("RGBA", size, (48, 53, 71, 0))
    face.putalpha(m)
    return art.Image.alpha_composite(out, face).resize((size[0] // s, size[1] // s), art.Image.LANCZOS)


def word(s, cap=2.2):
    f = art.font("Nimbus Sans", cap / 0.72 * 40)
    w = f.getlength(s) / 40 + 1.2
    return relief(lambda d, k, m: d.text((m.width / 2, m.height / 2 + cap * k / 2), s, font=f, fill=255, anchor="ms"), w, cap + 1.6)


def bemark():
    """The outlined Be over its separate bar."""

    def draw(d, k, m):
        for p in M_LINES:
            q = [((x - 1628) / 8.6 * k + m.width / 2, (y - 714) / 8.6 * k + m.height / 2) for x, y in (smooth(p) if len(p) > 4 else p)]
            d.line([*q, q[0], q[1]], fill=255, width=round(0.36 * k), joint="curve")

    return relief(draw, *BEMARK)


def proud(m, k):
    """Moulded proud of the cream plastic: thin lit and shaded edges only. `m` is the mask, k its dots to the mm."""
    out = art.Image.new("RGBA", m.size, (0, 0, 0, 0))
    o = round(0.07 * k)
    for dx, c, a in ((o, (112, 104, 82), 210), (-o, (250, 246, 230), 230), (0, (206, 197, 170), 255)):
        lay, sh = art.Image.new("RGBA", m.size, (*c, 0)), art.Image.new("L", m.size, 0)
        sh.paste(m, (dx, dx))
        lay.putalpha(sh.point(lambda v, a=a: v * a // 255))
        out = art.Image.alpha_composite(out, lay)
    return out.resize((m.width // 2, m.height // 2), art.Image.LANCZOS)


def disc_mark():
    """COMPACT disc on the door of the CD-ROM drive."""
    k, (w, h) = 80, DISC
    m = art.Image.new("L", (round(w * k), round(h * k)), 0)
    d = art.ImageDraw.Draw(m)
    s = 10.2 / 125 * k
    for p, wide in [(q, 0.24) for q in ([*smooth(p, 80), p[0]] for p in D_LINES)] + [(p, 0.2) for p in D_STROKES]:
        d.line([((x - 2647) * s + m.width / 2, (y - 129) * s + m.height / 2) for x, y in p], fill=255, width=round(wide * k), joint="curve")
    return proud(m, k)


SIGN = 5.4  # square field of a small sign on the CD-ROM drive


def cd_sign(kind):
    """Headphones, rising wedge of the volume wheel, eject sign: the three marks of the CD-ROM drive."""
    k = 60
    m = art.Image.new("L", (round(SIGN * k),) * 2, 0)
    d = art.ImageDraw.Draw(m)
    q = lambda *p: [(x * k, y * k) for x, y in p]  # noqa: E731
    if kind == "phones":
        d.arc([*q((1.4, 1.1))[0], *q((4.0, 3.9))[0]], 160, 380, fill=255, width=round(0.3 * k))
        for x in (1.3, 3.5):
            d.rounded_rectangle([*q((x, 2.7))[0], *q((x + 0.7, 4.2))[0]], 0.25 * k, fill=255)
    elif kind == "wedge":
        p = q((0.4, 3.4), (5.0, 3.4), (5.0, 2.0))
        d.line([*p, p[0], p[1]], fill=255, width=round(0.2 * k), joint="curve")
    else:
        d.polygon(q((1.5, 2.9), (3.9, 2.9), (2.7, 1.5)), fill=255)
        d.rectangle([*q((1.5, 3.3))[0], *q((3.9, 3.7))[0]], fill=255)
    return proud(m, k)


def board_mark():
    """Be over a bar, etched into the green of the LED board."""
    k = 12
    im = art.Image.new("RGBA", (42 * k, 38 * k), (24, 74, 46, 0))
    d = art.ImageDraw.Draw(im)
    q = lambda p: [((x - 1628) / 275 * 42 * k + 21 * k, (y - 714) / 200 * 37 * k + 19 * k) for x, y in p]  # noqa: E731
    for i, p in enumerate(M_LINES):
        d.polygon(q(smooth(p) if len(p) > 4 else p), fill=(24, 74, 46, 0 if i in (1, 2, 4) else 235))
    return im


def label():
    """Silver approval label, 69 x 35 mm, wording and line breaks (and spelling) as on the machine."""
    w, h, k = 69.0, 35.0, 40
    rnd = random.Random(133)
    im = art.Image.new("RGB", (round(w * k), round(h * k)))
    d = art.ImageDraw.Draw(im)
    for y in range(im.height):
        v = rnd.gauss(0, 4)
        d.line((0, y, im.width, y), fill=(int(190 + v), int(189 + v), int(185 + v)))
    ink = (26, 26, 30)
    x0, x1 = 16.6, 65.6

    def t(x, y, s, size, spec="Nimbus Roman", a="ls", fit=None):
        f = art.font(spec, size * k)
        if fit:
            f = art.font(spec, size * k * fit * k / f.getlength(s))
        d.text((x * k, y * k), s, font=f, fill=ink, anchor=a)

    d.rectangle((x0 * k, 2.2 * k, x1 * k, 32.0 * k), outline=ink, width=round(0.22 * k))
    t(18.2, 5.6, "This Class (B) digital apparatus meets all requirements of the", 2, "Nimbus Roman:bold", fit=45.6)
    t(18.2, 7.8, "Canadian Interference-Causing Equipment Regulations.", 2, "Nimbus Roman:bold", fit=41.6)
    t(18.2, 11.7, "Cet appareil numénque de las classe (B) respecte toutes les", 2, "Nimbus Roman:bold", fit=43.2)
    t(18.2, 13.9, "exigences du Reglement sur le materiel brouilleur du Canada.", 2, "Nimbus Roman:bold", fit=45.6)
    t(48.2, 18.9, "Tested To Comply", 2.5, a="ms", fit=19.6)
    t(48.2, 22.1, "With FCC Standards", 2.5, a="ms", fit=21.6)
    t(41.4, 26.7, "FOR HOME OR OFFICE USE", 2.5, a="ms", fit=31.2)
    d.rectangle((27.4 * k, 27.6 * k, 55.5 * k, 31.2 * k), outline=ink, width=round(0.2 * k))
    t(41.4, 30.4, "BEI-2-603-133", 2.4, "Nimbus Sans", a="ms", fit=13.8)
    t(9.5, 24.4, "Be Inc.", 3.6, a="ms", fit=10)

    def arc(cx, cy, r, a0, a1, thick):
        d.arc(((cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k), a0, a1, fill=ink, width=round(thick * k))

    arc(8.0, 11.7, 4.5, 90, 270, 1.05)  # CE: two half rings and the bar of the E
    arc(15.0, 11.7, 4.5, 90, 270, 1.05)
    d.rectangle((11.0 * k, 11.2 * k, 14.4 * k, 12.2 * k), fill=ink)
    # FCC: an F whose arm runs into two nested Cs
    d.rectangle((21.6 * k, 15.9 * k, 22.3 * k, 21.4 * k), fill=ink)
    d.rectangle((21.6 * k, 15.9 * k, 25.4 * k, 16.5 * k), fill=ink)
    d.rectangle((21.6 * k, 18.3 * k, 23.6 * k, 18.9 * k), fill=ink)
    arc(26.2, 18.65, 2.75, 40, 320, 0.55)
    arc(26.6, 18.65, 1.6, 44, 316, 0.5)
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def leds():
    """Two load bars side by side behind clear strips, 4 x 150 mm at 20 px/mm, left one first: 16 cells each and
    a 17th, amber, at the bottom of the right one."""
    k, w, h = 20, 4.0, 150.0
    im = art.Image.new("RGB", (round(2 * w * k), round(h * k)), (52, 54, 48))
    d = art.ImageDraw.Draw(im)
    for side, first in ((0, 9), (1, 7)):  # first lit cell from the top
        x0 = side * w * k
        for i in range(16 + side):
            zc = 12.75 + 8.3 * i  # from the top
            for y in range(round((zc - 4.15) * k), min(im.height, round((zc + 4.15) * k))):
                q = max(0.0, 1 - abs(y / k - zc) / 4.15)
                c = (52 + 8 * q, 54 + 8 * q, 48 + 6 * q)
                if i >= first:
                    hot = q**0.7
                    c = (235, 120 + 70 * hot, 0) if i == 16 else (84 + 58 * hot, 176 + 48 * hot, 0)
                d.line((x0, y, x0 + w * k - 1, y), fill=tuple(int(v) for v in c))
    return im


def zinc():
    """Tile of galvanised steel: fine crystals."""
    rnd = random.Random(17)
    im = art.Image.new("L", (512, 512), 226)
    d = art.ImageDraw.Draw(im)
    for _ in range(26000):
        x, y, q, v = rnd.randrange(512), rnd.randrange(512), rnd.choice((1, 1, 2, 3)), rnd.randint(208, 248)
        d.polygon([(x, y), (x + q, y + rnd.randint(0, 1)), (x + rnd.randint(0, 1), y + q)], fill=v)
    return im.convert("RGB")


def din_face(key="l"):
    """5-pin DIN socket, 14 mm: insert in a dark gap, half circle of contact slits, key slot at `key` (viewer's side)."""
    k, c, s = 40, 7.0, (1 if key == "l" else -1)
    im = art.Image.new("RGB", (14 * k, 14 * k), (9, 9, 11))
    g = art.ImageDraw.Draw(im)
    disc = lambda r, ink: g.ellipse(((c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k), fill=ink)  # noqa: E731
    disc(5.8, (96, 95, 93))
    disc(5.65, (64, 63, 64))
    for a in (-90, -45, 0, 45, 90):
        ux, uy = s * math.cos(math.radians(a)), math.sin(math.radians(a))
        x, y = c + 3.9 * ux, c + 3.9 * uy
        for ln, wd, ink in ((1.55, 0.86, (108, 109, 115)), (1.4, 0.7, (4, 4, 5))):  # slits that point at the middle
            ring = [2 * math.pi * i / 24 for i in range(24)]
            g.polygon([((x + ux * ln * math.cos(t) - uy * wd * math.sin(t)) * k, (y + uy * ln * math.cos(t) + ux * wd * math.sin(t)) * k) for t in ring], fill=ink)
    disc(1.2, (8, 8, 9))
    x = c - s * 5.3
    g.rectangle(((x - 1.0) * k, (c - 1.15) * k, (x + 1.0) * k, (c + 1.15) * k), fill=(5, 5, 6))
    return im.resize((280, 280), art.Image.LANCZOS)


def small_din(holes, slots):
    """Mini-DIN socket, 9.6 mm: insert, contact holes, key, and the bright shield seen as broken arcs."""
    k, c = 60, 4.8
    im = art.Image.new("RGB", (576, 576), (12, 12, 14))
    g = art.ImageDraw.Draw(im)
    for i in range(8):
        g.arc(((c - 4.35) * k, (c - 4.35) * k, (c + 4.35) * k, (c + 4.35) * k), 45 * i + 7, 45 * i + 38, fill=(196, 193, 184), width=round(0.34 * k))
    g.ellipse(((c - 3.4) * k, (c - 3.4) * k, (c + 3.4) * k, (c + 3.4) * k), fill=(66, 66, 69))
    for x, z in holes:
        for r, dz, ink in ((0.68, 0.1, (104, 104, 108)), (0.56, 0, (4, 4, 5))):
            g.ellipse(((c + x - r) * k, (c - z + dz - r) * k, (c + x + r) * k, (c - z + dz + r) * k), fill=ink)
    for x, z, w, h in slots:
        g.rectangle(((c + x - w / 2) * k, (c - z - h / 2) * k, (c + x + w / 2) * k, (c - z + h / 2) * k), fill=(4, 4, 5))
    return im.resize((288, 288), art.Image.LANCZOS)


def scsi():
    im = art.Image.new("RGB", (35 * 20, 6 * 20), (30, 31, 34))
    d = art.ImageDraw.Draw(im)
    for i in range(25):
        x = (17.5 + (i - 12) * 1.27) * 20
        for y in (36, 84):
            d.rectangle((x - 7, y - 15, x + 7, y + 15), fill=(6, 6, 7))
            d.rectangle((x - 3, y - 15, x + 3, y - 9), fill=(120, 105, 66))
    return im


def cross():
    k, im = 40, art.Image.new("RGBA", (160, 160), (30, 30, 30, 0))
    d = art.ImageDraw.Draw(im)
    for w, h in ((0.52, 2.5), (2.5, 0.52)):
        d.rounded_rectangle((80 - w * k / 2, 80 - h * k / 2, 80 + w * k / 2, 80 + h * k / 2), 6, fill=(26, 26, 28, 255))
    return im.resize((80, 80), art.Image.LANCZOS)


def stamped():
    """MADE IN TAIWAN pressed into the blank slot covers."""
    f = art.font("Nimbus Sans", 4.0 * 40)
    m = art.Image.new("L", (44 * 40, 6 * 40), 0)
    art.ImageDraw.Draw(m).text((22 * 40, 4.5 * 40), "MADE IN TAIWAN", font=f, fill=255, anchor="ms", stroke_width=0)
    out = art.Image.new("RGBA", m.size, (0, 0, 0, 0))
    for o, c in ((-6, (70, 66, 58)), (6, (240, 236, 224))):
        lay = art.Image.new("RGBA", m.size, (*c, 0))
        sh = art.Image.new("L", m.size, 0)
        sh.paste(m, (o, o))
        sh.paste(0, (0, 0), m)
        lay.putalpha(sh.point(lambda v: v * 170 // 255))
        out = art.Image.alpha_composite(out, lay)
    return out.resize((44 * 16, 6 * 16), art.Image.LANCZOS)


def vga_face(w, h):
    """Blue socket of the display card, as in VP."""
    p = [((i - 2) * 2.29 + s, z, 0.55) for s, z in ((0.57, 1.98), (-0.57, 0), (0.57, -1.98)) for i in range(5)]
    return ports.face_art(w, h, p, bg=(40, 62, 160))


def print_rows(rows, face="Helvetica", ink=(62, 60, 56)):
    """Small print of the keyboard and the mouse, one word above the other."""
    f = art.font(face, 60)
    w = max(f.getlength(s) for s in rows)
    im = art.Image.new("RGBA", (round(w) + 12, 58 * len(rows) + 16), (*ink, 0))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(rows):
        d.text((im.width / 2, 48 + 58 * i), s, font=f, fill=(*ink, 255), anchor="ms")
    return im


def artwork(a):
    out = {}
    at, dt = art.Atlas(2048, 2048, bg=(30, 31, 34, 255), pad=6), art.Atlas(2048, 1024, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("label", label())
    put("din", din_face("l"))
    put("kbd", din_face("r"))
    put("badge", badge())
    for n, w in ((37, 55.8), (25, 39.3), (15, 25.6)):
        put(f"d{n}", ports.face_art(w, 8.7, ports.rows(n), bg=(46, 47, 51)))
    put("minidin", small_din([(-2.3, 1.3), (2.3, 1.3), (-2.3, -0.7), (2.3, -0.7)], [(0, -2.5, 2.4, 1.3), (0, 3.2, 1.9, 0.9)]))
    put("mouse", small_din([(-1.9, 1.6), (1.9, 1.6), (-2.4, -0.2), (2.4, -0.2), (-1.1, -2.2), (1.1, -2.2)], [(0, 1.3, 1.3, 2.0)]))
    put("scsi", scsi())
    put("vga", vga_face(17.3, 8.7))
    v = art.Image.new("RGB", (15 * 20, 8 * 20), (172, 32, 44))  # selector: red, "230" reading upwards
    art.ImageDraw.Draw(v).rectangle((70, 0, 112, 160), fill=(120, 20, 30))
    t = art.Image.new("RGB", (150, 90), (172, 32, 44))
    art.ImageDraw.Draw(t).text((75, 74), "230", font=art.font("Nimbus Sans:bold", 78), fill=(226, 206, 204), anchor="ms")
    v.paste(t.rotate(90, expand=True), (150, 5))
    put("v230", v)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/be_plates.png")
    for s, pic in (("bemark", bemark), ("boardmark", board_mark), ("disc", disc_mark)):  # the big ones first
        put(s, pic(), dt)
    for s in ("JOYSTICK 1", "JOYSTICK 2", "SERIAL 1", "SERIAL 2", "SERIAL 3", "SERIAL 4", "IR 1", "IR 2", "IR 3", "MOUSE", "GEEKPORT",
              "MIDI IN 1", "MIDI OUT 1", "MIDI IN 2", "MIDI OUT 2", "PHONES", "MIC", "LEFT", "RIGHT", "OUT", "IN"):  # fmt: skip
        put(s, word(s), dt)
    put("AUDIO", word("AUDIO", 2.9), dt)
    for s in ("phones", "wedge", "eject"):
        put("cd_" + s, cd_sign(s), dt)
    put("taiwan", stamped(), dt)
    put("cross", cross(), dt)
    for s, rows in (("l_num", ("Num", "Lock")), ("l_caps", ("Caps", "Lock")), ("l_scroll", ("Scroll", "Lock"))):
        put(s, print_rows(rows), dt)
    put("microsoft", print_rows(("Microsoft",), "Helvetica Neue:bold:italic"), dt)
    dt.im.save(f"{a}/be_decals.png")

    import keyboard as kb

    from machines import bebox_desk

    out["keys"] = kb.legends(bebox_desk.keys(), f"{a}/be_keys.png", (58, 57, 54), "Helvetica", bebox_desk.TOP, 9.0, (2048, 1536))
    zinc().save(f"{a}/be_zinc.png")
    leds().save(f"{a}/be_leds.png")
    return out
