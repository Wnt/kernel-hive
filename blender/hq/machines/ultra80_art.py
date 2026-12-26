"""Printed matter of the Ultra 80: badge, marks, port faces, labels, perforated sheets. Everything is drawn; Sun's own
photo (kasikirja-U80_front_zoom, _rear_zoom) gives the wording, colours and places. No serial numbers."""

import math

import art
import ports as pt
import sun_mark
from machines import ultra80_case as uc
from machines import ultra80_desk as desk

BLUE = (52, 62, 130)
LEG = (52, 58, 66)
SWATCH = {
    "dark": "#141416", "gold": "#b08d3e", "white": "#dddddb", "red": "#c62a3c", "blank": "#7d7b74", "card": "#a9a69d",
    "cable": "#c9c8c4", "led": "#5c7a52", "shade": "#8a918e", "black": "#17171a", "violet": "#5a5588", "lampkey": "#2c3a2e",
}  # fmt: skip


def canvas(w, h, k, ink=LEG, bg=None):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), bg or (*ink, 0))
    return im, art.ImageDraw.Draw(im)


def perforation(name, k=7):
    """Sheet metal with round holes; the holes are transparent. White where there is metal, so the material colours it."""
    rows, p, step, dia, _ = uc.FIELDS[name]
    w, h = uc.field_size(name)
    s = 3
    im = art.Image.new("L", (round(w * k * s), round(h * k * s)), 255)
    tone = art.Image.new("L", im.size, 234)
    d, e = art.ImageDraw.Draw(im), art.ImageDraw.Draw(tone)
    for j, n in enumerate(rows):
        z = (1 + dia / 2 + step * j) * k * s
        for i in range(n < 0, abs(n)):
            x = (w / 2 + (i - (abs(n) - 1) / 2) * p) * k * s
            r = dia / 2 * k * s
            d.ellipse((x - r, z - r, x + r, z + r), fill=0)
            r += 0.42 * k * s  # the drawn-in edge of each hole catches the light
            e.ellipse((x - r, z - r, x + r, z + r), fill=255)
    a = im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)
    t = tone.resize(a.size, art.Image.LANCZOS)
    out = art.Image.merge("RGBA", (t, t, t, a))
    out.putalpha(a)
    return out


def badge(k=26):
    """ULTRA 80 elite: brush capitals and a red figure on white, a blue bar with spaced letters below. 52.2 x 14.6 mm."""
    s = 2
    q = k * s
    w, h = 52.2, 14.6
    im, d = canvas(w, h, q, bg=(208, 204, 196, 255))
    ink = (62, 50, 116)

    def brush(pts, a, b):
        """A pen stroke that swells from a to b."""
        n = 40
        p = [pts[0]]
        for u, v in zip(pts, pts[1:], strict=False):
            p += [(u[0] + (v[0] - u[0]) * i / n, u[1] + (v[1] - u[1]) * i / n) for i in range(1, n + 1)]
        for i, (x, y) in enumerate(p):
            r = (a + (b - a) * i / len(p)) * 0.72
            d.ellipse(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), fill=ink)

    brush([(9.9, 2.5), (10.0, 7.1), (13.3, 3.0)], 0.95, 0.6)  # U
    brush([(13.3, 3.0), (12.4, 7.9)], 0.75, 0.4)
    brush([(15.4, 2.7), (13.8, 7.6), (17.0, 6.0)], 0.8, 0.5)  # L
    brush([(16.3, 3.0), (21.8, 2.0)], 0.75, 0.5)  # T
    brush([(19.4, 2.5), (17.9, 7.3)], 0.8, 0.55)
    brush([(21.9, 3.2), (20.3, 7.1)], 0.75, 0.5)  # R
    brush([(21.6, 3.2), (24.8, 3.0), (24.1, 4.4), (21.7, 5.4), (24.4, 7.2)], 0.6, 0.6)
    brush([(24.4, 6.9), (27.6, 2.5), (29.6, 7.4)], 0.7, 0.4)  # A
    brush([(25.2, 5.6), (30.2, 4.9)], 0.45, 0.35)
    f = art.font("Helvetica:bold", 8.1 * q)
    pic = art.Image.new("L", (round(20 * q), round(12 * q)), 0)
    art.ImageDraw.Draw(pic).text((2 * q, 0), "80", font=f, fill=255, stroke_width=round(0.12 * q))
    pic = pic.crop(pic.getbbox()).resize((round(9.4 * q), round(5.5 * q)), art.Image.LANCZOS)
    im.paste((198, 38, 58), (round(33.4 * q), round(2.0 * q)), pic)
    d.rectangle((0, 10.0 * q, w * q, h * q), fill=(76, 66, 138))
    f = art.font("Helvetica:bold", 3.0 * q)
    for i, c in enumerate("elite"):
        d.text(((15.0 + 3.6 * i) * q, 12.2 * q), c, font=f, fill=(204, 212, 232), anchor="mm")
    f = art.font("Helvetica:bold", 5.0 * q)  # red letters straight on the bar, as the "expert 3D-LITE" badge of the video has them
    pic = art.Image.new("L", (round(12 * q), round(8 * q)), 0)
    art.ImageDraw.Draw(pic).text((q, 0), "3D", font=f, fill=255, stroke_width=round(0.16 * q))
    pic = pic.crop(pic.getbbox()).resize((round(6.4 * q), round(3.2 * q)), art.Image.LANCZOS)
    im.paste((204, 40, 66), (round(31.6 * q), round(10.7 * q)), pic)
    d.rectangle((0, 0, w * q - 1, h * q - 1), outline=(176, 172, 164), width=round(0.16 * q))
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def driven(k=24, ink=BLUE):
    """ULTRASPARC DRIVEN: the word, a swoosh through it and a dot under it. 24 x 11 mm."""
    s = 3
    q = k * s
    im, d = canvas(24, 11, q, ink)
    c = (*ink, 255)
    f = art.font("Helvetica:bold:italic", 3.5 * q)
    x = 0.4
    for ch in "ULTRASPARC":
        d.text((x * q, 6.2 * q), ch, font=f, fill=c, anchor="ls")
        x += d.textlength(ch, font=f) / q - 0.12
    f2 = art.font("Helvetica:bold", 1.5 * q)
    for i, ch in enumerate("DRIVEN"):
        d.text(((1.2 + 1.9 * i) * q, 8.0 * q), ch, font=f2, fill=c, anchor="ls")
    for i in range(220):  # the swoosh: an ellipse whose line swells towards the right
        a = math.radians(200 + 220 * i / 219)
        r = 0.10 + 0.34 * math.sin(math.pi * i / 219) ** 2
        px, py = 13.0 + 5.4 * math.cos(a), 5.0 + 4.1 * math.sin(a)
        if i > 175:
            px -= (i - 175) * 0.02
        d.ellipse(((px - r) * q, (py - r) * q, (px + r) * q, (py + r) * q), fill=c)
    d.ellipse((11.2 * q, 8.6 * q, 13.2 * q, 10.6 * q), fill=c)
    return im.resize((round(24 * k), round(11 * k)), art.Image.LANCZOS)


def label(k=16, pn="600-5948-05"):
    """The part-number sticker under the fan vent: bars and part number, the serial line left blank. 54.4 x 22 mm."""
    w, h = 54.4, 22.0
    im, d = canvas(w, h, k, bg=(236, 238, 240, 255))
    seed = 5
    for y, x1 in ((2.0, 44.6), (9.6, 38.0)):
        x = 13.6
        while x < x1:
            seed = (seed * 73 + 41) % 1009
            b = 0.32 if seed % 3 else 0.62
            d.rectangle((x * k, y * k, (x + b) * k, (y + 4.6) * k), fill=(58, 56, 52, 255))
            x += b + (0.34 if seed % 5 > 1 else 0.7)
    d.text((14 * k, 8.9 * k), f"PN: {pn}" if pn else "", font=art.font("Helvetica:bold", 1.9 * k), fill=(40, 40, 42, 255), anchor="ls")
    d.polygon([(0, h * k), (0, 19.2 * k), (2.8 * k, h * k)], fill=(170, 184, 190, 255))
    return im


def usb_face():
    return pt.face_art(12.4, 5.0, slots=[(0, 0.9, 11, 1.7, (214, 212, 204)), *((-3.5 + x, -0.1, 0.9, 0.35, (150, 120, 60)) for x in (0, 2.5, 4.5, 7))])


def socket8():
    """Eight-way mini-DIN socket: grey insert, eight holes, the key at the foot."""
    r8 = [(-2.4, 1.9), (0, 2.1), (2.4, 1.9), (-3.0, -0.4), (0, -0.4), (3.0, -0.4), (-1.35, -2.7), (1.35, -2.7)]
    return pt.face_art(9.6, 9.6, [(x, z, 0.62) for x, z in r8], [(0, -4.3, 1.8, 1.2, (8, 8, 9)), (-4.4, 0.6, 1.0, 1.4, (8, 8, 9)), (4.4, 0.6, 1.0, 1.4, (8, 8, 9))], bg=(74, 78, 84))


def wide68():
    """68-way SCSI: two rows of 34 fine contacts."""
    s = [(0, 0, 42.4, 4.4, (52, 50, 48))]
    for i in range(34):
        x = (i - 16.5) * 1.24
        s += [(x, z, 0.62, 1.2, (150, 118, 100)) for z in (1.35, -1.35)]
    return pt.face_art(43.2, 5.6, slots=s, bg=(26, 26, 28))


def legend(kind, k=26, ink=LEG):
    """Port icons of the rear sheet, 8 x 6 mm fields."""
    s = 3
    q = k * s
    w, h = 9.0, 7.0
    im, d = canvas(w, h, q, ink)
    c, t = (*ink, 255), round(0.3 * q)

    def line(*p, t=t):
        d.line([(x * q, y * q) for x, y in p], fill=c, width=t, joint="curve")

    def text(st, x, y, mm):
        d.text((x * q, y * q), st, font=art.font("Helvetica:medium", mm * 1.36 * q), fill=c, anchor="mm")

    def ring(x, y, r, a=0, b=360):
        d.arc(((x - r) * q, (y - r) * q, (x + r) * q, (y + r) * q), a, b, fill=c, width=t)

    if kind == "kbd":
        d.rectangle((1.0 * q, 1.8 * q, 8.0 * q, 5.0 * q), outline=c, width=t)
        line((2.7, 1.8), (2.7, 5.0))
        line((6.3, 1.8), (6.3, 5.0))
    elif kind == "tp":
        text("TP", 4.5, 1.6, 2.6)
        line((2.6, 3.9), (1.3, 5.1), (2.6, 6.3))
        line((6.4, 3.9), (7.7, 5.1), (6.4, 6.3))
        for x in (3.3, 4.5, 5.7):
            d.ellipse(((x - 0.28) * q, 4.82 * q, (x + 0.28) * q, 5.38 * q), fill=c)
    elif kind == "scsi":
        line((5.0, 2.0), (4.0, 1.2), (1.6, 3.5), (4.0, 5.8), (6.2, 3.7), (4.2, 3.7))
    elif kind == "par":
        line((3.0, 5.0), (4.2, 1.8))
        line((4.8, 5.0), (6.0, 1.8))
    elif kind == "phones":
        ring(4.5, 3.3, 2.0, 140, 400)
        for x in (2.5, 5.5):
            line((x, 5.2), (x + 1.0, 5.2))
    elif kind in ("out", "in"):
        ring(4.5, 4.2, 1.8)
        line((4.5, 0.7), (4.5, 4.0))
        y, f = (0.7, 1) if kind == "out" else (4.2, -1)
        line((3.8, y + 0.9 * f), (4.5, y), (5.2, y + 0.9 * f))
    elif kind == "mic":
        ring(4.7, 3.4, 1.7, -170, 150)
        line((2.6, 1.6), (2.6, 5.2))
        line((2.6, 5.2), (3.6, 5.2))
    elif kind.startswith("mon"):
        d.rounded_rectangle((2.0 * q, 0.5 * q, 7.0 * q, 3.9 * q), 0.9 * q, outline=c, width=t)
        line((1.0, 0.4), (1.0, 4.0))
        line((8.0, 0.4), (8.0, 4.0))
        text(kind[3:], 4.5, 5.8, 2.0)
    elif kind.startswith("pci"):
        text("PCI " + kind[3], 4.5, 1.7, 2.4)
        if kind.endswith("66"):
            text("66", 4.5, 5.0, 2.3)
    elif kind == "slash":
        line((0.8, 4.4), (8.2, 2.2), t=round(0.24 * q))
    elif kind == "arrow":
        for o in (0.0, 1.0):
            line((3.4 + o * 0.7, 2.2 - o * 0.7 + 1.4), (6.6 + o * 0.7, 5.4 - o * 0.7 + 1.0))
        line((1.8, 4.6), (2.0, 1.4), (5.2, 1.4))
    elif kind == "power":
        ring(4.5, 3.4, 1.6, -50, 230)
        line((4.5, 1.0), (4.5, 3.2))
    elif kind[0] == "s":
        text(kind[1], 4.5, 3.4, 2.4)
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


ICONS = ("kbd", "tp", "scsi", "par", "phones", "out", "in", "mic", "mon0", "mon1", "slash", "pci4", "pci3", "pci2", "pci166", "arrow", "power", "sA", "sB")


def crescent(k=10):
    """The shallow hollow under the drive bezel, as the shade it has in the front photo. 169 x 12 mm."""
    s = 2
    w, h = 169, 12
    im = art.Image.new("L", (w * k * s, h * k * s), 0)
    d = art.ImageDraw.Draw(im)
    pts = [(w * k * s * i / 80, h * k * s * (1 - abs(2 * i / 80 - 1) ** 2.4)) for i in range(81)]
    d.polygon([(0, 0), *pts, (w * k * s, 0)], fill=30)
    a = im.resize((w * k, h * k), art.Image.LANCZOS)
    out = art.Image.new("RGBA", a.size, (74, 72, 90, 0))
    out.putalpha(a)
    return out


def groove(k=22):
    """Dark line along the lower edge of an air intake. 60 x 4.7 mm."""
    s = 3
    w, h = 60, 4.7
    im = art.Image.new("L", (w * k * s, round(h * k * s)), 0)
    d = art.ImageDraw.Draw(im)
    for i in range(1201):
        u = i / 600 - 1
        r = (0.10 + 0.24 * (1 - u * u)) * k * s
        x, z = w * k * s * i / 1200, (h - 0.4) * k * s * (1 - u * u)
        d.ellipse((x - r, z - r, x + r, z + r), fill=215)
    a = im.resize((w * k, round(h * k)), art.Image.LANCZOS)
    out = art.Image.new("RGBA", a.size, (50, 48, 64, 0))
    out.putalpha(a)
    return out


def pressed(px=300, depth=0.5, mm=101.6):
    """The Sun mark sunk into a cover: its own colour, dark under the upper left edges, light on the lower right ones."""
    mark = sun_mark.brand(px, (0, 0, 0)).getchannel("A")
    pad = 12
    m = art.Image.new("L", (mark.width + 2 * pad, mark.height + 2 * pad), 0)
    m.paste(mark, (pad, pad))
    k = mark.width / mm
    ch = art.Image.eval

    def moved(dx, dy):
        out = art.Image.new("L", m.size, 0)
        out.paste(m, (round(dx * k), round(dy * k)))
        return ch(out, lambda v: 255 - v)

    dark = sun_mark.ImageChops.multiply(m, moved(0.7 * depth, depth))
    light = sun_mark.ImageChops.multiply(m, moved(-0.6 * depth, -0.8 * depth))
    out = art.Image.new("RGBA", m.size, (92, 84, 78, 0))
    out.putalpha(sun_mark.ImageChops.add(ch(dark, lambda v: v * 170 // 255), ch(m, lambda v: v * 16 // 255)))
    glow = art.Image.new("RGBA", m.size, (255, 252, 246, 0))
    glow.putalpha(ch(sun_mark.ImageChops.subtract(light, dark), lambda v: v * 120 // 255))
    return art.Image.alpha_composite(out, glow).crop((pad, pad, m.width - pad, m.height - pad))


def type_label(k=7):
    """Type label under the machine: maker, ratings, approval marks. The lines for part and serial number are left blank. 131 x 107 mm."""
    w, h = 131.0, 107.0
    s = 2
    q = k * s
    im, d = canvas(w, h, q, bg=(222, 218, 212, 255))
    ink = (44, 42, 46, 255)
    sun = sun_mark.brand(round(12.5 * q), ink[:3])
    im.paste(ink, (round(2.4 * q), round(1.6 * q)), sun.getchannel("A"))

    def say(x, y, mm, *rows, spec="Helvetica:bold", step=1.6):
        for i, st in enumerate(rows):
            d.text((x * q, (y + mm * step * i) * q), st, font=art.font(spec, mm * 1.36 * q), fill=ink, anchor="ls")

    def frame(x, y, a, b, t=0.3):
        d.rectangle((x * q, y * q, (x + a) * q, (y + b) * q), outline=ink, width=round(t * q))

    def ring(x, y, a, b, t=0.45):
        d.ellipse(((x - a) * q, (y - b) * q, (x + a) * q, (y + b) * q), outline=ink, width=round(t * q))

    say(14.5, 21.0, 1.9, "ELECTRICAL RATINGS: ~100-120V/200-240V, 47-63Hz, 9A/4A", "COMPLIANCE MODEL NUMBER: 180", "SERVICE CODE: A27", step=1.95)
    ring(116.5, 18.4, 8.0, 5.2, 0.7)
    say(112.6, 20.6, 4.2, "K")
    say(14.4, 38.0, 4.8, "FC")
    say(26.5, 34.6, 1.2, "Tested To Comply", "With FCC Standards")
    say(14.6, 41.4, 1.2, "FOR HOME OR OFFICE USE")
    ring(50.0, 36.4, 4.6, 4.6)
    say(46.8, 38.4, 3.8, "UL")
    ring(82.0, 36.0, 6.6, 4.4, 0.3)
    say(77.2, 37.2, 2.2, "energy", spec="Helvetica:bold:italic")
    frame(95.0, 34.4, 29.0, 5.2)
    frame(14.6, 45.0, 26.0, 8.0)
    ring(19.2, 49.0, 2.5, 2.5, 0.8)
    say(25.4, 50.8, 3.4, "N218", spec="Helvetica:medium")
    frame(47.0, 46.0, 7.6, 6.6)
    say(56.0, 51.8, 4.2, "GS")
    frame(71.0, 45.0, 13.6, 8.4)
    say(74.6, 50.8, 3.0, "VCI")
    say(90.0, 52.2, 5.4, "C E")
    ring(113.0, 49.0, 5.2, 4.0, 0.3)
    say(110.0, 50.6, 3.2, "PC")
    say(14.8, 60.4, 1.45, "This Class B digital apparatus meets all requirements of the Canadian Interference-", "Causing Equipment Regulations.", spec="Helvetica:medium")
    say(14.8, 67.8, 1.45, "Cet appareil numerique de la classe B respecte toutes les exigences du Reglements", "sur le materiel brouilleur du Canada.", spec="Helvetica:medium")
    say(14.8, 75.0, 1.3, "PN:")
    say(14.8, 88.0, 1.3, "SN:")
    say(14.8, 100.0, 1.3, "Assembled in USA", spec="Helvetica:medium")
    say(14.8, 103.6, 1.1, "Sun, Sun Microsystems, and the Sun logo are trademarks or registered trademarks of Sun Microsystems, Inc.", spec="Helvetica:medium")
    return im.resize((round(w * k), round(h * k)), art.Image.LANCZOS)


def rating(k=20):
    """Pressed into the supply's plate: three lines and an L-shaped rule, as light relief. 38 x 21 mm."""
    w, h = 38.0, 21.0
    im, d = canvas(w, h, k, (214, 220, 222))
    f = art.font("Helvetica:medium", 3.6 * 1.3 * k)
    for o, c in ((0.22, (62, 66, 68, 190)), (0.0, (222, 228, 230, 235))):
        for i, st in enumerate(("100-120V 9A AC", "200-240V 4A AC", "47-63Hz  875W")):
            d.text(((3 + o) * k, (5.0 + 5.2 * i + o) * k), st, font=f, fill=c, anchor="ls")
        d.line([((1.4 + o) * k, (1.6 + o) * k), ((1.4 + o) * k, (18.6 + o) * k), ((35 + o) * k, (18.6 + o) * k)], fill=c, width=round(0.3 * k))
    return im


def faces(put):
    """Contact faces that both machines use."""
    put("db25", pt.face_art(39.3, 8.7, pt.rows(25)))
    pins = [(-2.8 + 2.77 * i, 1.4, 0.55) for i in range(5)] + [(-2.8 + 2.77 * i, -1.4, 0.55) for i in range(5)]
    put("13w3", pt.face_art(39.3, 8.7, pins, coax=[(x, 0, 2.7) for x in (-14.5, -7.7, 14.7)]))
    put("minidin", socket8())
    put("wide68", wide68())
    f = art.Image.new("RGB", (100, 100), (150, 151, 150))
    d = art.ImageDraw.Draw(f)
    d.ellipse((8, 8, 92, 92), fill=(190, 191, 190))
    d.rectangle((20, 43, 80, 57), fill=(44, 44, 46))
    d.rectangle((43, 20, 57, 80), fill=(44, 44, 46))
    put("cross", f)


def sheets(a, decals, prints, swatch=SWATCH, fields=None):
    """Fill the three atlases and return the art dict."""
    out = {}
    at = art.Atlas(2048, 3072, (*LEG, 0), 6)
    for n, pic in sorted(decals.items(), key=lambda q: -q[1].height):
        out[n] = (at.add(pic), pic.width / pic.height)
    at.im.save(f"{a}/decals.png")
    pr = art.Atlas(2048, 2048, (120, 120, 120, 255), 6)
    for n, pic in sorted(prints.items(), key=lambda q: -q[1].height):
        out[n] = (pr.add(pic.convert("RGBA")), pic.width / pic.height)
    for n, c in swatch.items():
        out["sw_" + n] = (pr.add(art.Image.new("RGBA", (24, 24), c)), 1)
    pr.im.convert("RGB").save(f"{a}/print.png")
    vt = art.Atlas(2048, 2048, (255, 255, 255, 255), 6)
    for n in fields or uc.FIELDS:
        pic = perforation(n)
        out[n] = (vt.add(pic), pic.width / pic.height)
    vt.im.save(f"{a}/vents.png")
    return out


def artwork(a):
    prints = {}

    def put(n, pic):
        prints[n] = pic

    faces(put)
    put("badge", badge())
    put("label", label())
    put("type", type_label())
    decals = {"sun": sun_mark.brand(360, BLUE), "side": pressed(), "driven": driven(), "crescent": crescent(), "groove": groove(), "rating": rating()}
    more, flat, keys = desk.artwork(a, usb=False)
    decals |= more | {"osd": desk.controls(lamps=True)}
    prints |= flat
    decals |= {"i_" + n: legend(n, ink=(150, 158, 156) if n == "power" else LEG) for n in ICONS}
    return sheets(a, decals, prints) | {"type6": keys}
