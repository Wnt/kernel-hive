"""Pictures of the smaller boards inside the Kaypro II and the labels of its units; see layout.py.

Each is drawn upright as its board is seen from the side with the parts, at a few pixels a millimetre."""

import math
import random

import art
from machines.c64.art import face
from PIL import ImageFilter

from machines.kaypro import layout as lay

MED = "BarlowSemi-Medium.ttf"
SILK = (226, 230, 222)


class Pcb:
    """A small board: mask colour, random traces, pads; y runs down, millimetres."""

    def __init__(self, w, h, k, mask, line, seed, silk=SILK):
        self.w, self.h, self.k, self.line, self.silk = w, h, k, line, silk
        self.im = art.Image.new("RGB", (round(w * k), round(h * k)), mask)
        self.d = art.ImageDraw.Draw(self.im)
        self.rnd = random.Random(seed)

    def path(self, pts, w=0.5, c=None):
        self.d.line(
            [(x * self.k, y * self.k) for x, y in pts],
            fill=c or self.line,
            width=max(1, round(w * self.k)),
            joint="curve",
        )

    def traces(self, n, w=0.5):
        r = self.rnd
        for _ in range(n):
            x, y, a, b = r.uniform(4, self.w - 4), r.uniform(4, self.h - 4), r.uniform(-34, 34), r.uniform(-34, 34)
            j = math.copysign(min(abs(a), abs(b)) * 0.5, b)
            self.path(
                [
                    (x, y),
                    (x + a, y),
                    (x + a + math.copysign(abs(j), a), y + j),
                    (x + a + math.copysign(abs(j), a), y + b),
                ],
                w,
            )

    def dot(self, x, y, r=0.8, c=(196, 200, 192)):
        k = self.k
        self.d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=c)

    def rect(self, x0, y0, x1, y1, fill=None, line=True):
        k = self.k
        self.d.rectangle(
            (x0 * k, y0 * k, x1 * k, y1 * k),
            fill=fill,
            outline=self.silk if line else None,
            width=max(1, round(0.25 * k)),
        )

    def word(self, x, y, s, h=1.8, turned=False):
        im = art.Image.new("L", (round(h * self.k * len(s) * 1.1) + 6, round(h * self.k * 1.8)), 0)
        art.ImageDraw.Draw(im).text(
            (im.width / 2, im.height / 2), s, font=face(MED, h * self.k * 1.35), fill=255, anchor="mm"
        )
        im = im.rotate(180) if turned else im
        self.im.paste(self.silk, (round(x * self.k - im.width / 2), round(y * self.k - im.height / 2)), im)


def drive_logic():
    """Drive logic board, turned so that its front edge is down and its left side is at the left."""
    w, h = 146.0, 152.0
    p = Pcb(w, h, 3.7, (18, 112, 74), (36, 132, 92), 171)
    p.traces(90)

    def at(px, py):
        x, y = lay.dl(px, py)
        return x + 73.0, h - y

    for px, py, n, _ in lay.DCHIPS:
        x, y = at(px, py)
        ln = n / 4 * 2.54
        p.rect(x - ln - 0.6, y - 2.8, x + ln + 0.6, y + 2.8)
        for i in range(n // 2):
            for s in (-1, 1):
                p.dot(x + (i - (n / 2 - 1) / 2) * 2.54, y + s * 3.81)
    for px, py, along, _ in lay.DAXIAL:
        x, y = at(px, py)
        for s in (-1, 1):
            p.dot(x + (0 if along else s * 5.4), y + (s * 5.4 if along else 0))
    for _ in range(170):
        p.dot(p.rnd.uniform(3, w - 3), p.rnd.uniform(3, h - 3), 0.55)
    x, y = at(690, 675)
    for i in range(17):  # contacts of J1
        p.rect(x + (i - 8) * 2.54 - 0.8, 14, x + (i - 8) * 2.54 + 0.8, 23, (206, 176, 96), False)
    for s, q in (
        ("TP13", (660, 350)),
        ("TP9", (640, 548)),
        ("TP12", (482, 585)),
        ("TP6", (662, 425)),
        ("TP1", (346, 460)),
        ("J1", (672, 680)),
        ("J4", (672, 455)),
    ):
        p.word(*at(*q), s, 2.0, True)
    return p.im


def monitor():
    """Brown phenolic board of the monitor; only its left and front parts are on a photograph."""
    x0, x1, y0, y1 = lay.MONITOR
    p = Pcb(x1 - x0, y1 - y0, 2.6, (116, 76, 44), (100, 62, 34), 25, (226, 206, 168))
    p.traces(60, 1.4)
    for _ in range(90):
        p.dot(p.rnd.uniform(5, 125), p.rnd.uniform(5, 153), 0.9, (188, 176, 140))
    p.word(24, 60, "A25", 4.0)
    for r in ((14, 18, 60, 70), (16, 78, 42, 104), (70, 110, 92, 132), (96, 108, 120, 134)):
        p.rect(*r)
    return p.im


def supply():
    """Cream board of the Astec AA12350, seen from the parts."""
    x0, x1, z0, z1 = lay.PSU
    p = Pcb(x1 - x0, z1 - z0, 3.6, (206, 196, 158), (196, 184, 142), 12350, (60, 58, 52))
    p.traces(30, 1.6)
    for r in ((4, 6, 40, 60), (46, 6, 84, 64), (88, 6, 150, 60), (154, 20, 196, 90), (4, 66, 84, 100)):
        p.rect(*r)
    # print where the parts leave it free, as on the photograph
    for i in range(5):
        p.path([(72 + i * 2.6, 65), (74.6 + i * 2.6, 61.6)], 1.0, p.silk)
    p.word(78, 67.6, "ASTEC", 3.4)
    p.word(185, 2.8, "ASTEC COMPONENTS", 1.5)
    p.word(184, 6.6, "MADE IN HONG KONG", 1.7)
    p.word(174, 92.4, "WARNING", 2.6)
    for i, s in enumerate(("+5V", "COM", "+12V", "-12V", "NC", "", "N", "L")):
        p.word(200, 21 + i * 9.0, s, 1.6)
    return p.im


def keyboard():
    x0, y0, x1, y1 = lay.KSIZE
    k = lay.KPX
    p = Pcb((x1 - x0) / k, (y1 - y0) / k, 3.6, (150, 162, 110), (92, 120, 78), 2010, (74, 84, 62))
    # copper on the other side shows as soft darker fields
    soft = art.Image.new("L", p.im.size, 0)
    d = art.ImageDraw.Draw(soft)
    for r in ((95, 18, 226, 40), (70, 58, 210, 72), (20, 34, 60, 150), (236, 60, 300, 150)):
        d.rounded_rectangle([v * p.k for v in r], radius=30, fill=110)
    p.im.paste((132, 152, 104), (0, 0), soft.filter(ImageFilter.GaussianBlur(34)))
    p.d = art.ImageDraw.Draw(p.im)
    for y in range(26, 60, 2):
        a = p.rnd.uniform(60, 120)
        p.path([(a, y), (a + 60, y), (a + 60 + (y - 26) * 0.6, y + 6), (380, y + 6)], 0.45)
    for py, row in lay.KPADS:
        y = (py - y0) / k
        p.path([(8, y + 9.4), (400, y + 9.4)], 0.5)
        p.path([(8, y - 9.0), (400, y - 9.0)], 0.5)
        p.path([(8, y), (400, y)], 0.45)
        for px in row:
            pad(p, (px - x0) / k, y)
    for px, py in lay.KPAD_ALONE:
        pad(p, (px - x0) / k, (py - y0) / k)
    for a, n in lay.KTONGUES:  # edge contacts
        for i in range(n):
            x = (a - x0) / k + i * 2.7
            p.rect(x, 0, x + 1.5, 7, (150, 146, 128), False)
    p.word(185, 140.5, "PCB-2010", 3.4)
    p.word(188, 146.6, "KTC  A65-02207-016", 3.4)
    return p.im


def pad(p, x, y):
    """Two halves of a key's capacitor."""
    k, c = p.k, (98, 94, 84)
    for s in (-1, 1):
        o = [(-6.4, 1.0), (6.4, 1.0), (6.4, 3.4), (4.0, 5.9), (-4.0, 5.9), (-6.4, 3.4)]
        p.d.polygon([((x + a) * k, (y + s * b) * k) for a, b in o], fill=c)


def solder():
    """Copper side of the supply and keyboard boards: wide tracks and rows of joints. ESTIMATE, no photograph shows them."""
    p = Pcb(212, 105, 1.8, (74, 98, 66), (96, 122, 78), 77)
    p.traces(70, 2.6)
    p.traces(60, 1.0)
    for _ in range(330):
        x, y = p.rnd.uniform(4, 208), p.rnd.uniform(4, 101)
        p.dot(x, y, p.rnd.choice((0.8, 1.0, 1.3)), (188, 192, 186))
    return p.im


def sticker():
    """White rating label by the output header; its lines read upwards."""
    k = 14
    im = art.Image.new("RGB", (24 * k, round(14.6 * k)), (234, 232, 224))
    d = art.ImageDraw.Draw(im)
    for i in range(4):
        x = (1.4 + i * 1.5) * k
        d.line(
            [(x, 3.1 * k), (x + 0.8 * k, 1.6 * k), (x + 1.6 * k, 3.1 * k), (x + 0.8 * k, 4.6 * k), (x, 3.1 * k)],
            fill=(178, 36, 40),
            width=3,
        )
    d.text((8.4 * k, 3.1 * k), "ASTEC", font=face(MED, 3.4 * k), fill=(178, 36, 40), anchor="lm")
    for i, (s, h) in enumerate(
        (("Model AA12350", 2.5), ("OUTPUT  65W MAX", 2.1), ("+5V 5.0A   +12V 3.5A   -12V 0.25A", 1.35))
    ):
        d.text((1.4 * k, (6.6 + i * 2.7) * k), s, font=face(MED, h * k), fill=(34, 34, 36), anchor="lm")
    return im.rotate(90, expand=True)


def strobe():
    """Disc on the flywheel: two rings of bars for 60 and 50 Hz lamps."""
    n = 270
    im = art.Image.new("RGB", (n, n), (134, 140, 142))
    d = art.ImageDraw.Draw(im)
    c, k = n / 2, n / 64.0
    d.ellipse((c - 27 * k, c - 27 * k, c + 27 * k, c + 27 * k), fill=(232, 222, 184))
    for bars, r0, r1 in ((24, 18.5, 25.5), (20, 10.5, 17.0)):
        for i in range(bars):
            a = math.tau * i / bars
            u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a))
            q = [
                (c + (u[0] * r + v[0] * w) * k, c + (u[1] * r + v[1] * w) * k)
                for r, w in ((r0, -0.7), (r1, -1.0), (r1, 1.0), (r0, 0.7))
            ]
            d.polygon(q, fill=(26, 26, 28))
    d.ellipse((c - 6.5 * k, c - 6.5 * k, c + 6.5 * k, c + 6.5 * k), fill=(120, 122, 122))
    return im


def label(w, h, k, bg, ink, lines):
    im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = art.ImageDraw.Draw(im)
    for x, y, s, t in lines:
        d.text((x * k, y * k), t, font=face(MED, s * k * 1.35), fill=ink, anchor="mm")
    return im


def pictures(pics):
    pics["p_logic"], pics["p_monitor"], pics["p_psu"], pics["p_keys"], pics["p_strobe"] = (
        drive_logic(),
        monitor(),
        supply(),
        keyboard(),
        strobe(),
    )
    pics["p_solder"], pics["l_astec"] = solder(), sticker()
    dark = (40, 40, 42)
    pics["l_tandon"] = label(
        27,
        13,
        9,
        (190, 190, 184),
        dark,
        [
            (13.5, 2.6, 2.6, "Tandon"),
            (13.5, 6.4, 1.3, "MAGNETICS CORP."),
            (13.5, 8.8, 1.5, "TM 100-1A"),
            (13.5, 11.2, 1.4, "171000-002"),
        ],
    )
    pics["l_volts"] = label(
        30,
        16,
        8,
        (232, 228, 216),
        (170, 34, 30),
        [(15, 4.6, 3.4, "DANGER"), (15, 9.4, 2.2, "HIGH"), (15, 12.8, 2.2, "VOLTAGE")],
    )
    pics["l_monitor"] = label(24, 18, 8, (232, 222, 190), dark, [(12, 9, 3.4, "K10MRDO")])
    pics["l_fan"] = label(
        20,
        26,
        6,
        (222, 190, 42),
        dark,
        [(10, 8, 1.8, "115 V  50/60 Hz"), (10, 15, 1.6, "IMPEDANCE"), (10, 18.5, 1.6, "PROTECTED")],
    )
    ribbon = art.Image.new("RGB", (272, 24), (160, 164, 170))
    d = art.ImageDraw.Draw(ribbon)
    for i in range(34):
        d.rectangle((i * 8, 0, i * 8 + 1, 24), fill=(112, 116, 122))
    d.rectangle((0, 0, 7, 24), fill=(178, 48, 50))
    pics["p_ribbon"] = ribbon
