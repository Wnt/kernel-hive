"""Where everything sits on the two boards of the Macintosh 128K.

LOGIC     read off a video still of the board from straight above, scaled by the 2.54 mm pitch of the
          68000's 64 legs; the upper and lower margin from a second still laid over the first.
ANALOG    outline from a square-on photo of the sister machine without its rear case, flattened by the
          measured profile of the front: the board follows the front, so its frame is that of apple.py
          before the front leans. Parts from a still taken at an angle, flattened by the outline, the
          mains inlet, the switch, the battery box and the holes over the three adjusters. Places to
          about 5 mm, heights by eye: ESTIMATED.
"""

from machines.indy.layout import Board

LOGIC = Board((221, 221), (0, 0, 0))
ANALOG = Board((248, 281), (0, 0, 0))
EDGE = (22, 339)  # its upper front corner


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
    """Place behind the upright front (depth, height) -> place on the analog board."""
    return y - EDGE[0], EDGE[1] - z


ANALOG_EDGE = [A(*p) for p in ((22, 339), (22, 58.5), (268, 58.5), (240.6, 294), (208.5, 338))]
# cans standing: depth, height in the case, diameter, length, colour, colour of the top
CANS = ((158, 195.5, 15, 38, "capred", "captop"), (167.5, 212.5, 15, 38, "capred", "captop"), (142, 150, 14, 36, "capred", "captop"), (184, 110, 14, 38, "sigma", "captop"), (179.5, 132.5, 14, 38, "sigma", "captop"),
        (81.5, 147.5, 15, 35, "sigma", "captop"), (77, 184.5, 18, 30, "sigma", "captop"), (108, 322, 20, 45, "capnavy", "captop"), (204, 319.5, 10, 22, "capred", "captop"),
        (159, 261, 10, 20, "sigma", "captop"), (47.5, 74.5, 9, 16, "capred", "captop"), (63.5, 269.5, 9, 14, "capnavy", "captop"), (132.5, 256.5, 8, 14, "sigma", "captop"))  # fmt: skip
# blocks: depth, height in the case, size along both, tall, colour
LUMPS = ((193.5, 149.5, 8, 20, 15, "filmred"), (218.5, 153, 20, 12, 17, "tape"), (67, 323, 28, 9, 15, "filmred"), (45, 174, 12, 4.4, 8, "filmred"), (55.5, 194.5, 12, 4.4, 8, "filmred"), (44, 217.5, 12, 4.4, 8, "filmred"),
         (117, 248, 7.2, 19.4, 4, "chip"), (101, 237, 7.2, 19.4, 4, "chip"), (76.5, 239, 7.2, 19.4, 4, "chip"), (61.5, 245, 7.2, 10, 4, "chip"), (130.5, 233.5, 5, 12, 9, "filmred"), (48.5, 248, 5, 5, 8, "chip"))  # fmt: skip
DISCS = (
    (199, 224.5, 13),
    (197.5, 234, 13),
    (196.5, 243.5, 13),
    (142, 272.5, 17),
    (219.5, 132.5, 15),
    (46, 295, 11),
)  # ceramic, standing
CHOKES = ((154, 175, 18), (63.5, 210, 16), (55, 304.5, 20))
TRIMMERS = ((199.5, 261.5), (204, 283))
RESISTORS = [("res", *A(y, z), up) for y, z, up in (
    (176.5, 259.5, False), (176, 265.5, False), (175.5, 271, False), (146.5, 242.5, True), (151, 242.5, True), (124.5, 270.5, False), (124, 276.5, False), (93, 258, False), (92.5, 264, False), (92.5, 270, True),
    (78, 262, True), (82, 262, True), (86, 226, False), (101.5, 222, False), (65.5, 228, True), (206.5, 301.5, False), (198, 188.5, True), (197, 169.5, False), (185.5, 183.5, True), (171.5, 240.5, True), (134.5, 113, True),
    (142.5, 113.5, True), (40, 135.5, True), (46.5, 136, True), (59, 125.5, False), (39, 244.5, True), (40, 269.5, True), (94, 333.5, False), (139, 333.5, False), (171.5, 331.5, False))]  # fmt: skip
RESISTORS += [
    ("diode", *A(y, z), up)
    for y, z, up in (
        (176, 323, False),
        (115.5, 272.5, True),
        (110.5, 272.5, True),
        (185.5, 169, True),
        (151, 137.5, False),
        (72.5, 283.5, True),
        (190, 303.5, False),
    )
]
