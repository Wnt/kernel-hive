"""Printed matter for the inside of the Xserve RAID: boards, chip tops, perforated tin. One opaque atlas, `raid_inside.png`, serves every
inner part. Everything is drawn from xserve_raid_layout.py; numbers of boards, bar codes and serial numbers are left out."""

import math
import random

from machines import xserve_raid_layout as lay
from machines.dc5800_labels import Image
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import COLOURS, PB, P, canvas, chip
from machines.ibm5160_open_art import mix, pack

BLUE, BLUE_L = (13, 28, 72), (30, 58, 122)
GILT, SILK = (150, 124, 62), (196, 166, 78)
GREEN, GREEN_L = (18, 74, 52), (44, 122, 88)
OLIVE, OLIVE_L = (30, 58, 46), (62, 96, 78)
RED, RED_L = (150, 26, 30), (196, 62, 54)
INK = (224, 226, 224)
C = COLOURS | {
    "beige": (206, 199, 178), "tinp": (190, 194, 194), "tind": (150, 154, 154), "bronze": (118, 92, 62), "silver": (186, 188, 186), "sock": (28, 29, 31), "plcc": (124, 86, 58), "plastic": (30, 31, 33), "clear": (206, 214, 214), "ribbon": (176, 178, 178),
    "blue": BLUE, "green": GREEN, "red": RED, "lid": (196, 200, 201), "nylon": (222, 220, 206), "pack": (206, 209, 209), "cable_r": (178, 30, 28), "cable_b": (26, 27, 28),
}  # fmt: skip
COOL_L = (158.0, 224.0)  # upper side of a cooling module
ROOF = (434.0, 185.0)


def legs(s, x, y, a, b, h):
    """Rows of pins round a flat pack."""
    if h > 5 or min(a, b) < 8:
        return
    for sx in (-1, 1):
        for i in range(int(b / 1.0) - 1):
            s.rect(x + sx * (a / 2 + 0.7), y - b / 2 + 1 + i, 1.5, 0.5, (190, 192, 188))
        for i in range(int(a / 1.0) - 1):
            s.rect(x - a / 2 + 1 + i, y + sx * (b / 2 + 0.7), 0.5, 1.5, (190, 192, 188))


def edge(s, ink):
    s.d.rectangle((1, 1, s.im.width - 2, s.im.height - 2), outline=ink, width=2)
    return s.im


def controller():
    s, rng = Sheet(lay.BOARD, 5.2, BLUE), random.Random("raid board")
    x0, y0, x1, y1 = lay.BOARD
    ways = (((28, 254), (41, 272), 22), ((3, 254), (12, 272), 22), ((-21, 254), (-19, 272), 20), ((-46, 254), (-50, 272), 20), ((40, 298), (10, 330), 30), ((-10, 298), (-24, 376), 30),
            ((32, 324), (34, 340), 24), ((-46, 300), (-40, 378), 20), ((3, 390), (20, 366), 18))  # fmt: skip
    s.tracks((x0 + 3, y0 + 3, x1 - 3, y1 - 3), 420, BLUE_L, rng, ways)
    s.vias((x0 + 2, y0 + 2, x1 - 2, y1 - 2), 1100, rng, GILT)
    big = [q[:4] for q in lay.CHIPS] + [
        lay.SOCKET,
        *lay.MEZZ,
        lay.HEADER,
        (28.5, 402, 16.6, 19),
        (lay.SFP_CAGE[0], 432, 16, 34),
        (19, 443, 32, 14),
        (-10, 444, 18, 12),
        (-34, 395.5, 33, 33),
    ]
    big += [(x, d, 12, 17) for x, d, _ in lay.REGULATORS]
    for x, d, a, b, h, _ in lay.CHIPS:
        legs(s, x, d, a, b, h)
        s.rect(x, d, a + 4, b + 4, None, SILK)
    s.parts(lay.small(lay.DENSE, big, "raid"), rng, 0.12, BLUE)
    s.text(-9, 239.6, "APPLE COMPUTER, INC. © 2003", 2.6, SILK)
    for x in (-61, 61):
        for y in (232, 443):
            s.ring(x, y, 3.4, (200, 184, 130))
            s.ring(x, y, 1.8, (20, 22, 26))
    return edge(s, mix(BLUE, BLUE_L, 0.5))


def under(box, bg, light, seed, k=2.0):
    """Solder side (ESTIMATE)."""
    s, rng = Sheet(box, k, mix(bg, (0, 0, 0), 0.12)), random.Random(seed)
    x0, y0, x1, y1 = box
    n = (x1 - x0) * (y1 - y0)
    s.tracks((x0 + 2, y0 + 2, x1 - 2, y1 - 2), int(n / 260), light, rng)
    s.vias((x0 + 1, y0 + 1, x1 - 1, y1 - 1), int(n / 100), rng, mix(light, INK, 0.4))
    return edge(s, mix(bg, light, 0.5))


def card():
    s, rng = Sheet(lay.CARD, 6.0, BLUE), random.Random("raid card")
    x0, y0, x1, y1 = lay.CARD
    s.tracks(
        (x0 + 2, y0 + 2, x1 - 2, y1 - 2),
        130,
        BLUE_L,
        rng,
        (((-20, 346), (6, 356), 14), ((-6, 330), (6, 318), 16), ((-36, 330), (-44, 318), 10)),
    )
    s.vias((x0 + 2, y0 + 2, x1 - 2, y1 - 2), 300, rng, GILT)
    x, d, a, b, h, _ = lay.CARD_CHIPS[0]
    s.rect(x, d, a + 3, b + 3, (28, 92, 62))
    for x, d in ((-3.4, 356.6), (3.0, 356.6), (-3.4, 361.0), (3.0, 361.0)):  # empty places of two connectors
        for i in range(22):
            s.rect(x - 11 + i * 1.0, d, 0.5, 2.0, (190, 192, 188))
    for d in (396.5, 402.5):
        for i in range(14):
            s.rect(-11 + i * 0.9, d, 0.45, 2.0, (190, 192, 188))
    s.text(-30, 301, "APPLE COMPUTER, INC. © 2002", 2.0, SILK)
    for x, d, a, b, h, _ in lay.CARD_CHIPS:
        legs(s, x, d, a, b, h)
    s.parts(
        lay.small(
            lay.CARD_DENSE,
            [*(q[:4] for q in lay.CARD_CHIPS), (*lay.CARD_COIL, 7, 7), *((x, d, 7, 7) for x, d in lay.POSTS)],
            "card",
        ),
        rng,
        0.15,
        BLUE,
    )
    for x, y in ((-63, 334), (-63, 403), (15, 298.5), (15, 403)):
        for _ in (0,):
            s.ring(x, y, 3.0, (200, 184, 130))
            s.ring(x, y, 1.6, (20, 22, 26))
    return edge(s, mix(BLUE, BLUE_L, 0.5))


def memory(back=False):
    """144-pin SO-DIMM with eight chips on each side."""
    s = Sheet(lay.MEMORY, 7.0, GREEN)
    s.tracks((-32, 5, 32, 30), 50, GREEN_L, random.Random("dimm" + str(back)))
    for i in range(72):
        if i != 14:
            s.rect(-32.4 + 0.9 * i, 1.4, 0.6, 2.6, (214, 178, 92))
    for x in (-25, -8.3, 8.3, 25):
        for i in range(12):
            for y in (5.9, 16.6, 17.9, 28.8):
                s.rect(x - 4.4 + 0.8 * i, y, 0.4, 1.0, (190, 192, 188))
    return edge(s, GREEN_L)


def midplane(front):
    s, rng = Sheet(lay.MID_BOX, 3.6, GREEN), random.Random(f"mid{front}")
    s.tracks(
        (-212, 6, 212, 125),
        460,
        GREEN_L,
        rng,
        (((-150, 60), (-60, 100), 30), ((150, 60), (60, 100), 30), ((-100, 40), (0, 20), 24), ((100, 40), (0, 20), 24)),
    )
    s.vias((-212, 6, 212, 125), 900, rng, (150, 176, 150))
    areas = ((-205, 100, 205, 124, 1.6), (-84, 30, 84, 100, 1.2), (-200, 30, -90, 96, 0.8), (90, 30, 200, 96, 0.8))
    s.parts(lay.small(areas, [(0, 114, 110, 20), (0, 15, 110, 20)], str(front)), rng, 0.1, GREEN)
    for x in (-208, -90, 0, 90, 208):
        for y in (9, 121):
            s.ring(x, y, 3.2, (200, 184, 130))
            s.ring(x, y, 1.8, (20, 22, 26))
    return edge(s, GREEN_L)


def strip(box, bg, light, seed, k=8.0, big=()):
    s, rng = Sheet(box, k, bg), random.Random(seed)
    x0, y0, x1, y1 = box
    n = (x1 - x0) * (y1 - y0)
    s.tracks((x0 + 1, y0 + 1, x1 - 1, y1 - 1), int(n / 28), light, rng)
    s.vias((x0 + 1, y0 + 1, x1 - 1, y1 - 1), int(n / 16), rng, mix(light, INK, 0.4))
    s.parts(lay.small(((x0 + 2, y0 + 1.6, x1 - 2, y1 - 1.6, 5),), big, seed), rng, 0.1, bg)
    return edge(s, light)


def holes(w, h, k, spots, r, bg, hole=(16, 17, 18)):
    im, d = canvas(w, h, k, bg)
    for x, y in spots:
        d.ellipse(((x - r) * k, (y - r) * k + 1, (x + r) * k, (y + r) * k + 2), fill=mix(bg, (255, 255, 255), 0.5))
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=hole)
    return im


def field(x0, y0, x1, y1, step):
    """Staggered rows of holes."""
    out = []
    for j in range(int((y1 - y0) / (step * 0.866))):
        for i in range(int((x1 - x0) / step)):
            out.append((x0 + step * (i + 0.5 * (j % 2)), y0 + j * step * 0.866))
    return out


def roof():
    """Perforated tin over the drives; its picture runs from the front edge down."""
    w, h = ROOF
    spots = [(x, y) for x, y in field(12, 26, w - 8, 94, 6.4) if not 206 < x < 228 and not 36 < y < 44]
    im = holes(w, h, 4, spots, 1.7, C["tinp"])
    from machines.dc5800_labels import ImageDraw

    d = ImageDraw.Draw(im)
    for y in (12, 176):
        d.line((0, y * 4, w * 4, y * 4), fill=C["tind"], width=3)
        d.line((0, y * 4 + 4, w * 4, y * 4 + 4), fill=(222, 225, 225), width=3)
    for x in range(20, 430, 43):
        for y in (6, 128):
            d.ellipse((x * 4 - 7, y * 4 - 7, x * 4 + 7, y * 4 + 7), fill=(120, 123, 123))
    # rubber lined hole where the ribbon cable goes through
    d.rounded_rectangle((217 * 4 - 46, 145 * 4 - 22, 217 * 4 + 46, 145 * 4 + 22), 22, fill=(24, 25, 26))
    d.rounded_rectangle((217 * 4 - 36, 145 * 4 - 12, 217 * 4 + 36, 145 * 4 + 12), 12, fill=(8, 8, 9))
    return im


def shelf():
    """Perforated tin over the cooling modules, seen when the upper controller is out."""
    return holes(172, 222, 3, field(8, 10, 166, 214, 7.4), 2.2, C["tinp"])


def hm():
    """Face of a hard-metric connector: 2 mm grid."""
    im, d = canvas(48, 12, 8, C["beige"])
    for i in range(23):
        for j in range(5):
            x, y = (2 + 2 * i) * 8, (2 + 2 * j) * 8
            d.rectangle((x - 5, y - 5, x + 5, y + 5), fill=(92, 86, 72))
    return im


def psu_top():
    """Plain rating label without numbers that no source shows."""
    im, d = canvas(70, 90, 5, (232, 232, 228))
    ink = (44, 44, 48)
    d.rectangle((6, 6, 343, 443), outline=ink, width=2)
    d.rectangle((16, 16, 333, 60), fill=ink)
    for y in range(80, 420, 22):
        d.line((22, y, 326 - (y * 7 % 90), y), fill=(150, 150, 152), width=6)
    return im


def ribbon():
    im, d = canvas(16, 60, 7, C["ribbon"])
    for i in range(12):
        d.line(((i + 1) * 112 / 13, 0, (i + 1) * 112 / 13, 420), fill=(134, 137, 138), width=2)
    d.rectangle((0, 0, 9, 420), fill=C["cable_r"])
    return im.rotate(90, expand=True)


def artwork(a):
    top = holes(*COOL_L, 4, field(10, 14, 152, 206, 7.4), 2.3, C["tinp"])
    lid = holes(156.0, 222.0, 3, [(66 + 5 * i, 130 + 5 * j) for i in range(6) for j in range(6)], 1.3, C["lid"])
    pics = {
        "ctl": controller(), "ctl_b": under(lay.BOARD, BLUE, BLUE_L, "ctl_b"), "card": card(), "card_b": under(lay.CARD, BLUE, BLUE_L, "card_b", 3), "dimm": memory(), "dimm_b": memory(True),
        "mid": midplane(False), "mid_b": midplane(True), "left": strip(lay.LEFT, OLIVE, OLIVE_L, "left"), "left_b": under(lay.LEFT, GREEN, GREEN_L, "left_b", 4), "right": strip(lay.RIGHT, OLIVE, OLIVE_L, "right"),
        "right_b": under(lay.RIGHT, GREEN, GREEN_L, "right_b", 4), "centre": strip(lay.CENTRE, OLIVE, OLIVE_L, "centre"), "centre_b": under(lay.CENTRE, GREEN, GREEN_L, "centre_b", 4), "rear": strip((0, 0, 32, 21), RED, RED_L, "rear", 9),
        "rear_b": under((0, 0, 32, 21), RED, RED_L, "rear_b", 5), "cooltop": top, "ctllid": lid, "roof": roof(), "psutop": psu_top(), "ribbon": ribbon(),
        "ata": chip(19.2, 19.2, ((0.5, 0.42, "HighPoint", 2.6, PB), (0.5, 0.56, "HPT370A", 2.3, P))).rotate(180), "sata": chip(10.5, 6.4, ((0.5, 0.32, "ACCUSYS", 1.5, PB), (0.5, 0.62, "ACS90881", 1.2, P))), "timer": chip(37, 18, ((0.42, 0.24, "DALLAS", 3.2, PB), (0.5, 0.5, "Timekeeping RAM", 2.6, P))).rotate(270, expand=True),
        "cpld": chip(13, 13, ((0.4, 0.5, "Lattice", 2.8, PB),)).rotate(90), "cpld2": chip(9.6, 9.6, ((0.4, 0.5, "Lattice", 2.0, PB),)).rotate(90), "hm": hm(), "flash": chip(14, 11.6, ((0.5, 0.45, "SST", 3.0, PB),)).rotate(90, expand=True), "magnet": chip(9.4, 9, ()), "fc": chip(27, 27, ((0.5, 0.42, "QLogic", 5.0, PB),)), "sdram": chip(20, 11, ()), "sdram2": chip(20.3, 10.5, ((0.5, 0.5, "48LC2M32B2", 1.7, P),)).rotate(90, expand=True), "bus": chip(11.6, 7.4, ((0.5, 0.5, "CBT16244", 1.5, P),)).rotate(90, expand=True),
        "cpu": chip(21, 21, ((0.5, 0.4, "MPC855T", 2.6, P),)).rotate(90), "shelf": shelf(), "phy": chip(9, 9, ((0.5, 0.45, "BROADCOM", 1.2, PB),)).rotate(270), "sams": chip(10, 18, ()),
    }  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in C.items()}
    w = 3072
    at, used = pack(pics, w, 6000)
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
    im.resize((2560, round(h * 2560 / w)), Image.LANCZOS).save(f"{a}/raid_inside.png")
    print("[hq] raid_inside", w, h)
    return {"rects": rects, "patch": patch}
