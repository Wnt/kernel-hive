"""Where everything sits on the logic board of the NeXTstation Color N1200, and where the units stand round it.

BOARD   read off two photos of an N1200 from above, flattened on the connectors at the rear (screw posts 33.3, 47.0 and
        25.0 mm apart), and a third from the rear; good to about 2 mm. What the diskette drive hides follows the square-on
        photo of the monochrome sister board, whose front edge has the same parts beside it: ESTIMATED.
        `next_points.json` holds the solder points and small parts found in the same pictures: positions, no picture.
UNITS   from the same photos and the sizes of the parts themselves (3.5-inch disk 101.6 x 146 x 41.3 mm, diskette drive
        101.6 x 146 x 25.4 mm). Heights by eye from photos at an angle: ESTIMATED.

The tables hold millimetres from the middle of the slab and from its front edge, as next_slab.py does, and turn them into
the page of `indy_boards`: x from the board's left edge, y down from its rear edge, seen from above.
"""

from indy_layout import Board

LEFT, REAR, TOP = -91.5, 357.0, 11.0
SHIFT = 1.0  # the flattened photos lie this much to the right of the rear panel's own measures
BOARD = Board((271, 316), (LEFT, REAR, TOP))


def on(x, y):
    """Place in the slab -> page of the board."""
    return round(x - SHIFT - LEFT, 2), round(REAR - y, 2)


def _p(x, y, w, h, tall, kind, rot, *lines):
    return (*on(x, y), w, h, tall, kind, rot, lines)


_FIL = ("FIL-MAG", "23Z90SM", "TWN 9110")
PARTS = [
    # behind the connectors
    *[_p(x, 340.5, 12.4, 7.6, 4.2, "so:v", 0, *_FIL) for x in (56.5, 73.5, 93, 112, 137, 156.5)],
    _p(147, 319.5, 24, 24, 3.6, "qfp", 0, "NeXT", "609-3400475", "9045N"), _p(124.5, 315, 11.6, 11.6, 4.2, "plcc", 0, "PALCE16V8"),
    _p(104, 316, 14.5, 14.5, 4.2, "plcc", 0, "AM85C30", "-16JC"), _p(86, 316.5, 11.6, 11.6, 4.2, "plcc", 0, "74F573"),
    _p(-34, 336.5, 11.4, 7.6, 2.6, "so:v", 0, "DP8392"), _p(-52, 336, 9, 7, 3.4, "so:v", 0, "TDK"), _p(-75.5, 324, 7.4, 10.4, 2.5, "so:h", 90, "26LS32"),
    _p(-19, 313, 10.4, 7.4, 2.5, "so:v", 0, "PMI", "OP42"), _p(56, 311.5, 6, 9, 2.4, "so:h", 90, "75176"), _p(66, 311.5, 6, 9, 2.4, "so:h", 90, "75176"),
    # between the rails
    _p(-50, 285, 12.8, 9, 3, "so:v", 180, "NATIONAL", "DP8391"), _p(-31, 285.5, 14, 8, 2.6, "so:v", 180, "PERICOM", "2204 Z360"), _p(-14.5, 285.5, 9, 6, 2.2, "so:v", 180, "9105"),
    _p(-51, 272.5, 12.4, 7.6, 2.6, "so:v", 180, "S 74F711D", "2198L75"), _p(-51, 257.5, 12.8, 9, 2.8, "so:v", 180, "74F657"), _p(-34, 259, 10, 7.4, 4.2, "so:v", 180, *_FIL),
    _p(55, 276, 19, 19, 4.4, "plcc", 180, "MCM56824FN35", "WDDBX9106"),
    _p(51.5, 239, 23.4, 23.4, 4.2, "qfp", 180, "XSP56001FE27", "OC68S", "QEJT9052", "MALAYSIA"),
    *[_p(x, 217, 5, 9, 1.9, "so:h", 90, "26C31") for x in (36, 46.5, 57)],
    *[_p(x, 184, 7, 10, 3.2, "so:h", 90, "74F245") for x in (-20.5, -9.5, 1.5)],
    _p(-7, 154.5, 28, 28, 3.7, "qfp", 180, "MOTOROLA", "XSC419 23PT", "G31P 9110"),
    # front of the front rail
    _p(-39.5, 112, 11.6, 11.6, 4.2, "plcc", 0, "MC88915"), _p(-39.5, 93, 11.6, 11.6, 4.2, "plcc", 0, "MC88915"),
    _p(-64.5, 60.5, 7.4, 10.4, 2.5, "so:h", 90, "MC68HC68T1"), _p(-46, 62.5, 11, 4.4, 3.6, "box:black", 0, "DHZ41"),
    _p(-25.5, 60.5, 11.6, 11.6, 4.2, "plcc", 0, "MC68HC05"), _p(-6, 57.5, 5, 9, 1.9, "so:h", 90, "26C32"),
    # under the diskette drive, after the sister board
    _p(67.6, 94, 28, 28, 3.7, "qfp", 90, "MOTOROLA", "XSC419 23PT"), _p(120, 94, 28, 28, 3.7, "qfp", 180, "NeXT", "FUJITSU"),
    _p(160.6, 95, 24.2, 24.2, 4.4, "plcc", 0, "53C90A"),
    *[_p(x, 60, 5, 9, 1.9, "so:h", 90, "74F245") for x in (42, 78, 93.8, 109.5, 125, 141, 156)],
]  # fmt: skip

ROM = (*on(-24, 103.5), 32)  # 32 pins, 15.24 mm wide, in a socket
CPU = (*on(16, 94.9), 47.2)  # 68040 in its pin grid
SINK = (*on(16, 95.5), 33, 37, 8, 9)
GATE = (*on(45, 179.5), 50.4)  # purple gate array with a gold-rimmed lid
RAMDAC = (*on(13.5, 308.5), 43)
SIMM_X = [-86.0 + 7.62 * i for i in range(8)]
SIMM_Y = (191.5, 118.0)  # middle and length of the sockets
ZIPS = [(x - SHIFT, y) for y in (221, 261) for x in (-20.5, -13.7, -6.9, -0.1, 6.7)]  # memory chips on edge, 36 mm long
SLOT = (14.8, 228, 7.4, 106)  # white socket for more colour memory
POWER = (-73.4, 116.3, 31, 17)  # twelve-way inlet from the supply
CELL = (-70.5, 90, 43, 21)  # holder of the lithium cell
SCSI = (*on(142, 294), 74, 8.8)  # 50 pins to the disk
FLOPPY = (*on(-7.5, 45.5), 53, 8.8)  # 34 pins to the diskette drive
DISK_POWER = (70.5, 276, 9, 23)
FAN_PLUG = (-48.5, 47)
CRYSTAL = (27.5, 270, 13, 20)
# upright capacitors: place, diameter, height; the last two stand by the coil
CANS = [(169, 323, 8.4, 11), (-86, 319, 5, 6), (37.5, 317, 6, 7), (81.5, 330, 5, 6), (73, 326, 5, 6), (73.5, 307.5, 5, 6), (27, 245, 8.2, 13),
        (-52.5, 75, 8.2, 13), (-41, 46.5, 6.2, 7), (-69, 295.5, 8.2, 13), (-86, 274, 9, 14)]  # fmt: skip
COIL = (-70, 274, 13)  # "V0301", standing on its rim
CHOKE = (46, 306, 7)  # copper winding on a black foot
WHITE = [(60.5, 323.5, 5.4, 7.6), (67, 323.5, 5.4, 7.6), (125, 330.5, 5, 8), (-85, 284, 8.4, 7)]
DCDC = (-49.5, 313.5, 27, 9, 7.5)  # converter for the thin Ethernet
BLUE = [(-62, 324), (-51, 324)]
TEAL = [(-77, 292), (-61, 268)]
PAD = (46.5, 323, 12, 19)  # bare copper round the screw that holds the board
SCREW_HOLE = (66.5, 218)
# bare copper under the disk and the diskette drive: x0, x1, y0, y1
PATCHES = [(79, 174.5, 174.5, 256.5), (79, 174.5, 130, 167), (124, 174.5, 264, 278)]
NOTCHES = [(79, 193), (79, 240), (174.5, 190), (174.5, 234)]
RAILS = (301.5, 126.0)  # bright stiffeners across the board
RAIL = (-83, 170)
FIELD = [(88, 121, 269, 279), (109, 134, 282, 288), (140, 174, 282, 288)]  # rows of bare pads by the SCSI header

# --- the units, in the frame of the slab ---
PSU = (-180.4, -106.6, 141.7, 361.0, 26.8, 60.0)
FAN = (-141.4, 58.5, 80.0, 25.4, 34.4)  # middle, side, thickness, foot
FAN_SCREW = 35.75
DRIVE = (43.0, 189.0, 19.8, 121.4, 25.0, 50.4)
DISK = (75.6, 177.2, 131.0, 277.0, 16.6, 57.9)
WALL = -98.0  # partition between the supply and the board
