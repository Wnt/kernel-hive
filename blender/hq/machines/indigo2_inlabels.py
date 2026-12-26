"""Labels, punched sheet, connector tops and flat cables inside the Indigo2, with the palette of its inner atlas. Serial numbers, bar codes
with content, lot and date codes are left out. Sources: indigo2.sources.md, "Inside".
"""

import math
import random

from machines.dc5800_labels import bars, put
from machines.dl380g9_inlabels import P, PB, canvas
from machines.proliant380_inart import COLOURS as OLD

INK, PAPER = (30, 32, 36), (232, 233, 228)
COLOURS = OLD | {
    "ivory": (222, 212, 188), "ivoryd": (178, 170, 156), "tant": (216, 152, 58), "pcbe": (92, 124, 78), "steel": (160, 164, 163), "steeld": (112, 115, 114), "ceramic": (112, 98, 138), "gold": (206, 172, 92), "plug": (30, 30, 32),
    "plugc": (150, 138, 104), "buscol": (120, 78, 56), "yellow": (232, 176, 44), "red": (190, 44, 44), "packblue": (40, 120, 206), "sock": (92, 66, 52), "cap": (190, 176, 150), "fan": (34, 34, 36), "blade": (50, 50, 52), "cdtop": (172, 178, 180),
    "drive": (32, 32, 34), "disktop": (196, 198, 198), "brass": (176, 156, 96), "brassd": (128, 112, 70), "flex": (128, 72, 34),
}  # fmt: skip

# --- punched sheet ----------------------------------------------------------------------------------------------------


def punched(w, h, k=5.0, p=4.7, r=2.1, areas=None, bg="steel"):
    """Sheet with staggered hexagonal holes; areas (x0, y0, x1, y1) from the upper left."""
    im, d = canvas(w, h, k, COLOURS[bg])
    for x0, y0, x1, y1 in areas or ((2.6, 2.6, w - 2.6, h - 2.6),):
        for j in range(int((y1 - y0) / (p * 0.866)) + 1):
            for i in range(int((x1 - x0) / p) + 1):
                x, y = x0 + i * p + (p / 2 if j % 2 else 0), y0 + j * p * 0.866
                if x > x1:
                    continue
                hexa = [
                    ((x + r * math.sin(q)) * k, (y + r * math.cos(q)) * k) for q in (math.pi / 3 * n for n in range(6))
                ]
                d.polygon(hexa, fill=(30, 31, 33))
    return im


def hatch():
    """Folding side panel: four punched fields, plain sheet, seen from outside. 326 x 100 mm, the rear at the left."""
    fields = [(26 + 48.5 * i, 18, 26 + 48.5 * i + 41, 84) for i in range(4)]
    return punched(326, 100, 3.1, 3.2, 1.25, fields)


# --- labels -----------------------------------------------------------------------------------------------------------


def cdlabel():
    """Top of the CD-ROM drive, 146 x 150 mm. Its labels stand on their heads when seen from the front."""
    k = 4
    im, d = canvas(146, 150, k, COLOURS["cdtop"])
    d.rectangle((3 * k, 3 * k, 143 * k, 147 * k), outline=(156, 160, 160), width=4)

    def t(x, y, s, mm, spec=P):
        put(im, x * k, y * k, s, mm * k, INK, spec, 0, "lm")

    d.rectangle((22 * k, 36 * k, 73 * k, 98 * k), fill=(196, 201, 204), outline=INK, width=3)
    d.rectangle((24 * k, 38 * k, 35 * k, 43 * k), fill=INK)
    t(38, 38.6, "CD-ROM DRIVE", 3.0)
    t(38, 42.6, "MODEL NO XM-3501B", 3.0)
    t(24, 49, "5V", 3.0)
    t(24, 53, "12V", 3.0)
    d.polygon((58 * k, 57 * k, 66 * k, 57 * k, 62 * k, 50 * k), outline=INK, width=4)
    for i, q in enumerate(
        ("PRODUCT IS CERTIFIED BY THE", "MANUFACTURER TO COMPLY WITH", "RULES AT DATE OF MANUFACTURE")
    ):
        t(24, 63 + 3.4 * i, q, 2.3)
    for i, q in enumerate(("TOSHIBA CORPORATION", "TOKYO, JAPAN", "MADE IN JAPAN")):
        t(24, 79 + 4 * i, q, 2.8)
    d.rounded_rectangle((76 * k, 34 * k, 128 * k, 54 * k), 2 * k, fill=INK, outline=(238, 176, 40), width=5)
    d.rectangle((81 * k, 37 * k, 123 * k, 51 * k), fill=(238, 176, 40))
    put(im, 102 * k, 41 * k, "CLASS 1 LASER PRODUCT", 2.9 * k, INK, P)
    put(im, 102 * k, 45 * k, "LASERSCHUTZKLASSE 1", 2.9 * k, INK, P)
    d.rectangle((78 * k, 70 * k, 124 * k, 86 * k), fill=PAPER)
    bars(d, 81 * k, 75 * k, 40 * k, 8 * k, "cd")
    d.rectangle((62 * k, 106 * k, 126 * k, 122 * k), fill=PAPER)
    bars(d, 66 * k, 109 * k, 56 * k, 5 * k, "part")
    d.rectangle((14 * k, 106 * k, 60 * k, 122 * k), fill=PAPER)
    for i in range(5):
        d.line(
            (17 * k, (109 + 2.6 * i) * k, (56 - 3 * (i % 3)) * k, (109 + 2.6 * i) * k), fill=(130, 132, 132), width=2
        )
    return im.rotate(180)


def disklabel():
    """Seagate Hawk seen on the photo: silver cover, white label without its serial number. 98 x 142 mm, connector side up."""
    k = 4
    im, d = canvas(98, 142, k, COLOURS["disktop"])
    d.rounded_rectangle((4 * k, 6 * k, 94 * k, 136 * k), 5 * k, fill=PAPER)
    put(im, 32 * k, 16 * k, "Seagate", 10 * k, INK, "Nimbus Sans:bold")
    put(im, 33 * k, 27 * k, "ST32155N", 6.6 * k, INK, PB)
    for i, t in enumerate(("MODEL NUMBER", "PART NUMBER", "FIRMWARE")):
        put(im, 8 * k, (36 + 8 * i) * k, t, 2.4 * k, INK, P, 0, "lm")
        bars(d, 32 * k, (34 + 8 * i) * k, 34 * k, 4 * k, t)
    for i, t in enumerate(("UL", "CE", "FCC")):
        put(im, (74 + 7 * i) * k, 14 * k, t, 4 * k, INK, PB)
    rng = random.Random("jumpers")
    for i in range(22):
        d.line(
            (10 * k, (66 + 2.8 * i) * k, (10 + rng.uniform(24, 70)) * k, (66 + 2.8 * i) * k),
            fill=(112, 114, 114),
            width=3,
        )
    return im


def psulabel():
    """Yellow warning label; its words cannot be read on the photos, so they are lines."""
    k = 4
    im, d = canvas(110, 44, k, (226, 200, 44))
    d.rectangle((2 * k, 2 * k, 108 * k, 42 * k), outline=INK, width=4)
    d.rectangle((40 * k, 6 * k, 70 * k, 10 * k), fill=INK)
    for i in range(8):
        d.line((8 * k, (15 + 3.2 * i) * k, (102 - 9 * (i % 3)) * k, (15 + 3.2 * i) * k), fill=(96, 86, 30), width=4)
    return im


def lift():
    k = 9
    im, d = canvas(26, 10, k, PAPER)
    put(im, 13 * k, 5 * k, "LIFT", 5.6 * k, INK, P)
    for x in (3.4, 22.6):
        d.line((x * k, 2 * k, x * k, 7 * k), fill=INK, width=5)
        d.polygon(((x - 1.3) * k, 6 * k, (x + 1.3) * k, 6 * k, x * k, 8.4 * k), fill=INK)
    return im


def flex(w, h, k=6):
    """Flat printed cable: fine copper lines under brown film, one broad bright conductor. Lines run along the width."""
    im, d = canvas(w, h, k, COLOURS["flex"])
    for i in range(int(h / 1.1)):
        y = (i + 0.5) * 1.1 * k
        d.line((0, y, w * k, y), fill=(156, 92, 44), width=max(1, int(0.45 * k)))
    for a, b in ((0.3, 0.44), (0.47, 0.53)):
        d.rectangle((0, a * h * k, w * k, b * h * k), fill=(214, 106, 28))
    return im


def ribbon():
    k = 8
    im, d = canvas(50, 26, k, (188, 190, 190))
    for i in range(34):
        y = (i + 0.5) * 26 * k / 34
        d.line((0, y, 50 * k, y), fill=(132, 134, 136), width=2)
    return im


def connector(w, t, body, col, n, k=6):
    """Long connector from above: two rows of contacts beside a slot."""
    im, d = canvas(w, t, k, COLOURS[body])
    d.rectangle((3 * k, t * 0.4 * k, (w - 3) * k, t * 0.6 * k), fill=(24, 22, 22))
    for i in range(n):
        x = 4 + (w - 8) * (i + 0.5) / n
        for a, b in ((0.14, 0.4), (0.6, 0.86)):
            d.rectangle(((x - 0.35) * k, a * t * k, (x + 0.35) * k, b * t * k), fill=COLOURS[col])
    return im


def prom():
    im, d = canvas(14, 14, 9, (54, 54, 56))
    d.rectangle((20, 14, 106, 112), fill=(226, 226, 214))
    for i in range(3):
        d.line((34, 36 + 22 * i, 90, 36 + 22 * i), fill=(120, 120, 116), width=3)
    return im
