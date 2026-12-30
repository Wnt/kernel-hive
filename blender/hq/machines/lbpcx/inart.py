"""Printed matter for the inside of the Canon LBP-CX: two circuit boards, labels, chip tops, colour patches. One opaque sheet, `cx_inside.png`.

The labels follow the photos in the service manual (pages A-23 and A-24). Tracks and places of the chips are an estimate.
"""

import math
import random

import art
from machines.lbpcx import art as lbpcx_art
from machines.dialogue80.inart import dip_top, fins, winding
from machines.ibm5160.layout import Board
from machines.ibm5160.open_art import COLOURS, mix, pack, tracks

MORE = {
    "alu": (176, 178, 178), "plate": (186, 188, 184), "motor": (60, 62, 66), "tyre": (34, 34, 36), "silicone": (150, 74, 56), "teflon": (92, 66, 50), "glass": (120, 150, 160),
    "mirror": (214, 220, 224), "gear": (222, 220, 210), "lam": (62, 64, 68), "copper2": (176, 96, 50), "bluecan": (52, 84, 136), "deck": (36, 35, 35), "fixgrey": (196, 192, 180),
    "slot": (28, 27, 26), "green": (46, 120, 92),
}  # fmt: skip
MASK, COPPER = (34, 92, 56), (96, 156, 104)
DCW, DCH = 240.0, 148.0
PSW, PSH = 138.0, 140.0


def boards():
    dc = Board("cxdc", DCW, DCH, [(0, 0, 0, 0), (DCW, 0, DCW, 0), (DCW, DCH, DCW, DCH), (0, DCH, 0, DCH)])
    for r in range(3):
        for c in range(6):
            if (r, c) not in ((1, 1), (1, 2)):
                dc.dip(30 + 33 * c, 40 + 33 * r, 16 if (r + c) % 3 else 14, "", 90)
    dc.dip(82, 73, 40, "", 90)
    dc.many("tantblue", [(18 + 33 * c, 24 + 33 * r) for r in range(3) for c in range(6)], 90)
    dc.many("resistor", [(222, 22 + 8 * i) for i in range(13)], 0)
    dc.many("crystal", [(128, 58)], 0)
    ps = Board("cxps", PSW, PSH, [(0, 0, 0, 0), (PSW, 0, PSW, 0), (PSW, PSH, PSW, PSH), (0, PSH, 0, PSH)])
    ps.dip(100, 26, 16, "", 90)
    ps.dip(100, 46, 14, "", 90)
    ps.many("resistor", [(70 + 14 * i, 12) for i in range(4)], 90)
    ps.many("redcap", [(120, 70 + 14 * i) for i in range(3)], 0)
    return [dc, ps]


def board(b, back):
    k = 4.0
    base = mix(MASK, (0, 0, 0), 0.15) if back else MASK
    im = art.Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng, pins = art.ImageDraw.Draw(im), random.Random(b.name + str(back)), list(b.pins())
    tracks(d, rng, pins, b.w, b.h, k, base, COPPER, 240)
    for x, y in pins:
        q, r = (x * k, (b.h - y) * k), 0.85 * k
        d.ellipse((q[0] - r, q[1] - r, q[0] + r, q[1] + r), fill=(196, 198, 190))
    return im.transpose(art.Image.FLIP_LEFT_RIGHT) if back else im


def lines(im, rows, k, ink):
    """rows: (text, x, y, height mm, bold)."""
    for s, x, y, h, bold in rows:
        t = art.text(s, "Nimbus Sans:bold" if bold else "Nimbus Sans", h * k, ink, 0)
        im.paste(t, (round(x * k), round(y * k)), t)
    return im


def caution(k=28):
    """Laser caution label at the right edge of the lower body, word for word: the one place where the machine says its name."""
    bg, ink = (226, 224, 214), (28, 28, 30)
    im = art.Image.new("RGB", (36 * k, round(30.6 * k)), bg)
    im.paste(lbpcx_art.canon(round(11.2 * k), ink, bg), (round(2.1 * k), round(1.5 * k)))
    rows = [
        ("LBP-CX", 15.3, 1.75, 1.95, True),
        ("MANUFACTURED :", 2.2, 7.1, 1.0, True),
        ("CANON U.S.A., INC.", 2.1, 10.7, 1.05, True),
    ]
    small = (
        (12.4, "ONE CANON PLAZA, LAKE SUCCESS, N.Y. 11042, U.S.A."),
        (15.5, "THIS PRODUCT CONFORMS WITH DHHS RADIATION PER-"),
        (16.9, "FORMANCE STANDARD, 21CFR CHAPTER 1 SUBCHAPTER J."),
        (19.7, "THIS EQUIPMENT COMPLIES WITH THE REQUIREMENTS"),
        (21.1, "IN PART 15 OF FCC RULES FOR A CLASS A COMPUTING"),
        (22.5, "DEVICE. OPERATION OF THIS EQUIPMENT IN A RESIDEN-"),
        (23.9, "TIAL AREA MAY CAUSE UNACCEPTABLE INTERFERENCE"),
        (25.3, "TO RADIO AND TV RECEPTION REQUIRING THE OPERATOR"),
        (26.7, "TO TAKE WHATEVER STEPS ARE NECESSARY TO CORRECT"),
        (28.1, "THE INTERFERENCE."),
    )
    return lines(im, rows + [(t, 2.1, y, 0.86, True) for y, t in small], k, ink)


def hot(k=14):
    im = art.Image.new("RGB", (66 * k, 11 * k), (226, 190, 40))
    d, ink = art.ImageDraw.Draw(im), (24, 24, 24)
    for x in (22, 44):
        d.line((x * k, k, x * k, 10 * k), fill=ink, width=3)
    rows = [("ATTENTION", 2.5, 2, 2.4, True), ("TEMPÉRATURE ÉLEVÉE", 2.5, 6.4, 1.6, False), ("WARNING", 25, 2, 2.4, True), ("HIGH TEMPERATURE", 25, 6.4, 1.6, False), ("ACHTUNG!", 47, 2, 2.4, True),
            ("HEISS", 47, 6.4, 1.9, False)]  # fmt: skip
    return lines(im, rows, k, ink)


def laser(k=16):
    """Laser warning label on the scanner, word for word."""
    im = art.Image.new("RGB", (60 * k, 22 * k), (226, 190, 40))
    rows = (
        ("DANGER-INVISIBLE LASER RADIATION WHEN OPEN.", 2.5, 2.2),
        ("AVOID DIRECT EXPOSURE TO BEAM.", 13, 5.2),
        ("ATTENTION-RAYONNEMENT LASER INVISIBLE SI OUVERT.", 2.5, 8.6),
        ("DANGEREUX DE REGARDER A L'INTERIEUR.", 13, 11.6),
        ("VORSICHT-UNSICHTBARE LASERSTRAHLEN WENN GEÖFFNET.", 2.5, 15.0),
        ("NICHT HINEINSEHEN.", 13, 18.0),
    )
    return lines(im, [(t, x, y, 1.75, True) for t, x, y in rows], k, (24, 24, 24))


def open_art(a):
    pics = {"copper": winding((176, 96, 50)), "fins": fins(), "caution": caution(), "hot": hot(), "laser": laser()}
    pics |= {f"ic::{n}:chip": dip_top("", n, 15.24 if n == 40 else 7.62, "chip") for n in (14, 16, 40)}
    for b in boards():
        pics |= {b.name: board(b, False), b.name + "_b": board(b, True)}
    pics |= {"c:" + n: art.Image.new("RGB", (14, 14), c) for n, c in (COLOURS | MORE | lbpcx_art.FLAT).items()}
    w = 2048
    at, used = pack(pics, w, 5000)
    h = math.ceil(used / 8) * 8
    im = art.Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/cx_inside.png")
    print("[hq] cx_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
