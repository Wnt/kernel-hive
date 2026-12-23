"""Drawn faces for the inside of the PDP-11/70, all on one sheet with every flat colour; a second sheet says how rough
and how metallic each is. Nothing is cut from a photo. Sources: pdp1170.sources.md, "Inside"."""

import random

import art
import inside_art as ia
from machines import pdp1170_art as pa
from machines import pdp1170_racks_boards as pb
from machines import pdp1170_racks_layout as lay
from machines.pdp1170_racks_power_art import (
    INK,
    WHITE,
    breaker,
    danger,
    decal,
    fan,
    fanport,
    h744,
    h7420_side,
    meter,
    mj_rear,
    new,
    p861,
    p861b,
    put,
    rl_rear,
    vents,
    zinctop,
)

SIZE = (4096, 3712)
FLAT = {  # sRGB, roughness, metalness
    "steel": ((185, 183, 176), 0.35, 0.9), "void": ((4, 4, 4), 1, 0), "drawer": ((27, 27, 30), 0.5, 0), "hood": ((21, 21, 24), 0.42, 0), "hole": ((3, 3, 4), 1, 0),
    "slide": ((86, 82, 84), 0.42, 0.5), "slidedark": ((70, 68, 71), 0.45, 0.5), "screw": ((176, 172, 160), 0.35, 0.8), "zincbar": ((168, 163, 142), 0.45, 0.55), "lever": ((168, 162, 138), 0.42, 0.6),
    "card": ((38, 46, 42), 0.55, 0), "slate": ((56, 64, 63), 0.5, 0), "cream": ((198, 190, 146), 0.5, 0), "gold": ((204, 166, 84), 0.3, 0.9), "chip": ((30, 30, 33), 0.45, 0), "orange": ((150, 84, 56), 0.45, 0),
    "magenta": ((146, 34, 84), 0.38, 0), "magentadark": ((118, 18, 64), 0.4, 0), "green": ((132, 160, 66), 0.4, 0), "greendark": ((98, 126, 46), 0.42, 0),
    "guidew": ((206, 202, 184), 0.45, 0), "blocky": ((24, 28, 26), 0.6, 0), "pcbgreen": ((34, 92, 60), 0.5, 0), "nylon": ((216, 208, 184), 0.45, 0), "nylonold": ((190, 176, 136), 0.45, 0),
    "wirered": ((160, 34, 44), 0.45, 0), "wireblack": ((24, 24, 27), 0.45, 0), "wireblue": ((44, 74, 158), 0.45, 0), "wireyellow": ((200, 170, 54), 0.45, 0), "wirewhite": ((208, 202, 184), 0.45, 0), "wiregrey": ((104, 104, 104), 0.5, 0),
    "bluecap": ((52, 104, 192), 0.4, 0), "yellowcap": ((210, 176, 70), 0.45, 0), "resistor": ((140, 84, 56), 0.5, 0), "psublack": ((22, 22, 25), 0.45, 0), "zn": ((168, 164, 150), 0.42, 0.75), "alu": ((176, 174, 166), 0.4, 0.7),
    "neon": ((196, 84, 40), 0.3, 0), "cordgrey": ((158, 156, 148), 0.5, 0), "rlsheet": ((70, 71, 70), 0.5, 0), "casting": ((128, 130, 130), 0.55, 0.3), "well": ((38, 39, 41), 0.6, 0), "spindle": ((190, 190, 188), 0.3, 0.9), "ribbon": ((150, 150, 158), 0.5, 0),
}  # fmt: skip


def label(k=4):
    """Module utilization label after figure C-3; number and date boxes stay empty."""
    w, h = lay.LABEL
    im, d = new(w, h, k, (232, 231, 226))
    p, x1 = 12.62, w - 7
    row, z0, z1 = [22 + 13.2 * i for i in range(7)], 22.0, 101.2

    def x(n):
        return x1 - p * n  # left line of slot n

    def line(a, b, c, e, t=0.5):
        d.line((a * k, b * k, c * k, e * k), fill=INK, width=max(1, round(t * k)))

    d.rectangle((2 * k, 3 * k, (w - 1.2) * k, 104.6 * k), outline=INK, width=round(0.9 * k))
    line(2, 15, w - 1.2, 15, 0.9)
    line(2, z0, w - 1.2, z0, 0.9)
    put(im, k, "*INDICATES OPTION", 14, 9, 3.2, spec="Helvetica:bold")
    d.rectangle((74 * k, 6.6 * k, 80 * k, 11.4 * k), fill=(196, 36, 44))
    put(im, k, "INDICATES NON STANDARD VOLTAGE PRESENT", 83, 9, 3.2, spec="Helvetica:bold")
    put(im, k, "kb11c", 290, 9, 6.6, anchor="m", spec="Helvetica:bold")
    for a, b, s in (
        (w - 165, 3, "SYSTEM SERIAL NUMBER"),
        (w - 85, 3, "UNIT SERIAL NUMBER"),
        (w - 85, 9, "DATE INSTALLED"),
    ):
        put(im, k, s, a + 2, b + 3.1, 2.7, spec="Helvetica:bold")
        line(a, b, a, b + 6)
    line(w - 165, 9, w - 1.2, 9)
    for a, b, s in lay.GROUPS:
        line(x(b), 15, x(b), z1, 0.9)
        room = (b - a + 1) * p
        f = art.font("Helvetica:bold", 3.0 * k / 0.72)
        t = art.Image.new("L", (max(1, round(f.getlength(s))), round(5 * k)), 0)
        art.ImageDraw.Draw(t).text((0, 4 * k), s, font=f, fill=255, anchor="ls")
        if t.width > (room - 1.5) * k:
            t = t.resize((round((room - 1.5) * k), t.height), art.Image.LANCZOS)
        im.paste(INK, (round((x(b) + room / 2) * k - t.width / 2), round(16.2 * k)), t)
    for n in range(1, 45):
        a, c = x(n), x(n) + p / 2
        line(a, z0, a, 104.6, 0.4)
        if n in lay.UNUSED:
            for i in range(-6, 24):
                y0 = z0 + 4 * i
                y1 = row[2] if n == 13 else z1 - 5
                p0, p1 = (a, y0), (a + p, y0 + p)
                if p1[1] > z0 and p0[1] < y1 - p:
                    line(p0[0], max(p0[1], z0), p1[0], p1[1], 0.3)
            d.rectangle(((a + 1) * k, 34 * k, (a + p - 1) * k, 44 * k), fill=(232, 231, 226))
            put(im, k, "NOT", c, 36.5, 2.0, anchor="m")
            put(im, k, "USED", c, 41, 2.0, anchor="m")
        for q, y in ((lay.LABELS.get(n), z0 + 5), (lay.LOWER.get(n), row[2] + 5)):
            if q:
                put(im, k, q[0], c, y, 2.1, anchor="m")
                put(im, k, q[1], c, y + 4, 2.1, anchor="m")
        if n in lay.LOWER:
            line(a, row[2], a + p, row[2], 0.6)
        if n > 40:
            put(im, k, f"SPC {'BCDE'[n - 41]}", c, row[4], 2.0, anchor="m")
        y = z1 - 4
        line(a, y, a + p, y, 0.5)
        if n in lay.VOLTAGE:
            d.rectangle((a * k, y * k, (a + 5.4) * k, 104 * k), fill=(196, 36, 44))
        line(a + 5.4, y, a + 5.4, 104.6, 0.4)
        put(im, k, f"{n:02d}", a + 9.2, y + 3.6, 2.2, anchor="m")
    for i, s in enumerate(("M9302", "UBUS", "TERM", "OR", "UBUS", "OUT")):
        put(im, k, s, x(44) + p / 2, z0 + 5 + 3.6 * i, 2.0, anchor="m")
    for y, rows in (
        (z0 + 5, ("FPT", "MAINT")),
        (row[1] + 5, ("CP", "MAINT")),
        (row[2] + 5, ("NOT", "USED")),
        (row[3] + 3, ("M787", "KW11", "CLOCK")),
        (row[4] + 5, ("M9301", "U BUS", "TERM")),
    ):
        for i, s in enumerate(rows):
            put(im, k, s, x(1) + p / 2, y + 3.6 * i, 2.0, anchor="m")
    return im


def rail(top, k=4):
    """Drilled strip over or under the slots; over them the numbers, odd ones white, even ones red."""
    _, _, y0, y1 = lay.CAGE
    im, d = new(y1 - y0, 18, k, (24, 24, 27))
    for n in range(1, 45):
        x, y = y1 - lay.slot(n), 13 if top else 5
        d.ellipse([v * k for v in (x - 2.3, y - 2.8, x + 2.3, y + 2.8)], fill=(2, 2, 2))
        put(
            im,
            k,
            str(n),
            x,
            4.6 if top else 13.6,
            3.0,
            (222, 220, 212) if n % 2 else (190, 44, 84),
            "Helvetica:bold",
            "m",
        )
    return im


def floor(k=2):
    w, h = 238, lay.CAGE[3] - lay.CAGE[2]
    im, d = new(w, h, k, (22, 22, 25))
    for n in range(1, 45):
        y = lay.CAGE[3] - lay.slot(n) + 6.3
        for x in range(4, 236, 26):
            d.rectangle((x * k, (y - 2) * k, (x + 21) * k, (y + 2) * k), fill=(3, 3, 3))
    return im


def mj_floor(k=2):
    """Backplane of the memory frame: pale contact blocks."""
    w, h = lay.MJ[1] - lay.MJ[0] - 4, 427
    im, d = new(w, h, k, (54, 60, 54))
    for n in range(26):
        x = lay.MJ_SLOT1 - lay.MJ[0] - 2 + lay.PITCH * n
        for r in range(6):
            y = 16 + lay.ROW * r
            d.rectangle(((x - 4.4) * k, y * k, (x + 4.4) * k, (y + 61) * k), fill=(150, 142, 112))
            for i in range(18):
                d.rectangle(
                    ((x - 2.4) * k, (y + 3 + 3.1 * i) * k, (x + 2.4) * k, (y + 4.2 + 3.1 * i) * k), fill=(48, 46, 38)
                )
    return im


def blocks(k=1.8):
    """Connector side of the backplane: six rows of black-green blocks."""
    w, h = 44 * lay.PITCH + 5.3, lay.BOARD[1] + 2
    im, d = new(w, h, k, (14, 15, 15))
    for n in range(44):
        x = 9 + lay.PITCH * n
        for r in range(6):
            y = 1.5 + lay.ROW * r
            d.rectangle(((x - 5.2) * k, y * k, (x + 5.2) * k, (y + 62) * k), fill=(34, 42, 38))
            d.rectangle(((x - 1.3) * k, (y + 2) * k, (x + 1.3) * k, (y + 60) * k), fill=(5, 5, 5))
            for i in range(18):
                for s in (-1, 1):
                    d.rectangle(
                        (
                            (x + s * 2.4 - 0.6) * k,
                            (y + 3 + 3.18 * i) * k,
                            (x + s * 2.4 + 0.6) * k,
                            (y + 4.4 + 3.18 * i) * k,
                        ),
                        fill=(122, 108, 66),
                    )
    return im


def wires(k=2):
    """Wire side: grey and white twisted pairs everywhere, long yellow bundles in the rear half, the grid of pins."""
    w, h = 43 * lay.PITCH + 14, 388
    im, d = new(w, h, k, (30, 38, 34))
    r = random.Random(1170)
    for x0 in range(int(w * 0.55), int(w) - 6, 8):
        for _ in range(round(34 * min(1, (x0 / w - 0.5) / 0.16))):
            x, y = x0 + r.uniform(-3, 3), r.uniform(0, h)
            d.line(
                (x * k, y * k, (x + r.uniform(-1, 1)) * k, (y + r.uniform(30, 190)) * k),
                fill=r.choice([(158, 148, 70), (134, 126, 62), (176, 166, 88)]),
                width=1,
            )
    tones = [(120, 122, 126), (92, 92, 98), (150, 150, 152), (66, 68, 74), (176, 176, 174), (54, 56, 60)]
    for i in range(15000):
        x, y = r.uniform(0, w), r.uniform(0, h)
        if r.random() < 0.62 * min(1, max(0, (x / w - 0.42) / 0.2)):
            continue
        ln = r.uniform(4, 60) * (2 if i % 30 == 0 else 1)
        a, b = r.choice([(1, 0.05), (0.05, 1), (0.8, 0.5), (0.7, -0.6), (0.4, 0.9)])
        c = r.choice(tones)
        d.line((x * k, y * k, (x + a * ln) * k, (y + b * ln) * k), fill=c, width=2 if i % 5 == 0 else 1)
    for i in range(int(w / 3.18)):
        for j in range(int(h / 3.18)):
            x, y = (i * 3.18 + (j % 2) * 1.6) * k, j * 3.18 * k
            d.point((x, y), fill=(196, 192, 168))
            d.point((x + 1, y + 1), fill=(10, 12, 12))
    for _ in range(40):
        x, y = r.uniform(0, w) * k, r.uniform(0, h) * k
        d.line((x, y, x + 4, y + 3), fill=(176, 40, 44), width=2)
    return im


def pins(w, h, k, along):
    """Tips of the wrapped pins at the edge of the wire side."""
    im, d = new(w, h, k, (12, 15, 14))
    n = int((w if along else h) / 3.18)
    for i in range(n):
        a = (i + 0.5) * 3.18 * k
        d.rectangle((a, 0, a + 1, im.height) if along else (0, a, im.width, a + 1), fill=(176, 172, 148))
    return im


def rl11(k=4.4):
    """M7762, component side as seen in the drawer: handles left, row A up. Pads and print from the table of places."""
    w, h = lay.BOARD
    im, d = new(w, h, k, (24, 21, 23))
    tr, pad, silk = (150, 150, 144), (196, 194, 184), (206, 204, 196)
    r = random.Random(7762)

    def at(p):
        x, y = lay.rl11(p[0], p[1])
        return x, h - y

    spots = [at(p) for p in lay.DIPS + lay.WHITE + lay.SMALL]
    for x, y in spots:  # tracks: short runs away from the legs, then along the board
        for i in range(8):
            for s in (-1, 1):
                if r.random() < 0.62:
                    a, b = x + s * 4.2, y + (i - 3.5) * 2.54
                    c = a + s * r.uniform(1.5, 5)
                    e = b + r.uniform(-14, 14)
                    f = c + s * r.uniform(2, 24)
                    d.line([(q * k, t * k) for q, t in ((a, b), (c, b), (c, e), (f, e))], fill=tr, width=2)
                    d.ellipse([q * k for q in (f - 0.7, e - 0.7, f + 0.7, e + 0.7)], fill=pad)
    for r0 in range(6):  # bundles to the contacts
        for i in range(14):
            y = (6 + lay.ROW * r0 + 4 * i) % h
            d.line(
                [
                    (q * k, t * k)
                    for q, t in ((w - 9, y), (w - 20 - i % 5, y), (w - 30 - i % 7, y + 7), (w - 30 - i % 7, y + 22))
                ],
                fill=tr,
                width=2,
            )
    for group, rows, s in ((lay.DIPS + lay.WHITE, 8, 3.9), (lay.SMALL, 4, 3.9), ([p[:2] for p in lay.WIDE], 12, 7.4)):
        for p in group:
            x, y = at(p)
            for i in range(rows):
                for t in (-1, 1):
                    a, b = x + t * s, y + (i - (rows - 1) / 2) * 2.54
                    d.ellipse([q * k for q in (a - 0.8, b - 0.8, a + 0.8, b + 0.8)], fill=pad)
    for _ in range(90):  # orange decoupling capacitors between the chips
        x, y = r.choice(spots)
        y += 13.2
        d.rectangle([q * k for q in (x - 2.6, y - 0.9, x + 2.6, y + 0.9)], fill=(158, 86, 48))
        d.line((x * k - 4.2 * k, y * k, x * k + 4.2 * k, y * k), fill=pad, width=1)
    for y in [16 + 28.2 * i for i in range(14)]:  # rivets of the edge bar
        d.ellipse([q * k for q in (1.2, y - 2.6, 6.4, y + 2.6)], fill=(186, 178, 146))
        d.ellipse([q * k for q in (2.8, y - 1, 4.8, y + 1)], fill=(60, 56, 46))

    def turned(s, x, y, cap, spec="Helvetica"):
        t = art.text(s, spec, cap * k / 0.72, silk, 1).rotate(90, expand=True)
        im.paste(t, (round(x * k), round(y * k)), t)

    for s, y in (("CSAACDEFHJKLMNPRS", 356), ("SIDE 1", 100), ("E114", 360), ("E67", 192), ("E32", 110)):
        turned(s, 8.6 if s[0] != "E" else 13, y, 2.4)
    b = pa.blocks(8, 10, True) if hasattr(pa, "blocks") else None
    if b is not None:
        b = b.convert("RGBA")
        b = b.resize((round(19 * k), round(19 * k * b.height / b.width)), art.Image.LANCZOS).rotate(90, expand=True)
        im.paste(b, (round(5 * k), round(18 * k)), b)
    return im


def kb11(k=2.6):
    """Processor board: columns of chips on slate, fine upright tracks. ESTIMATE, after the look of one photo."""
    w, h = lay.BOARD
    im, d = new(w, h, k, FLAT["slate"][0])
    r = random.Random(8133)
    tr = (118, 130, 126)
    for x in range(8, 206, 2):
        if r.random() < 0.75:
            y = r.uniform(0, 120)
            while y < h:
                e = y + r.uniform(20, 160)
                d.line(
                    (x * k, y * k, x * k, min(h, e) * k),
                    fill=ia.mix(FLAT["slate"][0], tr, r.uniform(0.2, 0.8)),
                    width=1,
                )
                y = e + r.uniform(4, 30)
    for x, y in pb.kb11_chips():
        y = h - y
        for i in range(8):
            for s in (-1, 1):
                a, b = x + s * 3.9, y + (i - 3.5) * 2.54
                d.ellipse([q * k for q in (a - 0.7, b - 0.7, a + 0.7, b + 0.7)], fill=(176, 178, 170))
    return im


def legs(k=8):
    im, d = new(20, 3, k, (20, 20, 22))
    for i in range(8):
        x = (1.1 + 2.54 * i) * k
        d.rectangle((x - 0.6 * k, 0, x + 0.6 * k, im.height), fill=(186, 186, 180))
    return im


def number(s, k=12):
    im, d = new(11.6, 13.2, k, FLAT["magenta" if s[0] == "M" else "green"][0])
    put(im, k, s, 5.8, 7.4, 2.5, WHITE, "Helvetica:bold", "m")
    return im


def contact_pins(k=6):
    im, d = new(13, 62, k, (44, 84, 160))
    for i in range(20):
        for x in (4, 9):
            y = 3 + 2.9 * i
            d.rectangle([q * k for q in (x - 0.6, y - 0.6, x + 0.6, y + 0.6)], fill=(206, 196, 150))
    return im


def caution(k=5):
    """Yellow label of the slide; its small print cannot be read in the photos: letter shapes only."""
    w, h = 24, lay.SLIDE[1] - lay.SLIDE[0] - 32
    im, d = new(w, h, k, (222, 186, 40))
    ia.grey_text(d, 2.5 * k, 5 * k, 19 * k, 9, 2.6 * k, (60, 50, 20), 3)
    return im


def mj_label(k=4):
    """Module label of the memory frame after figure 3-17; number and date boxes empty."""
    im, d = new(128, 150, k, (230, 229, 224))
    put(im, k, "mj11 memory system", 64, 7, 5, anchor="m", spec="Helvetica:bold")
    for i, s in enumerate(
        (
            "CONTROLLER STARTING ADDRESS (OCTAL)",
            "INTERLEAVED   YES   NO        EVEN   ODD",
            "MEMORY SYSTEM SERIAL NO.          DATE INSTALLED",
        )
    ):
        put(im, k, s, 5, 15 + 5.5 * i, 2.3)
        d.line([q * k for q in (2, 17.8 + 5.5 * i, 126, 17.8 + 5.5 * i)], fill=INK, width=2)
    for i, s in enumerate(lay.MJ_LIST):
        y = 34 + 4.35 * i
        put(im, k, f"{i + 1:02d}", 6, y, 2.1)
        put(im, k, s, 18, y, 2.1)
        if i % 3 == 1 and i < 12:
            put(im, k, f"STACK {i // 3}  HIGH/ODD WORD", 82, y, 2.0)
        if i > 13 and (i - 14) % 3 == 1:
            put(im, k, f"STACK {3 - (i - 14) // 3}  LOW/EVEN WORD", 82, y, 2.0)
        d.line([q * k for q in (2, y + 2.2, 126, y + 2.2)], fill=(90, 90, 90), width=1)
    put(im, k, "MEMORY CONTROL & TIMING", 82, 34 + 4.35 * 12, 2.0)
    put(im, k, "MEMORY TRANSCEIVER", 82, 34 + 4.35 * 13, 2.0)
    for x in (2, 14, 48, 78, 126):
        d.line([q * k for q in (x, 31, x, 148)], fill=INK, width=2)
    return im


def artwork(a):
    pics = [
        ("label", label()), ("holes_top", rail(True)), ("holes_low", rail(False)), ("floor", floor()), ("mj_floor", mj_floor()), ("blocks", blocks()), ("wires", wires()),
        ("pinrow", pins(560, 12, 2.6, True)), ("pincol", pins(12, 388, 2.6, False)), ("rl11", rl11().rotate(90, expand=True)), ("kb11", kb11().rotate(90, expand=True)), ("legs", legs()), ("pins", contact_pins()), ("h744", h744()), ("danger", danger()),
        ("decal_upper", decal("UPPER")), ("decal_lower", decal("LOWER")), ("meter", meter()), ("p861", p861()), ("p861b", p861b()), ("breaker", breaker()), ("h7420_side", h7420_side()), ("vents", vents()), ("fanport", fanport()),
        ("zinctop", zinctop()), ("fan", fan()), ("caution", caution()), ("mj_label", mj_label()), ("mj_rear", mj_rear()), ("rl_rear", rl_rear()), *(("n_" + s, number(s)) for s in ("M5904", "M8151", "M8152", "M8153", "M8139", "G7273")),
    ]  # fmt: skip
    print("[hq] inside art", sum(p.width * p.height for _, p in pics) / 1e6, "Mpx", flush=True)
    uv, rects = ia.pack(pics, f"{a}/pdp1170_inside.png", SIZE, {n: c for n, (c, _, _) in FLAT.items()})
    shine = art.Image.new("RGB", SIZE, (0, 128, 0))
    d = art.ImageDraw.Draw(shine)
    for n, (_, rough, metal) in FLAT.items():
        x, y = uv[n][0] * SIZE[0], (1 - uv[n][1]) * SIZE[1]
        d.rectangle((x - 13, y - 13, x + 13, y + 13), fill=(0, round(rough * 255), round(metal * 255)))
    (u0, v0, u1, v1), _ = rects["zinctop"]
    d.rectangle((u0 * SIZE[0], (1 - v1) * SIZE[1], u1 * SIZE[0], (1 - v0) * SIZE[1]), fill=(0, 112, 185))
    shine.save(f"{a}/pdp1170_inside_shine.png")
    return {"in_uv": uv, "in": rects}
