"""Printed matter of the ImageWriter: control panel, badge, rating plate, serial connector, the unprinted fan-fold paper, plain colours.

The words on the control panel and their places follow figure 1-8 of the manual, the badge a straight-on photo (Commons "Apple ImageWriter.jpg").
The small print of the rating plate cannot be read in any picture: only what the manual tells is written there, the rest is left out.
"""

import apple_art
import art
import bits
from machines import apple2e_marks as marks
from machines import imagewriter_layout as lay

GREY, WHITE, INK = (139, 131, 121), (236, 232, 220), (112, 105, 94)

MORE = {
    "steel": (186, 187, 184), "zinc": (158, 161, 160), "rubber": (30, 30, 32), "tyre": (44, 44, 47), "cass": (24, 24, 26), "cassedge": (40, 40, 43),
    "holder": (214, 208, 192), "holderlow": (184, 178, 162), "nylon": (228, 226, 216), "ring": (176, 38, 34), "fin": (42, 43, 47), "fintop": (66, 67, 72),
    "ribbon": (18, 18, 21), "hole": (12, 12, 13), "motor": (74, 77, 80), "winding": (150, 84, 48), "beige": (201, 191, 159), "paper": (240, 239, 233),
    "ruby": (206, 208, 204), "lam": (92, 94, 97), "tape": (186, 160, 70), "flat": (150, 153, 156), "insul": (222, 220, 212), "bronze": (170, 134, 84),
}  # fmt: skip


def panel(k=20):
    """See-through print over the beige plate."""
    w, h = lay.PANEL[2], lay.PANEL[3]
    im = art.Image.new("RGBA", (round(w * k), round(h * k)), (*GREY, 0))
    d = art.ImageDraw.Draw(im)

    def box(u0, v0, u1, v1):
        d.rectangle((u0 * w * k, (1 - v1) * h * k, u1 * w * k, (1 - v0) * h * k), fill=(*GREY, 255))

    def put(s, u, v, mm, ink, anchor="mm"):
        f = art.font("Helvetica:style=Bold", mm * k / 0.72)
        d.text((u * w * k, (1 - v) * h * k), s, font=f, fill=(*ink, 255), anchor=anchor)

    box(0.03, 0.665, 0.97, 0.985)
    box(0.05, 0.455, 0.95, 0.565)
    put("POWER", 0.245, 0.775, 1.5, WHITE)
    put("PAPER", 0.735, 0.786, 1.45, WHITE)
    put("ERROR", 0.735, 0.756, 1.45, WHITE)
    put("SELECT", 0.468, 0.512, 1.5, WHITE)
    put("LINE FEED", 0.50, 0.30, 1.55, INK, "rm")
    put("FORM FEED", 0.50, 0.115, 1.55, INK, "rm")
    return im


def rating(k=14):
    w, h = lay.PLATE[1] - lay.PLATE[0] - 2, lay.PLATE[3] - lay.PLATE[2] - 2
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (150, 146, 136))
    d = art.ImageDraw.Draw(im)
    ink = (38, 37, 35)
    d.rectangle((0, 0, im.width, 7.6 * k), fill=ink)
    marks.lockup(im, 4.2 * k, 3.1 * k, 2.3 * k, (228, 226, 218), "apple computer", 26 * k)
    for x, y, s, mm in ((5, 14, "ImageWriter", 2.1), (5, 18.4, "Model Number: A9M0303", 1.7), (5, 24, "120 V ~   60 Hz   180 W", 1.7)):
        marks.txt(d, x * k, y * k, s, mm * k, ink, "Helvetica")
    return im


def web(k=6):
    """One 11 inch page of fan-fold paper with its rows of holes, half an inch apart, and the lines of perforation."""
    w, h = lay.PAPER_W, lay.PAGE
    im = art.Image.new("RGB", (round(w * k), round(h * k)), MORE["paper"])
    d = art.ImageDraw.Draw(im)
    for i in range(22):
        for s in (-1, 1):
            x, y, r = (w / 2 + s * lay.HOLES / 2) * k, (6.35 + 12.7 * i) * k, 2.0 * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(58, 56, 54))
    dash = (206, 204, 197)
    for s in (0, 1):
        x = (12.7 + s * (w - 25.4)) * k
        for y in range(0, im.height, 12):
            d.line((x, y, x, y + 7), fill=dash, width=2)
    for x in range(0, im.width, 12):
        d.line((x, 2, x + 7, 2), fill=dash, width=3)
    return im


def fins(k=8, w=40, h=26, n=11):
    im = art.Image.new("RGB", (w * k, h * k), MORE["fin"])
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        x = (i + 0.5) * w * k / n
        d.rectangle((x - 1.1 * k, 0, x + 0.9 * k, h * k), fill=(10, 10, 11))
        d.line((x + 0.9 * k, 0, x + 0.9 * k, h * k), fill=MORE["fintop"], width=3)
    return im


def switches(k=16):
    """Two rows of eight small switches, red bodies as in the manual's figure 4-1 would read; colours are an ESTIMATE."""
    im = art.Image.new("RGB", (22 * k, 10 * k), (38, 70, 128))
    d = art.ImageDraw.Draw(im)
    for i in range(8):
        x = (2.1 + 2.54 * i) * k
        d.rectangle((x - 0.6 * k, 2.4 * k, x + 0.6 * k, 7.6 * k), fill=(20, 26, 44))
        y = (2.7 if i % 3 else 5.2) * k
        d.rectangle((x - 0.5 * k, y, x + 0.5 * k, y + 2.0 * k), fill=(232, 232, 226))
    return im


def artwork(a):
    out = {}
    dec = art.Atlas(2048, 2048)
    for n, im in (("panel", panel()), ("rating", rating().convert("RGBA")), ("badge", apple_art.rainbow(300)), ("cross", cross())):
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/iw_decals.png")
    sheet = art.Atlas(2048, 2048, bg=(30, 30, 31, 255))
    rects, patch = {}, {}
    for n, im in (("web", web()), ("fins", fins()), ("dip", switches())):
        rects[n] = [sheet.add(im), im.width / im.height]
    for n, c in (bits.PATCHES | MORE).items():
        r = sheet.add(art.Image.new("RGB", (18, 18), c))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    sheet.im.convert("RGB").save(f"{a}/iw_print.png")
    art.Image.new("RGB", (16, 16), (246, 245, 241)).save(f"{a}/iw_paper.png")
    out["iw"] = {"rects": rects, "patch": patch}
    return out


def cross(n=64):
    im = art.Image.new("RGBA", (n, n), (30, 30, 30, 0))
    d = art.ImageDraw.Draw(im)
    d.rectangle((n * 0.42, n * 0.08, n * 0.58, n * 0.92), fill=(30, 30, 30, 255))
    d.rectangle((n * 0.08, n * 0.42, n * 0.92, n * 0.58), fill=(30, 30, 30, 255))
    return im
