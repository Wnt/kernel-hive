"""IBM 7020-40P, inside: board pictures, chip tops and labels, drawn from the table in rs6000_layout. Photos are only
looked at. Serial numbers, the Ethernet address and bar digits are left out; the bars are invented."""

import math
import random

import art
from inside_art import (
    CHIP,
    GOLD,
    PAD,
    SILK,
    Board,
    approvals,
    bars,
    contacts,
    lines,
    mix,
    pack,
    sheet,
    tight,
    top,
    zinc,
)

from machines import rs6000_art as closed_art
from machines import rs6000_layout as lay

MASK, COPPER = (22, 86, 50), (98, 148, 84)
YELLOW = (206, 190, 58)
BW, BH = 4096, 2560


def turned(im, deg):
    return im.rotate(deg, expand=True) if deg else im


def words(b, rows, ink=SILK, spec="Helvetica"):
    """(u, v, text, height in mm, turn) in photo pixels of the system board."""
    for u, v, s, mm, turn in rows:
        b.word(*lay.at(u, v), s, mm, turn, ink, spec)


def pads(b, x, y, n, pitch, along, r=0.8, ink=PAD, hole=(30, 40, 34)):
    for i in range(n):
        o = (i - (n - 1) / 2) * pitch
        b.dot(x + (o if along else 0), y + (0 if along else o), r, ink, hole)


def planar():
    x0, x1, y0, y1 = lay.BOARD
    b = Board(x1 - x0, y1 - y0, MASK, lambda x, y: ((x - x0) * 8, (y1 - y) * 8), 40, COPPER)
    b.fabric(330, 1.27, 0.12)
    r = random.Random(8)
    for _ in range(2600):  # plated holes, thick between the chips, thin at the front left
        u, v = r.uniform(80, 1950), r.uniform(180, 1500)
        x, y = lay.at(u, v)
        b.dot(x, y, 0.34, (176, 186, 168), (70, 100, 78))
    for q in lay.PADS:
        b.rect(*q, 8.4, 8.4, fill=(206, 164, 130))
        b.dot(*q, 3.6, (190, 146, 112))
    for u, v in lay.FIDUCIAL:
        x, y = lay.at(u, v)
        b.rect(x, y, 2.8, 2.8, fill=(20, 24, 22))
        b.dot(x, y, 0.75, (206, 200, 170))
    for u, v in lay.HOLES:
        b.dot(*lay.at(u, v), 2.6, (24, 120, 60), (14, 16, 15))
    b.dot(*lay.at(1893, 287), 2.3, (30, 36, 32), (150, 140, 128))
    b.dot(*lay.at(1884, 527), 2.8, (222, 224, 218))
    for v0, v1, u0, u1 in ((843, 880, 386, 1056), (918, 955, 386, 1056)):  # solder dots along the riser socket
        for i in range(int((u1 - u0) / 15.2)):
            for j in range(3):
                b.dot(*lay.at(u0 + i * 15.2 + 7 * (j % 2), v0 + j * (v1 - v0) / 2), 0.62, (188, 196, 184))
    for ref, q in lay.CHIPS.items():
        b.chip(ref, q, name=ref not in ("U49",))
    fx, fy = lay.FLASH
    b.rect(fx, fy, 21, 21, outline=SILK, width=2)
    for u, v, w, ln, n, name in lay.EMPTY:
        x, y = lay.at(u, v)
        for s in (-1, 1):
            for i in range(n):
                b.rect(x + s * (w / 2 + 2.0), y + (i - (n - 1) / 2) * ln / n, 2.0, 0.6, fill=(196, 194, 170))
        b.rect(x, y, w * 0.8, ln, outline=SILK, width=3)
        b.word(x + 1, y + ln / 2 + 2.4, name, 1.8, 0)
    x, y = lay.at(1793, 486)  # S7
    b.rect(x, y, 8, 8, outline=SILK, width=3)
    for i in range(7):
        o = (i - 3) * 1.27
        for s in (-1, 1):
            b.rect(x + s * 6.2, y + o, 2.2, 0.6, fill=(196, 194, 170))
            b.rect(x + o, y + s * 6.2, 0.6, 2.2, fill=(196, 194, 170))
    b.word(x + 6, y + 8.4, "S7", 1.8, 0)
    for u, v in lay.CHOKES + lay.FUSES:
        x, y = lay.at(u, v)
        b.rect(x, y, 5.6, 8.6, outline=SILK, width=2)
    for u, v in lay.TANTS:
        b.rect(*lay.at(u, v), 8.6, 5.6, outline=SILK, width=2)
    for cx, cy, w, d in ((*lay.CACHE[:2], 13, 141), (*lay.RISER[:2], 14, 164)):
        b.rect(cx, cy, w, d, outline=SILK, width=3)
    for x, y in zip(lay.DIMM_X, lay.DIMM_Y, strict=True):
        b.rect(x, y, 10, 146, outline=mix(MASK, SILK, 0.8), width=2)
    x, y = lay.at(1730, 1478)
    b.rect(x, y, 6, 21, outline=SILK, width=2)
    words(b, [
        (1545, 1384, "POWER-UP SOCKET", 2.4, -90), (720, 893, "RISER  CONNECTOR", 3.0, -90), (1310, 1483, "LOCK", 2.2, -90), (1546, 1493, "RESET", 1.6, -90), (1589, 1493, "HDD", 1.6, -90),
        (1640, 1493, "PWRGD", 1.5, -90), (1734, 1505, "RISC_WATCH", 1.7, -90), (1241, 292, "FLOPPY", 2.4, 0), (775, 353, "SEE  SERVICE  MANUAL  FOR", 1.5, -90),
        (760, 365, "BATTERY REPLACEMENT", 1.4, -90), (228, 672, "EXT SCSI", 2.0, 0), (168, 960, "J31  SERIAL 2", 2.0, 0), (158, 1115, "SERIAL 1  J30", 2.0, 0), (152, 1330, "J5  MOUSE", 2.0, 0),
        (150, 1445, "J4  KYBD", 2.0, 0), (1912, 1033, "FAN", 1.2, 0), (872, 1427, "J1       DIMM 1", 2.6, -90), (872, 1343, "J2       DIMM 2", 2.6, -90),
        (872, 1262, "J6       DIMM 3", 2.6, -90), (872, 1186, "J8       DIMM 4", 2.6, -90), (872, 1106, "J9       DIMM 5", 2.6, -90), (815, 225, "J3", 2.0, 0), (930, 325, "J35", 2.0, 0),
        (200, 590, "J34", 1.8, 0), (1898, 832, "© COPYRIGHT IBM CORP", 1.2, 180), (1924, 826, "ALL RIGHTS RESERVED", 1.0, 180), (1912, 690, "EC61D281B", 2.4, 180),
        (1924, 1168, "IBM MICROELECTRONICS", 2.0, 0), (1222, 372, "J20", 1.8, 0),
    ])  # fmt: skip
    words(b, [(1420, 215, "MAR 2 1  1994  -10. 5 PM", 3.6, 90)], (150, 190, 160))
    for u, v in ((1903, 335), (1900, 472)):  # rubber stamps
        x, y = lay.at(u, v)
        a, c = b.px(x, y)
        b.d.ellipse((a - 32, c - 32, a + 32, c + 32), outline=(90, 140, 104), width=3)
    x, y = lay.at(498, 1470)
    a, c = b.px(x, y)
    b.d.ellipse((a - 50, c - 50, a + 50, c + 50), outline=(120, 160, 130), width=3)
    return b.im


def pci():
    x0, x1, y0, y1 = lay.PCI
    mask = (30, 118, 58)
    b = Board(x1 - x0, y1 - y0, mask, lambda x, y: ((x - x0) * 8, (y1 - y) * 8), 91, (104, 160, 76))
    b.fabric(170, 1.27, 0.18)
    for x, y, w, h in lay.VRAM + [(14.0, y, 26.5, 12.6) for y in lay.VRAM_EMPTY]:
        for s in (-1, 1):
            for i in range(32):
                b.rect(x + (i - 15.5) * 0.8, y + s * (h / 2 + 0.9), 0.42, 2.2, fill=(168, 160, 120))
    for x, y in zip((27.6,) * 4, lay.VRAM_EMPTY, strict=True):
        b.rect(x, y, 0.2, 16, fill=SILK)
        b.rect(0.6, y, 0.2, 16, fill=SILK)
    for ref, q in lay.PCI_CHIPS.items():
        b.chip(ref, q, name=False)
    for x, y, w, h, _ in lay.BI:
        b.rect(x, y, w + (4 if h > w else 0), h + (0 if h > w else 4), outline=mix(mask, SILK, 0.7), width=1)
    x, y = lay.PCI_DIP
    b.rect(x, y, 38.6, 21.4, outline=SILK, width=3)
    for x, y in lay.BEADS:
        a, c = b.px(x, y - 1.2)
        b.d.ellipse((a - 21, c - 21, a + 21, c + 21), outline=SILK, width=2)
    for x, y, along in lay.PCI_SMALL:
        b.rect(x, y, 5.2 if along else 3.0, 3.0 if along else 5.2, outline=SILK, width=2)
    for i in range(34):  # test edge
        if i != 26:
            b.rect(-13.6 - i * 1.27, 232.7, 0.85, 3.2, fill=(176, 122, 52))
    for x, y, s, mm, t in ((-5.2, 300, "VIPER PRO PCI/VP  Rev. A5    © 1994 U.S.A.", 2.3, -90), (-63.5, 322, "DIAMOND", 4.2, -90), (-66.3, 322, "Computer Systems, Inc.", 1.6, -90),
                           (13, 412.6, "FEATURE CONNECTOR", 1.5, 0), (18, 232.9, "FCC ID:", 1.7, 180), (-14.4, 240, "68", 1.4, -90), (-56.4, 239, "35", 1.4, -90)):  # fmt: skip
        b.word(x, y, s, mm, t)
    r = random.Random(3)
    for x, y, along in lay.PCI_SMALL[9:]:
        b.word(
            x + (0 if along else 3),
            y + (3.4 if along else 0),
            r.choice("RC") + str(r.randint(10, 180)),
            1.1,
            180 if not along else -90,
        )
    a, c = b.px(-64.5, 337)  # maker's woven diamond
    for i in range(-3, 4):
        b.d.line((a - 28 + i * 8, c + i * 8, a + i * 8, c - 28 + i * 8), fill=SILK, width=2)
        b.d.line((a - 28 - i * 8 + 28, c + 28 + i * 8 - 28 + 28 - 28, a + 28 - i * 8, c + i * 8), fill=SILK, width=2)
    return b.im


def isa():
    x0, x1, y0, y1 = lay.ISA
    mask = (46, 108, 48)
    b = Board(x1 - x0, y1 - y0, mask, lambda x, y: ((x - x0) * 8, (y1 - y) * 8), 17, (88, 140, 72))
    b.fabric(60, 1.27, 0.05)
    y_ = YELLOW
    b.rect(-150, 385, 46, 60, outline=(30, 128, 84), width=6)
    for ref, q in lay.ISA_CHIPS.items():
        b.chip(ref, q, name=False)
        (x, y, w, h) = q[0]
        if ref != "ASIC":
            b.rect(x, y, w + 1.4, h + 5, outline=y_, width=2)
    b.rect(-188.4, 276.5, 12.6, 13, fill=(214, 184, 24))
    b.rect(-136, 361, 9.4, 16, fill=(150, 150, 136), outline=y_, width=3)
    for i in range(7):
        for j in range(8):
            b.dot(-139.6 + i * 1.2, 355.5 + j * 1.2, 0.3, (70, 80, 66))
    b.rect(-190.3, 347.3, 13.6, 40, outline=y_, width=3)
    b.rect(-161.5, 331.4, 16, 7, outline=y_, width=2)
    for x, y, along in lay.ISA_SMALL:
        b.rect(x, y, 3.4 if along else 1.8, 1.8 if along else 3.4, fill=(168, 160, 128))
    for x, y, s, mm, t, ink in ((-184.6, 276, "3Com", 5.0, 90, (30, 60, 30)), (-193.6, 311, "EtherLink III", 3.0, 90, y_), (-190.6, 297, "© 1994   3C509B", 1.7, 90, y_), (-187.4, 301, "ALL RIGHTS RESERVED", 1.7, 90, y_),
                                (-184.2, 298, "ASSY 03-0021-", 1.6, 90, y_), (-180.4, 293, "FCC ID:", 1.6, 90, y_), (-152, 262.8, "10Mbps Signalling Rate", 1.8, 0, y_), (-136.5, 352, "VR40", 1.6, 180, y_)):  # fmt: skip
        b.word(x, y, s, mm, t, ink)
    b.rect(-184.4, 313, 4, 7.6, fill=(214, 184, 24))
    b.rect(-192, 319, 3.4, 11, fill=(214, 184, 24))
    r = random.Random(5)
    for x, y, _ in lay.ISA_SMALL[::2]:
        b.word(x - 3.2, y, r.choice("RC") + str(r.randint(10, 90)), 1.1, 180, y_)
    for i in range(31 + 18):  # edge fingers
        o = i + (2.6 if i > 30 else 0)
        b.rect(-98.6 - 1.4, 271 + o * 2.54, 6.0, 1.6, fill=GOLD)
    return b.im


def riser(side):
    """`side` 1: the face with the PCI sockets, seen from +x; -1: the ISA face. Drawn as the viewer sees it, up is up."""
    w, h = lay.RISER_Y[1] - lay.RISER_Y[0], lay.RISER_Z[1] - lay.RISER_Z[0]
    y0, z0 = lay.RISER_Y[0], lay.RISER_Z[0]
    mask = (18, 92, 62)
    b = Board(
        w,
        h,
        mask,
        lambda y, z: ((y - y0) * 8 if side > 0 else (lay.RISER_Y[1] - y) * 8, (z0 + h - z) * 8),
        6 + side,
        (70, 140, 96),
    )
    b.fabric(90, 1.27, 0.06)
    for i in range(7):  # openings along the top with a bright rim
        b.rect(284 + i * 17.6, 108.4, 12.8, 4.2, fill=(196, 200, 190))
        b.rect(284 + i * 17.6, 108.4, 11.6, 3.2, fill=(16, 18, 20))
    for z in (101.5, 103.2, 72.5, 74.2):
        for i in range(88):
            b.dot(277 + i * 1.27, z, 0.42, (190, 196, 180), (60, 90, 70))
    for i in range(3):
        b.rect(262 + i * 6, 90, 2.6, 4.6, outline=SILK, width=2)
    b.word(262, 104, "RISER  8185005", 1.8, 0)
    b.rect(255.5, 88, 4.4, 8, fill=(222, 222, 214))
    for i in range(100):  # contacts that go into the system board
        b.rect(249 + i * 1.58, 14.0, 1.0, 4.4, fill=GOLD)
    return b.im


def dimm(old=False):
    """One face of a memory module, contacts down."""
    w, h = lay.DIMM
    mask = (92, 82, 28) if not old else (40, 84, 44)
    b = Board(w, h, mask, lambda x, y: (x * 10, y * 10), 5 + old, (170, 128, 60), k=10)
    r = random.Random(2)
    for _ in range(420):
        b.dot(r.uniform(4, 118), r.uniform(1, 21), 0.35, (196, 132, 70), (70, 60, 24))
    for i in range(84):
        x = 9.4 + i * 1.27 + (4.6 if i > 9 else 0) + (4.6 if i > 39 else 0)
        b.rect(x, 23.4, 0.95, 3.6, fill=(214, 180, 96))
    for x in (24.0, 65.6):
        b.rect(x, 24.0, 2.0, 3.0, fill=(20, 22, 20))
    for x, y, q in ((3.6, 7.6, 1.9), (4.6, 21.6, 1.7), (128.8, 21.6, 1.7), (131.6, 8.4, 2.2)):
        b.dot(x, y, q, (190, 180, 140), (22, 24, 22))
    if not old:
        for x in lay.DIMM_CHIPS:
            b.rect(x, 2.0, 4.0, 1.6, fill=(196, 190, 176))
            b.rect(x, 2.0, 2.2, 1.8, fill=(150, 134, 120))
        b.word(127, 3.4, "384", 2.4, 0, (190, 170, 60))
    return b.im


def boards(a):
    im = art.Image.new("RGB", (BW, BH), (30, 60, 40))
    out = {}

    def put(name, pic, x, y):
        im.paste(pic, (x, y))
        out[name] = (x / BW, 1 - (y + pic.height) / BH, (x + pic.width) / BW, 1 - y / BH)

    put("main", planar(), 0, 0)
    put("pci", pci(), 1804, 0)
    put("isa", isa(), 2586, 0)
    put("riserp", riser(1), 1804, 1742)
    put("riseri", riser(-1).resize((972, 606), art.Image.LANCZOS), 3110, 1800)
    d = art.ImageDraw.Draw(im)
    d.rectangle((3400, 500, 3430, 530), fill=(118, 122, 84))
    d.rectangle((3440, 500, 3470, 530), fill=(26, 70, 44))
    im = im.resize((round(BW * 0.8), round(BH * 0.8)), art.Image.LANCZOS)  # still finer than the 6 px/mm of the photos
    im.save(f"{a}/rs_boards.png")
    return out | {"edge": (3415 / BW, 1 - 515 / BH), "under": (3455 / BW, 1 - 515 / BH)}


# --- chip tops and labels ----------------------------------------------------


def lid(w, blue, die, rows, frame=(34, 32, 32), tilt=0):
    """Flat pack with a printed blue lid and the bare die in the middle; `rows`: x, y, size, text."""
    n = round(w * 13)
    im = art.Image.new("RGB", (n, n), frame)
    d = art.ImageDraw.Draw(im)
    e = n * 0.055
    d.rounded_rectangle((e, e, n - e, n - e), n * 0.03, fill=blue)
    c, q = n / 2, n * (0.1 if not tilt else 0.115)
    p = [
        (
            c + q * math.sqrt(2) * math.cos(math.radians(45 + tilt + 90 * i)),
            c + q * math.sqrt(2) * math.sin(math.radians(45 + tilt + 90 * i)),
        )
        for i in range(4)
    ]
    d.polygon(p, fill=die, outline=mix(die, (255, 255, 255), 0.4))
    for x, y, s, t in rows:
        g = art.text(t, "Helvetica:bold", n * s, (214, 222, 236), 1)
        im.paste(g, (round(x * n - g.width / 2), round(y * n - g.height / 2)), g)
    return im


def sticker(q, rows, turn, sx, sy):
    (_, _, w, h), kind, *_ = q
    im = top(w, h, [], 0, kind)
    a, b = round(im.width * sx), round(im.height * sy)
    if turn in (90, -90):
        a, b = b, a
    p = art.Image.new("RGB", (a, b), (228, 228, 224))
    px = b / (len(rows) * 1.35)
    lines(p, a * 0.08, b * 0.06, rows, px, (70, 72, 80), a * 0.84, 1.3, "Courier New:bold")
    p = turned(p, turn)
    im.paste(p, ((im.width - p.width) // 2, (im.height - p.height) // 2))
    return im


def rating():
    """The supply's white label, reads from the rear: 60 x 60 mm."""
    ink = (52, 54, 66)
    im, d = sheet(60, 60, 12, (230, 232, 238))
    lines(
        im,
        22,
        24,
        [
            "INPUT",
            "100-127V~5.0A",
            "200-240V~2.85A",
            "50/60Hz",
            "OUTPUT",
            "+ 5V 20.0A MAX",
            "+ 12V 8.0A MAX",
            "(11A 15 SECS)",
            "- 12V 0.5A MAX",
            "- 5V 0.5A MAX",
            "AUX+5V 20mA MAX",
            "MAX POWER 200W",
        ],
        27,
        ink,
        252,
    )
    lines(im, 330, 30, ["Minebea Electronics", "(UK) Ltd", "MADE IN THAILAND"], 34, ink, 330)
    lines(
        im,
        306,
        196,
        [
            "MEUK No.  ME200SOCSCV00",
            "PART No.   AF000132",
            "E.C. No.     D31234",
            "SERIAL No.",
            "YY/WW.     94/49",
            "IBM PT No.   06H2965",
            "IBM FRU No.  06H2967",
        ],
        27,
        ink,
        390,
        1.32,
    )
    d.line((290, 20, 290, 470), fill=ink, width=5)
    d.line((290, 166, 700, 166), fill=ink, width=4)
    d.line((20, 474, 700, 474), fill=ink, width=5)
    d.rectangle((30, 492, 266, 572), outline=ink, width=3)
    lines(im, 40, 500, ["TÜV"], 62, ink, spec="Helvetica:bold")
    lines(im, 178, 510, ["Bauart", "geprüft"], 21, ink)
    approvals(im, 318, 510, 44, ink)
    t = bars(620, 78, 14, ink)
    im.paste(t, (40, 606), t)
    lines(im, 420, 580, ["LEVEL 3"], 18, ink)
    return im


WARN = ("DANGER DO NOT OPEN. DANGEROUS VOLTAGES INSIDE.", "DANGER ! NE PAS OUVRIR. TENSIONS DANGEREUSES.", "GEVAAR ! NIET OPENEN GEVAARLIJKE VOLTAGES.", "VORSICHT ! ABDECKUNG NICHT ÖFFEN. GEFÄHRLICHE SPANNUNG!",
        "ATTENZIONE NON APRIRE TENSIONI PERICOLOSE ALL'INTERNO.", "FARLIG SPÆNDING INDENI. LUK IKKE OP.", "FARE MÅ IKKE ÅPNES. FARLIGE SPENNINGER INNENFOR.", "PELIGRO NO ABRIR. PELIGRO ALTA TENSION.",
        "PERIGO NÃO ABRA. VOLTAGENS PERIGOSAS NO INTERIOR", "FARA ÖPPNA EJ. FARLIG SPÄNNING INUTI.", "", "VAROITUS VAARALLINEN JÄNNITE. ÄLÄ AVAA.")  # fmt: skip


def danger():
    ink = (92, 62, 18)
    im, d = sheet(98, 43, 11, (240, 190, 26))
    for i, s in enumerate(WARN):
        y = 12 + i * 38
        d.ellipse((268, y + 12, 278, y + 22), fill=ink)
        if s:
            t = tight(s, 27, ink, "Helvetica", 690)
            im.paste(t, (292, y), t)
        else:  # the Japanese line cannot be read in the photo
            r = random.Random(4)
            for k in range(17):
                x = 292 + k * 26
                for _ in range(4):
                    d.line(
                        (x + r.randint(0, 18), y + r.randint(2, 24), x + r.randint(0, 18), y + r.randint(2, 24)),
                        fill=ink,
                        width=2,
                    )
    d.polygon([(62, 296), (206, 296), (134, 176)], outline=ink, width=12)
    d.rectangle((129, 214, 139, 262), fill=ink)
    d.ellipse((128, 268, 140, 280), fill=ink)
    return im


def plain(w, h, k, bg, rows, px, ink=(40, 42, 48), x=0.08, y=0.12, spec="Helvetica"):
    im, _ = sheet(w, h, k, bg)
    lines(im, im.width * x, im.height * y, rows, px, ink, im.width * (1 - 2 * x), spec=spec)
    return im


def cone():
    """Loudspeaker from the front: grey rim, brown paper cone, dust cap."""
    im = art.Image.new("RGB", (360, 360), (84, 80, 70))
    d = art.ImageDraw.Draw(im)
    for i in range(60):
        r = 164 - i * 2
        g = i / 60
        d.ellipse((180 - r, 180 - r, 180 + r, 180 + r), fill=mix((96, 88, 66), (44, 40, 32), g))
    d.ellipse((130, 130, 230, 230), fill=(70, 62, 46), outline=(40, 36, 28), width=3)
    return im


def drive_board(w, h, seed, mask, rows):
    """Circuit side of a drive: only its rear edge is in the photos, the rest is a plain stand-in."""
    b = Board(w, h, mask, lambda x, y: (x * 5, y * 5), seed, mix(mask, (200, 220, 160), 0.5), k=5)
    b.fabric(26, 1.27, 0.2)
    for x, y, a, c in rows:
        b.rect(x, y, a, c, fill=CHIP, outline=PAD, width=3)
    return b.im


def ribbon(n):
    """Flat cable of `n` wires across the picture, the first one red."""
    im = art.Image.new("RGB", (n * 8, 24), (150, 154, 162))
    d = art.ImageDraw.Draw(im)
    for i in range(n):
        x = i * 8
        a, b = ((190, 192, 198), (158, 161, 169)) if i else ((178, 62, 56), (140, 46, 44))
        d.rectangle((x, 0, x + 7, 24), fill=mix(a, b, 0.35))
        d.rectangle((x + 2, 0, x + 4, 24), fill=a)
        d.rectangle((x + 7, 0, x + 7, 24), fill=b)
    return im


def artwork(a):
    zinc(f"{a}/rs_sheet.png")
    pics = []
    for table in (lay.CHIPS, lay.PCI_CHIPS, lay.ISA_CHIPS):
        for ref, q in table.items():
            if ref == "U22":
                im = lid(
                    40,
                    (34, 62, 142),
                    (176, 168, 74),
                    [
                        (0.29, 0.13, 0.042, "8190655"),
                        (0.3, 0.19, 0.04, "IBM"),
                        (0.72, 0.13, 0.042, "ESD"),
                        (0.72, 0.19, 0.04, "9314"),
                        (0.66, 0.83, 0.04, "PQ"),
                    ],
                )
                im = turned(im, 180)
            elif ref == "RAMDAC":
                im = lid(
                    28,
                    (22, 104, 168),
                    (190, 118, 74),
                    [
                        (0.33, 0.14, 0.055, "8190429"),
                        (0.73, 0.14, 0.05, "9314"),
                        (0.17, 0.27, 0.06, "IBM"),
                        (0.62, 0.24, 0.045, "37RGB525L-17CC"),
                    ],
                    tilt=45,
                )
                im = turned(im, 90)
            elif ref in lay.STICKERS:
                im = sticker(q, *lay.STICKERS[ref])
            else:
                im = top(q[0][2], q[0][3], q[4], q[5], q[1])
            pics.append((ref, im))
    pics += [
        ("dimm", dimm()),
        ("dimmold", dimm(True)),
        ("flash", turned(plain(9.4, 11.6, 14, (228, 228, 224), ["4336 W2", "© IBM 1994", "REV.BB", "8184978"], 28, (60, 62, 72), spec="Courier New:bold"), 90)),
        ("vram", top(26.5, 11.4, ["IBM025170LG5B-70", "63G9502  93 14", "N34013KK  PQ"], 180, "sov")),
        ("bi", top(11, 5.4, ["BI  9402", "BA100", "UK MADE"], 0, "sov")),
        ("dram", top(16.6, 7.6, ["IBM 02G2871", "70  Q", "441STBR40"], 0, "sov")),
        ("buffer", top(15.4, 6.4, ["74FCT", "162244ATPV", "9425P"], 0, "sov")),
        ("fru", plain(31, 7.4, 12, (226, 226, 220), ["IBM FRU 8185003"], 40, y=0.24)),
        ("fcc", plain(21, 6, 12, (232, 232, 230), ["FCC ID:", "FTUPCI91K525"], 26, x=0.12, spec="Times New Roman:bold")),
        ("rating", rating()), ("danger", danger()), ("cone", cone()), ("ribbon50", ribbon(50)), ("ribbon34", ribbon(34)), ("ribbon26", ribbon(26)),
        ("astron", plain(16, 12, 10, (32, 32, 34), ["", "Astron"], 38, (64, 64, 68), spec="Helvetica:italic")),
        ("slotpci", contacts(85, 8.2, 60, 1.27, (222, 214, 194), 3.0, (90, 84, 70), 9)),
        ("slotisa", contacts(138, 8.6, 49, 2.6, (30, 30, 32), 3.0, (150, 124, 74), 8)),
        ("cache", contacts(137.7, 9.7, 104, 1.27, (92, 74, 62), 5.0, (24, 20, 20), 10)),
        ("risersock", contacts(160, 9.6, 118, 1.27, (74, 60, 52), 5.0, (24, 20, 20), 9)),
        ("hddpcb", drive_board(101, 146, 5, (22, 74, 46), [(30, 40, 28, 28), (70, 60, 20, 20), (36, 90, 18, 10), (68, 100, 14, 14)])),
        ("lamp_lead", plain(13, 6, 12, (232, 232, 228), [], 26)),
    ]  # fmt: skip
    im, d = sheet(38.4, 13.2, 11, (230, 230, 226))
    t = bars(300, 74, 9, (40, 40, 44))
    im.paste(t, (56, 26), t)
    lines(im, 60, 112, ["EA=          SN="], 24, (60, 60, 70), spec="Courier New:bold")
    pics.append(("mac", turned(im, 90)))
    im, d = sheet(47, 11, 10, (222, 222, 216))
    t = bars(390, 46, 21, (40, 38, 40))
    im.paste(t, (40, 8), t)
    lines(im, 180, 62, ["11H6389"], 34, (70, 64, 62), spec="Courier New")
    pics.append(("board_bar", im))
    for u, v, s in lay.REGS:
        pics.append((s, top(8, 10, [s, "MC"], 0, "sov")))
    for i, (_, _, s) in enumerate(lay.CRYSTALS):
        pics.append((f"xtal{i}", plain(9.6, 2.8, 16, (194, 194, 190), [s], 34, (70, 70, 72), y=0.1)))
    pics.append(("xtal2", plain(9.6, 2.8, 16, (200, 192, 160), ["14.31818"], 34, (70, 60, 50), y=0.1)))
    uv, rects = pack(pics, f"{a}/rs_inside.png", (3072, 2560), {"s_" + n: tuple(int(c[i : i + 2], 16) for i in (1, 3, 5)) for n, c in closed_art.SWATCH.items()} | {"lamp": (159, 211, 67), "olive": (96, 86, 34), "teal": (28, 142, 122), "yellowbox": (214, 186, 116), "sage": (150, 153, 147), "paleorange": (222, 156, 58), "contactpad": (150, 120, 88),
                                                                "conn": (92, 74, 62), "flat": (168, 172, 180), "flatedge": (150, 60, 62), "cellsteel": (206, 204, 198), "jumper": (150, 62, 50)})  # fmt: skip
    return {"in_uv": uv, "in": rects, "boards": boards(a)}
