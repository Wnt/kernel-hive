"""Printed matter of the ThinkPad X200: port symbols, status lights, labels, charger label.

Wording and line breaks are read off the photos. Serial numbers, product keys, bar-code values and the
owner's stickers are left out: their places are blank or carry a meaningless bar pattern.
"""

try:
    from PIL import ImageFilter
except ImportError:  # inside Blender
    ImageFilter = None

import art
import ports

from machines import x200_keys as keys
from machines import x200_marks as mk
from machines.x200_marks import WHITE, clear

SANS, BOLD, NARROW, NBOLD, CJK = (
    "Nimbus Sans",
    "Nimbus Sans:bold",
    "Nimbus Sans Narrow",
    "Nimbus Sans Narrow:bold",
    "WenQuanYi Zen Hei",
)
BLACK = (35, 35, 38)
PRINT = (196, 198, 200)
GREEN, OFF = (24, 255, 10), (112, 114, 118)
SWATCH = {"dark": "#141416", "void": "#060607", "trayc": "#1b1c1e", "rubber": "#2c2d30", "socket": "#1a1b1d", "gold": "#b99648", "silver": "#c3c5c8", "copper": "#7d4a2c",
          "blue": "#2f6fa8", "teal": "#2f8fb0", "pink": "#b8665f", "yellow": "#b8952e", "green": "#2b7a3c", "board": "#1f7a4a", "grey": "#77797d", "plug": "#5d5f64", "spring": "#9a9a92",
          "white": "#d9d8d2", "brass": "#a98a4a", "usbw": "#c9c5b8", "cardc": "#26272a", "cordc": "#1a1a1c", "lens": "#8f9490", "sensor": "#8f6a2c"}  # fmt: skip


def bars(s, x0, y0, x1, y1, ink, seed=3):
    """A bar pattern that codes nothing."""
    import random

    r = random.Random(seed)
    x = x0
    while x < x1 - 0.5:
        w = r.choice((0.18, 0.18, 0.36, 0.54))
        s.rect(x, y0, x + w, y1, ink)
        x += w + r.choice((0.2, 0.2, 0.4))


def rows(s, x, y, step, size, lines, ink=PRINT, spec=SANS, **kw):
    for i, t in enumerate(lines):
        s.text(x, y + i * step, size, t, spec, ink, **kw)


def ce(s, x, y, h, ink):
    r = h / 2
    s.arc(x + r, y, r, 65, 295, h * 0.15, ink)
    s.arc(x + r * 2.9, y, r, 65, 295, h * 0.15, ink)
    s.line([(x + r * 2.0, y), (x + r * 3.0, y)], h * 0.14, ink)


def fc(s, x, y, h, ink):
    r = h / 2
    s.line([(x, y + r), (x, y - r), (x + h * 0.6, y - r)], h * 0.17, ink)
    s.line([(x, y), (x + h * 0.5, y)], h * 0.15, ink)
    s.arc(x + h * 0.98, y, r, 50, 310, h * 0.15, ink)
    s.arc(x + h * 1.02, y, r * 0.5, 50, 310, h * 0.13, ink)


def weee(s, x, y, h, ink, bar=True):
    k = h / 10
    s.poly(
        [
            (x - 2.6 * k, y - 2.6 * k),
            (x + 2.6 * k, y - 2.6 * k),
            (x + 1.9 * k, y + 3.4 * k),
            (x - 1.9 * k, y + 3.4 * k),
        ],
        ink,
    )
    s.poly(
        [
            (x - 1.8 * k, y - 1.9 * k),
            (x + 1.8 * k, y - 1.9 * k),
            (x + 1.3 * k, y + 2.8 * k),
            (x - 1.3 * k, y + 2.8 * k),
        ],
        BLACK,
    )
    s.line([(x - 3.1 * k, y - 3.2 * k), (x + 3.1 * k, y - 3.2 * k)], 0.8 * k, ink)
    s.line([(x - 4 * k, y - 4.4 * k), (x + 4 * k, y + 4.2 * k)], 0.75 * k, ink)
    s.line([(x + 4 * k, y - 4.4 * k), (x - 4 * k, y + 4.2 * k)], 0.75 * k, ink)
    if bar:
        s.rect(x - 3.6 * k, y + 5.4 * k, x + 3.6 * k, y + 7.4 * k, ink)


def ul(s, x, y, r, ink):
    s.oval(x, y, r, t=r * 0.16, line=ink)
    s.text(x - r * 0.42, y + r * 0.2, r * 1.15, "U", BOLD, ink, "ms")
    s.text(x + r * 0.34, y + r * 0.62, r * 1.15, "L", BOLD, ink, "ms")
    s.text(x + r * 1.1, y - r * 0.55, r * 0.7, "®", SANS, ink)


def triangle(s, x, y, h, ink, inside=None):
    s.line(
        [(x - h * 0.58, y + h / 2), (x, y - h / 2), (x + h * 0.58, y + h / 2), (x - h * 0.58, y + h / 2)], h * 0.09, ink
    )
    if inside:
        s.text(x, y + h * 0.36, h * 0.62, inside, BOLD, ink, "ms")


def tick_mark(s, x, y, h, ink):
    triangle(s, x, y, h, ink)
    s.line([(x - h * 0.2, y + h * 0.1), (x, y + h * 0.36), (x + h * 0.22, y - h * 0.02)], h * 0.1, ink)


def rating():
    s = mk.Sheet(63, 27, 18, BLACK)
    mk.lenovo(s, 2.6, 5.0, 18.6, PRINT, BLACK)
    s.text(21.4, 5.0, 1.2, "®", SANS, PRINT)
    rows(s, 2.6, 7.1, 0, 1.28, ["Registered Trademark of Lenovo"])
    s.text(2.6, 9.6, 2.0, "筆記型電腦/便携式计算机", CJK, PRINT)
    s.text(2.6, 12.0, 2.0, "Type/機型/机型: 7458", CJK, PRINT)
    s.text(25.6, 2.9, 1.75, "INPUT 20V ⎓ 3.25A/4.5A".replace("⎓", "=="), SANS, PRINT)
    s.text(25.6, 5.1, 1.8, "輸入電壓 20V == 輸入電流 3.25A/4.5A", CJK, PRINT)
    s.text(25.6, 7.3, 1.8, "输入电压 20V == 输入电流 3.25A/4.5A", CJK, PRINT)
    ul(s, 37.5, 19.2, 2.3, PRINT)
    s.text(33.7, 20.6, 1.9, "c", BOLD, PRINT)
    s.text(40.6, 20.6, 1.9, "US", BOLD, PRINT)
    s.text(37.5, 23.2, 1.5, "LISTED", BOLD, PRINT, "ms")
    rows(s, 44, 18.8, 1.7, 1.4, ["LISTED", "I.T.E."])
    ce(s, 51.4, 19.6, 4.6, PRINT)
    s.text(60.6, 23.4, 1.6, "CM-2", SANS, PRINT, "rs")
    return s.done()


def warning():
    s = mk.Sheet(35, 27, 18, BLACK)
    rows(
        s,
        1.2,
        3.3,
        1.62,
        1.42,
        ["COPYRIGHT CODE AND", "PARTS CONTAINED HEREIN", "COPYRIGHT 2008, LENOVO"],
        spec=NARROW,
        wide=1.15,
    )
    rows(s, 1.2, 9.2, 1.62, 1.5, ["Manufactured for Lenovo", "(Singapore) Pte. Ltd.", "Made in China"])
    s.text(15.6, 12.5, 1.7, "中國製造/中国制造", CJK, PRINT)
    rows(
        s,
        1.2,
        14.8,
        1.55,
        1.4,
        [
            "AUSTRALIA WARNING",
            "ONLY EQUIPMENT THAT HAS A",
            "TELECOMMUNICATIONS",
            "COMPLIANCE LABEL MAY BE",
            "CONNECTED TO THE HEADSET PORT",
        ],
        spec=NARROW,
        wide=1.12,
    )
    s.text(1.2, 23.6, 1.6, "警告: 只有具有電信合格標籤的設備方可連接", CJK, PRINT)
    s.text(1.2, 25.7, 1.6, "警告: 只有具有电信合格标签的设备方可连接", CJK, PRINT)
    return s.done()


def recycling():
    s = mk.Sheet(64, 40, 18, BLACK)
    s.text(1.6, 3.6, 1.75, "802.11a/n無線LANを内蔵している場合,屋外でのご使用は 5.15-5.35GHz", CJK, PRINT)
    s.text(1.6, 5.8, 1.75, "電波法により禁止されています。本製品は鉛蓄電池を使用していません。", CJK, PRINT)
    rows(
        s,
        1.6,
        9.6,
        3.25,
        3.05,
        [
            "This product contains Lithium Ion Battery, Lithium",
            "Battery and a lamp which contains mercury;",
            "dispose according to local, state, or federal laws.",
        ],
        spec=NARROW,
        wide=1.05,
    )
    s.text(2.6, 22.2, 2.5, "Z546", SANS, PRINT)
    tick_mark(s, 10.4, 21.2, 3.6, PRINT)
    s.text(13.0, 22.2, 2.5, "N14608", SANS, PRINT)
    rows(s, 21.8, 19.6, 1.35, 1.2, ["CANADA", "COMPLIES WITH ICES-003", "CONFORME AU NMB-003"], spec=NARROW, wide=0.9)
    fc(s, 34.0, 20.8, 3.6, PRINT)
    weee(s, 42.0, 20.4, 4.6, PRINT)
    s.rect(2.4, 26.4, 9.4, 31.4, t=0.4, line=PRINT, r=1.2)
    s.rect(3.4, 27.3, 8.4, 30.5, t=0.3, line=PRINT, r=0.8)
    s.text(5.9, 29.7, 2.0, "MET", BOLD, PRINT, "ms")
    s.rect(12.0, 26.4, 16.0, 31.0, PRINT)
    s.text(14.0, 29.5, 1.9, "BSMI", NBOLD, BLACK, "ms")
    rows(s, 17.0, 28.2, 2.0, 1.4, ["R33005", "RoHS"])
    s.oval(26.0, 28.4, 2.6, 2.0, t=0.35, line=PRINT)
    s.text(26.0, 29.3, 2.3, "PC", BOLD, PRINT, "ms")
    s.text(26.0, 32.2, 1.4, "AЯ46", SANS, PRINT, "ms")
    s.rect(46.6, 26.2, 57.4, 31.8, (16, 16, 18), r=0.8)
    for x, y in ((49.0, 27.8), (49.2, 30.4), (54.6, 28.6)):
        s.oval(x, y, 0.55, ink=(150, 152, 156))
    s.text(1.4, 38.2, 1.55, "Factory ID:KS", SANS, PRINT)
    s.text(62.4, 36.0, 1.5, "CM-2", SANS, PRINT, "rs")
    return s.done()


def typeplate():
    s = mk.Sheet(54, 15, 18, (24, 24, 26))
    s.text(9, 3.4, 2.6, "TYPE 7458", NBOLD, WHITE, wide=1.1)
    s.text(27, 3.4, 2.6, "S/N", NBOLD, WHITE, wide=1.1)
    s.text(9, 5.9, 2.3, "PRODUCT ID: 7458", NBOLD, WHITE, wide=1.1)
    s.rect(6.8, 6.7, 52, 14.4, (232, 232, 228))
    bars(s, 9.5, 7.9, 49, 13.4, (24, 24, 26), 5)
    for a, b, c, d in ((1.2, 1.2, 4.0, 4.4), (1.2, 13.8, 4.0, 10.6), (52.8, 1.2, 50.0, 4.4)):
        s.line([(a, b), (c, d)], 0.35, (150, 200, 205))
    return s.done()


def strip(w, h, seed, inset=2.0):
    s = mk.Sheet(w, h, 18, (232, 232, 228))
    bars(s, inset, h * 0.42, w - inset, h * 0.88, (24, 24, 26), seed)
    s.rect(inset, h * 0.16, w * 0.6, h * 0.24, (130, 130, 130))
    return s.done()


def charger():
    """Label of the 65 W mains adapter, 42.6 x 95 mm, head at the machine's lead; returned lying on its right side."""
    pale, k = (228, 226, 216), (34, 34, 36)
    s = mk.Sheet(42.6, 95, 18, (24, 24, 26))
    s.text(1.3, 4.6, 3.5, "AC Adapter", BOLD, PRINT, wide=1.1)
    s.text(40.6, 4.3, 2.9, "65W 20V", BOLD, PRINT, "rs")
    mk.lenovo(s, 1.4, 9.9, 20.4, PRINT, (24, 24, 26))
    for y in (6.2, 10.4, 14.5, 25.0):
        s.line([(0.8, y), (41.4, y)], 0.18, PRINT)
    rows(s, 23.0, 7.6, 1.6, 1.15, ["Registered Trademark", "of Lenovo"])
    rows(s, 1.4, 12.0, 1.8, 1.3, ["Manufactured for Lenovo", "Product of China"])
    rows(
        s,
        1.4,
        16.4,
        1.62,
        1.35,
        [
            "MODEL: LENOVO 65W",
            "INPUT: 100-240V ~ 1.7A 50-60Hz",
            "OUTPUT: 20V == 3.25A",
            "FOR USE WITH I.T.E. ONLY",
            "This device complies with",
            "part 15 of the FCC Rules.",
        ],
        spec=NARROW,
        wide=1.1,
    )
    s.oval(34.6, 17.2, 2.9, 2.0, t=0.4, line=PRINT)
    s.text(34.6, 18.0, 2.2, "PC", BOLD, PRINT, "ms")
    s.oval(40.0, 22.4, 1.25, ink=pale)
    s.text(1.4, 27.4, 1.55, "輸入: 100-240V 1.7A  中國製造", CJK, PRINT)
    s.text(1.4, 29.6, 1.55, "输出: 20V 3.25A  中国制造", CJK, PRINT)
    s.poly([(7.4, 30.6), (9.4, 32.3), (7.4, 34.0), (5.4, 32.3)], (120, 121, 123))
    triangle(s, 11.4, 32.4, 2.8, PRINT)
    s.oval(18.7, 32.4, 2.0, t=0.4, line=PRINT)
    fc(s, 22.6, 32.3, 2.2, PRINT)
    s.rect(1.0, 35.8, 7.4, 41.2, pale)  # quarter-round mark
    s.arc(6.8, 41.0, 3.7, 180, 270, 1.7, (24, 24, 26))
    for x in (11.6, 19.0):
        s.poly([(x - 3.6, 41.2), (x, 35.6), (x + 3.6, 41.2)], pale)
        s.poly([(x - 1.7, 38.6), (x + 1.7, 38.6), (x, 41.0)], (24, 24, 26))
    s.text(11.6, 40.3, 1.5, "D", BOLD, pale, "ms")
    s.text(19.0, 40.3, 1.5, "S", BOLD, pale, "ms")
    s.oval(24.2, 36.8, 2.1, t=0.5, line=PRINT)
    s.oval(30.0, 36.8, 1.8, t=0.4, line=PRINT)
    s.oval(2.9, 43.6, 2.0, t=0.5, line=PRINT)
    s.oval(7.6, 43.6, 2.0, ink=pale)
    s.arc(7.9, 43.6, 1.0, 60, 300, 0.45, (24, 24, 26))
    s.text(10.8, 45.0, 3.2, "N193", "P052", PRINT)
    ul(s, 24.0, 44.8, 3.3, PRINT)
    s.text(24.0, 49.6, 1.7, "LISTED", BOLD, PRINT, "ms")
    s.text(28.2, 46.4, 1.5, "US", BOLD, PRINT)
    s.rect(1.0, 46.2, 4.8, 49.4, (170, 171, 170))
    s.oval(12.6, 50.6, 4.0, 2.7, t=0.45, line=PRINT)
    s.text(12.6, 51.7, 2.9, "CCC", BOLD, PRINT, "ms")
    weee(s, 4.0, 52.6, 5.6, PRINT, False)
    s.rect(1.0, 57.2, 6.4, 58.8, pale)
    ce(s, 8.0, 56.8, 5.4, PRINT)
    s.rect(17.4, 51.8, 31.0, 59.6, (46, 46, 49), r=0.5)
    rows(s, 22.0, 54.0, 1.7, 1.3, ["LEVEL IV", "EFFICIENCY"], spec=NARROW)
    s.line([(1.8, 63.4), (5.0, 60.8)], 0.7, PRINT)
    s.line([(1.8, 65.0), (5.0, 62.4)], 0.7, PRINT)
    s.rect(5.8, 60.0, 17.2, 64.8, pale)
    s.text(11.5, 62.7, 2.4, "SAFETY", "P052", k, "ms")
    triangle(s, 21.4, 62.4, 3.4, (120, 121, 123))
    s.text(27.4, 64.6, 5.2, "GS", BOLD, pale, "ms", wide=1.1)
    s.text(27.8, 67.6, 1.9, "VDE", BOLD, PRINT, "ms")
    small = [
        "CAUTION: FOR INDOOR USE ONLY.",
        "RISK OF ELECTRIC SHOCK.",
        "DO NOT OPEN THE CASE.",
        "ATTENTION: POUR USAGE",
        "INTERIEUR SEULEMENT.",
    ]
    rows(s, 1.0, 67.4, 1.9, 1.35, small, spec=NARROW, wide=1.1)
    s.rect(8.4, 77.8, 20.8, 82.0, pale)  # date strip, left blank on purpose
    s.text(1.0, 80.6, 1.5, "DATE:", NARROW, PRINT)
    s.oval(26.0, 78.4, 3.4, t=0.9, line=pale)
    s.oval(26.0, 78.4, 1.7, ink=(130, 131, 132))
    s.rect(31.4, 24.6, 41.4, 84, pale)  # bar strip down the right-hand side
    tape = mk.Sheet(54, 6, 18, pale)
    bars(tape, 0.5, 0, 53.5, 6, (24, 24, 26), 9)
    tape = tape.im.rotate(-90, expand=True)  # drawn lying, stood up along the side
    s.im.paste(tape, (round(32.2 * s.k), round(29 * s.k)))
    s.poly([(0.4, 83.2), (41.4, 83.2), (41.4, 91.8), (39.4, 94.0), (0.4, 94.0)], pale)
    s.line([(2.0, 91.4), (5.6, 85.6), (9.2, 91.4), (2.0, 91.4)], 0.45, k)
    s.line([(6.0, 87.2), (5.0, 89.0), (6.1, 88.8), (5.3, 90.6)], 0.45, k)
    for x in (17.6, 28.2):
        s.oval(x, 88.6, 3.3, t=0.45, line=k)
    for q in (-1, 1):
        s.line([(17.6 - 2.1, 88.6 - q * 2.1), (17.6 + 2.1, 88.6 + q * 2.1)], 0.5, k)
        s.line([(28.2 + q * 1.4, 86.9), (28.2 + q * 1.4, 90.3)], 0.5, k)
    s.line([(26.8, 88.6), (29.6, 88.6)], 0.5, k)
    return s.done().rotate(-90, expand=True)


def badge():
    """ThinkPad in pale metal letters on their dark carrier, 28.4 x 11.6 mm."""
    s = mk.Sheet(28.4, 11.6, 32, (27, 27, 30))
    mk.thinkpad(s, 1.2, 1.65, 26, (198, 202, 200), (214, 26, 34), bg=(27, 27, 30))
    return s.done()


def badge_clear():
    """The same letters without the carrier, in a thin dark outline."""
    s = clear(28.4, 11.6, 32, (198, 202, 200))
    mk.thinkpad(s, 1.2, 1.65, 26, (198, 202, 200), (214, 26, 34))
    im = s.done()
    halo = im.getchannel("A").filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(1.5))
    base = art.Image.new("RGBA", im.size, (18, 18, 20, 0))
    base.putalpha(halo)
    return art.Image.alpha_composite(base, im)


def grid(w, h, draw, k=30, ink=WHITE):
    s = clear(w, h, k, ink)
    draw(s)
    return s.done()


def bold(pic, on):
    """Lit symbols glow a little over their edges: the photos show them fuller than the unlit ones."""
    return pic.filter(ImageFilter.MaxFilter(5)) if on else pic


def lights(lit):
    """The ten symbols over the hinge; lit as with the charger plugged in and the radio on."""
    s = clear(52, 6.5, 30, GREEN if lit else OFF)
    y = 3.25
    for x, f, on in ((113, mk.antenna, 1), (118.2, mk.bluetooth, 0), (123.4, mk.mast, 0), (140.2, mk.disk, 0), (145.2, mk.power, 1), (149.8, mk.battery, 1),
                     (154.6, mk.mains, 1), (159.4, mk.moon, 0)):  # fmt: skip
        if on == lit:
            f(s, x - 110, y, 2.75, GREEN if on else OFF)
    for x, t in () if lit else ((130.6, "1"), (135.4, "A")):
        mk.padlock(s, x - 110, y, 2.6, OFF, t)
    return bold(s.done(), lit)


def lidlights(lit):
    s = clear(25.4, 7.4, 30, GREEN if lit else OFF)
    if not lit:
        s.rect(0.2, 0.2, 25.2, 7.2, t=0.35, line=(92, 94, 98), r=3.5)
    for x, f, c in ((9.6, mk.battery, GREEN), (15.4, mk.mains, GREEN), (21.0, mk.moon, OFF)):
        if (c == GREEN) == bool(lit):
            f(s, x, 3.7, 3.0, c)
    return bold(s.done(), lit)


def under_icons(s, x, y, what, way):
    """Screw symbols: a triangle pointing at the screw, then outlines of what it holds."""
    s.poly([(x, y), (x + way * 1.5, y - 1.0), (x + way * 1.5, y + 1.0)], PRINT)
    x += way * 2.6
    for w in what:
        a, b = sorted((x, x + way * 3.6))
        s.rect(a, y - 1.35, b, y + 1.35, t=0.35, line=PRINT)
        if w == "k":
            s.line([(a + 0.8, y - 0.3), (b - 0.8, y - 0.3)], 0.35, PRINT)
            s.line([(a + 1.2, y + 0.5), (b - 1.2, y + 0.5)], 0.35, PRINT)
        x += way * 4.8


def drop(s):
    s.rect(0.3, 0.3, 4.7, 3.0, t=0.35, line=PRINT)
    s.line([(1.1, 1.4), (3.9, 1.4)], 0.35, PRINT)
    s.poly([(2.5, 3.8), (3.4, 5.6), (1.6, 5.6)], PRINT)
    s.oval(2.5, 5.9, 0.95, ink=PRINT)


def artwork(a):
    out = {}
    at, dt = art.Atlas(3072, 2048, bg=(35, 35, 38, 255), pad=6), art.Atlas(2816, 1408, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    for n, f in (
        ("charger", charger),
        ("recycling", recycling),
        ("rating", rating),
        ("warning", warning),
        ("typeplate", typeplate),
        ("badge", badge),
    ):  # tallest first
        put(n, f())
    put("strip1", strip(30, 5, 11))
    put("strip2", strip(37, 6.4, 12))
    put("batbar", strip(42, 7, 21))
    holes = [((i - 2) * 2.29 + dx, z, 0.62) for z, dx in ((1.98, 0.0), (0, 0.6), (-1.98, 0.0)) for i in range(5)]
    put("vgaface", ports.face_art(16.6, 8.2, [(x, z, r) for x, z, r in holes], bg=(150, 156, 170)))
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/x200_plates.png")

    g = [("lights", lights(0)), ("lidlights", lidlights(0))]
    # the lit symbols are prints of their own, cut close, so that they cover none of the others
    for n, x0, x1, y0, y1, pic in (
        ("lit_radio", 0.8, 5.4, 1.0, 5.5, lights(1)),
        ("lit_power", 32.8, 47.2, 1.0, 5.5, lights(1)),
        ("lit_lid", 7.4, 17.6, 1.5, 5.9, lidlights(1)),
    ):
        g.append((n, pic.crop(tuple(round(q * 30) for q in (x0, y0, x1, y1)))))
    g.append(("lenovo_strip", grid(21, 4.4, lambda s: mk.lenovo(s, 0.5, 4.0, 20))))
    g.append(
        (
            "lenovo_lid",
            grid(
                42.4,
                8.6,
                lambda s: (
                    mk.lenovo(s, 1.35, 7.95, 40, (92, 92, 94)),
                    mk.lenovo(s, 1.2, 7.8, 40, (15, 15, 16), (15, 15, 16, 0)),
                ),
                24,
                (15, 15, 16),
            ),
        )
    )
    g.append(("lenovo_bat", grid(24, 5, lambda s: mk.lenovo(s, 0.5, 4.5, 22, PRINT))))
    g.append(("badgeclear", badge_clear()))
    g.append(("x200", grid(13, 5, lambda s: s.text(6.5, 4.5, 5.6, "X200", NARROW, WHITE, "ms"))))

    def ultra(s):
        for o, c in ((0.2, (120, 122, 126)), (0.0, (11, 11, 12))):
            mk.waves(s, 2.6 + o, 2.1 + o, 5.4, c)
            s.text(6.6 + o, 3.5 + o, 3.9, "UltraConnect", NBOLD, c, wide=0.84)

    g.append(("ultra", grid(24, 4.4, ultra, 30, (16, 16, 18))))
    for n, w, h, f, q in (("usb", 6.4, 3.6, mk.usb, 5.4), ("monitor", 4.8, 3.4, mk.screen, 4.0), ("net", 4.6, 4.4, mk.network, 4.0), ("card", 3.4, 4.2, mk.smartcard, 3.8),
                          ("phones", 4.4, 4.6, mk.headphones, 4.2), ("mic", 4.4, 4.4, mk.microphone, 3.8), ("modem", 5.0, 5.0, mk.modem, 4.4), ("lock", 3.8, 4.4, mk.lock, 3.6),
                          ("polarity", 10, 3.2, mk.polarity, 9), ("wave", 6.4, 3.6, mk.waves, 5.4), ("laptop", 4.6, 3.6, mk.laptop, 3.8)):  # fmt: skip
        g.append((n, grid(w, h, lambda s, f=f, w=w, h=h, q=q: f(s, w / 2, h / 2, q, PRINT), 34, PRINT)))
    g.append(("v20", grid(7, 3, lambda s: s.text(3.5, 2.5, 3.0, "20V", BOLD, PRINT, "ms"), 30, PRINT)))
    for n, what, way in (("i_s", "s", 1), ("i_sk", "sk", 1), ("i_sl", "s", -1), ("i_skl", "sk", -1)):
        w = 2.8 + 4.8 * len(what)
        g.append(
            (
                n,
                grid(
                    w,
                    3,
                    lambda s, w=w, what=what, way=way: under_icons(s, 0.1 if way > 0 else w - 0.1, 1.5, what, way),
                    26,
                    PRINT,
                ),
            )
        )
    g.append(
        (
            "dockmark",
            grid(
                6,
                5,
                lambda s: (
                    s.line([(1.4, 4.0), (4.6, 0.8)], 0.4, PRINT),
                    s.line([(0.6, 4.2), (4.6, 4.2)], 0.4, PRINT),
                    s.poly([(1.0, 4.3), (1.4, 2.8), (2.6, 4.0)], PRINT),
                ),
                26,
                PRINT,
            ),
        )
    )
    g.append(("drop", grid(5, 7, drop, 26, PRINT)))

    def tx(s):
        rows(
            s,
            7.4,
            2.4,
            1.95,
            1.8,
            [
                "TX FCC ID or IC Certification",
                "number for an installed WWAN",
                "transmitter card located under",
                "customer removable Keyboard",
            ],
            spec=NARROW,
            wide=1.1,
        )
        s.poly([(5.6, 4.6), (3.4, 5.4), (5.6, 6.6)], PRINT)
        s.line([(1.0, 2.2), (1.0, 13)], 0.35, PRINT)
        s.line([(1.0, 8.0), (6.0, 8.0)], 0.35, PRINT)

    g.append(("tx", grid(31, 14, tx, 22, PRINT)))

    def hold(s, locked):
        mk.lock(s, 2, 2.2, 3.4, PRINT)
        if not locked:
            s.rect(2.45, 0.2, 4, 1.35, (*PRINT, 0))

    g.append(("locked", grid(4, 4.4, lambda s: hold(s, True), 30, PRINT)))
    g.append(("open", grid(4, 4.4, lambda s: hold(s, False), 30, PRINT)))

    def cross(s):
        for p in ([(0.7, 2.5), (4.3, 2.5)], [(2.5, 0.7), (2.5, 4.3)]):
            s.line(p, 0.95, (12, 12, 13))

    g.append(("cross", grid(5, 5, cross, 16, (12, 12, 13))))

    def battery_text(s):
        rows(s, 0.5, 2.4, 2.1, 1.9, ["ThinkPad Battery 47+  6-cell Li-ion", "DC 10.8V / 11.1V"], PRINT)
        s.text(0.5, 6.8, 1.9, "鋰離子電池組 / 锂离子电池组", CJK, PRINT)

    g.append(("battext", grid(38, 8, battery_text, 22, PRINT)))

    def rays(s):
        s.poly([(0.6, 0.2), (11.4, 0.2), (10.2, 2.4), (1.8, 2.4)], (214, 214, 208))
        for i in range(7):
            s.line([(6 + (i - 3) * 1.1, 0.3), (6 + (i - 3) * 1.45, 1.4)], 0.22, (90, 90, 88))

    g.append(("rays", grid(12, 2.6, rays, 30, (214, 214, 208))))
    for n, pic in sorted(g, key=lambda q: -q[1].height):
        put(n, pic, dt)
    dt.im.save(f"{a}/x200_decals.png")

    kt = art.Atlas(keys.PX * 289 + 16, keys.PX * 153 + 16, bg=(33, 34, 37, 255), pad=8)
    put("keys", keys.picture(), kt)
    kt.im.convert("RGB").save(f"{a}/x200_keys.png")
    return out
