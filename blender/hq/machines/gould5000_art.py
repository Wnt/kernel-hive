"""Printed matter of the Gould 5000: the maker's mark, the model number, the colours of the switches, the blank paper."""

import math

import art
import ports

LIGHT = (233, 234, 230)

# Outlines traced from the large mark at the foot of Gould's advertisement (Modern Data, August 1973), in its own units, y down.
# Each entry: outer outline, then holes.
MARK = [
    [[(19, 170), (208, 170), (208, 285), (19, 285)]],
    [[(148, 60), (269, 60), (269, 171), (383, 171), (383, 287), (268, 287), (268, 401), (143, 401), (296, 230)]],
    [[(740, 427), (771, 424), (795, 418), (813, 409), (823, 399), (826, 392), (828, 379), (828, 285), (723, 285), (723, 313), (766, 314), (773, 317),
      (776, 345), (773, 370), (765, 385), (757, 392), (749, 395), (735, 398), (709, 399), (685, 393), (677, 386), (670, 377), (667, 368), (664, 346),
      (662, 255), (665, 228), (669, 214), (675, 205), (683, 198), (697, 193), (725, 191), (751, 196), (763, 203), (773, 215), (776, 229), (777, 264),
      (828, 264), (828, 229), (824, 208), (818, 195), (805, 183), (795, 177), (770, 170), (726, 169), (675, 169), (655, 173), (641, 178), (634, 182),
      (625, 190), (620, 198), (616, 206), (610, 236), (608, 261), (608, 322), (612, 369), (618, 393), (627, 406), (635, 414), (652, 422), (686, 427)]],
    [[(998, 427), (1042, 426), (1066, 421), (1079, 415), (1091, 407), (1102, 392), (1107, 372), (1110, 322), (1109, 253), (1107, 236), (1103, 215),
      (1096, 200), (1088, 190), (1068, 177), (1054, 174), (1021, 169), (980, 169), (956, 171), (930, 175), (914, 182), (903, 190), (894, 201), (889, 215),
      (884, 260), (884, 309), (888, 368), (890, 380), (895, 393), (901, 402), (910, 410), (918, 414), (933, 420), (950, 424), (974, 427)],
     [(1005, 402), (978, 401), (964, 395), (956, 389), (947, 374), (941, 346), (939, 261), (942, 227), (947, 214), (955, 206), (964, 201), (980, 196),
      (1001, 195), (1020, 197), (1034, 202), (1044, 209), (1048, 214), (1051, 222), (1054, 236), (1056, 306), (1053, 370), (1047, 385), (1039, 393), (1021, 399)]],
    [[(1295, 429), (1337, 424), (1351, 418), (1364, 409), (1371, 399), (1374, 392), (1376, 374), (1377, 306), (1376, 170), (1326, 170), (1324, 344),
      (1322, 371), (1317, 384), (1307, 393), (1298, 396), (1285, 399), (1266, 400), (1251, 398), (1234, 392), (1225, 384), (1220, 370), (1217, 283),
      (1216, 170), (1163, 170), (1164, 368), (1167, 394), (1173, 403), (1181, 410), (1190, 415), (1206, 421), (1252, 428)]],
    [[(1611, 421), (1611, 395), (1502, 392), (1496, 388), (1494, 380), (1493, 346), (1492, 170), (1438, 170), (1438, 421)]],
    [[(1786, 423), (1807, 420), (1827, 411), (1833, 406), (1839, 398), (1845, 385), (1848, 376), (1851, 345), (1852, 276), (1848, 225), (1845, 212),
      (1839, 196), (1832, 188), (1818, 178), (1796, 172), (1767, 170), (1640, 170), (1640, 422)],
     [(1756, 394), (1704, 394), (1695, 392), (1692, 388), (1690, 376), (1689, 216), (1691, 202), (1695, 198), (1714, 196), (1758, 197), (1771, 199),
      (1778, 202), (1783, 206), (1788, 212), (1792, 221), (1797, 259), (1798, 306), (1797, 333), (1793, 368), (1787, 380), (1781, 386), (1769, 392)]],
]  # fmt: skip
MARK_BOX = (19, 60, 1852, 429)

# "5000" from the front of the machine in the same advertisement; x and y have different scales there, see NUMBER_TALL.
FIVE = [(172, 117), (404, 117), (391, 180), (240, 184), (229, 214), (262, 203), (300, 205), (343, 217), (379, 245), (400, 280), (403, 303), (393, 339),
        (368, 369), (336, 389), (298, 401), (244, 407), (201, 406), (160, 396), (135, 378), (119, 352), (114, 316), (193, 311), (203, 331), (223, 345), (245, 347),
        (272, 342), (293, 326), (303, 302), (295, 281), (274, 269), (246, 266), (222, 271), (204, 284), (130, 284)]  # fmt: skip
ZEROS = (584, 920, 1258)
NUMBER_BOX = (112, 110, 1420, 412)
NUMBER_TALL = 1.318  # the ad looks down on the front, so heights are foreshortened


def smooth(pts, sharp, n=6):
    """Closed Catmull-Rom curve that keeps the corners listed in `sharp`."""
    out, m = [], len(pts)
    for i in range(m):
        a, b, c, d = (pts[(i + j) % m] for j in (-1, 0, 1, 2))
        if i in sharp:
            a = b
        if (i + 1) % m in sharp:
            d = c
        if i in sharp and (i + 1) % m in sharp:
            out.append(b)
            continue
        for s in range(n):
            t = s / n
            out.append(tuple(0.5 * (2 * q + (r - p) * t + (2 * p - 5 * q + 4 * r - v) * t * t + (3 * q - p - 3 * r + v) * t**3)
                             for p, q, r, v in zip(a, b, c, d, strict=True)))  # fmt: skip
    return out


def ink(shapes, box, w, tall=1.0, ss=4):
    """Shapes as light see-through ink, w pixels wide."""
    x0, y0, x1, y1 = box
    k = w * ss / (x1 - x0)
    size = (w * ss, round((y1 - y0) * k * tall))
    mask = art.Image.new("L", size, 0)
    for outer, *holes in shapes:
        one = art.Image.new("L", size, 0)
        d = art.ImageDraw.Draw(one)
        for pts, v in ((outer, 255), *((h, 0) for h in holes)):
            d.polygon([((x - x0) * k, (y - y0) * k * tall) for x, y in pts], fill=v)
        mask.paste(255, (0, 0), one)
    mask = mask.resize((w, round(size[1] / ss)), art.Image.LANCZOS)
    im = art.Image.new("RGBA", mask.size, (*LIGHT, 0))
    im.putalpha(mask)
    return im


def corners(pts, least=38):
    """Points where the outline turns by more than `least` degrees."""
    out = set()
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        t = math.degrees(math.atan2(b[1] - p[1], b[0] - p[0]) - math.atan2(p[1] - a[1], p[0] - a[0]))
        if abs((t + 180) % 360 - 180) > least:
            out.add(i)
    return out


def mark(w=2000):
    return ink([[smooth(p, corners(p)) for p in s] for s in MARK], MARK_BOX, w)


def zero(cx, cy, a, b, lean, n=72):
    out = []
    for i in range(n):
        t = 2 * math.pi * i / n
        c, s = math.cos(t), math.sin(t)
        x = a * math.copysign(abs(c) ** 0.9, c)
        y = b * math.copysign(abs(s) ** 0.9, s)
        out.append((cx + x - lean * y, cy + y))
    return out


def number(w=1300):
    shapes = [[smooth(FIVE, {0, 1, 2, 3, 4, 20, 21, 32, 33})]]
    shapes += [[zero(x, 261, 151, 149, 0.27), zero(x + 2, 259, 67, 85, 0.32)] for x in ZEROS]
    return ink(shapes, NUMBER_BOX, w, NUMBER_TALL)


def outline(w, h, k=8):
    """Thin light line round the strip above the switches; its print cannot be read, so it is left out."""
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*LIGHT, 0))
    art.ImageDraw.Draw(im).rectangle((3, 3, im.width - 4, im.height - 4), outline=(150, 152, 150, 255), width=4)
    return im


# colour patches of the print sheet
FLAT = {"black": (26, 26, 28), "key": (58, 58, 61), "keylow": (44, 44, 47), "lit": (190, 188, 178), "half": (122, 121, 117), "ridge": (134, 133, 128),
        "slit": (12, 12, 13), "paper": (238, 236, 226), "tyre": (34, 34, 36), "zinc": (148, 149, 147)}  # fmt: skip


def artwork(a, layout):
    out = {}
    dec = art.Atlas(2048, 1024)
    for n, im in (
        ("logo", mark()),
        ("number", number()),
        ("strip", outline(layout.STRIP[1] - layout.STRIP[0], layout.STRIP[3] - layout.STRIP[2])),
    ):
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/g5_decals.png")
    sheet = art.Atlas(1024, 256, bg=(26, 26, 28, 255))
    w, h, _ = ports.DSUB[25]
    im = ports.face_art(w + 0.4, h + 0.4, ports.rows(25))
    out["db25"] = [sheet.add(im), im.width / im.height]
    patch = {}
    for n, c in FLAT.items():
        r = sheet.add(art.Image.new("RGB", (18, 18), c))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    out["flat"] = patch
    sheet.im.convert("RGB").save(f"{a}/g5_print.png")
    art.Image.new("RGB", (16, 16), FLAT["paper"]).save(f"{a}/g5_paper.png")
    return out
