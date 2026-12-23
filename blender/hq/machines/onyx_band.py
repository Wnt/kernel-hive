"""The purple band of the Onyx, drawn after a rectified photo of a real rack (onyx.sources.md, "Band").

Coordinates are those of the rectified photo: 3 units a millimetre, u from x = -345 mm, v down from 934 mm above
the floor. Shapes are traced by eye from it; the fine grain of the rock is random, in the photo's direction.
"""

import math

import art

from machines import onyx_marks

U0, V0, U1, V1 = 9, 12, 2061, 408  # the band's edges: x -342..342, 930..798 mm up
S = 2  # pixels a unit while drawing
INK = (14, 10, 34)

# Network of white lines on the dark dome: (from, to, strength)
NET = (
    ((476, 12), (535, 40), 120), ((535, 40), (625, 82), 170), ((535, 40), (640, 12), 70), ((440, 78), (535, 40), 60), ((427, 12), (424, 80), 50),
    ((531, 12), (533, 78), 130), ((632, 12), (636, 78), 110), ((734, 12), (738, 78), 190), ((640, 82), (738, 18), 220), ((700, 6), (838, 62), 235),
    ((838, 10), (838, 78), 235), ((838, 62), (925, 101), 250), ((820, 74), (838, 62), 220), ((838, 62), (900, 12), 190), ((925, 12), (922, 101), 240),
    ((868, 142), (925, 101), 210), ((925, 101), (1005, 28), 235), ((925, 101), (992, 132), 255), ((922, 101), (917, 192), 235), ((968, 8), (1005, 28), 240),
    ((1005, 28), (1064, 62), 255), ((1005, 28), (1022, 12), 200), ((1005, 28), (996, 60), 90), ((996, 80), (988, 165), 200), ((992, 132), (1064, 62), 210), ((1064, 62), (1092, 34), 170),
    ((1064, 62), (1092, 78), 160), ((992, 132), (1050, 152), 250), ((917, 192), (992, 132), 210), ((868, 178), (917, 192), 235), ((917, 192), (955, 207), 240),
    ((868, 232), (917, 192), 200), ((917, 192), (907, 272), 215), ((868, 266), (930, 274), 190), ((930, 250), (972, 214), 110), ((907, 272), (872, 300), 120),
    ((1064, 14), (1052, 145), 70), ((654, 376), (654, 406), 180), ((735, 376), (735, 406), 180), ((735, 380), (800, 384), 130), ((600, 392), (654, 380), 120), ((654, 380), (735, 380), 60),
)  # fmt: skip
STARS = ((1005, 28), (925, 101), (992, 132), (917, 192), (838, 62), (738, 18), (1064, 62), (907, 272))
# Edge of the dome, its shadow falls to the left of it
EDGE = ((1132, 12), (1122, 60), (1100, 130), (1080, 185), (1040, 232), (1002, 256), (960, 292), (914, 338), (872, 352), (840, 384), (790, 408))
# Black clefts in the rock
CLEFTS = (
    ((1122, 52), (1140, 68), (1163, 84), (1186, 104), (1205, 122), (1222, 118), (1238, 134), (1252, 156), (1268, 176), (1292, 194), (1308, 208), (1330, 226),
     (1352, 226), (1368, 250), (1384, 270), (1408, 290), (1398, 296), (1380, 276), (1366, 264), (1346, 266), (1334, 238), (1312, 222), (1284, 208), (1258, 180), (1236, 166), (1214, 156),
     (1192, 136), (1172, 106), (1150, 98), (1130, 84), (1112, 66)),
    ((1048, 236), (1066, 226), (1086, 248), (1102, 274), (1124, 292), (1148, 316), (1168, 344), (1196, 348), (1212, 360), (1222, 382), (1240, 400), (1206, 400),
     (1194, 376), (1176, 366), (1156, 342), (1134, 316), (1112, 292), (1088, 284), (1070, 262), (1054, 252)),
    ((890, 352), (906, 352), (918, 366), (938, 376), (952, 396), (988, 400), (988, 403), (950, 404), (936, 384), (908, 378)),
    ((868, 142), (876, 146), (892, 168), (918, 194), (952, 232), (944, 230), (912, 196), (886, 172), (868, 156)),
    ((1370, 10), (1384, 17), (1412, 18), (1420, 26), (1434, 27), (1424, 30), (1408, 22), (1384, 22), (1366, 12)),
    ((1410, 316), (1426, 312), (1444, 326), (1462, 320), (1478, 330), (1474, 336), (1456, 338), (1442, 342), (1424, 326)),
)  # fmt: skip
LINES = (
    ((990, 284), (1056, 330), (1132, 402)), ((1030, 296), (1100, 340), (1168, 392)), ((1090, 324), (1124, 344)), ((1150, 222), (1196, 254), (1240, 296)),
    ((1284, 322), (1324, 356), (1376, 398)), ((1246, 28), (1282, 62), (1330, 92), (1420, 124)), ((1354, 20), (1390, 74), (1446, 126)), ((1262, 24), (1310, 30)), ((1296, 74), (1332, 76)),
    ((1200, 34), (1250, 40)), ((1256, 208), (1282, 216)), ((1420, 112), (1452, 114)),
)  # fmt: skip
GEM = ((1978, 26), (2052, 212), (2060, 364), (1990, 372), (1836, 390), (1800, 330), (1762, 250), (1752, 160), (1836, 96), (1930, 52))
GEM_CLEFTS = (
    ((1894, 122), (1916, 132), (1934, 156), (1948, 190), (1940, 186), (1922, 172), (1908, 162), (1898, 142)),
    ((2008, 212), (2020, 230), (2046, 244), (2050, 270), (2056, 294), (2030, 276), (2022, 250)),
    ((1856, 318), (1882, 332), (1902, 356), (1930, 372), (1926, 378), (1900, 368), (1880, 344)),
    ((1812, 200), (1836, 240), (1862, 268), (1880, 266), (1896, 290), (1916, 304), (1936, 306), (1968, 340), (1962, 338), (1938, 314), (1914, 314), (1888, 292), (1876, 274), (1856, 270), (1830, 242)),
    ((1774, 150), (1788, 158), (1812, 190), (1804, 186), (1786, 166)), ((1846, 98), (1862, 100), (1876, 94), (1862, 106), (1840, 110)),
)  # fmt: skip


def _noise(w, h, angle, long, across, seed):
    """Streaked noise 0..1 along `angle` degrees."""
    import numpy as np

    rng = np.random.default_rng(seed)
    fy, fx = np.meshgrid(np.fft.fftfreq(h), np.fft.fftfreq(w), indexing="ij")
    c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    a, b = fx * c + fy * s, -fx * s + fy * c
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w))) * np.exp(-((a * long) ** 2 + (b * across) ** 2) * 6)).real
    return (n - n.mean()) / n.std()


def band(ppm):
    import numpy as np

    Image, Draw = art.Image, art.ImageDraw.Draw
    from PIL import ImageFilter

    w, h = (U1 - U0) * S, (V1 - V0) * S

    def q(p):
        return ((p[0] - U0) * S, (p[1] - V0) * S)

    def mask(polys=(), lines=(), width=1.0, blur=0.0, val=255):
        im = Image.new("L", (w, h), 0)
        d = Draw(im)
        for p in polys:
            d.polygon([q(a) for a in p], fill=val)
        for p in lines:
            d.line([q(a) for a in p], fill=val, width=round(width * S), joint="curve")
        return im.filter(ImageFilter.GaussianBlur(blur * S)) if blur else im

    def arr(im):
        return np.asarray(im).astype(float) / 255

    def lay(rgb, colour, m):
        return rgb + (np.array(colour, float) - rgb) * m[..., None]

    v, u = np.mgrid[0:h, 0:w].astype(float)
    u, v = u / S + U0, v / S + V0
    rgb = np.zeros((h, w, 3)) + np.array((130, 88, 200.0))
    rgb = lay(rgb, (126, 98, 212), np.clip((u - 480) / 420, 0, 1) * 0.85)
    rgb = lay(rgb, (136, 106, 220), np.clip((u - 1440) / 160, 0, 1))
    # faint red flecks on the plain violet
    rng = np.random.default_rng(5)
    for x, y, r in ((160, 45, 11), (240, 22, 10), (322, 142, 12), (356, 200, 10), (262, 200, 9), (290, 282, 11), (355, 240, 14), (380, 326, 10), (190, 92, 6), (118, 78, 7),
                    (262, 95, 9), (330, 172, 12), (318, 122, 8), (225, 160, 7), (300, 66, 6), (392, 170, 9), (150, 235, 5), (536, 30, 18), (735, 16, 14), (340, 390, 8), (560, 392, 14)):  # fmt: skip
        d = np.exp(-(((u - x) / r / 1.5) ** 2 + ((v - y) / r) ** 2) * 1.2)
        rgb = lay(rgb, (214, 84, 158), d * 0.55)
    # rock to the right of the dome
    outline = [*EDGE, (1240, 408), (1500, 408), (1520, 330), (1500, 200), (1500, 12)]
    rock = arr(mask([outline], blur=1.2)) * (1 - np.clip((u - 1390) / 130, 0, 1))
    g = _noise(w, h, 10, 70, 12, 1) * 0.75 + _noise(w, h, 40, 90, 12, 2) * 0.4 + _noise(w, h, 0, 9, 7, 3) * 0.45
    low = np.clip((v - 230) / 120, 0, 1) * np.clip((1240 - u) / 200, 0, 1)
    tone = np.array((118, 98, 212.0)) + np.array((26, 22, 26.0)) * g[..., None]
    tone = tone + (np.array((112, 104, 206.0)) + np.array((34, 32, 30.0)) * _noise(w, h, 0, 11, 7, 4)[..., None] - tone) * low[..., None]
    rgb = rgb + (tone - rgb) * rock[..., None]
    rgb = lay(rgb, (62, 48, 130), arr(mask(lines=LINES, width=3.2, blur=1.1)) * 0.75 * rock)
    rgb = lay(rgb, (176, 160, 240), arr(mask(lines=[[(a + 3, b - 6) for a, b in p] for p in LINES], width=3, blur=1.4)) * 0.45 * rock)
    # the dome: its rim falls into shadow
    dome = arr(mask([[(U0, V0), *EDGE, (U0, V1)]], blur=0.8))
    shade = arr(mask(lines=[EDGE], width=84, blur=20)) * dome
    rgb = lay(rgb, (56, 54, 100), np.clip(shade * 1.2, 0, 0.88))
    rgb = lay(rgb, (24, 24, 34), arr(mask([((1010, 12), (1056, 12), (1050, 62), (1050, 150), (1036, 148), (1034, 78), (1012, 44))], blur=2)) * dome)
    rgb = lay(rgb, (24, 24, 50), arr(mask(lines=[EDGE], width=13, blur=2.2)) * 0.8)
    ink = np.zeros((h, w))
    for a, b, k in NET:
        ink = np.maximum(ink, arr(mask(lines=[(a, b)], width=4.6, blur=0.9, val=k)))
    for x, y in STARS:
        ink = np.maximum(ink, np.exp(-(((u - x) / 5) ** 2 + ((v - y) / 4) ** 2)))
    rgb = lay(rgb, (240, 232, 255), np.clip(ink, 0, 1) * dome)
    rgb = lay(rgb, INK, arr(mask(CLEFTS, blur=0.8)))
    # stars in the plain field on the right
    for _ in range(46):
        x, y = rng.uniform(1450, 1610), rng.uniform(20, 400)
        rgb = lay(rgb, (196, 176, 250), np.exp(-(((u - x) / 2.6) ** 2 + ((v - y) / 2.6) ** 2)) * rng.uniform(0.25, 0.8))
    # the block of pink stone
    gem = arr(mask([GEM], blur=3.5))
    n = _noise(w, h, 50, 60, 16, 7) * 0.7 + _noise(w, h, 0, 9, 9, 8) * 0.45 + _noise(w, h, 0, 60, 60, 9) * 0.4
    pink = np.array((222, 134, 236.0)) + np.array((14, -22, -14.0)) * n[..., None]
    edge = np.clip((u - 1900) / 120, 0, 1) * np.clip((270 - v) / 60, 0, 1)
    pink = lay(pink, (238, 108, 200), np.clip(edge * (0.45 + 0.4 * n), 0, 0.8))
    pink = lay(pink, (206, 146, 250), np.clip((1850 - u) / 60, 0, 1) * np.clip((v - 250) / 50, 0, 1))
    rgb = rgb + (pink - rgb) * gem[..., None]
    rgb = lay(rgb, (238, 72, 150), np.exp(-(((u - 2030) / 48) ** 2 + ((v - 340) / 15) ** 2)) * 0.95)
    # three light beams
    for y0, y1, t0, t1, end, mid, tail in ((95, 134, 62, 160, 1850, (255, 118, 216), (216, 112, 206)), (195, 233, 168, 264, 1810, (126, 216, 198), (128, 178, 214)),
                                           (297, 335, 276, 362, 1790, (170, 226, 252), (160, 170, 252))):  # fmt: skip
        m = arr(mask([((1578, y0 + 3), (1590, y0), (1640, y0 - 6), (1750, t0), (end, t0 - 8), (end, t1 + 4), (1750, t1), (1640, y1 + 6), (1590, y1), (1578, y1 - 3))], blur=2.6))
        fade = np.clip((end - u) / (end - 1700), 0, 1) ** 0.9
        colour = np.zeros((h, w, 3)) + np.array(mid, float)
        colour = lay(colour, tail, np.clip((u - 1700) / 90, 0, 1))
        colour = lay(colour, (250, 246, 255), np.clip((1640 - u) / 48, 0, 1) * (0.75 if y0 < 100 else 0.95))
        rgb = rgb + (colour - rgb) * (m * fade)[..., None]
    # the polished ball in the stone, lit from the left
    cx, cy, rx, ry = 1880, 232, 80, 84
    d2 = ((u - cx) / rx) ** 2 + ((v - cy) / ry) ** 2
    ball = np.clip((1.02 - d2) * 14, 0, 1)
    body = np.zeros((h, w, 3)) + np.array((230, 158, 238.0))
    body = lay(body, (244, 176, 208), np.exp(-(((u - 1905) / 44) ** 2 + ((v - 268) / 40) ** 2)) * 0.8)
    body = lay(body, (208, 178, 250), np.exp(-(((u - 1880) / 24) ** 2 + ((v - 200) / 26) ** 2)) * 0.8)
    body = lay(body, (255, 250, 240), np.clip((1856 - u + (232 - v) * 0.10) / 34, 0, 1))
    body = lay(body, (206, 240, 160), np.exp(-(((u - 1812) / 16) ** 2 + ((v - 228) / 34) ** 2)))
    body = lay(body, (120, 84, 150), np.exp(-(((u - 1946) / 9) ** 2 + ((v - 284) / 26) ** 2)) * 0.8)
    rgb = rgb + (body - rgb) * ball[..., None]
    rgb = lay(rgb, (30, 8, 40), arr(mask(GEM_CLEFTS, blur=0.8)))
    rgb = lay(rgb, (60, 70, 130), arr(mask(lines=[((1746, 166), (1776, 190), (1800, 206)), ((1772, 218), (1794, 242), (1806, 272))], width=4, blur=1.4)) * 0.7)
    # lettering with its black shadow
    letters = Image.new("L", (w, h), 0)
    d = Draw(letters)
    for on, pts in onyx_marks.ONYX:
        d.polygon([q((1035 + x * 0.3, y * 0.3)) for x, y in pts], fill=255 if on else 0)
    for i, c in enumerate("10000"):  # wide, heavy figures; the photo gives their places and size
        x, y = (1107, 1181, 1261, 1341, 1419)[i], 299
        if i:
            d.ellipse([*q((x - 17, y - 14)), *q((x + 17, y + 14))], fill=255)
            d.ellipse([*q((x - 6.5, y - 6.5)), *q((x + 6.5, y + 6.5))], fill=0)
        else:
            d.polygon([q(p) for p in ((x - 14, y - 6), (x - 3, y - 14), (x + 9, y - 14), (x + 9, y + 15), (x - 3, y + 15), (x - 3, y - 4), (x - 14, y - 1))], fill=255)
    let = arr(letters.filter(ImageFilter.GaussianBlur(2.2)).point(lambda k: min(255, max(0, (k - 96) * 4))))
    rgb = lay(rgb, INK, np.roll(np.roll(let, 6 * S // 1, 0), 5 * S, 1) * 0.9)
    rgb = lay(rgb, (252, 250, 255), let)
    corner = Image.new("L", (w, h), 255)  # the band's right corners are rounded, about 6 mm
    Draw(corner).rounded_rectangle((-60 * S, 0, w - 1, h - 1), 18 * S, fill=0)
    rgb = lay(rgb, (20, 19, 20), arr(corner))
    out = Image.fromarray(rgb.clip(0, 255).astype("uint8"))
    return out.resize((round(684 * ppm), round(132 * ppm)), Image.LANCZOS)
