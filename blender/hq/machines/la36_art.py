"""Printed matter of the LA36, all drawn: badge, control panel words, key legends, fuse labels, column scale, the paper.
See la36.sources.md for what each was read from. The dialogue on the paper is OURS."""

import math
import random

import art
import keyboard as kb
from machines import vt100_art as va
from machines import vt100_font as vf
from machines.gt40_art import GLYPH

U = kb.U
vf.G.setdefault("\u2022", (1.8, [[(0.9, 3, 0.7, 0.7, 0, 360)], [(0.9, 3, 0.25, 0.25, 0, 360)]]))  # the round mark on LOC and HDX
CAPBG, INK = (36, 38, 41), (222, 224, 220)
PALE = (206, 208, 206)
TOPCUT = (5.9, 5.6)
ESC_X = -140.4  # middle of ESC from the middle of the machine
ROW1 = 89.5  # middle of the top row, up the slope from the front edge of the panel
PAD_X = 207.5  # middle of the numeric pad
CTRL_X, CTRL_P, CTRL_V = -236.1, 19.27, (66.9, 47.4)
LAMPS = [-242.3 + 16.4 * i for i in range(5)]
CONTROL = (-250.0, 0.0, 90.0, 111.6)  # x, v, width, height of the printed left end of the panel
FORM = 377.8  # paper 14 7/8 in wide
BLANK, PRINTED = 152.4, 262.0  # mm of paper in the two pictures
FLAT = {
    "l_ink": (22, 22, 24), "l_dark": (12, 12, 13), "l_rubber": (28, 28, 30), "l_red": (214, 34, 22), "l_lampoff": (44, 13, 13), "l_gold": (138, 121, 79), "l_goldfold": (96, 78, 50),
    "l_zinc": (118, 116, 110), "l_card": (214, 210, 196), "l_grey": (112, 113, 114), "l_green": (72, 112, 84), "l_white": (216, 214, 205),
    "l_sheet": (232, 231, 223), "l_prong": (168, 140, 84), "l_cap": CAPBG,
}  # fmt: skip


def one(c, cap=6.1, base=10.2):
    return [("w", c, (U - TOPCUT[0]) / 2, base, cap)]


def two(a, b, cap=4.1):
    x = (U - TOPCUT[0]) / 2
    return [("w", a, x, 5.7, cap), ("w", b, x, 11.7, cap)]


def words(*lines, w=1.0, cap=2.55, h=1.0):
    x, mid = (w * U - TOPCUT[0]) / 2, (h * U - TOPCUT[1]) / 2
    step = cap + 1.05
    top = mid - step * (len(lines) - 1) / 2 + cap / 2
    return [("w", s, x, top + i * step, cap) for i, s in enumerate(lines)]


def keys():
    """[(kb.Key)]: x from the middle of the machine, y down the slope from the middle of the top row."""
    out = []

    def add(u, r, w, items, h=1.0, x0=ESC_X, row=None):
        out.append(kb.Key(x0 + (u - 0.5) * U, (r - 0.5) * U, w * U, h * U, items, "a", r if row is None else row, 0.75))

    add(0, 0, 1, words("ESC", "(SEL)"))
    for i, (a, b) in enumerate(("!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "_-", "+=", "~`"), 1):
        add(i, 0, 1, two(a, b))
    add(14, 0, 1, words("BACK", "SPACE"))
    add(15, 0, 1, words("BREAK"))
    add(-0.5 + 0.5, 1, 1.5, words("TAB", w=1.5))
    for i, c in enumerate("QWERTYUIOP"):
        add(1.5 + i, 1, 1, one(c))
    add(11.5, 1, 1, two("]", "["))
    add(12.5, 1, 1, two("|", "\\"))
    add(13.5, 1, 1, words("LINE", "FEED"))
    add(14.5, 1, 1, words("DELETE", cap=2.4))
    add(-0.25, 2, 1, words("CTRL"))
    add(0.75, 2, 1, words("CAPS", "LOCK"))
    for i, c in enumerate("ASDFGHJKL"):
        add(1.75 + i, 2, 1, [("w", "BELL", (U - TOPCUT[0]) / 2, 3.7, 2.4), ("w", "G", (U - TOPCUT[0]) / 2, 11.4, 5.0)] if c == "G" else one(c))
    add(10.75, 2, 1, two(":", ";"))
    add(11.75, 2, 1, two('"', "'"))
    add(12.75, 2, 1, two("|", "|"))
    add(13.75, 2, 2, words("RETURN", w=2))
    add(0.75, 3, 1.5, words("SHIFT", w=1.5))
    for i, c in enumerate("ZXCVBNM"):
        add(2.25 + i, 3, 1, one(c))
    for i, (a, b) in enumerate(("<,", ">.", "?/")):
        add(9.25 + i, 3, 1, two(a, b))
    add(12.25, 3, 1.5, words("SHIFT", w=1.5))
    add(13.75, 3, 1, words("REPEAT", cap=2.4))
    add(2.7, 4, 8.6, [])
    out[-1].dish = -0.6
    p = PAD_X - 1.5 * U
    for r, line in enumerate(("789-", "456,", "123")):
        for i, c in enumerate(line):
            add(i, r, 1, one(c, 5.2, 9.6), x0=p)
    add(0, 3, 2, [("w", "0", (2 * U - TOPCUT[0]) / 2, 9.6, 5.2)], x0=p)
    add(2, 3, 1, one(".", 5.2, 9.6), x0=p)
    add(3, 2, 1, words("ENTER", h=2), 2, x0=p, row=5)
    pad = (("LINE", "LOC\u2022"), ("FDX", "HDX\u2022"), ("110",), ("300",)), (("ALT", "CHAR", "SET"), ("CHAR", "SET", "LOCK"), ("AUTO", "LF"), ("HERE", "IS"))
    for r, line in enumerate(pad):
        for i, ws in enumerate(line):
            it = words(*ws, cap=2.5 if len(ws) < 3 else 2.3)
            k = kb.Key(CTRL_X + (i - 0.5) * CTRL_P, ROW1 - CTRL_V[r] - U / 2, CTRL_P, U, it, "a", 1 + r, 0.75)
            out.append(k)
    return out


def key_atlas(path):
    ks = keys()
    at = art.Atlas(2048, 1024, bg=(*CAPBG, 255), pad=2)
    blank = at.add(art.Image.new("RGB", (16, 16), CAPBG))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    ppm = 9.4
    rects = [at.add(vf.face(k.w - TOPCUT[0], k.h - TOPCUT[1], k.items, ppm, CAPBG, INK)) if k.items else mid for k in ks]
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


# --- badge ------------------------------------------------------------------------

BADGE = (112.7, 13.1)
SILVER = (176, 178, 180)


def _arc(cx, cy, r, a, b, n=20):
    t = [math.radians(a + (b - a) * i / n) for i in range(n + 1)]
    return [(cx + r * math.cos(q), cy + r * math.sin(q)) for q in t]


def outline_word(s, w, k, pen=0.34, line=0.085, gap=0.46):
    """Double-line letters: the pen path drawn dark, then again narrower in the colour of the plate."""
    shapes = dict(GLYPH)
    shapes["w"] = (1.44, [[(0, 1), *_arc(0.36, 0.36, 0.36, 180, 360), (0.72, 1)], [(0.72, 0.36), *_arc(1.08, 0.36, 0.36, 180, 360), (1.44, 1)]])
    total = sum(shapes[c][0] + gap for c in s) - gap + pen
    u = w * k / total
    im = art.Image.new("RGBA", (round(w * k), round(2.3 * u)), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    for wide, col in ((pen, (52, 54, 60, 255)), (pen - 2 * line, (*SILVER, 255))):
        x = pen / 2
        for c in s:
            for st in shapes[c][1]:
                p = [((x + a) * u, (1.5 + pen / 2 + 0.1 - b) * u) for a, b in st]
                d.line(p, fill=col, width=round(wide * u), joint="curve")
                r = wide * u / 2
                for a, b in p:
                    d.ellipse((a - r, b - r, a + r, b + r), fill=col)
            x += shapes[c][0] + gap
    return im


def badge(ppm=14):
    k = ppm * 3
    im = va.canvas(*BADGE, k, (*SILVER, 255))
    d = art.ImageDraw.Draw(im)
    h = BADGE[1]
    logo = va.digital(round(h * k), (20, 21, 26), (188, 192, 196))
    logo = logo.resize((round(0.388 * BADGE[0] * k), round(h * k)), art.Image.LANCZOS)
    im.alpha_composite(logo, (0, 0))
    w = outline_word("decwriter", 0.37 * BADGE[0], k)
    im.alpha_composite(w, (round(0.445 * BADGE[0] * k), round(9.9 * k - 1.77 * w.height / 2.3)))
    dark = (22, 23, 28, 255)
    x0, x1, y0, y1 = 0.842 * BADGE[0], 0.93 * BADGE[0], 4.2, 9.8
    for y in (y0, y1 - 1.15):
        d.rectangle((x0 * k, y * k, x1 * k, (y + 1.15) * k), fill=dark)
    for f in (0.3, 0.7):
        x = x0 + (x1 - x0) * f
        d.rectangle(((x - 0.95) * k, y0 * k, (x + 0.95) * k, y1 * k), fill=dark)
    return im.resize((round(BADGE[0] * ppm), round(h * ppm)), art.Image.LANCZOS)


# --- panel and plates ---------------------------------------------------------------


def print_word(im, s, x, y, cap, ppm, col=PALE):
    """Engraving capitals centred on (x, y) mm."""
    d = art.ImageDraw.Draw(im)
    vf.draw(d, s, x, y + cap / 2, cap, ppm, (*col, 255), 0.17)


def control(ppm=11):
    """The words round the power switch, the pad of eight keys and the five lamps."""
    k = ppm * 2
    x0, _, w, h = CONTROL
    im = va.canvas(w, h, k, (*PALE, 0))
    d = art.ImageDraw.Draw(im)

    def put(s, x, v, cap=2.5):
        print_word(im, s, x - x0, h - v, cap, k)

    put("POWER", -208.2, 104.6, 3.0)
    put("OFF", -231.4, 95.9)
    put("ON", -186.0, 95.9)
    pen = round(0.42 * k)

    def ln(*p):
        d.line([((x - x0) * k, (h - v) * k) for x, v in p], fill=(*PALE, 255), width=pen)

    v = 86.4
    for a, b, s, half in ((-246.3, -208.0, "MODE", 7.2), (-208.0, -169.8, "BAUD RATE", 12.8)):
        c = (a + b) / 2
        put(s, c, v)
        ln((a, v), (c - half, v))
        ln((c + half, v), (b, v))
    for x in (-246.3, -208.0, -169.8):
        ln((x, v - 2.2), (x, v + 2.2))
    a, b, t = CTRL_X + 2 * CTRL_P, CTRL_X + 3 * CTRL_P, 82.0
    put("150", (a + b) / 2, t, 2.2)
    for x, s in ((a, 1), (b, -1)):
        ln((x, 79.5), (x, t), (x + s * 5.2, t))
        d.polygon([((q - x0) * k, (h - p) * k) for q, p in ((x - 1.5, 79.8), (x + 1.5, 79.8), (x, 77.0))], fill=(*PALE, 255))
    for x, rows in zip(LAMPS, (("STD.",), ("ALT.",), ("PAPER", "OUT"), ("DEVICE", "SELECT"), ("SELECT", "AVAIL.")), strict=True):
        for s, q in zip(rows, (15.8, 12.0), strict=False):
            put(s, x, q, 2.45)
    put("CHARACTER SET", (LAMPS[0] + LAMPS[1]) / 2 - 0.6, 12.0, 2.45)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def fuse1(ppm=10):
    im = va.canvas(64, 32, ppm, (*PALE, 0))
    for s, x, y in (("F1 FUSE RATING", 32, 3), ("VOLTAGE", 15, 11), ("FUSE", 51, 11), ("115 V.", 16, 19), ("2A SB", 52, 19), ("230 V.", 16, 26), ("1A SB", 52, 26)):
        print_word(im, s, x, y, 3.3, ppm)
    return im


def fuse2(ppm=10):
    im = va.canvas(51, 24, ppm, (*PALE, 0))
    for s, y in (("F2 FUSE RATING", 3), ("FUSE", 11), ("2A SB", 19)):
        print_word(im, s, 25.5, y, 3.3, ppm)
    return im


def scale(ppm=8):
    """Column scale on the foot of the print window: 132 columns of 2.54 mm."""
    im = va.canvas(340, 9, ppm, (40, 40, 42, 0))
    d = art.ImageDraw.Draw(im)
    for c in range(133):
        long = 3.6 if c % 10 == 0 else 2.6 if c % 5 == 0 else 1.6
        x = (2 + c * 2.54) * ppm
        d.line((x, 0, x, long * ppm), fill=(40, 40, 42, 255), width=2)
        if c % 10 == 0 and c:
            print_word(im, str(c), 2 + c * 2.54, 6.2, 2.4, ppm, (40, 40, 42))
    return im


def tractor(s, ppm=9):
    """Cover of a paper tractor: hammered, yellow-chromated sheet, mottled as in the photo. `s` = +1 for the right one."""
    top, low, step, inner, outer = (842.7, 774.0, 834.5, -8.8, 29.4)
    w, h = outer - inner, top - low
    im = va.canvas(w, h, ppm, (138, 121, 79, 255))
    d = art.ImageDraw.Draw(im)
    rnd = random.Random(36)
    for _ in range(3400):
        x, y, a, r = rnd.random() * w, rnd.random() * h, rnd.random() * 3.1416, rnd.uniform(0.2, 0.75)
        c = rnd.choice(((84, 74, 46), (104, 92, 60), (170, 152, 106), (190, 174, 130), (118, 102, 66), (62, 56, 40), (62, 56, 40)))
        q = (r * math.cos(a), r * math.sin(a))
        d.line([((x - q[0]) * ppm, (y - q[1]) * ppm), ((x + q[0]) * ppm, (y + q[1]) * ppm)], fill=(*c, 255), width=rnd.choice((2, 2, 3)))
    clear = (138, 121, 79, 0)
    d.rectangle(((w - 10.2) * ppm, -1, w * ppm + 1, (top - step + 3) * ppm), fill=clear)
    x, z = -inner, top - 802.7
    d.rounded_rectangle(((x - 2.75) * ppm, (z - 19.1) * ppm, (x + 2.75) * ppm, (z + 19.1) * ppm), 2.7 * ppm, fill=clear)
    d.rectangle(((w - 11.9) * ppm, -1, (w - 9) * ppm, 1.9 * ppm), fill=clear)
    return im if s > 0 else im.transpose(art.Image.FLIP_LEFT_RIGHT)


def rating(ppm=11):
    """Plate on the rear door; model and mains from the manual, the serial number left blank on purpose."""
    im = va.canvas(96, 40, ppm, (*SILVER, 255))
    logo = va.digital(round(8 * ppm), (20, 21, 26), (188, 192, 196))
    im.alpha_composite(logo, (round(4 * ppm), round(4 * ppm)))
    ink = (24, 25, 28)
    for s, x, y, c in (("DIGITAL EQUIPMENT CORPORATION", 48, 17.5, 2.2), ("MODEL  LA36-CE", 27, 25, 2.4), ("SERIAL NO.", 70, 25, 2.4),
                       ("120 V", 14, 33, 2.4), ("60 HZ", 36, 33, 2.4), ("2 AMP", 58, 33, 2.4), ("1 PH", 80, 33, 2.4)):  # fmt: skip
        print_word(im, s, x, y, c, ppm, ink)
    return im


# --- paper --------------------------------------------------------------------------

DIALOGUE = """
KS10>BT

BOOT>

[BOOT: LOADING] [OK]

SYSTEM RESTARTING, WAIT...

ENTER CURRENT DATE AND TIME: 22-DEC-82 0912

YOU HAVE ENTERED WEDNESDAY, 22-DECEMBER-1982  9:12AM,
 IS THIS CORRECT (Y,N) Y
WHY RELOAD? SCHEDULED
RUN CHECKD (Y,N)? N

SYSJOB STARTED AT 22-DEC-82 0912

22-DEC-82 09:12:41  LINE PRINTER 0 ONLINE
22-DEC-82 09:12:43  MAGTAPE UNIT 0 ONLINE
22-DEC-82 09:12:58  OPERATOR LOGGED IN, JOB 1

@ENABLE
$SYSTAT
 WED 22-DEC-82  9:13:20    UP 0:01:04
 1 JOB, LOAD AV   0.12   0.05   0.02

 JOB  LINE  PROGRAM   USER
  1     0   SYSTAT    OPERATOR
$"""


def dots(s):
    """Dots of one line in the printer's 7 x 7 matrix, (mm along, mm down): the engraving capitals snapped to its columns and rows."""
    out = set()
    for i, c in enumerate(s):
        adv, strokes = (2.4, [[(0.2, 4.8), (1.2, 6), (1.2, 0)], [(0.2, 0), (2.2, 0)]]) if c == "1" else vf.G[c]
        for st in strokes:
            p = vf.path(st)
            for (x0, y0), (x1, y1) in zip(p, p[1:], strict=False):
                for t in range(13):
                    x, y = x0 + (x1 - x0) * t / 12, y0 + (y1 - y0) * t / 12
                    out.add((i, round(3 + (x - adv / 2) * 1.4), 6 - round(y)))
    return [(i * 2.54 + a * 0.3, b * 0.4) for i, a, b in out]


def sheet(length, ppm, hole, text=""):
    """Paper 14 7/8 in wide: faint rules every half inch, holes at half-inch pitch, printing at 10 and 6 to the inch."""
    ss = 3
    k = ppm * ss
    im = art.Image.new("RGB", (round(FORM * k), round(length * k)), FLAT["l_sheet"])
    d = art.ImageDraw.Draw(im)
    n = round(length / 12.7)
    for i in range(n + 1):
        y = (i + 0.02) * 12.7
        d.line((16 * k, y * k, (FORM - 16) * k, y * k), fill=(196, 206, 206), width=round(0.3 * k))
        for x in (6.35, FORM - 6.35):
            c = y + 6.35
            d.ellipse(((x - 2) * k, (c - 2) * k, (x + 2) * k, (c + 2) * k), fill=hole)
    for x in (12.7, FORM - 12.7):  # the perforation of the hole strips
        for i in range(round(length / 1.6)):
            d.line((x * k, i * 1.6 * k, x * k, (i * 1.6 + 0.8) * k), fill=(206, 204, 196), width=max(1, round(0.16 * k)))
    lines = text.split("\n")
    for i, s in enumerate(reversed(lines)):  # the last line stands at the print head
        y = length - 32 - i * 4.233
        if y < 0:
            break
        for a, b in dots(s) if s.strip() else ():
            x, z = 24 + a, y + b
            d.ellipse(((x - 0.21) * k, (z - 0.21) * k, (x + 0.21) * k, (z + 0.21) * k), fill=(58, 54, 72))
    return im.resize((round(FORM * ppm), round(length * ppm)), art.Image.LANCZOS)


def paper(path):
    at = art.Atlas(2048, 2048, bg=(*FLAT["l_sheet"], 255), pad=6)
    out = {"printed": at.add(sheet(PRINTED, 4.7, (150, 146, 132), DIALOGUE).convert("RGBA")), "blank": at.add(sheet(BLANK, 4.7, (30, 30, 32)).convert("RGBA"))}
    at.im.convert("RGB").save(path)
    return out


def plain(path):
    im = art.Image.new("RGB", (16 * len(FLAT), 16))
    d = art.ImageDraw.Draw(im)
    out = {}
    for i, (n, c) in enumerate(FLAT.items()):
        d.rectangle((16 * i, 0, 16 * i + 15, 15), fill=c)
        out[n] = ((i + 0.5) / len(FLAT), 0.5)
    im.save(path)
    return out


def artwork(a):
    at = art.Atlas(4096, 2048)
    out = {}
    for n, pic in (("badge", badge()), ("control", control()), ("tractor", tractor(1)), ("tractor2", tractor(-1)), ("fuse1", fuse1()), ("fuse2", fuse2()), ("scale", scale()), ("rating", rating())):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/la36_decals.png")
    clear = art.Image.new("RGBA", (32, 16), (214, 222, 226, 26))
    clear.paste((232, 238, 240, 96), (16, 0, 32, 16))  # its cut edges and ribs catch the light
    clear.save(f"{a}/la36_window.png")
    out["keys"] = key_atlas(f"{a}/la36_keys.png")
    out["paper"] = paper(f"{a}/la36_paper.png")
    out["plain"] = plain(f"{a}/la36_plain.png")
    return out
