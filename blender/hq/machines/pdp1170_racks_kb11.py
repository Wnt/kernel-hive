"""PDP-11/70, opened: the two processor modules that come out, M8123 (RAC) and M8142 (CCB), every part where the
assembly drawing of the KB11-C print set has it. Places are in units of that drawing, handles up; board frame as in
pdp1170_racks_boards.py. Sources: pdp1170.sources.md, "Inside"."""

import random

from machines import pdp1170_racks_boards as pb
from machines import pdp1170_racks_layout as lay

W, H = lay.BOARD
BODY = 197.0  # handle edge to the shoulder the fingers start from
FINGERS = [(1.9, 59.8), (72.7, 129.3), (135.6, 193.4), (206.3, 262.7), (269.2, 326.3), (339.5, 396.8)]  # F to A
TABS = (293, 229, 167, 104)

# x of the F edge, y of the handle edge, mm to one unit
FRAME = {"M8123": (282.0, 243.0, 0.4131), "M8142": (371.0, 199.6, 0.4007)}


def rows(table):
    """{y: "x x+ ..."}: middles of the chips of a row; + has sixteen pins."""
    return [(int(t.rstrip("+")), y, 16 if t[-1] == "+" else 14) for y, s in table.items() for t in s.split()]


CHIPS = {
    "M8123": rows(
        {
            284: "331 418 515 600 688 762 834 906 980 1054 1128 1202",
            320: "688 762 834 907 981 1054 1128 1203",
            358: "327+ 416+ 512+ 597+ 688 762 834 907 981 1054 1129 1203",
            395: "511 689 786 968 1054 1129 1203",
            432: "327+ 415+ 512+ 597+ 688 786 871 968 1055 1129 1203",
            468: "509 594 688 780 871 969 1055 1130 1204",
            505: "327+ 415+ 512+ 597+ 688 871 969 1057 1130 1204",
            543: "327+ 414+ 508 594 688 787 871 969 1056 1131 1204",
            580: "327+ 415+ 512+ 597+ 688 786 874+ 970 1057 1131 1205",
            617: "327+ 415+ 512+ 597+ 688 787 872 970 1056 1131 1205",
            654: "327+ 415+ 512+ 598+ 689 784+ 869+ 970 1057 1131 1205",
            691: "327+ 415+ 513+ 598+ 688 784+ 869+ 983 1057 1132 1206",
        }
    ),
    "M8142": rows(
        {
            243: "414+ 487+ 560+ 637 790 862 939+ 1013+ 1084 1159+ 1235+ 1316",
            282: "414+ 484 556 637 712 789 862 940+ 1010 1087+ 1159+ 1232 1316",
            327: "411 484 556 637 712 789 862 936 1010 1087+ 1159+ 1235+ 1312+",
            372: "414+ 484 556 637 715 789 862 936 1010 1087+ 1156 1231 1313+",
            418: "410 483 556 637 715 789 862 936 1010 1084 1159+ 1235+ 1316",
            463: "413+ 483 556 641+ 718+ 789 864+ 936 1010 1087+ 1159+ 1235+ 1313+",
            508: "413+ 486+ 559+ 641+ 715 789 864+ 936 1010 1087+ 1159+ 1235+ 1312+",
            554: "413+ 640+ 715 789 864+ 936 1010 1084 1159+ 1234+ 1312+",
            597: "641+ 715 789 864+ 936 1013+ 1084 1159+ 1234+ 1312+",
            606: "410",
            645: "409 559+ 640+ 714 792+ 864+ 939+ 1010 1086+ 1159+ 1235+ 1313+",
        }
    ),
}

SPARE = {  # places the drawings' notes call spare: pads only
    "M8123": [(906, 284), (907, 320)],
    "M8142": [(414, 243), (487, 243), (560, 243), (414, 282), (414, 372), (1312, 508), (1313, 645)],
}

# small capacitors that stand by themselves; those of the M8123 otherwise sit at the notched end of a chip
_COL = (524, 598, 676, 757, 831, 905, 978, 1052, 1125, 1197, 1273, 1351)
CAPS = {
    "M8123": [(368, 358), (374, 432), (368, 506), (368, 543)]
    + [(x - n * 1.47 - 2, y) for x, y, n in CHIPS["M8123"] if x > 331 or y == 284],
    "M8142": [(452, y) for y in (243, 282, 327, 372, 418, 463, 508, 554)]
    + [(x, y) for y in (243, 282, 327, 372, 418, 463, 508, 554, 597, 645) for x in _COL if (x, y) not in ((524, 554), (598, 554), (524, 597), (598, 597), (524, 645))]
    + [(906, 243), (893, 282), (893, 327), (893, 372), (525, 554), (451, 615), (471, 615), (500, 615), (451, 645), (467, 645), (522, 645)],
}  # fmt: skip
UPRIGHT = {  # resistors across the rows
    "M8123": [(x, 287) for x in (558, 564, 643, 649)] + [(x, 398) for x in (858, 864, 883, 889)]
    + [(786, 509), (793, 509)] + [(x, y) for x in (448, 454) for y in (664, 694)],
    "M8142": [],
}  # fmt: skip
LYING = {  # resistors along the rows
    "M8123": [],
    "M8142": [(771, 262), (862, 262), (893, 262), (796, 305), (843, 304), (843, 350), (917, 350), (955, 350), (771, 395), (843, 395), (696, 441), (728, 441), (796, 486)]
    + [(493, y) for y in (528, 535, 542, 641, 646, 652, 597)] + [(x, y) for x in (400, 432) for y in (578, 584)] + [(582, 531 + 6.7 * i) for i in range(8)]
    + [(582, y) for y in (597, 603, 610)] + [(550, 603), (550, 610), (532, 616), (429, 626), (631, 574), (770, 574), (631, 616), (631, 623), (663, 623)],
}  # fmt: skip
TANTALUM = {
    "M8123": [(392, 713), (557, 713), (713, 713), (883, 712), (1037, 712), (1205, 711)],
    "M8142": [(486, 678), (609, 675), (663, 675), (823, 678), (996, 678), (1156, 678), (1325, 677)],
}
BIG = {"M8123": [], "M8142": [(493, 577), (576, 619), (706, 623)]}  # power resistor and diodes
CANS = {
    "M8123": [],
    "M8142": [(469, 559, 2.6), (498, 559, 2.6), (462, 591, 2.6), (523, 591, 2.6), (550, 541, 4.4), (550, 574, 4.4)],
}
DELAY = {"M8123": [], "M8142": [(712, 245.5)]}
EYELETS = {"M8123": [(310, 255), (1219, 254)], "M8142": [(530, 213)]}


def place(name, x, y):
    """Place in the drawing -> board frame."""
    x0, y0, s = FRAME[name]
    return (y - y0) * s, (x - x0) * s


def piece(k, name, x0, x1, y0, y1, z=0.95):
    """Part of the picture of a board that lies on its side in the sheet."""
    u0, v0, u1, v1 = k.rects[name][0]
    p = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    n = k._add([(x, y, z) for x, y in p])
    k.poly([n + i for i in range(4)], [(u1 - (u1 - u0) * y / H, v0 + (v1 - v0) * x / W) for x, y in p])


def chip(k, x, y, pins):
    ln = 2.54 * pins / 2 + (1.2 if pins == 14 else 0.2)
    k.bar(x - 3.2, x + 3.2, y - ln / 2, y + ln / 2, 1.4, 4.8, "chip", "z-")
    k.rod((x, y - ln / 2 + 0.7, 4.8), [(0.9, 0), (0.9, 0.06)], "void", "z", 6)  # notch
    u0, v0, u1, v1 = k.rects["legs"][0]
    u1 = u0 + (u1 - u0) * (pins / 2 * 2.54 / 20)
    d = pins / 4 * 2.54
    for s in (-1, 1):
        a, b = x + s * 3.25, x + s * 4.1
        n = k._add([(b, y - d, 0.8), (b, y + d, 0.8), (a, y + d, 3.2), (a, y - d, 3.2)])
        uv = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        i = [0, 1, 2, 3] if s > 0 else [1, 0, 3, 2]
        k.poly([n + j for j in i], [uv[j] for j in i])


def module(k, name):
    pic = "f_" + name
    k.bar(0, BODY, 0, H, -0.8, 0.8, "slate", "z+")
    piece(k, pic, 0, BODY, 0, H, 0.8)
    for a, b in FINGERS:
        k.bar(BODY, 214.5, a, b, -0.75, 0.75, "gold", "x- z+")
        piece(k, pic, BODY, 214.5, a, b, 0.75)
    k.bar(-8, 0.5, 12, H - 12, -1.8, 1.8, "zincbar", "x+")
    for t in TABS:
        k.bar(-13, -2, t - 2, t + 2, -4.4, 8.0, "zincbar", "x+")
        k.bar(-8, -3, t - 7, t + 7, 1.8, 3.2, "zincbar", "z-")
    pb.lever(k, True)
    pb.lever(k, False)

    def at(p):
        return place(name, p[0], p[1])

    for x, y, n in CHIPS[name]:
        if (x, y) not in SPARE[name]:
            chip(k, *at((x, y)), n)
    for p in CAPS[name]:
        x, y = at(p)
        k.bar(x - 3.4, x + 3.4, y - 1.1, y + 1.1, 1.4, 6.6, "orange", "z-")
    for t, axis in ((UPRIGHT, "x"), (LYING, "y")):
        for p in t[name]:
            k.rod((*at(p), 2.2), [(0.8, -3.1), (1.2, -2.6), (1.2, 2.6), (0.8, 3.1)], "resistor", axis, 6)
    for p in TANTALUM[name]:
        k.rod((*at(p), 3.4), [(1.6, -7.4), (2.3, -6.8), (2.3, 6.8), (1.6, 7.4)], "steel", "y", 10)
    for p in BIG[name]:
        k.rod((*at(p), 3.2), [(1.4, -5.2), (2.2, -4.6), (2.2, 4.6), (1.4, 5.2)], "chip", "y", 8)
    for x, y, r in CANS[name]:
        k.rod(
            (*at((x, y)), 0.9), [(r + 0.5, 0.4), (r + 0.5, 1.2), (r, 1.4), (r, 5.6), (r - 0.5, 6.2)], "steel", "z", 12
        )
    for p in DELAY[name]:
        x, y = at(p)
        k.bar(x - 6, x + 6, y - 9.9, y + 9.9, 0.9, 7.5, "chip", "z-")
    for p in EYELETS[name]:
        k.rod((*at(p), 0.8), [(2.6, 0), (2.6, 0.7), (1.3, 0.8), (1.3, 0.1)], "gold", "z", 10)


def face(name, new, mix, tone, k=2.6):
    """Component side: pads and contacts by the drawing, tracks drawn freely between them."""
    im, d = new(W, H, k, tone)
    r = random.Random(int(name[1:]))
    tr, pad, gold = (118, 130, 126), (176, 178, 170), (204, 166, 84)

    def line(pts, a):
        d.line([(x * k, (H - y) * k) for x, y in pts], fill=mix(tone, tr, a), width=1)

    for y in range(4, int(H) - 3, 2):  # long tracks along the board, between the rows
        x = r.uniform(4, 60)
        while x < BODY - 6 and r.random() < 0.8:
            e = min(BODY - 4, x + r.uniform(12, 90))
            line([(x, y), (e, y)], r.uniform(0.15, 0.6))
            x = e + r.uniform(4, 40)
    for x, y, n in CHIPS[name]:
        a, b = place(name, x, y)
        for i in range(n // 2):
            q = b + (i - (n / 2 - 1) / 2) * 2.54
            for s in (-1, 1):
                c = a + s * 3.9
                if r.random() < 0.6:
                    e, f = c + s * r.uniform(1.4, 3.6), q + r.uniform(-30, 30)
                    line([(c, q), (e, q), (e, f)], r.uniform(0.5, 1))
                    d.ellipse([v * k for v in (e - 0.6, H - f - 0.6, e + 0.6, H - f + 0.6)], fill=pad)
                d.ellipse([v * k for v in (c - 0.75, H - q - 0.75, c + 0.75, H - q + 0.75)], fill=pad)
    for a, b in FINGERS:
        for i in range(18):
            y = a + (b - a) * (i + 0.5) / 18
            d.rectangle([v * k for v in (BODY + 5, H - y - 1.0, W, H - y + 1.0)], fill=gold)
            line([(BODY + 5, y), (BODY - 3 - i % 6 * 1.5, y), (BODY - 6 - i % 6 * 1.5, y + 3)], 1)
    return im
