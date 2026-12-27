"""The system board of the p5 550Q on its steel carrier, and the helpers that its other boards share. Places come from p5550q_layout.py;
sources and estimates: p5550q.sources.md, "Inside"."""

import math

from machines import es40_boards as eb
from machines import ibm5160_boards as ibm
from machines import p5550q_layout as lay
from machines.p5550q_rear import HMC, NET, SERIAL, SPCN, USB

SIDE = ((0, -1, 0), (0, 0, 1), (-1, 0, 0))  # system board: a to the front, h up, parts to the left


def frame(arts, origin, axes):
    """Kit whose own a, h and height point along `axes` (rows) from `origin`."""
    cols = tuple(zip(*axes, strict=True))
    return eb.kit(arts, origin, cols)


def world(arts):
    return eb.kit(arts)


def slab(k, x0, x1, y0, y1, z0, z1, col, taper=0.0):
    k.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, taper=taper, floor=True)


def heat(k, a0, a1, h0, h1, z0, z1, n, col="alu", foot=None, foot_h=3.0):
    """Extruded heat sink: a foot and upright fins along a."""
    k.at((a0 + a1) / 2, (h0 + h1) / 2, z0).box(a1 - a0, h1 - h0, foot_h, foot or col)
    for i in range(n):
        h = h0 + 0.6 + (h1 - h0 - 1.2) * i / (n - 1)
        k.at((a0 + a1) / 2, h, z0 + foot_h).box(a1 - a0, 0.8, z1 - z0 - foot_h, col)


def small(k, b):
    """The kit's small parts, and the power coils it does not know."""
    keep = b.parts
    b.parts = [q for q in keep if q[0] != "coil"]
    eb.small(k, b)
    b.parts = keep
    for kind, a, c, w, d, up, *_ in keep:
        if kind == "coil":
            k.at(a, c).box(w, d, up, "bead", taper=0.5)
            for s in (-1, 1):
                k.at(a + s * w / 2, c).box(1.2, d * 0.6, 1.0, "tin")


def round_label(k, name, r, z, n=16):
    """Printed round face looking up."""
    u0, v0, u1, v1 = k.rects[name][0]
    ring = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    at = k._add([(r * c, r * s, z) for c, s in ring])
    k.poly(list(range(at, at + n)), [(u0 + (u1 - u0) * (1 + c) / 2, v0 + (v1 - v0) * (1 + s) / 2) for c, s in ring])


def can(k, a, h, z=0.0, r=8.6, up=21.0, base=True, top=None):
    """Surface-mounted capacitor: silver can with a black mark, on its square black foot."""
    if base:
        k.at(a, h, z).box(r * 2 + 1.6, r * 2 + 1.6, 2.6, "socket", taper=0.3)
        for s in (-1, 1):
            k.at(a + s * r * 0.8, h - r * 0.8, z + 2.6).box(r * 0.55, r * 0.55, 2.4, "socket", taper=0.3)
    z0 = z + (2.4 if base else 0.3)
    k.at(a, h, z0).tube([(r * 0.97, 0), (r, 0.7), (r, 3.0), (r * 0.93, 3.9), (r, 4.8), (r, up - 1.2), (r * 0.9, up)], "canside", "z", 18)  # fmt: skip
    round_label(k, top or ("cantop" if base else "canviolet"), r * 0.93, up + 0.04)


def violet(k, a, h, z=0.0, r=5.0, up=20.0):
    """Radial capacitor in a violet sleeve."""
    k.at(a, h, z).tube([(r * 0.9, 0.2), (r, 0.9), (r * 0.94, 1.8), (r, 2.6), (r, up - 0.9), (r * 0.86, up)], "violet", "z", 14, "sleeve")  # fmt: skip
    round_label(k, "violettop", r * 0.9, up + 0.04)


def over(k, b, pts, z):
    """A piece of insulating sheet: it shows what is printed on the board under it."""
    u0, v0, u1, v1 = k.rects[b.name][0]
    k.at()
    n = k._add([(x, y, z) for x, y in pts])
    k.poly(list(range(n, n + len(pts))), [(u0 + (u1 - u0) * x / b.w, v0 + (v1 - v0) * y / b.h) for x, y in pts])
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, 0.1), (x1, y1, 0.1), (x1, y1, z), (x, y, z)])
        k.poly([n, n + 1, n + 2, n + 3], "milkedge")


def handle(k, a, h, w=112.0, up=56.0):
    """The folded end of an insulating sheet, with its oblong grip, standing at a long edge of the board."""
    out = [(-w / 2, 0), (w / 2, 0), (w / 2, up * 0.55), (w / 2 - 14, up), (-w / 2 + 14, up), (-w / 2, up * 0.55)]
    grip = [(-w * 0.24, up * 0.52), (w * 0.24, up * 0.52), (w * 0.27, up * 0.63), (w * 0.24, up * 0.74), (-w * 0.24, up * 0.74), (-w * 0.27, up * 0.63)]  # fmt: skip
    k.at()
    rows = {}
    for q, name in ((0.35, "f"), (-0.35, "b")):
        rows["o" + name] = k._add([(a + x, h + q, z) for x, z in out])
        rows["g" + name] = k._add([(a + x, h + q, z) for x, z in grip])
    for i in range(6):
        j = (i + 1) % 6
        of, gf, ob, gb = rows["of"], rows["gf"], rows["ob"], rows["gb"]
        k.poly([of + j, of + i, gf + i, gf + j], "milk")
        k.poly([ob + i, ob + j, gb + j, gb + i], "milk")
        k.poly([ob + j, ob + i, of + i, of + j], "milkedge")
        k.poly([gb + i, gb + j, gf + j, gf + i], "milkedge")


def pci(k, a, h):
    """PCI-X slot; the card's board lies level with its middle."""
    ln = lay.SLOT[1]
    for s in (-1, 1):  # two walls, so that the contacts of a card stand between them
        k.at(a, h + s * 2.75).box(ln, 3.1, 12.0, "pci", taper=0.25)
        for i in range(22):
            k.at(a - ln / 2 + 5 + 5.5 * i, h + s * 1.35, 5.0).box(1.4, 0.5, 6.4, "gold")
    k.at(a, h).box(ln, 2.6, 3.0, "void")
    for x in (-ln / 2 + 1.4, -ln / 2 + 31, ln / 2 - 14.6, ln / 2 - 1.4):
        k.at(a + x, h).box(2.6, 3.0, 11.4, "pci")


def regulator_socket(k, a, h, up=60.0):
    """Edge socket of a 1.2 V card with the tall black guide at each of its ends."""
    k.at(a, h).box(134, 10, 11.0, "socket", taper=0.4)
    k.label("sock", 130, 6.4, z=11.05)
    for s in (-1, 1):
        k.at(a + s * 72, h).box(13, 13, 14.0, "black", taper=0.5)
        k.at(a + s * 72, h, 14.0).box(9, 8.4, up - 24, "black", taper=1.6)
        k.at(a + s * 72, h, up - 10).box(5.6, 5.2, 10.0, "black", taper=0.8)
        k.at(a + s * 70.5, h, 14.0).box(9.4, 1.4, up - 26, "socket", taper=0.2)


def card_socket(k, a, h):
    """Long socket of a processor card: a black trough with rows of contacts."""
    k.at(a, h).box(149, 22, 3.4, "socket")
    k.label("pinfield", 145, 18.4, z=3.44)
    for s in (-1, 1):
        k.at(a, h + s * 10.4).box(149, 1.6, 9.4, "black", taper=0.2)
        k.at(a + s * 73.8, h).box(1.6, 21, 9.4, "black", taper=0.2)
        for i in range(29):
            k.at(a - 70 + 5 * i, h + s * 11.5).box(2.4, 0.8, 8.0, "socket")
    for j in range(5):  # contact blades, every other one of the 60 rows
        for i in range(30):
            k.at(a - 70 + 4.8 * i, h - 7.4 + 3.7 * j, 3.4).box(1.5, 0.7, 4.2, "contact", taper=0.15)


def supply_socket(k, a, h):
    """Socket of a power supply: blades for the current, a block of small contacts and a guide at each end."""
    k.at(a, h).box(82, 14, 25.0, "black", taper=0.4)
    for i in range(5):
        for x in (-34 + 7 * i, 6 + 7 * i):
            k.at(a + x, h, 25.0).box(4.6, 10.4, 1.4, "socket", taper=0.3)
            k.at(a + x, h, 26.42).box(1.2, 7.6, 0.05, "gold")
    k.at(a, h - 9.6).box(46, 5.4, 15.0, "black", taper=0.4)
    for i in range(14):
        k.at(a - 19.5 + 3 * i, h - 9.6, 15.0).box(1.2, 2.6, 0.5, "gold")
    for s in (-1, 1):
        k.at(a + s * 45.6, h).box(9, 12, 27.0, "black", taper=1.2)


def mezzanine(k, a, h0, h1):
    """Ivory press-fit socket of a disk backplane, five rows of holes."""
    k.at(a, (h0 + h1) / 2).box(17, h1 - h0, 10.0, "ivory", taper=0.2)
    k.quad([(8.2, -(h1 - h0) / 2 + 0.4, 10.04), (8.2, (h1 - h0) / 2 - 0.4, 10.04), (-8.2, (h1 - h0) / 2 - 0.4, 10.04), (-8.2, -(h1 - h0) / 2 + 0.4, 10.04)], "pinholes")  # fmt: skip
    n = round((h1 - h0) / 12)
    for i in range(1, n):
        k.at(a + 8.5, h0 + (h1 - h0) * i / n).box(0.5, 0.8, 10.0, "p_dark")


def edge_plug(k, h0, h1):
    """Ivory plug in its metal shell, looking out over the front edge."""
    m, w = (h0 + h1) / 2, h1 - h0
    k.at(500, m).box(13, w, 9.0, "ivory", taper=0.5)
    for i in range(int(w / 5)):
        k.at(497.5, h0 + 3 + 5 * i, 9.0).box(5.4, 3.2, 0.7, "ivory", taper=0.2)
    k.at(504.4, m, 9.0).box(2.4, w - 3, 0.8, "ivory", taper=0.2)
    k.at(509, m, 0.8).box(7.4, w - 4, 7.4, "tin", taper=0.2, floor=True)
    k.at(512.75, m, 2.4).box(0.1, w - 9, 4.0, "void")
    k.at(512.9, m, 3.9).box(0.2, w - 13, 1.0, "gold")
    for s in (-1, 1):
        k.at(507, m + s * (w / 2 + 2.4)).box(12, 5, 8.0, "steel", taper=0.3)
        k.at(512.5, m + s * (w / 2 + 2.4), 4.0).tube([(1.7, 0), (1.7, 3.0), (0.7, 5.0)], "tin", "x", 8)


def fan_socket(k, a, h):
    k.at(a, h).box(17, 20, 11.0, "black", taper=0.3)
    for i in range(4):
        for s in (-1, 1):
            k.at(a + s * 3.8, h - 7.2 + 4.8 * i, 11.0).box(4.6, 3.4, 0.06, "void")
    k.at(a + 9.4, h).box(1.8, 7, 13.0, "black")


def loose_parts(k):
    """What stands about on the board between the sockets."""
    for a, h in lay.CANS:
        can(k, a, h)
    for a, h in lay.VIOLET:
        violet(k, a, h)
    for (a0, a1), (h0, h1) in lay.LIDS:
        k.at((a0 + a1) / 2, (h0 + h1) / 2).box(a1 - a0, h1 - h0, 1.6, "pcbg")
        k.at((a0 + a1) / 2, (h0 + h1) / 2, 1.6).box(a1 - a0 - 1.4, h1 - h0 - 1.4, 1.8, "lid", taper=0.4)
    for (a0, a1), (h0, h1) in lay.DIES:
        k.at((a0 + a1) / 2, (h0 + h1) / 2).box(a1 - a0, h1 - h0, 2.0, "white", taper=0.2)
        k.at((a0 + a1) / 2, (h0 + h1) / 2, 2.0).box(9, 9, 1.0, "die", taper=0.3)
    (a0, a1), (h0, h1) = lay.SINK
    heat(k, a0, a1, h0, h1, 0.2, 15.0, 13, "alu")
    # regulator that stands on edge beside the first slot
    k.at(56, 152).box(1.6, 36, 23.0, "pcbg")
    for i in range(4):
        k.at(54.4, 139 + 8.6 * i, 5).box(1.6, 5.4, 6.0, "chip")
    k.at(60.6, 158, 3).box(7.4, 17, 15.0, "bead", taper=0.6, floor=True)
    k.at(64.5, 158, 6).box(0.3, 9, 9.0, "white")
    k.at(60, 142, 1).box(6, 7, 6.0, "white")
    # battery, and the holder of the card that carries the machine's own data
    k.at(445, 360).tube([(14.6, 0), (14.6, 5.4), (12.2, 5.6), (12.2, 4.2), (11.0, 4.3, "tin"), (11.0, 5.0, "tin"), (9.8, 5.6, "tin")], "socket", "z", 24)  # fmt: skip
    k.at(445, 373.5, 4.8).box(9, 7, 0.8, "tin", floor=True)
    k.at(468, 390).box(26, 11, 9.0, "black", taper=0.3)
    k.at(462, 390, 9).box(11, 1.8, 19.0, "black")
    k.at(470, 390, 21).box(12, 1.8, 7.0, "black", floor=True)
    # ivory box header between the two supplies
    for s in (-1, 1):
        k.at(290, 362.7 + s * 5.2).box(48, 1.6, 9.0, "ivory")
        k.at(290 + s * 23.2, 362.7).box(1.6, 9, 9.0, "ivory")
    k.at(290, 362.7).box(46, 9, 1.6, "ivory")
    for i in range(15):
        for s in (-1.27, 1.27):
            k.at(272.2 + 2.54 * i, 362.7 + s, 1.6).box(0.7, 0.7, 5.6, "gold")


def ports(k):
    """Housings of the sockets that show at the rear: metal cans of the network and USB jacks, black backs of the others."""
    for x, z, w, hh, deep, kind in [
        *((*p, 13, 31, 13, "sub") for p in SERIAL + SPCN),
        *((*p, 15, 14, 21, "jack") for p in HMC + NET),
        *((*p, 6, 15, 14, "jack") for p in USB),
    ]:
        out, h = lay.BOARD_X - x, z - lay.BOARD_Z
        lo = max(out - w / 2, 0.1)
        a0, a1 = 0.2, deep
        k.at((a0 + a1) / 2, h, lo).box(a1 - a0, hh, out + w / 2 - lo, "steel" if kind == "jack" else "black", taper=0.2, floor=True)  # fmt: skip
        if kind == "jack":
            k.at(a1 + 0.4, h, lo).box(0.8, hh - 3, (out + w / 2 - lo) * 0.55, "black")
        else:
            for i in range(5):
                k.at(a1 + 1.4, h - 11 + 5.5 * i, lo).box(2.8, 0.8, 3.0 + (out - lo), "gold", floor=True)


def carrier(k, b):
    """Steel sheet behind the board, its lower edge cut into hooks, its rear edge bent up as the plate of the ports."""
    lo, hi = -5.4, -4.3
    pts = [
        (1, -1.5),
        (507, -1.5),
        (507, 249),
        (480, 249),
        (480, 263),
        (507, 263),
        (507, 396),
        (459, 396),
        (459, 412),
        (1, 412),
    ]
    k.at()
    n0, n1 = k._add([(x, y, lo) for x, y in pts]), k._add([(x, y, hi) for x, y in pts])
    m = len(pts)
    k.poly([n1 + i for i in range(m)], "zinc")
    k.poly([n0 + i for i in reversed(range(m))], "zinc")
    for i in range(m):
        j = (i + 1) % m
        k.poly([n0 + i, n0 + j, n1 + j, n1 + i], "steel")
    for a, h in [*lay.SCREWS, *lay.PADS]:
        k.at(a, h, hi).tube([(3.0, 0), (3.0, -1.6 - hi)], "tin", "z", 8)
    for a in range(6):  # stamped hollows that keep the sheet stiff
        k.at(60 + 80 * a, 60 + 140 * (a % 3), lo - 0.5).box(46, 16, 0.6, "zinc", floor=True)


def system_board(m, arts):
    b = lay.boards()["p5sys"]
    k = frame(arts, (lay.BOARD_X, lay.BOARD_Y, lay.BOARD_Z), SIDE)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    for pts in lay.SHIELDS:
        over(k, b, pts, 1.3)
    handle(k, 300, 409.5)
    handle(k, 250, 1.0)
    for i, y in enumerate(lay.SLOT_ROWS):
        pci(k, b.mm(lay.SLOT[0], y)[0], lay.PCB[i] + 0.8 - lay.BOARD_Z)
    for y in lay.REGULATORS:
        regulator_socket(k, *b.mm(315, y))
    for y in lay.CARD_BOXES:
        card_socket(k, *b.mm(615, y))
    for y in lay.SUPPLY_PLUGS:
        supply_socket(k, *b.mm(592, y))
    for h0, h1 in lay.MEZZ:
        mezzanine(k, 470.5, h0, h1)
    for h0, h1 in lay.EDGE:
        edge_plug(k, h0, h1)
    for a, h in lay.FAN_SOCKETS:
        fan_socket(k, a, h)
    for a, h in lay.GX:
        k.at(a, h).box(50, 13, 2.4, "socket")
        k.label("pinfield", 44, 9, z=2.44)
        for s in (-1, 1):
            k.at(a, h + s * 6.2).box(50, 1.4, 11.0, "black")
            k.at(a + s * 26.4, h).box(5, 13.8, 9.0, "black")
            k.at(a + s * 26.4, h + 2, 9.0).tube([(1.8, 0), (1.8, 13), (0.6, 17)], "tin", "z", 8)
        for i in range(12):
            for s in (-3, 0, 3):
                k.at(a - 19.3 + 3.5 * i, h + s, 2.4).box(1.2, 0.7, 4.2, "contact")
    loose_parts(k)
    for a, h in lay.SCREWS:
        k.at(a, h, 1.3).tube([(4.0, 0), (4.0, 0.6), (3.0, 1.9), (1.2, 2.2)], "tin", "z", 12)
        k.at(a, h, 3.44).box(0.7, 4.2, 0.06, "black")
        k.at(a, h, 3.44).box(4.2, 0.7, 0.06, "black")
    ports(k)
    carrier(k, b)
    return [k.make("bits_board", m["inside"])]
