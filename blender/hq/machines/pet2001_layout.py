"""Main board of the PET 2001-8C, ASSY 320008 (1977), and what stands round it in the pan: plain data.

Measuring frame of pet2001_case.py: x right, y BACK from the lip, z up from the bottom of the pan, millimetres.
MEASURED   chips, connectors, capacitors in rows: three photographs of the open machine squared up on the
           14 x 10.3 inch board and its 20.32 mm chip pitch (rest error 0.3 mm on the board).
READ OFF   loose parts (resistors, single capacitors): the same squared photographs, about 1.5 mm.
ESTIMATE   marked at the line.
"""

P = 2.54
X0, X1, Y0, Y1 = -72.3, 189.4, 102.0, 458.2  # board without its tongues
ZB, ZT = 9.0, 10.6  # solder side and top; heights in the slots are an ESTIMATE of the closed model's data file
REAR, SIDE = 466.2, 193.4  # where the tongues end
# rear tongues: x0, x1, first contact, count, key slits after contact
TONGUES = ((150.4, 176.4, 173.35, 6, (2,)), (65.3, 116.2, 112.40, 12, (1, 10)), (-19.8, 30.0, 27.14, 12, (2, 9)))
MEMORY = (352.7, 40)  # side tongue: middle, contacts at 2.54
TAPE = (226.0, 6, 3.96)  # left edge: tongue of the built-in cassette unit

COL = [-4.6 + 20.32 * i for i in range(9)]
RAMX = [15.72 + 20.32 * i for i in range(8)]
ROMX = [36.04 + 20.32 * i for i in range(7)]
ROMS = ("026 0680A", "023 1080A", "021 0680A", "025 0680A", "024 0680A", "022 0680A", "")

# part, label, x, y, pins, row pitch, turn (0: pins along y, 90: along x), socket, face
CHIPS = [
    ("ic_cpu", "cpu", 117.3, 263.1, 40, 15.24, 90, 1, "chip"),
    ("ic_io", "via", 76.7, 417.4, 40, 15.24, 90, 1, "chip"),
    ("ic_io", "pia1", 15.7, 388.0, 40, 15.24, 90, 1, "chip"),
    ("ic_io", "pia2", 15.7, 247.2, 40, 15.24, -90, 1, "chip"),
    ("ic_video", "chargen", 127.5, 417.4, 28, 15.24, 90, 1, "chip"),
    ("ic_video", "ram", 97.0, 351.5, 22, 10.16, 0, 1, "white"),
    ("ic_video", "ram", 117.3, 351.5, 22, 10.16, 0, 1, "white"),
    *(("ic_rom", f"rom{i}", x, 202.3, 28, 15.24, 0, 1, "chip") for i, x in enumerate(ROMX)),
    *(("ic_ram", "ram" if i or y < 140 else "ramblack", x, y, 22, 10.16, 0, 1, "white" if i or y < 140 else "chip")
      for y in (163.8, 131.5) for i, x in enumerate(RAMX)),
]  # fmt: skip

# small logic, soldered in: label, x, y, pins, row pitch, turn. Which types stand where: READ OFF where the
# print is legible (74LS244, 74100, 74154, 74LS157, 74LS00), the other type numbers are an ESTIMATE.
LOGIC = [
    *(("ls" + "abca"[i], x, 420.4, 14, 7.62, 0) for i, x in enumerate((COL[0], COL[1], COL[2], COL[8]))),
    *(("ls" + "bcab"[i], x, 387.4, 14, 7.62, 0) for i, x in enumerate((COL[3], COL[4], COL[7], COL[8]))),
    ("ls244", COL[5], 385.0, 20, 7.62, 0),
    ("ls244", COL[6], 385.0, 20, 7.62, 0),
    *(("ls" + "acbabca"[i], x, 358.5, 14, 7.62, 0) for i, x in enumerate((*COL[:5], COL[7], COL[8]))),
    *(("ls" + "bacbacba"[i], COL[i], 322.4, 14, 7.62, 0) for i in range(8)),
    ("ne555", COL[0], 306.0, 8, 7.62, 0),
    *(("ls" + "cabcab"[i], x, 287.4, 16 if i > 2 else 14, 7.62, 0) for i, x in enumerate((COL[0], COL[1], *COL[4:8]))),
    ("ls100", 45.0, 284.1, 24, 15.24, 90),
    ("ls244", COL[3], 243.4, 20, 7.62, 0),
    ("ls244", COL[4], 243.4, 20, 7.62, 0),
    ("lsa", COL[5], 240.9, 14, 7.62, 0),
    ("lsb", COL[6], 240.9, 14, 7.62, 0),
    ("ls154", 145.0, 237.6, 24, 15.24, 90),
    ("ls244", 0.5, 200.0, 20, 7.62, 0),
    ("ls244", COL[1], 200.0, 20, 7.62, 0),
]

# quarter-watt resistors: x, y, turned (1: along y)
RES = [(26, 353, 1), (46, 353, 1), (67, 319, 1), (107, 319, 1), (109.5, 319, 1), (-14, 325, 1), (-11.4, 325, 1),
       (148, 354, 1), (150.5, 354, 1), (87.5, 287, 1), (90, 287, 1), (103.5, 287, 1), (106, 287, 1), (108.5, 287, 1),
       (111, 287, 1), (124, 287, 1), (126.5, 287, 1), (129, 287, 1), (131.5, 287, 1), (7.6, 287, 1), (-13.4, 290, 1),
       (163.5, 280, 1), (145.5, 267, 1), (109, 239, 1), (125.2, 240, 1), (166.4, 422, 1), (-21, 424, 1), (-18.5, 424, 1),
       (-16, 424, 1), (-21, 389, 1), (-18.5, 389, 1), (-16, 389, 1), (134, 340, 0), (171, 374, 0), (4, 313.4, 0),
       (-23, 408.5, 0), (-23, 405.5, 0), *((15 + 2.57 * i, 230.4, 1) for i in range(8))]  # fmt: skip

# ceramic discs: x, y, diameter, colour, turn of the leads (0: along x), lean
DISCS = [
    *((9.0 + 20.32 * i, 114.0, 8.6, c, 180, 62) for i, c in enumerate(("amber", "amber", "pale", "amber", "amber", "disc", "amber", "amber"))),
    (39, 229, 9.0, "amber", 180, 50), (86, 229, 9.0, "amber", 180, 50), (145.5, 226, 8.6, "amber", 180, 50),
    (164, 232, 7.6, "amber", 90, 20), (47, 253.5, 8.0, "amber", 80, 25), (151, 268, 7.6, "amber", 80, 25),
    (-13, 189, 9.0, "disc", 100, 28), (-38, 228, 7.6, "disc", 90, 12), (164.5, 352, 8.0, "disc", 90, 14),
    (126.6, 352, 8.0, "disc", 90, 16), (107.2, 333, 7.6, "disc", 90, 18), (105.6, 374, 8.4, "disc", 90, 18),
    (77.4, 341, 7.6, "disc", 100, 20), (152.4, 332, 7.6, "disc", 90, 14), (163.6, 378, 8.0, "disc", 100, 18),
    (170.6, 423, 9.0, "disc", 90, 24), (43.8, 423, 8.0, "disc", 90, 14), (103.4, 427, 8.0, "disc", 90, 12),
    (5.6, 418, 8.4, "disc", 90, 12), (52, 373, 9.0, "disc", 0, 45), (-24, 416, 10.0, "disc", 60, 40),
    (-14, 298, 7.6, "disc", 90, 14), (-17, 312, 8.0, "disc", 90, 20), (-47, 284, 9.6, "disc", 90, 20),
    (-14, 362, 8.0, "disc", 90, 18), (-46, 350, 8.0, "disc", 90, 10), (5.4, 303, 12.6, "pale", 120, 45),
]  # fmt: skip
POWER_DISCS = [(-54, 163, 9.4), (-54, 137, 10.4)]
DIODES = [177.0, 151.0, 126.0]  # big rectifiers along x between the pads at x -64 and -43
CANS = [(-56, 337, 9, 14, "cap"), (-56, 284.5, 9, 14, "cap"), (-56, 388, 9, 14, "cap"), (-55, 229.5, 9.6, 14, "plate")]
KEYS = (-7.0, 220.0, 20)  # J5 along x, 2.54
VIDEO = (-35.2, 317.0, 7)  # J7 along y, 2.54
SUPPLY = (-55.6, 201.0, 5)  # J8 along x, 3.96
SCREWS = [(177, 446.4), (176.6, 269.3)]
POSTS = [(-62, 117), (177, 115), (-35, 272), (-28, 201)]
SINKS = [(432.4, 395.5), (381, 343), (329.3, 289.8), (275, 236.1)]  # rear and front fin of each black sheet
SINK_X, SINK_H = (-71.5, -46.0), 72.0
CLIPS = [392.0, 410.0, 428.0]  # clip-on coolers at x -33
LED, XTAL, BEAD = (-15, 275), (-15, 341), (-18.4, 306)

# In the pan. The four bolts of the transformer are already in the closed model's floor; its plate is READ OFF
# against them, the height of the stack from the same camera (about 3 mm).
TRANS = (-136.0, 380.4, 107.0, 90.0, 66.0)  # middle, width, depth, height of the plate
BOLTS = [(x, y) for x in (-179.6, -92.5) for y in (345.4, 415.7)]
CAPACITOR = (-194.0, -91.0, 314.5, 25.0, 17.7)  # x0, x1, y, height of the axis, radius
