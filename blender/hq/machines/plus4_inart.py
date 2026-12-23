"""Artwork for the inside of the Commodore Plus/4: both sides of the main board, the back of the keyboard, and an atlas with chip faces,
shield lids and labels. All drawn from plus4_layout.py; no photo is used."""

import math
import random

import art
import bits
from machines import plus4_layout as lay
from machines.zx81_art import face
from machines.zx81_inart import Sheet, bundle, smooth

SILK, PPM = (224, 232, 222), 11.0
MASK, TRACK, POUR = (22, 84, 60), (74, 136, 100), (88, 142, 84)
UNDER_MASK, UNDER_TRACK, UNDER_POUR = (12, 86, 58), (30, 122, 80), (62, 104, 52)
TIN, TIN_HI, PAD, PAD_HI = (166, 168, 164), (196, 198, 194), (148, 154, 148), (212, 215, 210)
COLOURS = {
    **bits.PATCHES, "disc": (196, 108, 46), "discgreen": (52, 132, 84), "bluecan": (64, 146, 204), "navy": (38, 36, 78), "resistor": (206, 172, 128), "pcbedge": (138, 156, 116),
    "sip": (170, 28, 34), "bead": (54, 54, 58), "orange": (222, 88, 30), "copper": (172, 108, 74), "crystalgrey": (150, 150, 148), "cream": (214, 202, 170), "winding": (176, 52, 36),
    "yellow": (222, 186, 40), "steel": (180, 182, 180), "tinplate": (182, 184, 180), "white": (222, 222, 214), "bluefilm": (28, 62, 140), "phenol": (138, 48, 28), "paste": (214, 214, 212),
    "glass": (142, 150, 138), "frame": (28, 27, 28), "ribbon": (216, 214, 204), "stem": (208, 214, 220), "teal": (24, 122, 112), "goldpin": (178, 150, 92), "void": (9, 9, 9),
}  # fmt: skip
BANDS = {
    "k": (28, 24, 22),
    "n": (104, 58, 32),
    "r": (186, 40, 34),
    "o": (214, 100, 34),
    "y": (222, 180, 40),
    "v": (116, 62, 140),
    "b": (50, 74, 140),
    "u": (36, 60, 150),
    "g": (52, 118, 60),
}


def chip_pads(x, y, pins, wide, lying, pitch=25.07):
    half, n = (75.2 if wide else 37.6), pins // 2
    out = []
    for s in (-1, 1):
        for i in range(n):
            t = (i - (n - 1) / 2) * pitch
            out.append((x + t, y + s * half) if lying else (x + s * half, y + t))
    return out


def pads():
    """Every hole with a component's lead in it."""
    out = [p for c in lay.CHIPS for p in chip_pads(*c[2:7])]
    for table in (lay.AXIAL, lay.STANDING, lay.DISCS, lay.GREEN_DISCS):
        out += [p for q in table for p in (q[:2], q[2:4])]
    x, y0, y1, n = lay.HEADER
    out += [(x, y0 + (y1 - y0) * i / (n - 1)) for i in range(n)]
    for x, y, _, turned, _ in lay.SIPS:
        n = 8 if turned else 6
        out += [
            (x + (i - (n - 1) / 2) * 25.07 * (1 - turned), y + (i - (n - 1) / 2) * 25.07 * turned) for i in range(n)
        ]
    out += [(lay.px(-40 + (i - 12) * 1.98), y) for i in range(25) for y in (345, 400)]
    out += [(p[i], (p[1] + p[3]) / 2) for p in lay.LYING for i in (5, 6)]
    x, y = lay.DRIVER
    out += [(x, y + d) for d in (-25, 0, 25)]
    return out


def outline(s, col):
    x0, n0, n1, d = lay.px(lay.NOTCH[0]), lay.px(lay.NOTCH[1]), lay.px(lay.USER_NOTCH[0]), lay.py(lay.NOTCH[2])
    s.box(x0, -4, n0, d, col)
    s.box(n1, -4, lay.px(lay.USER_NOTCH[1]), lay.py(lay.USER[3]), col)


def fingers(s, col, hi, seed):
    d = random.Random(seed)
    cx, p, tip, root = lay.USER
    x0, x1 = lay.px(cx - 6 * p), lay.px(cx + 6 * p)
    s.box(x0, -40, x1, lay.py(root), POUR if seed == 4 else UNDER_POUR)
    for i in range(12):
        x = lay.px(cx + (i - 5.5) * p)
        s.box(x - 13, -40, x + 13, lay.py(root) - 4, col)
        for _ in range(3):  # wear from the plug
            a = d.uniform(-9, 9)
            s.line([(x + a, d.uniform(4, 20)), (x + a, d.uniform(40, 78))], 1.6, hi)


def holes(s, ring):
    for x, y in [*lay.BOARD_SCREWS, lay.COVERED]:
        s.dot(x, y, 34, ring)
        s.dot(x, y, 19, (10, 14, 13))
    for x, y in lay.RIVETS:
        s.dot(x, y, 24, (140, 142, 138))
        s.dot(x - 4, y - 5, 14, (206, 206, 202))


def tinned(s, polys, seed, dull=1.0):
    """Bare tinned copper: mottled by the solder bath."""
    base = tuple(round(c * dull) for c in TIN)
    for p in polys:
        s.poly(p, base)
    d, im = random.Random(seed), s.im
    pix = im.load()
    for _ in range(2600):
        x, y = d.uniform(4, lay.W - 4), d.uniform(4, lay.H - 4)
        if pix[int(x * s.k), int(y * s.k)] != base:
            continue
        a, r = d.uniform(0, math.pi), d.uniform(8, 34)
        q = [(x + t * r * math.cos(a), y + t * r * math.sin(a)) for t in (-1, 1)]
        if all(0 < u < lay.W - 1 and 0 < v < lay.H - 1 and pix[int(u * s.k), int(v * s.k)] == base for u, v in q):
            c = round(d.uniform(-9, 13))
            s.line(q, d.uniform(2, 7), tuple(max(0, min(255, b + c)) for b in base))


def main_top(path):
    s = Sheet(lay.W, lay.H, 3072 / lay.W, MASK)
    for p in lay.POUR_TOP:
        s.poly(p, POUR)
    for n, a, b in lay.TOP:
        for t in bundle(n, a, b):
            s.line(t, 11, (18, 70, 50))
            s.line(t, 5.4, TRACK)
    tinned(s, lay.BARE, 4)
    d = random.Random(7)
    for x, y in lay.VIAS:
        s.dot(x, y, 10, PAD if y < 1500 else TIN_HI)
        s.dot(x, y, 4.4, (20, 34, 28))
        if d.random() < 0.3 and y < 1480:  # stub to a neighbour
            s.line([(x, y), (x + d.choice((-22, 22)), y + d.choice((-22, 0, 22)))], 5, TRACK)

    def frame(x0, y0, x1, y1, w=4):
        s.box(x0, y0, x1, y1, None, SILK, w)

    def oblong(x0, y0, x1, y1, r=16):
        a, b, c, e = min(x0, x1) - r, min(y0, y1) - r, max(x0, x1) + r, max(y0, y1) + r
        s.d.rounded_rectangle([q * s.k for q in (a, b, c, e)], r * s.k, outline=SILK, width=round(3.6 * s.k))

    for x0, y0, x1, y1, look in lay.AXIAL:
        if look == "bead" and 200 < x0 < 300 or look == "diode" and x0 < 700:
            continue
        flat = y0 == y1
        a, b, h = (x0 + x1) / 2, (y0 + y1) / 2, 14 if look != "bead" else 19
        frame(a - 42, b - h, a + 42, b + h) if flat else frame(a - h, b - 42, a + h, b + 42)
        s.line([(x0, y0), (x1, y1)], 3.5, SILK)
    frame(300, 868, 392, 1462)
    for x0, y0, x1, y1, *_ in [*lay.DISCS, *lay.GREEN_DISCS]:
        oblong(x0, y0, x1, y1)
    x, y0, y1, _ = lay.HEADER
    frame(x - 14, y0 - 14, x + 17, y1 + 14)
    frame(1800, 235, 2203, 410)
    s.line([(2088, 235), (2088, 262)], 4, SILK)
    s.dot(2545, 590, 47, SILK)
    s.dot(2545, 590, 43, MASK)
    for x, y, ln, turned, _ in lay.SIPS:
        h = ln * lay.PXMM / 2 + 6
        frame(x - 14, y - h, x + 14, y + h) if turned else frame(x - h, y - 13, x + h, y + 13)
    frame(2553, 880, 2724, 1080)
    frame(18, 232, 434, 772, 5)
    frame(2160, 484, 2240, 498)
    frame(2432, 484, 2510, 498)
    frame(1435, 288, 1632, 354)
    for c in lay.CHIPS:  # ends of the chips with the notch
        x, y, pins, wide, lying = c[2:7]
        ln, h = pins / 4 * 25.07 + 6, 58 if wide else 26
        if lying:
            s.line([(x + ln, y - h), (x + ln, y - 14)], 4, SILK)
            s.line([(x + ln, y + 14), (x + ln, y + h)], 4, SILK)
        else:
            s.line([(x - h, y - ln), (x - 14, y - ln)], 4, SILK)
            s.line([(x + 14, y - ln), (x + h, y - ln)], 4, SILK)
    for x0 in (1025, 1530):  # links J1 to J6
        for y in (1423, 1449, 1474):
            s.line([(x0, y), (x0 + 210, y)], 5, TRACK)
            s.line([(x0 + 20, y), (x0 + 100, y)], 4, SILK)
            for q in (0, 90, 125, 210):
                s.dot(x0 + q, y, 10, PAD)
            s.poly([(x0 + 145, y), (x0 + 163, y - 9), (x0 + 163, y + 9)], PAD)
            s.poly([(x0 + 185, y), (x0 + 167, y - 9), (x0 + 167, y + 9)], PAD)
    frame(70, 1505, 246, 1535)
    for i in range(1, 6):
        s.line([(70 + i * 29.3, 1505), (70 + i * 29.3, 1535)], 3.5, SILK)
        s.dot(55 + (i + 1) * 29.3, 1521, 4, (60, 62, 60))
    frame(1268, 1460, 1500, 1498)
    for x in (1354, 1383, 1412, 1441, 1470):
        s.line([(x, 1460), (x, 1498)], 3.5, SILK)
        s.dot(x + 14, 1480, 4, (60, 62, 60))
    s.line([(256, 1515), (256, 1545), (284, 1545)], 4, SILK)
    s.line([(764, 1510), (764, 1540), (736, 1540)], 4, SILK)
    for x, y in pads():
        s.dot(x, y, 12.5, PAD)
        s.dot(x - 1.5, y - 1.5, 8, PAD_HI)
        s.dot(x + 1, y + 1, 4, (120, 124, 120))
    for x, y in lay.CAN_TABS:
        s.dot(x, y, 20, PAD)
        s.dot(x - 3, y - 3, 12, PAD_HI)
    holes(s, TIN_HI)
    outline(s, (12, 16, 14))
    fingers(s, (190, 158, 92), (164, 132, 72), 4)
    for t, x, y, h, turn in lay.SILK:
        s.word(x, y, t, h, SILK, turn, spread=1.2, kind="bold")
    s.save(path)


def main_under(path):
    """In the frame of the upper side; no print was legible in the photo, so none is drawn."""
    s = Sheet(lay.W, lay.H, 2048 / lay.W, UNDER_MASK)
    for p in lay.POUR_UNDER:
        s.d.line([(x * s.k, y * s.k) for x, y in [*p, p[0]]], fill=(8, 62, 42), width=round(9 * s.k))
        s.poly(p, UNDER_POUR)
    for n, a, b in lay.UNDER:
        for t in bundle(n, a, b):
            s.line(t, 13, (8, 66, 44))
            s.line(t, 7, UNDER_TRACK)
    for w, pts in (
        (22, [(860, 655), (1420, 655)]),
        (26, [(1530, 690), (2500, 690)]),
        (24, [(860, 850), (1430, 850), (1540, 870)]),
    ):
        s.line(smooth(pts), w, UNDER_POUR)
    for x, y in lay.VIAS:
        s.dot(x, y, 11.5, PAD)
        s.dot(x - 1.5, y - 2, 6.5, PAD_HI)
    for x, y in pads():
        s.dot(x, y, 13, PAD)
        s.dot(x - 1.5, y - 2, 8, PAD_HI)
    for x, y in lay.CAN_TABS:
        s.dot(x, y, 22, (150, 148, 142))
        s.dot(x - 4, y - 5, 12, (222, 222, 216))
    for x, y in ((130, 300), (125, 748)):  # the modulator's lugs
        s.dot(x, y, 34, (156, 152, 144))
        s.dot(x - 6, y - 8, 17, (222, 220, 214))
    holes(s, (152, 156, 148))
    outline(s, (12, 16, 14))
    fingers(s, (196, 164, 96), (170, 138, 76), 5)
    s.save(path)


def shield_plate():
    """Tinned sheet that carries a blue film: its own underside is seen, scratched and shining like copper."""
    im = art.Image.new("RGB", (640, 361), (176, 166, 160))
    d, q = art.ImageDraw.Draw(im), random.Random(12)
    for _ in range(500):
        x, y, a, r = q.uniform(0, 640), q.uniform(0, 361), q.uniform(0, 6.3), q.uniform(3, 36)
        c = q.choice((-7, -4, 5, 9))
        d.line((x, y, x + r * math.cos(a), y + r * math.sin(a)), fill=(176 + c, 166 + c, 160 + c), width=1)
    return im


def mos(d, x, y, h, ink):
    """The maker's mark: three uprights, a disc, three bars; the middle at x, y."""
    b = h * 0.18
    for i in range(3):
        u = x - h * 1.62 + i * h * 0.34
        d.rectangle((u, y - h / 2, u + b, y + h / 2), fill=ink)
        v = y - h / 2 + i * (h - b) / 2
        d.rectangle((x + h * 0.76, v, x + h * 1.62, v + b), fill=ink)
    d.ellipse((x - h / 2, y - h / 2, x + h / 2, y + h / 2), fill=ink)


def chip_face(w, h, lines, wide):
    """Face of a chip, w x h mm with h along its pins; the lines read from the notch on."""
    k = PPM
    im = art.Image.new("RGB", (round(h * k), round(w * k)), COLOURS["chip"])
    d = art.ImageDraw.Draw(im)
    ink, r = (158, 160, 160), (1.3 if wide else 0.9) * k
    d.ellipse((-r, im.height / 2 - r, r, im.height / 2 + r), fill=(20, 20, 21))
    if wide:
        for x in (0.2, 0.8):
            q = 1.55 * k
            d.ellipse(
                (x * im.width - q, im.height / 2 - q, x * im.width + q, im.height / 2 + q),
                fill=(33, 32, 35),
                outline=(54, 53, 56),
            )
    size = {1: 1.7, 2: 1.45, 3: 1.35 if not wide else 1.9, 5: 1.28}.get(len(lines), 1.5)
    gap = size * 1.5
    for i, s in enumerate(lines):
        y = im.height / 2 + (i - (len(lines) - 1) / 2) * gap * k
        if s == "MOS":
            mos(d, im.width / 2, y - (0.25 * k if wide else 0), size * 1.35 * k, ink)
            continue
        x = im.width / 2
        if s.startswith("MOS "):
            s = s[4:].strip()
            mos(d, x - 4.0 * k, y, size * 1.2 * k, ink)
            x += 2.6 * k
        d.text((x, y), s, font=face("cond", size * k / 0.72), fill=ink, anchor="mm")
    if not lines:  # the video chip carries grease for the heat spreader
        q = random.Random(3)
        x, y, r = im.width * 0.545, im.height / 2, 5.6 * k
        d.line((im.width * 0.35, 0, im.width * 0.35, im.height), fill=(24, 23, 25), width=3)
        d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 200, 198))
        for _ in range(170):
            a, e = q.uniform(0, 6.3), r * math.sqrt(q.random()) * 0.9
            u, v = x + e * math.cos(a), y + e * math.sin(a)
            c = round(q.uniform(170, 236))
            d.line((u, v, u + q.uniform(-14, 14), v + q.uniform(-14, 14)), fill=(c, c, c), width=3)
    return im.rotate(-90, expand=True)


def can_lid(under):
    """Lid of the video shield, 6 rows of holes; no holes where the copper spreader is riveted on."""
    x0, x1, y0, y1, _ = lay.CAN
    k = 0.92
    im = art.Image.new("RGB", (round((x1 - x0) * k), round((y1 - y0) * k)), (186, 188, 186))
    d = art.ImageDraw.Draw(im)
    q = random.Random(20 + under)
    for _ in range(260):
        x, y, r = q.uniform(0, im.width), q.uniform(0, im.height), q.uniform(5, 30)
        c = q.choice((-6, -3, 4, 6))
        d.line((x, y, x + r, y + q.uniform(-3, 3)), fill=(186 + c, 188 + c, 186 + c), width=2)

    def hole(x, y, r):
        a, b = (x - x0) * k, (y - y0) * k
        d.ellipse((a - r - 1, b - r - 1, a + r + 1, b + r + 1), fill=(140, 142, 140))
        d.ellipse((a - r, b - r, a + r, b + r), fill=(24, 24, 24))

    for r in range(6):
        for c in range(20):
            x = 495 + c * 49.6
            if 0 < r < 5 and 760 < x < 990:
                continue
            hole(x, 595 + r * 51.5, 4.6)
    for x, y in ((905, 672), (855, 724), (905, 776)):
        hole(x, y, 7.6)
    a = (1345 - x0) * k
    d.rounded_rectangle(
        (a - 5, (660 - y0) * k, a + 5, (800 - y0) * k),
        5,
        fill=(206, 208, 206) if not under else (150, 152, 150),
        outline=(132, 134, 132),
    )
    return im


def modulator_lid():
    """37.4 x 50.8 mm, rear edge up; the openings as on the bare 250455 board."""
    k = 9
    im = art.Image.new("RGB", (round(37.4 * k), round(50.8 * k)), (178, 180, 178))
    d, q = art.ImageDraw.Draw(im), random.Random(8)
    for _ in range(200):
        x, y = q.uniform(0, im.width), q.uniform(0, im.height)
        c = q.choice((-5, 4, 7))
        d.line((x, y, x + q.uniform(-20, 20), y + q.uniform(-20, 20)), fill=(178 + c,) * 3, width=1)

    def P(*v):  # pixels of the board's frame
        return [round((a - (19, 234)[i % 2]) / lay.PXMM * k) for i, a in enumerate(v)]

    def hole(x, y, r, col):
        d.ellipse(P(x - r, y - r, x + r, y + r), fill=(30, 30, 30))
        d.ellipse(P(x - r + 3, y - r + 4, x + r - 3, y + r - 2), fill=col)

    d.rectangle(P(121, 280, 222, 360), fill=(22, 24, 28))
    d.rectangle(P(19, 372, 86, 460), fill=(28, 28, 28))
    d.rounded_rectangle(P(22, 382, 78, 450), 8, fill=(176, 178, 176))
    d.ellipse(P(30, 394, 68, 434), fill=(66, 66, 66), outline=(40, 40, 40), width=2)
    d.line(P(38, 424, 60, 404), fill=(20, 20, 20), width=4)
    d.rectangle(P(19, 487, 28, 566), fill=(24, 24, 24))
    hole(197, 424, 26, (44, 128, 160))
    d.line(P(182, 424, 212, 424), fill=(18, 60, 84), width=4)
    hole(333, 413, 25, (26, 26, 26))
    hole(71, 527, 25, (62, 60, 58))
    d.ellipse(P(150, 444, 285, 579), fill=(206, 62, 66))
    return im


def rom_port_lid():
    """Top of the shield round the expansion port, 60.8 x 24 mm with the rear edge up: paper labels without numbers."""
    k = 9
    im = art.Image.new("RGB", (round(60.8 * k), 24 * k), (182, 184, 184))
    d = art.ImageDraw.Draw(im)
    for x in (6.6, 54.2):
        d.rounded_rectangle(
            (x * k - 7, 6 * k, x * k + 7, 21 * k), 7, fill=(204, 206, 206), outline=(130, 132, 132), width=2
        )
    lab = art.Image.new("RGB", (24 * k, 9 * k), (228, 224, 208))
    e = art.ImageDraw.Draw(lab)
    e.text((lab.width * 0.3, 3 * k), "HKC S/N", font=face("bold", 1.7 * k / 0.72), fill=(34, 24, 20), anchor="mm")
    e.text(
        (lab.width / 2, 6.6 * k),
        "33,34,35,36,37,38/84",
        font=face("med", 1.2 * k / 0.72),
        fill=(34, 24, 20),
        anchor="mm",
    )
    im.paste(lab.rotate(180), (17 * k, 2 * k))
    lab = art.Image.new("RGB", (10 * k, 7 * k), (222, 212, 182))
    e = art.ImageDraw.Draw(lab)
    for i, t in enumerate(("Q. C.", "PASS")):
        e.text(
            (lab.width / 2, (2.1 + 2.9 * i) * k), t, font=face("bold", 1.6 * k / 0.72), fill=(40, 30, 20), anchor="mm"
        )
    im.paste(lab.rotate(180), (7 * k + 8, 2 * k))
    return im


def keyboard_back(path):
    """Steel plate under the keyboard, its front edge down, as if seen from above: from below it is mirrored, so the print is too."""
    k = 6.4
    w, h, _ = lay.KB
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (182, 186, 186))
    d, q = art.ImageDraw.Draw(im), random.Random(51)
    for _ in range(420):
        x, y, r = q.uniform(0, im.width), q.uniform(0, im.height), q.uniform(8, 60)
        c = q.choice((-4, -2, 3, 4))
        d.line((x, y, x + r, y + q.uniform(-2, 2)), fill=(182 + c, 186 + c, 186 + c), width=q.choice((1, 2, 3)))

    def P(x, y):  # mm from the middle and from the front edge
        return (x + w / 2) * k, (h - y) * k

    def window(x0, y0, x1, y1, fill):
        d.rectangle((*P(x0, y1), *P(x1, y0)), fill=fill, outline=(112, 114, 112), width=3)

    wire, red = (206, 204, 198), (112, 54, 44)
    at = lay.KB_WINDOWS
    for n in ("led", "lead", "lock", "link1", "link2"):
        window(*at[n], red)
    for x0, y0, x1, y1 in (at["link1"], at["link2"]):
        for f in (0.22, 0.5, 0.78):
            x = x0 + (x1 - x0) * f
            d.line((*P(x, y0 + 3), *P(x, y1 - 3)), fill=wire, width=4)
    x0, y0, x1, y1 = at["lock"]
    window(x0 + 1.4, y0 + 5.5, x1 - 1.0, y1 - 5, (24, 24, 25))
    window(x0 + 2.2, y0 + 7.5, x1 - 4.4, y1 - 7.5, (214, 214, 208))
    d.line((*P(x0 + 4, y0 + 3), *P(x0 + 9, y0 + 8)), fill=wire, width=3)
    d.line((*P(x0 + 4, y1 - 2), *P(x0 + 9, y1 - 8)), fill=wire, width=3)
    x0, y0, x1, y1 = at["led"]
    d.line((*P(x0 + 15, y1 - 3), *P(x1 - 3, y1 - 3)), fill=wire, width=3)
    d.line((*P(x0 + 18, y1 - 3), *P(x1 - 6, y1 - 3)), fill=(196, 160, 110), width=12)
    for x in (x0 + 3.2, x0 + 6):
        d.line((*P(x, y0 + 1), *P(x, y0 + 10)), fill=wire, width=4)
    for n in ("space1", "space2"):
        x0, y0, x1, y1 = at[n]
        window(x0, y0, x1, y1, (22, 22, 23))
        m = (x0 + x1) / 2
        d.rectangle((*P(m - 1.2, y1 - 1), *P(m + 1.2, y0 + 1)), fill=(196, 198, 196))
    y = P(0, 118.0)[1]
    d.line((0, y, im.width, y), fill=(118, 121, 121), width=5)
    d.line((0, y + 4, im.width, y + 4), fill=(210, 214, 214), width=3)
    lab = art.Image.new("RGB", (round(24 * k), round(10 * k)), (226, 222, 206))
    art.ImageDraw.Draw(lab).text(
        (lab.width / 2, lab.height / 2), "251501", font=face("med", 2.2 * k / 0.72), fill=(50, 48, 44), anchor="mm"
    )
    im.paste(
        lab.rotate(2, fillcolor=(226, 222, 206)).transpose(art.Image.FLIP_LEFT_RIGHT),
        tuple(round(v) for v in P(103.5, 76)),
    )
    for x, y in (
        (111.5, 5.4),
        (-139.7, 28.6),
        (-110.5, 124.7),
        (126.1, 108.1),
        (79.2, 31.5),
        (87.6, 31.5),
        (103.8, 31.5),
        (112.1, 31.5),
    ):
        a, b = P(x, y)
        r = 5 if y == 31.5 else 11
        d.ellipse((a - r, b - r, a + r, b + r), fill=(30, 30, 31))
    im.save(path)


def ribbon():
    """The keyboard's flat lead: white film with 18 conductors."""
    im = art.Image.new("RGB", (430, 24), COLOURS["ribbon"])
    d = art.ImageDraw.Draw(im)
    for i in range(18):
        x = 9 + 24.2 * i
        d.rectangle((x - 6, 0, x + 6, 24), fill=(196, 194, 184))
        d.rectangle((x - 1, 0, x + 2, 24), fill=(228, 226, 218))
    return im


def strip(look):
    if look == "bead":
        return None
    if look == "diode":
        im = art.Image.new("RGB", (72, 14), (176, 74, 46))
        art.ImageDraw.Draw(im).rectangle((50, 0, 58, 14), fill=(24, 22, 24))
        return im
    coil = look.startswith("coil")
    im = art.Image.new(
        "RGB", (72, 14), {"o": (206, 96, 30), "u": (46, 142, 202)}[look[4]] if coil else COLOURS["resistor"]
    )
    d = art.ImageDraw.Draw(im)
    for i, c in enumerate("kkn" if coil else look[1:] + "d"):
        d.rectangle((13 + i * 13, 0, 18 + i * 13, 14), fill=BANDS.get(c, (176, 140, 66)))
    return im


def sleeve(bg, ink, words, w=260, h=190):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, h * 0.02, w, h * 0.16), fill=tuple(round(c * 0.82) for c in bg))
    for q in range(3):
        d.line(
            (w * (0.2 + 0.3 * q), h * 0.03, w * (0.28 + 0.3 * q), h * 0.09, w * (0.2 + 0.3 * q), h * 0.15),
            fill=ink,
            width=5,
        )
    for i, s in enumerate(words):
        d.text((w / 2, h * (0.42 + 0.22 * i)), s, font=face("bold", h * 0.17), fill=ink, anchor="mm")
    return im


def label(w, h, lines, bg, ink, size, k=16):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(lines):
        d.text(
            (im.width / 2, im.height / 2 + (i - (len(lines) - 1) / 2) * size * 1.6 * k),
            s,
            font=face("cond", size * k / 0.72),
            fill=ink,
            anchor="mm",
        )
    return im


def artwork(a):
    main_top(f"{a}/plus4_board.png")
    main_under(f"{a}/plus4_under.png")
    keyboard_back(f"{a}/plus4_kbback.png")
    at = art.Atlas(2048, 1792, bg=(40, 40, 42, 255), pad=5)
    uv, rects = {}, {}
    for n, c in COLOURS.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pics = {
        "canlid": can_lid(0),
        "canunder": can_lid(1).resize((476, 151)),
        "modlid": modulator_lid(),
        "portlid": rom_port_lid(),
        "ribbon": ribbon(),
        "plate": shield_plate(),
    }
    for c in lay.CHIPS:
        pics["f_" + "|".join(c[8])] = chip_face(13.2 if c[5] else 5.6, c[4] / 2 * 2.54 + 0.3, c[8], c[5])
    for look in {q[4] for q in lay.AXIAL} - {"bead"}:
        pics["a_" + look] = strip(look)
    pics["l_big"] = sleeve((64, 146, 204), (22, 34, 60), ("470µF", "85°C"), 520, 380)
    pics["l_blue"] = sleeve((64, 146, 204), (22, 34, 60), ("10µF", "25V"))
    pics["l_navy"] = sleeve((38, 36, 78), (206, 206, 214), ("100µF", "16V"))
    pics["y2"] = label(18.0, 12.4, ("NDK 018", "1.8432"), COLOURS["crystalgrey"], (44, 44, 46), 2.1)
    pics["y1"] = label(13.0, 9.6, ("14.31818", "NDK JAPAN"), COLOURS["crystalgrey"], (44, 44, 46), 1.5)
    pics["bridge"] = label(15, 15, ("10   46", "", "+        -"), COLOURS["chip"], (176, 176, 174), 2.2)
    pics["driver"] = label(10, 9, ("D880", "Y 4L"), COLOURS["transistor"], (170, 170, 168), 1.9)
    for n, im in sorted(pics.items(), key=lambda q: -q[1].height):
        rects[n] = (at.add(im), im.width / im.height)
    at.im.convert("RGB").save(f"{a}/plus4_inside.png")
    return {"in_uv": uv, "in": rects}
