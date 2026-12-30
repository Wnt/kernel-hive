"""Printed matter of the p5 550Q, drawn (never copied) after the photographs named in sources.md."""

import math

import art
import ports as pt
from machines.ultra20 import ports_art as upa

from machines.ibm5160.art import logo

SILVER, WHITE, ICE = (206, 210, 214), (232, 233, 230), (150, 205, 226)
INK = (150, 153, 158)  # symbols moulded and printed on the operator panel
# plain paints of the closed model that share the picture of the prints
PAINT = {
    "dark": "#141516", "black": "#1b1c1e", "void": "#050506", "blue": "#7fa5ee", "terra": "#a8553a", "zinc": "#9a9d9e", "white": "#e4e4e0", "button": "#dfe3ea",
    "greenoff": "#1f4a2c", "amberoff": "#5a4117", "lcdoff": "#7d8440", "clear": "#8b9094", "ribs": "#101112", "gloss2": "#0b0c0e", "label": "#0c0c0d", "vgablue": "#2f4fa8",
    "bay": "#2a2b2d", "green": "#2e6b3f",
}  # fmt: skip


def ibm(ink, w=900):
    im = art.Image.new("RGBA", (w, round(w * 0.397)), (*ink, 0))
    logo(art.ImageDraw.Draw(im), 0, 0, w, (*ink, 255))
    return im


def badge():
    a, b = (art.text(t, "Bodoni 72:semibold", 190, SILVER, 6, 0.97) for t in ("System", "p5"))
    # both words end in a descender, so their pictures are equally deep: line them up by the baseline
    im = art.Image.new("RGBA", (a.width + 34 + b.width, max(a.height, b.height)), (*SILVER, 0))
    im.alpha_composite(a, (0, im.height - a.height))
    im.alpha_composite(b, (a.width + 34, im.height - b.height))
    return im


def sign(kind, ink=INK, k=16):
    """Symbols of the operator panel and the drives, 8 x 8 mm."""
    f = upa.Face(8, 8, (*ink, 0), k)
    c = (*ink, 255)

    def arc(r, a, b, t, x=0.0, z=0.0):
        f.line(
            [
                (
                    x + r * math.cos(math.radians(a + (b - a) * i / 24)),
                    z + r * math.sin(math.radians(a + (b - a) * i / 24)),
                )
                for i in range(25)
            ],
            c,
            t,
        )

    if kind == "power":
        arc(2.6, 120, 420, 0.5)
        f.line([(0, 0.4), (0, 3.4)], c, 0.5)
    elif kind in ("up", "down"):
        s = 1 if kind == "up" else -1
        f.line([(0, -3 * s), (0, 2 * s)], c, 0.7)
        f.poly([(-1.9, 0.6 * s), (1.9, 0.6 * s), (0, 3.4 * s)], c)
    elif kind == "enter":
        f.line([(-3.4, 0), (-0.6, 2.8), (2.8, 0), (-0.6, -2.8), (-3.4, 0), (-0.6, 2.8)], c, 0.4)
        f.line([(-3.2, 0), (0.6, 0)], c, 0.5)
        f.poly([(0.2, -1.1), (0.2, 1.1), (1.8, 0)], c)
    elif kind == "serial":
        for z in (1.5, -1.5):
            f.line(
                [
                    (-3.6, z - 0.9),
                    (-2.4, z - 0.9),
                    (-2.4, z + 0.9),
                    (-0.8, z + 0.9),
                    (-0.8, z - 0.9),
                    (0.8, z - 0.9),
                    (0.8, z + 0.9),
                    (2.4, z + 0.9),
                    (2.4, z - 0.9),
                    (3.6, z - 0.9),
                ],
                c,
                0.5,
            )
    elif kind == "warn":
        f.poly([(-0.75, 3.2), (0.75, 3.2), (0.4, -1.0), (-0.4, -1.0)], c)
        f.dot(0, -2.6, 0.75, c)
    elif kind == "busy":
        arc(2.3, -130, 130, 1.0)
    elif kind == "clean":
        f.poly([(0, 3.4), (3.4, 0), (0, -3.4), (-3.4, 0)], c)
        f.dot(0, 0.5, 1.0, (28, 28, 30, 255))
        f.box(0, -1.2, 0.7, 2.0, (28, 28, 30, 255))
    elif kind == "tape":
        f.line([(-3.2, -2.4), (3.2, -2.4), (2.2, 1.6), (-2.2, 1.6), (-3.2, -2.4)], c, 0.5)
        f.box(0, 2.9, 3.2, 1.2, c)
    elif kind == "slot":  # the two marks beside each PCI slot
        f.poly([(-3.4, 1.6), (-0.4, 1.6), (-1.9, -1.4)], c)
        f.dot(2.0, 0.1, 1.5, c)
    elif kind == "usb":
        f.line([(-3.4, 0), (3.0, 0)], c, 0.45)
        f.dot(-3.0, 0, 0.8, c)
        f.poly([(2.4, 0.9), (2.4, -0.9), (3.8, 0)], c)
        f.line([(-1.6, 0), (-0.4, 1.6), (0.8, 1.6)], c, 0.4)
        f.line([(-0.6, 0), (0.6, -1.6), (1.6, -1.6)], c, 0.4)
        f.dot(1.0, 1.6, 0.6, c)
        f.box(1.8, -1.6, 1.1, 1.1, c)
    elif kind == "net":
        for x, z in ((0, 2.2), (-2.4, -2.2), (0, -2.2), (2.4, -2.2)):
            f.box(x, z, 1.7, 1.5, c)
        f.line([(-2.4, -1.5), (-2.4, 0), (2.4, 0), (2.4, -1.5)], c, 0.35)
        f.line([(0, 1.5), (0, -1.5)], c, 0.35)
    return f.done()


def type_label():
    """Black label of the operator panel; a real one also has the serial number, which is left out."""
    f = upa.Face(27, 7.4, (16, 16, 17), 20)
    f.text("TYPE  9133-55A", 0, 1.4, 2.0, (222, 222, 218), "Helvetica")
    return f.done()


def disk_label():
    f = upa.Face(20, 24, (13, 13, 14), 12)
    w = (222, 222, 218)
    for s in (1, -1):
        f.text("73.4 GB", 1.5, 8.2 * s, 2.7, w, "Helvetica:bold")
        f.text("Ultra320  15K", 1, 4.4 * s, 1.5, w, "Helvetica")
    f.line([(-9, 0), (9, 0)], w, 0.2)
    return f.done()


def dvd():
    """The word DVD over a flat disc."""
    f = upa.Face(16, 10, (*SILVER, 0), 14)
    f.text("DVD", 0, 1.8, 5.2, (*SILVER, 255), "Helvetica:bold:italic")
    a, b = f.q(-7, -1.6), f.q(7, -4.2)
    f.d.ellipse((*a, *b), fill=(*SILVER, 255))
    a, b = f.q(-1.6, -2.5), f.q(1.6, -3.3)
    f.d.ellipse((*a, *b), fill=(0, 0, 0, 0))
    return f.done()


def vga_face():
    """Fifteen holes in three rows, blue."""
    at = [((i - 2) * 2.29 + s, z, 0.5) for z, s in ((2.0, 0.6), (0, -0.55), (-2.0, 0.6)) for i in range(5)]
    return pt.face_art(17.4, 8.7, at, bg=(40, 66, 150))


def vent(w, h, p=6.0, r=2.45, bg=(150, 153, 154), k=5, clear=()):
    """Punched steel with six-cornered holes, w x h mm; `clear` boxes (x0, x1, z0, z1 from the middle) stay plain."""
    f = upa.Face(w, h, bg, k)
    j, z = 0, -h / 2 + 3.4
    while z < h / 2 - 3:
        x = -w / 2 + 3.4 + (p / 2 if j % 2 else 0)
        while x < w / 2 - 3:
            if not any(a - r < x < b + r and c - r < z < d + r for a, b, c, d in clear):
                for dz, c, q in ((-0.3, (186, 189, 190), r + 0.15), (0, (16, 16, 18), r)):
                    f.poly(
                        [
                            (
                                x + q * math.cos(math.radians(60 * i + 30)),
                                z + dz + q * math.sin(math.radians(60 * i + 30)),
                            )
                            for i in range(6)
                        ],
                        c,
                    )
            x += p
        z += p * 0.866
        j += 1
    return f.done()


def artwork(a):
    out = {}
    dt = art.Atlas(2048, 1024, pad=8)
    at = art.Atlas(2048, 1024, bg=(20, 21, 22, 255), pad=8)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("ibm", ibm(WHITE))
    put("ibmice", ibm(ICE, 560))
    put("badge", badge())
    put("dvdlogo", dvd())
    for s in ("power", "up", "down", "enter", "serial"):
        put("s_" + s, sign(s))
    for s in ("serial", "slot", "usb", "net"):
        put("d_" + s, sign(s, (34, 35, 38)))
    for s in ("warn", "busy", "clean", "tape"):
        put("s_" + s, sign(s, (214, 214, 210)))
    put("dat", art.text("DAT 72", "Helvetica:bold", 110, (214, 214, 210)))
    put("cross", upa.cross(12))
    dt.im.save(f"{a}/p5_decals.png")
    put("vent", vent(122, 125), at)
    put("vent_e", vent(98, 59, clear=((-50, -17, -17, 13),)), at)
    put("vent_c", vent(35.6, 78), at)
    put("db9", pt.face_art(17.4, 8.7, pt.rows(9)), at)
    put("vga", vga_face(), at)
    put("dvi", upa.dvi(), at)
    put("type", type_label(), at)
    put("disk", disk_label(), at)
    out["swatch"] = {}
    for name, color in PAINT.items():
        r = at.add(art.Image.new("RGB", (18, 18), color))
        out["swatch"][name] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    at.im.convert("RGB").save(f"{a}/p5_prints.png")
    return out
