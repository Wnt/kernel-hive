"""Printed matter of the Symbolics console display PE36-PCONS: the labels, signs and socket faces of its rear, drawn anew after the photos
of one unit. Serial number, owner's seal and the blank label are left out. Runs in the system Python."""

import math

import art
import ports

from machines import symbolics3600_marks as marks

INK, PAPER, ORANGE = (44, 46, 52), (232, 233, 231), (226, 106, 54)
SWATCH = {
    "flute": "#a3b2bc", "black": "#1b1b1e", "void": "#060607", "dark": "#2a2b2f", "bay": "#2b2928", "rubber": "#18181a", "jack": "#151518", "rocker": "#202329", "seam": "#3a3c3f",
    "gold": "#b7924a", "brass": "#a98f57", "board": "#1f4636", "gone": "#24262a",
}  # fmt: skip
FCC = ("\"This equipment complies with the requirements in", "Part 15 of FCC Rules for a Class A computing", "device. Operation of this equipment in a residential", "area may cause unacceptable interference to radio",
       "and TV reception requiring the operator to take", "whatever steps are necessary to correct the", "interference.\"")  # fmt: skip
FONT = "Helvetica"


def sheet(w, h, k, ground, r=2.0):
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*ground, 0))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), r * k, fill=(*ground, 255))

    def put(x, y, s, mm, ink=INK, spec=FONT, anchor="ls"):
        d.text((x * k, y * k), s, font=art.font(spec, mm * k * 1.38), fill=(*ink, 255), anchor=anchor)

    return im, d, put


def fcc(k=16):
    im, _, put = sheet(63.6, 18.4, k, PAPER, 1.4)
    for i, s in enumerate(FCC):
        put(2.6, 3.6 + 2.28 * i, s, 1.45)
    return im


def caution(k=10):
    im, d, put = sheet(154.0, 14.4, k, ORANGE, 2.2)
    for i, kind in enumerate("!z"):
        x = 9.6 + 15.4 * i
        d.polygon([((x + a) * k, b * k) for a, b in ((-5.6, 12.0), (5.6, 12.0), (0, 2.6))], fill=INK)
        if kind == "!":
            d.polygon(
                [((x + a) * k, b * k) for a, b in ((-0.75, 5.4), (0.75, 5.4), (0.4, 9.2), (-0.4, 9.2))], fill=ORANGE
            )
            d.ellipse(((x - 0.65) * k, 9.8 * k, (x + 0.65) * k, 11.1 * k), fill=ORANGE)
        else:
            bolt = ((0.8, 4.9), (-1.7, 8.4), (0.0, 8.2), (-0.9, 11.2), (1.7, 7.3), (0.1, 7.5))
            d.polygon([((x + a) * k, b * k) for a, b in bolt], fill=ORANGE)
    bold = FONT + ":style=Bold"
    put(34.8, 4.9, "CAUTION!   WARNING!", 2.2, INK, bold)
    put(34.8, 8.7, "Risk of electrical shock.", 2.1)
    x = 34.8 + art.font(FONT, 2.1 * k * 1.38).getlength("Risk of electrical shock. ") / k
    put(x, 8.7, "Do not open.", 2.1, INK, bold)
    x += art.font(bold, 2.1 * k * 1.38).getlength("Do not open. ") / k
    put(x, 8.7, "No user serviceable parts inside", 2.1)
    put(34.8, 12.4, "Refer servicing to qualified service personnel.", 2.1)
    return im


def plate(k=16):
    """The type label; the box of the serial number stays empty."""
    im, d, put = sheet(90.0, 37.6, k, PAPER, 2.0)
    d.rounded_rectangle((20.6 * k, 2.3 * k, 69.4 * k, 9.9 * k), 3.7 * k, outline=INK, width=round(0.45 * k))
    w = marks.word_label(INK, 0.030 * k / 2.6)
    s = 38.0 * k / w.width
    w = w.resize((round(w.width * s), round(w.height * s)), art.Image.LANCZOS)
    im.alpha_composite(w, (round(26.0 * k), round(3.4 * k)))
    futura = "Futura"
    typed = "Courier"

    def line(y, *items):
        for x, s, x0, x1, value in items:
            put(x, y, s, 2.55, INK, futura)
            if x1:
                d.rectangle((x0 * k, (y - 3.5) * k, x1 * k, (y + 0.7) * k), outline=INK, width=max(2, round(0.18 * k)))
                put(x0 + 1.2, y + 0.1, value, 2.3, (96, 98, 102), typed)

    line(16.2, (1.4, "MODEL", 17.6, 47.0, "PE36-PCONS"), (51.6, "SER NO.", 70.6, 88.4, ""))
    line(21.6, (1.4, "PART NO.", 23.4, 56.0, "365404"), (72.0, "REV", 82.0, 88.4, "C"))
    line(
        27.0, (1.4, "VOLTS", 16.4, 36.0, "100/117"), (41.6, "AMPS", 55.0, 61.4, "2"), (66.4, "Hz", 74.0, 88.4, "50/60")
    )
    line(32.0, (1.4, "FUSE, SLOW-BLOW:  VOLTS", 56.6, 68.0, "250"), (69.4, "AMPS", 82.0, 88.4, "4"))
    put(45.0, 36.3, "MADE IN U.S.A.", 1.7, INK, futura, "ms")
    return im


def sign(kind, k=60):
    """Signs above the sockets, traced from the square photo: speaker, picture, arrow, computer."""
    size = {"speaker": (6.2, 9.4), "picture": (8.7, 9.4), "arrow": (5.4, 5.8), "computer": (8.2, 12.0)}[kind]
    im = art.Image.new("RGBA", (round(size[0] * k), round(size[1] * k)), (*INK, 0))
    d = art.ImageDraw.Draw(im)

    def poly(*p, fill=(*INK, 255)):
        d.polygon([(a * k, b * k) for a, b in p], fill=fill)

    if kind == "speaker":
        poly((0, 2.8), (1.4, 2.8), (1.4, 6.6), (0, 6.6))
        poly((2.4, 2.8), (6.1, 0), (6.1, 9.3), (2.4, 6.6))
    elif kind == "picture":
        poly((0, 0), (8.6, 0), (8.6, 6.9), (0, 6.9))
        bow = [(1.2 + 0.25 * math.cos(math.pi * i / 8 - math.pi / 2), 1.0 + 4.9 * i / 8) for i in range(9)]
        side = [(8.6 - x, y) for x, y in reversed(bow)]
        poly(*bow, *side, fill=(*INK, 0))
        poly((0, 8.1), (8.6, 8.1), (8.6, 9.3), (0, 9.3))
    elif kind == "arrow":
        poly((0, 1.8), (2.5, 1.8), (2.5, 0), (5.3, 2.9), (2.5, 5.7), (2.5, 4.0), (0, 4.0))
    else:
        poly((0.9, 3.8), (5.7, 0), (7.5, 0.6), (2.7, 4.4))
        poly((0, 4.5), (1.9, 5.3), (1.9, 11.9), (0, 10.9))
        poly((2.8, 5.0), (8.1, 1.0), (8.1, 7.0), (2.8, 11.9))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)


def hirose():
    """Round 12-way socket with its gilt contacts."""
    pins = [(2.95 * math.cos(math.radians(a)), 2.95 * math.sin(math.radians(a)), 0.42) for a in range(10, 370, 40)]
    pins += [(1.15 * math.cos(math.radians(a)), 1.15 * math.sin(math.radians(a)), 0.42) for a in (90, 210, 330)]
    im = ports.face_art(9.2, 9.2, bg=(30, 30, 34))
    d, k = art.ImageDraw.Draw(im), ports.PPM
    for x, z, r in pins:
        x, z = (x + 4.6) * k, (4.6 - z) * k
        for q, c in ((r + 0.2, (12, 12, 13)), (r, (196, 160, 74)), (r * 0.4, (60, 46, 20))):
            d.ellipse((x - q * k, z - q * k, x + q * k, z + q * k), fill=c)
    return im


def din5():
    im = ports.face_art(12.6, 12.6, bg=(34, 34, 40))
    d, k = art.ImageDraw.Draw(im), ports.PPM
    for a in (180, 225, 270, 315, 360):
        x, z = 6.3 + 4.0 * math.cos(math.radians(a)), 6.3 - 4.0 * math.sin(math.radians(a))
        d.ellipse(((x - 0.95) * k, (z - 0.95) * k, (x + 0.95) * k, (z + 0.95) * k), fill=(6, 6, 7))
        d.rectangle(((x - 0.28) * k, (z - 0.9) * k, (x + 0.28) * k, (z + 0.7) * k), fill=(150, 146, 132))
    return im


def bnc():
    im = ports.face_art(8.8, 8.8, bg=(178, 170, 140))
    d, k = art.ImageDraw.Draw(im), ports.PPM
    for r, c in ((3.6, (120, 112, 86)), (2.5, (206, 198, 164)), (0.95, (150, 120, 52)), (0.45, (30, 24, 12))):
        d.ellipse(((4.4 - r) * k, (4.4 - r) * k, (4.4 + r) * k, (4.4 + r) * k), fill=c)
    return im


def jacks():
    """Two modular sockets side by side, their latch slots down, gilt wires in the depth."""
    k = 24
    im = art.Image.new("RGB", (round(28 * k), round(16.4 * k)), (21, 21, 24))
    d = art.ImageDraw.Draw(im)
    for x in (7.4, 20.6):
        d.rectangle(((x - 4.9) * k, 3.4 * k, (x + 4.9) * k, 10.4 * k), fill=(4, 4, 5))
        d.rectangle(((x - 3.0) * k, 10.0 * k, (x + 3.0) * k, 12.0 * k), fill=(4, 4, 5))
        d.rectangle(((x - 1.7) * k, 11.6 * k, (x + 1.7) * k, 13.4 * k), fill=(4, 4, 5))
        for i in range(4):
            a = x + (i - 1.5) * 1.02
            d.rectangle(((a - 0.2) * k, 3.6 * k, (a + 0.2) * k, 6.6 * k), fill=(128, 98, 44))
    return im


def board():
    """What shows of the controller board through the slots in the foot: a dark stand-in behind the grille, 440 x 130 mm."""
    import random

    rng, k = random.Random(4), 1.6
    im = art.Image.new("RGB", (round(440 * k), round(130 * k)), (26, 62, 48))
    d = art.ImageDraw.Draw(im)
    for j in range(5):
        for i in range(24):
            x, y, n = 6 + 18 * i, 8 + 25 * j, rng.choice((16, 20, 20))
            d.rectangle((x * k, y * k, (x + 7) * k, (y + n) * k), fill=(24, 24, 27))
    return im


def art_all(a):
    out = {"swatch": {}}
    dt = art.Atlas(1600, 1600, pad=6)
    pt = art.Atlas(1024, 1024, bg=(27, 27, 30, 255), pad=4)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("caution", caution())
    put("plate", plate(14))
    put("fcc", fcc(14))
    for s in ("speaker", "picture", "arrow", "computer"):
        put("i_" + s, sign(s, 32))
    put("rs232", art.text("RS-232C/V.24", FONT, 60, INK, 0))
    put("wave", art.text("~", FONT, 150, INK, 0))
    white = (222, 224, 226)
    put("on", art.text("I", FONT, 70, white, 0))
    put("off", art.text("O", FONT, 70, white, 0))
    dt.im.save(f"{a}/xlmon_decals.png")
    put("board", board(), pt)
    put("d25", ports.face_art(39.3, 8.7, ports.rows(25)), pt)
    put("hirose", hirose(), pt)
    put("din5", din5(), pt)
    put("bnc", bnc(), pt)
    put("jacks", jacks().resize((560, 328), art.Image.LANCZOS), pt)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/xlmon_prints.png")
    return out
