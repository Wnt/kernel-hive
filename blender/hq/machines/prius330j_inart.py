"""Printed matter for the inside of the FLORA Prius 330J: main board, riser board, blank chips and plain labels, in one atlas,
`pj_inside.png`. The board is drawn from prius330j_layout.py. No picture of the real one was found, so nothing carries a type
number or a maker's name: ESTIMATE.
"""

import math
import random

import art

from machines import prius330j_layout as lay
from machines.deskproen_inart import COLOURS, MASK, PAD, VIA, bga, crowd, dimm, disk_board, flat80, slot_top
from machines.gateway_inart import crimp, legs, lines, qfp_pads, ribbon, small_chip, soic_pads
from machines.gateway_labels import SILK, Draft, disc_label, plain
from machines.ibm5160_open_art import mix, pack

Image, ImageDraw = art.Image, art.ImageDraw
EXTRA = {
    "yellowcap": (208, 164, 60),
    "copper": (176, 104, 58),
    "shell": (40, 41, 45),
    "lid": (152, 164, 170),
    "bare": (176, 180, 180),
    "cast": (150, 153, 154),
}


def board(back=False, k=7.0):
    """Main board; its back shows the soldered pins only."""
    base = MASK["base"]
    p = Draft(0, 0, lay.W, lay.H, k if not back else 3.4, base)
    rng = random.Random(330 + back)
    pins = lay.through()
    ends = [
        q for a, h, w, t, *_ in lay.QFP for q in lay.grid(a, h, 2, 9, w + 3, t / 9) + lay.grid(a, h, 9, 2, w / 9, t + 3)
    ]
    for a, h, side, *_ in lay.BGA:
        ends += lay.grid(a, h, 2, 12, side + 3, side / 12) + lay.grid(a, h, 12, 2, side / 12, side + 3)
    lines(p, rng, pins if back else ends + pins[::5], 420 if back else 560, base, MASK["track"], 110 if back else 70)
    if back:
        for x, y in pins:
            p.dot(x, y, 0.8, PAD)
    else:
        for _ in range(1500):
            p.dot(rng.uniform(3, lay.W - 3), rng.uniform(3, lay.H - 3), 0.34, VIA)
        for x, y in pins:
            p.dot(x, y, 0.7, PAD)
        for a, h, side, *_ in lay.BGA:
            p.rect(a, h, side + 2.4, side + 2.4, None, SILK, 2)
        for q in lay.QFP:
            qfp_pads(p, *q, PAD)
        for a, h, _, wide, n, pitch, turn in lay.SOIC:
            soic_pads(p, a, h, wide, n, pitch, turn, PAD)
        for f in lay.FIELDS:
            crowd(p, rng, *f)
        for a, h, d, _ in lay.CANS:
            r = d / 2 + 0.8
            p.d.ellipse((*p.xy(a - r, h + r), *p.xy(a + r, h - r)), outline=SILK, width=2)
        for a, h, w, t, _ in lay.DPAK:
            p.rect(a, h, w + 3, t + 1.4, PAD)
        a, h = lay.BATTERY
        p.d.ellipse((*p.xy(a - 13, h + 13), *p.xy(a + 13, h - 13)), outline=SILK, width=3)
        a, h, w, t = lay.ROM
        p.rect(a, h, w + 6, t + 6, None, SILK, 3)
    for a, h in lay.HOLES:
        p.dot(a, h, 4.2, PAD)
        p.dot(a, h, 1.9, (10, 12, 12))
    return p.im.transpose(Image.FLIP_LEFT_RIGHT) if back else p.im


def riser(back=False, k=8):
    base = (14, 66, 42)
    u0, v0, u1, v1 = lay.RISER_BOX
    p = Draft(u0, v0, u1, v1, k, base)
    rng = random.Random(50 + back)
    rows = [q for v in lay.CARD_SLOTS for q in lay.grid(lay.SLOT_U, v, 60, 2, 1.27, 5.6)]
    lines(p, rng, rows + lay.grid(lay.SLOT_U, 17, 54, 1, 1.27, 0), 130, base, (34, 100, 62), 60)
    for q in rows:
        p.dot(*q, 0.6, PAD)
    a, b = lay.EDGE
    for i in range(round((b - a) / 1.27)):
        p.rect(a + 0.7 + 1.27 * i, 23.0, 0.96, 7.4, (206, 168, 88))
    if not back:
        crowd(p, rng, 210, -12, 290, -11, 3.4, 3.0, "v")
    return p.im.transpose(Image.FLIP_LEFT_RIGHT) if back else p.im


def warning(k=7):
    """The yellow warning label seen on the supply of the sister, without its small print."""
    p = Draft(0, 0, 110, 34, k, (240, 206, 44))
    x, y = 15, 16
    p.d.polygon([p.xy(x - 10, y - 8), p.xy(x + 10, y - 8), p.xy(x, y + 10)], fill=(26, 26, 26))
    p.d.polygon([p.xy(x - 7.4, y - 6.5), p.xy(x + 7.4, y - 6.5), p.xy(x, y + 7)], fill=(240, 206, 44))
    p.d.line(
        [p.xy(*q) for q in ((x + 0.8, y + 4), (x - 1.6, y - 1), (x + 1.4, y - 0.6), (x - 0.4, y - 5))],
        fill=(26, 26, 26),
        width=6,
    )
    return p.im.rotate(90, expand=True)


def pale(w, h, k=5):
    """A white label left blank: what stood on the real one is not known."""
    p = Draft(0, 0, w, h, k, (228, 229, 226))
    p.rect(w / 2, h / 2, w - 0.6, h - 0.6, None, (206, 208, 205), 2)
    return p.im


def carrier(side):
    """Green chip carrier with its moulding left out: only the frame shows."""
    p = Draft(0, 0, side, side, 6, (24, 84, 68))
    bga(p, side / 2, side / 2, side, side * 0.8, (-1, -1))
    return p.im


def artwork(a):
    pics = {
        "main": board(), "main_b": board(True), "riser": riser(), "riser_b": riser(True, 5), "dimm": dimm(6), "diskpcb": disk_board(5),
        "warning": warning(), "l:disk": pale(92, 100), "l:cd": pale(76, 46), "l:psu": pale(76, 62), "l:fd": pale(14, 40), "l:ram": pale(26, 5, 8),
        "ribbon80": flat80(), "ribbon34": ribbon(34), "crimp40": crimp(40, 7), "crimp34": crimp(34, 7), "crimp26": crimp(26, 7), "chipq": plain(20, 14, 7, (42, 42, 45), (), (0, 0, 0)),
        "pci": slot_top(84.8, 9.6, (232, 232, 224), (92, 70, 48), 60, 1.27, 68), "dimmtop": slot_top(140, 7.6, (30, 30, 32), (12, 12, 13), 84, 1.55, 40),
        "cell": disc_label((), 10, (190, 192, 190), (92, 94, 94)), "cantop": disc_label((), 5, (196, 198, 198), (120, 122, 122)),
    }  # fmt: skip
    pics |= {f"g:{side}": carrier(side) for side in {q[2] for q in lay.BGA}}
    d = ImageDraw.Draw(pics["cantop"])
    n = pics["cantop"].width
    for t in (0, 60, 120):
        c, s = math.cos(math.radians(t)) * n * 0.4, math.sin(math.radians(t)) * n * 0.4
        d.line((n / 2 - c, n / 2 - s, n / 2 + c, n / 2 + s), fill=(150, 152, 152), width=3)
    pics |= {f"s:{ln}:{wide}": small_chip("", ln, wide) for ln, wide in {(q[2], q[3]) for q in lay.SOIC}}
    pics |= {f"legs{n}": legs(n) for n in {q[4] for q in lay.SOIC} | {12, 20, 32}}
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in {**COLOURS, **EXTRA}.items()}
    w, h = 2600, 4000
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), mix((30, 31, 33), (0, 0, 0), 0))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/pj_inside.png")
    print("[hq] pj_inside", w, "x", h)
    return {"pjin": {"rects": rects, "patch": patch}}
