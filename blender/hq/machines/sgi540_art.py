"""Artwork of the Silicon Graphics 540, all drawn. The marks are the traced letters of fuel_marks.py, the signs strokes in millimetres.
The unit's own number is left out: its white sticker is blank."""

import art
import ports

from machines import fuel_marks as marks
from machines.fuel_art import Sign, cross, polys, signs as fuel_signs, typed, zinc
from machines.sgi540_keys_art import legends, lockplate

SWATCH = {  # plain colours that share one material
    "void": (7, 7, 8), "black": (22, 22, 24), "bezel": (37, 39, 43), "drive": (30, 31, 34), "drivelip": (44, 46, 50), "dark": (28, 28, 30), "blank": (150, 118, 92),
    "lampoff": (78, 82, 74), "greenjack": (0, 128, 92), "gold": (182, 146, 74), "rubber": (30, 30, 31), "cable": (30, 30, 32), "cord": (26, 26, 28), "rcawhite": (226, 224, 214),
    "rcared": (176, 34, 34), "rcayellow": (224, 178, 34), "white": (222, 222, 218), "ivory": (205, 200, 184), "deck": (62, 64, 68), "kwell": (34, 35, 39), "blk": (28, 28, 30),
}  # fmt: skip
INK = (43, 46, 53)
PALE = (176, 180, 188)
MESH = (20.0, 11.6)  # two columns and one row of the perforated rear wall


def number(ppm, colour=(232, 122, 58)):
    """The 540 of the badge: old-style figures drawn after the front photo."""
    s = Sign(11.6, 7.6, ppm, colour, 0.86)
    s.line((3.0, 1.3), (0.75, 1.3), (0.6, 3.7), pen=0.8)
    s.line((0.6, 3.7), (1.6, 3.35), (2.7, 3.7), (3.1, 4.6), (2.9, 5.8), (2.1, 6.5), (1.1, 6.6), (0.5, 6.4))
    s.line((6.0, 6.7), (6.0, 1.3), (4.0, 4.9), (7.0, 4.9), pen=0.8)
    s.arc(9.4, 3.1, 1.55, ry=1.75)
    return s.done()


def badge(ppm=22):
    """Dark plate, 71 x 20 mm: flat above, round below."""
    w, h, k = 71.6, 20.4, ppm * 2
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)

    def lens(g, fill):
        up = [(3 + (w - 6) * i / 30, 7.5 - 6.6 * (1 - abs(2 * i / 30 - 1) ** 2.6) ** 0.7) for i in range(31)]
        lo = [(w - 3 - (w - 6) * i / 30, 7.5 + 12.0 * (1 - abs(2 * i / 30 - 1) ** 2.4) ** 0.62) for i in range(31)]
        q = [(w / 2 + (x - w / 2) * (1 - 2 * g / w), h / 2 + (y - h / 2) * (1 - 2 * g / h)) for x, y in up + lo]
        d.polygon([(x * k, y * k) for x, y in q], fill=fill)

    lens(0, (22, 23, 26, 255))
    lens(0.7, (88, 92, 102, 255))
    lens(1.5, (46, 48, 55, 255))
    q = 41.4 / 61.52
    word = polys([[(x * q, y * q) for x, y in p] for p in marks.WORD], 42.0, 8.3, k, (236, 238, 238))
    im.alpha_composite(word, (round(9.8 * k), round(5.4 * k)))
    im.alpha_composite(number(k * 0.86), (round(52.0 * k), round(5.7 * k)))
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def sticker(ppm=22):
    """Processor sticker, 17.1 x 25 mm, after the front photo."""
    w, h, k = 17.1, 25.0, ppm * 2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (14, 14, 16))
    d = art.ImageDraw.Draw(im)
    d.rectangle((0.5 * k, 0.5 * k, (w - 0.5) * k, (h - 0.5) * k), outline=(150, 150, 150), width=round(0.12 * k))
    s = Sign(17.1, 14, ppm * 2, (236, 236, 234), 0.5)
    s.arc(8.5, 7.4, 6.6, -35, 300, 0.75, ry=5.9)
    s.arc(8.9, 7.0, 6.2, 300, 335, 0.4, ry=5.4)
    p = s.done()
    im.paste(p, (0, round(0.4 * k)), p)

    def put(t, x, y, cap, spec="Helvetica:bold", c=(236, 236, 234)):
        q = typed(t, spec, cap, k, c)
        im.paste(q, (round(x * k), round(y * k)), q)

    put("intel", 5.0, 4.3, 2.3)
    put("inside", 4.5, 8.0, 2.3)
    put("pentium", 1.4, 15.8, 1.75)
    put("III", 11.7, 15.5, 2.0, "Helvetica:bold", (72, 190, 74))
    put("xeon", 5.6, 19.6, 1.75)
    d.line((1.4 * k, 23.2 * k, 14.6 * k, 23.2 * k), fill=(200, 200, 200), width=round(0.14 * k))
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def plate(ppm=13):
    """Rating plate printed on the rear, 110 x 36.5 mm. Its words are the photo's; the approval marks are drawn."""
    w, h, k = 110.0, 36.5, ppm * 2
    s = Sign(w, h, k, PALE, 0.22)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*PALE, 0))
    s.shut((0.3, 0.3), (w - 0.3, 0.3), (w - 0.3, h - 0.3), (0.3, h - 0.3))
    s.line((0.3, 23.6), (91, 23.6))
    s.line((0.3, 29.6), (91, 29.6))
    s.line((34.8, 0.3), (34.8, 23.6))
    s.shut((39, 13.6), (56, 13.6), (56, 21.8), (39, 21.8))
    s.line((47.4, 13.6), (47.4, 21.8))
    s.shut((40.4, 20), (43.2, 15), (46, 20), pen=0.35)
    s.arc(65.4, 7.2, 4.0, 30, 330, 0.7)
    s.line((64.6, 5.6), (63.6, 5.2), (63.0, 6.0), (64.6, 7.6), (64.2, 8.8), (63.0, 8.6), pen=0.5)
    s.line((65.2, 9.0), (66.4, 5.4), (67.6, 9.0), pen=0.5)
    s.arc(76.2, 7.2, 3.6, 65, 295, 0.85)
    s.arc(83.6, 7.2, 3.6, 65, 295, 0.85)
    s.line((80.4, 7.2), (82.6, 7.2), pen=0.8)
    s.arc(78.6, 17, 3.2, 20, 330, 0.8)
    s.line((77.2, 16), (78.4, 18.6), (81.8, 13.6), pen=0.9)
    p = s.done()
    im.alpha_composite(p.resize(im.size))
    q = 13.0 / 28.98
    im.alpha_composite(
        polys([[(x * q, y * q) for x, y in r] for r in marks.SGI], 13.2, 11.0, k, PALE),
        (round(11.4 * k), round(4.6 * k)),
    )
    word = 22.6 / 61.52
    im.alpha_composite(
        polys([[(x * word, y * word) for x, y in r] for r in marks.WORD], 23, 4.5, k, PALE),
        (round(4.2 * k), round(17.2 * k)),
    )
    im.alpha_composite(number(k * 0.52, PALE), (round(27.6 * k), round(17.3 * k)))

    def put(t, x, y, cap, wide=None):
        r = typed(t, "Helvetica", cap, k, PALE)
        if wide:
            r = r.resize((round(wide * k), r.height), art.Image.LANCZOS)
        im.alpha_composite(r, (round(x * k), round(y * k)))

    put("Model No: CMNB022", 36.4, 2.4, 1.6, 23.6)
    put("100-240V~", 42.0, 6.8, 1.6)
    put("50/60 Hz 9A", 41.0, 9.8, 1.6)
    put("Made in the USA", 85.4, 3.4, 1.7, 21.6)
    put("PATENTS PENDING", 86.4, 7.6, 1.4, 19.8)
    put("VCCI", 85.4, 11.6, 1.9)
    put("Class A", 85.8, 15.2, 1.2)
    put("CISPR 22", 95.8, 11.6, 1.6)
    put("Class A", 97.6, 15.2, 1.2)
    put("ACN 006770789", 70.0, 21.2, 1.2)
    put("Silicon Graphics, Inc.   1600 Amphitheatre Parkway   Mountain View, CA   94043-1351", 2.6, 24.4, 1.25, 86)
    put("Copyright 1999 Silicon Graphics, Inc.   All rights reserved", 16, 27.0, 1.25, 60)
    put("This device complies with FCC Part 15, Canada ICES, Japan VCCI and European", 1.8, 30.4, 1.25, 80)
    put("radio frequency emissions requirements.   Refer to user manual for full information.", 1.8, 33.0, 1.25, 82)
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def sdi(ppm=16):
    """Print of the SD1100 plate, 91 x 17.4 mm."""
    w, h, k = 91.0, 17.4, ppm * 2
    ink = (26, 26, 28)
    s = Sign(w, h, k, ink, 0.24)
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*ink, 0))
    for x0, a, words in ((0.4, "SDI 1", "OUT"), (54.4, "GPI", "OUT")):
        x1 = x0 + 36
        s.shut(
            (x0, 1.7),
            (x0 + 11, 1.7),
            (x0 + 12.6, 0.3),
            (x0 + 22.6, 0.3),
            (x0 + 24.2, 1.7),
            (x1, 1.7),
            (x1, 8.0),
            (x0, 8.0),
        )
        im.alpha_composite(typed("IN", "Helvetica", 2.0, k, ink), (round((x0 + 5.0) * k), round(3.8 * k)))
        im.alpha_composite(
            typed(a, "Helvetica", 3.0, k, ink), (round((x0 + (12.4 if len(a) > 3 else 14.4)) * k), round(2.8 * k))
        )
        im.alpha_composite(typed(words, "Helvetica", 2.0, k, ink), (round((x0 + 26) * k), round(3.8 * k)))
    for x0, a, words in ((0.4, "SDI 2", "OUT"), (54.4, "REF", "THRU")):
        x1 = x0 + 36
        s.shut(
            (x0, 9.6),
            (x1, 9.6),
            (x1, 15.8),
            (x0 + 24.2, 15.8),
            (x0 + 22.6, 17.1),
            (x0 + 12.6, 17.1),
            (x0 + 11, 15.8),
            (x0, 15.8),
        )
        im.alpha_composite(typed("IN", "Helvetica", 2.0, k, ink), (round((x0 + 5.0) * k), round(11.6 * k)))
        im.alpha_composite(
            typed(a, "Helvetica", 3.0, k, ink), (round((x0 + (12.4 if len(a) > 3 else 14.4)) * k), round(10.7 * k))
        )
        im.alpha_composite(typed(words, "Helvetica", 2.0, k, ink), (round((x0 + 25.4) * k), round(11.6 * k)))
    im.alpha_composite(s.done().resize(im.size))
    return im.resize((round(w * ppm), round(h * ppm)), art.Image.LANCZOS)


def signs():
    """Moulded signs beside the sockets."""
    made = fuel_signs()
    out = {n: made[n] for n in ("net", "usb", "serial", "par", "display", "phones")}
    s = Sign(5.4, 6.6)  # IEEE 1394
    s.arc(2.7, 3.4, 0.5)
    for a, b in (((2.4, 3.0), (1.2, 0.7)), ((3.1, 3.2), (4.8, 2.2)), ((2.6, 3.9), (2.3, 6.0))):
        s.line(a, b)
        s.arc(*b, 0.35)
    out["fire"] = s.done()
    s = Sign(3.6, 6.4)  # microphone
    s.shut((0.9, 0.4), (2.6, 0.4), (3.0, 2.6), (0.5, 2.6))
    s.line((1.75, 2.6), (1.75, 5.6))
    s.line((0.6, 5.9), (2.9, 5.9))
    out["mic"] = s.done()
    for n, letter in (
        ("sound_l", ((0.4, 1.4), (0.4, 3.4), (1.3, 3.4))),
        ("sound_r", ((0.4, 3.4), (0.4, 1.4), (1.2, 1.6), (0.4, 2.5), (1.3, 3.4))),
    ):
        s = Sign(8.0, 5.0)
        s.line(*letter, pen=0.32)
        s.poly((2.4, 2.4), (3.6, 1.4), (3.6, 3.4))
        for r in (1.2, 2.0, 2.8):
            s.arc(3.6, 2.4, r, -50, 50, 0.34)
        out[n] = s.done()
    for n in ("camera", "camera_s"):
        s = Sign(7.4, 5.8)
        s.shut((0.4, 1.2), (4.6, 0.5), (5.0, 3.6), (0.8, 4.2))
        s.line((4.8, 1.2), (6.8, 0.8), (7.0, 3.6), (5.0, 3.0))
        s.line((1.2, 5.3), (6.2, 5.3), pen=0.34)
        s.poly((1.0, 5.3), (2.2, 4.7), (2.2, 5.9))
        if n.endswith("_s"):
            s.line((3.2, 1.5), (2.3, 1.7), (2.4, 2.4), (3.2, 2.5), (3.2, 3.2), (2.2, 3.3), pen=0.3)
        out[n] = s.done()
    s = Sign(4.0, 5.0)  # lock
    s.shut((0.6, 2.2), (3.2, 2.2), (3.2, 4.4), (0.6, 4.4))
    s.arc(1.9, 2.0, 1.0, 180, 360)
    out["lock"] = s.done()
    s = Sign(7.0, 7.0, colour=(150, 152, 156), pen=0.6)  # power
    s.arc(3.5, 3.8, 2.3, -55, 235)
    s.line((3.5, 0.7), (3.5, 3.6))
    out["power"] = s.done()
    s = Sign(10.0, 4.6, colour=(52, 54, 60), pen=0.42)  # disc mark of the tray
    for x in (1.2, 3.6, 6.0, 8.4):
        s.shut((x - 0.7, 0.4), (x + 0.6, 0.4), (x + 0.6, 1.6), (x - 0.7, 1.6), pen=0.3)
    s.line((4.0, 2.4), (1.0, 2.4), (0.6, 3.2), (1.0, 4.1), (4.0, 4.1), pen=0.6)
    s.shut((5.4, 2.4), (8.4, 2.4), (9.2, 3.2), (8.4, 4.1), (5.4, 4.1), pen=0.6)
    out["disc"] = s.done()
    s = Sign(5.0, 3.6, colour=(96, 98, 104), pen=0.4)  # eject
    s.poly((0.6, 2.0), (2.5, 0.4), (4.4, 2.0))
    s.line((0.7, 3.0), (4.3, 3.0))
    out["eject"] = s.done()
    return out


def mesh(path):
    """Perforated steel of the rear wall: holes of 9.6 mm in staggered columns."""
    n = 512
    im = art.Image.new("RGB", (n * 2, n * 2), (206, 208, 206))
    d = art.ImageDraw.Draw(im)
    kx, kz = 2 * n / MESH[0], 2 * n / MESH[1]
    for x, z in ((5.0, 2.9), (15.0, 8.7)):
        for a in (-MESH[0], 0, MESH[0]):
            for b in (-MESH[1], 0, MESH[1]):
                for r, c, o in ((4.95, (150, 152, 152), 0.0), (4.8, (12, 12, 14), 0.06)):
                    u, v = x + a + o, z + b + o
                    d.ellipse(((u - r) * kx, (v - r) * kz, (u + r) * kx, (v + r) * kz), fill=c)
    im.resize((n, n), art.Image.LANCZOS).save(path)


def artwork(a):
    out = {}
    at = art.Atlas(2048, 1024, pad=6)

    def put(n, pic):
        out[n] = (at.add(pic), pic.width / pic.height)

    put("plate", plate(11))
    put("sgi", polys(marks.SGI, 28.98, 24.3, 14))
    put("badge", badge(13))
    put("sdi", sdi(11))
    for n, p in signs().items():
        put(n, p)
    put("cross", cross())
    for n, p in lockplate().items():
        put(n, p)
    at.im.save(f"{a}/sgi540_decals.png")
    sh = art.Atlas(1024, 512, bg=(128, 128, 128, 255), pad=6)

    def sheet(n, pic):
        pic = pic.convert("RGB")
        out[n] = (sh.add(pic), pic.width / pic.height)

    sheet("sticker", sticker(16))
    sheet("db25", ports.face_art(39.3, 8.7, ports.rows(25, r=0.6)).resize((400, 88)))
    sheet(
        "hd15",
        ports.face_art(
            17.2,
            8.7,
            [((i - 2) * 2.29 + (0.9 if j % 2 else 0), (1 - j) * 1.98, 0.55) for i in range(5) for j in range(3)],
        ).resize((174, 88)),
    )
    pic = ports.minidin_art(9.0, 4)
    sheet("minidin", pic.resize((96, 96)))
    sheet("lcd36", ports.comb_art(26.0, 4.4, 18, 1.27, 1.6).resize((260, 44)))
    patch = {}
    for n, c in SWATCH.items():
        r = sh.add(art.Image.new("RGB", (16, 16), c))
        patch[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    sh.im.convert("RGB").save(f"{a}/sgi540_plates.png")
    out["swatch"] = patch
    mesh(f"{a}/sgi540_mesh.png")
    zinc(f"{a}/sgi540_zinc.png")
    out.update(legends(a))
    return out
