"""Where everything sits inside the graphite Power Mac G4 (Gigabit Ethernet): plain data, millimetres.

Tower frame as in g4_shell.py: middle of the case at x = y = 0, desk z = 0, front -Y; the door with the main board is the
side x > 0. Board places are (y, z) on the component face, x = FACE; `h` is the height above it, towards -x.
SCALED: a frame of the board 820-1153-A in its door was squared up after solving the camera from the case corners, the rear
ports, the memory sockets and the graphics card (points 1 to 15 px off in 3840 px, so places are good to about 2 mm).
Heights come from crossing its rays with two frames of the earlier AGP model, whose board has the same plan.
"""

FACE = 77.0  # component face of the main board
THICK = 1.6
# x, z of the hinge pin. The closed model turns its door about its skin (88, 36); the pin sits 7 mm inside that, where the
# row of knuckles stays within the shell along the whole width
HINGE = (82.0, 39.5)

# front edge down, along the latch side, round the notch, up along the ports, the narrow end beside the slots
OUTLINE = [
    (-71, 77), (-71, 361), (-68.5, 363.7), (134.5, 363.7), (135.5, 353), (138, 351.5), (145, 351.5), (149, 353), (149, 358),
    (154, 363.6), (162, 363.6), (173.5, 352), (173.5, 178), (163, 173), (163, 77),
]  # fmt: skip
HOLES = [(-66, 356.5, 1.9), (121, 297, 2.0), (138.5, 252, 2.4), (135, 184, 2.4), (-60.3, 99.4, 1.8)]

DIMM_Y, DIMM_Z = 15.9, (323.8, 334.0, 344.1, 354.3)  # contacts of the four memory sockets
PCI_Y, PCI_Z = 76.0, (147.2, 126.9, 106.5)  # 64-bit slots
AGP_Y, AGP_Z = 79.6, 167.5
IDE_DISK = (79.0, 85.5)  # header of the disk bays, beside the hinge
IDE_OPT = (-67.0, 215.0)  # header of the optical drive, lying at the front edge
POWER = (22.8, 88.5)  # 22 contacts, counted in the frame of this board
PANEL = (-30.5, 87.5)  # ribbon to the front panel
SPEAK = (-59.5, 96.5)
BATTERY = (140.0, 83.5)
MODEM = (-26.5, 114.5)
AIRPORT = (-57.0, 123.0)

# flat packages with leads on four sides: y, z, side, label
QUADS = [(81.0, 278.5, 14.0, "ti"), (143.5, 267.5, 10.0, "phy"), (137.5, 322.5, 10.0, "lucent")]
# leads on two sides: y, z, w, d, height, leads along ("y" sticks out in y), label
DUALS = [
    (65.0, 279.0, 10.0, 18.6, 1.1, "z", "flash"), (149.5, 283.0, 10.5, 19.0, 5.6, "y", "mag"), (135.0, 208.0, 6.6, 17.4, 2.4, "y", None),
    (-34.8, 302.5, 8.0, 11.6, 1.2, "y", None), (-61.0, 289.0, 4.0, 5.0, 1.6, "y", None), (-61.0, 296.3, 4.0, 5.0, 1.6, "y", None),
    (-53.0, 288.5, 4.0, 5.0, 1.6, "y", None), (121.5, 319.0, 4.4, 4.2, 1.6, "z", None),
]  # fmt: skip
GIGABIT = (116.5, 264.0)  # pin heat sink over the gigabit Ethernet chip
# aluminium cans: y, z, diameter, height, print
CANS = [
    (82.0, 309.0, 10.0, 10.2, None), (97.0, 313.0, 8.2, 10.0, "can33"), (103.0, 325.0, 10.4, 10.4, "can220"), (111.0, 295.0, 6.3, 5.6, None),
    (127.0, 309.5, 6.3, 5.6, None), (127.0, 351.5, 6.6, 5.6, None), (119.5, 244.5, 6.3, 5.6, None), (120.5, 235.5, 10.2, 10.4, "can330"),
    (102.0, 179.0, 6.6, 7.0, None), (-14.0, 92.0, 6.3, 5.6, None), (50.0, 96.0, 6.3, 5.6, None),
]  # fmt: skip
CRYSTALS = [(128.0, 285.0, 10.6, 4.4), (139.0, 310.0, 10.6, 4.4)]
OSCILLATOR = (118.0, 204.5, 5.0, 7.6)
COILS = [(81.0, 296.5, 13.0, 12.0, 6.0, "coil"), (97.5, 301.0, 8.0, 8.0, 5.0, None)]
ROUND_COIL = (119.5, 328.0, 7.6)
# power transistors: y, z, turn (0: legs towards the ports, 90: legs towards the memory)
POWERPAKS = [(110.0, 350.5, 0), (107.5, 235.5, 90)]
SMALLPAK = (136.5, 224.0)
# little blocks: y, z, w, d, h, colour
BLOCKS = [
    (151.0, 303.0, 7.6, 5.0, 2.6, "fuse"), (152.5, 320.5, 4.8, 8.6, 2.6, "fuse"), (151.2, 311.0, 6.0, 4.6, 3.4, "redcoil"),
    (151.2, 331.0, 6.0, 4.6, 3.4, "redcoil"), (152.5, 235.0, 5.2, 7.0, 2.2, "bead"), (152.5, 255.0, 5.2, 7.0, 2.2, "bead"),
    (119.3, 308.5, 2.6, 5.2, 1.8, "tant"), (122.6, 308.5, 2.6, 5.2, 1.8, "tant"), (129.6, 333.5, 2.4, 4.6, 1.8, "tant"),
    (131.4, 219.8, 2.4, 4.6, 1.8, "tant"), (142.0, 219.8, 2.4, 4.6, 1.8, "tant"), (115.6, 310.0, 3.6, 7.2, 1.0, "chip"),
    (91.0, 334.5, 4.6, 3.2, 1.8, "mlcc"), (92.4, 353.0, 4.6, 3.2, 1.8, "mlcc"), (98.0, 356.0, 3.2, 2.0, 1.4, "mlcc"), (156.5, 296.5, 6.0, 2.6, 1.6, "mlcc"),
    (-60.0, 303.0, 6.0, 3.4, 1.0, "chip"), (-51.0, 302.5, 5.0, 4.2, 2.2, "chip"), (108.5, 337.5, 4.0, 6.4, 2.0, "chip"), (127.0, 293.5, 4.0, 7.0, 2.0, "chip"),
    (145.6, 238.0, 3.6, 6.4, 1.9, "chip"), (145.6, 254.0, 3.6, 6.4, 1.9, "chip"), (-59.0, 355.5, 3.6, 3.0, 1.6, "mlcc"),
]  # fmt: skip
# empty footprints: y, z, across, along, pads a side
PADS = [(54.6, 281.5, 5.2, 21.6, 44), (125.0, 341.0, 15.6, 5.0, 26)]
# fields of small resistors and capacitors: y0, y1, z0, z1, how many
FIELDS = [
    (-4, 36, 266, 306, 330), (-28, -4, 297, 307, 46), (36, 44, 266, 306, 40), (86, 95, 226, 262, 110), (50, 60, 298, 307, 28), (60, 84, 261, 267, 34),
    (98, 116, 180, 214, 90), (127, 150, 221, 246, 90), (101, 121, 281, 291, 26), (136, 158, 330, 338, 26), (131, 148, 293, 306, 18), (-69, -44, 285, 300, 36),
    (126, 133, 318, 336, 16), (136, 144, 192, 200, 14), (-22, 60, 140, 176, 60), (60, 160, 172, 177, 30), (-6, 160, 95, 100, 60), (145, 160, 180, 200, 20),
]  # fmt: skip
# bright green copper areas without parts
POURS = [
    [(157.5, 251), (173, 251), (173, 271), (157.5, 271)], [(161, 294), (173, 294), (173, 304), (161, 304)], [(158, 302), (161, 302), (161, 337), (138, 337), (138, 335), (155, 335)],
    [(164, 340), (166.5, 338), (173, 338), (173, 348), (166, 355), (164, 353)], [(105, 321), (113, 321), (113, 334), (114, 345), (132, 345), (134, 349), (134, 356), (130, 360), (101, 360), (101, 347), (105, 344)],
    [(-69, 252), (-65, 252), (-65, 283), (-57, 283), (-57, 287), (-68, 287), (-69, 284)],
]  # fmt: skip

# heat sink of the single processor, across the board: middle of its three groups of fins in y, half width
SINK_Y, SINK_Z = (-68.0, 40.0), (174.0, 262.0)
SINK_GROUPS = [(-68.0, -36.5), (-30.5, 2.0), (8.0, 40.0)]
SINK_BASE = (62.4, 58.0)  # x of its two faces
# rows of fins: z, x of their tips
SINK_ROWS = [
    (176.0, 21.0), (181.4, 21.0), (186.8, 21.0), (192.2, 21.0), (197.6, 21.0), (203.0, 21.0), (208.4, 38.0), (218.0, 52.0), (226.0, 53.0),
    (231.5, 54.0),
]  # fmt: skip
SINK_RIDGES = [237.0, 241.4, 245.8, 250.2, 254.6, 259.0]
CPU_CARD = (-58.0, 34.0, 179.0, 266.5)  # y0, y1, z0, z1
CPU_X = 68.6  # its component face

CARD = (14.6, 164.6, -23.9, 63.0)  # graphics card: y0, y1, x of its upper and lower edge

# --- in the case -------------------------------------------------------------------------------
PSU = (-80.0, 2.0, 47.0, 170.0, 233.0, 370.5)  # x0 x1 y0 y1 z0 z1
CAGE = (-76.0, 76.0, -166.0, 15.0, 278.6, 322.5)
ZIP = (-53.0, 53.0, -166.0, -14.0, 246.0, 278.0)
SHELF_Z = 231.0
FAN = (45.0, 160.0)  # middle of the main fan, y and z
FAN_X = -50.0  # its bracket
BRACKET = (-134.0, 163.0, 96.0, 218.0)
FLOOR_Z = 40.6  # foot of the carriers, above the ribbon
DISK = (-74.0, 73.0, 41.0, 142.6, 45.0, 71.0)
TRAYS = [(-166.0, -73.0), (-67.0, 32.0)]
SPEAKER = (-44.0, 17.0, -177.0, -118.0, 174.0, 216.0)
SHIELD = (-44.0, 18.0, -177.0, -116.0, 96.0, 168.0)
MODEM_BOX = (20.0, 44.0, 140.0, 176.0, 206.0, 236.5)
