"""Printed matter of the VT52, all drawn: the two word marks, plates, crib under the base, key legends, sheet holes.
See vt52.sources.md for what each was traced from."""

import math

import art
import keyboard as kb
from machines import vt100_font as vf
from machines.vt100_art import canvas, digital, put, screw, word

U = kb.U
TOPCUT = (6.0, 6.6)
CAP = {"a": (35, 36, 41), "b": (24, 82, 142), "c": (203, 53, 54)}  # black, blue, red mouldings
LEGEND = (232, 231, 226)
PALE = (222, 222, 226)
INK = (30, 30, 32)
BOLD = "Helvetica:bold"


# --- key legends --------------------------------------------------------------------


def _extra():
    """Glyphs the VT100 set lacks: a barred zero, parentheses of a word."""
    vf.G["\u00d8"] = (3.9, [[(1.95, 3, 1.95, 3, 0, 360)], [(0.1, -0.5), (3.8, 6.5)]])
    vf.G["\u00a6"] = (0.2, [[(0.1, -0.6), (0.1, 2.3)], [(0.1, 3.7), (0.1, 6.6)]])


def keys():
    """x in mm from the middle of the case, y from the middle of the top row toward the typist."""
    out = []

    def add(x, r, items=(), w=1.0, tone="a"):
        mid = (w * U - TOPCUT[0]) / 2
        its = [(i[0], i[1], mid + i[2], *i[3:]) for i in items]
        out.append(kb.Key(x - w * U / 2, (r - 1.5) * U, w * U, U, its, tone, r, 0.7))

    def one(c, cap=5.0, y=8.0):
        return [("w", c, 0, y, cap)]

    def two(a, b):
        return [("w", a, 0, 4.9, 3.5), ("w", b, 0, 9.9, 3.5)]

    def words(*w, cap=2.45):
        if len(w) == 1:
            return [("w", w[0], 0, 6.2, cap)]
        return [("w", w[0], 0, 4.3, cap), ("w", w[1], 0, 7.7, cap)]

    x = -196.0
    add(x - U, 1, words("ESC", "(SEL)"), tone="c")
    for i, (a, b) in enumerate(zip("!@#$%^&*()_+~", "1234567890-=`", strict=True)):
        add(x + i * U, 1, two(a, b))
    add(x + 13 * U, 1, words("BACK", "SPACE"), tone="b")
    add(x + 14 * U, 1, words("BREAK"), tone="c")
    x = -186.5
    add(x - 1.25 * U, 2, words("TAB"), 1.5, "b")
    for i, c in enumerate("QWERTYUIOP"):
        add(x + i * U, 2, one(c))
    add(x + 10 * U, 2, two("]", "["))
    add(x + 11 * U, 2, two("\u00a6", "\\"))
    add(x + 12 * U, 2, words("LINE", "FEED"), tone="b")
    add(x + 13 * U, 2, words("DELETE", cap=2.2), tone="b")
    x = -181.7
    add(x - 2 * U, 3, words("CTRL"), tone="c")
    add(x - U, 3, words("CAPS", "LOCK"), tone="b")
    for i, c in enumerate("ASDFGHJKL"):
        add(x + i * U, 3, [("w", "BELL", 0, 3.9, 2.4), ("w", "G", 0, 9.3, 4.2)] if c == "G" else one(c))
    add(x + 9 * U, 3, two(":", ";"))
    add(x + 10 * U, 3, two('"', "'"))
    add(x + 11 * U, 3, two("}", "{"))
    add(x + 12.5 * U, 3, words("RETURN"), 2, "b")
    x = -172.2
    add(x - 2.5 * U, 4, words("SCROLL", cap=2.3), tone="c")
    add(x - 1.25 * U, 4, words("SHIFT"), 1.5, "b")
    for i, c in enumerate("ZXCVBNM"):
        add(x + i * U, 4, one(c))
    for i, (a, b) in enumerate(("<,", ">.", "?/"), 7):
        add(x + i * U, 4, two(a, b))
    add(x + 10.25 * U, 4, words("SHIFT"), 1.5, "b")
    add(x + 11.5 * U, 4, words("REPEAT", cap=2.2), tone="b")
    add(x + 12.5 * U, 4, words("COPY"), tone="c")
    add(-90.7, 5, (), 9, "b")
    x = 102.2
    for i, tone in enumerate("bca"):
        add(x + i * U, 1, (), tone=tone)
    for r, way in enumerate("udrl", 1):
        add(x + 3 * U, r, [("a", way, 0, 5.4, 5.2)])
    for r, line in enumerate(("789", "456", "123"), 2):
        for i, c in enumerate(line):
            add(x + i * U, r, one(c, 5.6, 8.6))
    add(x + 0.5 * U, 5, one("\u00d8", 5.6, 8.6), 2)
    add(x + 2 * U, 5, one(".", 5.6, 7.0))
    add(x + 3 * U, 5, words("ENTER"))
    return out


def key_atlas(path):
    _extra()
    ks = keys()
    at = art.Atlas(2048, 1024, bg=(*CAP["a"], 255), pad=3)
    white = {}
    for t, c in CAP.items():
        b = at.add(art.Image.new("RGB", (20, 20), c))
        white[t] = ((b[0] + b[2]) / 2, (b[1] + b[3]) / 2) * 2
    rects = [at.add(vf.face(k.w - TOPCUT[0], k.h - TOPCUT[1], k.items, 9.6, CAP[k.tone], LEGEND)) if k.items else white[k.tone]
             for k in ks]
    at.im.convert("RGB").save(path)
    return {"white": white, "rects": rects}


# --- word marks ---------------------------------------------------------------------


def _arc(cx, cy, r, a, b, n=48, ry=None):
    t = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
    return [(cx + r * math.cos(q), cy - (ry or r) * math.sin(q)) for q in t]


def decscope(ppm=30):
    """Geometric lower case; the unit is the x-height, 175 px of the close-up. 1360 of them make 56 mm."""
    k = 56 / 1360 * ppm * 3
    im = art.Image.new("RGBA", (round(1380 * k), round(300 * k)), (*PALE, 0))
    d = art.ImageDraw.Draw(im)
    pen, r, cy = 38, 68, 150

    def ln(*p, w=pen):
        d.line([((x + 10) * k, y * k) for x, y in p], fill=(*PALE, 255), width=round(w * k), joint="curve")

    ring = lambda cx: ln(*_arc(cx, cy, r, 0, 366))  # noqa: E731
    base, xs = cy + 87, cy - 87
    ring(87)
    ln((165, base - 240), (165, base))
    ln((197, cy + 4), (344, cy + 4), w=30)
    ln(*_arc(270, cy, r, 0, 318))
    ln(*_arc(447, cy, r, 38, 322))
    s = [*_arc(603, cy - 34, 54, 34, 270, ry=34), *_arc(603, cy + 34, 57, 90, -146, ry=34)]
    ln(*s)
    ln(*_arc(757, cy, r, 38, 322))
    ring(910)
    ln((1024, xs + 6), (1024, base + 62))
    ring(1093)
    ln((1202, cy + 4), (1345, cy + 4), w=30)
    ln(*_arc(1272, cy, r, 0, 318))
    return im.resize((im.width // 3, im.height // 3), art.Image.LANCZOS)


def wordmark(ppm=30):
    return digital(round(10.7 * ppm), PALE, (56, 57, 64))


# --- plates -------------------------------------------------------------------------


def switch(ppm=14):
    """65 x 34 mm reversible plate; its slot shows the slide switch."""
    im = canvas(65, 34, ppm, (44, 45, 52, 255))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((1, 1, im.width - 2, im.height - 2), 3.4 * ppm, outline=(84, 84, 90, 255), width=3)
    pale = (205, 205, 208)
    put(im, word("OFF", 3.1, ppm, pale), 16, 16.4, ppm, "c")
    put(im, word("ON", 3.1, ppm, pale), 51, 16.4, ppm, "c")
    put(im, word("UNSCREW AND REVERSE FOR 220V", 1.75, ppm, pale), 33, 22.6, ppm, "c")
    put(im, word("240 VAC 50/60 Hz 0.5a", 2.9, ppm, pale), 33, 28.0, ppm, "c")
    d.rectangle((28.5 * ppm, 13.4 * ppm, 42 * ppm, 19.4 * ppm), fill=(8, 8, 9, 255))
    return im


def listed(ppm=16):
    im = canvas(43, 14, ppm, (30, 31, 36, 255))
    d = art.ImageDraw.Draw(im)
    c = (92, 92, 98)
    d.rectangle((2, 2, im.width - 3, im.height - 3), outline=c, width=2)
    d.ellipse((2.6 * ppm, 2.2 * ppm, 12.2 * ppm, 11.8 * ppm), outline=c, width=round(0.5 * ppm))
    put(im, word("U", 3.6, ppm, c), 6.2, 6.0, ppm, "c")
    put(im, word("L", 3.6, ppm, c), 8.8, 8.0, ppm, "c")
    for s, y in (("LISTED", 4.0), ("E.D.P. EQUIPMENT", 7.2), ("708A", 10.4)):
        put(im, word(s, 1.7, ppm, c), 14.5, y, ppm)
    return im


def typeplate(ppm=16):
    """77 x 17 mm; the serial number is left blank on purpose."""
    im = canvas(77, 17, ppm)
    d = art.ImageDraw.Draw(im)
    silver, blue = (176, 178, 190), (38, 104, 178)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 2.2 * ppm, fill=(*silver, 255))
    im.alpha_composite(digital(round(6.4 * ppm), blue, silver), (round(3 * ppm), round(5.2 * ppm)))
    for i, s in enumerate(("DIGITAL EQUIPMENT CORPORATION", "MAYNARD, MASSACHUSETTS")):
        put(im, word(s, 1.05, ppm, blue), 24.5, 6.5 + 2.6 * i, ppm)
    d.rectangle((48.6 * ppm, 2.2 * ppm, 49.8 * ppm, 14.8 * ppm), fill=(*blue, 255))
    put(im, word("MODEL", 1.0, ppm, blue), 51.5, 3.4, ppm)
    put(im, word("VT52", 2.6, ppm, (92, 94, 104)), 53, 6.6, ppm)
    put(im, word("SERIAL", 1.0, ppm, blue), 51.5, 10.6, ppm)
    return im


def crib(ppm=7):
    """The setting-up card glued under the base, 205 x 300 mm, set to be read with the terminal on its side."""
    w, h = 300, 205
    im = canvas(w, h, ppm)
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 5 * ppm, fill=(206, 208, 212, 255))
    d.rounded_rectangle((1.5 * ppm, 1.5 * ppm, im.width - 1.5 * ppm, im.height - 1.5 * ppm), 4 * ppm, outline=INK, width=4)

    def t(s, x, y, c=2.0, f="Helvetica"):
        put(im, word(s, c, ppm, INK, f), x, y, ppm)

    def box(x0, y0, x1, y1, n=3):
        d.rectangle((x0 * ppm, y0 * ppm, x1 * ppm, y1 * ppm), outline=INK, width=n)

    box(6, 6, 148, 100)
    box(6, 104, 148, 199)
    box(153, 6, 294, 199)
    for cx, name, marks, pos in ((30, "Switch S2", "ABCDEFG", 6), (78, "Switch S1", "1234567", 6)):
        cy, r = 28, 10
        d.ellipse(((cx - r) * ppm, (cy - r) * ppm, (cx + r) * ppm, (cy + r) * ppm), outline=INK, width=4)
        d.ellipse(((cx - 3) * ppm, (cy - 3) * ppm, (cx + 3) * ppm, (cy + 3) * ppm), outline=INK, width=4)
        for i, c in enumerate(marks):
            a = math.radians(210 - 40 * i)
            put(im, word(c, 2.0, ppm, INK), cx + 14 * math.cos(a), cy - 13 * math.sin(a), ppm, "c")
        a = math.radians(210 - 40 * pos)
        d.line((cx * ppm, cy * ppm, (cx + 9 * math.cos(a)) * ppm, (cy - 9 * math.sin(a)) * ppm), fill=INK, width=6)
        t(name, cx - 9, 47)
    t("Transmitting and receiving speeds are set with two rotary", 10, 56, 1.8)
    t("switches behind the screen at the front of the base.", 10, 60, 1.8)
    for i, row in enumerate((("S1", "TRANSMIT", "S2", "RECEIVE"), ("1", "off line", "A", "match S1"), ("2", "full duplex", "B", "110"),
                             ("3", "full duplex", "C", "150"), ("4", "300", "D", "600"), ("5", "150", "E", "2400"),
                             ("6", "75", "F", "4800"), ("7", "4800", "G", "9600"))):  # fmt: skip
        for x, s in zip((14, 30, 80, 96), row, strict=True):
            t(s, x, 66 + 4.2 * i, 1.8, BOLD if not i else "Helvetica")
    t("JUMPERS", 10, 111, 2.4, BOLD)
    for i, s in enumerate(("Even or odd parity", "Parity or mark in the eighth bit", "50 Hz or 60 Hz operation")):
        t(s, 34, 120 + 7 * i, 2.0)
        box(12, 117.5 + 7 * i, 26, 122.5 + 7 * i)
    t("CONTROL CODES", 158, 13, 2.4, BOLD)
    codes = (("ctrl G", "sounds the bell"), ("ctrl H (or BACK SPACE)", "cursor left"), ("ctrl I (or TAB)", "to the next tab stop"),
             ("ctrl J (or LINE FEED)", "cursor down, scrolls"), ("ctrl M (or RETURN)", "to the left margin"), ("ESC", "begins an escape sequence"))
    seqs = (("ESC =", "alternate keypad on"), ("ESC >", "alternate keypad off"), ("ESC A", "cursor up"), ("ESC B", "cursor down"),
            ("ESC C", "cursor right"), ("ESC D", "cursor left"), ("ESC F", "graphics on"), ("ESC G", "graphics off"),
            ("ESC H", "cursor home"), ("ESC I", "reverse line feed"), ("ESC J", "erase to the end of the screen"),
            ("ESC K", "erase to the end of the line"), ("ESC Y", "direct cursor address"), ("ESC Z", "identify"),
            ("ESC [", "hold screen on"), ("ESC \\", "hold screen off"))  # fmt: skip
    other = (("SCROLL", "one more line"), ("shift SCROLL", "a whole screen"), ("XOFF", "ctrl S"), ("XON", "ctrl Q"))
    y = 20
    for title, rows in ((None, codes), ("ESCAPE SEQUENCES", seqs), ("OTHER COMMANDS", other)):
        if title:
            y += 5
            t(title, 158, y, 2.4, BOLD)
            y += 7
        for a, b in rows:
            t(a, 160, y)
            t(b, 212, y)
            y += 5.0
    return im


# --- sheet metal and cut lines --------------------------------------------------------


def perforated(w, h, ppm=4.4, pitch=4.8, dia=3.3, color=(64, 60, 60)):
    """Steel sheet with round staggered holes; clear, so that what is behind shows through."""
    im = canvas(w, h, ppm, (*color, 255))
    d = art.ImageDraw.Draw(im)
    py, r = pitch * 0.866, dia / 2
    ny, nx = int((h - 6) / py), int((w - 8) / pitch)
    for j in range(ny):
        y = (h - (ny - 1) * py) / 2 + j * py
        for i in range(nx):
            x = (w - (nx - 1) * pitch) / 2 + pitch * (i + (0.25 if j % 2 else -0.25))
            d.ellipse(((x - r) * ppm, (y - r) * ppm, (x + r) * ppm, (y + r) * ppm), fill=(*color, 0))
    return im


GROOVES = (-195.8, -157.3, -118.9, -80.4, -42.2, -3.7)
FLOOR = (-223.0, 49.0, 88.0)  # left, right, length up the slope of the floor print


def floor(ppm=7):
    """Moulded lines in the floor before the tube, seen from above with the tube at the top."""
    x0, x1, h = FLOOR
    im = canvas(x1 - x0, h, ppm, (104, 96, 84, 0))
    d = art.ImageDraw.Draw(im)
    dark, faint, lit = (92, 84, 74, 215), (120, 110, 96, 80), (250, 246, 236, 120)
    for g in GROOVES:
        x = (g - x0) * ppm
        d.line((x, 0, x, im.height), fill=dark, width=round(0.8 * ppm))
        d.line((x + 0.7 * ppm, 0, x + 0.7 * ppm, im.height), fill=lit, width=round(0.35 * ppm))
    a, b, y = (-215 - x0) * ppm, (7 - x0) * ppm, im.height - 15 * ppm
    d.rounded_rectangle((a, y, b, im.height + 40), 3 * ppm, outline=faint, width=round(0.7 * ppm))
    return im


def artwork(a):
    at = art.Atlas(2048, 2304)
    out = {}

    def add(name, pic):
        out[name] = (at.add(pic), pic.width / pic.height)

    add("crib", crib(4.0))
    add("digital", wordmark(20))
    add("perf", perforated(376, 196, 3.5))
    add("listed", listed(12))
    add("floor", floor(4.0))
    add("switch", switch(14))
    add("decscope", decscope(20))
    add("typeplate", typeplate(10))
    add("slot", screw("slot", 12))
    at.im.save(f"{a}/vt52_decals.png")
    out["keys"] = key_atlas(f"{a}/vt52_keys.png")
    return out
