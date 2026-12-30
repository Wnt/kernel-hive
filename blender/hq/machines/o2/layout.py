"""Where everything sits in the modules of the SGI O2 (1996, R5000).

SYSTEM MODULE  first read off a photo of the module on a table, flattened with a camera fitted to its rear plate (error 2 pixels);
        scale from the 25 mm between the screws of a DE-9 socket. Good to about 2 mm on the board, 3 mm for what stands on
        it. Then checked against two film frames of a bare board (`sources.md`): what lies under the processor board, the 128 mm
        of the 64-bit socket and the front edge come from there. `points.json` holds the solder points and small parts found in the same picture: positions, no picture. A chip whose words are too small to read in the photo has "?" and gets strokes that spell nothing.
UNITS   sizes of the drives are those of their classes; the sleds follow photos at an angle: ESTIMATED to 3 mm.

The system module is built lying down as it lies on the table: x from the edge with the keyboard sockets (the foot of the
computer), y down from its rear plate, z up from its black tray. `o2_inside` stands it up in the case.
"""

from machines.indy.layout import Board

LEFT, REAR, TOP = 1.0, 3.0, 9.0  # corner and upper face of the board in the module
WIDE, DEEP = 230.0, 204.0  # the module
STEP = 136.5  # left of this the module is 81.5 high, right of it 50
TALL, LOW = 81.5, 50.0
BOARD = Board((227.6, 197), (LEFT, -REAR, TOP))
CPU = Board((124, 97), (23.4, -102.6, TOP + 9.0))
CPU_CUT = (62.4, 29.4)  # the processor board is an L: nothing right of and behind this corner


def on(x, y):
    return round(x - LEFT, 2), round(y - REAR, 2)


def _p(x, y, w, h, tall, kind, rot, *lines):
    return (*on(x, y), w, h, tall, kind, rot, lines)


PARTS = [
    # behind the sockets of the rear plate
    _p(10.6, 32.7, 8.4, 5, 2.2, "so:v", 0, "?"),
    _p(23.8, 32, 11.6, 7.4, 2.4, "ssop:v", 0, "?"), _p(40.8, 32, 11.6, 7.4, 2.4, "ssop:v", 0, "?"),
    _p(20.6, 45.4, 7.4, 4.2, 2.4, "box:black", 0), _p(48, 50, 3.4, 7, 2, "box:black", 0),
    _p(34.2, 66.8, 19, 35, 8.4, "dip:h", 90, "DALLAS", "DS1687-5", "REAL TIME", "9711B2 081792"),
    _p(20.8, 61, 4.2, 7.6, 2.4, "box:xtal", 0), _p(60, 39, 8.6, 25.6, 8, "box:black", 90, "Pulse", "PE-68515", "9704-C CHINA"),
    _p(72.2, 24, 9.6, 6.4, 3.2, "so:v", 0), _p(77.2, 42, 11.6, 11.6, 3.6, "plcc", 0, "?"),
    _p(56, 69, 14, 20, 3, "qfp", 90, "?"), _p(79.2, 66, 14.2, 20.6, 3, "qfp", 90, "?"),
    _p(71.6, 86, 3.6, 8.6, 2.2, "so:h", 90), _p(81.8, 86, 3.6, 8.6, 2.2, "so:h", 90), _p(57, 86.6, 4, 3.4, 2, "box:tant", 0),
    _p(97.6, 26.8, 9.2, 10, 2.6, "qfp", 0, "?"),
    *[_p(x, 9.4, 3, 6.4, 2.2, "box:cap", 0) for x in (85.4, 90.6, 95.6)],
    *[_p(x, 10.6, 7.4, 3.8, 1.9, "ssop:v", 0) for x in (105.4, 126.6, 137.4, 164.6)],
    _p(114.8, 17, 4.4, 3.4, 1.8, "so:v", 0), _p(127, 18.4, 7, 4.6, 2.4, "box:black", 0), _p(137.4, 18.4, 7, 4.6, 2.4, "box:black", 0),
    _p(114.2, 31, 8, 5, 2.6, "box:black", 0, "?"), _p(128.4, 29, 6.2, 9.4, 3, "box:tant", 90), _p(136.4, 32, 8, 5, 2.6, "box:black", 0, "?"),
    _p(149, 31, 6.4, 5, 5, "box:tant", 0), _p(149, 32.6, 6.4, 1.4, 5.2, "box:orange", 0), _p(161, 29, 4.2, 10.4, 3, "box:tant", 90),
    # around the graphics
    _p(135.2, 61.6, 6.4, 17.4, 1.4, "tsop:h", 90, "?"),
    _p(154.4, 112, 11, 11, 2.6, "qfp", 180, "?"), _p(157, 127, 15, 6.2, 1.4, "tsop:v", 180, "?"),
    # under the processor board, from the film of a bare module
    _p(39.4, 113, 27.4, 27.4, 3.4, "qfp", 180), _p(49.4, 152.8, 27.4, 27.4, 3.4, "qfp", 90),
    _p(134.9, 166.4, 6.4, 17.4, 1.4, "tsop:h", 90, "?"), _p(137, 183.4, 20, 13.4, 5, "box:xtal", 0),
    _p(76, 168, 12.6, 11, 2.4, "box:cap", 0), _p(76, 168, 6, 6.6, 4, "box:xtal", 0), _p(100, 168, 8.8, 4.8, 2.6, "box:xtal", 0),
    _p(111, 167, 8.6, 5, 1.8, "so:v", 0, "?"), _p(88.7, 169, 4, 8.4, 1.8, "so:h", 90), _p(27.7, 138.6, 4, 8, 1.8, "so:h", 90),
    _p(26.3, 153.8, 4, 8, 1.8, "so:h", 90), _p(43.2, 176.4, 3.8, 5.4, 1.8, "so:h", 90), _p(55.4, 177.4, 3.8, 5.4, 1.8, "so:h", 90),
    _p(82.7, 180.6, 5.4, 3.8, 1.8, "so:v", 0), _p(121.4, 182, 4, 7.6, 1.8, "so:h", 90), _p(54, 183.6, 4.6, 4, 2.6, "box:black", 0),
    *[_p(x, y, w, h, 2.4, "box:cap", 0) for x, y, w, h in ((22.6, 168.6, 3.2, 5.8), (99, 176.5, 6, 3), (110.4, 176.5, 6, 3), (68, 180.4, 6.2, 3), (36, 182, 3, 5.8), (21.8, 73.2, 5.4, 3), (22, 79.4, 5.4, 3))],
    *[_p(18.6, y, 2.2, 3.6, 2, "box:cap", 0) for y in (102, 111, 119, 128)],
]  # fmt: skip
SLANT = [(*on(x, y), 17.4, 6.6, 1.4, 41) for x, y in ((151, 62.3), (153, 76.8), (153, 93))]
SLANT += [
    (*on(x, y), 17.4, 6.6, 1.4, -43) for x, y in ((153.9, 140.7), (154.3, 156.4), (150.4, 168))
]  # memory chips set askew

PCI = (*on(10.4, 112.5), 10, 129, 11)  # 64 bits: 128 mm by the standard
MEZZ = (*on(111, 45), 43, 6.4, 13)  # for the flat panel adapter
SINKS = (
    (*on(110.2, 68.6), 32.6, 34, 8, 6, 14, "grey"),
    (*on(122.6, 111.6), 39.6, 39.6, 10, 10, 10, "plum"),
    (*on(80, 111.6), 37.4, 37.4, 7, 7, 2.4, "gold"),
)  # x, y, w, h, columns, rows, height of the pins, chip under it
CPU_SOCKETS = ((*on(104.8, 143.9), 44.8, 5.4), (*on(105, 153.4), 44.8, 5.4))
SLOTS = [round(171.4 + 7.62 * i, 2) for i in range(8)]  # memory, module millimetres
SLOT_Y = (23.0, 196.0)
DIMM = (166.0, 31.8)
FINGERS = ((20, 74), (78, 121))
NOTCH = ((15, 20), (74, 78), (121, 126))  # gaps of the front edge
SCREWS = [on(24, 91), on(8.4, 190)]
ADAPTER = Board((82, 46), (67.8, -4.6, TOP + 21.4))  # flat panel adapter, on the long cream socket

ADAPTER_PARTS = [
    (12, 9, 7, 6, 3, "plcc", 0, ("?",)),
    *[(x, y, 14, 6.2, 1.4, "tsop:v", 0, ("?",)) for x in (22, 42) for y in (22, 31)],
    (59, 21, 11.6, 11.6, 3.6, "plcc", 0, ("?",)), (69, 21, 5, 9, 1.8, "so:h", 90, ("?",)), (70, 31, 5, 7, 1.8, "so:h", 90, ("?",)),
    (32.4, 30, 3.4, 5.4, 2.6, "box:orange", 0, ()), (60, 31, 3.4, 4, 2.6, "box:orange", 0, ()),
]  # fmt: skip

# on the processor board, its own millimetres
CPU_FIELDS = ((7.2, 6.8, 14.6, 24, 1), (26.4, 6.8, 14.6, 24, 1), (47.6, 6.8, 9.6, 24, 0))
CHIP = (34.4, 69.6, 50.4, 50.4)
CPU_SINK = (34.4, 69.6, 47, 47, 10, 10, 11)
CACHE = (87.4, 70.6, 41, 41, 9, 11)
CPU_PARTS = [
    (112.4, 60.4, 5, 10.4, 2.4, "so:h", 90, ("?",)),
    (114, 78.4, 5, 7.4, 2.4, "box:tant", 0, ()),
    (113.4, 89.6, 4.8, 5.4, 1.8, "so:h", 90, ("?",)),
    (110.6, 53, 2.6, 1.6, 1.2, "box:cap", 0, ()),
    (113.6, 70, 2.6, 1.6, 1.2, "box:cap", 0, ()),
    (73.6, 39.2, 3.4, 2.4, 2, "box:cap", 0, ()),
]
CPU_CRYSTAL = (118.4, 62, 4, 13)
CPU_SCREWS = ((120, 35), (121.2, 92.6), (57, 2.6), (5, 3))
