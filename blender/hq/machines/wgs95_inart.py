"""Printed matter for the inside of the Workgroup Server 95: logic board, PDS card, chip tops, connector faces, labels. One opaque
atlas, `wgs95_inside.png`, serves every inner part. The boards are drawn from wgs95_layout.py in the frame of the photo (u right,
v down). Labels are set anew from the wording in the photos, without serial numbers. Common faces come from quadra800_inart.py."""

import math
import random

import art
from machines import quadra800_inart as q8
from machines import quadra800_labels as q8l
from machines import wgs95_layout as lay
from machines.ibm5160_open_art import mix, pack

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

FONT, BOLD = "Nimbus Sans", "Nimbus Sans:bold"
MASK, COPPER, SILK, TIN = (14, 72, 54), (52, 112, 66), (214, 222, 212), (182, 186, 180)
COLOURS = {**q8.COLOURS, "crystal2": (74, 72, 70), "red2": (196, 34, 34), "cream": (232, 222, 200), "nylonwhite": (232, 230, 222), "socketgrey": (70, 74, 84), "handle": (226, 206, 160), "brass": (190, 146, 88), "purple": (112, 60, 130), "velcro": (24, 24, 26), "edge": (112, 128, 90)}  # fmt: skip


def through():
    """(u, v) of every soldered pin that goes through the board."""
    for u in lay.DRAM_U:
        for v0, v1 in lay.DRAM_V:
            for i in range(30):
                yield u + (1.27 if i % 2 else -1.27), v0 + 9.6 + (v1 - v0 - 19.2) * i / 29
    u0, v0, u1, v1 = lay.ROM
    for i in range(32):
        for s in (2.2, 4.8):
            yield u0 + s, v0 + 8 + (v1 - v0 - 16) * i / 31
    for u0, v0, u1, _v1 in lay.VRAM:
        for i in range(34):
            for s in (2.2, 4.8):
                yield u0 + 8 + (u1 - u0 - 16) * i / 33, v0 + s
    for u0, v0, u1, v1 in lay.NUBUS:
        for i in range(32):
            for j in (-2.54, 0, 2.54):
                yield (u0 + u1) / 2 + (i - 15.5) * 2.54, (v0 + v1) / 2 + j
    u0, v0, u1, v1 = lay.PDS
    for i in range(70):
        for s in (-1.9, 1.9):
            yield (u0 + u1) / 2 + (i - 34.5) * 1.27, (v0 + v1) / 2 + s
    u0, v0, u1, v1 = lay.CPU
    for i in range(18):
        for j in range(18):
            if min(i, j, 17 - i, 17 - j) < 4:
                yield (u0 + u1) / 2 + (i - 8.5) * 2.54, (v0 + v1) / 2 + (j - 8.5) * 2.54
    for (u0, v0, u1, v1), n, lying in ((lay.FLOPPY, 10, True), (lay.SCSI, 25, True), (lay.REARSCSI, 25, False)):
        for i in range(n):
            for s in (-1.27, 1.27):
                a = (i - (n - 1) / 2) * 2.54
                yield ((u0 + u1) / 2 + a, (v0 + v1) / 2 + s) if lying else ((u0 + u1) / 2 + s, (v0 + v1) / 2 + a)
    u0, v0, u1, v1 = lay.POWER
    for i in range(12):
        for s in (-2.1, 2.1):
            yield (u0 + u1) / 2 + (i - 5.5) * 4.2, (v0 + v1) / 2 + s


def outline(k, pts, base):
    im = Image.new("RGB", (round(max(p[0] for p in pts) * k), round(max(p[1] for p in pts) * k)), base)
    return im, ImageDraw.Draw(im)


def tracks(d, k, rng, marks, base, n, back):
    """Single tracks from pad to pad: along, 45 degrees, across."""
    for _ in range(n):
        x0, y0 = rng.choice(marks)
        near = [p for p in rng.sample(marks, 50) if 5 < abs(p[0] - x0) + abs(p[1] - y0) < 60]
        if not near:
            continue
        x1, y1 = rng.choice(near)
        c = min(abs(x1 - x0), abs(y1 - y0), 6.0)
        sx, sy = math.copysign(1, x1 - x0), math.copysign(1, y1 - y0)
        pts = (
            [(x0, y0), (x1 - sx * c, y0), (x1, y0 + sy * c), (x1, y1)]
            if (rng.random() < 0.65) != back
            else [(x0, y0), (x0, y1 - sy * c), (x0 + sx * c, y1), (x1, y1)]
        )
        d.line(
            [(x * k, y * k) for x, y in pts],
            fill=mix(base, COPPER, rng.uniform(0.3, 0.75)),
            width=max(1, round(0.3 * k)),
        )


def holes(d, k, rng, w, h, n):
    for _ in range(n):
        x, y, r = rng.uniform(3, w - 3) * k, rng.uniform(3, h - 3) * k, 0.36 * k
        d.ellipse((x - r, y - r, x + r, y + r), fill=(128, 146, 126))


def specks(d, k, rng, box, n):
    """Tiny resistors and capacitors, too many and too small to be modelled: a dark body between two bright ends."""
    x0, y0, x1, y1 = box
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        a, b = (1.0, 0.5) if rng.random() < 0.6 else (0.5, 1.0)
        d.rectangle(((x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k), fill=TIN)
        a, b = a * (0.5 if a > b else 1), b * (0.5 if b > a else 1)
        d.rectangle(
            ((x - a) * k, (y - b) * k, (x + a) * k, (y + b) * k),
            fill=rng.choice(((40, 40, 44), (120, 92, 70), (88, 70, 58))),
        )


def solder(d, k, chips, small):
    def pad(u, v, a, b):
        d.rectangle(((u - a / 2) * k, (v - b / 2) * k, (u + a / 2) * k, (v + b / 2) * k), fill=TIN)

    for c in chips:
        for u, v, way, p in q8.chip_pins(c):
            pad(u, v, *((2.2, p * 0.55) if way == "u" else (p * 0.55, 2.2)))
    for _c, u, v, a, b, _h in small:
        for s in (-1, 1):
            if a >= b:
                pad(u + s * a / 2, v, 1.7, b + 0.5)
            else:
                pad(u, v + s * b / 2, a + 0.5, 1.7)


def frames(d, k, boxes):
    for u0, v0, u1, v1 in boxes:
        d.rectangle(
            ((u0 - 0.9) * k, (v0 - 0.9) * k, (u1 + 0.9) * k, (v1 + 0.9) * k),
            outline=mix(MASK, SILK, 0.75),
            width=max(1, round(0.16 * k)),
        )


def board(back=False, k=6.0):
    base = mix(MASK, (0, 0, 0), 0.12) if back else MASK
    im, d = outline(k, lay.OUTLINE, base)
    rng = random.Random(950 + back)
    pins = list(through())
    lit = mix(base, COPPER, 0.75)
    if not back:
        for n, pitch, *pts in lay.TRACKS:
            q8.track(d, k, n, pitch, *pts, col=lit)
    marks = pins + [(u, v) for c in lay.CHIPS for u, v, *_ in q8.chip_pins(c)]
    tracks(d, k, rng, marks, base, 760 if not back else 520, back)
    holes(d, k, rng, lay.W, lay.H, 1100)
    r = (0.72 if back else 0.55) * k
    for x, y in pins:
        d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=TIN if back else (150, 156, 146))
    if back:
        for box, n in (((60, 60, 250, 280), 90), ((250, 60, 400, 290), 150), ((360, 6, 400, 60), 40)):
            specks(d, k, rng, box, n)
    else:
        for box, n in (((361, 175, 392, 292), 150), ((336, 100, 374, 128), 16), ((364, 86, 380, 98), 14), ((266, 100, 316, 128), 26), ((126, 16, 166, 34), 14), ((262, 162, 330, 174), 10), ((110, 196, 118, 268), 24), ((288, 104, 314, 128), 14)):  # fmt: skip
            specks(d, k, rng, box, n)
        solder(d, k, lay.CHIPS, lay.SMALL)
        frames(
            d,
            k,
            [c[1:5] for c in lay.CHIPS if c[6] and c[7]]
            + [
                lay.ROM,
                *lay.VRAM,
                *lay.NUBUS,
                lay.PDS,
                lay.FLOPPY,
                lay.SCSI,
                lay.POWER,
                lay.BATTERY,
                *lay.SWITCHES,
                lay.KEYSWITCH,
                lay.AUDIO,
                lay.SPEAKER,
            ],
        )
        for s, u, v, mm, turn in lay.SILK:
            q8.put(im, k, u, v, s, mm, SILK, turn, BOLD if mm > 2 else FONT)
        for u in (4.2, 41, 60.4, 62.6):
            d.line((u * k, 170 * k, u * k, 184 * k), fill=SILK, width=max(1, round(0.4 * k)))
        for u0, u1 in ((212, 222), (225, 230)):
            d.rectangle((u0 * k, 282.6 * k, u1 * k, 286.4 * k), fill=(236, 232, 214))
        u0, v0, u1, v1 = lay.STICKER  # barcode label, its number left out
        d.rectangle((u0 * k, v0 * k, u1 * k, v1 * k), fill=(226, 170, 52))
        for i in range(46):
            x = (u0 + 6 + i * 0.7 + rng.uniform(0, 0.3)) * k
            d.line((x, (v0 + 1.4) * k, x, (v1 - 1) * k), fill=(60, 44, 20), width=1 + (i % 3 == 0))
    punch(d, k)
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


def punch(d, k):
    for u, v, q in lay.HOLES:
        ring = q + 1.4
        d.ellipse(((u - ring) * k, (v - ring) * k, (u + ring) * k, (v + ring) * k), fill=(150, 180, 150))
        d.ellipse(((u - q) * k, (v - q) * k, (u + q) * k, (v + q) * k), fill=(12, 14, 13))
    for u, v, a, b in lay.SLOTS:
        for g, col in ((1.0, (34, 124, 84)), (0, (12, 14, 13))):
            d.rounded_rectangle(
                ((u - a / 2 - g) * k, (v - b / 2 - g) * k, (u + a / 2 + g) * k, (v + b / 2 + g) * k),
                (b / 2) * k,
                fill=col,
            )


def flip(c):
    """Card tables count h upwards; pictures count down."""
    return (c[0], c[1], lay.CH - c[4], c[3], lay.CH - c[2], *c[5:])


def card(back=False, k=7.0):
    """The PDS card. Only its outline, sockets and connectors are known; chips and tracks are an estimate and carry no print."""
    im, d = outline(k, [(p[0], p[1]) for p in lay.CARD_OUTLINE], mix(MASK, (0, 0, 0), 0.1 if back else 0))
    rng = random.Random(95 + back)
    chips = [flip(c) for c in lay.CARD_CHIPS]
    small = [(c, u, lay.CH - v, a, b, h) for c, u, v, a, b, h in lay.CARD_SMALL]
    pins = []
    for u0, h0, u1, _h1 in lay.CARD_SCSI:
        pins += [((u0 + u1) / 2 + (i - 12) * 2.54, lay.CH - h0 - 4 - s) for i in range(25) for s in (0, 2.54)]
    for _n, u0, h0, u1, _h1 in lay.CARD_SIMMS:
        pins += [(u0 + 8 + (u1 - u0 - 16) * i / 35, lay.CH - h0 - 4 - s) for i in range(36) for s in (0, 2.54)]
    u0, _a, u1, _b = lay.CARD_PDS
    pins += [((u0 + u1) / 2 + (i - 34.5) * 1.27, lay.CH - 5 - s) for i in range(70) for s in (0, 1.9)]
    base = MASK
    tracks(d, k, rng, pins + [(u, v) for c in chips for u, v, *_ in q8.chip_pins(c)], base, 420, back)
    holes(d, k, rng, lay.CW, lay.CH, 420)
    r = 0.55 * k
    for x, y in pins:
        d.ellipse((x * k - r, y * k - r, x * k + r, y * k + r), fill=TIN)
    if back:
        specks(d, k, rng, (14, 14, 290, 130), 70)
        return im.transpose(Image.FLIP_LEFT_RIGHT)
    solder(d, k, chips, small)
    frames(d, k, [c[1:5] for c in chips])
    for (_n, u0, _h0, _u1, h1), s in zip(lay.CARD_SIMMS, ("TAG SIMM", "128K SRAM SIMM", "256K SRAM SIMM"), strict=True):
        q8.put(im, k, u0 + 22, lay.CH - h1 - 2.4, s, 1.8)
    return im


def socket30(k=9):
    """30-pin memory socket from above."""
    ln = lay.DRAM_V[0][1] - lay.DRAM_V[0][0]
    im = Image.new("RGB", (round(ln * k), 8 * k), COLOURS["socketgrey"])
    d = ImageDraw.Draw(im)
    d.rectangle((6 * k, 3.0 * k, (ln - 6) * k, 5.0 * k), fill=(12, 12, 14))
    for i in range(30):
        x = (ln / 2 + (i - 14.5) * 2.54) * k
        for y in (1.6, 5.2):
            d.rectangle((x - 0.5 * k, y * k, x + 0.5 * k, (y + 1.2) * k), fill=(190, 190, 188))
    return im


def creamsocket(ln, k=8):
    im = Image.new("RGB", (round(ln * k), round(7.2 * k)), COLOURS["cream"])
    d = ImageDraw.Draw(im)
    d.rectangle((7 * k, 2.8 * k, (ln - 7) * k, 4.4 * k), fill=(96, 86, 70))
    n = int((ln - 16) / 1.27)
    for i in range(n):
        x = (8 + (ln - 16) * (i + 0.5) / n) * k
        for y in (1.2, 4.8):
            d.rectangle((x - 0.3 * k, y * k, x + 0.3 * k, (y + 1.1) * k), fill=(170, 150, 118))
    return im


def module(w, h, n, words, per=1, k=8, fingers=30):
    """Face of a memory module, contacts at the foot: chips side by side."""
    im = Image.new("RGB", (round(w * k), round(h * k)), (22, 92, 60))
    d = ImageDraw.Draw(im)
    for i in range(fingers):
        x = (w / 2 + (i - (fingers - 1) / 2) * min(2.54, (w - 8) / fingers)) * k
        q = min(2.54, (w - 8) / fingers) * 0.36 * k
        d.rectangle((x - q, (h - 4.4) * k, x + q, h * k), fill=(196, 176, 112))
    for x in (3.4, w - 3.4):
        d.ellipse(((x - 1.6) * k, (h - 9) * k, (x + 1.6) * k, (h - 5.8) * k), fill=(10, 12, 12))
    pitch = (w - 4) / n
    for i in range(n):
        x = (2 + pitch * (i + 0.5)) * k
        a, b = pitch * 0.4 * k, (h - 4.4) * 0.38 * k
        y = (h - 4.4) * 0.46 * k
        for j in range(5):  # feet
            yy = y - b * 0.8 + b * 0.4 * j
            d.rectangle((x - a - 0.6 * k, yy - 0.3 * k, x + a + 0.6 * k, yy + 0.3 * k), fill=TIN)
        d.rectangle((x - a, y - b, x + a, y + b), fill=COLOURS["body"])
        if words:
            q8.put(im, k, x / k, y / k, words, 1.3, (196, 196, 198), 90)
    return im


def psulabel(k=9):
    """Label of the power supply, set anew after the photo; no serial number."""
    im = Image.new("RGB", (100 * k, 76 * k), (232, 232, 226))
    d = ImageDraw.Draw(im)
    ink = (40, 40, 44)
    d.line((52 * k, 10 * k, 52 * k, 74 * k), fill=ink, width=2)

    def lines(x, y, rows, mm=1.35, spec=FONT, step=2.3):
        for i, s in enumerate(rows):
            t = art.text(s, spec, mm * k * 1.38, ink)
            im.paste(t, (round(x * k), round((y + i * step) * k)), t)

    d.polygon([(4 * k, 8 * k), (9 * k, 8 * k), (6.5 * k, 3.4 * k)], fill=ink)
    d.polygon([(66 * k, 8.4 * k), (73 * k, 8.4 * k), (69.5 * k, 2 * k)], fill=ink)
    lines(74, 3, ["DELTA ELECTRONICS,", "INC."], 1.5, BOLD, 3.0)
    for i, s in enumerate(("TÜV", "N", "UR", "SA")):
        x = 15 + 9 * i
        d.ellipse(((x - 3) * k, 3 * k, (x + 3) * k, 9 * k), outline=ink, width=3)
        q8.put(im, k, x, 6, s, 1.9, ink, 0, BOLD)
    lines(3, 14, ["Warning"], 1.7, BOLD)
    lines(
        17,
        14,
        [
            "To prevent electrical shock, do not remove cover",
            "No user-serviceable parts inside. Refer servicing",
            "to qualified service personnel.",
        ],
        1.08,
    )
    lines(3, 23, ["Mise en Garde"], 1.2, BOLD)
    lines(
        17,
        23,
        [
            "Eléments sous tension. Ne pas retirer le couvercle.",
            "En cas de problème, adressez-vous à un",
            "technicien qualifié.",
        ],
        1.08,
    )
    lines(3, 32, ["Achtung"], 1.7, BOLD)
    lines(17, 32, ["Hochspannungsgefahr! Deckel NICHT entfernen."], 1.08)
    lines(
        3,
        41,
        [
            "Always turn the power off and wait for 5 minutes before",
            "removing or installing peripheral interface cards in",
            "the peripheral I/O slots.",
        ],
        1.25,
        BOLD,
        2.6,
    )
    lines(
        3,
        51,
        ["Veuillez éteindre votre système et attendre 5 minutes", "avant d'installer ou d'enlever une carte."],
        1.3,
    )
    lines(
        3,
        59,
        ["Bitte schalten Sie jedesmal den Strom ab und warten", "5 Minuten, bevor Sie die Peripheriekarten einsetzen."],
        1.3,
    )
    lines(55, 14, ["Model Number  SMP-291AB", "Assembled in Taiwan", "Apple Part Number:  699-0394"], 1.4)
    lines(
        55,
        25,
        ["OUTPUT:", "+5V      1.25A Continuous", "+5V      33A", "-12V     1.0A", "+12V(a)  .5A", "+12V(b)  .5A"],
        1.4,
        step=2.4,
    )
    lines(80, 25, ["INPUT:", "100-125V~  10A", "200-240V~  5A", "50-60Hz"], 1.4, step=2.4)
    lines(55, 42, ["OUTPUT: 303.25W"], 1.5)
    lines(55, 47, ["RECEPTACLE:", "100-125V~  3.0A", "200-240V~  1.5A", "50-60Hz"], 1.4, step=2.4)
    lines(76, 64, ["FUSE", "F8AH 250V"], 2.2, step=3.6)
    return im


def rounds(k=9):
    im = Image.new("RGB", (18 * k, 34 * k), (232, 232, 226))
    d = ImageDraw.Draw(im)
    for y in (9, 25):
        d.ellipse((2 * k, (y - 7) * k, 16 * k, (y + 7) * k), outline=(40, 40, 44), width=3)
    q8.put(im, k, 9, 9, "HI-POT", 2.3, (40, 40, 44))
    d.line((5 * k, 25 * k, 13 * k, 25 * k), fill=(40, 40, 44), width=5)
    for s in (-1, 1):
        d.polygon(
            [((9 + s * 6) * k, 25 * k), ((9 + s * 3.4) * k, 23 * k), ((9 + s * 3.4) * k, 27 * k)], fill=(40, 40, 44)
        )
    return im


def grid(w, h, nx, ny, a, b, k=5, bg=(178, 182, 184), hole=(14, 14, 16)):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    d = ImageDraw.Draw(im)
    for i in range(nx):
        for j in range(ny):
            x, y = w * (i + 0.5) / nx, h * (j + 0.5) / ny
            d.rectangle(((x - a / 2) * k, (y - b / 2) * k, (x + a / 2) * k, (y + b / 2) * k), fill=hole)
    return im


def tapetop(k=6):
    im = Image.new("RGB", (100 * k, 130 * k), (176, 180, 182))
    d = ImageDraw.Draw(im)
    d.rectangle((8 * k, 14 * k, 92 * k, 120 * k), outline=(140, 144, 146), width=4)
    d.rounded_rectangle((26 * k, 70 * k, 74 * k, 104 * k), 2 * k, fill=(234, 234, 230))
    ink = (40, 40, 44)
    q8.put(im, k, 50, 77, "4 mm DDS-DC", 3.6, ink, 0, BOLD)
    q8.put(im, k, 50, 85, "tape drive", 2.8, ink)
    q8.put(im, k, 50, 95, "SCSI", 2.6, ink)
    return im


def disklabel(words, k=6):
    im = Image.new("RGB", (60 * k, 34 * k), (234, 234, 230))
    q8.put(im, k, 30, 12, words, 5.0, (40, 40, 44), 0, BOLD)
    q8.put(im, k, 30, 24, "SCSI disk drive", 2.8, (40, 40, 44))
    return im


def cell(k=8):
    """Red sleeve of the lithium cell."""
    im = Image.new("RGB", (24 * k, 46 * k), COLOURS["red2"])
    for y in (11, 34):
        q8.put(im, k, 12, y - 2.6, "LITHIUM", 3.0, (240, 236, 228), 0, BOLD)
        q8.put(im, k, 12, y + 2.6, "3.6 V", 2.8, (240, 236, 228), 0, BOLD)
    return im


def top(c):
    """Upper face of a chip as it lies in the photo."""
    words = c[8]
    if words == "@label":  # programmed part under a paper label
        im = q8.top((*c[:8], "", 0)).rotate(180)
        k = im.width / (c[3] - c[1])
        ImageDraw.Draw(im).rectangle((im.width * 0.2, 5 * k, im.width * 0.8, im.height - 4 * k), fill=(214, 178, 112))
        q8.put(im, k, (c[3] - c[1]) / 2, (c[4] - c[2]) / 2, "© APPLE 1992", 1.5, (70, 50, 30), 90)
        return im
    mark = "@amd|" if words.startswith("@amd|") else ""
    c = (*c[:8], words.removeprefix("@amd|"), c[9])
    im = q8.top(c).rotate(180)
    if mark:
        k = im.width / (c[3] - c[1])
        q8.put(im, k, 5.4, (c[4] - c[2]) * 0.72, "AMD", 3.4, (202, 202, 204), c[9], BOLD)
    return im


def artwork(a):
    old = q8l.labels()
    pics = {
        "board": board(), "board_b": board(True, 3.8), "card": card(False, 5.4), "card_b": card(True, 3.8), "nubus": q8.nubus(), "pds": q8.pds(), "cpu": q8.ceramic(), "cpu_b": q8.under(), "pga": q8.pga(), "ribbon": q8.ribbon(),
        "header10": q8.header(10, 2.54, 8.0), "header25": q8.header(25, 2.54, 8.0), "molex12": q8.molex(12), "molex2": q8.molex(2), "socket30": socket30(), "cream106": creamsocket(106.6), "cream102": creamsocket(102.2),
        "simm117": q8.simm(117, 0.5), "dram": module(88.9, 25.4, 9, "4C4001"), "dram_b": module(88.9, 25.4, 1, "", fingers=30).crop((0, 0, 8, 8)), "sram": module(108, 25.4, 8, "SRAM", fingers=36), "tag": module(108, 25.4, 5, "TAG", fingers=36),
        "l_psu": psulabel(), "l_rounds": rounds(), "l_bars": old["l_code"], "psuback": grid(102, 118, 9, 9, 7.4, 9.2), "vents": grid(60, 120, 8, 12, 5, 7), "l_tape": tapetop(), "l_disk1": disklabel("230 MB"), "l_disk2": disklabel("1000 MB"), "l_cell": cell(),
        **{n: old[n] for n in ("l_fan", "l_floppypcb", "l_diskpcb", "l_top")},
    }  # fmt: skip
    seen, rects, patch = {}, {}, {}
    chips = [*lay.CHIPS, *(flip(c) for c in lay.CARD_CHIPS)]

    def key(c):
        return round(c[3] - c[1], 1), round(c[4] - c[2], 1), c[8], c[9]

    for c in chips:
        if key(c) not in seen:
            seen[key(c)] = c[0]
            pics["ic:" + c[0]] = top(c)
        for n in (c[6], c[7]):
            if n:
                pics.setdefault(f"pins{n}", q8.pinrow(n, 0.8))
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w = 4096
    at, used = pack(pics, w, 5600)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    for c in chips:
        rects["ic:" + c[0]] = rects["ic:" + seen[key(c)]]
    im.save(f"{a}/wgs95_inside.png")
    print("[hq] wgs95_inside", w, "x", h)
    return {"xt": {"rects": rects, "patch": patch}}
