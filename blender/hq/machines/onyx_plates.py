"""Printed matter for the Onyx rack, second part: backplanes, solder sides, sheet metal, sled fronts, sleeves, and the map of what
shines. Same atlas as onyx_inart.py, which packs all of it. Sources: onyx.sources.md, "Inside"."""

import math
import random

from machines import onyx_layout as lay
from machines.ibm5160_open_art import mix

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

PAD = (150, 162, 144)
STEEL = (188, 190, 188)
# roughness and metalness of the pictures and colours that are not plain matt print
SHINE = {
    "back": (0.6, 0.8), "chromate": (0.72, 0.7), "sleeve": (0.24, 0.0), "dividers": (0.34, 0.45), "rim": (0.35, 0.4), "bezel": (0.26, 0.0), "blower": (0.36, 0.1), "cantop": (0.35, 0.7),
    "simm": (0.4, 0.0), "scsi_plane": (0.4, 0.15), "vme_plane": (0.35, 0.1), "perf": (0.35, 0.6), "holes": (0.35, 0.6), "meshb": (0.45, 0.4), "pincon": (0.35, 0.5), "sidewall": (0.45, 0.35),
    "c:zinc": (0.36, 0.6), "c:zinclight": (0.42, 0.1), "meshd": (0.95, 0.0), "mesh": (0.9, 0.0), "c:plate": (0.34, 0.6), "c:alu": (0.36, 0.6), "c:aludark": (0.36, 0.6), "c:brassy": (0.45, 0.8), "c:steeldark": (0.4, 0.7),
    "c:brass": (0.35, 0.7), "c:copper": (0.4, 0.6), "c:contact": (0.4, 0.6), "c:hub": (0.4, 0.5), "c:chrom": (0.36, 0.7), "c:drive": (0.34, 0.0), "c:sleeve": (0.24, 0.0), "c:blade": (0.4, 0.4),
    "c:canbody": (0.35, 0.0), "c:canpurple": (0.35, 0.0), "c:carrier": (0.36, 0.0), "c:frame": (0.4, 0.4),
}  # fmt: skip


def shine(pics, at, w, h, path, q=4):
    """Green is roughness, blue is metalness; a quarter of the atlas size is enough, since each picture has one value."""
    im = Image.new("RGB", (w // q, h // q), (0, 128, 0))
    d = ImageDraw.Draw(im)
    for n, (x, y) in at.items():
        r, m = SHINE.get(n, (0.5, 0.0))
        p = pics[n]
        d.rectangle(
            (x // q - 1, y // q - 1, (x + p.width) // q + 1, (y + p.height) // q + 1),
            fill=(0, round(r * 255), round(m * 255)),
        )
    im.save(path)


def solder(b, k=1.1):
    """Back of a board: solder points in rows and fields, exactly where its parts stand on the other side. Seen from behind."""
    base = (26, 74, 56)
    im = Image.new("RGB", (round(b.w * k), round(b.h * k)), base)
    d, rng = ImageDraw.Draw(im), random.Random(b.name)

    def dot(a, h, c=PAD):
        x, y = round((b.w - a) * k), round((b.h - h) * k)
        d.point((x, y), fill=c)

    def field(a, h, w, t, p=2.54, keep=lambda u, v: True):
        nx, ny = max(1, round(w / p)), max(1, round(t / p))
        for i in range(nx + 1):
            for j in range(ny + 1):
                u, v = i / nx * 2 - 1, j / ny * 2 - 1
                if keep(u, v):
                    dot(a + u * w / 2, h + v * t / 2)

    spots = [(q[1], q[2]) for q in (*b.parts, *b.prints)]
    for _ in range(90):  # track bundles, straight and at 45 degrees
        (x, y), (u, v) = rng.choice(spots), rng.choice(spots)
        c = min(abs(u - x), abs(v - y), 60) * 0.5
        sx, sy = math.copysign(1, u - x), math.copysign(1, v - y)
        n = min(60, abs(u - x))
        for i in range(rng.choice((2, 4, 6))):
            o = i * 1.6
            pts = [(x, y + o), (x + sx * n, y + o), (x + sx * (n + c), y + sy * c + o)]
            d.line([((b.w - p) * k, (b.h - r) * k) for p, r in pts], fill=mix(base, (70, 132, 98), 0.55), width=1)
    ring = lambda u, v: max(abs(u), abs(v)) > 0.45  # noqa: E731
    edge = lambda u, v: abs(v) > 0.99 or abs(u) > 0.99  # noqa: E731
    for kind, a, h, w, t, *_ in (*b.parts, *b.prints):
        if kind in ("pga", "pgab", "lidded", "bare", "sinkp", "sinkb", "sinkd"):
            field(a, h, w, t, 2.2, ring)
        elif kind in ("simm", "simm1"):
            for s in (-1.3, 1.3):
                field(a + s, h, 0.1, t)
        elif kind in ("dip", "chip", "empty", "plug"):
            field(a, h, w, t, 2.2, edge)
        elif kind in ("so", "tant"):
            for s in (-0.5, 0.5):
                field(
                    a + (s * w if w < t else 0), h + (s * t if w >= t else 0), w if w >= t else 0.1, t if w < t else 0.1
                )
        elif kind in ("fins", "alu", "to3", "comb"):
            for u in (-0.4, 0.4):
                for v in (-0.4, 0.4):
                    dot(a + u * w, h + v * t, (190, 194, 186))
    for a, h, dia, *_ in b.cans:
        for s in (-0.25, 0.25):
            dot(a + s * dia, h, (190, 194, 186))
    for h0, h1 in lay.SEGMENTS:
        for a in (0, 2.54, 5.08):
            field(b.w - 9 + a, (h0 + h1) / 2, 0.1, h1 - h0 - 12)
    return im


def midplane(slots, rear, k=1.5):
    """Grey-green board with pads in order between its connectors and pairs of capacitors, after the backplanes of the deskside machine."""
    w, h = 430, 392
    base = (70, 100, 76)
    im = Image.new("RGB", (round(w * k), round(h * k)), base)
    d = ImageDraw.Draw(im)
    flip = -1 if rear else 1
    X = lambda x: (flip * x + w / 2) * k  # noqa: E731
    Y = lambda z: (h - (z + lay.BOARD_Z - 757)) * k  # noqa: E731
    xs = sorted(slots)
    for i in range(1, 22):  # fine tracks up the board
        x = lay.slot_x(i) + 10
        for o in (-1.5, 0, 1.5):
            d.line((X(x + o), 0, X(x + o), im.height), fill=(92, 124, 94), width=1)
    for a, b in lay.SEGMENTS:
        for i in range(1, 22):
            x = lay.slot_x(i)
            busy = any(abs(x - q) < 8 for q in xs)
            for o in (
                (-9.5, 9.5) if busy else (-5.1, -2.5, 0, 2.5, 5.1)
            ):  # pads of the row, or of the slot the other side uses
                n = int((b - a - 8) / 2.54)
                for j in range(n + 1):
                    if busy and j % 4 == 3:
                        continue
                    x0, y0 = round(X(x + o)), round(Y(a + 4 + j * 2.54))
                    d.point((x0, y0), fill=(176, 186, 164))
                    if busy:
                        d.point((x0 + 1, y0), fill=(176, 186, 164))
    for z in (123.5, 246):
        for i, x in enumerate(xs):
            if i % 2 == 0:
                for s in (-1, 1):
                    cx, cy, r = X(x + s * 6), Y(z), 4.6 * k
                    d.ellipse((cx - r - 1, cy - r - 1, cx + r + 1, cy + r + 1), fill=(38, 34, 34))
                    d.ellipse((cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1), fill=(198, 200, 196))
                    d.line((cx - r + 3, cy, cx + r - 3, cy), fill=(140, 142, 140), width=1)
                    d.line((cx, cy - r + 3, cx, cy + r - 3), fill=(140, 142, 140), width=1)
    return im


def scsi_plane(k=2):
    """Backplane of a disk box: one piece of board for each bay between steel strips."""
    w, h = 424, 118
    im = Image.new("RGB", (w * k, h * k), STEEL)
    d = ImageDraw.Draw(im)
    for i in range(8):
        c = lay.sled_x(i) + 26 + 214.5
        x0, x1 = (c - 21) * k, (c + 24) * k
        d.rectangle((x0, 3 * k, x1, (h - 3) * k), fill=(30, 112, 74), outline=(16, 62, 42))
        for y in range(8, h - 6, 3):  # pads in rows on both sides of the socket
            for x in (-16, -13, 13, 16):
                if (y // 12) % 3 or x in (-16, 16):
                    d.point(((c + x) * k, y * k), fill=(196, 204, 186))
        for y in (12, h - 14):
            for x in (-13, 15):
                d.ellipse(
                    ((c + x) * k - 4, y * k - 4, (c + x) * k + 4, y * k + 4), fill=(204, 206, 202), outline=(90, 92, 90)
                )
        d.rectangle(((c + 12) * k, 40 * k, (c + 18) * k, 52 * k), fill=(40, 41, 44))
        d.line(((c - 19) * k, 20 * k, (c - 19) * k, 98 * k), fill=(60, 146, 104), width=2)
    for i in range(9):  # screws in the strips
        x = (6 + i * 52.6) * k
        for y in (8, h - 9):
            d.ellipse((x - 4, y * k - 4, x + 4, y * k + 4), fill=(224, 226, 224), outline=(120, 122, 120))
    return im


def vme_plane(k=2):
    """Backplane of the empty cage: thin steel frame, screws, two groups of round pads beside the long socket."""
    w, h = 150, 231
    im = Image.new("RGB", (w * k, h * k), STEEL)
    d = ImageDraw.Draw(im)
    d.rectangle((5 * k, 0, (w - 5) * k, (h - 5) * k), fill=(26, 116, 72), outline=(100, 108, 102))
    for i in range(12):
        x = (12 + i * 11.4) * k
        d.line((x, 0, x, (h - 8) * k), fill=(34, 128, 82), width=2)
    pads = [(16, 124 + 11 * j) for j in range(5)] + [(x, 124 + 11 * j) for x in (100, 118) for j in range(5)]
    for x, y in pads:  # seen from the rear the socket stands left of the middle
        d.ellipse((x * k - 5, y * k - 5, x * k + 5, y * k + 5), fill=(206, 210, 198), outline=(14, 70, 46), width=2)
    for x in (2.5, w - 2.5):
        for y in (90, h - 12):
            d.ellipse((x * k - 5, y * k - 5, x * k + 5, y * k + 5), fill=(222, 224, 222), outline=(96, 98, 96))
    return im


def panel_back(k=3):
    """Inside of the I/O panel: chromated plates, a screw at each end, copper contact fingers in the joints. As one sees it from the cage."""
    from machines import onyx_rear as rear

    w, h = 452, 396
    im = Image.new("RGB", (w * k, h * k), (112, 108, 92))
    d, rng = ImageDraw.Draw(im), random.Random(5)
    X = lambda px: (w / 2 - rear.X(px)) * k  # noqa: E731
    Z = lambda py: (1152 - rear.Z(py)) * k  # noqa: E731
    cols = sorted((min(X(a), X(e)), max(X(a), X(e))) for a, e in rear.COLS)
    cuts = [0] + [(cols[i][1] + cols[i + 1][0]) / 2 for i in range(6)] + [w * k]
    rows = [0, (Z(425) + Z(453)) / 2, (Z(630) + Z(660)) / 2, h * k]
    tones = ((160, 148, 108), (156, 136, 82), (146, 146, 134), (160, 142, 92), (144, 134, 100))
    for i in range(7):
        for j in range(3):
            x0, x1, y0, y1 = cuts[i] + 5, cuts[i + 1] - 5, rows[j] + 3, rows[j + 1] - 3
            t, n = rng.choice(tones), int(x1 - x0)
            for s in range(n + 1):  # gold to silver across the plate, a breath of green and violet in between
                q = s / n
                c = mix(t, (142, 146, 148), 0.5 + 0.5 * math.sin(3 * q + i))
                c = mix(c, ((146, 122, 158), (124, 156, 124))[s * 2 // (n + 1) % 2], 0.16)
                g = rng.uniform(-3, 3)
                d.line((x0 + s, y0, x0 + s, y1), fill=tuple(round(v + g) for v in c))
            d.rectangle((x0, y0, x1, y1), outline=(206, 200, 176))
            d.line((x0, y1, x1, y1), fill=(96, 90, 72), width=2)
            d.line((x1, y0, x1, y1), fill=(96, 90, 72), width=2)
            m = (x0 + x1) / 2
            for y in (y0 + 24, y1 - 24):
                d.ellipse((m - 8, y - 8, m + 8, y + 8), fill=(214, 216, 214), outline=(92, 90, 80), width=2)
                d.line((m - 4, y, m + 4, y), fill=(110, 110, 104), width=2)
            y = (y0 + y1) / 2 - 60  # part numbers stand here in the photo: only their place is shown
            for _ in range(9):
                d.line((m + 14, y, m + 14, y + rng.choice((5, 8, 10))), fill=(120, 116, 100), width=5)
                y += 14
    for x in cuts:
        d.rectangle((x - 4, 0, x + 4, h * k), fill=(92, 46, 26))
        for i in range(int(h / 2.6)):
            d.line((x - 4, i * 2.6 * k, x + 4, i * 2.6 * k), fill=(176, 104, 64), width=2)
    return im


def chromate(w=448, h=399, k=1):
    """Yellow-passivated sheet: gold, brushed, silvery towards one side."""
    rng = random.Random(9)
    im = Image.new("RGB", (w * k, h * k))
    d = ImageDraw.Draw(im)
    for y in range(im.height):
        c = mix((140, 118, 50), (142, 124, 72), 0.5 + 0.5 * math.sin(y / 90))
        d.line((0, y, im.width, y), fill=tuple(round(v + rng.uniform(-4, 4)) for v in c))
    for x in (8, im.width - 8):
        for i in range(5):
            y = 20 + i * (im.height - 40) / 4
            d.ellipse((x - 3, y - 3, x + 3, y + 3), fill=(170, 168, 156), outline=(80, 70, 40))
    return im


def dividers(w=130, h=54, k=4):
    """Divider of a disk box: shiny blue-green grey sheet with short upright slots in three rows."""
    im = Image.new("RGB", (w * k, h * k), (128, 146, 146))
    d = ImageDraw.Draw(im)
    for y in range(im.height):
        d.line((0, y, im.width, y), fill=mix((112, 132, 134), (164, 180, 178), 0.5 + 0.5 * math.sin(y / 26)))
    for j in range(3):
        for i in range(9):
            x, y = (52 + i * 7) * k, (13 + j * 11) * k
            d.rounded_rectangle((x - 6, y, x + 6, y + 7 * k), 5, fill=(20, 24, 26), outline=(196, 206, 204))
    return im


def sidewall(w=120, h=112, k=3):
    """Grey-green sheet of the cage sides with its rivets."""
    im = Image.new("RGB", (w * k, h * k), (140, 150, 142))
    d, rng = ImageDraw.Draw(im), random.Random(2)
    for x in range(im.width):
        g = rng.uniform(-4, 4)
        d.line((x, 0, x, im.height), fill=tuple(round(v + g) for v in (140, 150, 142)))
    for u in (0.25, 0.75):
        for v in (0.25, 0.75):
            x, y = im.width * u, im.height * v
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(168, 176, 170), outline=(90, 98, 92))
    return im


def bezel(k=6):
    """Front of a disk sled: four fields of small open cells in black plastic, metal glinting behind them, and the square mark at the foot."""
    w, h, p = 47, 160, 4.5
    rng = random.Random(8)
    im = Image.new("RGB", (w * k, h * k), (30, 30, 33))
    d = ImageDraw.Draw(im)
    for f in range(4):
        y0 = 3 + f * 32.4
        d.rectangle((2.5 * k, y0 * k, (w - 2.5) * k, (y0 + 30.8) * k), fill=(40, 40, 44))
        for i in range(7):
            for j in range(9):
                x, y = 3.3 + j * p, y0 + 0.7 + i * 4.25
                box = (x * k, y * k, (x + p - 1.0) * k, (y + 3.3) * k)
                d.rectangle(box, fill=(4, 4, 5))
                d.line((box[0], box[3], box[2], box[3]), fill=(84, 84, 90), width=2)
                if rng.random() < 0.4:  # light on the disk behind
                    u, v = rng.uniform(box[0], box[2] - 6), rng.uniform(box[1], box[3] - 6)
                    d.rectangle(
                        (u, v, u + rng.choice((4, 8)), v + 4),
                        fill=rng.choice(((108, 112, 114), (150, 152, 150), (64, 62, 58))),
                    )
    d.rectangle((3 * k, 134 * k, (w - 3) * k, 157 * k), outline=(62, 62, 66), width=2)
    d.rectangle((18 * k, 140 * k, 29 * k, 151 * k), outline=(84, 84, 88), width=2)
    d.ellipse((22 * k, 144 * k, 25 * k, 147 * k), fill=(96, 96, 100))
    return im


def sleeve(w=16, n=72, k=3):
    """Black vinyl sleeve, ribbed along its length, white stitches at both edges."""
    im = Image.new("RGB", (w * k, n * k), (24, 24, 26))
    d = ImageDraw.Draw(im)
    for i in range(n // 3):
        d.line((0, i * 9, w * k, i * 9), fill=(15, 15, 17), width=2)
        d.line((0, i * 9 + 4, w * k, i * 9 + 4), fill=(34, 34, 37), width=2)
    for y in (4, n * k - 5):
        for i in range(4):
            d.line((i * 12, y, i * 12 + 7, y), fill=(212, 212, 208), width=2)
    return im


def cantop(k=48):
    """Pressed aluminium top of a capacitor, its sleeve lapping over the rim."""
    im = Image.new("RGB", (k, k), (186, 189, 190))
    d, c = ImageDraw.Draw(im), k / 2
    for i in range(k):
        d.line((0, i, k, i), fill=mix((206, 208, 208), (150, 153, 156), i / k))
    for a in (90, 210, 330):
        x, y = c + 0.36 * k * math.cos(math.radians(a)), c + 0.36 * k * math.sin(math.radians(a))
        d.line((c, c, x, y), fill=(92, 94, 98), width=3)
        d.line((c + 2, c + 2, x + 2, y + 2), fill=(228, 230, 230), width=1)
    return im


def pincon(k=6):
    """Metal-framed connector with rows of pins, seen end on; its long side runs down the picture."""
    w, h = 11, 49
    im = Image.new("RGB", (w * k, h * k), (178, 180, 172))
    d = ImageDraw.Draw(im)
    d.rectangle((9, 14, w * k - 9, h * k - 14), fill=(44, 40, 34))
    for i in range(18):
        for x in (16, 27, 38, 49):
            y = 22 + i * (h * k - 44) / 17
            d.rectangle((x - 2, y - 3, x + 2, y + 3), fill=(222, 206, 156))
    for y in (7, h * k - 7):
        d.ellipse((w * k / 2 - 4, y - 4, w * k / 2 + 4, y + 4), fill=(226, 228, 226), outline=(90, 90, 86))
    return im


def rounded(im, r, bg):
    """Round corners on a label: the atlas is opaque, so the ground of the label's place shows in them."""
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = Image.new("RGB", im.size, bg)
    out.paste(im, (0, 0), m)
    return out
