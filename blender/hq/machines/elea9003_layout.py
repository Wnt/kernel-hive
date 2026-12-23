"""Measures and the button tables of the ELEA 9003, for the drawing and for the modelling. Console frame: millimetres from the floor,
x = 0 in the middle of the console, y = 0 where desk and panel meet, front -Y; SHIFT moves the whole exhibit to the museum's origin."""

import math

SHIFT = (1200, -640, 0)
H, W = 1600, 965
T = 18.0  # one tile
JOIN, DESK = 927.0, (-552.0, 865.0)  # height of the desk at the panel; (y, z) of its front edge
EDGE = 106.0  # height of the front edge of the desk
SEAM, BACK, FOOT = 224.0, 568.0, 250.0  # rear edge of the hood, rear of the body, height of the feet
SLOPE = math.atan2(JOIN - DESK[1], -DESK[0])
PANEL = (-360.0, 1544.0, 40, 31)  # left, top, columns, rows
DOOR = (376.0, 970.0, 1560.0)  # half width, bottom and top of the frame round the tiles
KEYS = (20, 14)
KB = (-134.0, -428.0, 198.5)  # rear and front edge of the frame of the desk keyboard along the desk, half its width
CAB = (BACK + 4, BACK + 4 + 1310)  # y of the cabinet behind the console
WING = 308.0  # thickness of a wing
POST = (0.0, 1236.0)
SPAN = 2560.0  # post to post
TAPE = dict(w=552.0, d=700.0, at=(-SPAN, 1236.0))
TYPE = dict(at=(-941.0, -307.0), rz=65.0)


def on_desk(x, s, up=0.0):
    """Point on the desk top: s is measured down the slope from the panel (negative toward the front)."""
    return (x, s * math.cos(SLOPE) - up * math.sin(SLOPE), JOIN + s * math.sin(SLOPE) + up * math.cos(SLOPE))


def tile(c, r):
    """Centre of a tile of the panel, (x, z)."""
    return PANEL[0] + T * (c + 0.5), PANEL[1] - T * (r + 0.5)


def key(c, r):
    """Centre of a tile of the desk keyboard, (x, s)."""
    mid = (KB[0] + KB[1]) / 2
    return T * (c + 0.5 - KEYS[0] / 2), mid + T * (KEYS[1] / 2 - r - 0.5)


# colours of the tiles
WHITE, LIGHT, DARK, GOV, GREEN, BLACK = "#c9c6be", "#a3a19e", "#6f6e6d", "#77777f", "#142724", "#0c0c0e"
CYAN, YELLOW, LIME, GREY, RED = "#56a5b4", "#d2ae0a", "#a5ae1d", "#807e7f", "#571425"


def fields():
    """(first column, first row, columns, rows, colour)"""
    out = [(0, 0, 6, 1, WHITE), (0, 1, 6, 6, DARK), (7, 0, 9, 1, WHITE), (7, 1, 9, 6, LIGHT), (17, 0, 4, 1, WHITE), (17, 1, 4, 6, DARK)]
    out += [(22, 0, 2, 1, WHITE), (22, 1, 2, 6, LIGHT), (25, 0, 1, 1, WHITE), (25, 1, 1, 6, GREY)]
    out += [(0, 7, 8, 1, WHITE), (0, 8, 8, 9, LIGHT), (9, 7, 15, 1, WHITE), (9, 8, 15, 9, GOV), (25, 7, 1, 1, WHITE), (25, 8, 1, 9, LIGHT)]
    out += [(27, 0, 13, 1, WHITE), (27, 1, 13, 4, GREEN), (27, 5, 13, 1, WHITE), (27, 6, 13, 5, GREEN)]
    out += [(27, 12, 13, 5, CYAN), (29, 12, 10, 4, YELLOW), (18, 18, 8, 7, GREY), (18, 25, 8, 1, WHITE), (27, 18, 13, 8, LIME), (0, 27, 40, 4, GREY)]
    for i in range(8):
        out += [(1 + 5 * i, 27, 3, 3, RED), (1 + 5 * i, 30, 3, 1, WHITE)]
    return out


def buttons():
    """{(column, row): (legend, kind)}; kinds: k a lamp cap that is off, d a darker one, y a yellowed one, w a white cap,
    L a lit one, H one lit on a part. The two-letter legends of the first four fields are read from small photos: ESTIMATE."""
    b = {}

    def put(c, r, words, kind="k"):
        for i, s in enumerate(words):
            if s is not None:
                b[c + i, r] = ("" if s == "_" else s, kind)

    acc = ("AM UM Im CF 1A- DM", "CK AC UT AN SA SI", "DI _ OA AM CP RI", "WO Wd W B IC ZA", "TI TS IP +1 DM DA", "TP PC IM PA PT DC")
    for r, s in enumerate(acc):
        put(0, 1 + r, s.split())
    put(7, 1, [f"P{i}" for i in range(9)])
    put(7, 3, ["α", "α2", "α3", "At", "Ay", "r", "λ", "μ", "τ"])
    put(7, 5, ["Ep", "Eo", None, "Pa", "Pe", None, None, "Ir", "ST"])
    for r, s in enumerate(("P RP CI Ea", "Da DC Ch Ca", "Dc DP Ed Eo", "CM IA EI EI", "EB Me SO6 ST", "CS _ FO FA")):
        put(17, 1 + r, s.split())
    for r, s in enumerate(("OM AP", "SL Mo", "CV LX", "Nc Na", "MA A", "SA SAS")):
        put(22, 1 + r, s.split())
    for i in range(5):
        put(25, 2 + i, [("Ta", "Tb", "Tc", "Td", "Te")[i]])
    for c, n in enumerate((7, 7, 7, 7, 8, 6, 4)):
        for r in range(n):
            put(1 + c, 8 + r, ["abcdefkk"[r]])
    for c in range(13):
        for r in range(6 if c in (0, 1, 2, 3, 6, 7, 10, 12) else 4):
            put(10 + c, 8 + r, ["abcdef"[r]])
    for r in range(6):
        put(25, 8 + r, [str(r + 1)])
    for r in range(4):
        put(28, 1 + r, [str(i + 1) for i in range(12)])
    low = ("8 8 8 8 8 RH1 R N1 I E1 A1 IM", "4 4 4 4 4 RH0 L MO V E2 A2 COM", "2 2 2 2 2 P1 T N2 S1 E3 A3 Be", "1 1 1 1 1 P2 O IN Fm E4 A4 AR")
    for r, s in enumerate(low):
        put(28, 6 + r, s.split())
    put(29, 12, ["_"] * 10, "w")
    put(29, 13, [str(i + 1) for i in range(10)], "d")
    put(29, 14, [str(i + 11) for i in range(10)], "d")
    put(29, 15, ["_"] * 10, "w")
    for r in range(6):
        put(18, 18 + r, ["abcdef"[r]] * 8)
    put(18, 25, [f"P{8 - i}" for i in range(8)], "y")
    for r, s in enumerate(("UA", "N", "ROL", "DO", "ORD", "E")):
        put(28, 19 + r, [s])
        put(30, 19 + r, [str(i) for i in range(10)] if r < 3 else ["_"] * 10)
    for i in range(8):
        c = 1 + 5 * i
        put(c, 29, ["SI", None, "NO"], "w")
        put(c, 27, ["_", None, "_"] if i == 2 else [None, "_"])
    put(9, 27, ["P", "I"])
    put(9, 28, ["A", "_"])
    lit = [(2, 1), (4, 1), (0, 3), (4, 3), (0, 4), (0, 5), (4, 5), (7, 1), (17, 4), (22, 2), (25, 2), (25, 4), (25, 6), (7, 8), (15, 8), (14, 10), (14, 11)]
    lit += [(15, 11), (17, 11)] + [(28 + i, 4) for i in range(12)] + [(36, 7), (38, 7), (39, 8), (2, 27), (7, 27), (10, 28), (11, 27), (22 - 5, 27)]
    for at in lit:
        b[at] = (b[at][0], "L")
    for at in ((13, 11), (13, 27)):
        b[at] = (b[at][0], "H")
    for at in ((32, 2), (31, 3), (38, 3), (20, 20), (32, 20), (5, 14), (17, 5), (22, 5), (35, 21), (30, 7)):
        b[at] = (b[at][0], "d")
    for at in ((18, 18), (28, 9), (29, 8), (30, 1), (20, 19), (5, 15), (1, 14), (3, 14)):
        b[at] = (b[at][0], "y")
    return b


SYMBOLS = ("0123456789~+#/-÷", "ØABCDEFGHIδ=α%,γ", "ƐJKLMNOPQR*(β$ηπ", "·STUVWXYZ'Θ|)?&⌧")
LILAC, KLIME, CREAM, ORANGE, KCYAN, KGREY, TEAL = "#b9bccb", "#c3c234", "#d9d3bd", "#dc9d73", "#6db6b8", "#77797c", "#1d5650"
CLEAR = "#a39c8e"  # the light tiles under the character keys


def key_fields():
    out = [(0, 0, 10, 3, LILAC), (10, 0, 10, 3, KLIME), (0, 3, 20, 1, CREAM), (0, 4, 10, 3, ORANGE), (10, 4, 10, 3, KCYAN), (0, 7, 20, 7, KGREY)]
    out += [(1, 8, 2, 1, CLEAR), (4, 8, 4, 1, "#17393a"), (9, 8, 2, 1, CLEAR), (13, 8, 1, 1, "#2c4442"), (18, 8, 1, 1, CLEAR), (1, 10, 16, 4, CLEAR)]
    return out + [(18, 10, 1, 1, "#6d2438"), (18, 12, 1, 1, "#c3bd25"), (0, 13, 1, 1, TEAL), (19, 13, 1, 1, TEAL)]


def key_buttons():
    b = {}
    for r, kind in ((0, "o"), (1, "w"), (4, "g"), (5, "w")):
        for c in range(8):
            b[1 + c, r] = b[11 + c, r] = ("", kind)
    b[18, 5] = ("SGUN", "w")
    for c, s in ((1, "p8"), (2, "P7"), (4, "p6"), (5, "p5"), (6, "p4"), (7, "P3"), (9, "p2"), (10, "P1"), (13, "BL"), (18, "SGL")):
        b[c, 8] = (s, "w")
    for r, row in enumerate(SYMBOLS):
        for c, s in enumerate(row):
            b[1 + c, 10 + r] = ("" if (c, r) == (0, 1) else s, "w")
    b[18, 10], b[18, 12] = ("SG", "w"), ("VIA", "w")
    return b
