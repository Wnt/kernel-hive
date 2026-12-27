"""Inside the frames of the IBM 3036, plan frame: gates A, B and C, the two diskette drives, the supply, gate T with its cables.

Places: installation drawings INST 100, 110 and REMOV 150. Gates A and B stand one behind the other in frame 10, hinged at the north end; the
drive of console station B is in the bay beside them; frame 11 holds the EMC enclosure with gate T on it, gate C and the drive of station A.
Boards and cards are those of the 3350 (ESTIMATE); the drive follows the drawings of IBM's 33FD and 53FD (sister machine S131-0632).
"""

import math
import random

from machines import desk_ibm3036_case as case
from machines import desk_ibm3036_inart as pic
from machines import desk_ibm3036_layout as lay
from machines.ibm7094_wire import W

BW, BH = pic.BW, pic.BH
PLACE = {  # middle of the gate's board plane, turn: the cards point to local -y
    "a": ((100.0, -452.0), 90.0, 2),
    "b": ((262.0, -452.0), 90.0, 2),
    "c": ((1285.0, -108.0), 0.0, 1),
}
Z0 = 222.0  # lower edge of the boards
DRIVE = {"b": ((470.0, -1246.0, 372.0), 90.0), "a": ((1722.0, -225.0, 340.0), 180.0)}
ONE = (0, 1, 13)  # board, row and column of the card that is drawn


def spot(k, place):
    (x, y, *z), deg = place[:2]
    return k.at(x, y, z[0] if z else 0, rz=deg)


def gate(arts, mat, name, cards=False):
    """Frame, 2 or 4 boards with the wrapped pins outside, blowers below."""
    k = W(arts, mat)
    plain = mat
    if (
        cards and name != "a"
    ):  # B and C stay in the dark of the desk: their cards take no baked shade, or nobody could read them
        plain = mat.copy()
        plain["noao"] = 1
    kc = W(arts, plain)
    (x, y), deg, n = PLACE[name]
    spot(k, ((x, y), deg))
    m = k.m.copy()
    w = n * BW / 2 + 9 * n
    top = Z0 + 2 * BH + 18
    for a0, a1, z0, z1 in (
        (-w - 5, -w, 117, top),
        (w, w + 5, 117, top),
        (-w, w, top - 5, top),
        (-w, w, Z0 - 12, Z0 - 7),
        (-w, w, 117, 121),
    ):
        k.slab(a0, a1, -96, 30, z0, z1, "zinc")
    k.slab(-w, w, -90, 24, 121, Z0 - 12, "gate")
    for i in range(4 * n // 2 if n > 1 else 3):  # blowers under the boards
        u = -w + w * 2 * (i + 0.5) / (4 if n > 1 else 3)
        for s, rx in ((-90.6, 90), (24.6, -90)):
            k.put(m @ k.m.Translation((u, s, 160)) @ k.m.Rotation(math.radians(rx), 4, "X"))
            k.label("holes", 100, 78, 0, 0, 0)
    rnd = random.Random(ord(name))
    dx = (BW - 24) / 20
    for b in range(n):
        for r in (0, 1):
            u, z = (b - (n - 1) / 2) * (BW + 12), Z0 + BH * (r + 0.5) + 4 * r
            k.put(m @ frame((u, 0, z), 1)).label("sockets", BW, BH)
            k.put(m @ frame((u, 7, z), -1)).label("wires", BW, BH)
            k.put(m).slab(u - BW / 2 - 4, u + BW / 2 + 4, 0.4, 6.6, z - BH / 2 - 3, z + BH / 2 + 3, "gate")
            for c in range(20):
                v = u - BW / 2 + 12 + dx * (c + 0.5)
                for q in (0, 1):
                    zc = z - BH / 2 + 6 + 100 * q
                    if c in (0, 1, 18, 19):
                        if cards and (c + q) % 2:
                            k.slab(v - 6, v + 6, -30, 0, zc, zc + 42, "black", 1)
                            lead(k, v, -30, zc + 21, rnd)
                    elif cards and (b, r, c, q) != (*ONE, 1):
                        card(kc.put(m), v, zc, rnd.randrange(3))
            if not cards:
                k.slab(u - BW / 2 + 50, u + BW / 2 - 50, -78, -4, z - BH / 2 + 8, z + BH / 2 - 10, "pcb")
    k.put(m @ frame((0, 30.4, top - 12), -1)).label(f"name_{name.upper()}", 46, 9)
    k.put(m)
    for z in (180, top - 60):  # hinge
        k.put(m @ k.m.Translation((w + 10, 22, z))).tube([(7, -26), (7, 26)], "steel", "z", 10)
    k.put(m).slab(-w - 14, -w - 5, 8, 24, 400, 440, "black", 1)  # latch
    if name == "c":  # bus 1 and bus 2 on the hinge end
        for i in (0, 1):
            k.slab(w + 5, w + 16, -70 + 40 * i, -48 + 40 * i, 480, 520, "copper", 1)
    return [k.out(f"gate_{name}"), *([kc.out(f"cards_{name}")] if cards else [])]


def frame(p, s):
    """Face that looks to local -y (s = 1) or +y (s = -1)."""
    from bits import Matrix

    return Matrix(((s, 0, 0, p[0]), (0, 0, -s, p[1]), (0, 1, 0, p[2]), (0, 0, 0, 1)))


def card(k, x, z0, i):
    """Logic card on edge, 82 mm deep, square metal cans on it."""
    d, h, t = 82, 96, 0.8
    u0, v0, u1, v1 = k.rects[f"card_{i}"][0]
    n = k._add([(x + t, 0, z0), (x + t, 0, z0 + h), (x + t, -d, z0 + h), (x + t, -d, z0)])
    k.poly([n + 3, n + 2, n + 1, n], [(u1, v0), (u1, v1), (u0, v1), (u0, v0)])
    n = k._add([(x - t, 0, z0), (x - t, 0, z0 + h), (x - t, -d, z0 + h), (x - t, -d, z0)])
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u0, v1), (u1, v1), (u1, v0)])
    k.slab(x - 2.2, x + 2.2, -d - 5, -d, z0, z0 + h, "foil")


def lead(k, x, y, z, rnd):
    d = 6 + rnd.random() * 10
    k.cord(
        [(x, y, z), (x, y - 14, z - 4), (x - 2, y - d - 14, z - 30), (x - 2, y - d - 12, z - 44)], 3.4, "cable", 5, 2
    )


def one_card(arts, mat):
    k = W(arts, mat)
    (x, y), deg, n = PLACE["a"]
    spot(k, ((x, y), deg))
    b, r, c = ONE
    u, z = (b - (n - 1) / 2) * (BW + 12), Z0 + BH * (r + 0.5) + 4 * r
    card(k, u - BW / 2 + 12 + (BW - 24) / 20 * (c + 0.5), z - BH / 2 + 106, 1)
    return [k.out("logic_card")]


# --- diskette drive, own frame: slot at -y, middle x = 0, foot at z = 0; 216 x 360 x 250, the size is ESTIMATE


def drive(arts, mat, which, open_=False):
    """{part: objects}: body, cover with the clamp, diskette."""
    p = DRIVE[which]
    k = spot(W(arts, mat), p)
    m = k.m.copy()
    # cast base plate standing on edge, front bezel with the upright slot
    k.slab(-14, -4, -170, 176, 0, 250, "cast", 1)
    for x0, x1, z0, z1 in (
        (-104, 11, 0, 250),
        (20, 29, 0, 250),
        (11, 20, 0, 13),
        (11, 20, 230, 250),
    ):  # the slot stays open
        k.slab(x0, x1, -182, -170, z0, z1, "black")
    k.slab(-88, -40, -183.0, -182, 200, 214, "steel")
    k.put(m @ frame((-62, -183.1, 60), 1)).label("plate", 40, 30)
    k.put(m)
    k.slab(-104, -14, -170, -158, 0, 24, "cast")
    # large hub pulley, belt and motor on the left side of the plate
    k.put(m @ turned((-14, 10, 120)))
    k.tube([(14, 0), (14, 8), (68, 8), (70, 10), (70, 22), (68, 24), (20, 24), (20, 30), (6, 30)], "alu", "z", 28)
    k.put(m @ turned((-14, 128, 206)))
    k.tube([(46, 0), (46, 4)], "steel", "z", 16)
    k.tube([(14, 4), (14, 26), (6, 26), (6, 32)], "steel", "z", 14)
    k.put(m)
    belt(k, m)
    k.put(m @ turned((-4, 128, 206), 1))
    k.tube([(38, 0), (42, 4), (42, 66), (36, 72), (12, 74)], "motor", "z", 18)
    k.put(m)
    # stepper with its lead screw and the head carriage
    k.put(m @ turned((-4, 60, 40), 1)).tube([(26, 0), (27, 2), (27, 40), (25, 42)], "dark", "z", 16)
    k.put(m).slab(-3, 9, 26, 62, 96, 140, "alu", 1)
    k.slab(3, 9, -20, 26, 112, 124, "steel")
    k.slab(-4, 9, 40, 80, 60, 66, "steel")
    # logic card along the top left
    k.put(m)
    n = k._add([(-90, 170, 10), (-90, -150, 10), (-90, -150, 130), (-90, 170, 130)])
    u0, v0, u1, v1 = k.rects["driver"][0]
    k.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
    k.slab(-89.8, -88, -150, 170, 10, 130, "pcb")
    for y in (-130, 0, 150):
        k.slab(-88, -14, y - 4, y + 4, 24, 32, "steel")
    k.slab(-98, -90, 90, 160, 40, 70, "white", 1)
    # brackets at the top on which it hangs
    for s in (-150, 150):
        k.slab(-14, 60, s - 12, s + 12, 250, 254, "steel")
    out = {"body": [k.out("drive_body")]}
    k = W(arts, mat).put(m)
    k.slab(30, 104, -182, -170, 0, 250, "black", 1)
    k.slab(22, 32, -170, 28, 8, 242, "cast", 2)
    k.slab(22, 32, 27, 150, 86, 152, "cast", 2)  # the arm to the hinge, between motor and stepper
    k.slab(32, 44, -150, 22, 30, 40, "cast", 1), k.slab(32, 44, -150, 22, 206, 216, "cast", 1)
    k.put(m @ turned((32, 10, 120), 1)).tube([(30, 0), (30, 12), (24, 18), (10, 18)], "steel", "z", 20)
    k.put(m @ turned((22, 10, 120))).tube([(34, 0), (34, 1.6), (24, 1.6), (24, 4), (10, 5)], "bright", "z", 20)
    k.put(m)
    for y, z, h in ((-120, 24, 60), (-120, 166, 60), (-14, 16, 60), (-14, 166, 60)):
        k.slab(20.4, 22, y, y + 34, z, z + h, "black")
    k.slab(19, 22, -84, -52, 112, 128, "white", 0.5)
    k.slab(36, 60, -110, -70, 90, 150, "motor", 2)
    k.slab(60, 86, -196, -170, 104, 146, "bright", 2), k.slab(32, 60, -190, -182, 112, 138, "steel")
    out["cover"] = [k.out("clamp")]
    k = W(arts, mat).put(m @ turned((15, -72, 121), 1))
    k.slab(-101, 101, -101, 101, -1, 0.8, "black")
    k.label("diskette", 201, 201, 0, 0, 0.9)
    k.put(m @ turned((15, -72, 121))).label("diskette", 201, 201, 0, 0, 1.2)
    out["diskette"] = [k.out("floppy")]
    return out


def turned(p, s=-1):
    """Local z along x: s = -1 to the left, 1 to the right."""
    from bits import Matrix

    return Matrix(((0, 0, s, p[0]), (s, 0, 0, p[1]), (0, 1, 0, p[2]), (0, 0, 0, 1)))


def belt(k, m):
    """Flat belt round the pulleys of motor and hub, in the plane x = -34."""
    from bits import Matrix

    k.put(m @ Matrix(((0, 1, 0, -38), (1, 0, 0, 0), (0, 0, 1, 0), (0, 0, 0, 1))))
    keep = k.poly
    k.poly = lambda idx, col: keep(list(idx)[::-1], col)
    k.belt(0, 13, (10, 120, 70), (128, 206, 14), th=1.6, n=7)
    k.poly = keep
    k.put(m)


# --- fixed things


def fixed(arts, mat):
    """Supply under drive B, distribution plate, EMC enclosure with gate T, cables."""
    k = W(arts, mat)
    y0, y1 = -case.L10 + 60, case.BAY - 20
    ym = (y0 + y1) / 2
    k.slab(60, 690, y0, y1, 104, 110, "zinc")
    k.slab(420, 560, ym - 150, ym - 10, 110, 246, "motor", 2)  # transformer
    (
        k.slab(440, 540, ym - 176, ym - 150, 134, 222, "copper", 6),
        k.slab(440, 540, ym - 10, ym + 16, 134, 222, "copper", 6),
    )
    for i in range(3):
        for j in range(2):
            k.at(120 + 86 * i, ym - 90 + 96 * j).tube(
                [(37, 110), (38, 112), (38, 240), (34, 246)], "blue" if j else "can", "z", 14
            )
            k.at().slab(120 + 86 * i - 12, 120 + 86 * i - 6, ym - 94 + 96 * j, ym - 86 + 96 * j, 246, 256, "brass")
            k.slab(120 + 86 * i + 6, 120 + 86 * i + 12, ym - 94 + 96 * j, ym - 86 + 96 * j, 246, 256, "brass")
    k.slab(600, 680, ym - 150, ym + 120, 110, 230, "sheet", 1)
    for i in range(3):
        k.slab(680, 690, ym - 130 + 84 * i, ym - 80 + 84 * i, 140, 200, "black", 2)
        k.slab(690, 698, ym - 112 + 84 * i, ym - 98 + 84 * i, 160, 184, "white", 1)
    k.at(400, ym + 120, 110)
    k.strip(0, 0, 0, 10, leads=None)
    k.at()
    k.slab(DR[0] - 160, DR[0] + 170, y0 - 4, y1 + 4, 344, 350, "sheet")  # shelf of drive B
    for y in (y0 - 2, y1 - 4):
        k.slab(DR[0] - 160, DR[0] + 170, y, y + 6, 350, 368, "sheet")
    k.slab(1560, 1884, -420, -60, 312, 318, "sheet")  # and of drive A
    # distribution plate at the north end
    k.slab(420, 716, -54, -48, 130, 600, "sheet")
    for i in range(3):
        for j in range(4):
            k.slab(448 + 88 * i, 512 + 88 * i, -72, -54, 180 + 100 * j, 206 + 100 * j, "black", 1)
            k.cord(
                [
                    (480 + 88 * i, -72, 193 + 100 * j),
                    (480 + 88 * i, -110, 185 + 100 * j),
                    (470 + 80 * i, -130 - 8 * j, 120 + 60 * j),
                    (450 + 70 * i, -150 - 12 * j, 104),
                ],
                5.5,
                ("cable", "dark")[(i + j) % 2],
                5,
                2,
            )
    # EMC enclosure and gate T on it: positions 1 to 4, each with a side A and a side B
    x0, x1, yf = case.D + 30, case.EMC - 36, lay.KNEE11 + 60
    k.slab(x0, x1, yf, -44, 116, 560, "sheet", 2)
    for i in range(12):
        k.at(x0 + 16 + (i % 6) * (x1 - x0 - 32) / 5, -44, 548 if i < 6 else 128).tube(
            [(4, 0), (4, 2)], "bright", "y", 6
        )
    k.at()
    k.slab(x0 + 40, x1 - 60, -44, -42, 150, 520, "zinc", 1)
    k.slab(x0 + 10, x0 + 220, -330, -90, 560, 566, "zinc")
    for i in range(4):
        cx, cy = x0 + 62 + 104 * (i // 2), -146 - 122 * (i % 2)
        k.at()
        for s in (-1, 1):
            k.slab(cx + s * 22 - 14, cx + s * 22 + 14, cy - 48, cy + 48, 566, 590, "black", 1)
            k.slab(cx + s * 22 - 12, cx + s * 22 + 12, cy - 44, cy + 44, 590, 624, ("cable", "black")[s > 0], 2)
            k.cord(
                [
                    (cx + s * 22, cy, 624),
                    (cx + s * 22, cy - 6, 650),
                    (cx + 60, cy - 12 * i, 664 + 4 * i),
                    (cx + 240, -226 - 13 * i + 5 * s, 668),
                    (x1 + 60, -226 - 13 * i + 5 * s, 668),
                    (x1 + 330, -226 - 13 * i + 5 * s, 668),
                ],
                6.5,
                ("cable", "dark")[s > 0],
                5,
                2,
            )
        k.on((cx, cy - 54, 566.4), (1, 0, 0), (0, 1, 0)).label(f"t{i}", 24, 9)
    k.at()
    # cables to the drives, the displays and the keyboards
    k.cord(
        [(640, -160, 640), (640, -600, 655), (620, -940, 650), (600, -1010, 560), (640, -1120, 480), (560, -1150, 470)],
        7,
        "cable",
        7,
        3,
    )
    k.cord([(660, -160, 640), (664, -900, 660), (650, -1420, 660), (600, -1500, 664)], 6, "dark", 6, 3)
    k.cord(
        [(1480, -330, 660), (1540, -350, 640), (1560, -380, 420), (1600, -300, 330), (1690, -190, 380)],
        7,
        "cable",
        7,
        3,
    )
    for y in (-500, -800):
        k.slab(630, 676, y - 6, y + 6, 646, 674, "white", 2)
    return [k.out("inner_fixed")]


DR = DRIVE["b"][0]
