"""Artwork of the Apple Workgroup Server 95 itself: badge, moulded marks, rating label, socket faces. Drawn, not photographed."""

import math
import random

import art
import ports
from apple_art import rainbow
from machines.g3aio_art import garamond
from machines.quadra800_art import aaui
from machines.quadra800_marks import SERIF, Label, din_face, icon, pressed, vivid, words

BADGE = (62, 60, 58)
SQUEEZE = 0.785  # "Macintosh" on the Quadra 950's badge: 32 mm wide with 6.4 mm capitals

SWATCH = {"black": "#19191b", "void": "#060606", "gold": "#b8a06a", "gap": "#3a3833", "white": "#e2e0d9", "red": "#8d2126", "cable": "#b3b2ac", "cord": "#a9a8a3", "ledoff": "#3c4030",
          "foot": "#a8a59d", "button": "#cfccc3", "wheel": "#d5d2c8", "ball": "#6d6e70", "pad": "#d3cfbe", "mains": "#1b1b1c", "iec": "#cbc8be", "pad2": "#77746c", "keyhead": "#8d8a80"}  # fmt: skip


def word(s, cap, k=20, squeeze=SQUEEZE):
    """One line of the badge in a picture 10 mm high, the baseline 7.5 mm from its top."""
    ss = 3
    f = garamond(cap / 0.65 * k * ss, 450)
    x0, _y0, x1, _y1 = f.getbbox(s, anchor="ls")
    im = art.Image.new("L", (x1 - x0, round(10 * k * ss)), 0)
    art.ImageDraw.Draw(im).text((-x0, round(7.5 * k * ss)), s, font=f, fill=255, anchor="ls")
    a = im.resize((round(im.width * squeeze / ss), round(10 * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", a.size, (*BADGE, 0))
    out.putalpha(a)
    return out


def small(kind, s, w, k=22):
    """The moulded marks that quadra800_marks lacks: picture s + 1.2 mm square."""

    def draw(d, q):
        def pt(x, y):
            return ((0.6 + x * s) * q, (0.6 + y * s) * q)

        def line(pts):
            d.line([pt(*p) for p in pts], fill=255, width=max(1, round(w * q)), joint="curve")

        def ring(cx, cy, r, a=0, b=360):
            line(
                [
                    (
                        cx + r * math.cos(math.radians(a + (b - a) * i / 36)),
                        cy + r * math.sin(math.radians(a + (b - a) * i / 36)),
                    )
                    for i in range(37)
                ]
            )

        if kind == "off":
            ring(0.5, 0.5, 0.42)
        elif kind == "on":
            line([(0.5, 0.05), (0.5, 0.95)])
        elif kind == "lock":
            d.rectangle((*pt(0.16, 0.46), *pt(0.84, 0.98)), fill=255)
            ring(0.5, 0.44, 0.25, 180, 360)
        elif kind == "nmi":
            ring(0.5, 0.5, 0.44)
            line([(0.1, 0.38), (0.3, 0.46), (0.5, 0.68), (0.7, 0.46), (0.9, 0.38)])
        elif kind == "reset":
            line([(0.88, 0.08), (0.08, 0.5), (0.88, 0.92), (0.88, 0.08)])
        elif kind == "linein":
            ring(0.56, 0.5, 0.4, -140, 140)
            line([(0.0, 0.5), (0.56, 0.5)])
            line([(0.36, 0.3), (0.56, 0.5), (0.36, 0.7)])

    return pressed(draw, s + 1.2, s + 1.2, k)


def mains():
    return pressed(lambda d, q: words(d, q, 15, 3.6, "100-240V~3A", 2.4, w=26), 30, 5, 18, 0.1)


def rating():
    """42.4 x 69 mm, laid out as the Quadra 950's label. The model number of the server is not proven, so none is given."""
    a = Label(42.4, 69, 11, (214, 213, 209), (62, 63, 68))
    a.apple(2.6, 2.4, 4.6)
    a.lines(8.4, 5.4, 3.4, 2.1, (("Apple Workgroup", 24.6), ("Server 95", 14)), SERIF)
    a.lines(8.4, 13.4, 2.5, 1.35, (("Apple Computer, Inc.", 17), ("Cupertino, California", 16.4)), SERIF)
    a.text(8.4, 20.4, "Assembled in U.S.A.", 1.35, 16)
    for x, y, r, s, h in ((10.4, 25.2, 2.4, "UL", 1.9), (10.4, 32.0, 2.2, "SA", 1.8)):
        a.round_mark(x, y, r, s, h)
    a.lines(14.6, 24.2, 1.9, 1.1, (("Listed", 4.4), ("Info. Tech. Equip.", 11)))
    a.lines(29.4, 23.4, 1.9, 1.1, (("100-240V~", 8), ("50-60Hz", 6), ("10A", 3)))
    a.text(26, 32.6, "ERG", 1.8, 5.4, "Nimbus Sans:bold")
    a.d.ellipse([v * a.k for v in (33, 28.8, 38.4, 34.2)], outline=a.ink, width=round(0.5 * a.k))
    a.text(34, 32.6, "GS", 2.2, 3.4, "Nimbus Sans:bold")
    rows = ("This device complies with Part 15 of the", "FCC Rules. Operation is subject to the", "following two conditions: (1) this device", "may not cause harmful interference,", "and (2) this device must accept any",
            "interference received, including", "interference that may cause undesired", "operation.")  # fmt: skip
    a.lines(8.4, 40.6, 2.05, 1.15, [(r, len(r) * 0.735) for r in rows])
    rows = (
        "\u00a91993 Apple Computer, Inc. Apple and the",
        "Apple logo are trademarks of Apple Computer,",
        "Inc., registered in the U.S.A. and other",
        "countries.",
    )
    a.lines(8.4, 59.6, 1.95, 1.05, [(r, len(r) * 0.67) for r in rows])
    return a.done()


def bars():
    """The upright label of the slot block, 17.6 x 46 mm: bars that hold no number."""
    a = Label(46, 17.6, 10, (196, 186, 162), (52, 48, 44))
    dice, x = random.Random(95), 8.6
    while x < 34.5:
        w = dice.choice((0.28, 0.28, 0.62))
        a.d.rectangle([v * a.k for v in (x, 4.2, x + w, 10.6)], fill=a.ink)
        x += w + dice.choice((0.28, 0.28, 0.6))
    return a.done().rotate(90, expand=True)


def speaker(k=4):
    """What the louvres show: the round speaker behind the hole of the housing, 164 x 112 mm."""
    n = (164 * k * 2, 112 * k * 2)
    im = art.Image.new("RGB", n, (30, 29, 27))
    d = art.ImageDraw.Draw(im)
    cx, cy = (18 + 67 - 85 + 82) * k * 2, (112 - (108 - 17)) * k * 2
    for r, c in (
        (60, (12, 12, 12)),
        (55, (52, 52, 50)),
        (51, (20, 20, 20)),
        (44, (34, 34, 35)),
        (18, (22, 22, 23)),
        (15, (46, 46, 47)),
    ):
        q = r * k * 2
        d.ellipse((cx - q, cy - q, cx + q, cy + q), fill=c)
    return im.resize((n[0] // 2, n[1] // 2), art.Image.LANCZOS).convert("RGBA")


def psuback(k=5):
    """Dim bright sheet and leads of the power supply behind its grille, 103.4 x 113.4 mm."""
    n = (round(103.4 * k), round(113.4 * k))
    im = art.Image.new("RGB", n, (16, 16, 17))
    d = art.ImageDraw.Draw(im)
    for x0, x1, c in (
        (0, 5, (96, 96, 94)),
        (30, 36, (120, 121, 119)),
        (62, 66, (104, 105, 103)),
        (98, 104, (90, 90, 88)),
    ):
        d.rectangle((x0 * k, 0, x1 * k, n[1]), fill=c)
    dice = random.Random(4)
    for i, c in enumerate(((120, 36, 34), (40, 58, 110), (142, 120, 50), (122, 40, 36), (60, 60, 62), (150, 88, 40))):
        x = 8 + i * 3.4
        d.line([((x + dice.uniform(-2, 2)) * k, y * k) for y in range(0, 60, 12)], fill=c, width=round(1.5 * k))
    d.rectangle((0, 84 * k, n[0], 87 * k), fill=(104, 105, 103))
    return im.convert("RGBA")


def prints(put):
    put("apple", vivid(rainbow(320)))
    put("word1", word("Workgroup Server", 6.4))
    put("word2", word("95", 5.6))
    for n, s, w in (("off", 4.2, 0.4), ("on", 4.2, 0.4), ("lock", 4.0, 0.4), ("nmi", 6.6, 0.42), ("reset", 6.2, 0.42)):
        put("w_" + n, small(n, s, w))
    put("q_linein", small("linein", 5, 0.4, 18))
    for n in ("video", "ether", "scsi", "modem", "printer", "adb", "mic", "speaker"):
        put("q_" + n, icon(n, 6.0, 0.45))
    put("q_wave", icon("wave", 7, 0.5))
    put("q_chain", icon("chain", 6, 0.42))
    put("w_mains", mains())
    put("rating", rating())
    put("serial", bars())
    put("speaker", speaker())
    put("psuback", psuback())
    put("din8", din_face(8))
    put("din4", din_face(4))
    put("db25", ports.face_art(39.3, 8.7, ports.rows(25)).convert("RGBA"))
    put("db15", ports.face_art(25.6, 8.7, ports.rows(15)).convert("RGBA"))
    put("aaui", aaui())
