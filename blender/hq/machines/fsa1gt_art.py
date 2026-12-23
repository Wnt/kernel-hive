"""Printed matter of the Panasonic FS-A1GT: badge, front strip, lid print, key legends (Pillow only, no photo is used).

Places in millimetres were read off the reference photos through one common camera fit (fsa1gt.sources.md):
x = 0 is the middle of the case; key and deck places are on the sloping deck, y growing toward the typist.
Fonts: Noto Sans JP (OFL, google/fonts, ofl/notosansjp) for the Japanese, Nimbus Sans for the Latin, Michroma for "turbo".
"""

import math
import os

import art
import geo
import ports

U = 19.05
SWATCH = {"void": "#050506", "soft": "#1d1e21", "rubber": "#19191a", "chrome": "#b9bbbd", "ivory": "#dcdcd6", "red": "#c81e22", "redoff": "#4a1216",
          "yellow": "#d9b21f", "white": "#f0f0ec", "nickel": "#b9b9b6", "lead": "#1b1b1d", "groove": "#3b4045", "blue": "#4d5257", "rib": "#101114", "gold": "#b0924a", "socket": "#4a4b4f", "cream": "#e4e0cc", "cord": "#383b3f", "flap": "#62676b", "board": "#2f5a41", "mbutton": "#77716f", "mlead": "#33393d", "msteel": "#8b8c8a"}  # fmt: skip
INK, KEYINK = (47, 51, 56), (66, 73, 98)
LILAC, GOLD, TEAL, PALE = (140, 144, 214), (184, 158, 96), (52, 200, 186), (206, 208, 222)
CREAM = (228, 223, 198)
LID = (45, 49, 54)


# --- letters ----------------------------------------------------------------------


def face(name, px):
    """'jp400'..'jp700' Noto Sans JP, 'mi' Michroma, else a fontconfig name."""
    folder = os.environ.get("HQ_FONTS", "")
    if name == "mi":
        return art.ImageFont.truetype(f"{folder}/Michroma.ttf", max(4, round(px)))
    if name.startswith("jp"):
        f = art.ImageFont.truetype(f"{folder}/NotoSansJP.ttf", max(4, round(px)))
        f.set_variation_by_axes([int(name[2:])])
        return f
    return art.font({"reg": "Nimbus Sans", "bold": "Nimbus Sans:bold"}[name], px)


def words(s, font, h, color, k, width=None, gap=0.0, squeeze=1.0):
    """Text cropped to its ink, `h` mm high (whole ink) and `width` mm wide when given."""
    ss = 4
    fat = font.count("+")  # each + thickens the strokes by 2 % of the height
    f = face(font.rstrip("+"), h * k * ss * 1.3)
    sw = round(0.02 * fat * h * k * ss)
    w = sum(f.getlength(c) + gap * h * k * ss for c in s)
    im = art.Image.new("L", (round(w + 4 * h * k * ss), round(5 * h * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    x = h * k * ss
    if gap:
        for c in s:
            d.text((x, 3 * h * k * ss), c, font=f, fill=255, anchor="ls", stroke_width=sw)
            x += f.getlength(c) + gap * h * k * ss
    else:
        d.text((x, 3 * h * k * ss), s, font=f, fill=255, anchor="ls", stroke_width=sw)
    im = im.crop(im.getbbox())
    r = h * k / im.height
    im = im.resize((max(1, round(im.width * r * squeeze if width is None else width * k)), max(1, round(h * k))), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*color, 0))
    out.putalpha(im)
    return out


def heavy(im, n=5):
    """A bolder weight: the maker's name is set heavier than the open font goes."""
    from PIL import ImageFilter

    im.putalpha(im.getchannel("A").filter(ImageFilter.MaxFilter(n)))
    return im


def shapes(polys, w, h, color, k, holes=(), lines=(), ss=5):
    """Filled polygons, holes and (points, width) lines in a w x h mm picture, y up."""
    s = k * ss
    im = art.Image.new("L", (round(w * s), round(h * s)), 0)
    d = art.ImageDraw.Draw(im)
    at = lambda p: [(x * s, (h - y) * s) for x, y in p]  # noqa: E731
    for p in polys:
        d.polygon(at(p), fill=255)
    for p in holes:
        d.polygon(at(p), fill=0)
    for p, t in lines:
        d.line(at(p), fill=255, width=max(1, round(t * s)), joint="curve")
    out = art.Image.new("RGBA", (round(w * k), round(h * k)), (*color, 0))
    out.putalpha(im.resize(out.size, art.Image.LANCZOS))
    return out


class Sheet:
    """A transparent (or filled) picture in millimetres, y up from its lower left corner."""

    def __init__(self, w, h, k, bg=(0, 0, 0, 0)):
        self.w, self.h, self.k = w, h, k
        self.im = art.Image.new("RGBA", (round(w * k), round(h * k)), bg)

    def put(self, pic, x, y, anchor="l"):
        """Lower edge at y; x is the left end, the middle ('m') or the right end ('r')."""
        px = x * self.k - {"l": 0, "m": pic.width / 2, "r": pic.width}[anchor]
        layer = art.Image.new("RGBA", self.im.size, (0, 0, 0, 0))
        layer.paste(pic, (round(px), round((self.h - y) * self.k) - pic.height))
        self.im = art.Image.alpha_composite(self.im, layer)

    def rect(self, x0, y0, x1, y1, fill):
        art.ImageDraw.Draw(self.im).rectangle((round(x0 * self.k), round((self.h - y1) * self.k), round(x1 * self.k) - 1, round((self.h - y0) * self.k) - 1), fill=(*fill, 255))


# --- marks, traced from the squared-up photos ----------------------------------------------

GT_ORIGIN = (-198.0, 5.0)  # x and height on the strip of the lower left corner of this picture
GT_G = [(-180.3, 19.9), (-175.6, 23.4), (-155.2, 23.4), (-157.7, 20.0), (-174.2, 20.0), (-176.2, 18.6), (-176.2, 11.1), (-161.4, 11.1), (-159.4, 12.5), (-159.4, 13.8),
        (-170.0, 13.8), (-167.6, 17.3), (-155.6, 17.3), (-155.6, 10.8), (-159.2, 7.7), (-180.3, 7.7)]  # fmt: skip
GT_T = [(-153.1, 23.4), (-129.2, 23.4), (-131.7, 20.0), (-140.3, 20.0), (-140.3, 7.6), (-144.7, 7.6), (-144.7, 20.0), (-155.6, 20.0)]
A1 = [[(-196.9, 6.3), (-196.1, 6.3), (-189.9, 14.4), (-189.9, 8.5), (-187.8, 10.7), (-187.8, 18.8)], [(-195.2, 11.6), (-189.5, 11.6), (-189.5, 10.9), (-194.6, 10.9)],
      [(-187.0, 14.7), (-183.9, 18.8), (-183.5, 10.7), (-185.6, 8.5), (-185.6, 15.0), (-186.6, 14.7)]]  # fmt: skip


def gt(k):
    ox, oy = GT_ORIGIN
    s = Sheet(70, 20, k)
    move = lambda p: [(x - ox, y - oy) for x, y in p]  # noqa: E731
    s.im = shapes([move(p) for p in A1], 70, 20, LILAC, k)
    s.put(shapes([move(GT_G), move(GT_T)], 70, 20, GOLD, k), 0, 0)
    return s.im


MSX = [(149, 395), (202, 226), (247, 226), (262, 288), (281, 227), (327, 227), (352, 352), (436, 352), (441, 345), (436, 338), (400, 338), (380, 334), (362, 322), (351, 302), (347, 278), (354, 252), (371, 235), (395, 227),
       (535, 227), (563, 270), (596, 229), (650, 229), (592, 313), (640, 403), (590, 403), (560, 360), (524, 402), (470, 402), (531, 312), (508, 277), (402, 277), (396, 283), (402, 290), (440, 290), (462, 296), (478, 310), (488, 330), (490, 350),
       (484, 372), (470, 390), (448, 400), (314, 400), (297, 330), (276, 398), (233, 398), (217, 330), (192, 395)]  # fmt: skip


def msx(w, color, k):
    """The MSX mark: the last stroke of the M runs on into the S, the S into the X. Traced from the plate left of CAPS."""
    u = w / 502
    return shapes([[((x - 148) * u, (404 - y) * u) for x, y in MSX]], w, 180 * u, color, k)


def turbo_r(k):
    """MSX turbo R plate on the lid, 22.7 x 8 mm: dark field, the R in a light one."""
    w, h, u = 22.7, 8.0, 22.7 / 908
    s = Sheet(w, h, k, (*LID, 255))
    clear = (124, 131, 136)
    s.put(msx(8.8, clear, k), 1.45, h - 181 * u)
    s.put(words("turbo", "mi+", 1.75, clear, k, 9.0), 1.45, h - 274 * u)
    s.rect(500 * u, h - 306 * u, 858 * u, h - 14 * u, clear)
    p = [(575, 36), (706, 36), (762, 78), (762, 136), (738, 160), (782, 188), (790, 286), (724, 286), (716, 206), (640, 206), (640, 286), (578, 286)]
    q = [(634, 86), (696, 86), (696, 132), (634, 132)]
    f = lambda z: [(x * u, h - y * u) for x, y in z]  # noqa: E731
    s.put(shapes([f(p)], w, h, LID, k, [f(q)]), 0, 0)
    return s.im


def fdd(k):
    """FDD and its triangle, sunk outlines, 28 x 14.4 mm."""
    dark, t = (50, 55, 60), 0.5
    o = 0.3
    lines = []

    def loop(p):
        lines.append(([*p, p[0], p[1]], t))

    loop([(o, o), (o, 14), (5.0, 14), (5.0, 12.3), (1.9, 12.3), (1.9, 8.4), (4.3, 8.4), (4.3, 6.7), (1.9, 6.7), (1.9, o)])
    for x in (6.6, 13.0):
        loop([(x, o), (x, 14), (x + 3, 14), (x + 4.6, 12.6), (x + 5.2, 10.5), (x + 5.2, 3.8), (x + 4.6, 1.7), (x + 3, o)])
        loop([(x + 1.6, 2.0), (x + 1.6, 12.3), (x + 2.7, 12.3), (x + 3.4, 11.4), (x + 3.7, 10), (x + 3.7, 4.3), (x + 3.4, 2.9), (x + 2.7, 2.0)])
    loop([(20.3, 1.2), (20.3, 13.1), (27.4, 7.2)])
    return shapes([], 28, 14.4, dark, k, lines=lines)


def view_badge(k):
    """MSX VIEW plate left of CAPS, 44.6 x 17.8 mm: a black and a violet-grey half, both words with small print under them."""
    s = Sheet(44.6, 17.8, k, (84, 89, 114, 255))
    s.rect(0, 0, 21.4, 17.8, (24, 25, 33))
    s.put(msx(17.2, CREAM, k), 2.7, 7.3)
    s.put(words("VIEW", "bold+", 5.3, CREAM, k, 17.3), 22.9, 7.4)
    s.put(words("MUSIC AND", "reg+", 1.6, CREAM, k, 12.8), 20.5, 4.5, "r")
    s.put(words("VISUAL", "reg+", 1.6, CREAM, k, 7.9), 22.6, 4.4)
    return s.im


NOTICE = ("購入後初めて電源を入れたときや、バックアップ用乾電池を交換した後は、異常な表示や", "動作をすることがありますが、故障ではありません。", "この場合には、下記の手順で操作を行って下さい。", "1. 本体の電源は「切」にしておきます。",
          "2. 内蔵ソフト切替スイッチが「入」になっていることを確かめて下さい。", "3. [ESC]キーを押しながら、本体の電源を「入」にします。", "4. 画面に「メニュー画面」(内蔵ソフトの初期画面)が表示されたら[ESC]キーをはなします。")  # fmt: skip


def notice(k):
    """Clear film with the maker's notice about the backup batteries, 99.6 x 29.5 mm."""
    white = (226, 230, 232)
    s = Sheet(99.6, 29.5, k, (158, 168, 176, 70))
    s.put(words("ご注意とお願い", "jp600", 2.2, white, k), 39, 26.2)
    s.put(words("DFQT6062ZA", "reg", 1.5, white, k, 13), 82, 26.6)
    for i, t in enumerate(NOTICE):
        y = 22.4 - i * 3.35
        full = i in (0, 6)
        s.put(words(t, "jp500", 2.05, white, k, 89 if full else None, squeeze=1.0), 6.6 if i < 3 else 5.0, y)
    s.put(shapes([[(0.8 + 0.75 * math.cos(math.tau * i / 20), 0.8 + 0.75 * math.sin(math.tau * i / 20)) for i in range(20)]], 1.6, 1.6, white, k), 3.6, 22.6)
    return s.im


TABLE = (("編 集", "サイズ・文字", "書 式"), ("修飾・下線", "行・桁", "登 録"), ("ファイル", "画面分割", "入出力セレクト"), ("印 刷", "英文・日本語", "環境設定"), ("記 号", "枠・図形枠", "アクセサリー"))
TABLES = {"table1": (-176.0, 5, 25.6), "table2": (-41.5, 2, 25.6), "table3": (15.4, 3, 25.9)}  # left end, cells, cell width


def table(name, k):
    """Word-processor functions printed above the function keys."""
    _, n, cw = TABLES[name]
    h = 11.0
    s = Sheet(n * cw + 0.4, h, k)
    d = art.ImageDraw.Draw(s.im)
    ink = (*INK, 235)
    for i in range(n + 1):
        x = (0.2 + i * cw) * k
        d.line([(x, 0), (x, h * k)], fill=ink, width=round(0.26 * k))
    if name == "table1":
        for y in (3.55, 7.1):
            d.line([(0.2 * k, (h - y) * k), ((0.2 + n * cw) * k, (h - y) * k)], fill=ink, width=round(0.2 * k))
        for i, cell in enumerate(TABLE):
            for j, t in enumerate(cell):
                s.put(words(t, "jp500", 2.1, INK, k), 0.2 + (i + 0.5) * cw, 7.8 - j * 3.55, "m")
    else:
        for i, t in enumerate(("終 了", "メニュー") if name == "table2" else ("かな←→ローマ字", "一字挿入", "一字削除")):
            s.put(words(t, "jp500", 2.1 if t[0] != "メ" else 1.8, INK, k, 18.5 if "←" in t else None), 0.2 + (i + 0.5) * cw, 4.4, "m")
    return s.im


# --- front strip: everything by x and height on the strip --------------------------------------

LAMPS = ("電  源", "CAPS", "か  な", "PAUSE", "高速モード", "FDD IN USE")
LENS_AT = (18.4, 10.6, 182.0, 23.6)  # the black window
PANEL_AT = (-124.0, 7.0, -5.0, 24.0)


def lens(k):
    x0, y0, x1, y1 = LENS_AT
    s = Sheet(x1 - x0, y1 - y0, k, (10, 10, 13, 255))
    q = lambda x: x - x0  # noqa: E731
    v = lambda y: y - y0  # noqa: E731
    note = shapes([[(3.1, 1.6), (3.1, 6.2), (4.7, 4.9), (5.5, 3.6), (5.7, 4.6), (4.8, 6.2), (3.5, 7.0), (2.7, 7.0), (2.7, 1.6)]], 6.8, 7.4, PALE, k,
                  lines=[([(0.2, 0.2), (0.2, 7.2), (6.6, 7.2), (6.6, 0.2), (0.2, 0.2), (0.2, 1)], 0.42)])  # fmt: skip
    d = art.ImageDraw.Draw(note)
    d.ellipse((1.2 * k, (7.4 - 2.9) * k, 3.1 * k, (7.4 - 1.2) * k), fill=(*PALE, 255))
    s.put(note, q(20.6), v(14.3))
    s.put(words("PCM", "reg", 5.3, PALE, k, 13.2), q(28.2), v(16.4))
    s.put(words("MSX-MUSIC", "reg", 1.45, PALE, k, 13.0), q(28.3), v(14.4))
    s.put(words("MIDI", "bold", 7.2, TEAL, k, 18.8), q(43.0), v(14.3))
    s.put(words("MIC", "reg", 3.6, PALE, k, 7.8), q(66.5), v(13.5))
    for i, t in enumerate(LAMPS):
        a = 84.4 + i * 15.95
        s.rect(q(a), v(13.0), q(a + 15.4), v(17.6), (192, 194, 222))
        latin = t in ("CAPS", "PAUSE", "FDD IN USE")
        w = {"FDD IN USE": 13.2, "高速モード": 12.6}.get(t)
        s.put(words(t, "reg" if latin else "jp600", 2.5 if latin else 2.7, (38, 38, 60), k, w), q(a + 7.7), v(14.0), "m")
        s.rect(q(a + 0.9), v(18.7), q(a + 3.0), v(20.4), (36, 22, 26) if i else (232, 40, 38))
    return s.im


def switches(k):
    """White print over the autofire slider and the software switch."""
    x0, y0, x1, y1 = PANEL_AT
    s = Sheet(x1 - x0, y1 - y0, k)
    c = (178, 184, 226)
    q = lambda x: x - x0  # noqa: E731
    v = lambda y: y - y0  # noqa: E731

    def boxed(t, x, y, w, h, left=False):
        """A word on an L-shaped tick: line under it and on one side."""
        s.put(words(t, "jp500", h, c, k), q(x + (0.6 if left else 0.1)), v(y + 0.6))
        a, b = (x, x + w) if left else (x, x + w)
        up = a if left else b
        s.put(shapes([], w + 0.4, h + 1.4, c, k, lines=[([(b - x + 0.1, 0.15), (a - x + 0.1, 0.15)], 0.28), ([(up - x + 0.12, 0.1), (up - x + 0.12, h + 1.2)], 0.28)]), q(x), v(y))

    s.put(words("連射", "jp500", 3.0, c, k), q(-120.7), v(11.2))
    boxed("切", -106.8, 18.0, 2.9, 2.2)
    for i in range(10):
        s.rect(q(-102.6 + i * 1.63), v(18.2), q(-102.36 + i * 1.63), v(20.9), c)
    boxed("速い", -86.2, 18.0, 4.8, 2.2, True)
    s.put(words("連射速度", "jp500", 3.0, c, k, 12.6), q(-79.6), v(18.3))
    s.put(words("内蔵ソフト", "jp500", 2.9, c, k, 13.4), q(-49.9), v(18.4))
    boxed("入", -34.9, 18.0, 2.9, 2.2)
    boxed("切", -28.6, 18.0, 2.9, 2.2, True)
    s.put(words("リセット", "jp500", 2.6, c, k, 11.0), q(-22.4), v(18.6))
    return s.im


def lid_right(k):
    """PERSONAL COMPUTER FS-A1GT and the list under it, 94 x 15 mm."""
    s = Sheet(95, 15.4, k)
    s.put(words("PERSONAL COMPUTER FS-A1GT", "reg++", 2.9, LID, k, 74.2), 0, 12.0)
    s.put(turbo_r(k), 0, 2.4)
    s.put(words("RAM512K", "reg++", 2.0, LID, k, 14.0), 25.0, 7.4)
    s.put(words("VRAM128K", "reg++", 2.0, LID, k, 14.6), 25.0, 3.8)
    for i, (t, w) in enumerate((("MIDI INTERFACE", 26.5), ("MSX VIEW SOFT", 24.6), ("COLOR WORD PROCESSOR", 44.0))):
        y = 9.0 - i * 3.5
        s.rect(46.8, y + 0.4, 48.0, y + 1.6, LID)
        s.put(words(t, "reg++", 2.0, LID, k, w), 48.9, y)
    return s.im


def lid_left(k):
    """DOUBLE SLOTS and the caution under it, 47 x 16 mm."""
    s = Sheet(47, 16, k)
    s.put(words("DOUBLE SLOTS", "reg++", 2.4, LID, k, 32.5), 0, 9.6)
    clear = (124, 131, 136)
    s.put(shapes([[(0, 0), (4.0, 0), (4.0, 2.7), (2.0, 7.0), (0, 2.7)]], 4, 7.0, LID, k), 34.0, 8.8)
    s.put(words("2", "bold", 2.1, clear, k), 36.0, 9.1, "m")
    s.put(shapes([[(0, 0), (3.6, 0), (7.0, 1.35), (3.6, 2.7), (0, 2.7)]], 7, 2.7, LID, k), 39.4, 8.8)
    s.put(words("1", "bold", 1.9, clear, k), 41.1, 9.2, "m")
    s.put(shapes([], 10.6, 3.6, LID, k, lines=[([(0.2, 0.2), (10.4, 0.2), (10.4, 3.4), (0.2, 3.4), (0.2, 0.2), (1, 0.2)], 0.24)]), 0.4, 4.4)
    s.put(words("ご注意", "jp600+", 2.1, LID, k, 8.6), 5.7, 5.2, "m")
    s.put(words("カートリッジの抜き差しは電源", "jp600+", 2.1, LID, k, 31.4), 13.6, 5.2)
    s.put(words("切の状態で行なってください。", "jp600+", 2.1, LID, k, 29.2), 13.6, 1.6)
    return s.im


# --- keys --------------------------------------------------------------------------------------

TOP = (5.0, 5.4)  # how much smaller a key's top is than its pitch
ROW1 = (("1", "!", "ぬ", "", "日"), ("2", '"', "ふ", "", "月"), ("3", "#", "あ", "ぁ", "火"), ("4", "$", "う", "ぅ", "水"), ("5", "%", "え", "ぇ", "木"), ("6", "&", "お", "ぉ", "金"), ("7", "'", "や", "ゃ", "土"),
        ("8", "(", "ゆ", "ゅ", "百"), ("9", ")", "よ", "ょ", "千"), ("0", "", "わ", "を", "万"), ("-", "=", "ほ", "", "ー"), ("^", "~", "へ", "", ""), ("¥", "|", "ー", "", "円"))  # fmt: skip
ROW2 = (("Q", "", "た", "", ""), ("W", "", "て", "", ""), ("E", "", "い", "ぃ", "┌"), ("R", "", "す", "", "┬"), ("T", "", "か", "", "┐"), ("Y", "", "ん", "", "年"), ("U", "", "な", "", ""), ("I", "", "に", "", "｜"),
        ("O", "", "ら", "", ""), ("P", "", "せ", "", "π"), ("@", "`", "゛", "", ""), ("[", "{", "゜", "「", "○"))  # fmt: skip
ROW3 = (("A", "", "ち", "", ""), ("S", "", "と", "", "秒"), ("D", "", "し", "", "├"), ("F", "", "は", "", "┼"), ("G", "", "き", "", "┤"), ("H", "", "く", "", "時"), ("J", "", "ま", "", ""), ("K", "", "の", "", ""),
        ("L", "", "り", "", "中"), (";", "+", "れ", "", "♣"), (":", "*", "け", "", "♥"), ("]", "}", "む", "」", "●"))  # fmt: skip
ROW4 = (("Z", "", "つ", "っ", ""), ("X", "", "さ", "", "╳"), ("C", "", "そ", "", "└"), ("V", "", "ひ", "", "┴"), ("B", "", "こ", "", "┘"), ("N", "", "み", "", ""), ("M", "", "も", "", "分"),
        (",", "<", "ね", "、", "小"), (".", ">", "る", "。", "大"), ("/", "?", "め", "・", "♠"), ("", "_", "ろ", "", "♦"))  # fmt: skip
PAD = ("789/", "456*", "123-", "0.,+")
PAD_AT = (15.38, -0.99)  # upper left corner, in key units from the ESC key's upper left corner
FN = ("F6 / F1", "F7 / F2", "F8 / F3", "F9 / F4", "F10 / F5", "STOP", "CLS/HOME", "SELECT", "INS|増加", "DEL|減少")
FN_X = (-175.4, -149.9, -124.5, -99.0, -73.6, -42.0, -16.6, 15.0, 40.7, 66.2)
FN_W = 25.5
KEY0 = (-185.4, -47.6)  # case x and deck y of the upper left corner of ESC


def keys():
    """(tone, row, x, y, w, h, legend) of every key with a plain cap; x and y in mm on the deck, y toward the typist."""
    out = []

    def add(tone, row, x, w, legend, h=1.0):
        out.append((tone, row, KEY0[0] + x * U, KEY0[1] + row * U, w * U, h * U, legend))

    add("g", 0, 0, 1, ("mod", "ESC", "中断"))
    for x0, row, line in ((1, 0, ROW1), (1.5, 1, ROW2), (1.75, 2, ROW3), (2.25, 3, ROW4)):
        for i, c in enumerate(line):
            add("w", row, x0 + i, 1, ("kana", *c))
    add("g", 0, 14, 1, ("mod", "BS", "後退"))
    add("g", 1, 0, 1.5, ("mod", "TAB", ""))
    add("g", 2, 0, 1.75, ("mod", "CTRL", "機能切替"))
    add("g", 3, 0, 2.25, ("mod", "SHIFT", ""))
    add("g", 3, 13.25, 1.75, ("mod", "SHIFT", ""))
    add("g", 1, 13.75, 1.25, ("return",), 2)
    add("g", 4, 2.25, 1, ("mod", "CAPS", "英数|大/小"))
    add("g", 4, 3.25, 1, ("mod", "GRAPH", "全角/半角"))
    add("g", 4, 4.25, 1, ("mod", "取消", ""))
    add("g", 4, 5.25, 5, ("space",))
    add("g", 4, 10.25, 2, ("mod", "実  行", ""))
    add("g", 4, 12.25, 1, ("mod", "かな", "かな/カナ"))
    add("d", 4, 13.25, 1.75, ("pause",))
    for j, line in enumerate(PAD):
        for i, c in enumerate(line):
            out.append(("g", j + 5, KEY0[0] + (PAD_AT[0] + i) * U, KEY0[1] + (PAD_AT[1] + j) * U, U, U, ("pad", c)))
    return out


def fkeys():
    return [("g", 0, x, -72.4, FN_W, 13.2, ("fn", t)) for x, t in zip(FN_X, FN, strict=True)]


BOX = {"┌": "rb", "┬": "lrb", "┐": "lb", "├": "rtb", "┼": "lrtb", "┤": "ltb", "└": "rt", "┴": "lrt", "┘": "lt", "｜": "tb", "ー": "lr"}


def graph(c, k):
    """The framed graphic character in the upper right corner of a key, 3.3 x 2.9 mm."""
    w, h, t = 3.3, 2.9, 0.26
    s = Sheet(w, h, k)
    lines = [([(t / 2, t / 2), (t / 2, h - t / 2), (w - t / 2, h - t / 2), (w - t / 2, t / 2), (t / 2, t / 2), (t / 2, 1)], t)]
    if c in BOX:
        m = (w / 2, h / 2)
        ends = {"l": (0, h / 2), "r": (w, h / 2), "t": (w / 2, h), "b": (w / 2, 0)}
        lines += [([m, ends[e]], t) for e in BOX[c]]
    elif c == "╳":
        lines += [([(0, 0), (w, h)], t), ([(0, h), (w, 0)], t)]
    s.im = shapes([], w, h, KEYINK, k, lines=lines)
    if c in "○●":
        d = art.ImageDraw.Draw(s.im)
        e = (0.85 * k, 0.55 * k, 2.45 * k, 2.15 * k)
        d.ellipse(e, outline=(*KEYINK, 255), fill=(*KEYINK, 255) if c == "●" else None, width=round(0.3 * k))
    elif c in "♠♥♣♦":
        cx, cy = w / 2, h / 2
        u = 0.95
        sh = {"♦": [[(0, 1), (0.8, 0), (0, -1), (-0.8, 0)]], "♥": [[(-0.95, 0.35), (-0.5, 0.9), (0, 0.5), (0.5, 0.9), (0.95, 0.35), (0, -1)]],
              "♠": [[(-0.95, -0.2), (0, 1), (0.95, -0.2), (0.5, -0.65), (0.1, -0.35), (0.35, -1), (-0.35, -1), (-0.1, -0.35), (-0.5, -0.65)]],
              "♣": [[(0, -0.1), (0.35, -1), (-0.35, -1)], [(-0.3, 0), (0.3, 0), (0.3, -0.3), (-0.3, -0.3)], *([(x + 0.47 * math.cos(i * math.tau / 14), y + 0.47 * math.sin(i * math.tau / 14)) for i in range(14)] for x, y in ((0, 0.5), (-0.52, -0.22), (0.52, -0.22)))]}[c]  # fmt: skip
        s.put(shapes([[(cx + x * u, cy + y * u) for x, y in p] for p in sh], w, h, KEYINK, k), 0, 0)
    elif c not in BOX and c != "╳":
        s.put(words(c, "jp600+", 1.95, KEYINK, k, 1.9), w / 2, 0.48, "m")
    return s.im


# signs whose shape differs from the open fonts, drawn as strokes: (points, width) round the middle of the line
STROKES = {"'": [([(0.55, 1.5), (-0.2, 0.6)], 0.42)], "`": [([(-0.55, 1.5), (0.2, 0.6)], 0.42)], "|": [([(0, 1.6), (0, 0.35)], 0.36), ([(0, -0.35), (0, -1.6)], 0.36)], "_": [([(-1.3, -0.2), (1.3, -0.2)], 0.42)],
           "-": [([(-1.0, 0), (1.0, 0)], 0.42)], "=": [([(-1.05, 0.55), (1.05, 0.55)], 0.42), ([(-1.05, -0.55), (1.05, -0.55)], 0.42)], "+": [([(-1.3, 0), (1.3, 0)], 0.44), ([(0, -1.3), (0, 1.3)], 0.44)],
           "*": [([(1.35 * math.cos(math.radians(a)), 1.35 * math.sin(math.radians(a))), (-1.35 * math.cos(math.radians(a)), -1.35 * math.sin(math.radians(a)))], 0.44) for a in (90, 30, 150)],
           "<": [([(1.1, 1.25), (-1.1, 0), (1.1, -1.25)], 0.44)], ">": [([(-1.1, 1.25), (1.1, 0), (-1.1, -1.25)], 0.44)], "ー": [([(-1.35, 0.55), (-1.1, 0.05), (-0.7, -0.1), (1.4, -0.12)], 0.4)],
           "゛": [([(-0.7, 0.9), (-0.2, 0.1)], 0.42), ([(0.2, 1.0), (0.7, 0.2)], 0.42)], "゜": [([(0.62 * math.cos(math.tau * i / 16), 0.6 + 0.62 * math.sin(math.tau * i / 16)) for i in range(18)], 0.36)],
           "・": [([(-0.3, 0), (0.3, 0)], 0.6)]}  # fmt: skip


def sign(s, c, x, y, h, font="reg", squeeze=1.06):
    """A character centred on x whose line runs y..y+h (small signs keep their place in it)."""
    if not c:
        return
    if c in STROKES:
        s.put(shapes([], 4, 4, KEYINK, s.k, lines=[([(2 + u, 2 + v) for u, v in p], t) for p, t in STROKES[c]]), x, y + h / 2 - 2, "m")
        return
    k, ss = s.k, 4
    sw = round(ss * k * 0.075)
    f = face(font, h * k * ss * (1.37 if font in ("reg", "bold") else 1.08))
    im = art.Image.new("L", (round(3 * h * k * ss), round(2.4 * h * k * ss)), 0)
    d = art.ImageDraw.Draw(im)
    if font in ("reg", "bold"):
        d.text((im.width / 2, 1.6 * h * k * ss), c, font=f, fill=255, anchor="ms", stroke_width=sw)
        if c == "0":  # slashed zero
            d.line([(im.width / 2 - 0.2 * h * k * ss, 1.45 * h * k * ss), (im.width / 2 + 0.2 * h * k * ss, 0.75 * h * k * ss)], fill=255, width=round(0.3 * k * ss))
        base = 0.8
    else:
        d.text((im.width / 2, 1.1 * h * k * ss), c, font=f, fill=255, anchor="mm")
        base = 0.8
    im = im.resize((round(im.width / ss * squeeze), round(im.height / ss)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*KEYINK, 0))
    out.putalpha(im)
    s.put(out, x, y - base * h, "m")


GREY = (220, 220, 220, 255)  # shade of the grey keys


def legend(tone, w, h, what, k):
    """One keytop, w x h mm, on white or GREY (the plastic's colour comes from the material)."""
    s = Sheet(w, h, k, GREY if tone == "g" else (255, 255, 255, 255))
    kind = what[0]
    if kind == "kana":
        _, latin, shift, kana, small, g = what
        sign(s, latin, 3.7, 2.0, 3.0)
        sign(s, shift, 3.7, 7.9, 2.9)
        sign(s, kana, 10.0, 1.8, 3.4, "jp600", 1.08)
        sign(s, small, 10.4, 5.5 if small not in "「」、。・" else 5.9, 2.3 if small not in "「」、。・" else 2.6, "jp600", 1.12)
        if g:
            s.put(graph(g, k), 8.9, 9.7)
    elif kind == "pad":
        c = what[1]
        sign(s, c, 3.6, 7.4 if c not in ".," else 8.4, 3.4)
    elif kind == "mod":
        _, main, over = what
        jp = ord(main[0]) > 0x2000
        rows = [t for t in over.split("|") if t]
        y = 5.2 if not rows else 3.2 if len(rows) == 1 else 2.4
        s.put(words(main, "jp600" if jp else "reg++", 3.2 if jp else 2.9, KEYINK, k, {"GRAPH": 11.4, "CAPS": 9.6, "ESC": 8.2, "BS": 5.6, "TAB": 8.0, "CTRL": 10.6, "SHIFT": 13.0}.get(main)), w / 2, y, "m")
        for i, t in enumerate(rows):
            n = len(rows) - 1 - i
            s.put(words(t, "jp600", 2.0, KEYINK, k, min(w - 3, 2.05 * len(t))), w / 2, y + 3.4 + n * 2.7, "m")
    elif kind == "space":
        s.put(words("SPACE", "bold+", 2.9, KEYINK, k, 16.6), 57.6, 5.6, "m")
        s.put(words("前候補", "jp600", 2.0, KEYINK, k), 34.6, 8.1, "m")
        s.put(words("変換/次候補", "jp600", 2.3, KEYINK, k), 34.6, 5.1, "m")
    elif kind == "return":
        s.put(words("部分確定", "jp600", 2.1, KEYINK, k, 10.6), w / 2, h - 4.2, "m")
        s.put(words("RETURN", "reg++", 2.8, KEYINK, k, 13.4), w / 2, 2.0, "m")
        p = [(7.6, 24.6), (10.4, 24.6), (10.4, 16.0), (10.0, 14.0), (8.7, 12.7), (6.2, 12.2), (6.2, 10.0), (1.6, 13.2), (6.2, 16.4), (6.2, 14.6), (7.2, 15.0), (7.6, 16.0)]
        s.put(shapes([], 13, 27, KEYINK, k, lines=[([*p, p[0], p[1]], 0.5)]), (w - 13) / 2 + 0.3, 0.6)
    elif kind == "fn":
        main, _, jp = what[1].partition("|")
        width = {"STOP": 11.4, "CLS/HOME": 20.0, "SELECT": 14.4, "INS": 6.6, "DEL": 7.2}.get(main, 13.2 if len(main) == 7 else 15.0)
        s.put(words(main, "reg++", 2.55, KEYINK, k, width), w / 2 - (4.0 if jp else 0), 3.4, "m")
        if jp:
            s.put(words(jp, "jp600", 2.2, KEYINK, k, 5.4), w / 2 + 5.4, 3.4, "m")
    return s.im


ARROWS = {"l": "文節縮", "r": "文節伸", "u": "前候補群", "d": "次候補群"}


def arrow(way, w, h, k):
    """Print of one cursor key on its w x h mm box."""
    s = Sheet(w, h, k, GREY)
    c, a, b = 0.6, 4.6, 5.0
    v = {"l": ([(a + 4.4, h / 2 + b), (a, h / 2), (a + 4.4, h / 2 - b)], (w - 14.6, h / 2 - 1.2)), "r": ([(w - a - 4.4, h / 2 + b), (w - a, h / 2), (w - a - 4.4, h / 2 - b)], (14.6, h / 2 - 1.2)),
         "u": ([(w / 2 - 5.6, h - 8.0), (w / 2, h - 3.8), (w / 2 + 5.6, h - 8.0)], (w / 2, 7.6)), "d": ([(w / 2 - 5.6, 8.0), (w / 2, 3.8), (w / 2 + 5.6, 8.0)], (w / 2, h - 10.0))}[way]  # fmt: skip
    s.put(shapes([], w, h, KEYINK, k, lines=[(v[0], c)]), 0, 0)
    s.put(words(ARROWS[way], "jp600", 2.3, KEYINK, k), *v[1], "m")
    return s.im


ARROW_BOX = {"l": (32.4, 25.0), "r": (32.4, 25.0), "u": (26.0, 23.0), "d": (26.0, 21.0)}


def key_atlas(path):
    k = 10.0
    at = art.Atlas(2048, 2048, bg=(255, 255, 255, 255), pad=4)
    r = at.add(art.Image.new("RGBA", (12, 12), (255, 255, 255, 255)))
    white = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    r = at.add(art.Image.new("RGBA", (12, 12), GREY))
    grey = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) * 2
    made = {"grey": grey}
    for name, group, top in (("keys", keys(), TOP), ("fkeys", fkeys(), (1.7, 3.6))):
        pics = [None if q[6][0] == "pause" else legend(q[0], q[4] - top[0], q[5] - top[1], q[6], k) for q in group]
        rects = [white] * len(pics)
        for i in sorted((i for i, p in enumerate(pics) if p), key=lambda i: -pics[i].height):
            rects[i] = at.add(pics[i])
        made[name] = rects
    made["arrows"] = {w: at.add(arrow(w, *b, k)) for w, b in ARROW_BOX.items()}
    s = Sheet(20.4, 8.4, 14.0, GREY)
    s.put(words("PAUSE", "reg++", 2.9, KEYINK, 14.0, 12.6), 10.2, 2.9, "m")
    made["oval"] = at.add(s.im)
    at.im.convert("RGB").save(path)
    return {"white": white, **made}


# --- raised letters and the underside ------------------------------------------------------------

EDGE = (132, 139, 144)  # raised letters of the lower half catch the light
DARK = (10, 11, 12)
# prints on the underside: name, middle x, y (from behind the machine, rear edge up)
UNDER = (("u_vent", 148.5, 163.5), ("u_vent", 74.0, 163.5), ("u_grid1", -129.5, 150.5), ("u_grid2", -175.0, 150.5), ("u_grid3", -183.0, 60.0), ("u_battery", -149.5, 61.0), ("u_ring", 0.0, 102.0), ("u_plate", 110.0, 79.5), ("u_rating", 110.0, 37.0))


def port_names(k):
    """Raised names on the socket panel, seen from behind. OUT, IN and the bracket under them can be read in the photos;
    the other names are an ESTIMATE from their length."""
    above, below = Sheet(28, 3, k), Sheet(150, 4, k)  # middles at x 110.5 and 106, lower edges at 27.4 and 3.0
    for w, x in (("OUT", 120), ("IN", 101)):
        above.put(words(w, "reg+", 2.4, EDGE, k), 124.5 - x, 0.2, "m")
    for w, font, h, x in (("MIDI", "reg+", 2.2, 110.5), ("S映像出力", "jp500", 2.4, 166), ("RGB出力", "jp500", 2.4, 144), ("プリンタ", "jp500", 2.3, 52)):
        below.put(words(w, font, h, EDGE, k), 181 - x, 0.6, "m")
    for x0, x1 in ((126, 116), (105, 95)):
        below.rect(181 - x0, 1.6, 181 - x1, 2.0, EDGE)
    return above.im, below.im


def raised(rows, w, h, k, color=(156, 163, 168)):
    """Letters of the case's own colour: a light upper edge and a dark lower one. rows are (text, font, height, x, y, width)."""
    s = Sheet(w, h, k)
    for d, c in ((-0.18, (52, 56, 60)), (0.0, color)):
        for t, font, size, x, y, wide in rows:
            s.put(words(t, font, size, c, k, wide), x, y + d, "m")
    return s.im


def slits(w, h, boxes, k, r=0.6):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*DARK, 0))
    d = art.ImageDraw.Draw(im)
    for x0, y0, x1, y1 in boxes:
        d.rounded_rectangle((x0 * k, (h - y1) * k, x1 * k, (h - y0) * k), radius=r * k, fill=(*DARK, 255))
    return im


def sunk(w, h, k, extra=()):
    """Outline of a shallow step: dark at its rear edge, light at its front one."""
    s = Sheet(w, h, k)
    dark, light = (38, 41, 44), (98, 104, 109)
    for x0, y0, x1, y1, c in ((0, h - 0.6, w, h, dark), (0, 0, 0.4, h, dark), (0, 0, w, 0.4, light), (w - 0.4, 0, w, h, light), *extra):
        s.rect(x0, y0, x1, y1, c)
    return s


def underside(k):
    """Everything on the underside that is a hole, a step or a raised letter: name -> (picture, height in mm)."""
    pics = {"u_vent": (slits(55, 47, [(1 + i * 7.3, y, 3.2 + i * 7.3, y + 21) for i in range(8) for y in (1, 25)], k), 47.0)}
    # grids of small holes, seen from below: the left column lies at the larger x; the middle one has a stepped front edge
    rows = lambda j: j * 6.4 + 2.6 * (j // 2)  # noqa: E731
    hole = lambda x, y: (x, y, x + 1.9, y + 3.8)  # noqa: E731
    pics["u_grid1"] = (slits(46, 62, [hole(1 + i * 7.0, 57 - rows(j)) for i in range(7) for j in range(8) if j < 5 + (3 if i > 3 else 0) and not (i == 3 and j == 0)], k), 62.0)
    pics["u_grid2"] = (slits(30, 57, [hole(1 + i * 5.0, 52 - rows(j)) for i in range(6) for j in range(7)], k), 57.0)
    pics["u_grid3"] = (slits(23, 41, [hole(1 + i * 6.4, 36 - rows(j)) for i in range(4) for j in range(5)], k), 41.0)
    line, s = (38, 41, 44), Sheet(28, 95, k)  # lid of the battery bay with its latch
    for x0, y0, x1, y1 in ((8.5, 0, 28, 95), (0.5, 35, 9, 59)):
        s.rect(x0, y0, x1, y1, line)
        art.ImageDraw.Draw(s.im).rectangle(((x0 + 0.5) * k, (95 - y1 + 0.5) * k, (x1 - 0.5) * k, (95 - y0 - 0.5) * k), fill=(0, 0, 0, 0))
    pics["u_battery"] = (s.im, 95.0)
    im = art.Image.new("RGBA", (22 * 12, 22 * 12), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.ellipse((6, 6, 257, 257), outline=(38, 41, 44, 255), width=8)
    d.arc((12, 12, 251, 251), 20, 160, fill=(98, 104, 109, 255), width=5)
    pics["u_ring"] = (im, 22.0)
    pics["u_plate"] = (sunk(68, 35, k).im, 35.0)
    s = sunk(68, 34, 11)
    text = [("Panasonic", "bold+", 4.0, 20, 26.8, 29), ("パーソナルコンピュータ", "jp500", 2.6, 26.5, 22.6, 35), ("MODEL NO. FS-A1GT", "reg+", 3.1, 25, 17.9, 39), ("電源入力", "jp500", 2.6, 13, 11.8, 12),
            ("AC 100V 50/60Hz 22W", "reg+", 2.6, 41, 12.0, 37), ("松下電器産業株式会社", "jp500", 3.4, 33.5, 5.8, 35), ("Made in Japan", "reg+", 2.1, 34, 2.4, 17), ("VCCI", "bold", 4.4, 57.5, 26.2, 8.6)]  # fmt: skip
    s.put(raised(text, 68, 34, 11), 0, 0)
    s.put(shapes([], 57, 5, (150, 157, 162), 11, lines=[([(0.2, 0.2), (56.8, 0.2), (56.8, 4.8), (0.2, 4.8), (0.2, 0.2), (1, 0.2)], 0.2)]), 5.4, 10.8)
    for w, h in ((14.4, 9.8), (11.4, 7.0)):  # two rounded frames round VCCI
        ring = geo.rrect(w - 0.4, h - 0.4, 1.2, 4, w / 2, h / 2)
        s.put(shapes([], w, h, (150, 157, 162), 11, lines=[([*ring, *ring[:2]], 0.2)]), 57.5 - w / 2, 28.2 - h / 2)
    pics["u_rating"] = (s.im, 34.0)
    im = art.Image.new("RGBA", (96, 96), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    d.ellipse((2, 2, 93, 93), fill=(*DARK, 255))
    d.ellipse((24, 24, 71, 71), fill=(112, 114, 112, 255))
    for box in ((44, 30, 51, 65), (30, 44, 65, 51)):
        d.rectangle(box, fill=(24, 24, 25, 255))
    pics["u_screw"] = (im, 7.0)
    return pics


def switch_marks(k):
    """Raised 切 (rear) and 入 (front) over the power switch, each with its position mark, and 電源 beside the knob."""
    light = (158, 165, 170)
    s = Sheet(14, 6.6, k)
    s.put(raised([("切", "jp600", 3.0, 2.6, 3.2, None), ("入", "jp600", 3.0, 11.2, 3.2, None)], 14, 6.6, k, light), 0, 0)
    line = [([(1.0, 0.3), (4.2, 0.3), (4.2, 1.6), (1.0, 1.6), (1.0, 0.3), (2, 0.3)], 0.35), ([(9.6, 0.5), (11.2, 0.5), (11.2, 1.7), (12.8, 1.7)], 0.35)]
    s.put(shapes([], 14, 2.4, light, k, lines=line), 0, 0)
    return s.im, raised([("電源", "jp600", 3.0, 4.6, 0.4, None)], 9.2, 3.6, k, light)


# --- everything ----------------------------------------------------------------------------------


def artwork(a, tv, tvswatch):
    out = key_atlas(f"{a}/fsa1gt_keys.png")
    k = 16.0
    pics = dict(tv)
    pics |= {"gt": (gt(k), 20.0), "lens": (lens(k), LENS_AT[3] - LENS_AT[1]), "switches": (switches(k), PANEL_AT[3] - PANEL_AT[1]), "lidR": (lid_right(k), 15.4), "lidL": (lid_left(k), 16.0),
             "fdd": (fdd(k), 14.4), "badge": (view_badge(k), 17.8), "notice": (notice(k), 29.5), "panasonic": (heavy(words("Panasonic", "bold", 7.3, GOLD, k, 47.2)), 7.3)}  # fmt: skip
    pics["svideo"] = (ports.face_art(9.6, 9.6, [(x, z, 0.55) for x, z in ((-2.4, 0.9), (2.4, 0.9), (-1.4, -1.9), (1.4, -1.9))], [(0, 3.1, 2.4, 1.0, (6, 6, 7))], bg=(58, 58, 62)).convert("RGBA"), 9.6)
    pics |= {n: (table(n, k), 11.0) for n in TABLES}
    (on, power), (above, below) = switch_marks(k), port_names(k)
    pics |= {"onoff": (on, 6.6), "power": (power, 3.6), "ports1": (above, 3.0), "ports2": (below, 4.0), **underside(8.0)}
    pics |= {f"port{i}": (words(f"PORT {i}", "bold", 2.4, EDGE, k, 9.6), 2.4) for i in (1, 2)}
    at = art.Atlas(4096, 3072)
    out["swatch"] = {}
    for n, c in {**SWATCH, **tvswatch}.items():
        u0, v0, u1, v1 = at.add(art.Image.new("RGBA", (18, 18), c))
        out["swatch"][n] = ((u0 + u1) / 2, (v0 + v1) / 2)
    for n, (pic, h) in sorted(pics.items(), key=lambda q: -q[1][0].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/fsa1gt_decals.png")
    out["h"] = {n: h for n, (_, h) in pics.items()}
    return out
