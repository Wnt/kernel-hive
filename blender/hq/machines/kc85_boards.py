"""Main board of the opened KC 85/4 with everything on it, for kc85_open.py.

SCALED     outlines and places: kc85_layout.py.
ESTIMATED  the heights of the parts above the board."""

import math

import geo
from machines import kc85_case as case
from machines import kc85_inart as prints
from machines import kc85_layout as lay
from machines.kc85_parts import ZM, Kit, T, board, header, resistor


def main_board(m, uv, rects):
    X = lambda x: lay.main(x, 0)[0]  # noqa: E731
    Y = lambda y: lay.main(0, y)[1]  # noqa: E731
    part = 1 / (1 + prints.UNDER)
    px = lambda x, y: ((87.2 - x) * 10, (y - 10.5) * 10)  # noqa: E731

    def top(x, y):
        u, v = px(x, y)
        return u / lay.BW, 1 - v / lay.BH * part

    def low(x, y):
        u, v = px(x, y)
        return (1 - u / lay.BW) * prints.UNDER, (1 - v / lay.BH) * (1 - part)

    ob = board("bits_board", [lay.main(*p) for p in lay.OUTLINE], ZM - T, ZM, m["mainpcb"], top, low, (0.9, 0.05))
    geo.cut(
        ob,
        [
            geo.box(
                "t",
                ((x1 - x0) / 10 + 2, (y1 - y0) / 10, 6),
                (X((x0 + x1) / 2) + (1 if x0 == 0 else 0), Y((y0 + y1) / 2), ZM - 4),
                None,
                0,
            )
            for x0, y0, x1, y1 in lay.SLITS
        ],
    )
    k = Kit(uv, rects)
    at = lambda x, y, rz=0, z=0: k.at(X(x), Y(y), ZM + z, rz)  # noqa: E731
    for r in lay.rows(lay.RESISTORS):
        if not r[5]:  # the raised ones lie across chips: `across`
            resistor(k, lay.main, *r, z=ZM)
    for i, (x, y) in enumerate(lay.rows(lay.RED)):
        x, left, right = between(x + 8, y, 32, 14)
        at(x, y)
        k.flag(i, room=(right, left))  # the board's x runs from right to left
    for t, col, rz in ((lay.BLUE, "bluecap", 0), (lay.BLUE_FLAT, "bluecap", 90), (lay.DROPS, "orange", 10)):
        for i, (x, y) in enumerate(lay.rows(t)):
            tilt = i * 29 % 17 - 8
            if t is lay.BLUE:
                x, left, right = between(x, y, 26, 17)
                tilt = tilt if min(left, right) > 2.1 else 0
            at(x, y, rz + tilt)
            k.drop(col, 5.0 if col == "bluecap" else 4.4)
    for x, y in lay.rows(lay.TO92):
        at(x, y)
        k.to92()
    for words, x, y, w, d, turned in lay.FILM:
        at(x, y, 180)
        k.film(w / 10, d / 10, 9.5 if d > 80 else 7.5, words + str(w), turned)
    for x, y, ln, along in lay.NETWORKS:
        at(x, y)
        k.network(ln / 10, along)
    for i, (x, y) in enumerate(lay.CUBES):
        at(x, y, 20 * (i % 2))
        k.box(3.2, 4.6, 6.2, "tan" if i == 3 else "capgrey", z=1)
    for x, y, d, h, c in (
        (57, 303, 7.6, 11.5, "cap"),
        (1646, 403, 7.6, 11.5, "canteal"),
        (2421, 507, 7.6, 11.5, "canteal"),
    ):
        at(x, y)
        k.can(d, h, c)
    at(1192, 328)
    k.lying(9.3, 27.6, "frolyt", "cap", 4.6)
    for x, y, d, ln, s in ((1257, 1886, 17.6, 41.8, "elyt22"), (1446, 1889, 16.6, 41.0, "elyt47")):
        at(x, y)
        k.lying(d, ln, s, "tin", 5.4)
    # cord round the two big capacitors
    for dy in (0, 1.2):
        a, b, r = X(1257), X(1446), 9.1
        pts = [
            (a + r * math.cos(t), Y(1898) + dy, ZM + 9.1 + r * math.sin(t))
            for t in (math.radians(q) for q in range(-60, 121, 30))
        ]
        pts += [
            (b + r * 0.94 * math.cos(t), Y(1898) + dy, ZM + 8.7 + r * 0.94 * math.sin(t))
            for t in (math.radians(q) for q in range(60, 241, 30))
        ]
        k.at().wire(pts, 0.55, "white", 5)
    for i, (x, y) in enumerate(lay.CHOKES):
        at(x, y, 180)
        k.ring_choke((5, 7)[i], ("bwkrgw", "brwnkb")[i])
    # big resistor on ceramic feet
    resistor(k, lay.main, 1366, 340, 1366, 524, "y", 2.5, 2.2, ZM)
    # reset switch with its spring; the cap that the hand touches is pulled off
    at(189, 209)
    k.box(16.4, 24.6, 11.6, "cream", z=0.4, taper=0.5)
    for i in range(3):
        for s in (-1, 1):
            k.box(2.0, 1.0, 1.4, "pin", s * 3.2, i * 4 - 4, 11.9)
    k.box(6.6, 15.5, 5.6, "cream", y=-19.6, z=3.5, floor=True)
    spring = [
        (4.6 * math.cos(t), -13.2 - t * 0.21, 6.3 + 4.0 * math.sin(t)) for t in (math.pi / 5 * i for i in range(41))
    ]
    k.wire(spring, 0.35, "spring", 4)
    # lamp SYSTEM: the lens itself is the closed model's
    x, z = -15.1, 19.95
    for s in (-1, 1):
        k.at().wire(
            [
                (x + s * 0.9, 1.9, z),
                (x + s * 1.0, 6.5, z),
                (x + s * 1.6, 13.0, ZM + 5.8),
                (x + s * 1.9, 22.5, ZM + 4.5),
                (x + s * 1.9, 23.0, ZM - 0.2),
            ],
            0.3,
            "pin",
            4,
        )
    # the two round sockets behind the front panel: black housings with a cork-coloured disc showing at the rear
    for x, z in (case.KEYB, case.TAPE):
        k.at(x, 0, ZM)
        k.box(18.0, 14.6, 8.4, "socket", y=15.4)
        k.at(x, 0, z)
        k.tube([(9.7, 7.3), (9.7, 20.5)], "socket", "y", 24)
        flange(k)
        k.tube([(4.6, 20.5), (4.6, 20.9)], "brown", "y", 14)
        for s in (-1, 0, 1):
            k.wire([(s * 2.6, 20.6, -3), (s * 4.6, 23.5, -6), (s * 4.6, 24.2, ZM - 25.6)], 0.45, "pin", 4)
    # row of pins for the supply plug
    for y in lay.POSTS:
        at(lay.SUPPLY_X, y)
        k.tube([(0.75, -0.2), (0.75, 8.6), (0.4, 9.2)], "pin", "z", 8)
    at(lay.SUPPLY_X, 338)
    k.box(5.4, 29, 2.4, "white")
    for x, y in lay.RIBBONS:
        header(k, X(x), Y(y), ZM)
    for x, y in lay.BUSHES:
        at(x, y)
        k.tube([(2.9, 0), (2.9, 0.8), (1.9, 0.8), (1.8, -0.4)], "brass", "z", 12)
    beneath(k)
    return [ob, k.make("bits_fixed", m["bits"])]


def flange(k):
    """Square front of a round socket, 23 x 23 x 1.5 mm, close behind the panel; open in the middle for the closed model's face."""
    n, y0, y1 = 24, 3.4, 4.9
    turn = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    square = [(11.5 * c / max(abs(c), abs(s)), 11.5 * s / max(abs(c), abs(s))) for c, s in turn]
    ring = lambda q, r, y: k._add([(r * u, y, r * v) for u, v in q])  # noqa: E731
    a, b, c, d, e = (
        ring(turn, 8.2, y0),
        ring(square, 1, y0),
        ring(square, 1, y1),
        ring(turn, 9.7, y1),
        ring(turn, 9.7, 7.3),
    )
    for i in range(n):
        j = (i + 1) % n
        for p, q in ((a, b), (b, c), (c, d), (d, e)):
            k.poly([p + i, q + i, q + j, p + j], "socket")


def beneath(k):
    """Solder side: brass blocks that take the screws, and the wires a hand has added."""
    z = ZM - T
    for x, y in lay.BUSHES:
        k.at(*lay.main(x, y), z - 4.4).box(6.4, 6.4, 4.4, "brass", floor=True)
    p = lambda x, y, dz: (-182.8 + (x - 57) * 0.2422, 10.5 + (y - 100) * 0.258, z - dz)  # noqa: E731
    yellow = [
        [(470, 293), (462, 330), (450, 545), (460, 690), (473, 818)],
        [(625, 132), (612, 200), (590, 300), (558, 560), (565, 912)],
        [(637, 232), (630, 280), (625, 420), (637, 600), (650, 708)],
    ]
    grey = [[(78, 355), (85, 300), (108, 287), (145, 315)], [(147, 358), (180, 315), (230, 305), (290, 322), (340, 353)], [(243, 740), (275, 706), (312, 700), (372, 750), (412, 745), (415, 780), (372, 786)],
            [(530, 815), (607, 816), (688, 815)]]  # fmt: skip
    for rows, r, col in ((yellow, 0.62, "wyellow"), (grey, 0.42, "wgrey")):
        for row in rows:
            k.at().lead([p(x, y, 0.2 if i in (0, len(row) - 1) else 1.3) for i, (x, y) in enumerate(row)], r, col, 5)
    n = 0
    for x, y in prints.pins(lay.CHIPS):  # soldered ends of the pins, every second one
        n += 1
        if n % 3 == 0:
            k.at(*lay.main(x, y), z - 1.1).box(0.7, 0.7, 1.1, "solder", taper=-0.3, floor=True)


def between(x, y, half, need):
    """(x, mm free to its left, to its right) of a part that stands beside upright chips, moved clear of their pins if it must
    be: the chips have to come straight up past it. `half` and `need` are its half length and thickness, in lay units."""
    left, right = x - 90, x + 90
    for _, _, cx, cy, n, way in lay.CHIPS:
        if way != "h" and abs(y - cy) < n / 4 * 25.4 + half:
            edge = (76.2 if n >= 24 else 38.1) + 4
            if cx < x:
                left = max(left, cx + edge)
            else:
                right = min(right, cx - edge)
    x = max(left + need, min(right - need, x)) if right - left > 2 * need else (left + right) / 2
    return x, (x - left) / 10, (right - x) / 10


def across(k):
    """Corrections by hand that lie over the logic chips and come off with them: raised resistors, two beads, the blue wire."""
    for r in lay.rows(lay.RESISTORS):
        if r[5]:
            resistor(k, lay.main, *r, z=ZM)
    for y in (396, 497):
        k.at(*lay.main(904, y), ZM + 7.4, 90)
        k.tube([(1.7, -1.9), (1.7, 1.9)], "bead", "x", 9)
    last = len(lay.WIRE) - 1
    k.at().lead(
        [(*lay.main(*q), ZM + (1.0 if i in (0, last) else 6.4)) for i, q in enumerate(lay.WIRE)], 0.42, "wblue", 5, 2
    )


def chips(m, uv, rects):
    """{group: [object]} for the chips of the main board."""
    kits = {}
    for g, words, x, y, n, way in lay.CHIPS:
        k = kits.setdefault(g, Kit(uv, rects))
        k.at(*lay.main(x, y), ZM, -90 if way == "h" else 0)
        big = n >= 24
        k.dip(n, 15.24 if big else 7.62, f"{words}{n}")
        if words == "U2732":  # ceramic: a metal lid, and the cloth tape with the version
            k.box(13.2, 14.6, 0.9, "clothdark", y=1.2, z=4.2)
            k.box(14.4, 11.5, 0.35, "cloth", y=-0.4, z=5.05, top="cloth")
        elif words == "M2764":
            k.box(15.0, 12.0, 0.3, "cloth", y=1.6, z=4.2, top="cloth")
    across(kits["logic"])
    return {g: [k.make(f"bits_{g}", m["bits"])] for g, k in kits.items()}


def main_screws(m, uv):
    k = Kit(uv)
    for x, y in lay.BUSHES:
        k.at(*lay.main(x, y), ZM - T - 4.5, 0, 180).tube([(2.9, 0), (2.9, 1.2), (2.4, 1.7)], "tin", "z", 12)
        k.box(4.4, 0.7, 0.08, "black", z=1.7)
        k.tube([(1.4, 0), (1.4, -5.6), (0.4, -6.2)][::-1], "tin", "z", 7)
    return [k.make("bits_mainscrews", m["bits"])]
