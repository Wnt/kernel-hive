"""Where everything sits on the main board of the Sun Ultra 80 (501-5168) and on the boards that plug into it. No Blender, no Pillow:
artwork and model read the same table. Millimetres. Main board: a runs from the rear edge to the front, h upwards from the lower edge,
seen from the open side. Other boards: a along the board, h from the main board towards the open side.

Main board and memory riser: read off photos of the bare boards (emolevy-hj-1.jpg, muistinousu-ft-1.png and -2.png), squared with the
board's straight edges and scaled on the 20.32 mm pitch of the card slots, about 3 mm; checked against Sun's photo of the open machine
and the closed model's rear, which agree within 4 mm. Chips and connectors are where the photo has them; resistors and capacitors stand
as thickly as there, their single places are invented. Elite3D, audio module and DC-to-DC converter: upper edges only, rest ESTIMATE.
"""

import random
from dataclasses import dataclass, field

A0, H0 = 276.0, 18.5  # y of the rear edge, z of the lower edge
W, H = 292.0, 416.0
FACE = 8.5  # x of the component side
CARD_Z = [
    154.1 - 20.24 * i + 1.0 for i in range(7)
]  # middle of card slot 0-6: brackets of the closed model, 1 mm up by the photo
CPU_Z = [153.5, 199.0, 247.0, 292.0]  # processor boards 0-3
RISER_Z, RISER_Y = 335.5, 1.6
DIMM_Z = [341.0 + 9.0 * i for i in range(8)]
DIMM_A = 166.0
RISER_X = [-54.0 - 8.15 * i for i in range(8)]


@dataclass
class Board:
    name: str
    w: float
    h: float
    items: list = field(default_factory=list)
    words: list = field(default_factory=list)
    small: list = field(default_factory=list)  # (a, h, turn, colour)
    keep: list = field(default_factory=list)  # areas without small parts
    edge: list = field(default_factory=list)  # gilt contacts (a0, a1) along h = 0
    points: list = None

    def put(self, kind, a, h, w=0.0, d=0.0, z=0.0, col="chip", text=(), **kw):
        self.items.append({"kind": kind, "a": a, "h": h, "w": w, "d": d, "z": z, "col": col, "text": list(text), **kw})

    def say(self, a, h, text, mm=1.8):
        self.words.append((a, h, text, mm))

    def free(self, a, h, m=1.4):
        if not (3 < a < self.w - 3 and (12 if self.edge else 3) < h < self.h - 3):
            return False
        if any(x0 < a < x1 and y0 < h < y1 for x0, x1, y0, y1 in self.keep):
            return False
        return all(abs(a - i["a"]) > i["w"] / 2 + m or abs(h - i["h"]) > i["d"] / 2 + m for i in self.items) and all(
            abs(a - q[0]) + abs(h - q[1]) > 2.6 for q in self.small
        )

    def strew(self, n, cols=("tan", "tan", "res", "res", "pad")):
        """Resistors and capacitors in short rows. Where they stand is invented; how thickly follows the photo."""
        r = random.Random(self.name)
        for _ in range(n):
            a, h, t, c = r.uniform(0, self.w), r.uniform(0, self.h), r.random() < 0.5, r.choice(cols)
            for j in range(r.choice((1, 2, 3, 4, 6))):
                q = (a + 2.7 * j, h) if t else (a, h + 2.7 * j)
                if self.free(*q):
                    self.small.append((*q, 0 if t else 90, c))


def main():
    b = Board("main", W, H)
    slot = [z - H0 for z in CARD_Z]
    for i, n in ((4, "J2001 PCI3"), (5, "J1901 PCI2"), (6, "J1801 PCI1 66MHZ")):
        b.put("pci", 106.5, slot[i], 136, 8.6, 11.4, "ivory", n=94)
        b.say(56, slot[i] + 7.4, n, 1.7)
    b.put("pci", 83.5, slot[3], 90, 8.6, 11.4, "ivory", n=62)
    b.say(60, slot[3] + 7.4, "J4701 PCI4", 1.7)
    for i, n in ((1, "J3501 UPA0"), (3, "J3601 UPA1")):
        b.put("pci", 199, slot[i], 116, 9.4, 13, "socket", n=60)
        b.say(178, slot[i] - 8, n, 1.7)
    b.put("pci", 45, slot[0], 46, 8.6, 11.4, "socket", n=40)
    for i, z in enumerate(CPU_Z):
        b.put("pci", 172, z - H0, 166, 10, 13, "socket", n=90)
        b.say(94, z - H0 + 7.6, f"J0{i + 1}01 CPU{i}", 1.8)
    for i, z in enumerate(DIMM_Z):
        b.put("dimm", DIMM_A, z - H0, 164, 6.6, 8, "ivory")
    for a, n in ((106.4, "J1501"), (213.3, "J1601")):
        b.put("pci", a, RISER_Z - H0 - 0.8, 90, 7, 8.5, "black", n=58)
        b.say(a, RISER_Z - H0 - 7, n)
    b.put("power", 180, 402.5, 80, 23, 21, "black", n=7, rows=2)
    b.put("power", 268, 367, 7 * 4.2, 9.4, 12, "nylon", n=7, rows=2)
    b.put("power", 272, 347, 5 * 4.2, 9.4, 12, "nylon", n=5, rows=2)
    b.put("power", 280, 158, 4 * 4.2, 8, 9, "black", n=4, rows=2)
    b.put("power", 279, 172.6, 3 * 4.2, 6, 8, "black", n=3, rows=1)
    b.put("power", 279, 13, 3 * 4.2, 6, 8, "black", n=3, rows=1)
    b.put("power", 58.8, 404, 9 * 4.9, 11, 11, "nylon", n=9, rows=2)
    b.put("power", 102.4, 404, 5 * 4.9, 11, 11, "nylon", n=5, rows=2)
    # rear: shields of the port connectors, keyboard and network socket
    for h in (375.0, 312.5):
        b.put("box", 15, h, 26, 46, 33, "steel", low=True)
    b.put("box", 8, 262, 14, 13, 14, "steel")
    b.put("box", 13, 221, 24, 16.6, 15, "steel")
    for a, h, z in (
        (65, 354, 34),
        (65, 339, 34),
        (65, 303, 34),
        (65, 289.5, 34),
        (9, 197.5, 27),
        (9, 183.5, 27),
        (9, 167, 27),
        (9, 153, 27),
        (229, 398, 34),
        (243, 398, 34),
    ):
        b.put("can", a, h, 12.6, 12.6, z, "navy")
    b.put("nvram", 48.6, 258.5, 22, 46, 12)
    b.put("header", 31.7, 262, 5.1, 43.2, 8, n=17)
    for a in (56.5, 36.1):
        b.put("box", a, 217.6, 14, 21, 2.4, text=("SONY",), turn=90)
    b.put("box", 44.8, 343.6, 26, 26, 3.4)
    b.put("box", 43.4, 303.5, 25, 18, 2.6)
    for a, h in ((61.5, 388), (42.3, 382.7), (42.3, 365.8)):
        b.put("box", a, h, 13, 10, 2.6)
    b.put("header", 60.7, 367.9, 5.1, 7.6, 7, n=3)
    b.put("header", 27, 340.5, 5.1, 10.2, 7, n=4)
    b.put("box", 18.7, 280, 5, 9.6, 3, "crystal")
    b.put("box", 14.1, 242.6, 11, 11, 2.4)
    for i, col in (
        (3, (244, 200, 157)),
        (2, (244, 200, 156, 113)),
        (1, (243, 156)),
    ):  # address drivers between the processor slots
        for a in col:
            b.put("box", a, CPU_Z[i] - H0 - 20, 16.6, 16.6, 2.2)
    b.put("box", 124.7, 255, 8, 10, 2.4, "white")
    for a in (197.6, 111):
        b.put("box", a, 161.4, 14, 11, 2.4, text=("MOTOROLA",))
    b.put("box", 51, 173, 46, 46, 5.0, "black", low=True)
    b.put("lidded", 51, 173, 41, 41, 5.6, "cream")
    b.put("box", 97.1, 104.1, 31, 31, 3.6, text=("Sun",))
    b.put("box", 44.8, 106.1, 31, 31, 3.6, text=("Sun", "STP2210QFP"))
    b.put("box", 200.9, 39.6, 35, 35, 3.6, "pcbg", text=("Sun", "STP2223BGA"))
    b.put("box", 244.7, 39.9, 31, 31, 3.6, text=("LSI",))
    b.put("box", 279, 64.5, 18, 57, 9, "black", low=True)
    for i in range(30):
        b.put("pin", 268.6, 40 + 1.7 * i)
    b.put("header", 237, 96.8, 7.7, 5.1, 8, n=3)
    b.put("header", 18.1, 104.2, 12.7, 5.1, 8, n=5)
    for a, h, w, d in ((279.3, 140.9, 14, 12), (273.9, 112.6, 13, 11), (272.4, 127, 13, 8), (275.2, 298.6, 13, 13), (20.7, 82.9, 8, 9), (25, 69.2, 6, 8), (22.4, 53.6, 11, 11), (25.3, 37.9, 6, 7),
                       (13.8, 71.2, 8, 10), (14.8, 39.5, 6, 7), (71, 104, 5, 10), (205, 97, 9, 8), (164, 94, 11, 10), (276, 262, 8, 12), (276, 216, 11, 10), (276, 240, 6, 9), (72, 283, 6, 9)):  # fmt: skip
        b.put("box", a, h, w, d, 2.4)
    b.say(186, 5, "Sun ULTRA 80  MOTHERBOARD", 2.6)
    b.keep = [(84, 248, 318, 392), (280, 292, 0, 416), (250, 292, 340, 416), (55, 225, 0, 10)]
    b.points = [(0, 0), (127, 0), (127, 5), (143, 5), (143, 0), (W, 0), (W, 178), (284, 178), (284, 186), (W, 186), (W, 304), (286, 312), (W, 318),
                (W, 345), (266, 380), (252, 380), (252, H), (0, H)]  # fmt: skip
    b.strew(420)
    return b


def riser():
    """Memory riser 501-5218: a from the front to the rear, h from the main board outwards."""
    b = Board("riser", 228, 112)
    for x in RISER_X:
        b.put("dimm", 108.4, -2 - x, 164, 6.6, 8, "ivory")
    for i in range(9):
        for h in (21, 35.5):
            b.put("box", 41 + 18.4 * i, h, 15, 9, 1.4)
    for h in (60, 74, 90, 104):
        b.put("can", 203, h, 14, 14, 34, "navy")
    b.say(20, 26, "501-5218")
    b.keep = [(24, 196, 44, 112), (0, 30, 60, 112)]
    b.points = [
        (0, 14),
        (14, 14),
        (14, 0),
        (108, 0),
        (108, 8),
        (121, 8),
        (121, 0),
        (214, 0),
        (214, 14),
        (228, 14),
        (228, 112),
        (0, 112),
    ]
    b.strew(90)
    return b


def cpu():
    """UltraSPARC II module: chips as the service manual's block diagram places them, h from the contacts outwards."""
    b = Board("cpu", 150, 100)
    b.put("lid", 122, 50, 41, 41, 5, "steel")
    b.put("box", 122, 83, 21, 14, 2.4)
    for h in (27, 43, 60, 77):
        b.put("box", 81, h, 21, 14, 2.4)
    for h in (34, 70):
        b.put("box", 48, h, 28, 28, 3)
    b.edge = [(6, 82), (86, 144)]
    b.strew(70)
    return b


def elite(n):
    """Elite3D: two boards one above the other. Upper edges of both P; what lies on their faces is an ESTIMATE."""
    b = Board(f"elite{n}", 318, 98)
    if n == 1:
        b.edge = [(138, 243)]
        for i in range(3):
            for j in range(2):
                b.put("box", 62 + 32 * i, 34 + 34 * j, 26, 26, 3)
        for i in range(8):
            b.put("box", 168 + 17 * (i % 4), 36 + 26 * (i // 4), 13, 20, 2.4)
        b.put("box", 270, 50, 40, 40, 4)
        b.put("box", 28, 60, 14, 14, 3)
    else:
        for i in range(6):
            b.put("box", 226 - 24 * (i % 3) + 24, 30 + 34 * (i // 3), 19, 28, 2.6)
        b.put("box", 120, 62, 46, 40, 4, "chip")
        for i in range(2):
            b.put("header", 242 + 23 * i, 90, 12.7, 5.1, 8, n=5)
        for i in range(5):
            b.put("box", 60 + 22 * i, 24, 16, 12, 2.4)
    b.strew(60)
    return b


def audio():
    b = Board("audio", 62, 98)
    b.edge = [(7, 51)]
    b.put("box", 34, 56, 16, 16, 3)
    b.put("box", 36, 28, 12, 8, 2.4)
    b.put("box", 50, 80, 8, 10, 2.4)
    for i in range(4):
        b.put("can", 26 + 10 * (i % 2), 76 + 11 * (i // 2), 6.3, 6.3, 7, "black")
    b.strew(40)
    return b


def converter():
    """DC-to-DC converter 300-1407, lower board. Most of it lies under the upper one."""
    b = Board("conv", 98, 112)
    b.keep = [(20, 84, 12, 104)]
    for h in (30, 60, 88):
        b.put("box", 44, h, 34, 20, 11, "black")
    b.strew(40)
    return b


def converter_top():
    """Upper board of the converter: chips placed by eye from the slanted photo of the bare unit."""
    b = Board("convtop", 56, 88)
    for a, h, w, d in (
        (10, 12, 6, 9), (22, 11, 5, 10), (40, 9, 5, 10), (20, 30, 5, 9), (36, 25, 8, 8), (8, 28, 7, 7), (26, 44, 5, 5), (40, 46, 6, 5),
        (14, 50, 6, 5), (28, 58, 6, 6), (44, 60, 6, 5), (12, 66, 6, 6), (26, 74, 6, 6), (42, 76, 7, 6),
    ):  # fmt: skip
        b.put("box", a, h, w, d, 1.7)
    b.say(16, 82, "SONY", 2)
    b.strew(60)
    return b


def boards():
    return [main(), riser(), cpu(), elite(1), elite(2), audio(), converter(), converter_top()]
