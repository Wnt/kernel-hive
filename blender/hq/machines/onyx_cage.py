"""Card cages of the Onyx rack without their boards: midplane, rails, guides, floors; air baffles and power boards.
Sources: onyx.sources.md, "Inside". y is the DEPTH from the front of the doors."""

from machines import onyx_layout as lay
from machines.onyx_boards import FRONT, kit
from machines.onyx_shape import slab


def midplane(m, arts):
    """Board in the middle of the rack that takes boards from both sides."""
    k = kit(arts)
    y0, y1, x, z0, z1 = *lay.MID, 215, 757, 1149
    k.picture([(-x, y0, z0), (x, y0, z0), (x, y0, z1), (-x, y0, z1)], "mid_front")
    k.picture([(x, y1, z0), (-x, y1, z0), (-x, y1, z1), (x, y1, z1)], "mid_rear")
    for x0, x1, a, b in ((-x, x, z0, z0), (-x, x, z1, z1)):
        n = k._add([(x0, y0, a), (x1, y0, a), (x1, y1, b), (x0, y1, b)])
        k.poly([n, n + 1, n + 2, n + 3][:: (-1 if a == z0 else 1)], "pcbg")
    z = lay.BOARD_Z
    for q in (*(lay.slot_x(n) for n in (2, 4, 6, 8, 10)), *lay.POWER_X):
        for a, b in lay.SEGMENTS:
            k.picture(
                [
                    (q - 7, y0 - 0.7, z + a),
                    (q + 7, y0 - 0.7, z + a),
                    (q + 7, y0 - 0.7, z + b),
                    (q - 7, y0 - 0.7, z + b),
                ],
                "din",
            )
    for n in (*range(1, 12, 2), *range(12, 22)):
        q = lay.slot_x(n)
        for a, b in lay.SEGMENTS:
            k.picture(
                [
                    (q + 7, y1 + 0.7, z + a),
                    (q - 7, y1 + 0.7, z + a),
                    (q - 7, y1 + 0.7, z + b),
                    (q + 7, y1 + 0.7, z + b),
                ],
                "din",
            )
    return [k.make("bits_midplane", m["inside"])]


def rails(m, arts):
    """Rails at the mouth of each cage, card guides above and below, and what else is bare sheet."""
    k = kit(arts)
    spots = [lay.slot_x(n) for n in (2, 4, 6, 8, 10)] + list(lay.POWER_X)
    rear = [lay.slot_x(n) for n in (*range(1, 12, 2), *range(12, 22))]
    for xs, a, b, front in ((spots, 206, 640, True), (rear, 658, 1080, False)):
        for x in xs:
            k.block(x - 2.5, x + 2.5, a, b, 760, 766, "black")
            k.block(x - 2.5, x + 2.5, a, b, 1137, 1142, "black")
        y0, y1 = (196, 206) if front else (1080, 1090)
        k.block(-219, 219, y0, y1, 750, 762, "zinc")
        k.block(-219, 219, y0, y1, 1141, 1156, "zinc")
        s = -1 if front else 1
        y = y0 if front else y1
        for x in (-184, 184):  # adjusting plates at the ends of the lower rail
            k.block(x - 32, x + 32, *sorted((y, y + s * 1.6)), 751, 760, "plate")
            for q in (-18, 18):
                k.at(x + q, y + s * 1.6, 755.5, rx=90 if s < 0 else -90).screw(2.6, 0, 1.4)
        for x in (-1, 1):  # thin contact springs in their slots near the mouth, upper and lower
            q = y - s * 22
            for z0, z1 in ((1078, 1126), (782, 822)):
                k.block(*sorted((x * 228.6, x * 227.6)), q - 6, q + 6, z0 - 4, z1 + 4, "void")
                k.block(*sorted((x * 227.6, x * 226)), q - 2, q + 3, z0, z1, "contact")
        a, b = (234, 645) if front else (654, 1097)
        for x in (-228.7, 228.7):  # sides of the cage: grey-green sheet with rivets
            c0, u = ((x, a, 758), (0, b - a, 0)) if x < 0 else ((x, b, 758), (0, a - b, 0))
            k.tiled(c0, u, (0, 0, 383), 2, 1, "sidewall")
    # cage 3 stays empty: two pairs of comb rails and a small backplane
    for ys, z in (((920, 837), 206), ((960, 877), 588)):  # depths measured in the photo from the width of each rail
        for y in ys:
            k.block(-214, 214, y - 5, y + 5, z, z + 8, "zinc")
            for i in range(20):
                k.block(
                    -206 + i * 21.2,
                    -194 + i * 21.2,
                    y - 6,
                    y + 6,
                    z + (8 if z < 400 else -5),
                    z + (13 if z < 400 else 0),
                    "grey",
                    False,
                )
    x0, x1, z0, z1, y = -110, 40, 369, 600, 652.4
    k.block(x0, x1, 650, y, z0, z1, "pcbg")
    k.picture([(x1, y + 0.1, z0), (x0, y + 0.1, z0), (x0, y + 0.1, z1), (x1, y + 0.1, z1)], "vme_plane")
    k.block(-228, 228, 650.1, 650.4, 203, 602, "zinclight", False)  # bright rear wall
    k.tiled((-227, 654, 201.6), (454, 0, 0), (0, 443, 0), 4, 4, "meshd")
    k.block(-46, -24, y, y + 11, 409, 598, "chip")
    k.block(-37, -33, y + 11, y + 11.2, 414, 592, "void")
    out = [k.make("bits_rails", m["inside"])]
    k2 = m["meshk"]
    for y0, y1, z in ((206, 646, 749), (653, 1080, 749), (653, 1098, 201)):  # pierced floors: the air comes from below
        out.append(slab("cage_floor", -228, 228, y0, y1, z - 1, z, k2))
    return out


def wall(m, geo):
    """The sheet between the cages, open where the midplane sits."""
    ob = slab("cage_wall", -228, 228, 648.1, 650, 195, 1486, m["grey"])
    geo.cut(ob, [slab("c", -213, 213, 640, 660, 759, 1147, None)])
    return [ob]


def box_black(k, x0, x1, a0, a1, z0, z1, col="carrier"):
    k.block(x0, x1, a0, a1, z0, z1, col)


def baffles(m, arts, slots=(2, 4, 6, 8)):
    """Black boxes in empty slots of cage 1, each with its two labels."""
    k = kit(arts)
    z = lay.BOARD_Z
    for n in slots:
        baffle(k, lay.slot_x(n), 1, lay.FRONT_EDGE, z)
    return [k.make("bits_baffles", m["inside"])]


def baffle(k, x, s, y, z):
    """s 1: seen from the front, in cage 1; -1: from the rear, in cage 2. The box lies on the component side."""
    far = 635.0 if s > 0 else y - 400  # those of cage 1 reach on to the midplane, ESTIMATE
    a, b = sorted((x + s * 1, x + s * 27))
    c, d = sorted((y + s * 5, far))
    k.block(a, b, c, d, z + 6, z + 340, "carrier")
    k.block(a + 3, b - 3, c + 3, d - 3, z + 340, z + 350, "carrier")
    k.block(*sorted((x - s * 1.5, x + s * 1)), *sorted((y, far)), z, z + lay.H, "carrier")
    q = y + s * 4.9
    m = x + s * 14  # both labels are read from top to bottom
    k.picture(
        [(m - s * 9.2, q, z + 218), (m - s * 9.2, q, z + 98), (m + s * 9.2, q, z + 98), (m + s * 9.2, q, z + 218)],
        "caution",
    )
    k.picture(
        [(m - s * 5.5, q, z + 316), (m - s * 5.5, q, z + 262), (m + s * 5.5, q, z + 262), (m + s * 5.5, q, z + 316)],
        "tag",
    )
    for h0, h1 in ((lay.H - 44, lay.H - 2), (2, 20)):
        k.block(x - 4.5, x + 4.5, *sorted((y - s * 11, y - s * 3)), z + h0, z + h1, "ivory")


def rear_baffles(m, arts, slots=(3, 7, 19)):
    k = kit(arts)
    for n in slots:
        baffle(k, lay.slot_x(n), -1, lay.REAR_EDGE, lay.BOARD_Z)
    return [k.make("bits_rear_baffles", m["inside"])]


def power_boards(m, arts):
    """Carriers of the system controller and of the three power boards: black sheet with a block of foam against the next slot.
    The converters inside them show in no photo of the rack and are not made."""
    out = []
    for x in lay.POWER_X:
        k = kit(arts, (x, lay.FRONT_EDGE, lay.BOARD_Z), FRONT)
        k.block(0, 440, 0, lay.H, -13, -1, "carrier")
        k.block(0, 9, 4, lay.H - 4, -13, 7, "carrier")
        k.block(9, 424, 8, 276, -1, 14, "black", False)
        k.picture([(9, 8, 14.1), (424, 8, 14.1), (424, 276, 14.1), (9, 276, 14.1)], "foam")
        for h0, h1 in lay.SEGMENTS:
            k.block(440, 450.4, h0, h1, -7, 6, "cream")
        for h0, h1 in ((lay.H - 44, lay.H - 2), (2, 24)):
            k.block(-11, -2, h0, h1, -6, 3, "ivory")
        out.append(k.make("bits_power", m["inside"]))
    return out
