"""The works behind the deck and the covers of a 729, after figures 17 to 20 and 54 of the CE reference manual 223-6988. The figures give the
kind and the place of each unit; all sizes and colours are ESTIMATE."""

from machines import tape_ibm7094_case as case
from machines.ibm7094_kit import K

Y = case.DECK + 14


def clutch(arts, mat, cx, s):
    """Reel clutch: pulleys on the reel shaft, with the belts that drive it either way or hold it."""
    k = K(arts, mat)
    x, z = cx + s * 146, case.HUBS[2]
    k.at(x, 0, z).tube(
        [
            (24, Y),
            (24, Y + 14),
            (76, Y + 14),
            (76, Y + 52),
            (60, Y + 54),
            (60, Y + 62),
            (76, Y + 64),
            (76, Y + 104),
            (40, Y + 106),
            (40, Y + 128),
            (18, Y + 130),
            (18, Y + 176),
        ],
        "pulley",
        "y",
        28,
    )
    for d in (22, 38, 72, 88):
        k.tube([(77.5, Y + d), (77.5, Y + d + 9)], "belt", "y", 28)
    k.slab(-48, 48, Y + 136, Y + 142, -52, 52, "sheet")
    k.slab(-48, -42, Y + 108, Y + 136, -52, 52, "sheet")
    k.slab(-30, 30, Y + 112, Y + 132, 52, 74, "black", 2)
    for i in range(4):
        k.slab(-24 + 13 * i, -15 + 13 * i, Y + 114, Y + 130, 74, 80, "steel")
    k.at()
    return [k.out("clutch")]


def capstan(arts, mat, cx, s):
    k = K(arts, mat)
    k.at(cx + s * 157, 0, 1313).tube(
        [(12, Y), (12, Y + 20), (52, Y + 22), (56, Y + 30), (56, Y + 150), (50, Y + 160), (30, Y + 164)],
        "motor",
        "y",
        24,
    )
    k.slab(-22, 22, Y + 60, Y + 120, 54, 74, "sheet", 2)
    k.tube([(57.5, Y + 40), (57.5, Y + 46)], "steel", "y", 24)
    k.at()
    return [k.out("capstan")]


def rewind(arts, mat, cx):
    k = K(arts, mat)
    k.at(cx, 0, 1585).tube(
        [(20, Y + 40), (20, Y + 70), (44, Y + 72), (48, Y + 80), (48, Y + 210), (30, Y + 216)], "motor", "y", 24
    )
    k.tube([(28, Y + 46), (28, Y + 58)], "pulley", "y", 20)
    k.slab(-50, 50, Y + 90, Y + 200, 44, 52, "sheet")
    k.at()
    return [k.out("rewind")]


def fan(arts, mat, cx):
    """Circulating fan under the top cover."""
    k = K(arts, mat)
    k.at(cx, 60, 1660).tube([(150, 0), (150, 40), (142, 40), (142, 4)], "sheet", "z", 32)
    k.tube([(36, -34), (36, 30), (28, 36)], "motor", "z", 20)
    for i in range(6):
        k.at(cx, 60, 1678, rz=60 * i, rx=0)
        k.quad([(34, -30, -10), (138, -36, -12), (138, 30, 12), (34, 24, 10)], (*k.uv["pulley"], *k.uv["pulley"]))
        k.quad([(34, 24, 10), (138, 30, 12), (138, -36, -12), (34, -30, -10)], (*k.uv["pulley"], *k.uv["pulley"]))
    k.at(cx, 60, 1690)
    for a in (0, 90):
        k.slab(*((-150, 150, -8, 8) if a else (-8, 8, -150, 150)), 0, 6, "sheet")
    k.at()
    return [k.out("fan")]


def pumps(arts, mat, cx):
    """Two vacuum pumps, one behind the other, that draw the tape loops down."""
    out = []
    for i, y in enumerate((-120, 70)):
        k = K(arts, mat)
        k.at(cx + 246, y, 0).tube(
            [
                (60, 134),
                (76, 140),
                (76, 330),
                (70, 336),
                (70, 352),
                (76, 358),
                (76, 560),
                (62, 572),
                (62, 610),
                (34, 622),
                (34, 640),
            ],
            "motor",
            "z",
            28,
        )
        for z in (150, 320, 372, 545):
            k.tube([(78, z), (78, z + 8)], "steel" if z in (320, 372) else "motor", "z", 28)
        k.at(cx + 246, y, 230, ry=0).tube([(26, -128), (26, -70)], "black", "x", 16)
        k.at()
        out.append([k.out(f"pump_{i}")])
    return out


def supply(arts, mat, cx):
    """Rack of power supplies in the left side; the terminal boards face the cover."""
    k = K(arts, mat)
    k.at(cx)
    for y in (-196, 176):
        for x in (-336, -132):
            k.slab(x, x + 14, y, y + 20, 130, 790, "gate")
    for z in (130, 348, 566, 784):
        k.slab(-336, -118, -196, 196, z, z + 6, "gate")
    for i, z in enumerate((140, 358, 576)):
        for y in (-88, 84):
            k.on((cx - 334, y, z + 100), (0, -1, 0))
            k.slab(-78, 78, -98, 98, -3, -0.4, "sheet")
            k.label("terminals", 150, 192)
            k.at(cx)
        for y in (-140, -60):
            k.slab(-300, -200, y - 34, y + 34, z, z + 96, "copper" if i % 2 else "motor", 4)
            k.slab(-290, -210, y - 40, y + 40, z + 20, z + 76, "copper", 6)
        for j in range(3):
            k.at(cx - 270 + 55 * j, 60, z).tube([(24, 0), (24, 118), (20, 122)], "can", "z", 16)
            k.at(cx - 270 + 55 * j, 130, z).tube([(24, 0), (24, 118), (20, 122)], "can", "z", 16)
        k.at(cx)
    k.at()
    return [k.out("supply")]


def control_box(arts, mat, cx):
    """Motor control box with the circuit breakers, at the rear right."""
    k = K(arts, mat)
    k.at(cx)
    k.slab(120, 330, 210, 380, 360, 640, "sheet", 2)
    k.on((cx + 225, 380.4, 540), (-1, 0, 0))
    k.label("breakers", 180, 150)
    k.at(cx)
    for i in range(4):
        k.at(cx + 150 + 50 * i, 300, 360).tube([(16, -24), (16, 0)], "black", "z", 14)
    k.at()
    return [k.out("control_box")]


def logic(arts, mat, cx):
    """Rear logic gate with its plug-in cards."""
    k = K(arts, mat)
    k.at(cx)
    x0, x1, z0, z1, y0, y1 = -330, 110, 1010, 1470, 226, 346
    for a, b, c, d in (
        (x0, x1, z0, z0 + 18),
        (x0, x1, z1 - 18, z1),
        (x0, x0 + 18, z0 + 18, z1 - 18),
        (x1 - 18, x1, z0 + 18, z1 - 18),
    ):
        k.slab(a, b, y0, y1, c, d, "gate")
    k.on((cx + (x0 + x1) / 2, y0 + 8, (z0 + z1) / 2))
    k.label("logic", x1 - x0 - 36, z1 - z0 - 36)
    k.on((cx + (x0 + x1) / 2, y1 - 8, (z0 + z1) / 2), (-1, 0, 0))
    k.label("logic", x1 - x0 - 36, z1 - z0 - 36)
    k.at()
    return [k.out("logic")]


def preamp(arts, mat, cx):
    """Read preamplifier cards behind the blue cover."""
    k = K(arts, mat)
    y = case.DECK
    k.slab(cx - 88, cx + 88, y - 42, y - 1, 660, 1120, "gate")
    k.on((cx, y - 42.4, 890))
    k.label("preamp", 170, 440)
    k.at()
    return [k.out("preamp")]
