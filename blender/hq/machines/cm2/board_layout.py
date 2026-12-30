"""Where every part of the CM-2's two kinds of board sits. The processor board is read from a photo from straight above
(`trmm-36604998476.jpg`), in its pixels; `place` turns them into millimetres from the lower left corner of the board, x along the lamps
and y from the lamps to the backplane. Of the sequencer board only what a photo between the boards shows is read; the rest is an ESTIMATE."""

W, D = 466.0, 402.0
PX = 2.06  # pixels of the photo a millimetre
X0, Y0 = 28.0, 858.0


def place(x, y, w, h):
    """Upper left corner and size in the photo -> (middle x, middle y, width, depth) in mm."""
    return (x + w / 2 - X0) / PX, (Y0 - y - h / 2) / PX, w / PX, h / PX


# groups of four processor chips, two floating point pairs and two memory cards: column, top of the ceramic chips, of the processor
# chips and of the memory cards. The middle column has its order turned over.
COLS = (73, 370, 658)
GROUPS = (
    (0, 187, 265, 338), (0, 398, 475, 547), (0, 610, 688, 760),
    (1, 321, 251, 208), (1, 530, 460, 418), (1, 738, 670, 628),
    (2, 398, 475, 548), (2, 604, 682, 757),
)  # fmt: skip
CERAMIC, CERAMIC_STEP = 71, 74  # pixels
SOCKET, SOCKET_STEP = 62, 64.5
LIFTED = 4  # the group whose parts are lifted off


def logic():
    """The logic chips: (label, x, y, w, h) in pixels of the photo."""
    out = []
    for r, y in enumerate((82, 108, 133, 166)):
        for c in range(8):
            if r == 3 and c > 3:
                continue
            out.append(("am29833", 76 + 73 * c + (5 if c > 3 else 0), y, 64, 14))
    for col, _, vlsi, cards in GROUPS:
        x = COLS[col]
        y = cards - 21 if col == 1 else cards + 39
        for c, w in enumerate((62, 62, 62, 62)):
            out.append(("als841" if c < 2 else "pal20", x + 8 + 74 * c, y, w, 14))
        out.append(("als841v", x + 270, vlsi + 4, 14, 54))
    # the block of drivers and clocks at the corner; read from the enlarged photo, four pixels of it to one
    rows = {
        0: ((255, "am29833"), (340, "am29833"), (425, "am29821"), (510, "am29821"), (595, "am29821"), (675, "pal20"), (945, "am29821"), (1027, "pal20"), (1110, "am29827"), (1240, "am29833")),
        1: ((255, "am29833"), (340, "am29821"), (425, "am29821"), (510, "am29821"), (595, "am29833"), (675, "am29833"), (765, "als841"), (845, "als841"), (1110, "am29821"), (1240, "am29833"), (1335, "am29821")),
        2: ((400, "am29833"), (487, "am29833"), (595, "am29821"), (675, "am29833"), (765, "als841"), (845, "als841"), (945, "am29821"), (1030, "pal20"), (1110, "am29821"), (1240, "am29833"), (1335, "pldc"), (1417, "pldc"), (1500, "pldc")),
        3: ((400, "am29833"), (490, "am29833"), (595, "am29821"), (675, "am29833"), (765, "am29821"), (985, "am29827"), (1110, "am29821"), (1240, "am29833"), (1335, "pldc"), (1417, "pldc"), (1500, "blank")),
    }  # fmt: skip
    for c, row in rows.items():
        x = (97, 380, 655, 945)[c]
        for y, name in row:
            out.append((name, 640 + (x + 2) / 4, y / 4, 63, 14))
    for name, x, y, w in (("small", 145, 762, 48), ("small", 157, 862, 38), ("small", 1040, 322, 36), ("small", 410, 945, 48), ("small", 410, 1030, 48), ("small", 97, 1335, 36)):  # fmt: skip
        out.append((name, 640 + x / 4, y / 4, w, 14))
    return out


WIDE = (("wide", 811, 61, 74, 28), ("rom", 868, 209, 74, 28))
DELAY = (736, 350, 40, 20)


def packs():
    """Yellow resistor packs that stand on their pins: (x, y, w, h)."""
    out = [(75 + 72.4 * c, 59 + 6.5 * r, 69, 4) for r in range(3) for c in range(8)]
    out += [(76 + 73 * c + (5 if c > 3 else 0), y, 60, 4) for y in (100, 126, 152) for c in range(8)]
    out += [(640 + x / 4, y / 4, w / 4, 4) for x, y, w in (
        (680, 562, 200), (960, 562, 210), (140, 830, 200), (370, 914, 220), (650, 910, 210), (200, 1184, 205), (410, 1184, 195),
        (640, 1184, 200), (855, 1181, 210), (100, 1207, 200), (302, 1207, 205), (512, 1207, 200), (715, 1202, 200), (990, 1202, 200),
        (97, 1304, 200), (390, 1304, 200), (657, 1304, 200), (945, 1304, 200), (100, 1560, 200))]  # fmt: skip
    out += [
        (COLS[c] + 6 + 74 * k, (cards - 28 if c == 1 else cards + 55), 60, 3)
        for c, _, _, cards in GROUPS
        for k in (0, 2)
    ]
    return out


def beads():
    """Small yellow capacitors that stand between the ends of the chips: (x, y)."""
    out = [(147 + 73 * c + (4 if c > 3 else 0), y) for y in (89, 115, 140) for c in range(8)]
    out += [(640 + x / 4, y / 4) for x in (75, 366) for y in (282, 370, 455, 540, 625, 705)]
    out += [(640 + x / 4, y / 4) for x in (922,) for y in (425, 512, 612, 700, 785, 1135, 1260, 1365, 1445, 1530)]
    out += [(640 + x / 4, y / 4) for x, y in ((366, 1260), (366, 1365), (366, 1445), (366, 1530), (390, 975), (388, 1052), (322, 890), (1172, 1010), (1000, 345))]  # fmt: skip
    return out


CANS = ((664, 197), (663, 222))  # round metal cans
AXIAL = (
    (362, 340, 34),
    (362, 552, 34),
    (362, 765, 34),
    (646, 218, 34),
    (646, 428, 34),
    (646, 640, 34),
    (931, 552, 30),
    (931, 758, 30),
)
EDGE_CAPS = tuple(130 + 47.6 * i for i in range(15) if i not in (4, 9))  # silver capacitors along both long edges: y
RODS = (63, 955)  # black rods along both edges: x
CLAMPS = (94, 321, 535, 762)
ROD_R = 2.9
PINS = 52  # visible pins of one of the three connectors
CONNECTORS = tuple((i - 1) * 146.5 for i in range(3))  # middles, from the middle of the board

# sequencer: s = mm from the top of the row of lamps along the front edge, read from `trmm-33337079670.jpg` and `trmm-32878843504.jpg`
SEQ_PACKS = tuple(5 + 28.8 * i for i in range(8)) + (298.0, 322.0)
SEQ_CARDS = tuple(q + d for q in (38 + 28.8 * i for i in range(7)) for d in (0.0, 13.5))
SEQ_CARD = (62.0, 5)  # length into the depth, memory chips on each


def sequencer_logic():
    """ESTIMATE: rows of the logic chips like those of the processor board, unmarked, in the room behind the memory cards. (x, y, label), mm."""
    out = []
    for r in range(17):
        for c in range(12):
            x, y = 38 + 35.6 * c, 368 - 19.2 * r
            behind = y > 126 if x < 268 else y > 60
            if behind and not (c in (4, 5, 6, 7) and r in (5, 6, 7, 8)):
                out.append((x, y, "blank"))
    return out


SEQ_GRIDS = tuple((203 + 41.5 * i, 240) for i in range(3))  # ESTIMATE: three large chips
