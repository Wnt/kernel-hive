"""Printed matter for the inside of the Dialogue 80: circuit boards, chip tops, windings. One opaque sheet, `d80_inside.png`.

The logic board is drawn from the places in dialogue80_layout.py. Chips carry only print that can be read in the photos.
"""

import math
import random

import art
import ports
from machines import dialogue80_art as da
from machines import dialogue80_layout as lay
from machines.ibm5160_open_art import COLOURS, mix, pack, tracks, words

MASK, COPPER, SILK = (30, 80, 50), (104, 152, 124), (226, 230, 218)
MORE = {
    "bluecap": (38, 112, 200), "bulb": (74, 80, 84), "coat": (30, 32, 34), "yokewire": (170, 92, 46), "collar": (222, 218, 204), "steelgrey": (150, 154, 156),
    "lam": (62, 64, 68), "tape": (212, 190, 96), "yellowcan": (226, 208, 48), "redcap2": (176, 78, 44), "purple": (112, 92, 170), "stem": (226, 222, 210),
    "kblack": (30, 31, 36), "slider": (36, 38, 46), "violet": (126, 62, 160), "natural": (206, 200, 178), "phenolic": (120, 74, 44),
}  # fmt: skip


def dip_top(label, n, wide, kind):
    k = 8
    body = {"white": (206, 212, 196), "blue": (64, 70, 156)}.get(kind, (44, 44, 46))
    w, ln = round((wide - 2.0) * k), round((n * 1.27 + 1.0) * k)
    im = art.Image.new("RGB", (ln, w), body)
    d = art.ImageDraw.Draw(im)
    dark, r = mix(body, (0, 0, 0), 0.35), (0.11 if n < 24 else 0.07) * w
    d.pieslice((-1.4 * r, w / 2 - 1.4 * r, 1.4 * r, w / 2 + 1.4 * r), -90, 90, fill=dark)
    if n >= 24:
        for x in (0.2, 0.8):
            d.ellipse((ln * x - 12, w / 2 - 12, ln * x + 12, w / 2 + 12), fill=dark)
    if label:
        px = min(w * (0.36 if n < 24 else 0.2), 1.5 * ln * 0.7 / len(label))
        t = art.text(label, "Nimbus Sans", px, (168, 169, 168), 1)
        im.paste(t, (round(ln * 0.54 - t.width / 2), round(w * 0.55 - t.height / 2)), t)
    return im.rotate(-90, expand=True)


def logic(b, back=False):
    k, h = 5.0, b.h
    base = mix(MASK, (0, 0, 0), 0.12) if back else MASK
    im = art.Image.new("RGB", (round(b.w * k), round(h * k)), base)
    d, rng = art.ImageDraw.Draw(im), random.Random("d80" + str(back))
    pins = [*b.pins(), *lay.bare(b)]
    tracks(d, rng, pins, b.w, h, k, base, COPPER, 900)
    for u in (46, 98, 147, 189, 258, 336):  # the upright bundles between the columns of chips
        steps = [
            (rng.uniform(60, h - 90), rng.choice((-2.54, 2.54))) for _ in range(3)
        ]  # the bundle sidesteps together
        for i in range(11):
            x, pts = u + 1.27 * i - 6, [(u + 1.27 * i - 6, 30)]
            for y, s in sorted(steps):
                turn = y + (1.27 * i if s < 0 else -1.27 * i) * 0.4
                pts += [(x, turn), (x + s, turn + 2.54)]
                x += s
            pts.append((x, h - 60 - 4 * i))
            d.line([(a * k, b_ * k) for a, b_ in pts], fill=mix(base, COPPER, 0.85), width=3)
    for _ in range(620):
        x, y = rng.uniform(6, b.w - 6) * k, rng.uniform(8, h - 48) * k
        d.ellipse((x - 0.45 * k, y - 0.45 * k, x + 0.45 * k, y + 0.45 * k), fill=(160, 168, 158))
    r = 0.6
    for x, y in pins:
        q = (x * k, (h - y) * k)
        d.ellipse((q[0] - r * k, q[1] - r * k, q[0] + r * k, q[1] + r * k), fill=(172, 176, 168))
    if back:
        return im.transpose(art.Image.FLIP_LEFT_RIGHT)
    for x, y in lay.bare(b):
        q = (x * k, (h - y) * k)
        d.ellipse((q[0] - 0.4 * k, q[1] - 0.4 * k, q[0] + 0.4 * k, q[1] + 0.4 * k), fill=(40, 46, 42))
    for a, hh, n, wide, turn, *_ in b.dips:
        u, v = n * 0.635 + 1.4, wide / 2 - 1.1
        u, v = (u, v) if turn else (v, u)
        d.rectangle([(a - u) * k, (h - hh - v) * k, (a + u) * k, (h - hh + v) * k], outline=SILK, width=2)
    for a, hh, turn, pins, wide in lay.empty(b):  # outline of an empty place, its notch to the left or up
        u, v = pins * 1.27 + 0.4, wide - 2.6
        box = (a - u / 2, hh + v / 2, a + u / 2, hh - v / 2) if turn else (a - v / 2, hh + u / 2, a + v / 2, hh - u / 2)
        box = [box[0] * k, (h - box[1]) * k, box[2] * k, (h - box[3]) * k]
        d.rectangle(box, outline=SILK, width=3)
        x, y = (box[0], (box[1] + box[3]) / 2) if turn else ((box[0] + box[2]) / 2, box[1])
        d.pieslice((x - 5, y - 5, x + 5, y + 5), *((-90, 90) if turn else (0, 180)), fill=SILK)
    for x, y in lay.CAPS:  # each capacitor stands in a frame of its own
        a, hh = b.mm(x, y)
        u, v = (3.6, 9.0) if (x, y) in lay.CAPS_UP else (9.0, 3.6)
        d.rectangle(
            [(a - u / 2) * k, (h - hh - v / 2) * k, (a + u / 2) * k, (h - hh + v / 2) * k], outline=SILK, width=2
        )
    for n, a in lay.SOCKETS.items():
        d.rectangle([(a - 28.6) * k, (h - 27) * k, (a + 28.6) * k, (h - 12) * k], outline=SILK, width=3)
        words(im, k, h, a - 27, 29, n, 1.9)
    for i, (a, hh) in enumerate(lay.DIPSW):
        words(im, k, h, a - 16.5, hh, f"SW{i + 1}", 1.9)
    for turn, row in ((0, lay.MARKS), (90, lay.MARKS_UP)):
        for s, x, y in zip(row[::3], row[1::3], row[2::3], strict=True):
            words(im, k, h, *b.mm(int(x), int(y)), s, 1.7, turn=turn)
    (x0, y0), (x1, y1) = b.mm(*lay.J6[:2]), b.mm(*lay.J6[2:])
    d.rectangle([x0 * k, (h - y0) * k, x1 * k, (h - y1) * k], outline=SILK, width=3)
    words(im, k, h, 194, 5.4, "AMPEX", 2.7, spec="Helvetica Neue:bold")
    words(im, k, h, 216, 5.4, "ASSY NO. 3504800", 2.4)
    pts = [(x * k, (h - y) * k) for x, y in lay.OUTLINE]
    d.line([*pts, pts[0]], fill=(176, 172, 132), width=round(8 * k))  # bare laminate along the edge
    return im


KPCB = (-223.0, 216.0, -52.0, 88.0)  # x and y on the plate's frame


def key_board(back):
    """Keyboard circuit board. Underside: a numbered pad below every key in a hatched ground; top: the same pads, bare."""
    k = 5.0
    x0, x1, y0, y1 = KPCB
    w, h = (x1 - x0) * k, (y1 - y0) * k
    im = art.Image.new("RGB", (round(w), round(h)), (18, 96, 66))
    d = art.ImageDraw.Draw(im)
    if back:
        for i in range(-round(h), round(w), 10):
            d.line((i, 26 * k, i + h, 26 * k + h), fill=(74, 158, 118), width=2)
            d.line((i + h, 26 * k, i, 26 * k + h), fill=(74, 158, 118), width=2)
        d.rectangle((0, 0, w, 26 * k), fill=(18, 96, 66))
    rng = random.Random(80)
    for i in range(26):  # tracks to the chips at the rear edge
        x, y = rng.uniform(0.1, 0.95) * w, rng.uniform(3, 22) * k
        for j in range(rng.randint(2, 6)):
            d.line(
                [(x, y + j * 8), (x + 60 * k, y + j * 8), (x + 64 * k, y + j * 8 + 4 * k)], fill=(74, 158, 118), width=3
            )
    ks = sorted(lay.keys(), key=lambda q: (q[1], q[0]))
    for n, (c, r, kw, kh, _, _) in enumerate(ks):
        x = lay.KX + (c + kw / 2) * lay.U - x0
        y = y1 - (lay.KY - (r + kh / 2 - 0.5) * lay.U)
        s = 5.6
        d.rectangle(
            ((x - s) * k, (y - s) * k, (x + s) * k, (y + s) * k), fill=(10, 62, 44) if back else (120, 176, 146)
        )
        if back:
            t = art.text(str(n + 1), "Nimbus Sans", 3.0 * k, (110, 178, 144), 1).transpose(art.Image.FLIP_LEFT_RIGHT)
            im.paste(t, (round(x * k - t.width / 2), round(y * k - t.height / 2)), t)
    if back:
        im = im.transpose(art.Image.FLIP_LEFT_RIGHT)
        words(im, k, h / k, 110, h / k - 9, "AMPEX", 6, ink=(120, 190, 150), spec="Helvetica Neue:bold")
    return im


def monitor(w=150, h=170, k=5):
    """Deflection board, solder pads and tracks only: no photo shows it (ESTIMATE)."""
    im = art.Image.new("RGB", (w * k, h * k), (150, 116, 70))
    d, rng = art.ImageDraw.Draw(im), random.Random(12)
    for _ in range(70):
        x, y = rng.uniform(4, w - 30) * k, rng.uniform(4, h - 30) * k
        a, b = rng.uniform(6, 26) * k, rng.uniform(4, 22) * k
        d.line([(x, y), (x + a, y), (x + a, y + b)], fill=(176, 142, 92), width=round(rng.uniform(1.2, 3.4) * k))
    return im


def winding(c, k=8):
    im = art.Image.new("RGB", (40 * k, 24 * k), c)
    d = art.ImageDraw.Draw(im)
    for i in range(0, 24 * k, 6):
        d.line((0, i, im.width, i), fill=mix(c, (0, 0, 0), 0.3), width=2)
    return im


def fins(k=8):
    im = art.Image.new("RGB", (60 * k, 24 * k), (150, 152, 152))
    d = art.ImageDraw.Draw(im)
    for i in range(12):
        d.rectangle((i * 5 * k, 0, (i * 5 + 2.4) * k, im.height), fill=(62, 64, 66))
    return im


def open_art(a):
    b = lay.board()
    dw, dh, _ = ports.DSUB[25]
    pics = {"d80": logic(b), "d80_b": logic(b, True).reduce(2), "kpcb": key_board(False), "kpcb_b": key_board(True), "monitor": monitor(),
            "copper": winding((176, 96, 50)), "tape": winding((206, 186, 104)), "fins": fins(), **{f"sw{i + 1}": da.switch10(12, q) for i, q in enumerate(lay.DIPDOWN)},
            "db25": ports.face_art(dw + 0.4, dh + 0.4, ports.rows(25))}  # fmt: skip
    for d in b.dips:
        pics[f"ic:{d[5]}:{d[2]}:{d[6]}"] = dip_top(d[5], d[2], d[3], d[6])
    for n, s in ((40, ""), (20, "")):
        pics[f"ic:{s}:{n}:chip"] = dip_top(s, n, 15.24 if n > 24 else 7.62, "chip")
    pics |= {
        "c:" + n: art.Image.new("RGB", (14, 14), c)
        for n, c in (COLOURS | MORE | {"black": (24, 24, 26), "brass": (176, 146, 80)}).items()
    }
    w = 3500
    at, used = pack(pics, w, 6000)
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
    im.save(f"{a}/d80_inside.png")
    print("[hq] d80_inside", w, h)
    return {"xt": {"rects": rects, "patch": patch}}
