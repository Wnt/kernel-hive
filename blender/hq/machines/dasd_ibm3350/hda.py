"""Head disk assembly of the 3350: eight 14 in disks under a smoke-coloured cover, round in front, square behind.

After photos commons-3350b and commons-3350 and the figures of the maintenance manual (HDA 708, 710). Its own frame: spindle at 0, 0, foot at 0.
"""

import math

from machines.ibm7094.kit import K

R = 205
BACK = 228  # the box behind the disks ends here
TOP = 163


def dee(r, back, z, n=28):
    """Outline from above: half a circle in front, straight sides to the rear."""
    pts = [(r * math.cos(math.pi * (1 + i / n)), r * math.sin(math.pi * (1 + i / n)), z) for i in range(n + 1)]
    return [*pts, (r, back, z), (-r, back, z)]


def skin(k, loops, col, cap=False):
    ids = [k._add(q) for q in loops]
    n = len(loops[0])
    for a, b in zip(ids, ids[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], col)
    if cap:
        k.poly([ids[-1] + i for i in range(n)], col)
    return ids


def solid(k, x, y, z, n=40):
    """Rim, disks, hub, rear box."""
    k.at(x, y, z)
    skin(
        k,
        [dee(196, 90, 0), dee(200, 90, 4), dee(200, 90, 27), dee(R + 3, 90, 29), dee(R + 3, 90, 34), dee(190, 90, 34)],
        "gloss",
        True,
    )
    for i in range(9):  # slots of the foot
        t = math.pi * (1 + (i + 0.5) / 9)
        c, s = math.cos(t), math.sin(t)
        k.on((x + 200.6 * c, y + 200.6 * s, z + 15), (-s, c, 0))
        k.slab(-17, 17, -3.5, 3.5, 0, 1.2, "steel")
        k.slab(-15, 15, -1.8, 1.8, 1.2, 1.4, "void", floor=False)
    k.at(x, y, z)
    for i in range(8):
        h = 40 + 12.7 * i
        k.tube([(177.8, h, "disk"), (177.8, h + 1.9)], "diskface", "z", n)
        k.tube([(84, h + 1.9), (84, h + 12.7)], "bar", "z", 20)
    k.tube([(84, 142), (66, 145), (24, 150)], "cast", "z", 20)
    k.tube([(28, 160), (28, 166), (16, 166), (16, 156)], "steel", "z", 20)
    k.tube([(118, -4), (118, 0)], "cast", "z", 24)
    k.tube([(46, -34), (46, -4)], "steel", "z", 20)  # belt pulley below
    # the box of the carriage and heads
    k.ex(((92, 2), (BACK, 2), (BACK, TOP + 7), (196, TOP + 7), (150, 146), (92, 144)), -172, 172, "gloss")
    k.slab(-150, 150, 160, 190, 152, 158, "bright", 3)
    k.slab(-172, 172, BACK, BACK + 5, 10, 150, "cast")
    k.on((x, y + BACK + 5, z + 78), (-1, 0, 0)).tube([(52, 0), (52, 3)], "void", "z", 24)
    k.at()


def cover(k, x, y, z):
    """The clear parts: side band, top, and the flat cone with its hub ring."""
    k.at(x, y, z)
    skin(k, [dee(R, 92, 34), dee(R, 92, 134), dee(R - 3, 92, 141), dee(R - 10, 92, 144)], "smoke", True)
    k.tube([(R - 16, 144.2), (28, 162)], "smoke", "z", 40)
    k.at()


def label(k, x, y, z, name="native", mid=-50, w=88, h=28):
    """Black plate wrapped round the front of the cover."""
    k.at(x, y, z)
    u0, v0, u1, v1 = k.rects[name][0]
    r, q = R + 0.8, 6
    for i in range(q):
        t = [-math.pi / 2 + (mid - w / 2 + w * j / q) / r for j in (i, i + 1)]
        u = [u0 + (u1 - u0) * j / q for j in (i, i + 1)]
        p = [(r * math.cos(t[a]), r * math.sin(t[a]), b) for a, b in ((0, 36), (1, 36), (1, 36 + h), (0, 36 + h))]
        a = k._add(p)
        k.poly([a, a + 1, a + 2, a + 3], [(u[0], v0), (u[1], v0), (u[1], v1), (u[0], v1)])
    k.at()


def build(arts, mat, glass, x, y, z, name):
    k = K(arts, mat)
    solid(k, x, y, z)
    label(k, x, y, z)
    c = K({"flat": arts["clear"], "rects": {}}, glass)
    cover(c, x, y, z)
    return [k.out(f"{name}_works"), c.out(f"bits_{name}_cover")]
