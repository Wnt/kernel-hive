"""Artwork for the inside of the IBM PS/ValuePoint 6384 /D: system board, riser, modules, chip tops and labels on one sheet,
`vp_inside.png`, all drawn from valuepoint_layout. Photos are only looked at. Serial numbers and dates are left out,
bars are invented, and print that no photo shows is left off the chips.
"""

import random

import art
from inside_art import GOLD, PAD, SILK, Board, approvals, bars, contacts, mix, pack, sheet, tight, top

from machines import valuepoint_layout as lay

MASK, COPPER = (34, 60, 38), (78, 108, 62)
K = 7
EXTRA = {"conn": (30, 31, 33), "olive": MASK, "cream": (216, 208, 184), "simmgreen": (34, 92, 56), "pga": (34, 34, 37), "bluecap": (92, 116, 146),
         "ribgrey": (164, 164, 160), "ledgreen": (70, 170, 70), "ledamber": (206, 170, 60), "steel": (166, 167, 164), "alu": (150, 153, 152), "lid": (190, 160, 84),
         "riser": (28, 84, 56), "tanedge": (196, 128, 74), "slotpin": (150, 140, 108), "wwhite": (212, 208, 196), "wlblue": (64, 128, 196)}  # fmt: skip


def draw(back=False):
    x0, x1, y0, y1 = lay.BOARD
    b = Board(x1 - x0, y1 - y0, MASK, lambda x, y: ((x - x0) * K, (y1 - y) * K), 63 + back, COPPER, K)
    b.fabric(260, 1.27, 0.13)
    r = random.Random(84)
    ink = (196, 199, 192)

    def holes(q, nx, ny, px, py):
        for i in range(nx):
            for j in range(ny):
                b.dot(
                    q[0] + (i - (nx - 1) / 2) * px,
                    q[1] + (j - (ny - 1) / 2) * py,
                    0.72,
                    ink,
                    None if back else (40, 50, 40),
                )

    for q, a in ((lay.RISER, (2, 60, 5.08, 2.54)), (lay.VLB, (2, 38, 5.08, 2.54)), (lay.CACHE, (2, 46, 2.54, 2.54)), (lay.FEATURE, (2, 13, 2.54, 2.54)), (lay.POWER, (1, 12, 1, 3.96)),
                 (lay.IDE, (2, 20, 2.54, 2.54)), (lay.FLOPPY, (2, 17, 2.54, 2.54)), (lay.VEM[0], (20, 2, 2.54, 7.0)), (lay.VEM[1], (20, 2, 2.54, 7.0))):  # fmt: skip
        holes(q, *a)
    for q in lay.SIMMS:
        holes(q, 2, 36, 2.54, 2.54)
    n = 17
    for i in range(n):  # processor socket: three rows round an open middle
        for j in range(n):
            if min(i, j, n - 1 - i, n - 1 - j) < 3:
                b.dot(lay.CPU[0] + (i - 8) * 2.54, lay.CPU[1] + (j - 8) * 2.54, 0.7, ink)
    for u, w, _ in lay.PORTS.values():
        k = int(w / 3)
        for i in range(k):
            for j in (0, 1):
                b.dot(202 - u + (i - (k - 1) / 2) * 2.76, 401 + 2.84 * j, 0.75, ink)
    for p in lay.SCREWS:
        x, y = lay.at(*p)
        b.rect(x, y, 10.6, 10.6, fill=(186, 176, 150))
        b.dot(x, y, 2.2, (14, 15, 15))
    if back:
        for _ in range(1500):
            b.dot(r.uniform(x0 + 3, x1 - 3), r.uniform(y0 + 3, y1 - 3), 0.36, (176, 186, 168))
        return b.im.transpose(art.Image.FLIP_LEFT_RIGHT)
    for _ in range(1700):
        b.dot(r.uniform(x0 + 3, x1 - 3), r.uniform(y0 + 3, y1 - 3), 0.33, (170, 182, 156), (60, 80, 56))
    for ref, q in lay.CHIPS.items():
        b.chip(ref, q, name=False)
    x, y, w, d = lay.SMTCPU  # empty place of the soldered 486SX
    for s in (-1, 1):
        for i in range(49):
            t = (i - 24) * 0.63
            b.rect(x + s * 17.2, y + t, 2.2, 0.34, fill=PAD)
            b.rect(x + t, y + s * 17.2, 0.34, 2.2, fill=PAD)
    b.rect(x, y, w, d, outline=SILK, width=2)
    for q in (
        lay.RISER,
        lay.VLB,
        lay.CACHE,
        *lay.SIMMS,
        *lay.VEM,
        lay.IDE,
        lay.FLOPPY,
        lay.POWER,
        lay.FEATURE,
        lay.CPU,
    ):
        b.rect(q[0], q[1], q[2] + 2.4, q[3] + 2.4, outline=mix(MASK, SILK, 0.8), width=2)
    b.d.ellipse(
        [*b.px(lay.CELL[0] - 12.4, lay.CELL[1] + 12.4), *b.px(lay.CELL[0] + 12.4, lay.CELL[1] - 12.4)],
        outline=SILK,
        width=2,
    )
    for x, y, along, _ in lay.small():
        b.two(x, y, 2.6 if along else 1.4, 1.4 if along else 2.6, along)
    for a, h in lay.CANS:
        b.word(a - 191.6 + 5.4, h + 98, "+", 2.4)
    for i, q in enumerate(lay.SIMMS):
        b.word(q[0] - 6.2, q[1], f"MEM {i + 1}", 2.6, 90)
        b.word(q[0] - 6.0, q[1] - 40, f"J{19 + i}", 1.9, 90)
    for i, q in enumerate(lay.VEM):
        b.word(q[0] + 31, q[1], f"VEM{i + 1}", 2.0, 0)
    for n, p in (*lay.JUMPERS.items(), *lay.LAMPS.items()):
        x, y = lay.at(*p)
        up = n in lay.LAMPS
        b.rect(x, y, 6.6 if up else 4.4, 4.4 if up else 9.2, outline=SILK, width=2)
        b.word(x if up else x - 4.2, y + (4.2 if up else 0), n, 1.8, 0 if up else 90)
    for n, x, y, t in (("J11", lay.RISER[0] - 7.6, 370, -90), ("U49", lay.VLB[0] + 7.6, 168, -90), ("U56", lay.CACHE[0] - 6.4, 176, -90), ("U53", lay.SMTCPU[0] + 21.6, lay.SMTCPU[1], -90),
                       ("U58", lay.CPU[0] - 26.4, lay.CPU[1], 90), ("J8", lay.POWER[0] - 8, lay.POWER[1], -90), ("BT1", lay.CELL[0] - 15.6, lay.CELL[1], 0), ("J14", lay.FEATURE[0] + 6, 340, -90)):  # fmt: skip
        b.word(x, y, n, 2.0, t)
    for i, (x, y, along, dark) in enumerate(lay.small()[60::3]):
        b.word(x + (3.8 if along else 0), y + (0 if along else 2.9), f"{'R' if dark else 'C'}{i + 20}", 1.05, 0)
    return b.im


def riser(side):
    """`side` 1: the face towards the power supply. Drawn as the viewer sees it, up is up."""
    (y0, y1), (z0, z1) = lay.RISER_Y, lay.RISER_Z
    b = Board(
        y1 - y0,
        z1 - z0,
        EXTRA["riser"],
        lambda y, z: ((y - y0 if side > 0 else y1 - y) * 6, (z1 - z) * 6),
        9 + side,
        (84, 158, 104),
        6,
    )
    b.fabric(110, 1.27, 0.05)
    for z in (lay.SLOT_LEFT, *lay.SLOT_Z):
        for i in range(49):
            if i != 31:
                for s in (-1, 1):
                    b.dot(lay.SLOT_Y[1] - 6 - 2.54 * i, z + s * 2.54, 0.7, (196, 200, 190), (60, 90, 66))
    for i in range(60):  # contacts for the two sockets of the system board
        b.rect(lay.RISER[1] + (i - 29.5) * 2.54, z0 + 4, 1.7, 8, fill=GOLD)
    for i in range(56):
        b.rect(lay.VLB[1] + (i - 27.5) * 1.7, z0 + 4, 1.1, 8, fill=GOLD)
    return b.im


def simm(w=108.0, h=25.4, chips=True):
    b = Board(
        w,
        h,
        EXTRA["simmgreen"] if chips else (52, 84, 46),
        lambda x, y: (x * 9, (h - y) * 9),
        72 + chips,
        (104, 164, 104),
        9,
    )
    b.fabric(26, 1.27, 0.1)
    n = 72 if chips else 46
    for i in range(n):
        x = w / 2 + (i - (n - 1) / 2) * (1.27 if chips else 2.54) + ((3 if i >= n / 2 else -3) if chips else 0)
        b.rect(x, 2.4, 0.95 if chips else 1.7, 4.8, fill=GOLD)
    if chips:
        for x in (4.2, w - 4.2):
            b.dot(x, 10.2, 1.6, (170, 170, 150), (18, 20, 18))
    return b.im


def cpu():
    """Ceramic lid of the DX2, drawn after a photo of such a chip on Wikimedia Commons (valuepoint.sources.md).
    Its lot number and years are left out."""
    im, d = sheet(44.5, 44.5, 12, (92, 80, 92))
    white, dark = (206, 212, 226), (34, 28, 34)

    def put(text, box, spec, ink, slant=0.0):
        """Text fitted into a box of the photo's own proportions."""
        t = tight(text, 200, ink, spec)
        if slant:
            wide = t.width + round(t.height * slant)
            t = t.transform(
                (wide, t.height), art.Image.AFFINE, (1, slant, -t.height * slant, 0, 1, 0), art.Image.BICUBIC
            )
        x0, y0, x1, y1 = box
        t = t.resize((x1 - x0, y1 - y0), art.Image.LANCZOS)
        im.paste(t, (x0, y0), t)

    d.ellipse((14, 508, 26, 520), outline=(120, 108, 118), width=2)
    put("int", (178, 38, 266, 110), "Helvetica:bold", white)
    put("e", (268, 78, 318, 131), "Helvetica:bold", white)  # the dropped e
    d.rectangle((315, 38, 331, 108), fill=white)
    d.ellipse((341, 34, 370, 63), outline=white, width=3)
    put("R", (350, 41, 362, 56), "Helvetica:bold", white)
    d.rectangle((62, 153, 269, 238), outline=white, width=2)
    for y in (174, 188, 199, 208, 215, 221, 227, 232):
        d.line((108, y, 269, y), fill=white, width=2)
    d.rectangle((62, 153, 107, 238), fill=white)
    d.rectangle((80, 168, 91, 176), fill=(92, 80, 92))
    d.rectangle((80, 184, 91, 224), fill=(92, 80, 92))
    put("486", (113, 162, 256, 228), "Times New Roman", white)
    put("DX2", (295, 151, 434, 230), "Marker Felt", white, 0.22)
    put("TM", (274, 153, 302, 167), "Helvetica:bold", white)
    put("TM", (432, 153, 458, 167), "Helvetica:bold", white)
    f = "Menlo"
    put("A80486DX2-66", (146, 334, 370, 353), f, dark)
    put("SX955", (298, 390, 388, 409), f, dark)
    put("INTEL", (146, 418, 224, 438), f, dark)
    return im


def socket(n=17):
    """Processor socket: a grid of holes round an open middle."""
    im, d = sheet(48.6, 48.6, 10, EXTRA["pga"])
    for i in range(n):
        for j in range(n):
            if min(i, j, n - 1 - i, n - 1 - j) < 3:
                x, y = 243 + (i - 8) * 25.4, 243 + (j - 8) * 25.4
                d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(8, 8, 9), outline=(120, 104, 62), width=2)
    d.rectangle((140, 140, 346, 346), fill=(22, 24, 24))
    return im


WARN = [("DANGER", "DO NOT OPEN. DANGEROUS VOLTAGES INSIDE."), ("DANGER !", "NE PAS OUVRIR. TENSIONS DANGEREUSES."), ("GEVAAR !", "NIET OPENEN. GEVAARLIJKE VOLTAGES."), ("VORSICHT !", "ABDECKUNG NICHT OFFEN. GEFAHRLICHE SPANNUNG !"),
        ("ATTENZIONE", "NON APRIRE. TENSIONI PERICOLOSE ALL' INTERNO."), ("FARLIG", "SPÆNDING INDENI. LUK IKKE OP."), ("FARE", "MÅ IKKE ÅPNES. FARLIGE SPENNINGER INNENFOR."), ("PELIGRO", "NO ABRIR. PELIGRO ALTA TENSION."),
        ("PERIGO", "NÃO ABRA. VOLTAGENS PERIGOSAS NO INTERIOR."), ("FARA", "ÖPPNA EJ. FARLIG SPÄNNING INUTI."), ("VAROITUS", "VAARALLINEN JÄNNITE. ÄLÄ AVAA.")]  # fmt: skip


def yellow(w=78, h=45, k=12):
    im, d = sheet(w, h, k, (246, 216, 20))
    ink = (70, 60, 16)
    for i, (a, t) in enumerate(WARN):
        y = (2.0 + 3.75 * i) * k
        d.ellipse((19.2 * k, y + 1.1 * k, 20.2 * k, y + 2.1 * k), fill=ink)
        f = art.font("Helvetica", 3.0 * k)
        d.text((21 * k, y), a, font=f, fill=ink)
        x = 21 * k + d.textlength(a + " ", font=f)
        px = 2.1 * k
        g = art.font("Helvetica", px)
        px = min(px, px * (w * k - 2 * k - x) / d.textlength(t, font=g))
        d.text((x, y + 0.7 * k), t, font=art.font("Helvetica", px), fill=ink)
    d.line(
        [(4 * k, 27 * k), (10 * k, 16 * k), (16 * k, 27 * k), (4 * k, 27 * k), (10 * k, 16 * k)],
        fill=ink,
        width=round(0.9 * k),
        joint="curve",
    )
    d.text((10 * k, 22.8 * k), "!", font=art.font("Helvetica:bold", 7 * k), fill=ink, anchor="mm")
    d.text((3 * k, 41 * k), "P/N 79F3391", font=art.font("Helvetica", 2 * k), fill=ink)
    return im


def rating(w=56, h=29, k=12):
    im, d = sheet(w, h, k, (232, 233, 232))
    ink = (64, 66, 70)
    d.polygon([(2.2 * k, 7.6 * k), (5.4 * k, 1.6 * k), (8.6 * k, 7.6 * k)], fill=ink)
    d.ellipse((4.2 * k, 4.4 * k, 6.4 * k, 6.6 * k), outline=(232, 233, 232), width=4)
    d.text((10.6 * k, 3.2 * k), "DELTA ELECTRONICS, INC.", font=art.font("Helvetica:bold", 1.9 * k), fill=ink)
    approvals(im, 37 * k, 2.8 * k, 3.2 * k, ink)
    rows = [
        "MODEL: DPS-200PB-8    REV: C0",
        "IBM P/N : 52G7955   FRU NO. : 92F0411",
        "INPUT   100-125V~ / 7A,  200-240V~ / 4A,",
        "47Hz-63Hz",
        "OUTPUT   +5V / 20.0A,   -5V / 0.5A,",
        "204.5W   +12V / 8.0A,   -12V / 0.5A,",
        "MADE IN MEXICO",
    ]
    for i, t in enumerate(rows):
        d.text((2.4 * k, (9.0 + 2.7 * i) * k), t, font=art.font("Courier New:bold", 1.95 * k), fill=ink)
    return im


def alps(w=50, h=14.5, k=14):
    im, d = sheet(w, h, k, (186, 192, 204))
    ink = (34, 36, 44)
    for y, t, mm in (
        (0.6, "DFR723F34B", 2.9),
        (4.4, "RATING DC5V 1.38A", 1.9),
        (7.4, "ALPS ELECTRIC CO.,LTD.", 1.9),
        (10.4, "MADE IN JAPAN", 1.9),
    ):
        d.text((1.4 * k, y * k), t, font=art.font("Helvetica:bold", mm * k), fill=ink)
    approvals(im, 31 * k, 3 * k, 3.8 * k, ink)
    return im


def barlabel(w, h, text, k=12, seed=5):
    im, d = sheet(w, h, k, (232, 232, 228))
    p = bars((w - 6) * k, h * 0.5 * k, seed)
    im.paste(p, (round(3 * k), round(0.8 * k)), p)
    d.text(
        (w * k / 2, h * 0.8 * k), text, font=art.font("Courier New:bold", h * 0.22 * k), fill=(30, 30, 32), anchor="mm"
    )
    return im


def ribbon(n):
    im = art.Image.new("RGB", (24, n * 8), EXTRA["ribgrey"])
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        d.line((0, i * 8, 24, i * 8), fill=(112, 112, 110), width=2)
        d.line((0, i * 8 + 4, 24, i * 8 + 4), fill=(190, 190, 186), width=2)
    d.rectangle((0, 0, 24, 7), fill=(176, 54, 46))
    return im


def lampboard(w=100, h=140, k=5):
    """Circuit board under the hard disk; no photo shows it, so it stays plain."""
    b = Board(w, h, (26, 84, 56), lambda x, y: (x * k, (h - y) * k), 3, (84, 158, 104), k)
    b.fabric(60, 1.27, 0.2)
    return b.im


def artwork(a):
    pics = [(ref, top(q[0][2], q[0][3], q[4], q[5], q[1], 9)) for ref, q in lay.CHIPS.items()]
    pics += [("main", draw()), ("mainback", draw(True)), ("riserp", riser(1)), ("risern", riser(-1)), ("simm", simm()), ("cachecard", simm(118.0, 27.0, False)), ("cpu", cpu()), ("pga", socket()),
             ("yellow", yellow()), ("rating", rating()), ("alps", alps()), ("ibmpn", barlabel(68, 14, "IBM P/N-1619654")), ("boardbar", barlabel(36, 7.5, "", 10, 8)), ("rib40", ribbon(40)), ("rib34", ribbon(34)),
             ("hddpcb", lampboard()), ("isa", contacts(138, 8.8, 49, 2.54, EXTRA["conn"], 3.4, k=8)), ("rslot", contacts(157, 9.6, 60, 2.54, EXTRA["conn"], 3.6, k=8)),
             ("vslot", contacts(100, 9.6, 56, 1.7, EXTRA["conn"], 3.6, k=8)), ("cslot", contacts(118, 8.2, 46, 2.54, EXTRA["conn"], 3.4, k=8)), ("sslot", contacts(104, 6.0, 72, 1.27, EXTRA["conn"], 3.0, (176, 146, 84), k=9)),
             ("vem", contacts(54, 7.4, 20, 2.54, EXTRA["conn"], 5.4, k=9))]  # fmt: skip
    uv, rects = pack(pics, f"{a}/vp_inside.png", (4096, 4600), EXTRA)
    return {"vi_uv": uv, "vi": rects}
