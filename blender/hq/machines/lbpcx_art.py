"""Printed matter of the Canon LBP-CX: symbols of the lamp strip, scale of the density dial, cassette label, Canon's name, colours."""

import art
import ports
from machines import lbpcx_layout as lay

WHITE, INK = (236, 236, 232), (38, 38, 40)
# Traced from the cover of Canon's parts catalogue RY8-8101-060: outer outlines, then holes. Units of a 600 dpi scan, y down.
CANON = [
    [[(132, 1), (170, 1), (198, 5), (224, 14), (247, 26), (266, 40), (287, 64), (286, 68), (277, 75), (267, 79), (204, 119), (199, 120), (199, 113), (205, 107),
      (209, 97), (242, 45), (243, 41), (240, 37), (221, 29), (200, 25), (170, 28), (141, 40), (123, 54), (110, 71), (99, 96), (95, 116), (97, 142), (102, 160),
      (114, 182), (134, 202), (157, 215), (180, 221), (207, 221), (227, 217), (247, 207), (269, 187), (273, 179), (279, 178), (283, 188), (267, 207), (243, 225),
      (213, 239), (175, 247), (116, 245), (72, 231), (38, 209), (15, 180), (5, 155), (1, 137), (3, 96), (12, 75), (28, 51), (41, 38), (69, 20), (96, 9)]],
    [[(420, 41), (438, 41), (450, 44), (461, 50), (480, 71), (493, 111), (494, 121), (499, 131), (507, 168), (525, 229), (525, 236), (458, 237), (454, 232),
      (447, 205), (441, 206), (428, 221), (417, 229), (393, 239), (356, 241), (344, 239), (326, 231), (305, 212), (299, 201), (295, 186), (296, 165), (307, 142),
      (325, 127), (359, 115), (388, 117), (406, 122), (421, 131), (425, 131), (422, 112), (411, 78), (346, 77), (330, 79), (327, 76), (337, 70)],
     [(398, 143), (381, 149), (371, 160), (367, 171), (367, 186), (376, 205), (390, 213), (406, 215), (419, 211), (429, 203), (437, 187), (437, 170), (431, 157), (420, 147)]],
    [[(579, 39), (592, 39), (604, 43), (613, 50), (624, 66), (687, 39), (706, 40), (718, 47), (727, 59), (730, 70), (730, 125), (732, 138), (730, 144), (732, 152),
      (732, 223), (730, 233), (728, 235), (713, 236), (661, 236), (658, 221), (658, 103), (656, 86), (646, 76), (633, 76), (623, 86), (623, 233), (619, 237),
      (554, 237), (550, 220), (549, 78), (544, 75), (511, 77), (509, 72), (566, 43)]],
    [[(841, 37), (881, 39), (908, 51), (922, 61), (938, 78), (949, 97), (958, 135), (956, 156), (951, 174), (946, 186), (932, 206), (919, 218), (899, 231), (877, 239),
      (869, 239), (861, 241), (834, 239), (820, 235), (794, 221), (777, 205), (766, 189), (754, 155), (756, 114), (761, 97), (773, 77), (787, 62), (809, 47)],
     [(832, 51), (825, 53), (817, 61), (814, 66), (814, 77), (843, 175), (850, 207), (860, 223), (877, 226), (885, 223), (894, 211), (895, 203), (891, 183), (873, 117),
      (865, 96), (859, 67), (854, 58), (848, 53)]],
    [[(1029, 35), (1038, 35), (1052, 40), (1061, 47), (1070, 63), (1079, 61), (1100, 49), (1133, 35), (1147, 35), (1156, 38), (1173, 55), (1176, 64), (1176, 230),
      (1173, 233), (1108, 232), (1106, 230), (1105, 208), (1104, 104), (1104, 84), (1098, 75), (1088, 71), (1081, 72), (1070, 82), (1069, 231), (1067, 233),
      (1001, 233), (998, 198), (998, 77), (993, 72), (959, 73), (957, 68), (1018, 38)]],
]  # fmt: skip


def canon(w, ink=INK, bg=(255, 255, 255)):
    k = 4 * w / 1177
    im = art.Image.new("RGB", (4 * w, round(248 * k)), bg)
    d = art.ImageDraw.Draw(im)
    for outer, *holes in CANON:
        d.polygon([(x * k, y * k) for x, y in outer], fill=ink)
        for h in holes:
            d.polygon([(x * k, y * k) for x, y in h], fill=bg)
    return im.resize((w, im.height // 4), art.Image.LANCZOS)


def strip(k=40):
    """The black strip, figure 1-7: symbols in the figure's own pixels (3.4 times a 300 dpi scan), 29.1 of them a millimetre."""
    _, w, h, _ = lay.STRIP
    im = art.Image.new("RGB", (round(w * k), round(h * k)), (20, 20, 21))
    d, q = art.ImageDraw.Draw(im), k / 29.1

    def at(x0, y0, dy):
        """x0: scan pixel of the crop's left edge; dy: its strip's upper edge."""
        ox = (x0 - 356) * 3.4
        return lambda pts: [((x + ox) * q, (y - dy) * q) for x, y in pts]

    a = at(480, 0, 28)
    line = max(2, round(4 * q))
    (x, y), (x2, y2) = a([(40, 176), (265, 403)])
    d.arc((x, y, x2, y2), -62, 242, fill=WHITE, width=line)
    d.line(
        a([(1000, 338), (1000, 214), (1242, 214), (1242, 381), (1080, 381)]),
        fill=WHITE,
        width=round(6 * q),
        joint="curve",
    )
    d.line(a([(1000, 338), (1006, 350), (1022, 358)]), fill=WHITE, width=round(6 * q))
    d.polygon(a([(1018, 356), (1046, 337), (1086, 383), (1068, 380)]), fill=WHITE)
    for box in ([(56, 66), (255, 154)], [(1025, 63), (1224, 154)]):
        d.rectangle([v for p in a(box) for v in p], outline=(150, 150, 148), width=line)
    b = at(1030, 0, 509)
    d.rectangle([v for p in b([(108, 541), (305, 634)]) for v in p], outline=(150, 150, 148), width=line)
    for cy in (727, 819):
        d.ellipse([v for p in b([(86, cy - 46), (178, cy + 46)]) for v in p], outline=WHITE, width=round(15 * q))
    d.line(
        b([(172, 765), (200, 791), (239, 667), (290, 872), (334, 771), (358, 771)]),
        fill=WHITE,
        width=round(14 * q),
        joint="curve",
    )
    c = at(1450, 0, 988)
    for ox, letter in ((0, "A"), (921, "B")):

        def s(pts, ox=ox):
            return c([(x + ox, y) for x, y in pts])

        if letter == "A":
            d.polygon(
                s(
                    [
                        (88, 1299),
                        (141, 1155),
                        (184, 1155),
                        (233, 1299),
                        (197, 1299),
                        (188, 1268),
                        (134, 1268),
                        (122, 1299),
                    ]
                ),
                fill=WHITE,
            )
            d.polygon(s([(143, 1241), (183, 1241), (163, 1186)]), fill=(20, 20, 21))
        else:
            t = art.text("B", "Nimbus Sans:bold", 200 * q, WHITE, 0)
            t = t.crop(t.getbbox()).resize((round(134 * q), round(146 * q)))
            im.paste(t, tuple(round(v) for v in c([(1029, 1156)])[0]), t)
        for poly in (
            [(299, 1200), (331, 1200), (331, 1158), (348, 1158), (348, 1217), (299, 1217)],
            [(448, 1154), (466, 1154), (466, 1243), (448, 1243)],
            [(366, 1156), (384, 1156), (384, 1174), (394, 1184), (412, 1184), (417, 1174), (417, 1154), (434, 1154), (434, 1240), (462, 1342), (430, 1342),
             (402, 1256), (380, 1344), (346, 1344), (368, 1240)],
            [(346, 1104), (376, 1104), (376, 1119), (346, 1119)],
        ):  # fmt: skip
            d.polygon(s(poly), fill=WHITE)
        d.ellipse([v for p in s([(370, 1086), (430, 1146)]) for v in p], fill=WHITE)
    return im


def dial(k=16):
    """Scale of figure 1-8: seven strokes, 1, 5, 9, the dark page on the left and the pale one on the right. 40 mm square."""
    im = art.Image.new("RGBA", (40 * k, 40 * k), (*INK, 0))
    d = art.ImageDraw.Draw(im)
    s = 21.6 / 74 * k  # the knob is 74 pixels wide in the figure
    cx, cy = 835, 1136

    def p(x, y):
        return 20 * k + (x - cx) * s, 20 * k + (y - cy) * s

    for a, b in (((793, 1090), (806, 1104)), ((771, 1121), (791, 1128)), ((777, 1165), (794, 1156)), ((869, 1086), (861, 1102)), ((893, 1119), (875, 1126)),
                 ((889, 1161), (872, 1152))):  # fmt: skip
        d.line([p(*a), p(*b)], fill=(*INK, 255), width=round(0.35 * k))
    for t, x, y in (("5", 833, 1083), ("1", 811, 1181), ("9", 857, 1181)):
        g = art.text(t, "Nimbus Sans", 20 * s, INK, 0)
        g = g.crop(g.getbbox())
        im.alpha_composite(g, tuple(round(v - q / 2) for v, q in zip(p(x, y), g.size, strict=True)))
    for x, fill in ((763, (*INK, 255)), (878, None)):
        d.polygon(
            [p(x, 1197), p(x + 26, 1197), p(x + 26, 1216), p(x + 8, 1216), p(x, 1208)],
            fill=fill,
            outline=(*INK, 255),
            width=round(0.3 * k),
        )
    return im


def cassette_label(k=16):
    """Pale label of the cassette with the paper size; Letter instead of the A4 of the photos."""
    im = art.Image.new("RGB", (34 * k, 24 * k), (222, 220, 210))
    t = art.text("LTR", "Nimbus Sans:bold", 11 * k, INK, 0)
    t = t.crop(t.getbbox())
    im.paste(t, ((im.width - t.width) // 2, (im.height - t.height) // 2), t)
    return im


# colour patches of the print sheet
FLAT = {"black": (24, 24, 25), "dark": (43, 41, 40), "dark2": (58, 55, 53), "cart": (33, 32, 33), "cartgrey": (92, 92, 92), "case": (214, 208, 194), "caseshade": (180, 174, 160),
        "zinc": (164, 166, 164), "solder": (190, 190, 186), "paper": (238, 238, 234), "drum": (62, 116, 108), "spring": (150, 150, 146), "mark": (232, 230, 222), "rubber": (48, 48, 50),
        "strap": (196, 190, 172), "louvre": (16, 16, 17), "groove": (112, 107, 97)}  # fmt: skip


def artwork(a):
    out = {}
    dec = art.Atlas(1024, 1024)
    for n, im in (("dial", dial()),):
        out[n] = [dec.add(im), im.width / im.height]
    dec.im.save(f"{a}/cx_decals.png")
    sheet = art.Atlas(4096, 1024, bg=(26, 26, 28, 255))
    pin = ports.face_art(55.7, 8.7, ports.rows(37))
    for n, im in (("strip", strip(20)), ("db37", pin), ("ltr", cassette_label())):
        out[n] = [sheet.add(im), im.width / im.height]
    patch = {}
    for n, c in FLAT.items():
        r = sheet.add(art.Image.new("RGB", (18, 18), c))
        patch[n] = [(r[0] + r[2]) / 2, (r[1] + r[3]) / 2]
    out["flat"] = patch
    sheet.im.convert("RGB").save(f"{a}/cx_print.png")
    art.Image.new("RGB", (16, 16), (250, 250, 247)).save(f"{a}/cx_paper.png")
    return out
