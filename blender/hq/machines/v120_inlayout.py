"""Places inside the Sun Fire V120: plain data in millimetres, in the server's own frame (v120_layout.py). The system board follows a
photo of it from above (doge-11, pixels of the picture at 1900 wide), laid over Sun's own plan of the open server through sixteen
points that both show; the two agree within 5 mm. Sources: v120.sources.md, "Inside".
"""

from machines.v120_layout import tx, ty

ZB = 6.6  # component side of the system board
PHOTO = ((0.459859, 0.0571783, -15.18154), (0.00709146, 0.510867, -17.681875), (4.760877e-06, 1.371144e-04, 1.0))


def spot(px, py):
    """Photo pixels to (x, y) of the server; the picture's upper edge is the rear."""
    u, v, w = (a * px + b * py + c for a, b, c in PHOTO)
    return tx(u / w), ty(v / w)


def field(px, py, w, h):
    """(x, y, wide, deep) of a thing that is w x h pixels on the photo."""
    (x0, _), (x1, _) = spot(px - w / 2, py), spot(px + w / 2, py)
    (_, y1), (_, y0) = spot(px, py - h / 2), spot(px, py + h / 2)
    return *spot(px, py), x1 - x0, y1 - y0


OUTLINE = [(tx(58), 180.0), (-24.4, 180.0), (-24.4, ty(535)), (tx(778), ty(535)), (tx(778), ty(477)), (92.2, ty(477)), (92.2, ty(77)), (3.0, ty(77)), (3.0, 459.0), (tx(58), 459.0)]
BOX = (-208.0, 178.0, 204.0, 461.0)  # what the board's picture covers
SCREWS = [(tx(u), ty(v)) for u, v in ((78, 87), (78, 349), (78, 538), (296, 538), (310, 63), (442, 88), (574, 88), (443, 245), (574, 471), (574, 521), (760, 506))]

BGA = [("lsi", 442, 367), ("sme2300", 627, 432), ("sme2300b", 838, 468), ("sme2411", 461, 728), ("ali", 432, 1043)]
# px, py, w, h, thickness, picture ("" for a plain body), legs on each long side (0: none)
CHIPS = [(390, 541, 70, 90, 3.0, "sme2212", 32), (716, 325, 46, 46, 1.6, "nic", 16), (834, 325, 46, 46, 1.6, "nic", 16), (956, 338, 56, 56, 2.2, "lom", 20), (752, 208, 55, 104, 6.2, "pulse", 8), (830, 208, 55, 104, 6.2, "pulse", 8),
         (334, 230, 42, 58, 1.6, "", 14), (409, 232, 42, 58, 1.6, "", 14), (485, 240, 40, 58, 1.6, "", 14), (313, 327, 66, 38, 1.6, "", 14), (282, 391, 66, 40, 1.6, "", 14), (282, 460, 66, 40, 1.6, "", 14),
         (1047, 207, 38, 30, 1.6, "", 8), (895, 237, 34, 36, 1.6, "", 8), (1277, 305, 36, 75, 2.0, "obp", 12), (258, 235, 26, 34, 1.6, "", 7), (985, 455, 26, 34, 1.6, "", 7), (605, 582, 22, 38, 1.6, "", 8),
         (334, 922, 36, 32, 1.6, "", 7), (155, 1115, 38, 38, 1.6, "", 7), (182, 1207, 26, 38, 1.6, "", 7), (602, 970, 26, 26, 1.6, "", 7),
         (1503, 1137, 36, 68, 1.6, "", 14), (1603, 1137, 36, 68, 1.6, "", 14), (1682, 1137, 36, 68, 1.6, "", 14), (1418, 1190, 44, 40, 4.0, "", 5), (1775, 1150, 44, 40, 4.0, "", 5), (912, 1195, 44, 40, 4.0, "", 5)]  # fmt: skip
CANS = [(617, 237), (551, 275), (551, 332), (531, 365), (440, 490), (305, 515), (373, 637), (366, 720), (515, 828), (432, 815), (645, 238), (598, 345), (680, 513), (553, 495), (565, 652), (757, 516), (747, 385), (888, 300),
        (765, 268), (900, 375), (572, 1045), (580, 1005), (1104, 185), (1103, 1000), (1138, 1000), (1170, 1000), (1202, 1000), (475, 1265), (498, 1265), (1735, 1145), (1023, 520), (180, 1000)]  # fmt: skip
TALL = [(982, 937, "violet"), (975, 985, "ink"), (970, 1043, "ink"), (1018, 1043, "ink"), (920, 1055, "ink"), (917, 1105, "ink"), (1018, 1100, "ink"), (1315, 990, "ink"), (935, 965, "ink")]
CRYSTALS = [(322, 287, 28, 15, "gilt"), (765, 299, 26, 15, "gilt"), (546, 588, 18, 42, "tin"), (595, 940, 38, 18, "tin")]
COIL = (1066, 1058, 26, 66)
BLOCKS = [(685, 97, 48, 28), (160, 145, 56, 24), (180, 1025, 24, 50), (1310, 300, 18, 60), (152, 735, 20, 34), (170, 785, 20, 40)]  # black jumper blocks
POWER = (1205, 1040, 200, 38)
POWER2 = (1285, 1100, 88, 20)
FAN_PLUGS = [(955, 225, 24, 40), (1283, 205, 28, 40)]
FAN3_PLUG = (-36.0, 186.4)
CARD_PLUG = (95, 1212, 88, 26)
CD_PLUG = (325, 1273, 232, 24)
SCA = [(-2.0, 67.1), (111.0, 180.9)]  # x of the two disk sockets
SCA_Y, SCA_Z = (181.6, 199.0), (ZB + 0.2, 18.2)

NVRAM = (30.4, 73.2, 406.0, 436.0)
DIMM_X = [44.8, 58.3, 71.7, 85.0]
DIMM_Y = (257.0, 392.0)
LEAN = 33.0  # degrees between a module and the board
CPU = (-32.6, 295.6)
SINK = (-58.8, -6.5, 265.0, 326.5, 41.0)
PCI = (-198.0, -172.0, 333.0, 427.0)
PCB = 22.6  # underside of the PGX64
CARD = (-171.0, -73.6, 286.6, 460.0)
GOLD = (-178.6, 338.0, 423.0)  # tip of the contacts, their extent

SUPPLY = (97.6, 205.4, 241.0, 474.2, 2.0, 41.2)
FAN4 = (155.0, 197.0, 228.0, 240.8)
SUPPORT = (119.6, 149.6, 221.4, 232.4)
REAR_FANS = (3.8, 91.6, 446.0, 472.8)
FAN3 = (-66.8, -24.8, 92.0, 107.0)
RAIL = (-72.4, -61.6)  # card retainer on the left wall of the duct
WALLS = [(-61.6, -24.0, 35.0), (-61.6, -24.0, 60.0), (-66.9, -23.6, 82.0), (-66.9, -23.6, 108.0), (-62.6, -23.8, 132.0), (-61.6, -23.4, 176.0), (-61.6, -18.0, 206.0), (-61.6, -9.5, 236.0), (-61.6, -5.6, 262.0), (-61.6, -4.8, 300.0)]

DRIVE = (-198.8, -69.6, 6.7, 134.6, 4.9, 18.4)
MEDIA = (-206.0, -70.7, 34.8, 141.0, 20.0)  # sheet over the slim drive: x, y, height
READER = (-205.6, -110.5, 35.6, 124.8, 24.2)  # board of the card reader, its upper face
PADDLE = (-202.0, -101.0, 141.8, 3.0, 36.0)
SCC = (-178.0, -124.0, 14.0, 99.6, 30.6)
HOLDER = (-186.0, -119.0, 25.0, 41.0)
CAGES = ((-22.4, 89.8), (92.6, 205.6))
CAGE_Y = (34.8, 171.0)
DISK = (-16.8, 84.8, 33.6, 179.6, 9.0, 34.4)


def taken():
    """Rectangles on the board where no small part lies: x0, y0, x1, y1."""
    out = []
    for _, px, py in BGA:
        x, y = spot(px, py)
        out.append((x - 20, y - 20, x + 20, y + 20))
    for q in (*[c[:4] for c in CHIPS], *BLOCKS, *[c[:4] for c in CRYSTALS], POWER, POWER2, *FAN_PLUGS, CARD_PLUG, CD_PLUG, COIL):
        x, y, w, h = field(*q)
        out.append((x - w / 2 - 2.4, y - h / 2 - 2.4, x + w / 2 + 2.4, y + h / 2 + 2.4))
    for p in (*CANS, *TALL):
        x, y = spot(*p[:2])
        out.append((x - 5, y - 5, x + 5, y + 5))
    out += [(x - 6, y - 6, x + 6, y + 6) for x, y in (*SCREWS, FAN3_PLUG)]
    out += [(DIMM_X[0] - 8, DIMM_Y[0] - 12, DIMM_X[-1] + 8, DIMM_Y[1] + 12), (NVRAM[0] - 2, NVRAM[2] - 2, NVRAM[1] + 2, NVRAM[3] + 2)]
    out += [(SINK[0] - 4, SINK[2] - 4, SINK[1] + 4, SINK[3] + 4), (PCI[0] - 2, PCI[2] - 2, PCI[1] + 2, PCI[3] + 2)]
    out += [(a - 4, SCA_Y[0] - 3, b + 4, SCA_Y[1] + 3) for a, b in SCA]
    out += [(-186, 438, -84, 462), (-60, 448, 6, 462), (3.0, 440, 93, 462), (-207, 238, -196, 312), (-190, 258, -160, 312), (-190, 196, -128, 212), (-164, 180, -86, 198)]  # connectors at the rear, prints
    return out


FIELDS = ((-206, 182, -62, 260, 0.8), (-150, 260, -62, 330, 0.9), (-170, 330, -62, 440, 1.0), (-62, 330, 28, 448, 1.0), (-4, 200, 92, 250, 0.7), (4, 262, 34, 330, 0.8), (90, 187, 200, 218, 0.9), (22, 396, 92, 440, 0.5))  # fmt: skip


def scatter(seed="flapjack", per=4.2):
    """Chip capacitors and resistors in short rows: how thickly they lie follows the photo, the single places are drawn by lot."""
    from machines import dl380g9_layout as gen9

    return gen9.small(FIELDS, OUTLINE, taken(), seed, per)
