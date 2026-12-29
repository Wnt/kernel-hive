"""Printed matter for the inside of the HP 9000 Model 370, one opaque atlas `hp370_inside.png`: the four boards drawn from hp370_inlayout.py,
the motherboard, the upper memory board, the bus board and the label of the power supply. The tops of the chips are drawn at their places on
the board's own picture and the chips fetch them from there. Serial numbers, bar codes, addresses and dates are left out.
"""

import random

import art
import inside_art
from machines import hp370_inlayout as lay
from machines.dc5800_labels import hplogo
from machines.dl380g9_inart import Sheet
from machines.dl380g9_inlabels import P, PB

GREEN, TRACK, SILK, YELLOW = (22, 66, 52), (132, 138, 62), (208, 214, 204), (214, 204, 72)
OCHRE, OCHREL = (160, 124, 28), (204, 172, 72)
PAD, CHIP, PRINT = (186, 190, 182), (45, 45, 48), (196, 197, 196)
COLOURS = {
    "chipd": (45, 45, 48), "legd": (150, 152, 148), "teal": (24, 146, 112), "amber": (206, 142, 36), "glassred": (176, 92, 58), "rblue": (112, 138, 156), "beige": (190, 172, 138), "rred": (150, 62, 50), "rgreen": (120, 158, 126),
    "ivory": (206, 204, 192), "amp": (38, 37, 38), "shell": (196, 196, 194), "edge": (92, 128, 60), "ochre": OCHRE, "foil": (178, 178, 166), "olive": (142, 136, 40), "lime": (128, 172, 52), "ink": (32, 34, 40), "swred": (186, 40, 40), "swgrey": (112, 116, 120),
    "swhite": (216, 216, 210), "swtip": (228, 226, 220), "packy": (212, 156, 42), "brownc": (62, 50, 46), "violet": (84, 70, 86), "lid": (222, 208, 122), "bluecan": (142, 184, 214), "carrier": (28, 116, 92), "nut": (206, 188, 116), "coin": (214, 216, 216),
    "levergrey": (176, 178, 178), "levergreen": (24, 146, 74), "leverbrown": (120, 92, 80), "psusheet": (166, 163, 150), "sheet": (164, 169, 170), "sheetd": (128, 132, 134), "fan": (34, 35, 38), "fanhub": (42, 43, 46), "fanrim": (112, 114, 114), "psupcb": (166, 128, 44), "ring": (206, 200, 172),
    "xfmr": (54, 52, 56), "canblue": (34, 74, 158), "cangold": (170, 144, 44), "film": (104, 152, 112), "switchblue": (30, 82, 170), "rod": (24, 24, 26), "keyend": (222, 218, 196), "pcb2": (24, 98, 60), "copper": (170, 92, 46), "white2": (226, 226, 218), "dimple": (74, 60, 50),
}  # fmt: skip
K = 5.0


def upright(b):
    return 180 if b.upside else 0


def chip(s, x, y, w, h, words, turn, kind="chip"):
    """Top of a chip, drawn where it stands."""
    ground = {"chip": CHIP, "pack": COLOURS["packy"], "blank": CHIP}[kind]
    s.rect(x, y, w, h, ground)
    if kind == "blank":
        s.rect(x, y, w * 0.78, h * 0.62, (232, 232, 228))
        return
    side = -1 if turn else 1
    if kind == "pack":
        s.ring(x - side * (w / 2 - 1.6), y - side * 1.6, 0.5, (150, 100, 30))
        return
    s.ring(x - side * (w / 2 - 0.9), y, 0.75, (30, 30, 32))
    n = len(words)
    for i, t in enumerate(words):
        big = min(1.75 if n == 1 else 1.55, 1.75 * (w - 3.4) / max(1, len(t)) / 0.98)
        s.text(x + side * 0.6, y + side * ((n - 1) / 2 - i) * 2.2, t, big, PRINT, P, turn)


def pins(s, x, y, w, n, half, ink=PAD):
    for i in range(n):
        for t in (-1, 1):
            s.ring(x + (i - (n - 1) / 2) * w, y + t * half, 0.62, ink)


def lanes(s, b, rng, n, light, bg):
    """Bundles of tracks along the board, as in the photos; their courses are invented."""
    x0, y0, x1, y1 = b
    for _ in range(n):
        x, y, m = rng.uniform(x0, x1 - 30), rng.uniform(y0, y1), rng.choice((1, 1, 2, 2, 3, 4))
        ln, jog = rng.uniform(16, 90), rng.choice((0, 0, 2.54, -2.54, 6))
        ink = tuple(round(a + (c - a) * rng.uniform(0.5, 1)) for a, c in zip(bg, light, strict=True))
        for i in range(m):
            o = i * 0.9
            q = [
                (x, y + o),
                (min(x + ln / 2, x1), y + o),
                (min(x + ln / 2 + abs(jog), x1), y + o + jog),
                (min(x + ln, x1), y + o + jog),
            ]
            s.line(q, ink)
        s.ring(x, y, 0.5, light)
        s.ring(min(x + ln, x1), y + jog, 0.5, light)


def ground(b, bg=GREEN, k=K):
    s = Sheet(b.box(), k, bg)
    return s


def board(b):
    s = ground(b)
    rng, box, turn = random.Random(b.name), b.box(), upright(b)
    area = (box[0] + 6, box[1] + 5, box[2] - 6, box[3] - 5)
    lanes(s, area, rng, 420, TRACK if b.name != "video" else (60, 104, 72), GREEN)
    s.vias(area, 420, rng, (166, 170, 96) if b.name != "video" else (120, 148, 124))
    frames = b.name in ("ram", "interface", "video")
    for _, x, y, w, _ in b.table():
        n = max(7, round(w / 2.54))
        if frames:
            s.rect(x, y, w + 1.6, 11.0, None, SILK, 1)
        s.rect(x, y, w, 7.4, GREEN)
        pins(s, x, y, 2.54, n, 4.1)
    for x, y in b.gaps():
        if frames:
            s.rect(x, y, 3.0, 10.4, None, SILK, 1)
        s.line([(x, y - 4.2), (x, y + 4.2)], PAD, 3)
        for t in (-1, 1):
            s.ring(x, y + 4.2 * t, 0.9, PAD)
    for x, y, up, _ in lay.small(b.name):
        x, y = b.put(x, y)
        d = (0, 6.2) if up else (6.2, 0)
        s.line([(x - d[0], y - d[1]), (x + d[0], y + d[1])], PAD, 3)
        for t in (-1, 1):
            s.ring(x + d[0] * t, y + d[1] * t, 0.8, PAD)
    for row in lay.LARGE[b.name]:
        x, y, w, h = b.field(*row[:4])
        s.rect(x, y, w + 1.4, h + 4.2, None, SILK, 1)
        pins(s, x, y, 2.54, round(w / 2.54), h / 2 + 0.9)
    for x0, y0, x1, y1, _, print_ in lay.PLUGS[b.name]:
        x, y, w, h = b.field(x0, y0, x1, y1)
        inward = 1 if x < (box[0] + box[2]) / 2 else -1
        for i in range(int((h - 8) / 2.54)):
            for j in range(3):
                s.ring(x + inward * (w / 2 + 3.4 + 2.54 * j), y - h / 2 + 5.2 + 2.54 * i, 0.62, PAD)
    for px, py in lay.POSTS[b.name]:
        x, y = b.put(px, py)
        s.ring(x, y, 3.7, (206, 188, 116))
    marks(s, b, turn)
    # the chips last: their tops are cut out of this picture
    for kind, x, y, w, words in b.table():
        chip(s, x, y, w, 6.4, words, turn, kind)
    for x0, y0, x1, y1, kind, _, words in lay.LARGE[b.name]:
        big(s, *b.field(x0, y0, x1, y1), kind, [q for q in words.split("/") if q], turn)
    special(s, b, turn)
    return s.im


def big(s, x, y, w, h, kind, words, turn):
    c = {
        "chip": CHIP,
        "brown": COLOURS["brownc"],
        "ceramic": COLOURS["violet"],
        "tin": (196, 196, 184),
        "blue": COLOURS["bluecan"],
        "pot": (36, 36, 38),
    }[kind]
    s.rect(x, y, w, h, c)
    ink = (60, 62, 62) if kind in ("tin", "blue") else PRINT
    if kind == "brown":
        s.rect(x, y, w * 0.5, h * 0.92, (226, 196, 40))
        s.rect(x, y, w * 0.56, h * 0.56, (234, 234, 228))
    if kind == "ceramic":
        s.rect(x, y, h * 0.86, h * 0.86, COLOURS["lid"])
        for t in (-1, 1):
            s.rect(x + t * (w / 2 - 2), y, 3.4, h * 0.74, (150, 146, 140))
        x += 17 if turn else -17
    if kind == "chip":
        for t in (-1, 1):
            s.ring(x + t * w * 0.38, y, 1.4, (66, 66, 70))
    side = -1 if turn else 1
    for i, t in enumerate(words):
        mm = min(2.6, 1.7 * w * (0.4 if kind == "ceramic" else 0.62) / max(4, len(t)))
        s.text(x, y + side * ((len(words) - 1) / 2 - i) * 3.4, t, mm, ink, P if kind != "pot" else PB, turn)


def special(s, b, turn):
    """Square chips and what else shows its print from above."""
    if b.name == "cpu":
        for box, words in ((lay.MPU, ("XC68030RC33B", "")), (lay.FPU, ("XC68882RC33A", ""))):
            x, y, w, h = b.field(*box)
            s.rect(x, y, w, h, COLOURS["violet"])
            s.rect(x, y + 0.6, w * 0.57, h * 0.6, COLOURS["lid"])
            s.text(x - 0.6, y + 0.4, words[0], w * 0.052, (86, 78, 44), P, 90)
            s.ring(x - 4.2, y + 0.4, 1.6, None, (86, 78, 44), 2)
            s.text(x - 4.2, y + 0.4, "M", 2.0, (86, 78, 44), PB, 90)
            s.text(x, y - h * 0.41, "U.S.A.", 1.7, (222, 222, 216), P)
            s.line([(x - w * 0.42, y - h * 0.43), (x - w * 0.29, y - h * 0.3)], COLOURS["lid"], 4)
    if b.name == "interface":
        x, y, w, h = b.field(*lay.GATE)
        s.rect(x, y, w, h, COLOURS["carrier"])
        for i in range(14):
            for j in range(14):
                if max(abs(i - 6.5), abs(j - 6.5)) > 4.6:
                    s.ring(x + (i - 6.5) * w / 14, y + (j - 6.5) * h / 14, 0.75, (214, 216, 208))
        s.rect(x, y + 1.6, w * 0.68, h * 0.68, (236, 232, 206))
        s.rect(x, y + 1.6, w * 0.46, h * 0.46, (226, 214, 130))
        s.rect(x - 1, y - h * 0.4, w * 0.5, 5.4, (236, 236, 232))
        s.text(x - 1, y - h * 0.4, "1TD4-0401", 2.2, (90, 92, 92), P, 180)
        x, y, w, h = b.field(310, 1220, 610, 1300)
        s.rect(x, y, w - 1, h, (238, 238, 206))
        s.text(x, y - 3.6, "WARNING", 2.5, (40, 40, 40), PB, 180)
        for i in range(3):
            s.rect(x, y - 0.4 + 2.0 * i, w * 0.86, 0.5, (120, 120, 110))
    if b.name == "video":
        for box, name, big_ in ((lay.BIG, "1SH8-0088", True), *((q, "1SH6-0086", False) for q in lay.QUADS)):
            x, y, w, h = b.field(*box)
            s.rect(x, y, w, h, (74, 66, 60))
            for i in range(21):
                for t in (-1, 1):
                    s.rect(x + (i - 10) * w * 0.036, y + t * h * 0.455, 0.55, 2.0, (176, 170, 150))
                    s.rect(x + t * w * 0.455, y + (i - 10) * h * 0.036, 2.0, 0.55, (176, 170, 150))
            s.rect(x, y, w * 0.8, h * 0.8, (54, 54, 58))
            t = 180 if big_ else 90
            if big_:
                for i, q in enumerate((name, "KOREA")):
                    s.text(x, y - 1.8 + 5.0 * i, q, 2.5, PRINT, P, t)
                at = (x, y - 7.5)
            else:
                for i, q in enumerate((name, "D", "KOREA")):
                    s.text(x + 1.0 + 3.6 * i, y - 1.5, q, 2.3, PRINT, P, t)
                at = (x - 4.6, y + 4.4)
            hplogo(s.im, *s.p(*at), 3.6 * s.k, PRINT, (54, 54, 58))
        x, y, w, h = b.field(*lay.DAC)
        s.rect(x, y, w, h, COLOURS["violet"])
        s.rect(x - 8, y + 9, 2, 4, COLOURS["lid"])


def marks(s, b, turn):
    """Print of the board itself."""
    q = b.put
    rows = {
        "cpu": (("88809L", 262, 1298, 3.0, YELLOW), ("98579-66515", 268, 1316, 2.0, YELLOW), ("REV A", 245, 1331, 2.0, YELLOW), ("ODD", 928, 1308, 2.0, SILK), ("EVEN", 1194, 1308, 2.0, SILK), ("MODEL", 1500, 1328, 2.2, SILK), ("PIN 1", 1240, 360, 1.8, SILK),
                ("Y4", 1738, 220, 2.0, SILK), ("JP1", 172, 772, 2.0, SILK)),
        "ram": (("98258-66520", 248, 130, 2.3, YELLOW), ("88809L", 188, 172, 2.0, YELLOW), ("REV A", 182, 190, 2.0, YELLOW), ("EDC", 430, 143, 2.4, SILK), ("R4PAGE", 810, 714, 2.0, SILK), ("R6PAGE", 1290, 714, 2.0, SILK), ("J2", 826, 806, 2.0, SILK), ("J6", 1243, 1352, 2.0, SILK),
                ("U131", 1345, 1238, 2.0, SILK)),
        "interface": ((".73912L.", 552, 142, 2.4, YELLOW), ("REV B", 545, 158, 2.2, YELLOW), ("MODEL", 700, 152, 2.0, YELLOW), ("LAN", 1014, 138, 2.0, SILK), ("HPIB/RS232", 1296, 139, 2.0, SILK), ("OPTION CARD", 1466, 138, 2.0, SILK), ("SPARE", 990, 805, 2.2, SILK), ("BT", 735, 1140, 2.0, SILK),
                      ("PIN 1", 1165, 846, 1.8, SILK), ("J1", 1773, 340, 2.0, SILK), ("U51", 646, 746, 2.2, SILK)),
        "video": ((".05112L.", 1683, 1305, 2.4, SILK), ("REV C", 1670, 1260, 2.0, SILK), ("0 MSB", 503, 1317, 2.2, SILK), ("LSB", 604, 1319, 2.2, SILK), ("U155", 995, 284, 2.2, SILK), ("RP1", 1108, 1316, 2.0, SILK), ("U45", 1327, 1025, 2.0, SILK), ("CAP", 1516, 882, 1.8, SILK)),
    }[b.name]  # fmt: skip
    for t, x, y, mm, ink in rows:
        s.text(*q(x, y), t, mm, ink, P)
    at = {"cpu": (193, 1302), "ram": (122, 184), "interface": (474, 150), "video": (1697, 1262)}[b.name]
    hplogo(s.im, *s.p(*q(*at)), 4.6 * s.k, YELLOW if b.name != "video" else SILK, GREEN)
    if b.name == "cpu":
        x, y, w, h = b.field(1568, 612, 1628, 920)
        s.rect(x, y, w, h, (236, 236, 232))
        s.rect(*b.field(1645, 1290, 1752, 1342), (232, 232, 226))
        for r in range(2):
            for i in range(14):
                s.ring(*q(148 + 0 * r, 1165 + i * 8), 0.5, PAD)
    if b.name == "ram":
        s.rect(*b.field(480, 142, 536, 244), (222, 214, 176))
        for x0, y0, nx, ny in ((1207, 1295, 16, 3), (1285, 1213, 10, 1), (1285, 1262, 10, 1)):
            for i in range(nx):
                for j in range(ny):
                    s.ring(*q(x0 + 15.6 * i, y0 + 15.6 * j), 0.8, SILK)
    if b.name == "interface":
        x0, y0 = q(150, 905)
        x1, y1 = q(848, 1330)
        s.line([(x0, y0), (x0 + 10, y0), (x0 + 10, y1), (x1, y1), (x1, y0 - 42)], (190, 182, 92), 6)
        for y in (783, 828):
            for i in range(7):
                s.ring(*q(945 + 15 * i, y), 0.8, SILK)


def back(b):
    """Solder side: rows of pads and a few tracks, seen from below."""
    s = ground(b, k=2.0)
    rng = random.Random(b.name + "back")
    box = b.box()
    lanes(s, (box[0] + 6, box[1] + 5, box[2] - 6, box[3] - 5), rng, 200, (70, 108, 60), GREEN)
    for _, x, y, w, _ in b.table():
        pins(s, x, y, 2.54, max(7, round(w / 2.54)), 3.8)
    return s.im.transpose(art.Image.FLIP_LEFT_RIGHT)


def upper(top):
    """The upper memory board 98258B; `top` its parts side."""
    w, d = lay.UPPER
    s = Sheet((-d / 2, -w / 2, d / 2, w / 2), 4.0 if top else 3.2, OCHRE)
    rng = random.Random("upper")
    lanes(s, (-d / 2 + 4, -w / 2 + 4, d / 2 - 6, w / 2 - 4), rng, 260, OCHREL, OCHRE)
    for kind, x, y, words in upper_chips():
        for i in range(9):
            for t in (-1, 1):
                s.ring(x + 3.9 * t, y + (i - 4) * 2.54, 0.7, (226, 214, 160) if top else (206, 206, 190))
        if top:
            s.rect(x, y, 6.4, 22.4, COLOURS["packy"] if kind == "pack" else CHIP)
            if words:
                s.text(x, y, words, 1.7, PRINT, P, 90)
    for j in range(3):
        for i in range(32):
            s.ring((j - 1) * 2.54, (i - 15.5) * 2.54, 0.7, (206, 206, 190))
    return s.im if top else s.im.transpose(art.Image.FLIP_LEFT_RIGHT)


def upper_chips():
    """(kind, x, y, print): six rows of twelve memory chips and the drivers beside the middle connector."""
    out = []
    for r in range(6):
        y = (r - 2.5) * 30.5
        for i in range(6):
            for t in (-1, 1):
                out.append(("chip", t * (38 + 15.4 * i), y, "TC511001P-10"))
        for t in (-1, 1):
            out.append(("pack" if r in (0, 2, 4, 5) else "chip", t * 23.4, y, ""))
    return out


def mother(face):
    """Motherboard seen from the rear (`face`) or from the front."""
    t = -1 if face else 1
    box = (-126, 8, 152, 124) if face else (-152, 8, 126, 124)
    s = Sheet(box, 3.2 if face else 1.6, (20, 78, 62))
    rng = random.Random("mother")
    for z in lay.SLOT.values():
        for i in range(26):
            s.line([(t * (-120 + i * 0.4), z + 2 - i * 0.18), (t * -52, z + 4 - i * 0.25)], (58, 122, 94))
    for i in range(40):
        s.line([(t * (-48 + 2.4 * i), 10), (t * (-48 + 2.4 * i), 122)], (52, 112, 88), 1)
    s.vias((box[0] + 2, 10, box[2] - 2, 122), 260, rng, (150, 170, 140))
    if face:
        s.text(100, 28, "LITTLE FAN", 2.4, SILK, P)
        s.text(-100, 12, "BIG FAN", 2.4, SILK, P)
    return s.im


def busboard():
    s = Sheet((-52, -30, 52, 30), 4.0, (30, 104, 62))
    for i in range(36):
        x = -44 + 2.5 * i
        s.line([(x, -28), (x, 28)], (104, 150, 84), 2)
    s.text(-40, 26, "REV A", 2.2, SILK, P)
    hplogo(s.im, *s.p(42, 26), 4 * s.k, SILK, (30, 104, 62))
    return s.im


def bar(words, w, h, ground_, ink, mm):
    s = Sheet((0, 0, w, h), 7.0, ground_)
    s.text(w / 2, h / 2, words, mm, ink, P)
    return s.im


def psu_label():
    s = Sheet((0, 0, 96, 52), 6.0, (172, 170, 150))
    ink = (44, 44, 42)
    s.text(48, 45, "POWER SUPPLY", 5.0, ink, P)
    s.text(48, 38.4, "0950-1760", 5.0, ink, P)
    for i, t in enumerate(
        (
            "INPUT :   85-132 VAC 4A",
            "187-264 VAC 2A",
            "45-66 HZ",
            "OUTPUT :   V1 +5V 20.0A",
            "V2 +12V 3.6A",
            "V3 -12V 1.1A",
        )
    ):
        s.text(10 if t[0] in "IO" else 31.5, 31 - 5.2 * i, t, 3.4, ink, P, 0, "lm")
    return s.im


def seals():
    s = Sheet((0, 0, 66, 22), 6.0, (184, 186, 180))
    for x, t in ((11, "UR"), (33, "SA"), (55, "TUV")):
        s.ring(x, 11, 9.6, (232, 232, 226) if t != "TUV" else (40, 40, 42))
        s.text(x, 11, t, 7.4 if t != "TUV" else 4.6, (30, 30, 32) if t != "TUV" else (232, 232, 226), PB)
    return s.im


def warning():
    s = Sheet((0, 0, 74, 16), 6.0, (226, 226, 218))
    s.text(20, 11.5, "WARNING", 4.4, (40, 40, 42), PB)
    for i in range(3):
        s.rect(38, 7.4 - 2.2 * i, 68, 0.6, (120, 120, 118))
    return s.im


def legs(n=20):
    """Feet of a chip seen from its side, dark between them; cut to the chip's own number."""
    s = Sheet((0, 0, 2.54 * n, 4.0), 10.0, (26, 40, 36))
    for i in range(n):
        s.rect(2.54 * (i + 0.5), 3.0, 1.5, 2.0, (170, 172, 168))
        s.rect(2.54 * (i + 0.5), 1.0, 0.7, 2.0, (150, 152, 148))
    return s.im


def comb(n=32):
    """Three rows of bent pins between a connector and its board."""
    s = Sheet((0, 0, 2.54 * n, 12), 6.0, (62, 74, 66))
    for i in range(n):
        s.rect(2.54 * (i + 0.5), 6, 0.9, 12, (190, 192, 186))
    return s.im


def holes(nx, ny, ground_, pin):
    """Face of a connector: rows of dark holes, a metal glint in each."""
    s = Sheet((0, 0, 2.54 * nx, 2.54 * ny), 7.0, ground_)
    for i in range(nx):
        for j in range(ny):
            s.rect(2.54 * (i + 0.5), 2.54 * (j + 0.5), 1.5, 1.5, (18, 18, 20))
            s.rect(2.54 * (i + 0.5), 2.54 * (j + 0.5), 0.6, 0.7, pin)
    return s.im


def artwork(a):
    pics = [(b.name, board(b)) for b in lay.BOARDS.values()] + [(b.name + "_b", back(b)) for b in lay.BOARDS.values()]
    pics += [
        ("upper", upper(True)),
        ("upper_b", upper(False)),
        ("mother", mother(True)),
        ("mother_b", mother(False)),
        ("busboard", busboard()),
        ("busboard_b", busboard().resize((80, 48))),
    ]
    pics += [("legs", legs()), ("comb", comb()), ("psulabel", psu_label()), ("seals", seals()), ("psuwarn", warning())]
    pics += [
        ("socket96", holes(32, 3, (40, 39, 40), (176, 156, 90))),
        ("socket96w", holes(32, 3, COLOURS["ivory"], (190, 190, 180))),
        ("socket48", holes(16, 3, (40, 39, 40), (176, 156, 90))),
        ("header", holes(20, 2, (24, 24, 26), (206, 176, 96))),
    ]
    for n, t in {q[5]: q[4] for r in lay.PLUGS.values() for q in r if q[5]}.items():
        dark = t == "amp"
        pics.append(
            (
                n,
                bar(
                    n,
                    40 if dark else 78,
                    5,
                    COLOURS[t],
                    (206, 206, 200) if dark else (70, 72, 72),
                    2.6 if dark else 3.2,
                ),
            )
        )
    pics.append(("busname", bar("AMP 534854-1", 34, 4, COLOURS["amp"], (214, 214, 208), 2.4)))
    pics.append(("reliability", bar("Reliability", 30, 5, (36, 36, 38), (226, 226, 222), 3.6)))
    uv, rects = inside_art.pack(pics, f"{a}/hp370_inside.png", (3072, 3840), COLOURS)
    return {"patch": uv, "rects": rects}
