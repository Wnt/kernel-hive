"""Circuit boards inside the AlphaServer ES40: processor card, memory motherboard with DIMMs, system board and
PCI backplane, from the places in es40_layout.py. Sources: es40.sources.md, "Inside"."""

import math

from machines import es40_layout as lay
from machines import ibm5160_boards as ibm

CARD, FLAT = ibm.CARD, ibm.FLAT
PLUG_A = 690 - (446.5 - 186) * 0.476 - lay.PLANE_Y  # middle of the plug between system board and backplane
BODY = {"tssop": ("chip", "tssop"), "so8": ("chip", "so"), "so14": ("chip", "so"), "qfp": ("chip", "qfp"), "bga": ("bgabody", "bga"), "lid": ("lid", "lid"),
        "sram": ("ceramic", "sram"), "plcc": ("chip", None), "plug": ("black", None), "jumper": ("black", None)}  # fmt: skip


def kit(arts, origin=(0, 0, 0), axes=((1, 0, 0), (0, 1, 0), (0, 0, 1))):
    return ibm.Kit(arts, origin, axes)


def flat_box(k, w, d, h, col, x, y, z, top=None, turn=0):
    """Box whose printed top may lie a quarter turn round."""
    k.at(x, y, z, 90 if turn else 0)
    if turn:
        w, d = d, w
    k.box(w, d, h, col)
    if top:
        k.label(top, w, d, z=h + 0.02)


def small(k, b):
    """Everything in a board's table that has a body."""
    for kind, a, c, w, d, up, turn, _label in b.parts:
        if kind in ("cap", "red"):
            flat_box(k, w, d, up, "ceramic" if kind == "cap" else "redcap", a, c, 0, kind, turn)
        elif kind == "tant":
            k.at(a, c).box(w, d, up, "tant", taper=0.25)
            k.label("tant", w - 0.5, d - 0.5, z=up + 0.02)
        elif kind == "reg":  # five-lead regulator lying on its tab
            k.at(a, c).box(w, d, 1.4, "plate")
            k.at(a + 1, c, 1.4).box(10, 15, 3.4, "transistor")
            for i in range(5):
                k.at(a + 11, c + (i - 2) * 3.4, 0.4).box(9, 1.0, 1.2, "pin")
        elif kind == "sram":
            flat_box(k, w, d, 1.2, "pcbg", a, c, 0)
            flat_box(k, w - 0.8, d - 0.8, up - 1.2, "ceramic", a, c, 1.2, "sram", turn)
        else:
            col, top = BODY[kind]
            flat_box(k, w, d, up, col, a, c, 0.15, top, turn)
            if kind == "plcc":
                k.at(a, c).label("srom", 8.4, 8.4, z=up + 0.2)
            elif kind in ("plug", "jumper"):
                n = max(2, int(max(w, d) / 2.54))
                for i in range(min(n, 9)):
                    t = (i - (min(n, 9) - 1) / 2) * 2.54
                    k.at(a + (0 if turn else t), c + (t if turn else 0), up + 0.15).box(0.7, 0.7, 1.6, "gold")


def lever(k, a, h, s):
    """Ejector lever at an upper corner: dark plastic along the card's edge, a latch foot outside it. s: way inwards."""
    pts = [(-3, -21), (4, -24), (9, -15), (14, -6), (46, -2.5), (46, 4.6), (4, 4.6), (-2, 3), (-3, -5), (-1, -10)]
    pts = [(a + s * x, h + y) for x, y in pts]
    if s < 0:
        pts = pts[::-1]
    k.at()
    lo, hi = (k._add([(x, y, z) for x, y in pts]) for z in (-5.4, 4.2))
    n = len(pts)
    k.poly([hi + i for i in range(n)], "lever")
    k.poly([lo + i for i in reversed(range(n))], "lever")
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i], "lever")
    k.at(a + s * 4, h - 13, 4.2).tube([(1.7, 0), (1.7, 0.7), (1.0, 0.9)], "pin", "z", 8)


def fins(k, a0, a1, h0, h1, n, z0, z1, gaps=()):
    """Stack of fins across the card; `gaps` are (h0, h1, [(a0, a1), ...]) cut away for the studs."""
    t = 1.3
    for i in range(n):
        h = h0 + t / 2 + (h1 - h0 - t) * i / (n - 1)
        spans = [(a0, a1)]
        for g0, g1, cuts in gaps:
            if g0 < h < g1:
                edge = [a0, *[c for q in cuts for c in q], a1]
                spans = list(zip(edge[::2], edge[1::2], strict=True))
        for u0, u1 in spans:
            k.at((u0 + u1) / 2, h, z0).box(u1 - u0, t, z1 - z0, "alu")


def cpu_card(m, arts, n):
    """Processor card in slot n: DC-DC converter, black regulator, 21264 under the large heat sink."""
    b = lay.boards()["cpu"]
    k = kit(arts, (lay.slot_x(lay.CPU_SLOTS[n]), lay.CPU_Y, lay.SEAT), CARD)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    # converter: carrier, block, finned plate on two pairs of standoffs
    a0, a1, h0, h1 = lay.DC_SINK
    ac, hc = (a0 + a1) / 2, (h0 + h1) / 2
    k.at(ac, hc + 3, 2.6).box(64, 84, 1.6, "pcbg", floor=True)
    for x in (a0 + 8, a1 - 16):
        for y in (h0 + 6, h1 - 2):
            k.at(x, y).tube([(2.4, 0), (2.4, 12)], "tin", "z", 8)
    k.at(ac, hc, 4.2).box(58, 78, 8.6, "black")
    k.at(ac, hc, 12.8).box(60, 80, 3.4, "aludark", floor=True)
    fins(k, a0, a1, h0, h1, 18, 16.2, 42)
    # regulator bolted into a black finned channel, open towards the slot
    for x, w in ((76.4, 1.8), (100.4, 1.8)):
        k.at(x, 139, 3).box(w, 40, 39, "sinkblack", floor=True)
        for i in range(8):
            k.at(x + (-1.5 if x < 90 else 1.5), 139, 6 + i * 4.7).box(1.4, 40, 1.5, "sinkblack", floor=True)
    k.at(88.4, 158, 3).box(25.6, 1.8, 39, "sinkblack", floor=True)
    k.at(88.4, 154.5, 12).box(10, 4.4, 16, "transistor")
    k.at(88.4, 159, 22, rx=-90).tube(
        [(4.6, 0), (4.6, 0.7), (3.2, 0.8), (3.2, 3.2), (1.8, 3.3), (1.8, 5)], "pin", "z", 6
    )
    # processor, heat sink with its two studs
    a0, a1, h0, h1 = lay.CPU_SINK
    ac, hc = (a0 + a1) / 2, (h0 + h1) / 2
    k.at(158.2, 88).box(62, 62, 5, "pcbg")
    k.at(ac, hc, 5).box(a1 - a0 - 6, h1 - h0 - 3, 5.4, "aludark", floor=True)
    cuts = [(141.0, 159.0), (163.5, 187.0)]
    fins(k, a0, a1, h0, h1, 26, 10.4, 45, [(84.5, 105, cuts)])
    for a, h in lay.STUDS:
        k.at(a, h, 10.4).tube(
            [(8, 0), (8, 0.8), (6.6, 0.9), (6.6, 6.5), (3.4, 6.7, "gold"), (3.4, 17), (2.6, 17.8)], "tin", "z", 12
        )
    for a in (128, 209):
        k.at(a, 134.4, 44.4).box(7.4, 14, 2.2, "clear", taper=0.6)
    k.at(121, 143.2, 26).box(9.4, 1.2, 15, "plate", floor=True)  # small regulator on the top fin
    k.at(121, 144.6, 17).box(9.4, 4.4, 9, "transistor", floor=True)
    for i in range(5):
        k.at().wire([(117.6 + 1.7 * i, 144.6, 17), (117.6 + 1.7 * i, 145, 0)], 0.4, "pin")
    # box header at the front edge, status lamp at the top one
    k.at(8.8, 49, 0).box(11, 15, 9, "black")
    k.at(8.8, 49, 9.02).box(7.4, 11.6, 0.05, "void")
    for i in range(5):
        for x in (-1.27, 1.27):
            k.at(8.8 + x, 49 + (i - 2) * 2.54, 9).box(0.6, 0.6, 0.6, "gold")
    k.at(63, 156, 0).box(4.0, 4.0, 4.4, "led", taper=0.4)
    lever(k, 0, b.h, 1)
    lever(k, b.w, b.h, -1)
    return [k.make(f"bits_cpu{n}", m["inside"])]


def deflector(m, arts, n):
    """Black plastic that fills an empty processor slot and leads the air past the others."""
    x = lay.slot_x(lay.CPU_SLOTS[n])
    k = kit(arts, (x, lay.CPU_Y, lay.SEAT), CARD)
    k.at(128, 14, -1.4).box(240, 0.1, 2.8, "baffle")
    k.at(130, 86, -1.4).box(244, 146, 2.8, "baffle", floor=True)
    k.at(128, 157, -5).box(256, 7, 14, "baffle", floor=True)
    for a in (1.5, 254.5):
        k.at(a, 154, -7).box(5, 17, 19, "baffle", floor=True)
    # slanted duct: a wedge that is deep at the front and dies out half way back
    k.at()
    pts = [(10, 14), (54, 14), (118, 153), (10, 153)]
    lo = k._add([(a, h, 1.4) for a, h in pts])
    hi = k._add([(a, h, z) for (a, h), z in zip(pts, (38, 38, 38, 38), strict=True)])
    k.poly([hi, hi + 1, hi + 2, hi + 3], "baffle")
    for i in range(4):
        j = (i + 1) % 4
        k.poly([lo + i, lo + j, hi + j, hi + i], "baffle")
    k.at(186, 16, 1.4).box(130, 2, 30, "baffle", floor=True)
    return [k.make(f"bits_baffle{n}", m["inside"])]


def dimm(k, h):
    """One DIMM standing out from the board in the socket at height h, chips on both faces."""
    w, d, a, z = 153.7, 34.9, lay.SOCKET_A, 4.6
    m = k.frame @ ibm.Matrix.Translation((a, h, z))
    for s in (-1, 1):
        turn = ibm.Matrix.Rotation(math.radians(90), 4, "X")
        k.m = m @ (turn if s < 0 else ibm.Matrix.Rotation(math.radians(180), 4, "Z") @ turn)
        q = [(-w / 2, 0, 0.64), (w / 2, 0, 0.64), (w / 2, d, 0.64), (-w / 2, d, 0.64)]
        k.quad(q, "dimm")
        keep = k.m
        for x in (10, 24, 38, 52, 92, 105.5, 119, 132.5, 146):
            k.m = keep @ ibm.Matrix.Translation((x - w / 2, 14.5, 0.7)) @ ibm.Matrix.Rotation(math.radians(90), 4, "Z")
            k.box(21.6, 9.6, 1.1, "chip", top="sdram")
        k.m = keep
        k.box(9, 9, 1.4, "chip", x=74 - w / 2, y=8.6, z=0.7, top="qfp")
        k.box(5.4, 11, 1.1, "chip", x=74 - w / 2, y=22, z=0.7)
    k.m = m  # only the edges of the module: its two faces are the printed ones
    for x0, x1, z0, z1 in ((-w / 2, -w / 2, 0, d), (-w / 2, w / 2, d, d), (w / 2, w / 2, d, 0)):
        n = k._add([(x0, -0.64, z0), (x1, -0.64, z1), (x1, 0.64, z1), (x0, 0.64, z0)])
        k.poly([n, n + 1, n + 2, n + 3], "pcbg")


def memory_board(m, arts, n, dimms=(0, 1)):
    """Memory motherboard n with a DIMM in each of the sockets `dimms` (0 is J1, the lowest)."""
    b = lay.boards()["mmb"]
    k = kit(arts, (lay.slot_x(lay.MMB_SLOTS[n]), lay.MMB_Y, lay.SEAT), CARD)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    for i, h in enumerate(lay.SOCKETS):
        k.at(lay.SOCKET_A, h).box(lay.SOCKET_L, 7.4, 8.6, "socket", taper=0.3)
        k.label("sock", lay.SOCKET_L - 8, 6.8, z=8.62)
        for s in (-1, 1):
            a = lay.SOCKET_A + s * (lay.SOCKET_L / 2 - 1)
            k.at(a, h).box(4.6, 6.4, 13, "socket")
            if i in dimms:
                k.at(a + s * 4.2, h, 2.0).box(5.6, 6.4, 17, "ivory", taper=0.8)
                k.at(a + s * 0.6, h, 15.5).box(3.6, 5.6, 4.4, "ivory", floor=True)
            else:  # clips folded outwards
                k.at(a + s * 4.6, h, 2.0, ry=s * 24).box(5.6, 6.4, 17, "ivory", taper=0.8)
        if i in dimms:
            dimm(k, h)
    lever(k, 4, b.h, 1)
    lever(k, b.w - 4, b.h, -1)
    return [k.make(f"bits_mmb{n}", m["inside"])]


def edge_slot(k, a, c, ln, w, h, col, top):
    k.at(a, c).box(ln, w, h, col, z=0.1)
    k.label(top, ln, w, z=h + 0.13)


def system_board(m, arts):
    b = lay.boards()["system"]
    k = kit(arts, (lay.SYS_X - b.h, lay.SYS_Y, lay.SYS_Z), FLAT)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    for px, ys in ((425, lay.MMB_SLOTS), (866, lay.CPU_SLOTS)):
        for y in ys.values():
            edge_slot(k, *b.mm(px, y), lay.SLOT_L, 11, 13.5, "black", "edge")
    # underneath, at the front edge: power plugs and two ribbon headers of the harness
    for c, ln, col in ((92, 25, "black"), (120, 25, "black"), (150, 26, "ivory"), (180, 26, "ivory")):
        k.at(b.w - 12, c, -10.6).box(15 if col == "black" else 9, ln, 9, col, floor=True)
    # two regulator modules standing at the left edge
    for px in (804, 958):
        a, c = b.mm(px, 1609)
        k.at(a, c).box(65, 1.6, 24, "pcbg")
        k.at(a - 22, c + 3, 6).box(12, 4.6, 14, "black")
        k.at(a + 12, c + 3, 5).box(26, 4.6, 15, "aludark")
    # connector to the PCI backplane: it reaches through the wall of the cage
    (a0, c0), (a1, c1) = b.mm(277, 1096), b.mm(616, 1027)
    for u0, u1, h in ((0, 0.213, 17), (0.213, 0.29, 12), (0.29, 0.785, 15), (0.785, 0.857, 12), (0.857, 1, 17)):
        x0, x1 = a0 + (a1 - a0) * u0, a0 + (a1 - a0) * u1
        k.at((x0 + x1) / 2, (c0 + c1) / 2 - (1.5 if h == 12 else 0)).box(
            x1 - x0 - 0.4, c1 - c0 - (3 if h == 12 else 0), h, "conngrey" if h == 17 else "black"
        )
    for px in (441, 522.5):  # white tabs to pull the board by
        a, c = b.mm(px, 1631)
        k.at(a, c + 2, -1.6).box(28, 10, 2.4, "label", floor=True)
    return [k.make("bits_system", m["inside"])]


def backplane(m, arts):
    b = lay.boards()["plane"]
    k = kit(arts, (lay.PLANE_X, lay.PLANE_Y, lay.PLANE_Z), CARD)
    ibm.sheet(k, b, b.outline)
    small(k, b)
    for z in lay.SLOT_Z:
        edge_slot(k, lay.PCI_A, z - lay.PLANE_Z, lay.PCI_L, 9.0, 11.2, "pci", "pci")
    a, c = b.battery
    k.at(a, c).tube([(12.4, 0), (12.4, 4), (10.2, 4.1, "tin"), (10.2, 7.2, "tin"), (9.4, 7.6, "tin")], "ivory", "z", 20)
    for a, c in b.screws:
        k.at(a, c).screw(3.2, 0.05, 2.0)
    # mate of the system board's connector, on the far side
    k.at(PLUG_A, 181, -4.2).box(100, 15, 2.6, "gold", floor=True)
    for a in (PLUG_A - 66, PLUG_A + 66):
        k.at(a, 181, -4.4).box(24, 22, 2.8, "ivory", floor=True)
    return [k.make("bits_plane", m["inside"])]
