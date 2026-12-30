"""Where everything sits in the modules of the SGI Octane (1997).

SYSTEM MODULE (IP30) and GRAPHICS (SE)  read off straight photos of both on a table (archive.irixnet.org), flattened; scale
        from the 28 mm bodies of 208-pin chips. Good to about 1 mm on the boards, 3 mm for what stands on them.
        `points.json` holds the solder points and small parts found in the same pictures: positions, no picture.
FRONTPLANE  sockets where the modules' connectors come; the board itself ESTIMATED to 5 mm from photos at an angle.
FRONT SHEET, DRIVE BAY, POWER SUPPLY  (`octane_units`) from straight film frames, 2 to 3 mm.

Boards lie as in the photos: x to the right, y from the edge that plugs into the frontplane towards the rear plate.
The modules are built lying down too: x along the rear plate, y 0 at the plate and positive towards the front of the
machine, z up from the bare side. `octane_inside` stands them up in the case.
"""

from machines.indy.layout import Board

PLATE = (327.4, 64.8)  # rear plate of the system module, as in the closed machine
IP30 = Board((310, 206), (8.7, 210.0, 11.0))
GFX = Board((149, 212), (0.0, 214.0, 7.0))
HALF = 163.4  # one XIO slot along the rear plate

_ISP = ("QLogic", "ISP1040B 2405101", "MITL62/K9831D", "USPAT#5,276,807")


def _p(x, y, w, h, tall, kind, rot, *lines):
    return (x, y, w, h, tall, kind, rot, lines)


PARTS = [
    _p(151, 25.5, 27.6, 27.6, 3.6, "qfp", 180, *_ISP), _p(145.7, 190, 27.6, 27.6, 3.6, "qfp", 90, *_ISP),
    _p(165.4, 159.5, 14, 20, 2.8, "qfp", 0), _p(224, 196, 20, 14, 2.8, "qfp", 180, "TL16PIR552PH", "E-8CA45TW"),
    _p(181, 191, 13, 13, 2.4, "qfp", 90, "ICS", "1890Y", "?"), _p(89.5, 58, 8.6, 8.6, 2.6, "qfp", 0, "?"),
    _p(79.6, 79, 12, 13, 2.8, "qfp", 0), _p(189, 162, 23, 23, 3, "box:chip", 180, "[LSI]", "L2A0366", "IOC3 Rev C", "SGI 1996", "099-0126-003", "WPB02000", "MALAYSIA"),
    _p(111.5, 52, 19, 6.8, 2.6, "so:v", 0), _p(111.5, 62.5, 16.6, 6.8, 2.6, "so:v", 0), _p(142, 154, 19, 6.8, 2.6, "so:v", 0, "CY7C199-15V", "?"), _p(143.5, 166.5, 16.6, 6.8, 2.6, "so:v", 0),
    _p(293.5, 188, 17.8, 7.4, 2.6, "so:v", 0, "SIPEX", "SP333CT"), _p(191.5, 73.5, 15.6, 6.2, 1.4, "ssop:v", 0), _p(191.5, 86, 15.6, 6.2, 1.4, "ssop:v", 0),
    _p(121, 75.5, 7.4, 4.8, 1.8, "ssop:v", 0, "?"), _p(129.5, 43.5, 5, 4.8, 1.8, "ssop:v", 0), _p(288, 6.5, 7.4, 4.6, 1.8, "ssop:v", 0, "?"), _p(191, 58, 5, 6, 1.8, "ssop:v", 0),
    _p(22, 46, 4.6, 4.4, 1.8, "so:v", 0), _p(44.5, 41, 4.6, 4.4, 1.8, "so:v", 0), _p(171, 26, 4.4, 4.6, 1.8, "so:v", 0), _p(287.5, 16.5, 4.4, 5.4, 1.8, "box:black", 0), _p(41.5, 81, 4.4, 4.4, 1.8, "so:v", 0),
    _p(14.5, 57.5, 13, 9.4, 9.6, "box:pale", 0, "EB2-4.5NU", "JAPAN"), _p(41, 68, 13, 9.4, 9.6, "box:pale", 0, "EB2-4.5NU", "JAPAN"),
    _p(95, 80, 10, 11, 5, "box:xtal", 0), _p(166.5, 176, 6.4, 4.4, 1.6, "box:xtal", 0), _p(227, 183, 6.4, 4.2, 1.6, "box:xtal", 0), _p(129.5, 32.5, 4, 6, 1.6, "box:xtal", 0),
    _p(11, 82, 7.6, 7, 4, "so:h", 0, "?"), _p(37.5, 27, 5, 8, 3, "box:black", 0), _p(165.6, 186, 5, 8, 2.8, "box:black", 0), _p(65, 41.5, 2.4, 8, 6, "box:black", 0), _p(129.5, 163, 2.4, 7, 6, "box:black", 0),
    _p(166, 197.5, 6, 8, 5, "box:pale", 0), _p(279.5, 188, 5, 7, 3, "box:pale", 0), _p(12.6, 71, 4.6, 6.6, 4, "box:pale", 0),
    *[_p(x, y, w, h, 3, "box:amber", 0) for x, y, w, h in ((46.5, 30, 4, 8), (36, 45.5, 7, 5), (74, 58, 4, 8), (7, 71, 4, 7), (23, 80.5, 4, 7))],
    *[_p(x, y, w, h, 3, "box:tant", 90 if h > w else 0, "330-6") for x, y, w, h in ((31, 25, 4, 7), (86, 38, 4, 7), (106, 38, 4, 7), (74, 47, 4, 7), (131, 12, 3.4, 7), (183.5, 25, 3.8, 6.6), (189.5, 25, 3.8, 6.6),
        (195.5, 24.5, 4, 7.6), (182, 36, 7, 4.4), (164, 43, 7, 4.6), (171, 42.5, 3.8, 6.4), (181, 57.5, 4, 7), (199.6, 57, 4, 6.4), (277, 22, 7, 4.4), (207, 187, 7, 4.4))],
    *[_p(x, y, w, h, 1.8, "box:taupe", 0) for x, y, w, h in ((26, 26, 2.4, 6.4), (52, 31.5, 2.4, 6), (15, 48, 5.6, 2.4), (19.4, 71.4, 2.4, 6), (168.6, 15.4, 2.4, 6), (153, 44, 5, 2.4))],
]  # fmt: skip
ROUND = [(30, 37, 4.6), (30, 55, 4.6)]  # inductors
DALLAS = (259.5, 187.5, 33.4, 18, 9.4)
PROM = (59.5, 74, 18, 42, 7)  # socket, half under the processor's heat sink
EDGE = [(35.5, 9.8), (114.8, 9.8), (188, 9.8), (266.4, 9)]  # cream sockets on the front edge, 23 x 15 mm
CAMS = [(75, 14), (228, 13)]  # carriers of the compression connectors with their cams, 36 x 22 mm
# sockets behind the rear plate: middle, width, depth, height, foot, colour; the last places come from the closed machine
REAR = [
    (304, 31, 12, 32, 0, "tin"), (275.2, 15, 13, 31, 0, "tin"), (245.6, 46, 10, 14, 0, "header"), (165, 62, 9, 14, 0, "header"), (111.1, 28, 11, 13, 0, "header"),
    (83, 15, 11, 27, 0, "header"), (58.2, 30, 11, 27, 0, "header"), (37, 11, 13, 12, 0, "header"), (24.6, 11, 13, 12, 0, "header"), (12, 11, 13, 12, 0, "header"),
]  # fmt: skip
POWER = (117, 25.5, 11, 14)
POSTS = [(12, 37), (117, 37)]
REGS = [(180, 45), (195.5, 48)]
SOCKETS = [208.6 + 12 * i for i in range(8)]  # memory
SOCKET_Y = (27.0, 177.0)
DIMM = (150.0, 34.0)
FILLED = (0, 1, 2, 3, 4, 5)
JACK = (201, 197, 13.4, 17)  # Ethernet

GOLD = (127, 171, 50, 144)  # copper frame round the two chips in the middle
SINK_1 = (149.2, 71, 28.6, 28.6, 7, 8, 12)
SINK_2 = (163, 115, 72, 54)  # the bright sink of the memory controller, 16 fins
STRAP = (199, 311, 82, 120)
SINK_CPU = (63.5, 140, 123, 106)
CPU_BOLTS = [(34.5, 126), (93.5, 126), (34.5, 182.5), (93.5, 182.5)]
CPU_SCREWS = [(11, 99), (116.5, 99), (10, 190), (118, 190)]

GFX_PARTS = [
    _p(21.5, 181, 27.4, 27.4, 3.6, "qfp", 0, "?"), _p(56.5, 180.5, 27.4, 27.4, 3.6, "qfp", 90, "ANALOG", "DEVICES", "ADV7162KS170", "9838"), _p(93, 180.5, 27.4, 27.4, 3.6, "qfp", 0),
    _p(54, 145, 4.6, 9, 1.8, "so:h", 90), _p(80, 141, 9, 5, 1.8, "so:v", 0), _p(91.5, 144.5, 4.6, 8, 1.8, "so:h", 90), _p(141.5, 142, 5, 5, 1.8, "ssop:v", 0, "?"),
    _p(7, 140, 5, 5, 2, "box:xtal", 0), *[_p(x, y, w, h, 3, "box:amber", 0) for x, y, w, h in ((13, 142.5, 4, 7.6), (118.5, 151.6, 7, 4.4), (131, 151.6, 7, 4.4), (39, 204, 3, 4))],
    *[_p(x, 206, 1.8, 5.6, 1.8, "box:black", 0) for x in (53, 57.8, 62.5, 67.2, 72, 77, 82)], *[_p(x, y, w, h, 1.8, "box:taupe", 0) for x, y, w, h in ((43.5, 204, 2.4, 6), (48.5, 204, 2.4, 6), (93, 204, 2.4, 6),
        (96.6, 204, 2.4, 6), (71, 147.6, 5.4, 2.8), (101, 148, 5.4, 2.8), (60.6, 162, 5.4, 2.8), (72.6, 162, 5.4, 2.8), (106, 160.4, 4.8, 2.6), (2, 163, 2.6, 5), (2, 186, 2.6, 5), (128.6, 143, 2.4, 6))],
    _p(88, 205, 4, 8, 3, "box:black", 90, "?"), _p(6.5, 203.6, 4.4, 8, 3, "box:black", 90, "?"), _p(105, 206, 9.6, 9, 4.4, "box:black", 0, "LM350AT"),
]  # fmt: skip
STRIPS = [(29.5, 156, 46, 3.6), (84, 154, 45, 3.6), (116.3, 182, 3.6, 45), (126, 182, 3.6, 45), (135.3, 182, 3.6, 45)]
GFX_FINGERS = [(24, 48), (105.5, 129)]
GFX_SINK = (3.5, 149, 4, 137)
GFX_NOTCH = [(42, 110, 18), (55, 97, 25)]  # x, x, y: cut out of its front edge
GFX_SCREWS = [(7.5, 54), (143, 56), (6.5, 147.5), (141.8, 148.5)]
GFX_CAM = (76, 13)

# frontplane, seen from the rear: x from the side of the graphics, y down
FRONT = Board((244, 306), (0, 0, 0))
