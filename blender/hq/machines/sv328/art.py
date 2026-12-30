"""Printed matter of the Spectravideo SV-328, its modulator and power supply (Pillow only; no photo is used).
The SPECTRAVIDEO word mark and the "SV 328" of the badge are outlines traced point by point from a squared-up
photo of the badge (128105473682/11), in fortieths of a millimetre; everything else is set type. Table: sources.md."""

import math

import art

HELV, BOLD, NARROW = "Nimbus Sans", "Nimbus Sans:bold", "Nimbus Sans Narrow:bold"
SLIM = "Nimbus Sans Narrow"
WHITE, BLACK, SILVER = (226, 224, 218), (24, 24, 27), (172, 172, 174)
DARK, LIGHT, MID = (74, 73, 73), (142, 142, 139), (82, 80, 80)  # key plastics: dark, light; MID the plain blocks
INK = (232, 230, 222)
SWATCH = {"void": "#060607", "black": "#17171a", "soft": "#232326", "rubber": "#1c1c1e", "lead": "#18181a", "nickel": "#b9b8b2", "tin": "#a9a69c",
          "screw": "#77736a", "green": "#175c38", "pcb": "#b8ab86", "finger": "#80735a", "cream": "#d9d5ca", "red": "#8f1f2c", "pin": "#cfcabd", "shaft": "#2e2d2b", "groove": "#7b766c",
          "din": "#20232f", "dinface": "#5d5e60", "teal": "#10545e", "brass": "#a98d4e", "ledoff": "#3c1219", "white": "#dcd9d0"}  # fmt: skip

# --- the word mark: x to the right, y down, 40 units a millimetre on the badge -----------------------------------
WORD = [
    [(52, 157), (205, 155), (220, 163), (238, 208), (157, 211), (172, 235), (265, 232), (275, 240), (323, 340), (316, 349), (200, 349), (185, 340),
     (170, 312), (258, 312), (243, 283), (146, 283), (136, 275)],
    [(236, 156), (370, 153), (385, 162), (428, 265), (422, 278), (372, 278), (393, 338), (386, 348), (355, 348), (341, 338)],
    [(393, 155), (525, 153), (537, 160), (549, 200), (543, 207), (470, 208), (482, 233), (525, 233), (537, 243), (542, 268), (534, 277), (503, 277),
     (516, 310), (585, 312), (596, 325), (600, 340), (593, 348), (491, 348), (478, 338)],
    [(550, 155), (680, 153), (692, 162), (699, 200), (694, 207), (620, 208), (650, 310), (722, 310), (733, 322), (738, 340), (731, 348), (629, 348),
     (615, 338)],
    [(705, 155), (842, 153), (850, 160), (856, 200), (850, 206), (821, 206), (837, 335), (830, 347), (805, 347), (795, 337), (765, 207), (732, 207),
     (720, 198)],
    [(866, 153), (1003, 152), (1014, 160), (1018, 250), (1012, 262), (1000, 275), (1013, 338), (1006, 348), (982, 348), (968, 340), (936, 282),
     (931, 338), (924, 348), (898, 348), (888, 338)],
    [(1030, 155), (1178, 153), (1184, 163), (1166, 335), (1158, 347), (1132, 347), (1124, 338), (1126, 278), (1080, 278), (1076, 335), (1068, 347),
     (1042, 347), (1035, 335)],
    [(1200, 153), (1240, 152), (1250, 160), (1237, 290), (1304, 160), (1312, 153), (1360, 152), (1368, 162), (1268, 340), (1256, 348), (1190, 348),
     (1180, 338)],
    [(1388, 153), (1430, 152), (1438, 162), (1368, 340), (1358, 348), (1330, 348), (1321, 335)],
    [(1462, 154), (1585, 152), (1598, 160), (1602, 178), (1535, 330), (1513, 347), (1420, 348), (1410, 338)],
    [(1635, 153), (1778, 153), (1788, 165), (1778, 198), (1768, 203), (1668, 203), (1659, 228), (1720, 228), (1729, 240), (1715, 270), (1705, 275),
     (1636, 277), (1624, 310), (1690, 310), (1698, 320), (1693, 342), (1685, 347), (1572, 347), (1562, 335)],
    [(1812, 154), (1975, 152), (1984, 163), (1980, 175), (1870, 338), (1858, 347), (1725, 347), (1716, 335)],
]  # fmt: skip
HOLES = [
    [(325, 208), (350, 208), (362, 235), (338, 235)], [(931, 204), (970, 204), (972, 229), (935, 231)], [(1080, 205), (1136, 205), (1134, 230), (1080, 230)],
    [(1502, 202), (1538, 202), (1543, 212), (1510, 295), (1500, 302), (1465, 302)], [(1845, 200), (1912, 200), (1850, 298), (1842, 303), (1793, 302)],
]  # fmt: skip
LINES = [[(232, 384), (1822, 384), (1802, 418), (250, 418)], [(262, 430), (1792, 430), (1774, 456), (278, 456)], [(286, 464), (1768, 464), (1748, 492), (304, 492)]]
RAINBOW = ((158, 74, 150), (178, 118, 84), (186, 190, 104))


def mark_layer(size, k, dx, dy, lines=True, tm=True):
    """The mark as an 8-bit mask; k pixels a unit, moved by dx, dy units."""
    im = art.Image.new("L", size, 0)
    d = art.ImageDraw.Draw(im)
    to = lambda p: [((x + dx) * k, (y + dy) * k) for x, y in p]  # noqa: E731
    for p in WORD:
        d.polygon(to(p), fill=255)
    for p in HOLES:
        d.polygon(to(p), fill=0)
    if lines:
        for p in LINES:
            d.polygon(to(p), fill=255)
    if tm:
        d.text(((1912 + dx) * k, (347 + dy) * k), "TM", font=art.font(HELV, 40 * k), fill=255, anchor="ls")
    return im


def number(d, k, ox, oy, fill, back):
    """SV 328 as on the badge; drawing units of 1/52 mm with the origin at the plate's (2080, 100)."""

    def rr(x0, y0, x1, y1, r, corners, c):
        d.rounded_rectangle([(ox + v) * k if i % 2 == 0 else (oy + v) * k for i, v in enumerate((x0, y0, x1, y1))], r * k, fill=c, corners=corners)

    left, right, none, every = (True, False, False, True), (False, True, True, False), (False,) * 4, (True,) * 4
    # S
    rr(45, 115, 300, 325, 92, left, fill)
    rr(300, 115, 420, 182, 0, none, fill)
    rr(230, 262, 380, 467, 92, right, fill)
    rr(65, 402, 240, 467, 0, none, fill)
    rr(135, 182, 420, 262, 24, left, back)
    rr(40, 325, 285, 402, 28, right, back)
    d.polygon([((ox + x) * k, (oy + y) * k) for x, y in ((345, 182), (330, 150), (400, 115), (420, 115), (522, 372), (625, 115), (708, 115), (565, 467), (482, 467), (362, 182))], fill=fill)
    # 3
    rr(825, 115, 1122, 318, 84, right, fill)
    rr(832, 262, 1122, 467, 86, right, fill)
    rr(800, 182, 1032, 262, 24, right, back)
    rr(800, 325, 1035, 402, 24, right, back)
    rr(800, 182, 862, 402, 0, none, back)
    # 2
    rr(1140, 115, 1300, 182, 0, none, fill)
    rr(1290, 115, 1450, 325, 88, right, fill)
    rr(1143, 262, 1310, 467, 84, (True, False, False, False), fill)
    rr(1300, 402, 1450, 467, 0, none, fill)
    rr(1300, 182, 1362, 262, 24, right, back)
    rr(1130, 182, 1330, 262, 0, none, back)
    rr(1228, 325, 1470, 402, 24, (True, False, False, False), back)
    # 8
    rr(1468, 115, 1800, 318, 84, every, fill)
    rr(1470, 262, 1802, 467, 90, every, fill)
    rr(1558, 182, 1712, 262, 24, every, back)
    rr(1558, 325, 1715, 402, 24, every, back)


def shrink(im, w, h):
    return im.resize((round(w), round(h)), art.Image.LANCZOS)


def badge(ppm=20):
    """90 x 16 mm plate: raised metal-white mark on black, sunk black number on grey."""
    k = 1.0  # one pixel a unit, 40 a mm
    im = art.Image.new("RGB", (3600, 640), (30, 31, 35))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((3, 3, 3596, 636), 40, outline=(66, 67, 70), width=5)
    grey = (106, 108, 105)
    d.rounded_rectangle((2028, 58, 3534, 590), 22, fill=grey, corners=(False, True, True, False))
    d.rectangle((2028, 58, 2038, 590), fill=(128, 129, 126))
    m = mark_layer(im.size, k, 0, 0, lines=False)
    edge = art.Image.new("RGB", im.size, (92, 92, 94))
    im.paste(edge, (0, 5), m)
    im.paste(art.Image.new("RGB", im.size, (236, 235, 230)), (0, 0), m)
    for p, c in zip(LINES, RAINBOW, strict=True):
        d.polygon(p, fill=c)
    ss = art.Image.new("RGB", (round(1850 / 1.3), round(520 / 1.3)), grey)
    number(art.ImageDraw.Draw(ss), 1 / 1.3, 0, 0, (38, 40, 46), grey)
    im.paste(ss, (2080, 100))
    d.ellipse((2080 + 717 / 1.3, 100 + 259 / 1.3, 2080 + 773 / 1.3, 100 + 315 / 1.3), fill=(198, 92, 166))
    return shrink(im, 90 * ppm, 16 * ppm).convert("RGBA")


def sticker(ppm=15):
    """119 x 50 mm: red over black, cut on the diagonal, type turned with it. Lower left corner and width of each glyph
    were read off the squared-up photo (1800 pixels = 119 mm)."""
    w, h = 1800, 756
    im = art.Image.new("RGB", (w, h), (28, 27, 32))
    d = art.ImageDraw.Draw(im)
    d.polygon([(0, 0), (w, 0), (w, 52), (0, 611)], fill=(200, 54, 38))
    ink, turn = (228, 224, 214), 17.2
    glyphs = [("3", 76, 540, 212, 228), ("2", 284, 471, 192, 228), ("K", 520, 395, 246, 236), ("R", 816, 306, 146, 154), ("O", 946, 268, 186, 170), ("M", 1108, 212, 208, 154),
              ("8", 490, 754, 212, 236), ("0", 686, 692, 220, 234), ("K", 936, 607, 250, 236), ("R", 1264, 508, 150, 154), ("A", 1392, 467, 184, 152), ("M", 1562, 412, 202, 154)]  # fmt: skip
    for c, x, y, gw, gh in glyphs:
        f = art.font(BOLD, 400)
        b = f.getbbox(c, anchor="ls", stroke_width=9)  # the type of the sticker is a shade heavier
        g = art.Image.new("L", (b[2] - b[0], b[3] - b[1]), 0)
        art.ImageDraw.Draw(g).text((-b[0], -b[1]), c, font=f, fill=255, anchor="ls", stroke_width=9)
        g = g.resize((round(gw), round(gh)), art.Image.LANCZOS)
        pad = art.Image.new("L", (900, 900), 0)
        pad.paste(g, (450, 450 - g.height))
        pad = pad.rotate(turn, art.Image.BICUBIC, center=(450, 450))
        im.paste(ink, (round(x - 450), round(y - 450)), pad)
    return shrink(im, 119 * ppm, 50 * ppm).convert("RGBA")


# --- lettering -----------------------------------------------------------------------------------------------------


def text(d, s, x, y, cap, font, fill, k, width=None, gap=0.0, anchor="m", fat=0.0):
    """One line with capitals `cap` mm high, base line at y (mm, down); anchor l, m or r. `width` squeezes it."""
    f = art.font(font, 200)
    f = art.font(font, 200 * cap * k * 2 / -f.getbbox("H", anchor="ls")[1])
    g = gap * cap * k * 2
    fat = round(fat * cap * k * 2)
    lay = sum(f.getlength(c) + g for c in s) - g if gap else f.getlength(s)
    im = art.Image.new("L", (max(4, round(lay + 8 * k)), round(cap * k * 5)), 0)
    e, base, cx = art.ImageDraw.Draw(im), round(cap * k * 3.4), 4 * k
    if gap:
        for c in s:
            e.text((cx, base), c, font=f, fill=255, anchor="ls", stroke_width=fat)
            cx += f.getlength(c) + g
    else:
        e.text((cx, base), s, font=f, fill=255, anchor="ls", stroke_width=fat)
    x0, _, x1, _ = im.getbbox() or (0, 0, 4, 4)
    im = im.crop((x0, 0, x1, im.height))
    w = (x1 - x0) / 2 if width is None else width * k
    im = im.resize((max(1, round(w)), round(im.height / 2)), art.Image.LANCZOS)
    left = x * k - {"l": 0, "m": im.width / 2, "r": im.width}[anchor]
    d._image.paste(fill, (round(left), round(y * k - base / 2)), im)


def panel(w, h, k, bg):
    im = art.Image.new("RGBA" if len(bg) == 4 else "RGB", (round(w * k), round(h * k)), bg)
    return im, art.ImageDraw.Draw(im)


def model_label():
    """40.5 x 33 mm silver label; the serial strip under it is left without a number."""
    k, w, h = 18, 40.5, 33.0
    im, d = panel(w, h, k, SILVER)
    d.rectangle((1.6 * k, 1.5 * k, (w - 1.6) * k, (h - 1.4) * k), outline=BLACK, width=5)
    d.rectangle((1.6 * k, 1.5 * k, (w - 1.6) * k, 9.6 * k), fill=BLACK)
    u = 28.8 / 1932  # mm a unit of the mark
    m = mark_layer((im.width * 3, im.height * 3), u * k * 3, -52 + 6.0 / u, -152 + 2.8 / u).resize(im.size, art.Image.LANCZOS)
    im.paste((200, 200, 202), (0, 0), m)
    for s, y, cap, ww in (("MODEL : SV-328", 13.5, 1.75, 17.6), ("PROGRAM & DATA CONTENTS", 16.1, 1.4, 28.6), ("© 1983 COPYRIGHT BY", 18.4, 1.35, 22.0),
                          ("SPECTRAVIDEO INTERNATIONAL LTD.", 20.7, 1.4, 35.4), ("PATENT PENDING", 23.0, 1.5, 18.0), ("MADE IN HONG KONG", 30.1, 0.95, 14.2)):  # fmt: skip
        text(d, s, w / 2, y, cap, BOLD if s[:2] in ("MO", "PA") else HELV, BLACK, k, ww)
    return im.convert("RGBA")


def fcc_label():
    k, w, h = 15, 84.0, 34.5
    im, d = panel(w, h, k, (150, 150, 153))
    d.rectangle((2.4 * k, 2.2 * k, (w - 3) * k, 13.6 * k), outline=BLACK, width=4)
    rows = (("FCC ID: CTX7X9 SV328", 3.8, 5.9, 2.3, 33), ("SPECTRAVIDEO INTERNATIONAL LTD.", 3.8, 9.4, 2.3, 58), ("MADE IN HONG KONG", 3.8, 12.4, 1.6, 25),
            ("CERTIFIED TO COMPLY WITH CLASS B LIMITS PART 15 OF", 3.8, 17.4, 1.75, 73), ("FCC RULES.   SEE INSTRUCTIONS IF INTERFERENCE TO", 3.8, 20.4, 1.75, 70),
            ("RADIO RECEPTION IS SUSPECTED", 3.8, 23.4, 1.75, 42), ("ATTEMPTED REPAIR BY UNAUTHORIZED PERSONS VOIDS", 3.8, 28.6, 1.75, 73), ("WARRANTY", 3.8, 31.6, 1.75, 14.5))  # fmt: skip
    for s, x, y, cap, ww in rows:
        text(d, s, x, y, cap, HELV, BLACK, k, ww, anchor="l")
    return im.convert("RGBA")


def serial_strip():
    im, d = panel(35, 4.9, 15, (150, 150, 153))
    text(d, "SERIAL NO:", 1.4, 3.7, 2.5, NARROW, BLACK, 15, 10.6, anchor="l")
    return im.convert("RGBA")


def pal_sticker():
    """Oval inspection sticker: red with PAL, the lower part white."""
    k, w, h = 15, 27.6, 20.0
    im = art.Image.new("RGBA", (round(w * k * 3), round(h * k * 3)), (0, 0, 0, 0))
    m = art.Image.new("L", im.size, 0)
    art.ImageDraw.Draw(m).ellipse((0, 0, im.width - 1, im.height - 1), fill=255)
    f, d = panel(w * 3, h * 3, k, (214, 66, 44, 255))
    d.rectangle((0, h * 3 * 0.6 * k, im.width, im.height), fill=(232, 230, 226, 255))
    im.paste(f, (0, 0), m)
    im = im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    text(art.ImageDraw.Draw(im), "PAL", w / 2, 9.8, 4.6, BOLD, (30, 24, 24, 255), k, 11.2)
    return im


def qc_sticker():
    """Clear oval with black print."""
    k, w, h = 15, 21.0, 13.0
    im, d = panel(w, h, k, (40, 40, 38, 0))
    for s, y, cap in (("Q.C.", 4.4, 1.9), ("PASSED", 7.4, 2.3), ("SPECTRAVIDEO", 9.3, 1.1), ("INTERNATIONAL LTD.", 11.0, 0.8)):
        text(d, s, w / 2, y, cap, BOLD, (40, 40, 38, 255), k)
    return im


def mod_qc():
    """Clear oval on the modulator: a pale rim and dark print."""
    k, w, h = 20, 15.0, 9.4
    im, d = panel(w, h, k, (70, 66, 58, 0))
    d.ellipse((4, 4, im.width - 5, im.height - 5), fill=(206, 200, 180, 70), outline=(214, 208, 190, 170), width=9)
    for s, y in (("Q.C.", 4.1), ("PASSED", 7.0)):
        text(d, s, w / 2, y, 1.9, HELV, (60, 56, 48, 255), k)
    return im


def power_on():
    """The words beside the lamp, ink only."""
    im, d = panel(22, 6, 24, (*INK, 0))
    text(d, "POWER ON", 11, 4.6, 3.2, HELV, (*INK, 255), 24, 18.5)
    return im


def bled(at, im, n=4):
    """Into the atlas with a border of its own colour, so that nothing of the ground creeps over the edge of a key."""
    big = art.Image.new("RGB", (im.width + 2 * n, im.height + 2 * n), im.convert("RGB").getpixel((0, 0)))
    big.paste(im, (n, n))
    u0, v0, u1, v1 = at.add(big)
    x, y = n / at.im.width, n / at.im.height
    return (u0 + x, v0 + y, u1 - x, v1 - y)


def inout_label():
    """Date label of the factory, IN and OUT; what is written on it by hand is left out."""
    k, w, h = 15, 57.0, 15.6
    im, d = panel(w, h, k, (228, 228, 224))
    for x0, x1, s in ((1.0, 28.0, "IN"), (29.0, 56.0, "OUT")):
        d.rectangle((x0 * k, 1.0 * k, x1 * k, 5.6 * k), fill=(38, 92, 170))
        d.rectangle((x0 * k, 1.0 * k, x1 * k, 14.6 * k), outline=(38, 92, 170), width=4)
        text(d, s, (x0 + x1) / 2, 4.5, 2.4, BOLD, (228, 228, 224), k)
    return im.convert("RGBA")


def psu_label():
    """Label of the supply: upper half white, lower half a white frame on black."""
    k, w, h = 15, 70.0, 63.0
    paper, ink = (214, 206, 196), (40, 36, 36)
    im, d = panel(w, h, k, (27, 25, 25))
    d.rectangle((0, 0, im.width, 25 * k), fill=paper)
    d.rectangle((0, 24 * k, w * k - 1, h * k - 1), outline=paper, width=round(1.7 * k))
    u = 26.0 / 1932
    m = mark_layer((im.width * 2, im.height * 2), u * k * 2, -52 + 3.6 / u, -152 + 4.0 / u, tm=False).resize(im.size, art.Image.LANCZOS)
    im.paste(ink, (0, 0), m)
    text(d, "POWER", 32.5, 6.9, 2.9, BOLD, ink, k, 17.5, anchor="l")
    text(d, "SUPPLY", 32.5, 11.2, 2.9, BOLD, ink, k, 18.5, anchor="l")
    for s, y in (("MODEL NO. 318-201", 15.6), ("PERSONAL COMPUTER", 19.2), ("SV 318/328 USE ONLY", 22.8)):
        text(d, s, 32.5, y, 1.7, HELV, ink, k, anchor="l")
    for a, b, y in (("INPUT", "AC 240V 50HZ 35W", 32), ("OUTPUT", "AC 16V 0.8A", 35.6), ("", "AC 9V 1.5A", 39.2), ("CAUTION", "INDOOR USE ONLY", 46),
                    ("WARNING", "SHOCK HAZARD", 49.6), ("", "DO NOT OPEN", 53.2)):  # fmt: skip
        if a:
            text(d, a, 28, y, 1.7, HELV, paper, k, anchor="r")
        text(d, b, 32.5, y, 1.7, BOLD if "NOT" in b else HELV, paper, k, anchor="l")
    text(d, "1283", 5.0, 57.6, 1.9, HELV, paper, k, anchor="l")
    return im.convert("RGBA")


def modulator_label():
    """50 x 30.5 mm paper label of the RF modulator, read with the lead on the left."""
    k, w, h = 16, 50.0, 30.5
    im, d = panel(w, h, k, (224, 220, 204))
    d.rounded_rectangle((0.9 * k, 0.9 * k, (w - 0.9) * k, (h - 0.9) * k), 1.6 * k, outline=BLACK, width=4)
    d.rounded_rectangle((0.9 * k, 0.9 * k, (w - 0.9) * k, 14.8 * k), 1.6 * k, fill=BLACK, corners=(True, True, False, False))
    u = 38.0 / 1932
    m = mark_layer((im.width * 3, im.height * 3), u * k * 3, -52 + 4.6 / u, -152 + 2.0 / u).resize(im.size, art.Image.LANCZOS)
    im.paste((226, 224, 214), (0, 0), m)
    text(d, "MODULATOR", 25, 13.6, 2.7, HELV, (226, 224, 214), k, 21)
    text(d, "VMA  # 1", 21, 24.0, 3.2, HELV, BLACK, k, 17)
    return im.convert("RGBA")


def raised(s, cap, width=None, k=16, bold=False):
    """Letters moulded in the plastic: a lit upper edge, a dark lower one."""
    from PIL import ImageChops, ImageFilter

    w = (width or cap * 0.8 * len(s)) + 2.4
    m, d = panel(w, cap + 2, k, (0, 0, 0))
    text(d, s, w / 2, cap + 1, cap, BOLD if bold else HELV, (255, 255, 255), k, width)
    m = m.convert("L").filter(ImageFilter.GaussianBlur(0.05 * k))
    n = max(1, round(0.17 * k))
    out = art.Image.new("RGBA", m.size, (252, 250, 244, 0))
    out.putalpha(ImageChops.subtract(m, ImageChops.offset(m, 0, n)).point(lambda v: round(v * 0.95)))
    low = art.Image.new("RGBA", m.size, (60, 56, 50, 0))
    low.putalpha(ImageChops.lighter(ImageChops.subtract(ImageChops.offset(m, n, n), m), ImageChops.subtract(m, ImageChops.offset(m, 0, -n)).point(lambda v: v // 2)).point(lambda v: round(v * 0.62)))
    return art.Image.alpha_composite(low, out)


# --- keys: what is printed where; all places are millimetres on the printed top, from its middle, y down --------------------

TOP = (6.5, 6.0)  # how much narrower the top of a cap is than its pitch
U = 19.05


def arrow(d, k, cx, cy, way, hollow=False):
    """Cursor arrow with a slim shaft, or the hollow arrow of TAB and backspace."""
    if hollow:
        p = [(-4.4, -0.95), (0.9, -0.95), (0.9, -2.1), (4.5, 0), (0.9, 2.1), (0.9, 0.95), (-4.4, 0.95)]
        p = [((cx + (x if way == "r" else -x)) * k, (cy + y) * k) for x, y in p]
        d.line([*p, p[0], p[1]], fill=INK, width=round(0.42 * k), joint="curve")
        return
    p = [(-2.9, -0.3), (0.9, -0.3), (0.9, -1.15), (2.9, 0), (0.9, 1.15), (0.9, 0.3), (-2.9, 0.3)]
    turn = {"r": lambda x, y: (x, y), "l": lambda x, y: (-x, y), "u": lambda x, y: (y, -x), "d": lambda x, y: (y, x)}[way]
    d.polygon([((cx + turn(x, y)[0]) * k, (cy + turn(x, y)[1]) * k) for x, y in p], fill=INK)


def draw_key(name, w, h, bg, k=15):
    """One printed top. `name` is a letter, or upper/lower legends split by a newline, or a word in WORDS."""
    im, d = panel(w * 2, h * 2, k, bg)  # two times over-sampled
    k2 = k * 2
    im = im.resize((round(w * k2), round(h * k2)))
    d = art.ImageDraw.Draw(im)
    cx, cy = w / 2, h / 2
    t = lambda s, x, y, cap, f=HELV, width=None, gap=0.0: text(d, s, cx + x, cy + y, cap, f, INK, k2, width, gap, fat=0.022)  # noqa: E731
    bar = lambda x0, x1, y, th=0.4: d.rectangle(((cx + x0) * k2, (cy + y - th / 2) * k2, (cx + x1) * k2, (cy + y + th / 2) * k2), fill=INK)  # noqa: E731
    if name in ("ESC", "CTRL", "SHIFT"):
        cap, ww = {"ESC": (3.3, 9.3), "CTRL": (2.8, 9.4), "SHIFT": (3.3, 13.2)}[name]
        t(name, 0, cap / 2 + 0.2, cap, SLIM, ww, 0.32)
    elif name in ("TAB", "BS"):
        arrow(d, k2, cx, cy, "r" if name == "TAB" else "l", True)
    elif name in ("cl", "cr", "cu", "cd"):
        arrow(d, k2, cx, cy, name[1])
    elif name == "CAPS":
        t("CAPS", 0, -1.2, 3.1, HELV, 9.6)
        t("LOCK", 0, 3.6, 3.1, HELV, 9.6)
    elif name in ("LEFT", "RIGHT"):
        t(name, 0, -0.7, 2.8, SLIM, 7.2 if name == "LEFT" else 8.2)
        t("GRPH", 0, 3.5, 2.8, SLIM, 7.8)
    elif "|" in name:
        a, b, wa, wb = {"CLS/HM|COPY": ("CLS/HM", "COPY", 10.6, 7.6), "INS|PASTE": ("INS", "PASTE", 5.2, 8.6), "DEL|CUT": ("DEL", "CUT", 7.2, 7.2)}[name]
        t(a, 0, -0.9, 2.9, SLIM, wa)
        bar(-5.4, 5.4, 0.15, 0.32)
        t(b, 0, 4.0, 2.9, SLIM, wb)
    elif name[0] == "F" and "/" in name:
        a, b = name[1:].split("/")
        t("F", -4.4, -0.8, 3.4)
        t(a, 4.2, -0.8, 3.4)
        t("F", -4.4, 4.6, 3.4)
        t(b, 4.2, 4.6, 3.4)
    elif name == "NENTER":
        for i, c in enumerate("ENTER"):
            t(c, 0, -8.0 + i * 4.8, 2.9, SLIM)
    elif name in ("STOP", "SELECT", "PRINT", "ENTER"):
        cap, ww = {"STOP": (2.9, 8.6), "SELECT": (2.5, 9.6), "PRINT": (2.8, 9.4), "ENTER": (3.0, 13.0)}[name]
        t(name, 0, cap / 2 + 0.2, cap, HELV if name != "SELECT" else SLIM, ww)
    elif name.startswith("n"):  # keypad digits: slim, tall
        t(name[1], 0, 2.9, 5.4, SLIM)
    elif name in "+*/-.,":
        if name == "+":
            bar(-2, 2, 0)
            d.rectangle(((cx - 0.2) * k2, (cy - 2) * k2, (cx + 0.2) * k2, (cy + 2) * k2), fill=INK)
        elif name == "-":
            bar(-1.9, 1.9, 0, 0.5)
        elif name == "*":
            for i in range(3):
                a = math.radians(90 + 60 * i)
                x, y = 2.1 * math.cos(a), 2.1 * math.sin(a)
                d.line([((cx - x) * k2, (cy - y) * k2), ((cx + x) * k2, (cy + y) * k2)], fill=INK, width=round(0.42 * k2))
        elif name == "/":
            d.line([((cx - 1.2) * k2, (cy + 2.1) * k2), ((cx + 1.2) * k2, (cy - 2.1) * k2)], fill=INK, width=round(0.42 * k2))
        else:
            t(name, 0, 0.6, 5.0, BOLD)
    elif len(name) == 1:
        t(name, 0, 2.7, 5.3)
    else:  # shifted sign above, sign below
        a, b = name
        if b.isdigit():
            t(a, 0, -1.4, 2.7)
            t(b, 0, 4.3, 4.3, SLIM)
        elif a == "_":
            bar(-2.1, 2.1, -2.2, 0.36)
            bar(-1.1, 1.1, 2.8, 0.36)
        elif a == "+":
            bar(-1.7, 1.7, -2.0, 0.36)
            d.rectangle(((cx - 0.18) * k2, (cy - 3.7) * k2, (cx + 0.18) * k2, (cy - 0.3) * k2), fill=INK)
            bar(-1.7, 1.7, 2.3, 0.36)
            bar(-1.7, 1.7, 3.5, 0.36)
        elif a == "~":
            p = [((cx + x * 0.42) * k2, (cy - 2.4 - 0.75 * math.sin(x * 0.72)) * k2) for x in [i / 4 - 5 for i in range(41)]]
            d.line(p, fill=INK, width=round(0.36 * k2), joint="curve")
            d.line([((cx - 1.1) * k2, (cy + 0.9) * k2), ((cx + 1.1) * k2, (cy + 4.7) * k2)], fill=INK, width=round(0.4 * k2))
        else:
            cap = {"{": 2.3, "}": 2.3, "<": 3.0, ">": 3.0, "?": 3.4, ";": 3.0, '"': 3.4}[a]
            t(a, 0, {"<": -0.9, ">": -0.9, "?": -0.6, '"': 0.0, ";": -1.0}.get(a, -1.4), cap)
            t(b, 0, {"/": 4.5, ",": 3.3, ".": 3.3, "'": 5.4, ":": 4.2}.get(b, 4.2), {"/": 3.6}.get(b, 2.7 if b in "[]" else 3.6))
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


# row (0 the function keys), left edge and width in mm, legend, tone
def keys():
    out = []

    def add(row, x, w, names, tone, h=U):
        for n in names:
            out.append((row, x, w, h, n, tone))
            x += w

    L, R = -182.2, 98.2  # ends of the main block
    add(0, L, 1.75 * U, ["F6/1", "F7/2", "F8/3", "F9/4", "F10/5"], "d")
    add(0, -1.6, U, ["STOP"], "d")
    add(0, 32.4, U, ["CLS/HM|COPY", "INS|PASTE", "DEL|CUT"], "d")
    add(1, -177.9, U, ["ESC"], "d")
    add(1, -158.8, U, ["!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "_-", "+="], "l")
    add(1, 69.8, R - 69.8, ["BS"], "d")
    add(2, L, -149.3 - L, ["TAB"], "d")
    add(2, -149.3, U, [*"QWERTYUIOP", "{[", "}]", "~\\"], "l")
    add(3, -164.1, U, ["CTRL"], "d")
    add(3, -144.9, U, [*"ASDFGHJKL", ";:", "\"'"], "l")
    add(3, 64.7, R - 64.7, ["ENTER"], "d")
    add(4, -163.6, 28.2, ["SHIFT"], "d")
    add(4, -135.4, U, [*"ZXCVBNM", "<,", ">.", "?/"], "l")
    add(4, 55.2, 28.6, ["SHIFT"], "d")
    add(5, -135.4, U, ["LEFT", "RIGHT"], "d")
    add(5, -97.3, 152.4, [""], "s")
    add(3.5, L + 0.2, 17.6, ["CAPS"], "d")
    pad = 106.9
    add(0, pad, U, ["SELECT", "cu", "PRINT", "/"], "d")
    add(1, pad, U, ["cl", "cd", "cr", "*"], "d")
    for r, s in ((2, "789"), (3, "456"), (4, "123")):
        add(r, pad, U, ["n" + c for c in s], "l")
    add(5, pad, U, ["n0", ",", "."], "l")
    add(2, pad + 3 * U, U, ["+"], "d")
    add(3, pad + 3 * U, U, ["-"], "d")
    add(4.5, pad + 3 * U, U, ["NENTER"], "d", 2 * U)
    return out


def artwork(a, tv):
    at = art.Atlas(2048, 2560, bg=(*DARK, 255), pad=1)
    tones = {}
    for n, c in (("d", DARK), ("l", LIGHT), ("s", LIGHT), ("m", MID)):
        u0, v0, u1, v1 = at.add(art.Image.new("RGB", (18, 18), c))
        tones[n] = ((u0 + u1) / 2, (v0 + v1) / 2) * 2
    lift = lambda c: tuple(min(255, round(v * 1.05)) for v in c)  # noqa: E731
    rects, seen = [], {}
    for _, _, w, h, n, tone in keys():
        if tone == "s":
            rects.append(tones["s"])
            continue
        q = (n, round(w, 1), tone)
        if q not in seen:
            seen[q] = bled(at, draw_key(n, w - TOP[0], h - TOP[1], lift(DARK if tone == "d" else LIGHT)))
        rects.append(seen[q])
    at.im.convert("RGB").save(f"{a}/sv328_keys.png")

    pics = dict(tv)
    pics |= {"badge": (badge(), 16.0), "sticker": (sticker(), 50.0), "model": (model_label(), 33.0), "fcc": (fcc_label(), 34.5), "serial": (serial_strip(), 4.9), "pal": (pal_sticker(), 20.0), "qc": (qc_sticker(), 13.0), "inout": (inout_label(), 15.6),
             "psu": (psu_label(), 63.0), "modqc": (mod_qc(), 9.4), "poweron": (power_on(), 6.0), "vma": (modulator_label(), 30.5)}  # fmt: skip
    for n, s, cap, w in (("JOYSTICK", "JOYSTICK", 2.7, 14.6), ("POWER", "POWER", 2.7, 11.6), ("ON", "ON", 2.7, 4.7), ("OFF", "OFF", 2.7, 6.0), ("one", "1", 2.6, 0.9), ("two", "2", 2.6, 1.9)):
        pics[n] = (raised(s, cap, w), cap + 2)
    at = art.Atlas(3072, 2560)
    out = {"swatch": {}}
    from machines.shared import tv_fidelity14_art

    for n, (pic, _) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    for n, c in {**SWATCH, **tv_fidelity14_art.SWATCH}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (16, 16), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    at.im.save(f"{a}/sv328_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}
    out["keys"] = {"rects": rects, "tones": tones}
    return out
