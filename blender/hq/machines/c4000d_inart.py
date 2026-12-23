"""Printed matter for the inside of the home-built PC in the Corsair 4000D: one opaque atlas, `c4_inside.png`, for every inner part.
The boards are drawn from c4000d_layout.py. Serial numbers, bar codes and dates are left out. Sources: c4000d.sources.md, "Inside".
"""

import math
import random

from machines import c4000d_board as shut
from machines import c4000d_layout as lay
from machines.c4000d_prints import (
    COLOURS,
    PB,
    PCB,
    SILK,
    Image,
    canvas,
    caps,
    dimm,
    fan_back,
    gpu_back,
    gpu_board,
    gpu_end,
    gpu_face,
    hub,
    ic,
    lands,
    lid,
    mix,
    module_face,
    plug,
    psu_label,
    psu_sockets,
    put,
    rog,
    sail_on,
    slot,
    spreader,
    type_label,
    word,
)
from machines.ibm5160_open_art import pack

K = 4.4  # pixels a mm on the motherboard


class Board:
    """Picture in the motherboard's frame."""

    def __init__(self, bg):
        self.im, self.d = canvas(lay.W, lay.H, K, bg)

    def rect(self, a, v, w, h, **kw):
        self.d.rectangle([q * K for q in (a - w / 2, v - h / 2, a + w / 2, v + h / 2)], **kw)

    def ring(self, a, v, r, **kw):
        self.d.ellipse([q * K for q in (a - r, v - r, a + r, v + r)], **kw)

    def poly(self, pts, fill, edge=None, w=2):
        p = [(a * K, v * K) for a, v in pts]
        self.d.polygon(p, fill=fill)
        if edge:
            self.d.line([*p, p[0]], fill=edge, width=w)

    def line(self, pts, ink, w=2):
        self.d.line([(a * K, v * K) for a, v in pts], fill=ink, width=w, joint="curve")

    def text(self, a, v, t, mm, ink=SILK, turn=0, spec=PB):
        put(self.im, a * K, v * K, t, mm * K * 1.3, ink, spec, turn)

    def paste(self, a, v, pic):
        self.im.paste(pic, (round(a * K - pic.width / 2), round(v * K - pic.height / 2)), pic)


def tracks(b, seed):
    """Bundles of traces in black on black; their courses are invented."""
    rng = random.Random(seed)
    for _ in range(620):
        a, v, n = rng.uniform(2, 242), rng.uniform(2, 303), rng.choice((1, 2, 4, 8))
        da, dv, q = rng.uniform(-30, 30), rng.uniform(-24, 24), rng.random()
        c = min(abs(da), abs(dv))
        ink = mix(PCB, (62, 65, 70), rng.uniform(0.25, 0.8))
        for i in range(n):
            o = i * 0.62
            a1 = a + math.copysign((abs(da) - c) * q, da)
            b.line([(a, v + o), (a1, v + o), (a1 + math.copysign(c, da), v + o + math.copysign(c, dv)), (a + da, v + o + math.copysign(c, dv))], ink, 1)  # fmt: skip
    for _ in range(2300):
        b.ring(rng.uniform(1, 243), rng.uniform(1, 304), 0.26, fill=(70, 72, 74))


def through():
    """Pins that go through the board: a, v, radius."""
    out = []
    for v in lay.X16:
        out += [(43 + 1.0 * i, v + q, 0.32) for i in range(89) for q in (-3, -1.4, 1.4, 3)]
    for v in lay.X1:
        out += [(43 + 1.0 * i, v + q, 0.32) for i in range(25) for q in (-3, -1.4, 1.4, 3)]
    for a, _ in lay.DIMMS:
        out += [(a + q, 30 + 1.0 * i, 0.3) for i in range(130) for q in (-2.2, 0, 2.2)]
    for _, a, v, n, m, p in lay.HEADERS:
        out += [(a + (i - (n - 1) / 2) * p, v + (j - (m - 1) / 2) * p, 0.6) for i in range(n) for j in range(m)]
    out += [(231 + 5.6 * q, 90 + 4.2 * i, 0.85) for i in range(12) for q in (0, 1)]
    out += [(228 + 2 * q, 154 + 2 * i, 0.4) for i in range(10) for q in (0, 1)]
    out += [(235 + 2 * q, v - 7 + 1.27 * i, 0.4) for v in lay.SATA for i in range(12) for q in (0, 1)]
    out += [(a + q, v, 0.6) for a, v in lay.CANS for q in (-1.5, 1.5)]
    out += [(6 + 3 * q, v + 2.2 * i, 0.5) for v in (32, 48, 64, 84, 100, 128) for i in range(6) for q in range(4)]
    return out


def small(b, seed, areas, names=True):
    rng = random.Random(seed)
    for a0, v0, a1, v1, n in areas:
        for _ in range(n):
            a, v = rng.uniform(a0, a1), rng.uniform(v0, v1)
            w, h = rng.choice(((1.7, 0.9), (0.9, 1.7), (2.2, 1.2), (1.1, 0.6)))
            b.rect(a, v, w + 0.5, h + 0.5, outline=mix(PCB, SILK, 0.35), width=1)
            b.rect(a, v, w, h, fill=(170, 170, 166))
            b.rect(a, v, w * (0.55 if w > h else 1), h * (1 if w > h else 0.55), fill=COLOURS[rng.choice(("tan", "chip", "chip", "taupe"))])  # fmt: skip
            if rng.random() < 0.12 and names:
                b.text(a, v - 1.6, rng.choice("CRQLU") + str(rng.randint(10, 999)), 0.8, mix(PCB, SILK, 0.8))


def holes(b, plated=True):
    for a, v in lay.HOLES:
        b.ring(a, v, 5.0, fill=(16, 17, 18), outline=SILK, width=2)
        for i in range(8):
            t = math.tau * i / 8
            b.ring(a + 3.4 * math.cos(t), v + 3.4 * math.sin(t), 0.75, fill=(206, 208, 204))
        b.ring(a, v, 2.0, fill=(8, 8, 9))


def front():
    b = Board(PCB)
    tracks(b, "m6f")
    small(b, "front", [(2, 4, 24, 24, 26), (30, 12, 70, 26, 70), (72, 40, 78, 140, 30), (92, 54, 100, 142, 24), (118, 30, 170, 56, 90), (150, 62, 176, 142, 50), (100, 136, 172, 143, 26), (28, 146, 78, 169, 34),
                         (22, 172, 40, 192, 22), (22, 216, 40, 231, 16), (22, 238, 40, 252, 16), (22, 259, 40, 272, 16), (70, 217, 78, 230, 8), (66, 259, 80, 270, 10), (20, 278, 170, 303, 190), (172, 287, 243, 304, 120),
                         (228, 256, 243, 286, 34), (216, 6, 243, 50, 24), (222, 148, 242, 176, 20), (3, 268, 14, 290, 14)])  # fmt: skip
    ca, cv = lay.CPU  # white guide lines round the processor, from the photo
    b.line([(82, 54), (92, 54), (100, 60), (100, 134), (108, 139), (124, 139)], SILK)
    b.line(
        [(152, 57), (174, 57), (181, 66), (165, 86), (165, 116), (170, 120), (173, 132), (166, 138), (150, 138)], SILK
    )
    b.line([(82, 54), (82, 66), (96, 78), (96, 128), (103, 138)], SILK)
    for a in (88.5, 163.6):
        for v in (58.6, 133.6):
            b.ring(a, v, 3.4, fill=(16, 17, 18))
            b.ring(a, v, 2.0, fill=(6, 6, 7))
    b.rect(ca, cv, 48, 78, fill=(20, 21, 22), outline=mix(PCB, SILK, 0.6), width=2)
    for a, v, r in through():
        b.ring(a, v, r + 0.35, fill=(176, 178, 172))
    holes(b)
    for a, v, w, h, t, turn in lay.CHIPS:
        if w:
            b.rect(a, v, w + 1.6, h + 1.6, outline=SILK, width=1)
    for a, v, t, mm, turn in ((26, 12.2, "OPT_FAN2", 1.3, 0), (47, 14.2, "EATX12V_2", 1.3, 0), (66.6, 14.2, "EATX12V_1", 1.3, 0), (165, 23.6, "CPU_FAN", 1.3, 0), (165, 40.2, "CPU_OPT", 1.3, 0), (166, 5.2, "MemOK!", 1.4, 0),
                              (173.5, 60, "CE", 4.0, 0), (176, 92, "LGA1150", 1.6, 90), (174.6, 128, "DIMM_A1", 1.4, 90), (234, 49.6, "CHA_FAN2", 1.3, 0), (223.6, 14.6, "Q_CODE", 1.3, 0), (200, 9.6, "GND V_IN VCORE IO_D IO_A SA RING DRAM PCH", 1.1, 0),
                              (47, 156.4, "CHA_FAN3", 1.2, 0), (58, 156.4, "OPT_FAN3", 1.2, 0), (51.5, 303.6, "AAFP", 1.2, 0), (77, 303.6, "EZ_PLUG", 1.3, 0), (106.5, 303.4, "TPM", 1.3, 0), (127.3, 303.4, "TB_HEADER", 1.3, 0),
                              (140, 303.6, "CHA_FAN1", 1.2, 0), (156, 303.4, "ROG_EXT", 1.5, 0), (171, 303.4, "USB1314", 1.3, 0), (184, 303.6, "USB1112", 1.5, 0), (198, 303.8, "OPT_FAN1", 1.1, 0), (219, 303.6, "PANEL", 1.3, 0),
                              (236.6, 293.2, "DirectKey", 1.4, 0), (241.4, 266, "SATA6G_E12", 1.5, 90), (161, 280, "FC", 5.0, 0), (31, 23.4, "MPCIE_COMBO_II", 1.2, 0), (4, 288, "REV", 1.3, 90), (233, 279.4, "FAST_BOOT", 1.1, 0)):  # fmt: skip
        b.text(a, v, t, mm, SILK, turn)
    b.rect(24, 302.4, 36, 3.4, fill=(214, 214, 208))  # the serial label, left blank
    return b.im


def back():
    """Solder side: pins, rings and small parts; what the photo shows in the openings, the rest an estimate."""
    b = Board(PCB)
    tracks(b, "m6fb")
    rng = random.Random("vias")
    for _ in range(330):
        b.ring(rng.uniform(74, 174), rng.uniform(34, 168), 0.5, fill=(178, 180, 176))
    for _ in range(300):
        b.ring(rng.uniform(158, 211), rng.uniform(196, 246), 0.45, fill=(182, 176, 152))
    small(
        b,
        "back",
        [
            (150, 36, 172, 60, 18),
            (76, 60, 90, 130, 26),
            (165, 200, 205, 242, 50),
            (2, 286, 242, 303, 60),
            (226, 116, 242, 160, 20),
            (2, 140, 12, 210, 14),
        ],
        False,
    )
    for a, v, r in through():
        b.ring(a, v, r + 0.45, fill=(196, 199, 195))
    holes(b)
    for a in (88.5, 163.6):
        for v in (58.6, 133.6):
            b.ring(a, v, 2.0, fill=(6, 6, 7))
    b.rect(lay.CPU[0], 96.5, 51, 80, outline=SILK, width=2)
    return b.im.transpose(Image.FLIP_LEFT_RIGHT)


ARM, LIT, GROOVE = COLOURS["armour"], (74, 75, 79), (30, 30, 33)


def armour():
    """Upper face of the armour: pressed lines, names and the chipset's grooves, traced from the squared-up photos."""
    b = Board(ARM)
    for pts in ([(69, 172.6), (74, 169.8), (122, 169.8), (131, 163), (160, 163)], [(10, 194), (40, 194), (60, 215)], [(55, 188), (62, 196), (88, 196), (94, 189)], [(78, 218), (88, 218), (106, 200), (158, 200)],
                [(102, 237), (107, 232), (132, 232)], [(62, 276), (75, 264), (128, 264), (136, 274)], [(182, 184), (199, 170)], [(170, 279), (191, 279), (223, 252)], [(228, 150), (221, 143), (221, 20)], [(158, 200), (158, 186)],
                [(219, 20), (221, 24)], [(12.6, 152), (12.6, 276)], [(20, 170), (20, 276)], [(17, 182), (17, 160), (26, 152)]):  # fmt: skip
        b.line([(a + 0.25, v + 0.25) for a, v in pts], LIT, 2)
        b.line(pts, GROOVE, 3)
    b.poly([(1, 178), (12.6, 178), (12.6, 276), (1, 263)], (22, 22, 24))
    t = caps("SupremeFX", 5.4 * K, 4.2 * K, (206, 44, 40))
    b.paste(7.4, 245, t.resize((round(44.6 * K), round(5.6 * K)), Image.LANCZOS).rotate(90, expand=True))
    b.line([(15.6, 247), (15.6, 268)], (150, 32, 34), 7)
    b.paste(115, 220.4, shut.squared("MAXIMUS VI FORMULA", 3.6 * K, 3.4 * K, 0.6 * K, 0.72 * K, (26, 26, 28)))
    for i, t in enumerate(("S5 6", "S3 4", "S1 2", "E3 4", "E1 2")):
        b.text(225, lay.SATA[i], t, 1.4, (120, 121, 124), 90)
    b.ring(164.5, 165.1, 5.4, fill=(18, 18, 19))
    b.poly(lay.ROG, (19, 18, 20), (26, 26, 28), 3)
    b.paste(97, 155.6, rog(14 * K, (92, 22, 26)))
    for v, t in ((153.2, "REPUBLIC OF"), (157.8, "GAMERS")):
        b.paste(120 if v < 155 else 116, v, word(t, 3.2 * K, (92, 22, 26)))
    return b.im


def pch():
    """Black grooved sink on the chipset with the maker's name, 61 x 70 mm."""
    k = 7
    im, d = canvas(61, 70, k, (32, 32, 35))
    for i in range(5):
        a = -18 + 16 * i
        d.line((a * k, 70 * k, (a + 56) * k, 20 * k), fill=(12, 12, 13), width=8)
        d.line((a * k + 9, 70 * k, (a + 56) * k + 9, 20 * k), fill=(58, 58, 62), width=2)
    for v in (17, 22, 30, 38, 43, 58):
        d.line((0, v * k, 61 * k, v * k), fill=(12, 12, 13), width=7)
        d.line((0, v * k + 6, 61 * k, v * k + 6), fill=(54, 54, 58), width=2)
    t = shut.squared("ASUS", 5.4 * k, 6.6 * k, 1.5 * k, 1.1 * k, (222, 222, 220))
    t = t.transform((t.width + 30, t.height), Image.AFFINE, (1, 0.6, -24, 0, 1, 0), Image.BICUBIC)
    im.paste(t, (round(40 * k - t.width / 2), round(33 * k)), t)
    return im


def back_armour():
    b = Board(ARM)
    for pts in (
        [(110, 32), (120, 19), (176, 19)],
        [(176, 44), (181, 36), (194, 36), (194, 120), (186, 130), (176, 130), (176, 44)],
        [*lay.BACK_PANEL, lay.BACK_PANEL[0]],
        [(35, 206), (32, 209), (32, 232), (35, 234)],
    ):
        b.line([(a + 0.3, v + 0.3) for a, v in pts], LIT, 3)
        b.line(pts, GROOVE, 3)
    for p, q in lay.BACK_VENTS:
        b.line([p, q], LIT, 13)
        b.line([p, q], (12, 12, 13), 10)
    for p, q in (((133, 296.6), (169, 296.6)), ((178, 296.6), (208, 296.6))):
        b.line([p, q], (12, 12, 13), 10)
    for a, v in lay.BACK_SCREWS:
        b.rect(a, v, 12.6, 12.6, fill=(38, 38, 41), outline=LIT, width=3)
    b.paste(127, 220, rog(25 * K, (172, 34, 32)))
    for v, t in ((217, "REPUBLIC OF"), (224.5, "GAMERS")):
        b.paste(169 if v < 220 else 160, v, word(t, 4.4 * K, (172, 34, 32)))
    return b.im


def artwork(a):
    pics = {
        "mb": front(), "mb_b": back(), "arm": armour(), "arm_b": back_armour(), "pch": pch(), "gpuside": shut.card().convert("RGB"), "gpuface": gpu_face(), "gpuback": gpu_back(), "gpupcb": gpu_board(), "gpuend": gpu_end(),
        "fins": shut.fins(), "dimm_a": slot(145, 7.2, COLOURS["dred"], 1.0, 78), "dimm_b": slot(145, 7.2, COLOURS["slotblack"], 1.0, 78), "x16": slot(90, 7.4, COLOURS["slotred"], 1.0, 13.6),
        "x1": slot(26, 7.4, COLOURS["slotblack"], 1.0, 13.6), "ram": dimm(), "spread": spreader(), "lid": lid(), "lands": lands(), "psulabel": psu_label(), "psuface": psu_sockets(), "psutype": type_label(), "module": module_face(),
        "atx": plug(12, 2, 4.2), "p8": plug(4, 2, 4.2), "p6": plug(3, 2, 4.2), "p4": plug(2, 2, 4.2), "psuhub": hub(), "fanback": fan_back(), "strap": sail_on(21, 18, 13, (24, 24, 26), (226, 227, 226)),
        "digits": word_box("8.8.", 13.5, 9.4, (92, 94, 95), (150, 154, 154)), "start": word_box("START", 12, 12, (188, 26, 32), (240, 226, 222), 3.0), "reset": word_box("RESET", 9, 9, (22, 22, 24), (214, 214, 210), 2.1),
    }  # fmt: skip
    for i, (_, _, w, h, t, _) in enumerate(lay.CHIPS):
        if w:
            pics[f"chip{i}"] = ic(w, h, t)
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 3400, 5200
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
    im.save(f"{a}/c4_inside.png")
    print("[hq] c4_inside", w, "x", h)
    return {"c4in": {"rects": rects, "patch": patch}}


def word_box(t, w, h, bg, ink, mm=6.4):
    im, _ = canvas(w, h, 9, bg)
    put(im, im.width / 2, im.height / 2, t, mm * 9, ink, PB)
    return im
