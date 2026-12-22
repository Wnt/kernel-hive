"""The four circuit boards of the VT100 terminal, built flat and then stood up where they belong.

A board is made with its upper left corner at (0, 0), x to the right and y upward as on its photo, parts toward +z;
`stand` turns the finished meshes into the machine frame.  Places: vt100_layout.py.
"""

import math

import bits
import geo
from inside import plate, shroud
from machines import vt100_layout as lay
from machines.vt100_inside_art import chip_name

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None


def stand(obs, ex, ey, ez, at):
    """x, y, z of the flat board become the directions ex, ey, ez from the point `at`."""
    m = Matrix((ex, ey, ez)).transposed().to_4x4()
    m.translation = at
    for o in obs:
        o.data.transform(m)
        o.data.update()
    return obs


def board(m, br, name, w, h):
    """Picture of the parts side on top, of the solder side below."""
    ob = plate(m, br | {"under": br["edge"]}, name, name, 0, w, -h, 0, 0)
    la, (u0, v0, u1, v1) = ob.data.uv_layers["art"].data, br["under_" + name]
    for f in ob.data.polygons:
        if f.normal.z < -0.5:
            for li in f.loop_indices:
                c = ob.data.vertices[ob.data.loops[li].vertex_index].co
                la[li].uv = (u0 + (u1 - u0) * c.x / w, v0 + (v1 - v0) * (c.y + h) / h)
    return ob


def dip(k, x, y, q):
    """One chip of a table row (x, y, pins, row spacing, print, kind) in mm."""
    _, _, pins, wide, _, kind = q
    k.at(x, y, 0, -90)
    ln = pins / 2 * 2.54
    if kind == "s":  # empty socket: open frame with a bar
        for s in (-1, 1):
            k.box(3.4, ln + 0.6, 4.4, "socket", x=s * wide / 2)
            k.box(wide, 3.0, 3.4, "socket", y=s * (ln / 2 - 1.4))
            for i in range(pins // 2):
                k.box(1.3, 1.0, 0.06, "pin", x=s * wide / 2, y=(i - (pins / 2 - 1) / 2) * 2.54, z=4.4)
        k.box(wide, 2.6, 3.4, "socket")
    elif kind == "S":  # empty socket with a closed body
        k.box(wide + 3, ln + 1.0, 5.0, "socket", taper=0.1)
        for s in (-1, 1):
            for i in range(pins // 2):
                k.box(1.5, 1.1, 0.05, "pin", x=s * wide / 2, y=(i - (pins / 2 - 1) / 2) * 2.54, z=5.0)
        for i in range(3):
            k.box(1.6, 2.4, 0.05, "black", y=(i - 1) * 9, z=5.0)
    elif kind == "b":  # resistor network in blue resin
        k.box(6.6, ln + 0.8, 4.6, "dipblue", z=0.5, taper=0.15)
        for s in (-1, 1):
            for i in range(pins // 2):
                k.box(0.4, 1.2, 2.6, "pin", x=s * 3.7, y=(i - (pins / 2 - 1) / 2) * 2.54)
    else:
        k.dip(pins, wide, chip_name(q), kind == "r")
    return k


def axial(k, x, y, a):
    """Coloured part on bent leads; rows as in lay.AXIAL after the place."""
    ln, r, span, col = a[:4]
    k.at(x, y, 0, 90 if len(a) > 4 else 0)
    k.axial(ln, r, span, col, n=8)
    z = r + 0.35
    if col.startswith("band"):
        tone = ("wbrown", "wred", "worange", "wyellow", "wblue")
        i = int(col[4]) + round(x)
        for j, dx in enumerate((-0.3, -0.13, 0.04, 0.31)):
            c = "gold" if j == 3 else tone[(i * (j + 2)) % 5]
            ring(k, r * 1.04, dx * ln, z, c)
    elif col == "diode":
        ring(k, r * 1.05, ln * 0.28, z, "black")
    elif col == "cap":
        ring(k, r * 1.02, ln * 0.4, z, "captop")


def ring(k, r, x, z, col, wide=0.5):
    """Colour band round a part that lies along x."""
    lo = []
    for d in (-wide / 2, wide / 2):
        lo.append(
            k._add(
                [(x + d, r * math.cos(2 * math.pi * i / 8), z + r * math.sin(2 * math.pi * i / 8)) for i in range(8)]
            )
        )
    for i in range(8):
        j = (i + 1) % 8
        k.poly([lo[0] + i, lo[0] + j, lo[1] + j, lo[1] + i], col)


def dogbone(k, x, y, up):
    """Dipped inductor: two brown beads with a waist."""
    k.at(x, y, 2.0, 90 if up else 0)
    k.tube(
        [(0.6, -8), (2.0, -6.6), (2.1, -4.6), (0.9, -1.4), (0.9, 1.4), (2.1, 4.6), (2.0, 6.6), (0.6, 8)],
        "socketbrown",
        "x",
        8,
    )


def drop(k, x, y, col="capor", dia=6.4, turn=90):
    """Dipped radial capacitor standing on two leads."""
    k.at(x, y, 0, turn)
    for s in (-1, 1):
        k.wire([(s * 2.5, 0, -0.2), (s * 1.9, 0, 2.4)], 0.3)
    k.at(x, y, dia * 0.62, turn)
    r = dia / 2
    k.tube([(r * 0.5, -1.2), (r * 0.95, -0.7), (r * 0.95, 0.7), (r * 0.5, 1.2)], col, "y", 10)


def mainboard(m, br, uv, rects):
    ob = board(m, br, "main", lay.BW, lay.BH)
    k = bits.Kit(uv, rects)
    at = lambda q: (lay.U(q[0]), -lay.V(q[1]))  # noqa: E731
    for q in lay.CHIPS:
        dip(k, *at(q), q)
    for q in lay.AXIAL:
        axial(k, *at(q), q[2:])
    for q in lay.RADIAL:
        drop(k, *at(q))
    for q in lay.DOGBONE:
        dogbone(k, *at(q), q[2])
    for q in lay.CANS:  # metal-can transistors
        k.at(*at(q), 0).tube([(4.4, 0.8), (4.4, 1.3), (4.0, 1.5), (4.0, 6.0), (3.5, 6.6)], "captop", "z", 16)
    for q in lay.TO92:
        k.at(*at(q), 0).box(4.6, 3.6, 4.6, "transistor", z=1.6, taper=0.3)
        for i in (-1, 0, 1):
            k.wire([(i * 1.3, 0, -0.2), (i * 1.0, 0, 1.8)], 0.3)
    px, py, w, h = lay.OSC  # dot clock in its can
    k.at(*at((px, py)), 0).box(w / lay.K, h / lay.K, 0.8, "crystal", z=0.4)
    k.box(w / lay.K - 1.4, h / lay.K - 1.4, 5.2, "crystal", z=1.2, taper=0.8)
    px, py, w, h = lay.XTAL
    k.at(*at((px, py)), 0).box(w / lay.K, h / lay.K, 0.8, "rim", z=0.6)
    k.box(w / lay.K - 1.2, h / lay.K - 1.2, 4.2, "rim", z=1.4, taper=1.0)
    # option socket: white block, a row of slots on both long edges
    px, py, w, h = lay.STP
    w, h = w / lay.K, h / lay.K
    k.at(*at((px, py)), 0).box(w, h, 12.0, "nylon", z=0.2, taper=0.3)
    for s in (-1, 1):
        k.box(1.4, 2.6, 0.05, "black", x=s * (w / 2 - 2.6), y=h / 2 - 3.2, z=12.2)
        for i in range(20):
            k.box(1.5, 0.05, 2.2, "black", x=(i - 9.5) * 3.18, y=s * (h / 2 + 0.03), z=8.4)
            k.box(0.7, 1.4, 5.0, "tin", x=(i - 9.5) * 3.18, y=s * (h / 2 + 0.7), z=0.2)
    x, y = at(lay.J1)
    n = lay.J1[2]
    k.at(x, y, 0).box(6.0, n * 3.81, 8.4, "black", z=0.1)
    for i in range(n):
        for s in (-1, 1):
            k.box(1.5, 1.7, 0.05, "gold", x=s * 1.9, y=(i - (n - 1) / 2) * 3.81, z=8.5)
    x, y = at(lay.J2)
    k.at(x, y, 0).box(10, 23.6, 5.0, "socket", z=0.1)
    for i in range(9):
        for s in (-1, 1):
            k.box(1.7, 1.2, 0.05, "gold", x=s * 3.0, y=(i - 4) * 2.54, z=5.1)
    px, py, w, h = lay.J5
    k.at(*at((px, py)), 0).box(w / lay.K, h / lay.K, 3.0, "redbrown", z=0.1)
    k.box(5.4, h / lay.K, 6.6, "redbrown", x=4.0, z=0.1, taper=0.2)
    for i in range(7):
        k.box(7.6, 1.0, 0.5, "gold", x=-2.6, y=(i - 3) * 2.54, z=3.1)
    for py in lay.FINGERS:
        x, y = at((1013, py))
        k.at(x, y, 0).box(12.0, 2.6, 0.06, "gold", x=0)
        k.at(x, y, -1.66).box(12.0, 2.6, 0.06, "gold", x=0)
    fingers = geo.prism("bits_tab", [(lay.BW, -lay.V(418)), (lay.U(1034), -lay.V(414)), (lay.U(1034), -lay.V(110)), (lay.BW, -lay.V(105))],
                        "z", -1.6, 0, m["boards"])  # fmt: skip
    tint(fingers, br["edge"])
    # housing of the ports: a black moulding along the rear edge with the bodies of the three connectors
    y0, y1 = -lay.V(lay.BLOCK[1]), -lay.V(lay.BLOCK[0])
    k.at(2.0, (y0 + y1) / 2, 0).box(7.0, y1 - y0, 3.0, "plug", x=1.0, z=0.1, taper=0.2)
    k.at(-1.0, (y0 + y1) / 2, 0).box(2.0, y1 - y0 - 4, 27, "plug", z=0.4, taper=0.2)
    k.at(16.4, -lay.V(108), 0).box(28, 19.4, 21, "plug", z=0.2, taper=0.5)  # keyboard jack
    k.at(5.0, -lay.V(391), 0).box(10, 39.6, 19, "plug", z=0.4, taper=0.3)  # 25-way socket
    for i in range(13):
        k.at(10.4, -lay.V(391) + (i - 6) * 2.77, 0).wire([(-1, 0, 13), (2.6, 0, 12.2), (3.4, 0, 0)], 0.35)
    k.at(16.6, -lay.V(388), 0).box(13, 17, 0.8, "tin", z=0.2)
    for py in (177, 247):
        k.at(7.0, -lay.V(py), 16).tube(
            [(6.6, -5), (6.6, 1), (4.6, 1.2), (4.6, 5), (2.2, 5.2), (2.2, 10)], "tin", "x", 16
        )
        k.at(18.5, -lay.V(py), 0).wire([(-2, 0, 16), (3, 0, 15), (6.2, 1.8, 6), (6.6, 2.4, 0)], 0.7, "wblack", 5)
    return stand(
        [ob, fingers, k.make("bits_main", m["bits"])],
        (0, -1, 0),
        (0, 0, -1),
        (1, 0, 0),
        (lay.FACE_X, lay.REAR_Y, lay.LOW_Z),
    )


def tint(ob, uv):
    la = ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")
    for d in la.data:
        d.uv = uv


def video(m, br, uv, rects):
    """Advanced video board on its four posts."""
    ob = board(m, br, "avo", lay.AW, lay.AH)
    k = bits.Kit(uv, rects)
    for q in lay.AVO:
        dip(k, q[0], -q[1], q)
    for x, y in lay.AVO_CAPS:
        axial(k, x, -y, (4.2, 1.3, 9.0, "darkgreen", True))
    axial(k, lay.AVO_CAN[0], -lay.AVO_CAN[1], (13.4, 2.4, 19.0, "captop", True))
    for x, y in lay.AVO_POSTS:
        k.at(x, -y, -14.2)
        k.tube(
            [(2.6, 0), (2.6, 12.5), (3.4, 12.6), (3.4, 14.3), (1.9, 14.5), (2.4, 16.5), (0.9, 19.6)], "nylon", "z", 8
        )
    for i in range(25):
        for x in lay.AVO_PINS[:2]:
            k.at(x, -(lay.AVO_PINS[2] + i * 3.81), -7.4).box(0.7, 0.7, 7.8, "tin")
            k.at(x, -(lay.AVO_PINS[2] + i * 3.81), 0).box(1.4, 1.4, 0.5, "solder", taper=0.4)
    return stand(
        [ob, k.make("bits_avo", m["bits"])], (0, 1, 0), (0, 0, 1), (1, 0, 0), (lay.AVO_FACE, lay.AVO_Y0, lay.AVO_TOP)
    )


def monitor(m, br, uv, rects):
    ob = board(m, br, "monitor", lay.MW, lay.MH)
    k = bits.Kit(uv, rects)
    for x, y, d, h, col in lay.ELCO:
        k.at(x, -y).can(d, h, col)
        k.box(d * 0.9, 0.5, 0.05, "black", z=h + 0.4)
        k.box(0.5, d * 0.9, 0.05, "black", z=h + 0.4)
    for i, (x, y, d) in enumerate(lay.MDISC):
        k.at(x, -y, 0, (0, 90, 20)[i % 3]).disc(d, 24 if i % 2 else 8, 3.0)
    for x, y, d in lay.MCOIL:  # width and linearity coils: black pots
        k.at(x, -y).tube(
            [(d * 0.44, 0.3), (d / 2, 0.8), (d / 2, 5.4), (d * 0.2, 6.0), (d * 0.2, 7.0)], "ferrite", "z", 16
        )
    for i, (x, y, up) in enumerate(lay.MRES):
        axial(k, x, -y, (6.4, 1.3, 10.2, f"band{i % 5}", *([True] if up else [])))
    for x, y, up in lay.MDIODE:
        axial(k, x, -y, (5.2, 1.4, 10.2, "cap", *([True] if up else [])))
    k.at(20, -30).box(30, 9, 27, "crystal", z=0.6, taper=0.2)  # driver transformer: steel clip round a taped winding
    k.box(23, 25, 20, "natural", z=4.0, taper=0.8)
    k.box(26, 24, 4, "winding", z=0.4)
    k.at(46, -11).tube([(3.0, 0.4), (3.0, 1.4), (5.4, 1.5), (5.4, 20.5), (3.0, 20.6), (3.0, 22.4)], "copper", "z", 16)
    k.at(76, -13)  # output transistor on its bright angle
    k.box(38, 26, 1.6, "alu", z=5.0, floor=True)
    k.box(38, 1.6, 5.0, "alu", y=12.2, z=0.2)
    k.tube([(12.6, 6.7), (12.6, 8.2), (10.6, 8.4), (10.4, 15.0), (9.6, 15.8)], "crystal", "z", 24)
    for s in (-1, 1):
        k.at(76 + s * 15, -13 - s * 2, 6.7).tube([(3.4, 0), (3.4, 2.6), (1.7, 2.7), (1.7, 5)], "solder", "z", 6)
        k.at(76 + s * 13, -13 - s * 1.7, 6.7).box(8, 11, 1.4, "crystal")
    k.at(95, -39)
    shroud(k, 15.4, 9, 7, "beige", 0.9, 0.1)
    for i in range(4):
        k.box(1.0, 1.0, 9, "tin", x=(i - 1.5) * 3.96, z=1.0)
    k.at(108, -39)
    shroud(k, 8, 29.6, 7, "beige", 0.9, 0.1)
    for i in range(7):
        k.box(1.0, 1.0, 9, "tin", y=(i - 3) * 3.96, z=1.0)
    k.at(30, -55).axial(18, 3.7, 26, "cap", n=12)
    k.at(19, -51.6).axial(9, 2.9, 15, "violet", n=10)
    k.at(134, -10, 0, 90).axial(11, 2.4, 17, "violet", n=10)
    k.at(122, -7).axial(20, 4.4, 28, "cap", n=10)
    k.at(133, -43, 0, 90).axial(17, 3.0, 24, "capgrey", n=10)
    k.at(95, -53, 0, 90).axial(14, 2.8, 21, "cap", n=10)
    k.at(102, -13, 0, 90).axial(12, 1.7, 18, "darkgreen", n=8)
    k.at(153, -55).axial(12, 2.2, 18, "natural", n=8)
    k.at(107, -66.5).box(7.6, 21.4, 8, "white", z=0.6, taper=0.2)  # cement resistor
    k.at(73, -51).box(28, 9, 14, "smdr", z=0.6, taper=0.8)
    k.at(79, -57).box(10, 5, 11, "redbrown", z=0.6, taper=0.8)
    k.at(79, -65).box(10, 5, 11, "darkgreen", z=0.6, taper=0.8)
    k.at(115, -31).box(4, 11, 10, "darkgreen", z=0.6, taper=0.8)
    k.at(13, -57, 0, 10).box(12, 7, 15, "transistor", z=0.6, taper=0.4)
    k.at(22.5, -80, 0, 90).dip(8, 7.62)
    return stand([ob, k.make("bits_monitor", m["bits"])], (0, 1, 0), (0, 0, -1), (-1, 0, 0),
                 (lay.MON_X, lay.MON_Y0, lay.MON_TOP - lay.MH))  # fmt: skip


def toroid(k, x, y):
    """Choke: copper wire wound on a red ring that stands off the board, with its bolt."""
    k.at(x, y)
    k.tube([(9, 2.0), (17.5, 2.0), (18.5, 4), (18.5, 13), (17.5, 15), (9, 15), (8, 13), (8, 4)], "toroid", "z", 28)
    for i in range(34):
        a = 2 * math.pi * i / 34 + 0.05
        if i % 17 == 0:
            continue
        c, s = math.cos(a), math.sin(a)
        k.wire(
            [
                (19.4 * c, 19.4 * s, 2.4),
                (19.4 * c, 19.4 * s, 14.6),
                (17.4 * c, 17.4 * s, 16.0),
                (13.5 * c, 13.5 * s, 16.1),
            ],
            0.85,
            "copper",
            4,
        )
    k.tube([(9.6, 15.2), (9.6, 16.6), (3.4, 16.8), (3.4, 20), (1.6, 20.2), (1.6, 23)], "crystal", "z", 12)


def supply(m, br, uv, rects):
    """H7831 board from its component side; table places run from the end plate, so x is mirrored here."""
    ob = board(m, br, "supply", lay.SW, lay.SH)
    k = bits.Kit(uv, rects)

    def at(x, y, z=0, rz=0):
        return k.at(lay.SW - x, -y, z, rz)

    for x, y in lay.BIGCAPS:
        at(x, y).tube(
            [
                (17.4, 1),
                (18.4, 2),
                (18.4, 4),
                (17.9, 5),
                (18.4, 6),
                (18.4, 82),
                (17.2, 83.4),
                (16.2, 83.2),
                (16.0, 82.6),
            ],
            "bigblue",
            "z",
            28,
        )
        k.tube([(15.8, 82.0), (15.8, 82.8)], "captop", "z", 28)
    for x, y in lay.TOROID:
        toroid(k, lay.SW - x, -y)
    for x, y, h in lay.FINS:  # finned plates standing off the board, fins to both sides
        at(x, y).box(3.0, h, 74, "finblack", z=2)
        for i in range(9):
            for s in (-1, 1):
                k.box(6.6, 1.1, 74, "finblack", x=s * 4.8, y=(i - 4) * h / 9, z=2)
        k.tube([(2.2, 76), (2.2, 77)], "solder", "z", 8)
    at(207, 110).box(56, 38, 3, "finblack", z=2)  # rectifiers on their flat finned block
    for i in range(12):
        k.box(1.5, 38, 30, "finblack", x=(i - 5.5) * 5, z=5)
    for x, y, d, h in lay.SILVER:
        at(x, y).can(d, h, "captop")
        k.box(d * 0.7, 0.5, 0.05, "black", z=h + 0.4)
        k.box(0.5, d * 0.7, 0.05, "black", z=h + 0.4)
    at(118, 27).box(56, 44, 3, "finblack", z=12)  # switching transistors under the DANGER cover
    for i in range(11):
        k.box(1.6, 44, 24, "finblack", x=(i - 5) * 5.3, z=15)
    k.box(52, 44, 1.2, "danger", z=41, top="highvolt", floor=True)
    for sx in (-1, 1):
        k.box(4, 40, 12, "black", x=sx * 24)
    at(166, 62).box(46, 40, 5, "tan", z=1)  # main transformer: ferrite, copper and orange tape
    k.box(24, 36, 40, "copper", z=6, taper=1)
    k.box(40, 28, 10, "tape", z=8, taper=1)
    k.box(40, 28, 10, "tape", z=34, taper=1)
    k.box(48, 14, 44, "crystal", z=5, taper=0.4)
    for i, (x, y, p) in enumerate(lay.SUPDIP):
        at(x, y, 0, -90 if i % 2 else 90).dip(p, 7.62, f"sup{x}")
    for i, (x, y, up) in enumerate(lay.SUPRES):
        kind = [(7, 1.5, 10, f"band{i % 5}"), (9, 2.2, 13, "cap"), (6.4, 1.3, 10, "band1"), (5, 1.4, 10, "teal")][i % 4]
        axial(k, lay.SW - x, -y, (*kind, *([True] if up else [])))
    for x, y, c in (
        (108, 88, "capor"),
        (118, 82, "wyellow"),
        (124, 78, "wyellow"),
        (96, 60, "capor"),
        (142, 80, "capor"),
        (180, 12, "capor"),
    ):
        drop(k, lay.SW - x, -y, c, 8, 0)
    at(88, 56, 0, 90).axial(28, 5.2, 38, "captop", n=14)
    at(222, 20).tube([(4, 1), (11, 1.2), (11.6, 3), (11.6, 14), (10, 16), (4, 16.2)], "ferrite", "z", 20)
    at(76, 60).can(12, 26, "cap")
    for i in range(18):  # gold fingers, both sides
        for z in (0, -1.66):
            at(267.4, 29 + (i + 0.5) * 3.96, z).box(9.0, 2.6, 0.06, "gold")
    return stand(
        [ob, k.make("bits_supply", m["bits"])],
        (-1, 0, 0),
        (0, 0, 1),
        (0, 1, 0),
        (lay.SUP_X0 + lay.SW, lay.SUP_Y, lay.SUP_TOP),
    )
