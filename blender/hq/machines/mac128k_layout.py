"""Where everything sits on the two boards of the Macintosh 128K.

LOGIC     read off a video still of the board from straight above, scaled by the 2.54 mm pitch of the
          68000's 64 legs; the upper and lower margin from a second still laid over the first.
ANALOG    a still taken at an angle, flattened by the outline of the board and the known places of the
          mains inlet, the switch and the battery box. Places to about 5 mm, heights by eye: ESTIMATED.
"""

from indy_layout import Board

LOGIC = Board((221, 221), (0, 0, 0))
ANALOG = Board((250, 250), (0, 0, 0))


def _at(rows, dx=5, dy=15):
    return [(r[0] - dx, r[1] - dy, *r[2:]) for r in rows]


def _dip(x, y, w, *lines, h=6.8, tall=4.4, sides=""):
    return (x, y, w, h, tall, "dip" + sides, 0, lines)


_RAM = [92.5 + 11.65 * i for i in range(8)]
CHIPS = _at([
    _dip(17.5, 30, 19.3, "74LS257"), _dip(45.5, 29.5, 19.3, "74LS257"), _dip(79, 28.5, 25, "PAL16R8", "342-0254"), _dip(119, 28, 25, "PAL16L8", "342-0256"),
    _dip(17.5, 44.5, 19.3, "74LS257"), _dip(45.5, 44, 19.3, "74LS253"), _dip(79, 43.5, 25, "HAL16R4CN", "342-0255-A"), _dip(119, 43.5, 25, "HAL16L8CN", "342-0250-A"),
    _dip(17.5, 60, 19.3, "74AS253"), _dip(45.5, 59, 19.3, "74AS253"), _dip(119, 57.5, 25, "HAL16R8CN", "342-0252-A"),
    _dip(17.5, 75.5, 19.3, "74AS253"), _dip(45.5, 74.5, 19.3, "74AS253"), _dip(115.5, 73, 17.8, "74LS04N"),
    *[_dip(19.5, y, 19.3, "M3764-20RS", "OKI") for y in _RAM], *[_dip(48, y, 19.3, "M3764-20RS", "OKI") for y in _RAM],
    (82, 115.5, 20.6, 81.3, 5.2, "dip:h", 90, ("HD68000-8",)),
    _dip(126.5, 97.5, 37, "3256", "\u00a9APPLE 83", "342-0220-A", h=13.7), _dip(127, 124.5, 37, "VTI 23256-1023", "342-0221-A", "\u00a9APPLE 83", h=13.7),
    _dip(127.5, 153, 37, "344-0041-A", "\u00a9 APPLE 1983", h=13.7), _dip(136, 182, 52, "Z8530PC", "\u00a9 1982 AMD", h=13.7),
    _dip(137, 209, 52, "SYP6522", "338-6522-A", h=13.7),
    _dip(84, 168, 25, "74LS244N"), _dip(84.5, 185, 25, "74LS244N"), _dip(84, 199.5, 25, "HAL16R8CN", "342-0253-A"), _dip(83, 215, 19.3, "74LS161"),
    _dip(49.5, 185, 19.3, "SN74LS166AN"), _dip(50, 201, 19.3, "SN74LS166AN"), _dip(50.5, 215, 19.3, "74LS161"),
    _dip(160, 85, 19.3, "AM26LS32PC"), _dip(160, 99.5, 19.3, "AM26LS30PC"), _dip(155, 112.5, 9.4, "LM311"), _dip(175, 111, 9.4, "LF353"),
    _dip(176, 179.5, 17.8, "MC14016", "BCP"), _dip(174, 211, 9.4, "344-0040"),
])  # fmt: skip
# solid blocks: x, y, w, h, tall, colour
BLOCKS = _at([
    (75.5, 58, 19.5, 7, 4.6, "amber"), (18, 82, 28, 2.8, 8.4, "sigma"), (48, 82, 28, 2.8, 8.4, "sigma"),
    (208, 101.5, 6.6, 25, 5, "amber"), (195, 147, 7.6, 25, 5, "amber"), (212, 191, 6.6, 25, 5, "amber"),
    (157.5, 38.5, 19.5, 11.5, 5, "silver"), (193.5, 128, 10.4, 6, 1.4, "silver"), (193.5, 120, 10.4, 10, 4.6, "chip"),
    (187.5, 211, 3, 9, 3, "silver"),
])  # fmt: skip
RINGS = _at([(186, 40, 8), (190.5, 92, 8)])
SOCKET_POWER = (167 - 5, 61.5 - 15, 44, 8.4)  # J7, to the analog board
SOCKET_DISK = (211.5 - 5, 147 - 15, 8, 32)  # J6, ribbon cable
_RES = {76: (129, 133, 136.5), 73: (175.5, 179, 183, 189.5), 128: (164, 168, 172.5, 175.5, 179), 144: (165, 168.5, 172.5, 176, 179.5, 183), 161: (162, 165.5, 169, 172.5, 176.5),
        195: (168.5, 172.5, 188, 192.5, 196), 213: (191, 194.5, 198, 201.5), 40: (132, 135.5, 139, 142.5, 146), 27: (159, 163, 167)}  # fmt: skip
_CAPS = [(31.5, 44), (32, 59.5), (31.5, 74.5), (33.5, 104), (33.5, 127), (33.5, 150), (33.5, 174), (60, 59), (60.5, 73), (62, 92), (62, 114), (62.5, 137), (63, 161), (64, 185), (65.5, 214),
         (97, 58), (103, 43), (103.5, 74), (104, 93), (105, 119), (106, 150), (100.5, 168), (107, 177), (101.5, 198), (108, 205), (166, 113), (165.5, 178), (171, 73), (182.5, 126), (180, 161),
         (183.5, 161), (176.5, 195), (180, 195), (208, 57), (208.5, 73)]  # fmt: skip
AXIAL = _at([(142.5, 69.5, True), (158.5, 141.5, True), (192.5, 172, True)])
AXIAL = [("bluecap", *q) for q in AXIAL]
AXIAL += [("res", x - 5, y - 15, True) for y, xs in _RES.items() for x in xs]
AXIAL += [("res", x - 5, y - 15, True) for x, y in ((96, 42), (99.5, 147), (98, 212), (102, 212))]
AXIAL += [("cap", x - 5, y - 15, True) for x, y in _CAPS]
SILK = _at([
    (126, 109.4, 0, "ROM HI", 1.9), (124, 137.4, 0, "ROM LOW", 1.9), (121, 165.6, 0, "IWM", 1.9), (123, 193.4, 0, "8530", 1.9), (98.2, 113, 270, "68000", 2),
    (164, 93.2, 0, "26LS30", 1.7), (147, 88, 270, "26LS32", 1.7), (147.6, 115, 270, "LM311", 1.7), (174, 104.6, 0, "LF353", 1.7), (120, 51.4, 0, "TSG", 1.7), (122, 65, 0, "LS04", 1.7),
    (67.4, 170, 270, "LS244", 1.7), (77, 192, 0, "LS244", 1.7), (69, 200, 270, "ASG", 1.7), (44, 192.6, 0, "LS166", 1.7), (44, 208, 0, "LS166", 1.7), (27, 193, 0, "AS253", 1.7),
    (53, 52.6, 0, "AS253", 1.7), (55, 67.6, 0, "AS253", 1.7), (61.4, 127, 270, "RAM", 1.7), (187.6, 180, 270, "4016", 1.7), (165.6, 211, 270, "CLK", 1.7), (200.6, 142, 270, "FILTER", 1.9),
    (142, 18.4, 0, "Macintosh", 4), (18, 196, 270, "128K ONLY", 1.3), (28, 214.6, 0, "512K ONLY", 1.3),
    *[(8.6, y, 270, str(i + 1), 2.6) for i, y in enumerate((30, 45, 60, 75, *_RAM, 187, 200, 214))],
])  # fmt: skip


def A(y, z):
    """Place in the case (depth, height) -> place on the analog board."""
    return y - 22, 312 - z


ANALOG_EDGE = [A(*p) for p in ((24, 311), (24, 64), (244, 64), (270, 252), (270, 258), (245.5, 311))]
# cans standing: depth, height in the case, diameter, length, colour, colour of the top
CANS = ((158, 165, 15, 38, "capred", "captop"), (170, 180, 15, 38, "capred", "captop"), (138, 128, 14, 36, "capred", "captop"), (176, 96, 14, 38, "sigma", "captop"), (174, 113, 14, 38, "sigma", "captop"),
        (78, 128, 15, 35, "sigma", "captop"), (74, 158, 18, 30, "sigma", "captop"), (112, 291, 20, 45, "capnavy", "captop"), (228, 288, 10, 22, "capred", "captop"),
        (166, 226, 10, 20, "sigma", "captop"), (46, 76, 9, 16, "capred", "captop"), (60, 236, 9, 14, "capnavy", "captop"), (136, 222, 8, 14, "sigma", "captop"))  # fmt: skip
# blocks: depth, height in the case, size along both, tall, colour
LUMPS = ((190, 126, 8, 20, 15, "filmred"), (216, 128, 20, 12, 17, "tape"), (64, 292, 28, 9, 15, "filmred"), (42, 150, 12, 4.4, 8, "filmred"), (52, 167, 12, 4.4, 8, "filmred"), (40, 187, 12, 4.4, 8, "filmred"),
         (118, 214, 7.2, 19.4, 4, "chip"), (100, 204, 7.2, 19.4, 4, "chip"), (74, 206, 7.2, 19.4, 4, "chip"), (58, 212, 7.2, 10, 4, "chip"), (132, 200, 5, 12, 9, "filmred"), (44, 215, 5, 5, 8, "chip"))  # fmt: skip
DISCS = (
    (206, 190, 13),
    (206, 199, 13),
    (206, 208, 13),
    (148, 238, 17),
    (214, 112, 15),
    (40, 262, 11),
)  # ceramic, standing
CHOKES = ((152, 148, 18), (60, 180, 16), (50, 272, 20))
TRIMMERS = ((206, 225), (218, 247))
RESISTORS = [("res", *A(y, z), up) for y, z, up in (
    (186, 224, False), (186, 230, False), (186, 236, False), (150, 208, True), (155, 208, True), (128, 236, False), (128, 242, False), (92, 224, False), (92, 230, False), (92, 236, True),
    (76, 228, True), (80, 228, True), (84, 194, False), (100, 190, False), (62, 196, True), (228, 268, False), (200, 158, True), (196, 142, False), (186, 154, True), (178, 206, True), (128, 100, True),
    (136, 100, True), (38, 120, True), (44, 120, True), (56, 112, False), (34, 212, True), (34, 236, True), (96, 304, False), (150, 304, False), (190, 302, False))]  # fmt: skip
RESISTORS += [
    ("diode", *A(y, z), up)
    for y, z, up in (
        (194, 292, False),
        (118, 238, True),
        (112, 238, True),
        (184, 142, True),
        (146, 118, False),
        (70, 250, True),
        (208, 270, False),
    )
]
