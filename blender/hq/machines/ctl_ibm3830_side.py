"""Right end and right rear bay of the IBM 3830-2. Figures LOC 2, LOC 12, LOC 14, PANEL 1, MPL 10A.

The power boxes are drawn as seen from the right end: x runs from the front to the rear, y = -748 is the outer face. The rear bay is drawn as
seen from the rear: x is turned round. Kit.out_as() puts both in their places."""

from machines.ctl_ibm3830_art import SOCKETS
from machines.ctl_ibm3830_gate import toggle
from machines.ctl_ibm3830_layout import BOX, CTL, MPL, MPL_Y, PANEL, SEQ, Kit
from machines.ibm7094_kit import mark

OUT, IN = -BOX[1], -BOX[0]  # outer and inner face of the power boxes
X0, X1 = BOX[2] + 3, BOX[3]
CB2 = (-142.0, 864.0)


def shell(k, z0, z1):
    k.slab(X0, X1, IN - 3, IN, z0, z1, "zinc")
    k.slab(X0, X1, OUT + 1, IN - 3, z0, z0 + 3, "zinc")
    k.slab(X0, X1, OUT + 1, IN - 3, z1 - 3, z1, "zinc")
    k.slab(X1 - 3, X1, OUT + 1, IN - 3, z0 + 3, z1 - 3, "zinc")


def sequence_box(k):
    """Power sequence box: supply of 24 and 12 V at the left, the board with its relays at the right."""
    z0, z1 = SEQ
    shell(k, z0, z1)
    w = IN - 3
    k.transformer(-262, -662, z0 + 4, 132, 92, 190, 0)
    k.on((-120, w, z0 + 210)).strip(0, 0, 0, 8, 14, 32, ("red", "yellow"))
    k.at(0, 0, 0)
    for z in (z0 + 262, z0 + 292):
        k.bar(0, w - 14, z, 9, -160, -90, "resistor", "x", 10)
        for x in (-163, -87):
            k.slab(x - 1, x + 1, w - 24, w, z - 12, z + 12, "steel")
    k.slab(-150, -78, w - 64, w - 60, z0 + 96, z0 + 146, "zinc2")
    for x in (-134, -96):
        k.bar(x, w - 82, 0, 6, z0 + 146, z0 + 162, "bright", "z", 6)
        k.bar(x, w - 82, 0, 3, z0 + 162, z0 + 176, "copper", "z", 6)
    for x in (-60, 14):
        k.can(x, -690, z0 + 4, 33, 150)
    k.transformer(26, -632, z0 + 214, 62, 48, 62, 0)
    k.slab(-10, 62, -660, w, z0 + 210, z0 + 213, "zinc2")
    # board P-A1
    k.slab(72, 326, w - 14, w - 12, z0 + 20, z1 - 100, "green")
    k.slab(150, 262, w - 40, w - 14, z0 + 150, z0 + 232, "black2")
    for i in range(6):
        x = 160 + 17 * i
        k.slab(x - 1, x + 1, w - 96, w - 40, z0 + 154, z0 + 228, "pcb")
        k.slab(x - 5, x + 5, w - 101, w - 96, z0 + 154, z0 + 228, "cardedge", 1)
    k.bar(96, w - 60, 0, 21, z0 + 60, z0 + 128, "can", "z", 14, 2)
    for x, z in ((150, 100), (206, 100), (150, 36), (206, 36), (262, 36)):
        k.slab(x - 21, x + 21, w - 22, w - 14, z0 + z - 20, z0 + z + 24, "black2")
        k.slab(x - 16, x + 16, w - 66, w - 22, z0 + z - 16, z0 + z + 20, "glass")
        k.slab(x - 11, x + 11, w - 52, w - 24, z0 + z - 9, z0 + z + 9, "coil")
    for i in range(9):
        k.slab(284, 300, w - 20, w - 14, z0 + 40 + 24 * i, z0 + 46 + 24 * i, ("resistor", "coil")[i % 2])
    k.slab(312, 326, w - 34, w - 14, z0 + 150, z0 + 236, "phenol")
    k.slab(312, 326, w - 34, w - 14, z0 + 26, z0 + 96, "phenol")
    for i, c in enumerate(("red", "wireblue", "yellow", "white")):
        k.cord([(-140 + 14 * i, w - 14, z0 + 180), (-120 + 16 * i, w - 34, z0 + 60 + 6 * i), (60, w - 40, z0 + 40 + 8 * i), (84, w - 16, z0 + 30 + 8 * i)], 2, c, 5, 4)  # fmt: skip


def lamp_side(k):
    """Rear side of the sequence box: five lamp rings and the switch for lamp test and reset, LOC 12."""
    k.on((-662, -X1, 0))
    for i in range(5):
        k.m, keep = k.m @ k.m.Translation((0, SEQ[1] - 60 - 24 * i, 0)), k.m
        k.tube([(6, 0), (6, 2), (4.4, 2.6), (4.4, 0.6)], "steel", "z", 10)
        k.tube([(4.3, 0.3), (4.3, 0.5)], "lampoff", "z", 10)
        k.m = keep
    toggle(k, 0, SEQ[1] - 194, 1, 5)
    k.at(0, 0, 0)


FAILURES = ("ps_failure", "ps_thermal", "gate_thermal")


def failure_lamps(arts, mat):
    out = []
    for i, n in enumerate(FAILURES):
        k = Kit(arts, mat)
        k.on((-662, -X1, SEQ[1] - 60 - 24 * i)).tube([(4.2, 0.8), (4.2, 3.4), (2.6, 5.4)], "lampoff", "z", 10)
        out.append(mark(k.out_as("lens", "rear"), "lamp_" + n))
    return out


def control_box(k):
    """Power control box: breakers at the left end, contactor K8, the mainline breaker CB2, relays at the right."""
    z0, z1 = CTL
    shell(k, z0, z1)
    w = IN - 3
    for i in range(5):  # bodies of CP1 to CP5 behind their levers
        z = z1 - 50 - 26 * i
        k.slab(X0, X0 + 58, -690, -646, z - 11, z + 11, "black2", 1)
        for y in (-680, -656):
            k.bar(0, y, z, 3, X0 + 58, X0 + 68, "brass", "x", 6)
    for z in (880, 830):
        k.slab(X0, X0 + 64, -694, -642, z - 20, z + 20, "black2", 1)
    k.contactor(-216, w, 1016, 96, 112, 96)
    k.slab(CB2[0] - 56, CB2[0] + 56, OUT + 60, w, CB2[1] - 62, CB2[1] + 62, "zinc2")
    k.slab(CB2[0] - 42, CB2[0] + 42, OUT - 1, OUT + 60, CB2[1] - 46, CB2[1] + 46, "black2", 1)
    for i in range(3):
        x = CB2[0] - 27 + 27 * i
        k.slab(x - 5, x + 5, OUT - 9, OUT - 1, CB2[1] + 2, CB2[1] + 18, "white", 1)
        for s in (-1, 1):
            k.bar(x, OUT + 40, 0, 5, *sorted((CB2[1] + s * 46, CB2[1] + s * 54)), "brass", "z", 6)
        k.cord([(x, OUT + 40, CB2[1] - 54), (x + 4, OUT + 50, 770), (-60 + 14 * i, -640, 700), (-40 + 14 * i, -650, z0 + 3)], 5.5, "cable", 7, 4)  # fmt: skip
        k.cord([(x, OUT + 40, CB2[1] + 54), (x - 14, OUT + 60, 940), (-246 + 30 * i, w - 70, 956)], 5.5, "cable", 7, 4)
    k.on((-216, w, z1 - 24)).strip(0, 0, 0, 12, 14, 30, ("red", "yellow"))
    k.at(0, 0, 0)
    for x, z in ((190, 1040), (244, 1030), (150, 880)):  # K10, K11, K7
        k.slab(x - 22, x + 22, w - 56, w, z - 26, z + 26, "glass")
        k.slab(x - 14, x + 14, w - 44, w - 6, z - 14, z + 14, "coil")
        k.slab(x - 24, x + 24, w - 8, w, z - 28, z + 28, "black2")
    k.slab(30, 110, w - 40, w, 960, 1060, "zinc2")  # triac on its plate
    k.bar(70, 0, 1010, 12, w - 50, w - 40, "bright", "y", 6)
    k.slab(208, 300, w - 26, w - 22, 700, 780, "green")
    for i in range(4):
        k.slab(216 + 20 * i, 228 + 20 * i, w - 40, w - 26, 716, 766, ("coil", "white", "black2", "resistor")[i])
    k.on((90, w, z0 + 60)).strip(0, 0, 0, 8, 16, 34, ("yellow", "wireblue"))
    k.at(0, 0, 0)
    k.bar(-290, 0, 0, 0.1, 0, 0.1, "zinc")
    for i, c in enumerate(("red", "yellow", "wireblue", "white", "cablegrey", "yellow", "red")):
        z = z1 - 70 - 4 * i
        k.cord([(-140 + 4 * i, w - 10, z), (0, w - 14 - 2 * i, z - 10), (130 + 5 * i, w - 16, z - 40), (134 + 5 * i, w - 12, 940), (40 + 14 * i, w - 14, z0 + 96)], 2, c, 5, 3)  # fmt: skip


def screwed(k, x0, x1, z0, z1):
    for x in (x0 + 14, x1 - 14):
        for z in (z0 + 16, z1 - 16):
            k.bar(x, 0, z, 5, OUT - 6, OUT - 2, "bright", "y", 6)


def sequence_cover(k):
    """Its upper edge has a notch for the operator's panel."""
    z0, z1 = SEQ
    m, z, w, h = PANEL
    a, b, c = m - w / 2 - 3, m + w / 2 + 3, z - h / 2 - 3
    k.slab(X0, X1, OUT - 2, OUT, z0 + 2, c, "zinc")
    k.slab(X0, a, OUT - 2, OUT, c, z1 - 1, "zinc")
    k.slab(b, X1, OUT - 2, OUT, c, z1 - 1, "zinc")
    screwed(k, X0, X1 - 20, z0, z1)
    knuckles(k, z0, z1)


def control_cover(k):
    z0, z1 = CTL
    x, z = CB2
    a, b, c, d = x - 46, x + 46, z - 50, z + 50
    k.slab(X0, X1, OUT - 2, OUT, z0 + 1, c, "zinc")
    k.slab(X0, X1, OUT - 2, OUT, d, z1 - 1, "zinc")
    k.slab(X0, a, OUT - 2, OUT, c, d, "zinc")
    k.slab(b, X1, OUT - 2, OUT, c, d, "zinc")
    screwed(k, X0, X1 - 20, z0, z1)
    knuckles(k, z0, z1)


def knuckles(k, z0, z1):
    for z in (z0 + 50, z1 - 50):
        k.bar(X1 - 5, OUT - 4, z, 4, z - 22, z + 22, "steel", "z", 8)


def operator(k):
    """The power sequence panel, set back so that its switches clear the end cover."""
    m, z, w, h = PANEL
    y = OUT + 11
    k.slab(m - w / 2, m + w / 2, y + 0.5, y + 3, z - h / 2, z + h / 2, "zinc")
    k.on((m, y, z)).label("sequence", w, h)

    def at(px, py):
        return ((px - 1220) / 745 - 0.5) * w, (0.5 - (py - 575) / 218) * h

    for px in (1443, 1506, 1588, 1671, 1740):
        toggle(k, *at(px, 684), 1 if px != 1740 else -1, 5)
    for py, name in ((634, None), (733, "off")):
        u, v = at(1844, py)
        k.slab(u - 17, u + 17, v - 14.5, v + 14.5, 0, 4, "trim")
        if name:
            k.slab(u - 14.5, u + 14.5, v - 12, v + 12, 4, 9, "red", 0.8)
            k.label(name, 27, 22, u, v, 9.2)
    k.at(0, 0, 0)


def power_lamp(arts, mat):
    m, z, w, h = PANEL
    k = Kit(arts, mat)
    k.on((m + ((1844 - 1220) / 745 - 0.5) * w, OUT + 11, z + (0.5 - (634 - 575) / 218) * h))
    k.slab(-14.5, 14.5, -12, 12, 4, 9, "key", 0.8)
    k.label("on", 27, 22, 0, 0, 9.2)
    return [mark(k.out_as("key", "end"), "lamp_power_on")]


def low(k):
    """Under the boxes: line filter, transformer of the service outlet, mains cable with its strain relief."""
    k.slab(-305, 100, OUT + 3, -630, 404, 648, "zinc", 1)
    k.slab(-302, 97, OUT + 1, OUT + 3, 407, 645, "zinc2")
    for x in (-290, 85):
        for z in (420, 632):
            k.bar(x, 0, z, 5, OUT - 3, OUT + 1, "bright", "y", 6)
    k.slab(-60, 0, OUT + 0.4, OUT + 1, 540, 590, "label")
    k.transformer(-216, -672, 112, 180, 96, 160, 8)
    k.slab(-330, -108, -735, -604, 108, 112, "zinc")
    k.slab(-110, -106, -735, -604, 112, 300, "zinc2")
    k.bar(-19, -673, 0, 34, 100, 118, "steel", "z", 16, 3)
    k.cord([(-19, -673, 2), (-19, -673, 150), (-24, -676, 300), (-30, -680, 404)], 17, "cable", 12, 4)
    k.run([(60, -690, 404), (60, -690, 340), (150, -690, 340), (150, -690, 655)], 13, "steel", 10)
    k.cord([(-140, -700, 256), (-60, -706, 330), (-90, -700, 404)], 6, "cablegrey", 7)


# --- right rear bay, seen from the rear ---


def cx():
    return -(MPL[0] + MPL[1]) / 2


def file(k):
    """Diskette drive 23FD, stage I: base plate, disk guide, hub, access housing with the stepping motor, drive motor behind."""
    c, z0, z1 = cx(), MPL[2], MPL[3]
    y = -MPL_Y
    a, b = c - 115, c + 115
    k.slab(a, b, y, y + 9, z0, z1, "casting")
    k.slab(a - 26, a, y + 2, y + 6, z0 - 30, z1 + 30, "zinc2")  # hinged plate that carries it
    for z in range(int(z0) - 10, int(z1) + 20, 40):
        k.bar(a - 24, y + 2, 0, 3.5, z, z + 26, "steel", "z", 8)
    k.on((c, y, z0 + 210))
    k.tube([(34, 0), (34, 3), (24, 4), (20, 5.5), (12, 5.5), (12, 3)], "steel", "z", 26)
    k.at(0, 0, 0)
    for s in (-1, 1):  # guide of the cartridge
        x = c + s * 107
        k.slab(x - 3, x + 3, y - 18, y, z0 + 108, z0 + 330, "casting")
        k.slab(*sorted((x, x - s * 14)), y - 18, y - 15, z0 + 108, z0 + 290, "casting")
    k.slab(c - 104, c + 104, y - 18, y, z0 + 100, z0 + 106, "casting")
    # access housing, open in the middle for head, carriage and lead screw
    for s in (-1, 1):
        k.slab(*sorted((c + s * 20, c + s * 108)), y - 62, y - 19, z0 + 86, z0 + 156, "casting", 2)
        k.bar(c + s * 60, 0, z0 + 104, 4, y - 65, y - 62, "bright", "y", 8)
        k.bar(c + s * 92, 0, z0 + 140, 4, y - 65, y - 62, "bright", "y", 8)
    k.slab(c - 20, c + 20, y - 30, y - 19, z0 + 86, z0 + 156, "casting")
    k.bar(c, y - 46, 0, 4, z0 + 70, z0 + 156, "bright", "z", 10)
    k.slab(c - 14, c + 14, y - 56, y - 36, z0 + 112, z0 + 134, "brass", 1)
    k.bar(c + 8, 0, z0 + 123, 5, y - 60, y - 56, "steel", "y", 8)
    for q in (72, 78):
        k.slab(c - 26, c + 26, y - 70, y - 18, z0 + q, z0 + q + 3, "zinc")
    k.bar(c, y - 44, 0, 23, z0 + 16, z0 + 70, "motor", "z", 20, 2)
    k.slab(c - 28, c + 28, y - 70, y - 16, z0 + 11, z0 + 16, "zinc")
    k.slab(c + 40, c + 96, y - 34, y, z0 + 16, z0 + 60, "black2", 1)
    k.bar(c + 36, 0, z0 + 200, 44, y + 9, y + 100, "motor", "y", 24, 3)
    k.bar(c + 36, 0, z0 + 200, 18, y + 100, y + 106, "steel", "y", 16)
    k.slab(c - 90, c + 50, y + 9, y + 74, z0 + 14, z0 + 96, "zinc", 1)
    for i, col in enumerate(("cablegrey", "cable", "yellow")):  # to the control box, behind the connectors
        k.cord([(a + 20 + 8 * i, y + 30, z0 + 40), (a + 8 + 8 * i, y + 50, z0 - 20), (a - 40, y + 130, z0 - 40 - 8 * i), (a - 160, y + 150, z0 - 40 - 8 * i)], 4 if i < 2 else 2, col, 6, 3)  # fmt: skip


def cartridge(k):
    """Diskette in its cartridge: 7.5 in disk, white handling edge."""
    c, z = cx(), MPL[2] + 108
    y = -MPL_Y - 9
    k.slab(c - 100, c + 100, y - 2.5, y, z, z + 204, "envelope")
    k.slab(c - 100, c + 100, y - 2.8, y + 0.3, z + 178, z + 204, "label")
    k.on((c, y - 3.0, z + 102)).label("disk", 200, 204)
    k.on((c, y + 0.5, z + 102), (-1, 0, 0)).label("disk", 200, 204)
    k.at(0, 0, 0)


def lid(k):
    """Cover of the drive: a tray with two windows; it leans out on its lower edge."""
    c, z0, z1 = cx(), MPL[2], MPL[3]
    y0, y1 = -MPL_Y - 92, -MPL_Y - 78
    a, b = c - 124, c + 124
    m = z0 + 122
    for x in (a, b - 3):
        k.slab(x, x + 3, y1, -MPL_Y - 2, z0, z1 + 6, "steelframe")
    k.slab(a + 3, b - 3, y1, -MPL_Y - 2, z1 + 3, z1 + 6, "steelframe")
    k.slab(a + 3, b - 3, y1, -MPL_Y - 2, z0, z0 + 3, "steelframe")
    for x in (a, b - 13):
        k.slab(x, x + 13, y0, y1, z0, z1 + 6, "steelframe", 2)
    for p, q in ((z0, z0 + 13), (m, m + 11), (z1 - 7, z1 + 6)):
        k.slab(a + 13, b - 13, y0, y1, p, q, "steelframe")
    k.slab(c - 18, c + 18, y1 + 10, y1 + 34, z1 + 6, z1 + 12, "black2", 1)


def panes(k):
    c, z0, z1 = cx(), MPL[2], MPL[3]
    y = -MPL_Y - 82
    for p, q in ((z0 + 13, z0 + 122), (z0 + 133, z1 - 7)):
        k.on((c, y, (p + q) / 2)).label("clear", 222, q - p)
    k.at(0, 0, 0)


def tailgate(k):
    """Sixteen channel connectors in four rows, the cables of channels A and B plugged in; PC1 and PC2 below."""
    x0, x1, y = -575, -415, -170
    c = (x0 + x1) / 2
    for x in (x0, x1 - 8):
        k.slab(x, x + 8, y - 6, y + 30, 262, 830, "zinc")
    for r in range(5):
        z = 824 - 135 * r
        k.slab(x0, x1, y - 8, y - 2, z - 12, z, "zinc")
        for s in (-1, 1):
            k.bar(c + s * 70, 0, z - 6, 4.5, y - 12, y - 8, "bright", "y", 6)
    for i in range(len(SOCKETS)):
        r, q = divmod(i, 4)
        x, z = c + (q - 1.5) * 36, 824 - 135 * r - 12 - 61
        k.slab(x - 16, x + 16, y - 4, y + 24, z - 46, z + 42, "black2", 1)
        k.on((x, y - 8.3, z + 52)).label(f"socket_{i}", 34, 11)
        k.at(0, 0, 0)
        if r < 2:
            for u in (-7, 0, 7):
                k.slab(x + u - 1.4, x + u + 1.4, y - 5, y - 4, z - 38, z + 34, "brass")
            continue
        k.slab(x - 14, x + 14, y - 58, y - 4, z - 42, z + 36, "plug", 3)
        k.bar(x, 0, z - 2, 4, y - 63, y - 58, "bright", "y", 8)
        d = y - 40 - 34 * (3 - r) - 6 * (q % 2)
        k.cord([(x, y - 34, z - 40), (x, d + 6, z - 90), (x + (q - 1.5) * 4, d, 190), (x + (q - 1.5) * 4, d, 2)], 11, "cablegrey" if q % 2 else "cable", 8, 4)  # fmt: skip
    k.slab(x0, x1, y - 4, y + 2, 150, 262, "zinc")
    for z in (226, 182):
        k.slab(c + 24, c + 72, y - 26, y - 4, z - 17, z + 17, "white", 1)


def gate_b(k):
    """I/O gate 01B with the channel drivers, its fan on top, hung on the post between the bays."""
    a, b, y0, y1, z0, z1 = -396, -178, -336, -200, 262, 670
    k.slab(a, a + 3, y0, y1, z0, z1, "zinc")
    k.slab(b - 3, b, y0, y1, z0, z1, "zinc")
    k.slab(a + 3, b - 3, y0, y1, z0, z0 + 3, "zinc")
    k.slab(a + 3, b - 3, y0, y1, z1 - 3, z1, "zinc")
    m = (a + b) / 2 - 4
    k.slab(a + 8, m - 1, y0 + 8, y0 + 11, z0 + 16, z1 - 16, "zinc2")
    k.slab(m + 1, b - 8, y0 + 8, y0 + 11, z0 + 16, z1 - 16, "boardback")
    for i in range(8):
        x = m + 14 + 11 * i
        k.slab(x - 2.5, x + 2.5, y0 + 5, y0 + 8, z0 + 40, z1 - 40, "brass")
    for i in range(12):
        k.wire([(m + 14 + 11 * (i % 8), y0 + 5, z0 + 50 + 25 * i), (m + 30 + 7 * (i % 5), y0 - 1, z0 + 70 + 23 * i), (m + 14 + 11 * ((i * 3) % 8), y0 + 5, z0 + 100 + 20 * i)], 0.9, "yellow", 3)  # fmt: skip
    k.slab(a + 3, b - 3, y0 + 60, y0 + 62, z0 + 3, z1 - 3, "zinc")
    k.on((b, (y0 + y1) / 2, 470), (0, 0, 1), (0, -1, 0)).strip(0, 0, 0, 10, 15, 34, ("yellow", "red"))
    k.at(0, 0, 0)
    # fan on its bevelled hood
    c, d = (a + b) / 2, (y0 + y1) / 2
    k.slab(c - 74, c + 74, d - 62, d + 62, z1, z1 + 46, "steelframe", 12)
    k.at(c, d, z1 + 46)
    k.tube([(52, 0), (52, 3), (48, 3), (48, 0.5)], "black2", "z", 22)
    k.tube([(47.6, 0.3), (47.6, 0.5)], "void", "z", 22)
    k.blades(18, 46, 5, 5, 3, "black2", wide=0.9)
    k.tube([(17, 0.5), (17, 8), (12, 9)], "motor", "z", 14)
    for r in (22, 34, 46):
        k.ring(r, 11, 1.1, "bright", 20)
    k.at(0, 0, 0)
    for z in (z0 + 40, z1 - 40):
        k.slab(b, b + 6, y0 + 6, y0 + 34, z - 14, z + 14, "steel")
    k.slab(a + 14, a + 30, y0 + 20, y0 + 40, z0 - 16, z0, "steel")
