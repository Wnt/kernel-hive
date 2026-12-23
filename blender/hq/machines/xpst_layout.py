"""Where everything sits inside the Dell Dimension XPS T500: plain data, millimetres in the tower frame of xpst_case.

The system board is read off square-on video frames: R4 (an XPS R400 with nearly the same board), U5 (a T500) and U4 (a
T700r), and off the numbered drawing in Dell's owner's manual. Scale and turn come from the ATX mounting holes (157.48 x
154.94 and 124.46 mm apart). A place is (p, d): height above the board's lower edge and distance from its rear edge, as
the board stands in the tower. `rise` fits the board to the card slots of the closed model; its lowest 22 mm are drawn
6 mm shorter there, as the closed model's floor lies that much higher. Sources: xpst.sources.md, "Inside".
"""

from machines.dim8100_layout import Board

BOARD_X = 69.0  # component side of the system board; it looks to -X, the open side
BOARD_REAR = 425.0
DEEP = 196.85
Y0 = BOARD_REAR - DEEP
Z0 = 29.0
CARD_X = 62.0  # lower edge of a card's contacts
CARD_Y = 423.0  # rear edge of a card
CARD_DZ = 5.3  # component side of a card above the middle of its bracket
SLOT_AGP, SLOT_MODEM = 138.9, 57.7


# fmt: off
def rise(p):
    return p + 21.5 if p >= 22.4 else Z0 + p * 0.6652


HIGH = rise(304.8) - Z0

PCI = (103.7, 83.4, 63.0, 42.7, 22.4)
AGP = (123.5, 102.0)
ISA = 7.6
SLOT1 = (221.0, 66.0)
DIMMS = (157.0, 146.6, 136.2)
IDE = ((178.4, 183.2), (178.4, 170.2))  # primary, secondary
FLOPPY = (251.7, 190.9)
POWER = (268.0, 167.5)
POWER3 = (240.5, 180.0)
PANEL = (192.6, 193.2)
FANPLUG = (293.0, 177.0)
BATTERY = (58.4, 178.0)
HOLES = ((298.4, 167.6), (298.4, 20.0), (143.5, 167.6), (143.5, 10.2), (99.5, 10.2), (19.0, 167.6), (19.0, 10.2))
CDIN = (143.0, 18.0)


def place(p, d):
    """(p, d) -> (a, h) of the board's own frame: a up, h towards the rear."""
    return rise(p) - Z0, DEEP - d


def main():
    b = Board("xpsmain", HIGH, DEEP, place, 1.0)
    for p in PCI:
        b.part("pci", p, 82.4, 8.4, 84.8)
    b.part("agp", *AGP, 8.4, 76)
    b.part("isa", ISA, 100, 8.8, 139)
    b.part("slot1", *SLOT1, 138, 10)
    for d in DIMMS:
        b.part("dimm", 226, d, 140, 7.2)
    b.part("header", *IDE[0], 56.8, 8.6, n=20, col="black")
    b.part("header", *IDE[1], 56.8, 8.6, n=20, col="black")
    b.part("header", *FLOPPY, 49.2, 8.6, n=17, col="black")
    b.part("header", *PANEL, 20.3, 5, n=8, col="bare")
    b.part("atx", *POWER, 10, 43.6, n=10, turn=90)
    b.part("plug33", *POWER3, 25, 8.4)
    b.part("battery", *BATTERY, 25, 25)
    b.can(12.5, 186, 11.6, 7.6, "black", "black")  # loudspeaker
    # connectors of the rear, behind the faces of the closed model
    b.box(296.0, 5.5, 15.6, 20, 33, "steel")
    b.box(276.3, 6, 14.6, 22, 20, "steel")
    b.part("ports", 238.6, 6.5, 62, 23)
    b.part("audio", 172.0, 6.5, 44, 23)
    # chips
    b.box(200.5, 110, 34, 34, 1.0, "bga", None)
    b.box(200.5, 110, 28, 28, 1.3, "chip", ["443BX"], lift=1.0)
    b.box(98.5, 169.4, 27, 27, 1.0, "bga", None)
    b.box(98.5, 169.4, 23, 23, 1.2, "chip", ["PIIX4E"], lift=1.0)
    b.box(54.6, 139.4, 20, 14, 2.8, "chip", ["smsc", "FDC37M707"], "nsew", 0)
    b.box(31.8, 181, 18.4, 9, 1.1, "chip", ["FLASH"], "we")
    b.box(217.5, 174, 15.3, 15.3, 2.8, "chip", ["Glue2"], "nsew")
    b.box(68, 26.5, 14.4, 14.4, 1.5, "chip", None, "nsew")  # sound: footprint empty on boards without it
    b.box(37, 20, 7.5, 13, 2.3, "chip", None, "ns")
    b.box(38, 32, 8, 8, 1.6, "chip", None, "nsew")
    b.box(258.7, 118.8, 7.5, 15.6, 2.3, "chip", ["CLOCK"], "ns")
    for p, d, w, h, g in ((27.4, 137.6, 6.4, 9, "we"), (28, 158.2, 5, 8, "we"), (15.5, 140, 5, 8, "we"), (15.5, 152, 5, 8, "we"), (127, 160, 8, 5, "ns"), (129, 135, 8, 16, "ns"),
                          (106, 135, 7, 10, "ns"), (106, 143, 7, 8, "ns"), (183, 34, 14, 8, "ns"), (228, 30, 12, 9, "ns"), (190, 45, 8, 8, "nsew"), (118, 30, 10, 6, "we"),
                          (118, 42, 10, 6, "we"), (264, 27, 6, 5, "ns"), (256, 27, 6, 5, "ns"), (264, 37, 6, 5, "ns"), (256, 37, 6, 5, "ns"), (160, 170, 5, 9, "we"),
                          (128, 188, 9, 4, "ns"), (237, 118, 5, 6, "we")):
        b.box(p, d, w, h, 1.6, "chip", None, g)
    for p, d, w, h in ((150, 119, 4.6, 11.4), (246, 107, 4.6, 11.4), (122, 192, 9, 3.4)):
        b.box(p, d, w, h, 3.4, "crystal")
    for p, d in ((285, 122), (240, 111), (164, 48), (111, 58), (92, 72), (92, 95), (50, 66), (188, 152), (134, 150), (270, 175), (240, 171), (150, 154)):
        b.box(p, d, 3.6, 6.2, 2.6, "tantal")
    # regulator behind the processor: coils in cans, capacitors
    b.box(288, 33, 21, 17, 9, "coilcan")
    b.box(208, 32, 21, 17, 9, "coilcan")
    for p, d in ((279, 51), (266, 53), (253, 51), (240, 51), (228, 52), (194, 52), (247, 36), (234, 36), (240, 25)):
        b.can(p, d, 9.6, 15, "bluecap")
    for p, d in ((73.5, 52), (73.5, 69), (52.8, 88), (52.8, 107), (294, 143), (113, 124), (160, 128)):
        b.can(p, d, 6.3, 5.4, "capgrey")
    for i, c in enumerate(("black", "wgreen", "white")):  # CD IN, TELEPH, AUX IN
        b.box(CDIN[0], CDIN[1] + 6.4 * i, 11.4, 5.4, 8, c)
    b.box(123, 8, 8, 5, 7, "white")  # wake-up on LAN
    b.box(*FANPLUG, 5, 9.6, 8, "white")
    b.box(291, 128, 5, 9.6, 8, "white")
    b.box(216, 194, 5, 5, 6, "black")
    b.part("header", 20.5, 184, 7.6, 2.5, n=3, col="bare")
    # drawn only
    for p, d in HOLES:
        b.ink("hole", p, d, 10, 10, ring=True)
    for p, d, w, h in ((61, 194.4, 0, 0), (108, 194.6, 0, 0)):
        b.ink("barcode", p, d, 64 if p < 100 else 28, 4.4)
    for p, d, s, mm in ((79, 137, "CE", 5.0), (79, 143, "c UR us", 2.2), (72, 188.5, "E139761", 3.0), (45.4, 188, "BIOS CONFIG", 1.4), (74, 171, "BATTERY + SIDE UP", 1.3), (113, 152, "PC/PCI", 1.4),
                        (178, 176.7, "PRI IDE", 1.4), (178, 163.8, "SEC IDE", 1.4), (252, 184.6, "FLOPPY", 1.4), (268, 159.6, "POWER", 1.4), (227, 180, "3.3", 1.4), (201, 131, "BANK 0", 1.3),
                        (132, 62, "AGP", 1.6), (289, 119, "FAN", 1.4), (152, 18, "CD IN", 1.2), (152, 24.4, "TELEPH", 1.2), (152, 30.8, "AUX IN", 1.2), (296, 177, "J7M1", 1.3), (203, 193, "J8H1", 1.2)):
        b.ink("word", p, d, text=s, mm=mm)
    for i, p in enumerate(PCI):
        b.ink("word", p + 7, 131, text=f"PCI{i + 1}", mm=1.4)
    b.ink("word", 14, 24, text="ISA1", mm=1.4)
    for poly in ([(262, 100), (262, 128), (222, 128), (222, 132), (184, 132), (184, 86), (222, 86), (222, 100)], [(150, 90), (185, 90), (185, 128), (132, 128), (132, 98)],
                 [(116, 146), (130, 158), (126, 182), (80, 182), (80, 146)], [(292, 22), (292, 58), (182, 58), (182, 22)], [(30, 138), (70, 138), (70, 172), (30, 160)]):
        b.prints.append(dict(kind="ground", pts=[b.mm(*q) for q in poly]))
    for p0, d0, p1, d1, n in ((150, 74, 300, 104, 420), (225, 104, 300, 130, 620), (125, 104, 182, 130, 460), (130, 130, 150, 190, 300), (82, 128, 118, 190, 260), (26, 126, 78, 172, 420),
                              (4, 150, 30, 176, 130), (182, 10, 300, 58, 520), (110, 6, 180, 60, 720), (8, 6, 108, 38, 640), (88, 42, 98, 124, 130), (68, 42, 78, 124, 150), (48, 42, 57, 124, 130),
                              (28, 42, 37, 124, 90), (215, 160, 300, 192, 260), (12, 30, 18, 128, 90), (145, 176, 150, 196, 40), (106, 42, 118, 62, 70)):
        b.scatter(p0, d0, p1, d1, round(n * 0.55), p0 * 7 + d0)
    return b


def graphics():
    """AGP card. U1 shows its upper, bare side; the component side follows the card of U3: black heat sink, blue socket."""
    b = Board("xpsagp", 158.0, 92.0, lambda x, y: (x, y), 1.0)
    b.part("sink", 94, 48, 42, 42)
    for x, y in ((136, 62), (136, 34)):
        b.box(x, y, 11, 21, 1.2, "chip", None, "we")
    b.box(52, 40, 14, 10, 2.4, "chip", None, "ns")
    b.box(56, 66, 11, 9, 2.0, "chip", None, "nsew")
    b.box(70, 26, 11, 4.5, 3.6, "crystal")
    for x, y in ((40, 74), (40, 30), (120, 80), (28, 24)):
        b.can(x, y, 6.3, 5.4, "capgrey")
    for x, y in ((22, 84), (150, 84), (150, 18)):
        b.ink("hole", x, y, 3.4, 3.4)
    for x0, y0, x1, y1, n in ((24, 16, 66, 84, 230), (68, 72, 128, 88, 90), (116, 18, 128, 78, 60), (66, 14, 118, 24, 50), (142, 24, 154, 78, 60)):
        b.scatter(x0, y0, x1, y1, n, x0 + y0)
    b.edge = [(60.0, 82.7), (84.8, 103.7), (105.8, 129.5)]
    b.low, b.gold = 11.0, 9.6
    return b


def modem():
    """PCI modem. U1 shows its upper side, with the black module that joins the line; the component side was seen only at its edge."""
    b = Board("xpsmodem", 160.0, 98.0, lambda x, y: (x, y), 1.0)
    b.box(74, 50, 20, 20, 1.6, "chip", None, "nsew")
    b.box(108, 52, 14, 14, 1.6, "chip", None, "nsew")
    b.box(100, 30, 14, 9, 2.4, "chip", None, "ns")
    b.box(9.5, 74.7, 17, 14, 11.6, "black")
    b.box(40, 78, 34, 22, 9, "chip")
    b.box(124, 90, 11, 6, 8, "wgreen")
    b.box(120, 34, 11, 4.5, 3.6, "crystal")
    for x, y in ((56, 30), (88, 72), (132, 70)):
        b.can(x, y, 6.3, 5.4, "capgrey")
    b.scatter(26, 16, 152, 92, 260, 5)
    b.edge = [(39.5, 104.0), (106.5, 121.0)]
    b.low, b.gold = 9.6, 8.2
    return b


def boards():
    return [main(), graphics(), modem()]


# --- sheet metal, all in tower millimetres -----------------------------------------------------
PSU = (-76.0, 74.0, 289.0, 427.6, 341.5, 427.6)  # x0 x1 y0 y1 z0 z1
CAGE = (35.0, 181.0, 278.0, 427.0)  # y0 y1 z0 z1
FAN = (-19.8, 281.0)
FAN_Y = (381.0, 406.0)
DUCT = [(411, 339), (384, 339), (366, 327), (333, 316), (333, 212), (338, 203), (362, 203), (386, 231), (411, 231)]  # y, z of its near side
DUCT_X = (-70.0, 27.0)
BEAM = (37.0, 427.0, 139.0, 158.0)  # y0 y1 z0 z1
DISK = (-75.0, 26.6, 58.0, 83.4, 35.0, 181.0)
FLOPPY_BOX = (-73.4, 27.6, 32.0, 160.0, 237.4, 262.4)
BRACKET = (71.0, 183.0, 206.0, 230.0)
WALL = (36.0, 427.0, 29.0, 427.0)
FLOOR = (36.0, 427.0, -78.0, 79.0)
OPTICAL = (-73.4, 72.6, 8.0, 229.0, 376.0, 417.0)
# fmt: on
