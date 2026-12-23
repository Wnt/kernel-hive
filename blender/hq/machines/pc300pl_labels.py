"""Labels inside the IBM PC 300PL, set anew from the wording in the photos. Sources: pc300pl.sources.md, "Inside"."""

import random

import art

from machines import pc300pl_layout as lay
from machines.ibm5160_art import logo

try:
    from PIL import Image, ImageDraw
except ImportError:
    Image = ImageDraw = None


def text_on(im, x, y, s, px, ink, turn=0, spec="Nimbus Sans"):
    """`s`, about px high capitals, with its middle at x, y."""
    t = art.text(s, spec, px * 1.37, ink, 1)
    t = t.rotate(turn, expand=True) if turn else t
    im.paste(t, (round(x - t.width / 2), round(y - t.height / 2)), t)


def paper(w, h, k, bg=(228, 228, 224)):
    im = Image.new("RGB", (round(w * k), round(h * k)), bg)
    return im, ImageDraw.Draw(im)


def put(im, k, x, y, s, mm, ink=(40, 40, 44), spec="Nimbus Sans"):
    """Left end of the base line at x, y (mm)."""
    ImageDraw.Draw(im).text((x * k, y * k), s, font=art.font(spec, mm * k * 1.37), fill=ink, anchor="ls")


def bars(d, rng, x0, y0, x1, y1):
    """Bar code pattern without contents."""
    x = x0
    while x < x1:
        w = rng.choice((1, 2, 3))
        d.rectangle((x, y0, min(x + w, x1), y1), fill=(40, 40, 44))
        x += w + rng.choice((2, 3, 4))


def psu_label():
    k, mono = 9, "Nimbus Mono PS:bold"
    im, d = paper(116, 58, k)
    d.polygon([(4 * k, 15 * k), (10 * k, 3 * k), (16 * k, 15 * k)], fill=(50, 50, 54))
    d.ellipse((8.2 * k, 9.4 * k, 11.8 * k, 13 * k), fill=(228, 228, 224))
    put(im, k, 19, 11, "DELTA ELECTRONICS, INC.", 3.2, spec="Nimbus Roman:bold")
    for i, s in enumerate(
        (
            "MODEL: DPS-145PB",
            "IBM P/N",
            "INPUT 100-127V~ 5A, 200-240V~ 3A",
            "47Hz - 63Hz",
            "OUTPUT  +3.3V    10.0A   +5VSB",
            "        +5V      18.0A   -5V",
            "        +12V      4.2A   -12V",
            "145W    +3.3V & +5V TOTAL 100W MAX",
        )
    ):
        put(im, k, 4, 20 + 4.5 * i, s, 2.4, spec=mono)
    for x, y, r in ((89, 14, 5.5), (79.5, 24, 5.0)):
        d.ellipse(((x - r) * k, (y - r) * k, (x + r) * k, (y + r) * k), outline=(50, 50, 54), width=5)
    put(im, k, 86.6, 16.6, "N", 5.2, spec="Nimbus Sans:bold")
    for y in (17, 28):
        put(im, k, 99, y, "RU", 5.6, spec="Nimbus Sans:bold")
    return im


def psu_warning():
    k, ink = 9, (48, 44, 26)
    im, d = paper(48, 20, k, (232, 208, 34))
    d.polygon([(4 * k, 17.5 * k), (13.5 * k, 2.5 * k), (23 * k, 17.5 * k)], fill=ink)
    d.polygon(
        [
            (14.4 * k, 7 * k),
            (10.8 * k, 12.4 * k),
            (13.4 * k, 12 * k),
            (12 * k, 16.4 * k),
            (16.4 * k, 10.6 * k),
            (13.8 * k, 11 * k),
        ],
        fill=(232, 208, 34),
    )
    d.ellipse((27.5 * k, 2.4 * k, 43 * k, 17.6 * k), outline=ink, width=9)
    d.line((31 * k, 5.4 * k, 40 * k, 15 * k), fill=ink, width=14)
    d.line((40.4 * k, 5 * k, 30.4 * k, 15 * k), fill=ink, width=8)
    return im


def cd_label():
    k = 8
    im, d = paper(78, 68, k)
    d.ellipse((3 * k, 3 * k, 8 * k, 8 * k), fill=(60, 60, 66))
    put(im, k, 9, 7.6, "LG", 3.8, spec="Nimbus Sans:bold")
    for i, s in enumerate(("CD-ROM DRIVE", "MODEL : CRD-8322B", "5V    1.2A / 12V    0.7A")):
        put(im, k, 3, 13.2 + 3.7 * i, s, 2.2)
    d.rectangle((38 * k, 1.6 * k, 76 * k, 21 * k), fill=(224, 214, 40))
    d.rectangle((40 * k, 3.2 * k, 74 * k, 19.4 * k), outline=(44, 40, 26), width=10)
    for i, s in enumerate(("CLASS 1 LASER", "PRODUCT", "LASER KLASSE 1", "PRODUKT")):
        put(im, k, 44, 7.4 + 3.4 * i, s, 1.9)
    for i in range(6):
        d.line((3 * k, (25 + 1.4 * i) * k, (75 - 6 * (i == 5)) * k, (25 + 1.4 * i) * k), fill=(140, 140, 146), width=3)
    put(im, k, 3, 41, "TÜV", 4.6, spec="Nimbus Roman:bold")
    put(im, k, 19, 41, "CE", 6.4)
    for i in range(11):
        d.line(
            (34 * k, (35 + 1.45 * i) * k, (75 - 4 * (i % 4 == 3)) * k, (35 + 1.45 * i) * k),
            fill=(140, 140, 146),
            width=3,
        )
    for x in (6.5, 18):
        d.ellipse(((x - 3.6) * k, 45 * k, (x + 3.6) * k, 52.2 * k), outline=(60, 60, 66), width=5)
    bars(d, random.Random(8), 26 * k, 55 * k, 74 * k, 61 * k)
    put(im, k, 30, 66, "ROM VER. 1.11", 2.1)
    return im


def fdd_label():
    k = 9
    im, d = paper(40, 46, k)
    for i, s in enumerate(("L/EAA", "P/N 76H6093", "FRU 75H9550")):
        put(im, k, 2, 6 + 6 * i, s, 3.8, spec="Nimbus Mono PS:bold")
    put(im, k, 2, 25, "SONY", 3.6, spec="Nimbus Roman:bold")
    put(im, k, 2, 30.5, "MODEL MPF920-L", 2.1)
    put(im, k, 27, 35, "CE", 5.0)
    put(im, k, 14, 43, "RU", 4.2, spec="Nimbus Sans:bold")
    d.ellipse((24 * k, 38.6 * k, 29 * k, 43.6 * k), outline=(60, 60, 66), width=5)
    d.polygon([(31 * k, 43.4 * k), (34 * k, 38.6 * k), (37 * k, 43.4 * k)], outline=(60, 60, 66), width=4)
    return im


def barcode(w, h, k=8, seed=1):
    im, d = paper(w, h, k)
    bars(d, random.Random(seed), 3 * k, 1.6 * k, (w - 3) * k, (h - 3.0) * k)
    return im


def hub():
    """Hub sticker of the front fan, 34 mm."""
    k = 12
    im = Image.new("RGB", (34 * k, 34 * k), (30, 30, 32))
    d = ImageDraw.Draw(im)
    d.ellipse((4, 4, 34 * k - 4, 34 * k - 4), fill=(170, 184, 176))
    d.chord((4, 4, 34 * k - 4, 34 * k - 4), 180, 360, fill=(24, 122, 66))
    d.line((5, 17 * k, 34 * k - 5, 17 * k), fill=(230, 234, 230), width=8)
    text_on(im, 17 * k, 9 * k, "Nidec", 5.2 * k, (232, 238, 232), 0, "Nimbus Sans:bold:italic")
    text_on(im, 18 * k, 14 * k, "BETA V", 2.8 * k, (232, 238, 232), 0, "Nimbus Sans:bold")
    text_on(im, 17 * k, 21 * k, "TA350DC", 3.0 * k, (50, 54, 52), 0, "Nimbus Sans:bold")
    return im


def cpu_top():
    """Upper edge of the processor cartridge, 140 x 16.5 mm, read from the right-hand side of the machine."""
    k = 9
    im = Image.new("RGB", (140 * k, round(16.5 * k)), (34, 34, 37))
    d = ImageDraw.Draw(im)
    text_on(im, 127 * k, 8.4 * k, "intel", 5.4 * k, (214, 216, 216), 180, "Nimbus Sans:bold")
    d.rounded_rectangle((75 * k, 2 * k, 118 * k, 14 * k), 8, fill=(222, 224, 226))
    bars(d, random.Random(3), 83 * k, 5 * k, 110 * k, 10 * k)
    text_on(im, 90 * k, 12 * k, "FRU - 02K2778", 1.4 * k, (50, 50, 54), 180)
    text_on(im, 40 * k, 6 * k, "80523PY350512PE SL2U3", 1.9 * k, (108, 104, 102), 180)
    text_on(im, 40 * k, 10 * k, "COSTA RICA", 1.9 * k, (108, 104, 102), 180)
    return im


def disk_label():
    """IBM DPTA-373420: the drive is named by the start-up screen of machine B; its own label was not photographed (ESTIMATE)."""
    k = 8
    im, d = paper(92, 74, k)
    d.rectangle((0, 0, 92 * k, 15 * k), fill=(44, 62, 120))

    logo(d, 4 * k, 2.8 * k, 24 * k, (236, 238, 240))
    put(im, k, 34, 10, "Deskstar", 5.0, (236, 238, 240), "Nimbus Sans:bold")
    for i, s in enumerate(("Model: DPTA-373420", "34.2 GB    7200 RPM    ATA/IDE", "+5V DC    +12V DC")):
        put(im, k, 4, 23 + 6 * i, s, 3.0)
    bars(d, random.Random(5), 4 * k, 42 * k, 62 * k, 52 * k)
    for i in range(6):
        d.line((4 * k, (57 + 2.4 * i) * k, (84 - 7 * (i % 3)) * k, (57 + 2.4 * i) * k), fill=(150, 150, 156), width=3)
    return im


def cable_label():
    k = 9
    im, d = paper(30, 26, k)
    for i, s in enumerate(("P/N 76H4903", "EC E71503D", "FRU 76H7340", "VEN: PHOENIX")):
        put(im, k, 2, 5.4 + 5.6 * i, s, 2.5)
    return im


def sticker():
    """Inside of the cover: layout of the boards and the switch settings, as on the label of a sister machine."""
    k, ink = 7, (46, 48, 58)
    im, d = paper(190, 118, k)

    def box(x0, y0, x1, y1, w=2, fill=None):
        d.rectangle((x0 * k, y0 * k, x1 * k, y1 * k), outline=ink, width=w, fill=fill)

    box(2, 2, 188, 116, 3)
    put(im, k, 5, 8, "System board", 3.0, spec="Nimbus Sans:bold")
    f = 98 / lay.W
    ox, oy = 6, 12
    box(ox, oy, ox + 98, oy + lay.H * f)
    for x, y, la, lh, *_ in [*lay.QFP, *lay.SO[:6], *((x, y, 27, 27) for x, y, _ in lay.BGA)]:
        cx, cy = ox + x / 4 * f, oy + y / 4 * f
        box(cx - la * f / 2, cy - lh * f / 2, cx + la * f / 2, cy + lh * f / 2, 1)
    a, h, ln = lay.AGP
    box(ox + (a - ln / 2) * f, oy + (lay.H - h - 4) * f, ox + (a + ln / 2) * f, oy + (lay.H - h + 4) * f)
    for h in lay.DIMM_H:
        box(ox + (lay.DIMM_A[0] - 12) * f, oy + (lay.H - h - 3) * f, ox + lay.DIMM_A[1] * f, oy + (lay.H - h + 3) * f)
    h, a0, a1 = lay.SLOT1
    box(ox + a0 * f, oy + (lay.H - h - 8) * f, ox + a1 * f, oy + (lay.H - h + 8) * f)
    for x, y, s in (
        (38, 79.5, "AGP"),
        (70, 79.5, "Memory"),
        (70, 46, "Processor"),
        (72, 24, "Rocker switch"),
        (40, 52, "CMOS clear (J9)"),
    ):
        put(im, k, x, y, s, 1.9)
    put(im, k, 5, 88, "Riser card", 3.0, spec="Nimbus Sans:bold")
    f = 0.21
    d.polygon([((50 + u * f) * k, (114 - v * f) * k) for u, v in lay.OUTLINE], outline=ink, width=2)
    for v, (u0, u1) in [*((v, lay.ISA_U) for v in lay.ISA), *((v, lay.PCI_U) for v in lay.PCI)]:
        box(50 + u0 * f, 114 - (v + 3.5) * f, 50 + u1 * f, 114 - (v - 3.5) * f, 1)
    put(im, k, 112, 8, "Rocker switches", 3.0, spec="Nimbus Sans:bold")
    rows = (
        "1-4  CPU Speed Select",
        "5  ROM Recovery",
        "6  Ethernet Disable",
        "7  PAP Enable",
        "8  Diskette Write Protect",
    )
    for i, s in enumerate(rows):
        put(im, k, 113, 16 + 5.2 * i, s, 2.3)
        d.line((112 * k, (17.8 + 5.2 * i) * k, 184 * k, (17.8 + 5.2 * i) * k), fill=ink, width=1)
    put(im, k, 112, 50, "CPU switch settings", 3.0, spec="Nimbus Sans:bold")
    for r in range(8):
        for c in range(6):
            box(112 + 12 * c, 54 + 6.4 * r, 124 + 12 * c, 60.4 + 6.4 * r, 1)
            put(
                im, k, 114, 58.8 + 6.4 * r, ("CPU MHz", "233", "266", "300", "333", "350", "400", "450")[r], 1.6
            ) if c == 0 else None
            if r and c > 1:
                d.line(
                    ((115 + 12 * c) * k, (57.4 + 6.4 * r) * k, (121 + 12 * c) * k, (57.4 + 6.4 * r) * k),
                    fill=(140, 140, 150),
                    width=4,
                )  # On or Off: not readable
    return im
