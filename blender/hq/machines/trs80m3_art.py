"""Artwork of the TRS-80 Model III, all of it drawn: name plate, key legends, labels, first picture of TRSDOS.
Sources: trs80m3.sources.md. Millimetres, y down inside a picture.

HQ_FONTS: Michroma (the wide face of the plates), M PLUS Rounded 1c Bold (body of the Radio Shack lettering)."""

import os

import art

from machines import vt100_font as pen

BLACK, CREAM, WHITE = (28, 29, 32), (226, 218, 192), (238, 238, 232)
SILVER, PURPLE = (196, 196, 192), (58, 42, 74)
PPM = 12
pen.G["\u2081"] = (1.9, [[(0.1, 4.7), (1.3, 6), (1.3, 0)]])  # the one of these keys has a flag
TOP = (6.2, 5.4)  # how much narrower a cap is on top
U = 19.05

# plain colours, folded into one opaque sheet
SWATCH = {
    "black": "#1b1c1e", "rubber": "#161617", "cable": "#17181a", "lamp": "#7a1512", "cordgrey": "#b9b7a8", "strap": "#33363a",
    "brass": "#a98f55", "gold": "#b8954a", "dark": "#141517", "pcb": "#23603c", "orange": "#ee6a1c", "white": "#d8d6cc",
    "stop": "#73756f", "socket": "#232326", "blade": "#c9c4b4", "zinc": "#8e918f",
}  # fmt: skip


def layout():
    """Every key: x and v (its lower edge up the slope), width, tone, legends (upper, lower)."""
    v = [92.9, 73.85, 54.8, 35.75]
    out = []

    def run(x, row, names, w=U):
        for n in names:
            out.append((x, v[row], w, n))
            x += w
        return x

    run(-188.5, 0, ["!1", '"2', "#3", "$4", "%5", "&6", "'7", "(8", ")9", "0", "*:", "=-", "BREAK"])
    run(-198.1, 1, ["up", *"QWERTYUIOP@", "left", "right"])
    x = run(-193.4, 2, ["down", *"ASDFGHJKL", "+;"])
    x = run(x, 2, ["ENTER"], 2 * U)
    run(x, 2, ["CLEAR"])
    x = run(-193.4, 3, ["SHIFT"], 1.5 * U)
    x = run(x, 3, [*"ZXCVBNM", "<,", ">.", "?/"])
    run(x, 3, ["SHIFT"], 1.5 * U)
    for r, names in enumerate(("789", "456", "123", ("0", ".", "ENTER"))):
        run(93.6, r, names)
    return out


def tone(name):
    return "cream" if name == "ENTER" else "black"


def key_art(name, w, h):
    name = name.replace("1", "\u2081")
    bg, ink = (CREAM, (22, 21, 20)) if name == "ENTER" else (BLACK, WHITE)
    m, c = w / 2, h / 2
    if name in ("up", "down", "left", "right"):
        items = [("a", name[0], m, c, 4.9)]
    elif name == "ENTER":
        items = [("w", name, m, c + 1.05, 2.9 if w > 20 else 2.1)]
    elif len(name) > 2:
        items = [("w", name, m, c + 1.1, 2.9 if name == "SHIFT" else 2.0)]
    elif name == "0":
        items = [("w", "0", m, c + 2.3, 4.6)]
    elif len(name) == 2:
        items = [("w", name[0], m, c - 0.7, 3.4), ("w", name[1], m, c + 4.3, 3.6)]
        if name[1] == "-":  # it stands low, as an underline does
            items[1] = ("w", "-", m, c + 5.0, 3.6)
    elif name == ".":
        items = [("w", ".", m, c + 0.4, 5.4)]
    else:
        items = [("w", name, m, c + 2.3, 4.6)]
    if name == "ENTER":  # dark on cream: drawn heavier, or the light round it eats the strokes
        k = PPM * 4
        im = art.Image.new("RGB", (round(w * k), round(h * k)), bg)
        _, word, cx, base, cap = items[0]
        pen.draw(art.ImageDraw.Draw(im), word, cx, base, cap, k, ink, 0.23)
        return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)
    im = pen.face(w, h, items, PPM, bg, ink)
    if name == "0":
        d = art.ImageDraw.Draw(im)
        d.line(
            [((m - 1.9) * PPM, (c + 2.7) * PPM), ((m + 1.9) * PPM, (c - 2.7) * PPM)], fill=ink, width=round(0.45 * PPM)
        )
    return im


def keys(a):
    at = art.Atlas(2048, 1024, bg=(*BLACK, 255), pad=5)
    out = {"rects": []}
    for n, c in (("black", BLACK), ("cream", CREAM)):
        r = at.add(art.Image.new("RGB", (24, 24), c))
        out[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    done = {}
    for _, _, w, name in layout():
        if (name, w) not in done:
            done[name, w] = at.add(key_art(name, w - TOP[0], U - TOP[1]))
        out["rects"].append(done[name, w])
    at.im.convert("RGB").save(f"{a}/trs_keys.png")
    return out


# --- plates ----------------------------------------------------------------------


def fnt(name, px):
    return art.ImageFont.truetype(os.path.join(os.environ.get("HQ_FONTS", ""), name), round(px))


class Sheet:
    """A plate drawn three times too large; mm, y down."""

    def __init__(self, w, h, bg, ppm=PPM):
        self.w, self.h, self.k, self.ppm = w, h, ppm * 3, ppm
        self.im = art.Image.new("RGB", (round(w * self.k), round(h * self.k)), bg)
        self.d = art.ImageDraw.Draw(self.im)

    def box(self, x0, y0, x1, y1, fill, r=0.0, line=None, wd=0.2):
        k = self.k
        self.d.rounded_rectangle((x0 * k, y0 * k, x1 * k, y1 * k), r * k, fill=fill, outline=line, width=round(wd * k))

    def text(self, s, x, base, cap, ink, w=None, anchor="ls", font="Michroma.ttf", fat=0.0):
        """`cap` is the height of a capital; `w` squeezes the line to that width."""
        k = self.k
        f = fnt(font, 100)
        up = -f.getbbox("H", anchor="ls")[1]
        f = fnt(font, cap * k * 100 / up)
        b = f.getbbox(s, anchor="ls")
        pic = art.Image.new("L", (b[2] - b[0] + 8, b[3] - b[1] + 8), 0)
        art.ImageDraw.Draw(pic).text(
            (4 - b[0], 4 - b[1]), s, font=f, fill=255, stroke_width=round(fat * cap * k), stroke_fill=255, anchor="ls"
        )
        if w:
            pic = pic.resize((max(1, round(w * k)), pic.height), art.Image.LANCZOS)
        x0 = x * k - {"l": 0, "m": pic.width / 2, "r": pic.width}[anchor[0]]
        self.im.paste(ink, (round(x0), round(base * k + b[1] - 4)), pic)

    def done(self):
        return self.im.resize((round(self.w * self.ppm), round(self.h * self.ppm)), art.Image.LANCZOS)


def radio_shack(s, x, base, cap, w, ink):
    """The shop's lettering: heavy round letters, an i without its dot, and an S like the long s of old print: a slanted
    stem from the line to the height of the h, with a hook at each end."""
    s.text("Rad\u0131o", x, base, cap, ink, w * 0.475, font="MPLUSRounded1c-Bold.ttf", fat=0.045)
    s.text("hack", x + w * 0.655, base, cap, ink, w * 0.345, font="MPLUSRounded1c-Bold.ttf", fat=0.045)
    k, p = s.k, []
    q = [
        (0.655, 0.80),
        (0.645, 0.93),
        (0.612, 0.93),
        (0.594, 0.72),
        (0.578, 0.30),
        (0.560, 0.10),
        (0.528, 0.07),
        (0.514, 0.17),
    ]
    q = [q[0], *q, q[-1]]
    for i in range(1, len(q) - 2):
        for j in range(12):
            u = j / 12
            c = [
                0.5 * (2 * B + (C - A) * u + (2 * A - 5 * B + 4 * C - D) * u * u + (3 * B - A - 3 * C + D) * u**3)
                for A, B, C, D in zip(*q[i - 1 : i + 3], strict=True)
            ]
            p.append(((x + c[0] * w) * k, (base - c[1] * cap) * k))
    t = 0.215 * cap * k
    s.d.line(p, fill=ink, width=round(t), joint="curve")
    for q in p:
        s.d.ellipse((q[0] - t / 2, q[1] - t / 2, q[0] + t / 2, q[1] + t / 2), fill=ink)


def badge():
    """Name plate, 143.5 x 14.5 mm: brushed brass-coloured metal, black rim, two black fields."""
    import random

    rng = random.Random(3)
    s = Sheet(143.5, 14.5, (20, 20, 20))
    s.box(1.3, 1.3, 142.2, 13.2, (206, 196, 160))
    for _ in range(420):
        y, x, t = rng.uniform(1.3, 13.2), rng.uniform(1.3, 120), rng.randint(-9, 9)
        s.d.line(
            [(x * s.k, y * s.k), (min(142.2, x + rng.uniform(20, 70)) * s.k, y * s.k)],
            fill=(206 + t, 196 + t, 160 + t),
            width=2,
        )
    s.box(3.5, 3.2, 52.0, 11.3, (22, 22, 22), 0.8)
    s.box(91.0, 3.2, 140.0, 11.3, (22, 22, 22), 0.8)
    radio_shack(s, 9.8, 9.6, 4.7, 36.0, (232, 230, 220))
    s.text("TRS-80", 69.8, 8.9, 2.9, (20, 19, 17), 22.0, "ms", fat=0.05)
    s.text("MODEL III", 115.5, 6.3, 1.75, (232, 230, 220), 18.5, "ms", fat=0.03)
    s.text("MICROCOMPUTER", 115.5, 9.9, 1.75, (232, 230, 220), 35.0, "ms", fat=0.03)
    return s.done()


def rating():
    """Label under the machine, 167 x 44 mm. The serial number stays blank."""
    s = Sheet(167, 44, SILVER, 7)
    s.box(7, 2.5, 160, 28, PURPLE, 0.6)
    s.box(9.5, 4.5, 63, 26.2, SILVER, 2)
    s.box(103.5, 4.5, 157.5, 26.2, SILVER, 2)
    radio_shack(s, 12, 9.8, 3.9, 34, PURPLE)
    s.text("CATALOG NO. 26-1066", 12, 15.6, 1.75, PURPLE, 46)
    s.text("SERIAL NO.", 12, 21.6, 1.75, PURPLE, 21)
    s.text("TRS-80", 83, 9.8, 3.2, SILVER, 28, "ms", fat=0.04)
    for t, y, w in (("MODEL III", 16.8, 24), ("MICRO", 20.6, 19), ("COMPUTER", 24.6, 31)):
        s.text(t, 83, y, 2.2, SILVER, w, "ms", fat=0.03)
    for i, (t, q) in enumerate((("VOLTAGE", "120V"), ("FREQUENCY", "60Hz"), ("VOLT AMPS", "102 VA"))):
        y = 11.8 + i * 3.6
        s.text(t, 105.5, y, 1.5, PURPLE, 3.0 + 1.95 * len(t))
        s.text(q, 156, y, 1.5, PURPLE, 1.9 * len(q), "rs")
        s.d.line([(128 * s.k, (y - 0.5) * s.k), (143 * s.k, (y - 0.5) * s.k)], fill=(110, 100, 116), width=4)
    for t, x, y, w in (("CUSTOM MANUFACTURED IN U.S.A. BY RADIO SHACK", 8, 31.8, 73), ("A DIVISION OF TANDY CORPORATION  FT WORTH, TX 76102", 8, 35.2, 73),
                       ("WARNING: NO USER SERVICEABLE PARTS INSIDE THIS UNIT.", 86, 31.3, 73), ("REFER SERVICING TO A RADIO SHACK COMPUTER CENTER.", 86, 34.4, 70)):  # fmt: skip
        s.text(t, x, y, 1.15, PURPLE, w, fat=0.02)
    s.box(83.3, 28.6, 83.6, 36.6, PURPLE)
    s.box(3, 38, 164, 42.4, PURPLE)
    s.text(
        "REFER TO THE USER'S MANUAL FOR WARRANTIES AND LIMIT OF RADIO SHACK LIABILITIES",
        83.5,
        40.8,
        1.2,
        SILVER,
        112,
        "ms",
        fat=0.02,
    )
    return s.done()


def warranty():
    s = Sheet(49, 27, PURPLE, 7)
    for i, t in enumerate(("OPENING CASE WILL VOID", "WARRANTY. SEE OWNER'S", "MANUAL FOR WARRANTY", "INFORMATION.")):
        s.text(t, 5, 7.6 + i * 4.6, 1.9, (222, 218, 224), 1.72 * len(t), fat=0.05)
    return s.done()


def ram():
    s = Sheet(17, 20.7, (206, 204, 196))
    s.box(1.3, 1.1, 15.7, 19.4, (196, 192, 180), 1.6, (40, 40, 40), 0.28)
    s.text("48K", 8.5, 8.9, 3.0, (34, 32, 30), 10.6, "ms", fat=0.05)
    s.text("RAM", 8.5, 14.4, 2.4, (34, 32, 30), 9.4, "ms", fat=0.03)
    return s.done()


def fingers(w, n, pitch=2.54, h=9.0):
    """Edge of a circuit board with its tinned contacts, seen face on."""
    s = Sheet(w, h, (36, 92, 58))
    for i in range(n):
        x = w / 2 + (i - (n - 1) / 2) * pitch
        s.box(x - 0.8, 0.6, x + 0.8, h, (192, 192, 186))
    return s.done()


# --- first picture --------------------------------------------------------------

# the usual 5 x 7 signs of a character generator: five columns, lowest bit at the top
DOTS = {k: bytes.fromhex(v) for k, v in {
    " ": "0000000000", "(": "001c224100", ")": "0041221c00", ",": "0050300000", "-": "0808080808", ".": "0060600000", "=": "1414141414",
    "0": "3e5149453e", "1": "00427f4000", "2": "4261514946", "3": "2141454b31", "4": "1814127f10", "8": "3649494936", "9": "064949291e",
    "A": "7e1111117e", "C": "3e41414122", "D": "7f4141221c", "E": "7f49494941", "I": "00417f4100", "J": "2040413f01", "K": "7f08142241",
    "L": "7f40404040", "M": "7f020c027f", "N": "7f0408107f", "O": "3e4141413e", "P": "7f09090906", "R": "7f09192946", "S": "4649494931",
    "T": "01017f0101", "U": "3f4040403f", "W": "3f4038403f", "Y": "0708700807", "a": "2054545478", "b": "7f48444438", "c": "3844444420",
    "d": "384444487f", "e": "3854545418", "f": "087e090102", "g": "0c5252523e", "h": "7f08040478", "i": "00447d4000", "l": "00417f4000",
    "m": "7c04180478", "n": "7c08040478", "o": "3844444438", "p": "7c14141408", "r": "7c08040408", "s": "4854545420", "t": "043f444020",
    "u": "3c4040207c", "v": "1c2040201c", "w": "3c4030403c", "y": "0c5050503c", "z": "4464544c44",
}.items()}  # fmt: skip
SCREEN = (1024, 768)  # 512 x 192 dots of the machine, each 2 x 4


def picture():
    """TRSDOS 1.3 after it has started, on the machine's own grid: 64 x 16 characters of 8 x 12 dots, blocks of 4 x 4."""
    im = art.Image.new("L", (512, 192), 0)
    d = art.ImageDraw.Draw(im)

    def block(x0, y0, x1, y1, v=255):  # in the 128 x 48 blocks, ends included
        d.rectangle((x0 * 4, y0 * 4, x1 * 4 + 3, y1 * 4 + 3), fill=v)

    def say(s, col, row):
        for i, c in enumerate(s):
            for q, bits in enumerate(DOTS[c]):
                for r in range(8):
                    if bits >> r & 1:
                        im.putpixel(((col + i) * 8 + 1 + q, row * 12 + 2 + r), 255)

    for x0, y0, x1, y1 in ((43, 1, 84, 1), (43, 1, 44, 17), (83, 1, 84, 17), (45, 2, 46, 2), (81, 2, 82, 2), (45, 16, 46, 16), (81, 16, 82, 16), (43, 17, 84, 17),
                           (42, 18, 85, 18), (41, 20, 86, 20), (40, 21, 87, 21), (40, 24, 87, 24), (40, 22, 42, 23), (85, 22, 87, 23), (42, 25, 43, 25), (84, 25, 85, 25)):  # fmt: skip
        block(x0, y0, x1, y1)
    for i, x in enumerate(range(44, 84)):  # keys
        for y in (22, 23):
            if (i + y) % 2:
                block(x, y, x, y)
    say("TRSDOS", 29, 2)
    say("MODEL III", 27, 4)
    for r, t in ((9, "TRS-80 Model III TRSDOS version 1.3  Wed Jul  1, 1981"), (10, "48K System, Number of Drives = 2"), (11, "(c)(p) 1980 TANDY CORPORATION. All rights reserved."),
                 (12, "Unauthorized reproduction of this software is prohibited"), (13, "and is in violation of United States copyright law."), (14, "TRSDOS Ready"), (15, " " + "." * 62)):  # fmt: skip
        say(t, 0, r)
        d.rectangle((0, 180, 7, 189), fill=255)  # cursor
    big = im.resize(SCREEN, art.Image.NEAREST)
    from PIL import ImageFilter

    glow = big.filter(ImageFilter.GaussianBlur(5))
    out = art.Image.new("RGB", SCREEN, (6, 8, 9))
    out.paste((40, 58, 70), (0, 0), glow.point(lambda p: p // 2))
    out.paste((206, 232, 255), (0, 0), big.filter(ImageFilter.GaussianBlur(0.7)))
    return out


# --- all --------------------------------------------------------------------------


def cross():
    im = art.Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    for b in ((8, 26, 56, 38), (26, 8, 38, 56)):
        d.rectangle(b, fill=(18, 18, 18, 255))
    return im


def artwork(a):
    out = {"keys": keys(a)}
    at = art.Atlas(2048, 1024, bg=(120, 120, 118, 255), pad=6)
    for n, im in (
        ("badge", badge()),
        ("rating", rating()),
        ("warranty", warranty()),
        ("ram", ram()),
        ("edge50", fingers(70, 25)),
        ("edge34", fingers(47, 17)),
    ):
        out[n] = (at.add(im), im.width / im.height)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/trs_plates.png")
    at = art.Atlas(512, 256, pad=6)
    word = Sheet(24, 4.6, (0, 0, 0), 14)
    word.text("CASSETTE", 12, 3.5, 2.5, (255, 255, 255), 22, "ms", fat=0.04)
    ink = art.Image.new("RGBA", word.done().size, (226, 226, 222, 0))
    ink.putalpha(word.done().convert("L"))
    for n, im in (("cassette", ink), ("cross", cross())):
        out[n] = (at.add(im), im.width / im.height)
    at.im.save(f"{a}/trs_decals.png")
    return out


if __name__ == "__main__":  # PYTHONPATH=blender/hq python3 -m machines.trs80m3_art: writes the picture beside this file
    picture().save(os.path.join(os.path.dirname(os.path.abspath(__file__)), "trs80m3_screen.webp"), quality=90)
