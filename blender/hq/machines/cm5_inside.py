"""Inside of a CM-5 device cabinet, in the cabinet's own frame: card cages at the front left (two data router backplanes with the control
network between them) and at the rear (eight backplanes of processing nodes over two blowers), sheet metal and the plenum.
Places: Field Service Guide, figures 11, 33, 34 and 35. Looks: photos of the front cages. Depths and everything marked so: ESTIMATES."""

import bits
from machines import cm5_boards as boards
from machines import cm5_layout as lay

DEEP, TALL = boards.SIZE
FRONT_Y = 52  # front edges of the boards in the front cages
FRONT_Z = {"dr9": 1500, "cn10": 910, "dr8": 320}  # undersides of their boards
RAIL_X0, PITCH = 92, 24.4
REAR_Y = 766  # rear edges of the node boards
PN_TALL = 392
PN_Z = (1705, 1262, 819, 376)  # undersides of the four rows
COLUMN = ((542, 1088), (1092, 1636))  # BP0 to BP3 beside the power supplies, BP4 to BP7
TOP = 2112


def slot(n):
    return 112 + PITCH * n


class Kit(bits.Kit):
    def block(self, x0, x1, y0, y1, z0, z1, col):
        self.box(x1 - x0, y1 - y0, z1 - z0, col, (x0 + x1) / 2, (y0 + y1) / 2, z0, floor=True)

    def picture(self, corners, rect, part=(0, 0, 1, 1)):
        """`corners` counterclockwise from the lower left as one sees it; `part` is a piece of the picture, v from below."""
        u0, v0, u1, v1 = self.rects[rect][0]
        a, b, c, d = part
        w, h = u1 - u0, v1 - v0
        n = self._add(corners)
        self.poly(
            [n, n + 1, n + 2, n + 3],
            [(u0 + w * a, v0 + h * b), (u0 + w * c, v0 + h * b), (u0 + w * c, v0 + h * d), (u0 + w * a, v0 + h * d)],
        )


def board(k, x, y, z, kind, front=True, tall=TALL, full=False):
    """A board upright in its slot at x, front edge at y (rear edge for a node board), parts to the right as one looks into the cage."""
    s = 1 if front else -1  # the way from the edge with the levers to the backplane
    a, b = sorted((y, y + s * DEEP))
    k.block(x - 0.9, x + 0.9, a, b, z, z + tall, "edge")
    f = x + s * 1.2
    k.picture([(f, y, z), (f, y + s * DEEP, z), (f, y + s * DEEP, z + tall), (f, y, z + tall)], kind)
    for lo, hi in ((z - 4, z + 52), (z + tall - 52, z + tall + 4)):
        a, b = sorted((y - s * 13, y + s * 16))
        k.block(x - 5, x + 5, a, b, lo, hi, "black")
    q = tall / TALL
    a, b = sorted((y + s * (DEEP - 16), y + s * (DEEP + 4)))
    for lo, hi in ((0.04, 0.485), (0.515, 0.96)):  # brown connectors
        k.block(*sorted((x + s * 1.3, x + s * 11)), a, b, z + tall * lo, z + tall * hi, "brown")
    if not full:
        return
    side = {
        "plcc": "brown",
        "ceramic": "brown",
        "pga": "dark",
        "strip": "green",
        "tantal": "tantal",
        "relay": "relay",
        "led": "red",
        "can": "grey",
    }
    for px, py, w, h, up, style in boards.items(kind):
        z1, z0 = z + tall - py * q, z + tall - (py + h) * q
        g = f + s * up
        c, d = y + s * px, y + s * (px + w)
        col = side.get(style, "chip")
        for p in (
            [(f, c, z0), (f, c, z1), (g, c, z1), (g, c, z0)], [(f, d, z1), (f, d, z0), (g, d, z0), (g, d, z1)],
            [(f, c, z1), (f, d, z1), (g, d, z1), (g, c, z1)], [(f, d, z0), (f, c, z0), (g, c, z0), (g, d, z0)],
        ):  # fmt: skip
            n = k._add(p)
            k.poly([n, n + 1, n + 2, n + 3], col)
        k.picture(
            [(g, c, z0), (g, d, z0), (g, d, z1), (g, c, z1)],
            kind,
            (px / DEEP, 1 - (py + h) / TALL, (px + w) / DEEP, 1 - py / TALL),
        )


def plane(k, x0, x1, y, z0, z1, front=True, holes=()):
    """A backplane with a pair of connectors for every slot; its pins show on the other side."""
    s = 1 if front else -1
    k.block(x0, x1, *sorted((y, y + s * 5)), z0, z1, "green")
    a, b = (x0, x1) if front else (x1, x0)
    f, g = y - s * 0.4, y + s * 5.4
    k.picture([(a, f, z0), (b, f, z0), (b, f, z1), (a, f, z1)], "plane")
    k.picture([(b, g, z0), (a, g, z0), (a, g, z1), (b, g, z1)], "plane_back")
    h = z1 - z0
    for x in holes:  # slots without a board
        for lo, hi in ((0.05, 0.48), (0.52, 0.95)):
            k.block(x - 5, x + 5, *sorted((y - s * 13, y)), z0 + h * lo, z0 + h * hi, "brown")


def guides(k, x0, x1, y0, y1, z, xs):
    """Rails under and over a row of boards: two bars across and a guide for each slot."""
    for a, b in ((y0, y0 + 10), (y1 - 10, y1)):
        k.block(x0, x1, a, b, z, z + 14, "zinc")
    for x in xs:
        k.block(x - 4, x + 4, y0 + 10, y1 - 10, z + 3, z + 11, "steel")


def front_cage(k, name, skip=None):
    """One of the three cages behind the narrow front panel, with its boards but for the one that is pulled out."""
    z = FRONT_Z[name]
    kind = "cn" if name == "cn10" else "dr"
    if kind == "dr":
        full = [n for n in range(17) if n != skip]
    else:
        full = [n for n in (0, 1, 2, 3, 4, 5, 11) if n != skip]
    for n in full:
        board(k, slot(n), FRONT_Y, z, "cn" if kind == "cn" or n == 8 else "dr")
    y1 = FRONT_Y + DEEP + 4
    plane(k, 74, 532, y1, z - 14, z + TALL + 14, True, [slot(n) for n in range(17) if n not in full])
    xs = [slot(n) for n in range(17)]
    guides(k, 74, 532, FRONT_Y + 16, y1, z - 17, xs)
    guides(k, 74, 532, FRONT_Y + 16, y1, z + TALL + 3, xs)
    if kind == "dr":
        k.block(RAIL_X0, 532, 36, 44, z - 33, z - 18, "zinc")
        k.picture([(RAIL_X0, 35.6, z - 33), (532, 35.6, z - 33), (532, 35.6, z - 18), (RAIL_X0, 35.6, z - 18)], "rail")
    k.block(74, 532, 44, 330, z - 60, z - 38, "foam")


def pn_slots(col):
    """x of the eight modules of two boards each, and of the clock and control network boards between them (fig 34)."""
    x0, x1 = COLUMN[col]
    mid, w = (x0 + x1) / 2, 56
    left = [mid - 44 - w * (n + 0.5) for n in range(4)]
    return [*left[::-1], *(2 * mid - x for x in left)], [mid - 13, mid + 13]


def node_cage(k, col, row, skip=None):
    x0, x1 = COLUMN[col]
    z = PN_Z[row]
    modules, small = pn_slots(col)
    for n, x in enumerate(modules):
        if n != skip:
            node_module(k, x, z)
    for x in small:
        board(k, x, REAR_Y, z, "cn", False, PN_TALL * 0.55)
    y = REAR_Y - DEEP - 4
    gone = [modules[skip] - 11, modules[skip] + 11] if skip is not None else []
    plane(k, x0 + 10, x1 - 10, y, z - 14, z + PN_TALL + 14, False, gone)
    xs = [x + d for x in modules for d in (-11, 11)] + small
    guides(k, x0 + 10, x1 - 10, y, REAR_Y - 16, z - 17, xs)
    guides(k, x0 + 10, x1 - 10, y, REAR_Y - 16, z + PN_TALL + 3, xs)


def node_module(k, x, z, full=False):
    """Two boards side by side that come out together."""
    for d in (-11, 11):
        board(k, x + d, REAR_Y, z, "pn", False, PN_TALL, full and d == -11)
    k.block(x - 10, x + 10, REAR_Y - 60, REAR_Y - 54, z + 60, z + PN_TALL - 60, "dark")


def blower(k, col):
    x0, x1 = COLUMN[col]
    a, b = x0 + 14, x1 - 14
    k.block(a, b, 470, 762, 112, 330, "steel")
    for c in (a + 108, (a + b) / 2, b - 108):
        k.picture([(c + 98, 762.6, 122), (c - 98, 762.6, 122), (c - 98, 762.6, 318), (c + 98, 762.6, 318)], "blower")
    k.block((a + b) / 2 - 46, (a + b) / 2 + 46, 762, 774, 320, 328, "black")


def plenum(k):
    """The front of the node backplanes: copper bars and stiffeners. No picture shows it: ESTIMATE."""
    y = REAR_Y - DEEP - 10
    for x0, x1 in COLUMN:
        for d in (70, 250, 430):
            k.block(x0 + d, x0 + d + 34, y - 12, y - 6, 380, 2100, "copper")
        for z in PN_Z:
            k.block(x0 + 6, x1 - 6, y - 22, y - 12, z + PN_TALL + 16, z + PN_TALL + 36, "zinc")
            for d in (87, 267, 447):
                for h in (60, 200, 340):
                    k.block(x0 + d - 5, x0 + d + 5, y - 17, y - 12, z + h, z + h + 10, "steel")


def post(k, x0, x1, y0, y1, z0, z1, face):
    """Upright of folded steel; `face` is where its row of square holes shows: (y, way)."""
    k.block(x0, x1, y0, y1, z0, z1, "zinc")
    y, s = face
    m = (x0 + x1) / 2
    n = int((z1 - z0) / 105)
    for i in range(n):
        z = z0 + 45 + i * 105
        h = 34 if i % 4 == 2 else 13
        p = [(m - 8, y, z), (m + 8, y, z), (m + 8, y, z + h), (m - 8, y, z + h)]
        k.poly([k._add(p) + j for j in range(4)] if s < 0 else [k._add(p) + j for j in (3, 2, 1, 0)], "black")


def frame(k):
    """Uprights, walls between the thirds, floor and shelves."""
    z0, z1 = 62, TOP
    post(k, 18, 70, 32, 52, z0, z1, (31.5, -1))
    post(k, 536, 562, 32, 62, z0, z1, (31.5, -1))
    post(k, 1650, 1682, 32, 62, z0, z1, (31.5, -1))
    post(k, 536, 542, 742, 772, z0, z1, (772.5, 1))
    post(k, 1638, 1660, 742, 772, z0, z1, (772.5, 1))
    k.block(18, 20, 52, 294, z0, z1, "zinc")
    k.block(538, 541, 62, 742, z0, z1, "zinc")
    k.block(1638, 1641, 62, 742, z0, z1, "zinc")
    k.block(1088.6, 1091.4, 470, 764, z0, z1, "zinc")
    k.block(20, 1680, 32, 290, z0, 100, "dark")
    k.block(44, 1680, 290, 512, z0, 100, "dark")
    k.block(541, 1640, 512, 770, z0, 106, "dark")
    k.block(27, 538, 344, 347, z0, z1, "zinc")
    for z in (2042, 100):
        k.block(70, 536, 40, 44, z, z + (70 if z > 200 else 150), "zinc")
    for col in COLUMN:
        k.block(col[0], col[1], 740, 768, 344, 358, "zinc")


__all__ = ["Kit", "lay"]
