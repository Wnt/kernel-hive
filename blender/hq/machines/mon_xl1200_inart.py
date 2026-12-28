"""Printed matter for the inside of the Symbolics console display: circuit boards, chip tops, notices. One opaque atlas, `xlmon_inside.png`,
serves every inner part. Boards are drawn from mon_xl1200_layout.py: pads under every pin, tracks between them, the white print. The wording
is set anew from the photos; serial numbers, revision stamps and test marks of one machine are left out."""

import math
import random

import art

from machines import mon_xl1200_layout as lay
from machines.ibm5160_open_art import COLOURS, empty, mix, pack, top, tracks

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

SILK = (214, 220, 212)
FONT = "Nimbus Sans"
# board: mask, tracks, pixels a millimetre, how dense the tracks run
LOOK = {
    "ctrl": ((26, 32, 36), (30, 86, 62), 5.0, 150),
    "defl": ((16, 44, 38), (34, 118, 72), 5.0, 330),
    "supp": ((58, 104, 78), (120, 146, 96), 5.0, 260),
    "neck": ((122, 82, 40), (150, 108, 56), 7.0, 120),
}
PAINT = COLOURS | {
    "brown": (62, 50, 48), "yellowsip": (196, 156, 34), "redsip": (178, 34, 36), "whitesip": (200, 206, 204), "violetcan": (44, 34, 86), "tincan": (166, 164, 150),
    "bluecan": (44, 52, 128), "greycan": (132, 144, 160), "orangecan": (214, 118, 30), "ivory": (214, 208, 188), "copper": (176, 78, 30), "brassplate": (172, 148, 88),
    "yellowbox": (196, 170, 76), "yellowcap": (204, 186, 44), "yellowdip": (212, 160, 46), "orangecap": (206, 84, 34), "tealres": (54, 116, 120), "bluer": (112, 146, 178), "mica": (74, 44, 32), "bead": (74, 74, 76),
    "speaker": (112, 102, 80), "speakerdark": (48, 44, 38), "hole": (12, 13, 14), "tape": (206, 146, 50), "yokeblack": (38, 37, 37), "lens": (84, 98, 92), "wpurple": (92, 52, 136), "pinklead": (176, 74, 84), "earth": (18, 98, 62),
    "pcbg": (46, 70, 52), "pcbn": (128, 106, 50), "whitewire": (220, 216, 200), "captop": (138, 136, 134), "plate": (206, 206, 200), "redbrown": (142, 62, 42), "heat": (28, 28, 29), "earthlead": (52, 120, 58), "blackplastic": (32, 32, 33), "spade": (190, 34, 34), "band": (150, 150, 144),
}  # fmt: skip


def words(im, k, h, x, y, s, mm, ink=SILK, turn=0, spec=FONT):
    """Print centred at x, y in the board's millimetres."""
    t = art.text(s, spec, mm * k * 1.37, ink, 1)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x * k - t.width / 2), round((h - y) * k - t.height / 2)), t)


SAY = {
    "defl": [(107, 295, "SYMBOLICS INC.", 3.2, -90), (107, 208, "3620 DEFLECTION BOARD   PCBA 170606", 3.2, -90), (110, 42, "COPYRIGHT 1987", 2.6, -90), (105, 42, "MADE IN USA", 2.6, -90), (84, 30, "J3 POWER", 2.0, -90), (80, 9, "J1", 2.0, 0),
             (38, 200, "J4", 2.0, 0), (88, 116, "WIDTH", 1.6, 0), (90, 106, "HORIZ FREQ", 1.6, 0), (76, 200, "HORIZ SUP", 1.7, 0),
             *((49.5 + 7.6 * i, 391, s, 1.35, 90) for i, s in enumerate(("FREQ", "HEIGHT", "V LIN", "V LIN", "CENT", "FOCUS")))],
    "supp": [(98, 341, "F1 4A F.B. 250V~", 2.6, 0), (98, 336, "SEE WARNING", 2.4, 0), (74, 320, "INPUT SELECT", 2.0, 75), (62, 317, "230V~", 2.2, 90), (74, 310, "115V~", 2.4, 0), (56, 300, "AC", 2.2, 90), (12, 92, "TODD PRODUCTS", 3.0, 90),
             (18, 92, "115V~ 230V~ 50/60HZ", 1.8, 90), (21, 92, "INPUT 200W", 1.8, 90), (22, 40, "WARNING: FOR CONTINUED PROTECTION AGAINST", 1.5, 90), (25, 40, "FIRE, REPLACE ONLY WITH SAME TYPE", 1.5, 90), (28, 40, "AND RATINGS OF FUSE", 1.5, 90)],
    "neck": [(52, 2.6, "PCB 170608", 2.6, 0), (15, 44, "94V-0", 2.2, 0), (60, 98, "J1", 2.0, 0), (12, 104, "R9  R8", 1.7, 0), (12, 98, "R11  R10", 1.7, 0), (24, 86, "U2", 1.8, 0), (14, 70, "R20", 1.7, 0), (10, 30, "L1", 1.7, 0), (30, 22, "Q2  Q1", 1.7, 0)],
}  # fmt: skip


def outline(d, k, b, a, h, u, v, base):
    d.rectangle([(a - u) * k, (b.h - h - v) * k, (a + u) * k, (b.h - h + v) * k], outline=mix(base, SILK, 0.75))


def board(b):
    base, copper, k, dense = LOOK[b.name]
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name)
    pins = list(b.pins()) or [(rng.uniform(4, b.w - 4), rng.uniform(4, b.h - 4)) for _ in range(150)]
    if len(pins) < 60:
        pins += [(q[1], q[2]) for q in b.bits]
    tracks(d, rng, pins, b.w, b.h, k, base, copper, int(b.w * b.h / dense))
    for _ in range(int(b.w * b.h / 130)):
        x, y = rng.uniform(3, b.w - 3) * k, rng.uniform(4, b.h - 4) * k
        d.ellipse((x - 0.4 * k, y - 0.4 * k, x + 0.4 * k, y + 0.4 * k), fill=(140, 148, 138))
    r = 0.85
    for x, y in pins:
        q = (x * k, (b.h - y) * k)
        d.ellipse((q[0] - r * k, q[1] - r * k, q[0] + r * k, q[1] + r * k), fill=(168, 170, 160))
    n = 0
    for kind, x, y, turn, kw in b.bits:
        n += 1
        u, v = {
            "res": (5.4, 1.5),
            "diode": (4.6, 1.5),
            "yellowcap": (3.4, 1.7),
            "mica": (6.6, 2.6),
            "can_lying": (kw.get("ln", 0) / 2 + 1, kw.get("r", 0) + 0.4),
            "bigbrown": (kw.get("w", 0) / 2 + 1, 4.4),
        }.get(kind, (0, 0))
        if u:
            u, v = (v, u) if turn else (u, v)
            outline(d, k, b, x, y, u, v, base)
            if kind in ("res", "diode"):
                s = ("R", "CR")[kind == "diode"] + str(n)
                words(
                    im,
                    k,
                    b.h,
                    x + (0 if not turn else 2.6),
                    y + (2.5 if not turn else 0),
                    s,
                    1.25,
                    turn=90 if turn else 0,
                )
        if kind == "can":
            q = kw["d"] / 2 + 0.7
            d.ellipse([(x - q) * k, (b.h - y - q) * k, (x + q) * k, (b.h - y + q) * k], outline=SILK)
    for i, (a, h, n, wide, turn, *_) in enumerate(sorted(b.dips, key=lambda q: (-round(q[1] / 9), q[0]))):
        ln, w = n * 1.27 + 1.6, wide + 2.4
        u, v = (ln / 2, w / 2) if turn else (w / 2, ln / 2)
        outline(d, k, b, a, h, u, v, base)
        words(im, k, b.h, a, h - v - 1.4, f"U{i + 1}", 1.5)
    if b.name == "ctrl":
        q = b.mm(50, 0)[0]
        for y, s, mm in (
            (720, "SYMBOLICS, INC.", 3.9),
            (752, "CONSOLE CONTROLLER", 3.9),
            (784, "170600", 3.9),
            (880, "COPYRIGHT 1987", 3.4),
            (912, "MADE IN U.S.A.", 3.4),
        ):
            words(im, k, b.h, q - 6, b.mm(100, y)[1], s, mm)
        for x, y, s in ((613, 131, "PROCESSOR"), (885, 190, "AUDIO OUT"), (1140, 183, "SERIAL I/O"), (1228, 992, "SPEAKER"), (835, 1040, "SPEAKER"), (1370, 1058, "HEAD PHONE"), (133, 985, "MOUSE"), (183, 1038, "KYBD"), (1510, 1000, "MOUSE"),
                        (1458, 1052, "KYPAD"), (218, 746, "GND")):  # fmt: skip
            words(im, k, b.h, *b.mm(x, y), s, 2.3)
        words(im, k, b.h, *b.mm(703, 100), "VIDEO OUT", 2.1, turn=-90)
        for x, y in ((907, 769), (904, 1017), (1100, 1013), (556, 1003), (1335, 115), (1335, 145)):
            a, h = b.mm(x, y)
            d.ellipse([(a - 2.6) * k, (b.h - h - 2.6) * k, (a + 2.6) * k, (b.h - h + 2.6) * k], fill=(196, 200, 196))
        a, h = b.mm(1038, 893)
        d.ellipse([(a - 14.4) * k, (b.h - h - 14.4) * k, (a + 14.4) * k, (b.h - h + 14.4) * k], fill=(34, 104, 70))
        d.ellipse([(a - 13.8) * k, (b.h - h - 13.8) * k, (a + 13.8) * k, (b.h - h + 13.8) * k], fill=(168, 160, 112))
        pts = [b.mm(*p) for p in ((558, 232), (558, 655), (265, 655), (265, 826), (490, 826), (490, 660))]
        d.line([(x * k, (b.h - y) * k) for x, y in pts], fill=copper, width=round(1.4 * k))
    else:
        for x, y, s, mm, turn in SAY[b.name]:
            words(im, k, b.h, x, y, s, mm, turn=turn)
    if b.name == "neck":  # the hole for the tip of the tube
        x, y = 35.0, 44.0
        for r, c in ((9.4, (150, 152, 60)), (7.8, (196, 160, 60)), (6.0, (18, 18, 20))):
            d.ellipse([(x - r) * k, (b.h - y - r) * k, (x + r) * k, (b.h - y + r) * k], fill=c)
    return im


def chip(label, n, wide, kind):
    """Upper face of a chip, notch at the top of the picture."""
    if kind == "eprom":
        im = top("", n, wide, "chip").convert("RGB")
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, im.width, im.height), fill=(62, 48, 44))
        w, h = im.size
        d.pieslice((w * 0.43, -w * 0.07, w * 0.57, w * 0.07), 0, 180, fill=(24, 20, 20))
        d.rounded_rectangle(
            (w * 0.1, h * 0.14 if n < 40 else h * 0.2, w * 0.9, h * 0.8 if n < 40 else h * 0.6),
            12,
            fill=(226, 226, 220),
        )
        t = art.text(label, FONT, w * 0.2, (130, 130, 134), 1).rotate(-90, expand=True)
        im.paste(t, (round(w * 0.55 - t.width / 2), round(h * 0.45 - t.height / 2)), t)
        return im
    if kind == "violet":
        im = top("", n, wide, "chip").convert("RGB")
        w, h = im.size
        d = ImageDraw.Draw(im)
        d.rectangle((0, 0, w, h), fill=(84, 64, 96))
        d.rectangle((w * 0.3, 0, w * 0.36, h * 0.32), fill=(196, 160, 66))
        d.rectangle((w * 0.12, h * 0.3, w * 0.88, h * 0.68), fill=(204, 168, 70))
        d.polygon([(w * 0.42, h * 0.33), (w * 0.62, h * 0.36), (w * 0.42, h * 0.39)], fill=(70, 50, 40))
        return im
    if kind == "tin":
        im = top("", n, wide, "chip").convert("RGB")
        w, h = im.size
        ImageDraw.Draw(im).rectangle((0, 0, w, h), fill=(186, 184, 172))
        for i, s in enumerate(("HCI 9120", "SI5R6", "9.8304 MHZ")):
            t = art.text(s, FONT, w * 0.22, (60, 60, 62), 1).rotate(-90, expand=True)
            im.paste(t, (round(w * (0.75 - 0.27 * i) - t.width / 2), round(h * 0.5 - t.height / 2)), t)
        return im
    im = top(label, n, wide, "black" if kind == "black" else "chip")
    if kind == "brown":
        im = Image.blend(im, Image.new("RGB", im.size, (112, 84, 76)), 0.28)
    return im


def switches(k=12):
    """Eight small switches in a red case, printed ON; lies as its chip would, upright."""
    im = Image.new("RGB", (round(9.4 * k), round(22 * k)), (190, 32, 30))
    d = ImageDraw.Draw(im)
    for i in range(8):
        y = (2.4 + 2.45 * i) * k
        d.rectangle((3.0 * k, y - 0.6 * k, 5.6 * k, y + 0.6 * k), fill=(120, 16, 16))
        x = 4.3 if i % 3 else 3.0
        d.rectangle((x * k, y - 0.6 * k, (x + 1.3) * k, y + 0.6 * k), fill=(226, 224, 214))
        t = art.text(str(i + 1), FONT, 1.6 * k, (30, 20, 20), 1)
        im.paste(t, (round(1.2 * k), round(y - t.height / 2)), t)
    t = art.text("ON", FONT, 1.8 * k, (30, 20, 20), 1).rotate(-90, expand=True)
    im.paste(t, (round(7.0 * k), round(1.2 * k)), t)
    return im


def stickers(k=10):
    """Notices inside: test mark, voltage triangles, earth marks, the name on the inlet filter."""
    out = {}
    n = round(29 * k)
    im = Image.new("RGB", (n, n), PAINT["brassplate"])
    d = ImageDraw.Draw(im)
    d.ellipse((2, 2, n - 3, n - 3), fill=(222, 206, 40))
    for i, c in enumerate("BAUART GEPRUEFT "):
        a = 2 * math.pi * i / 16 + math.pi * 0.75
        t = art.text(c, FONT + ":bold", 3.6 * k, (24, 60, 110), 0).rotate(-math.degrees(a) - 90, expand=True)
        im.paste(
            t,
            (round(n / 2 + 11.4 * k * math.cos(a) - t.width / 2), round(n / 2 + 11.4 * k * math.sin(a) - t.height / 2)),
            t,
        )
    d.ellipse((n * 0.24, n * 0.24, n * 0.76, n * 0.76), outline=(24, 60, 110), width=6)
    d.rectangle((n * 0.36, n * 0.36, n * 0.64, n * 0.64), fill=(24, 60, 110))
    out["bauart"] = im
    im = Image.new("RGB", (40 * k, 36 * k), (178, 180, 178))
    d = ImageDraw.Draw(im)
    d.polygon([(20 * k, 0), (40 * k, 36 * k), (0, 36 * k)], fill=(222, 92, 26))
    d.polygon([(20 * k, 6 * k), (35 * k, 33 * k), (5 * k, 33 * k)], fill=(26, 26, 26))
    d.polygon([(20 * k, 11 * k), (31 * k, 31 * k), (9 * k, 31 * k)], fill=(222, 92, 26))
    d.polygon(
        [((20 + x) * k, y * k) for x, y in ((1.5, 14), (-3.2, 22), (0, 21.6), (-1.6, 29), (3, 20), (0.2, 20.4))],
        fill=(26, 26, 26),
    )
    out["volt"] = im
    im = Image.new("RGB", (12 * k, 12 * k), PAINT["brassplate"])
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 12 * k - 1, 12 * k - 1), fill=PAINT["earth"])
    ink = (14, 30, 22)
    d.rectangle((5.6 * k, 2 * k, 6.4 * k, 6 * k), fill=ink)
    for i, w in enumerate((3.8, 2.5, 1.2)):
        d.rectangle(((6 - w) * k, (6 + 1.5 * i) * k, (6 + w) * k, (6.7 + 1.5 * i) * k), fill=ink)
    out["earthmark"] = im
    im = Image.new("RGB", (30 * k, 14 * k), PAINT["yellowbox"])
    words(im, k, 14, 15, 7, "1\u00b5F X2", 3.2, (60, 48, 30))
    out["x2"] = im
    im = Image.new("RGB", (30 * k, 9 * k), (222, 196, 40))
    words(im, k, 9, 15, 4.5, "1050436A", 4.6, (40, 34, 24))
    out["tapemark"] = im
    im = Image.new("RGB", (42 * k, 42 * k), PAINT["speakerdark"])
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, 42 * k - 1, 42 * k - 1), fill=PAINT["speaker"])
    for r, m in ((0, 1), (5, 6), (10, 11), (15.5, 14)):
        for i in range(m):
            a = 2 * math.pi * i / m
            x, y = 21 + r * math.cos(a), 21 + r * math.sin(a)
            d.ellipse(((x - 1.5) * k, (y - 1.5) * k, (x + 1.5) * k, (y + 1.5) * k), fill=(40, 34, 28))
    out["cone"] = im
    im = Image.new("RGB", (50 * k, 30 * k), (214, 206, 180))
    for i, s in enumerate(("CAUTION", "ARCING GROUND", "CABLE ASSY")):
        words(im, k, 30, 25, 23 - 7 * i, s, 3.0, (110, 106, 100))
    out["tag"] = im
    return out


def open_art(a):
    boards = lay.boards()
    pics = {n: board(b) for n, b in boards.items()}
    pics |= stickers() | {"switches": switches(), "empty14": empty(14)}
    for s, n, wide, kind in {
        (d[5], d[2], d[3], d[6]) for b in boards.values() for d in b.dips if d[6] not in ("empty", "switch")
    }:
        pics[f"ic:{s}:{n}:{kind}"] = chip(s, n, wide, kind)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in PAINT.items()}
    w, h = 3400, 4600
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
    im.save(f"{a}/xlmon_inside.png")
    return {"xt": {"rects": rects, "patch": patch}}
