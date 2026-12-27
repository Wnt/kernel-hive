"""Artwork of the CM-2's boards: the bare processor board and sequencer board, the tops of their chips, the ends of the memory chips.
Lettering is what can be read in the photos (cm2.sources.md); lot numbers and dates are left out, unread chips stay blank."""

import random

from art import Image, ImageDraw
from machines import cm2_art as prints
from machines import cm2_board_layout as b

FLAT = {
    "olive": ("#8a7a3c", 0.5, 0.0), "olive_dark": ("#4a4220", 0.55, 0.0), "green": ("#5f9a80", 0.5, 0.0), "green_dark": ("#1d4636", 0.55, 0.0),
    "chip": ("#29292b", 0.55, 0.0), "socket": ("#18181a", 0.5, 0.0), "pin": ("#c4c3bb", 0.3, 0.85), "hole": ("#050506", 0.9, 0.0),
    "purple": ("#6a5a78", 0.45, 0.0), "ceramic": ("#1f1e24", 0.4, 0.0), "gold": ("#c89c3a", 0.26, 0.85), "goldpin": ("#c9a24a", 0.3, 0.85),
    "pack": ("#c98a22", 0.45, 0.0), "bead": ("#d0a72c", 0.45, 0.0), "silver": ("#bdbcb6", 0.3, 0.7), "can": ("#cfccc0", 0.35, 0.5),
    "canlid": ("#85837b", 0.3, 0.7), "rod": ("#17161a", 0.35, 0.0), "clamp": ("#202022", 0.5, 0.0), "screw": ("#b9b7ae", 0.3, 0.8),
    "amp": ("#4b3a33", 0.45, 0.0), "bar": ("#37323f", 0.4, 0.1), "paper": ("#dcdad2", 0.7, 0.0), "card": ("#35694b", 0.5, 0.0),
    "lens": ("#8c1a18", 0.25, 0.0), "wire": ("#3f9a56", 0.5, 0.0), "cable": ("#1a1a1b", 0.5, 0.0),
}  # fmt: skip
MASK, DARK, LIGHT, PAD = (104, 85, 34), (80, 65, 27), (128, 106, 48), (196, 192, 176)
SILK = (214, 208, 186)


def _sheet(k, mask, dark, light, seed):
    im = Image.new("RGB", (round(b.W * k), round(b.D * k)), mask)
    d = ImageDraw.Draw(im)
    rnd = random.Random(seed)
    w = max(1, round(0.28 * k))

    def line(x0, y0, x1, y1, c):
        d.line((x0 * k, (b.D - y0) * k, x1 * k, (b.D - y1) * k), fill=c, width=w)

    for _ in range(420):  # bundles of parallel traces, as they run between the rows of pins
        n, x, y, ln = rnd.randint(2, 7), rnd.uniform(18, b.W - 60), rnd.uniform(16, b.D - 40), rnd.uniform(12, 90)
        c = dark if rnd.random() < 0.55 else light
        flat = rnd.random() < 0.55
        for i in range(n):
            q = i * 0.85
            if flat:
                e = min(x + ln + q, b.W - 18)
                line(x + q, y + q, e, y + q, c)
                line(e, y + q, e, min(y + q + 6, b.D - 14), c)
            else:
                line(x + q, y, x + q, min(y + ln, b.D - 14), c)
    for _ in range(1500):  # holes with their rings
        x, y = 18 + 1.27 * rnd.randint(0, 338), 16 + 1.27 * rnd.randint(0, 290)
        d.ellipse(
            ((x - 0.45) * k, (b.D - y - 0.45) * k, (x + 0.45) * k, (b.D - y + 0.45) * k),
            fill=PAD if rnd.random() < 0.3 else light,
        )
    return im, d


def _pads(d, k, x, y, n, half, along=True, silk=None):
    """Two rows of n solder pads round (x, y) mm, `half` from the middle."""
    y = b.D - y
    for i in range(n):
        q = (i - (n - 1) / 2) * 2.54
        for s in (-1, 1):
            px, py = (x + q, y + s * half) if along else (x + s * half, y + q)
            d.ellipse(((px - 0.8) * k, (py - 0.8) * k, (px + 0.8) * k, (py + 0.8) * k), fill=PAD)
    if silk:
        w, h = (n * 1.27 + 0.8, half - 1.2) if along else (half - 1.2, n * 1.27 + 0.8)
        d.rectangle(((x - w) * k, (y - h) * k, (x + w) * k, (y + h) * k), outline=silk)


def _field(d, k, x, y, size, n, open_=0):
    """Square field of n x n holes, without the middle `open_`."""
    y = b.D - y
    d.rectangle(((x - size / 2) * k, (y - size / 2) * k, (x + size / 2) * k, (y + size / 2) * k), outline=SILK)
    for i in range(n):
        for j in range(n):
            if min(i, j, n - 1 - i, n - 1 - j) < (n - open_) / 2:
                px, py = x + (i - (n - 1) / 2) * 2.54, y + (j - (n - 1) / 2) * 2.54
                d.ellipse(((px - 0.7) * k, (py - 0.7) * k, (px + 0.7) * k, (py + 0.7) * k), fill=PAD)
                d.ellipse(((px - 0.3) * k, (py - 0.3) * k, (px + 0.3) * k, (py + 0.3) * k), fill=(20, 18, 12))


def _margins(im, d, k):
    """Bare margins at both ends with the numbers 1 to 36, as printed on the real board; the lamps' letters at the front."""
    for x0, x1, turn, tx in ((0, 14, 90, 4), (b.W - 14, b.W, 90, b.W - 5)):
        d.rectangle((x0 * k, 0, x1 * k, b.D * k), fill=(140, 112, 46))
        for i in range(36):
            y = 24 + i * 10.35
            t = Image.new("L", (round(7 * k), round(5 * k)), 0)
            ImageDraw.Draw(t).text(
                (3.5 * k, 2.5 * k), str(i + 1), font=prints.font("Barlow-Medium.ttf", 4.6 * k), fill=255, anchor="mm"
            )
            t = t.rotate(turn, expand=True)
            im.paste(
                Image.new("RGB", t.size, SILK), (round(tx * k - t.width / 2), round((b.D - y) * k - t.height / 2)), t
            )
    d.rectangle((14 * k, (b.D - 17) * k, (b.W - 14) * k, b.D * k), fill=(138, 116, 48))
    f = prints.font("Barlow-Medium.ttf", 3.6 * k)
    for r in range(32):
        x = b.W / 2 + (r - 15.5) * 12.7
        d.rectangle(((x - 4.5) * k, (b.D - 9.5) * k, (x + 4.5) * k, (b.D - 6) * k), outline=SILK)
        if r % 2:
            d.text(((x - 6.35) * k, (b.D - 3.4) * k), "ABCDEFGHJKLMNPRT"[15 - r // 2], font=f, fill=SILK, anchor="mm")


def processor(k=3.0):
    im, d = _sheet(k, MASK, DARK, LIGHT, 7)
    for _, x, y, w, h in b.logic():
        cx, cy, bw, bh = b.place(x, y, w, h)
        along = bw > bh
        _pads(d, k, cx, cy, round(max(bw, bh) / 2.54), 3.81, along)
    for _, x, y, w, h in b.WIDE:
        cx, cy, bw, _ = b.place(x, y, w, h)
        _pads(d, k, cx, cy, 14, 7.62)
    for x, y in ((664.5, 354.5), (735.5, 377.5)):  # two places without a chip, as in the photo
        cx, cy, *_ = b.place(x, y, 62, 14)
        _pads(d, k, cx, cy, 12, 3.81, True, SILK)
    for col, top, vlsi, _ in b.GROUPS:
        for c in range(4):
            cx, cy, *_ = b.place(b.COLS[col] + b.CERAMIC_STEP * c, top, b.CERAMIC, b.CERAMIC)
            _field(d, k, cx, cy, 34, 13, 7)
            cx, cy, *_ = b.place(b.COLS[col] + 6 + b.SOCKET_STEP * c, vlsi, b.SOCKET, b.SOCKET)
            _field(d, k, cx, cy, 29, 11, 7)
    for c in b.CONNECTORS:
        for r in range(4):
            for i in range(b.PINS):
                x, y = b.W / 2 + c + (i - (b.PINS - 1) / 2) * 2.54, b.D - 9.5 - 2.54 * r
                d.ellipse(((x - 0.7) * k, (b.D - y - 0.7) * k, (x + 0.7) * k, (b.D - y + 0.7) * k), fill=PAD)
    _margins(im, d, k)
    return im


def sequencer(k=2.4):
    """The green board: its mask is seen, its wiring is drawn freely."""
    im, d = _sheet(k, (36, 98, 74), (27, 78, 58), (58, 124, 96), 11)
    for x, y, _ in b.sequencer_logic():
        _pads(d, k, x, y, 12, 3.81, True, (150, 190, 170))
    for x, y in b.SEQ_GRIDS:
        _field(d, k, x, y, 38, 14, 8)
    return im


def _label(lines, w=280, h=62, body=(41, 41, 43), ink=(196, 196, 190), size=20, notch=True):
    im = Image.new("RGB", (w, h), body)
    d = ImageDraw.Draw(im)
    f = prints.font("Barlow-Medium.ttf", size)
    for i, s in enumerate(lines):
        d.text((w * 0.14, h / 2 + (i - (len(lines) - 1) / 2) * size * 1.05), s, font=f, fill=ink, anchor="lm")
    if notch:
        d.pieslice((-h * 0.14, h * 0.36, h * 0.14, h * 0.64), -90, 90, fill=(20, 20, 21))
        d.ellipse((w * 0.05, h * 0.68, w * 0.05 + 7, h * 0.68 + 7), fill=(24, 24, 25))
    return im


def _plcc(lines, s=250):
    """Processor chip in its socket from above: contacts all round, the chip in the middle."""
    im = Image.new("RGB", (s, s), (24, 24, 26))
    d = ImageDraw.Draw(im)
    for i in range(21):
        q = s * (0.14 + 0.72 * i / 20)
        for a, c in ((0.045, 0.1), (0.9, 0.955)):
            d.rectangle((q - 3, s * a, q + 3, s * c), fill=(150, 150, 146))
            d.rectangle((s * a, q - 3, s * c, q + 3), fill=(150, 150, 146))
    e = s * 0.115
    d.rectangle((e, e, s - e, s - e), fill=(46, 47, 50))
    d.polygon(((e, e), (e + 16, e), (e, e + 16)), fill=(24, 24, 26))
    d.ellipse((s / 2 - 4, e + 9, s / 2 + 4, e + 17), fill=(28, 28, 30))
    d.text(
        (s * 0.5, s * 0.41), lines[0], font=prints.font("BarlowSemi-Medium.ttf", 40), fill=(188, 189, 186), anchor="mm"
    )
    d.ellipse((s * 0.2, s * 0.345, s * 0.2 + 30, s * 0.345 + 30), outline=(188, 189, 186), width=3)
    d.line(
        (s * 0.2 + 7, s * 0.345 + 8, s * 0.2 + 15, s * 0.345 + 23, s * 0.2 + 23, s * 0.345 + 8),
        fill=(188, 189, 186),
        width=3,
    )
    for i, t in enumerate(lines[1:]):
        d.text(
            (s * 0.27, s * (0.6 + 0.1 * i)),
            t,
            font=prints.font("Barlow-Medium.ttf", 21),
            fill=(164, 165, 162),
            anchor="lm",
        )
    return im


def _weitek(s=190):
    im = Image.new("RGB", (s, s), (200, 156, 58))
    d = ImageDraw.Draw(im)
    rnd = random.Random(2)
    for _ in range(900):
        x, y = rnd.uniform(0, s), rnd.uniform(0, s)
        d.line((x, y, x + rnd.uniform(-9, 9), y + 1), fill=rnd.choice(((210, 168, 72), (190, 146, 50))))
    ink = (74, 56, 18)
    d.text((s * 0.12, s * 0.17), "WEITEK", font=prints.font("BarlowSemi-Medium.ttf", 29), fill=ink, anchor="lm")
    d.line((s * 0.66, s * 0.3, s * 0.86, s * 0.3, s * 0.86, s * 0.09, s * 0.66, s * 0.3), fill=ink, width=3)
    for i, t in enumerate(("3132", "100-GCU")):
        d.text((s * 0.15, s * (0.5 + 0.13 * i)), t, font=prints.font("Barlow-Medium.ttf", 23), fill=ink, anchor="lm")
    return im


def _sprint(s=130):
    im = Image.new("RGB", (s, s), (38, 37, 45))
    d = ImageDraw.Draw(im)
    d.rectangle((3, 3, s - 4, s - 4), outline=(78, 76, 90), width=2)
    for i, t in enumerate(("L1A3034", "SPRINT E")):
        d.text(
            (s / 2, s * (0.38 + 0.2 * i)),
            t,
            font=prints.font("Barlow-Medium.ttf", 23),
            fill=(190, 190, 194),
            anchor="mm",
        )
    return im


def _memory(w=150, h=66, pins=9):
    """Memory chip on edge: body with a row of pins along both long sides."""
    im = Image.new("RGB", (w, h), (34, 34, 36))
    d = ImageDraw.Draw(im)
    for i in range(pins):
        x = w * (i + 0.5) / pins
        for a, c in ((0, 0.16), (0.84, 1)):
            d.rectangle((x - 3.5, h * a, x + 3.5, h * c), fill=(196, 196, 188))
    d.rectangle((w * 0.02, h * 0.2, w * 0.98, h * 0.8), fill=(44, 44, 46))
    return im


def _holder(w=34, h=50):
    """Front of one lamp holder."""
    im = Image.new("RGB", (w, h), (20, 20, 22))
    d = ImageDraw.Draw(im)
    d.rectangle((1, 1, w - 2, h - 2), outline=(52, 52, 56))
    return im


def labels():
    rom = _label((), 300, 116, notch=True)
    d = ImageDraw.Draw(rom)
    d.rounded_rectangle((62, 18, 234, 98), 6, fill=(222, 220, 212))
    d.text((148, 58), "MCLK-RE01", font=prints.font("Barlow-Medium.ttf", 30), fill=(70, 70, 72), anchor="mm")
    chips = {
        "am29833": _label(("AM29833PC",), size=27), "am29821": _label(("AM29821APC",), size=27), "am29827": _label(("AM29827APC",), size=27),
        "als841": _label(("SN74ALS841NT",), size=25), "pal20": _label(("PAL20R4ACNS",), size=25), "pldc": _label(("PLDC20G10-35PC",), size=24),
        "blank": _label(()), "wide": _label((), 300, 116), "rom": rom, "small": _label((), 170, 62),
        "delay": _label(("DATATRONIC", "DLA707"), 170, 84, (30, 30, 32), size=24, notch=False),
        "plcc": _plcc(("VLSI", "VC2926-0001")), "weitek": _weitek(), "sprint": _sprint(), "memory": _memory(), "holder": _holder(),
    }  # fmt: skip
    return {n: (im, 0.55, 0.0) for n, im in chips.items()} | {
        "weitek": (chips["weitek"], 0.3, 0.8),
        "sprint": (chips["sprint"], 0.35, 0.1),
    }


def artwork(a):
    pics = {"board": (processor(), 0.45, 0.0), "uc": (sequencer(), 0.42, 0.0), **labels()}
    return {"boards": prints.sheet(a, "cm2_board", FLAT, pics, (2560, 1664))}
