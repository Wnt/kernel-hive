"""Printed matter inside the NeXTstation Color on one sheet. Every label is redrawn from photos; serial
numbers and the bars that would spell them are left out or drawn at random."""

import random

import art
from machines.indy.inside_art import galvanised
from machines.lisa import inside_art as li
from machines.next import art as next_art, board_art as nb

SIZE = (4096, 2304)
COLOURS = li.COLOURS | {
    "pcb": (nb.MASK, 0), "modgreen": ((22, 84, 58), 0), "teal": ((26, 96, 88), 0), "vent": ((128, 130, 132), 90), "purple": (nb.PURPLE, 0), "discblue": ((44, 118, 196), 0), "discteal": ((40, 134, 120), 0),
    "yellow": ((232, 190, 34), 0), "fan": ((33, 33, 35), 0), "fanhub": ((42, 42, 45), 0), "brass": ((176, 148, 90), 190), "hddblack": ((26, 26, 34), 0), "xtal": ((112, 158, 196), 60),
    "clamp": ((172, 174, 170), 200), "alloy": ((200, 200, 194), 215), "paper": ((228, 228, 222), 0), "wbrown": ((104, 66, 46), 0), "wgreen": ((40, 126, 76), 0), "boardblue": ((28, 82, 140), 0), "tin": ((186, 180, 160), 150),
    "sleeve": ((20, 20, 22), 30), "black": ((22, 22, 24), 0), "header": ((28, 28, 30), 0), "tan": ((206, 194, 160), 0),
}  # fmt: skip


def bars(d, x, y, w, h, seed, ink=(30, 30, 32)):
    """Bars that spell nothing."""
    rng, u = random.Random(seed), x
    while u < x + w:
        t = rng.choice((2, 2, 4, 6))
        d.rectangle((u, y, min(u + t, x + w), y + h), fill=ink)
        u += t + rng.choice((2, 3, 5))


def marks(d, x, y, s, ink, kinds=("ur", "tuv", "sa")):
    f = li._font
    for i, k in enumerate(kinds):
        u = x + i * s * 1.35
        if k == "ur":
            d.text((u, y - s * 0.1), "R", font=f(round(s * 0.8)), fill=ink)
            d.text((u + s * 0.42, y + s * 0.14), "U", font=f(round(s * 0.8)), fill=ink)
        elif k == "tuv":
            d.ellipse((u, y, u + s, y + s), outline=ink, width=max(2, round(s * 0.07)))
            d.polygon(
                [(u + s * 0.5, y + s * 0.16), (u + s * 0.84, y + s * 0.72), (u + s * 0.16, y + s * 0.72)],
                outline=ink,
                width=max(2, round(s * 0.07)),
            )
        else:
            d.ellipse((u, y, u + s, y + s), outline=ink, width=max(2, round(s * 0.07)))
            d.text((u + s / 2, y + s / 2), k.upper(), font=f(round(s * 0.44)), fill=ink, anchor="mm")


def supply_label():
    """84 x 38 mm, read from the board's side with the inlet to the right; the white strip carried the number."""
    k = 9
    im = art.Image.new("RGB", (84 * k, 38 * k), (44, 44, 50))
    d = art.ImageDraw.Draw(im)
    f, pale = li._font, (220, 220, 220)
    rows = (
        (3, 3, ("INPUT", "AC100-240V", "2.4-1.2A", "50/60Hz"), 2.1),
        (28, 11.6, ("NeXT Part No.1477", "Sony Model No. APS-21", "Sony Part No. 68-1120-51", "Made in Japan"), 1.75),
        (66, 2.6, ("DC OUTPUT", "+5V  7A", "+12V  4A", "-12V  3A"), 2.1),
    )
    for x, y, lines, mm in rows:
        for i, s in enumerate(lines):
            d.text((x * k, (y + i * mm * 1.5) * k), s, font=f(round(mm * 1.36 * k), False), fill=pale)
    cube = next_art.cube_white(round(7 * k))
    im.paste(cube, (round(38 * k), round(1.4 * k)), cube)
    marks(d, 4 * k, 17.4 * k, 6 * k, pale, ("ur", "tuv"))
    marks(d, 67 * k, 14.6 * k, 6 * k, pale, ("sa",))
    d.text((67 * k, 21.6 * k), "LEVEL 3", font=f(round(1.8 * k), False), fill=pale)
    d.rectangle((0, 26 * k, 80 * k, 38 * k), fill=(226, 226, 222))
    bars(d, 18 * k, 31 * k, 44 * k, 5.4 * k, 3)
    return im


def drive_labels():
    """Date strip and bar code on the diskette drive, 20 x 9 and 40 x 9 mm."""
    k = 9
    a = art.Image.new("RGB", (28 * k, 13 * k), (226, 226, 222))
    d = art.ImageDraw.Draw(a)
    d.text((14 * k, 6.5 * k), "9 1 0 3", font=li._font(round(4 * k), False), fill=(70, 70, 74), anchor="mm")
    b = art.Image.new("RGB", (40 * k, 9 * k), (226, 226, 222))
    bars(art.ImageDraw.Draw(b), 3 * k, 1.2 * k, 34 * k, 4.6 * k, 8, (96, 70, 72))
    return a, b


def disk_label():
    """Seagate ST1480N, 62 x 88 mm."""
    k = 8
    im = art.Image.new("RGB", (92 * k, 60 * k), (226, 227, 226))
    d = art.ImageDraw.Draw(im)
    f, ink = li._font, (40, 42, 58)
    d.ellipse((4 * k, 4 * k, 11 * k, 11 * k), outline=ink, width=9)
    d.arc((5.6 * k, 5.6 * k, 9.4 * k, 9.4 * k), 20, 300, fill=ink, width=8)
    d.text((13 * k, 3.6 * k), "Seagate", font=f(round(6 * k)), fill=ink)
    d.text((13 * k, 10.6 * k), "Seagate Technology, Inc.", font=f(round(2.3 * k), False), fill=ink)
    d.text((48 * k, 3.6 * k), "ST1480N", font=f(round(6.4 * k)), fill=ink)
    for i, s in enumerate(("P/N", "S/N", "MODEL")):
        y = (16 + i * 9) * k
        d.text((4 * k, y), s, font=f(round(2.6 * k), False), fill=ink)
        bars(d, 14 * k, y, 46 * k, 5.6 * k, 20 + i, ink)
    for i, s in enumerate(("+5 VDC   0.7 A", "+12 VDC  0.9 A", "DATE CODE 9122")):
        d.text((65 * k, (16 + i * 4) * k), s, font=f(round(2.2 * k), False), fill=ink)
    marks(d, 4 * k, 46 * k, 8 * k, ink, ("ur", "sa", "vde", "gs"))
    d.text((52 * k, 48 * k), "MADE IN SINGAPORE", font=f(round(2.8 * k)), fill=ink)
    d.text((52 * k, 52.4 * k), "CAUTION: STATIC SENSITIVE DEVICE", font=f(round(1.9 * k), False), fill=ink)
    return im


def seal():
    """Round sticker over a screw of the disk; its solid cuts the corners off."""
    im = art.Image.new("RGB", (120, 120), (206, 208, 208))
    d = art.ImageDraw.Draw(im)
    for i, s in enumerate(("WARRANTY", "VOID IF SEAL", "IS BROKEN")):
        d.text((60, 36 + i * 24), s, font=li._font(15), fill=(70, 72, 84), anchor="mm")
    return im


def cell_wrap():
    """Sleeve of the lithium cell unrolled: 53 round by 33.5 along."""
    im = art.Image.new("RGB", (268, 424), (234, 192, 34))
    d = art.ImageDraw.Draw(im)
    f, ink = li._font, (58, 44, 22)
    for i in range(2):
        y = 212 * i
        d.text((14, y + 14), "Panasonic", font=f(38), fill=(186, 40, 34))
        for j, (s, px) in enumerate(
            (("Lithium BATTERY", 24), ("BR-2/3A   3V", 30), ("MATSUSHITA ELECTRIC", 18), ("MADE IN JAPAN", 18))
        ):
            d.text((14, y + 62 + j * 34), s, font=f(px), fill=ink)
    return im


def flat_cable(n, tone, edge=None, words=None):
    """Ribbon of n wires, a tile along its length."""
    im = art.Image.new("RGB", (n * 8, 640 if words else 32), tone)
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle((i * 8, 0, i * 8 + 1, im.height), fill=nb.mix(tone, (0, 0, 0), 0.45))
        d.rectangle((i * 8 + 4, 0, i * 8 + 4, im.height), fill=nb.mix(tone, (255, 255, 255), 0.12))
    if edge:
        d.rectangle((0, 0, 6, im.height), fill=edge)
    for x, s in words or ():  # height on the strip, words across the wires
        t = art.text(s, "Nimbus Sans", 34, (206, 206, 202))
        im.paste(t, (40, x), t)
    return im


def shaving():
    """Louvres of the supply's lid, 4 slots in bright sheet."""
    im = art.Image.new("RGB", (32, 256), (196, 200, 200))
    d = art.ImageDraw.Draw(im)
    for x in range(32):
        v = round(30 + 150 * abs(x - 10) / 22)
        d.line((x, 6, x, 250), fill=(v, v, v + 2))
    return im


def artwork(a):
    galvanised(f"{a}/galv.png")
    sheet, shine = art.Image.new("RGB", SIZE, (40, 40, 40)), art.Image.new("L", SIZE, 0)
    big, metal = nb.board()
    sheet.paste(big, (8, 8))
    shine.paste(metal, (8, 8))
    W, H = SIZE
    out = {"board": (8 / W, 1 - (8 + big.height) / H, (8 + big.width) / W, 1 - 8 / H)}
    left = big.width + 8  # everything else fills the sheet beside the board
    at = art.Atlas(W - left, H, (40, 40, 40, 255), 8)

    def add(pic, metal=None):
        """Place on the sheet: (rect, pixel corner)."""
        r = at.add(pic.convert("RGBA"))
        x, y = left + round(r[0] * at.im.width), round((1 - r[3]) * H)
        if metal:
            shine.paste(metal, (x, y))
        return ((left + r[0] * at.im.width) / W, r[1], (left + r[2] * at.im.width) / W, r[3]), (x, y)

    date, code = drive_labels()
    pics = {"module": nb.module(), "supply": supply_label(), "cell": cell_wrap(), "board_under": nb.under(), "disk": disk_label(), "ribbon_floppy": flat_cable(34, (36, 36, 40), None, ((114, "1765X2-X2"), (166, "Q.I.S.  1491"))),
            "louvre": shaving(), "ribbon_disk": flat_cable(50, (150, 150, 158), (170, 40, 60)), "code": code, "date": date, "seal": seal()}  # fmt: skip
    for name, v in pics.items():
        out[name] = add(*v)[0] if isinstance(v, tuple) else add(v)[0]
    for name, (c, gloss) in COLOURS.items():
        r, (x, y) = add(art.Image.new("RGB", (24, 24), c))
        shine.paste(gloss, (x, y, x + 24, y + 24))
        u, v = 6 / W, 6 / H
        out[name] = (r[0] + u, r[1] + v, r[2] - u, r[3] - v)
    sheet.paste(at.im.convert("RGB"), (left, 0))
    sheet.save(f"{a}/next_inside.png")
    half = shine.resize((SIZE[0] // 2, SIZE[1] // 2), art.Image.LANCZOS)
    rough = half.point(lambda v: round(140 - v * 0.27))
    art.Image.merge("RGB", (art.Image.new("L", half.size, 255), rough, half)).save(f"{a}/next_shine.png")
    return {"inside": out}
