"""Printed matter for the inside of the p5 550Q in one opaque atlas, `p5_inside.png`: the boards, drawn from p5550q_layout.py, the plain
colours, and the labels and small faces of p5550q_inprint.py."""

import math
import random

from bits import PATCHES

from machines import es40_inart as ei
from machines import p5550q_art as shell
from machines import p5550q_inprint as pr
from machines import p5550q_layout as lay
from machines.ibm5160_open_art import mix, pack, words

try:
    from PIL import Image, ImageDraw, ImageFilter
except ImportError:
    Image = ImageDraw = ImageFilter = None

COLOURS = {
    **PATCHES, "tant": (206, 160, 60), "redcap": (222, 66, 34), "ceramic": (176, 158, 130), "tin": (206, 206, 200), "ivory": (222, 212, 180),
    "zinc": pr.ZINC, "wall": (138, 142, 145), "zincdark": (112, 116, 119), "alu": (186, 189, 192), "aludark": (124, 127, 129), "pcbg": (22, 78, 52), "blade": (30, 30, 33),
    "pci": (226, 224, 206), "label": pr.LABEL, "drivemetal": (164, 167, 168), "disklid": (172, 173, 170), "bgabody": (150, 146, 134), "lid": (172, 156, 136), "die": (62, 56, 42),
    "copper": (176, 88, 48), "copperlit": (206, 122, 76), "terra": (190, 70, 40), "ibmblue": (74, 104, 190), "bluedark": (48, 70, 140), "vgablue": (40, 74, 170),
    "steel": pr.STEEL, "greenlamp": (44, 92, 60), "amberlamp": (150, 112, 40), "void": (8, 8, 9), "fanblack": (25, 25, 27), "plug": (50, 51, 55), "contact": (150, 104, 56),
    "clear": (188, 200, 190), "led": (150, 214, 60), "milk": (178, 184, 180), "milkedge": (204, 210, 206), "violet": (92, 74, 158), "canside": (186, 188, 190),
    "edgeyellow": (196, 184, 110), "wirered": (170, 40, 34), "wireyellow": (210, 176, 50),
}  # fmt: skip
LOOK = {  # mask, copper under it, pixels to the millimetre
    "p5sys": ((16, 92, 52), (46, 128, 76), 4.4),
    "p5cpu": ((16, 88, 62), (46, 124, 88), 5.0),
    "p5vrm": ((16, 78, 48), (44, 112, 70), 5.0),
    "p5gfx": ((16, 84, 62), (50, 122, 92), 6.0),
    "p5back": ((18, 82, 56), (48, 118, 82), 4.4),
    "p5pan": ((22, 54, 38), (56, 92, 66), 5.0),
}
BARE_COPPER = (204, 122, 72)
MILK = (168, 176, 184)


def rgb(h):
    return tuple(int(h[i : i + 2], 16) for i in (1, 3, 5))


def bare(b, back, k):
    """Mask over copper: planes, bundles of tracks and vias."""
    base, copper, _ = LOOK[b.name]
    w, h = round(b.w * k), round(b.h * k)
    im = Image.new("RGB", (w, h), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name + str(back))
    for _ in range(int(b.w * b.h / 2600) + 3):
        x, y, u, v = rng.uniform(0, b.w), rng.uniform(0, b.h), rng.uniform(14, 60), rng.uniform(8, 34)
        d.rectangle((x * k, y * k, (x + u) * k, (y + v) * k), fill=mix(base, copper, rng.uniform(0.04, 0.2)))
    ends = [(q[1], q[2]) for q in b.parts if q[0] not in ("cap", "red")]
    for _ in range(int(b.w * b.h / 260)):
        x, y = rng.choice(ends)
        x += rng.uniform(-12, 12)
        dx, dy = rng.uniform(-70, 70), rng.uniform(-40, 40)
        c = min(abs(dx), abs(dy))
        sx, sy = math.copysign(1, dx), math.copysign(1, dy)
        tint = mix(base, copper, rng.uniform(0.25, 0.75))
        for i in range(rng.choice((2, 4, 6, 9))):
            o = i * 0.85
            pts = [(x, y + o), (x + dx - sx * c, y + o), (x + dx, y + o + sy * c), (x + dx, y + dy + sy * 6)]
            d.line([(u * k, (b.h - v) * k) for u, v in pts], fill=tint, width=max(1, round(0.25 * k)))
    for _ in range(int(b.w * b.h / 34)):
        x, y, r = rng.uniform(2, b.w - 2) * k, rng.uniform(2, b.h - 2) * k, 0.32 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=rng.choice(((170, 166, 132), (112, 150, 114), (84, 124, 88))))
    return im, d


def outline(d, k, h, q, ink=(206, 216, 206)):
    """White line around a part, open at two corners, as such boards are printed."""
    kind, a, c, w, dd, *_ = q
    if kind in ("cap", "red"):
        return
    s = 2.0 if kind in ("qfp", "tssop", "so8") else 1.2
    x0, x1, y0, y1 = (a - w / 2 - s) * k, (a + w / 2 + s) * k, (h - c - dd / 2 - s) * k, (h - c + dd / 2 + s) * k
    t = max(1, round(0.22 * k))
    m = min(x1 - x0, y1 - y0) * 0.3
    for x, u in ((x0, 1), (x1, -1)):
        for y, v in ((y0, 1), (y1, -1)):
            d.line((x, y, x + u * m, y), fill=ink, width=t)
            d.line((x, y, x, y + v * m), fill=ink, width=t)


def dust(b, d, k, n):
    """Tiny parts sown beside the larger ones; too small to be more than a print."""
    rng = random.Random(b.name + "dust")
    near = [q for q in b.parts if q[0] in ("qfp", "tssop", "so8", "plug", "coil", "tant")]
    for _ in range(n):
        q = rng.choice(near)
        a, c = q[1] + rng.uniform(-22, 22), q[2] + rng.uniform(-14, 14)
        if any(abs(a - p[1]) < p[3] / 2 + 1.6 and abs(c - p[2]) < p[4] / 2 + 1.6 for p in b.parts):
            continue
        if not (3 < a < b.w - 6 and 3 < c < b.h - 3):
            continue
        turn = rng.random() < 0.5
        w, h = (1.0, 2.0) if turn else (2.0, 1.0)
        ei.low(d, k, b.h, ("res", a, c, w, h, turn))


def tails(d, k, b, a, h, ln, rows):
    """Soldered pins of a connector on the back of a board."""
    for i in range(int(ln / 1.9)):
        for j in range(rows):
            x, y, r = (a - ln / 2 + 1.9 * i) * k, (b.h - h - (j - (rows - 1) / 2) * 2.2) * k, 0.6 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(192, 196, 188))


def fingers(d, k, b, spans, high=6.6, pitch=1.27):
    for a0, a1 in spans:
        for i in range(int((a1 - a0) / pitch)):
            x = a0 + 0.3 + pitch * i
            d.rectangle((x * k, (b.h - high) * k, (x + pitch * 0.66) * k, (b.h - 0.3) * k), fill=(214, 176, 84))


def shields(im, b, k):
    """What shows of the board through its milky insulating sheets: pale, blurred, with the dark fields of flat parts."""
    rng = random.Random("shield")
    under = im.copy()
    d = ImageDraw.Draw(under)
    for _ in range(900):
        x, y = rng.uniform(4, b.w - 10), rng.uniform(4, b.h - 6)
        u, v = rng.choice(((3, 2), (6, 4), (12, 7), (4, 9), (7, 7)))
        d.rectangle((x * k, y * k, (x + u) * k, (y + v) * k), fill=rng.choice(((30, 28, 44), (52, 46, 74), (150, 160, 158), (30, 70, 56))))  # fmt: skip
    under = Image.blend(under, Image.new("RGB", im.size, (62, 78, 92)), 0.45)
    under = under.filter(ImageFilter.GaussianBlur(1.1 * k))
    pale = Image.blend(under, Image.new("RGB", im.size, MILK), 0.76)
    mask = Image.new("L", im.size, 0)
    m = ImageDraw.Draw(mask)
    for pts in lay.SHIELDS:
        m.polygon([(x * k, (b.h - y) * k) for x, y in pts], fill=255)
    im.paste(pale, (0, 0), mask)
    d = ImageDraw.Draw(im)
    for a, h, w, t in ((239, 351.5, 49, 8), (198, 362, 16, 8), (168, 17, 7, 9), (168, 44, 7, 9), (168, 73, 7, 9), (168, 97, 7, 9)):  # openings in the sheet  # fmt: skip
        d.rectangle(((a - w / 2) * k, (b.h - h - t / 2) * k, (a + w / 2) * k, (b.h - h + t / 2) * k), fill=(20, 96, 56))
        for i in range(int(w / 2.6)):
            for j in range(max(1, int(t / 3))):
                x, y, r = (a - w / 2 + 1.6 + 2.6 * i) * k, (b.h - h - t / 2 + 1.8 + 3 * j) * k, 0.6 * k
                d.ellipse((x - r, y - r, x + r, y + r), fill=(196, 200, 186))
    d.rectangle(
        (123 * k, (b.h - 384) * k, 193 * k, (b.h - 359) * k), fill=(240, 240, 238)
    )  # its label, without the numbers
    pr.bars(d, k, 128, 166, b.h - 379, b.h - 375, "l1")
    pr.bars(d, k, 128, 188, b.h - 371, b.h - 367, "l2")


def pads_of_screws(d, b, k):
    for a, h in lay.PADS:
        x, y = a * k, (b.h - h) * k
        d.rectangle((x - 7.4 * k, y - 7 * k, x + 7.4 * k, y + 7 * k), fill=BARE_COPPER)
        d.ellipse((x - 2.5 * k, y - 2.5 * k, x + 2.5 * k, y + 2.5 * k), fill=(16, 18, 17))


def board(b, back=False):
    k = LOOK[b.name][2] * (0.5 if back else 1.0)
    im, d = bare(b, back, k)
    if not back:
        dust(b, d, k, {"p5sys": 900, "p5cpu": 260, "p5gfx": 170}.get(b.name, 60))
        for q in b.parts:
            if q[0] == "coil":
                q = ("plug", *q[1:])
            ei.pads(d, k, b.h, q)
            outline(d, k, b.h, q)
        for q in b.prints:
            ei.low(d, k, b.h, q)
    if b.name == "p5sys":
        if back:
            for y in lay.SLOT_ROWS:
                tails(d, k, b, *b.mm(lay.SLOT[0], y), lay.SLOT[1] - 6, 3)
            for y in lay.REGULATORS:
                tails(d, k, b, *b.mm(315, y), 126, 5)
            for y in lay.CARD_BOXES:
                tails(d, k, b, *b.mm(615, y), 142, 4)
            for y in lay.SUPPLY_PLUGS:
                tails(d, k, b, *b.mm(592, y), 84, 4)
        else:
            shields(im, b, k)
            pads_of_screws(d, b, k)
            for x, y, s in ((530, 458, "C12"), (530, 622, "C11"), (815, 545, "C9"), (815, 706, "C8"), (887, 545, "A4"), (791, 938, "A1"), (896, 938, "A2")):  # fmt: skip
                words(im, k, b.h, *b.mm(x, y), s, 3.4, ei.SILK)
    elif b.name == "p5gfx":
        fingers(d, k, b, ((33, 46.6), (49.6, 102.6), (105.6, 116.6)))
        if not back:
            words(im, k, b.h, 22, 60, "matrox", 3.4, ei.SILK, 90)
            for i in range(5):  # rows of bare holes beside the DVI socket
                for j in range(5):
                    x, y, r = (40 + 3.2 * i) * k, (b.h - 78 - 3.2 * j) * k, 0.9 * k
                    d.ellipse((x - r, y - r, x + r, y + r), outline=(206, 214, 204), width=round(0.4 * k))
        else:
            for x in (34, 92):
                d.rectangle((x * k, 24 * k, (x + 40) * k, 40 * k), fill=(238, 238, 234))
                pr.bars(d, k, x + 3, x + 36, 28, 34, f"g{x}")
    elif b.name == "p5vrm":
        fingers(d, k, b, ((8, 128), (129, 134), (136, 141)), 7.0, 2.2)
    elif b.name == "p5cpu" and not back:
        d.rectangle((14 * k, 0, 160 * k, 3.4 * k), fill=BARE_COPPER)
        d.rectangle((0, 0, 11 * k, 11 * k), fill=BARE_COPPER)
    for a, h, r in b.holes:
        for q, f in ((r + 1.4, BARE_COPPER if b.name == "p5cpu" else (156, 152, 120)), (r, (14, 16, 15))):
            d.ellipse(((a - q) * k, (b.h - h - q) * k, (a + q) * k, (b.h - h + q) * k), fill=f)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def dimm(w=133.35, h=30.0, k=6):
    """DDR2 module: nine memories and the two register chips."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (22, 100, 66))
    d = ImageDraw.Draw(im)
    for i in range(9):
        x = 9.0 + 12.6 * i + (4 if i > 4 else 0)
        d.rectangle(((x - 5.6) * k, 5 * k, (x + 5.6) * k, 18 * k), fill=(34, 34, 37), outline=(60, 60, 62))
        for y in range(8):
            for s in (-6.2, 5.6):
                d.rectangle(
                    ((x + s) * k, (5.6 + 1.5 * y) * k, (x + s + 0.6) * k, (6.2 + 1.5 * y) * k), fill=(196, 198, 192)
                )
        for q in (-4, -1.4, 1.2, 3.8):
            d.rectangle(((x + q) * k, 20.4 * k, (x + q + 1.0) * k, 22.4 * k), fill=(176, 158, 130))
            d.rectangle(((x + q) * k, 23.6 * k, (x + q + 1.0) * k, 24.6 * k), fill=(38, 38, 40))
    d.rectangle((42 * k, 1.0 * k, 92 * k, 4.4 * k), fill=(232, 232, 226))
    pr.bars(d, k, 44, 74, 1.8, 3.6, "dimm")
    fingers(d, k, type("B", (), {"h": h}), ((5, 69), (73, 128)), 3.2, 1.02)
    return im


def media(k=5):
    """Board behind the media drives; only its sockets are drawn by IBM, the rest is left as plain tracks."""
    b = lay.Board("p5back", 86.0, 152.0, 1.0)
    b.put("so8", [(28, 60), (60, 100), (20, 120)], 5, 4, 1.6)
    im, _ = bare(b, False, k)
    return im


def artwork(a):
    pics = {}
    for n, b in lay.boards().items():
        pics[n], pics[n + "_b"] = board(b), board(b, True)
    chip = ei.chip
    pics |= {
        "bga": chip(31, 31, (150, 146, 134), 7, edge=0.6), "qfp": chip(10, 10, (40, 40, 43)), "tssop": chip(12.6, 6.2, (46, 46, 48)), "so": chip(8.8, 4.2, (50, 48, 48)),
        "cap": ei.cap((178, 160, 130), (212, 212, 206)), "red": ei.cap((224, 68, 36), (208, 206, 200)), "tant": ei.cap((212, 164, 60), (204, 204, 198)), "srom": chip(8.4, 8.4, (60, 60, 62), dot=False),
        "sock": ei.slot(130, 6.4, (30, 31, 34), (6, 6, 8), (0.42, 0.86), pin=(120, 104, 62)), "dimm": dimm(), "media": media(),
        "psulabel": pr.supply_label(), "cardlabel": pr.card_label(), "perf": pr.perforated(), "divider": pr.divider(), "fan": ei.fan_label(), "disktop": pr.disk_top(), "service": pr.service(),
        "tapelabel": pr.drive_label(80, 103, "tape", 6), "dvdlabel": pr.drive_label(68, 61, "dvd", 6), "vrmlabel": pr.vrm_label(), "cantop": pr.can_top(), "violettop": pr.violet_top(), "canviolet": pr.violet_top(False),
        "sleeve": pr.sleeve(), "pinfield": pr.pin_field(), "pinholes": pr.pin_holes(), "contacts": pr.contacts(), "ribbon": pr.flat_cable(),
        "white1": pr.vrm_label(6), "dark1": Image.new("RGB", (14, 14), (12, 12, 13)),
    }  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    pics |= {"c:p_" + n: Image.new("RGB", (14, 14), rgb(c)) for n, c in shell.PAINT.items()}
    w = 3400
    at, used = pack(pics, w, 7000)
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
    im.save(f"{a}/p5_inside.png")
    print("[hq] p5_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
