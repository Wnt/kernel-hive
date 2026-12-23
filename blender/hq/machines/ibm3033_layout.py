"""Where things sit inside the IBM 3278: one table for the drawn boards and for the parts on them.

Machine frame of ibm3033_case.py, millimetres.  Read from five photos of one opened machine whose cameras were fitted
together (studs, card gate, yoke, lugs; most points within 10 pixels, about 4 mm).  Boards: x to the right, y down from
the upper left corner, as in the photo or figure.  Sources and status of every row: ibm3033.sources.md, "Inside".
"""

import math

AXIS = 330.0  # height of the picture tube's axis; x = 0
STUD = (163.5, 129.0)  # corner studs, from the axis
# bulb: depth, width, height, corner radius
BULB = ((22, 312, 248, 40), (44, 328, 264, 44), (72, 326, 262, 46), (98, 306, 249, 56), (125, 281, 231, 66), (150, 250, 208, 74),
        (178, 214, 184, 78), (204, 170, 152, 70), (226, 126, 122, 60), (246, 90, 90, 44.9), (258, 74, 74, 36.9))  # fmt: skip
YOKE = (262.0, 368.0, 42.0)  # front, rear, radius of the pressed paper shield
CONE = (366.0, 446.0, 40.0, 26.5)
SOCKET = (458.0, 477.0, 31.0)

# upper frame, side view: (depth, height of the raised edge, height of the deck between the edges)
PAN = ((74, 184, 186), (100, 181, 188), (150, 164, 188), (162, 159, 187), (212, 158, 151), (220, 158, 132), (240, 158, 130), (440, 158, 130),
       (460, 158, 130), (470, 156, 131))  # fmt: skip
EDGE = 190.0
WINDOWS = ((-157, -82, 224, 428), (-50, 42, 262, 456), (74, 157, 226, 440))  # x0, x1, y0, y1
CONNECTORS = (-172.0, -78.0)  # the sloping deck of the closed model fills this gap

# logic gate: a sheet box that leans back; l runs from its front plate to the rear, h upwards
GATE_AT, GATE_LEAN = (249.0, 200.0), 12.0
GX0, GX1, GL, GH = 58.0, 162.0, 189.0, 229.0
COLUMN, FIRST = 16.9, 14.0  # guide fingers; the eight lettered places A to H start at the second
CARDS = (72.0, 89.0, 106.0)
HINGE = (173.0, 480.0)


def gate(x, ln, h):
    """Machine point of a place in the gate."""
    a = math.radians(GATE_LEAN)
    return (x, GATE_AT[0] + ln * math.cos(a) + h * math.sin(a), GATE_AT[1] - ln * math.sin(a) + h * math.cos(a))


# high-voltage unit: x of the heat sink, then y and z of its ends
HV = (-60.0, 267.0, 341.0, 174.0, 286.0)
# its control board, read from a square-on photo at 9.9 pixels a millimetre
HVW, HVH = 72.0, 72.0
HV_AT = (-78.0, 340.5, 175.0)  # rear lower corner; the photo's left side is to the rear
HV_DIP = ((56.0, 32.0, "5615503", "28209"), (13.5, 49.0, "5615504", "28147"), (56.5, 55.5, "NK 781007", "8138 AP"))
HV_CAN = ((22.8, 16.6, 4.7, 5), (43.0, 16.6, 4.5, 5), (6.7, 57.8, 3.2, 9), (14.7, 57.8, 3.2, 9))
# x, y, span, body, radius, colour
HV_AXIAL = ((11.5, 11.8, 14, 4.4, 0.9, "bead"), (10.3, 16.8, 11, 5.6, 1.3, "diode"), (10.3, 19.9, 11, 5.6, 1.3, "diode"),
            (19.8, 24.9, 14, 4.4, 1.0, "bead"), (39.5, 24.0, 14, 4.4, 1.0, "bead"), (12.5, 32.6, 17, 11.5, 2.2, "resistor"),
            (12.7, 39.8, 15, 4.6, 1.0, "bead"), (31.8, 9.3, 15, 8.2, 1.0, "cap"), (57.2, 3.0, 14, 6.6, 1.5, "cap"),
            (49.2, 8.6, 9, 5.2, 1.3, "resistor"), (59.8, 12.8, 20, 12.5, 2.4, "tin"), (57.4, 18.6, 12, 5.8, 1.3, "diode"),
            (57.4, 23.2, 12, 5.8, 1.3, "diode"), (47.8, 41.0, 13, 5.4, 1.2, "diode"), (30.8, 44.3, 12, 5.4, 1.2, "diode"),
            (37.6, 49.4, 19, 11.0, 2.2, "tin"), (33.7, 54.5, 17, 7.6, 1.5, "tin"), (39.2, 58.6, 12, 5.6, 1.2, "diode"),
            (20.8, 62.1, 11, 5.4, 1.3, "teal"), (50.0, 61.2, 8, 5.0, 1.3, "resistor"), (50.0, 63.6, 8, 5.6, 1.5, "resistor"))  # fmt: skip

# low-voltage supply: maintenance manual fig. 4-11, board seen from the front; its place and size are estimates
LV = (-46.0, 150.0, 236.0, 34.0)  # x0, x1, y of the board, z of its lower edge
LVW, LVH = 196.0, 92.0
LV_PLUG = ((17, 13.3, "J1"), (41, 13.3, "J2"), (65, 13.3, "J3"), (166, 13.3, "J4"))
LV_FUSE = ((10, 37.2, "F1"), (45, 43.4, "F2"), (63, 67.3, "F3"), (77, 67.3, "F5"), (103, 37.2, "F6"))
LV_TAB = ((186, 3.1, "J8"), (186, 7.5, "J9"), (186, 11.9, "J5"), (186, 16.4, "J6"), (186, 20.8, "J7"))
LV_CAN = ((29, 38.1, 15, 88, "C1", "wblue"), (24, 71.7, 14, 80, "C2", "wblue"), (105, 62.8, 22, 98, "C3", "paper"), (148, 31.9, 14, 84, "C5", "wblue"),
          (152, 65.5, 11, 88, "C4", "paper"), (179, 76.1, 14, 84, "C6", "wblue"))  # fmt: skip

FERRO = (-166.0, -6.0, 326.0, 444.0, 38.0, 123.0)
CAPACITOR = (-119.5, 299.0, 30.0, 20.5, 33.0, 112.0)  # x, y, half width, half depth, foot, top
BOX = (-171.0, -96.0, 190.0, 274.0, 32.0, 117.0)
