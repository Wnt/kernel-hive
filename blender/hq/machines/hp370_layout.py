"""Sizes and places of the HP 9000 Model 370 desk set, in millimetres. Sources: hp370.sources.md.

Every unit is built round its own origin (middle of its width and depth, foot at z = 0, front to -y) and put on the desk by its
`AT`. The rear of the computer was measured from a square photo; `px` and `pz` turn its pixels into the unit's millimetres.
"""

import keyboard as kb

U = kb.U

# computer: 325 x 376 x 130, service manual table 1-3
W, D, H = 325.0, 376.0, 130.0
F, B = -D / 2, D / 2
Z0, Z1 = 6.5, 129.5  # bezel
BZ = 20.0  # its depth
FIN, FINS, PITCH, FINH = 114.6, 19, 5.26, 3.0  # top of the first fin, how many, pitch, height
YP = B - 4.5  # face of the rear plates
SPU_AT = (246.0, 14.0, 132.0)

# disc drive HP 7958A: 325 x 285 x 132, owner's manual
DD, DH = 285.0, 132.0
DISK_AT = (246.0, 14.0 - (D - DD) / 2, 0.0)

# monitor HP 98752A
MW, MH, MB = 480.0, 392.0, 100.0  # bezel housing
CW, CH, CD = 408.0, 334.0, 362.0  # cabinet behind it
MZ, CZ = 32.0, 64.0  # their undersides
MF = -219.0  # front of the bezel in the middle
BOW = 25.0  # how far its ends lie behind the middle
GLASS = (400.0, 291.0)
GZ = MZ + MH / 2  # middle of the glass
RASTER = (352.0, 281.6)
MON_AT = (-190.0, 40.0, 0.0)

# keyboard HP 46021A
KW, KD = 448.0, 216.0
KX, KY = -KW / 2 + 17.0, -KD / 2 + 153.4  # left end and top of the row of function keys
ANG = 5.2
RIDGE = -KD / 2 + 160.0
KBD_AT = (-190.0, -318.0, 0.0)

# mouse HP 46060A and extension module HP 46081A
MUW, MUL = 65.0, 103.0
MOUSE_AT, MOUSE_TURN = (108.0, -362.0, 0.0), -6.0
BOX = (87.0, 62.0, 24.0)
BOX_AT = (128.0, -252.0, 0.0)


def px(x):
    """x of a pixel of the rear photo; the viewer's left is +x."""
    return W / 2 - (x - 200) / 4.83


def pz(y):
    return 129.9 - (y - 70) / 4.83


def deck(y):
    """Height of the keyboard's top at y."""
    return 13.0 + (y + KD / 2) * 0.091


M, T = "m", "t"  # maroon, teal


def keys():
    """The US layout of the 46021A. Items: (kind, x, y, size, (text, colour)) with y at the foot of the first line."""
    out = []

    def add(x, y, w, tone, items=(), h=1.0, row=2, notch=None):
        its = [("fn", 0, 0, 1, i) for i in items]
        out.append(kb.Key(x * U, y * U, w * U, h * U, its, tone, row, 0.9, notch))

    def two(a, b):
        return [(1.6, 3.9, 2.9, a, M), (1.6, 9.0, 2.9, b, M)]

    def word(s, c=M, y=2.8):
        return [(1.4, y, 1.75, s, c, 1)]

    y = 0
    add(0, y, 1, "w", [*word("Reset", T), *word("Break", M, 8.4)], row=1)
    add(1, y, 1, "w", word("Stop"), row=1)
    for i in range(8):
        add(2.5 + 1.25 * i + (2 if i > 3 else 0), y, 1.25, "f", [(1.4, 3.0, 1.9, f"f{i + 1}", M, 2)], row=1)
    add(7.5, y, 1, "w", word("Menu"), row=1)
    add(8.5, y, 1, "w", [*word("User", T), *word("System", M, 8.4)], row=1)
    add(15, y, 1, "w", word("Clear\nline"), row=1)
    add(16, y, 1, "w", word("Clear\ndisplay"), row=1)
    for i in range(4):
        add(17.75 + i, y, 1, "w", row=1)
    y = 2
    add(0, y, 1.25, "a", two("~", "`"), row=1)
    for i, (a, b) in enumerate(zip("!@#$%^&*()_+", "1234567890-=", strict=True)):
        add(1.25 + i, y, 1, "a", two(a, b), row=1)
    add(13.25, y, 1.75, "a", word("Back\nspace"), row=1)
    for i, s in enumerate(("Insert\nline", "Delete\nline")):
        add(15 + i, y, 1, "w", word(s), row=1)
    for i, s in enumerate("*/+-"):
        add(17.75 + i, y, 1, "w", [(4.6, 5.2, 3.4, s, M)], row=1)
    y = 3
    tab = [(1.4, 2.0, 1.6, "tabl", T), (1.4, 4.6, 1.75, "Tab", M, 1), (1.4, 6.6, 1.6, "tabr", M)]
    add(0, y, 1.75, "a", tab)
    for i, s in enumerate("QWERTYUIOP"):
        add(1.75 + i, y, 1, "a", [(1.6, 4.4, 3.4, s, M)])
    for i, (a, b) in enumerate(("{[", "}]")):
        add(11.75 + i, y, 1, "a", two(a, b))
    add(13.75, y, 1.25, "a", two("\u00a6", "\\"))
    for i, s in enumerate(("Insert\nchar", "Delete\nchar")):
        add(15 + i, y, 1, "w", word(s))
    for i, s in enumerate("789"):
        add(17.75 + i, y, 1, "a", [(4.4, 4.6, 3.4, s, M)])
    add(20.75, y, 1, "w", word("Enter"))
    y = 4
    add(0, y, 1, "a", word("Caps"), row=3)
    add(1, y, 1, "a", word("CTRL"), row=3)
    for i, s in enumerate("ASDFGHJKL"):
        add(2 + i, y, 1, "a", [(1.6, 4.4, 3.4, s, M)], row=3)
    add(11, y, 1, "a", two(":", ";"), row=3)
    add(12, y, 1, "a", two("\u201d", "\u2019"), row=3)
    add(13, y, 2, "a", word("Return"), row=3)
    add(15, y, 1, "w", [(4.2, 1.6, 4.2, "home", M)], row=3)
    add(16, y, 1, "w", word("Prev"), row=3)
    for i, s in enumerate("456"):
        add(17.75 + i, y, 1, "a", [(4.4, 4.6, 3.4, s, M)], row=3)
    add(20.75, y, 1, "w", [(5.2, 3.6, 3.4, ",", M)], row=3)
    y = 5
    add(0, y, 1, "w", [*word("DEL", T), *word("ESC", M, 8.4)], row=4)
    add(1, y, 1.5, "a", [(5.2, 2.8, 1.75, "Shift", T, 1)], row=4)
    for i, s in enumerate("ZXCVBNM"):
        add(2.5 + i, y, 1, "a", [(1.6, 4.4, 3.4, s, M)], row=4)
    for i, (a, b) in enumerate(("<,", ">.", "?/")):
        add(9.5 + i, y, 1, "a", two(a, b), row=4)
    add(12.5, y, 1.5, "a", [(2.6, 2.8, 1.75, "Shift", T, 1)], row=4)
    add(14, y, 1, "w", word("Select"), row=4)
    add(15, y, 1, "w", [(4.2, 2.0, 4.6, "up", M)], row=4)
    add(16, y, 1, "w", word("Next"), row=4)
    for i, s in enumerate("123"):
        add(17.75 + i, y, 1, "a", [(4.4, 4.6, 3.4, s, M)], row=4)
    add(20.75, y, 1, "w", tab, 2, row=4)
    y = 6
    add(0, y, 1, "w", [*word("Print", T), *word("Enter", M, 8.4)], row=4)
    add(1, y, 1.5, "a", row=4)
    add(2.5, y, 1, "a", word("Extend\nchar"), row=4)
    add(3.5, y, 8, "a", row=4)
    add(11.5, y, 1, "a", word("Extend\nchar"), row=4)
    add(12.5, y, 1.5, "a", row=4)
    for i, s in enumerate(("left", "down", "right")):
        add(14 + i, y, 1, "w", [(4.2, 2.6, 4.6, s, M)], row=4)
    add(17.75, y, 2, "a", [(4.4, 4.6, 3.4, "0", M)], row=4)
    add(19.75, y, 1, "w", [(5.4, 3.0, 3.4, ".", M)], row=4)
    return out


def holes():
    """Round holes of the plates as (photo x, photo y): the video board's, the bus cover's, the interface board's (raised by two slots)."""
    one, two = (583, 634, 685, 737, 789, 840), (609, 660, 711, 763, 814)
    video = [(x, y) for y in (546, 578, 611) for x in (*one, 943, 1040, 1143)] + [
        (x, y) for y in (561, 593, 625) for x in two
    ]
    bus = []
    for y0, r1, r2 in ((253, (1073, 1130, 1188), (1102, 1159)), (396, (1085, 1143, 1200), (1115, 1172))):
        for k in range(3):
            bus += [(x, y0 + 31.5 * k) for x in (321, 379, 437, 468, 526, 583, *r1)]
            bus += [(x, y0 + 15.5 + 31.5 * k) for x in (350, 408, 497, 555, *r2)]
    face = [
        (383, 191),
        (472, 191),
        (504, 191),
        (622, 191),
        (655, 191),
        (718, 191),
        (857, 112),
        (857, 153),
        (857, 193),
        (383, 110),
    ]
    return video, bus, face


def slits():
    """Upright slots of the power supply's cover: (photo x, top, bottom)."""
    rows = ((246, 400), (410, 534), (543, 639))
    out = [(x, a, b) for x in (1301, 1341) for a, b in ((140, 236), *rows)]
    out += [(x, a, b) for x in (1384, 1424) for a, b in ((110, 236), *rows)]
    out += [(1464, a, b) for a, b in ((110, 236), (246, 400), (410, 461), (482, 534), (543, 639))]
    out += [(x, a, b) for x in (1508, 1548, 1589) for a, b in ((110, 236), (246, 400))]
    return out + [(x, a, b) for x in (1629, 1671) for a, b in ((246, 400), (409, 500), (588, 639))]
