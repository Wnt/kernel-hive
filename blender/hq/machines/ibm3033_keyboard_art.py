"""Drawn card, chip tops and labels inside the keyboard of the IBM 3278 (art stage, no Blender)."""

import art
from inside_art import PAD, Board, grey_text, lines, pack, sheet
from machines import ibm3033_inside_art as ia
from machines import ibm3033_keyboard_layout as lay

EXTRA = ia.EXTRA | {
    "purple": (96, 78, 134), "purplelid": (74, 66, 72), "yellow": (218, 178, 48), "green": (62, 142, 112), "bluebody": (120, 164, 190),
    "coil": (26, 50, 150), "cup": (196, 194, 186), "ceramic": (240, 238, 230), "drop": (52, 20, 18), "tubecap": (184, 180, 164), "jumper": (32, 74, 190),
    "module": (190, 190, 184),
}  # fmt: skip
COPPER, INK = (74, 156, 82), (222, 226, 214)


def card():
    """Green mask with lighter tracks; parts and pads from the layout."""
    k = 8
    _, _, w, h = lay.CARD
    b = Board(w, h, (26, 112, 58), lambda u, v: (u * k, v * k), 21, COPPER, k)
    b.fabric(90, dots=0.12)
    for u, v, pins in lay.DIP:
        for i in range(pins // 2):
            for s in (-1, 1):
                b.dot(u + s * 3.81, v + (i - (pins / 2 - 1) / 2) * 2.54, 0.9, PAD, (60, 62, 58))
    u, v = lay.PURPLE
    for i in range(20):
        for s in (-1, 1):
            b.dot(u + (i - 9.5) * 2.54, v + s * 7.62, 0.9, PAD, (60, 62, 58))
    for u, v, *_ in (*lay.TUBES, *((a, c) for a, c, _ in lay.RESISTORS)):
        for s in (-1, 1):
            b.dot(u + s * 7.6, v, 0.9, PAD)
    u, v, ln, _ = lay.EDGE
    for i in range(30):
        b.rect(u + (i - 14.5) * ln / 31, v - 7.6, 1.6, 2.4, fill=PAD)
    for s, u, v in (("KDA", 76, 22), ("GND", 90, 2.4), ("26", 74, 5), ("XTAL", 141, 25.4)):
        b.word(u, v, s, 1.9, 0, INK)
    return b.im


def module(rows, w, h):
    im, _ = sheet(w, h, 14, (190, 190, 184))
    lines(im, w * 1.6, h * 2.6, rows, h * 14 * 0.2, (58, 58, 60), w * 14 * 0.78, 1.35, "Helvetica:bold")
    return im


def strip(k=10):
    """Printed strip beside the card: seven tracks that turn down one after another at the right."""
    im, d = sheet(122, 7, k, (52, 68, 40))
    for i in range(7):
        y = (0.8 + i * 0.85) * k
        d.line((0, y, (120 - i * 1.2) * k, y), fill=(150, 146, 84), width=3)
        d.line(((120 - i * 1.2) * k, y, (120 - i * 1.2) * k, 7 * k), fill=(150, 146, 84), width=3)
    return im


def grey_label(w, h, seed):
    im, d = sheet(w, h, 12, (222, 212, 178))
    grey_text(d, 0.1 * w * 12, 0.2 * h * 12, 0.8 * w * 12, 2, 34, (70, 60, 40), seed)
    return im


def open_art(a):
    ia.gilt(f"{a}/ibm3033_gilt.png")
    ia.ia.zinc(f"{a}/ibm3033_zinc.png")
    ia.cloth(f"{a}/ibm3033_cloth.png")
    pics = [
        ("mod_a", module(["1754532", "IBM  9Z"], 25, 23)), ("mod_b", module(["IBM  14"], 11, 15)), ("strip", strip()),
        ("connlabel", ia.label(27, 9, ["PN 5188718", "EC 317626A"], (234, 228, 206))), ("cream_a", grey_label(30, 7, 3)), ("cream_b", grey_label(30, 7, 5)),
        ("dip16", ia.chip_top(("", ""))), ("dip8", ia.chip_top(("", ""), 10.4)),
    ]  # fmt: skip
    uv, rects = pack(pics, f"{a}/ibm3033_inside.png", (1400, 900), EXTRA)
    at = art.Atlas(2160, 420, bg=(40, 40, 42, 255), pad=6)
    boards = {"card": at.add(card())}
    for n, c in (("under", (30, 104, 56)), ("edge", (120, 134, 84))):
        q = at.add(art.Image.new("RGB", (20, 20), c))
        boards[n] = ((q[0] + q[2]) / 2, (q[1] + q[3]) / 2)
    at.im.convert("RGB").save(f"{a}/ibm3033_boards.png")
    return {"in_boards": boards, "in_uv": uv, "in_rects": rects}
