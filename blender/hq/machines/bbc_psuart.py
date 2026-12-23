"""Printed matter of the BBC Micro's power supply: labels, both sides of its board, windings and its
yellow passivated steel. Pillow only, no photo is used. put_text also serves bbc_inart.py."""

import random

import art
from machines.bbc_art import face as sys_face

TINNED = (212, 214, 208)


def put_text(im, x, y, s, px, ink, turn=0, anchor="mm", name="helvb", wide=1.0):
    f = sys_face(name, px * 1.35)
    b = f.getbbox(s)
    t = art.Image.new("L", (max(1, b[2] - b[0]) + 8, max(1, b[3] - b[1]) + 8), 0)
    art.ImageDraw.Draw(t).text((4 - b[0], 4 - b[1]), s, font=f, fill=255)
    if wide != 1:
        t = t.resize((round(t.width * wide), t.height), art.Image.LANCZOS)
    if turn:
        t = t.rotate(turn, expand=True, resample=art.Image.BICUBIC)
    x0 = x if anchor == "lm" else x - t.width / 2
    im.paste(ink, (round(x0), round(y - t.height / 2)), t)


def supply_label(k=10):
    """Label of the Astec AA11660, 80 x 52 mm; drawn upright, it lies with its foot to the rear."""
    ss = 2
    u = k * ss
    red, white = (188, 28, 40), (236, 234, 228)
    im = art.Image.new("RGB", (80 * u, 52 * u), white)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 14 * u, 80 * u, 45 * u), fill=red)

    def t(x, y, s, mm, ink, anchor="mm", wide=1.0, name="helvb"):
        put_text(im, x * u, y * u, s, mm * u, ink, 0, anchor, name, wide)

    t(40, 2.9, "MICRO COMPUTER POWER SUPPLY", 2.3, red, wide=1.24, name="helv")
    t(40, 7.0, "MODEL  Nº AA11660", 2.3, red, wide=1.24, name="helv")
    t(40, 11.2, "output+5V/3.75A,−5V/0.1A,+12V/1.25A", 2.4, red, wide=1.1, name="helv")
    t(38, 17.6, "CAUTION", 3.8, white, wide=1.2)
    for i, s in enumerate(
        (
            "Hazard of Electric Shock.",
            "No user serviceable parts",
            "inside this Power Supply",
            "Disconnect from mains supply",
            "before removing mounting screws",
        )
    ):
        t(7, 23.0 + i * 4.6, s, 2.5, white, "lm", 1.12)
    t(40, 48.6, "INSULATION     CLASS     1", 2.5, red, wide=1.2, name="helv")
    d.polygon(
        [
            (q[0] * u, q[1] * u)
            for q in (
                (76, 18),
                (72, 24.5),
                (74.2, 25),
                (68.5, 34),
                (68, 31),
                (66, 36),
                (71, 34.6),
                (69.6, 33.6),
                (77, 23.6),
                (74.6, 23.2),
                (77.5, 18.2),
            )
        ],
        fill=white,
    )
    return im.resize((80 * k, 52 * k), art.Image.LANCZOS)


def danger():
    im = art.Image.new("RGB", (260, 170), (236, 234, 228))
    d = art.ImageDraw.Draw(im)
    d.rounded_rectangle((14, 12, 246, 84), 34, fill=(24, 24, 26))
    d.rounded_rectangle((24, 20, 236, 76), 28, fill=(196, 34, 44))
    put_text(im, 130, 48, "DANGER", 32, (236, 234, 228))
    put_text(im, 130, 126, "HIGH VOLTAGE", 25, (24, 24, 26), wide=0.92)
    return im


def supply_board(k=8):
    """Under side of the supply's tan board: black print round the parts, 80 x 155 mm."""
    rnd = random.Random(660)
    im = art.Image.new("RGB", (80 * k, 155 * k), (188, 166, 124))
    d = art.ImageDraw.Draw(im)
    ink, n = (44, 40, 34), 1
    for y in range(6, 150, 7):
        for x in range(6, 78, 12):
            a, b = x + rnd.uniform(-2, 2), y + rnd.uniform(-1.5, 1.5)
            kind = rnd.random()
            if kind < 0.55:
                d.rectangle((a * k - 26, b * k - 9, a * k + 26, b * k + 9), outline=ink, width=2)
            elif kind < 0.75:
                d.ellipse((a * k - 22, b * k - 22, a * k + 22, b * k + 22), outline=ink, width=2)
            put_text(im, a * k + 4, b * k - 20, f"{rnd.choice('RRRCCD')}{n}", 13, ink, rnd.choice((0, 0, 90)))
            n += 1
    put_text(im, 40 * k, 57 * k, "WARNING", 22, ink)
    return im


def supply_solder(k=7):
    """The solder side as it shows in the slots of the cover, 80 x 20 mm."""
    rnd = random.Random(11)
    im = art.Image.new("RGB", (80 * k, 20 * k), (26, 98, 70))
    d = art.ImageDraw.Draw(im)
    for _ in range(26):
        x, y, w, h = rnd.randrange(540), rnd.randrange(130), rnd.randrange(20, 90), rnd.randrange(8, 34)
        d.rectangle((x, y, x + w, y + h), fill=(48, 132, 94))
    for _ in range(70):
        x, y = rnd.randrange(556), rnd.randrange(136)
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=TINNED)
    return im


def choke_faces():
    """Window of the flat choke with its red winding, and a ring choke seen from its end."""
    window = art.Image.new("RGB", (156, 54), (36, 34, 34))
    d = art.ImageDraw.Draw(window)
    for x in range(8, 150, 7):
        d.line([(x, 6), (x + 3, 48)], fill=(150, 62, 40), width=4)
    ring = art.Image.new("RGB", (96, 84), (24, 22, 22))
    d = art.ImageDraw.Draw(ring)
    for y in range(6, 82, 8):
        d.line([(12, y), (84, y + 4)], fill=(206, 116, 56), width=5)
    d.ellipse((34, 28, 62, 56), fill=(18, 16, 16))
    return window, ring


def passivated(out, w=512):
    """Yellow chromate on steel: greenish gold with pink and blue clouds."""
    rnd = random.Random(11660)
    small = art.Image.new("RGB", (7, 7))
    tones = [
        (218, 204, 156),
        (210, 199, 152),
        (222, 207, 162),
        (216, 188, 166),
        (196, 199, 170),
        (188, 191, 180),
        (224, 209, 160),
        (208, 183, 172),
    ]
    small.putdata([rnd.choice(tones) for _ in range(49)])
    small.resize((w, w), art.Image.BICUBIC).save(out)
