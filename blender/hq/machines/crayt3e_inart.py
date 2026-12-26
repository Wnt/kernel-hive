"""Artwork of the inside of the Cray T3E: plain colours for bits.Kit and pictures of circuit boards, all drawn here from crayt3e_inlay.py."""

import random

import art
from art import Image, ImageDraw
from machines import crayt3e_inlay as plan

# name: colour, roughness, metalness
PATCHES = {
    "zinc": ("#a6a8a4", 0.42, 0.55), "dark": ("#222426", 0.6, 0.0), "black": ("#141516", 0.55, 0.0), "chip": ("#2a2a2c", 0.5, 0.0), "socket": ("#1b1b1d", 0.6, 0.0),
    "pin": ("#bdbdb6", 0.35, 0.7), "solder": ("#c9cbc8", 0.35, 0.7), "silver": ("#b9bcbb", 0.3, 0.6), "gold": ("#d2ac58", 0.3, 0.6), "copper": ("#b9703f", 0.32, 0.8),
    "pcb": ("#26382f", 0.5, 0.0), "pcbedge": ("#5d6b49", 0.6, 0.0), "white": ("#dad8ce", 0.55, 0.0), "grey": ("#8d8f8c", 0.5, 0.0), "orange": ("#c8793e", 0.5, 0.2),
    "red": ("#a5202e", 0.42, 0.0), "blue": ("#1f7f96", 0.42, 0.0), "plate": ("#30323c", 0.36, 0.3), "captop": ("#c0c2c0", 0.35, 0.6), "cap": ("#23407a", 0.45, 0.0),
    "phenol": ("#5a3a2a", 0.55, 0.0), "clear": ("#8fa2a6", 0.15, 0.0), "disc": ("#96562f", 0.5, 0.0), "steel": ("#83868a", 0.32, 0.6), "chrome": ("#d4d6d6", 0.2, 0.8),
    "ceramic": ("#59485f", 0.42, 0.0), "lid": ("#aeb1b1", 0.4, 0.25), "cream": ("#e4dfcf", 0.5, 0.0), "contact": ("#d08a3c", 0.35, 0.5), "tan": ("#a98f68", 0.5, 0.0),
    "pad": ("#c7c9d1", 0.85, 0.0), "conn_x": ("#8b8e90", 0.5, 0.0), "conn_y": ("#2f8a5b", 0.5, 0.0), "conn_z": ("#2e62a8", 0.5, 0.0), "lead": ("#1a1b1d", 0.45, 0.0), "yellow": ("#d9b63c", 0.5, 0.0),
}  # fmt: skip
INK, TIN, GOLD, CHIP = (206, 208, 198), (184, 185, 178), (198, 156, 76), (34, 34, 36)


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


class Pic:
    """A picture in millimetres with its origin in the lower left corner."""

    def __init__(self, w, h, k, ground, seed=1):
        self.w, self.h, self.k, self.r = w, h, k, random.Random(seed)
        self.im = Image.new("RGB", (round(w * k), round(h * k)), ground)
        self.d = ImageDraw.Draw(self.im)

    def box(self, x, y, w, h, col, line=None, width=1):
        """Middle and size."""
        k = self.k
        self.d.rectangle(((x - w / 2) * k, (self.h - y - h / 2) * k, (x + w / 2) * k, (self.h - y + h / 2) * k), fill=col, outline=line, width=width)  # fmt: skip

    def ring(self, x, y, r, col, hole=None):
        k = self.k
        for q, c in ((r, col), (r * 0.5, hole)):
            if c:
                self.d.ellipse(((x - q) * k, (self.h - y - q) * k, (x + q) * k, (self.h - y + q) * k), fill=c)

    def line(self, pts, col, width=1):
        self.d.line([(x * self.k, (self.h - y) * self.k) for x, y in pts], fill=col, width=width)

    def bundle(self, col, long=70, most=11, pitch=0.9):
        """Tracks side by side with one bend of 45 degrees, a via at each end."""
        r = self.r
        x, y, n = r.uniform(4, self.w - 4), r.uniform(4, self.h - 4), r.randrange(3, most)
        a, b, sx, sy, up = r.uniform(8, long), r.uniform(3, 18), r.choice((-1, 1)), r.choice((-1, 1)), r.random() < 0.55
        for q in range(n):
            o = q * pitch
            p = [(0, o), (a - sy * sx * o * 0.4, o), (a + b, b * sy + o)]
            p = [(x + u * sx, y + v) if not up else (x + v, y + u * sx) for u, v in p]
            self.line(p, col, max(1, round(self.k * 0.32)))
            for e in (p[0], p[-1]):
                self.ring(*e, 0.42, tuple(min(255, c + 46) for c in col))

    def leads(self, x, y, w, h, sides="nsew", pitch=1.27, out=2.0, col=TIN):
        """Row of soldered legs around a chip of size w x h."""
        for s in sides:
            m = w if s in "ns" else h
            n = int((m - 1.5) / pitch)
            for i in range(n):
                t = (i - (n - 1) / 2) * pitch
                e = 1 if s in "ne" else -1
                if s in "ns":
                    self.box(x + t, y + e * (h / 2 + out / 2), pitch * 0.5, out, col)
                else:
                    self.box(x + e * (w / 2 + out / 2), y + t, out, pitch * 0.5, col)


CHIPS, OUTER = (31, 39, 38), (34, 70, 52)


def chip_side(k=3.0):
    """Motherboard, the side with the processors, that lies against the cold plate."""
    w, h = plan.BOARD
    p = Pic(w, h, k, CHIPS, 3)
    for _ in range(330):
        p.bundle((47, 57, 54) if p.r.random() < 0.8 else (60, 50, 58))
    for u, v in plan.CPUS:
        x, y = plan.spot(u, v)
        p.box(x + w / 2, y + h / 2, 64, 64, (24, 29, 30), INK, 2)
    for u, v in plan.ASICS:
        x, y = plan.spot(u, v)
        p.box(x + w / 2, y + h / 2, 45, 45, (24, 29, 30))
        p.leads(round((x + w / 2) * k) / k, round((y + h / 2) * k) / k, 39, 39, "nsew", 4 / k, 3.4)
    x, y = plan.spot(*plan.CLOCK)
    p.leads(x + w / 2, y + h / 2, 27, 27, "nsew", 1.27, 2.4)
    for u in (142.5, 278, 412, 547):  # between the rows: holes for the seats, small capacitors
        y = h - u * plan.S
        for n in range(8):
            p.ring(22 + 34.3 * n, y + (6 if n % 2 else -6), 2.4, INK, (14, 16, 18))
        for n in range(26):
            p.box(14 + n * 10.2, y + p.r.uniform(-9, 9), 1.5, 2.6, (150, 116, 92))
    return p.im


def outer_side(k=3.0):
    """Motherboard, the side that carries the memory cards."""
    w, h = plan.BOARD
    p = Pic(w, h, k, OUTER, 9)
    for _ in range(420):
        p.bundle((48, 90, 68), 90, 13)
    for a in plan.ALONG:
        for c in plan.ACROSS:
            x, y = w / 2 + c, h - a
            p.box(x, y, plan.CARD[1] - 6, plan.CARD[0] - 6, None, (150, 170, 150))
            for s in (-1, 1):
                p.ring(x - 59, y + s * 53, 2.6, GOLD, (16, 26, 22))
                p.ring(x + 59, y + s * 53, 2.6, GOLD, (16, 26, 22))
            for i in range(11):  # rows of solder joints of the chip on the other side
                for j in range(11):
                    p.ring(x + (i - 5) * 3.2, y + (j - 5) * 3.2, 0.7, (150, 156, 140))
    for _ in range(26):
        p.ring(p.r.uniform(20, w - 20), h - p.r.uniform(236, 292), 1.7, INK, (16, 26, 22))
    for y in (6.2, 14):
        p.box(w / 2, y, w - 30, 5.5, (190, 158, 88))
    return p.im


def card_top(k=5):
    """Memory card with its 20 memory chips and the controller, seen from its outer side."""
    a, b = plan.CARD
    p = Pic(a, b, k, (29, 66, 47), 5)
    for _ in range(90):
        p.bundle((45, 88, 64), 40, 9, 0.8)
    for x, y in plan.DRAM:
        p.leads(x + a / 2, y + b / 2, *plan.DRAM_SIZE, "ns", 1.27, 1.5)
    x, y = plan.OPTION
    p.leads(x + a / 2, y + b / 2, plan.OPTION_SIZE - 7, plan.OPTION_SIZE - 7, "nsew", 0.8, 2.6)
    for x, y in plan.POSTS:
        p.ring(x + a / 2, y + b / 2, 2.7, TIN, (20, 22, 22))
    return p.im


def card_under(k=3):
    a, b = plan.CARD
    p = Pic(a, b, k, (29, 66, 47), 6)
    for _ in range(110):
        p.bundle((45, 88, 64), 50, 9, 0.8)
    for x, y in plan.DRAM:
        for i in range(12):
            for s in (-1, 1):
                p.ring(x + a / 2 + (i - 5.5) * 1.5, y + b / 2 + s * 6.6, 0.45, TIN)
    return p.im


def memory_chip(k=9):
    w, h = plan.DRAM_SIZE
    p = Pic(w, h, k, (43, 40, 45))
    p.ring(1.6, h - 1.6, 0.6, (26, 25, 28))
    for n, q in enumerate((0.5, 0.62, 0.36)):  # printing too small to read
        p.box(w * 0.5, h * (0.72 - 0.2 * n), w * q, 0.5, (112, 108, 112))
    return p.im


def lid(k=6):
    """Bare metal lid of a gate array with a small mark."""
    s = 35
    p = Pic(s, s, k, (178, 181, 181))
    for _ in range(420):
        x, y, e = p.r.uniform(0, s), p.r.uniform(0, s), p.r.randrange(-7, 8)
        p.line([(x, y), (x + p.r.uniform(1, 7), y + 0.2)], (178 + e, 181 + e, 181 + e))
    for n, q in enumerate((3.6, 5.0, 2.8)):
        p.box(s / 2 - 2 + 2 * n, s / 2, 0.45, q, (112, 114, 116))
    return p.im


def processor(k=8):
    """Ceramic package of the Alpha with its ring of pads around the gold lid."""
    s = plan.CPU
    p = Pic(s, s, k, (84, 68, 92))
    p.box(s / 2, s / 2, s - 1.4, s - 1.4, None, (118, 100, 122), 2)
    for n in range(17):
        t = 5.7 + n * (s - 11.4) / 16
        for a, b in ((t, 4.2), (t, s - 4.2), (4.2, t), (s - 4.2, t)):
            p.box(a, b, 1.5, 1.5, (206, 160, 78))
    p.box(s / 2, s / 2, 41, 41, (196, 152, 74))
    p.box(s / 2, s / 2, 38.6, 38.6, (58, 46, 62))
    return p.im


def option(k=6):
    s = plan.OPTION_SIZE
    p = Pic(s, s, k, (52, 58, 70))
    p.box(s / 2, s / 2, s - 3, s - 3, None, (92, 100, 114), 2)
    p.box(s / 2, s / 2, 12.6, 12.6, (34, 36, 42), (130, 134, 140), 2)
    p.box(s / 2, s / 2, 8, 8, (22, 22, 26))
    return p.im


def control_board(parts, seed, w, h, k):
    """A board of the cabinet's control system after the maker's drawing: rows of small chips fill what the drawing leaves white."""
    p = Pic(w, h, k, (36, 86, 62), seed)
    for _ in range(int(w * h / 700)):
        p.bundle((52, 108, 80), 60, 8, 1.2)
    taken = [(x * w, y * h, a * w + 8, b * h + 8) for _, x, y, a, b in parts]
    for y in range(12, int(h) - 10, 19):
        for x in range(16, int(w) - 16, 25):
            if p.r.random() < 0.72 and all(
                abs(x - q[0]) > q[2] / 2 + 11 or abs(y - q[1]) > q[3] / 2 + 6 for q in taken
            ):
                p.leads(x, y, 18, 6.4, "ns", 2.4, 1.6)
                p.box(x, y, 18, 6.4, CHIP)
                p.box(x, y, 10, 0.7, (96, 96, 98))
    for x, y, a, b in taken:
        p.box(x, y, a - 4, b - 4, None, INK, 1)
    return p.im


def pins(cols, rows, ground=(24, 24, 26), k=4, pitch=2.54, metal=GOLD):
    p = Pic(cols * pitch, rows * pitch, k, ground)
    for i in range(cols):
        for j in range(rows):
            p.box((i + 0.5) * pitch, (j + 0.5) * pitch, 0.9, 0.9, metal)
    return p.im


def supply_face(k=2.4):
    """Front of a module supply (HMM-175 fig 6), 320 x 32 mm: inlet at the left, two fuses, three lamps, nine-pin socket at the right."""
    p = Pic(320, 32, k, (164, 166, 162))
    p.box(30, 16, 44, 27, (18, 18, 20), (90, 92, 90), 2)
    for dx, dy in ((-9, 0), (6, 6), (6, -6)):
        p.box(30 + dx, 16 + dy, 9, 2.6, (196, 190, 168))
    for x in (66, 86):
        p.ring(x, 12, 8, (28, 28, 30))
        p.box(x, 12, 11, 1.8, (110, 110, 108))
    for x, c in ((60, (70, 170, 90)), (72, (70, 170, 90)), (84, (170, 60, 40))):
        p.ring(x, 26.5, 2.2, c)
    p.box(292, 15, 22, 12, (182, 184, 180), (90, 92, 92), 2)
    p.box(292, 15, 14, 7, (30, 30, 32))
    for n in range(9):
        p.ring(287 + (n % 5) * 2.4 + (n // 5) * 1.2, 16.6 - 3.2 * (n // 5), 0.6, GOLD)
    return p.im


def ribbon(k=6):
    """Across a flat cable, 24 mm: white insulation with a fold between the wires."""
    p = Pic(24, 4, k, (222, 220, 212))
    for n in range(20):
        p.box(0.6 + 1.2 * n, 2, 0.28, 4, (182, 180, 172))
    return p.im


def dsub(k=5):
    p = Pic(31, 12.5, k, (176, 178, 174))
    for x in (3, 28):
        p.ring(x, 6.2, 2, (120, 122, 120), (40, 40, 42))
    p.box(15.5, 6.2, 17, 8.4, (26, 26, 28))
    for n in range(9):
        p.ring(10 + (n % 5) * 2.75 + (n // 5) * 1.37, 7.7 - 2.9 * (n // 5), 0.65, GOLD)
    return p.im


def grille(k=3):
    """Face of the alarm horn (HMM-175 fig 54): slots inside a rounded square."""
    p = Pic(110, 110, k, (196, 194, 184))
    p.ring(55, 55, 46, (178, 176, 166))
    for n in range(9):
        y = 23 + 8 * n
        half = (40**2 - (y - 55) ** 2) ** 0.5
        p.box(55, y, 2 * half, 3.4, (30, 30, 32))
    p.box(55, 55, 26, 12, (178, 176, 166))
    return p.im


def pictures():
    return {
        "mside": chip_side(), "mout": outer_side(), "ctop": card_top(), "cunder": card_under(), "ccs": control_board(plan.CCS, 8, 500, 250, 2.2), "mms": control_board(plan.MMS, 5, 500, 250, 2.2),
        "inter": control_board(plan.INTER, 11, 240, 300, 2), "cpu": processor(), "lid": lid(), "option": option(), "dram": memory_chip(), "supply": supply_face(), "horn": grille(),
        "pins": pins(13, 4), "header": pins(20, 2), "headerup": pins(2, 20), "holes": pins(12, 3, (206, 200, 184), metal=(40, 38, 36)), "shuttle": pins(4, 3, (222, 216, 198), 5, 1.6, (60, 50, 40)), "strip": pins(16, 1, (42, 104, 66), 3, 5, (200, 200, 194)), "stripup": pins(1, 16, (42, 104, 66), 3, 5, (200, 200, 194)),
        "ribbon": ribbon(), "dsub": dsub(), "dsubup": dsub().rotate(90, expand=True),
    }  # fmt: skip


ROUGH = {"cpu": (110, 30), "lid": (105, 70), "mside": (120, 0), "mout": (120, 0), "ctop": (120, 0), "supply": (125, 60)}


def artwork(a):
    colour, shine = (art.Atlas(3000, 2900, (30, 30, 32, 255)) for _ in range(2))
    patch, xt = {}, {}
    for n, (c, rough, metal) in PATCHES.items():
        r = colour.add(Image.new("RGBA", (16, 16), (*rgb(c), 255)))
        shine.add(Image.new("RGBA", (16, 16), (255, round(rough * 255), round(metal * 255), 255)))
        patch[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    for n, im in sorted(pictures().items(), key=lambda q: -q[1].height):
        xt[n] = [colour.add(im.convert("RGBA"))]
        shine.add(Image.new("RGBA", im.size, (255, *ROUGH.get(n, (135, 0)), 255)))
    colour.im.convert("RGB").save(f"{a}/crayt3e_inside.png")
    shine.im.convert("RGB").save(f"{a}/crayt3e_inside_shine.png")
    return {"inside": {"patch": patch, "xt": xt}}
