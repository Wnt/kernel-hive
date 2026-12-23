"""Wordmarks and small symbols of the ThinkPad X200, drawn with Pillow in millimetres.

"lenovo" is a traced outline (thousandths of its width), taken from a square-on photo of the same mark on a
Lenovo charger label. "ThinkPad" is built stroke by stroke from the letter places measured on the palm-rest badge.
"""

import math

import art

from machines.xpst_art import Sheet

WHITE = (222, 224, 222)
# x 0..1000, y up from the base line negative; the first list of a letter is its outline, the second its eye
LENOVO = [
    ([(57, -174), (104, -173), (107, -171), (107, -167), (94, -126), (83, -80), (78, -65), (64, -16), (63, -13), (60, -11), (56, -10), (6, -11),
      (2, -11), (0, -13), (0, -16), (7, -41), (12, -62), (24, -102), (32, -135), (38, -156), (42, -171), (45, -174)], None),
    ([(189, -123), (210, -122), (226, -120), (237, -117), (250, -111), (259, -104), (262, -98), (266, -86), (265, -75), (262, -70), (257, -68),
      (151, -43), (148, -40), (148, -37), (150, -35), (154, -31), (160, -28), (183, -27), (208, -32), (231, -41), (237, -43), (239, -41),
      (238, -38), (231, -21), (227, -16), (212, -11), (191, -8), (167, -6), (144, -6), (129, -8), (116, -11), (107, -15), (100, -19), (93, -26),
      (89, -33), (87, -42), (89, -57), (93, -73), (100, -85), (105, -92), (111, -98), (121, -105), (136, -113), (150, -117), (167, -121)],
     [(183, -104), (196, -103), (205, -99), (209, -92), (210, -84), (208, -82), (204, -79), (170, -62), (156, -54), (154, -54), (152, -55),
      (152, -58), (159, -84), (164, -94), (168, -98), (176, -102)]),
    ([(357, -121), (394, -121), (417, -118), (430, -115), (437, -112), (447, -106), (450, -102), (452, -99), (452, -91), (435, -33), (429, -11),
      (427, -9), (423, -7), (367, -8), (364, -9), (363, -13), (364, -19), (371, -37), (374, -53), (384, -86), (384, -91), (383, -94), (379, -97),
      (373, -100), (355, -101), (352, -100), (350, -97), (336, -55), (327, -20), (324, -13), (322, -9), (319, -8), (286, -8), (261, -9), (260, -10),
      (259, -13), (267, -40), (270, -56), (282, -92), (285, -105), (288, -112), (295, -115), (310, -117), (335, -120)], None),
    ([(546, -120), (584, -119), (597, -118), (612, -114), (624, -108), (633, -101), (640, -88), (642, -83), (640, -66), (638, -57), (632, -45),
      (621, -31), (605, -20), (585, -11), (566, -5), (547, -3), (512, -3), (492, -6), (481, -9), (470, -14), (461, -21), (457, -26), (453, -33),
      (451, -42), (451, -50), (454, -63), (461, -79), (466, -85), (480, -99), (493, -107), (510, -113), (529, -118)],
     [(554, -99), (563, -97), (569, -94), (571, -90), (573, -79), (571, -67), (567, -51), (558, -33), (554, -29), (547, -25), (539, -24),
      (531, -24), (525, -28), (522, -31), (519, -37), (520, -51), (524, -70), (533, -88), (542, -96)]),
    ([(650, -116), (703, -116), (706, -114), (709, -105), (714, -49), (715, -45), (717, -43), (719, -43), (721, -46), (729, -59), (760, -105),
      (763, -111), (768, -115), (777, -116), (828, -115), (830, -113), (829, -110), (813, -87), (796, -62), (790, -51), (757, -6), (750, -4),
      (664, -5), (660, -6), (659, -8), (657, -17), (649, -94), (647, -110), (647, -115)], None),
    ([(904, -119), (928, -119), (946, -117), (962, -114), (974, -110), (984, -103), (994, -94), (999, -83), (1000, -73), (996, -57), (989, -41),
      (979, -30), (968, -21), (955, -13), (938, -7), (921, -3), (902, -1), (869, 0), (848, -3), (832, -8), (821, -14), (813, -22), (807, -33),
      (806, -45), (809, -59), (815, -73), (823, -84), (836, -97), (854, -107), (868, -112), (883, -116)],
     [(910, -96), (919, -95), (925, -92), (930, -82), (930, -71), (923, -46), (917, -34), (914, -30), (907, -24), (900, -22), (887, -22),
      (881, -24), (878, -28), (876, -35), (876, -46), (881, -67), (884, -76), (889, -83), (898, -93), (904, -95)]),
]  # fmt: skip


def clear(w, h, k, ink=WHITE):
    return Sheet(w, h, k, (*ink[:3], 0))


def lenovo(s, x, y, w, ink=WHITE, hole=None):
    """The mark `w` mm wide, its base line at y. The photo's own slope (11 in 1000) is taken out."""
    k = w / 1000

    def pts(p):
        return [(x + a * k, y + (b + 11 * (1 - a / 1000)) * k) for a, b in p]

    for out, eye in LENOVO:
        s.poly(pts(out), ink)
        if eye:
            s.poly(pts(eye), hole if hole is not None else (*ink[:3], 0))


TP = 1000 / 364  # width over height of "ThinkPad" without its dot


def thinkpad(s, x, y, w, ink=WHITE, red=(206, 34, 38), bg=None):
    """x, y: top left of the T, w: width in mm. Strokes in thousandths of the width."""
    k = w / 1000
    bg = bg if bg is not None else (*ink[:3], 0)

    def r(x0, y0, x1, y1, c=None, rad=0):
        s.rect(x + x0 * k, y + y0 * k, x + x1 * k, y + y1 * k, ink if c is None else c, r=rad * k)

    def p(*q):
        s.poly([(x + a * k, y + b * k) for a, b in q], ink)

    def corner(x0, y0, rad, right=True, top=True):
        """Quarter-round an outer corner."""
        cx = x0 - rad if right else x0 + rad
        cy = y0 + rad if top else y0 - rad
        n = [
            (cx + rad * math.cos(a) * (1 if right else -1), cy - rad * math.sin(a) * (1 if top else -1))
            for a in (i * math.pi / 16 for i in range(9))
        ]
        s.poly([(x + a * k, y + b * k) for a, b in [(x0, y0), *n]], bg)

    H, X, S = 364, 72, 51  # base line, x-height line, stem
    r(0, 0, 144, 48)
    r(47, 0, 98, H)
    r(152, 0, 152 + S, H)  # h
    r(152, X, 278, H)
    corner(278, X, 34)
    r(152 + S, X + 46, 278 - S, H, bg, 6)
    r(152 + S, X + 80, 278 - S, H + 2, bg)
    r(152 + S, X - 2, 152 + S + 16, X + 14, bg)
    r(293, X + 4, 293 + S, H)  # i
    r(364, X + 4, 490, H)  # n
    corner(490, X + 4, 34)
    r(364 + S, X + 46, 490 - S, H, bg, 6)
    r(364 + S, X + 80, 490 - S, H + 2, bg)
    r(502, 0, 502 + S, H)  # k
    p((502 + S - 2, 208), (566, X + 4), (622, X + 4), (582, 190), (628, H), (572, H), (502 + S - 2, 276))
    r(637, 0, 637 + 118, 208)  # P
    corner(755, 0, 36)
    corner(755, 208, 36, True, False)
    r(637, 150, 637 + S, H)
    r(637 + S, 46, 755 - 50, 162, bg, 5)
    r(760, X, 872, 150)  # a: hook, bowl and stem
    corner(872, X, 34)
    corner(760, X, 34, False)
    r(760, 176, 872, H + 4)
    corner(760, 176, 26, False)
    corner(760, H + 4, 26, False, False)
    r(872 - S, 130, 872, H)
    r(760, 151, 814, 176, bg)
    r(810, 116, 872 - S, 200, bg)
    r(808, 218, 872 - S, H - 34, bg, 3)
    r(884, X, 1000, H + 4)  # d
    corner(884, X, 34, False)
    corner(884, H + 4, 34, False, False)
    r(1000 - S, 0, 1000, H)
    r(1000 - S - 18, X - 2, 1000 - S, X + 10, bg)
    r(1000 - S - 14, X + 46, 1000 - S, H - 34, bg, 4)
    r(1000 - S - 14, H, 1000 - S, H + 6, bg)
    s.oval(x + 318 * k, y + 5 * k, 40 * k, ink=red)


# --- symbols: (x, y) is the middle, `q` the size in mm -------------------------------------------------


def usb(s, x, y, q, c):
    k = q / 5
    s.line([(x - 2.4 * k, y), (x + 2.0 * k, y)], 0.34 * k, c)
    s.oval(x - 2.1 * k, y, 0.62 * k, ink=c)
    s.poly([(x + 2.6 * k, y), (x + 1.6 * k, y - 0.5 * k), (x + 1.6 * k, y + 0.5 * k)], c)
    s.line([(x - 1.0 * k, y), (x - 0.1 * k, y - 1.05 * k), (x + 0.7 * k, y - 1.05 * k)], 0.3 * k, c)
    s.oval(x + 0.9 * k, y - 1.05 * k, 0.42 * k, ink=c)
    s.line([(x - 0.3 * k, y), (x + 0.6 * k, y + 1.0 * k), (x + 1.2 * k, y + 1.0 * k)], 0.3 * k, c)
    s.rect(x + 1.1 * k, y + 0.62 * k, x + 1.9 * k, y + 1.4 * k, c)


def screen(s, x, y, q, c):
    k = q / 4
    s.rect(x - 1.5 * k, y - 1.15 * k, x + 1.5 * k, y + 1.15 * k, t=0.34 * k, line=c, r=0.4 * k)
    for f in (-1, 1):
        s.line([(x + f * 1.95 * k, y - 0.7 * k), (x + f * 1.95 * k, y + 0.7 * k)], 0.3 * k, c)


def network(s, x, y, q, c):
    k = q / 4
    s.rect(x - 0.6 * k, y - 1.7 * k, x + 0.6 * k, y - 0.7 * k, c)
    s.rect(x - 1.8 * k, y + 0.6 * k, x - 0.5 * k, y + 1.7 * k, c)
    s.rect(x + 0.5 * k, y + 0.6 * k, x + 1.8 * k, y + 1.7 * k, c)
    s.line([(x, y - 0.8 * k), (x, y)], 0.26 * k, c)
    s.line(
        [(x - 1.15 * k, y + 0.7 * k), (x - 1.15 * k, y), (x + 1.15 * k, y), (x + 1.15 * k, y + 0.7 * k)], 0.26 * k, c
    )


def smartcard(s, x, y, q, c):
    k = q / 3
    s.rect(x - 1.0 * k, y - 1.4 * k, x + 1.0 * k, y + 1.4 * k, t=0.26 * k, line=c, r=0.25 * k)
    s.rect(x - 0.5 * k, y + 0.0 * k, x + 0.5 * k, y + 0.95 * k, c)


def headphones(s, x, y, q, c):
    k = q / 4
    s.arc(x, y - 0.1 * k, 1.35 * k, 160, 380, 0.34 * k, c, 1.6 * k)
    s.rect(x - 1.55 * k, y + 0.2 * k, x - 0.75 * k, y + 1.6 * k, c, r=0.3 * k)
    s.rect(x + 0.75 * k, y + 0.2 * k, x + 1.55 * k, y + 1.6 * k, c, r=0.3 * k)


def microphone(s, x, y, q, c):
    k = q / 4
    s.line([(x - 0.6 * k, y - 0.6 * k), (x + 1.6 * k, y + 1.6 * k)], 0.5 * k, c)
    s.oval(x - 0.95 * k, y - 0.95 * k, 0.78 * k, ink=c)


def modem(s, x, y, q, c):
    k = q / 4
    s.arc(x, y - 0.1 * k, 1.5 * k, 185, 355, 0.75 * k, c, 1.3 * k)
    s.rect(x - 1.8 * k, y - 0.5 * k, x - 0.8 * k, y + 0.15 * k, c)
    s.rect(x + 0.8 * k, y - 0.5 * k, x + 1.8 * k, y + 0.15 * k, c)
    z = [(-1.7, 1.2), (-1.0, 1.2), (-0.7, 0.7), (-0.35, 1.8), (0, 0.6), (0.35, 1.8), (0.7, 0.7), (1.0, 1.2), (1.7, 1.2)]
    s.line([(x + a * k, y + b * k) for a, b in z], 0.24 * k, c)


def lock(s, x, y, q, c):
    k = q / 4
    s.arc(x, y - 0.7 * k, 0.75 * k, 170, 370, 0.3 * k, c)
    s.rect(x - 1.1 * k, y - 0.5 * k, x + 1.1 * k, y + 1.5 * k, c, r=0.2 * k)
    s.rect(x - 0.18 * k, y + 0.2 * k, x + 0.18 * k, y + 0.9 * k, (0, 0, 0, 0))


def polarity(s, x, y, q, c):
    k = q / 9
    for f in (-1, 1):
        s.oval(x + f * 3.4 * k, y, 1.1 * k, t=0.3 * k, line=c)
        s.line([(x + f * 3.4 * k - 0.6 * k, y), (x + f * 3.4 * k + 0.6 * k, y)], 0.26 * k, c)
    s.line([(x + 3.4 * k, y - 0.6 * k), (x + 3.4 * k, y + 0.6 * k)], 0.26 * k, c)
    s.arc(x, y, 1.35 * k, 40, 320, 0.36 * k, c)
    s.oval(x, y, 0.6 * k, ink=c)
    s.line([(x - 2.3 * k, y), (x, y)], 0.26 * k, c)
    s.line([(x + 1.3 * k, y), (x + 2.3 * k, y)], 0.26 * k, c)


def antenna(s, x, y, q, c):
    k = q / 3
    s.poly([(x - 0.55 * k, y + 1.4 * k), (x + 0.55 * k, y + 1.4 * k), (x, y - 0.5 * k)], c)
    for r in (0.8, 1.45):
        s.arc(x, y - 0.6 * k, r * k, -48, 48, 0.24 * k, c)
        s.arc(x, y - 0.6 * k, r * k, 132, 228, 0.24 * k, c)


def bluetooth(s, x, y, q, c):
    k = q / 3
    s.oval(x, y, 0.85 * k, 1.35 * k, t=0.24 * k, line=c)
    s.line(
        [
            (x - 0.4 * k, y - 0.45 * k),
            (x + 0.35 * k, y + 0.35 * k),
            (x, y + 0.75 * k),
            (x, y - 0.75 * k),
            (x + 0.35 * k, y - 0.35 * k),
            (x - 0.4 * k, y + 0.45 * k),
        ],
        0.17 * k,
        c,
    )


def mast(s, x, y, q, c):
    k = q / 3
    s.line([(x, y + 1.3 * k), (x, y - 1.2 * k)], 0.26 * k, c)
    s.line([(x - 1.0 * k, y - 1.2 * k), (x, y - 0.1 * k), (x + 1.0 * k, y - 1.2 * k)], 0.24 * k, c)


def padlock(s, x, y, q, c, letter):
    """The keyboard-lock symbol: a house-shaped lock with a figure 1 or an A in it."""
    k = q / 3
    s.line(
        [
            (x - 1.0 * k, y + 1.25 * k),
            (x - 1.0 * k, y - 0.2 * k),
            (x, y - 1.3 * k),
            (x + 1.0 * k, y - 0.2 * k),
            (x + 1.0 * k, y + 1.25 * k),
            (x - 1.0 * k, y + 1.25 * k),
        ],
        0.24 * k,
        c,
    )
    s.text(x, y + 0.98 * k, 2.0 * k, letter, "Nimbus Sans:bold", c, "ms")


def disk(s, x, y, q, c):
    k = q / 3
    s.rect(x - 1.2 * k, y - 1.2 * k, x + 0.6 * k, y + 1.2 * k, t=0.24 * k, line=c, r=0.5 * k)
    s.line([(x - 1.2 * k, y - 0.5 * k), (x + 0.6 * k, y - 0.5 * k)], 0.2 * k, c)
    s.poly([(x + 1.6 * k, y + 0.3 * k), (x + 0.8 * k, y - 0.3 * k), (x + 0.8 * k, y + 0.9 * k)], c)
    s.line([(x - 0.3 * k, y + 0.3 * k), (x + 1.0 * k, y + 0.3 * k)], 0.24 * k, c)


def power(s, x, y, q, c):
    k = q / 3
    s.oval(x, y, 1.2 * k, t=0.26 * k, line=c)
    s.line(
        [
            (x + 0.35 * k, y - 0.95 * k),
            (x - 0.45 * k, y + 0.1 * k),
            (x + 0.45 * k, y - 0.1 * k),
            (x - 0.35 * k, y + 0.95 * k),
        ],
        0.3 * k,
        c,
    )


def battery(s, x, y, q, c):
    k = q / 3
    s.rect(x - 1.6 * k, y - 0.85 * k, x + 1.2 * k, y + 0.85 * k, t=0.28 * k, line=c, r=0.15 * k)
    s.rect(x + 1.2 * k, y - 0.4 * k, x + 1.6 * k, y + 0.4 * k, c)
    s.line([(x - 0.7 * k, y), (x + 0.9 * k, y)], 0.26 * k, c)
    s.line([(x + 0.4 * k, y - 0.45 * k), (x + 0.4 * k, y + 0.45 * k)], 0.26 * k, c)


def mains(s, x, y, q, c):
    k = q / 3
    s.arc(x, y, 1.0 * k, 90, 270, 0.3 * k, c)
    s.line([(x, y - 1.0 * k), (x + 0.6 * k, y - 1.0 * k), (x + 0.6 * k, y + 1.0 * k), (x, y + 1.0 * k)], 0.3 * k, c)
    for f in (-1, 1):
        s.line([(x + 0.6 * k, y + f * 0.5 * k), (x + 1.4 * k, y + f * 0.5 * k)], 0.28 * k, c)
    s.line([(x - 1.8 * k, y), (x - 1.0 * k, y)], 0.3 * k, c)


def moon(s, x, y, q, c):
    k = q / 3
    a = [(1.15 * math.cos(t), 1.15 * math.sin(t)) for t in (math.radians(30 + 240 * i / 14) for i in range(15))]
    b = [
        (0.62 + 0.95 * math.cos(t), -0.45 + 0.95 * math.sin(t))
        for t in (math.radians(232 - 168 * i / 14) for i in range(15))
    ]
    s.poly([(x + p * k, y + r * k) for p, r in a + b], c)


def laptop(s, x, y, q, c, fill=True):
    k = q / 4
    s.rect(x - 1.3 * k, y - 1.3 * k, x + 1.3 * k, y + 0.5 * k, c if fill else None, 0.24 * k, c)
    s.poly(
        [
            (x - 1.5 * k, y + 0.75 * k),
            (x + 1.5 * k, y + 0.75 * k),
            (x + 1.95 * k, y + 1.4 * k),
            (x - 1.95 * k, y + 1.4 * k),
        ],
        c,
    )


def waves(s, x, y, q, c):
    k = q / 6
    laptop(s, x, y, q * 0.62, c)
    for r in (2.1, 2.9):
        s.arc(x, y, r * k, -40, 40, 0.3 * k, c)
        s.arc(x, y, r * k, 140, 220, 0.3 * k, c)


def speaker(s, x, y, q, c, way):
    """Outlined loudspeaker with a slash, a down or an up wedge."""
    k = q / 3
    s.line(
        [
            (x - 1.3 * k, y - 0.4 * k),
            (x - 0.7 * k, y - 0.4 * k),
            (x + 0.1 * k, y - 1.1 * k),
            (x + 0.1 * k, y + 1.1 * k),
            (x - 0.7 * k, y + 0.4 * k),
            (x - 1.3 * k, y + 0.4 * k),
            (x - 1.3 * k, y - 0.4 * k),
        ],
        0.26 * k,
        c,
    )
    if way == "mute":
        s.line([(x + 0.9 * k, y - 1.2 * k), (x - 1.2 * k, y + 1.2 * k)], 0.26 * k, c)
    else:
        f = 1 if way == "down" else -1
        s.poly([(x + 0.5 * k, y - f * 0.6 * k), (x + 1.7 * k, y - f * 0.6 * k), (x + 1.1 * k, y + f * 0.6 * k)], c)


def onoff(s, x, y, q, c):
    k = q / 3
    s.arc(x, y + 0.1 * k, 1.0 * k, -55, 235, 0.3 * k, c)
    s.line([(x, y - 1.3 * k), (x, y + 0.1 * k)], 0.3 * k, c)


__all__ = ["Sheet", "art", "clear", "lenovo", "thinkpad"]
