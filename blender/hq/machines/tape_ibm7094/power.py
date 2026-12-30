"""Lower half of a 729: power supplies, motor control box and AC raceway.
After figures 18 to 20, 32, 54 and 98 of the CE manual 223-6988 and colour photos of units in a museum. x runs from the middle of the unit."""

from machines.ibm7094.wire import W

SX0, SX1, SY0, SY1 = -336, -132, -234, 64  # rack of the supplies
BY0, BY1, BZ0, BZ1 = 126, 336, 504, 679  # motor control box


def side(k, cx, y, z, up=(0, 0, 1)):
    """Frame of the left face: local x to the front (-Y)."""
    return k.on((cx + SX0 + 26, y, z), (0, -1, 0), up)


def transformer(k, x, y, z, w, d, h):
    """Laminated core with its winding, standing on z."""
    for s in (-1, 1):
        k.slab(x - w / 2, x + w / 2, *sorted((y + s * d * 0.5, y + s * d * 0.3)), z, z + h, "dark", 1)
        k.slab(
            x - w * 0.42, x + w * 0.42, *sorted((y + s * d * 0.5, y + s * d * 0.51)), z + h * 0.1, z + h * 0.9, "steel"
        )
    k.slab(x - w / 2, x + w / 2, y - d * 0.3, y + d * 0.3, z, z + h * 0.2, "dark")
    k.slab(x - w / 2, x + w / 2, y - d * 0.3, y + d * 0.3, z + h * 0.8, z + h, "dark")
    k.slab(x - w * 0.56, x + w * 0.56, y - d * 0.34, y + d * 0.34, z + h * 0.22, z + h * 0.78, "copper", 4)
    for sx in (-1, 1):
        for sy in (-1, 1):
            k.slab(
                x + sx * w * 0.4 - 4,
                x + sx * w * 0.4 + 4,
                y + sy * d * 0.4 - 4,
                y + sy * d * 0.4 + 4,
                z + h,
                z + h + 5,
                "bright",
                1,
            )


def supply(arts, mat, cx):
    """Three shelves; the terminal blocks look to the left side of the unit."""
    k = W(arts, mat)
    k.cx = cx
    k.at(cx)
    for y in (SY0, SY1 - 3):
        k.slab(SX0, SX1, y, y + 3, 130, 783, "sheet")
    for z in (130, 348, 566, 776):
        k.slab(SX0, SX1, SY0 + 3, SY1 - 3, z, z + 4, "sheet")
        k.slab(SX0, SX0 + 3, SY0 + 3, SY1 - 3, z - 14 if z > 700 else z + 4, z if z > 700 else z + 16, "sheet")
        for y in (SY0 + 22, SY1 - 22):
            k.on((cx + SX0, y, z + (-7 if z > 700 else 10)), (0, -1, 0)).screw(0, 0, 0.2, 4.6)
            k.at(cx)
    top(k, cx)
    middle(k, cx)
    k.at(cx)
    for i in range(3):  # filter capacitors of each shelf, seen from the inner side
        for z in (570, 352):
            k.at(cx - 158, -170 + 62 * i, z).tube(
                [(24, 0), (25, 2), (25, 150), (23, 152), (23, 149), (4, 149), (4, 158)],
                "can" if i % 2 else "blue",
                "z",
                22,
            )
            k.at(cx - 158, -170 + 62 * i, z).slab(-12, 12, -4, 4, 149, 156, "bright", 1)
    k.at(cx)
    return [k.out("supply")]


def supply_low(arts, mat, cx):
    """What stands on the lowest shelf."""
    k = W(arts, mat)
    k.at(cx)
    bottom(k, cx)
    return [k.out("supply_low")]


def block(k, cx, y, z, n, pitch, wide, back):
    """Upright terminal block with leads that curve to the back."""
    k.on((cx + SX0 + 26, y, z), (0, 0, 1), (0, 1, 0))
    rows = k.strip(0, 0, 0, n, pitch, wide)
    tones = ("white", "white", "yellow", "white", "black", "red", "white")
    for s, row in zip((-1, 1), rows, strict=True):
        for i, (u, v, w) in enumerate(row):
            k.cord(
                [(u, v, w), (u + 1, v + s * 6, w - 2), (u + 3, v + s * 9, w - 14), (u + 2, v + s * 4, -back)],
                1.7,
                tones[(i * 3 + (s > 0)) % 7],
                4,
                2,
            )
    k.at(cx)


def top(k, cx):
    for y in (13, -58):
        block(k, cx, y, 672, 10, 17, 32, 50)
        k.slab(SX0 + 4, SX0 + 26, y - 18, y + 18, 570, 584, "sheet")
    transformer(k, -262, -156, 572, 84, 84, 120)
    for i in range(6):  # laced bundles over the top
        k.cord(
            [
                (SX0 + 24 + 3 * i, 54 - 2 * i, 640),
                (SX0 + 18, 50 - 2 * i, 726),
                (SX0 + 16 + 2 * i, 24, 752 + 2 * i),
                (SX0 + 18, -50, 748 + 3 * i),
                (SX0 + 16, -120, 752 + 2 * i),
                (SX0 + 20 + 2 * i, -206 + 2 * i, 736),
                (SX0 + 24, -218 + 3 * i, 660),
                (SX0 + 34, -200, 590),
            ],
            2.6,
            "white",
            5,
        )
    for y, z in ((-120, 754), (-20, 754), (-215, 700)):
        k.slab(SX0 + 10, SX0 + 34, y - 6, y + 6, z - 8, z + 16, "white", 2)


def middle(k, cx):
    for y in (2, -52):
        block(k, cx, y, 448, 12, 14, 30, 50)
        k.slab(SX0 + 4, SX0 + 26, y - 16, y + 16, 352, 368, "sheet")
    for y in (-118, -188):
        k.slab(SX0 + 12, SX0 + 60, y - 31, y + 31, 402, 502, "paint", 0)
        side(k, cx, y, 452).label("regulator", 62, 100, 0, 0, 14.4)
        for i in range(4):
            k.at(cx + SX0 + 11.6, y + 20 - 13.3 * i, 426).tube([(4.4, 0), (4, -4)], "steel", "x", 12)
        k.at(cx)
        k.slab(SX0 + 10, SX0 + 80, y - 31, y + 31, 354, 394, "sheet", 1)
    k.slab(SX0 + 24, SX0 + 27, -222, -86, 506, 562, "black")
    for z in (520, 548):
        k.at(cx + SX0 + 24, -152, z).tube([(8, 0), (8, -4), (5, -5), (5, -14), (3, -15)], "bright", "x", 14)
        for y in (-96, -212):
            k.on((cx + SX0 + 24, y, z), (0, -1, 0)).screw(0, 0, 0, 3.6)
    k.at(cx)
    k.cord([(SX0 + 12, -152, 548), (SX0 + 4, -136, 540), (SX0 + 6, -128, 516), (SX0 + 14, -120, 496)], 1.8, "yellow")
    k.cord([(SX0 + 12, -152, 520), (SX0 + 4, -170, 530), (SX0 + 6, -186, 516), (SX0 + 14, -190, 496)], 1.8, "yellow")


def bottom(k, cx):
    k.on((cx + SX0 + 40, -34, 216), (0, -1, 0))
    rows = k.strip(0, 0, 0, 14, 12.4, 40)
    for i, (u, v, w) in enumerate(rows[1]):
        k.cord(
            [(u, v, w), (u + 4, v + 22, w + 4), (u + 16, v + 50, w - 24), (u + 20, v + 40, w - 60)], 2.2, "black", 4, 3
        )
    for i, (u, v, w) in enumerate(rows[0]):
        if i % 2 == 0:
            k.cord(
                [
                    (u, v, w),
                    (u + 2, v - 16, w + 2),
                    (u + 24, v - 30, w),
                    (90, v - 28, w - 2),
                    (128 + i, v - 14, w - 4),
                    (148, v + 30, w - 10),
                    (132, v + 70, w - 14),
                ],
                2.4,
                "white",
                4,
                3,
            )
    k.at(cx)
    k.slab(SX0 + 6, SX0 + 40, -128, 60, 190, 200, "sheet")
    transformer(k, -222, -104, 134, 130, 150, 190)
    k.at(cx - 228, 20, 134).tube([(30, 0), (30, 120), (27, 122)], "can", "z", 20)
    k.at(cx)
    for z in (300, 240):
        k.slab(SX0 + 26, SX0 + 48, -204, -182, z - 5, z + 5, "tie", 1)


# --- motor control box ------------------------------------------------------------------------------------------------------------------


def control_box(arts, mat, cx):
    k = W(arts, mat)
    k.at(cx)
    x0, x1 = -309, 309
    k.slab(x0, x1, BY0, BY1 - 4, BZ0, BZ0 + 3, "paint")
    for x in (x0, x1 - 3):
        k.slab(x, x + 3, BY0, BY1 - 4, BZ0 + 3, BZ1, "paint")
    k.slab(x0 + 3, x1 - 3, BY0, BY0 + 3, BZ0 + 3, BZ1, "paint")
    k.on((cx, BY0 + 3.2, (BZ0 + BZ1) / 2), (-1, 0, 0)).label("holes", 600, 168)
    k.at(cx)
    for i in range(12):
        k.relay(-262 + 47 * i, 228, BZ0 + 6, 40, 62, 96)
    k.slab(x0 + 14, x1 - 14, 190, 264, BZ0 + 3, BZ0 + 6, "steel")
    # terminal blocks and white power resistors on the far wall
    for x, n in ((226, 12), (60, 10), (-214, 12)):
        k.on((cx + x, BY0 + 6, 622), (-1, 0, 0))
        rows = k.strip(0, 0, 0, n, 12, 32, (None, "red"))
        for s, row in zip((-1, 1), rows, strict=True):
            for i, (u, v, w) in enumerate(row):
                k.cord(
                    [(u, v - s * 6, w), (u, v + s * 6, w + 8), (u + 6, v + s * 4 - 12, w + 20), (u * 0.8, -74, w + 10)],
                    1.4,
                    ("white", "yellow", "black", "white", "red")[(i + (s > 0) * 2) % 5],
                    4,
                    2,
                )
        k.at(cx)
    for i, z in enumerate((560, 588, 616, 644)):
        k.at(cx - 74, BY0 + 26, z).tube([(4, -62), (4, -56), (11, -55), (11, 55), (4, 56), (4, 62)], "white", "x", 16)
    k.at(cx)
    for x in (-134, -14):
        k.slab(x - 2, x + 2, BY0 + 3, BY0 + 40, 548, 656, "steel")
    k.loom(
        [(280, 180, 530), (180, 184, 536), (0, 176, 532), (-180, 184, 536), (-290, 178, 530)],
        ("yellow", "white", "black", "yellow", "red", "white"),
        2,
        4,
        (0, 0.5, 1),
        4,
        ties=(1, 2, 3),
    )
    for i in range(12):  # from the loom up to the springs
        x = -262 + 47 * i
        k.loom(
            [(x + 12, 184, 540), (x + 16, 186, 590), (x + 6, 194, 604)],
            ("yellow", "white", "yellow", "black"),
            1.2,
            7,
            per=2,
        )
    k.cord([(270, 178, 530), (288, 176, 520), (290, 170, 480), (288, 170, 430)], 9, "cable", 9)
    k.at(cx)
    return [k.out("control_box")]


def box_cover(arts, mat, cx):
    """Front of the control box: hinged at its foot, with the AC circuit protectors and two controls."""
    k = W(arts, mat)
    k.at(cx)
    k.slab(-309, 309, BY1 - 3.6, BY1, BZ0 + 8, BZ1, "paint")
    k.on((cx, BY1, (BZ0 + 8 + BZ1) / 2), (-1, 0, 0))
    k.label("front", 618, 167, 0, 0, 0.3)
    for i in range(11):
        x = -19 + 24.4 * i
        k.slab(x - 10, x + 10, 14, 32, 0.3, 4, "black", 1)
        k.slab(x - 3, x + 3, 19, 25, 4, 15, "black", 1)
        k.slab(x - 10, x + 10, 8, 40, -56, -4, "black", 2)  # body behind the sheet
        for z in (13, 35):
            k.slab(x - 3, x + 3, z - 3, z + 3, -61, -56, "brass")
        k.cord(
            [(x, 35, -60), (x + 2, 46, -64), (x + 12, 40, -67), (x + 22, 20, -65), (x + 24, 14, -60)],
            1.8,
            "white",
            4,
            3,
        )
        k.cord(
            [(x, 13, -60), (x - 2, 0, -66), (x + 6, -14, -56), (x + 20, -18, -44)],
            1.8,
            ("black", "yellow")[i % 2],
            4,
            3,
        )
    for x in (-144, -78):
        k.on((cx - x, BY1, (BZ0 + 8 + BZ1) / 2 + 20), (-1, 0, 0))
        k.tube([(11, 0.4), (10, 4), (4, 5)], "black", "z", 20)
        k.slab(-3.5, 3.5, -15, 15, 4, 13, "black", 2)
        k.tube([(20, -40), (22, -38), (22, -16), (20, -14), (5, -13), (5, -3.6)], "phenol", "z", 20)
        k.on((cx, BY1, (BZ0 + 8 + BZ1) / 2), (-1, 0, 0))
    k.loom(
        [(-280, -30, -20), (-120, -34, -22), (60, -30, -30), (250, -24, -34), (290, -40, -30)],
        ("black", "yellow", "white", "black", "yellow"),
        1.8,
        3.8,
        (0, 1, 0),
        ties=(1, 2, 3),
    )
    for x in range(-280, 300, 56):
        k.at(cx + x, BY1 - 1, BZ0 + 5).tube([(3, -22), (3, 22)], "steel", "x", 8)
    k.at(cx)
    return [k.out("box_cover")]


def raceway(arts, mat, cx):
    """Long box with a socket for every motor."""
    k = W(arts, mat)
    k.at(cx)
    k.slab(-112, 308, 62, 116, 700, 778, "paint", 1)
    k.on((cx + 98, 116, 739), (-1, 0, 0)).label("raceway", 420, 78, 0, 0, 0.3)
    k.at(cx)
    for i in range(6):
        x = 268 - 62 * i
        k.at(cx + x, 90, 0).tube(
            [(15, 778), (15, 782), (17, 783), (17, 808), (12, 812), (7, 814), (7, 824)], "motor", "z", 14
        )
        k.at(cx)
        k.cord(
            [(x, 90, 820), (x + 4, 88, 850), (x + (-1) ** i * 26, 70, 886), (x + (-1) ** i * 34, 30, 900)],
            4,
            "black",
            7,
        )
    for i in range(3):
        k.at(cx - 112, 76 + 14 * i, 728).tube([(6, 0), (6, -10), (4, -12)], "motor", "x", 10)
        k.at(cx)
        k.cord([(-121, 76 + 14 * i, 728), (-126, 80 + 12 * i, 716), (-124, 84 + 10 * i, 690)], 3.4, "black", 6)
    return [k.out("raceway")]
