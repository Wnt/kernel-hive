"""Where everything sits on the main board of the Sun Blade 1000 and on the boards that plug into it. No Blender, no Pillow: artwork
and model read the same table. Millimetres. Main board: a runs from the rear edge to the front, h upwards from the lower edge, seen from
the open side. Processor module: a from its rear end to the front, h from the main board towards the open side.

Main board: read off a slanted photo of the bare board (emolevy-ft5938-1.jpg), squared with its straight edges and scaled on the 20.32 mm
pitch of the card slots, and off Sun's straight photo of the open machine, which wins where both show a thing. About 4 mm, 8 mm in the
upper rear corner. Processor module: photos suoritin-ft5675-1.jpg and suoritin-ft6002-1/2.png, about 5 mm; its cover from Sun's photo,
1 mm. Resistors and small capacitors stand as thickly as in the photos, their single places are invented. Audio module: ESTIMATE.
"""

from machines import ultra80_layout as u80

Board, CARD_Z, FACE, H0 = u80.Board, u80.CARD_Z, u80.FACE, u80.H0
A0 = 263.5  # y of the main board's rear edge
W, H = 279.5, 416.0
CPU_Z = [286.0, 222.0]  # processor boards 0 and 1: their component side looks down
CPU_A0 = 230.0  # y of a module's rear end
CPU_X = 2.6  # its edge at the main board
CPU_H = 111.5  # from there to the face of its cover
CPU_W = 240.0
DIMM_A = 151.0
DIMM_H = [362.7, 353.5, 344.3, 335.5, 326.3, 317.3, 308.5, 299.0]
FITTED = [353.5, 335.5, 317.3, 299.0]  # one bank of four, as in the photo of a used machine
SINK = (115.0, 179.0, 135.0, 187.0)  # finned heat sink of the main board: a, h limits
PLUGS = {
    "J3601": (200.0, 378.5, 80.0, 21.0),
    "J3603": (165.0, 407.5, 30.0, 10.5),
    "J3608": (203.0, 407.5, 25.0, 10.5),
}
PINS = {"J3601": 28, "J3603": 14, "J3608": 10}  # service manual, appendix B
WINDOWS = ((14.6, 26), (83.4, 94.6), (114.6, 125), (145, 156), (213.4, 224))  # small openings in a module's cover


def main():
    b = Board("b1main", W, H)
    slot = [z - H0 for z in CARD_Z]
    for i, n in ((3, None), (4, "J2501"), (5, "J2401"), (6, "J2301")):
        h = 96.1 if i == 3 else slot[i]
        b.put("pci", 102.7, h, 128.5, 8.6, 11.4, "ivory", n=94)
        if n:
            b.say(52, h + 7.6, n, 1.7)
    for h, n in ((116.4, "J4501"), (75.9, "J4401")):
        b.put("pci", 186, h, 112, 9.4, 13, "socket", n=60)
        b.say(226, h - 7.6, n, 1.7)
    b.put("pci", 75, 76, 70, 8.6, 11.4, "socket", n=60)
    b.put("pci", 47, slot[0], 46, 8.6, 11.4, "socket", n=40)
    for h in DIMM_H:
        b.put("dimmb", DIMM_A, h, 178, 7.0, 9, "black")
    for h in (267.0, 203.0):  # the two halves of each processor connector
        for a in (94.5, 202.5):
            b.put("pci", a, h, 105, 9.0, 5, "black", n=80)
        for a in (148.5, 262):
            b.put("box", a, h + (0 if a > 200 else 9), 7, 7, 5, "alu")
    for a in (75, 111, 146, 181, 215, 250):
        b.put("box", a, 233, 27, 27, 2.6, "pcbg", text=("Sun",))
    for a in (115, 135, 170, 190):
        b.put("box", a, 281, 14, 8, 2.2)
    for a in (231, 245):
        b.put("box", a, 277, 9, 8, 2.2)
    for a in (57, 94):
        b.put("box", a, 175, 32, 32, 3.6, text=("Sun",))
    b.put("fins", 147, 161, 64, 52, 26, "sink")
    b.put("box", 92, 122.6, 27, 27, 2.6, "pcbg", text=("Sun",), low=True)
    b.put("box", 82, 143.7, 13, 11, 3, "white")
    b.put("box", 189, 51, 31, 31, 3.6, text=("LSI",))
    b.put("box", 185.5, 17, 27, 27, 2.6, "pcbg", text=("QLOGIC",))
    b.put("box", 236, 51, 12, 12, 2.4)
    b.put("box", 240, 9, 19, 12, 2.6)
    b.put("box", 240, 34, 5, 11, 4, "crystal")
    b.put("cell", 201.5, 135, 21, 21, 9, "steel")
    b.put("tagged", 232, 132, 26, 11, 8, "black")
    for a in (191, 213, 237, 255):
        b.put("box", a, 176, 9, 12, 2.2)
    for a in (182, 201):
        b.put("box", a, 189, 7, 5, 3.4, "tan")
    b.put("box", 51.5, 391.5, 28, 28, 3.4)
    b.put("box", 48, 302, 23, 25, 3.4)
    for a, h in ((42.5, 362.7), (42.5, 344), (42.5, 325), (56, 345)):
        b.put("box", a, h, 10, 12, 2.4)
    for a, h in ((75, 408), (88, 408), (101, 407), (80, 396), (93, 395.5)):
        b.put("can", a, h, 12.4, 12.4, 26, "sleeve")
    for a, h in (
        (76, 384.6),
        (87, 384.6),
        (84.5, 374.8),
        (95, 374.8),
        (105.4, 374.8),
        (115.8, 374.8),
        (128, 406.5),
        (139, 407),
        (134, 396.5),
    ):
        b.put("can", a, h, 9.4, 9.4, 14, "sleeve")
    for a, h in ((114, 388), (129, 380)):
        b.put("coil", a, h, 15, 15, 8, "copper")
    b.put("box", 149, 391, 14, 14, 2.6)
    for n, (a, h, w, d) in PLUGS.items():
        b.put(
            "power",
            a,
            h,
            w,
            d,
            21 if n == "J3601" else 12,
            "black" if n == "J3601" else "nylon",
            n=PINS[n] // 2,
            rows=2,
        )
        b.say(a, h - d / 2 - 2.6, n)
    b.put("boxed", 247, 322, 7, 65, 9, "black", n=34)  # J5002, 68-pin SCSI for the DVD drive
    b.put("boxed", 262, 312, 9, 56, 9, "grey", n=17)  # J1801, diskette drive
    b.put("boxed", 253, 77, 9, 30, 9, "black", n=10)  # J2901, Fibre Channel disks
    for a, h, n in (
        (248, 144, 3),
        (266, 141, 2),
        (266, 130.4, 3),
        (262, 17, 2),
        (236, 398, 5),
    ):  # the last is J3604, card reader
        b.put("header", a, h, 2.54 * n + 2, 6, 7, n=n)
    # rear: housings of the port connectors, behind the sockets of the closed model
    for h in (374.8, 312.6):
        b.put("box", 0, h, 25, 50, 33, "steel", low=True)
    for h in (261.4, 241.6):
        b.put("box", -2, h, 21, 14.4, 16.4, "steel")
    b.put("box", 3, 220, 17, 17.2, 16.6, "steel")
    for h, d in ((201.6, 9.4), (186.9, 9.4), (165, 17)):
        b.put("box", -2, h, 20, d, 14, "steel")
    for a, h, w, d in ((26, 262, 10, 14), (27, 241, 8, 10), (28, 218, 12, 12), (27, 196, 10, 8), (26, 165, 9, 14), (66, 303, 9, 12), (22, 120, 12, 14), (52, 118, 12, 12), (208, 97, 9, 8),
                       (240, 104, 8, 12), (262, 108, 7, 12), (222, 84, 8, 6), (222, 34, 9, 8), (218, 14, 8, 8), (263, 54, 11, 7), (263, 42, 11, 7)):  # fmt: skip
        b.put("box", a, h, w, d, 2.4)
    b.say(222, 158, "Sun Microsystems", 2.6)
    b.keep = [
        (58, 244, 294, 367),
        (270, W, 185, 300),
        (270, W, 24, 91),
        (234, W, 344, H),
        (271, W, 298, H),
        (271, W, 88, 99),
        (271, W, 172, 186),
    ]
    b.points = [(0, 0), (W, 0), (W, 90), (274.5, 91), (274.5, 95), (W, 97), (W, 174), (274, 176), (274, 181), (W, 184), (W, 302), (270, 306), (270, 319), (W, 325), (W, 360),
                (257, 371), (252, 378), (252, H), (0, H)]  # fmt: skip
    b.strew(760)
    return b


def cpu():
    """UltraSPARC III module, component side. The processor and its cache chips are hidden under the heat sink."""
    b = Board("b1cpu", CPU_W, 104)
    for a in (9.5, 23.5, 37.5):
        for h in (27, 82):
            b.put("can", a, h, 12.4, 12.4, 31, "sleeve" if a > 10 else "sleevebrown")
    for a in (212, 223.5, 233.4):
        b.put("can", a, 25 if a < 230 else 29, 10.4, 10.4, 26, "sleeve")
    b.put("can", 219, 84, 10.4, 10.4, 26, "sleeve")
    for i in range(3):
        for j in range(3):
            b.put("box", 11 + 9 * i, 46 + 8.6 * j, 6, 5, 4, "tan")
    b.keep = [(50, 206, 11, 96), (0, CPU_W, 93, 104), (0, CPU_W, 0, 9)]
    b.strew(120)
    return b


def audio():
    b = Board("b1audio", 72, 98)
    b.edge = [(26, 70)]
    b.put("box", 40, 60, 16, 16, 3)
    b.put("box", 44, 28, 12, 8, 2.4)
    b.put("box", 60, 78, 8, 10, 2.4)
    for i in range(4):
        b.put("can", 34 + 10 * (i % 2), 78 + 10 * (i // 2), 6.3, 6.3, 7, "black")
    b.strew(44)
    return b


def boards():
    return [main(), cpu(), audio(), u80.elite(1), u80.elite(2)]
