"""Artwork of the insides of the CM-2: backplane, rails, cables, plain colours. The boards have a sheet of their own, cm2_board_art.py.
The marks on the card rail are as read in a photo."""

from art import Image, ImageDraw
from machines import cm2_art as prints
from machines import cm2_board_art as boards

FLAT = {
    "alu": ("#a9a9a6", 0.38, 0.75), "black": ("#161517", 0.55, 0.0), "dark": ("#0c0c0d", 0.9, 0.0), "pcbedge": ("#8a7a3c", 0.55, 0.0),
    "pcbback": ("#3c3a1c", 0.55, 0.0), "chip": ("#262628", 0.5, 0.0), "gold": ("#c79a35", 0.28, 0.8), "purple": ("#5a4658", 0.5, 0.0),
    "vlsi": ("#39393c", 0.5, 0.0), "resistor": ("#b98a2a", 0.5, 0.0), "simm": ("#2c4030", 0.55, 0.0), "pin": ("#b7b6b0", 0.35, 0.8),
    "socket": ("#1b1b1d", 0.5, 0.0), "lens": ("#8c1a18", 0.25, 0.0), "grey": ("#85878a", 0.55, 0.0), "tan": ("#b39a63", 0.6, 0.0),
    "zinc": ("#b3a873", 0.35, 0.7), "yellow": ("#cfae2f", 0.55, 0.0), "white": ("#d4d2c8", 0.55, 0.0), "foam": ("#3a3835", 0.95, 0.0),
    "fan": ("#1d1d1f", 0.5, 0.0), "steel": ("#8f9090", 0.42, 0.6), "screw": ("#b9b7ae", 0.3, 0.8),
    "tin": ("#c3beab", 0.35, 0.6), "red": ("#a8281f", 0.5, 0.0), "copper": ("#96603f", 0.35, 0.7), "brown": ("#4a302b", 0.7, 0.0),
    "flagtan": ("#cdb489", 0.7, 0.0), "flag2": ("#cfcdc0", 0.7, 0.0), "cable": ("#9c9fa0", 0.5, 0.0), "wireguard": ("#a3a4a2", 0.35, 0.7),
    "blade": ("#26272b", 0.4, 0.0), "tray": ("#4b4c4f", 0.5, 0.2), "rust": ("#6e4436", 0.6, 0.0),
}  # fmt: skip
LABELS = [f"CM{n}" for n in range(8, 16)] + ["I/O1", "", "UC0", "I/O0"] + [f"CM{n}" for n in range(7, -1, -1)]


def backplane(w=440, h=480, k=1.6):
    """Rear of a backplane: green, rows of pins at every slot, connectors in three rows."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (34, 62, 46))
    d = ImageDraw.Draw(im)
    for s in range(20):
        x = 27 + 20.32 * s
        for a, b in ((12, 150), (168, 306), (324, 462)):
            d.rectangle(((x - 6) * k, a * k, (x + 6) * k, b * k), fill=(26, 46, 36))
            for i in range(int((b - a - 6) / 4)):
                for q in (-3.2, 0, 3.2):
                    y = a + 4 + 4 * i
                    d.point(((x + q) * k, y * k), fill=(196, 190, 150))
                    d.point(((x + q) * k + 1, y * k), fill=(140, 134, 100))
    for y in (6, 159, 315, 474):
        d.rectangle((6 * k, (y - 2.5) * k, (w - 6) * k, (y + 2.5) * k), fill=(150, 146, 128))
    return im


def rail(w=414, h=13, k=4):
    im = Image.new("RGB", (round(w * k), round(h * k)), (170, 170, 167))
    d = ImageDraw.Draw(im)
    f = prints.font("Barlow-Medium.ttf", 5.4 * k)
    for i, s in enumerate(LABELS):
        x = w / 2 + (i - 9.5) * 20.32
        d.text((x * k, h * k * 0.62), s, font=f, fill=(34, 34, 36), anchor="mm")
        d.rectangle(((x - 1.4) * k, 0, (x + 1.4) * k, 2.6 * k), fill=(40, 40, 42))
    return im


def braid(s=160):
    """Woven cable: rows of thin twisted pairs in brown, rust, grey and cream, held by a weave."""
    im = Image.new("RGB", (s, s), (42, 32, 28))
    d = ImageDraw.Draw(im)
    tones = ((92, 64, 50), (58, 44, 38), (122, 96, 74), (84, 82, 78), (88, 46, 34), (138, 122, 98))
    n = 20
    for i in range(n):
        x = s * (i + 0.5) / n
        for j in range(20):
            y = s * j / 20
            c, e = tones[(i * 5) % 6], tones[(i * 5 + 3) % 6]
            up = (j + i) % 2
            d.line((x - 3, y, x + 3, y + s / 20), fill=c if up else e, width=3)
            d.line((x + 3, y, x - 3, y + s / 20), fill=e if up else c, width=2)
    for j in range(5):
        y = s * (j + 0.5) / 5
        for i in range(n):
            if (i + j) % 2:
                d.line((s * i / n, y, s * (i + 1) / n, y), fill=(58, 44, 38), width=3)
    return im


def ribbon(s=128):
    im = Image.new("RGB", (s, s), (158, 160, 160))
    d = ImageDraw.Draw(im)
    for i in range(0, s, 4):
        d.line((i, 0, i, s), fill=(126, 128, 129), width=1)
    d.rectangle((s * 0.06, 0, s * 0.06 + 3, s), fill=(128, 84, 74))
    return im


def pins(w=10, h=136, k=5):
    """Mating face of a backplane connector from behind: four rows of pin tails."""
    im = Image.new("RGB", (w * k, h * k), (22, 40, 32))
    d = ImageDraw.Draw(im)
    for i in range(int(h / 2.54) - 1):
        for q in range(4):
            x, y = (1.2 + 2.54 * q) * k, (2 + 2.54 * i) * k
            d.rectangle((x - 2, y - 2, x + 3, y + 3), fill=(120, 112, 78))
            d.rectangle((x - 1, y - 1, x + 1, y + 1), fill=(206, 196, 150))
    return im


def flag(s=64):
    """Cream paper label round a flat cable."""
    im = Image.new("RGB", (s, s), (206, 200, 166))
    d = ImageDraw.Draw(im)
    d.line((0, 2, s, 2), fill=(178, 170, 134), width=2)
    return im


def artwork(a):
    pics = {
        "backplane": (backplane(), 0.5, 0.0), "pins": (pins(), 0.45, 0.2), "rail": (rail(), 0.4, 0.6), "flag": (flag(), 0.7, 0.0),
        "braid": (braid(), 0.7, 0.0), "ribbon": (ribbon(), 0.55, 0.0),
    }  # fmt: skip
    return {"inside": prints.sheet(a, "cm2_inside", FLAT, pics, (2048, 1024)), **boards.artwork(a)}
