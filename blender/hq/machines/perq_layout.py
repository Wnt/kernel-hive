"""Three Rivers PERQ cabinet that opens: places of what is inside, millimetres in the frame of perq_case (x from the middle,
y back from the front face, z up from the floor). Sources and kinds: perq.sources.md, "Inside"."""

# --- card cage ----------------------------------------------------------------------------------------------------------

BW, BD = 304.8, 393.4  # a board: upright size, front edge to the end of its fingers
FRONT, BASE = 186.0, 174.0  # front edge and lower edge of the boards
PITCH = 27.4
# x of the solder side face of each slot, from the disk side
SLOT = {"cpuopt": 7.4, "cpu": 34.8, "mem": 62.2, "iob": 89.6, "ioopt": 117.0}
THICK = 1.6

# outline of each board, (u up, v back), counted round from the lower front corner; notches between the front connectors
END = [(300, 383.8), (297, 384), (297, BD), (169, BD), (169, 384.4), (166, 384.4), (166, BD), (157.5, BD), (157.5, 384.4), (154.5, 384.4), (154.5, BD), (136.5, BD), (136.5, 384.4), (133.6, 384.4), (133.6, BD), (4.2, BD), (4.2, 384), (0, 383.8)]  # fmt: skip
NOTCH = {
    "cpu": [(52.2, 57), (92.4, 104.4), (169.6, 181.2), (247.2, 252.2)],
    "mem": [(50.4, 55.3), (90.7, 95.9)],
    "iob": [(98.9, 104.2), (169.8, 181.8), (247, 252.3)],
}
DEEP = 10.2
# front contact groups: name, middle u, contacts a side
JACKS = {
    "cpu": [("JC", 74.7, 13), ("JB", 137.0, 25), ("JA", 214.2, 25)],
    "mem": [("", 73.0, 13)],
    "iob": [("JB", 137.0, 25), ("JA", 214.4, 25)],
}
BACK_GROUPS = [(68.9, 50), (233.0, 50)]
BARS = [(20.5, 31.3), (371.7, 381.8)]  # v of the two stiffeners
RIVETS = (11.2, 119.6, 183.6, 292.3)

# special parts of single boards: (u, v)
CRYSTAL = {"iob": [(99.5, 110.0, "8M"), (99.2, 185.8, "2.4576M")], "mem": [(40.6, 136.6, "60.4738 MHz")]}
RESNET = [(99.7, 134.6, 8), (176.1, 251.6, 3)]  # blue headers with resistors on the I/O board
REGULATOR = (199.0, 69.5)
TEAL = (36.8, 149.0)
CERAMIC = (216.1, 109.7)
TOCAN = {"mem": (45.7, 169.2), "iob": (35.7, 242.5)}
ELECTROLYTIC = (45.9, 322.5)
DELAY = (41.0, 247.5)

SIDE = 158.0  # inner face of the cage's side sheet
DIVIDER = -14.0
HEADERS = [
    (265.0, 387.4),
    (265.0, 311.0),
    (409.0, 387.4),
    (409.0, 311.0),
]  # y, z of the latched headers on the side sheet
BUS = [0.045 + 0.13 * i for i in range(8)]  # printed cross lines of a socket row, as shares of its height
STUDS = [104.0, 76.0, 48.0, 21.0]  # x of the +5 studs on the backplane

PSU = (-10.4, 133.0, 146.0, 566.0, 46.0, 106.0)  # x, y, z ranges

# --- disk: s forward from its rear edge, t down from its top edge, as in the squared-up photo ----------------------------

DISK_REAR, DISK_TOP = 603.0, 477.4
DISK_W, DISK_H = 556.0, 422.4
PAN = (-133.0, -99.0)  # outer (logic side) and inner face of the casting
BELT = ((126.6, 66.8), (353.0, 201.2), 30.0)  # motor pulley, spindle, half width of the cover
SLOTTED = ((161.8, 86.8), (301.2, 167.9))
ACTUATOR = (200.1, 10.2, 439.5, 136.4)
SINK = (444.0, 10.0, 551.0, 188.0)
DAMPER = (490.8, 233.6, 44.0)
LOCKBOX = (384.0, 157.0, 437.0, 232.0)
STARTER = (20.4, 9.4, 56.2, 111.7)
CASTING = [(42.8, 149.8, 153.8, 244.8, 20.0), (153.8, 149.0, 331.0, 243.0, 12.0)]
LOGIC = {
    "left": (27.3, 255.9, 160.0, 404.3),
    "mid": (150.6, 266.2, 323.3, 419.0),
    "right": (317.8, 261.2, 520.9, 405.1),
}
HUB, COVER_R = (203.0, 221.2), 183.0  # platter side: spindle from the front and lower edges, radius of the smoked cover
XCAP = (3.2, 165.8, 29.2, 185.6)
MOLEX = (3.0, 124.0, 47.0, 146.0)
MOUNTS = (26.4, 529.6)  # s of the shock mounts


# --- drawing of the boards ------------------------------------------------------------------------------------------------

MASK = {"cpu": (34, 60, 52), "mem": (15, 52, 36), "iob": (46, 51, 62)}
TRACE = {"cpu": (92, 142, 112), "mem": (58, 140, 92), "iob": (142, 96, 76)}
STRIP = {"iob": (106, 82, 58)}  # bare board in front of the mask

LINES = {
    "ram": ("JAPAN 1F1SQ", "HM6147LP-3"), "S240": ("P B8132A+", "DM74S240N"), "S374": ("SN74S374N", "8142DKP"), "S533": ("SN74S533N", "8143"),
    "DM240": ("B8133A+", "DM74S240N"), "S10": ("74S10N 8146", "S8"), "S175": ("74S175N 8147", "S8"), "S74": ("74S74N 8143", "S8"),
    "S138": ("74S138N 8142", "S8"), "S30": ("P138A+", "DM74S30N"), "AM2910": ("AM2910DC", "8140DM", "(C) 1978 AMD"), "S151": ("74S151N 8134", "S8"),
    "S00": ("74S00N 8122", "S8"), "LS240": ("74LS240N 8145", "S8"), "S189": ("SN74S189N", "8203WM"), "LS04": ("74LS04N 8145", "S8"),
    "AM93422": ("AM93422DC", "8140FM", "(C) 1979 AMD"), "S139": ("74S139N 8139", "S8"), "S181": ("74S181N 8135", "S8"), "S373": ("B8143A+", "DM74S373N"),
    "S182": ("74S182N 8111", "S8"), "S534": ("SN74S534N", "8111DMP"), "S100": ("AM25S10DC", "8047DKP"), "S225": ("SINGAPORE 8127A", "SN74S225N"),
    "LS670": ("74LS670N 8102", "S8"), "DM04": ("P125A+", "DM74S04N"), "LS163": ("0E3 T", "HD74LS163P"), "S112": ("74S112N 8123", "S8"),
    "S32": ("74S32N 8110", "S8"), "S195": ("EL SALVADOR 8110", "SN74S195N"), "S157": ("EL SALVADOR 8119", "SN74S157N"), "S02": ("74S02N 8145", "S8"),
    "S258": ("74S258N 8149", "S8"), "S166": ("SN74LS166NDS", "8128"), "S280": ("EL SALVADOR 8131X", "SN74S280N"), "S51r": ("74S51N 8123", "S8"),
    "MM2114": ("/130C", "MM2114N-3L"), "Z80CPU": ("8144 MOSTEK", "MK3880N", "Z80-CPU"), "UPD765": ("NEC", "D765AC"), "S153": ("74S153N 8136", "S8"),
    "S161": ("74LS161AN 8116", "S8"), "S51": ("7406N 8145", "S8"), "S244": ("74LS244N 8151", "S8"), "LS221": ("8135A+", "DM74LS221N"),
    "S221": ("8128A+", "DM74LS125N"), "S08": ("74LS08N 8148", "S8"), "Z80SIO": ("8132 MOSTEK", "MK3884N", "PHILIPPINES"), "S125": ("EL SALVADOR", "SN75124N"),
    "S174": ("74LS174N 8120", "S8"), "2903": ("/B8140A+", "DM86S64N"), "DM8131": ("/8031A+", "DS1489N"), "MC3417": ("MC3417L", "(M) 8145"),
    "Z80CTC": ("8134 MOSTEK", "MK3882N", "Z80-CTC"), "S163": ("74LS163N 8144", "S8"), "F9403h": ("9406 PC", "F 8015"), "DS8820": ("DS8820N", "F 8050"),
    "S14": ("74LS14N 8051", "S8"), "LS151": ("P136A+", "DM74LS151N"), "S1488": ("/8047A+", "DS1488N"), "TMS9914": ("TMS9914ANL", "DCS 8144", "2457 SINGAPORE"),
    "S283": ("74LS283N 8116", "S8"), "LS168": ("8101A+", "CD4051BCN"), "LM380r": ("/P147", "LM380N"), "S273": ("74LS273N 8201", "S8"),
    "S158": ("74S158N 8131", "S8"), "LS160": ("74LS160N 8148", "S8"), "AM2521": ("AM25LS2521PC", "8140DMP"), "F9403": ("N9403N 8204", "SA"),
    "EPROM1": ("TMS", "2532JL-45", "MAP8136"), "EPROM2": ("TMS", "2532JL-45", "MAP8136"),
}  # fmt: skip
MEMRAM = ("TMS4164-20NL", "P8144 P")
CERAMICS = {"AM2910", "AM93422", "S100", "EPROM1", "EPROM2", "UPD765", "MC3417"}
SOCKET = {
    n: "teal"
    for n in ("SF002", "TPE03", "AMY00", "SFA02", "ALC01", "RSC00", "MSK00", "MSK10", "MSK20", "MSK30", "P202", "S166")
}
SOCKET |= {"S51r": "wred", "LM380r": "wred"}
