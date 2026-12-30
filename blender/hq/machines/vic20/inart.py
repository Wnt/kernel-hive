"""Artwork for the inside of the VIC-20: both sides of the main board and the print on its parts, drawn from
layout.py (Pillow only). No photograph is used as a texture.
"""

import random

import art
import bits
from machines.c64.art import face
from machines.vic20 import layout as lay

GOTHIC = "BarlowSemi-Medium.ttf"
K = 3072 / (lay.BW[1] - lay.BW[0])  # texture pixels in one pixel of the layout's frame
PPM = 15.0
SILK, TIN, FINGER = (226, 230, 222), (164, 160, 152), (196, 140, 74)
MASK, POUR, LINE, GAP = (17, 74, 54), (24, 104, 62), (42, 126, 78), (13, 50, 42)
S_MASK, S_POUR, S_LINE = (22, 86, 68), (27, 100, 74), (66, 152, 88)
COLOURS = {**bits.PATCHES, "crystal": (158, 160, 160), "teal": (40, 116, 138), "orange": (214, 88, 34), "trimblue": (58, 128, 184), "yellow": (222, 178, 44), "disc": (176, 92, 44), "capgrey": (164, 158, 152),
           "ferrite": (74, 74, 80), "coil": (184, 92, 44), "toroid": (92, 88, 92), "fibre": (206, 88, 48), "felt": (104, 100, 98), "ivory": (226, 220, 204), "phenol": (142, 68, 40),
           "paste": (196, 200, 204), "tan": (150, 122, 92), "bronze": (178, 158, 118), "wyellow": (216, 186, 60)}  # fmt: skip
WIRES = (
    (58, 42, 32),
    (168, 50, 42),
    (214, 116, 48),
    (222, 196, 70),
    (56, 138, 84),
    (48, 98, 172),
    (108, 74, 146),
    (140, 140, 138),
    (230, 228, 220),
    (30, 30, 32),
)


def printed(w, h, lines, bg, ink, big):
    """Top of a chip, w x h mm with h along the pins; the print reads downwards, the notch is at the top."""
    im = art.Image.new("RGB", (round(h * PPM), round(w * PPM)), bg)
    d = art.ImageDraw.Draw(im)
    mid = im.height / 2
    r = 1.1 * PPM
    d.ellipse((-r, mid - r, r, mid + r), fill=tuple(c * 3 // 5 for c in bg))
    if big:  # the two round marks of the mould
        for x in (0.2, 0.8):
            d.ellipse(
                (im.width * x - 1.7 * PPM, mid - 1.7 * PPM, im.width * x + 1.7 * PPM, mid + 1.7 * PPM),
                fill=tuple(c * 4 // 5 for c in bg),
            )
    size = 2.9 if big else 1.75
    for i, s in enumerate(lines):
        y = im.height * (i + 1) / (len(lines) + 1)
        x = im.width * 0.5
        if s == "MOS":  # the maker's mark: barred block letters
            for q in range(4):
                for x0, x1 in ((-3.6, -1.4), (-1.0, 1.0), (1.4, 3.6)):
                    yy = y + (q - 1.75) * 0.72 * PPM
                    d.rectangle((x + x0 * PPM, yy, x + x1 * PPM, yy + 0.45 * PPM), fill=ink)
        else:
            d.text(
                (x, y),
                s,
                font=face(GOTHIC, size * PPM * (1.0 if len(lines) < 3 or big else 0.82)),
                fill=ink,
                anchor="mm",
            )
    return im.rotate(-90, expand=True)


def strip(w, h, bg, bands):
    im = art.Image.new("RGB", (w, h), bg)
    d = art.ImageDraw.Draw(im)
    for x0, x1, c in bands:
        d.rectangle((x0 * w, 0, x1 * w, h), fill=c)
    return im


def sleeve():
    """C39: grey sleeve, arrows and value lengthwise, twice round."""
    im = art.Image.new("RGB", (430, 540), (166, 160, 154))
    d = art.ImageDraw.Draw(im)
    ink = (38, 36, 38)
    for y in (0, 270):
        d.rectangle((0, y + 128, 430, y + 142), fill=(70, 158, 140))
        for x in (0, 143, 286):  # the arrows point to the minus end, at the rear
            d.text((x + 24, y + 40), "16V", font=face(GOTHIC, 34), fill=ink, anchor="ls")
            d.ellipse((x + 8, y + 58, x + 36, y + 86), outline=ink, width=4)
            d.line((x + 15, y + 72, x + 29, y + 72), fill=ink, width=4)
            d.rectangle((x + 40, y + 63, x + 86, y + 81), fill=ink)
            d.polygon([(x + 86, y + 53), (x + 114, y + 72), (x + 86, y + 91)], fill=ink)
            d.text((x + 6, y + 142), "4700µF", font=face(GOTHIC, 42), fill=ink, anchor="ls")
            d.text((x + 24, y + 184), "JAPAN", font=face(GOTHIC, 32), fill=ink, anchor="ls")
    return im


class Side:
    """One side of the board, in the frame of the layout."""

    def __init__(self, mask):
        self.im = art.Image.new("RGB", (3072, round((lay.BH[1] - lay.BH[0]) * K)), mask)
        self.d = art.ImageDraw.Draw(self.im)

    def P(self, x, y):
        return (x - lay.BW[0]) * K, (y - lay.BH[0]) * K

    def rect(self, x0, y0, x1, y1, **kw):
        self.d.rectangle((*self.P(x0, y0), *self.P(x1, y1)), **kw)

    def path(self, pts, w, c):
        self.d.line([self.P(*p) for p in pts], fill=c, width=max(1, round(w * K)), joint="curve")

    def bundles(self, table, c):
        for pts, n, (dx, dy), w in table:
            for i in range(n):
                self.path([(x + dx * i, y + dy * i) for x, y in pts], w, c)

    def disk(self, x, y, r, c):
        a, b = self.P(x, y)
        self.d.ellipse((a - r * K, b - r * K, a + r * K, b + r * K), fill=c)

    def pad(self, x, y, r=5.5):
        self.disk(x, y, r, (150, 156, 148))
        self.disk(x - 0.6, y - 0.6, r * 0.68, (212, 214, 206))

    def word(self, x, y, s, px=17, turn=0, anchor="mm", ink=SILK, mirror=False):
        f = face(GOTHIC, px * K * 1.35)
        w = round(f.getlength(s)) + 8
        t = art.Image.new("L", (w, round(px * K * 1.8)), 0)
        art.ImageDraw.Draw(t).text(
            (w / 2, t.height / 2), s, font=f, fill=255, anchor="mm", stroke_width=1, stroke_fill=255
        )
        if mirror:
            t = t.transpose(art.Image.FLIP_LEFT_RIGHT)
        if turn:
            t = t.rotate(turn, expand=True)
        cx, cy = self.P(x, y)
        if anchor == "lm":
            cx += t.width / 2
        self.im.paste(ink, (round(cx - t.width / 2), round(cy - t.height / 2)), t)

    def outline(self, x0, y0, x1, y1):
        self.rect(x0, y0, x1, y1, outline=SILK, width=max(2, round(2.2 * K)))


def pads():
    """Every solder joint that follows from the parts: (x, y, radius)."""
    out = []
    for _, _, x, y, n, wide, turn, _, _ in lay.CHIPS:
        half = 45.2 if wide else 22.6
        for i in range(n // 2):
            q = (i - (n / 2 - 1) / 2) * 2.54 * lay.PXMM
            out += [(x + s * half, y + q, 5.2) if not turn else (x + q, y + s * half, 5.2) for s in (-1, 1)]
    for _, _, x, y, turned in lay.AXIAL:
        out += [(x + s * 41 * (not turned), y + s * 41 * turned, 5.8) for s in (-1, 1)]
    for _, x, y, turned, _ in lay.DISCS:
        out += [(x + s * 15 * (not turned), y + s * 15 * turned, 5.2) for s in (-1, 1)]
    x, y = lay.KEYHEADER
    out += [(x, y + (i - 9.5) * 2.54 * lay.PXMM, 5.2) for i in range(20)]
    x0, dx, rows = lay.CART["pins"]
    out += [(x0 + i * dx, r, 8.4) for i in range(22) for r in rows]
    x, y = lay.BRIDGE
    out += [(x + a * 42, y + b * 42, 13) for a in (-1, 1) for b in (-1, 1)]
    x, y = lay.FUSE
    out += [(x, y + q, 13) for q in (-72, -28, 28, 72)]
    out += [
        (2232, 397, 13),
        (2232, 438, 13),
        (2275, 154, 12),
        (2275, 245, 12),
        (2205, 160, 12),
        (2205, 240, 12),
        (1712, 547, 9),
        (1712, 612, 9),
        (1395, 345, 11),
        (1395, 655, 11),
    ]
    out += [(945 + i * 22 + j * 173, 104 + (i % 2) * 14, 7) for j in (0, 1) for i in range(6)]
    out += [(2243 + (i % 2) * 14, 562 + i * 7, 5) for i in range(9)]
    return out


VIAS = [(338, 672), (338, 690), (348, 700), (160, 678), (140, 695), (125, 687), (215, 670), (445, 672), (548, 672), (548, 690), (584, 672), (500, 690), (480, 703), (604, 706), (614, 694),
        (650, 706), (716, 662), (748, 670), (808, 648), (545, 612), (430, 158), (430, 146), (430, 180), (430, 194), (370, 120), (370, 142), (388, 142), (388, 156), (394, 118), (250, 170), (312, 170),
        (564, 194), (560, 232), (575, 240), (527, 240), (571, 254), (571, 269), (527, 285), (584, 285), (700, 194), (959, 612), (966, 628), (974, 643), (1012, 647), (1034, 621), (1110, 625),
        (1133, 632), (1211, 617), (1125, 658), (1140, 654), (1150, 677), (1162, 677), (1174, 677), (1183, 684), (1220, 692), (1238, 700), (1200, 715), (1212, 708), (965, 778), (975, 800), (960, 820),
        (1048, 808), (1035, 838), (1110, 838), (1168, 794), (1168, 808), (1175, 822), (1158, 868), (1169, 868), (1181, 868), (1193, 868), (1204, 868), (962, 845), (806, 832), (795, 815),
        (772, 830), (772, 850), (765, 868), (788, 875), (782, 890), (805, 898), (945, 900), (945, 924), (998, 912), (1073, 920), (1084, 920), (1095, 928), (1030, 935), (1115, 935),
        (1168, 920), (1180, 920), (1190, 920), (1202, 920), (1214, 920), (810, 958), (915, 980), (900, 996), (930, 990), (922, 1002), (908, 1010), (775, 980), (770, 1030), (785, 1030), (798, 1026),
        (1066, 1052), (1088, 1028), (1242, 1000), (1345, 1016), (1360, 1022), (1375, 1020), (1390, 1020), (1405, 1020), (1420, 1020), (1434, 1008), (1560, 1050), (1595, 1042), (1605, 1034),
        (1290, 805), (1328, 798), (1455, 812), (1465, 804), (1626, 826), (1638, 826), (1650, 826), (1662, 826), (1268, 836), (1268, 848), (1284, 844), (1350, 848), (1320, 660), (1312, 670),
        (1294, 682), (1305, 682), (1320, 706), (1332, 704), (1424, 702), (1440, 702), (1945, 940), (1968, 932), (1980, 932), (1990, 933), (1970, 948), (1970, 962), (1970, 977), (1920, 953),
        (1935, 953), (1912, 970), (1905, 985), (1898, 1003), (2034, 953), (1872, 1040), (2052, 842), (2052, 872), (2104, 598), (2104, 612), (2104, 626), (2104, 640), (2254, 754), (228, 892),
        (278, 886), (328, 892), (432, 892), (540, 892), (236, 788), (220, 855), (338, 855), (540, 855), (640, 838), (1145, 185), (1155, 215)]  # fmt: skip


def joints(s):
    for x, y in VIAS:
        s.pad(x, y, 4.6)
    for x, y, r in pads():
        s.pad(x, y, r)
    for x, y in lay.SCREWS:
        s.disk(x, y, 19, GAP)
        s.disk(x, y, 14, TIN)
    for x, y, r in lay.HOLES:
        s.disk(x, y, r + 14, GAP)
        s.disk(x, y, r + 7, TIN)
    for x, y in lay.FEET:
        s.disk(x, y, 13, TIN)


def tongues(s, back):
    for x0, x1, first, n in ((135, 440, 158, 12), (645, 806, 666, 6)):
        s.rect(x0, 20, x1, 92, fill=(140, 142, 104))
        for i in range(n):
            x = first + i * 23.5
            s.rect(x - 8, 22, x + 8, 90, fill=FINGER)
            if not back:
                s.disk(x, 87, 3, (70, 44, 24))


def named(s, ref, px):
    x, y, turn = lay.NAMES[ref]
    s.word(x, y, ref, px, turn)


def top():
    s = Side(MASK)
    for r in lay.POUR:
        s.rect(*r, fill=POUR)
    s.bundles(lay.TOP, LINE)
    for g in lay.GAPS:
        s.path(g, 6, GAP)
    for r in lay.TIN:
        s.rect(*r, fill=TIN)
    s.rect(110, 95, 445, 180, fill=MASK)
    s.bundles(lay.TOP[15:16], LINE)
    tongues(s, False)
    for _, ref, x, y, n, wide, turn, _, _ in lay.CHIPS:
        a, b = (44 if wide else 17), n * 2.54 * lay.PXMM / 4 + 12
        w, h = (b, a) if turn else (a, b)
        s.outline(x - w, y - h, x + w, y + h)
    joints(s)
    for _, ref, x, y, n, wide, turn, _, _ in lay.CHIPS:
        b = n * 2.54 * lay.PXMM / 4 + 24
        if ref in lay.NAMES:
            named(s, ref, 17)
        elif turn:
            s.word(x + (b + 16) * (1 if ref in ("UE8", "UF8") else -1), y + (22 if ref == "UB7" else 0), ref)
        else:
            s.word(x, y + b * (-1 if ref[:2] in ("UD", "UE") and ref not in ("UE11", "UE12", "UD9") else 1), ref)
    for _, ref, x, y, turned in lay.AXIAL:
        a, b = (9.5, 25) if turned else (25, 9.5)
        s.outline(x - a, y - b, x + a, y + b)
        if ref in lay.NAMES:
            named(s, ref, 15)
        elif ref:
            s.word(x + (0 if turned else -66), y + (-54 if turned else 0), ref, 15, 90 if turned else 0)
    for ref, x, y, turned, _ in lay.DISCS:
        a, b = (7.5, 23) if turned else (23, 7.5)
        s.outline(x - a, y - b, x + a, y + b)
        if ref in lay.NAMES:
            named(s, ref, 15)
        elif ref:
            s.word(x + (0 if turned else 42), y + (-32 if turned else 0), ref, 15)
    for ref, x, y, dia, _, _ in lay.CANS:
        a, b = s.P(x, y)
        r = (dia / 2 + 1.2) * lay.PXMM * K
        s.d.ellipse((a - r, b - r, a + r, b + r), outline=SILK, width=3)
        s.word(x - dia * 3.4, y - dia * 3.2, "+", 22)
    x, y = lay.KEYHEADER
    s.outline(x - 20, y - 158, x + 20, y + 158)
    s.word(x + 38, y + 25, "KEYBOARD CONN.", 17, 90)
    for t, a, b, px in (("P1", 270, 112, 17), ("12", 155, 107, 15), ("1", 418, 107, 15), ("P2", 729, 107, 15), ("6", 665, 107, 15), ("1", 782, 107, 15), ("P3", 998, 152, 17), ("P4", 1172, 154, 17),
                        ("CN1", 187, 142, 14), ("CN2", 2180, 700, 16), ("CN3", 2300, 878, 16), ("P5", 2216, 577, 17), ("P6", 1711, 375, 17), ("22", 1462, 364, 15), ("1", 1959, 364, 15),
                        ("F1", 2168, 455, 17), ("J1", 2268, 120, 15), ("SW", 2256, 340, 15), ("VR1", 1700, 483, 19), ("Q1", 598, 197, 17), ("C39", 1362, 352, 16), ("+", 1414, 652, 24), ("Y1", 1130, 362, 16),
                        ("20", 32, 232, 15), ("10", 34, 382, 15), ("1", 38, 520, 15), ("R7", 1010, 288, 15), ("R32", 1100, 278, 15), ("C35", 1120, 302, 15)):  # fmt: skip
        s.word(a, b, t, px)
    x, y = lay.TO3
    a, b = s.P(x, y)
    pts = [
        (-118, 0),
        (-100, -28),
        (-32, -72),
        (0, -80),
        (32, -72),
        (100, -28),
        (118, 0),
        (100, 28),
        (32, 72),
        (0, 80),
        (-32, 72),
        (-100, 28),
        (-118, 0),
    ]
    s.d.line([(a + p * K, b + q * K) for p, q in pts], fill=SILK, width=5, joint="curve")
    for r in (
        (2104, 352, 2166, 484),
        (2236, 505, 2320, 668),
        (2252, 345, 2322, 448),
        (2254, 105, 2322, 262),
        (584, 208, 698, 270),
        (1340, 370, 1450, 628),
        (2100, 760, 2200, 862),
    ):
        s.outline(*r)
    for i, t in enumerate(
        ("VC 20", "ASSY NO. 324003", "©  1981 COMMODORE INTL", "KU-141T 94HB")
    ):  # etched, bare copper under the mask
        s.word(1955, 975 + i * 24, t, 19, 0, "lm", (58, 134, 88))
    return s.im


def bottom():
    s = Side(S_MASK)
    for r in (
        (37, 95, 440, 200),
        (883, 25, 1300, 90),
        (1290, 25, 2322, 160),
        (1100, 560, 1262, 800),
        (1400, 700, 2322, 850),
        (1960, 850, 2322, 1080),
    ):
        s.rect(*r, fill=S_POUR)
    s.bundles(lay.SOLDER, S_LINE)
    tongues(s, True)
    rnd = random.Random(20)
    for _, _, x, y, n, wide, turn, _, _ in lay.CHIPS:  # short stubs that lead away from the pins
        if not turn:
            for i in range(n // 2):
                q = y + (i - (n / 2 - 1) / 2) * 2.54 * lay.PXMM
                for e in (-1, 1):
                    a = x + e * (45.2 if wide else 22.6)
                    ln = rnd.randrange(8, 26)
                    s.path([(a, q), (a + e * ln, q), (a + e * (ln + 5), q + rnd.choice((-5, 0, 5)))], 2.6, S_LINE)
    joints(s)
    s.word(2130, 1046, "FAB NO. 324002-02  REV. D", 20, 0, "mm", S_LINE, mirror=True)
    return s.im


def artwork(a):
    up, low = top(), bottom()
    both = art.Image.new("RGB", (up.width, up.height * 2))
    both.paste(up, (0, 0))
    both.paste(low, (0, up.height))
    both.save(f"{a}/vic20_board.png")
    at = art.Atlas(2048, 1536, bg=(40, 40, 42, 255), pad=5)
    uv, rects, made = {}, {}, {}

    def put(name, im):
        rects[name] = (at.add(im), im.width / im.height)

    for _, ref, _, _, pins, wide, _, _, text in sorted(
        lay.CHIPS, key=lambda c: (-c[4], c[1])
    ):  # tall ones first; equal chips share a picture
        key = (pins, wide, text)
        if key not in made:
            ink = (178, 84, 70) if ref == "UE12" else (190, 190, 186) if wide else (158, 158, 156)
            put(ref, printed((15.24 if wide else 7.62) - 2.0, pins / 2 * 2.54 + 0.3, text, COLOURS["chip"], ink, wide))
            made[key] = rects[ref]
        rects[ref] = made[key]
    put("cap4700", sleeve())
    for n, c in [*COLOURS.items(), *((f"w{i}", c) for i, c in enumerate(WIRES))]:
        r = at.add(art.Image.new("RGB", (18, 18), c))
        uv[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    tan, gold = (198, 160, 112), (190, 156, 76)
    sets = [
        ((150, 40, 32), (150, 40, 32), (110, 30, 24)),
        ((90, 54, 30), (24, 22, 22), (196, 96, 36)),
        ((214, 120, 40), (214, 120, 40), (90, 54, 30)),
        ((226, 190, 50), (110, 60, 130), (24, 22, 22)),
    ]
    for i, c in enumerate(sets):
        put(
            f"res{i}",
            strip(72, 16, tan, [(0.2 + j * 0.15, 0.28 + j * 0.15, q) for j, q in enumerate(c)] + [(0.74, 0.82, gold)]),
        )
    put(
        "coilg",
        strip(72, 16, (154, 186, 48), [(0.24, 0.32, (150, 44, 36)), (0.42, 0.5, (90, 54, 30)), (0.62, 0.7, gold)]),
    )
    put("diode", strip(72, 16, (170, 64, 50), [(0.66, 0.82, (24, 24, 26))]))
    t = art.Image.new("RGB", (160, 150), COLOURS["transistor"])
    d = art.ImageDraw.Draw(t)
    for i, w in enumerate(("T", "D880", "Y  3A")):
        d.text((80, 32 + i * 42), w, font=face(GOTHIC, 40), fill=(196, 196, 192), anchor="mm")
    put("d880", t)
    t = art.Image.new("RGB", (150, 70), COLOURS["pin"])
    d = art.ImageDraw.Draw(t)
    for i, w in enumerate(("LM323K", "+5V")):
        d.text((75, 20 + i * 32), w, font=face(GOTHIC, 28), fill=(70, 68, 66), anchor="mm")
    put("lm323", t)
    at.im.convert("RGB").save(f"{a}/vic20_inside.png")
    return {"in_uv": uv, "in": rects}
