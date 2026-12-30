"""Where everything sits inside the NeXTcube, and on its two boards. Plain data, read by artwork and geometry.

CPU     040 board, read off one square-on photograph of its component side (a free picture of the museum's own gallery),
        scaled on the connectors of the rear edge: good to about 1 mm.
ND      NeXTdimension, read off the picture in NeXT's brochure N6030 after flattening it on the board's corners: good to
        about 4 mm, and up to 6 mm beside tall parts. The connectors stand where the photograph of a real cube's rear
        shows them. The JPEG chip of the brochure never shipped (data sheet 1M4874), so its place is empty here.
UNITS   drives, supply, cage: from photographs of open machines, on the slots and openings of the closed model. Depths and
        what stands behind the supply: ESTIMATED.

Pages of the boards: x from the front edge (backplane) to the rear, y down from the top edge, seen on the component side.
Only markings that can be read in the pictures are printed. The same millimetres are used in the machine: `PLACE` puts the page upright, components towards +x.
"""

from machines.indy.layout import Board

SIZE = (265.4, 270.6)
FRONT, TOP = 25.6, 291.9  # where the page's corner stands: y and z of the machine
CPU_FACE, ND_FACE = -99.2, 88.6  # x of the component sides
CPU = Board(SIZE, (FRONT, TOP, CPU_FACE))
ND = Board(SIZE, (FRONT, TOP, ND_FACE))

_FIL = ("FIL-MAG", "23Z109SM", "TWN 9149")


def _p(x, y, w, h, tall, kind, rot, *lines):
    return (x, y, w, h, tall, kind, rot, lines)


def so(x, y, w, h, side, *lines):
    return _p(x, y, w, h, 2.0, f"so:{side}", 90 if side == "h" else 0, *lines)


CPU_PARTS = [
    _p(169, 22, 24, 24, 3.8, "plcc", 0), so(152, 15, 4, 11, "h"), so(166, 47, 8, 9, "h"), so(166, 60, 8, 5, "v", "74F00"),
    so(157, 76, 8, 5, "v"), so(157, 87, 8, 5, "v", "220G"), _p(172, 82, 19, 19, 4.4, "plcc", 0, "MCM56824AFN35", "XQDAD9150"),
    so(175, 102, 7.4, 17, "h"), _p(205, 109, 24, 24, 4.2, "plcc", 0, "NCR  53C90A", "CP09548", "609-3400475", "9126R"),
    _p(203, 84, 16, 16, 4.2, "plcc", 0, "AM8530H-4JC", "© 1986 AMD"), _p(202, 66, 11.6, 11.6, 4.2, "plcc", 0),
    *[so(x, 15, 5, 8, "h") for x in (201, 211, 221)], so(197, 39, 8, 5, "v", "9119", "1K0G"), so(197, 50, 8, 5, "v", "9126", "10K0G"),
    _p(214, 29, 10, 12, 4, "plcc", 0), _p(214, 53, 11, 11, 4, "plcc", 0, "74F711D"), so(222, 70, 5, 9, "h", "220G"),
    *[so(246, y, 7.6, 11, "h", *_FIL) for y in (18, 34, 51, 70, 97, 120, 155)],
    so(198, 132, 9, 9, "h"), so(214, 134, 10, 7.6, "v", *_FIL), _p(209, 150, 17, 8, 3, "so:v", 0), so(195, 161, 8, 13, "h"),
    so(220, 179, 10, 7.6, "v", *_FIL), _p(238, 204, 9, 9, 3.6, "plcc", 0), so(188, 204, 8, 5, "v", "AC109"), so(184, 214, 8, 5, "v", "500G"),
    so(184, 226, 8, 6, "v", "9119", "1K0G"), _p(189, 240, 11.6, 11.6, 4, "plcc", 0), so(183, 252, 8, 5, "v"),
    so(195, 227, 8, 9, "h"), so(242, 221, 7, 5, "v"), so(238, 233, 5, 8, "h"),
    *[_p(x, 109, 11.6, 11.6, 4.2, "plcc", 0, "SC4359HFN", "QHM59138") for x in (29, 50, 75, 98)],
    *[so(x, 125, 10, 5, "v", "9124", "220G") for x in (21, 34, 47)], *[so(x, 138, 10, 5, "v", "9124", "220G") for x in (21, 34)],
    *[so(x, y, 8, 5, "v", "74F253") for x in (60, 73) for y in (125, 136)], so(107, 125, 10, 5, "v", "9135", "10K0G"), so(91, 125, 8, 11, "h"),
    _p(34, 165, 28, 28, 3.6, "qfp", 180, "MOTOROLA", "SC38PG017CG01", "UUBC9143"), so(158, 134, 8, 5, "v", "74F00"), so(178, 128, 11, 8, "v", "S 74F711D", "0C16Y28"),
    so(173, 117, 8, 5, "v", "74F219"), so(186, 117, 8, 5, "v", "74F00"), _p(27, 206, 11.6, 11.6, 4.2, "plcc", 0, "MC88915"), so(44, 196, 8, 5, "v", "74F00"),
    *[so(x, 203.5, 9, 5, "v", s, "220G") for x, s in ((57, "AC109"), (68.5, "9135"), (83, "9124"), (98, "9119"), (112, "F0074"))],
    _p(137, 209, 11, 11, 4, "plcc", 0, "SC4359HFN"), so(134, 231, 5, 9, "h", "9124", "220G"),
    _p(223, 157, 8.6, 26, 8, "box:black", 90, "PT3877", "CHINA M"), _p(211, 190, 6, 8, 5, "box:cream", 0), _p(215, 226, 20, 13, 6, "box:xtal", 180, "100.000 MHz"),
    _p(231, 174, 4.6, 6.4, 5, "box:cap", 0), _p(236, 180, 4.6, 6.4, 5, "box:cap", 0), _p(222, 60, 6, 5, 3, "box:coil", 0), _p(231, 58, 6, 5, 3, "box:coil", 0),
    _p(158, 46, 3.4, 8, 3, "box:cream", 0),
]  # fmt: skip
SIMM30 = [4.0 + 7.4 * i for i in range(16)]  # sockets for 30-way modules
SIMM30_Y = (50.5, 97.0)
FITTED = 8  # 32 MB: eight modules of 4 MB, in fours
ROM = (138, 28, 32)
CELL = (140, 66, 18, 44)
SLOT = (189, 55, 7.4, 104)
GRIDS = [(91, 167, 49.3), (158, 167, 49.3)]  # NeXT's two gate arrays
DSP = (150, 113, 34)
PROC = (90, 235, 46)
SINKS = [(88, 238, 34, 34, 8, 8, 6.6), (220, 247, 26, 26, 7, 7, 4.0)]  # 68040, video converter: x, y, w, h, fins, foot
BUS_CHIP = (34, 240, 40)
ZIPS = [(161, 212 + 6.6 * i) for i in range(8)]  # lying across
HEADERS = [(234.5, 31, 20), (234.5, 77, 10), (234.5, 130, 25)]  # pins in a row; the last takes the SCSI ribbon
CANS = [(208, 39, 5.4, 6), (225, 39, 5.4, 6), (115, 108, 8.4, 12), (4.6, 109, 8.4, 12), (117, 260, 6, 7), (135, 261, 6, 7), (189, 263, 6, 7),
        (201, 191, 9, 13), (223, 208, 8.4, 12), (226, 189, 6, 7)]  # fmt: skip
COIL = (208, 204, 14, 10, 9)
TEAL = [(46, 205), (46, 211), (201, 183), (226, 199)]
RAIL = 125.5  # bright stiffener
RAIL_Y = (11, 135, 257)
BUS = (174, 260)  # the plug for the backplane, at the front edge

ND_PARTS = [
    *[_p(90, y, 11.6, 11.6, 4.2, "plcc", 0, "MOTOROLA") for y in (47, 65, 83, 101, 119)], *[_p(107, y, 9, 9, 3, "plcc", 0) for y in (47, 65, 83, 101, 119)],
    so(108, 27, 7.6, 11, "h"), *[so(x, y, 7.6, 15, "h") for x in (135, 150) for y in (20, 42)],
    _p(138, 63, 20, 20, 4.4, "plcc", 0, "MOTOROLA"), _p(138, 90, 20, 20, 4.4, "plcc", 0, "MOTOROLA"),
    *[_p(171, y, 23, 24, 3.6, "qfp", 90, "PHILIPS", "SAA") for y in (33, 65, 100)],
    _p(195, 57, 12, 12, 4.2, "plcc", 0), _p(211, 57, 12, 12, 4.2, "plcc", 0), *[so(x, 72, 5.4, 9, "h") for x in (194, 209, 220)],
    _p(230, 24, 17, 8, 2.4, "so:v", 0), _p(230, 88, 17, 8, 2.4, "so:v", 0), so(229, 104, 9, 9, "v"), so(210, 91, 7, 12, "h"),
    *[so(x, 108, 5.4, 9, "h") for x in (133, 142, 153)], _p(131, 129, 9, 9, 4, "plcc", 0),
    *[_p(209, y, 7, 6.4, 5, "box:coil", 0) for y in (15, 23.5, 32, 40.5)], _p(245, 30, 7, 14, 8, "box:black", 90, "14.318-4"), _p(202, 108, 18, 10, 4.6, "box:coil", 0),
    *[so(x, 191, 7.6, 14, "h") for x in (43, 59, 77, 95, 110)], *[so(x, 208, 7.6, 14, "h") for x in (43, 59, 77, 95, 110)],
    _p(20, 193, 17, 17, 4, "plcc", 0), so(62, 238, 7.6, 11, "h"), _p(63, 257, 6, 8, 4, "box:cap", 0),
    _p(151, 230, 24, 24, 3.6, "qfp", 180, "MOTOROLA"), _p(135, 259, 11.6, 11.6, 4.2, "plcc", 0), so(154, 251, 9, 5, "v"),
    so(154, 262, 9, 5, "v"), _p(181, 263, 20, 12, 6, "box:coil", 0), _p(226, 263, 20, 12, 6, "box:coil", 0), _p(204, 264, 9, 9, 4, "plcc", 0),
]  # fmt: skip
ND_SIMM = [8.0 + 10.16 * i for i in range(8)]  # cream sockets for 72-way modules
ND_SIMM_Y = (66.0, 118.0)
GATE = (36, 157, 50.4)
EMPTY = (89, 157, 39)  # the place of the compression chip
I860 = (90, 245, 42)
RAMDAC = (208, 234, 43)
VRAM = [(139.5 + 6.9 * i, y) for y in (142.5, 181.5) for i in range(16)]  # 32 chips on edge: 4 MB
ND_RAIL = 117.5
ND_CANS = [(191, 100, 5.4, 6), (214, 96, 5.4, 6), (238, 12, 5.4, 6), (216, 46, 5.4, 6), (238, 40, 5, 6), (238, 47, 5, 6), (248, 84, 5, 6)]
CHOKES = [(168, 13, 6), (183, 12, 6), (186, 85, 6), (201, 84, 6), (180, 211, 6)]  # copper windings on black feet

# --- units: x0, x1, y0, y1, z0, z1 in the machine ---
CAGE = (-74.0, 74.0, 13.0, 286.0, 16.0, 293.2)
OPTICAL = (-72.0, 72.0, 8.4, 214.0, 117.5, 200.0)
DISK = (-72.0, 72.0, 34.0, 240.0, 206.0, 288.0)
PSU = (-71.5, 71.5, 40.0, 286.0, 17.0, 109.0)
BACK = (-138.0, 138.0, 23.5, 116.5)  # backplane: x and z
BACK_Y = 9.0
FAN = (2.9, 213.0, 119.0, 25.4)  # x, z, side, thickness
PLACES = (-133.0, CPU_FACE, ND_FACE, 122.0)  # x of the four board places
SHEET = 1.2
