"""Labels and plain prints inside the HP Compaq dc5800, drawn, with the helpers that draw them.
Sources and estimates: dc5800.sources.md, "Inside".
"""

import random

import art

from machines import dc5800_mark as hp

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

GREEN, DEEP, SILK = (22, 84, 56), (16, 62, 44), (214, 222, 214)
COLOURS = {
    "ink": (28, 28, 30), "chip": (46, 47, 50), "tan": (150, 122, 92), "pin": (190, 190, 184), "solder": (205, 207, 204), "gold": (200, 168, 92), "pcbg": (52, 92, 62),
    "plum": (58, 44, 62), "captop": (202, 203, 206), "yellow": (222, 186, 40), "polymer": (206, 208, 212), "mint": (92, 158, 122), "violet": (112, 66, 128), "copper": (186, 104, 58),
    "coil": (150, 70, 40), "ferrite": (124, 130, 138), "ivory": (228, 222, 200), "cream": (222, 216, 190), "sky": (88, 156, 214), "royal": (26, 62, 158), "amber": (232, 150, 32),
    "navy": (40, 46, 130), "sun": (236, 190, 30), "maroon": (108, 34, 38), "turquoise": (24, 140, 126), "socket": (24, 24, 26), "black": (30, 30, 32), "white": (232, 232, 228),
    "red": (196, 34, 34), "orange": (232, 112, 32), "wyellow": (232, 200, 32), "blue": (28, 84, 180), "green": (32, 140, 70), "grey": (134, 136, 140), "brown": (106, 66, 48), "wviolet": (104, 60, 140),
    "sata": (62, 62, 68), "nylon": (222, 222, 216), "plug": (34, 34, 37), "p4": (92, 114, 128), "button": (240, 204, 40), "tealport": (24, 124, 138), "vgablue": (34, 58, 172), "wood": (120, 98, 72),
    "load": (108, 94, 78), "alu": (206, 208, 212), "alud": (120, 124, 130), "frame": (74, 72, 70), "tin": (186, 188, 190), "tind": (122, 125, 128), "brass": (190, 156, 90),
    "disk": (176, 178, 180), "diskblack": (34, 35, 38), "bluering": (24, 74, 190), "ramgreen": (38, 46, 58), "lid": (200, 200, 198), "hole": (12, 12, 13), "latch": (22, 164, 72),
    "latchd": (12, 118, 50), "paper": (238, 238, 234), "gloss": (24, 24, 26),
}  # fmt: skip


def put(im, x, y, s, px, ink, spec="Nimbus Sans", turn=0, anchor="mm"):
    t = art.text(s, spec, px, ink, 1)
    t = t.rotate(turn, expand=True) if turn else t
    dx = {"l": 0, "m": t.width / 2, "r": t.width}[anchor[0]]
    im.paste(t, (round(x - dx), round(y - t.height / 2)), t)


def hplogo(im, x, y, size, disc, ink):
    """The mark in the middle at x, y; `size` is the disc's diameter in pixels."""
    d, u = ImageDraw.Draw(im), size / (2 * hp.DISC[2])

    def at(p):
        return [(x + (a - hp.DISC[0]) * u, y + (b - hp.DISC[1]) * u) for a, b in p]

    d.polygon(at(hp.disc(60)), fill=disc)
    for q in hp.BANDS:
        d.polygon(at(q), fill=ink)
    for q in (hp.H, hp.P):
        d.polygon(at(q), fill=disc if q is None else ink)
    d.polygon(at(hp.EYE), fill=disc)


def bars(d, x, y, w, h, seed, ink=(40, 40, 42), along=True):
    """Bars that say nothing."""
    rng, q = random.Random(seed), 0.0
    n = w if along else h
    while q < n - 2:
        b = rng.choice((1, 1, 2, 3)) * n / 110
        d.rectangle((x + q, y, x + q + b, y + h) if along else (x, y + q, x + w, y + q + b), fill=ink)
        q += b + rng.choice((1, 2, 2, 3)) * n / 110


# --- labels ------------------------------------------------------------------------------------------


def supply(k=7):
    """Rating label on the open side of the power supply, 78 x 50 mm. Wording as far as the photo can be read; the figures of the outputs are not legible and left out."""
    w, h = 78, 50
    im = Image.new("RGB", (w * k, h * k), (238, 240, 240))
    d, ink = ImageDraw.Draw(im), (64, 66, 72)

    def put_(x, y, s, mm, spec="Nimbus Sans"):
        d.text((x * k, y * k), s, font=art.font(spec, mm * k), fill=ink)

    d.rectangle((1.4 * k, 1 * k, 7.8 * k, 4.8 * k), fill=(30, 30, 34))
    hplogo(im, 4.6 * k, 2.9 * k, 3.4 * k, (238, 240, 240), (30, 30, 34))
    put_(13, 1.2, "c", 1.6)
    put_(14.5, 0.8, "UL", 3.0, "Nimbus Sans:bold")
    put_(19, 1.2, "us", 1.6)
    for x, y, r, s in ((14.6, 8.2, 3.2, "CCC"), (22, 8.2, 1.9, "D"), (27, 8.2, 1.9, "S")):
        d.ellipse(((x - r) * k, (y - r * 0.85) * k, (x + r) * k, (y + r * 0.85) * k), outline=ink, width=2)
        put(im, x * k, y * k, s, 2.0 * k, ink)
    for i, s in enumerate(
        (
            "PART NUMBER",
            "SPARE NUMBER   460879-001",
            "AC INPUT",
            "   100-127V~  50-60Hz",
            "   200-240V~  50-60Hz",
            "DC OUTPUT",
            "   + 5.08V",
            "   + 3.33V",
            "   + 12.0V",
            "   + 12.0Vcpu",
            "   - 12.0V",
            "   + 5.08Vaux",
        )
    ):
        put_(1.4, 11.6 + 2.65 * i, s, 1.9)
        if i > 5:
            d.line((14 * k, (12.8 + 2.65 * i) * k, 19 * k, (12.8 + 2.65 * i) * k), fill=ink, width=1)
    put_(3, 43.2, "TOTAL 300W MAX.", 2.1)
    put_(4, 46.0, "PRODUCT OF CHINA", 2.1)
    x0 = 36
    d.rectangle((x0 * k, 0.8 * k, (w - 0.8) * k, (h - 1) * k), outline=ink, width=1)
    for x, s in ((x0 + 14, "tri"), (x0 + 25, "ring")):
        if s == "tri":
            d.polygon([((x - 2.4) * k, 5.4 * k), ((x + 2.4) * k, 5.4 * k), (x * k, 1.4 * k)], outline=ink, width=2)
            d.line((x * k, 2.6 * k, (x - 0.5) * k, 4 * k, (x + 0.5) * k, 3.9 * k, x * k, 5.1 * k), fill=ink, width=2)
        else:
            d.ellipse(((x - 2.2) * k, 1.3 * k, (x + 2.2) * k, 5.5 * k), outline=ink, width=3)
            d.line(((x - 1.5) * k, 1.9 * k, (x + 1.5) * k, 4.9 * k), fill=ink, width=3)
    rows = (("WARNING!", "HAZARDOUS AREA", "Do not remove this cover.", "No serviceable components inside."), ("ATTENTION!", "ZONE DANGEREUSE", "Ne pas ouvrir.", "Aucune piece reparable a l'interieur."),
            ("VORSICHT!", "GEFAHRENZONE", "Abdeckung nicht entfernen.", "Keine wartbaren Teile im Inneren."), ("ATTENZIONE!", "ZONA PERICOLOSA", "Non rimuovere il coperchio.", "Nessun componente riparabile."),
            ("PRECAUCION!", "AREA PELIGROSA", "No quite la cubierta.", "Sin piezas reparables en el interior."))  # fmt: skip
    for i, (a, b, c, e) in enumerate(rows):
        y = 7.4 + 8.0 * i
        d.polygon(
            [((x0 + 1.4) * k, (y + 2.9) * k), ((x0 + 4.6) * k, (y + 2.9) * k), ((x0 + 3) * k, (y + 0.2) * k)],
            outline=ink,
            width=1,
        )
        put_(x0 + 6, y, a, 1.8)
        put_(x0 + 21, y, b, 1.8)
        put_(x0 + 6, y + 2.3, c, 1.3)
        put_(x0 + 6, y + 3.9, e, 1.3)
    return im


def strip(k=8):
    im = Image.new("RGB", (18 * k, 48 * k), (238, 240, 240))
    bars(ImageDraw.Draw(im), 7 * k, 4 * k, 8 * k, 40 * k, "psu", along=False)
    return im


def cooler(k=8):
    """Label on the cooler's open side: how its foot sits on the board."""
    im = Image.new("RGB", (30 * k, 42 * k), (236, 234, 230))
    d, ink = ImageDraw.Draw(im), (92, 92, 96)
    d.rectangle((6 * k, 13 * k, 23 * k, 33 * k), outline=ink, width=2)
    for i in range(15):
        d.line((6 * k, (14.3 + 1.3 * i) * k, 23 * k, (14.3 + 1.3 * i) * k), fill=ink, width=1)
    for x in (9, 14, 19):
        d.arc(((x - 2) * k, 6 * k, (x + 2) * k, 12 * k), 180, 360, fill=ink, width=2)
        for s in (-2, 2):
            d.line(((x + s) * k, 9 * k, (x + s) * k, 13 * k), fill=ink, width=2)
    for y, s in ((12, -1), (35, 1)):
        d.line((23 * k, (y - s * 2) * k, 26 * k, (y + s) * k), fill=ink, width=3)
        d.ellipse((24.4 * k, (y - 1.8) * k, 28 * k, (y + 1.8) * k), outline=ink, width=3)
    return im


def tag(w, h, rows, k=8, seed=None, bg=(238, 238, 234), r=0.0):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    for x, y, s, mm in rows:
        put(im, x * k, y * k, s, mm * k, (56, 56, 60))
    if seed:
        bars(d, 0.12 * w * k, 0.62 * h * k, 0.76 * w * k, 0.24 * h * k, seed)
    return im


def disk_label(k=6):
    """Generic label of a 3.5 in SATA disk: the photos show one, its print cannot be read."""
    w, h = 90, 74
    im = Image.new("RGB", (w * k, h * k), (236, 238, 238))
    d, ink = ImageDraw.Draw(im), (52, 54, 60)
    d.rectangle((0, 0, w * k, 11 * k), fill=(70, 110, 96))
    put(im, w * k / 2, 5.6 * k, "SATA  3.5 in  7200 rpm", 5 * k, (238, 240, 238))
    for i, s in enumerate(
        ("+5V  +12V", "DO NOT COVER THE BREATHER HOLE", "HANDLE WITH CARE", "WARRANTY VOID IF THE SEAL IS BROKEN")
    ):
        put(im, 5 * k, (18 + 7 * i) * k, s, 3.2 * k, ink, anchor="lm")
    bars(d, 5 * k, 48 * k, 52 * k, 9 * k, "disk")
    d.ellipse((64 * k, 44 * k, 82 * k, 62 * k), outline=ink, width=3)
    return im


def disk_board(k=4):
    """Underside of the disk; no photo shows it, so it is plain."""
    w, h = 100, 96
    im = Image.new("RGB", (w * k, h * k), (24, 74, 58))
    d, rng = ImageDraw.Draw(im), random.Random(3)
    for _ in range(260):
        x, y = rng.uniform(3, w - 9), rng.uniform(3, h - 9)
        d.line(
            (x * k, y * k, (x + rng.uniform(-12, 12)) * k, y * k, (x + 6) * k, (y + 6) * k), fill=(44, 104, 82), width=1
        )
    for _ in range(170):
        x, y = rng.uniform(5, w - 5), rng.uniform(5, h - 5)
        d.rectangle(
            (x * k, y * k, (x + 1.6) * k, (y + 0.8) * k),
            fill=rng.choice(((190, 190, 184), (40, 40, 42), (150, 122, 92))),
        )
    for x, y, a, b in ((30, 34, 20, 20), (62, 30, 14, 9), (66, 58, 11, 18), (28, 66, 8, 8)):
        d.rectangle(
            ((x - a / 2 - 1) * k, (y - b / 2 - 1) * k, (x + a / 2 + 1) * k, (y + b / 2 + 1) * k), fill=(176, 178, 172)
        )
        d.rectangle(((x - a / 2) * k, (y - b / 2) * k, (x + a / 2) * k, (y + b / 2) * k), fill=(38, 39, 42))
    return im


def perforated(w, h, pitch=4.4, r=1.35, k=5, bg=(178, 181, 183)):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d, y, odd = ImageDraw.Draw(im), pitch / 2, 0
    while y < h - 1:
        x = pitch / 2 + odd * pitch / 2
        while x < w - 1:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(30, 31, 33))
            x += pitch
        y, odd = y + pitch * 0.87, 1 - odd
    return im


def slots_(k=5):
    """Air slots in the underside of the power supply."""
    im = Image.new("RGB", (62 * k, 30 * k), (172, 176, 180))
    d = ImageDraw.Draw(im)
    for i in range(15):
        d.rounded_rectangle(((2 + 4 * i) * k, 2 * k, (3.7 + 4 * i) * k, 28 * k), 4, fill=(26, 27, 29))
    return im


def release(k=8):
    """Green sticker on the slot cover latch."""
    im = Image.new("RGB", (15 * k, 22 * k), (24, 176, 84))
    d, w = ImageDraw.Draw(im), (240, 246, 240)
    d.line((4.5 * k, 8 * k, 4.5 * k, 15 * k, 8 * k, 16.5 * k, 9.4 * k, 12 * k), fill=w, width=5)
    d.polygon([(6.6 * k, 12.4 * k), (12 * k, 12.4 * k), (9.4 * k, 7 * k)], outline=w, width=5)
    return im
