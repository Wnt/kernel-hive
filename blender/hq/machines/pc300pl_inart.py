"""Printed matter for the inside of the IBM PC 300PL: both circuit boards, chip tops, labels. One opaque atlas, `pc_inside.png`.

Boards are drawn from pc300pl_layout.py. Labels are set anew from the wording in the photos; serial numbers, bar code contents and
dates of single machines are left out. Sources: pc300pl.sources.md, "Inside".
"""

import math
import random


from machines import pc300pl_labels as labels
from machines import pc300pl_layout as lay
from machines.ibm5160_open_art import COLOURS as XT
from machines.ibm5160_open_art import mix, pack
from machines.pc300pl_labels import bars, text_on

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None

COLOURS = {
    **XT, "capblue": (74, 132, 190), "capnavy": (36, 40, 84), "chipgrey": (96, 98, 100), "tantal": (30, 30, 32), "slotbrown": (92, 62, 48), "pcicream": (226, 214, 180),
    "slotblack": (24, 24, 26), "latch": (228, 214, 176), "pcb": (30, 78, 46), "alu": (196, 199, 202), "finblack": (26, 26, 28), "housing": (206, 196, 170), "grey": (176, 176, 172),
    "plugblue": (62, 134, 208), "ribbonred": (176, 48, 52), "zinclite": (186, 188, 184), "zincdark": (120, 122, 120), "switchblue": (36, 98, 196), "goldpad": (204, 168, 84),
    "vgablue": (40, 84, 190), "wbrown": (110, 70, 42), "clear": (206, 206, 196), "plugbrown": (138, 60, 44), "hdd": (164, 167, 168), "copper": (182, 112, 66), "rubber": (24, 24, 25),
}  # fmt: skip
MASK, TRACK, SILK = (22, 68, 42), (54, 108, 60), (212, 220, 206)
K = 6  # pixels a millimetre of the system board
S = K / 4  # layout pixel -> picture pixel


def pads(d, x, y, w, h, na, nh, k, c=(150, 158, 150)):
    """Rows of pads round a package of w by h px; na along each long side, nh along each short one."""
    for i in range(na):
        u = x - w / 2 + w * (i + 0.5) / na
        for s in (-1, 1):
            v = y + s * (h / 2 + 0.9 * k)
            d.rectangle((u - 0.16 * k, v - 0.7 * k, u + 0.16 * k, v + 0.7 * k), fill=c)
    for i in range(nh):
        v = y - h / 2 + h * (i + 0.5) / nh
        for s in (-1, 1):
            u = x + s * (w / 2 + 0.9 * k)
            d.rectangle((u - 0.7 * k, v - 0.16 * k, u + 0.7 * k, v + 0.16 * k), fill=c)


def offset(pts, o):
    """The same way of tracks, o px to its side."""
    out = []
    for i, p in enumerate(pts):
        a, b = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
        n = []
        for q, r in ((a, p), (p, b)):
            dx, dy = r[0] - q[0], r[1] - q[1]
            s = math.hypot(dx, dy)
            if s:
                n.append((-dy / s, dx / s))
        nx, ny = sum(v[0] for v in n) / len(n), sum(v[1] for v in n) / len(n)
        s = max(nx * nx + ny * ny, 0.3)
        out.append((p[0] + o * nx / s, p[1] + o * ny / s))
    return out


def smd(im, d, rng, box, base):
    """A field of small resistors, capacitors and resistor packs on their pads."""
    x0, y0, x1, y1, nx, ny, along = box
    y0, y1 = min(y0, y1), max(y0, y1)
    for i in range(nx):
        for j in range(ny):
            if rng.random() < 0.08:
                continue
            x, y = (x0 + (x1 - x0) * (i + 0.5) / nx) * S, (y0 + (y1 - y0) * (j + 0.5) / ny) * S
            u, v = (0.6 * K, 1.0 * K) if along else (1.0 * K, 0.6 * K)
            u, v = min(u, (x1 - x0) / nx * S * 0.42), min(v, (y1 - y0) / ny * S * 0.42)
            d.rectangle((x - u, y - v, x + u, y + v), fill=(178, 184, 180))
            c = rng.choice(((30, 30, 32), (34, 34, 36), (126, 98, 70), (150, 124, 92)))
            q = 0.52
            d.rectangle(
                (
                    x - u * (1 if along else q),
                    y - v * (q if along else 1),
                    x + u * (1 if along else q),
                    y + v * (q if along else 1),
                ),
                fill=c,
            )
            if rng.random() < 0.3:
                text_on(
                    im,
                    x + (u + 1.3 * K if along else 0),
                    y + (0 if along else v + 0.7 * K),
                    f"{'RC'[c[0] > 60]}{rng.randint(20, 499)}",
                    0.85 * K,
                    mix(base, SILK, 0.8),
                    90 if along else 180,
                )


def main_board():
    w, h = round(lay.W * K), round(lay.H * K)
    im = Image.new("RGB", (w, h), MASK)
    d, rng = ImageDraw.Draw(im), random.Random("6862")
    for _ in range(420):  # ground areas and stray tracks
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        u, v = rng.uniform(10, 90), rng.uniform(10, 60)
        d.rectangle((x, y, x + u, y + v), fill=mix(MASK, TRACK, rng.uniform(0.04, 0.26)))
    for _ in range(900):
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        n, u, c = rng.choice((1, 2, 3, 5, 7)), rng.uniform(30, 220), mix(MASK, TRACK, rng.uniform(0.4, 0.95))
        a, b, e = rng.random() < 0.5, rng.uniform(8, 60), rng.choice((-1, 1))
        for i in range(n):
            o = i * 5
            p = (
                [(x + o, y), (x + o, y + u), (x + o + b * e, y + u + b)]
                if a
                else [(x, y + o), (x + u, y + o), (x + u + b, y + o + b * e)]
            )
            d.line(p, fill=c, width=2)
    for pts, n, step in lay.RUNS:
        for i in range(n):
            q = offset(pts, (i - (n - 1) / 2) * step)
            d.line(
                [(x * S, y * S) for x, y in q],
                fill=mix(MASK, TRACK, 0.75 + 0.25 * rng.random()),
                width=3,
                joint="curve",
            )
    for _ in range(2600):  # vias
        x, y = rng.uniform(8, w - 8), rng.uniform(44, h - 8)
        d.ellipse((x - 2.6, y - 2.6, x + 2.6, y + 2.6), fill=(120, 160, 108))
        d.point((x, y), fill=(20, 40, 24))
    for f in lay.SMD:
        smd(im, d, rng, f, MASK)
    for b in lay.BOXES:
        d.rectangle([v * S for v in b], outline=SILK, width=2)
    for q in lay.QFP:
        x, y, la, lh, _z, _n, na, nh = q
        pads(d, x * S, y * S, la * K, lh * K, na, nh, K)
    for x, y, _n in lay.BGA:
        r = 13.5 * K
        d.rectangle((x * S - r, y * S - r, x * S + r, y * S + r), outline=SILK, width=2)
        x, y = x * S - r, y * S + r
        d.polygon([(x - 8, y + 8), (x + 16, y + 2), (x - 2, y - 16)], fill=(226, 184, 70))
    for q in lay.SO:
        x, y, la, lh, _z, _n, side, n = q
        pads(d, x * S, y * S, la * K, lh * K, n if side == "h" else 0, n if side == "a" else 0, K)
    for (dia, _h, _c), places in lay.CAPS.items():
        for x, y in places:
            r = (dia / 2 + 0.7) * K
            d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), fill=(16, 44, 26), outline=SILK, width=3)
            text_on(im, x * S - r - 6, y * S - r * 0.6, "+", 11, SILK)
    for x, y in lay.EMPTY_CAPS:
        r = 4.2 * K
        d.ellipse((x * S - r, y * S - r, x * S + r, y * S + r), outline=SILK, width=3)
        for s in (-1, 1):
            d.ellipse((x * S + s * 10 - 4, y * S - 4, x * S + s * 10 + 4, y * S + 4), fill=(200, 204, 196))
    for y in (597, 632):  # two empty memory places: rows of bright pads
        for i in range(64):
            x = 206 + 240 * i / 63
            if not 40 <= abs(x - 206 - 82) <= 1000 and abs(x - 288) < 4:
                continue
            d.rectangle((x * S - 1.6, y * S - 8, x * S + 1.6, y * S + 8), fill=(204, 208, 200))
    for i in range(7):  # header without pins
        for j in (0, 1):
            x, y = (213 + 10.2 * i) * S, (86 + 10.2 * j) * S
            d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=(196, 200, 192))
    for x, y, ring in lay.HOLES:
        x, y = x * S, y * S
        if ring:
            d.ellipse((x - 27, y - 27, x + 27, y + 27), fill=(70, 160, 84))
        d.ellipse((x - 14, y - 14, x + 14, y + 14), fill=(14, 18, 15))
    a0 = 21 * K
    for i in range(170):  # contacts of the edge that goes into the riser
        x = a0 + i * 2.0 * K * 0.79
        if x < 268 * K and not 78 * K < x < 82 * K:
            d.rectangle((x, 0, x + 0.9 * K, 5.4 * K), fill=(200, 164, 84))
    for x, y, s, mm, turn in lay.WORDS:
        text_on(im, x * S, y * S, s, mm * K * 0.74, SILK, turn)
    for i, s in enumerate(("BUS FREQUENCY MULTIPLIER", "x3.5   -  -  -  -", "x4   -  -  -  -", "x4.5   -  -  -  -")):
        text_on(im, 1235 * S, (898 - 7 * i) * S, s, 6.4, SILK, 180)
    d.rectangle((985 * S, 884 * S, 1105 * S, 912 * S), fill=(224, 224, 218))
    bars(d, rng, 990 * S, 889 * S, 1100 * S, 902 * S)
    return im


def back_board(w, h, k, name):
    """Solder side: no photo; plain mask with the solder points of the through-hole parts."""
    im = Image.new("RGB", (round(w * k), round(h * k)), mix(MASK, (0, 0, 0), 0.08))
    d, rng = ImageDraw.Draw(im), random.Random(name)
    for _ in range(int(w * h / 90)):
        x, y, u = rng.uniform(0, w * k), rng.uniform(0, h * k), rng.uniform(20, 120)
        n, e = rng.choice((1, 3, 5)), rng.random() < 0.5
        for i in range(n):
            o = i * 3
            d.line(
                (x + (o if e else 0), y + (0 if e else o), x + (o if e else u), y + (u if e else o)),
                fill=mix(MASK, TRACK, 0.6),
                width=1,
            )
    for _ in range(int(w * h / 45)):
        x, y = rng.uniform(0, w * k), rng.uniform(0, h * k)
        d.ellipse((x - 1.4, y - 1.4, x + 1.4, y + 1.4), fill=(122, 160, 112))
    return im, d


def dot(d, x, y, r):
    d.ellipse((x - r, y - r, x + r, y + r), fill=(200, 203, 198))


def main_back():
    k = 3.0
    im, d = back_board(lay.W, lay.H, k, "back")
    f = k / 4
    for places in lay.CAPS.values():
        for x, y in places:
            for s in (-1, 1):
                dot(d, x * f + s * 1.25 * k, y * f, 2.4)
    a, h, ln = lay.AGP
    grid = [((a - ln / 2 + 2 + i * (ln - 4) / 65), h + s * 2) for i in range(66) for s in (-1.4, -0.5, 0.5, 1.4)]
    for h in lay.DIMM_H:
        grid += [(lay.DIMM_A[0] - 8 + 140 * i / 83, h + s) for i in range(84) for s in (-2.4, -0.8, 0.8, 2.4)]
    h, a0, a1 = lay.SLOT1
    grid += [(a0 + 6 + (a1 - a0 - 12) * i / 120, h + s) for i in range(121) for s in (-1.8, 1.8)]
    for a, h in grid:
        dot(d, a * k, (lay.H - h) * k, 1.3)
    for x, y, _r in lay.HOLES:
        d.ellipse((x * f - 7, y * f - 7, x * f + 7, y * f + 7), fill=(14, 18, 15), outline=(180, 186, 176), width=2)
    return im.transpose(Image.FLIP_LEFT_RIGHT)


def riser(back=False):
    k = 5
    w, h = lay.RW, lay.RH
    im, d = back_board(w, h, k, "riser" + str(back))
    rng = random.Random(4)

    def at(u, v):
        return u * k, (h - v) * k

    for v in lay.ISA:
        for i in range(49):
            for s in (-1.27, 1.27, -3.8, 3.8):
                dot(d, *at(lay.ISA_U[0] + 5 + i * 2.7, v + s), 2.6)
    for v in lay.PCI:
        for i in range(60):
            for s in (-2.5, -0.8, 0.8, 2.5):
                dot(d, *at(lay.PCI_U[0] + 5 + i * 1.32, v + s), 1.8)
    if not back:
        for i in range(40):  # bus from slot to slot
            u = lay.PCI_U[0] + 6 + i * 1.9
            d.line([at(u, 24), at(u, 112)], fill=mix(MASK, TRACK, 0.8), width=2)
        for u, v, s, mm in lay.RWORDS:
            text_on(im, *at(u, v), s or "C97", mm * k * 0.74, SILK)
        for u, v in lay.RCAPS:
            x, y = at(u, v)
            d.ellipse((x - 21, y - 21, x + 21, y + 21), outline=SILK, width=2)
        for _ in range(60):
            x, y = at(rng.uniform(162, 250), rng.uniform(28, 68))
            d.rectangle((x - 6, y - 3, x + 6, y + 3), fill=(180, 184, 180))
            d.rectangle((x - 3, y - 3, x + 3, y + 3), fill=(34, 34, 36))
    return im.transpose(Image.FLIP_LEFT_RIGHT) if back else im


# --- chip tops ------------------------------------------------------------------------------


def chip(w, h, lines, k=16, body=(42, 42, 45), ink=(168, 170, 170), dot_at=(0.1, 0.88), turn=180, spec="Nimbus Sans"):
    """lines: (text, y from the top 0..1, height mm[, font])."""
    im = Image.new("RGB", (round(w * k), round(h * k)), body)
    d = ImageDraw.Draw(im)
    rng = random.Random(str(lines))
    for _ in range(int(w * h * 4)):
        x, y = rng.randrange(im.width), rng.randrange(im.height)
        im.putpixel((x, y), mix(body, (90, 90, 92), 0.25))
    for q in lines:
        s, y, mm = q[:3]
        text_on(im, im.width / 2, y * im.height, s, mm * k, ink, 0, q[3] if len(q) > 3 else spec)
    x, y, r = dot_at[0] * im.width, dot_at[1] * im.height, 0.03 * min(im.size)
    d.ellipse((x - r, y - r, x + r, y + r), fill=mix(body, (0, 0, 0), 0.5))
    return im.rotate(turn, expand=True) if turn else im


def tops():
    """Only what can be read in A/13 or B/03; date codes and unreadable lines are left blank."""
    b = "Nimbus Sans:bold"
    out = {
        "lan": chip(28, 28, [("intel", 0.3, 4.4, b), ("82558B", 0.5, 1.9)], 11, turn=0),
        "crystal": chip(14, 14, [("CRYSTAL", 0.3, 1.5, b), ("CS4235-KQ", 0.52, 1.4)], turn=0),
        "plain10": chip(10, 10, [], 12, turn=0),
        "sgram": chip(20, 14, [("-10", 0.52, 1.3), ("JAPAN", 0.72, 1.3)], 12, turn=0),
        "smsc": chip(20, 14, [("smsc", 0.24, 2.6, b), ("FDC37C673", 0.52, 1.7), ("A7459-AIC", 0.74, 1.4)], turn=0),
        "bios": chip(9.2, 11.6, [("IBM", 0.5, 1.6, b)], 16, (226, 222, 206), (50, 50, 54), turn=90),
        "clock": chip(7.5, 15.9, [], 10, turn=0), "plain": chip(4, 10, [], 6), "pulse": chip(27.5, 12, [("Pulse", 0.32, 2.4, b), ("PE-68515", 0.66, 1.9)], 12, (28, 28, 30), turn=180),
        "s3": chip(23, 23, [("S3", 0.28, 5.0, b), ("Trio3D", 0.52, 2.6, b), ("On Board", 0.68, 2.3), ("86C366", 0.85, 1.5)], 12, turn=90),
        "piix": chip(23, 23, [("intel", 0.3, 3.8, b)], 11, turn=0),
        "ram": chip(22, 10, [], 8, turn=0),
    }  # fmt: skip
    return out


def disk_pcb():
    k = 5
    im, d = back_board(100, 100, k, "hdd")
    rng = random.Random(9)
    for _ in range(130):
        x, y = rng.uniform(4, 96) * k, rng.uniform(4, 96) * k
        d.rectangle((x - 4, y - 2, x + 4, y + 2), fill=rng.choice(((176, 178, 174), (140, 108, 76), (34, 34, 36))))
    for x, y, w, h in ((24, 30, 24, 24), (62, 26, 20, 20), (62, 62, 14, 20), (28, 70, 18, 10)):
        d.rectangle([v * k for v in (x - 1.4, y - 1.4, x + w + 1.4, y + h + 1.4)], fill=(176, 180, 176))
        d.rectangle([v * k for v in (x, y, x + w, y + h)], fill=(38, 38, 41))
    return im


def slot(ln, wd, body, n, rows=2, key=(), k=8):
    """Open connector seen from its mouth."""
    im = Image.new("RGB", (round(ln * k), round(wd * k)), body)
    d = ImageDraw.Draw(im)
    h = im.height
    d.rectangle((2.4 * k, h * 0.36, im.width - 2.4 * k, h * 0.64), fill=mix(body, (0, 0, 0), 0.82))
    for i in range(n):
        x = (3.4 + (ln - 6.8) * i / (n - 1)) * k
        for s in (0.24, 0.62):
            d.rectangle((x - 0.24 * k, h * s, x + 0.24 * k, h * (s + 0.14)), fill=(164, 136, 82))
    for q in key:
        d.rectangle(((q - 0.9) * k, 0, (q + 0.9) * k, h), fill=mix(body, (0, 0, 0), 0.12))
    return im


def switch():
    """Eight-way rocker switch, 10 x 23 mm, all but one rocker to one side."""
    k = 14
    im = Image.new("RGB", (23 * k, 10 * k), COLOURS["switchblue"])
    d = ImageDraw.Draw(im)
    for i in range(8):
        x = (2.6 + 2.54 * i) * k
        d.rectangle((x - 0.8 * k, 2.4 * k, x + 0.8 * k, 8.4 * k), fill=(190, 206, 230))
        d.polygon(
            [
                (x - 0.8 * k, 5.4 * k),
                (x + 0.8 * k, 5.4 * k),
                (x + 0.8 * k, 7.4 * k),
                (x, 8.4 * k),
                (x - 0.8 * k, 7.4 * k),
            ],
            fill=(240, 243, 248),
        )
    return im


def ribbon(n=34, red=True):
    im = Image.new("RGB", (16, n * 8), (196, 195, 190))
    d = ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 8, 16, i * 8), fill=(134, 133, 130), width=2)
        d.line((0, i * 8 + 4, 16, i * 8 + 4), fill=(214, 213, 208), width=2)
    if red:
        d.rectangle((0, 0, 16, 9), fill=(176, 52, 56))
    return im


def artwork(a):
    blk = COLOURS["slotblack"]
    pics = {"main": main_board(), "main_b": main_back(), "riser": riser(), "riser_b": riser(True), **{"ic:" + n: p for n, p in tops().items()},
            "psu": labels.psu_label(), "psuwarn": labels.psu_warning(), "cd": labels.cd_label(), "fdd": labels.fdd_label(), "bar": labels.barcode(66, 14), "hub": labels.hub(), "cpu": labels.cpu_top(), "disk": labels.disk_label(), "diskpcb": disk_pcb(),
            "agp": slot(77, 8, COLOURS["slotbrown"], 40, key=(29,)), "dimm": slot(133, 6.4, blk, 60, key=(30, 72)), "pci": slot(88, 8.6, COLOURS["pcicream"], 60, key=(65,)),
            "isa": slot(138, 8.6, blk, 49, key=(85,)), "slot1": slot(142, 12, blk, 66, key=(100,)), "switch": switch(), "ribbon": ribbon(), "wirelabel": labels.cable_label(), "sticker": labels.sticker()}  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in COLOURS.items()}
    w, h = 4096, 4096
    at, used = pack(pics, w, h)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (60, 62, 62))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im.save(f"{a}/pc_inside.png")
    print("[hq] pc_inside", w, h)
    return {"pcin": {"rects": rects, "patch": patch}}
