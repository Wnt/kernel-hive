"""Pictures of the cards in the Power Macintosh 9500: Apple's video card, the 604 processor card and the memory modules.
The video card is laid out in millimetres (s, t) of one squared-up photo: s from its front end to the bracket, t from the edge over the
contacts away from the logic board. The flat small parts are drawn, the larger ones are modelled in open_cards.py."""

import random

import art
from machines.ibm5160.open_art import mix
from machines.quadra800.inart import put, track

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

FONT, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
VL, VH, VTIP = 178.0, 98.0, 8.0  # video card: length, height without its contacts, contacts
VEDGE = (63.6, 147.5, 80.5)  # its contacts and the key between them
# chips: name, middle s, t, size along s, t, height, pins on the s sides, on the t sides, print, turn
VCHIPS = [
    *((f"vram{i}", s, 41.5, 11.4, 27, 2.8, 32, 0, "IBM025170LG5B-60", 90) for i, s in enumerate((9.6, 29.6, 49.6, 67.8))),
    ("ati", 112.6, 28.6, 28, 28, 3.8, 52, 52, "@ati|-|-|-", 180), ("dac", 133.4, 78.2, 24, 24, 3.6, 40, 40, "", 0),
    ("s1", 109.4, 57.2, 7.6, 15.4, 2.6, 10, 0, "-|-|-", 90), ("s2", 122.9, 57.6, 7.6, 15.4, 2.6, 10, 0, "-|-", 90), ("s3", 135.4, 58, 7.6, 15.4, 2.6, 10, 0, "", 90),
    ("s4", 139.8, 19, 4.4, 10, 1.8, 8, 0, "", 90), ("s5", 138.8, 37.6, 4.4, 10, 1.8, 8, 0, "", 90), ("s6", 151, 47.4, 4.4, 9, 1.8, 8, 0, "", 90), ("s7", 160.6, 47.4, 4.4, 9, 1.8, 8, 0, "", 90),
    ("s8", 167.8, 32, 4.4, 9, 1.8, 7, 0, "", 90), ("s9", 171, 16, 4.4, 9, 1.8, 7, 0, "", 90),
]  # fmt: skip
VCANS = [(59.9, 5.6), (139.3, 8.4), (40.7, 93), (110.4, 75), (155.7, 89)]
VJ = [(7.5, 21.6, 70), (6, 87.6, 70)]  # two long sockets for more video memory: s0, t, length
VROM = (155.0, 23.6, 15.2, 37.4)
CL, CH = 184.2, 96.0  # processor card


def base(w, h, k, col, seed, pins, n, copper=(70, 154, 92), dark=0.25):
    """Solder mask with single tracks from pad to pad and plated holes."""
    im, rng = Image.new("RGB", (round(w * k), round(h * k)), col), random.Random(seed)
    d = ImageDraw.Draw(im)
    for _ in range(n):
        x0, y0 = rng.choice(pins)
        x1, y1 = rng.choice(pins)
        if 4 < abs(x1 - x0) + abs(y1 - y0) < 60:
            c = min(abs(x1 - x0), abs(y1 - y0), 5)
            sx, sy = (1 if x1 > x0 else -1), (1 if y1 > y0 else -1)
            d.line(
                [(x * k, y * k) for x, y in ((x0, y0), (x1 - sx * c, y0), (x1, y0 + sy * c), (x1, y1))],
                fill=mix(col, copper, rng.uniform(0.3, 0.8)),
                width=max(1, round(0.28 * k)),
            )
    for _ in range(n // 2):
        x, y = rng.uniform(1, w - 1) * k, rng.uniform(1, h - 1) * k
        d.ellipse((x - 0.35 * k, y - 0.35 * k, x + 0.35 * k, y + 0.35 * k), fill=(158, 186, 150))
        d.ellipse((x - 0.16 * k, y - 0.16 * k, x + 0.16 * k, y + 0.16 * k), fill=mix(col, (0, 0, 0), dark + 0.4))
    return im, d, rng


def spread(rng, *areas):
    return [(rng.uniform(a, c), rng.uniform(b, e)) for a, b, c, e, n in areas for _ in range(n)]


def chips(d, rng, k, pts, solid=()):
    """Resistors and capacitors in their tinned ends."""
    for x, y in pts:
        if any(a < x < c and b < y < e for a, b, c, e in solid):
            continue
        a, b = rng.choice(((1.2, 0.62), (0.62, 1.2), (0.9, 0.5), (0.5, 0.9), (1.7, 1.0)))
        d.rectangle(((x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k), fill=(204, 208, 200))
        q = (x - a * 0.5, y - b, x + a * 0.5, y + b) if a > b else (x - a, y - b * 0.5, x + a, y + b * 0.5)
        d.rectangle([v * k for v in q], fill=rng.choice(((150, 118, 88), (44, 44, 48), (52, 52, 56), (96, 72, 56))))


def fingers(d, k, a, b, y0, y1, pitch=1.27, col=(206, 146, 72)):
    x = a
    while x < b - 0.4:
        d.rectangle((x * k, y0 * k, (x + pitch * 0.68) * k, y1 * k), fill=col)
        x += pitch


def video(back=False, k=9):
    """Card with its contact edge up; the picture is VTIP higher than t = 0."""
    col = (72, 142, 92) if not back else (62, 126, 82)
    rng = random.Random(95)
    pins = spread(rng, (8, 4, 170, 94, 400))
    im, d, rng = base(VL, VH + VTIP, k, col, 95 + back, [(x, y + VTIP) for x, y in pins], 700)
    d.rectangle((86 * k, (VTIP + 1) * k, 178 * k, (VTIP + 97) * k), outline=mix(col, (120, 190, 130), 0.4), width=3)
    if not back:
        T = VTIP
        for s in (9.6, 29.6, 49.6, 67.8):  # four places left empty
            for q in (-7.6, 7.6):
                fingers_v(d, k, s + q, T + 58, T + 84)
        for q in (118.8, 148.5):
            d.line((q * k, (T + 90) * k, q * k, (T + 97) * k), fill=(210, 220, 206), width=2)
        for i in range(13):
            for j in (0, 1):
                x, y = (120.6 + 2.3 * i) * k, (T + 92.2 + 2.6 * j) * k
                d.ellipse((x - 0.8 * k, y - 0.8 * k, x + 0.8 * k, y + 0.8 * k), fill=(206, 210, 204))
        solid = [
            (c[1] - c[3] / 2 - 2, c[2] - c[4] / 2 - 2 + T, c[1] + c[3] / 2 + 2, c[2] + c[4] / 2 + 2 + T) for c in VCHIPS
        ]
        pts = [(x, y + T) for x, y in spread(rng, (86, 2, 98, 60, 110), (100, 1, 148, 13, 70), (98, 44, 150, 66, 60), (128, 4, 148, 44, 60), (164, 6, 176, 46, 60), (142, 52, 166, 84, 130), (76, 40, 90, 76, 70), (94, 62, 122, 92, 70), (10, 10, 30, 17, 22), (8, 91, 38, 96, 24))]  # fmt: skip
        chips(d, rng, k, pts, solid)
        ink = (206, 224, 206)
        put(im, k, 47, T + 15.6, "\u00a91995 ATI TECHNOLOGIES INC.", 1.9, ink, 180)
        put(im, k, 100, T + 94.4, "PN 109-32900-10", 2.0, ink, 180)
        put(im, k, 66, T + 95.4, "FCC ID:", 2.0, ink, 180)
        for name, s, t, a, b, _h, ns, nt, *_ in VCHIPS:
            for n, ln, half, along in ((ns, b, a / 2, 0), (nt, a, b / 2, 1)):
                p = min(1.27, (ln - 0.8) / max(n - 1, 1)) if n else 0
                for i in range(n):
                    o = (i - (n - 1) / 2) * p
                    for q in (-1, 1):
                        x, y = (s + q * (half + 1.0), t + o) if not along else (s + o, t + q * (half + 1.0))
                        w, h = (1.0, p * 0.28) if not along else (p * 0.28, 1.0)
                        d.rectangle(((x - w) * k, (y + T - h) * k, (x + w) * k, (y + T + h) * k), fill=(196, 200, 194))
    fingers(d, k, VEDGE[0] + 0.6, VEDGE[1], 0.5, VTIP - 0.4)
    for x, y in ((5, 4), (5.6, 95), (171, 94.4)):
        d.ellipse(((x - 1.7) * k, (y + VTIP - 1.7) * k, (x + 1.7) * k, (y + VTIP + 1.7) * k), fill=(18, 40, 26))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def fingers_v(d, k, x, y0, y1, pitch=0.8):
    y = y0
    while y < y1:
        d.rectangle(((x - 1.1) * k, y * k, (x + 1.1) * k, (y + pitch * 0.55) * k), fill=(150, 178, 150))
        y += pitch


def processor(back=False, k=7):
    """Processor card, contacts up, rear end on the left (seen from the heat sink)."""
    col = (28, 108, 62)
    rng = random.Random(604)
    pins = spread(rng, (4, 4, 180, 92, 340))
    im, d, rng = base(CL, CH + VTIP, k, col, 604 + back, [(x, y + VTIP) for x, y in pins], 620)
    if back:
        pts = spread(rng, (20, 14, 176, 94, 240))
        for x, y, a in ((60, 60, 21), (128, 56, 21)):  # pads under the two large chips
            for i in range(16):
                for j in range(16):
                    u, v = (x - a / 2 + a * i / 15) * k, (y - a / 2 + a * j / 15) * k
                    d.ellipse((u - 2, v - 2, u + 2, v + 2), fill=(196, 200, 190))
    else:
        pts = spread(rng, (84, 10, 180, 17, 60), (16, 88, 180, 102, 50), (20, 12, 70, 20, 20))
        d.rectangle(
            (3 * k, 20 * k, 9 * k, 92 * k), fill=(226, 228, 222)
        )  # white label at the rear end, its numbers left out
    chips(d, rng, k, pts)
    fingers(d, k, 84.6, CL - 1.4, 0.5, VTIP - 0.4, 1.27, (212, 164, 84))
    for x, y in ((5, 13), (5, 100), (180, 100)):
        d.ellipse(((x - 1.6) * k, (y - 1.6) * k, (x + 1.6) * k, (y + 1.6) * k), fill=(16, 38, 24))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def dimm(k=9):
    """Memory module 133.35 x 25.4 mm with its contacts below; the chips stand on it."""
    rng = random.Random(168)
    pins = spread(rng, (3, 3, 130, 22, 200))
    im, d, rng = base(133.4, 25.4, k, (30, 116, 70), 168, pins, 300)
    chips(d, rng, k, spread(rng, (4, 1.4, 130, 3, 14), (4, 18.4, 130, 20.6, 60)))
    a = 3.0
    for n in (11, 30, 43):
        fingers(d, k, a, a + n * 1.27, 21.9, 25.2, 1.27, (212, 172, 92))
        a += n * 1.27 + 6.35
    return im


def dacface(k=12):
    """Blue plate with a grey square turned by an eighth, on the black chip that makes the video signal."""
    im = Image.new("RGB", (24 * k, 24 * k), (40, 38, 44))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((3 * k, 3 * k, 21 * k, 21 * k), 2 * k, fill=(38, 92, 138))
    d.polygon([(12 * k, 7.6 * k), (16.4 * k, 12 * k), (12 * k, 16.4 * k), (7.6 * k, 12 * k)], fill=(124, 138, 156))
    rng = random.Random(5)
    for y in (4.6, 17.2, 18.8):
        x = 6
        for _ in range(2):
            q = rng.uniform(2, 4.4)
            d.rectangle((x * k, y * k, (x + q) * k, (y + 0.9) * k), fill=(150, 182, 208))
            x += q + 0.8
    return im


def atiface(k=12):
    """Large chip of the video card: its maker's block and three lines that cannot be read."""
    im = Image.new("RGB", (28 * k, 28 * k), (50, 49, 60))
    d, ink = ImageDraw.Draw(im), (150, 148, 158)
    d.rectangle((14.6 * k, 9 * k, 20.6 * k, 13 * k), fill=ink)
    put(im, k, 17.6, 11, "ATI", 2.6, (50, 49, 60), 0, BOLD)
    d.polygon([(6.4 * k, 9 * k), (13 * k, 9 * k), (12 * k, 13 * k), (7.6 * k, 13 * k)], fill=ink)
    for y, a in ((15.4, 9), (17.6, 9.6), (19.8, 7)):
        d.rectangle((8 * k, y * k, (8 + a) * k, (y + 1.0) * k), fill=mix((50, 49, 60), ink, 0.5))
    return im.rotate(180)


def romlabel(k=12):
    im = Image.new("RGB", (round(11.4 * k), round(25 * k)), (236, 236, 236))
    t = Image.new("RGB", (im.height, im.width), (236, 236, 236))
    d = ImageDraw.Draw(t)
    for i, s in enumerate(("APPLE MACH64", "113-32900-104", "")):
        if not s:
            d.rectangle((1.6 * k, 7.6 * k, 11 * k, 8.8 * k), fill=(150, 150, 152))
        d.text(
            (1.6 * k, (2.6 + 2.8 * i) * k),
            s,
            font=art.font("Nimbus Mono PS", 2.0 * k * 1.38),
            fill=(40, 42, 46),
            anchor="lm",
        )
    im.paste(t.rotate(-90, expand=True), (0, 0))
    return im


def longsocket(k=9):
    im = Image.new("RGB", (70 * k, 5 * k), (34, 34, 40))
    d = ImageDraw.Draw(im)
    for i in range(45):
        for y in (1.6, 3.4):
            x = (2.6 + 1.47 * i) * k
            d.rectangle((x - 0.35 * k, (y - 0.4) * k, x + 0.35 * k, (y + 0.4) * k), fill=(8, 8, 9))
    return im


def pictures():
    from machines.pm9500.inart import top

    out = {
        "video": video(),
        "video_b": video(True, 6),
        "cpucard": processor(),
        "cpucard_b": processor(True),
        "dimm": dimm(),
        "ic:dac": dacface(),
        "ic:ati": atiface(),
        "l_rom": romlabel(),
        "longsock": longsocket(),
    }
    for c in VCHIPS:
        if c[0] not in ("dac", "ati"):
            out["ic:" + c[0]] = top(c[3], c[4], c[8] + ("|-|-" if c[0].startswith("vram") else ""), c[9])
        from machines.quadra800.inart import pinrow

        for n in (c[6], c[7]):
            if n:
                out.setdefault(f"pins{n}", pinrow(n, 0.8))
    return out


__all__ = ["CH", "CL", "VCANS", "VCHIPS", "VEDGE", "VH", "VJ", "VL", "VROM", "VTIP", "pictures", "track"]
