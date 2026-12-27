"""The I/O drawer that comes out and two of its cards, after IBM's photographs of the opened FICON Express16S+ of the z14 and of the
Crypto Express of the next generation. A card's frame: u from its front plate, v up from the lower edge of the plate (160 mm high)."""

from machines import ibmz14_layout as lay
from machines.ibmz14_inkit import STAND, D

FICON, CRYPTO = 6, 8  # slots of the two cards that come out
BACK = D + 26
LONG = 398


def front(own):
    """The drawer's front as on the closed machine, without the two cards; those stand on sheets of their own."""
    o, (w, h) = lay.PCIE_X, lay.PCIE
    s, z = own("io_drawer").face("z"), lay.PCIE_Z[0]
    cuts = sorted(lay.CARDS[i] - o for i in (FICON, CRYPTO))

    def face(x0, x1, z0, z1):
        s.front(o + x0, o + x1, z + z0, z + z1, BACK, s.bit("pcie", (w, h), (x0, z0, x1, z1)))

    def out(t, a, b, c, d, e, foot=0.0):
        t.proud(o + a, o + c, z + b, z + d, BACK - e, BACK - foot, t.bit("pcie", (w, h), (a, b, c, d)))

    at = 0
    for q in cuts:
        face(at, q, 0, h)
        face(q, q + 22, 0, 18)
        face(q, q + 22, 208, h)
        at = q + 22
    face(at, w, 0, h)
    for a, b, c, d, e in (
        (3, h - 56, 302, h - 2, 30),
        (312, h - 56, w - 3, h - 2, 30),
        (12, h - 82, w - 8, h - 60, 36),
    ):
        out(s, a, b, c, d, e)
    for i, c in enumerate(lay.CARDS):
        a, mine = c - o, i in (FICON, CRYPTO)
        t = own("io_card" if i == FICON else "crypto_card").face("z") if mine else s
        if i in lay.FILLED:
            out(t, a, 34, a + 22, 194, 22 + 4 * mine, 2 * mine)
        out(t, a + 1, 20, a + 21, 31, 31 + 2 * mine, 20 * mine)
        out(t, a + 1, 196, a + 21, 207, 31 + 2 * mine, 20 * mine)
    for q in lay.SWITCHES:
        out(s, q - o, 20, q - o + 53, 205, 20)
        out(s, q - o + 8, 22, q - o + 45, 76, 27)
    out(s, lay.FSP - o, 20, lay.FSP - o + 28, 205, 20)
    for a, b, c, d in ((0, 4, 0, h), (w - 4, w, 0, h), (0, w, 0, 14), (0, w, h - 3, h)):
        s.block(o + a, o + b, D, D + 70, z + c, z + d, "zx_steel2")


def slots(s):
    """The two empty places: steel guides and the socket at their far end."""
    s.face("z")
    z = lay.PCIE_Z[0]
    for i in (FICON, CRYPTO):
        x = lay.CARDS[i]
        s.block(x - 1.5, x - 0.5, BACK + 2, BACK + 420, z + 16, z + 212, "in_alu2")
        s.block(x + 22.5, x + 23.5, BACK + 2, BACK + 420, z + 16, z + 212, "in_alu2")
        for v in (20, 200):
            s.block(x + 1, x + 21, BACK + 2, BACK + 420, z + v, z + v + 3, "in_steel")
        s.block(x - 1, x + 23, BACK + 420, BACK + 422, z + 16, z + 212, "in_black2")
        s.block(x + 5, x + 17, BACK + 408, BACK + 420, z + 80, z + 154, "in_black")


def rails(s):
    """Steel frame of a card: front plate, a grooved rail above and below with four screws each."""
    s.block(-4, 3, 0, 160, -2.4, 17, "in_steel")
    for v0, v1 in ((0, 14), (146, 160)):
        s.block(3, LONG, v0, v1, -2.2, 14, "in_steel")
        s.block(12, LONG - 8, v0 + 4, v1 - 4, 14, 14.6, "in_alu2")
        s.block(14, LONG - 10, v0 + 5.4, v1 - 5.4, 14.6, 14.7, "in_steel")
        for u in (22, 142, 262, LONG - 14):
            s.box(16, 9, 1, "in_steel", u, (v0 + v1) / 2, 14.4)
            s.ring(u, (v0 + v1) / 2, 3.4, 15)
    for v in (7, 153):
        s.ring(-0.5, v, 4, 16.6)
    s.block(3, LONG, 0, 160, -2.4, -1.8, "in_alu2")  # the back sheet


def plug(s, v0, v1):
    """Backplane connector at the rear end."""
    s.block(LONG - 14, LONG + 4, v0, v1, 0, 11, "in_black2")
    n = 18
    for i in range(n):
        v = v0 + 2 + i * (v1 - v0 - 4) / n
        s.block(LONG - 11, LONG + 1, v, v + 1.6, 11, 11.8, "in_core")
    s.block(LONG + 4, LONG + 14, v0 - 4, v1 + 4, 1, 9, "in_black")


def aim(s, slot):
    s.face("z")
    return s.inset(lay.CARDS[slot] + 2.6, BACK - 18, lay.PCIE_Z[0] + 34, STAND)


def ficon(s):
    with aim(s, FICON):
        rails(s)
        with s.inset(0, 9, 0):
            s.pcb("ficon", 398, 142)
        for v in (45, 98):  # cages of the two optical transceivers, and what hangs under them
            s.box(46, 15, 11, "in_tin", 26, v + 7, 0.4, "sfp")
            s.block(6, 18, v - 11, v - 3, 0, 5, "in_black")
        s.box(38, 38, 2.4, "in_black", 92, 74, 0.3)  # controller with its black frame, pin-fin sink and wire clip
        s.pins(77, 107, 59, 89, 2.7, 9, 9, 9, "in_alu")
        s.wire(
            [(64, 66, 3), (72, 67, 12), (88, 74, 12.4), (96, 74, 12.4), (112, 81, 12), (120, 82, 3)],
            0.8,
            "in_bright",
            6,
        )
        s.box(6, 13, 7, "in_black", 64, 62, 0)
        s.box(6, 6, 7, "in_black", 120, 84, 0)
        s.block(203, 425 - 25, 14, 147, 0.4, 6, "in_alu2")  # the large heat spreader: a plate with upright ribs
        s.block(202, 392, 13, 148, 6, 10, "in_alu")
        for i in range(29):
            u = 212 + i * 5.9
            s.box(3.4, 131 if u < 372 else 96, 4, "in_alu", u, 80.5, 10, None, 0.5)
        for u, v in ((207, 20), (207, 141), (386, 20), (386, 141)):
            s.ring(u, v, 3.6, 10)
        s.rod(290, 80, 0, 9, 14, 14.4, "in_alu2", "z", 18)
        s.rod(290, 80, 0, 3, 14.4, 15.4, "in_bright", "z", 10)
        s.chip(84, 116, 12, 12)
        s.chip(66, 104, 7, 7)
        s.chip(130, 118, 10, 7)
        s.chip(120, 130, 16, 6)
        s.chip(160, 104, 7, 5)
        s.chip(150, 90, 8, 8)
        s.chip(140, 100, 12, 6)
        s.chip(98, 34, 7, 8)
        s.chip(104, 24, 8, 6)
        s.box(9, 9, 5, "in_core", 92, 44, 0.2, None, 0.6)
        shun = ((0, 28, 52, 118), (56, 48, 126, 104), (72, 104, 98, 126), (110, 112, 140, 136), (134, 84, 168, 110), (90, 16, 112, 48), (108, 8, 142, 18), (14, 10, 38, 34), (14, 122, 38, 146))  # fmt: skip
        s.smd(91, 150, 42, 16, 194, 144, shun)
        plug(s, 48, 118)


def crypto(s):
    with aim(s, CRYPTO):
        rails(s)
        s.pcb("crypto", 392, 160)
        s.block(10, 352, 66, 144, 0.2, 3, "in_black2")
        for u, v in ((158, 130), (158, 66), (335, 66)):  # tin brackets of the adapter
            s.box(30, 13, 1.4, "in_tin", u, v + 2, 3)
            for q in (-8, 0, 8):
                s.rod(u + q, v + 2, 0, 1.4, 4.4, 4.5, "in_black", "z", 6)
        s.pins(33, 171, 64, 131, 3, 12, 24, 12, "in_black")
        s.block(28, 33, 62, 133, 1, 5, "in_pcb")
        s.block(3, 34, 134, 146, 3, 13, "in_foam")
        with s.inset(17, 100, 3):  # white pouch cell
            s.prism(
                [(-13, -21), (-7, -28), (7, -28), (13, -21), (13, 21), (7, 28), (-7, 28), (-13, 21)],
                0,
                8,
                "in_white",
                None,
                1.4,
            )
            s.quad([(-11, -22, 8.1), (11, -22, 8.1), (11, 22, 8.1), (-11, 22, 8.1)], "cell")
        s.prism([(172, 64), (304, 64), (354, 132), (354, 145), (245, 141), (172, 131)], 3, 14, "in_foam")
        for u in (74, 257):  # two card edge sockets
            s.block(u - 30, u + 30, 58, 70, 0, 12, "in_black")
            for i in range(20):
                if i != 6:
                    s.block(u - 24 + i * 2.4, u - 22.8 + i * 2.4, 52, 58, 0.2, 1.4, "in_tin")
        s.pins(330, 369, 34, 56, 0.4, 9, 12, 6, "in_white")
        s.chip(283, 23, 18, 18, 1.4)
        s.box(15, 15, 1.6, "in_bright", 283, 23, 1.9, None, 0.5)
        s.box(10, 10, 5, "in_core", 306, 46, 0.2, None, 0.6)
        s.box(8, 8, 4, "in_core", 262, 40, 0.2, None, 0.6)
        for u, v in ((146, 26), (253, 24), (326, 24), (340, 22), (354, 24), (320, 38)):
            s.chip(u, v, 7, 7, 1.4)
        s.sockets(378, 390, 118, 128, 3, "in_black2", 2, 3, "in_gold")
        shun = (
            (70, 8, 126, 20),
            (268, 10, 298, 38),
            (326, 30, 374, 60),
            (214, 20, 244, 40),
            (172, 40, 190, 60),
            (16, 8, 36, 28),
            (296, 38, 316, 54),
        )
        s.smd(92, 190, 40, 16, 376, 50, shun)
        s.smd(93, 30, 360, 66, 376, 126)
        plug(s, 47, 112)
