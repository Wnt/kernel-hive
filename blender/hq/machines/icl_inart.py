"""Artwork for the inside of the ICL TeamServer Hi: one atlas with the faces of the boards and the plain colours.

Places and names of sockets, slots, headers and jumpers are those of TH99's line drawings of the main board, the memory card and the
H180i CPU card. Everything else on the boards is ESTIMATE: plain chips without print, traces drawn at random (icl.sources.md, "Inside")."""

import random

import art
import bits
import ports

from machines import icl_layout as lay
from machines.icl_art import PAINT, atlas

GREEN, TRACE, PAD, SILK = (30, 66, 48), (42, 84, 61), (188, 186, 160), (216, 220, 210)
EXTRA = {
    "steel": "#b9bbba",
    "gold": "#c4aa68",
    "cage": "#a9adab",
    "sinkgrey": "#8e9294",
    "brown": "#4a3528",
    "slotwhite": "#d9d6ca",
    "fanblack": "#1d1e20",
    "copperhole": "#b9b48f",
    "plug": "#2a2b2e",
}
FONT = "Nimbus Sans"


class Face:
    """Board face, `k` pixels a millimetre; x to the right, y up."""

    def __init__(self, w, h, k, seed):
        self.w, self.h, self.k = w, h, k
        self.im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*GREEN, 255))
        self.d = art.ImageDraw.Draw(self.im)
        self.rng = random.Random(seed)

    def px(self, x, y):
        return x * self.k, (self.h - y) * self.k

    def traces(self, n, box=None, run=(20, 90)):
        """Bundles of parallel lines with one 45 degree jog."""
        x0, y0, x1, y1 = box or (4, 4, self.w - 4, self.h - 4)
        r = self.rng
        for _ in range(n):
            x, y, ln, up = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(*run), r.random() < 0.5
            jog, s = r.uniform(3, 12), r.choice((-1, 1))
            for i in range(r.randint(3, 9)):
                o = i * 0.9
                p = [
                    (0, o),
                    (ln * 0.5 + s * o * 0.4, o),
                    (ln * 0.5 + jog + s * o * 0.4, o + s * jog),
                    (ln + jog, o + s * jog),
                ]
                q = [(x + b, y + a) if up else (x + a, y + b) for a, b in p]
                q = [(min(max(a, x0), x1), min(max(b, y0), y1)) for a, b in q]
                self.d.line([self.px(*c) for c in q], fill=TRACE, width=max(1, round(0.32 * self.k)))
                for c in (q[0], q[-1]):
                    a, b = self.px(*c)
                    self.d.ellipse(
                        (a - 0.28 * self.k, b - 0.28 * self.k, a + 0.28 * self.k, b + 0.28 * self.k), fill=(96, 122, 92)
                    )

    def pads(self, x, y, nx, ny, px=2.54, py=2.54, r=0.55):
        for i in range(nx):
            for j in range(ny):
                a, b = self.px(x + (i - (nx - 1) / 2) * px, y + (j - (ny - 1) / 2) * py)
                self.d.ellipse((a - r * self.k, b - r * self.k, a + r * self.k, b + r * self.k), fill=PAD)

    def frame(self, x, y, w, h):
        a, b = self.px(x - w / 2, y + h / 2)
        self.d.rectangle((a, b, a + w * self.k, b + h * self.k), outline=SILK, width=max(1, round(0.2 * self.k)))

    def text(self, x, y, s, size=2.2, turn=0):
        pic = art.text(s, FONT, round(size * self.k * 1.38), SILK, 1)
        if turn:
            pic = pic.rotate(turn, expand=True)
        a, b = self.px(x, y)
        self.im.alpha_composite(pic, (max(0, round(a - pic.width / 2)), max(0, round(b - pic.height / 2))))

    def fingers(self, x, w, h=8.0, gap=None):
        """Gold contacts along the lower edge."""
        a, b = self.px(x - w / 2, h)
        self.d.rectangle((a, b, a + w * self.k, self.h * self.k), fill=(36, 74, 54))
        n = int(w / 1.27)
        for i in range(n):
            c = a + (i + 0.2) * w / n * self.k
            if gap and abs(x - w / 2 + (i + 0.5) * w / n - gap) < 1.6:
                continue
            self.d.rectangle((c, b + 0.6 * self.k, c + 0.75 * self.k, self.h * self.k), fill=(200, 172, 96))


JUMPERS = [
    (51, 155, "E0190"),
    (51, 180, "E0191"),
    (51, 204, "E0291"),
    (51, 228, "E0292"),
    (51, 252, "E0293"),
    (51, 277, "E0391"),
    (51, 301, "E0392"),
    (750, 576, "E0720"),
    (750, 599, "E0721"),
    (750, 622, "E0722"),
]
HEADERS = {"CN6": (144, 608, 17), "CN7": (153, 634, 20), "CN8": (725, 400, 13)}
CHIPS = [
    (250, 110, 32),
    (330, 210, 32),
    (200, 250, 26),
    (380, 330, 30),
    (620, 470, 28),
    (660, 560, 24),
    (300, 560, 28),
    (540, 570, 24),
]  # x, y, side: ESTIMATE
SMALL = (
    [(140 + 60 * i, 60, 0) for i in range(5)]
    + [(420, 90 + 52 * i, 1) for i in range(4)]
    + [(560 + 50 * i, 625, 0) for i in range(3)]
)


def main_face():
    w, h = lay.BOARD
    f = Face(w, h, 4.6, 7)
    f.traces(330)
    at = lay.board
    for i, py in enumerate(lay.EISA):
        x, y = at(642, py)
        f.pads(x, y, 90, 2, 1.55, 3.4, 0.4)
        f.frame(x, y, 146, 11)
    for s, py in (("SL1", 401), ("SL2", 491)):
        x, y = at(519.5, py)
        f.frame(x, y, 78, 11)
        f.text(x - 46, y, s)
    for px, py, s in JUMPERS:
        x, y = at(px, py)
        f.frame(x, y, 3.4, 8.6)
        f.text(x + 8.5, y, s, 1.9)
    x, y = at(284, 402)
    f.text(x, y, "BANK 0", 2)
    x, y = at(284, 484)
    f.text(x, y, "BANK 1", 2)
    for s, (px, py, n) in HEADERS.items():
        x, y = at(px, py)
        f.frame(x, y, n * 2.54 + 4, 8)
        f.text(x + n * 1.27 + 7, y, s)
    x, y = at(298, 633)
    f.frame(x, y, 8.6, 3.4)
    f.text(x + 11, y, "E0807", 1.9)
    x, y = at(41, 426)
    f.text(x + 6, y, "J1")
    for px, py, s in ((800, 440, "CN1"), (800, 575, "CN3"), (790, 610, "CN4")):
        x, y = at(px, py)
        f.text(x, y, s)
    for px, py, side in CHIPS:
        x, y = at(px, py)
        f.frame(x, y, side + 5, side + 5)
    return f.im


def card_face(which):
    """Component side of a card for SL1 or SL2, 293 or 297 mm long and 105 high with its contacts."""
    c, right = ((531 - 38), 694) if which == "mem" else ((567 - 25), 702)
    w = right * lay.CARD_PX
    f = Face(w, 106.0, 4.6, 11 if which == "mem" else 12)
    f.traces(120, (4, 14, w - 4, 102))
    f.fingers(c * lay.CARD_PX, 74.0, 8.0, c * lay.CARD_PX + 23)
    return f.im


def plain_card(seed, w, h):
    f = Face(w, h, 4.6, seed)
    f.traces(70, (4, 12, w - 4, h - 4), (12, 60))
    return f.im


def backplane():
    w, h = 2 * 122.0, 398.0
    f = Face(w, h, 3.4, 21)
    f.traces(120)
    return f.im


def control():
    f = Face(132, 116, 4.6, 31)
    f.traces(70, None, (12, 50))
    return f.im


def solder(w, h, k, seed, slots=()):
    """Back of a board: pads and traces only."""
    f = Face(w, h, k, seed)
    f.traces(round(w * h / 1400))
    for x, y, nx, ny in slots:
        f.pads(x, y, nx, ny, 1.55 if nx > 60 else 2.54, 3.4)
    return f.im


def artwork(a):
    slots = [(lay.BOARD[0] - lay.board(642, py)[0], lay.board(642, py)[1], 90, 2) for py in lay.EISA]
    pics = {
        "main": main_face(), "mainback": solder(*lay.BOARD, 3.0, 8, slots), "mem": card_face("mem"), "cpu": card_face("cpu"), "vga": plain_card(41, 168, 107), "scsi": plain_card(43, 168, 107),
        "back": backplane(), "backback": solder(244, 398, 2.2, 22), "ccs": control(), "cardback": solder(168, 107, 3.0, 44),
        "vgaface": ports.face_art(24, 10, [(x, z, 0.5) for z in (-2, 0, 2) for x in (-4.6 + (z == 0) * 1.1, -2.3, 0, 2.3, 4.6)]),
        "parface": ports.comb_art(40, 10, 24), "minidin": ports.minidin_art(9.0, 6),
    }  # fmt: skip
    colours = {n: "#%02x%02x%02x" % c for n, c in bits.PATCHES.items()} | PAINT | EXTRA
    return dict(zip(("rects", "patch"), atlas(a, "icl_inside", pics, colours, (4096, 2560), True), strict=True))
