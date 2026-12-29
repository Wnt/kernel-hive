"""Printed matter for the inside of the rx2660: boards, chip tops, labels, plain colours, all in one opaque atlas, `rx_inside.png`.
The boards are drawn from rx2660_layout.py. Serial numbers, addresses, dates and bar codes with content are left out."""

import math
import random

from machines import dl380g9_inlabels as lab
from machines import rx2660_layout as lay
from machines.dc5800_labels import Image, bars, hplogo, put
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import canvas, slot
from machines.ibm5160_open_art import mix, pack

GREEN, DEEP, SILK = (16, 88, 58), (14, 70, 48), (206, 216, 208)
FB, FM = "Futura:bold", "Futura:medium"
COLOURS = lab.COLOURS | {
    "copper": (190, 104, 62), "coppers": (214, 132, 84), "copperd": (128, 62, 36), "shroud": (150, 146, 138), "zinc": (176, 180, 180), "zincd": (128, 132, 132), "guide": (92, 122, 178), "guided": (66, 92, 146),
    "pcix": (232, 230, 220), "yframe": (222, 184, 48), "plastic": (34, 35, 37), "podsink": (112, 112, 106), "podblue": (44, 70, 120), "redhead": (182, 60, 36), "ribs": (188, 190, 188), "wgreen": (30, 110, 92),
}  # fmt: skip
C = COLOURS


def through():
    out = [(x + q, y - 62 + 2 * i, 0.42) for x, y in lay.DIMMS for q in (-1.9, 1.9) for i in range(63)]
    x, y0, y1 = lay.RISER_SLOT
    out += [(x + q, y0 + 3 + 2 * i, 0.42) for q in (-2.6, 2.6) for i in range(int((y1 - y0 - 6) / 2))]
    for x, y0, y1 in lay.CARD_SLOTS:
        out += [(x + q, y0 + 3 + 2 * i, 0.42) for q in (-2.4, 2.4) for i in range(int((y1 - y0 - 6) / 2))]
    x, y, w = lay.POWER
    out += [(x - w / 2 + 3 + 2.54 * i, y + q, 0.5) for q in (-2.5, 2.5) for i in range(36)]
    x, y0, y1 = lay.IDC
    return out + [(x + q, y0 + 4 + 2.54 * i, 0.5) for q in (-1.3, 1.3) for i in range(20)]


BUNDLES = (((-36, 25), (-13, 160), 40), ((46, 25), (-10, 160), 40), ((-66, 160), (-109, 72), 46), ((-40, 172), (-20, 172), 24), ((-13, 185), (-1, 230), 26), ((47, 165), (88, 150), 20), ((47, 195), (88, 230), 20),
           ((-75, 235), (-74, 245), 20), ((-60, 259), (30, 270), 24), ((-147, 240), (-178, 205), 28), ((-133, 253), (-88, 259), 24), ((-131, 70), (-165, -20), 40), ((60, 60), (90, 40), 40))  # fmt: skip


def board(back=False):
    k = 2.2 if back else 4.6
    s = Sheet(lay.BOX, k, DEEP if back else GREEN)
    rng, area = random.Random("rxboard" + str(back)), (-208, -151, 98, 326)
    s.tracks(area, 800, (44, 124, 92) if back else (42, 132, 94), rng, BUNDLES)
    s.vias(area, 1300, rng)
    if not back:
        for x, y in ((-36, -95), (46, -95)):  # bare contact fields of the two processors
            s.rect(x, y, 56, 60, None, SILK, 2)
            for i in range(26):
                for j in range(24):
                    s.ring(x + (i - 12.5) * 1.9, y + (j - 11.5) * 1.9, 0.5, (150, 162, 140))
        s.parts(lay.small(), rng, 0.2, GREEN)
        for x, y, a, b, *_ in (*lay.CHIPS, *lay.WHITE):
            s.rect(x, y, a + 2.4, b + 2.4, None, SILK, 2)
        for x, y in lay.CANS:
            s.ring(x, y, 5.6, DEEP, SILK, 2)
        for x, y in lay.DIMMS:
            s.rect(x, y, 8.4, 138, None, mix(GREEN, SILK, 0.6))
        for x, y, w, h in ((-150, 58, 44, 7), (70, 78, 7, 34)):  # white labels, left blank
            s.rect(x, y, w, h, (232, 234, 230))
        for i in range(12):  # empty header beside the cage
            for q in (-2.4, 2.4):
                s.rect(92 + q, -56 + 2.2 * i, 2.6, 1.2, (200, 204, 198))
        for x, y, t, mm, turn in lay.WORDS:
            s.text(x, y, t, mm, SILK, FM, turn)
        hplogo(s.im, *s.p(-80, -62), 8 * k, SILK, GREEN)
    for x, y in lay.HOLES:
        s.ring(x, y, 5.6, (196, 200, 194), SILK, 2)
        s.ring(x, y, 2.4, (24, 28, 26))
    for x, y in lay.KEYS:
        s.ring(x, y - 2, 4.6, (196, 200, 194), SILK, 2)
        s.rect(x, y + 3, 5.4, 9, (196, 200, 194))
        s.ring(x, y - 2, 3.4, (20, 22, 22))
        s.rect(x, y + 3, 3.0, 8, (20, 22, 22))
    for x, y, r in through():
        s.ring(x, y, r + 0.25, (186, 192, 184))
    return s.im.transpose(Image.FLIP_LEFT_RIGHT) if back else s.im


def plain(box, n, seed, k=4.0, green=GREEN, small=(), back=False):
    s, rng = Sheet(box, k, green), random.Random(seed)
    area = (box[0] + 2, box[1] + 2, box[2] - 2, box[3] - 2)
    s.tracks(area, n, (44, 124, 92), rng)
    s.vias(area, n * 2, rng)
    s.parts(small, rng, 0.15 if not back else 0, green)
    return s


def flip(s):
    return s.im.transpose(Image.FLIP_LEFT_RIGHT)


def fan_board(box, fans, name):
    """Board under the fans: pale fields as on the photo, one socket mark for each fan."""
    x0, y0, x1, y1 = box
    s = plain(box, 200, name, 4.0, (26, 112, 66))
    for x, y in fans:
        s.rect(x, y, 56, 40, (120, 164, 134))
        s.rect(x + 20, y + 12, 10, 8, None, SILK, 2)
    for x in (x0 + 6, x1 - 6):
        for y in (y0 + 6, y1 - 6):
            s.ring(x, y, 4, (200, 204, 198), SILK, 1)
            s.ring(x, y, 1.8, (24, 28, 26))
    s.rect((x0 + x1) / 2 + 20, y0 + 7, 26, 6, (232, 234, 230))
    return s


def backplane():
    s = plain(lay.BP, 240, "rxbp", 6.0, (22, 100, 66))
    for i, x in enumerate(lay.BP_X):
        s.rect(x, 40, 9, 46, None, mix(GREEN, SILK, 0.6))
        s.text(x + 4, 68, f"J{i + 1}", 1.8)
        for j in range(6):
            s.rect(x - 5 + 2 * j, 9, 1.0, 5, (212, 176, 84))
    for x, z in ((71, 75), (138, 75), (203, 75), (71, 10), (138, 14), (203, 10)):
        s.ring(x, z, 3.4, (206, 146, 100), SILK, 1)
        s.ring(x, z, 1.5, (24, 26, 24))
    s.rect(104, 74, 34, 5, (232, 234, 230))
    s.text(104, 74, "AB419-69003", 2.2, (50, 52, 52), FM)
    s.rect(160, 75, 12, 6, (232, 234, 230))
    return s


def riser_parts():
    taken = [(lay.RISER_Y[0] - 4, z - 6, lay.RISER_Y[1] + 4, z + 6) for z in lay.RISER_SLOTS]
    taken += [(y - 11, z - 11, y + 11, z + 11) for y, z in lay.YELLOW]
    return lay.small(((-12, 28, 300, 78, 0.7),), lay.RISER, taken, "rxriser", 9)


def riser():
    y0, z0, y1, z1 = lay.RISER_BOX
    s = plain(lay.RISER_BOX, 260, "rxr", 5.0, (18, 74, 62), riser_parts())
    y = -3.0
    while y < 121:
        if not 57 < y < 62:
            s.rect(y, z0 + 3, 1.0, 5.4, (214, 176, 84))
        y += 1.6
    for z in lay.RISER_SLOTS:
        s.rect(sum(lay.RISER_Y) / 2, z, 132, 9, None, SILK, 2)
    hplogo(s.im, *s.p(24, 72), 34, SILK, (18, 74, 62))
    s.rect(18, 52, 26, 22, (232, 234, 230))
    s.text(18, 58, "AB419-60002", 2.4, (50, 52, 52), FM)
    for q in (4, 298):
        s.ring(q, 74, 3.6, (200, 204, 198), SILK, 1)
    return s


def dimm(face, k=7):
    """DDR2 module, 133.35 x 30 mm, with its two labels."""
    im, d = canvas(133.35, 30, k, (30, 96, 52))
    rng = random.Random("ddr2" + str(face))
    for _ in range(300):
        x, y = rng.uniform(2, 128) * k, rng.uniform(3, 26) * k
        d.line((x, y, x + rng.uniform(-6, 6) * k, y), fill=(46, 120, 70), width=1)
    for i in range(120):
        x = 4 + 1.0 * i + (4 if i > 63 else 0)
        d.rectangle((x * k, 26.6 * k, (x + 0.7) * k, 29.8 * k), fill=(204, 142, 78))
    for i in range(44):
        x = 4 + i * 2.8
        d.rectangle((x * k, 23.6 * k, (x + 1.1) * k, 24.4 * k), fill=(166, 136, 100))
    if face:
        d.rectangle((4 * k, 3 * k, 44 * k, 14 * k), fill=(236, 236, 232))
        put(im, 24 * k, 6 * k, "PC2-4200 REG ECC", 3.0 * k, (50, 50, 54), FM)
        bars(d, 8 * k, 8.6 * k, 32 * k, 4 * k, "ddr2")
        d.rectangle((70 * k, 3 * k, 104 * k, 14 * k), fill=(178, 180, 196))
        hplogo(im, 87 * k, 6 * k, 4.6 * k, (40, 42, 60), (178, 180, 196))
        bars(d, 74 * k, 9.4 * k, 26 * k, 3.4 * k, "hp")
    return im


def chips():
    def one(w, h, rows, bg=None):
        return lab.chip(w, h, rows, 8, bg)

    out = {n: one(16, 16, ()) for n in ("qfp", "bga")} | {
        "blank": one(9, 9, ()),
        "tsop": one(12, 20, ()),
        "mag": one(16, 14, ((0.5, 0.4, "PULSE", 2.4, FM),)),
    }
    out["nic"] = one(27, 27, ((0.5, 0.45, "intel", 4.6, FM),))
    im, d = canvas(27, 27, 8, C["chip"])  # graphics chip with the red field of its maker
    d.rectangle((5 * 8, 4 * 8, 14 * 8, 13 * 8), fill=(206, 210, 212))
    put(im, 9.5 * 8, 8.5 * 8, "ATI", 26, (150, 30, 30), FB, 90)
    out["ati"] = im
    im, d = canvas(13, 13, 8, C["chip"])
    d.rectangle((2.4 * 8, 2.4 * 8, 10.6 * 8, 10.6 * 8), fill=(236, 236, 232))
    out["white1"] = im
    im, d = canvas(31, 31, 8, (28, 88, 60))
    d.ellipse((5 * 8, 5 * 8, 26 * 8, 26 * 8), fill=(196, 184, 160))
    out["sas"] = im
    im, d = canvas(26, 26, 8, (170, 118, 126))
    d.rectangle((7 * 8, 7 * 8, 19 * 8, 19 * 8), fill=(120, 74, 74))
    d.rectangle((10 * 8, 10 * 8, 16 * 8, 16 * 8), fill=(206, 208, 210))
    for i in range(10):
        d.rectangle(((2.6 + 2.1 * i) * 8, 3.4 * 8, (3.8 + 2.1 * i) * 8, 4.6 * 8), fill=(214, 190, 150))
        d.rectangle(((2.6 + 2.1 * i) * 8, 21.4 * 8, (3.8 + 2.1 * i) * 8, 22.6 * 8), fill=(214, 190, 150))
    out["pink"] = im
    return out


def words(t, w=66, h=9, k=8):
    """Letters pressed into the steel of the processor cage."""
    im, d = canvas(w, h, k, (143, 145, 143))
    put(im, w / 2 * k + 3, h / 2 * k + 3, t, 6.4 * k, (172, 175, 173), FM)
    put(im, w / 2 * k, h / 2 * k, t, 6.4 * k, (92, 95, 94), FM)
    return im


def tag(w, h, rows, k=8, code=None):
    im, d = canvas(w, h, k, (236, 236, 232))
    for x, y, t, mm in rows:
        put(im, x * k, y * k, t, mm * k, (44, 46, 50), FM)
    if code:
        bars(d, *(q * k for q in code), "rx2660")
    return im


def disk_label(k=7):
    im, d = canvas(98, 68, k, (196, 198, 198))
    d.rounded_rectangle((5 * k, 5 * k, 92 * k, 60 * k), 3 * k, fill=(238, 238, 236))
    hplogo(im, 16 * k, 14 * k, 9 * k, (24, 24, 28), (238, 238, 236))
    for x, y, t, mm in (
        (54, 12, "72 GB  10K  SAS", 5.4),
        (48, 24, "2.5 INCH SERIAL ATTACHED SCSI", 3.0),
        (48, 30, "DC +5V  +12V", 3.0),
        (48, 50, "HEWLETT-PACKARD", 3.0),
    ):
        put(im, x * k, y * k, t, mm * k, (44, 46, 50), FM)
    bars(d, 14 * k, 36 * k, 66 * k, 7 * k, "disk72")
    for x, y in ((3, 3), (95, 3), (3, 65), (95, 65), (95, 34)):
        d.ellipse(((x - 1.6) * k, (y - 1.6) * k, (x + 1.6) * k, (y + 1.6) * k), fill=(120, 122, 124))
    return im


def psu_label(k=6):
    im, d = canvas(120, 56, k, C["psu"])
    d.rectangle((2 * k, 4 * k, 84 * k, 50 * k), fill=(232, 233, 230))
    d.rectangle((88 * k, 20 * k, 114 * k, 36 * k), fill=(228, 204, 60))
    hplogo(im, 10 * k, 11 * k, 9 * k, (30, 30, 34), (232, 233, 230))
    for y, t, mm in (
        (10, "AD254A  POWER SUPPLY", 4.4),
        (18, "INPUT 100-127 V 10 A   200-240 V 7 A   50/60 Hz", 2.6),
        (24, "OUTPUT +12 V", 2.6),
        (44, "HEWLETT-PACKARD COMPANY", 2.6),
    ):
        put(im, 46 * k, y * k, t, mm * k, (44, 46, 50), FM)
    bars(d, 14 * k, 29 * k, 58 * k, 7 * k, "ad254a")
    put(im, 101 * k, 28 * k, "!", 11 * k, (30, 30, 34), FB)
    return im


def io_label(k=7):
    """Label on the I/O assembly. The cover label says that it exists; its text here repeats that label's own table."""
    im, d = canvas(88, 50, k, (238, 238, 234))
    d.rectangle((0, 0, 88 * k, 9 * k), fill=(52, 84, 166))
    put(im, 44 * k, 4.5 * k, "I/O Assembly", 6 * k, (240, 240, 240), FB)
    for i, t in enumerate(("PCI-X 64/266", "PCI-X 64/133", "PCI-X 64/266")):
        y = 16 + 12 * i
        put(im, 12 * k, y * k, str(i + 1), 8 * k, (30, 32, 40), FB)
        put(im, 50 * k, y * k, t, 6 * k, (30, 32, 40), FM)
        d.line((4 * k, (y + 6) * k, 84 * k, (y + 6) * k), fill=(120, 124, 134), width=2)
    return im


def dvd_label(k=6):
    im, d = canvas(120, 110, k, (150, 146, 138))
    d.rectangle((6 * k, 6 * k, 34 * k, 26 * k), fill=(224, 184, 50))
    d.rectangle((40 * k, 10 * k, 106 * k, 64 * k), fill=(236, 236, 232))
    for y, t, mm in ((18, "DVD-ROM DRIVE", 5), (26, "DC +5V 1.5A", 3), (58, "CLASS 1 LASER PRODUCT", 3)):
        put(im, 73 * k, y * k, t, mm * k, (44, 46, 50), FM)
    bars(d, 48 * k, 34 * k, 50 * k, 8 * k, "dvd")
    return im


def grille(k=8):
    im, d = canvas(84, 48, k, (150, 153, 156))
    for i in range(19):
        for j in range(10):
            x, y = 3 + 4.4 * i, 3 + 4.6 * j + (2.3 if i % 2 else 0)
            if y < 46:
                d.ellipse(((x - 1.7) * k, (y - 1.7) * k, (x + 1.7) * k, (y + 1.7) * k), fill=(22, 22, 24))
    return im


def artwork(a):
    small = lay.small
    pics = {
        "board": board(), "board_b": board(True), "fb1": fan_board(lay.FAN_BOARD, lay.FANS, "f1").im, "fb1_b": flip(plain(lay.FAN_BOARD, 160, "f1b", 2.4)),
        "fb2": fan_board(lay.FAN_BOARD2, lay.FANS2, "f2").im, "fb2_b": flip(plain(lay.FAN_BOARD2, 100, "f2b", 2.4)), "bp": backplane().im,
        "bp_b": flip(plain(lay.BP, 200, "bpb", 3.0, GREEN, small(((68, 8, 206, 78, 0.7),), [(65, 4), (209, 4), (209, 81), (65, 81)], [], "rxbpb", 14))),
        "riser": riser().im, "riser_b": flip(plain(lay.RISER_BOX, 200, "rxrb", 3.0, (18, 74, 62))), "pb": plain(lay.PB, 160, "pb", 4.0).im, "pb_b": flip(plain(lay.PB, 120, "pbb", 3.0)),
        "dimm1": dimm(True), "dimm0": dimm(False), "p1": words("PROCESSOR 1"), "p0": words("PROCESSOR 0"), "disk72": disk_label(), "diskpcb": lab.sas_board(), "psul": psu_label(), "io": io_label(), "dvdl": dvd_label(),
        "grille": grille(), "cagetag": tag(46, 13, ((23, 3.4, "AB419-2100A", 3), (23, 6.8, "PRODUCT OF CHINA", 2.4)), 8, (6, 8.6, 34, 3)), "cputag": tag(46, 22, ((23, 5, "AH237-2100A", 4),), 7, (5, 9, 36, 8)),
        "cabtag": tag(40, 12, ((20, 4, "REPLACE WITH SPARES", 2.6), (20, 8.4, "P/N AB419-67013", 2.8))), "vrm": tag(26, 9, ((13, 4.5, "CE", 3.4),)),
        "s:dimm": slot(135, 6, C["black"], 1.0, 70), "s:pcix": slot(128, 7.6, C["pcix"], 1.27, 96), "s:riser": slot(128, 8, C["black"], 1.6, 64), "s:card": slot(88, 7.6, C["black"], 1.0, 20), "s:sas": slot(56, 10, C["black"], 1.6, 28),
    } | chips()  # fmt: skip
    pics |= {"c:" + n: Image.new("RGB", (14, 14), c) for n, c in C.items()}
    w = 3072
    at, used = pack(pics, w, 6000)
    h = math.ceil(used / 8) * 8
    im = Image.new("RGB", (w, h), (30, 31, 33))
    rects, patch = {}, {}
    for n, (x, y) in at.items():
        p = pics[n]
        im.paste(p, (x, y))
        r = [x / w, 1 - (y + p.height) / h, (x + p.width) / w, 1 - y / h]
        if n.startswith("c:"):
            patch[n[2:]] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
        else:
            rects[n] = [r, p.width / p.height]
    im = im.resize((2560, round(h * 2560 / w)), Image.LANCZOS)
    im.save(f"{a}/rx_inside.png")
    print("[hq] rx_inside", w, h)
    return {"rects": rects, "patch": patch}
