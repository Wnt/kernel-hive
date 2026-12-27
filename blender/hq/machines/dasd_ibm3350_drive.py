"""One drive of the 3350 under its head disk assembly: cast baseplate, voice coil motor, drive motor with brake and belt, HDA cables.

After HDA 710, 715, 720, 725 and LOC 6 of the maintenance manual. The drawings have no sizes: these are read from them against the 14 in disks.
All in the machine's own millimetres round the middle cx of the drive.
"""

import math

from machines import dasd_ibm3350_layout as lay
from machines.ibm7094_wire import W

SPINDLE = lay.HDA[0]
MOTOR = -272  # y of the drive motor's shaft
AXIS = lay.HDA[1] + 78  # height of the carriage's axis


def baseplate(arts, mat, cx):
    """Long trough of cast aluminium with four ears on rubber mounts, an opening for the motor in front, pads for the VCM behind."""
    k = W(arts, mat)
    k.at(cx)
    y0, y1, z0, z1, t = -366, 336, 772, 888, 9
    for s in (-1, 1):
        a, b = sorted((s * 165, s * (165 - t)))
        k.ex(((y0, z0 + 24), (y0 + 190, z0), (y1 - 110, z0), (y1, z0 + 62), (y1, z1), (y0, z1)), a, b, "cast")
        for y in (y0 + 120, y1 - 40):
            c = s * 196
            k.slab(*sorted((s * 165, s * 226)), y - 32, y + 32, z1 - 8, z1, "cast", 1)
            k.ex(
                ((y - 4, z1 - 74), (y + 4, z1 - 74), (y + 4, z1 - 8), (y - 4, z1 - 8)),
                *sorted((s * 165, s * 190)),
                "cast",
            )
            k.at(cx + c, y, 0).tube(
                [(22, z1), (22, z1 + 5), (12, z1 + 5), (12, z1 + 11), (6, z1 + 13)], "rubber", "z", 16
            )
            k.at(cx)
    k.slab(-156, 156, y0, y0 + t, z0 + 24, z1, "cast")
    k.slab(-156, 156, y1 - t, y1, z0 + 62, z1, "cast")
    # floor behind the motor; the front has an eight-sided opening
    k.slab(-156, 156, -190, 226, z0, z0 + t, "cast")
    r = 86
    pts = [(r * math.cos(math.pi * (i + 0.5) / 4), MOTOR + r * math.sin(math.pi * (i + 0.5) / 4)) for i in range(8)]
    order = [(156, -254), (40, -190), (-40, -190), (-156, -254), (-156, -330), (-40, y0 + t), (40, y0 + t), (156, -330)]
    lo, hi = z1 - 26, z1 - 18
    for z, flip in ((hi, False), (lo, True)):
        a = k._add([(x, y, z) for x, y in pts])
        b = k._add([(x, y, z) for x, y in order])
        for i in range(8):
            j = (i + 1) % 8
            f = [b + i, b + j, a + j, a + i]
            k.poly(f[::-1] if flip else f, "cast")
    a, b = k._add([(x, y, lo) for x, y in pts]), k._add([(x, y, hi) for x, y in pts])
    for i in range(8):
        j = (i + 1) % 8
        k.poly([a + i, a + j, b + j, b + i][::-1], "cast")
    k.slab(-156, 156, -194, -186, z0, lo, "cast")
    for y in (20, 96):
        k.slab(-156, 156, y, y + 8, z0 + 9, z1 - 22, "cast")
    for x in (-60, 60):
        k.slab(x - 4, x + 4, -186, 20, z0 + 9, z0 + 60, "cast")
    # bed and locating pad of the VCM
    k.slab(-118, 118, 104, 330, z1 - 22, z1 - 6, "cast", 1)
    k.slab(-110, 110, 66, 84, z1 - 22, z1 + 4, "steel", 1)
    for x, y in ((-96, 130), (96, 130), (0, 310)):
        k.at(cx + x, y, 0).tube([(13, z1 - 6), (13, z1 + 1), (6, z1 + 1.4)], "bright", "z", 12)
    k.at(cx)
    # clip and pads of the HDA
    for s in (-1, 1):
        k.slab(s * 118 - 22, s * 118 + 22, -150, -112, z1 - 40, z1 + 20, "cast", 2)
        k.at(cx + s * 118, -131, 0).tube([(9, z1 + 20), (9, z1 + 24), (4, z1 + 25)], "bright", "z", 10)
        k.at(cx)
    return [k.out("baseplate")]


def vcm(arts, mat, cx):
    """Voice coil motor: rounded block of the magnet, the pole with its ring gap, and the cast bracket that holds the carriage's rails."""
    k = W(arts, mat)
    zb = 889
    k.on((cx, 128, AXIS), (1, 0, 0), (0, 0, 1))

    def ring(w, h, r, y):
        import geo

        return k._add([(x, z, -y) for x, z in geo.rrect(w, h, r, 4)])

    def band(a, b, n, col):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i][::-1], col)

    loops = [
        ring(200, 200, 44, 0),
        ring(214, 214, 50, 7),
        ring(214, 214, 50, 180),
        ring(204, 204, 44, 187),
        ring(204, 204, 44, 200),
    ]
    for a, b in zip(loops, loops[1:], strict=False):
        band(a, b, 20, "motor")
    k.poly([loops[0] + i for i in range(20)], "motor")
    k.poly([loops[-1] + i for i in reversed(range(20))], "motor")
    k.tube([(94, 0), (94, 22), (82, 30), (64, 30), (64, 2)], "steel", "z", 32)
    k.tube([(58, -20), (58, 26), (54, 28)], "steel", "z", 32)
    k.tube([(20, 28), (20, 34), (12, 34), (12, 26)], "bright", "z", 16)
    for x, y in ((-86, 86), (86, 86), (86, -86), (-86, -86)):
        k.tube([(1, 0), (1, 1)], "steel", "z", 4)
        k.screw(x, y, 0, 6, "bright")
    # bracket: a ring of cast metal with three arms, ears for the rails and two feet
    a = [(r * math.cos(math.tau * i / 24), r * math.sin(math.tau * i / 24)) for r in (84, 70) for i in range(24)]
    lo, hi = k._add([(x, y, 30) for x, y in a]), k._add([(x, y, 46) for x, y in a])
    for i in range(24):
        j = (i + 1) % 24
        k.poly([hi + i, hi + j, hi + 24 + j, hi + 24 + i], "cast")
        k.poly([lo + i, lo + j, hi + j, hi + i], "cast")
        k.poly([lo + 24 + i, hi + 24 + i, hi + 24 + j, lo + 24 + j], "cast")
        k.poly([lo + i, lo + 24 + i, lo + 24 + j, lo + j], "cast")
    k.slab(-26, 26, 80, 104, 0, 46, "cast", 2)
    k.slab(-16, 16, 88, 98, 45, 47, "void", floor=False)
    for s in (-1, 1):
        k.slab(*sorted((s * 74, s * 100)), -20, 20, 30, 44, "cast", 2)
        k.slab(*sorted((s * 60, s * 104)), -(AXIS - zb), -66, 14, 44, "cast", 2)
        for y in (12, -12):
            k.tube([(1, 40), (1, 41)], "cast", "z", 4)
            k.screw(s * 90, y, 44, 5, "bright")
        k.screw(s * 88, -92, 44, 6, "bright")
    k.slab(-60, 60, -92, -80, 14, 40, "cast", 1)
    k.at(cx, 230, AXIS + 107).tube([(8, 0), (8, 4), (4, 5)], "bright", "z", 10)
    k.at()
    k.slab(cx - 40, cx + 40, 250, 300, zb, AXIS - 100, "cast")
    return [k.out("vcm")]


def motor(arts, mat, cx):
    """Vertical drive motor on its pivot plate, crowned pulley above, brake below, cord with the plug P351."""
    k = W(arts, mat)
    k.at(cx, MOTOR, 0)
    k.tube([(74, 708), (77, 711), (77, 858), (74, 866), (52, 870)], "motor", "z", 32)
    k.tube([(77.6, 718), (77.6, 724)], "steel", "z", 32)
    k.tube([(77.6, 844), (77.6, 850)], "steel", "z", 32)
    for i in range(10):
        t = math.tau * i / 10
        k.on((cx + 77.2 * math.cos(t), MOTOR + 77.2 * math.sin(t), 784), (-math.sin(t), math.cos(t), 0))
        k.slab(-4, 4, -44, 44, 0, 0.6, "void")
    k.on((cx, MOTOR - 77.6, 784)).label("plate", 40, 50)
    k.at(cx, MOTOR, 0)
    # pivot plate, three corners
    pts = [(-86, -52), (86, -52), (86, 34), (30, 84), (-30, 84), (-86, 34)]
    a, b = k._add([(x, y, 871) for x, y in pts]), k._add([(x, y, 879) for x, y in pts])
    for i in range(6):
        j = (i + 1) % 6
        k.poly([a + i, a + j, b + j, b + i], "steel")
    k.poly([b + i for i in range(6)], "steel")
    k.poly([a + i for i in reversed(range(6))], "steel")
    for x, y in ((-70, -38), (70, -38), (70, 24), (-70, 24)):
        k.at(cx + x, MOTOR + y, 0).tube([(7, 879), (7, 884), (4, 885)], "bright", "z", 8)
    k.at(cx, MOTOR, 0)
    k.tube([(10, 870), (10, 924)], "bright", "z", 12)
    k.tube([(33, 892), (35, 894), (36, 905), (35, 916), (33, 918)], "alu", "z", 28)
    # brake
    k.tube([(12, 658), (12, 708)], "bright", "z", 12)
    for x, y in ((-40, -40), (40, -40), (40, 40), (-40, 40)):
        k.at(cx + x, MOTOR + y, 0).tube([(5, 686), (5, 710)], "steel", "z", 8)
    k.at(cx, MOTOR, 0)
    k.slab(-50, 50, -50, 50, 680, 686, "steel")
    k.tube([(46, 642), (48, 645), (48, 680)], "dark", "z", 28)
    k.tube([(20, 630), (20, 642)], "brass", "z", 16)
    k.cord([(40, -20, 658), (56, -28, 652), (56, -42, 670), (48, -48, 712)], 1.6, "red")
    k.cord([(40, -26, 658), (52, -34, 650), (50, -48, 670), (43, -53, 712)], 1.6, "blue")
    k.cord([(46, 26, 710), (56, 32, 696), (61, 30, 680), (60, 29, 660)], 5, "rubber", 8)
    k.slab(51, 69, 20, 38, 628, 662, "black", 2)
    k.slab(55, 65, 24, 34, 618, 628, "brass")
    # tension spring on the plate
    k.cord([(78, 30, 884), (92, 38, 886), (108, 48, 886)], 5, "steel", 8)
    return [k.out("drive_motor")]


def belt(arts, mat, cx):
    k = W(arts, mat)
    from bits import Matrix

    k.put(Matrix(((1, 0, 0, cx), (0, 0, 1, 0), (0, 1, 0, 0), (0, 0, 0, 1))))
    k.belt(896, 19, (0, MOTOR, 36.4), (0, SPINDLE, 46.4), "belt", 1.8, 14)
    return [k.out("belt")]


def cables(arts, mat, cx):
    """The two read and write cables of the drive and the cable of the VCM, unplugged from the HDA."""
    k = W(arts, mat)
    for i, x in enumerate((-96, -58)):
        k.slab(cx + x - 13, cx + x + 13, 344, 356, 1010, 1062, "black", 1)
        for j in range(5):
            u = cx + x - 8 + 4 * j
            k.cord([(u, 350, 1010), (u, 356, 940), (u + 6, 366, 870), (u + 30 * i, 372, 790)], 1.7, "cable", 5, 3)
    for x in (-96, -28):
        k.slab(cx + x - 13, cx + x + 13, 366, 378, 744, 792, "black", 1)
    k.slab(cx + 72, cx + 104, 367, 377, 762, 792, "phenol", 1)
    k.slab(cx + 60, cx + 92, 344, 352, 1020, 1050, "phenol", 1)
    k.cord([(cx + 68, 348, 1020), (cx + 66, 360, 920), (cx + 80, 372, 790)], 3.4, "black", 6)
    k.cord([(cx + 84, 348, 1020), (cx + 86, 360, 920), (cx + 96, 372, 790)], 3.4, "white", 6)
    return [k.out(f"cables_{round(cx)}")]
