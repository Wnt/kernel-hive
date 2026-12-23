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
    "WenQuanYi Zen Hei,Hiragino Sans GB",  # the second name is what a Mac has
)
BLACK = (35, 35, 38)
PRINT = (196, 198, 200)
GREEN, OFF = (24, 255, 10), (112, 114, 118)
SWATCH = {"dark": "#141416", "void": "#060607", "trayc": "#1b1c1e", "rubber": "#2c2d30", "socket": "#1a1b1d", "gold": "#b99648", "silver": "#c3c5c8", "copper": "#7d4a2c",
          "blue": "#2f6fa8", "teal": "#2f8fb0", "pink": "#b8665f", "yellow": "#b8952e", "green": "#2b7a3c", "board": "#1f7a4a", "grey": "#77797d", "plug": "#5d5f64", "spring": "#9a9a92",
          "white": "#d9d8d2", "brass": "#a98a4a", "usbw": "#c9c5b8", "cardc": "#26272a", "cordc": "#1a1a1c", "lens": "#8f9490", "sensor": "#5c2c12"}  # fmt: skip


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


CHARGER = (38.5, 89.5)  # label of the mains adapter


def charger():
    """Label of the 65 W mains adapter 42T5283, head at the machine's lead; returned lying on its right side.

    Its serial number and date are left out, and so are the Korean lines, whose letters the fonts at hand lack."""
    pale, k = (228, 226, 216), (34, 34, 36)
    w, h = CHARGER
    s = mk.Sheet(w, h, 18, (24, 24, 26))

    def t(x, y, cap, text, spec=BOLD, ink=PRINT, *q, **kw):
        s.text(x, y, cap / 0.72, text, spec, ink, *q, **kw)

    t(0.6, 4.1, 2.7, "AC Adapter")
    t(37.7, 4.1, 2.1, "65W 20V", SANS, PRINT, "rs")
    t(37.7, 6.2, 1.05, "(电源适配器/交換式電源供應器)", CJK, PRINT, "rs")
    for y in (6.8, 10.9, 15.2, 25.6):
        s.line([(0.4, y), (38.1, y)], 0.18, PRINT)
    mk.lenovo(s, 0.8, 10.2, 18.6, PRINT, (24, 24, 26))
    s.text(19.6, 10.3, 1.6, "®", SANS, PRINT)
    rows(s, 20.6, 8.4, 1.6, 1.5, ["® Registered Trademark of", "    Lenovo"], spec=NARROW, wide=1.1)
    t(0.6, 12.9, 1.05, "Manufactured  for  Lenovo", SANS)
    t(0.6, 14.7, 1.05, "Product  of  China", SANS)
    t(14.2, 14.7, 1.0, "制造地:中国/製造地:中國", CJK)
    t(37.6, 14.7, 1.0, "DCWP CM-2", BOLD, PRINT, "rs", wide=0.9)
    use = ["FOR LENOVO PERSONAL COMPUTER USE ONLY", "SOLO PARA USAR CON COMPUTADORES", "PERSONALES LENOVO", "NUR FÜR LENOVO PERSONAL COMPUTER", "UTILISER SEULEMENT AVEC UN", "ORDINATEUR PERSONNEL LENOVO"]  # fmt: skip
    rows(s, 0.6, 16.7, 1.4, 1.5, use, spec=NARROW, wide=0.95)
    t(0.6, 25.1, 1.0, "(适用于Lenovo桌上型电脑/適用於Lenovo桌上型電腦)", CJK)
    s.text(27.8, 19.8, 3.0, "P", BOLD, PRINT, "ms")
    s.arc(29.0, 18.6, 1.9, 50, 310, 0.45, PRINT)
    s.text(31.0, 19.2, 1.7, "T", BOLD, PRINT, "ms")
    s.arc(35.6, 18.8, 2.5, 40, 320, 0.35, PRINT)
    for q in (-1.1, 0, 1.1):
        s.line([(35.6, 20.4), (35.6 + q, 17.6 + abs(q) * 0.5)], 0.45, PRINT)
    t(30.6, 22.4, 0.85, "MO04", BOLD, PRINT, "rs")
    t(30.6, 23.8, 0.9, "Efficiency Level:", BOLD, PRINT, "rs", wide=0.85)
    s.oval(32.4, 23.3, 1.05, ink=pale)
    t(32.4, 23.9, 1.2, "V", SANS, k, "ms")
    t(34.2, 23.9, 1.5, "001", "P052:bold")
    s.rect(28.9, 25.7, 38.3, 81.0, pale)  # bar strip down the right-hand side
    rows(s, 0.7, 27.7, 0, 1.5, ["P/N(型号/型號): 92P1154"], spec=CJK, wide=0.76)
    s.rect(16.3, 26.1, 28.2, 28.3, t=0.16, line=PRINT)
    t(17.0, 27.8, 1.05, "FRU P/N:  42T5283", NARROW)
    t(0.7, 30.0, 1.05, "INPUT(输入/輸入): 100-240V~1.5A(1,5A) 50/60Hz", CJK, wide=0.76)
    t(0.7, 31.8, 1.05, "OUTPUT(输出/輸出): 20V       3.25A(3,25A)", CJK, wide=0.76)
    s.line([(14.7, 31.0), (16.0, 31.0)], 0.16, PRINT)
    s.line([(14.7, 31.4), (16.0, 31.4)], 0.12, PRINT)
    s.line([(4.2, 33.4), (5.9, 34.8), (7.5, 33.4), (5.9, 32.0), (4.2, 33.4)], 0.18, PRINT)
    s.text(5.9, 33.4, 1.2, "PS", BOLD, PRINT, "ms")
    s.text(5.9, 34.4, 1.2, "E", BOLD, PRINT, "ms")
    triangle(s, 9.6, 33.4, 2.5, PRINT)
    s.oval(16.7, 33.6, 1.6, t=0.25, line=PRINT)
    t(16.7, 34.3, 1.4, "N", BOLD, PRINT, "ms")
    for x in (20.0, 24.0):
        s.oval(x, 33.0, 0.7, t=0.16, line=PRINT)
        s.line([(x - 0.35, 33.0), (x + 0.35, 33.0)], 0.16, PRINT)
    s.line([(24.0, 32.65), (24.0, 33.35)], 0.16, PRINT)
    s.arc(22.0, 33.0, 1.0, 45, 315, 0.3, PRINT)
    s.oval(22.0, 33.0, 0.45, ink=PRINT)
    s.line([(20.7, 33.0), (21.0, 33.0)], 0.16, PRINT)
    s.line([(22.2, 33.0), (23.3, 33.0)], 0.16, PRINT)
    t(22.6, 35.0, 0.95, "Signal")
    s.oval(26.6, 32.0, 1.6, t=0.35, line=PRINT)
    s.text(26.6, 32.9, 2.4, "H", BOLD, PRINT, "ms")
    t(0.7, 36.0, 0.85, "レノボ・ジャパン 株式会社", CJK)
    s.rect(0.9, 36.6, 6.4, 41.9, pale)  # quarter-round mark
    s.arc(6.0, 41.6, 3.5, 180, 270, 1.8, (24, 24, 26))
    for x, c in ((10.0, "S"), (16.6, "RSD")):
        for dx, dy in ((0, 37.5), (-1.8, 40.4), (1.8, 40.4)):
            triangle(s, x + dx, dy, 1.7, pale)
        s.text(x, 40.0, 2.6 if c == "S" else 1.6, c, BOLD, pale, "ms")
    ul(s, 21.4, 37.6, 1.75, PRINT)
    t(20.8, 40.7, 0.9, "AR  4T18", SANS)
    s.oval(26.6, 37.6, 1.8, t=0.3, line=PRINT)
    s.oval(26.6, 37.6, 1.3, t=0.16, line=PRINT)
    s.text(26.6, 38.4, 2.2, "S", BOLD, PRINT, "ms")
    s.oval(1.9, 43.4, 1.0, t=0.2, line=PRINT)
    s.line([(1.0, 43.4), (2.8, 43.4)], 0.2, PRINT)
    t(3.4, 44.0, 1.25, "R33030", SANS, wide=0.9)
    s.oval(11.1, 43.4, 1.6, ink=pale)
    s.line([(10.3, 43.3), (11.0, 44.2), (12.2, 42.5)], 0.4, k)
    t(13.4, 44.1, 1.15, "N17908")
    ce(s, 0.9, 47.3, 5.0, PRINT)
    ul(s, 11.0, 47.8, 1.3, PRINT)
    rows(s, 12.8, 47.4, 1.35, 1.4, ["Energy", "Verified"], spec=BOLD, wide=0.85)
    s.line([(12.5, 46.4), (12.5, 49.0)], 0.12, PRINT)
    ul(s, 22.0, 44.6, 2.6, PRINT)
    t(18.0, 46.0, 1.3, "C")
    t(25.0, 46.0, 1.3, "US")
    t(25.0, 44.0, 0.75, "E131881", NARROW, wide=0.9)
    t(22.0, 49.0, 1.25, "LISTED", BOLD, PRINT, "ms")
    t(21.8, 50.8, 0.95, "ITE POWER SUPPLY", BOLD, PRINT, "ms", wide=0.85)
    weee(s, 4.0, 53.0, 4.8, PRINT, False)
    s.rect(1.4, 56.9, 6.2, 57.9, pale)
    t(3.8, 59.2, 0.85, "EU Only", SANS, PRINT, "ms")
    s.oval(9.2, 53.2, 3.3, 2.5, t=0.3, line=PRINT)
    t(9.2, 54.2, 1.9, "CCC", BOLD, PRINT, "ms", wide=0.9)
    s.rect(6.9, 56.7, 9.9, 58.8, t=0.2, line=PRINT)
    t(8.4, 58.4, 1.3, "NOM", BOLD, PRINT, "ms", wide=0.75)
    s.rect(10.6, 56.7, 12.4, 58.3, t=0.2, line=PRINT)
    s.rect(13.4, 51.6, 28.4, 58.9, t=0.22, line=PRINT)
    s.line([(14.4, 52.4), (14.4, 57.6)], 0.6, PRINT)
    s.line([(17.2, 52.4), (14.7, 54.9), (17.2, 57.6)], 0.6, PRINT)
    rows(
        s,
        18.0,
        54.0,
        1.4,
        1.25,
        ["AC/DC ADAPTER", "KTC  HU10104-5119", "DELTA ELECTRONICS", "(JIANGSU) LTD."],
        spec=NARROW,
        wide=0.88,
    )
    s.rect(0.9, 59.8, 4.9, 63.8, t=0.2, line=PRINT)
    s.line([(4.2, 60.4), (2.2, 61.2), (3.6, 62.2), (1.6, 63.3)], 0.5, PRINT)
    s.rect(5.2, 59.8, 16.0, 63.8, pale)
    s.text(5.8, 62.0, 2.45, "SAFETY", "P052:bold", k)
    s.text(5.8, 63.4, 1.5, "M A R K", "P052:bold", k)
    s.rect(16.8, 59.6, 28.4, 64.4, (52, 52, 55), r=0.5)
    s.oval(19.2, 62.0, 2.0, t=0.2, line=PRINT)
    triangle(s, 19.2, 61.6, 1.5, PRINT)
    s.text(19.2, 63.3, 1.1, "TÜV", BOLD, PRINT, "ms")
    s.text(25.0, 63.5, 4.4, "GS", BOLD, pale, "ms", wide=1.05)
    t(0.9, 65.9, 0.95, "0 5 2 5 6 9 - 1 1", SANS)
    t(23.0, 67.2, 1.55, "V85")
    t(0.9, 67.5, 0.9, "制造商:台达电子工业股份有限公司", CJK)
    care = ["PRECAUCION PARA USO CON EQUIPOS DE", "TECNOLOGIA DE LA INFORMACION", "Apparatet må kun tilkoples jordet stikkontakt.", "Laite on liitettävä suojamaadoituskoskettimilla", "varustettuun pistorasiaan."]  # fmt: skip
    rows(s, 0.9, 69.2, 1.42, 1.35, care, spec=NARROW, wide=1.05)
    t(0.9, 79.0, 1.2, "制造日期:", CJK)
    s.rect(8.0, 76.6, 19.2, 80.4, pale)  # date strip, left blank on purpose
    s.oval(24.2, 77.4, 2.7, t=0.6, line=pale)
    t(24.2, 78.4, 1.9, "10", BOLD, pale, "ms")
    tape = mk.Sheet(50, 5.4, 18, pale)
    bars(tape, 0.3, 0, 49.7, 5.4, (24, 24, 26), 9)
    tape = tape.im.rotate(-90, expand=True)  # drawn lying, stood up along the side
    s.im.paste(tape, (round(29.6 * s.k), round(30.6 * s.k)))
    rev = mk.Sheet(8, 2.2, 18, pale)
    rev.text(0.3, 1.8, 2.0, "REV:M", BOLD, k)
    s.im.paste(rev.im.rotate(90, expand=True), (round(35.6 * s.k), round(27.4 * s.k)))
    s.poly([(0.4, 80.9), (38.3, 80.9), (38.3, 86.2), (35.4, 89.1), (0.4, 89.1)], pale)
    s.poly([(38.5, 85.6), (38.5, 89.5), (34.6, 89.5)], (24, 24, 26))
    s.line([(3.2, 87.4), (6.4, 82.0), (9.6, 87.4), (3.2, 87.4)], 0.35, k)
    s.line([(6.7, 83.6), (5.8, 85.2), (6.9, 85.0), (6.1, 86.8)], 0.35, k)
    for x in (16.0, 25.0):
        s.oval(x, 85.0, 2.9, t=0.35, line=k)
    s.line([(14.1, 86.9), (17.9, 83.1)], 0.5, k)
    s.line([(14.1, 83.1), (17.9, 86.9)], 0.4, k)
    s.line([(16.0, 85.0), (17.4, 83.6)], 1.0, k)
    s.text(25.0, 86.7, 4.7, "H", BOLD, k, "ms")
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
