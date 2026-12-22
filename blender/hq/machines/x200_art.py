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

SANS, BOLD, NARROW, NBOLD, CJK = "Nimbus Sans", "Nimbus Sans:bold", "Nimbus Sans Narrow", "Nimbus Sans Narrow:bold", "WenQuanYi Zen Hei"
BLACK = (35, 35, 38)
PRINT = (196, 198, 200)
GREEN, OFF = (96, 255, 62), (112, 114, 118)
SWATCH = {"dark": "#141416", "void": "#060607", "trayc": "#1b1c1e", "rubber": "#2c2d30", "socket": "#1a1b1d", "gold": "#b99648", "silver": "#c3c5c8", "copper": "#7d4a2c",
          "blue": "#2f6fa8", "teal": "#2f8fb0", "pink": "#b8665f", "yellow": "#b8952e", "green": "#2b7a3c", "board": "#1f7a4a", "grey": "#77797d", "plug": "#5d5f64", "spring": "#9a9a92",
          "white": "#d9d8d2", "brass": "#a98a4a", "usbw": "#c9c5b8", "cardc": "#26272a", "cordc": "#1a1a1c", "lens": "#8f9490"}  # fmt: skip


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
    s.poly([(x - 2.6 * k, y - 2.6 * k), (x + 2.6 * k, y - 2.6 * k), (x + 1.9 * k, y + 3.4 * k), (x - 1.9 * k, y + 3.4 * k)], ink)
    s.poly([(x - 1.8 * k, y - 1.9 * k), (x + 1.8 * k, y - 1.9 * k), (x + 1.3 * k, y + 2.8 * k), (x - 1.3 * k, y + 2.8 * k)], BLACK)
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
    s.line([(x - h * 0.58, y + h / 2), (x, y - h / 2), (x + h * 0.58, y + h / 2), (x - h * 0.58, y + h / 2)], h * 0.09, ink)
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
    s.text(60, 1.8, 1.3, "NEW P/N", SANS, PRINT, "rs")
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
    s.text(33.6, 1.8, 1.3, "NEW P/N", SANS, PRINT, "rs")
    rows(s, 1.2, 3.3, 1.62, 1.42, ["COPYRIGHT CODE AND", "PARTS CONTAINED HEREIN", "COPYRIGHT 2008, LENOVO"], spec=NARROW, wide=1.15)
    rows(s, 1.2, 9.2, 1.62, 1.5, ["Manufactured for Lenovo", "(Singapore) Pte. Ltd.", "Made in China"])
    s.text(15.6, 12.5, 1.7, "中國製造/中国制造", CJK, PRINT)
    rows(s, 1.2, 14.8, 1.55, 1.4, ["AUSTRALIA WARNING", "ONLY EQUIPMENT THAT HAS A", "TELECOMMUNICATIONS", "COMPLIANCE LABEL MAY BE", "CONNECTED TO THE HEADSET PORT"], spec=NARROW, wide=1.12)
    s.text(1.2, 23.6, 1.6, "警告: 只有具有電信合格標籤的設備方可連接", CJK, PRINT)
    s.text(1.2, 25.7, 1.6, "警告: 只有具有电信合格标签的设备方可连接", CJK, PRINT)
    return s.done()


def recycling():
    s = mk.Sheet(64, 40, 18, BLACK)
    s.text(1.6, 3.6, 1.75, "802.11a/n無線LANを内蔵している場合,屋外でのご使用は 5.15-5.35GHz", CJK, PRINT)
    s.text(1.6, 5.8, 1.75, "電波法により禁止されています。本製品は鉛蓄電池を使用していません。", CJK, PRINT)
    rows(s, 1.6, 9.6, 3.25, 3.05, ["This product contains Lithium Ion Battery, Lithium", "Battery and a lamp which contains mercury;", "dispose according to local, state, or federal laws."], spec=NARROW, wide=1.05)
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
    """Label of the 65 W mains adapter, 88 x 40 mm; the two white strips belong to it."""
    s = mk.Sheet(88, 40, 18, (24, 24, 26))
    s.text(13.4, 5.6, 4.4, "AC Adapter", BOLD, PRINT)
    s.text(43.5, 5.6, 4.0, "65W 20V", BOLD, PRINT)
    mk.lenovo(s, 13.4, 11.6, 24, PRINT, (24, 24, 26))
    s.text(38.6, 11.4, 1.6, "®", SANS, PRINT)
    rows(s, 48, 8.6, 1.75, 1.5, ["MODEL: LENOVO 65W", "INPUT: 100-240V ~ 1.7A 50-60Hz", "OUTPUT: 20V == 3.25A", "MADE IN CHINA"], spec=SANS)
    s.text(48, 15.7, 1.55, "輸入: 100-240V 1.7A 輸出: 20V 3.25A 中國製造", CJK, PRINT)
    s.text(48, 17.6, 1.55, "输入: 100-240V 1.7A 输出: 20V 3.25A 中国制造", CJK, PRINT)
    rows(s, 13.4, 14.3, 1.55, 1.3, ["FOR USE WITH I.T.E. ONLY", "This device complies with part 15 of the FCC Rules."], spec=NARROW)
    triangle(s, 15.6, 20.0, 3.8, PRINT, "D")
    triangle(s, 20.4, 20.0, 3.8, PRINT, "S")
    triangle(s, 25.2, 20.0, 3.8, PRINT)
    triangle(s, 18.0, 24.6, 3.8, PRINT, "F")
    ce(s, 28.6, 22.4, 5.2, PRINT)
    weee(s, 41.0, 21.6, 6.0, PRINT, False)
    ul(s, 48.6, 22.6, 2.2, PRINT)
    s.text(53.0, 23.4, 2.0, "US LISTED", BOLD, PRINT)
    s.rect(63.6, 19.4, 70.0, 25.6, t=0.4, line=PRINT, r=1.0)
    s.text(66.8, 23.6, 2.6, "GS", BOLD, PRINT, "ms")
    fc(s, 72.6, 22.5, 4.4, PRINT)
    s.oval(82.4, 22.4, 2.5, t=0.35, line=PRINT)
    s.text(82.4, 23.4, 2.6, "PC", BOLD, PRINT, "ms")
    s.rect(12.6, 28.4, 82.0, 38.8, (228, 226, 216), r=0.4)
    bars(s, 15, 29.8, 79, 35.6, (24, 24, 26), 9)
    s.rect(1.0, 1.2, 9.6, 38.8, (228, 226, 216), r=0.4)
    k = (34, 34, 36)
    s.text(5.3, 36.0, 1.5, "20V", BOLD, k, "ms")
    for y, f in ((7.4, "b"), (18.4, "x"), (29.4, "h")):
        if f == "b":
            s.line([(1.9, y + 2.8), (5.3, y - 3.2), (8.7, y + 2.8), (1.9, y + 2.8)], 0.45, k)
            s.line([(5.7, y - 1.3), (4.7, y + 0.8), (5.8, y + 0.5), (5.0, y + 2.3)], 0.45, k)
        else:
            s.oval(5.3, y, 3.4, t=0.45, line=k)
            if f == "x":
                for q in (-1, 1):
                    s.line([(5.3 - 2.0, y - q * 2.0), (5.3 + 2.0, y + q * 2.0)], 0.5, k)
            else:
                s.line([(3.9, y - 1.8), (3.9, y + 1.8)], 0.5, k)
                s.line([(6.7, y - 1.8), (6.7, y + 1.8)], 0.5, k)
                s.line([(3.9, y), (6.7, y)], 0.5, k)
    return s.done()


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


def lights():
    """The ten symbols over the hinge; lit as with the charger plugged in and the radio on."""
    s = clear(52, 6.5, 30, (*OFF,))
    y = 3.25
    for x, f, on in ((113, mk.antenna, 1), (118.2, mk.bluetooth, 0), (123.4, mk.mast, 0), (140.2, mk.disk, 0), (145.2, mk.power, 1), (149.8, mk.battery, 1),
                     (154.6, mk.mains, 1), (159.4, mk.moon, 0)):  # fmt: skip
        f(s, x - 110, y, 2.75, GREEN if on else OFF)
    for x, t in ((130.6, "1"), (135.4, "A")):
        mk.padlock(s, x - 110, y, 2.6, OFF, t)
    return s.done()


def lidlights():
    s = clear(25.4, 7.4, 30, GREEN)
    s.rect(0.2, 0.2, 25.2, 7.2, t=0.35, line=(92, 94, 98), r=3.5)
    for x, f, c in ((9.6, mk.battery, GREEN), (15.4, mk.mains, GREEN), (21.0, mk.moon, OFF)):
        f(s, x, 3.7, 3.0, c)
    return s.done()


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

    for n, f in (("charger", charger), ("rating", rating), ("recycling", recycling), ("typeplate", typeplate), ("warning", warning), ("badge", badge)):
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

    g = [("lights", lights()), ("lidlights", lidlights())]
    g.append(("lenovo_strip", grid(21, 4.4, lambda s: mk.lenovo(s, 0.5, 4.0, 20))))
    g.append(("lenovo_lid", grid(42.4, 8.6, lambda s: (mk.lenovo(s, 1.35, 7.95, 40, (92, 92, 94)), mk.lenovo(s, 1.2, 7.8, 40, (15, 15, 16), (15, 15, 16, 0))), 24, (15, 15, 16))))
    g.append(("lenovo_bat", grid(24, 5, lambda s: mk.lenovo(s, 0.5, 4.5, 22, PRINT))))
    g.append(("badgeclear", badge_clear()))
    g.append(("x200", grid(13, 5, lambda s: s.text(6.5, 4.5, 5.6, "X200", NARROW, WHITE, "ms"))))

    def ultra(s):
        for o, c in ((0.14, (112, 114, 118)), (0.0, (16, 16, 18))):
            mk.waves(s, 2.6 + o, 2.1 + o, 5.4, c)
            s.text(6.6 + o, 3.5 + o, 3.9, "UltraConnect", NBOLD, c, wide=0.8)

    g.append(("ultra", grid(24, 4.4, ultra, 30, (16, 16, 18))))
    for n, w, h, f, q in (("usb", 6.4, 3.6, mk.usb, 5.4), ("monitor", 4.8, 3.4, mk.screen, 4.0), ("net", 4.6, 4.4, mk.network, 4.0), ("card", 3.4, 4.2, mk.smartcard, 3.8),
                          ("phones", 4.4, 4.6, mk.headphones, 4.2), ("mic", 4.4, 4.4, mk.microphone, 3.8), ("modem", 5.0, 5.0, mk.modem, 4.4), ("lock", 3.8, 4.4, mk.lock, 3.6),
                          ("polarity", 10, 3.2, mk.polarity, 9), ("wave", 6.4, 3.6, mk.waves, 5.4), ("laptop", 4.6, 3.6, mk.laptop, 3.8)):  # fmt: skip
        g.append((n, grid(w, h, lambda s, f=f, w=w, h=h, q=q: f(s, w / 2, h / 2, q, PRINT), 34, PRINT)))
    g.append(("v20", grid(7, 3, lambda s: s.text(3.5, 2.5, 3.0, "20V", BOLD, PRINT, "ms"), 30, PRINT)))
    for n, what, way in (("i_s", "s", 1), ("i_sk", "sk", 1), ("i_sl", "s", -1), ("i_skl", "sk", -1)):
        w = 2.8 + 4.8 * len(what)
        g.append((n, grid(w, 3, lambda s, w=w, what=what, way=way: under_icons(s, 0.1 if way > 0 else w - 0.1, 1.5, what, way), 26, PRINT)))
    g.append(("dockmark", grid(6, 5, lambda s: (s.line([(1.4, 4.0), (4.6, 0.8)], 0.4, PRINT), s.line([(0.6, 4.2), (4.6, 4.2)], 0.4, PRINT), s.poly([(1.0, 4.3), (1.4, 2.8), (2.6, 4.0)], PRINT)), 26, PRINT)))
    g.append(("drop", grid(5, 7, drop, 26, PRINT)))

    def tx(s):
        rows(s, 7.4, 2.4, 1.95, 1.8, ["TX FCC ID or IC Certification", "number for an installed WWAN", "transmitter card located under", "customer removable Keyboard"], spec=NARROW, wide=1.1)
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
