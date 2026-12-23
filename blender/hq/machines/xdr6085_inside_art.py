"""Printed matter inside the Xerox 6085 processor: four boards, backplane, disk adapter, chip tops, labels.

Drawn from the places in xdr6085_layout. Chip names are those of Xerox's own schematics where these give them.
No serial numbers and no part numbers of single boards. Sources: xdr6085.sources.md, "Inside"."""

import random

import art
import inside_art as ia

from machines import xdr6085_layout as lay

K = 4  # pixels a millimetre on the boards
GREEN, COPPER = (28, 84, 56), (70, 128, 88)
SILK, PAD = (206, 212, 200), (176, 178, 166)
CERAMIC, PALE = (116, 104, 118), (150, 148, 140)
EXTRA = {"pcb": GREEN, "pcbrim": (96, 108, 66), "sock": (30, 29, 30), "blade": (150, 150, 146), "yellowcap": (196, 158, 84), "alu": (176, 178, 180),
         "sip": (150, 98, 54), "violet": (92, 60, 140), "bronze": (120, 88, 58), "driveframe": (44, 44, 47), "fanblack": (28, 28, 30), "nylon": (206, 208, 196),
         "connbrown": (62, 52, 45), "pinrow": (188, 180, 150), "guide": (52, 50, 52), "chokeblack": (24, 24, 26), "ceramic2": CERAMIC, "paleic": PALE}  # fmt: skip

# look: (pins, spacing in tenths, lines of print); variants of one look for other lengths are made from the board tables
NAMES = {
    "ttl": ["74AS00", "8542"], "ttl2": ["74S74", "8537"], "ls": ["74ALS157", "8540"], "als244": ["74ALS244", "8541"], "als245": ["74ALS245", "8539"],
    "als373": ["74ALS373", "8543"], "als374": ["74ALS374", "8538"], "as244": ["74AS244", "8541"], "as373": ["74AS373", "8536"], "store": ["MMB8168-55", "8540"],
    "am2901": ["AM2901CDC", "8535"], "dram": ["MB81256-12", "8541"], "dram2": ["MB81256-12", "8538"], "pal": ["PAL16L8", "8540"], "net2": [], "i82586": [],
    "eprom": [], "eprom2": [], "fdc": [], "pale": [], "pio": [], "pic": [], "uart": [], "eeprom": [], "idprom": [], "ram": [], "prom": [], "am2910": [], "rdc": [],
}  # fmt: skip


def size(pins, wide):
    """Body of a chip: across the rows, along them."""
    return {3: 6.4, 4: 8.6, 6: 13.6, 9: 21.0}[wide], pins / 2 * 2.54 + 0.6


def key(look, pins, wide):
    return f"{look}_{pins}_{wide}"


def chip_top(look, pins, wide, k=11):
    """Read with the pin 1 end at the bottom, as the service drawings show the boards."""
    w, ln = size(pins, wide)
    im = ia.top(w, ln, NAMES[look], 90, "dip", k)
    d = art.ImageDraw.Draw(im)
    if look in ("pale", "i82586", "am2901"):
        c = PALE if look == "pale" else CERAMIC
        im.paste(c, (0, 0, im.width, im.height))
        if look != "pale":  # ceramic with a metal lid
            r = min(im.size) * 0.36
            d.rectangle(
                (im.width / 2 - r, im.height / 2 - r, im.width / 2 + r, im.height / 2 + r),
                fill=(150, 134, 86),
                outline=(92, 82, 60),
                width=2,
            )
    if look in ("eprom", "eprom2", "idprom", "eeprom", "prom"):  # paper label over the window
        a, b = im.width * 0.12, im.height * 0.1
        d.rectangle((a, b, im.width - a, im.height - b), fill=(214, 212, 200))
        ink = (40, 40, 44)
        word = {"eprom": "BOOT", "eprom2": "BOOT", "idprom": "ID PROM", "eeprom": "EEPROM", "prom": "RDC"}[look]
        t = ia.tight(word, min(im.width * 0.34, im.height * 0.24), ink, w=im.height * 0.66).rotate(90, expand=True)
        im.paste(t, (round((im.width - t.width) / 2), round((im.height - t.height) / 2)), t)
    r = im.width * 0.13  # notch
    d.ellipse((im.width / 2 - r, im.height - r, im.width / 2 + r, im.height + r), fill=(14, 14, 15))
    return im


class Board(ia.Board):
    def __init__(self, seed, w=lay.CARD[0], h=lay.CARD[1], tracks=700):
        super().__init__(w, h, GREEN, lambda u, v: (u * K, (h - v) * K), seed, COPPER, K)
        self.fine(tracks)

    def fine(self, n):
        r, (w, h) = self.rng, self.im.size
        for _ in range(n):
            x, y, a, c = r.randrange(w), r.randrange(h), r.randint(20, 190), r.randint(10, 160)
            b, flat, tint = (
                r.choice((-1, 1)) * r.randint(6, 30),
                r.random() < 0.5,
                ia.mix(GREEN, COPPER, r.uniform(0.15, 0.42)),
            )
            for i in range(r.randint(1, 6)):
                o = i * 3
                p = [(0, o), (a, o), (a + abs(b), o + b), (a + abs(b) + c, o + b)]
                self.d.line([(x + q, y + s) if flat else (x + s, y + q) for q, s in p], fill=tint, width=1)
        for _ in range(n // 2):
            x, y = r.randrange(w), r.randrange(h)
            self.d.ellipse((x - 1, y - 1, x + 1, y + 1), fill=ia.mix(GREEN, PAD, 0.4))

    def dip(self, q, ref=None):
        u, v, pins, wide, axis = q[:5]
        w, ln = size(pins, wide)
        a, b = (w, ln) if axis == "v" else (ln, w)
        self.rect(u, v, a + 4.2, b + 1.2 if axis == "v" else b + 4.2, outline=SILK, width=1)
        for i in range(pins // 2):
            t = (i - (pins / 2 - 1) / 2) * 2.54
            for s in (-1, 1):
                o = s * wide * 1.27
                self.dot(*((u + o, v + t) if axis == "v" else (u + t, v + o)), 0.75, PAD)
        if ref:
            du, dv = (0, ln / 2 + 1.9) if axis == "v" else (-ln / 2 - 1.5, 0)
            self.word(u + du, v + dv, ref, 1.5, 0 if axis == "v" else 90)

    def finish(self, title):
        w, h = self.im.size
        self.d.rectangle((0, 0, w - 1, h - 1), outline=ia.mix(GREEN, (0, 0, 0), 0.25), width=3)
        self.word(236, 5, title, 2.6, ink=SILK, spec="Helvetica:bold")
        for u, v in ((6, 6), (6, 400), (271, 6), (271, 400)):
            self.dot(u, v, 2.6, PAD, (30, 34, 30))
        return self.im


def boards():
    out = {}
    b = Board(11)
    for i, q in enumerate(lay.IOP):
        ref = {"eeprom": "U128", "idprom": "U56"}.get(q[5]) or ({"eprom": ("U223", "U196")[q[1] < 350]}.get(q[5]))
        b.dip(q, ref)
    for u, v, w, h in lay.CANS:
        b.rect(u, v, w + 2, h + 2, outline=SILK, width=1)
    for n, (_, z, nb) in (("J5", (0, 296.5, 0)), ("J4", (0, 231.5, 0)), ("J3", (0, 124.5, 0))):
        b.word(11, z - (37 if n == "J5" else 17 if n == "J4" else 30), n, 2.2)
    out["iop"] = b.finish("IOP")
    b = Board(12)
    tops = (30, 39, 48, 57, 62, 71, 78, 85, 91, 96, 105, 114, 123, 128, 137, 146, 151, 160)
    for i, q in enumerate(lay.MEB):
        ref = f"U{tops[round((q[1] - 165) / 11)] - round((q[0] - 17) / 24.4)}" if i < 90 else None
        b.dip(q, ref)
    for u, v, way in lay.MEB_RES:
        for s in (-1, 1):
            b.dot(u + (s * 4 if way == "u" else 0), v + (s * 4 if way == "v" else 0), 0.7, PAD)
    out["meb"] = b.finish("MEB")
    b = Board(13)
    refs = [("U170", "U154", "U138", "U122", "U106", "U95"), ("U169", "U153", "U137", "U121", "U105", "U94")]
    n = 0
    for q in lay.MPB + lay.MPB_ALU:
        ref = refs[round((q[0] - 18) / 14.7)][round((376 - q[1]) / 34)] if q[5] == "store" else None
        b.dip(q, ref)
        n += 1
    for u, v, s in lay.MPB_ARRAYS:
        b.rect(u, v, s + 3, s + 3, outline=SILK, width=2)
    out["mpb"] = b.finish("MPB")
    b = Board(14)
    for q in lay.DCM:
        b.dip(q)
    for u, v, s in lay.DCM_ARRAYS:
        b.rect(u, v, s + 3, s + 3, outline=SILK, width=2)
    out["dcm"] = b.finish("DCM")
    return out


def backplane(front):
    """Seen from the front (`front`: rows of soldered pins and tracks) or from the cards (outlines only)."""
    x0, x1, z0, z1 = lay.BP
    w, h = x1 - x0, z1 - z0
    b = Board(21 + front, w, h, 260)
    at = lambda x, z: (x - x0 if front else x1 - x, z - z0)  # noqa: E731
    rows = [(x + lay.CONN_X, *lay.J_UP) for x in lay.SLOT[:4]] + [(lay.SLOT[4] + lay.CONN_X, *lay.J_C5)]
    rows += [(x + lay.CONN_X, *lay.J_LOW) for x in lay.SLOT[1:]] + [lay.J_SUPPLY, lay.J_DISK]
    if front:  # broad supply tracks and the bus between the slots, as in the service drawing
        t = ia.mix(GREEN, COPPER, 1.0)
        for i in range(5):
            a = at(-70 + 4 * i, 300 + 6 * i)
            c = at(108 - 2 * i, 300 + 6 * i)
            b.d.line([b.px(*a), b.px(*c)], fill=t, width=7)
            b.d.line([b.px(*at(108 - 3.2 * i, 60)), b.px(*at(108 - 3.2 * i, 440))], fill=t, width=5)
        for x, z, n in rows[:4]:
            for i in range(n):
                p, q = at(x, z + (i - (n - 1) / 2) * 2.54), at(x - 25.4, z + (i - (n - 1) / 2) * 2.54)
                if x > lay.SLOT[3]:
                    b.d.line([b.px(*p), b.px(*q)], fill=ia.mix(GREEN, COPPER, 0.8), width=2)
    for x, z, n in rows:
        ln = n * 2.54
        b.rect(*at(x, z), 13, ln + 14, outline=SILK, width=2)
        for i in range(n):
            for j in (-1, 0, 1):
                b.dot(
                    *at(x + j * 2.54, z + (i - (n - 1) / 2) * 2.54),
                    0.85,
                    (200, 200, 190),
                    (120, 116, 96) if front else None,
                )
    for x, z in lay.J_FAN:
        b.rect(*at(x, z), 9, 13, outline=SILK, width=2)
        for i in range(4):
            for j in (-0.5, 0.5):
                b.dot(*at(x + j * 2.54, z + (i - 1.5) * 2.54), 0.85, (200, 200, 190))
    for x, z in (*lay.BP_SCREWS, lay.BP_STAYS):
        b.dot(*at(x, z), 4.6, PAD)
    names = ["J2", "J3", "J4", "J5", "J1", "J8", "J9", "J10", "J11", "J6", "J7"]
    for (x, z, n), s in zip(rows, names, strict=True):
        b.word(*at(x, z + n * 1.27 + 11), s, 2.6)
    return b.im


def adapter():
    """The disk's interface board, after the photo: 155 x 26.5 mm, wording as printed."""
    k, w, h = 8, 155.0, 26.5
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (22, 92, 58))
    d, r = art.ImageDraw.Draw(im), random.Random(5)
    d.rectangle((0, 0, im.width - 1, im.height - 1), outline=(60, 120, 70), width=5)
    d.rectangle((23 * k, 4 * k, 142 * k, 24 * k), fill=(30, 108, 66))
    for i in range(32):
        x = (41 + 2.54 * i) * k
        d.line((x, 19 * k, x + r.randint(-30, 30), 12 * k), fill=(48, 128, 82), width=4)
    for x in (6.8, 149):
        d.ellipse(((x - 3.2) * k, 9.6 * k, (x + 3.2) * k, 16 * k), fill=(196, 190, 170))
        d.ellipse(((x - 1.6) * k, 11.2 * k, (x + 1.6) * k, 14.4 * k), fill=(120, 150, 160))

    def put(x, y, s, mm=2.0):
        t = ia.tight(s, mm * k * 1.3, (222, 226, 216))
        im.paste(t, (round(x * k), round(y * k)), t)

    put(6, 18, "INTERFACE", 2.0)
    put(6, 21.6, "140E01890", 2.0)
    put(14.5, 7.5, "ASSY.", 2.0)
    put(15.5, 2.6, "J2", 2.2)
    put(56, 2.8, "J1", 2.2)
    put(118, 1.0, "E2", 1.9)
    put(113, 6.6, "E1", 1.9)
    put(110.5, 9.6, "+5 V", 1.6)
    put(139, 7.2, "E5", 1.9)
    put(123, 12, "+12 V", 1.6)
    put(138, 10.4, "12 V", 1.5)
    put(138, 12.8, "RET", 1.5)
    return im


def ribbon(n, k=10):
    """Grey flat cable, a blue edge at the right."""
    p = 1.27 * k
    im = art.Image.new("RGB", (round(n * p), 24), (138, 142, 150))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        d.rectangle((i * p + p * 0.72, 0, (i + 1) * p, 24), fill=(98, 100, 108))
    d.rectangle(((n - 1) * p, 0, n * p, 24), fill=(40, 78, 160))
    return im


def fan_hub(k=8):
    im = art.Image.new("RGB", (36 * k, 36 * k), (24, 24, 26))
    d = art.ImageDraw.Draw(im)
    d.ellipse((4 * k, 4 * k, 32 * k, 32 * k), fill=(30, 30, 32), outline=(44, 44, 46), width=k)
    return im


def disk_label(k=6):
    """Plain stand-in: the drives were bought in, from more than one maker."""
    im, d = ia.sheet(70, 34, k, (214, 214, 208))
    d.rectangle((k, k, im.width - k, im.height - k), outline=(60, 60, 64), width=3)
    ia.lines(im, 4 * k, 4 * k, ["RIGID DISK", "+5 V   +12 V"], 4.2 * k, (40, 40, 44), spec="Helvetica:bold")
    ia.grey_text(d, 4 * k, 20 * k, 60 * k, 3, 2.0 * k, (120, 120, 122), 4)
    return im


def perforated(cols, rows, pitch, k=4, bg=(150, 154, 156)):
    im, d = ia.sheet(cols * pitch, rows * pitch, k, bg)
    for i in range(cols):
        for j in range(rows):
            x, y = (i + 0.5) * pitch * k, (j + 0.5) * pitch * k
            r = 0.33 * pitch * k
            d.ellipse((x - r, y - r, x + r, y + r), fill=(20, 19, 20))
    return im


def artwork(a):
    pics = boards() | {"bpfront": backplane(True), "bprear": backplane(False)}
    at = art.Atlas(3400, 3490, bg=(*GREEN, 255), pad=6)
    flat = {
        n: at.add(art.Image.new("RGB", (20, 20), c)) for n, c in (("under", (34, 78, 56)), ("edge", (108, 116, 74)))
    }
    out = {n: at.add(im) for n, im in sorted(pics.items(), key=lambda q: -q[1].height)}
    out |= {n: ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2) for n, r in flat.items()}
    at.im.convert("RGB").save(f"{a}/xdr_boards.png")
    looks = {(q[5], q[2], q[3]) for q in lay.IOP + lay.MEB + lay.MPB + lay.MPB_ALU + lay.DCM}
    small = [(key(*q), chip_top(*q)) for q in sorted(looks)]
    small += [
        ("adapter", adapter()),
        ("rib20", ribbon(20)),
        ("rib34", ribbon(34)),
        ("hub", fan_hub()),
        ("disklabel", disk_label()),
        ("holes", perforated(12, 28, 6.0)),
    ]
    for n, side, rows in (
        ("mcc", 24, ["MCA1200ALS", "8541"]),
        ("ddc", 34, ["DDC", "8544"]),
        ("mdc", 24, ["MCA1200ALS", "8539"]),
    ):
        im = ia.top(side, side, rows, 0, "plcc", 10)
        small.append((n, im))
    lcc = ia.top(21, 22, ["80186"], 0, "plcc", 10)
    lcc.paste((160, 160, 162), (0, 0, lcc.width, lcc.height))  # bare heat spreader, as light as in the drawing
    small.append(("lcc", lcc))
    uv, rects = ia.pack(small, f"{a}/xdr_inside.png", (2048, 2048), EXTRA)
    ia.zinc(f"{a}/xdr_sheet.png")
    return {"in_uv": uv, "in": rects, "boards": out}
