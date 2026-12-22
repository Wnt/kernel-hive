"""Printed matter for the inside of the IBM 5160: circuit boards, chip tops, labels. One opaque atlas,
`xt_inside.png`, serves every inner part. Boards are drawn from ibm5160_layout.py: pads under every pin,
tracks between them, the white print. Labels are set anew from the wording in the photos; serial numbers
and dates of single machines are left out.
"""

import math
import random

import art
from bits import PATCHES

from machines import ibm5160_layout as lay

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (214, 218, 206)
# board: mask colour, track colour, solder side mask, pixels a millimetre
LOOK = {
    "main": ((20, 40, 34), (52, 104, 78), None, 6.0), "cga": ((60, 36, 31), (128, 78, 62), (66, 42, 34), 4.6), "xebec": ((22, 34, 30), (44, 92, 72), (28, 62, 46), 4.6),
    "fdc": ((14, 88, 66), (52, 140, 104), (18, 82, 60), 4.6), "async": ((14, 92, 68), (52, 142, 106), (18, 86, 62), 4.6), "tandon": ((108, 146, 118), (186, 160, 62), None, 6.0),
}  # fmt: skip
COLOURS = {
    **PATCHES, "tant": (214, 158, 44), "tantblue": (42, 104, 176), "tantbig": (214, 98, 32), "redcap": (196, 52, 34), "teal": (110, 158, 148),
    "tan": (196, 128, 74), "yellowcap": (222, 184, 40), "blue2": (34, 98, 176), "greyblue": (126, 140, 170), "ribbon": (128, 172, 196), "zinc": (170, 167, 158),
    "conngrey": (166, 168, 166), "connblue": (30, 108, 184), "connred": (172, 58, 44), "nylon": (222, 220, 208), "wred": (186, 36, 32), "wblue": (44, 84, 160),
    "wyellow": (214, 180, 48), "worange": (206, 104, 40), "wwhite": (208, 204, 190), "wblack": (28, 28, 30), "wgreen": (44, 116, 66), "cone": (28, 27, 26),
    "rim": (196, 172, 96), "hdblack": (32, 33, 36), "cast": (152, 154, 152), "pcbg": (16, 76, 56), "pcbd": (24, 46, 38), "pcby": (90, 104, 60), "sheetblack": (30, 32, 35),
    "rust": (150, 132, 96), "hub": (176, 178, 176), "belt": (24, 24, 24),
}  # fmt: skip


def mix(a, b, t):
    return tuple(round(x + (y - x) * t) for x, y in zip(a, b, strict=True))


def tracks(d, rng, pins, w, h, k, base, copper, n):
    """Tracks as on a two-sided board: along, 45 degrees, across, from pad to pad, in bundles."""
    for _ in range(n):
        x0, y0 = rng.choice(pins)
        near = [p for p in rng.sample(pins, min(60, len(pins))) if 6 < abs(p[0] - x0) + abs(p[1] - y0) < 95]
        if not near:
            continue
        x1, y1 = rng.choice(near)
        tint = mix(base, copper, rng.uniform(0.35, 1.0))
        flat = rng.random() < 0.6
        for i in range(rng.choice((1, 1, 2, 3, 5, 8))):
            o = i * 1.27
            dx, dy = x1 - x0, y1 - y0
            c = min(abs(dx), abs(dy), 6.0)
            sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
            if flat:
                pts = [(x0, y0 + o), (x1 - sx * c, y0 + o), (x1, y0 + o + sy * c), (x1, y1)]
            else:
                pts = [(x0 + o, y0), (x0 + o, y1 - sy * c), (x0 + o + sx * c, y1), (x1, y1)]
            d.line([(x * k, (h - y) * k) for x, y in pts], fill=tint, width=max(1, round(0.34 * k)))


def words(im, k, h, x, y, s, mm=1.6, ink=SILK, turn=0, spec="Nimbus Sans"):
    t = art.text(s, spec, mm * k * 1.37, ink, 1)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round((h - y) * k - t.height / 2)), t)


SAY = {
    "main": [(130, 3.6, "64-256KB SYSTEM BOARD", 3.0), (42, 34, "NO COPYING PERMITTED", 2.6), (42, 14, "ALL RIGHTS RESERVED", 2.6),
             *((197 + 28.6 * i, 3.2, f"BANK {i}", 1.9) for i in range(4))],
    "cga": [(214, 81.5, "1501486 XA", 2.6)], "xebec": [(150, 7.5, "IBM 1501492", 3.0), (125, 11, "J4 TEST ONLY", 1.4)],
    "fdc": [(105, 53, "6181682", 2.4), (120, 9, "COMP", 1.8)], "async": [(42, 17, "ASYNC CARD", 3.2), (14, 12, "COMP", 1.8)], "tandon": [(120, 126, "010", 3.0)],
}  # fmt: skip


def board(b, back=False):
    front, copper, rear, k = LOOK[b.name]
    base = rear if back else front
    if back:
        copper = mix(base, (120, 190, 150), 0.45)
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + str(back))
    pins = list(b.pins())
    tracks(d, rng, pins, b.w, b.h, k, base, copper, int(b.w * b.h / 95))
    if b.name == "main":  # the bus runs from slot to slot
        for i in range(62):
            x = lay.ISA_A - 42.5 + 5 + 1.27 * i
            d.line((x * k, (b.h - 157) * k, x * k, (b.h - 6) * k), fill=mix(base, copper, 0.75), width=2)
    for _ in range(int(b.w * b.h / 70)):  # plated holes
        x, y = rng.uniform(3, b.w - 3) * k, rng.uniform(8, b.h - 3) * k
        d.ellipse((x - 0.42 * k, y - 0.42 * k, x + 0.42 * k, y + 0.42 * k), fill=(150, 156, 146))
    r = 0.78 if back else 0.95
    for x, y in pins:
        q = (x * k, (b.h - y) * k)
        d.ellipse(
            (q[0] - r * k, q[1] - r * k, q[0] + r * k, q[1] + r * k), fill=(196, 199, 194) if back else (150, 152, 140)
        )
    for kind, x, y, turn, _kw in b.bits:
        if kind in ("header",):
            continue
        s = 2.5 if kind != "resistor" else 6.3
        for t in (-1, 1):
            p = (x + t * s, y) if not turn else (x, y + t * s)
            q = (p[0] * k, (b.h - p[1]) * k)
            d.ellipse((q[0] - r * k, q[1] - r * k, q[0] + r * k, q[1] + r * k), fill=(196, 199, 194))
    if b.edge:
        a1, n, low = b.edge
        for i in range(n):  # contacts
            x = (a1 - 1.27 - 2.54 * i) * k
            d.rectangle((x - 0.88 * k, (b.h - 8.2) * k, x + 0.88 * k, b.h * k), fill=(206, 168, 84))
            for j in (0, 1):
                d.ellipse(
                    (x - 0.8 * k, (b.h - 10.6 - 2.4 * j) * k, x + 0.8 * k, (b.h - 9.0 - 2.4 * j) * k),
                    fill=(170, 172, 160),
                )
    if not back:
        count = 0
        for a, h, n, wide, turn, *_ in sorted(b.dips, key=lambda q: (-round(q[1] / 9), q[0])):
            count += 1
            ln, w = n * 1.27 + 1.0, wide - 2.6
            if n == 8 or b.name == "tandon":
                continue
            u, v = (ln / 2, w / 2) if turn else (w / 2, ln / 2)
            d.rectangle([(a - u) * k, (b.h - h - v) * k, (a + u) * k, (b.h - h + v) * k], outline=mix(base, SILK, 0.7))
            if turn:
                words(im, k, b.h, a + u + 1.9, h, f"U{count}", 1.5, turn=90)
            else:
                words(im, k, b.h, a, h + v + 1.5, f"U{count}", 1.4)
        for x, y, s, mm in SAY[b.name]:
            words(im, k, b.h, x, y, s, mm)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def top(label, n, wide, kind):
    """Upper face of a chip, notch at the top of the picture, its print running down."""
    k = 9
    body = {
        "white": (222, 222, 212),
        "blue": (32, 104, 186),
        "yellow": (216, 172, 44),
        "greyblue": (128, 142, 172),
        "black": (22, 22, 24),
    }.get(kind, (45, 44, 46))
    w, ln = round((wide - 2.0) * k), round((n * 1.27 + 1.0) * k)
    im = Image.new("RGB", (ln, w), body)
    d = ImageDraw.Draw(im)
    dark = mix(body, (0, 0, 0), 0.35)
    r = 0.11 * w if n < 24 else 0.07 * w
    d.pieslice((-1.4 * r, w / 2 - 1.4 * r, 1.4 * r, w / 2 + 1.4 * r), -90, 90, fill=dark)
    if n == 40:
        for x in (0.2, 0.8):
            d.ellipse((ln * x - 9, w / 2 - 9, ln * x + 9, w / 2 + 9), fill=dark)
    ink = (
        (40, 40, 44)
        if kind in ("white", "yellow", "greyblue")
        else (224, 226, 228)
        if kind == "blue"
        else (150, 151, 150)
    )
    if label:
        px = min(w * (0.34 if n < 24 else 0.15), 1.55 * ln * 0.76 / len(label))
        t = art.text(label, "Nimbus Sans", px, ink, 1)
        im.paste(t, (round(ln * 0.54 - t.width / 2), round(w * 0.42 - t.height / 2)), t)
        rng = random.Random(label)
        s = f"84{rng.randint(10, 50)} {rng.choice('ABDEFHKMPS')}"
        t = art.text(s, "Nimbus Sans", px * 0.8, mix(ink, body, 0.25), 1)
        im.paste(t, (round(ln * 0.54 - t.width / 2), round(w * 0.74 - t.height / 2)), t)
    return im.rotate(-90, expand=True)


def isa_top(n=62):
    k = 7
    w, h = round(85 * k), round(8.6 * k)
    im = Image.new("RGB", (w, h), (27, 27, 29))
    d = ImageDraw.Draw(im)
    d.rectangle((0.03 * w, h * 0.36, 0.97 * w, h * 0.64), fill=(6, 6, 7))
    for i in range(n // 2):
        x = (42.5 + (i - 15) * 2.54) * k
        for s in (0.2, 0.62):
            d.rectangle((x - 0.5 * k, h * s, x + 0.5 * k, h * (s + 0.18)), fill=(128, 104, 66))
    return im


def switches():
    k = 14
    im = Image.new("RGB", (round(22 * k), round(9.4 * k)), (34, 98, 176))
    d = ImageDraw.Draw(im)
    for i in range(8):
        x = (2.1 + 2.54 * i) * k
        d.rectangle((x - 0.7 * k, 2.0 * k, x + 0.7 * k, 7.4 * k), fill=(14, 38, 74))
        y = (2.1 if i in (0, 2, 3) else 4.7) * k
        d.rectangle((x - 0.6 * k, y, x + 0.6 * k, y + 2.5 * k), fill=(232, 232, 226))
        d.text((x, 0.95 * k), str(i + 1), font=art.font("Nimbus Sans", 1.4 * k), fill=(226, 230, 236), anchor="mm")
    return im.rotate(-90, expand=True)


def empty(n):
    """Open socket seen from above."""
    k = 9
    ln = round(n * 1.27 * k)
    im = Image.new("RGB", (ln, round(9.8 * k if n < 24 else 17.4 * k)), (27, 27, 29))
    d, w = ImageDraw.Draw(im), im.height
    d.rectangle((0.12 * ln, w * 0.36, 0.88 * ln, w * 0.64), fill=(13, 15, 14))
    for i in range(n // 2):
        x = (1.27 + 2.54 * i) * k
        for y in (1.1 * k, w - 1.1 * k):
            d.rectangle((x - 0.42 * k, y - 0.6 * k, x + 0.42 * k, y + 0.6 * k), fill=(150, 146, 130))
    return im.rotate(-90, expand=True)


CAUTION = [
    ("CAUTION!", "HAZARDOUS AREA", ("Do not remove this cover.", "Trained service people only.", "No serviceable components inside.")),
    ("ATTENTION!", "ZONE DANGEREUSE", ("Ne pas ouvrir les couvercles", "sous aucun pretexte.", "Reservee au personnel autorise.", "Il n'y a pas de composants qui", "puissent etre entretenus par", "l'utilisateur ou en clientele.")),
    ("VORSICHT!", "GEFAHRENZONE", ("Abdeckungen unter keinen", "Umstanden abnehmen!", "Zutritt nur fur ausgebildetes", "Personal. Es sind keine vom", "Benutzer oder vom Service zu", "wartende Bauteile vorhanden.")),
    ("ATTENZIONE!", "PERICOLO", ("Non aprite il coperchio in", "nessun caso.", "Solo personale addestrato.", "Non ci sono componenti che", "possono essere sottoposti", "a servizio dall'utente o", "fuori fabbrica.")),
    ("PRECAUCION!", "AREA PELIGROSA", ("Las cubiertas no deben", "abrirse bajo ninguna", "circunstancia.", "Solo personal mantenimiento", "qualificado.", "No hay partes que puedan", "recibir mantenimiento por", "el usuario o otros.")),
]  # fmt: skip


def caution(w=96, h=132, k=6):
    im = Image.new("RGB", (w * k, h * k), (236, 196, 22))
    d, ink = ImageDraw.Draw(im), (52, 44, 20)
    y = 3.4
    for head, zone, rows in CAUTION:
        f = art.font("Nimbus Sans", 4.0 * k)
        for x, s, anchor in ((3.0, head, "la"), (w - 5.0, zone, "ra")):
            d.text((x * k, y * k), s, font=f, fill=ink, anchor=anchor)
            n = d.textlength(s, font=f)
            x0 = x * k - (n if anchor == "ra" else 0)
            d.line((x0, (y + 4.0) * k, x0 + n, (y + 4.0) * k), fill=ink, width=2)
        for i, s in enumerate(rows):
            d.text((3.0 * k, (y + 4.6 + 3.4 * i) * k), s, font=art.font("Nimbus Sans", 3.3 * k), fill=ink)
        y += 5.0 + 3.4 * len(rows)
    return im


def astec(w=50, h=75, k=7):
    """The maker's label behind the fan."""
    im = Image.new("RGB", (w * k, h * k), (236, 196, 22))
    d, ink = ImageDraw.Draw(im), (60, 50, 20)

    def put(x, y, s, mm, spec="Nimbus Sans"):
        d.text((x * k, y * k), s, font=art.font(spec, mm * k), fill=ink)

    for i in range(6):
        x = (3 + 2.3 * i) * k
        d.polygon(
            [(x, 5.6 * k), (x + 1.5 * k, 3.4 * k), (x + 3 * k, 5.6 * k), (x + 1.5 * k, 7.8 * k)],
            outline=(214, 62, 34),
            width=4,
        )
    put(23, 3.6, "MODEL NO.", 4.0)
    put(3.5, 10.4, "ASTEC", 4.4, "Nimbus Sans:bold")
    put(25, 10.2, "AA12150", 4.2)
    put(3.5, 16.6, "I.B.M. P/N: 1501439", 4.0)
    put(5, 41.5, "HI POT / CONTINUITY", 3.6)
    for y in (47.0, 64.5):
        d.line((0, y * k, w * k, y * k), fill=ink, width=2)
    d.line((37 * k, 47 * k, 37 * k, 64.5 * k), fill=ink, width=2)
    d.rectangle((8 * k, 51 * k, 35 * k, 61.5 * k), fill=(206, 196, 160))
    put(9.5, 51.6, "SERIAL NO.", 2.4)
    put(27, 51.6, "DATE", 2.4)
    put(4, 65.8, "INPUT: 110V, 3A, 50/60HZ", 3.2)
    put(6, 70.0, "MADE IN HONG KONG", 3.2)
    return im


def fragile(w=51, h=80, k=8):
    im = Image.new("RGB", (w * k, h * k), (222, 224, 222))
    d, red = ImageDraw.Draw(im), (200, 34, 44)

    def mid(y, s, mm, spec="Nimbus Sans:bold"):
        d.text((w * k / 2, y * k), s, font=art.font(spec, mm * k), fill=red, anchor="mm")

    mid(5.5, "FRAGILE", 6)
    mid(12, "ZERBRECHLICH", 5.6)
    d.rectangle((8 * k, 16 * k, 43 * k, 62 * k), outline=red, width=round(1.5 * k))
    d.polygon(
        [
            (16 * k, 23 * k),
            (35 * k, 23 * k),
            (36.5 * k, 33 * k),
            (32 * k, 40.5 * k),
            (27 * k, 42.5 * k),
            (24 * k, 42.5 * k),
            (19 * k, 40.5 * k),
            (14.5 * k, 33 * k),
        ],
        fill=red,
    )
    d.polygon(
        [
            (28 * k, 22.5 * k),
            (31 * k, 28 * k),
            (28.5 * k, 30.5 * k),
            (32.5 * k, 36 * k),
            (31.8 * k, 30.6 * k),
            (34 * k, 28 * k),
            (31.4 * k, 22.5 * k),
        ],
        fill=(222, 224, 222),
    )
    d.rectangle((24.8 * k, 42 * k, 26.2 * k, 55 * k), fill=red)
    d.ellipse((16 * k, 54 * k, 35 * k, 57 * k), fill=red)
    mid(66.5, "FRÁGIL", 5.6)
    return im


def warning(w=46, h=51, k=8):
    im = Image.new("RGB", (w * k, h * k), (206, 208, 200))
    d, green = ImageDraw.Draw(im), (40, 128, 92)
    y = 4.5
    for mm, s in ((3.0, "DELICATE EQUIPMENT"), (3.0, "HANDLE WITH CARE"), (3.0, "HEAD/DISC DAMAGE"), (3.0, "MAY OCCUR"), (5.0, "WARNING"), (3.0, "PRODUCT WARRANTY"),
                  (3.0, "WILL BE VOID IF THE"), (3.0, "DISC COVER IS REMOVED"), (3.0, "OR IF THE DRIVE"), (3.0, "EXPERIENCES SHOCKS"), (3.0, "IN EXCESS OF 25 G'S.")):  # fmt: skip
        y += 1.6 if mm > 4 else 0
        d.text((w * k / 2, y * k), s, font=art.font("Nimbus Sans:bold", mm * k), fill=green, anchor="mm")
        y += 6.4 if mm > 4 else 3.9
    return im


def ribbon(n=34):
    im = Image.new("RGB", (16, n * 9), (138, 182, 206))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 9, 16, i * 9), fill=(92, 138, 166), width=2)
        d.line((0, i * 9 + 5, 16, i * 9 + 5), fill=(166, 204, 222), width=2)
    return im


def holes(w, h, k=5, pitch=4.2, r=1.25):
    """Perforated steel in front of the loudspeaker."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (31, 33, 36))
    d, y, odd = ImageDraw.Draw(im), pitch / 2, 0
    while y < h - 1:
        x = pitch / 2 + odd * pitch / 2
        while x < w - 1:
            d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(4, 4, 5))
            x += pitch
        y, odd = y + pitch * 0.87, 1 - odd
    return im


def platter(k=4, r=65):
    """Oxide-coated disc: brown, faintly ringed."""
    n = 2 * r * k
    im = Image.new("RGB", (n, n), (112, 70, 42))
    d, rng = ImageDraw.Draw(im), random.Random(412)
    for i in range(r * k, 20 * k, -2):
        v = rng.uniform(-5, 5)
        d.ellipse((n / 2 - i, n / 2 - i, n / 2 + i, n / 2 + i), fill=tuple(int(c + v) for c in (118, 74, 45)))
    d.ellipse((n / 2 - 21 * k, n / 2 - 21 * k, n / 2 + 21 * k, n / 2 + 21 * k), fill=(168, 168, 164))
    return im


def hdd_board(w=140, h=150, k=4):
    """Underside of the fixed disk, solder side out; the photos never show it, so it is invented."""
    b = lay.Board("st", w, h, [(0, 0, 0, h), (w, 0, w, h), (w, h, w, 0), (0, h, 0, 0)])
    rng = random.Random(5)
    for i in range(6):
        for j in range(5):
            b.dip(14 + 22 * i, 18 + 28 * j, rng.choice((14, 16)), "", 0)
    im = Image.new("RGB", (w * k, h * k), (20, 78, 58))
    d, pins = ImageDraw.Draw(im), list(b.pins())
    tracks(d, rng, pins, w, h, k, (20, 78, 58), (62, 146, 108), 260)
    for x, y in pins:
        d.ellipse((x * k - 3, (h - y) * k - 3, x * k + 3, (h - y) * k + 3), fill=(196, 199, 194))
    return im


def pack(pics, w, h, pad=6):
    """Skyline packing, largest first: {name: (x, y)}."""
    sky, out = [(0, pad, w)], {}  # (x, y, width)
    for name, im in sorted(pics.items(), key=lambda q: (-q[1].height, -q[1].width, q[0])):
        iw, best = im.width + pad, None
        for i, (x, _, _) in enumerate(sky):
            if x + iw + pad > w:
                break
            y, j, left = 0, i, iw
            while left > 0:
                y, left, j = max(y, sky[j][1]), left - sky[j][2], j + 1
            if best is None or (y, x) < best:
                best = (y, x)
        if best is None or best[0] + im.height + pad > h:
            raise ValueError("atlas full")
        y, x = best
        out[name] = (x + pad, y)
        new = []
        for a, b, c in sky:  # cut the new block out of the line
            if a < x:
                new.append((a, b, min(c, x - a)))
            if a + c > x + iw:
                new.append((max(a, x + iw), b, a + c - max(a, x + iw)))
        sky = sorted([*new, (x, y + im.height + pad, iw)])
    return out, max(b for _, b, _ in sky)


def artwork(a):
    boards, pics = lay.boards(), {}
    for n, b in boards.items():
        pics[n] = board(b)
        if LOOK[n][2]:
            pics[n + "_b"] = board(b, True)
    pics |= {"caution": caution(), "platter": platter(), "fragile": fragile(), "hddpcb": hdd_board(), "warning": warning(), "holes": holes(134, 58),
             "astec": astec(), "switches": switches(), "ribbon": ribbon(), "isa": isa_top()}  # fmt: skip
    for s, n, wide, kind in {
        (d[5], d[2], d[3], d[6]) for b in boards.values() for d in b.dips if d[6] not in ("empty", "switch")
    }:
        pics[f"ic:{s}:{n}:{kind}"] = top(s, n, wide, kind)
    pics |= {f"empty{n}": empty(n) for n in (40, 16, 14, 8)}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3600, 4600
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/xt_inside.png")
    print("[hq] xt_inside used", used, "of", h)
    return {"xt": {"rects": rects, "patch": patch}}
