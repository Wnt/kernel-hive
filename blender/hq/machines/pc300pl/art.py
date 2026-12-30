"""Printed matter of the IBM PC 300PL desk set, all drawn with Pillow: stickers, port strips, labels, legends, connector faces.

The IBM letters are the traced eight-bar table of the 5160. Nimbus Sans stands in for Helvetica and Bodoni 72 for IBM's Bodoni.
No serial numbers: their places are left blank. Sources: sources.md.
"""

import math

import art
import ports

from machines.pc300pl import legends as leg
from machines.ibm5160.art import csa, LOGO, logo, sheet, ul, write

INK, BEIGE, BLUE = (42, 42, 46), (196, 193, 178), (74, 82, 168)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#1a1b1d", "collar": "#47484c", "black": "#0c0c0d", "void": "#050506", "blue": "#5a57b6", "white": "#e4e1d6", "red": "#b3201c", "gold": "#b39a5a",
          "unlit": "#27301f", "cord": "#b4b2a8", "lilac": "#8f90a6", "rubber": "#1d1d1f", "greyknob": "#bcb9ab", "amber": "#c9b34a",
          "drive": "#cfccbd", "enter": "#39457f", "stick": "#2f3fae", "line": "#77746a", "dimgreen": "#6f8f6c", "pins": "#a9a69a", "well": "#a5a192", "lampoff": "#8a8494", "knobwall": "#b9b6a8"}  # fmt: skip


def done(im):
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def clear(w, h, k, ink=INK):
    im = art.Image.new("RGBA", (round(w * k) * 2, round(h * k) * 2), (*ink, 0))
    return im, art.ImageDraw.Draw(im), k * 2


def mark(w, ink, k=24):
    im, d, k = clear(w, w * 0.4, k, ink)
    logo(d, 0, 0, w * k, (*ink, 255))
    return done(im)


# --- port signs, each round its own middle, s = height in mm


def line(d, k, pts, w=0.35, c=INK):
    d.line([(x * k, y * k) for x, y in pts], fill=c, width=max(1, round(w * k)), joint="curve")


def disc(d, k, x, y, r, c=INK, w=0):
    b = ((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k)
    d.ellipse(b, fill=None if w else c, outline=c if w else None, width=round(w * k))


def rect(d, k, x, y, w, h, c=INK, o=0):
    b = ((x - w / 2) * k, (y - h / 2) * k, (x + w / 2) * k, (y + h / 2) * k)
    d.rectangle(b, fill=None if o else c, outline=c if o else None, width=round(o * k))


def s_mic(d, k, x, y):
    disc(d, k, x - 1.7, y - 1.5, 1.05)
    line(d, k, [(x - 0.8, y - 0.7), (x + 2.0, y + 1.7)], 1.5)


def s_note(d, k, x, y):
    disc(d, k, x - 0.7, y + 1.5, 0.75)
    line(d, k, [(x - 0.05, y + 1.5), (x - 0.05, y - 2.1), (x + 1.0, y - 0.7), (x + 0.7, y + 0.2)], 0.4)


def s_sound(d, k, x, y, out):
    s_note(d, k, x - 4.0, y)
    disc(d, k, x + 1.6, y, 1.95, w=0.35)
    a, b = (x + 1.4, x + 5.4) if out else (x - 2.6, x + 2.2)
    line(d, k, [(a, y), (b, y)], 0.35)
    d.polygon([(b * k, y * k), ((b - 1.1) * k, (y - 0.75) * k), ((b - 1.1) * k, (y + 0.75) * k)], fill=INK)


def s_lan(d, k, x, y):
    rect(d, k, x - 1.7, y, 1.3, 1.2)
    rect(d, k, x + 1.7, y - 1.7, 1.4, 1.2)
    rect(d, k, x + 1.7, y + 1.7, 1.4, 1.2)
    line(d, k, [(x - 1.7, y), (x, y)], 0.3)
    line(d, k, [(x + 1.7, y - 1.7), (x, y - 1.7), (x, y + 1.7), (x + 1.7, y + 1.7)], 0.3)


def s_printer(d, k, x, y):
    rect(d, k, x, y + 1.5, 4.2, 1.5, o=0.35)
    line(d, k, [(x - 1.2, y + 0.8), (x - 1.0, y - 1.2), (x + 0.1, y - 2.2), (x + 1.4, y - 2.2), (x + 1.2, y + 0.8)], 0.35)
    line(d, k, [(x - 1.0, y - 1.2), (x + 0.1, y - 1.2), (x + 0.1, y - 2.2)], 0.3)


def s_usb(d, k, x, y):
    disc(d, k, x - 3.9, y, 0.85)
    line(d, k, [(x - 3.9, y), (x + 3.4, y)], 0.4)
    d.polygon([((x + 4.2) * k, y * k), ((x + 2.8) * k, (y - 0.75) * k), ((x + 2.8) * k, (y + 0.75) * k)], fill=INK)
    line(d, k, [(x - 2.8, y), (x - 1.4, y - 1.6), (x + 0.2, y - 1.6)], 0.35)
    disc(d, k, x + 0.4, y - 1.6, 0.6)
    line(d, k, [(x - 1.6, y), (x - 0.4, y + 1.5), (x + 1.0, y + 1.5)], 0.35)
    rect(d, k, x + 1.4, y + 1.5, 1.2, 1.2)


def s_serial(d, k, x, y):
    for f in (-1, 1):
        a, b = y + f * 0.45, y + f * 2.0
        line(d, k, [(x - 2.9, a), (x - 1.9, a), (x - 1.9, b), (x - 0.6, b), (x - 0.6, a), (x + 0.6, a), (x + 0.6, b), (x + 1.9, b), (x + 1.9, a), (x + 2.9, a)], 0.35)  # fmt: skip


def s_keys(d, k, x, y):
    rect(d, k, x, y, 7.0, 3.6, o=0.35)
    for j in (0, 1):
        for i in range(7):
            rect(d, k, x + (i - 3) * 0.86, y - 0.75 + j * 0.85, 0.5, 0.5)
    line(d, k, [(x - 2, y + 1.05), (x + 2, y + 1.05)], 0.3)


def s_mouse(d, k, x, y):
    d.rounded_rectangle(((x - 1.0) * k, (y - 1.7) * k, (x + 1.0) * k, (y + 2.1) * k), radius=0.95 * k, outline=INK, width=round(0.3 * k))
    line(d, k, [(x, y - 2.4), (x, y - 1.7)], 0.3)
    for i in (-1, 0, 1):
        rect(d, k, x + i * 0.55, y - 0.8, 0.38, 0.9)


def s_crt(d, k, x, y):
    d.rounded_rectangle(((x - 1.5) * k, (y - 1.4) * k, (x + 1.5) * k, (y + 1.4) * k), radius=0.7 * k, outline=INK, width=round(0.35 * k))
    for s in (-1, 1):
        line(d, k, [(x + s * 2.4, y - 2.0), (x + s * 2.4, y + 2.0)], 0.35)


def strip_low():
    """Lower port strip, 226 x 8.4 mm; x measured from its left end as seen from behind."""
    im, d, k = sheet(226, 8.4, BEIGE, 12)
    y, x0 = 4.2, 33.4
    s_mic(d, k, x0 - 27.2, y)
    s_sound(d, k, x0 - 10.0, y, False)
    s_sound(d, k, x0 + 5.0, y, True)
    s_lan(d, k, x0 + 21.5, y)
    s_printer(d, k, x0 + 59, y)
    s_usb(d, k, x0 + 93.5, y)
    write(d, k, x0 + 101.6, y + 2.0, 5.6, "1")
    s_serial(d, k, x0 + 121, y)
    write(d, k, x0 + 126.4, y + 2.0, 5.6, "1")
    d.rectangle(((x0 + 141) * k, 0, (x0 + 155) * k, 8.4 * k), fill=(134, 134, 140))
    s_keys(d, k, x0 + 148, y)
    s_crt(d, k, x0 + 174, y)
    return done(im)


def strip_high():
    im, d, k = sheet(69, 6.4, BEIGE, 14)
    y = 3.2
    s_usb(d, k, 8, y)
    write(d, k, 14.6, y + 1.9, 5.4, "2")
    s_serial(d, k, 32.5, y)
    write(d, k, 37.6, y + 1.9, 5.4, "2")
    d.rectangle((51.5 * k, 0, 63.2 * k, 6.4 * k), fill=(20, 128, 98))
    s_mouse(d, k, 57.3, y)
    return done(im)


# --- connector faces


def vga_face():
    h = [((i - 2) * 2.29 + (0.6 if j == 1 else -0.55), (1 - j) * 1.98, 0.55) for j in range(3) for i in range(5)]
    return ports.face_art(17.3, 8.7, h, bg=(38, 98, 190))


def ps2_face():
    p = [(-2.3, 2.1), (2.3, 2.1), (-3.2, -0.3), (3.2, -0.3), (-1.25, -2.5), (1.25, -2.5)]
    return ports.face_art(9.6, 9.6, [(x, z, 0.5) for x, z in p], [(0, 1.7, 1.5, 2.6, (6, 6, 7))], bg=(84, 84, 88))


# --- stickers and labels


def intel():
    im, d, k = sheet(19, 24, (176, 184, 186), 26)
    for i in range(0, im.height, 7):
        c = 166 + int(20 * math.sin(i * 0.031))
        d.line((0, i, im.width, i), fill=(c, c + 7, c + 10), width=4)
    ink = (38, 46, 76)
    d.polygon([(x * k, y * k) for x, y in ((0, 0), (11, 0), (7.4, 2.4), (4.2, 4.6), (1.9, 7.2), (0, 10.4))], fill=(74, 48, 92))
    # the swirl: one stroke that passes its own beginning on the outside
    n, tilt = 90, math.radians(-7)
    swirl = []
    for i in range(n + 1):
        a, r = math.radians(-52 + 372 * i / n), 0.93 + 0.17 * max(0.0, i / n - 0.45) / 0.55
        x, y = 7.7 * r * math.cos(a), 6.0 * r * math.sin(a)
        swirl.append((9.0 + x * math.cos(tilt) - y * math.sin(tilt), 10.4 + x * math.sin(tilt) + y * math.cos(tilt)))
    stroke(d, k, swirl, 0.85, ink)
    hand(d, k, "intel", 3.2, 10.6, 2.5, ink)
    hand(d, k, "inside", 5.2, 15.0, 2.5, ink)
    write(d, k, 0.9, 21.6, 3.3, "pentium", "Helvetica Neue:bold", ink)
    for i, c in enumerate("PROCESSOR"):
        write(d, k, 1.1 + 1.42 * i, 23.0, 1.0, c, "Helvetica Neue:medium", ink)
    write(d, k, 14.9, 21.6, 4.6, "II", "Nimbus Roman:bold", (214, 76, 122))
    return done(im)


def stroke(d, k, pts, w, c):
    line(d, k, pts, w, c)
    for x, y in (pts[0], pts[-1]):
        disc(d, k, x, y, w / 2, c)


# the sticker's handwriting, traced as strokes: x to the right, y down, x-height 1; the last number is the advance
HAND = {
    "i": ([[(0, -1), (0, 0)], [(0, -1.42), (0, -1.45)]], 0.42),
    "n": ([[(0, -1), (0, 0)], [(0, -0.6), (0.25, -0.95), (0.55, -0.92), (0.66, -0.6), (0.66, 0)]], 1.02),
    "t": ([[(0.2, -1.6), (0.2, -0.25), (0.34, 0), (0.58, -0.02)], [(-0.05, -1), (0.55, -1)]], 0.82),
    "e": ([[(0.05, -0.48), (0.72, -0.56), (0.64, -0.88), (0.36, -1), (0.08, -0.75), (0.04, -0.3), (0.28, 0), (0.72, -0.1)]], 1.0),
    "l": ([[(0, -1.85), (0, 0)]], 0.4),
    "s": ([[(0.56, -0.9), (0.25, -1), (0.06, -0.78), (0.3, -0.52), (0.56, -0.28), (0.34, 0), (0, -0.08)]], 0.86),
    "d": ([[(0.68, -0.75), (0.36, -1), (0.06, -0.7), (0.06, -0.28), (0.34, 0), (0.68, -0.25)], [(0.7, -1.8), (0.7, 0)]], 1.04),
}


def hand(d, k, word, x, y, s, c):
    """A word of the sticker, climbing to the right; the e of the first word hangs lower than its neighbours."""
    up, at = math.radians(-13), 0.0
    for ch in word:
        strokes, adv = HAND[ch]
        drop = 0.22 if word == "intel" and ch == "e" else 0
        for p in strokes:
            q = [(at + a * 0.92, b + drop) for a, b in p]
            stroke(d, k, [(x + s * (a * math.cos(up) - b * math.sin(up) * 0.4), y + s * (a * math.sin(up) + b)) for a, b in q], 0.62, c)
        at += adv * 0.9


def windows_flag(d, k, x, y, s):
    for i, c in enumerate(((196, 74, 48), (72, 142, 74), (62, 98, 176), (214, 178, 66))):
        a, b = x + (i % 2) * s * 0.52, y + (i // 2) * s * 0.5
        q = [(a, b + 0.12 * s * (1 - i % 2)), (a + s * 0.46, b), (a + s * 0.46, b + s * 0.42), (a, b + s * 0.42 + 0.12 * s * (1 - i % 2))]
        d.polygon([(px * k, pz * k) for px, pz in q], fill=c)


def windows():
    im, d, k = sheet(17, 20, (186, 192, 198), 20)
    write(d, k, 8.5, 3.2, 2.5, "Designed for", "Nimbus Sans:bold", (30, 34, 60), "ms")
    windows_flag(d, k, 5.0, 4.4, 7.0)
    for i, t in enumerate(("Microsoft®", "Windows NT®", "Windows®98")):
        write(d, k, 8.5, 14.2 + 2.3 * i, 2.35, t, "Nimbus Sans:bold", (30, 34, 60), "ms")
    return done(im)


def unit_label():
    im, d, k = sheet(127, 52, (222, 220, 204), 10)
    logo(d, 4 * k, 4 * k, 16 * k, INK)
    b = "Nimbus Sans:bold"
    for i, t in enumerate(("Registered Trademark of", "International Business", "Machines Corporation")):
        write(d, k, 3, 13.4 + 2.8 * i, 2.5, t, b)
    for i, t in enumerate(("100-127 V~", "5 A", "200-240 V~", "3 A", "50/60 Hz")):
        write(d, k, 3, 27 + 3.3 * i, 2.6, t, b)
    write(d, k, 3, 49.4, 5, "NOM - 018", b)
    t = ("COPYRIGHTED CODE AND PARTS CONTAINED HEREIN.", "© COPYRIGHT 1981, 1997 IBM CORP. ALL RIGHTS RESERVED.", "This device complies with Part 15 of the FCC Rules.",
         "Operation is subject to the following two conditions:", "(1) this device may not cause harmful interference, and", "(2) this device must accept any interference received,",
         "including interference that may cause undesired operation.")  # fmt: skip
    for i, s in enumerate(t):
        write(d, k, 37, 6 + 3.3 * i, 2.4, s, b)
    write(d, k, 37, 44, 2.5, "CANADA ICES-003, Class B", b)
    write(d, k, 37, 48, 2.5, "CANADA NMB-003, Class B", b)
    for i, s in enumerate(("MACHINE TYPE:   6862", "MODEL NUMBER:", "S/N:", "MFG DATE:")):
        write(d, k, 73, 35 + 4.1 * i, 2.6, s, b)
    ul(d, k, 119, 20, 3.6)
    write(d, k, 20, 41.5, 8, "CE", "Nimbus Sans")
    write(d, k, 108, 46, 8, "FC", "Nimbus Sans:bold")
    return done(im)


def warn(d, k, x, y, s):
    d.polygon([(x * k, (y - s) * k), ((x + s * 1.05) * k, (y + s * 0.8) * k), ((x - s * 1.05) * k, (y + s * 0.8) * k)], fill=(226, 200, 40), outline=INK, width=round(0.35 * k))
    line(d, k, [(x + 0.4, y - s * 0.45), (x - 0.35, y + 0.15), (x + 0.4, y + 0.1), (x - 0.2, y + s * 0.65)], 0.4)


def crt_label():
    """Rating label of the G42, 160 x 43 mm: badge, middle and right columns; no serial number and no date."""
    im, d, k = sheet(160, 43, (214, 214, 210), 14)
    n, b = "Nimbus Sans", "Nimbus Sans:bold"
    logo(d, 6.5 * k, 4.5 * k, 17 * k, (46, 98, 176))
    disc(d, k, 22.6, 13.8, 0.8, INK, 0.15)
    write(d, k, 22.6, 14.3, 1.3, "R", n, anchor="ms")
    write(d, k, 5, 32.4, 2.2, "Marca Registrada", n)
    for i, t in enumerate(("® Registered Trademark", "of International Business", "Machines Corporation.")):
        write(d, k, 5, 36.4 + 2.5 * i, 2.1, t, n)
    for i, (t, v) in enumerate((("Type / Model:", "6540-02N"), ("Serial Number:", ""), ("Date of Manufacture:", ""))):
        write(d, k, 30, 4.6 + 3.7 * i, 2.2, t, n)
        write(d, k, 49.5, 4.6 + 3.7 * i, 2.7, v, n)
    for i, t in enumerate(("V : 100 - 240~", "A : 1.4A", "Hz: 50/60", "SLC=K", "UL MFG ID = S")):
        write(d, k, 79.5, 4.6 + 2.7 * i, 2.2, t, n)
    t = (
        (16.4, "Copyright code contained herein."),
        (18.9, "Apparaten skall anslutas till jordat nätuttag."),
        (22.2, "Die in diesem Gerät entstehenden Röntgenstrahlen werden durch die"),
        (24.6, "eigensichere Kathodenstrahlröhre ausreichend abgeschirmt."),
        (28.0, "A sample of this type was tested and complied with guidelines in the"),
        (30.4, "Swedish document MPR 1990: 10"),
        (33.8, "This device complies with Part 15 of the FCC rules. Operation is subject"),
        (36.2, "to the following two conditions: (1) this device may not cause harmful"),
        (38.6, "interference, and (2) this device must accept any interference received,"),
        (41.0, "including interference that may cause undesired operation."),
    )
    for z, s in t:
        write(d, k, 30, z, 2.0, s, n)
    line(d, k, [(27.5, 1.5), (27.5, 41.5)], 0.3)
    line(d, k, [(98.4, 1.5), (98.4, 41.5)], 0.3)
    for i, s in enumerate(("Manufactured for IBM", "Corporation Armonk,", "New York, USA.", "Made in United Kingdom")):
        write(d, k, 100.5, 4.4 + 2.4 * i, 1.95, s, n)
    d.rounded_rectangle((123.4 * k, 2 * k, 139 * k, 11.2 * k), radius=1.0 * k, outline=INK, width=round(0.35 * k))
    disc(d, k, 127.4, 6.7, 2.9, (226, 200, 40))
    line(d, k, [(127.4, 4.8), (127.4, 7.2)], 0.9)
    line(d, k, [(126.0, 8.2), (127.4, 6.6), (128.8, 8.2)], 0.5)
    line(d, k, [(125.4, 4.7), (129.4, 8.7)], 0.35)
    disc(d, k, 127.4, 6.7, 2.9, INK, 0.35)
    warn(d, k, 134.6, 7.2, 3.3)
    warn(d, k, 145.5, 7.2, 3.3)
    d.polygon([(155 * k, 3.9 * k), (158.46 * k, 9.84 * k), (151.54 * k, 9.84 * k)], fill=(226, 200, 40), outline=INK, width=round(0.35 * k))
    write(d, k, 155, 9.2, 4.4, "!", b, anchor="ms")
    write(d, k, 145.5, 12.6, 1.9, "25kV", n, anchor="ms")
    write(d, k, 155, 12.6, 1.9, "11.5kg", n, anchor="ms")
    csa(d, k, 104, 17.6, 2.9)
    write(d, k, 104, 23.1, 1.8, "LR88531", n, anchor="ms")
    ul(d, k, 114.6, 17.6, 2.9)
    write(d, k, 114.6, 23.1, 1.8, "E138451", n, anchor="ms")
    for i, s in enumerate(("Listed", "ITE", "53F9")):
        write(d, k, 118.8, 16.0 + 2.2 * i, 1.8, s, n)
    write(d, k, 127, 20.2, 6, "CE", n)
    write(d, k, 137, 19.4, 3.2, "NOM-018", b)
    disc(d, k, 155.4, 18.4, 3.1, INK, 0.3)
    write(d, k, 155.4, 20.0, 4.6, "N", n, anchor="ms")
    rect(d, k, 116.5, 27.9, 32, 4.6, o=0.3)
    write(d, k, 102, 28.8, 2.3, "FCC ID:   H4ICM14018", n)
    for i, s in enumerate(("Canada ICES - 003  Class B", "Canada NMB - 003  Classe B")):
        write(d, k, 135, 27.0 + 2.5 * i, 1.9, s, n)
    for i, s in enumerate(("Product complies  with DHHS Rules - 21CFR -", "Subchapter J applicable at date of manufacture.")):
        write(d, k, 100.5, 37.0 + 2.5 * i, 2.0, s, n)
    disc(d, k, 154.6, 35.4, 2.3)
    line(d, k, [(153.4, 35.0), (154.4, 36.3), (156.6, 33.4)], 0.6, (214, 214, 210))
    return done(im)


def key_label():
    im, d, k = sheet(92, 58, (205, 204, 192), 10)
    logo(d, 4 * k, 3 * k, 18 * k, INK)
    for i, t in enumerate(("Model  No.: KB-7953", "Power Rating:  5V 200mA", "MFG:", "REV.:", "Fru P/N:  02K0806", "Made in Thailand", "P/N:  02K0805")):
        write(d, k, 4, 20 + 3.5 * i, 2.8, t)
    t = ("This device complies with part 15 of the", "FCC rules. Operation is subject to the", "following two conditions: (1) This device", "may not cause harmful interference, and",
         "(2) This device must accept any interfer-", "ence received, including interference", "that may cause undesired operation.")  # fmt: skip
    for i, s in enumerate(t):
        write(d, k, 44, 24 + 2.8 * i, 2.35, s)
    csa(d, k, 60, 7, 3)
    write(d, k, 72, 9.6, 8, "CE")
    write(d, k, 4, 55.5, 2.4, "The Windows logo is a registered trademark of Microsoft Corporation", "Nimbus Roman")
    return done(im)


def mouse_label():
    im, d, k = sheet(40, 24, (200, 199, 190), 12)
    logo(d, 3 * k, 2.4 * k, 11 * k, INK)
    for i, t in enumerate(("ScrollPoint Mouse", "Model: M-SAM-IBM5", "P/N 12J3618   5V 30mA")):
        write(d, k, 3, 11 + 4 * i, 2.8, t)
    return done(im)


# --- transparent marks


def word(s, size, ink=INK, spec="Nimbus Sans", k=26):
    return art.text(s, spec, size * k, ink, 4)


def bar_text():
    return art.text("Personal Computer 300PL", "Bodoni 72:book", 150, (20, 20, 30), 4)


def small(name, fn):
    """Pale moulded signs of the CD-ROM drive, drawn in millimetres round the middle of a 12 x 3 mm field (jack: 3 x 3)."""
    w = {"phones": 3.2, "wedge": 11.6, "skip": 9.0, "eject": 7.0}[name]
    im, d, k = clear(w, 2.8, 30, (134, 131, 122))
    fn(d, k, w / 2, 1.4, (134, 131, 122, 255))
    return done(im)


def s_phones(d, k, x, y, c):
    d.arc(((x - 1.1) * k, (y - 1.2) * k, (x + 1.1) * k, (y + 1.0) * k), 160, 380, fill=c, width=round(0.2 * k))
    for s in (-1, 1):
        rect(d, k, x + s * 0.95, y + 0.55, 0.45, 0.95, c)


def s_wedge(d, k, x, y, c):
    line(d, k, [(x - 5, y + 0.9), (x + 5, y + 0.9), (x + 5, y - 0.8), (x - 5, y + 0.9)], 0.16, c)


def tri(d, k, x, y, s, c):
    d.line([(px * k, py * k) for px, py in ((x, y - s), (x + 1.5 * s, y), (x, y + s), (x, y - s))], fill=c, width=round(0.16 * k))


def s_skip(d, k, x, y, c):
    tri(d, k, x - 3.2, y, 0.8, c)
    line(d, k, [(x - 1.2, y + 0.9), (x - 0.4, y - 0.9)], 0.16, c)
    tri(d, k, x + 0.5, y, 0.8, c)
    tri(d, k, x + 1.7, y, 0.8, c)
    line(d, k, [(x + 3.1, y - 0.8), (x + 3.1, y + 0.8)], 0.2, c)


def s_eject(d, k, x, y, c):
    rect(d, k, x - 1.9, y, 1.5, 1.5, c, 0.16)
    line(d, k, [(x - 0.4, y + 0.9), (x + 0.4, y - 0.9)], 0.16, c)
    line(d, k, [(x + 1.0, y + 0.2), (x + 2.0, y - 0.9), (x + 3.0, y + 0.2), (x + 1.0, y + 0.2)], 0.16, c)
    line(d, k, [(x + 1.0, y + 0.8), (x + 3.0, y + 0.8)], 0.18, c)


def return_sign():
    c = (24, 28, 52, 255)
    im, d, k = clear(4, 3, 30, c[:3])
    line(d, k, [(3.3, 0.5), (3.3, 1.7), (1.2, 1.7)], 0.32, c)
    d.polygon([(0.5 * k, 1.7 * k), (1.6 * k, 0.95 * k), (1.6 * k, 2.45 * k)], fill=c)
    return done(im)


def cd_mark():
    im, d, k = clear(12, 7, 30, (150, 146, 134))
    c = (150, 146, 134, 255)
    write(d, k, 6, 1.9, 1.9, "COMPACT", "Nimbus Sans:bold", c, "ms")
    f = art.font("Helvetica Neue:bold", 5.2 * k)
    d.text((6 * k, 5.6 * k), "disc", font=f, fill=c, anchor="ms")
    write(d, k, 6, 6.9, 1.0, "DIGITAL AUDIO", "Nimbus Sans:bold", c, "ms")
    return done(im)


def crt_icons():
    """Eight signs under the lamps of the G42, 8.3 mm apart, then the bracket and the power sign."""
    c = (112, 109, 98, 255)
    im, d, k = clear(68, 6, 22, c[:3])
    for i in range(8):
        x, y = 5 + 8.3 * i, 3
        if i < 6:  # a little picture tube
            d.rounded_rectangle(((x - 2.5) * k, (y - 1.9) * k, (x + (1.9 if i == 4 else 2.5)) * k, (y + 2.1) * k), radius=0.8 * k, outline=c, width=round(0.32 * k))
        if i == 0:  # trapezoid
            line(d, k, [(x - 0.7, y - 1.5), (x - 1.5, y + 1.7)], 0.3, c)
            line(d, k, [(x + 0.7, y - 1.5), (x + 1.5, y + 1.7)], 0.3, c)
        if i == 1:  # pincushion
            for q in (-1, 1):
                line(d, k, [(x + q * (0.75 + 0.85 * abs(t) ** 2), y + 0.1 + 1.6 * t) for t in (-1, -0.6, -0.2, 0.2, 0.6, 1)], 0.3, c)
        if i == 2:  # height: a second upper edge
            line(d, k, [(x - 1.7, y - 1.9), (x - 1.3, y - 2.7), (x + 1.3, y - 2.7), (x + 1.7, y - 1.9)], 0.3, c)
            line(d, k, [(x - 2.0, y - 0.6), (x - 1.2, y + 0.2), (x + 1.2, y + 0.2), (x + 2.0, y - 0.6)], 0.3, c)
        if i == 3:  # up and down
            line(d, k, [(x, y - 1.2), (x, y + 1.4)], 0.3, c)
            for q in (-1, 1):
                d.polygon([(x * k, (y + 0.1 + q * 1.6) * k), ((x - 0.7) * k, (y + 0.1 + q * 0.7) * k), ((x + 0.7) * k, (y + 0.1 + q * 0.7) * k)], fill=c)
        if i == 4:  # sideways shift: a second right edge
            line(d, k, [(x + 1.7, y - 1.8), (x + 2.6, y - 1.2), (x + 2.6, y + 1.4), (x + 1.7, y + 2.0)], 0.3, c)
            line(d, k, [(x + 0.2, y - 1.2), (x + 0.7, y), (x + 0.2, y + 1.4)], 0.3, c)
        if i == 5:  # width
            line(d, k, [(x - 1.2, y + 0.1), (x + 1.2, y + 0.1)], 0.3, c)
            for q in (-1, 1):
                d.polygon([((x + q * 1.8) * k, (y + 0.1) * k), ((x + q * 0.8) * k, (y - 0.6) * k), ((x + q * 0.8) * k, (y + 0.8) * k)], fill=c)
        if i == 6:
            disc(d, k, x, y, 0.95, c, 0.35)
            for a in range(8):
                q = math.pi * a / 4
                line(d, k, [(x + 1.4 * math.cos(q), y + 1.4 * math.sin(q)), (x + 2.2 * math.cos(q), y + 2.2 * math.sin(q))], 0.35, c)
        if i == 7:
            disc(d, k, x, y, 1.8, c, 0.4)
            d.pieslice(((x - 1.8) * k, (y - 1.8) * k, (x + 1.8) * k, (y + 1.8) * k), 270, 90, fill=c)
    return done(im)


def bracket():
    c = (112, 109, 98, 255)
    im, d, k = clear(18, 3.4, 24, c[:3])
    line(d, k, [(1, 0.5), (1, 1.8), (8.3, 1.8)], 0.35, c)
    line(d, k, [(17, 0.5), (17, 1.8), (9.7, 1.8)], 0.35, c)
    for s in (-1, 1):
        line(d, k, [(9 + s * 1.8, 1.8 - 0.8), (9 + s * 0.7, 1.8), (9 + s * 1.8, 1.8 + 0.8)], 0.4, c)
    return done(im)


def power(ink, s=5.0):
    im, d, k = clear(s, s, 30, ink)
    c, r = s / 2, s * 0.36
    d.arc(((c - r) * k, (c - r) * k, (c + r) * k, (c + r) * k), -55, 235, fill=(*ink, 255), width=round(0.09 * s * k))
    line(d, k, [(c, 0.05 * s), (c, c)], 0.09 * s, (*ink, 255))
    return done(im)


def padlock(is_open):
    c = (98, 102, 106, 255)
    im, d, k = clear(5, 6.4, 24, c[:3])
    rect(d, k, 2.0, 4.6, 3.2, 2.6, c, 0.3)
    x = 3.4 if is_open else 1.9
    d.arc(((x - 1.0) * k, 1.0 * k, (x + 1.0) * k, 3.4 * k), 180, 360, fill=c, width=round(0.3 * k))
    for s in (-1, 1):
        if not (is_open and s > 0):
            line(d, k, [(x + s * 0.85, 2.2), (x + s * 0.85, 3.4)], 0.3, c)
    return done(im)


def cross():
    im, d, k = clear(4, 4, 24, (30, 30, 32))
    line(d, k, [(0.7, 2), (3.3, 2)], 0.7, (30, 30, 32, 255))
    line(d, k, [(2, 0.7), (2, 3.3)], 0.7, (30, 30, 32, 255))
    return done(im)


def artwork(a):
    from PIL import ImageFilter

    out = {}
    at = art.Atlas(4096, 2048, bg=(120, 120, 120, 255), pad=6)
    dt = art.Atlas(2048, 1024, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("strip_low", strip_low())
    put("crt_label", crt_label())
    put("unit_label", unit_label())
    put("strip_high", strip_high())
    put("key_label", key_label())
    put("mouse_label", mouse_label())
    put("intel", intel())
    put("windows", windows())
    w, h, _s = ports.DSUB[25]
    put("db25", ports.face_art(w + 0.4, h + 0.4, ports.rows(25), bg=(62, 66, 74)))
    put("vga", vga_face())
    put("ps2", ps2_face())
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/pc_plates.png")
    put("bar", bar_text(), dt)
    put("logo_crt", mark(29, (50, 58, 118), 14), dt)
    put("logo_key", mark(24.5, (92, 112, 196), 14), dt)
    put("logo_mouse", mark(18.5, (112, 107, 97), 18), dt)
    put("icons", crt_icons(), dt)
    put("bracket", bracket(), dt)
    put("power", power((112, 109, 98)), dt)
    put("plus", word("+", 4, (90, 88, 80)), dt)
    put("minus", word("–", 4, (90, 88, 80)), dt)
    put("x32", word("32X", 4.6, (120, 118, 112), "Nimbus Sans:bold:italic"), dt)
    put("max", word("MAX", 3.0, (138, 135, 127), "Nimbus Sans:bold:italic"), dt)
    for n, s in (("phones", s_phones), ("wedge", s_wedge), ("skip", s_skip), ("eject", s_eject)):
        put(n, small(n, s), dt)
    put("return", return_sign(), dt)
    put("cd", cd_mark(), dt)
    put("locked", padlock(False), dt)
    put("unlocked", padlock(True), dt)
    put("cross", cross(), dt)
    for i, t in enumerate(("Num\nLock", "Caps\nLock", "Scroll\nLock")):
        im, d, k = clear(9, 5.6, 26)
        for j, s in enumerate(t.split("\n")):
            write(d, k, 0.4, 2.2 + 2.6 * j, 2.4, s, ink=(*INK, 255))
        put(f"led{i}", done(im), dt)
    im, d, k = clear(22, 10, 14, (120, 118, 110))
    write(d, k, 11, 4.4, 4.4, "HI-POT", "Nimbus Roman", (120, 118, 110, 255), "ms")
    write(d, k, 11, 9.2, 4.4, "OK", "Nimbus Roman", (120, 118, 110, 255), "ms")
    put("hipot", done(im), dt)
    dt.im.save(f"{a}/pc_decals.png")
    # the display's badge for the far version, bars a third thicker: baked at that size the thin ones fade (pc300pl_monitor.bold_logo)
    thick = mark(29, (50, 58, 118), 14)
    thick.putalpha(thick.getchannel("A").filter(ImageFilter.MaxFilter(5)))
    thick.save(f"{a}/pc_logo_far.png")

    import keyboard as kb

    from machines.pc300pl import input as pc300pl_input

    out["keys"] = kb.legends(pc300pl_input.keys()[0], f"{a}/pc_keys.png", leg.INK, "Nimbus Sans", leg.TOP, 11.0, (2048, 2048))
    return out


__all__ = ["LOGO", "SWATCH", "artwork"]
