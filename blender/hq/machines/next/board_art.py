"""The logic board of the NeXTstation Color drawn from the tables in `next_layout`, and its memory module."""

import json
import os

from machines.indy import board_art as ib
from machines.indy.board_art import GOLD, LEG, mix, Painter
from machines.next import layout as lay

TOP, UNDER, MODULE = 7.0, 2.6, 9.0  # pixels a millimetre
MASK = (70, 64, 60)
COPPER, BARE = (142, 112, 94), (196, 198, 192)
PURPLE, CREAM = (74, 58, 92), (216, 208, 182)
INK = (182, 176, 190)

ib.POINTS.update(json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "points.json"))))
ib.MASK["next"], ib.RIM["next"] = MASK, mix(MASK, (120, 108, 84), 0.45)
ib.MASK["module"], ib.RIM["module"] = (22, 84, 58), (40, 110, 76)


class Next(Painter):
    def grid(self, x, y, side, pitch, tone, rim=0.0):
        """Square ceramic pin-grid chip: its foot is all the board shows, so only the body is drawn."""
        self.rect(x, y, side + 1.4, side + 1.4, mix(self.mask, (0, 0, 0), 0.6))
        self.rect(x, y, side, side, tone, 0.6)
        self.rect(x, y, side - 1, side - 1, mix(tone, (255, 255, 255), 0.05), 0.6)

    def engrave(self, x, y, rows, ink=INK):
        for dy, mm, s in rows:
            self.text(x, y + dy, s, mm, 0, ink, bold=False)

    def patch(self, x0, x1, y0, y1):
        """Bare copper pricked with fine holes, coppery brown under its varnish."""
        (a, c), (b, d) = lay.on(x0, y1), lay.on(x1, y0)
        self.rect((a + b) / 2, (c + d) / 2, b - a, d - c, COPPER, 1.2, 60)
        n, m = int((b - a) / 1.27), int((d - c) / 1.27)
        for i in range(n):
            for j in range(m):
                self.disc(a + 0.7 + i * 1.27, c + 0.7 + j * 1.27, 0.27, mix(COPPER, MASK, 0.62), 40)

    def pads(self, x0, x1, y0, y1):
        (a, c), (b, d) = lay.on(x0, y1), lay.on(x1, y0)
        for i in range(int((b - a) / 2.54)):
            for j in range(int((d - c) / 2.54) + 1):
                self.disc(a + i * 2.54, c + j * 2.54, 0.62, BARE, 200)

    def slot(self, x, y, w, h, tone, pins, dark=0.5):
        """Upright socket seen from above."""
        self.rect(x, y, w + 1.2, h + 1.2, mix(self.mask, (0, 0, 0), dark))
        self.rect(x, y, w, h, tone, 0.3)
        self.rect(x, y, w * 0.3, h - 9, mix(tone, (0, 0, 0), 0.72))
        for i in range(pins):
            v = y + (i - (pins - 1) / 2) * (h - 11) / pins
            for s in (-1, 1):
                self.rect(x + s * w * 0.24, v, w * 0.17, 0.62, GOLD, 0, 210)


def _shadow(p, x, y, w, h, t=0.55):
    p.rect(x, y, w, h, mix(p.mask, (0, 0, 0), t), 0.6)


def _tracks(p):
    """Bundles of parallel tracks between the big chips, as wide as the photo shows them."""
    tone = mix(MASK, (138, 124, 92), 0.42)
    runs = (((-10, 172), (-10, 130), 14), ((30, 152), (30, 128), 12), ((62, 150), (62, 128), 6), ((-20, 176), (18, 176), 6), ((28, 210), (60, 210), 5), ((-86, 300), (-40, 300), 5),
            ((70, 214), (70, 180), 4), ((100, 300), (168, 300), 6), ((30, 256), (42, 256), 8), ((-46, 246), (-28, 246), 5), ((6, 62), (6, 48), 9), ((34, 66), (34, 46), 7))  # fmt: skip
    for (x0, y0), (x1, y1), n in runs:
        (a, b), (c, d) = lay.on(x0, y0), lay.on(x1, y1)
        up = x0 == x1
        for i in range(n):
            o = i * 0.72
            q = [(a + o, b), (c + o, d)] if up else [(a, b + o), (c, d + o)]
            e = 1.6 + 0.3 * i
            q.append((q[-1][0] + e, q[-1][1] + e))
            p.line(q, tone, 0.24)


def board():
    p = Next(lay.BOARD, "next", TOP, "next", 21)
    p.ground()
    for q in lay.PATCHES:
        p.patch(*q)
    for x, y in lay.NOTCHES:
        p.disc(*lay.on(x, y), 5, MASK)
    _tracks(p)
    for q in lay.FIELD:
        p.pads(*q)
    x, y, w, h = lay.PAD
    p.rect(*lay.on(x, y), w, h, (178, 118, 84), 1.6, 120)
    p.rect(*lay.on(38.5, 41.8), 3, 1.4, BARE, 0, 200)
    for i in range(5):
        p.rect(*lay.on(43 + i * 4.4, 43.4), 2.6, 1.7, BARE, 0.2, 200)
    # where standing things rise from the board their foot lies in shadow
    for x in lay.SIMM_X:
        _shadow(p, *lay.on(x + 1, lay.SIMM_Y[0]), 7.6, lay.SIMM_Y[1])
    for x, y in lay.ZIPS:
        _shadow(p, x - lay.LEFT, lay.REAR - y, 6.6, 37)
        for i in range(14):
            for s in (-1, 1):
                p.disc(x - lay.LEFT + s * 1.9, lay.REAR - y - 16.6 + i * 2.54, 0.36, mix(BARE, MASK, 0.4), 160)
    p.smalls()
    for x, y, d, _ in (*lay.CANS, (*lay.COIL, 0)):
        _shadow(p, *lay.on(x, y), d + 1.2, d + 1.2, 0.4)
    for q in lay.PARTS:
        p.part(q)
    # program memory in its socket, with a white label over the window
    x, y, n = lay.ROM
    p.rect(x, y, 18, n * 1.27 + 1.6, (28, 28, 30), 0.3)
    for i in range(n // 2):
        for s in (-1, 1):
            p.rect(x + s * 7.7, y + (i - (n / 2 - 1) / 2) * 2.54, 1.9, 1.2, LEG, 0, 200)
    p.rect(x, y, 13.6, n * 1.27 + 0.6, (44, 43, 46), 0.4)
    p.rect(x, y + 1, 10.6, 22, (226, 226, 220), 0.4)
    for dx, mm, s in ((-3.2, 1.7, "NeXT"), (0, 1.4, "Rev 2.2 v63"), (2.8, 1.2, "\u00a9 1990 NeXT")):
        p.text(x + dx, y + 1, s, mm, 90, (60, 58, 58), bold=dx < -3)
    # the pin-grid chips
    x, y, s = lay.RAMDAC
    p.grid(x, y, s, 2.54, PURPLE)
    p.engrave(x, y, ((-8.5, 4.2, "Bt463"), (-3.2, 1.5, "Bt463KG135"), (0, 1.3, "9112 BB")))
    x, y, s = lay.GATE
    p.grid(x, y, s, 2.54, PURPLE)
    p.rect(x, y, 24.6, 24.6, (206, 176, 110), 0.3, 235)
    p.rect(x, y, 21.6, 21.6, (206, 196, 172), 0.3, 120)
    p.engrave(
        x,
        y,
        ((-5.4, 1.5, "F  JAPAN"), (-2.4, 1.5, "MB672211"), (0.6, 1.5, "9110 P02"), (3.6, 1.5, "W5 RE")),
        (84, 78, 70),
    )
    p.rect(x - s / 2 + 3, y + s / 2 - 3, 1.8, 1.8, GOLD, 0.5, 235)
    x, y, s = lay.CPU
    p.grid(x, y, s, 2.54, PURPLE)
    p.rect(x - s / 2 + 4.4, y - s / 2 + 1.8, 0.9, 3.4, GOLD, 0, 235)
    p.rect(x - s / 2 + 2.9, y - s / 2 + 3.4, 3.6, 0.9, GOLD, 0, 235)
    p.text(x - 12, y + s / 2 - 2.2, "U.S.A.", 1.3, 0, INK, bold=False)
    p.text(x + 11, y + s / 2 - 2.4, "XC68040RC25", 1.3, 0, INK, bold=False)
    x, y, w, h = lay.SLOT
    p.slot(*lay.on(x, y), w, h, CREAM, 72)
    for x, y, w, h in lay.WHITE:
        p.rect(*lay.on(x, y), w + 1.4, h * 0.6, LEG, 0, 200)
        p.rect(*lay.on(x, y), w, h, (222, 218, 204), 0.3)
    x, y, w, h, _ = lay.DCDC
    p.rect(*lay.on(x, y), w, h, (26, 26, 28), 0.4)
    p.text(*lay.on(x, y), "PT3877  CHINA M", 1.5, 0, (180, 180, 176), fit=22)
    x, y, w, h = lay.CRYSTAL
    p.rect(*lay.on(x, y), w, h, (112, 158, 196), 1.4, 90)
    p.rect(*lay.on(x, y), w - 1.6, h - 1.6, (128, 172, 206), 1.2, 90)
    for i, s in enumerate(("\u03bc CO  9110", "33.000 MHz", "2200X")):
        p.text(lay.on(x, y)[0] - 3 + i * 3, lay.on(x, y)[1], s, 1.4, 90, (54, 72, 96), bold=False)
    p.ring(*lay.on(*lay.SCREW_HOLE), 3.4, 2.0)
    for x in (lay.RAIL[0] + 1, 41, lay.RAIL[1] - 2):
        for y in lay.RAILS:
            p.disc(*lay.on(x, y), 2.4, BARE, 220)
    # words on the board
    names = [
        (94, 262, 1.6, "NeXT Computers Inc."),
        (94, 258.6, 1.3, "Made in U.S.A."),
        (-40, 66, 1.4, "\u00a9 1991"),
        (-24, 78.6, 1.1, "C14  C15"),
        (-6, 130, 1.1, "U20"),
        (45, 151, 1.2, "MEMORY CONTROLLER"),
    ]
    for x, y, mm, s in names[:3]:
        p.text(*lay.on(x, y), s, mm, 0, bold=mm > 1.5)
    for i in range(8):
        p.text(*lay.on(lay.SIMM_X[i] + 1, 130.6), str(7 - i), 1.4)
    return p.done()


def under():
    """Solder side: nobody has shown it, so only the feet of the known parts are on it. ESTIMATED."""
    p = Next(lay.BOARD, "next", UNDER, "next", 22)
    p.ground()
    w = lay.BOARD.size[0]

    def feet(x, y, nx, ny, px=2.54, py=2.54):
        p.pins(w - x, y, nx, ny, px, py)

    for x, y, s in (lay.CPU, lay.GATE, lay.RAMDAC):
        n = int(s / 2.54)
        for i in (0, 1, 2, n - 3, n - 2, n - 1):
            o = (i - (n - 1) / 2) * 2.54
            feet(x + o, y, 1, n)
            feet(x, y + o, n, 1)
    for x in lay.SIMM_X:
        feet(lay.on(x + 1, 0)[0], lay.on(0, lay.SIMM_Y[0])[1], 2, 36)
    for x, y in lay.ZIPS:
        feet(x - lay.LEFT, lay.REAR - y, 2, 14)
    feet(*lay.SCSI[:2], 25, 2)
    feet(*lay.FLOPPY[:2], 17, 2)
    for s in (-1, 1):
        feet(lay.ROM[0] + s * 7.62, lay.ROM[1], 1, 16)
    p.ring(w - lay.on(*lay.SCREW_HOLE)[0], lay.on(*lay.SCREW_HOLE)[1], 4, 2)
    return p.done()


def module():
    """72-pin memory module, 107.95 x 25.4 mm: eight chips on the face, contacts at the foot."""

    class Size:
        size = (107.95, 25.4)

    p = Painter(Size, "module", MODULE, None, 5)
    p.ground()
    for i in range(72):
        p.rect(4.4 + i * 1.27 + (6.35 if i > 35 else 0) * 0.35, 23.8, 0.95, 2.9, GOLD, 0.2, 235)
    for x in (3.2, 104.7):
        p.hole(x, 10.2, 1.6)
    for i in range(8):
        x = 9.6 + i * 12.66
        p.legs(x, 10.6, 9.4, 17.2, "v", 1.27, 1.0, 0.5)
        p.rect(x, 10.6, 10.2, 17.2, ib.CHIP, 0.2)
        p.marking(x, 10.6, 10.2, 17.2, 90, ("TOSHIBA", "TC514400", "ASJ-80", "9113"), (170, 172, 168))
        p.rect(x + 5.9, 19.8, 1.6, 0.8, (150, 120, 90), 0, 60)
    p.text(54, 21.4, "1M x 32", 1.0)
    return p.done()
