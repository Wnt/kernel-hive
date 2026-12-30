"""Printed matter of the Apple IIe desk set: badge, key legends, rear panel signs, plates (Pillow only).
Wording and places are read from the photos in sources.md; nothing is copied from them."""

import math

import apple_art
import art
import keyboard as kb
from machines.apple2e import mouse as apple2e_mouse
from machines.shared import apple2_monitor2, disk2
from machines.apple2e import marks as mk

SWATCH = {"black": "#1f2022", "dark": "#2a2a29", "void": "#060606", "rubber": "#18181a", "red": "#a5161c", "pink": "#c1766c",
          "seam": "#3a342a", "lamp": "#5d6b45", "window": "#acc09e", "socket": "#26282c", "matt": "#131314", "groove": "#6e6149", "neck": "#8f8468", "step": "#a79b78", "brass": "#b3904c", "zinc": "#c4c4c0"}  # fmt: skip
SIGN = (150, 151, 146)
TOP = (6.0, 4.6)  # how much smaller a key top is than the pitch
INK = (46, 41, 36)


# --- keyboard --------------------------------------------------------------


def _apple(d, x, y, s, ink, solid):
    k = s / 1000
    for pts, sharp in ((apple_art.BODY, (0, 5, 10)), (apple_art.LEAF, (0, 4))):
        q = [(x + a * k, y + b * k) for a, b in apple_art.smooth(pts, sharp)]
        if solid:
            d.polygon(q, fill=ink)
        else:
            d.line([*q, q[0], q[1]], fill=ink, width=round(s * 0.09), joint="curve")


def keys():
    """64 keys: 63 in the main block and Reset, last, in a hole of its own. x from the left edge of the block."""
    L, Y1, Y2 = 1.9, 4.1, 9.7

    def two(a, b):
        return [("t", L, Y1, 2.9, a), ("t", L, Y2, 2.9, b)]

    def one(a, s=2.95):
        return [("t", L, Y1, s, a)]

    out = []
    r1 = [(1, one("Esc", 2.5))] + [(1, two(a, b)) for a, b in zip("!@#$%^&*()\u2014+", "1234567890-=", strict=True)] + [(1.5, one("Delete", 2.5))]
    r2 = [(1.5, one("Tab", 2.5))] + [(1, one(c)) for c in "QWERTYUIOP"] + [(1, two("{", "[")), (1, two("}", "]")), (1, two("|", "\\"))]
    r3 = [(1.75, one("Control", 2.5))] + [(1, one(c)) for c in "ASDFGHJKL"] + [(1, two(":", ";")), (1, two('"', "'")), (1.75, one("Return", 2.5))]
    r4 = [(2.25, one("Shift", 2.5))] + [(1, one(c)) for c in "ZXCVBNM"] + [(1, two("<", ",")), (1, two(">", ".")), (1, two("?", "/")), (2.25, one("Shift", 2.5))]
    arrows = [(1, [("a", 4.4, 3.4, 4.4, w)]) for w in "lrdu"]
    r5 = [(1, [("t", 2.2, 4.1, 2.5, "Caps"), ("t", 2.2, 7.2, 2.5, "Lock")]), (1, two("~", "`")), (1, None),
          (1, [("fn", 2.0, 1.6, 4.1, lambda d, x, y, s, i: _apple(d, x, y, s, i, False))]), (5.5, []),
          (1, [("fn", 2.0, 1.6, 4.1, lambda d, x, y, s, i: _apple(d, x, y, s, i, True))]), *arrows]  # fmt: skip
    for j, r in enumerate((r1, r2, r3, r4, r5)):
        ks, x = kb.row(0, j * kb.U, r, row=j, dish=0.9 if j < 4 else 0.7)
        assert abs(x - 14.5 * kb.U) < 1e-6, (j, x / kb.U)
        out += ks
    out.append(kb.Key(279.8, -0.9, 20.4, 18.8, [("t", 3.1, 7.8, 2.45, "Reset")], row=5, dish=0.0))
    return out


# --- badge -----------------------------------------------------------------


def badges(k=20):
    """The two brown plates, 61.9 x 23.5 and 25 x 23.5 mm."""
    out = []
    for x0, w in ((0, 61.9), (64.4, 25.0)):
        q = k * 2
        im = art.Image.new("RGB", (round(w * q), round(23.5 * q)), (74, 71, 65))
        if not x0:
            mk.paste_apple(im, 1.57 * q, 1.1 * q, 21.7 * q)
        d = art.ImageDraw.Draw(im)
        for pts in mk.APPLE if not x0 else mk.SLASHE:
            for i in range(16 if pts is mk.APPLE[0] else 0):  # the dark edge that parts the "a" from the apple
                t = math.pi * i / 8
                mk.poly(d, pts, q, (62, 59, 54), 0.42 * math.cos(t), 0.42 * math.sin(t))
            mk.poly(d, pts, q, (128, 125, 119), -x0 + 0.14, 0.18)
            mk.poly(d, pts, q, mk.SILVER, -x0)
        d.rounded_rectangle((0, 0, im.width - 1, im.height - 1), 1.9 * q, outline=(160, 152, 132), width=round(0.28 * q))
        out.append(mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 1.9 * k))
    return out


# --- rear panel --------------------------------------------------------------


def sign(w, h, draw, k=24, ink=SIGN):
    im = art.Image.new("L", (round(w * k * 2), round(h * k * 2)), 0)
    draw(art.ImageDraw.Draw(im), k * 2)
    im = im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS)
    out = art.Image.new("RGBA", im.size, (*ink, 0))
    out.putalpha(im)
    return out


def number(n):
    s = str(n)
    return sign(2.8 * len(s) + 0.6, 4.0, lambda d, k: mk.txt(d, 0.2 * k, 3.8 * k, s, 3.6 * k, 255, "Helvetica:bold"))


def icons():
    def monitor(d, k):
        d.rounded_rectangle((0.2 * k, 0.1 * k, 5.8 * k, 5.5 * k), 0.4 * k, fill=255)
        d.rounded_rectangle((0.85 * k, 0.75 * k, 5.15 * k, 4.0 * k), 0.3 * k, fill=0)
        for x in (3.4, 4.5):
            d.rectangle((x * k, 4.45 * k, (x + 0.55) * k, 4.95 * k), fill=0)

    def tape(way):
        def f(d, k):
            d.rectangle((0.2 * k, 0.2 * k, 6.6 * k, 3.4 * k), fill=255)
            d.rectangle((1.3 * k, 0.9 * k, 5.5 * k, 2.0 * k), fill=0)
            for x in (2.0, 3.3, 4.4):
                d.rectangle((x * k, 1.2 * k, (x + 0.55) * k, 1.7 * k), fill=255)
            d.rectangle((1.0 * k, 2.7 * k, 5.8 * k, 3.4 * k), fill=0)
            y = [(3.4, 3.7), (3.4, 6.3)]
            d.line([(x * k, b * k) for x, b in y], fill=255, width=round(0.6 * k))
            t, b = (3.7, 5.2) if way else (6.3, 4.8)
            d.line([(1.9 * k, b * k), (3.4 * k, t * k), (4.9 * k, b * k)], fill=255, width=round(0.75 * k), joint="curve")
        return f

    def paddles(d, k):
        lw = round(0.4 * k)
        for x in (0.3, 4.1):
            d.ellipse((x * k, 2.0 * k, (x + 2.4) * k, 4.4 * k), outline=255, width=round(0.55 * k))
            d.ellipse(((x + 0.8) * k, 2.8 * k, (x + 1.6) * k, 3.6 * k), fill=255)
            d.polygon([((x + a) * k, b * k) for a, b in ((0.3, 4.2), (2.1, 4.2), (1.9, 5.7), (0.5, 5.7))], fill=255)
            d.line([((x + 2.4) * k, 3.2 * k), ((x + 2.8) * k, 3.0 * k)], fill=255, width=lw)
        d.line([(1.5 * k, 2.0 * k), (1.5 * k, 0.8 * k), (2.0 * k, 0.4 * k), (2.9 * k, 0.4 * k)], fill=255, width=lw)
        d.line([(5.3 * k, 2.0 * k), (5.3 * k, 1.3 * k), (5.8 * k, 0.9 * k), (8.3 * k, 0.9 * k), (8.3 * k, 4.6 * k), (9.3 * k, 4.6 * k), (9.3 * k, 0.5 * k)], fill=255, width=lw)
        d.rectangle((8.2 * k, 5.2 * k, 9.4 * k, 5.7 * k), fill=255)

    return {"i_tv": sign(6.0, 5.6, monitor), "i_in": sign(6.8, 6.5, tape(1)), "i_out": sign(6.8, 6.5, tape(0)), "i_joy": sign(9.8, 5.9, paddles)}


def supply(k=16):
    """Gold plate of the power supply, 66 x 40 mm, seen from the rear."""
    q = k * 2
    im = art.Image.new("RGB", (66 * q, 40 * q), (178, 142, 70))
    d, ink = art.ImageDraw.Draw(im), (40, 34, 26)
    for i in range(6):
        x = (6.0 + 1.3 * i) * q
        d.line([(x, 3.7 * q), (x + 1.3 * q, 2.3 * q)], fill=ink, width=round(0.42 * q))
        d.line([(x, 2.3 * q), (x + 1.3 * q, 3.7 * q)], fill=ink, width=round(0.18 * q))
    for x, y, s, w, b in ((5.8, 6.1, "ASTEC", 8.2, ":bold"), (15.2, 6.0, "COMPONENTS  LTD", 20.0, ""), (5.8, 8.5, "POWER   SUPPLY", 16.4, ""),
                          (5.8, 11.0, "MODEL   AA11040B", 20.8, ""), (5.8, 13.5, "115 VAC   50/60HZ   1A", 23.0, "")):  # fmt: skip
        mk.txt(d, x * q, y * q, s, (2.0 if b else 1.65) * q, ink, "Helvetica" + b, fit=w * q)
    ru = [(0, 0), (3.0, 0), (3.0, 3.0), (4.0, 3.0), (4.0, 0), (5.0, 0), (5.0, 3.9), (4.2, 4.4), (2.9, 4.4), (2.1, 3.9), (2.1, 2.6), (1.7, 2.6), (1.4, 4.4), (0.3, 4.4), (0.8, 2.3), (0, 1.7)]
    d.polygon([((30.6 + a + (4.4 - b) * 0.18) * q, (8.4 + b) * q) for a, b in ru], fill=ink)  # component mark: reversed R joined to U
    d.rectangle((32.1 * q, 9.2 * q, 33.2 * q, 10.0 * q), fill=(178, 142, 70))
    mk.csa(d, 42.6 * q, 10.6 * q, 2.7 * q, ink)
    mk.txt(d, 51.6 * q, 37.7 * q, "POWER", 2.0 * q, ink, fit=13.2 * q)
    return mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 0.5 * k)


def rating(k=14):
    """Olive and white label under the base, 84 x 76 mm, without its serial number."""
    q = k * 2
    olive, ink = (126, 118, 82), (92, 86, 66)
    im = art.Image.new("RGB", (84 * q, 76 * q), olive)
    d = art.ImageDraw.Draw(im)
    d.rectangle((0, 16 * q, 82.5 * q, 69 * q), fill=(224, 220, 207))
    mk.lockup(im, 5.0 * q, 6.4 * q, 4.6 * q, (232, 229, 218), "apple computer", 45 * q)
    d.ellipse((13.6 * q, 11.8 * q, 16.0 * q, 14.2 * q), outline=(232, 229, 218), width=round(0.35 * q))
    for y, w in ((30.2, 0.9), (50.0, 0.9), (63.4, 0.9)):
        d.rectangle((0, y * q, 84 * q, (y + w) * q), fill=olive)
    for y in (37.8, 56.8):
        d.rectangle((5 * q, y * q, 80 * q, (y + 0.35) * q), fill=ink)
    for x, y, s, w in ((9, 21.0, "Office Equipment", 21), (9, 27.0, "Model Number", 17), (33, 27.0, "A2S2064", 9.4), (46, 27.0, "120V, 60Hz, 1 Amp", 17),
                       (9, 35.4, "Serial Number", 16.4), (33, 42.0, "Certified to comply with Class B limits, Part 15", 40.6),
                       (33, 44.7, "of FCC Rules. See instructions if interference to", 40.6), (33, 47.4, "radio reception is suspected.", 24.4),
                       (9, 55.2, "Apple Computer, Inc.", 24), (35, 55.2, "Cupertino, California", 19.4), (61, 55.2, "Assembled in USA", 14),
                       (9, 61.6, "FCC I.D.", 9.4), (35, 61.6, "BCG9GRAPPLE2E", 17), (9, 67.4, "U.S. Patent Nos.", 18), (35, 67.4, "4278972; 4136359; 4130862", 26)):  # fmt: skip
        mk.txt(d, x * q, y * q, s, 1.85 * q, ink, "Futura", fit=w * q)
    mk.csa(d, 69.0 * q, 22.4 * q, 3.2 * q, (110, 104, 72))
    mk.ul(d, 77.4 * q, 22.0 * q, 3.0 * q, (110, 104, 72))
    mk.txt(d, 74.6 * q, 27.4 * q, "LISTED", 1.0 * q, ink, fit=4.6 * q)
    mk.txt(d, 74.0 * q, 73.8 * q, "825-0406-A", 1.2 * q, (232, 229, 218), fit=7.6 * q)
    return mk.corners(im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS), 2.6 * k)


def lamp(k=24):
    """Sunk middle of the plate beside the open-apple key, 13 x 14.6 mm, with the green power window."""
    q = k * 2
    im = art.Image.new("RGB", (round(13.0 * q), round(14.6 * q)), (212, 206, 184))
    d = art.ImageDraw.Draw(im)
    d.line([(0, 0), (im.width, 0)], fill=(128, 120, 98), width=round(0.5 * q))
    d.line([(0, 0), (0, im.height)], fill=(150, 142, 118), width=round(0.4 * q))
    mk.txt(d, 0.9 * q, 4.4 * q, "Enhanced", 2.7 * q, (42, 38, 33), "Arial Narrow:bold", fit=11.2 * q)
    d.rounded_rectangle((2.5 * q, 6.7 * q, 10.5 * q, 10.6 * q), 0.4 * q, fill=(150, 146, 124), outline=(140, 142, 120), width=round(0.25 * q))
    return im.resize((im.width // 2, im.height // 2), art.Image.LANCZOS).convert("RGBA")


def ribbon(n=20):
    """Cross stripes of a 20-way flat cable, red wire at one edge."""
    im = art.Image.new("RGB", (n * 12, 16), (170, 172, 174))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        for x in range(12):
            t = math.sin(math.pi * (x + 0.5) / 12) ** 0.6
            c = (196, 74, 84) if i == 0 else (206, 208, 209)
            d.line((i * 12 + x, 0, i * 12 + x, 16), fill=tuple(round(v * (0.62 + 0.38 * t)) for v in c))
    return im.convert("RGBA")


def grounded(name, pic):
    """Give the clear pixels the colour behind the mark: the far bake reads them, and edges filter without a pale fringe."""
    under = {"d2": (32, 33, 37), "n": (103, 96, 80), "i": (103, 96, 80), "m2s": (150, 146, 154), "cross": (196, 196, 192)}
    c = under.get("n" if name[1:].isdigit() else name.split("_")[0], (194, 183, 146))
    pic = pic.convert("RGBA")
    solid = art.Image.new("RGBA", pic.size, (*c, 255))
    solid.alpha_composite(pic)
    out = pic.copy()
    out.paste(solid.convert("RGB"), (0, 0), pic.getchannel("A").point(lambda v: 255 if v == 0 else 0))
    out.putalpha(pic.getchannel("A"))
    return out


def artwork(a):
    see, solid, out = art.Atlas(2048, 1536), art.Atlas(3072, 3584, (60, 58, 54, 255), 6), {}

    def put(name, pic):
        pic = grounded(name, pic)
        out[name] = (see.add(pic), pic.width / pic.height)

    prints = {}  # placed last, tallest first, so that the shelves fill up

    def stick(name, pic):
        prints[name] = pic.convert("RGBA")

    stick("rating", rating())
    disk2.prints(put, stick)
    apple2e_mouse.prints(put, stick)
    for n, im in zip(("badge", "badge2"), badges(), strict=True):
        stick(n, im)
    apple2_monitor2.prints(put, stick)
    stick("supply", supply())
    stick("lamp", lamp())
    stick("ribbon", ribbon())
    im = art.Image.new("RGB", (96, 16))  # walls of the side slots: case colour at the outer edge, near black inside
    d = art.ImageDraw.Draw(im)
    for x in range(96):
        t = min(x / 60, 1) ** 0.6
        d.line((x, 0, x, 15), fill=tuple(round(a + (b - a) * t) for a, b in ((134, 24), (124, 21), (96, 16))))
    stick("slotwall", im)
    import ports as pt

    for n in (9, 19):
        w, h, _ = pt.DSUB[n]
        stick(f"d{n}", pt.face_art(w + 0.4, h + 0.4, [(x, z, r * 1.1) for x, z, r in pt.rows(n)], bg=(50, 51, 56)))
    for n in range(1, 13):
        put(f"n{n}", number(n))
    for n, im in icons().items():
        put(n, im)
    im = art.Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = art.ImageDraw.Draw(im)
    for w, h in ((52, 14), (14, 52)):
        d.rectangle((32 - w / 2, 32 - h / 2, 32 + w / 2, 32 + h / 2), fill=(24, 24, 24, 255))
    put("cross", im)
    for name, pic in sorted(prints.items(), key=lambda q: -q[1].height):
        out[name] = (solid.add(pic), pic.width / pic.height)
    put("apple", apple_art.apple_line(220, apple_art.SHADE))
    im = art.Image.new("RGBA", (220, 220), (0, 0, 0, 0))  # sign on the mouse plug: an apple in a square
    art.ImageDraw.Draw(im).rounded_rectangle((5, 5, 214, 214), 26, outline=(*apple_art.SHADE[:3], 190), width=8)
    pic = apple_art.apple_line(150, apple_art.SHADE)
    im.alpha_composite(pic, ((220 - pic.width) // 2, (220 - pic.height) // 2))
    put("i_mouse", im)
    out["swatch"] = {}
    for n, c in SWATCH.items():
        r = solid.add(art.Image.new("RGBA", (20, 20), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    see.im.save(f"{a}/a2_decals.png")
    solid.im.convert("RGB").save(f"{a}/a2_print.png")
    out["keys"] = kb.legends(keys(), f"{a}/a2_keys.png", INK, "Helvetica Neue:medium", TOP, 12, (2048, 1536))
    return out
