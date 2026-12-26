"""Printed matter of the АЦПУ-128: the operating plate, letters of the drum, the listing in the basket, colours of the small parts."""

import art
import bits

SANS = "Helvetica Neue:medium"
FLAT = bits.PATCHES | {
    "steel": (176, 177, 174), "bright": (204, 205, 202), "dull": (120, 121, 118), "iron": (66, 66, 66), "deep": (12, 12, 13), "paint": (137, 148, 146),
    "goldrod": (146, 137, 98), "badge": (216, 178, 84), "resist": (60, 104, 52), "cream": (222, 212, 186), "lead": (206, 196, 172), "orange": (206, 98, 30),
    "rubber": (24, 24, 25), "ribbon": (30, 29, 32), "sheet": (240, 238, 228), "edge": (206, 200, 182), "board": (120, 84, 44), "tan": (150, 118, 84),
}  # fmt: skip


def plate(w=162, h=98, k=10):
    """СЕТЬ, ГОТОВ, ОБРЫВ БУМАГИ over the lamps, the names of the buttons above and below them, as on the machine in the Polytechnic Museum."""
    im = art.Image.new("RGBA", (w * k, h * k), (226, 226, 218, 255))
    d = art.ImageDraw.Draw(im)

    def t(x, y, s, size=4.6):
        d.text((x * k, y * k), s, font=art.font(SANS, size * k), fill=(30, 32, 32), anchor="mm")

    for x, s in ((26, "СЕТЬ"), (78, "ГОТОВ"), (131, "ОБРЫВ БУМАГИ")):
        t(x, 6, s, 4.6 if len(s) < 8 else 4.2)
    for i, s in enumerate(("ВКЛ", "ВЫКЛ", "ВКЛ", "ВЫКЛ", "", "1")):
        t(20 + 25 * i, 34, s, 4.2)
    for x, s in ((32, "СЕТЬ"), (83, "МОТОР"), (120, "ПРОГОН"), (145, "РЕЖИМ")):
        t(x, 87, s)
    t(145, 80.5, "2", 4.2)
    d.rectangle((7.5 * k, 37.5 * k, 157.5 * k, 77.5 * k), fill=(14, 14, 15))
    d.rectangle((2, 2, w * k - 3, h * k - 3), outline=(188, 188, 180), width=4)
    return im


def drum(k=4):
    """Part of the drum unrolled: every character stands in a row along the drum, 2.54 mm from one place to the next."""
    signs = "0123456789+-/,.*()=;[]'АБВГДЕЖЗИЙКЛМНОПРСТУФХЦЧШЩЫЬЭЮЯDFGIJLNQRSUVWZ"
    im = art.Image.new("RGB", (round(325 * k), 200 * k), (96, 96, 94))
    d = art.ImageDraw.Draw(im)
    f = art.font(SANS, 3.0 * k)
    for r in range(40):
        for c in range(128):
            d.text(((1.3 + 2.54 * c) * k, (2.5 + 5 * r) * k), signs[(r + (c % 2) * 3) % len(signs)], font=f, fill=(176, 176, 172), anchor="mm")
    return im


def listing(w=420, h=290, k=4):
    """A folded listing: strokes for lines, holes along both edges."""
    import random

    rnd = random.Random(128)
    im = art.Image.new("RGB", (w * k, h * k), FLAT["sheet"])
    d = art.ImageDraw.Draw(im)
    for i in range(23):
        for x in (6, w - 6):
            y = (6 + 12.7 * i) * k
            d.ellipse((x * k - 2 * k, y - 2 * k, x * k + 2 * k, y + 2 * k), fill=(96, 94, 88))
    for r in range(52):
        x, y = 40 + (0 if r % 7 else 40), (20 + 4.6 * r) * k
        end = rnd.choice((130, 210, 290, 365))
        while x < end and r % 9:
            n = rnd.randint(2, 9) * 2.54
            d.line((x * k, y, (x + n) * k, y), fill=(150, 148, 144), width=5)
            x += n + 2.54 * rnd.choice((1, 1, 2, 4))
    return im


def artwork(a):
    out = {}
    dec = art.Atlas(2048, 2048)
    im = plate()
    out["plate"] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/ac_decals.png")
    sheet = art.Atlas(2048, 2300, bg=(60, 60, 60, 255))
    for n, im in (("drum", drum()), ("listing", listing())):
        out[n] = [sheet.add(im), im.width / im.height]
    out["flat"] = patch = {}
    for n, c in FLAT.items():
        r = sheet.add(art.Image.new("RGB", (18, 18), c))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    sheet.im.convert("RGB").save(f"{a}/ac_flat.png")
    return out
