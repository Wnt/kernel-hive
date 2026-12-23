"""Second picture sheet of the KS10 cabinet's inside: the component sides of three boards, drawn from the places in
ks10_racks_boards.py. Colours follow C2 and K4 (dark laminate, coloured capacitors on the memory boards). The conductors are
drawn in kind and the makers' marks on the packages are grey lines: neither can be read in a source."""

import random

import art
import inside_art as ia
from machines import ks10_racks_boards as data

K = 4.25  # pixels a millimetre
WIDE = 398.8
BASE, TRACE, PAD = (58, 66, 46), (68, 79, 54), (150, 146, 124)
CHIP, LEG, PRINT = (30, 30, 32), (172, 172, 166), (112, 112, 110)
CAPS = {
    "M8616": (96, 74, 44),
    "M8620": (44, 118, 62),
    "M8629": (112, 82, 58),
}  # C2: slot 4's board has brown ones, the others' colours stand at their front edges


def face(name):
    """Front edge at the left, row F at the bottom: v runs to the right, u upwards."""
    parts, r = data.BOARDS[name], random.Random(name)
    w, h = round(data.DEEP * K), round(WIDE * K)
    im = art.Image.new("RGB", (w, h), BASE)
    d = art.ImageDraw.Draw(im)

    def rect(v, u, a, b, fill, line=None):
        """Middle (v, u), size a along v and b along u."""
        d.rectangle(
            ((v - a / 2) * K, h - (u + b / 2) * K, (v + a / 2) * K, h - (u - b / 2) * K), fill=fill, outline=line
        )

    def dot(v, u, q=0.65, fill=PAD):
        d.ellipse(((v - q) * K, h - (u + q) * K, (v + q) * K, h - (u - q) * K), fill=fill)

    for _ in range(1500):  # conductors: this side runs mostly along v
        v, u, n = r.uniform(10, 270), r.uniform(5, 393), r.uniform(6, 60)
        a, b = (min(n, 288 - v), 0.45) if r.random() < 0.7 else (0.45, max(2, min(n, 392 - u)))
        rect(v + a / 2, u + b / 2, a, b, TRACE)
    for _ in range(700):
        dot(r.uniform(12, 285), r.uniform(6, 392), 0.5)
    rect(2.4, WIDE / 2, 4.8, WIDE, TRACE)
    for (v, a, b), us in parts.get("res", {}).items():
        for u in us:
            along = a > b
            n = max(a, b)
            rect(v, u, *((n + 3, 0.5) if along else (0.5, n + 3)), LEG)
            rect(v, u, *((6.4, 2.2) if along else (2.1, 6.4)), (168, 130, 84))
            for q in (-1.8, -0.4, 1.0):
                c = r.choice(((120, 40, 30), (40, 40, 44), (190, 150, 40), (60, 70, 130)))
                rect(v + q * along, u + q * (not along), *((0.6, 2.2) if along else (2.1, 0.6)), c)
    for (v, a, b), us in parts.get("cap", {}).items():
        for u in us:
            for s in (-1, 1):
                dot(v, u + s * (b / 2 + 0.6), 0.7)
            rect(v, u, a, b, CAPS[name], tuple(c // 2 for c in CAPS[name]))
    for kind in ("dip", "wide"):
        for (v, a, b), us in parts.get(kind, {}).items():
            pins = round((a - (0.6 if kind == "wide" else -0.6)) / 2.54)
            for u in us:
                for i in range(pins):
                    q = v + (i - (pins - 1) / 2) * 2.54
                    rect(q, u, 1.1, b + 2.4, LEG)
                rect(v, u, a, b, CHIP, (18, 18, 20))
                rect(v - a / 2 + 0.7, u, 1.4, 1.9, (12, 12, 13))  # the notch looks to the front edge
                for i in range(2 if kind == "dip" else 3):
                    n = a * r.uniform(0.42, 0.66)
                    rect(v + r.uniform(-0.5, 1.2), u + 1.5 - 2.4 * i, n, 0.8, PRINT)
    for (v, a, b), us in parts.get("delay", {}).items():
        for u in us:
            rect(v, u, a, b, (44, 48, 58), (22, 24, 30))
            rect(v, u + 1.6, a * 0.6, 0.9, PRINT)
            rect(v, u - 1.2, a * 0.4, 0.9, PRINT)
    for (v, a, b), us in parts.get("can", {}).items():
        for u in us:
            along = a > b
            rect(v, u, *((a + 7, 0.8) if along else (0.8, b + 7)), LEG)
            rect(v, u, a, b, (52, 74, 122), (26, 38, 66))
            rect(*((v + a / 2 - 1.4, u, 1.2, b) if along else (v, u + b / 2 - 1.4, a, 1.2)), (180, 186, 196))
    for (v, a, b), us in parts.get("can2", {}).items():
        for u in us:
            rect(v, u, a, b, (176, 178, 176), (90, 92, 92))
    for (v, a, b), us in parts.get("conn", {}).items():
        for u in us:
            rect(v, u, a, b, (70, 72, 78), (30, 30, 34))
    # the stiffening bar in front of the contacts, then the contacts
    rect(273.6, WIDE / 2, 2.8, WIDE - 4, (182, 164, 112), (110, 98, 66))
    x = data.BODY * K
    d.rectangle((x, 0, w, h), fill=BASE)
    for u in data.FINGERS:
        for i in range(18):
            rect(data.BODY + 8.6, u + 2.8 + 3.175 * i * 0.96, 17.2, 1.9, (196, 164, 84))
    t = art.text(name, "Helvetica:bold", 4.2 * K * 1.38, (196, 192, 172), 1).rotate(90, expand=True)
    im.paste(t, (round(6 * K), round(12 * K)), t)
    return im


def artwork(a, extra, labels):
    pics = [("f_" + n, face(n)) for n in data.BOARDS] + labels
    uv, rects = ia.pack(pics, f"{a}/ks10_boards.png", (4096, 2048), extra)
    return {"board_uv": uv, "board": rects}
