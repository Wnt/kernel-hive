"""Drawn chip prints and labels inside the NWS-3260 (art stage, no Blender).

Everything is drawn from the tables of nws3260_layout.py; photos were only looked at.  `nws_inside.png` holds chip tops,
labels and flat colours for bits.Kit; the circuit boards are in nws3260_board_art.py.  Serial, lot and asset numbers are left out.
"""

import math
import random

import art
from inside_art import (
    approvals,
    bars,
    contacts,
    grey_text,
    lines,
    pack,
    sheet,
    tight,
    top,
    zinc,
)

from machines import nws3260_art as shell_art
from machines import nws3260_board_art as board_art
from machines import nws3260_layout as lay

CREAM, PALE = (214, 200, 162), (224, 218, 200)
INK = (32, 32, 34)
EXTRA = {"plastic": (92, 95, 100), "cream": CREAM, "pale": PALE, "brown": (120, 78, 44), "steel": (152, 150, 146), "cast": (116, 113, 108), "clip": (196, 196, 186), "nylon": (222, 220, 210),
         "natural2": (216, 212, 176), "copper": (190, 116, 74), "bluecan": (34, 34, 98), "switch": (30, 66, 158), "lid": (206, 164, 84),
         "crystal": (138, 138, 132), "cer": (76, 66, 74), "purple": (84, 72, 66), "led": (222, 220, 200), "goldscrew": (184, 150, 70), "champ": (150, 143, 128)}  # fmt: skip


# --- chip tops and labels ----------------------------------------------------


def processor(side, name, rows, turn, k=12):
    """Ceramic pin grid with its gold lid and four pairs of gold pads."""
    im, d = sheet(side, side, k, (78, 68, 76))
    c, r = side / 2 * k, side * 0.215 * k
    g = art.Image.new("RGB", (round(2 * r), round(2 * r)), (208, 164, 84))
    q = art.ImageDraw.Draw(g)
    q.rectangle((5, 5, g.width - 6, g.height - 6), outline=(150, 110, 50), width=3)
    f = art.font("Times New Roman:italic", r * 1.0)
    q.text((r * 0.12, r * 0.02), "∫", font=f, fill=(52, 40, 26))
    lines(g, r * 0.62, r * 0.18, ["dt"], r * 0.36, (52, 40, 26), spec="Times New Roman:bold:italic")
    lines(g, r * 0.52, r * 0.74, rows, r * 0.24, (52, 40, 26), r * 1.36, 1.42)
    u, v = r * 1.62, r * 1.24
    q.polygon(
        [(u, v - r * 0.1), (u + r * 0.12, v + r * 0.1), (u - r * 0.12, v + r * 0.1)], outline=(52, 40, 26), width=3
    )
    im.paste(g.rotate(turn), (round(c - r), round(c - r)))
    for i in range(4):
        for s in (-1, 1):
            u, v = (c + s * 0.7 * k, c + (r + 2.6 * k) * (1 if i % 2 else -1))
            if i > 1:
                u, v = v, u
            p, h = (0.45 * k, 1.5 * k) if i < 2 else (1.5 * k, 0.45 * k)
            d.rectangle((u - p, v - h, u + p, v + h), fill=(204, 166, 92))
    return name, im


def seagate(k=11):
    """Drive label, 88 x 50 mm; lot and serial numbers are left out, and so are their bar codes."""
    im, d = sheet(80, 53, k, (226, 228, 230))
    t = tight("Seagate", 5.0 * k, INK, "Helvetica:bold:italic")
    im.paste(t, (13 * k, round(2.2 * k)), t)
    for i in range(3):
        d.arc(((4 + i * 2.2) * k, 3 * k, (8 + i * 2.2) * k, 7 * k), 60, 300, fill=INK, width=7)
    lines(im, 2.6 * k, 7.6 * k, ["Seagate Technology, Inc."], 2.4 * k, INK, spec="Courier")
    lines(im, 2.6 * k, 12.4 * k, ["MODEL NUMBER"], 1.7 * k, INK, spec="Courier")
    lines(im, 2.6 * k, 15.0 * k, ["ST1480N"], 4.2 * k, INK, spec="Courier:bold")
    lines(im, 2.6 * k, 22.4 * k, ["PART NUMBER"], 1.7 * k, INK, spec="Courier")
    t = bars(36 * k, 4.4 * k, 9)
    im.paste(t, (round(2.6 * k), round(25 * k)), t)
    lines(im, 7 * k, 30.4 * k, ["940002-030"], 2.4 * k, INK, spec="Courier")
    lines(im, 32 * k, 12.4 * k, ["LOT NUMBER"], 1.7 * k, INK, spec="Courier")
    lines(im, 42 * k, 22.4 * k, ["SERIAL NUMBER"], 1.7 * k, INK, spec="Courier")
    lines(im, 62 * k, 48.6 * k, ["MADE IN USA"], 1.7 * k, INK, spec="Courier")
    approvals(im, 40 * k, 3.4 * k, 5.4 * k, INK)
    d.rounded_rectangle((62 * k, 2.2 * k, 71 * k, 9 * k), 9, outline=INK, width=4)
    lines(im, 63.4 * k, 3.4 * k, ["GS"], 5 * k, INK, spec="Helvetica:bold")
    grey_text(d, 3 * k, 45.4 * k, 56 * k, 3, 1.7 * k, (70, 70, 74), 4)
    return im


def seal(k=12):
    im, d = sheet(11, 11, k, (26, 27, 30))
    d.ellipse((2, 2, im.width - 3, im.height - 3), fill=(206, 208, 212))
    for i, s in enumerate(("WARRANTY", "VOID", "IF SEAL IS", "BROKEN")):
        t = tight(s, 1.25 * k, INK, "Helvetica")
        im.paste(t, (round((im.width - t.width) / 2), round((2.5 + i * 1.7) * k)), t)
    return im.rotate(90)


def supply_label(k=14):
    im, d = sheet(50, 16, k, (222, 224, 226))
    s = shell_art.sony(round(3.0 * k), INK)
    im.paste(s, (2 * k, round(1.4 * k)), s)
    f = "Helvetica Neue"
    lines(im, 2 * k, 6.0 * k, ["MODEL NO:   1-413-548-12 (APS-09)", "SERIAL NO:"], 1.5 * k, INK, step=1.6, spec=f)
    lines(
        im,
        2 * k,
        10.9 * k,
        ["INPUT:         AC100-240V~, 1.2-0.5A", "                   50/60Hz"],
        1.5 * k,
        INK,
        step=1.5,
        spec=f,
    )
    lines(im, 38 * k, 11.6 * k, ["LEVEL 3"], 1.5 * k, INK, spec=f)
    d.ellipse((34 * k, 4 * k, 40.5 * k, 10.5 * k), outline=INK, width=4)
    d.polygon([(37.2 * k, 5 * k), (39.4 * k, 9 * k), (35 * k, 9 * k)], outline=INK, width=4)
    return im


def converter(k=14):
    im, d = sheet(22, 26, k, (28, 28, 30))
    r = art.Image.new("RGB", (26 * k, 22 * k), (28, 28, 30))
    q = art.ImageDraw.Draw(r)
    lines(r, 9 * k, 2.6 * k, ["TDK"], 5.4 * k, (222, 222, 218), spec="Helvetica:bold")
    for i in range(3):
        a = i * math.pi / 3
        c, s = 2.2 * k * math.cos(a), 2.2 * k * math.sin(a)
        q.line((5 * k - c, 5.4 * k - s, 5 * k + c, 5.4 * k + s), fill=(222, 222, 218), width=8)
    q.line((2 * k, 9.4 * k, 24 * k, 9.4 * k), fill=(222, 222, 218), width=4)
    lines(r, 3 * k, 10.6 * k, ["CE-0696"], 3.4 * k, (222, 222, 218), spec="Helvetica")
    q.rounded_rectangle((2 * k, 15 * k, 24 * k, 21 * k), 16, fill=(204, 206, 208))
    lines(r, 3 * k, 16.8 * k, ["Lot No.             JAPAN"], 1.6 * k, INK)
    im.paste(r.rotate(-90, expand=True), (0, 0))
    return im


def simm_socket(k=10):
    """Top of a cream 30-way socket: slot, springs on both sides, dark ends for the latches."""
    im, d = sheet(98, 6.3, k, CREAM)
    dark = (74, 66, 54)
    d.rectangle((9 * k, 2.9 * k, 87 * k, 3.7 * k), fill=dark)
    d.rectangle((3 * k, 2.4 * k, 8 * k, 4.2 * k), fill=(30, 28, 26))
    d.rectangle((90 * k, 2.4 * k, 95 * k, 4.2 * k), fill=(30, 28, 26))
    for i in range(30):
        x = (49 + (i - 14.5) * 2.54) * k
        d.rectangle(
            (x - 0.75 * k, 0.7 * k, x + 0.75 * k, 2.8 * k), fill=(236, 230, 212), outline=(150, 138, 112), width=2
        )
        for y in (0.9, 3.9):  # a dark slot beside every spring, on both sides of the long one
            d.rectangle((x + 0.75 * k, y * k, x + 1.5 * k, (y + 1.7) * k), fill=(92, 82, 66))
        d.rectangle((x - 0.2 * k, 3.7 * k, x + 0.2 * k, 5.4 * k), fill=(150, 138, 112))
    return im


def perforated(w, h, k=8, r=2.3, bg=(156, 160, 158)):
    im, d = sheet(w, h, k, bg)
    for j in range(3):
        y = h / 2 + (j - 1) * 5.8
        for i in range(-1, int(w / 7.4) + 1):
            x = 5 + i * 7.4 + (3.7 if j % 2 else 0)
            if 3 < x < w - 3:
                d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), fill=(26, 27, 28))
                d.arc(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), 20, 160, fill=(200, 204, 200), width=2)
    return im


def ribbon(n, k=10, bg=(178, 180, 182), first=(176, 40, 44)):
    im, d = sheet(20, n * 1.27, k, bg)
    for i in range(n):
        y = i * 1.27 * k
        d.line((0, y, im.width, y), fill=(126, 128, 132), width=2)
    d.rectangle((0, 0, im.width, 1.2 * k), fill=first)
    return im


def label(w, h, text, px, k=12, bg=(226, 226, 222), spec="Helvetica", turn=0):
    im, _ = sheet(w, h, k, bg)
    t = tight(text, px * k, INK, spec).rotate(turn, expand=True)
    im.paste(t, (round((im.width - t.width) / 2), round((im.height - t.height) / 2)), t)
    return im


def eprom(k=14):
    x, y, w, h = lay.EPROM
    im, d = sheet(w, h, k, (92, 72, 66))
    t = art.Image.new("RGB", (round(h * k), 14 * k), (92, 72, 66))
    lines(t, 0.8 * k, 2.4 * k, ["AMD", "Am27C010", "-155DC", "12.75V PGM"], 1.9 * k, (206, 200, 192))
    im.paste(t.rotate(-90, expand=True), (round(1.0 * k), 0))
    d.rounded_rectangle((17 * k, 1 * k, 33 * k, 12.4 * k), 16, fill=(214, 214, 212))
    t = art.Image.new("RGB", (15 * k, 10 * k), (214, 214, 212))
    lines(t, 2.4 * k, 0.5 * k, ["MPU-16", "Ver.2.0B", "1991 SONY"], 2.1 * k, INK, spec="Courier:bold")
    im.paste(t.rotate(180), (round(17.6 * k), round(1.7 * k)))
    d.ellipse((im.width - 1.4 * k, h / 2 * k - k, im.width + 1.2 * k, h / 2 * k + k), fill=(40, 34, 34))
    return im


def amd(side=24.1, k=13):
    im = top(side, side, [], 0, "plcc", k)
    d = art.ImageDraw.Draw(im)
    ink = (176, 176, 174)
    o = [(8.6, 3.6), (14.2, 3.6), (14.2, 11.4), (11.8, 9), (11.8, 6), (9.4, 6)]
    q = [(8.6, 6.8), (6, 9.2), (6, 12.2), (9.6, 12.2), (12, 9.8), (8.6, 9.8)]
    for p in (o, q):
        d.line([(x * k, y * k) for x, y in [*p, p[0]]], fill=ink, width=5)
    lines(im, 5.4 * k, 13.6 * k, ["AM7990JC/", "80", "© 1985 AMD"], 2.0 * k, ink)
    return im


def brushed(path, size=256):
    """Tile of brushed steel: fine lines along u, each with its own length and place. Repeats every 75 mm."""
    r = random.Random(7)
    im = art.Image.new("L", (size, size), 226)
    px = im.load()
    for y in range(size):
        base = r.uniform(-9, 9)
        for _ in range(5):
            a, n, d = r.randrange(size), r.randrange(40, size), r.uniform(-9, 9)
            for i in range(n):
                px[(a + i) % size, y] = round(226 + base + d)
    art.Image.merge("RGB", (im, im, im)).save(path)


def artwork(a):
    zinc(f"{a}/nws_zinc.png")
    brushed(f"{a}/nws_brushed.png")
    pics, seen = [], {}
    for ref, (q, kind, _, _, rows, turn) in (
        lay.CHIPS | lay.UNDER
    ).items():  # chips with the same print share a picture
        key = (q[2:], kind, tuple(rows or ["amd" if ref == "IC70" else ""]), turn)
        if key in seen:
            continue
        seen[key] = ref
        pics.append((ref, amd() if ref == "IC70" else top(q[2], q[3], rows, turn, kind, 11)))
    same = {
        ref: seen[(q[2:], kind, tuple(rows or ["amd" if ref == "IC70" else ""]), turn)]
        for ref, (q, kind, _, _, rows, turn) in (lay.CHIPS | lay.UNDER).items()
    }
    pics += [
        processor(39.8, "IC23", ["79R3000AE", "-25G175", "9050FP"], 0),
        processor(32.0, "IC25", ["79R3010AE", "-25G", "9104FP"], -90),
    ]
    for n, q in lay.OSC.items():
        pics.append((n, top(q[2], q[3], q[4], 180, "sov", 12)))
    pics.append(("delay", top(20.4, 7, ["DDU7F-20"], 180, "sov", 12)))
    im, d = sheet(32, 7, 14, (92, 72, 66))
    t = art.Image.new("RGB", (30 * 14, 6 * 14), (92, 72, 66))
    lines(t, 30, 4, ["AMD Am7992BDC", "051VHZ7"], 30, (196, 188, 180))
    im.paste(t.rotate(180), (14, 7))
    pics.append(("ic71", im))
    pics.append(("timer", top(32.4, 13.6, ["ST MK48T02B-25", "TIMEKEEPER RAM", "© MOSTEK 1989"], 180, "sov", 11)))
    pics.append(("eprom", eprom()))
    for ref, (_u, _v, n, rows) in lay.RSL["dips"].items():
        pics.append((ref, top(n * 1.27, 6.3, rows, 180, "sov", 14)))
    pics.append(("logic", top(18.6, 6.3, ["MC74HC00AN", "RRBM9040"], 0, "sov", 14)))
    pics.append(("soj", top(17.1, 7.6, ["HM514100JP8", "JAPAN 9108"], 0, "sov", 10)))
    pics += [
        ("hdd_type", seagate()),
        ("seal", seal()),
        ("psu_type", supply_label()),
        ("tdk", converter()),
        ("simm", simm_socket()),
    ]
    pics += [("perf", perforated(136, 22)), ("perfs", perforated(46, 22))]
    pics += [("rib34", ribbon(34)), ("rib50", ribbon(50)), ("rib40", ribbon(40))]
    pics.append(("fd_date", label(16, 30, "9012", 4.4, spec="Courier:bold", turn=90)))
    pics.append(("mb16", label(7.6, 19.6, "16MB", 4.8, turn=90)))
    pics.append(("trafo", label(10, 6, "230", 3.2)))
    pics.append(("trafo2", label(5, 14, "XE473", 2.6, turn=90, bg=(188, 188, 184))))
    pics.append(("din", contacts(76, 5.6, 25, 2.54, PALE, 3.4, (150, 138, 108), 9)))
    uv, rects = pack(pics, f"{a}/nws_inside.png", (3072, 1792), EXTRA)
    clear = art.Image.new("RGBA", (64, 64), (206, 188, 112, 46))
    clear.save(f"{a}/nws_clear.png")
    return {"in_uv": uv, "in": rects, "boards": board_art.boards(a), "same": same}
