"""What stands in the left bay of the PDP-7 and where, in the frame of pdp7_layout.py. Module types and places are read from DEC's own maps:
F-77A drawings ML-D-KA77A-0-2 (processor), ML-D-149-0-50 (memory), bus bars WD-D-KA77A-0-21; rear door from figure 1-2.
The table of sources is in pdp7.sources.md, "Inside"."""

from machines import pdp7_layout as lay

X0 = -lay.W / 2 + lay.END  # inner sides of the left bay
X1 = X0 + lay.BAY
RX0, RX1 = X0 + 27.0, X1 - 27.0  # between the uprights
PANEL = 133.35  # 5 1/4 inch mounting panel: two rows of 32 modules
TOP = 1601.0  # under the indicator panel
PITCH = 12.7
MX = RX1 - 32 * PITCH  # left edge of slot 1; the end plate with its switches stands left of it
WIRE_Y, BLOCK_Y = 40.0, 66.0  # wiring plane, rear of the connector blocks
BOARD_Y = 52.0
SINGLE, DOUBLE, LONG = 62.0, 131.8, 127.0  # FLIP CHIP boards
PINS = "ABCDEFHJKLMNPRSTUV"


def panel_top(p):
    return TOP - PANEL * p


def slot(n):
    """x of the board in slot 1..32, counted from the left at the front."""
    return MX + PITCH * (n - 0.5)


def row_z(p, lower):
    return panel_top(p) - PANEL * (0.75 if lower else 0.25)


def pin(n, i):
    """(x, distance below the middle of the row, upwards) of pin i of slot n: two staggered columns."""
    return MX + PITCH * (n - 1) + (3.3 if i % 2 == 0 else 9.6), 26.4 - 3.1 * i


def row(text):
    """'B201*3 - W021' -> a type or None for each slot."""
    out = []
    for w in text.split():
        t, _, k = w.partition("*")
        out += [None if t == "-" else t] * int(k or 1)
    if len(out) != 32:
        raise ValueError(f"{len(out)} slots: {text}")
    return out


# Memory Type 149, mounting panels 0 and 3; sockets that were only for the exerciser stay empty
MEMORY = {
    "A": (0, 0, row("G202*32")),
    "B": (0, 1, row("G202*2 B684 -*4 B684*2 G201*19 W022 B684 G202*2")),
    "H": (3, 0, row("G001*19 G002 B684*2 W022 -*3 B684*6")),
    "J": (3, 1, row("G001*19 B360*2 -*2 B105 -*2 B684*6")),
}
# Processor KA77A, panels 4 to 9, with the extended memory control for 8192 words and without the EAE
PROCESSOR = {
    "A": (4, 0, row("- B115 B105 R107 R202*2 B602*3 B684*6 -*6 W028*2 -*6 W021*3")),
    "B": (4, 1, row("B117 B113 B115*2 B123 W607 B104*2 B105 B155*2 R107*4 B684*2 B155 B684*14")),
    "C": (5, 0, row("W021*2 W020 W021*8 B684*2 B115 B602 B113 B602 -*2 B201*13")),
    "D": (5, 1, row("W020 " + "B620 B684 " * 9 + "B684*11 W021 W020")),
    "E": (6, 0, row("B602 B201*18 B105*3 B360 - B204*2 B360*2 B104 B105 W021 W020")),
    "F": (6, 1, row("B602 B113*2 B105 B115 B117 B113 B105 B113 R203 B104 R141 B105 B113*2 B602*2 -*2 B201*13")),
    "H": (7, 0, row("-*19 B123 B301 B620*6 B360 W051 R302 W023*2")),
    "J": (7, 1, row("-*25 B620 -*3 W021*3")),
    "K": (8, 0, row("W020 B602*5 B105 W607 B113*2 - B115 B123 B113 B105 B113 B105 B115 R603 B115 B113 B105*2 B117 B204 R201 W640*2 R602 R401 W501 -")),
    "L": (8, 1, row("W020 R141*2 B113*3 B105 B113 B117*2 B105 B115 B204 B113 B105 B602 B115 R602*2 B105 B113*2 B117 B115 B113 B105 R302 B105 R302 B105 - W021")),
    "M": (9, 0, row("-*2 R650*9 R001 B105 B115 W607*3 B105 B113 R302 B104 B360*6 R601 B360 B115 W640 W021")),
    "N": (9, 1, row("W021*12 - B360 B105 W640 B113 B115 B204 B113*2 B117 B105 B113 W607 - B115 B113 R107 W700*2 W023")),
}  # fmt: skip
WIDE = [(7, n) for n in range(1, 20)]  # B210, two rows high: the link and the 18 bits of the accumulator
SHOWN = (7, 19)  # AC 17, the last bit
DRAWN = {"module_b115": ("K", 12), "module_r603": ("K", 19), "module_w640": ("K", 27)}
CABLED = ("W020", "W021", "W022", "W023", "W028")

# bus bars of the processor: (pins, first slot, last slot) for each row
BUS = {
    "A": (("ABC", 1, 32), ("FJLNRU", 16, 32), ("MV", 10, 15)),
    "B": (("ABC", 1, 32), ("MV", 19, 32)),
    "C": (("ABC", 4, 32), ("DFJLNRTV", 4, 6), ("DFJLNRTV", 7, 11), ("EHKMPSU", 4, 6), ("EHKMPSU", 7, 9), ("JLNV", 18, 32), ("PR", 18, 26)),
    "D": (("ABC", 2, 31), ("M", 2, 30), ("V", 19, 30)),
    "E": (("ABC", 1, 31), ("JLNPV", 2, 19)),
    "F": (("ABC", 1, 32), ("JLNRV", 18, 32)),
    "H": (("ABC", 1, 30), ("JLNRV", 1, 19), ("M", 22, 27)),
    "J": (("ABC", 1, 32), ("FJMRSTU", 2, 19), ("FJLNRU", 27, 32)),
    "K": (("ABC", 2, 32),),
    "L": (("ABC", 2, 32),),
    "M": (("ABC", 1, 32), ("HS", 3, 11)),
    "N": (("ABC", 1, 31), ("FJLNRU", 1, 12)),
}  # fmt: skip

# core memory: panels 1 and 2, F-77A drawings WD-D-149-0-51 (front view) and CL-D-149-0-52 (housing 5 3/4 x 5 3/8 x 5 3/16 in)
STACK = (146.05, 136.5, 131.8)
STACK_Z = panel_top(2)
STACK_X = (RX0 + (RX1 - RX0) / 2 - 110.0, RX0 + (RX1 - RX0) / 2 + 111.0)  # second 4K, first 4K
STACK_Y = 60.0
MATRIX_Z = (89.0, 119.0)  # the selector matrix boards above and below the middle
MATRIX = [
    (-92, 0),
    (92, 0),
    (92, 66),
    (73, 66),
    (73, 86),
    (73, 180),
    (41, 192),
    (41, 225),
    (-41, 225),
    (-41, 192),
    (-73, 180),
    (-73, 86),
    (-73, 66),
    (-92, 66),
]  # outline, from its wide edge

# plenum door behind the bay, figure 1-2 and 1-4
DOOR_Y = lay.D - 62.0
DX0, DX1 = X0 + 30.0, X0 + 470.0
DZ0, DZ1 = 265.0, 1690.0
REAR = {
    "blank_a": (1413.0, DZ1),
    "blank_b": (1136.0, 1413.0),
    "728a": (935.0, 1136.0),
    "728b": (727.0, 935.0),
    "739": (371.0, 727.0),
    "relay": (DZ0, 371.0),
}

BAY_MID = lay.BAY / 2
FAN = (X0 + BAY_MID, 502.0, 254.0)  # figure 1-4
FILTER = (447.0 / 2, 68.0, 360.0)
CHANNEL = (330.0, 372.0, 180.0, 250.0)

# The B210 on the photograph of 2019, component side, contacts up: pixels of the picture; 1540 px = 131.8 mm
BX, BY, BS = 70.0, 40.0, DOUBLE / 1540.0
B210 = {
    "mica_v": [(250, 330), (325, 325), (390, 360), (450, 360), (510, 355), (565, 360), (615, 355), (808, 415), (858, 415), (985, 385), (1065, 385), (1378, 395), (1460, 380), (1508, 380), (350, 510), (768, 570)],
    "mica_h": [(955, 530), (938, 572), (1295, 722), (1370, 773), (1520, 815), (1042, 803), (230, 930), (512, 1012), (565, 1092), (232, 1102), (1502, 972)],
    "disc_big": [(1178, 380)],
    "disc": [(1085, 950), (195, 1225), (190, 1268), (342, 1280), (862, 1222)],
    "q_yellow": [(455, 480), (442, 580), (460, 703), (460, 783), (606, 515), (605, 610), (580, 708), (577, 795), (833, 567), (829, 665), (927, 663), (1040, 685), (1095, 522), (1505, 605), (1492, 722), (1447, 885), (1283, 980), (1388, 982), (715, 895), (407, 1018), (418, 1112), (707, 1063), (648, 1138)],
    "q_black": [(685, 562), (1483, 508), (920, 775), (802, 857), (915, 857), (337, 923), (320, 1080)],
    "q_can": [(185, 457), (204, 706), (1234, 672), (1330, 622), (1283, 860)],
    "res_h": [(250, 580), (232, 613), (245, 643), (240, 793), (240, 820), (232, 852), (248, 880), (215, 906), (530, 963), (305, 997), (232, 1027), (222, 1058), (565, 1050), (275, 1158), (722, 962), (740, 992), (935, 508), (960, 605), (1040, 750), (1255, 760), (1215, 793), (1510, 782), (1380, 820)],
    "res_v": [(258, 470), (337, 790), (386, 790), (430, 1235), (730, 1222), (772, 1222), (817, 1222), (992, 1150), (1228, 1100), (1160, 555), (775, 415), (950, 415), (1422, 350), (295, 380)],
    "blk_h": [(480, 935), (318, 1190), (1380, 495), (1385, 552)],
    "blk_v": [(846, 1060), (874, 1095), (900, 1050), (960, 1055), (1020, 1050), (1048, 1090), (1078, 1055), (1293, 385)],
    "dio_h": [(185, 557), (190, 763), (1165, 823), (640, 1022), (1325, 302)],
    "dio_v": [(477, 1195), (507, 1180), (553, 1195), (577, 1175), (642, 1250), (685, 1250), (932, 1020), (869, 885), (403, 1195), (1543, 640)],
    "link_h": [(440, 640), (327, 706), (1045, 633), (815, 722), (783, 750), (695, 828), (545, 860), (1092, 895), (208, 967)],
    "link_v": [(650, 710), (692, 740), (1137, 1075), (1165, 1095), (925, 395), (1338, 400), (892, 1280)],
}  # fmt: skip
EYELETS = [(155, 1463), (745, 1455), (965, 1450), (1547, 1440)]
FINGERS = ((95, 762), (915, 1570))  # the two groups of 18 contacts
