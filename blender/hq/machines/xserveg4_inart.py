"""Printed matter for the inside of the Xserve G4: one opaque atlas, `x4_inside.png`. Everything is drawn from xserveg4_layout.py; part
numbers, serial numbers and dates are left out. The courses of the tracks are invented."""

import math
import random

from machines import xserve_inart as base
from machines import xserveg4_layout as lay
from machines.dc5800_labels import Image, put
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import PB, P, canvas, chip
from machines.ibm5160_open_art import mix, pack
from machines.xserve_layout import small

BLUE, BLUE_B, LIGHT = (14, 44, 96), (16, 46, 92), (30, 86, 156)
CYAN, CYAN_L = (10, 66, 104), (30, 112, 150)
GREEN, GREEN_L = (18, 92, 58), (44, 140, 92)
TEAL, TEAL_L = (10, 74, 74), (30, 116, 112)
INK = (222, 226, 232)
C = base.C | {
    "blue": BLUE, "cyan": CYAN, "green": GREEN, "teal": TEAL, "cream": (226, 220, 200), "ceramic": (150, 128, 142), "die": (24, 25, 30), "goldt": (226, 160, 40), "blower": (36, 37, 39), "blowerl": (52, 53, 56), "hub": (226, 228, 230),
    "psu": (196, 199, 200), "coverg": (186, 189, 190), "finl": (206, 208, 208), "torus": (196, 176, 90), "cell": (188, 128, 196), "cellg": (30, 116, 84), "orangeb": (232, 96, 44), "slotw": (236, 232, 216), "grayc": (178, 181, 184),
}  # fmt: skip


def board(box, k, bg, light, seed, tracks, vias, dense=(), taken=(), via=(96, 126, 178)):
    s, rng = Sheet(box, k, bg), random.Random(seed)
    x0, y0, x1, y1 = box
    s.tracks((x0 + 3, y0 + 3, x1 - 3, y1 - 3), tracks, light, rng)
    s.vias((x0 + 2, y0 + 2, x1 - 2, y1 - 2), vias, rng, via)
    s.parts(small(dense, tuple(taken), seed), rng, 0.1, bg)
    return s


def under(box, seed, bg, light, k=1.8, pins=()):
    s = board(
        box,
        k,
        bg,
        light,
        seed,
        int((box[2] - box[0]) * (box[3] - box[1]) / 240),
        int((box[2] - box[0]) * (box[3] - box[1]) / 100),
    )
    for x, y, r in pins:
        s.ring(box[0] + box[2] - x, y, r, (196, 200, 200))
    return s.im


def large():
    out = [
        q[:4]
        for q in (
            *lay.CHIPS,
            *lay.COILS,
            *lay.TANTALS,
            *lay.CRYSTALS,
            *lay.PLUGS,
            lay.CPU_PLUG,
            lay.BATTERY,
            lay.POWER_IN,
        )
    ]
    out += [(x, y, d, d) for x, y, d, _ in lay.CANS] + [
        (x, y, 12, 12) for x, y in (*lay.POSTS, *lay.SCREWS, lay.KNOB, *lay.BUTTONS)
    ]
    mid = sum(lay.DIMM_D) / 2
    return out + [(sum(lay.DIMMS) / 4, mid, 44, 170)]


def main():
    s = board(lay.MAIN, 4.4, BLUE, LIGHT, "x4 main", 640, 1300, lay.DENSE, large())
    # wide copper: from the power plug to the processor, and round the regulators
    for a, b in (((1250, 1430), (1050, 1500)), ((1250, 1490), (1130, 1520))):
        (x0, y0), (x1, y1) = lay.brd(*a), lay.brd(*b)
        s.line([(x0, y0), ((x0 + x1) / 2, y0), (x1, y1)], mix(BLUE, LIGHT, 0.7), 26)
    for x, y, a, b, *_ in (*lay.CHIPS, *lay.COILS, *lay.TANTALS, *lay.CRYSTALS, *lay.PLUGS, lay.CPU_PLUG):
        s.rect(x, y, a + 1.8, b + 1.8, None, mix(BLUE, INK, 0.7), 1)
    for x, y in (*lay.SCREWS, *lay.POSTS, lay.KNOB):
        s.ring(x, y, 4.6, (178, 180, 176))
    x, y, a, b = lay.STICKER
    s.rect(x, y, a, b, (232, 232, 228))
    for px, py, t, h, turn in (
        (815, 945, "PMU", 1.8, 0),
        (645, 1163, "RESET", 1.5, 90),
        (645, 1204, "INTERRUPT", 1.3, 90),
    ):
        s.text(*lay.brd(px, py), t, h, INK, P, turn)
    return s.im


def through():
    out = [
        (x + q, d, 0.45)
        for x in lay.DIMMS
        for q in (-1.4, 1.4)
        for d in range(int(lay.DIMM_D[0]) + 3, int(lay.DIMM_D[1]) - 2, 2)
    ]
    x, y, a, b, *_ = lay.CPU_PLUG
    out += [(x + (i - 14.5) * 1.27, y + (j - 4.5) * 1.27, 0.4) for i in range(30) for j in range(10)]
    x, y, a, b, _ = lay.POWER_IN
    return (
        out
        + [(x + s * 2.2, y + (i - 9.5) * 2.9, 0.8) for s in (-1, 1) for i in range(20)]
        + [(*q, 3.2) for q in lay.SCREWS]
    )


def processor():
    x0, y0, x1, y1 = lay.CPU_BOX
    taken = (
        [(x, y, 32, 32) for x, y in lay.CORES]
        + [(x, y, 14, 22) for x, y in lay.CACHE]
        + [(x, y, 13, 12) for x, y in (*lay.FETS, *lay.TORUS)]
        + [(x, y, 9, 9) for x, y in (*lay.CPU_TANTS, *lay.CPU_SCREWS, lay.CPU_CAN)]
    )
    s = board(
        lay.CPU_BOX,
        6.0,
        CYAN,
        CYAN_L,
        "x4 cpu",
        170,
        520,
        ((x0 + 3, y0 + 3, 50, y1 - 18, 3.0), (54, y0 + 20, x1 - 3, y1 - 3, 2.4)),
        taken,
    )
    for x, y in lay.CORES:
        s.rect(x, y, 30.6, 30.6, None, INK, 2)
    for x, y in lay.CPU_SCREWS:
        s.ring(x, y, 4.6, (222, 224, 222))
    s.text(lay.CORES[1][0] + 24, lay.CORES[1][1], "APPLE COMPUTER INC", 2.0, INK, P, 0)
    return s.im


def package():
    """Ceramic package of the PowerPC 7455 with its small parts round the bare die."""
    im, d = canvas(28.4, 28.4, 10, (146, 122, 140))
    rng = random.Random("ppc")
    d.rectangle((2, 2, im.width - 3, im.height - 3), outline=(196, 180, 190), width=4)
    for i in range(9):
        for x, y in ((3 + 2.8 * i, 2.2), (3 + 2.8 * i, 26.2), (2.2, 3 + 2.8 * i), (26.2, 3 + 2.8 * i)):
            if rng.random() < 0.8:
                d.rectangle(((x - 0.8) * 10, (y - 0.45) * 10, (x + 0.8) * 10, (y + 0.45) * 10), fill=(206, 196, 178))
    d.rectangle((84, 84, 200, 200), fill=(196, 190, 176))
    return im


def card(name, bg, light, dense=3.0):
    b = lay.CARDS[name]
    x0, y0, x1, y1 = b
    s = board(
        b,
        4.4,
        bg,
        light,
        "x4 " + name,
        90,
        420,
        ((x0 + 6, y0 + 6, x1 - 8, y1 - 14, dense),),
        taken(name),
        mix(light, INK, 0.2),
    )
    s.d.rectangle((1, 1, s.im.width - 2, s.im.height - 2), outline=mix(bg, light, 0.6), width=2)
    return s.im


def chips(name):
    """Large parts on the option cards, x, d, a, b, height, colour: only their number and kind are known. ESTIMATE.
    x is as seen from the component side, which looks down in the server: `turned` gives the place there."""
    x0, y0, x1, y1 = lay.CARDS[name]
    return {
        "fc": (
            (-140, 632, 35, 35, 2.4, "fcchip"),
            (-172, 612, 14, 20, 1.4, "chip"),
            (-112, 672, 12, 18, 1.4, "chip"),
            (-180, 660, 10, 10, 1.2, "chip"),
            (-168, 580, 20, 12, 1.4, "chip"),
        ),
        "lan": (
            (-134, 640, 24, 24, 1.6, "enet"),
            (-126, 676, 17, 14, 5.0, "chip"),
            (-170, 640, 10, 14, 1.4, "chip"),
            (-172, 604, 12, 8, 1.2, "chip"),
        ),
        "video": (
            (52, 624, 33, 33, 2.0, "ati"),
            (24, 652, 12, 20, 1.2, "chip"),
            (24, 600, 12, 20, 1.2, "chip"),
            (80, 600, 12, 20, 1.2, "chip"),
            (80, 652, 12, 20, 1.2, "chip"),
            (30, 566, 16, 12, 1.4, "chip"),
        ),
    }[name]


def back_side(name, bg, light, many):
    """Solder side: rows of small parts and the pins of the slot's contacts, as on both cards in the top view."""
    b = lay.CARDS[name]
    x0, y0, x1, y1 = b
    s = board(
        b,
        4.0,
        bg,
        light,
        name + " b",
        70,
        520,
        ((x0 + 6, y0 + 8, x1 - 6, y0 + (y1 - y0) * 0.55, many), (x0 + 10, y0 + 90, x1 - 10, y1 - 12, many / 3)),
        (),
        mix(light, INK, 0.3),
    )
    for i in range(40):
        s.rect(x1 - 3.2, y0 + 10 + 1.9 * i, 4.6, 1.1, (206, 172, 92))
    if name == "fc":
        s.rect((x0 + x1) / 2 + 8, y0 + 86, 26, 9, (236, 236, 232))
    return s.im


def turned(name, x):
    x0, _, x1, _ = lay.CARDS[name]
    return x0 + x1 - x


def taken(name):
    return [(x, y, a + 2, b + 2) for x, y, a, b, *_ in chips(name)]


def cage():
    """Plate over the drives after the top view: round holes at the left and behind the panel board, long recesses, the white label."""
    bg = (196, 193, 184)
    s = Sheet(lay.CAGE, 3.6, bg)
    low, edge = (182, 179, 170), (146, 143, 135)
    for x0, y0, x1, y1 in (
        (-214, 100, -60, 192),
        (-60, 60, 80, 190),
        (150, 150, 214, 190),
        (-60, 200, 214, 246),
        (-214, 200, -80, 246),
    ):
        s.rect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0, low, edge, 3)
        s.rect((x0 + x1) / 2, (y0 + y1) / 2, x1 - x0 - 5, y1 - y0 - 5, None, (222, 219, 210), 2)
    base.holes(s, [(x, d) for x in (-208, -193, -178, -163, -148, -66, -52, -38) for d in (66, 81)], 3.2)
    for x in (-170, -58, 46, 160):  # latches of the four bays
        s.rect(x, 208, 26, 13, (212, 209, 201), edge, 3)
        s.rect(x + 8, 206, 7, 11, (44, 44, 44))
    for x, d in (
        (-206, 58),
        (-116, 94),
        (-70, 199),
        (40, 199),
        (120, 143),
        (170, 143),
        (205, 143),
        (165, 166),
        (205, 226),
        (90, 226),
        (-20, 226),
        (-140, 226),
    ):
        s.ring(x, d, 1.7, (118, 116, 110), (226, 223, 214), 2)
    s.rect(-2, 127.5, 156, 33, (238, 238, 234), (200, 200, 196), 1)
    s.rect(49, 129, 45, 24, None, (44, 45, 48), 5)
    s.text(49, 129, "CAUTION", 4.2, (44, 45, 48), PB, 90)
    rng = random.Random("label")
    for i in range(9):  # its small print cannot be read in the photo
        for x in (-60, -32, -4):
            s.rect(x, 115 + 3 * i, rng.uniform(16, 24), 0.7, (120, 120, 122))
    return s.im


def psu_label():
    k = 6
    im, d = canvas(84, 81, k, (240, 240, 236))
    ink = (44, 44, 48)
    d.line((44 * k, 3 * k, 44 * k, 78 * k), fill=ink, width=5)
    for y, t, h, spec in ((10, "AC INPUT 100-240 V~", 3.0, P), (16, "50-60 Hz", 3.0, P)):
        put(im, 64 * k, y * k, t, h * k, ink, spec)
    d.polygon([(38 * k, 8 * k), (31 * k, 4 * k), (31 * k, 12 * k)], fill=ink)
    rng = random.Random("psu")
    for x0, n in ((6, 9), (50, 12)):
        for i in range(n):
            d.line(
                (x0 * k, (26 + 4 * i) * k, (x0 + rng.uniform(16, 27)) * k, (26 + 4 * i) * k),
                fill=(120, 120, 124),
                width=3,
            )
    return im


def heat_label():
    """Red warning triangle on the plate of the cooler."""
    im, d = canvas(30, 26, 8, C["coverg"])
    q = [(15, 2), (28, 24), (2, 24)]
    d.line([(x * 8, y * 8) for x, y in (*q, q[0], q[1])], fill=(206, 60, 40), width=10, joint="curve")
    for x in (11, 15, 19):
        d.line([((x + 0.9 * math.sin(t / 2)) * 8, (13 + t * 0.7) * 8) for t in range(12)], fill=(206, 60, 40), width=8)
    return im


def link():
    return board(
        lay.LINK_BOX,
        4.0,
        BLUE,
        LIGHT,
        "x4 link",
        130,
        420,
        ((-188, 262, -40, 278, 2.2), (70, 262, 200, 298, 2.2)),
        ((-155, 290, 90, 60), (17, 290, 90, 60)),
    ).im


def bridge():
    x0, y0, x1, y1 = lay.BRIDGE
    s = board(
        lay.BRIDGE,
        6.0,
        CYAN,
        CYAN_L,
        "x4 bridge",
        60,
        260,
        ((x0 + 4, y0 + 12, x1 - 4, y1 - 14, 3.0),),
        ((94.5, 324, 24, 18),),
    )
    return s.im


def panel():
    x0, y0, x1, y1 = lay.PANEL_BOX
    return board(
        lay.PANEL_BOX,
        6.0,
        BLUE,
        LIGHT,
        "x4 panel",
        60,
        240,
        ((x0 + 4, y0 + 4, x1 - 4, y1 - 14, 3.0),),
        ((-103, 47, 46, 12), (-140, 46, 12, 12), (-172, 34, 14, 14)),
    ).im


def riser(bg, light):
    s = board((lay.RISER_D[0], 4, lay.RISER_D[1], 38), 4.2, bg, light, "x4 riser", 26, 160)
    return s.im


def dimm():
    im, d = canvas(133.35, 31.75, 4.4, GREEN)
    for i in range(8):
        x = 9 + 14.6 * i + (5 if i > 3 else 0)
        d.rectangle((x * 4.4, 6 * 4.4, (x + 11) * 4.4, 24 * 4.4), fill=(30, 31, 33))
    for i in range(92):
        d.rectangle(((3 + 1.39 * i) * 4.4, 28.6 * 4.4, (3.9 + 1.39 * i) * 4.4, 31.6 * 4.4), fill=(212, 174, 84))
    return im


def artwork(a):
    pics = {
        "main": main(), "main_b": under(lay.MAIN, "x4 main b", BLUE_B, LIGHT, 1.9, through()), "cpu": processor(), "cpu_b": under(lay.CPU_BOX, "x4 cpu b", CYAN, CYAN_L, 2.4), "ppc": package(), "cage": cage(),
        "link": link(), "link_b": under(lay.LINK_BOX, "x4 link b", BLUE_B, LIGHT), "bridge": bridge(), "bridge_b": under(lay.BRIDGE, "x4 bridge b", CYAN, CYAN_L, 2.4), "panel": panel(), "panel_b": under(lay.PANEL_BOX, "x4 panel b", BLUE_B, LIGHT, 2.4),
        "riser1": riser(BLUE, LIGHT), "riser2": riser(GREEN, GREEN_L), "dimm": dimm(), "psulabel": psu_label(), "heat": heat_label(), "yellow": base.yellow(), "disk_b": base.disk_board(),
        "ribbon": base.stripes(43, 40, (176, 178, 180), (150, 152, 155), 1.27), "flex": base.flex(),
        "bridgechip": chip(25.8, 25.8, ((0.5, 0.4, "PCI BRIDGE", 2.4, P),)), "pmu": chip(14.4, 15, ((0.5, 0.45, "PMU", 2.4, PB),)), "rom": chip(10.2, 19, ((0.5, 0.45, "ROM", 2.2, P),)), "ata": chip(22, 16, ((0.5, 0.4, "PROMISE", 2.8, PB), (0.5, 0.65, "ATA", 2.0, P))),
        "fcchip": chip(35, 35, ((0.5, 0.42, "FIBRE CHANNEL", 2.6, P),)), "enet": chip(24, 24, ((0.5, 0.45, "ETHERNET", 2.4, P),)), "ati": chip(33, 33, ((0.5, 0.42, "ATI", 6.0, PB), (0.5, 0.62, "RADEON", 3.0, P))),
    }  # fmt: skip
    for n, bg, light, k in (("fc", GREEN, GREEN_L, 3.0), ("lan", TEAL, TEAL_L, 2.0), ("video", GREEN, GREEN_L, 3.6)):
        pics[n], pics[n + "_b"] = card(n, bg, light, k), back_side(n, bg, light, 3.4 if n == "fc" else 1.4)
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
    im.resize((2560, round(h * 2560 / w)), Image.LANCZOS).save(f"{a}/x4_inside.png")
    print("[hq] x4_inside", w, h)
    return {"rects": rects, "patch": patch}
