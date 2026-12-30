"""The processor drawer of the IBM z14, opened, laid out after IBM's photograph from above (SG24-8451, figure 2-5) and heights from its
rear view (figure 2-6). In the drawer's own frame: x from the left of the frame, y from the drawer's front, z from its lower edge."""

from machines.ibmz14 import layout as lay
from machines.ibmz14.inkit import D, STAND

FLOOR = 24.0  # the board over the drawer's lower edge
CP = (142, 236, 330, 425, 519, 612)  # middles of the six processor modules
CP_Y = 419
SC = (376, 322)
BANKS = [c + (i - 2) * 12.7 for c in (211, 321, 433, 545, 632) for i in range(5)]
DIMM_Y, DIMM_H = (481, 681), 104
OUT_DIMM = 12  # the memory module that comes out
POLS = (74, 165, 253, 277, 365, 389, 476, 501, 590, 678)
OUT_POL = 5
OUT_CPU, OUT_CAP = 4, 1
MANIFOLD = (514, 535, 143, 161)
HOSES = (84, 148, 189, 250, 293, 353, 395, 452, 495, 554, 602, 658)  # where the twelve hoses meet the manifold
FAN_OUT, FSP_OUT = 3, 1  # the PCIe fanout and the service card that come out
CARDS = [49, 91, *lay.FANOUT]


def frame(s, z):
    """Aims the sheet at the drawer whose lower edge stands at z."""
    s.face("a")
    s.m = s.m @ type(s.m).Translation((0, D + 14, z))
    return s


# --- front -------------------------------------------------------------------------------------------------------------------------
def front(own):
    """The drawer's front as on the closed machine, the two cards that come out on sheets of their own (`own(name)`)."""
    o, (w, h) = lay.CPC_X, lay.CPC
    s = frame(own("cpu_drawer"), lay.CPC_Z[0])

    def face(t, x0, x1, z0, z1, y=0.0):
        t.front(o + x0, o + x1, z0, z1, y, t.bit("cpc", (w, h), (x0, z0, x1, z1)))

    def out(t, a, b, c, d, e):
        t.proud(o + a, o + c, b, d, -e, 0, t.bit("cpc", (w, h), (a, b, c, d)))

    a, b = lay.FANOUT[FAN_OUT] - o, 91 - o
    for x0, x1 in ((0, b), (b + 37, a), (a + 36, w)):
        face(s, x0, x1, 0, h)
    for x0, x1 in ((b, b + 37), (a, a + 36)):
        face(s, x0, x1, 0, 37)
        face(s, x0, x1, 170, h)
    out(s, 49 - o, 37, 49 - o + 37, 170, 12)
    t = frame(own("fsp"), lay.CPC_Z[0])
    out(t, b, 37, b + 37, 170, 12)
    for i, f in enumerate(lay.FANOUT):
        q = f - o
        t = frame(own("fanout"), lay.CPC_Z[0]) if i == FAN_OUT else s
        if i == FAN_OUT:
            face(t, q, q + 36, 37, 170, -0.2)
        out(t, q + 29, 40, q + 36, 167, 27)
        out(t, q + 4, 144, q + 28, 158, 21)
        if i < 8:
            out(t, q + 10, 101, q + 27, 136, 13)
    for f in lay.WIDE:
        q = f - o
        out(s, q, 10, q + 35, 138, 10)
        out(s, q + 2, 14, q + 9, 134, 26)
    for q in lay.SMP:
        out(s, q - o, 5, q - o + 79, 33, 14)
    s.block(o + 507, o + w, -36, 0, 150, 152, "zx_zinc")
    for x0, x1 in ((0, 2.5), (w - 2.5, w)):
        s.block(o + x0, o + x1, -14, 46, 0, h, "zx_steel2")
    s.block(o, o + w, -12, 6, h - 2, h, "zx_steel2")
    for x in (607, 641):
        s.rod(x, 0, 161, 9, -30, 0, "zx_black2", n=10)


# --- the open drawer ----------------------------------------------------------------------------------------------------------------
def drawer(s, z):
    frame(s, z)
    x0, (w, h) = lay.CPC_X, lay.CPC
    x1, f = x0 + w, FLOOR
    s.lie("board", x0, x1, 262, 494, f)
    s.block(x0, x1, 494, 700, f - 6, f, "in_black")
    s.lie("lid", x0, x1, 6, 700, 1, -1)
    for a, b in ((x0, x0 + 2.5), (x1 - 2.5, x1)):
        s.block(a, b, 46, 700, 1, h - 3, "in_steel")
        s.block(a if a == x0 else a - 9, b if a != x0 else b + 9, 262, 700, h - 5, h - 3, "in_steel")
    for a, b in ((x0 + 2.5, x0 + 10), (x1 - 10, x1 - 2.5)):  # dark channels along the walls
        s.block(a, b, 262, 470, f, 120, "in_black2")
    cage(s)
    beam(s)
    # controller module under its stack of plates is lifted out: here its module and the socket stay
    x, y = SC
    s.block(x - 40, x + 40, y - 40, y + 40, f, f + 6, "in_black")
    s.box(68, 68, 3, "in_olive", x, y, f + 6)
    s.box(66, 66, 7, "in_cap", x, y, f + 9, "cap", 0.4)
    for i, x in enumerate(CP):
        socket(s, x)
        if i != OUT_CPU:
            module(s, x, capped=i != OUT_CAP)
    small(s)
    ends(s)
    for i, x in enumerate(BANKS):
        s.block(x - 4.2, x + 4.2, DIMM_Y[0], DIMM_Y[1], f, f + 9, "in_black2")
        for y, q in ((DIMM_Y[0] - 4, 1), (DIMM_Y[1] - 6, -1)):  # latches at both ends of the socket
            s.box(7.4, 10, 112, "in_black", x, y + 5, f, None, 0.8)
            s.box(5, 9, 5, "in_black2", x, y + 5 + q * 6, f + 100)
        if i != OUT_DIMM:
            memory(s, x)
    for i, x in enumerate(POLS):
        s.block(x - 4, x + 4, 486, 676, f, f + 7, "in_white")
        if i != OUT_POL:
            pol(s, x, False)
    x = 119.5  # five places without memory under one block
    s.box(54, 122, 108, "in_foam", x, 595, f, None, 1.5)
    for q in (529, 661):
        s.block(x - 27, x + 27, q - 5, q + 5, f, f + 96, "in_black")
        for i in range(5):
            s.box(7, 16, 112, "in_black2", x + (i - 2) * 11, q + (-14 if q < 600 else 14), f, None, 0.8)


def cage(s):
    """Steel cage of the twelve cards at the front: their guides, their boards on edge, and the box of the four wide cards beside it."""
    x0, x1, h = lay.CPC_X, lay.CPC_X + lay.CPC[0], lay.CPC[1]
    s.block(x0 + 2.5, x1 - 2.5, 4, 205, 30, 32, "in_steel")
    s.block(x0, x1, 204, 209, 2, h - 6, "in_steel")
    for i, x in enumerate(CARDS):
        s.block(x - 3, x - 2, 14, 204, 32, h - 6, "in_alu2")
        s.block(x + 6, x + 26, 196, 204, 44, 150, "in_black")  # backplane socket
        if i not in (FSP_OUT, FAN_OUT + 2):
            with s.inset(x + 5, 3, 37, STAND):
                board_card(s, "fsp" if i < 2 else "fanout", full=False)
    s.lie("ifb", 551.5, x1 - 0.2, 38, 212, h - 2)
    s.block(551.5, x1 - 0.2, 36.5, 38, 140, h - 2, "in_zinc")
    s.block(549.5, 551.5, 14, 212, 32, h - 2, "in_zinc")


def cover(s, z):
    """Sheet over the fanout cards, with its fields of holes."""
    frame(s, z)
    x0, h = lay.CPC_X, lay.CPC[1]
    s.lie("cage", x0 + 0.2, x0 + 505, 14.5, 205, h - 2)
    s.block(x0 + 0.2, x0 + 505, 14.5, 205, h - 4, h - 2.1, "in_alu2")
    s.block(x0 + 0.2, x0 + 505, 203, 205, h - 16, h - 4, "in_alu2")
    s.block(x0 + 3, x0 + 4.5, 16, 203, h - 14, h - 4, "in_alu2")
    s.block(x0 + 503, x0 + 504.5, 16, 203, h - 14, h - 4, "in_alu2")


def lid(s, z):
    """Cover over the open middle and rear of the drawer. The photograph shows the drawer without it: ESTIMATE."""
    frame(s, z)
    x0, x1, h = lay.CPC_X + 0.3, lay.CPC_X + lay.CPC[0] - 0.3, lay.CPC[1]
    s.lie("lid", x0, x1, 262, 702, h)
    s.lie("lid", x0, x1, 262, 702, h - 1.4, -1)
    for y in (262, 700.6):
        s.block(x0, x1, y, y + 1.4, h - 9 if y < 300 else h - 14, h - 0.1, "in_steel")
    for y in (330, 440, 560, 650):  # pressed ribs
        s.block(x0 + 40, x1 - 40, y, y + 12, h, h + 1.6, "in_alu2")
    for x in (x0 + 14, x1 - 14):
        for y in (280, 480, 684):
            s.screw_top(x, y, h, 4, "in_blue")


def beam(s):
    """Cast beam behind the cage and the block with two large bolts that carries the drawer's water couplings."""
    x0, x1 = lay.CPC_X, lay.CPC_X + lay.CPC[0]
    s.block(x0 + 2.5, x1 - 2.5, 209, 262, 40, 158, "in_alu2")
    s.box(480, 50, 5, "in_alu", x0 + 246, 235.5, 158, None, 1)
    for x in (70, 128, 200, 274, 346, 420, 488):
        s.rod(x, 254, 0, 2.6, 163, 163.1, "in_black", "z", 8)
    s.box(90, 74, 12, "in_alu", 580, 240, 156, None, 2)
    for y in (232, 264):
        s.screw_top(580, y, 168, 8)
        s.block(556, 604, y - 1, y + 1, 168, 170.5, "in_alu2")
    for x in (548, 560, 600, 612):
        s.block(x - 1.5, x + 1.5, 208, 274, 168, 171, "in_alu2")
    s.box(34, 40, 8, "in_zinc", 641, 229, 158, None, 1)
    s.box(84, 22, 6, "in_alu", 492, 227, 163, None, 2)
    for x in (470, 499):
        s.screw_top(x, 227, 169, 5, "in_black2")
    s.prism([(522, 268), (572, 268), (560, 357), (531, 357)], 108, 111, "in_zinc")  # bracket with a blue touch point
    s.block(522, 572, 264, 268, 108, 158, "in_zinc")
    s.screw_top(540, 348, 111, 6.5, "in_blue")


def ends(s):
    """What stands along both walls: latches with blue tops, plates with a socket and a screw, posts; rails before and behind the memory."""
    x0, x1, f = lay.CPC_X, lay.CPC_X + lay.CPC[0], FLOOR
    for a, b in ((x0 + 11, x0 + 45), (x1 - 45, x1 - 11)):
        m = (a + b) / 2
        s.block(a, b, 312, 363, 98, 101, "in_zinc")
        s.block(a, b, 361, 363, f, 98, "in_zinc")
        s.box(12, 20, 7, "in_black", m, 325, 101)
        s.screw_top(m, 352, 101, 4)
        s.box(30, 22, 10, "in_zinc", m, 287, 112, None, 3)
        s.box(20, 9, 8, "in_blue", m, 279, 122, None, 2)
        s.block(m - 3, m + 3, 270, 312, 106, 112, "in_bright")
        s.block(m - 11, m + 11, 455, 470, f, 110, "in_alu2")
        s.screw_top(m, 462, 110, 4.5)
    for x, y in ((492, 291), (294, 290)):
        s.block(x - 8, x + 8, y - 8, y + 8, f, 96, "in_alu2")
        s.screw_top(x, y, 96, 4)
    s.block(x0 + 2.5, x1 - 2.5, 471, 474, 40, 134, "in_alu2")
    s.block(x0 + 2.5, x1 - 2.5, 466, 474, 132, 134.5, "in_alu")
    for a, b in ((x0 + 2.5, 536), (620, x1 - 2.5)):  # the rail leaves room for the two water hoses
        s.block(a, b, 686, 700, 150, 163.9, "in_alu2")
        c, e = max(a, x0 + 8), min(b, x1 - 8)
        uv = s.bit("strip", (640, 14), (c - x0 - 8, 0, e - x0 - 8, 14))
        s.quad([(c, 686, 164), (e, 686, 164), (e, 700, 164), (c, 700, 164)], uv)
    s.block(x0 + 2.5, x1 - 2.5, 699, 702, 1, 58, "in_steel")
    for x in (x0 + 230, x0 + 480):
        s.block(x, x + 16, 696, 703, 20, 164, "in_alu2")
    for a, b in ((92, 268), (342, 520)):  # the plugs of the two supplies, seen from behind
        s.block(a, b, 694, 706, 24, 50, "in_black")
        for i in range(9):
            q = a + 10 + i * (b - a - 20) / 8
            s.block(q - 6, q + 6, 706, 706.4, 28, 46, "in_gold" if i % 3 else "in_black2")


def small(s):
    """Loose parts on the open board: copper coloured coils, chips, rows of capacitors between the modules."""
    f = FLOOR
    spots = [(266, 292, 80), (256, 288, 100), (249, 287, 100), (226, 284, 10), (205, 285, 10), (184, 282, 60), (177, 284, 50), (168, 290, 40),
             (226, 296, 10), (203, 296, 170), (227, 307, 10), (202, 306, 170)]  # fmt: skip
    for x, y, a in spots:
        with s.inset(x, y, f, type(s.m).Rotation(a * 3.14159 / 180, 4, "Z")):
            s.box(10, 3.4, 3.4, "in_copper", 0, 0, 0.3, None, 0.5)
    with s.inset(lay.CPC_X, 262, f):
        s.chip(228, 16, 12, 12)
        s.chip(228, 40, 12, 12)
        s.chip(246, 60, 16, 10)
        s.chip(404, 84, 14, 14)
        s.chip(396, 40, 10, 16)
        s.chip(97, 60, 14, 18)
        s.smd(5, 60, 116, 6, 214, 28)
        s.smd(6, 60, 120, 80, 270, 98)
        s.smd(7, 40, 388, 6, 430, 96)
        for k, x in enumerate((143, 237, 332, 426, 520)):
            s.smd(20 + k, 34, x - 6, 106, x + 6, 200)
        s.smd(31, 26, 18, 108, 50, 200)
        s.smd(32, 26, 610, 108, 640, 200)


# --- modules, heat sinks, water -----------------------------------------------------------------------------------------------------
def socket(s, x):
    f = FLOOR
    s.block(x - 40, x + 40, CP_Y - 44, CP_Y + 50, f, f + 3, "in_black2")
    s.block(x - 36, x + 36, CP_Y - 36, CP_Y + 36, f + 3, f + 6, "in_black")
    for q in (-1, 1):
        for y in (-41, 46):
            s.screw_top(x + q * 31, CP_Y + y, f + 3, 3)


def module(s, x, capped=True, chip=True):
    """Processor module in its socket: olive laminate, chip, thermal cap."""
    f = FLOOR + 6
    s.box(68, 68, 3, "in_olive", x, CP_Y, f, "scm")
    if chip:
        s.box(27.4, 29.6, 0.7, "in_black", x, CP_Y, f + 3)
        s.box(25.3, 27.5, 1.4, "in_die", x, CP_Y, f + 3.4)
    if capped:
        cap(s, x)


def cap(s, x):
    s.box(66, 66, 6.4, "in_cap", x, CP_Y, FLOOR + 9.6, "cap", 0.4)
    s.box(40, 42, 0.4, "in_copper", x, CP_Y, FLOOR + 9.2)


def cold_plate(s, x):
    """Copper block of one processor module in its steel frame, pressed down by a black clamp with one bolt; two stubs for the hoses."""
    b, y = FLOOR + 16, CP_Y
    s.box(76, 46, 8, "in_copper", x, y + 3, b, None, 0.8)
    for q in (-1, 1):
        s.box(21, 40, 7, "in_copper", x + q * 27, y + 3, b + 8, None, 1.5)
        s.box(18, 20, 10, "in_steel", x + q * 27, y - 31, b, None, 1)
        s.box(18, 16, 10, "in_steel", x + q * 27, y + 38, b, None, 1)
        s.block(x + q * 27 - 4, x + q * 27 + 4, y - 44, y - 41, b, b + 5, "in_steel")
        with s.inset(x + q * 26, y, b + 15):
            s.tube([(8.4, 0), (8.4, 4), (6.6, 5), (6.6, 14)], "in_copper", "z", 12)
    s.box(34, 88, 9, "in_steel", x, y + 3, b + 6, None, 2.5)
    s.block(x - 17, x - 15, y - 38, y + 44, b + 14, b + 20, "in_steel")
    s.block(x + 15, x + 17, y - 38, y + 44, b + 14, b + 20, "in_steel")
    pts = [(-3, -40), (3, -40), (13, -10), (13, 14), (3, 43), (-3, 43), (-13, 14), (-13, -10)]
    s.prism([(x + u, y + v) for u, v in pts], b + 15, b + 26, "in_black", None, 1.6)
    s.screw_top(x, y + 1.5, b + 26, 4)


def water(s, z):
    """Water line in one piece: manifold, twelve hoses, five cold plates, the two bent pipes and the hoses that feed them."""
    frame(s, z)
    y0, y1, z0, z1 = MANIFOLD
    m = (z0 + z1) / 2
    s.box(631, y1 - y0, z1 - z0, "in_alu", 374, (y0 + y1) / 2, z0, None, 1.2, True)
    for i, x in enumerate(CP):
        if i != OUT_CPU:
            cold_plate(s, x)
        for k, q in ((0, -26), (1, 26)):
            a, e = x + q, HOSES[2 * i + k]
            top = FLOOR + 16 + 27
            s.hose([(a, CP_Y, top - 6), (a, CP_Y + 1, top + 8), (a + (e - a) * 0.15, CP_Y + 14, top + 38), (a + (e - a) * 0.55, CP_Y + 44, m + 1), (e, CP_Y + 78, m + 1), (e, y0 + 2, m)],
                   6.6, clamps=(0.12, 0.9), per=4, n=9)  # fmt: skip
    s.hose([(606, y1 - 2, m), (606, y1 + 30, m), (606, 659, m)], 6.5, "in_alu", per=2, n=12)
    s.hose([(339, y1 - 2, m), (341, 550, m), (350, 563, m), (374, 567, m), (448, 557, m), (522, 542, m), (541, 545, m), (550, 560, m), (550, 600, m), (550, 659, m)], 6.5, "in_alu", per=4, n=12)  # fmt: skip
    s.prism([(446, 536), (500, 536), (497, 556), (446, 561)], m - 9, m - 7, "in_alu2")
    for x in (550, 606):
        s.rod(x, 0, m, 9.5, 655, 662, "in_bright", n=14)
        s.rod(x, 0, m, 8.4, 662, 667, "in_alu2", n=14)
        s.rod(x, 0, m, 9.5, 667, 674, "in_bright", n=14)
        s.rod(x, 0, m, 11, 672, 699, "in_hose", n=14)


def cpu(s, z):
    """The module that comes out whole, its cold plate still clamped to it."""
    frame(s, z)
    x = CP[OUT_CPU]
    module(s, x, True, False)
    cold_plate(s, x)


def cpu_cap(s, z):
    cap(frame(s, z), CP[OUT_CAP])


def sc_sink(s, z):
    """Air-cooled heat sink of the storage controller: copper foot, eighteen plates on six heat pipes, a hole for the driver."""
    frame(s, z)
    (x, y), b = SC, FLOOR + 16.4
    s.box(104, 66, 7, "in_copper", x, y, b, None, 0.6, True)
    for q in (-1, 1):
        for v in (-27, 27):
            s.box(16, 18, 8, "in_copper", x + q * 44, y + v, b - 1, None, 1)
            s.screw_top(x + q * 45, y + v, b + 7, 4)
        s.block(x + q * 47 - 1, x + q * 47 + 1, y - 12, y + 12, b + 7, b + 20, "in_bright")
        for v in (-6, 6):
            s.box(5, 5, 6, "in_black", x + q * 50, y + v, b + 8)
    pts = [(-45, -37), (45, -37), (45, 37), (-45, 37)]
    for i in range(17):
        s.prism([(x + u, y + v) for u, v in pts], b + 9 + i * 4.1, b + 10.7 + i * 4.1, "in_alu")
    top = b + 10.7 + 16 * 4.1
    for u in (-30, 0, 30):
        for v in (-24, 24):
            s.rod(x + u, y + v, 0, 3.4, b + 7, top + 2.4, "in_copper", "z", 10)
    s.rod(x, y, 0, 6.4, top, top + 0.1, "in_black", "z", 16)


def memory(s, x):
    a, b = DIMM_Y
    z0 = FLOOR + 5
    z1, t = z0 + DIMM_H, 3.3
    s.quad([(x - t, b, z0), (x - t, a, z0), (x - t, a, z1), (x - t, b, z1)], "dimm")
    s.quad([(x + t, a, z0), (x + t, b, z0), (x + t, b, z1), (x + t, a, z1)], "dimm")
    s.quad([(x + t, a, z1), (x + t, b, z1), (x - t, b, z1), (x - t, a, z1)], "dimm_top")
    for y, w in ((a, 1), (b, -1)):
        s.quad(
            [(x - w * t, y, z0 + 9), (x + w * t, y, z0 + 9), (x + w * t, y, z1), (x - w * t, y, z1)], s.spot("in_black")
        )
        for z in (z1 - 24, z1 - 12):
            s.box(8, 5, 4, "in_black2", x, y + w * 4, z)


def pol(s, x, full):
    """Regulator card on edge: green board, chokes and transistors (their places are an ESTIMATE), label, blue latches."""
    z0 = FLOOR + 3
    with s.inset(x - 1, DIMM_Y[0], z0, STAND):
        s.pcb("pol", 200, 104)
        if full:
            for i in range(8):
                u = 20 + i * 21
                s.coil(u, 74, 14, 6)
                s.chip(u - 4.5, 55, 6, 7, 1.4)
                s.chip(u + 4.5, 55, 6, 7, 1.4)
                s.can(u, 36, 3.6, 6, "in_core")
                s.smd(60 + i, 6, u - 8, 42, u + 8, 48)
            s.chip(100, 90, 12, 12)
            s.chip(44, 92, 8, 8)
            s.chip(156, 92, 8, 8)
            s.sockets(24, 176, 9, 16, 5, "in_black", 26, 2, "in_gold")
            s.smd(77, 50, 12, 84, 190, 100, ((90, 80, 110, 104), (36, 84, 52, 104), (148, 84, 164, 104)))
    top = z0 + 104
    s.block(x - 4, x + 4, 482, 676, top - 4, top + 1, "in_alu2")
    s.box(13, 46, 10, "in_white", x, 578, top - 3, "pol_label" if full else None)
    if not full:
        s.quad(
            [(x + 5, 555, top + 7.1), (x + 5, 601, top + 7.1), (x - 5, 601, top + 7.1), (x - 5, 555, top + 7.1)],
            "pol_label",
        )
    for y, w in ((481, 1), (676, -1)):
        long = 33 if w > 0 else 68
        s.box(15, long, 13, "in_blue", x, y + w * long / 2, top - 6, None, 2)
        s.box(9, 12, 7, "in_blue2", x, y + w * (long + 6), top - 4, None, 1)
        s.box(12, 5, 40, "in_blue", x, y + w * 3, top - 42, None, 1)


def board_card(s, kind, full=True):
    """Fanout or service card in the frame of its board: u from the front, v up. The arrangement of its parts is an ESTIMATE."""
    s.pcb(kind, 190, 130)
    s.block(180, 194, 8, 112, 0, 13, "in_black")
    if not full:
        s.fins(66, 116, 42, 92, 2, 17, 9, "u")
        s.block(8, 180, 126, 130, 0, 7, "in_alu2")
        return
    s.sockets(194, 196, 12, 108, 11, "in_black2", 1, 16, "in_gold")
    s.block(4, 190, 127, 130, -2, 9, "in_alu2")
    s.block(4, 190, 0, 3, -2, 9, "in_alu2")
    if kind == "fanout":
        s.chip(91, 67, 46, 46, 3)
        s.fins(66, 116, 42, 92, 3.4, 17, 13, "u")
        s.block(2, 40, 62, 100, 0, 15, "in_bright")
        for v in (68, 81, 94):
            s.block(6, 36, v - 1, v + 1, 15, 15.4, "in_tin")
        for i in range(4):
            s.coil(140 + (i % 2) * 18, 30 + (i // 2) * 18, 13, 6)
        for i in range(4):
            s.chip(136 + i * 10, 64, 7, 8, 1.4)
        s.chip(146, 100, 18, 18, 2)
        s.chip(40, 30, 14, 14)
        s.chip(24, 114, 10, 14)
        s.can(124, 24, 4, 8)
        s.can(124, 36, 4, 8)
        shun = (
            (62, 38, 120, 96),
            (0, 60, 44, 102),
            (130, 20, 168, 72),
            (134, 88, 158, 112),
            (30, 20, 50, 40),
            (116, 18, 130, 42),
        )
        s.smd(81, 150, 8, 8, 172, 122, shun)
    else:
        s.chip(76, 68, 32, 32, 3)
        s.fins(63, 89, 55, 81, 3.4, 9, 8, "u", "in_black2")
        for v in (56, 72):  # two network sockets
            s.block(1, 22, v, v + 14, 0, 14, "in_bright")
        for i in range(4):
            s.chip(112 + (i % 2) * 18, 56 + (i // 2) * 26, 12, 20, 1.4)
        s.chip(44, 28, 20, 14)
        s.chip(80, 24, 14, 14)
        s.chip(120, 24, 10, 10)
        s.box(24, 12, 9, "in_white", 156, 26, 0, None, 0.4)
        s.can(150, 108, 5, 9)
        s.can(164, 108, 5, 9)
        with s.inset(36, 104, 0):
            s.tube([(10, 0), (10, 4), (9, 5)], "in_bright", "z", 18)
        s.coil(120, 104, 12, 6)
        shun = ((54, 46, 98, 90), (0, 52, 26, 90), (100, 42, 142, 96), (28, 16, 60, 40), (70, 14, 92, 34), (112, 16, 128, 32), (140, 16, 172, 36), (142, 98, 172, 118), (22, 90, 50, 118), (110, 94, 130, 114))  # fmt: skip
        s.smd(82, 150, 8, 8, 172, 122, shun)


def loose_card(s, z, kind):
    frame(s, z)
    x = CARDS[FSP_OUT if kind == "fsp" else FAN_OUT + 2]
    with s.inset(x + 5, 3, 37, STAND):
        board_card(s, kind)
    s.block(x + 0.4, x + (36 if kind == "fsp" else 28), 0.2, 1.4, 38, 169, "in_steel")
