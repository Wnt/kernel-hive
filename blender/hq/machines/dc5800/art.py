"""Printed matter of the HP Compaq dc5800 Microtower and its keyboard, all drawn with Pillow: badge, stickers, card
reader legends, stamped port signs, connector faces, key legends. No serial numbers. Sources: sources.md.
"""

import math

import art
import ports

from machines.dc5800 import mark as hp
from machines.dc5800 import prints as desk
from machines.dc5800.legends import legend
from machines.pc300pl.art import clear, disc, done, line, rect
from machines.ibm5160.art import write

WHITE = (214, 214, 210)
STAMP = (74, 74, 74)
KEY = (30, 30, 32)
TOP = (6.4, 5.0)
# plain small parts sample one patch each of the plate atlas: fewer materials, fewer draws
SWATCH = {"dark": "#17181a", "black": "#0e0e0f", "void": "#050506", "gold": "#b39a5a", "rubber": "#1b1b1c", "blue": "#8fb4dc", "lime": "#b9cc62",
          "green": "#58e23c", "ledoff": "#7d828b", "kledoff": "#4b4e53", "tray": "#2c2d2f", "wheel": "#3f4144", "ledgrey": "#7c7e7a", "red": "#a8221c", "cord": "#18181a", "tongue": "#1c1c1e", "well": "#141415", "mint": "#35c496", "vgablue": "#1f45b8", "badge": "#3a3b3f", "flange": "#7d756c", "teal": "#227a72", "supply": "#b0b7ba", "lip": "#e4edf8", "lampoff": "#121214", "lens": "#a9b0a4", "lensgreen": "#2f7d4a", "bright": "#f0f1f2"}  # fmt: skip


def tiles(a, n=512):
    """Two tiles for `speck`: silver paint with fine metal flakes, and galvanised sheet with its crystals and long rolling marks."""
    import numpy as np

    rng = np.random.default_rng(58)
    v = 238 + rng.normal(0, 6, (n, n))
    v[rng.random((n, n)) < 0.03] += 15
    v[rng.random((n, n)) < 0.03] -= 20
    crystal = np.zeros((n, n))
    for size, depth in ((6, 1.6), (12, 1.8), (20, 1.4)):  # patches that meet at sharp edges, like zinc spangle
        q = n // size
        px, py, tone = rng.random((q, q)), rng.random((q, q)), rng.normal(0, depth, (q, q))
        yy, xx = np.mgrid[0:n, 0:n] / size
        best = np.full((n, n), 9.0)
        patch = np.zeros((n, n))
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                cx, cy = np.floor(xx).astype(int) + i, np.floor(yy).astype(int) + j
                d = (cx + px[cy % q, cx % q] - xx) ** 2 + (cy + py[cy % q, cx % q] - yy) ** 2
                near = d < best
                best, patch = np.where(near, d, best), np.where(near, tone[cy % q, cx % q], patch)
        crystal += patch
    crystal += rng.normal(0, 1.6, (n, 1)) + rng.normal(0, 2, (n, n)) + 240
    for name, t in (("d5_flake", v), ("d5_zinc", crystal)):
        art.Image.fromarray(np.clip(t, 0, 255).astype("uint8")).convert("RGB").save(f"{a}/{name}.png")


def poly(d, pts, k, ox, oy, fill):
    d.polygon([((x - ox) * k, (y - oy) * k) for x, y in pts], fill=fill)


def mark(im, box, dark, light):
    """The dark field of the hp mark over `im`; `box` = (left, top, height of the whole mark) in pixels."""
    d = art.ImageDraw.Draw(im)
    k = box[2] / hp.HIGH
    ox, oy = -box[0] / k, hp.TOP - box[1] / k
    for p in (hp.disc(96), *hp.BANDS):
        poly(d, p, k, ox, oy, dark)
    for p in (hp.H, hp.P):
        poly(d, p, k, ox, oy, light)
    poly(d, hp.EYE, k, ox, oy, dark)


def badge():
    """14.6 x 9.4 mm: brushed silver plate, the disc 8.7 mm across."""
    k = 60
    im = art.Image.new("RGB", (round(14.6 * k), round(9.4 * k)), (172, 175, 179))
    s = 8.73 / (2 * hp.DISC[2]) * k  # pixels to a unit
    h = hp.HIGH * s
    mark(im, (im.width / 2 - hp.DISC[0] * s, im.height / 2 - h / 2, h), (8, 8, 9), (190, 193, 197))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def intel():
    """Core 2 Duo sticker, 19 x 24 mm: silver field, swung blue foot, ring open at the upper right."""
    im, d, k = clear(19, 24, 26, (190, 196, 202))
    silver, blue, ink = (196, 200, 207, 255), (32, 58, 168, 255), (22, 78, 160, 255)
    d.rounded_rectangle((0, 7 * k, 19 * k, 24 * k), radius=0.7 * k, fill=blue)
    top = [(0, 24)] + [(0, 8.6)] + hp._arc((0, 8.6), (1.0, 1.2), (12.4, 0), 14) + hp._arc((14.6, 0), (18.9, 0.6), (19, 5.0), 8) + [(19, 12.6)]
    top += hp._arc((19, 12.6), (14.6, 22.0), (0, 22.8), 18)
    d.polygon([(x * k, y * k) for x, y in top], fill=silver)
    outside = art.Image.new("L", im.size, 0)
    o = art.ImageDraw.Draw(outside)
    o.polygon([(x * k, y * k) for x, y in [*top[1:-19], (19, 12), (19, 23.4), (18.4, 24), (0.6, 24), (0, 23.4)]], fill=255)
    lay = art.Image.new("RGBA", im.size, (22, 78, 160, 0))
    e = art.ImageDraw.Draw(lay)
    # ring in two strokes that swell: over the top to the right side, and from the left side under the word
    for t0, t1, w0, w1 in ((-132, 24, 0.16, 0.86), (196, 47, 0.3, 1.0)):
        for i in range(240):
            f = i / 239
            t = math.radians(t0 + (t1 - t0) * f)
            r = (w0 + (w1 - w0) * f**0.8) / 2
            x, y = (9.3 + 7.6 * math.cos(t)) * k, (7.3 + 5.0 * math.sin(t)) * k
            e.ellipse((x - r * k, y - r * k, x + r * k, y + r * k), fill=ink)
    lay = lay.rotate(8, center=(9.3 * k, 7.3 * k), resample=art.Image.BICUBIC)
    im.alpha_composite(lay)
    im.putalpha(outside)
    d = art.ImageDraw.Draw(im)
    write(d, k, 9.3, 9.0, 5.4, "intel", "Lucida Grande", ink, "ms")
    disc(d, k, 15.4, 4.7, 0.3, ink, 0.1)
    write(d, k, 1.2, 17.5, 3.95, "Core", "Lucida Grande", (36, 60, 150, 255), "ls")
    write(d, k, 11.8, 17.5, 3.95, "2", "Lucida Grande", (36, 60, 150, 255), "ls")
    write(d, k, 10.1, 15.2, 0.9, "TM", "Lucida Grande", (36, 60, 150, 255), "ls")
    write(d, k, 1.3, 21.2, 3.0, "Duo", "Lucida Grande", (70, 84, 140, 255), "ls")
    write(d, k, 17.2, 23.0, 2.5, "inside", "Lucida Grande", (150, 176, 232, 255), "rs")
    write(d, k, 17.3, 21.9, 0.9, "TM", "Lucida Grande", (150, 176, 232, 255), "ls")
    return done(im)


def flag(d, k, x, y, s):
    """Four waving panes; x, y the middle, s the width."""
    for i, c in enumerate(((226, 74, 18), (104, 172, 28), (44, 124, 220), (250, 178, 8))):
        a, b = (i % 2) * 2 - 1, (i // 2) * 2 - 1

        def at(u, v):
            wave = 0.075 * s * math.sin((u + 1) * math.pi) * (1 if u < 0 else 1)
            return ((x + (u * 0.5 - v * 0.085) * s) * k, (y + (v * 0.44) * s + wave + 0.05 * s * u) * k)

        u0, u1 = (0.06, 1.0) if a > 0 else (-1.0, -0.06)
        v0, v1 = (0.07, 1.0) if b > 0 else (-1.0, -0.07)
        n = 10
        pts = [at(u0 + (u1 - u0) * t / n, v0) for t in range(n + 1)] + [at(u1 + (u0 - u1) * t / n, v1) for t in range(n + 1)]
        d.polygon(pts, fill=(*c, 255))


def vista():
    """Windows Vista sticker, 18.6 x 25 mm: white, blue orb with the flag, two lines of grey type."""
    im, d, k = clear(18.6, 25, 26, (238, 238, 238))
    d.rounded_rectangle((0, 0, 18.6 * k, 25 * k), radius=1.5 * k, fill=(238, 238, 238, 255))
    cx, cy, r = 9.3, 9.3, 6.8
    for i in range(60):
        t = i / 59
        q = r * (1 - 0.94 * t)
        c = (round(16 + 50 * t), round(38 + 74 * t), round(106 + 84 * t), 255)
        disc(d, k, cx, cy + 0.22 * r * t, q, c)
    hi = art.Image.new("RGBA", im.size, (255, 255, 255, 0))
    art.ImageDraw.Draw(hi).ellipse(((cx - 5.2) * k, (cy - 6.5) * k, (cx + 5.2) * k, (cy - 0.6) * k), fill=(255, 255, 255, 44))
    im.alpha_composite(hi)
    d = art.ImageDraw.Draw(im)
    flag(d, k, cx, cy, 7.8)
    write(d, k, 9.3, 20.0, 3.2, "Windows", "Lucida Grande", (66, 66, 72, 255), "ms")
    write(d, k, 9.3, 23.3, 3.0, "Vista", "Lucida Grande", (104, 104, 110, 255), "ms")
    for x, y in ((15.6, 14.9), (13.4, 21.6)):  # registered signs beside the orb and the name
        disc(d, k, x, y, 0.42, (96, 96, 100, 255), 0.1)
        write(d, k, x, y + 0.22, 0.6, "R", "Lucida Grande", (96, 96, 100, 255), "ms")
    return done(im)


# --- transparent marks


def word(s, size, ink=WHITE, spec="Helvetica Neue", k=26):
    return art.text(s, spec, size * k, ink, 4)


def reader():
    """Legends of the 16-in-1 card reader, over its whole 100 x 25.5 mm face."""
    im, d, k = clear(100, 25.5, 14, WHITE)
    c, f = (*WHITE, 255), "Helvetica Neue"
    write(d, k, 4.6, 4.4, 2.2, "SmartMedia/xD", f, c)
    write(d, k, 53.4, 3.0, 2.2, "SD/MMC+/miniSD", f, c)
    write(d, k, 83.0, 4.5, 2.2, "USB 2.0", f, c)
    write(d, k, 4.2, 20.0, 2.2, "CompactFlash I/II", f, c)
    write(d, k, 51.8, 19.2, 2.2, "MS PRO/MS PRO Duo", f, c)
    s_white(d, k, 88.2, 16.4, 0.72)
    return done(im)


def s_white(d, k, x, y, s=1.0, c=(*WHITE, 255)):
    """USB trident."""
    q = k * s
    x, y = x / s, y / s
    disc(d, q, x - 3.9, y, 0.95, c)
    line(d, q, [(x - 3.9, y), (x + 3.4, y)], 0.45, c)
    d.polygon([((x + 4.6) * q, y * q), ((x + 2.9) * q, (y - 0.85) * q), ((x + 2.9) * q, (y + 0.85) * q)], fill=c)
    line(d, q, [(x - 2.6, y), (x - 1.2, y - 1.7), (x + 0.6, y - 1.7)], 0.4, c)
    disc(d, q, x + 0.9, y - 1.7, 0.65, c)
    line(d, q, [(x - 1.2, y), (x + 0.2, y + 1.6), (x + 1.6, y + 1.6)], 0.4, c)
    rect(d, q, x + 2.1, y + 1.6, 1.25, 1.25, c)


def front_signs():
    """Signs of the centre panel, 28.5 wide, z 134..186 (top down)."""
    im, d, k = clear(28.5, 52, 18, WHITE)
    c = (*WHITE, 255)
    top, mid = 186.0, 14.25

    def y(z):
        return top - z

    # disk drive: a can with a bar; lamp with its rays
    x, q = mid - 5, y(182.2)
    d.rounded_rectangle(((x - 1.15) * k, (q - 1.75) * k, (x + 1.15) * k, (q + 1.75) * k), radius=0.8 * k, outline=c, width=round(0.32 * k))
    line(d, k, [(x - 1.1, q - 0.95), (x + 1.1, q - 0.95)], 0.3, c)
    line(d, k, [(x, q - 0.4), (x, q + 1.0)], 0.55, c)
    x = mid + 5
    disc(d, k, x, q - 0.2, 1.05, c, 0.34)
    for i in (0.95, 1.5):
        line(d, k, [(x - 0.6, q + i), (x + 0.6, q + i)], 0.36, c)
    q -= 0.2
    for a in (0, 1, 3, 4, 5, 6, 7):
        t = math.pi * a / 4
        line(d, k, [(x + 1.45 * math.cos(t), q + 1.45 * math.sin(t)), (x + 2.2 * math.cos(t), q + 2.2 * math.sin(t))], 0.34, c)
    # microphone, headphones
    x, q = mid - 6.3, y(163.4)
    d.rounded_rectangle(((x - 0.75) * k, (q - 2.0) * k, (x + 0.75) * k, (q + 0.6) * k), radius=0.75 * k, fill=c)
    d.arc(((x - 1.35) * k, (q - 1.5) * k, (x + 1.35) * k, (q + 1.2) * k), 0, 180, fill=c, width=round(0.3 * k))
    line(d, k, [(x, q + 1.2), (x, q + 1.9)], 0.35, c)
    line(d, k, [(x - 0.8, q + 1.9), (x + 0.8, q + 1.9)], 0.3, c)
    x = mid + 6.4
    d.arc(((x - 1.6) * k, (q - 1.8) * k, (x + 1.6) * k, (q + 1.6) * k), 165, 15, fill=c, width=round(0.32 * k))
    for s in (-1, 1):
        rect(d, k, x + s * 1.35, q + 0.75, 0.75, 1.6, c)
    s_white(d, k, mid, y(138.5), 0.62)
    return done(im)


def power():
    im, d, k = clear(4, 4, 40, (86, 87, 90))
    c = (86, 87, 90, 255)
    d.arc((0.9 * k, 0.9 * k, 3.1 * k, 3.1 * k), -55, 235, fill=c, width=round(0.26 * k))
    line(d, k, [(2, 0.55), (2, 1.9)], 0.26, c)
    return done(im)


def drive_marks():
    """Faint disc marks on the tray door of the DVD writer, 130.5 x 18 mm."""
    ink = (74, 74, 78)
    im, d, k = clear(130.5, 18, 10, ink)
    c = (*ink, 255)
    x0 = 64.5
    # ReWritable box, LightScribe, DVD, RW box
    rect(d, k, x0 - 51.2, 10.2, 15.5, 6.5, c)
    hole = (24, 24, 26, 255)
    write(d, k, x0 - 51.2, 9.2, 2.0, "COMPACT", "Helvetica Neue:bold", hole, "ms")
    write(d, k, x0 - 51.2, 12.4, 3.4, "disc", "Helvetica Neue:bold", hole, "ms")
    d.ellipse(((x0 - 4.2) * k, 6.0 * k, (x0 + 4.4) * k, 9.6 * k), fill=c)
    d.ellipse(((x0 - 5.2) * k, 11.4 * k, (x0 + 3.2) * k, 14.6 * k), fill=c)
    write(d, k, x0, 11.2, 2.3, "LightScribe", "Helvetica Neue:italic", c, "ms")
    write(d, k, x0 + 40.5, 9.4, 4.0, "DVD", "Helvetica Neue:bold:italic", c, "ms")
    d.ellipse(((x0 + 35.6) * k, 10.0 * k, (x0 + 45.4) * k, 11.6 * k), fill=c)
    write(d, k, x0 + 40.5, 13.8, 1.8, "MULTI", "Helvetica Neue", c, "ms")
    d.rounded_rectangle(((x0 + 49) * k, 6.6 * k, (x0 + 59) * k, 13.4 * k), radius=1.4 * k, fill=c)
    write(d, k, x0 + 54, 11.4, 3.6, "RW", "Helvetica Neue:bold", hole, "ms")
    return done(im)


def note(d, k, x, y, c, way):
    """Note with an arrow into it (way 1) or out of it (way -1); x, y the middle of its head."""
    d.ellipse(((x - 0.85) * k, (y - 0.6) * k, (x + 0.75) * k, (y + 0.6) * k), fill=c)
    line(d, k, [(x + 0.65, y), (x + 0.65, y - 2.9)], 0.26, c)
    d.polygon([((x + 0.6) * k, (y - 3.0) * k), ((x + 1.75) * k, (y - 2.4) * k), ((x + 0.6) * k, (y - 2.0) * k)], fill=c)
    a, b = x - 2.4, x - 0.2
    line(d, k, [(a, y - 1.6), (b, y - 1.6)], 0.3, c)
    tip, foot = (b + 0.1, b - 0.9) if way > 0 else (a - 0.1, a + 0.9)
    d.polygon([(tip * k, (y - 1.6) * k), (foot * k, (y - 2.2) * k), (foot * k, (y - 1.0) * k)], fill=c)


def signs():
    """Stamped signs of the rear port field, u 30..72 across, z 212..90 down; read off a straight photograph."""
    im, d, k = clear(42, 122, 11, STAMP)
    c = (*STAMP, 255)

    def at(u, z):
        return u - 30, 212 - z

    x, y = at(33.8, 201.7)
    for i in range(3):
        line(d, k, [(x + 4.05 * i, y - 1.28), (x + 4.05 * i, y + 1.28)], 0.24, c)
    for i in range(2):
        disc(d, k, x + 2.02 + 4.05 * i, y, 1.28, c, 0.24)
    line(d, k, [(x + 10.3, y + 1.28), (x + 11.3, y - 1.28), (x + 12.3, y + 1.28)], 0.24, c)
    line(d, k, [(x + 10.7, y + 0.45), (x + 11.9, y + 0.45)], 0.22, c)
    note(d, k, *at(55.9, 200.6), c, 1)
    note(d, k, *at(68.4, 200.7), c, -1)
    x, y = at(52.4, 184.0)  # keyboard
    d.rounded_rectangle(((x - 2.42) * k, (y - 1.28) * k, (x + 2.42) * k, (y + 1.28) * k), radius=0.35 * k, outline=c, width=round(0.2 * k))
    for j in range(3):
        for i in range(7):
            if j < 2 or i in (0, 6):
                rect(d, k, x + (i - 3) * 0.62, y - 0.68 + j * 0.62, 0.34, 0.34, c)
    line(d, k, [(x - 1.35, y + 0.6), (x + 1.35, y + 0.6)], 0.34, c)
    x, y = at(51.6, 169.7)  # mouse lying on its side, tail to the right
    d.rounded_rectangle(((x - 1.68) * k, (y - 1.12) * k, (x + 1.68) * k, (y + 1.12) * k), radius=0.4 * k, outline=c, width=round(0.2 * k))
    for q in (-0.42, 0.42):
        rect(d, k, x + 0.95, y + q, 0.55, 0.55, c)
    line(d, k, [(x + 1.7, y - 0.1), (x + 2.3, y - 0.2), (x + 2.9, y + 0.3), (x + 3.5, y), (x + 4.1, y - 0.15)], 0.2, c)
    for u, z in ((35.85, 160.0), (53.1, 148.1)):  # screens: beside the socket's lug, and with the graphics step in it
        x, y = at(u, z)
        rect(d, k, x, y, 3.8, 3.15, c, 0.22)
        d.rounded_rectangle(((x - 1.2) * k, (y - 0.9) * k, (x + 1.2) * k, (y + 0.9) * k), radius=0.4 * k, outline=c, width=round(0.22 * k))
    d.rectangle(((x + 1.1) * k, (y - 0.5) * k, (x + 2.0) * k, (y + 0.6) * k), fill=(*STAMP, 0))
    line(d, k, [(x - 0.8, y + 0.1), (x + 0.1, y + 0.1), (x + 0.1, y - 0.4), (x + 0.8, y - 0.4), (x + 0.8, y + 0.5), (x + 1.6, y + 0.5), (x + 1.6, y - 0.1), (x + 2.8, y - 0.1)], 0.24, c)
    x, y = at(39.9, 128.1)
    s_white(d, k, x, y, 0.46, c)
    x, y = at(51.2, 109.0)  # network: three stations on their line
    for q, w in ((-1.5, -0.9), (1.4, -0.9), (-0.1, 0.9)):
        rect(d, k, x + q, y + w, 1.3, 0.6, c)
        line(d, k, [(x + q, y + w), (x + q, y)], 0.24, c)
    line(d, k, [(x - 2.4, y), (x + 2.4, y)], 0.24, c)
    return done(im)


def grip():
    """USB trident moulded into the plug, 12 x 22 mm, pointing at the socket."""
    im, d, k = clear(22, 12, 12, (52, 52, 55))
    s_white(d, k, 11, 6, 1.25, (52, 52, 55, 255))
    return done(im).rotate(-90, expand=True)


def cross():
    im, d, k = clear(4, 4, 24, (40, 40, 42))
    line(d, k, [(0.6, 2), (3.4, 2)], 0.75, (40, 40, 42, 255))
    line(d, k, [(2, 0.6), (2, 3.4)], 0.75, (40, 40, 42, 255))
    return done(im)


# --- connector faces


def vga_face():
    h = [((i - 2) * 2.29 + (0.6 if j == 1 else -0.55), (1 - j) * 1.98, 0.55) for j in range(3) for i in range(5)]
    return ports.face_art(17.3, 8.7, h, bg=(58, 94, 214))


def ps2_face(bg):
    """9.6 x 9.6 mm: coloured insert in its black well, with the three key slots, the peg hole and six contacts."""
    k, black = 40, (9, 9, 10)
    im = art.Image.new("RGB", (round(9.6 * k), round(9.6 * k)), black)
    d = art.ImageDraw.Draw(im)

    def at(x, z, w, h):
        return ((4.8 + x - w / 2) * k, (4.8 - z - h / 2) * k, (4.8 + x + w / 2) * k, (4.8 - z + h / 2) * k)

    d.ellipse(at(0, 0, 8.5, 8.5), fill=bg)
    d.rectangle(at(0, -4.0, 1.7, 1.8), fill=black)
    for s in (-1, 1):
        d.rectangle(at(s * 3.5, 2.9, 1.7, 1.7), fill=black)
        for x, z in ((2.1, -1.35), (2.45, 0.5), (0.95, 2.4)):
            d.ellipse(at(s * x, z, 1.15, 1.15), fill=black)
    d.rectangle(at(0, -1.1, 1.45, 1.95), fill=black)
    return im.resize((192, 192), art.Image.LANCZOS).transpose(art.Image.Transpose.FLIP_TOP_BOTTOM)


def placed(q):
    """Items for art.keytop; a "mid" word is centred on its key."""
    out = []
    for kind, x, y, s, v in q.items:
        if kind == "mid":
            x, kind = max(0.4, (q.w - TOP[0] - art.font("Helvetica Neue", s * 40 * 1.36).getlength(v) / 40) / 2), "t"
        out.append((kind, x, y, s, v))
    return out


def key_atlas(keys, path, ppm=11.0, size=(2048, 2048)):
    """White legends on black caps: `keyboard.legends` draws dark on white only."""
    at = art.Atlas(*size, bg=(*KEY, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (12, 12), KEY))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    rects = []
    for q in keys:
        q.items = placed(q)
        rects.append(at.add(art.keytop(q.w - TOP[0], q.h - TOP[1], q.items, (222, 222, 218), "Helvetica Neue", ppm, KEY)) if q.items else mid)
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


def artwork(a):
    out = {}
    at = art.Atlas(2048, 1024, bg=(40, 40, 42, 255), pad=6)
    dt = art.Atlas(2048, 2048, pad=6)

    def put(name, pic, atlas=at):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("badge", badge())
    put("vga", vga_face())
    put("ps2k", ps2_face((128, 114, 204)))
    put("ps2m", ps2_face((80, 178, 140)))
    put("dvid", desk.dvid_face())
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = at.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/d5_plates.png")
    tiles(a)
    port = signs()
    half = port.height // 2
    prints = (("signs1", port.crop((0, 0, port.width, half))), ("signs2", port.crop((0, half, port.width, 2 * half))),
                   ("front", front_signs()), ("intel", intel()), ("vista", vista()), ("reader", reader()),
                   ("name", desk.traced(desk.COMPAQ, WHITE, 80, 2)), ("drive", drive_marks()), ("grip", grip()), ("power", power()), ("cross", cross()),
                   ("hpwhite", desk.roundel((222, 222, 220))), ("hpfront", desk.roundel((58, 59, 62))), ("hpdark", desk.hpbox(33, 21.6, (58, 59, 63), (104, 105, 110), (30, 30, 33))),
                   ("hpkeys", desk.hpbox(14.6, 9.0, (24, 24, 26), (206, 206, 202), (24, 24, 26))), ("lcdname", desk.traced(desk.L1950G, (58, 58, 62))),
                   ("optical", word("Optical", 2.6, (150, 150, 152), "Futura:medium", 40)), ("tco", desk.tco()), ("kmenu", desk.button("menu")), ("kminus", desk.button("minus")),
                   ("kplus", desk.button("plus")), ("kpower", desk.button("power")), ("lamps", desk.lamps()), ("notice", desk.notice()))  # fmt: skip
    for n, pic in sorted(prints, key=lambda q: -q[1].height):  # shelves of like height waste no room
        f = {"signs1": 0.85, "signs2": 0.85, "front": 0.76, "reader": 0.85, "hpwhite": 0.8, "hpfront": 0.8, "intel": 0.72, "vista": 0.72, "notice": 0.72, "tco": 0.7, "name": 0.7, "lcdname": 0.8, "optical": 0.7, "hpdark": 0.45}.get(n, 1)
        pic = pic.resize((round(pic.width * f), round(pic.height * f)), art.Image.LANCZOS) if f < 1 else pic
        put(n, pic, dt)
    dt.im.save(f"{a}/d5_decals.png")

    from machines.dc5800 import kbd as dc5800_kbd

    out["keys"] = key_atlas(dc5800_kbd.keys()[0], f"{a}/d5_keys.png")
    return out


__all__ = ["KEY", "SWATCH", "TOP", "artwork", "legend"]
