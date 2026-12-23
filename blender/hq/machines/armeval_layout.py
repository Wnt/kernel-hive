"""ARM Evaluation System: where everything on its two boards stands.

Read in the pixels of the museum's two photos of the open box (front of the box to the left, its left side up)
and turned into the box's millimetres: x from the middle, y from the front edge, z from the underside.
The scale at board level comes from the pin pitch of the 40-pin chip and of the memory columns: 4.07 px a mm."""

import math

ZB = 9.6  # top of the main board
W, H = 187.0, 220.0  # board, across and front to rear
X0, Y0 = -98.8, 110.0  # its left front corner
K = 4.07


def X(v):
    return X0 + (v - 78) / K


def Y(u):
    return Y0 + (u - 525) / K


# name, part, u, v, pins, body style, text lines. All lie across the box; text reads from left to right.
HCT, HSH = "TOSHIBA", "HSH8449 B Y"
CHIPS = [
    ("IC8", "fixed", 738, 145, 16, "chip", ("CD74HC4020E", "RCA  H 510")),
    ("IC7", "fixed", 803, 157, 20, "chip", ("PC74HCT244P", "518260VK", HSH)),
    ("IC6", "fixed", 868, 157, 20, "chip", ("PC74HCT244P", "518260VK", HSH)),
    ("IC16", "fixed", 738, 295, 20, "chip", (HCT + " TC74HCT240P", "JAPAN   8427H")),
    ("IC15", "fixed", 804, 295, 20, "chip", ("PC74HCT244P", "518260VK", HSH)),
    ("IC14", "fixed", 868, 300, 20, "chip", ("PC74HCT244P", "518260VK", HSH)),
    ("IC22", "fixed", 686, 420, 20, "chip", (HCT + " TC74HCT374P", "JAPAN   8610H")),
    ("IC21", "fixed", 740, 420, 20, "chip", (HCT + " TC74HCT374P", "JAPAN   8610H")),
    ("IC5", "fixed", 1103, 142, 14, "chip", (HCT + " TC74HCT04P", "JAPAN   8501H")),
    ("IC12", "fixed", 1178, 283, 20, "chip", ("PC74HCT244P", "520840VK", HSH)),
    ("IC11", "fixed", 1240, 283, 20, "chip", ("PC74HCT244P", "520520VK", HSH)),
    ("IC10", "fixed", 1303, 283, 20, "chip", (HCT + " TC74HCT373P", "JAPAN   8523H")),
    ("IC20", "fixed", 1178, 395, 20, "chip", (HCT + " TC74HCT374P", "JAPAN   8610H")),
    ("IC17", "ic_tube", 620, 308, 40, "wide", ("FERRANTI", "ULA9C018E-7", "8420")),
    ("IC19", "rom", 1278, 410, 28, "wide", "0248,200/01"),
    ("IC3", "ic_pal", 1242, 155, 24, "label", "0248,203/01"),
    ("IC2", "ic_pal", 1310, 155, 24, "label", "0248,202/01"),
    ("IC1", "ic_pal", 1366, 157, 24, "label", "0248,201/01"),
    ("IC9", "ic_pal", 1366, 290, 24, "label", "0248,204/01"),
    ("IC18", "ic_pal", 1366, 428, 24, "label", "0248,205/01"),
]
RAM_U = [590 + 46.5 * i for i in range(12)] + [1210, 1257, 1305, 1352]
RAM_V = (536, 623, 711, 799)
DISC_V = (582, 757)  # rows of capacitors between the memory rows
ARM = (1009, 290)  # middle of the processor's socket
SKT2 = (961, 468, 32)  # middle, contacts in a row; two rows are fitted
SPACERS = ((563, 468), (1218, 470), (530, 120))  # nylon pillars that carry the memory card
SCREWS = ((538, 162), (1405, 180), (1392, 830), (536, 826))
PLUG = (539, 308)  # the Tube cable's connector
TABS = ((652, 88), (652, 104))
# ceramic discs lying about: u, v, diameter
DISCS = [(618, 182, 10), (742, 216, 9), (806, 230, 9), (868, 230, 9), (742, 348, 8), (806, 350, 8), (866, 367, 9), (688, 487, 8), (742, 478, 8), (1112, 82, 10),
         (1106, 355, 9), (1178, 341, 8), (1240, 337, 8), (1302, 333, 8), (1370, 222, 8), (1368, 361, 8), (1290, 103, 9), (1352, 103, 9), (1178, 456, 8), (1262, 497, 8),
         (1358, 494, 8)]  # fmt: skip
RESISTORS = [(566, 188, 9.5, 0), (572, 390, 6.3, 0), (1045, 182, 6.3, 1), (1045, 196, 6.3, 1), (1045, 104, 6.3, 1), (1180, 172, 6.3, 0)]  # u, v, length, turned
XTAL = (1018, 143)
CAN = (662, 158)  # the orange electrolytic

# the 2 Mbyte extension card, 170 x 102 mm, over the left half of the board
CARD = (-97.0, 110.0, 5.0, 280.0)  # x0, y0, x1, y1
CZ = 28.6  # its underside, on the pillars
CARD_X = (-85.9, -61.7, -39.6, -16.7)
CARD_Y = [110 + (588 - 540) / 4.15 + 10.16 * i for i in range(16)]
CARD_DISC_X = (-74.4, -28.4)
CARD_CAN = (-1.0, 159.0)


def pads(x, y, pins, half):
    """Holes of a chip that lies across the box."""
    for i in range(pins // 2):
        t = (i - (pins / 4 - 0.5)) * 2.54
        for s in (-1, 1):
            yield x + t, y + s * half


def main_chips():
    """x, y, pins, half the distance between its rows, name."""
    out = [(X(v), Y(u), n, 7.62 if st == "wide" else 3.81, ref) for ref, _, u, v, n, st, _ in CHIPS]
    n = 23
    for v in RAM_V:
        for u in RAM_U:
            out.append((X(v), Y(u), 16, 3.81, f"IC{n}"))
            n += 1
    return out


def card_chips():
    out, n = [], 87
    for x in CARD_X:
        for y in CARD_Y:
            out.append((x, y, 16, 3.81, f"IC{n}"))
            n += 1
    return out


def socket_pads():
    """Four rows of 21 contacts round the processor."""
    x, y = X(ARM[1]), Y(ARM[0])
    for i in range(21):
        t = (i - 10) * 1.27
        for s in (-1, 1):
            q = 15.8 + 2.54 * (i % 2)
            yield x + t, y + s * q
            yield x + s * q, y + t


def turned(p, c, deg):
    a = math.radians(deg)
    x, y = p[0] - c[0], p[1] - c[1]
    return c[0] + x * math.cos(a) - y * math.sin(a), c[1] + x * math.sin(a) + y * math.cos(a)
