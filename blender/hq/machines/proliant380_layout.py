"""Places inside the first ProLiant DL380: plain data in millimetres, in the server's own frame (proliant380_front). The system board
follows a photo of board 157824-001 seen from above (pixels of the picture at 1932 wide), laid over the connectors of the closed rear;
cages, fans, riser and supplies follow Compaq's figure 1-5. Sources: proliant380.sources.md, "Inside".
"""

K = 4.22  # photo pixels in a millimetre
ZB = 8.2  # component side of the system board


def spot(px, py):
    """Photo pixels to (x, y) of the server; the picture's right is the rear, its lower edge the server's right."""
    return (py - 415) / K - 71.0, 543.0 - (1535 - px) / K


BOX = (-66.0, 246.0, 212.0, 544.0)  # what the board's picture covers
OUTLINE = [
    (-64, 249),
    (210.6, 249),
    (210.6, 398.5),
    (184, 398.5),
    (184, 515.5),
    (199, 515.5),
    (199, 541.6),
    (-64, 541.6),
]
KEYHOLES = [spot(325, 470), spot(320, 1590), spot(1455, 1535), spot(310, 995)]

DIMMS = [spot(990, p)[0] for p in (440, 480, 520, 560)]
DIMM_Y = (347.0, 480.0)
FITTED = DIMMS[3]  # socket 1, the one nearest the processors
CPU_X = [15.5, 57.0]
CPU_Y = (357.0, 490.0)
PPM_X = [8.4, 59.3]
PPM_Y = (267.0, 345.0)
RISER_X = 83.0
RISER_Y = (350.0, 496.0)
# px, py, extent along px, extent along py, thickness, picture
CHIPS = [(430, 545, 118, 118, 3.2, "asic"), (1000, 677, 165, 155, 3.0, "bridge"), (337, 682, 62, 62, 4.6, "rom"), (450, 690, 60, 58, 2.6, "blankchip"),
         (505, 1215, 118, 120, 3.2, "blankchip"), (715, 1230, 122, 118, 3.4, "blankchip"), (1040, 1232, 118, 118, 3.4, "blankchip"), (1322, 1180, 118, 122, 3.2, "ati"),
         (1180, 1200, 48, 88, 1.4, "blankchip"), (1322, 1325, 50, 88, 1.4, "blankchip"), (1380, 1040, 46, 46, 1.6, "blankchip"), (560, 1330, 80, 40, 2.4, "blankchip"),
         (650, 870, 80, 32, 2.4, "blankchip"), (385, 870, 55, 28, 1.8, "blankchip"), (1210, 690, 52, 30, 1.8, "blankchip"), (1195, 1006, 55, 34, 2.2, "blankchip"),
         (1465, 945, 60, 62, 6.0, "blankchip"), (925, 1382, 36, 54, 3.0, "blankchip"), (320, 768, 38, 52, 1.8, "blankchip"),
         *[(x, y, 42, 24, 1.6, "blankchip") for x in (450, 497, 543) for y in (870, 912)], *[(x, 1014, 54, 34, 1.4, "blankchip") for x in (838, 898, 1055, 1115)],
         *[(x, 1080, 24, 38, 1.6, "blankchip") for x in (455, 500, 541)], *[(x, 1352, 38, 32, 1.6, "blankchip") for x in (990, 1085)], (1168, 1300, 34, 34, 1.6, "blankchip"), (922, 1290, 30, 34, 1.6, "blankchip"),
         (395, 1090, 22, 62, 1.6, "blankchip"), (428, 1385, 24, 40, 1.6, "blankchip"), (704, 1362, 26, 28, 1.6, "blankchip"), (750, 1366, 26, 28, 1.6, "blankchip")]  # fmt: skip
LEADED = {
    (430, 545): 40,
    (505, 1215): 36,
    (1322, 1180): 40,
    (450, 690): 16,
    (1180, 1200): 25,
    (1322, 1325): 25,
}  # legs on each side
CARRIERS = [(715, 1230, 152, 150), (1040, 1232, 140, 145)]  # green carriers of the two ball grid chips
TANTS = [(470, 628), (625, 455), (630, 565), (710, 600), (750, 658), (1152, 688), (1172, 688), (1255, 632), (1408, 640), (1408, 683), (1220, 747), (660, 810), (585, 865), (1228, 860), (1345, 815), (313, 942),
         (635, 1003), (950, 1012), (967, 1012), (984, 1012), (1000, 1012), (362, 1035), (320, 1050), (580, 1045), (580, 1087), (560, 1118), (845, 1115), (890, 1115), (932, 1112), (1183, 1105), (1201, 1105),
         (830, 1146), (905, 1237), (1228, 1240), (1418, 1115), (1422, 1175), (1422, 1192), (415, 1320), (587, 1383), (487, 1397), (807, 1380), (826, 1380), (1160, 1357), (1178, 1357), (1197, 1357), (1216, 1357),
         (1045, 1395), (1374, 1348), (1425, 1322), (1450, 1427)]  # fmt: skip
CANS = [(820, 855), (820, 905), (1140, 845), (1185, 895)]  # purple, 10 mm wide
SCREWS = [(765, 742), (765, 853), (765, 908), (768, 1020), (1278, 732), (1287, 838), (1290, 892), (1296, 1000)]
SWITCHES = [(470, 817, 66, 28), (325, 880, 38, 88)]
POWER = [(526, 485, 42, 82, "ivory"), (577, 537, 44, 184, "ivory"), (533, 585, 32, 88, "black")]
HEADERS = [
    (310, 1185, 235),
    (355, 1185, 235),
    (310, 1440, 218),
    (355, 1440, 218),
]  # px, py of the middle, extent along py
SWITCH_HEADER = (395, 1580, 94, 34)
SCSI = [(1050, 1452), (1295, 1452)]  # port 2, port 1
BATTERY = (530, 1490)
CARD = (172.0, 397.6, 208.0, 324.6)  # Smart Array card: x0, y1, x1, y0
BUZZER = (518, 1018)

PITCH = 20.32
SLOT_Z = [44.6 + PITCH * i for i in range(4)]
RISER = [
    (327, 26),
    (359, 26),
    (359, 12),
    (420, 12),
    (420, 18),
    (422.5, 18),
    (422.5, 12),
    (488, 12),
    (488, 26),
    (513, 26),
    (513, 113),
    (506, 113),
    (506, 119),
    (334, 119),
    (334, 113),
    (327, 113),
]


def mm(px):
    return px / K


def boxes():
    """Areas that larger parts cover; no small parts are scattered there."""
    out = []

    def add(px, py, a, b, g=1.0):
        x, y = spot(px, py)
        out.append((x - b / K / 2 - g, y - a / K / 2 - g, x + b / K / 2 + g, y + a / K / 2 + g))

    for q in (*CHIPS, *CARRIERS, *SWITCHES, *POWER, SWITCH_HEADER):
        add(*q[:4])
    for p in TANTS:
        add(*p, 26, 26)
    for p in (*CANS, *SCREWS):
        add(*p, 46, 46)
    for x, y, b in HEADERS:
        add(x, y, 44, b)
    for p in SCSI:
        add(*p, 225, 90)
    add(*BATTERY, 125, 160)
    add(*BUZZER, 60, 60)
    for x in DIMMS:
        out.append((x - 5, 336, x + 5, 492))
    for x in CPU_X:
        out.append((x - 8, 344, x + 8, 508))
    for x in PPM_X:
        out.append((x - 8, 262, x + 8, 350))
    out.append((RISER_X - 6, 348, RISER_X + 6, 498))
    out.append((CARD[0] - 2, CARD[3] - 1, CARD[2] + 2, CARD[1] + 1))
    out.append((-66, 512, 201, 544))
    return out


def scatter(seed="board", per=5.0):
    """Chip capacitors and resistors in short rows: how thickly they lie follows the photo, the single places are drawn by lot."""
    from machines import dl380g9_layout as gen9

    fields = (
        (-62, 250, 150, 346, 0.8),
        (-30, 346, 80, 510, 0.45),
        (88, 270, 210, 398, 0.8),
        (88, 398, 182, 512, 0.8),
        (-62, 484, 60, 512, 0.7),
    )
    return gen9.small(fields, OUTLINE, boxes(), seed, per)
