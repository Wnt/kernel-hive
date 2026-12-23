"""Drawn surfaces for the opened display console of the CDC 6600 (cdc6600_console_open.py). Sources: cdc6600.sources.md, "Inside"."""

import random

import art
import inside_art as ia
from art import Image
from machines import cdc6600_inside_art as ina

BOARD = (
    380.0,
    184.0,
)  # the high-voltage divider's insulating board, seen from the operator's right: front end at the left
PLATE = (480.0, 175.0)  # the 2000 V supply's plate, seen from the operator's left: front end at the right
CARD = (100.0, 78.0)


def sheet(w, h, k, bg):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, art.ImageDraw.Draw(im)


def words(im, k, items, ink, mm):
    for s, u, v in items:
        t = art.text(s, "Helvetica", mm * k * 1.35, ink, 1)
        im.paste(t, (round(u * im.width - t.width / 2), round(v * im.height - t.height / 2)), t)


def board(k=2.4):
    im, d = sheet(*BOARD, k, (212, 208, 192))
    r = random.Random(3)
    for _ in range(26):  # screws and terminals
        x, y = r.uniform(0.03, 0.97) * im.width, r.uniform(0.06, 0.94) * im.height
        d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(150, 146, 130), outline=(96, 92, 82))
    words(
        im,
        k,
        [
            ("C13", 0.18, 0.44),
            ("C12", 0.47, 0.25),
            ("R8", 0.35, 0.5),
            ("R7", 0.53, 0.6),
            ("R1", 0.03, 0.45),
            ("E5", 0.62, 0.3),
            ("E3", 0.6, 0.5),
            ("E10", 0.63, 0.44),
            ("R33", 0.66, 0.2),
            ("R4", 0.2, 0.8),
            ("E12", 0.27, 0.8),
            ("R9", 0.27, 0.9),
        ],
        (70, 66, 60),
        3.6,
    )
    return im


def plate(k=2.08):
    """Printed names on the bright plate of the 2000 V supply."""
    im, _ = sheet(*PLATE, k, (190, 190, 184))
    marks = [
        ("C1", 0.27, 0.3),
        ("C2", 0.2, 0.3),
        ("C3", 0.13, 0.3),
        ("C4", 0.06, 0.3),
        ("T2", 0.42, 0.32),
        ("L1", 0.56, 0.32),
        ("L2", 0.56, 0.62),
        ("T1", 0.73, 0.3),
        ("TB1", 0.9, 0.06),
        ("K1", 0.36, 0.2),
        ("K2", 0.47, 0.2),
        ("CAUTION", 0.5, 0.56),
        ("J1", 0.7, 0.2),
        ("J2", 0.75, 0.2),
    ]
    words(im, k, marks, (52, 50, 48), 4.0)
    return im


def card(k=4):
    """Component side of a preamplifier card: no photo shows more than the edges, so it stays plain."""
    im, d = sheet(*CARD, k, ina.OLIVE)
    r = random.Random(11)
    for _ in range(24):
        x, y = r.uniform(8, 88), r.uniform(6, 70)
        c = r.choice(((120, 98, 84), (150, 120, 70), (178, 178, 170), (60, 60, 66)))
        d.rectangle((x * k, y * k, (x + 7) * k, (y + 2.6) * k), fill=c)
        d.line(((x - 3) * k, (y + 1.3) * k, (x + 10) * k, (y + 1.3) * k), fill=(176, 180, 180), width=2)
    for i in range(16):
        d.rectangle((94 * k, (5 + 4.4 * i) * k, 100 * k, (7.4 + 4.4 * i) * k), fill=(196, 164, 88))
    return im


def holes(w=110, h=100, k=4):
    """Perforated steel over the focus amplifier."""
    im, d = sheet(w, h, k, (186, 186, 180))
    for j in range(12):
        for i in range(11):
            x, y = 14 + 8 * i + (4 if j % 2 else 0), 12 + 7 * j
            d.ellipse(((x - 2) * k, (y - 2) * k, (x + 2) * k, (y + 2) * k), fill=(30, 30, 32))
    return im


def label(rows, w=56, h=34, k=4, bg=(206, 202, 188)):
    im, d = sheet(w, h, k, bg)
    for i, s in enumerate(rows):
        t = art.text(s, "Helvetica:bold" if i == 0 else "Helvetica", (5.4 if i == 0 else 4.2) * k, (40, 40, 42), 1)
        im.paste(t, (round(im.width / 2 - t.width / 2), round((4 + 7.4 * i) * k)), t)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(120, 116, 104), width=2)
    return im


def artwork(a):
    pics = [
        ("board", board()),
        ("plate2", plate()),
        ("card", card()),
        ("holes", holes()),
        ("ps1", label(("HIGH VOLTAGE", "POWER SUPPLY", "22 KV"))),
        ("cap", label(("CAPACITOR", "HIGH VOLTAGE"), 40, 18, bg=(166, 156, 130))),
    ]
    size = (1024, 1792)
    flat = {n: c for n, (c, _, _) in ina.FLAT.items()} | {
        "paper": (166, 156, 130),
        "shield": (30, 30, 33),
        "glass": (58, 66, 62),
        "dag": (24, 24, 26),
        "phenolic": (58, 40, 32),
    }
    uv, rects = ia.pack(pics, f"{a}/cdc6600_console_inside.png", size, flat)
    shine = Image.new("RGB", size, (255, 140, 0))
    d = art.ImageDraw.Draw(shine)
    for n, (_, rough, metal) in (
        ina.FLAT | {"shield": (0, 0.34, 0.3), "glass": (0, 0.08, 0.0), "dag": (0, 0.7, 0.0)}
    ).items():
        x, y = uv[n][0] * size[0], (1 - uv[n][1]) * size[1]
        d.rectangle((x - 12, y - 12, x + 12, y + 12), fill=(255, round(rough * 255), round(metal * 255)))
    shine.save(f"{a}/cdc6600_console_shine.png")
    im = Image.open(f"{a}/cdc6600_print.png").convert("RGB")
    im.paste((60, 58, 60), (0, 0, 1166, 2362))  # the wiring of the chassis and the dials belong to the central computer
    im.paste((60, 58, 60), (1166, 300, im.width, 742))
    im.resize((1536, 2304), Image.LANCZOS).save(f"{a}/cdc6600_open_print.png")
    return {"in_uv": uv, "in_rects": rects}
