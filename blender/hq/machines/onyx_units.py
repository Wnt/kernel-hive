"""Units inside the Onyx rack: blowers, SCSI boxes with their disk sleds, offline switchers, and what hangs on the inside of the
I/O panel. Sources: onyx.sources.md, "Inside". y is the DEPTH from the front of the doors."""

import math

from machines import onyx_layout as lay
from machines import onyx_rear as rear
from machines.onyx_boards import kit

BLOWER = {1: 395.0, 2: 885.0}  # depth of the middle of each blower
BLOWER_Z = 1196.0


def blower(m, arts, n):
    """One of the two 11 inch rotors: inlet ring underneath, impeller above it, motor in the hub, open towards the sides."""
    s = -1 if n == 1 else 1  # the closed wall with the label faces the nearer door
    k = kit(arts, (0, BLOWER[n], BLOWER_Z), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    w, d, h, seg, r = 212.0, 205.0, 196.0, 32, 168.0
    sq = []
    for i in range(seg):  # inlet plate: from a square rim to the round opening
        a = 2 * math.pi * i / seg
        c, q = math.cos(a), math.sin(a)
        t = min(w / abs(c) if abs(c) > 1e-6 else 1e9, d / abs(q) if abs(q) > 1e-6 else 1e9)
        sq.append((c * t, q * t))
    corner = [(w, d), (-w, d), (-w, -d), (w, -d)]
    for z, flip in ((0.0, True), (2.0, False)):
        k.at()
        o = k._add([(x, y, z) for x, y in sq])
        i0 = k._add([(r * math.cos(2 * math.pi * i / seg), r * math.sin(2 * math.pi * i / seg), z) for i in range(seg)])
        cc = k._add([(x, y, z) for x, y in corner])
        for i in range(seg):
            j = (i + 1) % seg
            f = [i0 + i, o + i, o + j, i0 + j]
            k.poly(f[::-1] if flip else f, "blower")
            a, b = sq[i], sq[j]
            if abs(a[0] - b[0]) > 1e-3 and abs(a[1] - b[1]) > 1e-3:
                g = min(range(4), key=lambda e: math.dist(corner[e], a) + math.dist(corner[e], b))
                f = [o + i, cc + g, o + j]
                k.poly(f[::-1] if flip else f, "blower")
    k.block(-w, w, -d, -d + 1.5, 0, 14, "blower")
    k.block(-w, w, d - 1.5, d, 0, 14, "blower")
    k.at()
    bell = [(r, -1.6), (163, -5), (150, -5), (135, 0), (122, 12), (114, 30), (112, 44)]
    k.open_tube(bell, "blower", seg)
    k.open_tube([(a - 1.5, b + 1.5) for a, b in bell], "blower", seg, True)
    flange = [(190, 0), (190, -1.6), (r, -1.6), (r, 0)]  # wide flat rim of the inlet with its bright edge line
    k.open_tube(flange, "blower", 40, True)
    k.open_tube([(191.6, -0.4), (190.1, -1.9)], "blade", 40, True)
    for i in range(6):  # six round bolts with washers
        a = 2 * math.pi * (i + 0.5) / 6
        k.at(179 * math.cos(a), 179 * math.sin(a), -1.6, rx=180).tube(
            [(6.5, 0), (6.5, 1.4), (4.2, 1.4), (4.2, 4.6), (3.0, 5.6)], "plate", "z", 12
        )
    k.at()
    # impeller, 280 mm: front ring, seven curved blades, back plate, hub with the motor
    k.at()
    ring = [(116, 40), (128, 48), (140, 62)]
    k.open_tube(ring, "blower", seg)
    k.open_tube([(a, b + 1.5) for a, b in ring], "blower", seg, True)
    k.at(0, 0, 160).tube([(140, 0), (140, 2)], "blower", "z", seg)
    k.at(0, 0, 92).tube([(20, 0), (52, 4), (58, 12), (58, 68)], "hub", "z", 24)
    k.at(0, 0, 86).tube([(9, 0), (9, 7)], "plate", "z", 10)
    for b in range(7):
        pts = []
        for i in range(6):
            u = i / 5
            rad, a = 62 + 77 * u, 2 * math.pi * b / 7 - 1.05 * u
            pts.append((rad * math.cos(a), rad * math.sin(a), 74 - 16 * u if u < 0.5 else 66 - 6 * (u - 0.5)))
        for lift, flip in ((0, False), (1.6, True)):
            k.at()
            low = k._add([(x + lift * 0.7, y + lift * 0.7, z) for x, y, z in pts])
            top = k._add([(x + lift * 0.7, y + lift * 0.7, 160) for x, y, z in pts])
            for i in range(5):
                f = [low + i, low + i + 1, top + i + 1, top + i]
                k.poly(f[::-1] if flip else f, "blade")
    # frame above: closed wall, two narrow walls, motor bridge
    y = s * d
    k.block(-w, w, *sorted((y, y - s * 1.5)), 2, h, "blower")
    k.block(-w, -w + 1.5, *sorted((y - s * 2, y - s * 60)), 2, h, "blower")
    k.block(w - 1.5, w, *sorted((y - s * 2, y - s * 60)), 2, h, "blower")
    k.block(-w, -w + 1.5, *sorted((-y, -y + s * 40)), 2, h, "blower")
    k.block(w - 1.5, w, *sorted((-y, -y + s * 40)), 2, h, "blower")
    for x in (-w, w):  # brackets along both sides carry the bars of the motor
        k.block(*sorted((x, x * 0.99)), -d + 3, d - 3, 158, h, "blower")
        k.block(*sorted((x, x * 0.93)), -d + 3, d - 3, h - 2, h, "blower")
        for q in (-46, 46):
            for o in (-5, 5):
                k.at(x * 0.955, q + o, h).screw(3, 0, 1.6)
    for q in (-46, 46):
        k.block(-w + 2, w - 2, q - 10, q + 10, 184, h - 2.2, "blower")
    k.block(-60, 60, -60, 60, 163, 184, "blower")
    q = y + s * 0.2
    x0, x1 = (-198, -136) if s < 0 else (198, 136)
    k.picture([(x0, q, 160), (x1, q, 160), (x1, q, 186), (x0, q, 186)], "blowerlabel")
    k.block(*sorted((-x0 - s * 8, -x0 + s * 16)), *sorted((q, q + s * 9)), 34, 54, "white")
    for x in (-w + 6, w - 6):  # rollers at two corners
        k.at(x, y - s * 6, -9).tube([(4, 0), (4, 5), (6, 5.2), (6, 9)], "plate", "z", 10)
    return [k.make(f"bits_blower_{n}", m["inside"])]


def scsi_box(m, arts, n):
    """Inside of a SCSI box: lining of its mouth, dividers, backplane with eight sockets, pierced floor."""
    z0, z1 = lay.BOXES[n]
    k = kit(arts)
    a, b, lo, hi = -214.5, 209.5, z0 + 7.5, z1 - 8.5
    k.block(a - 1, a, 151, 182, lo, hi, "zinc")
    k.block(b, b + 1, 151, 182, lo, hi, "zinc")
    k.block(a, b, 151, 182, hi, hi + 1, "zinc")
    k.block(a, b, 151, 182, lo - 1, lo, "zinc")
    k.tiled((a, 160, lo + 0.4), (b - a, 0, 0), (0, lay.SCSI_PLANE - 160, 0), 4, 3, "meshb")
    u0, v0, u1, v1 = k.rects["dividers"][0]
    for i in range(
        1, 8
    ):  # dividers above and below, each cut at a slant in front, with a bright bent rim along the cut
        x = lay.sled_x(i) - 1.5
        for z, up, h, cut in ((lo + 0.5, 1, 54, 62), (hi - 0.5, -1, 40, 44)):
            p = [(176, z), (330, z), (330, z + up * h), (176 + cut, z + up * h)]
            uv = [(u0 + (u1 - u0) * (a - 176) / 154, v0 + (v1 - v0) * abs(b - z) / 54) for a, b in p]
            k.at()
            for q, back in ((x, up > 0), (x + 1.2, up < 0)):
                n = k._add([(q, *v) for v in p])
                f = [n, n + 1, n + 2, n + 3]
                k.poly(f[::-1] if back else f, uv[::-1] if back else uv)
            for a0, a1, b0, b1 in ((176, 176 + cut, z, z + up * h), (176 + cut, 330, z + up * h, z + up * h)):
                rim = [(x - 1.0, a0, b0), (x + 2.4, a0, b0), (x + 2.4, a1, b1), (x - 1.0, a1, b1)]
                k.quad(rim[::up], "rim")
                k.quad([(p, q + 0.8, r - 0.8 * up) for p, q, r in rim[::-up]], "rim")
            k.block(x - 4, x + 4, 318, 330, *sorted((z + up * (h - 12), z + up * (h - 2))), "plate")
    y = lay.SCSI_PLANE
    k.tiled((a, y - 0.4, lo), (b - a, 0, 0), (0, 0, 38), 3, 1, "perf")
    k.block(a, b, y - 0.5, y, hi - 8, hi, "zinc")
    k.picture([(a, y - 1, lo + 38), (b, y - 1, lo + 38), (b, y - 1, hi - 6), (a, y - 1, hi - 6)], "scsi_plane")
    k.block(a, b, y, y + 2, lo, hi, "zinc", False)
    for i in range(8):
        x = lay.sled_x(i) + 26
        k.block(x - 8, x + 8, y - 10, y - 1, lo + 48, lo + 138, "cream")
        q = y - 10.1
        k.picture([(x - 8, q, lo + 48), (x + 8, q, lo + 48), (x + 8, q, lo + 138), (x - 8, q, lo + 138)], "din")
    return [k.make(f"bits_scsi_box_{n}", m["inside"])]


def sled(m, arts, box, bay, loose=False):
    """Disk sled: louvred front, handle bar, tray, 5.25 inch half-height disk, adapter board with the socket."""
    z0 = lay.BOXES[box][0]
    k = kit(arts, (lay.sled_x(bay), 158, z0 + 8.6), ((1, 0, 0), (0, 1, 0), (0, 0, 1)))
    h = 160
    k.block(2, 49, 0, 14, 0, h, "drive")
    k.picture([(2, -0.1, 0), (49, -0.1, 0), (49, -0.1, h), (2, -0.1, h)], "bezel")
    k.block(-0.6, 1.8, 2, 6, 6, h - 8, "plate")
    k.block(-1.0, 1.9, -6, 4, 38, 52, "tab")
    k.block(-0.4, 1.4, -4, 2, 52, 66, "zinclight")  # bright rod over the green latch
    k.block(4, 5.2, 14, 226, 1, h - 2, "zinc")  # tray
    k.block(5.2, 44, 14, 32, 1, h - 2, "zinc")
    k.block(5.2, 20, 32, 226, 1, 2.2, "zinc")
    k.block(5.2, 20, 32, 226, h - 3.2, h - 2, "zinc")
    k.block(4, 5.2, 226, 286, 26, h - 30, "zinc")
    k.block(6, 46, 38, 198, 24, 134, "drive")
    x = 46.1
    k.picture([(x, 94, 90), (x, 190, 90), (x, 190, 132), (x, 94, 132)], "drivelabel")
    k.picture([(x, 150, 27), (x, 194, 27), (x, 194, 48), (x, 150, 48)], "drivelabel2")
    if loose:
        k.block(46, 46.7, 38, 198, 70, 85, "copper")
    else:  # the disks of this rack carry a yellow label there
        k.picture([(x, 42, 66), (x, 150, 66), (x, 150, 96), (x, 42, 96)], "yellow")
    k.block(46, 46.9, 43, 76, 99, 126, "plate")
    k.block(8, 9.8, 246, 286, 30, h - 34, "pcbg")
    k.block(10, 17, 252, 262, 46, 90, "chip")
    k.block(10, 14, 256, 266, 98, 112, "red")
    k.block(20, 32, 283.6, 291.4, lay_h(48), lay_h(138), "cream")
    k.strip([(28, 199, 62), (24, 214, 64), (18, 236, 67), (16, 254, 68)], 40, (0, 0, 1), "ribbon")
    for i, c in enumerate(("white", "red", "white")):
        k.at().lead(
            [(40 - 4 * i, 199, 112), (38 - 4 * i, 214, 108 + 6 * i), (26, 236, 116 + 5 * i), (12, 256, 118 + 4 * i)],
            1.5,
            c,
            5,
            4,
        )
    return [k.make(f"bits_sled_{box}_{bay}", m["inside"])]


def lay_h(v):
    return v - 1.1  # the sockets of the backplane count from the lining, the sled from its foot


def switcher(m, arts, x0, x1):
    """Body of an offline switcher. Only its front shows in the photos: a plain box, ESTIMATE."""
    k = kit(arts)
    a, b = x0 + 5, x1 - 5
    k.block(a, b, 146.5, 560, 66, 284, "zinc")
    k.tiled((a, 300, 284.1), (b - a, 0, 0), (0, 126, 0), 2, 2, "holes")
    k.block(a + 14, a + 44, 560, 574, 96, 150, "chip")
    return [k.make("bits_switcher", m["inside"])]


def panel_back(m, arts):
    """Inside of the I/O panel of cage 2: chromated plates, copper fingers, small boards behind the sockets."""
    k = kit(arts)
    y = rear.Y - 1.4
    x, z0, z1 = 226, 756, 1152
    k.picture([(-x, y, z0), (x, y, z0), (x, y, z1), (-x, y, z1)], "back")
    X, Z = rear.X, rear.Z
    for px in (336, 407):  # two brass-coloured channels at the free edge, behind the topmost sockets, open at the end
        c, z0, z1 = X(px), Z(424), Z(250)
        prof = [
            (9, 0),
            *((9 * math.cos(math.pi * i / 8), 7 + 9 * math.sin(math.pi * i / 8)) for i in range(9)),
            (-9, 0),
        ]
        k.at()
        for f, flip in ((1.0, True), (0.89, False)):
            a = k._add([(c + u * f, y - v * f, z0) for u, v in prof])
            b = k._add([(c + u * f, y - v * f, z1) for u, v in prof])
            for i in range(len(prof) - 1):
                g = [a + i, a + i + 1, b + i + 1, b + i]
                k.poly(g[::-1] if flip else g, "brassy")
        k.block(c - 7, c + 7, y - 4, y - 2.6, z1 - 30, z1 + 6, "pcbg")
        k.at(c, y - 4, z1 - 2, rx=90).screw(3, 0, 1.6)
        k.block(c - 9, c + 9, y - 1.2, y, z1, z1 + 9, "zinclight")
    for px in (336, 407):  # boards of the 9-way sockets, nearer the hinge, with orange blocks
        k.block(X(px) - 15, X(px) + 15, y - 6, y - 4.4, Z(640), Z(464), "pcbg")
        k.block(X(px) - 5, X(px) + 5, y - 13, y - 6, Z(600), Z(500), "worange")
    c = X(659)  # long board of the first I/O board on its angle
    k.block(c - 9, c + 9, y - 3, y, Z(770), Z(318), "plate")
    k.block(c - 1, c + 1, y - 24, y - 3, Z(766), Z(322), "pcbg")
    for a, b in ((720, 640), (560, 500), (420, 340)):
        k.block(c - 9, c - 1, y - 21, y - 7, Z(a), Z(b), "chip")
    c = X(205)  # box behind the phono sockets
    k.at(c, y, (Z(628) + Z(447)) / 2, rx=90).box(24, Z(447) - Z(628), 28, "plate", top="holes")
    for px, py in (
        (511, 562),
        (544, 562),
        (597, 562),
        (201, 774),
        (233, 774),
        (514, 769),
        (546, 769),
        (601, 769),
        (788, 766),
        (509, 334),
        (541, 334),
        (596, 334),
    ):
        k.block(X(px) - 5, X(px) + 5, y - 12, y, Z(py) - 24, Z(py) + 24, "chip")
        k.block(X(px) - 3, X(px) + 3, y - 14, y - 12, Z(py) - 22, Z(py) + 22, "label")
    for sx in (-1, 1):  # lugs of the retaining cords
        k.block(sx * 220 - 4, sx * 220 + 4, y - 6, y, 1110, 1118, "plate")
    return [k.make("bits_panel_back", m["inside"])]


def cover_back(m, arts, z0, z1, x=224):
    """Yellow passivated inside of the cover of cage 3."""
    k = kit(arts)
    k.tiled((-x, rear.Y - 1.7, z0), (2 * x, 0, 0), (0, 0, z1 - z0), 1, 1, "chromate")
    for a in (-x + 1.5, x - 1.5):  # copper fingers along both edges
        k.block(a - 1.5, a + 1.5, rear.Y - 4.5, rear.Y - 1.7, z0 + 4, z1 - 4, "contact")
    return [k.make("bits_cover_back", m["inside"])]


def power_bay(m, arts):
    """What the offline switchers leave behind. No photo shows it: two plain zinc bays with rails and one socket each, ESTIMATE."""
    k = kit(arts)
    for x0, x1 in ((-90, 34), (46, 174)):
        z0, z1, y0, y1 = 63.6, 286.4, 146.8, 588
        k.at()  # single faces, seen from inside only
        for face, col in (
            ([(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)], "zinc"),
            ([(x1, y1, z0), (x1, y0, z0), (x1, y0, z1), (x1, y1, z1)], "zinc"),
            ([(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)], "zinc"),
            ([(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)], "zinc"),
            ([(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)], "bay"),
        ):
            n = k._add(face)
            k.poly([n, n + 1, n + 2, n + 3], col)
        for x in (x0 + 1.5, x1 - 1.5):  # rails on the floor
            k.block(x - 1.4, x + 1.4, y0 + 8, y1, z0, z0 + 12, "steeldark")
        c = x0 + (35 if x0 < 0 else 24.5)
        k.block(c - 20, c + 20, 576, y1, 92, 154, "chip")
        k.block(c - 16, c + 16, 575.6, 576, 97, 149, "void")
    return [k.make("bits_power_bay", m["inside"])]
