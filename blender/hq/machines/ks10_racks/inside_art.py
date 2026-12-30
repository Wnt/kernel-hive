"""Printed matter inside the KS10 cabinet, all drawn: backplanes, ribbon cable, labels, the M9300's face, the power supply's
sides. What each was drawn from: sources.md, "Inside". Serial numbers are left out."""

import math
import random

import art
import inside_art as ia
from machines.ks10_racks import board_art as ks10_racks_board_art

K = 3  # pixels a millimetre, for the backplanes
WHITE, RED = (236, 234, 226), (172, 38, 44)
EXTRA = {
    "cage": (42, 43, 48), "cagelit": (62, 63, 70), "magenta": (148, 34, 82), "magdark": (104, 22, 56), "alu": (176, 176, 170), "alodine": (182, 164, 112),
    "guide": (128, 130, 126), "clip": (206, 208, 204), "board": (74, 84, 58), "boardgreen": (38, 84, 52), "boardgrey": (92, 88, 70), "finger": (190, 156, 78),
    "ribbonblue": (132, 162, 190), "foamdark": (80, 69, 56), "cyan": (30, 128, 178), "dgreen": (20, 104, 74), "cred": (158, 34, 34), "cbrown": (74, 58, 46), "delay": (44, 48, 58), "can": (52, 74, 122), "canend": (180, 186, 196), "header": (70, 72, 78), "blower": (150, 156, 144),
    "goldrail": (178, 158, 96), "galv": (150, 158, 158), "cord": (28, 28, 30), "grey": (138, 140, 138), "cablegrey": (118, 120, 118), "nylon": (206, 204, 190), "plugblue": (22, 92, 176),
    "wwhite": (214, 212, 202), "wpink": (196, 60, 92), "ground": (70, 148, 70), "plasticgrey": (108, 112, 110), "olive": (92, 86, 48), "dkhole": (8, 8, 9),
}  # fmt: skip


def canvas(w, h, bg, k=K):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, art.ImageDraw.Draw(im)


def ribbon():
    """Flat grey cable, 51 mm wide with 40 wires, red first wire: 51 x 100 mm, repeats along its length."""
    im, d = canvas(51, 60, (150, 154, 160), 8)
    p = im.width / 40
    for i in range(40):
        d.rectangle((i * p, 0, i * p + 2, im.height), fill=(118, 122, 128))
        d.rectangle((i * p + p * 0.45, 0, i * p + p * 0.45 + 2, im.height), fill=(172, 176, 181))
    d.rectangle((0, 0, p, im.height), fill=(150, 34, 58))
    return im


def wrap(slots, seed, blue):
    """Rear of a wire-wrapped backplane: `slots` half inches wide, 398.8 high. Pin field, green connector strips with
    white dots, brown power strips, yellow wire, and on the processor's half the blue wires (C6)."""
    w, h = slots * 12.7, 398.8
    r = random.Random(seed)
    im, d = canvas(w, h, (84, 74, 54))
    W, H = im.size
    for row in range(6):
        y0 = row * H / 6
        d.rectangle((0, y0, W, y0 + 5 * K), fill=(112, 138, 122))
        d.rectangle((0, y0 + H / 12, W, y0 + H / 12 + 4 * K), fill=(118, 146, 128))
        if row % 2 == 0:
            d.rectangle((0, y0 + 14 * K, W, y0 + 20 * K), fill=(118, 78, 50))
    y = 6
    while y < H:
        x = 6
        while x < W:
            d.rectangle((x, y, x + 2, y + 2), fill=r.choice(((220, 212, 178), (190, 180, 138), (158, 148, 106))))
            x += 3.175 * K
        y += 3.175 * K
    for _ in range(round(slots * 46)):  # wire: short runs along both directions, a few slanting
        x, y, n = r.randrange(W), r.randrange(H), r.randint(14, 210)
        c = r.choice(((206, 190, 104), (186, 168, 84), (222, 208, 132), (158, 144, 78)))
        a = r.choice((0, 0, 0, math.pi / 2, math.pi / 2, r.uniform(-0.9, 0.9)))
        d.line((x, y, x + n * math.cos(a), y + n * math.sin(a)), fill=c, width=2)
    if blue:
        for i in range(26):
            x0, y0 = W * (0.18 + 0.02 * i) + r.randint(-8, 8), H * r.uniform(0.04, 0.12)
            y1, x1 = H * r.uniform(0.42, 0.54), W * r.uniform(0.7, 0.95)
            p = [
                (x1, y0 + 4),
                (x0 + 60, y0),
                (x0 + 14, y0 + 24),
                (x0, y0 + 80),
                (x0, y1 - 80),
                (x0 + 16, y1 - 18),
                (x0 + 70, y1),
                (x1, y1 + 5),
            ]
            d.line(p, fill=r.choice(((72, 122, 206), (92, 144, 226), (58, 100, 180))), width=3, joint="curve")
    return im


def below():
    """The option drawer's three backplanes seen from below (M1 figure 5-4): 305 x 418 mm, row F at the top, slot 24 at the left."""
    im, d = canvas(305, 418, (34, 34, 36))
    r = random.Random(5)
    for a, b in ((21, 24), (11, 19), (1, 9)):
        x0, x1 = (24 - b) * 12.7 * K, (25 - a) * 12.7 * K
        d.rectangle((x0, 0, x1, im.height), fill=(66, 60, 44))
        for yy in (0, im.height - 9 * K):
            d.rectangle((x0, yy, x1, yy + 9 * K), fill=(150, 150, 144))
            for x in ((x0 + x1) / 2,) if b == 24 else (x0 + 9 * K, x1 - 9 * K):
                d.ellipse((x - 11, yy + 7, x + 11, yy + 29), fill=(196, 198, 194), outline=(70, 70, 70))
                d.line((x - 7, yy + 18, x + 7, yy + 18), fill=(60, 60, 60), width=2)
        for row in range(6):
            y0 = (9 + row * 66.6) * K
            d.line((x0, y0, x1, y0), fill=(30, 28, 22), width=5)
            for s in range(b - a + 1):
                for c in range(4):
                    for q in range(18):
                        x, y = x0 + (s * 12.7 + 2.2 + 2.9 * c) * K, y0 + (4.5 + 3.35 * q) * K
                        d.rectangle((x, y, x + 3, y + 3), fill=(190, 176, 118))
        for _ in range((b - a + 1) * 46):
            x, y, n = r.uniform(x0 + 8, x1 - 8), r.uniform(50, im.height - 60), r.randint(16, 160)
            c = r.choice(((146, 130, 62), (166, 150, 84), (120, 108, 54)))
            if r.random() < 0.6:
                d.line((x, y, x, min(y + n, im.height - 40)), fill=c)
            else:
                d.line((x, y, min(x + n, x1 - 4), y), fill=c)
    return im


def contacts():
    """Mating face of an empty slot's connector blocks: 10 x 398.8 mm."""
    im, d = canvas(10, 398.8, (22, 22, 23))
    for row in range(6):
        y0 = (row * 66.5 + 4) * K
        d.rectangle((14, y0, 25, y0 + 58 * K), fill=(6, 6, 7))
        for q in range(18):
            y = y0 + 3.2 * K * q + 3
            d.rectangle((9, y, 14, y + 6), fill=(168, 134, 62))
            d.rectangle((25, y, 30, y + 6), fill=(168, 134, 62))
    return im


def m9300(k=6):
    """Face of the Unibus terminator as far as K4 and C2 show it: brown laminate, four small packages in a column near the
    front edge, a field of upright resistors behind them. Front edge at the left. 200 x 131 mm. Behind the field: ESTIMATE, left bare."""
    im, d = canvas(200, 131, (84, 80, 62), k)
    r = random.Random(3)
    for _ in range(46):
        x, y, n = r.uniform(6, 120) * k, r.uniform(4, 126) * k, r.uniform(8, 34) * k
        d.line((x, y, x + n, y), fill=(104, 100, 78), width=3)
    for i in range(17):
        for j in range(3):
            x, y = (70 + 6.4 * j) * k, (12 + 6.2 * i) * k
            d.ellipse((x - 7, y - 7, x + 7, y + 7), fill=(176, 160, 122), outline=(52, 46, 36))
            d.ellipse((x - 2, y - 2, x + 2, y + 2), fill=(50, 44, 34))
    for y in (16, 48, 82, 112):
        for x in (15, 22):
            d.ellipse((x * k - 6, y * k - 6, x * k + 6, y * k + 6), fill=(190, 178, 140))
    return im


def h317(k=4):
    """Terminal distribution panel: pale epoxy with its conductors, 482.6 x 133; the connectors are modelled (K6)."""
    im, d = canvas(482.6, 133, (148, 146, 118), k)
    r = random.Random(8)
    for i in range(16):
        x = (482.6 / 16 * (i + 0.5)) * k
        for j in range(9):
            y = (78 + 3 * j) * k
            to = x + r.choice((-1, 1)) * r.uniform(20, 90) * k
            d.line((x + (j - 4) * 9, 66 * k, x + (j - 4) * 9, y, to, y), fill=(124, 124, 98), width=3)
    t = art.text("SIDE 1", "Helvetica", 4 * k * 1.3, (60, 56, 44), 1)
    im.paste(t, (round(280 * k), round(118 * k)), t)
    return im


def strip(s, w, h, k, bg, ink, size):
    im, _ = canvas(w, h, bg, k)
    t = art.text(s, "Helvetica:bold", size * k * 1.38, ink, 1)
    if t.width > im.width * 0.94:
        t = t.resize((round(im.width * 0.94), t.height), art.Image.LANCZOS)
    im.paste(t, (round((im.width - t.width) / 2), round((im.height - t.height) / 2)), t)
    return im


def vents(d, x0, y0, cols, n, ln, gap, step, k, shift=0.0):
    """Lying slots with round ends, every other row moved along by `shift`."""
    for i in range(n):
        for c in range(cols):
            x, y = x0 + c * (ln + gap) + (shift if i % 2 else 0), y0 + i * step
            d.rounded_rectangle((x * k, y * k, (x + ln) * k, (y + 2.4) * k), 1.2 * k, fill=(16, 26, 22))


def galvanised(w, h, k, seed, base=(152, 158, 158), spread=7):
    im, d = canvas(w, h, base, k)
    r = random.Random(seed)
    for _ in range(420):
        x, y, a = r.randrange(im.width), r.randrange(im.height), r.randint(14, 70)
        g = r.randint(-spread, spread)
        d.polygon(
            [(x + a * r.uniform(-1, 1), y + a * r.uniform(-1, 1)) for _ in range(4)], fill=tuple(c + g for c in base)
        )
    return im, d


def h7130_side(k=4):
    """Broad side of the power supply, 237 x 320 mm, read upright; on the machine it hangs upside down (K5). The words on the
    blue plate and in the two warnings cannot be read in the photo and are drawn as grey lines."""
    im, d = galvanised(237, 320, k, 1)
    for x in (9, 226):
        d.rectangle((x * k, 12 * k, (x + 2) * k, 200 * k), fill=RED)
    d.rectangle((92 * k, 20 * k, 150 * k, 68 * k), fill=RED)
    for a in (
        (99, 26, 104, 52),
        (99, 47, 114, 52),
        (122, 26, 127, 52),
        (137, 26, 142, 52),
        (127, 36, 137, 41),
    ):  # the mark: L and H
        d.rectangle([q * k for q in a], fill=WHITE)
    for s, x, y, z, ink in (("RESEARCH", 121, 60, 6, WHITE), ("Mighty MITE", 121, 77, 6, RED)):
        t = art.text(s, "Helvetica:bold", z * k * 1.38, ink, 1)
        im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)
    for x, s in ((40, "DANGER"), (134, "WARNING")):
        d.rectangle((x * k, 88 * k, (x + 62) * k, 118 * k), outline=RED, width=3)
        t = art.text(s, "Helvetica:bold", 4.2 * k * 1.38, RED, 1)
        im.paste(t, (round((x + 31) * k - t.width / 2), round(90 * k)), t)
        for i in range(5):
            d.rectangle(
                ((x + 5) * k, (99 + 3.4 * i) * k, (x + 56 - 5 * (i % 2)) * k, (99.7 + 3.4 * i) * k),
                fill=(176, 112, 112),
            )
    d.rectangle((72 * k, 128 * k, 168 * k, 164 * k), fill=(36, 48, 118))
    for i in range(7):
        d.rectangle((78 * k, (133 + 4 * i) * k, (150 - 9 * (i % 3)) * k, (134.2 + 4 * i) * k), fill=(122, 130, 176))
    vents(d, 26, 186, 5, 16, 30, 8, 7, k, 5)
    return im


def h7130_end(k=4):
    """The narrow end that looks out of the rear, 129 x 320: thirteen rows of three slots at the top (C6)."""
    im, d = galvanised(129, 320, k, 2, (196, 199, 196), 2)  # bare aluminium, brighter than the side
    vents(d, 16, 26, 3, 13, 26, 6, 9.6, k, 4)
    for x, y in ((100, 10), (110, 308)):
        d.ellipse(
            ((x - 3) * k, (y - 3) * k, (x + 3) * k, (y + 3) * k), fill=(196, 200, 198), outline=(90, 94, 94), width=2
        )
    return im


def inlet(k=6):
    """Inset plate low on the drawer's rear, 158 x 92 mm (C6, K5): fan opening, two grilles, legends."""
    im, d = canvas(158, 92, (38, 39, 44), k)
    d.rectangle((3, 3, im.width - 4, im.height - 4), outline=(78, 80, 88), width=3)
    for i in range(30):
        x = 8 + 4.0 * i
        d.rectangle((x * k, 8 * k, (x + 2.2) * k, 36 * k), fill=(8, 8, 9))
    d.ellipse((12 * k, 8 * k, 40 * k, 36 * k), outline=(98, 100, 106), width=6)
    for i in range(8):
        d.rectangle(((8 + 4 * i) * k, 52 * k, (10.2 + 4 * i) * k, 82 * k), fill=(8, 8, 9))
    for s, x, y, z in (("J1", 82, 48, 4), ("ON", 118, 48, 3), ("OFF", 118, 82, 3)):
        t = art.text(s, "Helvetica:bold", z * k * 1.38, WHITE, 1)
        im.paste(t, (round(x * k), round(y * k)), t)
    return im


def mesh(w, h, k=6, bg=(44, 45, 50), pitch=2.4):
    """Perforated black strip in front of the foot rail and on the drawer's front frame."""
    im, d = canvas(w, h, bg, k)
    y, odd = 1.0, 0
    while y < h:
        x = 1.0 + odd * pitch / 2
        while x < w:
            d.ellipse(((x - 0.6) * k, (y - 0.6) * k, (x + 0.6) * k, (y + 0.6) * k), fill=(12, 12, 14))
            x += pitch
        y, odd = y + pitch * 0.87, 1 - odd
    return im


def pins25(k=16):
    """25 gold pins in a D shell, upright: 8.4 x 38 mm."""
    im, d = canvas(8.4, 38, (70, 60, 40), k)
    for n, x in ((13, 2.8), (12, 5.6)):
        for i in range(n):
            y = 19 + (i - (n - 1) / 2) * 2.77
            d.ellipse(((x - 0.6) * k, (y - 0.6) * k, (x + 0.6) * k, (y + 0.6) * k), fill=(214, 178, 92))
    return im


def fan_card(k=5):
    """Paper label on the blower: the maker's name reads in C2, the typed lines do not."""
    im, d = canvas(120, 64, (206, 200, 178), k)
    t = art.text("Torin", "Helvetica", 7 * k * 1.38, (40, 40, 42), 1)
    im.paste(t, (22 * k, 5 * k), t)
    for a in range(6):
        q = a * math.pi / 3
        d.line((14 * k, 11 * k, (14 + 4.4 * math.cos(q)) * k, (11 + 4.4 * math.sin(q)) * k), fill=(40, 40, 42), width=7)
    for i in range(9):
        for x, n in ((8, 34 - 7 * (i % 3)), (64, 40 - 9 * (i % 2))):
            d.rectangle((x * k, (22 + 4.4 * i) * k, (x + n) * k, (22.8 + 4.4 * i) * k), fill=(160, 154, 136))
    return im


def supply_top(k=3):
    """Lid of the option drawer's supply section from above, 432 x 153 mm, front at the bottom (DEC drawing E-UA-BA11-K): a closed
    left half with the warning label, an opening, and at the right two regulators with their fins. Colours by the H7130: ESTIMATE."""
    im, d = canvas(432, 153, (52, 54, 59), k)

    def box(x0, x1, y0, y1, fill, line=None, width=2):
        d.rectangle((x0 * k, (153 - y1) * k, x1 * k, (153 - y0) * k), fill=fill, outline=line, width=width)

    box(0, 190, 0, 150, (58, 60, 66), (28, 29, 32))
    box(0, 190, 44, 47, (34, 35, 39))
    box(52, 132, 63, 120, (206, 188, 92), (30, 30, 32), 3)
    for i, s in enumerate(("DANGER", "HIGH", "VOLTAGE")):
        t = art.text(s, "Helvetica:bold", 10 * k * 1.38, (30, 30, 32), 1)
        im.paste(t, (round(92 * k - t.width / 2), round((153 - 114 + 17 * i) * k)), t)
    box(190, 242, 6, 150, (20, 20, 22))
    box(242, 284, 18, 150, (76, 79, 84), (28, 29, 32))
    d.pieslice((249 * k, 40 * k, 277 * k, 96 * k), 0, 360, fill=(16, 16, 18))
    for x0, n in ((288, "REG 2 (H744)"), (360, "REG 1 (H745)")):
        box(x0, x0 + 66, 16, 150, (150, 153, 154), (40, 42, 44))
        for i in range(10):
            box(x0 + 3 + 6.4 * i, x0 + 5.6 + 6.4 * i, 18, 148, (52, 54, 57))
        box(x0 + 27, x0 + 37, 48, 116, (150, 153, 154))
        t = art.text(n, "Helvetica:bold", 6 * k * 1.38, (40, 42, 44), 1).rotate(90, expand=True)
        im.paste(t, (round((x0 + 32) * k - t.width / 2), round((153 - 82) * k - t.height / 2)), t)
    return im


def artwork(a):
    names = sorted({"M8629", "M8618", "M8623", "M8622", "M8620", "M8621", "M8619", "M8616", "M7295", "M7294"})
    grips = ("M9300", "M9014", "M7297", "M7296", "M5904", "M7819", "M7295", "M7294", "M688", "M9202")
    pics = [("ribbon", ribbon()), ("wrap_cpu", wrap(20, 1, True)), ("wrap_rh", wrap(9, 2, False)), ("below", below()), ("slot", contacts()),
            ("m9300", m9300()), ("h317", h317()), ("psu_side", h7130_side()), ("psu_end", h7130_end()), ("inlet", inlet()), ("mesh", mesh(100, 20)),
            ("pins25", pins25()), ("torin", fan_card()), ("ba_top", supply_top())]  # fmt: skip
    plates = [("t_" + n, strip(n, 12, 4.6, 12, (196, 190, 170), (150, 40, 36), 2.6)) for n in names]
    pics += plates
    pics += [("g_" + n, strip(n, 12, 10, 14, (150, 40, 88), WHITE, 3.2)) for n in grips]
    pics += [("batt", strip("H775 BATT BACKUP CONN ONLY", 40, 7, 10, (30, 30, 33), WHITE, 2.8))]
    uv, rects = ia.pack(pics, f"{a}/ks10_inside.png", (4096, 4096), EXTRA)
    return {"in_uv": uv, "in": rects} | ks10_racks_board_art.artwork(a, EXTRA, plates)
