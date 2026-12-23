"""Main board and power supply of the SIMATIC IPC427C, from the places in simatic_layout.py. Case frame, millimetres.
Heights are estimates from the oblique photos in the manual (pages 64, 65, 67, 68, 73 and 77). Sources: simatic.sources.md, "Inside".
"""

import math

import bits

from machines import simatic_inside as closed
from machines import simatic_layout as lay
from machines import simatic_ports as front
from machines.ibm5160_boards import smooth

mm, high, span, ZM, ZP = lay.mm, lay.high, lay.span, lay.ZM, lay.ZP
TH = 1.6


class Kit(bits.Kit):
    def __init__(self, arts):
        super().__init__(arts["si"]["patch"], arts["si"]["rects"])

    def prism(self, pts, z, h, col):
        """Flat part cut from sheet, seen from both sides; pts run either way round."""
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
        pts = pts if area > 0 else pts[::-1]
        n, k = len(pts), self._add([(x, y, q) for q in (z, z + h) for x, y in pts])
        self.poly([k + n + i for i in range(n)], col)
        self.poly([k + i for i in reversed(range(n))], col)
        for i in range(n):
            j = (i + 1) % n
            self.poly([k + i, k + j, k + n + j, k + n + i], col)

    def board(self, x0, y0, x1, y1, z, name, edge="psugreen"):
        """Circuit board with its upper face at z, printed on both sides."""
        self.at().box(x1 - x0, y1 - y0, TH, edge, (x0 + x1) / 2, (y0 + y1) / 2, z - TH, top=name)
        self.quad([(x1, y0, z - TH), (x0, y0, z - TH), (x0, y1, z - TH), (x1, y1, z - TH)], name + "_b")

    def disc_face(self, name, r, z, n=20):
        """Round printed top, facing up."""
        u0, v0, u1, v1 = self.rects[name][0]
        a = [2 * math.pi * i / n for i in range(n)]
        k = self._add([(r * math.cos(t), r * math.sin(t), z) for t in a])
        self.poly(
            [k + i for i in range(n)],
            [(u0 + (u1 - u0) * (0.5 + 0.49 * math.cos(t)), v0 + (v1 - v0) * (0.5 + 0.49 * math.sin(t))) for t in a],
        )

    def lead(self, pts, r, col, n=5, per=4):
        self.wire(smooth(pts, per), r, col, n)

    def slope(self, a, b, za, zb, width, along, name):
        """Row of legs as one sloped strip from (a, za) out to (b, zb); it runs `width` along x or y."""
        (xa, ya), (xb, yb), w = a, b, width / 2
        if along == "x":
            s = -1 if yb < ya else 1
            p = [(xb - w * s, yb, zb), (xb + w * s, yb, zb), (xa + w * s, ya, za), (xa - w * s, ya, za)]
        else:
            s = 1 if xb > xa else -1
            p = [(xb, yb + w * s, zb), (xb, yb - w * s, zb), (xa, ya - w * s, za), (xa, ya + w * s, za)]
        self.quad(p if along == "y" else p[::-1], name)


def chips(k):
    for name, (box, h, n) in lay.CHIPS.items():
        x, y, w, d = span(box)
        k.at().box(w, d, h - 0.1, "case", x, y, ZM + 0.1, top=f"ic_{name}")
        for side, c in enumerate(n):  # top of the photo is towards the front
            if not c:
                continue
            sx, sy = ((0, -1), (-1, 0), (0, 1), (1, 0))[side]
            a = (x + sx * w / 2, y + sy * d / 2)
            b = (a[0] + sx * 1.3, a[1] + sy * 1.3)
            k.slope(a, b, ZM + h * 0.55, ZM + 0.06, (w if sy else d) * 0.95, "x" if sy else "y", f"legs{c}")


def soldered(k):
    """What stands on the board without being a chip."""
    for box in lay.TANTALS:
        x, y, w, d = span(box)
        long = w > d
        k.at().box(w, d, 2.8, "orange", x, y, ZM + 0.1, taper=0.15)
        for s in (-1, 1):
            k.box(
                0.7 if long else 2.3,
                2.3 if long else 0.7,
                1.7,
                "orangeend",
                x + (s * w / 2 if long else 0),
                y + (0 if long else s * d / 2),
                ZM,
            )
        k.box(
            0.8 if long else w - 0.6,
            d - 0.6 if long else 0.8,
            0.03,
            "tantal",
            x - (w * 0.36 if long else 0),
            y - (0 if long else d * 0.36),
            ZM + 2.9,
        )
    for box in lay.DIODES:
        x, y, w, d = span(box)
        k.at().box(w, d, 2.0, "indigo", x, y, ZM + 0.1, taper=0.2)
        long = w > d
        for s in (-1, 1):
            k.box(
                0.9 if long else 1.7,
                1.7 if long else 0.9,
                1.0,
                "leg",
                x + (s * w / 2 if long else 0),
                y + (0 if long else s * d / 2),
                ZM,
            )
    for box in lay.FERRITES:
        x, y, w, d = span(box)
        k.at().box(w, d, 1.3, "leg", x, y, ZM)
        k.box(w * (0.66 if w > d else 1.02), d * (1.02 if w > d else 0.66), 1.34, "ferrite", x, y, ZM)
    for i, (box, _t) in enumerate(lay.COILS):
        x, y, w, d = span(box)
        k.at().box(w - 2.9, d, 4.6, "case2", x - 1.0, y, ZM + 0.2, top=f"coil{i}", taper=0.25)
        k.box(2.6, d * 0.86, 3.6, "case2", x + w / 2 - 1.3, y, ZM + 0.2, taper=0.2)
        for s in (-1, 1):  # ends of the flat winding
            k.box(1.5, 2.0, 2.8, "redwire", x + w / 2 - 2.6, y + s * d * 0.28, ZM + 1.5)
            k.box(1.8, 2.4, 1.8, "leg", x + w / 2 + 0.2, y + s * d * 0.28, ZM)
        k.box(1.2, 2.4, 3.6, "redwire", x - w / 2 + 0.2, y, ZM + 0.7)
        k.box(1.3, 1.9, 1.2, "leg", x - w / 2 - 0.8, y, ZM)
    x, y, w, d = span(lay.CHOKE)
    k.at().box(w, d, 3.0, "sintered", x, y, ZM + 0.1, taper=0.35)
    for i in range(2):
        k.box(w * 0.5, 0.5, 0.03, "case", x, y - 0.8 + 1.5 * i, ZM + 3.1)
    x, y, w, d = span(lay.HEADER)
    k.at().box(w, d, 5.2, "red_hdr", x, y, ZM + 0.2, top="header")
    x, y, w, d = span(lay.CRYSTAL)
    k.at().box(w, d, 1.4, "tan", x, y, ZM, taper=0.2)
    x, y, w, d = span(lay.BATTERY_SOCKET)
    k.at().box(w, d, 5.0, "ivory", x, y, ZM)
    k.box(w * 0.7, d * 0.6, 0.04, "dark", x, y, ZM + 5.0)


def connectors(k):
    # PC/104-Plus: four rows of thirty, their pins through the board
    x, y, w, d = span(lay.PC104)
    k.at().box(w, d, 10.4, "ivory", x, y, ZM + 0.1, top="pc104")
    for i in range(30):
        for j in range(4):
            a, b = x + (i - 14.5) * 2.0, y + (j - 1.5) * 2.0
            n = k._add(
                [
                    (a - 0.26, b - 0.26, ZM - TH),
                    (a + 0.26, b - 0.26, ZM - TH),
                    (a, b + 0.3, ZM - TH),
                    (a, b, ZM - TH - 3.4),
                ]
            )
            for q in ((1, 0, 3), (2, 1, 3), (0, 2, 3)):
                k.poly([n + t for t in q], "tin")
    # memory: the pad that takes the module's heat to the board, then the socket with its two clamps
    x, y, w, d = span((830, 590, 1190, 716))
    k.at().box(w, d, 1.9, "pink", x, y, ZM + 0.05)
    x, y, w, d = span(lay.SOCKET)
    k.at().box(w, d - 0.4, 5.0, "arm", x, y, ZM + 0.1, taper=0.15)
    k.box(w - 5, 0.4, 1.4, "dark", x, y - d / 2 + 0.1, ZM + 3.0)
    k.box(9, 0.9, 0.03, "greypad", x + 2, y - 0.4, ZM + 5.1)
    for px in (809, 1210):
        a, b = mm(px, 738)
        s = 1 if px < 1000 else -1
        k.at().box(1.3, 19.6, 3.2, "arm", a, b - 9.6, ZM + 0.1)
        k.box(0.5, 9.0, 4.6, "leg", a - s * 0.4, b - 15.6, ZM + 1.4)
        k.box(1.5, 1.6, 1.0, "leg", a - s * 0.9, b - 18.6, ZM + 5.0)
    # CompactFlash: soldered feet, body with free pins, side rails and the ejector
    x, y, w, d = span(lay.CF_PINS)
    for i in range(50):
        k.at().box(0.3, d, 0.5, "leg2", x + (i - 24.5) * 0.635, y, ZM)
    a = [mm(*q) for q in ((383, 683), (604, 709))]
    k.box(a[0][0] - a[1][0], 4.6, 6.4, "holder", (a[0][0] + a[1][0]) / 2, (a[0][1] + a[1][1]) / 2, ZM + 0.1)
    for i in range(25):
        k.box(0.5, 4.2, 0.5, "pin", x + (i - 12) * 1.27, a[1][1] + 2.0, ZM + 2.2)
        k.box(0.5, 3.4, 0.5, "pin", x + (i - 12) * 1.27 + 0.6, a[1][1] + 1.6, ZM + 4.4)
    for box in ((372, 700, 392, 868), (622, 690, 652, 868)):
        x, y, w, d = span(box)
        k.box(w, d, 6.0, "holder", x, y, ZM + 0.1)
        k.box(w * 0.4, d * 0.9, 0.03, "chip", x, y, ZM + 6.1)
    x, y, w, d = span((383, 856, 640, 868))
    k.box(w, d, 1.0, "holder", x, y, ZM + 0.1)
    k.prism([mm(*q) for q in lay.BRACKET], ZM + 6.6, 0.6, "ejector")
    k.prism([mm(*q) for q in lay.LEVER], ZM + 7.5, 0.6, "ejector")
    x, y = mm(543, 693)
    k.at(x, y, ZM + 8.12).tube([(1.3, 0), (1.3, 0.02)], "dark", n=10)
    for box, z in (((586, 728, 610, 750), 7.22), ((490, 717, 505, 724), 7.24)):
        x, y, w, d = span(box)
        k.at().box(w, d, 0.02, "dark", x, y, ZM + z)
    # supply inlet: two rows of six, 3 mm apart, lying on its side
    x0, x1 = mm(1400, 0)[0], mm(1345, 0)[0]
    y = mm(0, (lay.POWER_PINS[0] + lay.POWER_PINS[-1]) / 2)[1]
    k.at().box(x1 - x0, 19.6, 9.6, "holder", (x0 + x1) / 2, y, ZM + 0.1)
    k.box(3.0, 5, 1.2, "holder", x0 + 1.6, y, ZM + 9.7)
    for py in lay.POWER_PINS:
        b = mm(0, py)[1]
        for z, out in ((2.7, 2.6), (6.6, 6.6)):
            k.box(out, 0.7, 0.7, "leg", x1 + out / 2, b, ZM + z)
            k.box(0.7, 0.7, z, "leg", x1 + out, b, ZM)


def sockets(k):
    """Bodies behind the shells in the port panel. Their depth is an estimate; the stickers show in the photos."""
    x, z = front.DVI
    k.at().box(38, 12.4, 13.4, "dvibody", x, 7.4, ZM)
    k.box(39.5, 1.2, 12.4, "leg", x, 0.9, ZM + 0.2)
    k.box(35.2, 14.2, 15.8, "canwall", 142.4, 9.0, ZM + 0.05, top="usbcan")
    for x0 in front.LAN:
        k.box(17.2, 1.4, 11.5, "cangrey", x0 + 8.8, 16.8, ZM + 0.05)
    k.quad([(186, 15.8, 36.95), (168.8, 15.8, 36.95), (168.8, 10.2, 36.95), (186, 10.2, 36.95)], "tested")
    k.quad([(205, 15, 36.95), (192, 15, 36.95), (192, 8.4, 36.95), (205, 8.4, 36.95)], "bluetag")
    x, z = front.BUS
    k.at().box(30.6, 1.0, 12.0, "leg", x, 0.7, ZM - 0.2)
    k.box(19, 9.4, 10.0, "holder", x, 5.9, ZM)
    for i in range(9):
        k.box(0.5, 2.6, 0.5, "leg", x + (i - 4) * 1.4, 11.8, ZM + 3 + 2.6 * (i % 2))
        k.box(0.5, 0.5, 3 + 2.6 * (i % 2), "leg", x + (i - 4) * 1.4, 12.9, ZM)
    x, z = front.COM  # hangs under the board
    top = ZM - TH
    k.box(30.6, 1.0, 11.6, "leg", x, 0.7, z - 5.8, floor=True)
    for s in (-1, 1):
        k.box(2.4, 8, top - z + 4, "holder", x + s * 11.6, 5.4, z - 4, floor=True)
    k.box(19, 8.4, 10.0, "holder", x, 5.4, z - 5.0, floor=True)
    for i in range(9):
        k.box(0.5, 0.5, top - z + 1, "leg", x + (i - 4) * 1.4, 10.4 + 1.6 * (i % 2), z - 1, floor=True)


def below(k):
    """Processor and the two hubs. ESTIMATE: see simatic_layout.BELOW."""
    top = ZM - TH
    for name, (at, size, h) in lay.BELOW.items():
        x, y = mm(*at)
        k.at().box(size, size, 1.0, "bga", x, y, top - 1.0, floor=True)
        d = {"cpu": 11, "gmch": 12, "ich": 9}[name]
        k.box(d, d * 0.8, h - 1.0, "die", x, y, top - h, floor=True)
    for px, py in ((1166, 590), (1166, 624), (1354, 545), (848, 480), (848, 600)):
        k.at().box(7, 4.1, 2.6, "orange", *mm(px, py), top - 2.7, floor=True)


def main_board(m, arts):
    k = Kit(arts)
    k.board(lay.X0, lay.Y0, lay.X1, lay.Y1, ZM, "main")
    chips(k)
    soldered(k)
    connectors(k)
    sockets(k)
    below(k)
    return k.make("bits_main", m["inside"])


def module(m, arts):
    """1 GB SO-DIMM, held at a slight slope by its clamps."""
    k = Kit(arts)
    x, y, w, d = span((812, 570, 1207, 747))
    k.at(x, y, ZM + 3.2)
    k.box(w, d, 1.0, "module", top="module")
    k.quad([(w / 2, -d / 2, 0), (-w / 2, -d / 2, 0), (-w / 2, d / 2, 0), (w / 2, d / 2, 0)], "module")
    a, b, w, d = span(lay.MODULE_CHIPS)
    for i in range(4):
        k.box(w / 4 - 1.2, d, 1.1, "case", a - x + (i - 1.5) * w / 4, b - y, 1.0)
    a, b, w, d = span((863, 610, 1163, 687))
    k.box(w, d, 0.08, "white", a - x, b - y, 2.12, top="mlabel")
    return k.make("bits_ram", m["inside"])


def board_screws(m, arts):
    """Two sprung screws that press the processor to the heat sink, four hexagon spacers for PC/104 cards, two edge screws."""
    k = Kit(arts)
    for q in lay.SPRINGS:
        k.at(*mm(*q), ZM)
        k.tube(
            [
                (1.4, -7.5),
                (1.4, 0.0),
                (2.0, 0.05),
                (2.0, 7.2),
                (3.4, 7.3),
                (3.4, 8.8),
                (2.9, 9.4),
                (1.0, 9.41, "star"),
                (1.0, 9.42, "star"),
            ],
            "spring",
            n=14,
        )
        for i in range(5):
            z = 0.3 + 1.42 * i
            k.tube([(2.5, z), (3.1, z + 0.35), (2.5, z + 0.7)], "spring", n=12)
    for q in lay.SPACERS:
        k.at(*mm(*q), ZM)
        k.tube([(3.6, 0.02), (3.6, 0.7)], "leg", n=16)
        k.tube(
            [(1.4, -5), (1.4, 0.7), (2.75, 0.71), (2.75, 15.0), (2.4, 15.3), (1.5, 15.3, "dark"), (1.45, 13.5, "dark")],
            "spring",
            n=6,
        )
    for q in lay.EDGE_SCREWS:
        k.at(*mm(*q), ZM)
        k.tube(
            [(1.2, -4), (1.2, 0), (2.8, 0.02), (2.8, 1.2), (2.1, 1.9), (0.9, 1.91, "star"), (0.8, 1.92, "star")],
            "chromate",
            n=16,
        )
    return k.make("bits_screws", m["inside"])


# --- power supply -------------------------------------------------------------------------------


def ring_choke(k, x, y, z, big=5.2, small=2.7, turns=19):
    """Ferrite ring standing on edge, wound with bare-looking copper wire."""
    k.at(x, y, z).tube([(big + 2, -2), (big + 2, 2)], "dark", "y", 16)
    for i in range(turns):
        a = 2 * math.pi * i / turns
        pts = [(big + small * math.cos(t), small * 1.25 * math.sin(t)) for t in (2 * math.pi * j / 8 for j in range(9))]
        k.at().wire(
            [(x + u * math.cos(a + v * 0.03), y + v, z + u * math.sin(a + v * 0.03)) for u, v in pts], 0.5, "copper", 5
        )


def supply(m, arts):
    k = Kit(arts)
    k.board(6.0, 5.0, 77.5, 127.0, ZP, "psub")
    # behind the ports, as the slots of the port panel show them
    for x in (33.4, 39.4):
        k.at(x, 9, 25.5).tube([(6.5, -1.6), (8, -0.9), (8, 0.9), (6.5, 1.6)], "disc_blue", "x", 16)
        k.at(x, 9, ZP).box(0.8, 5, 6.6, "leg")
    k.at(50, 12.5, ZP).tube(
        [(3.1 + 0.9 * (i % 2), 1.0 + 0.62 * i, "wire_red" if i % 2 else "dark") for i in range(36)], "wire_red", n=12
    )
    k.at().box(6.6, 9, 14, "box_red", 57.4, 15, ZP)
    closed.toroid(k, 71, 13, 20.6, 5.6, 1.9, "y", "disc_blue", "copper", 14)
    for x, y in ((9.5, 9.5), (15.0, 11)):
        k.at(x, y, ZP).can(8.4, 20, "canbrown", z=0.2)
    # first row seen from above: ring choke on edge, fuse, red film capacitor, common-mode choke
    x, y = high(1459, 353)
    ring_choke(k, x, y, ZP + 9.6)
    x, y, w, d = span((1508, 310, 1530, 375), high)
    k.at().box(w, d, 17, "darkred", x, y, ZP, top="fuse", taper=0.2)
    x, y, w, d = span((1532, 320, 1572, 362), high)
    k.at().box(w, d, 16, "redpart", x, y, ZP, taper=0.2)
    x, y, w, d = span((1590, 308, 1648, 365), high)
    k.at().box(w, d, 18.6, "tealcore", x, y, ZP + 0.4, top="choke", taper=0.3)
    k.box(w * 0.86, 6.4, 13.6, "limb", x, y + d / 2 + 2.6, ZP + 1.4)
    for i in range(7):  # the winding bulges out behind the core
        b, q, t = y + d / 2 + 0.3 + i * 0.95, 6.1 - 0.05 * i * i, ZP + 17.0 - 0.09 * i * i
        k.at().lead([(x - q + 0.6, b, ZP + 0.6), (x - q, b, ZP + 5), (x - q, b, t - 3), (x - q + 1.6, b, t - 0.4), (x, b, t), (x + q - 1.6, b, t - 0.4), (x + q, b, t - 3), (x + q, b, ZP + 5),
                     (x + q - 0.6, b, ZP + 0.6)], 0.56, "redcoil", 6, 2)  # fmt: skip
    x, y = high(1490, 400)
    k.at(x, y, ZP + 13.4).tube([(3.8, -1.2), (5.0, -0.6), (5.0, 0.6), (3.8, 1.2)], "greendisc", "y", 14)
    for s in (-1, 1):
        k.at().wire([(x + s * 2.5, y, ZP + 10), (x + s * 2.5, y, ZP)], 0.35, "tin")
    for py in (478, 583, 708):
        x, y = high(1462, py)
        k.at(x, y, ZP)
        k.tube([(7.2, 0.4), (7.7, 0.9), (7.3, 1.8), (7.7, 2.6), (7.7, 25.4), (7.2, 26.0)], "canbrown", n=20)
        k.disc_face("bigcap", 7.25, 26.02)
    # storage coil 500311/A: core with a narrow waist, the winding shows on both sides
    x, y, w, d = span((1560, 425, 1645, 550), high)
    for s in (-1, 1):
        k.at().box(w, d * 0.36, 20, "limb", x, y + s * d * 0.32, ZP)
    k.box(w * 0.7, d, 20, "limb", x, y, ZP)
    k.quad(
        [
            (x - w / 2, y - d / 2, ZP + 20.05),
            (x + w / 2, y - d / 2, ZP + 20.05),
            (x + w / 2, y + d / 2, ZP + 20.05),
            (x - w / 2, y + d / 2, ZP + 20.05),
        ],
        "pscoil",
    )
    k.at(x + w * 0.34, y, ZP + 3).tube([(4.6, 0), (4.6, 13.4), (3.8, 14)], "yellowcoil", n=12)
    k.at(x - w * 0.34, y, ZP + 3).tube([(4.2, 0), (4.2, 13.4), (3.4, 14)], "redwire", n=12)
    # transformer: E core round a taped winding
    for box in ((1540, 558, 1700, 598), (1540, 728, 1700, 765)):
        x, y, w, d = span(box, high)
        k.at().box(w, d, 17, "limb", x, y, ZP + 1, taper=0.2)
    x, y, w, d = span((1555, 598, 1578, 728), high)
    k.at().box(w, d, 17, "limb", x, y, ZP + 1)
    x, y, w, d = span((1580, 603, 1692, 735), high)
    k.at().box(w, d, 19.6, "bobbin", x, y, ZP + 0.8, top="trafo", taper=1.6)
    for px, py, dia, h, col in (
        (1545, 835, 6.3, 11, "canbrown"),
        (1630, 830, 6.3, 11, "canbrown"),
        (1710, 836, 6.3, 11, "canbrown"),
        (1645, 580, 5, 9, "black"),
    ):
        k.at(*high(px, py), ZP).can(dia, h, col, z=0.2)
    x, y = high(1582, 815)
    closed.toroid(k, x, y, ZP + 3, 3.6, 1.5, "z", "dark", "copper", 14)
    k.at(*high(1475, 773), ZP, rz=-38).box(3.6, 3.0, 1.8, "tan")
    k.at(*high(1545, 862), ZP).box(2.2, 2.6, 1.6, "tan")
    for px, py in ((1530, 640), (1530, 672)):
        k.at(*high(px, py), ZP).box(2.4, 3.0, 1.0, "case")
    k.at(*high(1785, 862), ZP).screw(2.6)
    # angled plate that carries the label and cools the parts along the outer edge
    x, y, w, d = span((1700, 309, 1815, 825), high)
    k.at().box(w, d, 1.2, "bracketzinc", x, y, ZP + 22.6, floor=True)
    k.box(1.2, d - 6, 22.6, "bracketzinc", x - w / 2 + 0.8, y, ZP, floor=True)
    for q in (-0.32, 0.0, 0.32):
        k.box(4.4, 10, 15, "case", x - w / 2 + 3.6, y + q * d, ZP + 3)
    k.box(w - 0.6, d - 0.6, 0.08, "white", x, y, ZP + 23.8, top="psu")
    return k.make("bits_supply", m["inside"])


def supply_lead(m, arts):
    """Twelve black leads in one plug."""
    k = Kit(arts)
    y = mm(0, (lay.POWER_PINS[0] + lay.POWER_PINS[-1]) / 2)[1]
    x0 = mm(1400, 0)[0]
    k.at().box(6.6, 18.6, 8.6, "lead", x0 - 3.4, y, ZM + 0.6, taper=0.2, floor=True)
    k.box(4.4, 4.2, 1.4, "lead", x0 - 3.2, y, ZM + 9.2)
    for i, py in enumerate(lay.POWER_PINS):
        b = mm(0, py)[1]
        for j, z in enumerate((2.9, 6.9)):
            s = i * 1.15 + j * 0.6
            pts = [(x0 - 6.4, b, ZM + z), (x0 - 14, b - 1.0, ZM + z + 1.0), (46 - s * 0.5, 103.5 + s * 0.9, ZM + 4.4 + 1.6 * j), (33 - s * 0.7, 106 + s * 1.0, ZM + 0.4),
                   (27.6 - s * 0.55, 111 + s * 0.9, ZP + 7), (26.6 - s * 0.6, 113 + s * 0.8, ZP - 0.3)]  # fmt: skip
            k.lead(pts, 0.85, "lead")
    return k.make("bits_lead", m["inside"])


# --- disk ---------------------------------------------------------------------------------------

DX, DY = 222.0, 77.0  # as in the closed model


def tray(m, arts):
    """Holder with four rubber-mounted pins and the steel end that is screwed to the rear of the case."""
    k = Kit(arts)
    k.at().box(73, 104, 1.0, "holder", DX, DY, 4.2, floor=True)
    for s in (-1, 1):
        k.box(1.2, 104, 9.0, "holder", DX + s * 35.9, DY, 4.6)
        for q in (-38, 38):
            k.box(1.5, 3, 3, "tin", DX + s * 35.9, DY + q, 8.4)
        k.box(12, 1.2, 7, "bracketzinc", DX + s * 30, 128.6, 5, floor=True)
        k.box(13, 3.2, 1.0, "bracketzinc", DX + s * 30, 127.6, 5.2, floor=True)
    k.box(73, 0.6, 9.4, "holder", DX, DY - 51.6, 4.4, floor=True)
    k.box(26, 6, 5.6, "holder", DX + 14, DY - 53.6, 5.6, floor=True)  # plug at the inner end
    return k.make("bits_tray", m["inside"])


def disk(m, arts):
    k = Kit(arts)
    x, y = DX, DY
    k.at().box(69.8, 100, 6.2, "hddbody", x, y, 7.2, floor=True)
    k.quad([(x + 30, y - 46, 7.15), (x - 30, y - 46, 7.15), (x - 30, y + 46, 7.15), (x + 30, y + 46, 7.15)], "psub_b")
    k.box(68.6, 98.6, 0.9, "canwall", x, y, 13.4)
    k.box(66, 95, 0.9, "bare", x, y, 14.3, taper=0.7)
    k.box(60, 86, 0.9, "bare", x, y - 1, 15.2, taper=0.9)
    k.quad([(x + 28, y - 40, 16.14), (x + 28, y + 36, 16.14), (x - 28, y + 36, 16.14), (x - 28, y - 40, 16.14)], "hdd")
    for sx in (-1, 1):
        for q in (-46.4, 0, 45.4):
            k.at(x + sx * 31.6, y + q, 15.2).tube([(1.5, 0), (1.5, 0.5), (0.7, 0.5), (0.7, 0.2, "star")], "bare", n=12)
    k.at().box(34, 1.4, 3.6, "dark", x + 10, y - 50.4, 8.4, floor=True)
    return k.make("bits_disk", m["inside"])
