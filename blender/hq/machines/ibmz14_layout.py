"""IBM z14 (machine type 3906): measures shared by the drawings and the model. Millimetres.

x is counted from the left edge of a frame as one looks at it (front or rear), z from the floor, depth from the plane of the frame.
Outside MEASURED (IBM GC28-6965), drawers SCALED from IBM's line drawings of the same machine (SG24-8451 chapter 9), doors solved from
three photographs: see ibmz14.sources.md.
"""

W, DEEP, H = 749.3, 1272.6, 2015.0
GAP, SIDE = 33.1, 17.8
FRONT, REAR = 323.0, 266.7
Y0 = -(FRONT + DEEP + REAR) / 2 + FRONT  # plane of the frames' front
Y1 = Y0 + DEEP
FRAMES = {"z": -GAP / 2 - W, "a": GAP / 2}  # left edge of each frame seen from the front
RECESS = 74.0  # how far the drawers stand behind the plane of the frame

# --- front door: the faceted cover, (x, z, depth) of its corners ------------------------------------------------------------------
V = {
    "TL": (113, 2014, 255), "TR": (592, 2014, 255), "A": (281, 1839, 321), "Ap": (298, 1799, 292), "R1": (592, 1430, 255), "L1": (113, 1339, 255),
    "B": (398, 891, 311), "Bp": (430, 844, 300), "L2": (113, 693, 255), "R2": (592, 560, 255), "C": (477, 221, 323), "Cp": (511, 186, 316),
    "BL": (113, 36, 255), "BR": (592, 36, 255),
}  # fmt: skip
FACETS = [("TL", "TR", "A"), ("TL", "A", "L1"), ("TR", "R1", "Ap"), ("Ap", "R1", "L1"), ("L1", "R1", "B"), ("L1", "B", "L2"),
          ("R1", "R2", "Bp"), ("Bp", "R2", "L2"), ("L2", "R2", "C"), ("L2", "C", "BL"), ("R2", "BR", "Cp"), ("Cp", "BR", "BL")]  # fmt: skip
SLITS = [("A", "TR", "Ap", "L1"), ("R1", "Bp", "L2", "B"), ("R2", "Cp", "BL", "C")]  # blue mesh between the facets
SLAB = (113, 592, 634.7, 212)  # left edge, right edge of the face, right edge of the chamfer and its depth
BASE = ((10, 14), (94, 99), (643, 99), (739, 14))  # plan of the inner door: x, depth
POCKET = ((722, 800, 1480), (606, 905, 1343))  # x, z from, z to: the recess with the latch at the free edge

# --- front of frame Z: (name of the drawing, x0, z0) ------------------------------------------------------------------------------
BATTERY = (617, 88)
BATTERIES = {"z": (1893, 1802), "a": (1806,)}
BATTERY_X = 65
BPR = (492, 57.3)
BPR_X, BPR_Z = 101, [1788 - 57.3 * (i + 1) for i in range(6)]
BPC = (492, 75)
BPC_Z = 1364
PCIE = (616, 289)
PCIE_X, PCIE_Z = 67, (1025, 724, 417, 114)
PCIE_A = (69, 1498)
CARDS = [
    91,
    117,
    143,
    169,
    257,
    283,
    309,
    335,
    396,
    422,
    448,
    474,
    562,
    588,
    614,
    640,
]  # left edges, 22 wide, in frame x
SWITCHES, FSP = (199, 503), 364
# which card slots hold a card in the drawer's front picture: the photograph shows part of them blank
FILLED = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 12, 13}

# --- front of frame A ----------------------------------------------------------------------------------------------------------------
SE = (610, 87)
SE_AT = (70, 1897)
SCH = (616, 42)
SCH_AT = (67, 1451)
CPC = (656, 173)
CPC_X, CPC_Z = 46, (1272, 1097, 917, 738)
FANOUT = [133 + 41.7 * i for i in range(10)]
WIDE = [552 + 36.4 * i for i in range(4)]
SMP = (246, 327, 408)
RPU = (152, 575)
PUMPS = (156, 343)
BLANK = (532, 155)  # x, width of the empty third place
RPU_Z = 160

# --- rear of frame A, seen from behind ---------------------------------------------------------------------------------------------
CPCR = (520, 179)
CPCR_X = 46
CPCR_Z = (1257, 1079, 901, 722)
STEEL = (150, 712, 566, 722)  # width, height, x0, z0
MDA = (300, 240)
MDAS = ((58, 455), (384, 455), (57, 190))

# --- the console tray in front of drawers 1 and 2 of frame Z ------------------------------------------------------------------------
TRAY = (85, 690, 575, 1325)
GLASS = (188, 576, 977, 1195)
BEZEL = (172, 598, 885, 1228)
KEYS = (205, 590, 628, 760)
WRIST = (216, 590, 580, 620)
