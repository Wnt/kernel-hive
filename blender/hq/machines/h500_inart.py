"""Printed matter for the inside of the H500 build: the bare N7 Z370 board, chip tops, sockets, labels, painted hole fields. One opaque
atlas, `h5_inside.png`, serves every inner part. The board is drawn from h500_layout.py, everything else from the photos named in
h500.sources.md, "Inside". Labels are set anew; serial numbers and bar codes of single parts are left out.
"""

import math
import random

import art
from machines import h500_layout as lay
from machines.h500_art import Board, psu_side, radiator_side, shroud_patch, trident
from machines.h500_gpuart import back_plate, card_board, fan_hub, fins, side_word
from machines.ibm5160_open_art import mix, pack

MASK, TRACE, SILK = (27, 28, 31), (39, 41, 45), (198, 200, 204)
COLOURS = {
    "ink": (26, 26, 28), "black": (32, 32, 35), "dark": (18, 18, 20), "steelblack": (52, 52, 56), "plastic": (38, 38, 41), "rubber": (24, 24, 26), "hole": (6, 6, 7),
    "chip": (44, 45, 48), "socket": (24, 24, 26), "pin": (190, 190, 184), "gold": (206, 172, 92), "solder": (202, 204, 203), "tin": (190, 191, 193), "tind": (128, 130, 134),
    "captop": (118, 136, 160), "steelcan": (64, 74, 90), "goldcan": (206, 172, 96), "whitecan": (214, 216, 218), "mlcc": (176, 150, 116), "tan": (130, 104, 78), "white": (222, 223, 228), "cover": (222, 223, 228),
    "whited": (176, 178, 184), "ferrite": (92, 95, 100), "choke": (70, 71, 75), "copper": (196, 124, 84), "copperd": (158, 94, 62), "paste": (150, 152, 156), "lid": (196, 196, 194), "pcbg": (38, 38, 42), "substrate": (38, 96, 78),
    "die": (206, 210, 214), "pcbk": (30, 31, 34), "pad": (150, 158, 190), "nickel": (196, 192, 186), "nickeld": (120, 116, 112), "blue": (38, 92, 196), "purple": (66, 44, 172), "greyplug": (92, 96, 106),
    "amber": (220, 172, 60), "sleeve": (22, 22, 24), "sleeveb": (40, 40, 43), "ivory": (206, 196, 172), "digit": (108, 112, 116), "red": (170, 40, 36), "alu": (166, 168, 172),
}  # fmt: skip


def bundles(b, back):
    """Tracks: buses from the processor to the memory, slots and chipset, then short ones everywhere."""
    rng = random.Random("n7" + str(back))
    ca, cb = lay.CPU
    c = TRACE if not back else mix(MASK, TRACE, 0.8)

    def run(p, q, n, gap):
        dx, dy = q[0] - p[0], q[1] - p[1]
        s, t = math.copysign(1, dx), math.copysign(1, dy)
        d = min(abs(dx), abs(dy))
        for i in range(n):
            o = (i - n / 2) * gap
            if abs(dx) >= abs(dy):
                h = (abs(dx) - d) * 0.5
                pts = [(p[0], p[1] + o), (p[0] + s * h, p[1] + o), (p[0] + s * (h + d), q[1] + o), (q[0], q[1] + o)]
            else:
                h = (abs(dy) - d) * 0.5
                pts = [(p[0] + o, p[1]), (p[0] + o, p[1] + t * h), (q[0] + o, p[1] + t * (h + d)), (q[0] + o, q[1])]
            b.line(pts, c, 0.16)

    for i in range(5):
        run((ca + 18, cb - 34 + 15 * i), (182, 24 + 27 * i), 16, 0.42)
    for i in range(4):
        run((ca - 26 + 14 * i, cb + 20), (52 + 22 * i, 178), 14, 0.5)
    run((ca + 24, cb + 20), (190, 200), 22, 0.45)
    run((174, 214), (152, 262), 16, 0.5)
    run((172, 236), (74, 206), 12, 0.6)
    run((172, 246), (84, 284), 12, 0.6)
    run((176, 258), (100, 296), 14, 0.6)
    run((214, 224), (236, 236), 10, 0.7)
    run((36, 150), (20, 252), 10, 0.7)
    for _ in range(420):
        x, y = rng.uniform(4, lay.W - 4), rng.uniform(4, lay.H - 4)
        a, e = rng.choice(((1, 0), (0, 1), (0.7, 0.7), (0.7, -0.7))), rng.uniform(3, 14)
        b.line([(x, y), (x + a[0] * e, y + a[1] * e)], c, 0.18)
    for _ in range(1500):
        x, y = rng.uniform(3, lay.W - 3), rng.uniform(3, lay.H - 3)
        b.dot(x, y, 0.22, mix(MASK, (110, 104, 92), 0.45))


def hole(b, x, y, r, ring_, back=False):
    b.dot(x, y, ring_, MASK)
    b.ring(x, y, ring_, 0.5, (186, 170, 140))
    for i in range(8):
        t = math.tau * i / 8
        b.dot(x + (r + 1.3) * math.cos(t), y + (r + 1.3) * math.sin(t), 0.62, (206, 200, 186))
    b.dot(x, y, r, (8, 8, 9))


def board():
    b = Board(lay.W, lay.H, 6.4, MASK)
    bundles(b, False)
    for x, y, w, h, c in lay.small():
        pad = (150, 152, 154)
        if w > h:
            b.box(x - w / 2 - 0.35, y - h / 2, x + w / 2 + 0.35, y + h / 2, pad)
        else:
            b.box(x - w / 2, y - h / 2 - 0.35, x + w / 2, y + h / 2 + 0.35, pad)
        b.box(x - w / 2 + 0.05, y - h / 2, x + w / 2 - 0.05, y + h / 2, COLOURS[c])
    for x, y, w, h, _ in lay.CHIPS:
        b.box(x - w / 2 - 1.1, y - h / 2 - 1.1, x + w / 2 + 1.1, y + h / 2 + 1.1, (44, 46, 50))
        for i in range(int(w / 0.8)):
            for s in (-1, 1):
                b.box(x - w / 2 + 0.3 + 0.8 * i, y + s * (h / 2 + 0.4) - 0.5, x - w / 2 + 0.65 + 0.8 * i, y + s * (h / 2 + 0.4) + 0.5, (170, 172, 172))  # fmt: skip
        b.line([(x - w / 2 - 1.4, y - h / 2 - 1.4), (x - w / 2 + 0.6, y - h / 2 - 1.4)], SILK, 0.16)
        b.line([(x - w / 2 - 1.4, y - h / 2 - 1.4), (x - w / 2 - 1.4, y - h / 2 + 0.6)], SILK, 0.16)
    for x, y, d, _, _ in lay.CANS:
        b.ring(x, y, d / 2 + 0.7, 0.18, (120, 122, 126))
    for p in lay.SCREWS:
        hole(b, *p, 2.0, 4.6)
    for x, y in lay.HOLES:
        b.dot(x, y, 2.1, (8, 8, 9))
        for i in range(4):
            t = math.tau * i / 4
            b.dot(x + 3.6 * math.cos(t), y + 3.6 * math.sin(t), 0.4, (190, 150, 110))
    ca, cb = lay.CPU  # print round the socket, its first corner at the lower left
    b.line([(ca - 30, cb - 31), (ca + 30, cb - 31), (ca + 30, cb + 29), (ca - 30, cb + 29), (ca - 30, cb - 31)], SILK, 0.25)  # fmt: skip
    b.poly([(ca - 28.6, cb + 27.6), (ca - 28.6, cb + 23.4), (ca - 24.4, cb + 27.6)], SILK)
    b.mark(83.4, 193.2, 35.6, (232, 233, 236))
    b.text("N7 Z370", 133.5, 217.0, 4.4, SILK, "Inter:semibold", "lm")
    for x, y, cap, s in lay.WORDS:
        b.text(s, x, y, cap, SILK, "Menlo", "lm")
    b.line([(21, 160), (21, 170), (25, 174), (25, 206), (23, 209)], (170, 172, 176), 0.35)  # border of the sound part
    b.line([(36, 293), (38.6, 295.6), (38.6, 304)], (170, 172, 176), 0.4)
    b.text("AUDIO", 14, 260, 1.4, SILK, "Menlo")
    for x, y, r in ((5.8, 186.5, 1.7), (236.8, 180, 1.7), (151, 200, 1.7), (232, 11, 1.2), (10, 299, 1.2)):
        b.dot(x, y, r, (206, 172, 140))
        b.dot(x, y, r * 0.62, (60, 40, 30))
    for x, y in ((41.4, 16.4), (60.6, 16.4), (238, 150)):  # lamps
        b.box(x - 1.4, y - 1.4, x + 1.4, y + 1.4, (226, 228, 230), 0.2)
    return b.done()


def board_back():
    """Solder side, drawn as one sees it (the rear edge on the right). Only the field round the processor is known from a photo
    (valk-takapuoli-koottu, through the tray's opening); the rest follows the sockets on the other side."""
    b = Board(lay.W, lay.H, 4.4, MASK)
    bundles(b, True)
    pin = (176, 178, 176)

    def m(x):
        return lay.W - x

    for x in lay.DIMMS:
        for j in range(2):
            for i in range(72):
                y = 17 + i * 1.86 + (4 if i > 35 else 0)
                b.dot(m(x - 2.0 + 3.6 * j), y, 0.42, pin)
                b.dot(m(x - 0.8 + 3.6 * j), y + 0.9, 0.42, pin)
    for _, x0, y, n in lay.SLOTS:
        for i in range(int(n / 1.0) - 3):
            for j in range(4):
                if not 12 < i < 14:
                    b.dot(m(x0 + 2.6 + i + 0.5 * (j % 2)), y - 3.2 + 2.1 * j, 0.34, pin)
    for x, y, d, _, _ in lay.CANS:
        for s in (-1.25, 1.25):
            b.dot(m(x + s), y, 0.75, (206, 207, 205))
    for x, y, w, h in lay.CHOKES:
        for s in (-1, 1):
            b.dot(m(x + s * 2 * (w < h)), y + s * 2 * (w > h), 0.7, (206, 207, 205))
    for x, y, n, rows, _ in lay.HEADERS:
        for i in range(n):
            for j in range(rows):
                b.dot(m(x + (i - (n - 1) / 2) * 2.54), y + (j - (rows - 1) / 2) * 2.54, 0.7, (206, 207, 205))
    for (x, y), nx, ny in ((lay.ATX, 2, 12), (lay.ATX12, 4, 2)):
        for i in range(nx):
            for j in range(ny):
                b.dot(m(x + (i - (nx - 1) / 2) * 4.2), y + (j - (ny - 1) / 2) * 4.2, 1.1, (206, 207, 205))
    for y0, n in ((14, 2), (31, 1), (45, 3), (68, 1), (84, 4), (111, 3), (142, 6)):  # rear sockets
        for i in range(n):
            for j in range(3):
                b.dot(m(6 + 5 * j), y0 + (i - (n - 1) / 2) * 5, 0.9, (206, 207, 205))
    rng = random.Random("back")
    for x0, y0, x1, y1, n in (
        (60, 20, 170, 56, 60),
        (70, 58, 84, 130, 40),
        (40, 100, 60, 150, 20),
        (100, 150, 240, 290, 60),
    ):
        for _ in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
            b.box(m(x) - 0.9, y - 0.4, m(x) + 0.9, y + 0.4, (150, 152, 154))
            b.box(m(x) - 0.5, y - 0.4, m(x) + 0.5, y + 0.4, (120, 98, 74))
    for p in lay.SCREWS:
        hole(b, m(p[0]), p[1], 2.0, 4.6)
    ca, cb = lay.CPU
    b.box(m(ca) - 11, cb - 11, m(ca) + 11, cb + 11, (34, 35, 38))  # capacitors in the plate's window
    for i in range(5):
        for j in range(6):
            b.box(m(ca) - 8 + 3.4 * i, cb - 8 + 2.8 * j, m(ca) - 6 + 3.4 * i, cb - 7 + 2.8 * j, (170, 140, 104))
    return b.done()


# --- sockets and small parts ----------------------------------------------------------------------------


def slot(n, k=9):
    """PCI Express socket from above: `n` mm long, key 13.5 mm from its first end."""
    b = Board(n, 7.4, k, (26, 26, 29))
    b.box(1.2, 2.9, n - 1.2, 4.5, (6, 6, 7))
    b.box(13.0, 2.4, 14.9, 5.0, (30, 30, 33))
    for i in range(int(n - 4)):
        if 10.8 < i < 13:
            continue
        for y in (1.1, 5.3):
            b.box(2.0 + i, y, 2.45 + i, y + 1.0, (92, 82, 58))
    return b.done()


def dimm(k=8):
    b = Board(146, 6.6, k, (24, 24, 27))
    b.box(6, 2.5, 140, 4.1, (6, 6, 7))
    b.box(75.0, 1.9, 77.6, 4.7, (30, 30, 33))
    for i in range(144):
        x = 6.6 + 0.92 * i
        if not 74 < x < 78.4:
            for y in (1.2, 4.5):
                b.box(x, y, x + 0.4, y + 0.8, (120, 104, 66))
    return b.done()


def cells(nx, ny, pitch, k=10, body=(26, 26, 29), pins=(196, 170, 100)):
    b = Board(nx * pitch, ny * pitch, k, body)
    for i in range(nx):
        for j in range(ny):
            x, y = (i + 0.5) * pitch, (j + 0.5) * pitch
            b.box(
                x - pitch * 0.4,
                y - pitch * 0.4,
                x + pitch * 0.4,
                y + pitch * 0.4,
                (8, 8, 9),
                0.7 if (i + j) % 2 else 0.2,
            )
            b.box(x - 0.6, y - 0.6, x + 0.6, y + 0.6, pins)
    return b.done()


def contacts(k=10):
    """LGA1151 socket: springs in two halves round an empty middle."""
    b = Board(38, 38, k, (24, 24, 26))
    for i in range(40):
        for j in range(40):
            x, y = 1.4 + 0.905 * i, 1.4 + 0.905 * j
            if abs(x - 19) < 5.6 and abs(y - 19) < 7.6:
                continue
            b.box(x - 0.26, y - 0.13, x + 0.26, y + 0.16, (196, 168, 100))
    b.box(13.6, 11.6, 24.4, 26.4, (12, 12, 13))
    return b.done()


def lands(k=9):
    b = Board(37.5, 37.5, k, (44, 104, 84))
    for i in range(40):
        for j in range(40):
            x, y = 1.1 + 0.905 * i, 1.1 + 0.905 * j
            if abs(x - 18.75) < 5.8 and abs(y - 18.75) < 7.8:
                continue
            b.dot(x, y, 0.33, (208, 178, 104))
    rng = random.Random("cpu")
    for i in range(4):
        for j in range(6):
            if rng.random() < 0.85:
                b.box(14.6 + 2.2 * i, 12.4 + 2.2 * j, 16.0 + 2.2 * i, 13.2 + 2.2 * j, (180, 156, 122))
    return b.done()


def lid(k=12):
    """Heat spreader. No model name: no photo of this build shows the processor."""
    b = Board(28, 28, k, (190, 190, 188))
    for i in range(140):
        c = 186 + (i * 37) % 9
        b.line([(0, i * 0.2), (28, i * 0.2)], (c, c, c - 1), 0.1)
    b.text("INTEL", 14, 8.4, 2.4, (96, 97, 98), "Inter:medium")
    b.text("LGA1151", 14, 13.4, 1.8, (104, 105, 106), "Inter:medium")
    return b.done()


def m2(k=10):
    b = Board(22, 5.6, k, (32, 32, 35))
    for i in range(38):
        b.box(1.4 + 0.5 * i, 0.3, 1.64 + 0.5 * i, 1.5, (196, 168, 100))
    b.box(0.8, 2.4, 21.2, 3.8, (8, 8, 9))
    return b.done()


def digits(k=10):
    b = Board(15, 12.4, k, (60, 63, 66))
    for x in (3.9, 11.1):
        b.box(x - 3.4, 0.6, x + 3.4, 11.8, (96, 101, 104), 0.3)
        c = (170, 174, 176)
        for y in (2.0, 6.2, 10.4):
            b.line([(x - 1.5, y), (x + 1.5, y)], c, 0.8)
        for s in (-1.9, 1.9):
            b.line([(x + s, 2.6), (x + s, 5.6)], c, 0.8)
            b.line([(x + s, 6.8), (x + s, 9.8)], c, 0.8)
    return b.done()


def button(kind, k=12):
    b = Board(9.4, 9.4, k, (28, 28, 31))
    if kind == "POWER":
        b.ring(4.7, 4.9, 1.9, 0.45, (150, 152, 158), -60, 240)
        b.line([(4.7, 2.2), (4.7, 4.6)], (150, 152, 158), 0.45)
    else:
        b.text(kind, 4.7, 4.7, 1.3, (150, 152, 158), "Inter:semibold")
    return b.done()


def cell(k=10):
    b = Board(20, 20, k, (198, 199, 198))
    b.ring(10, 10, 9.0, 0.3, (150, 152, 152))
    b.text("+", 10, 4.4, 3.4, (92, 93, 94), "Inter:medium")
    b.text("CR2032", 10, 9.8, 2.2, (92, 93, 94), "Inter:semibold")
    b.text("3V", 10, 13.8, 2.0, (92, 93, 94), "Inter:medium")
    return b.done()


# --- white covers ---------------------------------------------------------------------------------------

WHITE = COLOURS["cover"]


def corner(k=8):
    """Upper faces of the corner cover: five rows of holes in the rear arm, four in the upper one; they shrink outwards."""
    (a0, a1), (b0, b1) = lay.CORNER["a"], lay.CORNER["b"]
    b = Board(lay.CORNER["end_a"] - a0, lay.CORNER["end_b"] - b0, k, WHITE)
    for i, a in enumerate((38.2, 42.4, 46.3, 50.2, 54.4)):
        for j in range(28):
            y = 134.4 - 4.05 * j
            if y - b0 > (a - a0) * (b1 - b0) / (a1 - a0) + 1.4:
                b.dot(a - a0, y - b0, 0.85 + 0.17 * i, (14, 14, 16))
    for i, q in enumerate((18.7, 22.6, 26.8, 30.7)):
        for j in range(33):
            x = 162.4 - 4.05 * j
            if (x - a0) * (b1 - b0) / (a1 - a0) > q - b0 + 1.4:
                b.dot(x - a0, q - b0, 0.8 + 0.2 * i, (14, 14, 16))
    b.line([(0, 0), (a1 - a0, b1 - b0)], (170, 172, 178), 0.3)
    return b.done()


def grille(k=8):
    a0, b0, a1, b1 = lay.GRILLE
    b = Board(a1 - a0, b1 - b0, k, WHITE)
    for a, r in ((171.3, 1.45), (176.0, 1.4), (181.0, 1.3), (186.6, 1.15), (193.0, 1.0), (199.0, 0.85), (205.6, 0.7), (212.3, 0.55)):  # fmt: skip
        for j in range(16):
            b.dot(a - a0, 201.2 + 4.0 * j - b0, r, (14, 14, 16))
    return b.done()


def top_panel(k=9):
    a0, b0, a1, b1 = lay.TOPPANEL
    b = Board(a1 - a0, b1 - b0, k, WHITE)
    b.mark(53.6, 3.2, 28.6, (204, 206, 212))
    b.mark(53.6, 3.2, 28.6, (184, 186, 194), 0.12)
    return b.done()


# --- memory, power supply, cooler, ports --------------------------------------------------------------------


def module(front, k=8):
    """Plain dark heat spreader with its gold contacts below: the build's photos show no maker's name."""
    b = Board(133, 32, k, (34, 34, 37))
    for i in range(260):
        c = 33 + (i * 29) % 6
        b.line([(0, 0.1 * i), (133, 0.1 * i)], (c, c, c + 2), 0.06)
    b.box(0, 25.6, 133, 32, (30, 32, 34))
    for i in range(142):
        x = 2.0 + 0.9 * i
        if not 71.4 < x < 74.6:
            b.box(x, 28.6, x + 0.6, 32, (206, 174, 96))
    b.box(71.6, 28.4, 74.0, 32, (8, 8, 9))
    b.line([(72, 0), (72, 25)], (20, 20, 22), 0.5)
    b.line([(0, 25.4), (133, 25.4)], (14, 14, 15), 0.4)
    return b.done()


PSUBG = (46, 46, 50)


def psu_sockets(k=9):
    """Socket side of the E850 (psu-e850-16), 150 x 86 mm; every place read off the photo squared up by the case's corners."""
    b = Board(150, 86, k, PSUBG)
    ink = (150, 152, 158)

    def p(x, y):
        return (x - 55) / 9.26, (y - 165) / 9.1

    def block(x0, x1, y0, n):
        (a0, c0), (a1, c1) = p(x0, y0), p(x1, y0 + 100)
        b.box(a0, c0, a1, c1, (20, 20, 22))
        w = (a1 - a0) / n
        for i in range(n):
            for j in range(2):
                x, y = a0 + w * (i + 0.5), c0 + (c1 - c0) * (0.27 + 0.46 * j)
                b.box(x - w * 0.42, y - 2.0, x + w * 0.42, y + 2.0, (7, 7, 8), 0.8 if (i + j) % 2 else 0.2)
                b.box(x - 0.5, y - 0.5, x + 0.5, y + 0.5, (216, 200, 160))
        t = (a0 + a1) / 2
        b.box(t - 2.2, c0 - 5.0, t + 2.2, c0, (12, 12, 13))

    for x0, x1, n in ((312, 522, 5), (526, 888, 9), (892, 1060, 4), (1064, 1232, 4)):
        block(x0, x1, 388, n)
    for x0, x1, n in ((314, 448, 3), (452, 584, 3), (588, 718, 3), (722, 888, 4), (892, 1060, 4), (1064, 1232, 4)):
        block(x0, x1, 644, n)
    for s, x, y in (("20+4PIN", 596, 324), ("CPU", 1060, 321), ("PERIPHERAL & SATA", 510, 779), ("PCI-E", 970, 776), ("MINI-USB", 186, 453), ("DO NOT USE MODULAR CABLES FROM OTHER POWER SUPPLIES", 800, 831)):  # fmt: skip
        b.text(s, *p(x, y), 1.75, ink, "Menlo")
    for x0, x1, y, d in ((304, 882, 316, 3), (892, 1230, 312, 3), (312, 714, 790, -3), (724, 1228, 784, -3)):
        for x, s in ((x0, 1), (x1, -1)):
            a, c = p(x, y)
            b.line([(a + 2.6 * s, c), (a, c), (a, c + d)], ink, 0.22)
    a, c = p(356, 834)
    b.poly([(a, c - 3.2), (a + 3.2, c + 2.4), (a - 3.2, c + 2.4)], ink)
    b.text("!", a, c + 0.4, 2.8, PSUBG, "Inter:bold")
    a, c = p(207, 562)
    b.box(a - 7.8, c - 8.4, a + 7.8, c + 8.4, (38, 38, 42), 1.5)
    b.box(a - 5.4, c - 7.0, a + 5.4, c + 7.0, (42, 42, 46), 1)
    b.box(a - 2.3, c - 4.3, a + 2.3, c + 4.3, (190, 180, 164), 0.6)
    b.box(a - 1.8, c - 3.8, a + 1.8, c + 3.8, (14, 14, 16), 0.4)
    a, c = p(207, 815)
    b.box(a - 4.9, c - 4.8, a + 4.9, c + 4.8, (22, 22, 24))
    b.mark(a - 4.4, c - 2.6, 8.8, (226, 227, 231))
    b.text("WARRANTY VOID", a, c + 1.3, 0.8, ink, "Menlo")
    b.text("IF REMOVED", a, c + 2.8, 0.8, ink, "Menlo")
    for x, y in ((335, 559), (1061, 556), (1291, 823)):
        a, c = p(x, y)
        b.dot(a, c, 2.7, (22, 22, 24))
        b.line([(a - 1.3, c), (a + 1.3, c)], (6, 6, 7), 0.6)
        b.line([(a, c - 1.3), (a, c + 1.3)], (6, 6, 7), 0.6)
    b.line([(0, 77.0), (150, 77.0)], (12, 12, 13), 0.35)
    return b.done()


def psu_label(k=9):
    """Rating plate of the E850 (psu-e850-13), 129 x 62 mm. Serial number and bar code left out."""
    b = Board(129, 62, k, (16, 16, 19))
    ink = (208, 209, 214)
    b.box(0, 0, 129, 62, (98, 82, 190), 2)
    b.box(0.8, 0.8, 128.2, 61.2, (17, 17, 20), 1.5)
    b.mark(50.6, 3.4, 26, (236, 237, 240))
    for y in (13, 18.4, 23.2, 28.0, 39.0):
        b.line([(3, y), (69 if y > 14 else 126, y)], (98, 82, 190), 0.25)
    rows = [
        ("PRODUCT TYPE", "Switching Power Supply", 15.6),
        ("MODEL NO.", "NP-1PM-E850A", 20.8),
        ("AC INPUT RATING", "100-240Vac 12-6A 50-60Hz", 25.6),
    ]
    for s, t, y in rows:
        b.text(s, 3.4, y, 1.35, ink, "Inter:medium", "lm")
        b.text(t, 22, y, 1.35, ink, "Menlo", "lm")
    b.text("DC OUTPUT RATING", 3.4, 33, 1.35, ink, "Inter:medium", "lm")
    for i, (v, q, w) in enumerate((("+3.3V", "20A", ""), ("+5V", "20A", "100W"), ("+12V", "70A", "840W"), ("-12V", "0.3A", "3.6W"), ("+5Vsb", "3A", "15W"))):  # fmt: skip
        for s, y in ((v, 30), (q, 33), (w, 36.4)):
            b.text(s, 26 + 9.6 * i, y, 1.3, ink, "Menlo")
    b.box(71, 17.6, 81.4, 32, (222, 178, 64), 1)
    b.text("80", 76.2, 22.4, 4.6, (20, 20, 22), "Inter:black")
    b.text("PLUS", 76.2, 26.6, 1.7, (20, 20, 22), "Inter:bold")
    b.text("GOLD", 76.2, 29.8, 1.5, (20, 20, 22), "Inter:bold")
    for i, s in enumerate(("FC", "CE", "TUV", "RCM", "CCC", "EAC", "RoHS")):
        x, y = 87 + 10 * (i % 4), 20.4 + 8 * (i // 4)
        b.ring(x, y, 3.2, 0.3, ink)
        b.text(s, x, y, 1.4, ink, "Inter:bold")
    b.text("CAUTION!  HAZARDOUS!", 4, 42.2, 2.0, ink, "Inter:bold", "lm")
    for s, y in (("Do not remove this cover! Trained service people only! No serviceable components inside!", 45.6), ("ATTENTION! DANGEREUX!", 49.0), ("VORSICHT! GEFÄHRLICH!", 52.4), ("NZXT, Inc.  Designed in Los Angeles, California.  Made in China.", 57.4)):  # fmt: skip
        b.text(s, 4, y, 1.2, ink, "Inter:medium", "lm")
    b.box(84, 44, 120, 56, (232, 232, 230), 0.6)
    b.text("NP-1PM-E850A-EU", 102, 50, 2.2, (24, 24, 26), "Inter:medium")
    return b.done()


def psu_fan(k=6):
    """Fan side of the E850 (psu-e850-10): rows of round holes, a plain disc in the middle, four screws of the fan."""
    b = Board(150, 150, k, PSUBG)
    for j in range(-13, 14):
        for i in range(-14, 15):
            x, y = 75 + (i + 0.5 * (j % 2)) * 5.0, 75 + j * 4.6
            r = math.hypot(x - 75, y - 75)
            if r < 14.5 or max(abs(x - 75), abs(y - 75)) > 62 or abs(x - 75) + abs(y - 75) > 104:
                continue
            b.dot(x, y, 1.95, (7, 7, 8))
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        for r, t in ((74, 2.6), (96, 2.4)):
            b.dot(75 + r * c, 75 + r * s, t, (24, 24, 26))
            b.dot(75 + r * c, 75 + r * s, t * 0.4, (8, 8, 9))
    return b.done()


def core(k=5):
    """Fins and flat tubes of the radiator, 118 x 236 mm standing up."""
    b = Board(118, 236, k, (20, 20, 22))
    for i in range(13):
        x = 4 + i * 9.1
        b.box(x, 0, x + 1.9, 236, (44, 44, 48))
        for j in range(157):
            y = j * 1.5
            b.line([(x + 1.9, y), (x + 9.1, y + 0.75)], (52, 52, 56), 0.3)
            b.line([(x + 1.9, y + 1.5), (x + 9.1, y + 0.75)], (34, 34, 37), 0.3)
    return b.done()


def cold(k=9):
    """Copper base of the pump with the maker's grey paste: 54 mm across."""
    b = Board(54, 54, k, COLOURS["copper"])
    for i in range(60):
        b.ring(27, 27, 0.45 * i, 0.2, mix(COLOURS["copper"], (222, 156, 116), (i * 7 % 10) / 10))
    b.dot(27, 27, 14.6, (152, 154, 158))
    for i in range(8):
        t = math.tau * (i + 0.5) / 8
        x, y = 27 + 23 * math.cos(t), 27 + 23 * math.sin(t)
        b.dot(x, y, 2.3, (188, 192, 196))
        b.dot(x, y, 1.0, (96, 104, 110))
    return b.done()


def aer_hub(label, k=12):
    b = Board(41, 41, k, (30, 30, 33) if label else COLOURS["steelblack"])
    if label:
        b.ring(20.5, 20.5, 20.0, 1.2, (86, 66, 170))
        b.mark(6.8, 12.6, 27.4, (222, 223, 228))
        for y, s in ((23.4, "Fluid Dynamic Bearing"), (26.0, "RF-AR120-C1"), (28.6, "12V DC"), (32.0, "CE  FC  RoHS")):
            b.text(s, 20.5, y, 1.15, (170, 171, 178), "Menlo")
    else:
        b.mark(9.0, 17.1, 23, (84, 84, 90))
    return b.done()


def ports(back, k=9):
    """Board behind the top ports, 101 x 24 mm, after the one of the sister model H500i."""
    b = Board(101, 24, k, (36, 38, 41))
    for i in range(140):
        b.line([(0.72 * i, 0), (0.72 * i, 24)], (46, 48, 52), 0.16)
    for x in (6, 45.6, 87.6):
        b.dot(x, 12, 3.6, (178, 180, 182))
        b.dot(x, 12, 1.7, (8, 8, 9))
    ink = (190, 192, 196)
    if not back:
        b.text("Power Switch", 17, 2.6, 1.4, ink, "Menlo")
        b.text("HDD", 96.6, 8.4, 1.4, ink, "Menlo")
        b.text("USB1", 31, 21.8, 1.2, ink, "Menlo")
        b.text("USB2", 56, 21.8, 1.2, ink, "Menlo")
        trident(b, 44, 3.4, 5, ink)
    else:
        for x0, n in ((14, 6), (60, 8)):
            for i in range(n):
                b.dot(x0 + 2 * i, 20, 0.7, (206, 207, 205))
    return b.done()


def bracket_plate(k=8):
    """Steel plate round the processor socket on the solder side, with its window."""
    b = Board(40, 58, k, (150, 146, 138))
    b.box(10, 15, 30, 43, (58, 58, 60), 1.5)
    b.text("LOTES", 5, 29, 1.6, (96, 92, 86), "Inter:semibold")
    return b.done()


def artwork(a):
    pics = {
        "board": board(), "board_b": board_back(), "contacts": contacts(), "lands": lands(), "ihs": lid(), "m2": m2(), "digits": digits(), "RESET": button("RESET"), "POWER": button("POWER"), "battery": cell(),
        "slot:x1": slot(25.0), "slot:x4": slot(39.0), "slot:x16": slot(89.6), "dimm": dimm(), "atx": cells(2, 12, 4.2), "atx12": cells(4, 2, 4.2), "corner": corner(), "grille": grille(), "toppanel": top_panel(),
        "module": module(True), "psusockets": psu_sockets(), "psulabel": psu_label(), "psufan": psu_fan(), "psuside": psu_side(), "core": core(), "cold": cold(), "hub": aer_hub(False), "hublabel": aer_hub(True), "radside": radiator_side(),
        "ports": ports(False), "ports_b": ports(True), "shroud": shroud_patch(), "ilm": bracket_plate(), "gpuboard": card_board(), "gpuback": back_plate(), "gpufins": fins(), "gpuword": side_word(), "hub_asus": fan_hub("ASUS"), "hub_rog": fan_hub("ROG"),
    }  # fmt: skip
    pics = {n: p.convert("RGB") for n, p in pics.items()}
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4096, 8000
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/h5_inside.png")
    print("[hq] h5_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
