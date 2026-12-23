"""Where everything sits on the NZXT N7 Z370 main board of the H500 build, as (a, b): mm from the rear edge towards the front, mm
down from the upper edge, as the board stands in the case seen from the glass side.

Three pictures were squared up by the ATX screw holes (10.16, 33.02, 165.1 and 237.49 mm from the rear edge; 6.35, 163.83 and
288.29 mm from the upper one): the bare upper half (board-n7-09), the lower half under its covers (board-n7-tom-07) and the
board from straight above (board-n7-tom-04, 3.567 pixels a mm: hole pitches come out within 0.1 mm). What the covers hide in all
photos (coin cell, sockets of the front edge) follows the maker's own port drawing (manual, page 8), scaled by the board's outline.
"""

import random

W, H = 244.0, 305.0
CPU = (124.5, 98.0)  # the closed model's pump stands at (125, 99.6); the photo has the four holes round (123.7, 96.5)
HOLES = [(86.8, 60.3), (162.2, 60.3), (86.8, 135.7), (162.2, 135.7)]  # 75.4 mm square of the cooler, moved with it
SCREWS = [(33.02, 6.35), (165.1, 6.35), (237.49, 6.35), (10.16, 163.83), (165.1, 163.83), (237.49, 163.83),
          (10.16, 288.29), (165.1, 288.29), (237.49, 288.29)]  # fmt: skip

# name, first a of the body, b of its middle, length
SLOTS = [("x1", 42.6, 163.0, 25.0), ("x16", 42.6, 184.6, 89.6), ("x4", 42.6, 223.0, 39.0), ("x16", 42.6, 244.6, 89.6), ("x4", 42.6, 284.6, 39.0)]  # fmt: skip
DIMMS = [186.3, 195.7, 205.1, 214.5]  # a of the closed model's lit sticks; the photo has 183.5, 194, 204.5, 214
DIMM_B = 85.6  # middle of the memory sockets
M2 = [(155.3, 162.0), (152.6, 265.5)]
NUTS = [(77.0, 162.5), (96.8, 162.5), (114.8, 162.5), (73.7, 266.0), (93.6, 266.0), (111.6, 266.0)]
BATTERY = (104.2, 225.6)
ATX, ATX12 = (236.6, 120.0), (51.0, 8.4)
CHIPSET = (194.0, 230.0, 50.0, 64.0)  # middle and size of its finned block
SATA = [(235.0, 235.4), (235.0, 253.4)]  # each a block of two, open to the front
USB3_2 = (236.8, 210.5)
DIGITS = (50.8, 263.5)

# heat sink of the voltage regulator: an L of three ribs and a wide inner bar; outer and inner edge
SINK_A, SINK_B = (47.6, 74.0), (20.4, 46.6)  # rear arm between these a, upper arm between these b
SINK_END = (167.0, 136.0)  # the upper arm's front end (a), the rear arm's lower end (b)

# electrolytic capacitors standing on the board: a, b, diameter, height, sleeve
CANS = [
    *((a, b, 6.3, 8.0, "steelcan") for a, b in ((94.5, 52), (101.5, 52), (114, 52), (121, 52), (128, 52), (87.2, 74), (87.2, 81.5), (87.2, 89), (87.2, 96.5), (87.2, 104), (87.2, 111), (87.2, 118))),
    *((a, b, 6.3, 8.0, "steelcan") for a, b in ((167, 80), (167, 88), (40, 78.5), (33, 110.5), (71, 11), (84, 11.5), (116.5, 5))),
    *((a, b, 6.3, 8.0, "steelcan") for a, b in ((231, 43), (223, 68.5), (231.5, 70.5), (223.5, 77.5), (236.5, 88.5), (223.2, 94), (221.5, 110), (224, 121.5), (224, 141))),
    *((a, b, 6.3, 8.0, "steelcan") for a, b in ((48.5, 172), (57.5, 172), (48.5, 194), (57.5, 194), (194.5, 177), (204.5, 186), (212, 186), (219, 186), (228, 206))),
    *((a, b, 6.3, 7.4, "goldcan") for a, b in ((21.5, 178), (21.5, 187), (21.5, 194.5), (21.5, 201.5), (5.6, 205), (5.6, 213.5), (15, 222), (15, 230.5), (6, 239))),
    *((a, b, 6.3, 8.0, "steelcan") for a, b in ((131, 216), (138.5, 216), (180, 272), (188, 272), (196, 272), (222, 272))),
]  # fmt: skip
CUBES = [(124, 6.6, 6.6, 6.6, 4.2), (91.5, 13.4, 6.6, 6.6, 4.2), (222.5, 58, 7.0, 11.0, 5.2), (195.3, 185, 8.0, 8.0, 5.0), (224.5, 133, 7.2, 6.4, 4.0)]  # fmt: skip
# chokes of the regulator, half under the heat sink: only their edges look out
CHOKES = [(75.6, 57.5 + 11.6 * i, 5.0, 9.6) for i in range(7)] + [(78 + 11.6 * i, 48.0, 9.6, 5.0) for i in range(5)]
# flat chips: a, b, size along a, along b, height
CHIPS = [
    (34.5, 48, 7, 7, 1.0),
    (32, 139, 6, 6, 0.9),
    (61, 142, 6, 6, 0.9),
    (124.5, 162.5, 5.4, 5.4, 0.9),
    (226, 13.5, 10, 10, 1.2),
    (222, 32.5, 6, 6, 1.0),
    (234, 81, 5.4, 5.4, 0.9),
    (207, 178, 4.4, 6.0, 1.2),
    (218.5, 178, 4.4, 6.0, 1.2),
    (186, 184, 4.6, 4.6, 0.9),
    (83, 262, 5, 6.4, 1.4),
    (120, 262.6, 5, 6.4, 1.4),
    (135.5, 273.5, 5, 5, 1.0),
    (17, 214, 9, 9, 1.2),
    (17, 256, 12, 12, 1.4),
    (75, 207.5, 9.6, 3.6, 1.0),
    (87.5, 207.5, 9.6, 3.6, 1.0),
    (99.5, 207.5, 9.6, 3.6, 1.0),
    (112, 207.5, 9.6, 3.6, 1.0),
    (174, 278, 7, 7, 1.0),
    (214, 281, 8, 5, 1.4),
]
# pin headers: a, b, pins along a, rows, kind
HEADERS = [
    (73.5, 5.6, 4, 1, "fan"), (89, 5.6, 4, 1, "fan"), (104, 5.6, 4, 1, "fan"), (134.8, 5.6, 4, 1, "fan"), (148.8, 5.6, 4, 1, "fan"), (180, 4.2, 4, 1, "led"),
    (32, 299.5, 5, 2, "bare"), (84, 298.6, 5, 2, "box"), (99.5, 298.6, 5, 2, "box"), (115, 298.6, 5, 2, "box"), (136, 299, 10, 2, "usb3"),
    (155.6, 299.8, 4, 1, "fan"), (175.4, 299.8, 4, 1, "fan"), (188, 299.8, 4, 1, "fan"), (200.6, 299.8, 4, 1, "fan"), (216, 299.8, 5, 2, "bare"),
]  # fmt: skip
BUTTONS = [(54.8, 297.0, "RESET"), (71.8, 297.0, "POWER")]
PLUGS = [
    (32, 299.5, 5, 2.54),
    (136, 299, 10, 2.0),
    (216, 299.8, 5, 2.54),
]  # front panel's three plugs: middle, pins, pitch

# words printed on the board: a, b of the left end's middle, height of the capitals, text
WORDS = [
    (43.4, 155.6, 1.3, "PCIEX1_1"), (43.4, 173.6, 1.3, "PCIEX16_1"), (43.4, 215.2, 1.3, "PCIEX4_1"), (43.4, 236.6, 1.3, "PCIEX16_2"), (43.4, 276.4, 1.3, "PCIEX4_2"),
    (95.2, 129.6, 1.9, "LGA 1151"), (99.5, 212.4, 1.3, "BATTERY"), (133.5, 222.0, 1.0, "MODEL: N7-Z37XT"), (133.5, 225.4, 1.0, "VERSION: 1.0"), (133.5, 229.0, 1.0, "Designed in California"),
    (68, 11.6, 1.1, "SYS_FAN4"), (99, 11.6, 1.1, "SYS_FAN6"), (130, 11.6, 1.1, "CPU_FAN"), (143, 11.6, 1.1, "AIO_PUMP"), (182.6, 10, 1.2, "LED2"),
    (24, 293.4, 1.2, "FRONT_AUDIO"), (51.6, 288.6, 1.1, "RESET"), (68.8, 288.6, 1.1, "POWER"), (80, 292.4, 1.1, "USB2_1"), (95.4, 292.4, 1.1, "USB2_2"), (111, 292.4, 1.1, "USB2_3"), (131.4, 292.4, 1.1, "USB3_1"),
    (151.6, 294.6, 1.1, "W_PUMP"), (171, 294.6, 1.1, "SYS_FAN1"), (184, 294.6, 1.1, "SYS_FAN2"), (196.8, 294.6, 1.1, "SYS_FAN3"), (212, 293.4, 1.1, "F_PANEL"), (224.6, 293.4, 1.1, "ROM_BACKUP"),
    (74.4, 167.4, 1.0, "2280"), (94.4, 167.4, 1.0, "2260"), (112.4, 167.4, 1.0, "2242"), (71.0, 271.0, 1.0, "2280"), (91.0, 271.0, 1.0, "2260"), (109.4, 271.0, 1.0, "2242"),
    (184, 160.4, 1.0, "A1"), (193.6, 160.4, 1.0, "B1"), (203, 160.4, 1.0, "A2"), (212.6, 160.4, 1.0, "B2"), (149, 151.0, 1.0, "M2_1"), (147, 253.6, 1.0, "M2_2"),
]  # fmt: skip


def small():
    """Resistors and ceramic capacitors: a, b, size along a, along b, colour. Fields as dense as in the photos; single values are not read."""
    rng = random.Random("n7")
    out = []

    def field(a0, b0, a1, b1, n):
        for _ in range(n):
            w = rng.choice(((1.6, 0.8), (1.0, 0.5), (1.0, 0.5), (2.0, 1.2)))
            w = w if rng.random() < 0.5 else w[::-1]
            out.append((rng.uniform(a0, a1), rng.uniform(b0, b1), *w, rng.choice(("mlcc", "mlcc", "chip", "tan"))))

    for q in ((64, 11, 158, 18.6, 70), (28, 32, 45, 150, 90), (56, 134, 70, 151, 26), (119, 156, 131, 171, 20), (174, 6, 182, 27, 14), (188, 3, 234, 12, 26), (217, 18, 238, 60, 34), (218, 62, 239, 90, 26),
              (218, 98, 230, 156, 36), (176, 168, 228, 194, 62), (222, 194, 240, 200, 10), (3, 170, 18, 200, 34), (3, 218, 32, 250, 34), (118, 200, 128, 212, 10), (66, 256, 146, 274, 44), (170, 266, 232, 292, 44), (146, 288, 160, 294, 6)):  # fmt: skip
        field(*q)
    out += [(95 + 2.1 * i, 57.8, 1.0, 1.8, "mlcc") for i in range(17)] + [
        (93.4, 76 + 2.6 * i, 1.8, 1.0, "mlcc") for i in range(18)
    ]
    out += [(184 + 38 * rng.random(), 14 + 142 * rng.random(), 1.0, 0.6, "mlcc") for _ in range(30)]
    return out


# --- the white covers: outlines and openings in (a, b) --------------------------------------------------

LOW = [(0.9, 157.6), (170.4, 157.6), (170.4, 9.6), (243.0, 9.6), (243.0, 296.6), (0.9, 296.6)]
# a0, b0, a1, b1: openings for the slots (with room for the latch), the memory, the 24-pin socket and the plug above it
OPEN = [
    (32.2, 158.4, 72.8, 168.2),
    (72.8, 150.0, 154.6, 179.0),
    (32.2, 178.6, 154.6, 189.6),
    (138.0, 175.6, 154.6, 193.4),
    (32.2, 218.0, 89.4, 228.2),
    (32.2, 239.0, 154.6, 250.0),
    (138.0, 236.0, 154.6, 253.6),
    (32.2, 279.6, 89.4, 290.0),
    (177.4, 11.8, 217.8, 164.0),
    (230.4, 90.8, 243.8, 147.2),
    (230.4, 36.6, 243.8, 72.8),
    (166.0, 198.4, 217.0, 264.8),
]
M2PANELS = [
    (28.2, 191.8, 163.0, 217.4),
    (28.2, 254.4, 163.0, 278.4),
]  # the lids over the coin cell and the second M.2 place
TOPPANEL = (28.2, 145.0, 163.2, 158.2)  # lid with the maker's mark, and the flat plate that goes with it
TOPPLATE = (72.8, 158.2, 154.6, 178.0)
GRILLE = (166.6, 198.0, 243.2, 264.9)
CORNER = {"a": (26.2, 58.7), "b": (10.4, 34.8), "end_a": 166.4, "end_b": 138.4}

# --- the cooler's loop in the case frame, shared by the closed and the open model -------------------------

# two swivelling elbows at the pump, then each hose from there to the radiator; it hangs over the graphics card without touching
ELBOWS = [(29.0, 37.0, 330.0), (29.0, 43.0, 308.6)]
HOSES = [
    [ELBOWS[0], (17, 36, 328), (5, 26, 313), (-3, 8, 290), (-9, -16, 269), (-14, -42, 264), (-19, -61, 283), (-22, -67, 325), (-22, -79, 368), (-18, -97, 392), (-12, -114, 386), (-12, -128, 385)],
    [ELBOWS[1], (16, 42, 306), (3, 31, 295), (-10, 10, 275), (-20, -14, 262.5), (-28, -42, 261), (-34, -65, 276), (-35, -76, 316), (-31, -88, 352), (-25, -103, 372), (-19, -117, 371), (-18, -128, 371)],
]  # fmt: skip
