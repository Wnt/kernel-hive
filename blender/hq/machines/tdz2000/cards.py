"""The four cards of the museum's TDZ 2000: graphics, SCSI, network and sound. They are the kinds Rhapsody for Intel had drivers for, not a
factory set. Their sizes, chips and headers are estimates (sources.md, "Inside")."""

from machines.gateway import boards as gateway_boards
from machines.tdz2000 import layout as lay
from machines.tdz2000.rear import CARDS, SLOTS

DOWN = ((0, -1, 0), (-1, 0, 0), (0, 0, -1))  # PCI: a to the front, u away from the board, parts down
PLACE = {name: i for i, name in CARDS.items()}


def outline(n):
    c = lay.CARDS[n]
    (w, h), (a0, a1, _p, gaps) = c["size"], c["edge"]
    g0, g1 = gaps[0]
    return [
        (0, 9),
        (a0, 9),
        (a0, 0.3),
        (g0, 0.3),
        (g0, 8),
        (g1, 8),
        (g1, 0.3),
        (a1, 0.3),
        (a1, 9),
        (w, 9),
        (w, h),
        (0, h),
    ]


def card(m, arts, n):
    c = lay.CARDS[n]
    w, h = c["size"]
    isa = n == "sound"
    z = SLOTS[PLACE[n]] + (-lay.SHIFT if isa else lay.SHIFT)
    # the sound card has its parts on the upper side: the same frame turned over, so its picture is laid from the front end
    at = (lay.EDGE, lay.CARD_Y, z)
    k = gateway_boards.Kit({"gwin": arts["xt"]}, (at, DOWN))
    gateway_boards.sheet(k, n, outline(n), (0, 0, w, h), "pcbe")
    put = Side(k, isa)
    for a, u, x, y, t, legs in c["chips"]:
        high = 4.2 if t == "rom" else 3.2 if legs else 1.6
        put.box(a, u, x, y, high, "chip", f"k{t}{round(x)}{round(y)}")
    EXTRA[n](put)
    ob = k.make("bits_card", m["inside"])
    if isa:  # mirrored over its own plane; the faces are turned back
        for v in ob.data.vertices:
            v.co.z = 2 * z - v.co.z
        ob.data.flip_normals()
    return [ob]


class Side:
    """Puts parts on the printed side of a card."""

    def __init__(self, k, isa):
        self.k, self.isa = k, isa

    def box(self, a, u, x, y, high, col, top=None, z=0.1):
        self.k.at(a, u, 0).box(x, y, high, col, z=z, top=top, taper=0.2 if high < 5 else 0.0)

    def header(self, a, u, n, along=True, col="sblack", high=8.6):
        ln = n * 2.54 + 4.6
        for q in (-1, 1):
            self.box(a, u + q * 3.9, ln, 0.9, high, col) if along else self.box(a + q * 3.9, u, 0.9, ln, high, col)
            self.box(a + q * (ln / 2 - 0.4), u, 0.9, 7.0, high, col) if along else self.box(
                a, u + q * (ln / 2 - 0.4), 7.0, 0.9, high, col
            )
        for i in range(n):
            e = (i - (n - 1) / 2) * 2.54
            for q in (-1.27, 1.27):
                self.box(a + (e if along else q), u + (q if along else e), 0.62, 0.62, 6.6, "gilt")

    def can(self, a, u, dia=6.3, high=8.0, col="sblack"):
        self.k.at(a, u, 0).can(dia, high, col)


def shells(put, places):
    """Bodies of the sockets at the bracket: (u, width, depth, height)."""
    for u, wide, deep, high, col in places:
        put.box(deep / 2 - 1.0, u, deep, wide, high, col)


def off(x):
    """Distance from the card's contact edge of a socket that stands at x of the tower."""
    return lay.EDGE - x


def video(put):
    shells(put, [(off(46), 18, 14, 11, "sblack")])
    for a, u in ((108, 88), (108, 28), (140, 28)):
        put.can(a, u)
    put.header(60, 100, 13)
    put.box(98, 22, 12, 5, 4, "xtal")
    for u in (44, 96):  # sockets for a memory module
        put.box(142, u, 46, 5.0, 5.0, "ivory")


def scsi(put):
    shells(put, [(off(30), 38, 13, 10, "sblack")])
    put.header(157, 58, 25, along=False)
    put.box(66, 24, 12, 5, 4, "xtal")
    put.box(130, 84, 34, 5, 9, "sblack")
    for i in range(3):
        put.box(140, 24 + 9 * i, 22, 5.6, 4.6, "wyellow")


def net(put):
    shells(put, [(off(58), 16, 17, 13, "tin"), (off(28), 12, 13, 12, "sblack")])
    put.box(30, 40, 14, 28, 8.4, "sblack")
    put.box(108, 26, 12, 5, 4, "xtal")
    put.can(46, 60)
    put.can(120, 60)


def sound(put):
    shells(put, [(off(39), 28, 13, 11, "sblack"), *[(off(x), 9, 14, 10.5, "sblack") for x in (11, 0.5, -10, -20.5)]])
    put.header(176, 84, 20)
    put.header(120, 94, 13)
    for a, u in ((28, 92), (36, 98), (50, 98), (84, 92), (92, 98), (92, 84), (30, 28), (44, 28), (44, 38)):
        put.can(a, u, 6.3, 9.0)
    for a in (74, 82, 90):
        put.box(a, 24, 5, 7.6, 6.0, "sblack")
    put.box(196, 60, 6, 13, 9, "white")


EXTRA = {"video": video, "scsi": scsi, "net": net, "sound": sound}
