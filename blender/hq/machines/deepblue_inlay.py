"""Inside of Deep Blue: where every part of every board sits. Millimetres; plain data, used by the drawings and by the model alike.

A board lies in its own frame, u to the right and v upwards as one looks at its component side. A part is (kind, middle u, middle v, width, height,
more). Kinds: see `Inner.stuff` in deepblue_inside.py. Sources: deepblue.sources.md, "Inside".
"""

import random

# --- the thin node: x from its left wall, y from its face inwards, z from its floor -------------------------------------------------
FLOOR = 14.0  # top of the boards that lie on the floor
PLANAR = (6.0, 189.0, 273.0, 488.0)  # x, y, width, depth
MEMORY = (19, 44, 69, 95)  # places H, D, B, F
SLOTS = (192, 171, 149, 128)  # Micro Channel 1 to 4, in line with the brackets of the rear
SUPER = (8.0, 6.0, 268.0, 168.0)
DAUGHTER = (119.0, 8.0, 152.0, 154.0)
LIFT = 46.0  # the daughter card stands so much higher
MEMCARD = (300.0, 104.0, 318.0)  # length, height, y of its front end
CARD = (333.0, 122.0, 343.0)
EDGE = 9.0  # height of the tongue with the contacts
TONGUE = {"memory": (90, 246, 0.5), "card": (157, 275, 0.485)}  # from, to, where the notch is


def gif(x0, y0, x1, y1):
    """Box in the drawing of the 7012-397 board (600 x 422) to the frame of the planar."""
    a, b = PLANAR[2] / 422, PLANAR[3] / 600
    return (y0 + y1) / 2 * a, (x0 + x1) / 2 * b, (y1 - y0) * a, (x1 - x0) * b


def planar():
    """The chips and connectors of the 7012-397 planar, which has the same P2SC, connector numbers and memory places as this node."""
    t = {
        "J34": ("hdr", 115, 7, 155, 20, "white", 7), "U38": ("so", 189, 24, 222, 33), "U13": ("so", 73, 165, 110, 180), "U14": ("so", 73, 189, 110, 204),
        "X7/8": ("osc", 201, 113, 227, 128), "X13": ("osc", 262, 107, 268, 126), "X2/3": ("osc", 41, 139, 57, 154), "J22": ("hdr", 57, 175, 65, 209, "white", 8),
        "U11": ("plcc", 76, 212, 93, 229), "J3P": ("cells", 4, 179, 20, 267, "white", 11), "U27": ("qfp", 130, 154, 161, 193), "U41": ("sinkchip", 198, 142, 244, 192),
        "U52": ("plcc", 251, 141, 268, 156), "X11/12": ("osc", 254, 165, 269, 192), "U31": ("qfp", 153, 248, 197, 297), "U53": ("qfp", 244, 254, 285, 293),
        "U62": ("qfp", 306, 257, 348, 299), "J24": ("slot", 246, 317, 329, 329, "cream", 11), "U1": ("so", 24, 304, 35, 343), "U9": ("qfp", 59, 326, 99, 368),
        "X1": ("osc", 34, 348, 50, 362), "X5": ("osc", 154, 342, 173, 354), "U34": ("plcc", 176, 358, 193, 375), "X6": ("osc", 196, 353, 212, 369),
        "U47": ("so", 214, 347, 244, 365), "U48": ("so", 214, 374, 243, 390), "U54": ("qfp", 258, 342, 279, 363), "U59": ("plcc", 296, 336, 314, 358),
        "U64": ("plcc", 322, 336, 340, 358), "U29": ("qfp", 140, 365, 165, 393), "U71": ("qfp", 357, 333, 397, 375), "U75": ("qfp", 416, 349, 451, 384),
        "U100": ("qfp", 529, 341, 569, 383), "U103": ("qfp", 556, 254, 592, 290), "U96": ("plcc", 522, 43, 545, 66), "U97": ("plcc", 522, 76, 547, 100),
        "X14": ("osc", 461, 8, 478, 26), "FC1": ("tant", 471, 42, 503, 50), "FC2": ("tant", 471, 79, 503, 87), "J7A": ("hdr", 489, 6, 511, 15, "white", 9),
        "J21": ("hdr", 64, 391, 79, 400, "white", 8), "J23": ("hdr", 20, 405, 62, 412, "dark", 9), "J20": ("hdr", 94, 398, 166, 412, "dark", 9), "J25": ("hdr", 189, 393, 195, 411, "white", 8),
        "J27": ("cells", 207, 397, 252, 411, "white", 11), "J2": ("cells", 271, 387, 318, 414, "white", 13), "J3": ("hdr", 356, 390, 410, 404, "dark", 9),
        "J16": ("hdr", 433, 399, 482, 409, "dark", 9), "J15": ("slot", 499, 399, 558, 413, "dark", 11),
        "J1": ("jack", 583, 6, 600, 30, "dark", 13), "J5": ("jack", 583, 35, 600, 57, "dark", 13), "J6": ("jack", 583, 62, 600, 86, "dark", 13), "J8": ("jack", 583, 89, 600, 166, "steel2", 13),
    }  # fmt: skip
    out = [(k, *gif(*b[:4]), n, *b[4:]) for n, (k, *b) in t.items()]
    for i, y in enumerate((197, 225, 252, 279)):
        out.append(("can", *gif(22, y - 13, 48, y + 13)[:2], 19, 26, f"C{i + 1}"))
    for i, x in enumerate(MEMORY):
        out.append(("slot", x - PLANAR[0], 292, 8.4, 158, f"J{30 + i}", "slot", 11))
    for i, x in enumerate(reversed(SLOTS)):
        out.append(("slot", x - PLANAR[0], CARD[2] + 216 - PLANAR[1], 9, 126, f"J{10 + i}", "slot", 12))
    return out


# the node supervisor card, connectors after figure 1-12; the heat sinks after the catalogue; chips between them ESTIMATE
SUPERVISOR = [
    ("hdr", 25.5, 159.5, 42, 10, "J101", "dark", 11), ("dipsock", 14, 101, 13, 41, "EPROM"), ("hdr", 71, 137, 9, 52, "J107", "dark", 11), ("hdr", 88, 144.5, 9, 42, "J104", "dark", 11),
    ("hdr", 109, 125, 12, 30, "J103", "white", 9), ("hdr", 14.5, 39.5, 9, 64, "J106", "dark", 11), ("hdr", 71, 79, 9, 38, "J111", "white", 9), ("hdr", 71, 33, 8, 23, "J110", "white", 9),
    ("cells", 95.5, 47.5, 23, 47, "J102", "white", 13), ("sink", 147, 78, 62, 118, "", 15, 28, "y"), ("sink", 219, 108, 60, 84, "", 15, 28, "y"),
    ("qfp", 40, 112, 26, 26, ""), ("qfp", 42, 74, 20, 20, ""), ("so", 42, 48, 12, 20, ""), ("so", 42, 22, 12, 20, ""), ("so", 71, 8, 20, 9, ""), ("osc", 40, 138, 20, 9, ""),
    ("tant", 90, 98, 8, 5, ""), ("tant", 90, 110, 8, 5, ""), ("coil", 200, 36, 24, 11, ""), ("can", 228, 30, 13, 22, ""), ("can", 244, 30, 13, 22, ""), ("tant", 226, 50, 8, 5, ""),
    ("so", 256, 14, 12, 18, ""), ("so", 126, 154, 18, 9, ""), ("so", 156, 154, 18, 9, ""), ("so", 186, 160, 18, 9, ""), ("so", 216, 160, 18, 9, ""),
]  # fmt: skip
# daughter power card: heat sinks and J204 after figure 1-10
DAUGHTERS = [
    ("sink", 20, 68, 24, 76, "", 17, 28, "x"), ("sink", 110, 84, 62, 40, "", 16, 28, "y"), ("cells", 63, 88, 11, 28, "J204", "white", 11), ("hdr", 38, 12, 6, 20, "", "white", 8),
    ("coil", 52, 40, 26, 12, ""), ("coil", 52, 124, 26, 12, ""), ("can", 90, 122, 13, 20, ""), ("can", 105, 122, 13, 20, ""), ("can", 90, 106.5, 9, 14, ""), ("so", 20, 124, 16, 9, ""),
    ("so", 20, 12, 16, 9, ""), ("qfp", 136, 44, 14, 14, ""), ("so", 114, 48, 16, 9, ""), ("tant", 90, 46, 8, 5, ""), ("tant", 90, 56, 8, 5, ""), ("so", 122, 118, 9, 14, ""),
]  # fmt: skip

# switch adapter after the catalogue (assembly 27): one chip under a round finned cooler, two square modules, a tall memory chip, a clock near the rear
ADAPTER = [
    ("round", 214, 74, 44, 44, "", 4), ("tcm", 172, 92, 30, 30, ""), ("tcm", 172, 56, 30, 30, ""), ("so", 64, 72, 22, 50, ""), ("qfp", 112, 78, 30, 30, ""), ("so", 32, 96, 12, 24, ""), ("so", 32, 62, 12, 24, ""),
    ("hdr", 262, 96, 20, 9, "", "white", 7), ("osc", 262, 74, 20, 12, ""), ("so", 262, 52, 20, 9, ""), ("cells", 318, 70, 14, 60, "", "dark", 15), ("qfp", 292, 92, 20, 20, ""), ("qfp", 292, 60, 20, 20, ""),
    *[("so", 60 + 19 * i, 28, 9, 15, "") for i in range(13)],
]  # fmt: skip

# ESTIMATE, only the number of chips is known: eight chess chips in two rows, behind them the chips that speak to the Micro Channel
CHESS = [
    *[("pga", 30 + 47 * i, 96 - 46 * j, 39, 39, "") for j in range(2) for i in range(4)],
    ("qfp", 222, 92, 30, 30, ""), ("qfp", 222, 52, 30, 30, ""), ("qfp", 264, 92, 24, 24, ""), ("plcc", 264, 56, 17, 17, ""), ("osc", 296, 98, 20, 12, ""), ("so", 296, 78, 20, 9, ""), ("so", 296, 60, 20, 9, ""),
    *[("so", 166 + 15.5 * i, 19, 9, 13, "") for i in range(8)], *[("so", 26 + 22 * i, 18, 15, 8, "") for i in range(6)], ("tant", 300, 42, 9, 6, ""), ("tant", 300, 30, 9, 6, ""), ("tant", 264, 36, 9, 6, ""),
]  # fmt: skip

# memory card with eight SIMMs leaning in their sockets and three controllers under them
SIMMS = [(76 + 148 * i, 91 - 17 * j) for i in range(2) for j in range(4)]
MEMBOARD = [("tcm", 75, 24, 24, 24, "U3"), ("tcm", 150, 24, 24, 24, "U2"), ("tcm", 226, 24, 24, 24, "U1")]

# --- the switch: x from the middle, y from its face inwards ----------------------------------------------------------------------------
SWITCH = (-270.0, 250.0, 540.0, 440.0)
SHARE = (
    (0.08, 0.727),
    (0.19, 0.6),
    (0.295, 0.47),
    (0.403, 0.342),
    (0.528, 0.334),
    (0.64, 0.469),
    (0.752, 0.603),
    (0.864, 0.738),
)
SWITCHBOARD = [
    *[("sink", 540 * u, 440 * (1 - v), 50, 50, "", 10, 21, "y") for u, v in SHARE],
    ("hdr", 96, 8, 120, 9, "", "dark", 10), ("hdr", 270, 8, 90, 9, "", "dark", 10), ("hdr", 444, 8, 120, 9, "", "dark", 10),
    *[("so", 60 + 60 * i, 366, 18, 9, "") for i in range(8)], *[("so", 90 + 60 * i, 386, 18, 9, "") for i in range(7)], ("qfp", 270, 150, 30, 30, ""), ("osc", 270, 196, 20, 12, ""), ("so", 236, 150, 9, 18, ""),
    ("so", 304, 150, 9, 18, ""), ("qfp", 190, 80, 24, 24, ""), ("qfp", 350, 80, 24, 24, ""), *[("so", 230 + 20 * i, 60, 9, 16, "") for i in range(5)], *[("can", 50 + 22 * i, 40, 12, 18, "") for i in range(3)], *[("can", 446 + 22 * i, 40, 12, 18, "") for i in range(3)],
]  # fmt: skip
POWERCARD = (170.0, 150.0)
POWERCARDS = [
    ("sink", 112, 92, 84, 78, "", 17, 44, "y"), ("hdr", 90, 143, 130, 9, "", "dark", 12), ("coil", 42, 96, 28, 14, ""), ("can", 22, 122, 16, 28, ""), ("can", 42, 122, 16, 28, ""), ("cells", 24, 64, 12, 26, "", "white", 11),
    ("so", 60, 34, 16, 9, ""), ("so", 84, 34, 16, 9, ""), ("qfp", 116, 30, 18, 18, ""), ("tant", 142, 38, 8, 5, ""), ("tant", 142, 26, 8, 5, ""),
]  # fmt: skip
WATCHCARD = (154.0, 150.0)
WATCHCARDS = [
    ("hdr", 77, 143, 110, 9, "", "dark", 12), ("hdr", 84, 112, 64, 11, "", "white", 9), ("qfp", 48, 74, 28, 28, ""), ("dipsock", 86, 74, 14, 38, ""), ("so", 112, 82, 9, 18, ""), ("so", 128, 82, 9, 18, ""),
    ("so", 112, 56, 9, 18, ""), ("so", 128, 56, 9, 18, ""), ("osc", 24, 102, 20, 9, ""), ("so", 44, 30, 18, 9, ""), ("so", 72, 30, 18, 9, ""), ("so", 100, 30, 18, 9, ""), ("tant", 24, 50, 8, 5, ""), ("tant", 24, 64, 8, 5, ""),
]  # fmt: skip

BOARDS = {
    "planar": (*PLANAR[2:], planar(), 3), "supervisor": (*SUPER[2:], SUPERVISOR, 8), "daughter": (*DAUGHTER[2:], DAUGHTERS, 11), "adapter": (*CARD[:2], ADAPTER, 21), "chess": (*CARD[:2], CHESS, 33),
    "memory": (*MEMCARD[:2], MEMBOARD, 14), "switchboard": (*SWITCH[2:], SWITCHBOARD, 17), "psboard": (*POWERCARD, POWERCARDS, 19), "watchboard": (*WATCHCARD, WATCHCARDS, 23),
}  # fmt: skip


def small(name):
    """Resistors and capacitors in short rows by the chips, where there is room: (u, v, standing, colour). ESTIMATE, as their like on the sister cards."""
    w, h, parts, seed = BOARDS[name]
    r = random.Random(seed)
    low = 12 if name in ("adapter", "chess", "memory") else 3
    boxes = [
        (p[1] - p[3] / 2 - 2.2, p[2] - p[4] / 2 - 2.2, p[1] + p[3] / 2 + 2.2, p[2] + p[4] / 2 + 2.2) for p in parts
    ]
    if name == "memory":
        boxes += [(u - 70, v - 9, u + 70, v + 9) for u, v in SIMMS]
    if name == "switchboard":
        boxes.append((0, 400, w, h))
    out = []
    want = {"planar": 170, "switchboard": 150, "chess": 90, "adapter": 90, "memory": 24}.get(name, 45)
    big = [p for p in parts if p[0] not in ("can", "tant", "screw")]
    for _ in range(4000):
        if len(out) >= want:
            break
        p = r.choice(big)
        up, n = r.random() < 0.5, r.randint(2, 6)
        s = r.choice((-1, 1))
        if up:
            u, v = p[1] + s * (p[3] / 2 + r.choice((4, 7))), p[2] - p[4] / 2 + r.uniform(0, p[4])
        else:
            u, v = p[1] - p[3] / 2 + r.uniform(0, p[3]), p[2] + s * (p[4] / 2 + r.choice((4, 7)))
        col = r.choice(("smdc", "smdc", "smdr"))
        row = [(u, v + 2.7 * i) if up else (u + 2.7 * i, v) for i in range(n)]
        for a, b in row:
            q = (a - 1.7, b - 1.7, a + 1.7, b + 1.7)
            if (
                q[0] < 3
                or q[2] > w - 3
                or q[1] < low
                or q[3] > h - 3
                or any(q[0] < e[2] and q[2] > e[0] and q[1] < e[3] and q[3] > e[1] for e in boxes)
            ):
                continue
            boxes.append((a - 1.2, b - 1.2, a + 1.2, b + 1.2))
            out.append((a, b, not up, col))
    return out
