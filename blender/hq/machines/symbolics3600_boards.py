"""The seven cards of the Symbolics 3600 with their chips. The Data Path card follows its photo (cca-symbolics-data-patht.jpg) column by
column; of the memory cards only the rows of chips with yellow capacitors between them are seen past the card edges
(cca-symbolics-3600-boards.jpg). The other four are ESTIMATES in the manner of the Data Path card. Components look to the right (+X)."""

import geo

from machines import symbolics3600_layout as lay
from machines.symbolics3600_inside import card_front
from machines.symbolics3600_shape import slab

K = 0.3837  # mm to a pixel of the photo, by the height of the card
CHIP = (58, 27)


def blocks(name, items, mats):
    """Many small boxes, open behind, in one object. items: (x0, x1, y0, y1, z0, z1, material index)."""
    bm = geo.bmesh.new()
    for x0, x1, y0, y1, z0, z1, k in items:
        v = [bm.verts.new((x, y, z)) for x in (x0, x1) for y, z in ((y0, z0), (y1, z0), (y1, z1), (y0, z1))]
        for q in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([v[i] for i in q]).material_index = k
    bm.normal_update()
    me = geo.bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    for c in mats:
        me.materials.append(c)
    ob = geo.bpy.data.objects.new(name, me)
    geo.bpy.context.collection.objects.link(ob)
    return ob


COLOURS = ("cap", "white", "maroon", "yellow", "wblue", "labelgrey", "pcb", "tan")


def col(u, v0, v1, n, w=CHIP[0], h=CHIP[1], k=0, t=3.6):
    """`n` chips in a column of the photo, middles from v0 to v1."""
    step = (v1 - v0) / (n - 1) if n > 1 else 0
    return [(u, v0 + step * i, w, h, k, t) for i in range(n)]


DATA_PATH = [
    (260, 148, 226, 66, 4, 5.0), (260, 147, 216, 58, 2, 5.6), (281, 139, 88, 26, 7, 5.8),  # the gate array in its blue socket
    *col(217, 207, 207, 1, 70), *col(293, 207, 207, 1, 68), *col(302, 240, 273, 2, 50), *col(310, 308, 308, 1, 70), *col(320, 376, 376, 1, 72), *col(174, 273, 1194, 28),
    *col(427, 106, 446, 11, 70, 28, 1, 4.0), *col(520, 145, 446, 10, 86), *col(514, 106, 106, 1, 58, 26, 1, 4.0), *col(512, 485, 485, 1, 70), *col(617, 110, 484, 12, 70), *col(700, 112, 180, 3, 62), *col(735, 213, 313, 4, 66), *col(757, 349, 485, 5, 58),
    *col(770, 113, 180, 3, 74), *col(846, 113, 453, 11, 66), *col(919, 113, 180, 3, 70), *col(926, 318, 382, 3, 70), *col(926, 415, 415, 1, 50, 26, 1, 4.0), *col(926, 453, 488, 2, 56), *col(1003, 118, 182, 3, 78, 24, 2), *col(1003, 215, 285, 2, 74), *col(1003, 250, 250, 1, 78, 24, 2),
    *col(1003, 318, 384, 2, 78, 24, 2), *col(1003, 352, 418, 2, 70), *col(1060, 132, 370, 7, 52, 15, 5), *col(997, 488, 523, 2), *col(1062, 456, 456, 1, 54, 24, 1, 4.0), *col(1062, 491, 663, 6, 54),
    *col(320, 535, 627, 2, 48, 86, 0, 5.0), *col(376, 535, 627, 2, 48, 86, 0, 5.0), *col(319, 537, 629, 2, 14, 44, 1, 5.3), *col(374, 537, 629, 2, 14, 44, 1, 5.3), *col(437, 549, 656, 4, 54), *col(500, 549, 621, 3, 50), *col(586, 611, 710, 2, 24, 92), *col(615, 611, 710, 2, 24, 92),
    *col(722, 588, 802, 7), *col(853, 555, 555, 1, 72), *col(930, 555, 555, 1, 72), *col(840, 592, 802, 7), *col(912, 628, 802, 6), *col(975, 592, 802, 7, 50), *col(1052, 696, 731, 2, 50, 24, 1, 4.0), *col(1055, 767, 802, 2, 62),
    *col(318, 690, 802, 4), *col(412, 690, 725, 2, 56, 24, 1, 4.0), *col(400, 762, 798, 2, 50), *col(498, 690, 762, 3, 48), *col(310, 867, 1121, 8), *col(371, 867, 1121, 8, 52), *col(460, 870, 1121, 8, 76), *col(217, 903, 973, 3), *col(235, 1084, 1119, 2, 54), *col(222, 1047, 1047, 1, 52),
    *col(208, 1159, 1194, 2, 76), *col(296, 1159, 1194, 2, 76), *col(372, 1159, 1194, 2), *col(456, 1159, 1194, 2, 76), *col(580, 870, 1200, 10, 66, 28, 2), *col(698, 872, 1200, 10, 74, 28, 2), *col(700, 872, 1200, 10, 30, 25, 3, 4.0), *col(816, 872, 1200, 10, 66),
    *col(890, 872, 1200, 10, 56), *col(966, 872, 1200, 10, 58), *col(1046, 875, 875, 1, 72), *col(1040, 911, 911, 1, 50), *col(1044, 946, 946, 1, 48, 22, 1, 4.0), *col(1050, 981, 1200, 7, 66), *col(382, 113, 273, 4, 10, 14, 3), *col(343, 463, 463, 1, 11, 22, 3), *col(585, 656, 756, 2, 20, 12, 3, 4.2), *col(612, 656, 756, 2, 20, 12, 3, 4.2),
]  # fmt: skip


def memory():
    """Rows of small chips with a yellow capacitor at each, and drivers at the two ends."""
    out = []
    for r in range(18):
        v = 118 + r * 61
        out += [(230 + c * 49, v, 40, 24, 0, 3.4) for c in range(17)] + [
            (230 + c * 49, v + 28, 18, 13, 3, 4.6) for c in range(17)
        ]
    return out + col(140, 130, 1180, 22, 54) + col(1078, 130, 1180, 22, 54)


def logic(plan):
    """Columns of chips after a plan: (first column, pitch, gaps {column: rows left free}, labelled chips, large ones)."""
    u0, pitch, free, white, large = plan
    out = []
    for c in range(int((1085 - u0) / pitch) + 1):
        for r in range(32):
            if r in free.get(c, ()) or (c, r) in white:
                continue
            out.append((u0 + c * pitch, 110 + r * 35.2, pitch - 22, 27, 0, 3.6))
    out += [(u0 + c * pitch, 110 + r * 35.2, pitch - 24, 28, 1, 4.0) for c, r in white]
    return out + [(u, v, w, h, k, 5.2) for u, v, w, h, k in large]


R = range
PLANS = {
    "io": (152, 84, {0: R(3, 9), 3: R(10, 16), 4: R(10, 16), 7: R(22, 27), 8: R(22, 27), 10: R(0, 5)}, [(2, r) for r in R(18, 24)], [(446, 530, 120, 84, 2), (446, 640, 120, 84, 0), (782, 965, 130, 78, 0), (782, 1045, 130, 60, 0)]),
    "fe": (152, 84, {1: R(4, 11), 2: R(4, 11), 6: R(14, 21), 7: R(14, 21), 9: R(3, 7)}, [(4, r) for r in R(4, 12)], [(278, 360, 150, 76, 2), (278, 450, 130, 60, 0), (698, 720, 150, 76, 2), (698, 810, 120, 60, 0)]),
    "mc": (160, 78, {5: R(8, 12), 8: R(20, 26)}, [(3, r) for r in R(6, 18)] + [(9, r) for r in R(6, 10)], [(550, 460, 60, 110, 0)]),
    "sq": (150, 80, {2: R(12, 18), 6: R(0, 4)}, [(1, r) for r in R(3, 14)] + [(5, r) for r in R(20, 28)], [(310, 640, 60, 170, 0)]),
}  # fmt: skip


def card(m, arts, name):
    """One card whole: board, metal strips, chips, connectors, and its front edge."""
    x = lay.CARDS[name]
    y0, y1 = lay.CARD_Y
    z0, z1 = lay.CARD_Z
    spec = DATA_PATH if name == "dp" else memory() if name.startswith("mem") else logic(PLANS[name])
    k = (y1 - y0 - 6) / 1090
    chips = []
    s = x + 0.8
    for u, v, w, h, c, t in spec:
        y, z = y0 + 6 + (u - 75) * k, z1 - (v - 40) * K
        chips.append((s, s + t, y - w * k / 2, y + w * k / 2, z - h * K / 2, z + h * K / 2, c))
    out = [
        slab("board", x - 0.8, s, y0 + 6, y1, z0, z1, m["pcb"]),
        blocks("bits_chips", chips, [m[c] for c in COLOURS]),
    ]
    for a, b in ((z1 - 17, z1 - 4), (z0 + 4, z0 + 17)):  # the strips that run in the guides
        out.append(slab("card_strip", s, s + 2.2, y0 + 24, y1 - 2, a, b, m["zinc"], 0.4, 1))
    out.append(slab("card_bar", s, s + 6.5, y1 - 24, y1 - 18, z0 + 8, z1 - 8, m["yellow"], 0.6, 1))
    out += [slab("din", s, s + 10, y1 - 8, y1 + 4.6, a + 1, b - 1, m["white"], 0.5, 1) for a, b in lay.DINS]
    out += [slab("din_pins", s, s + 6, y1 - 15, y1 - 8, a + 4, b - 4, m["steel"]) for a, b in lay.DINS]
    return out + card_front(m, arts, name)
