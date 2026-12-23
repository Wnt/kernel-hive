"""Where everything inside the IBM PS/ValuePoint 6384 /D sits. No Blender, no Pillow: the artwork and the model both read it.

Unit frame of valuepoint_case (x 0 in the middle, y 0 the front, z 0 the desk; millimetres). The system board is the "Type 2"
board of IBM's service manual S61G-1423-01, figure 11: outline, connectors, sockets, jumpers and screws are read off that
drawing (`at`), whose scale and place follow from the six rear connectors of the closed model: they agree within 1 mm.
Chips marked Q were squared up from a photo of a 433DX/D; those marked EST are hidden in every photo and follow the
sister machine type 6482. Sources: valuepoint.sources.md, "Inside".
"""

ZB = 8.0  # component side of the system board
BOARD = (-191.6, 38.4, 96.0, 415.0)  # x0, x1, y0, y1


def at(px, py):
    """Pixel of the manual's figure 11 -> unit frame."""
    return -191.6 + (px - 60) / 2.57, 96.0 + (1539 - py) / 2.57


def _q(a, h, w, d, kind, n, tall, rows=(), turn=0):
    """Chip by its distance from the board's front left corner."""
    return (a - 191.6, h + 96.0, w, d), kind, n, tall, list(rows), turn


CHIPS = {
    # Q: seen in the photo; the print of the small ones cannot be read
    "U1": _q(74.3, 13, 12.8, 7.5, "sov", 10, 2.4),
    "U2": _q(57.8, 13, 12.8, 7.5, "sov", 10, 2.4),
    "U3": _q(41.0, 13, 12.8, 7.5, "sov", 10, 2.4),
    "U4": _q(24.8, 13, 12.8, 7.5, "sov", 10, 2.4),
    "U5": _q(56.2, 151, 12.8, 7.5, "sov", 10, 2.4),
    "U6": _q(41.0, 151, 12.8, 7.5, "sov", 10, 2.4),
    "U7": _q(26.4, 151, 12.8, 7.5, "sov", 10, 2.4),
    "U8": _q(10.8, 157.3, 10.3, 7.5, "sov", 8, 2.4),
    "U30": _q(49.0, 181.5, 28, 28, "qfp", 52, 3.4, ["S3"]),
    "U11": _q(11.4, 185.5, 12.8, 7.5, "sov", 10, 2.4),
    "U12": _q(17.0, 209.0, 10.3, 7.5, "sov", 8, 2.4),
    # EST: under the drives, the riser and the supply
    "U20": _q(99.0, 112, 28, 28, "qfp", 52, 3.4),
    "U21": _q(100.0, 62, 28, 28, "qfp", 40, 3.4),
    "U22": _q(103.0, 214, 26.0, 10.2, "sov", 20, 3.2),
    "U23": _q(103.0, 199, 26.0, 10.2, "sov", 20, 3.2),
    "U24": _q(36.0, 240, 16.6, 16.6, "plcc", 11, 3.9),
    "U25": _q(166.0, 243, 28, 28, "qfp", 40, 3.4),
    "U26": _q(159.0, 205, 11.4, 14.0, "plcc", 8, 3.3),
    "U27": _q(180.0, 205, 16.6, 16.6, "plcc", 11, 3.9),
    "U28": _q(181.0, 145, 20, 14, "qfp", 30, 2.8),
    "U31": _q(173.0, 288, 7.5, 12.8, "soh", 10, 2.4),
    "U32": _q(148.0, 288, 7.5, 12.8, "soh", 10, 2.4),
    "U33": _q(98.0, 288, 7.5, 12.8, "soh", 10, 2.4),
    "U34": _q(82.0, 288, 7.5, 12.8, "soh", 10, 2.4),
    "U35": _q(60.0, 262, 12.8, 7.5, "sov", 10, 2.4),
    "U36": _q(82.0, 262, 12.8, 7.5, "sov", 10, 2.4),
    "U37": _q(99.0, 139.5, 12.8, 7.5, "sov", 10, 2.4),
}
LYING = [(32.2, 165.3, 12), (16.4, 173.0, -6)]  # Q: blue capacitors on their sides (a, h, turn)
CANS = [(190, 262), (146, 262), (118, 246), (209, 140), (196, 225), (146, 20), (84, 30), (22, 262)]  # EST (a, h)
XTAL = [(11.0, 197.0), (150.0, 186.0)]
STICKER = (80.0, 150.0, 7.5, 36.0)  # Q: the white bar label


# connectors: middle x, y, size along x, size along y
def _box(x0, x1, y0, y1):
    (a, b), (c, d) = at(x0, y0), at(x1, y1)
    return (a + c) / 2, (b + d) / 2, c - a, b - d


RISER = _box(385, 411, 785, 1188)
VLB = _box(385, 411, 1225, 1484)
CACHE = _box(448, 470, 1142, 1468)
SIMMS = [_box(x, x + 20, 1222, 1468) for x in (215, 176, 137, 98)]  # MEM 1 to MEM 4
VEM = [_box(133, 272, 973, 992), _box(133, 272, 1004, 1023)]
FEATURE = _box(70, 86, 906, 990)
POWER = _box(601, 628, 841, 964)
IDE = _box(588, 610, 990, 1134)
FLOPPY = _box(621, 646, 1029, 1156)
CELL = at(601, 779)
SMTCPU = _box(503, 603, 1227, 1327)
CPU = _box(491, 615, 1359, 1484)
JUMPERS = {
    "J10": (552, 961),
    "J12": (343, 1103),
    "J13": (306, 1103),
    "J15": (467, 1106),
    "J16": (568, 1183),
    "J17": (494, 1288),
    "J18": (494, 1332),
}
LAMPS = {"J26": (369, 1527), "J25": (403, 1527), "J24": (439, 1527)}
SCREWS = [(87, 813), (549, 813), (632, 1194), (87, 1167), (85, 1517), (316, 1517), (631, 1518)]
PORTS = {
    "J6": (373.4, 31, 16),
    "J5": (327.4, 53, 13),
    "J4": (282.8, 31, 13),
    "J3": (250.4, 31, 13),
}  # rear u, width, depth of the body

RX = -60.0  # the riser stands here, right over its two sockets
RISER_Y, RISER_LOW, RISER_Z = (112.0, 395.0), 232.0, (13.0, 136.0)
RISER_STEP = 64.0  # height of its low front half
SLOT_Y = (246.0, 384.0)
SLOT_Z = (107.6, 87.3, 67.0, 46.7)  # the four card slots on the left
SLOT_LEFT = 124.0  # the single one towards the power supply
PSU = (41.0, 186.0, 276.0, 416.6, 5.6, 86.0)
TRAY35 = (-70.0, 32.0, 40.0, 186.0, 77.0)
BAR = (-83.0, -69.0, 53.5, 406.0, 129.0, 141.0)
TRAY525 = (37.0, 188.0, 41.0, 198.0, 29.0)  # its shelf is the floor of the lower bay


def free(x, y, r):
    """Is there room for a small part here?"""
    x0, x1, y0, y1 = BOARD
    if not (x0 + 4 < x < x1 - 4 and y0 + 4 < y < y1 - 22):
        return False
    boxes = [(*c[0], 3.4) for c in CHIPS.values()]
    boxes += [(*b, 1.5) for b in (RISER, VLB, CACHE, *SIMMS, *VEM, FEATURE, POWER, IDE, FLOPPY, SMTCPU, CPU)]
    boxes += [(*at(*p), 7, 11, 1) for p in (*JUMPERS.values(), *LAMPS.values(), *SCREWS)]
    boxes += [(a - 191.6, h + 96, 8, 8, 1) for a, h in CANS] + [(a - 191.6, h + 96, 14, 8, 1) for a, h, _ in LYING]
    boxes += [(a - 191.6, h + 96, 12, 6, 1) for a, h in XTAL] + [
        (*CELL, 24, 24, 1),
        (STICKER[0] - 191.6, STICKER[1] + 96, 8, 37, 1),
    ]
    return all(abs(x - bx) > w / 2 + r + m or abs(y - by) > d / 2 + r + m for bx, by, w, d, m in boxes)


def small():
    """Chip resistors and capacitors in the short rows such boards have: (x, y, lies along x, dark). Places EST."""
    import random

    r, out = random.Random(6384), []
    for i in range(46):  # rows of filters behind the rear connectors
        out.append((-184 + 4.1 * i, 389.5, False, i % 3 == 0))
        if i % 4:
            out.append((-184 + 4.1 * i, 383.5, False, i % 5 == 0))
    out = [q for q in out if free(q[0], q[1], 0.6)]
    for _ in range(900):
        x, y, along, n = r.uniform(-188, 36), r.uniform(99, 392), r.random() < 0.5, r.randint(2, 6)
        for i in range(n):
            u, v = (x, y + 2.6 * i) if along else (x + 2.6 * i, y)
            if len(out) < 330 and free(u, v, 1.4) and all(abs(u - q[0]) > 2.5 or abs(v - q[1]) > 3.4 for q in out):
                out.append((u, v, along, r.random() < 0.55))
    return out
