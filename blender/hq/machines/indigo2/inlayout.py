"""Where everything sits inside the Indigo2. The three slot boards and the processor module are read from straight photos of the loose
boards, squared up: millimetres from the left edge (front of the machine; for the module its rear) and from the top edge of the photo.
Sheet metal: photo of the open machine, camera solved. The processor board has no photo of its own: see MAINCHIPS.
"""

import random

L3, W3 = 312.0, 114.0  # slot board: length along the machine, width across it
EDGE_X, FRONT_Y = -88.0, -120.0  # inner edge and front end of the slot boards
BOARD_Z = {"video": 75.4, "vb2": 55.1, "gr5": 34.8}

# (x, y, w, h, name): name is drawn by indigo2_inart
GR5 = [
    (80, 58, 38, 40, "lsi_hq2"),
    (145, 42, 38, 40, "lsi_ge7"),
    (202, 39, 38, 40, "lsi_re3"),
    (24, 84, 23, 23, "amcc"),
]
GR5 += [(x, 85, 26, 27, "lsi_zrb") for x in (188, 224, 261)] + [(242, y, 14, 21, "lsi_s") for y in (18, 52)]
GR5 += [(42, y, 16, 7.4, "toshiba") for y in (36, 47, 58)] + [(x, 22, 6.4, 16, "sram") for x in (81, 91.5, 102, 112.5)]
GR5 += [(x, 85.5, 9, 24, "vram") for x in (116, 131.5, 146.5, 162)]
GR5 += [(x, y, 10, 24, "dram") for x in (274, 287.5, 301) for y in (20, 53)] + [
    (x, 85, 9.4, 24, "dram") for x in (288, 301)
]
GR5 += [(48, 80, 7.4, 5, "soic"), (48, 92, 7.4, 8.4, "soic")] + [(x, 38, 4.6, 7.4, "soic") for x in (113,)]
GR5 += [(113, y, 4.6, 7.4, "soic") for y in (49, 61)] + [
    (47, 15, 4.6, 8, "soic"),
    (57, 14, 4.6, 8, "soic"),
    (56, 26, 4.6, 7, "soic"),
]
GR5_PLUGS = [(146, 5, 116, 7.4, 8.0, "sblack"), (74, 109.6, 114, 9.0, 6.4, "sblack")]

VB2 = [(x, 20, 14, 21, "lsi_s") for x in (19, 47.5, 75.5)] + [
    (x, y, 25, 8.6, "toshiba") for x in (22, 57) for y in (42.6, 55.8, 69, 82.4, 95.4)
]
VB2 += [
    (84, 63.6, 12, 8.4, "soic"),
    (84, 76, 12, 8.4, "soic"),
    (83, 94.4, 16, 9.6, "soic"),
    (102, 46, 9.4, 9.4, "prom"),
]
VB2 += [(149, 36, 25, 26, "lsi_xmap"), (186.5, 36, 25, 26, "lsi_xmap")] + [
    (x, 82.5, 26, 27, "lsi_xmap") for x in (113, 150, 187)
]
VB2 += [
    (230, 44.5, 44, 42, "lsi_vc1"),
    (270, 50, 28, 28, "bt457"),
    (270, 87, 28, 28, "bt457"),
    (228, 75, 10.6, 10.6, "soic"),
    (243, 75, 10.6, 10.6, "bt"),
]
VB2 += [(x, 9, 7.6, 4.4, "soic") for x in (224, 238, 253, 263, 273.5, 284, 295.5)] + [
    (x, 90, 8, 4.4, "soic") for x in (212.5, 224, 235.5, 246.5)
]
VB2 += [(x, y, 8, 5, "soic") for x in (95.5, 105.5) for y in (25, 34)] + [
    (119, 25.4, 11, 7.6, "soic"),
    (119, 38, 8, 5, "soic"),
    (119, 50, 8, 5, "soic"),
]
VB2_PLUGS = [(148, 59.6, 110, 7.4, 6.6, "ivory")]
VB2_CAN = (213, 75, 11.6, 11.6)

VIDEO = [(28, y, 29, 28, "lsi_ab1") for y in (19, 56, 93)] + [
    (96, 23.4, 29, 28, "lsi_cc1"),
    (154.4, 24, 27, 27, "philips"),
    (163, 86, 24, 24, "philips2"),
]
VIDEO += [(65, y, 16, 7.4, "dram2") for y in (9.4, 22.4, 35.4, 48.2)] + [
    (x, 93, 16.4, 9.4, "soic") for x in (209, 231, 253)
]
VIDEO += [
    (75.6, 100, 11.6, 11.6, "prom"),
    (185, 91, 9, 12, "soic"),
    (177, 35, 8, 11, "soic"),
    (154, 46.4, 8, 7.4, "soic"),
    (184, 74, 6.4, 7.4, "soic"),
]
VIDEO += [(130.6, 12.4, 7.4, 4.4, "soic"), (130.6, 29, 7.4, 4.4, "soic"), (120.4, 29, 7.6, 4.4, "soic"), (75.6, 72, 8, 4.4, "soic"), (120.4, 76.4, 7.4, 4.4, "soic"), (136, 76.4, 7.4, 4.4, "soic"), (120.4, 104, 8, 4.4, "soic"), (136, 102.8, 7.4, 4.4, "soic"), (61, 60, 8, 5, "soic")]  # fmt: skip
VIDEO_CANS = [(118, 46, 11.6, 11), (133, 46, 11.6, 11)]
VIDEO_LABEL = (286, 6, 33, 8)

NOTCH = 163.0  # behind this the boards are narrower
NARROW = {"video": 9.0, "vb2": 9.0, "gr5": 8.6}
POSTS = [(5, 5), (5, 109), (144, 109), (307, 5), (307, 108)]
WORDS = {"gr5": (22, 17.4, 30, 180), "vb2": (184, 15.6, 46, 180), "video": (228, 3.6, 0, 0)}

# processor module, 162 x 123 mm; left edge = rear
MW, MH = 162.0, 122.6
MOD_AT = (-62.0, 7.0, 25.0)  # x of its lower edge, y of its left edge, z of its upper face
CPU = (97, 65, 46, 46)
SINK = (98, 65.6, 28.6, 27.6)
SOCKET = (54, 37, 22, 22)
MOD = [(x, y, 19, 19.6, "samsung") for x in (55.6, 141.4) for y in (63.6, 90)] + [(145, 37, 14, 14, "idt")]
MOD += [(x, 30.4, 8.2, 13.4, "soic") for x in (84.6, 108.6, 127)] + [
    (x, 17, 4.6, 7.6, "soic") for x in (75, 86, 97, 108, 118.8, 130, 141.6)
]
MOD += [(74.4, 103, 12, 9, "soic"), (108.6, 103, 8, 11.6, "soic")]
MOD_CAN = (95, 110.6, 12, 11.6)
MOD_CAPS = [(5.4, 26, 4.4, 7.6), (10.6, 26, 4.4, 7.6), (4.8, 105, 4.4, 7.6), (10, 105, 4.4, 7.6)]
MOD_CHIPS = [
    (46.6, 21.6, 6, 2.6),
    (70.4, 39.6, 2.6, 6),
    (131, 44.6, 2.6, 6),
    (70.4, 79.4, 2.6, 6),
    (87, 93.6, 6, 2.6),
    (46.4, 108.4, 6, 2.6),
    (60.6, 108.4, 6, 2.6),
    (131.4, 110.4, 2.6, 6),
    (141, 110.4, 2.6, 6),
    (83, 107, 2, 5),
]
MOD_SCREWS = [(4.6, 14.6), (44.6, 14.6), (152, 14.2), (4, 117), (44.6, 117), (153, 117)]
MOD_HOLES = [(96, 30), (96, 95)]

# processor board in the machine's own x and y; its upper face at MAIN_Z
MAIN = (-208.0, -158.0, 84.0, 217.0)
MAIN_Z = 14.0
SIMM_Y = [160.4 - 12.4 * i for i in range(12)]  # bank A at the rear, bank C under the drive tray
SIMM_X = (-60.0, 48.0)
FITTED = (8, 9, 10, 11)  # the guide fills bank C first
# Rows of the later sister board (IP28), read from photos of the opened machine; the three large ones also from figure 8-38 of the guide.
MAINCHIPS = [
    (-98, 186, 14, 13, "asic"),
    (-117, 182, 18, 18, "adaptec"),
    (-106, 153, 27, 27, "intel_a"),
    (-106, 119, 32, 32, "intel_b"),
    (-106, 82, 32, 32, "intel_b"),
    (-137, 58, 32, 32, "intel_c"),
    (-124, 10, 34, 34, "lsi_eiu"),
    (-95.6, 6, 12, 12, "asic"),
    (-112, 57, 9, 14, "asic"),
    (-148, 84, 8, 13, "asic"),
    (25, -112, 38, 38, "asic"),
    (-20, 174, 13, 13, "level"),
    (4, 174, 13, 13, "maxim"),
    (32, 177, 23, 23, "asic"),
    (-28, 187, 13, 8, "asic"),
    (-12, 187, 13, 8, "asic"),
]
MAINCHIPS += [(x, 173, 10, 6, "soic") for x in (-67, -54, -41)]
MAINCHIPS += [(x, y, 7, 11, "soic") for x in (-172, -190) for y in (92, 74, 56, 38, 20, 2, -16, -34)]
MAINCHIPS += [(x, -76, 14, 22, "asic") for x in (-190, -160, -130)] + [
    (x, -40, 7, 11, "soic") for x in (-150, -134, -118)
]
MAINCHIPS += [(x, y, 11, 7, "soic") for x in (-36, -14, 8, 30) for y in (-76, -52, -28)]
MAIN_CANS = [(-94, 52, 8, 11), (-94, 37, 8, 11), (-94, 22, 8, 11), (-128, 34.5, 11, 8)]
MAIN_PROMS = [(-132, 106), (-132, 92)]
MAIN_COILS = [(-148, 104), (-159, 104)]
MAIN_TANTS = [(-156, 30), (-150, 18), (-158, 6), (-148, -8), (-104, -20)]
MAIN_BLUES = [(-110, y) for y in (38.0, 41.4, 44.8)]
CLOCK = (-55.0, 189.0, 37.0, 15.0)  # clock chip with its battery, on the photo of the sister board
AUDIO = (-206.0, 117.0, -129.0, 197.0)  # small board on top of the processor board, by the audio jacks
AUDIO_Z = 9.0

# backplane, seen from the slot boards: a runs to the front from BP_Y, height from BP_Z
BP_X, BP_Y, BP_Z = -83.6, 192.0, 13.0
BP = (298.0, 102.0)
BP_A = 9.5  # where the board begins: the tabs of the cards pass behind it
BP_SCREWS = [(14, 6), (150, 6), (292, 6), (292, 96), (14, 96), (150, 96)]
LONG = (12.0, 144.0)  # brown bus slots, along a
SHORT = (182.0, 292.0)  # black graphics slots
PACKS = [(19, 40, "wyellow"), (42, 66, "wyellow"), (68, 84, "wred"), (86, 130, "wyellow")]
BLUES = (206.0, 268.0)

FAN_BACK = -131.0  # rear edge of the sheet box round the front fan


def scatter(name, chips, box, n, seed=0):
    """Small parts at invented places in the gaps between the chips: (x, y, w, h, colour), y counted down from the top edge."""
    rng = random.Random(name + str(seed))
    x0, y0, x1, y1 = box
    out = []
    for _ in range(n * 6):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1)
        w, h = rng.choice(((3.2, 1.6), (1.6, 3.2), (2.0, 1.2), (1.2, 2.0), (4.4, 2.2)))
        near = (*chips, *out)
        if any(abs(x - q[0]) < (w + q[2]) / 2 + 1.5 and abs(y - q[1]) < (h + q[3]) / 2 + 1.5 for q in near):
            continue
        out.append(
            (
                x,
                y,
                w,
                h,
                rng.choice(("tan", "tan", "ivoryd", "sblack", "tan", "tant") if w > 4 else ("tan", "tan", "sblack")),
            )
        )
        if len(out) >= n:
            break
    return out


def small(name):
    box = (4, 4, 296, 104)
    parts, plugs = {"gr5": (GR5, GR5_PLUGS), "vb2": (VB2, VB2_PLUGS), "video": (VIDEO, ())}[name]
    keep = [q[:4] for q in (*parts, *plugs)] + [(x, y, 9, 9) for x, y in POSTS]
    if name == "video":  # most of its rear third is analogue parts
        keep += [q for q in VIDEO_CANS] + [(230, 107, 162, 16)]
        return scatter(name, keep, (178, 6, 292, 98), 190) + scatter(name, keep, (50, 4, 176, 104), 50, 1)
    keep += [VB2_CAN, (228, 109, 160, 14)]
    return scatter(name, keep, box, 130)


def main_small():
    """Small parts of the processor board, y upwards in the machine's frame."""
    keep = [q[:4] for q in (*MAINCHIPS, *MAIN_CANS, CLOCK)] + [
        (-6, 92, 122, 152),
        (-84, 40, 12, 310),
        (-10, 205, 180, 22),
    ]
    keep += [
        (-150, 208, 110, 16),
        (-167, 157, 80, 84),
        (-72, 100, 10, 80),
        (32, 194, 46, 10),
        (-110, 41, 22, 12),
        (54, -94, 12, 110),
    ]
    keep += [(x, y, 12, 14) for x, y in (*MAIN_PROMS, *MAIN_COILS, *MAIN_TANTS)]
    return scatter("main", keep, (MAIN[0] + 6, MAIN[1] + 38, MAIN[2] - 5, MAIN[3] - 6), 230)
