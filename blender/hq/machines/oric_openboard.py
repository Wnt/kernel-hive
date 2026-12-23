"""Main board and keyboard board of the opened Oric Atmos with everything soldered or plugged to them, for oric_open.py.

SCALED     places: oric_layout.py; shapes and colours: video stills named in oric.sources.md.
ESTIMATED  heights of the parts over the board, depth of the loudspeaker, number and height of the cooling fins.
Everything is returned in the case frame of oric_case.py.
"""

import math

import bits
import geo
import pipeline as pl
from machines import oric_art as prints
from machines import oric_inart as inart
from machines import oric_layout as lay

X, Y = lay.X, lay.Y
KZ = -lay.KZ[0]  # solder side of the keyboard board in its own frame, z towards the main board


def main_frame():
    o, x, y, z = lay.frame()
    return bits.Matrix([[x[i], y[i], z[i], o[i]] for i in range(3)] + [[0, 0, 0, 1]])


def key_frame():
    return bits.Matrix.Rotation(math.pi, 4, "Y")


class Kit(bits.Kit):
    """Kit whose places are given in the frame of a board."""

    def __init__(self, uv, rects, frame):
        super().__init__(uv, rects)
        self.frame = frame

    def on(self, x, y, z=0.0, rz=0.0, ry=0.0, rx=0.0):
        self.at(x, y, z, rz, ry, rx)
        self.m = self.frame @ self.m
        return self

    def px(self, x, y, z=0.0, rz=0.0, ry=0.0, rx=0.0):
        return self.on(X(x), Y(y), z, rz, ry, rx)

    def bumps(self, pads, z, r=0.85, h=1.1, col="tin", down=True):
        """Solder joints with the end of the lead."""
        s = -1 if down else 1
        for x, y in pads:
            self.on(x, y, z)
            n = self._add(
                [
                    (q * math.cos(a * s), q * math.sin(a * s), v * s)
                    for q, v in ((r, 0), (r * 0.34, h))
                    for a in (math.tau * i / 6 for i in range(6))
                ]
            )
            for i in range(6):
                j = (i + 1) % 6
                self.poly([n + i, n + j, n + 6 + j, n + 6 + i], col)
            self.poly([n + 6 + i for i in range(6)], col)


def disc(k, col, dia, lean, th=2.4):
    """Ceramic disc on two leads along x, leaning over towards +y from its foot."""
    for s in (-1, 1):
        k.wire([(s * 2.5, 0, -0.2), (s * 2.1, 0.15, 1.2)], 0.3)
    keep, r = k.m, dia / 2
    k.m = (
        keep
        @ bits.Matrix.Translation((0, 0, 1.4))
        @ bits.Matrix.Rotation(math.radians(-lean), 4, "X")
        @ bits.Matrix.Translation((0, 0, r * 0.96))
    )
    k.tube(
        [
            (r * 0.62, -th / 2),
            (r * 0.93, -th * 0.36),
            (r, -th * 0.1),
            (r, th * 0.1),
            (r * 0.93, th * 0.36),
            (r * 0.62, th / 2),
        ],
        col,
        "y",
        20,
    )
    k.m = keep


def plate(name, pts, z0, z1, mat, cutters, top, under, box):
    """Circuit board, z1 the side that `top` shows: rects are (u0, v0, u1, v1) for x0, y0, x1, y1 of `box`."""
    ob = geo.prism(name, pts, "z", z0, z1, mat)
    for c in cutters:
        geo.cut(ob, [c], mat)
    la = pl.layer(ob.data, "art").data
    x0, y0, x1, y1 = box
    for f in ob.data.polygons:
        r = top if f.normal.z > 0.5 else under if f.normal.z < -0.5 else None
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if r is None:
                la[li].uv = EDGE[name]
            else:
                la[li].uv = (
                    r[0] + (r[2] - r[0]) * (c.x - x0) / (x1 - x0),
                    r[1] + (r[3] - r[1]) * (c.y - y0) / (y1 - y0),
                )
    return ob


EDGE = {"bits_mainboard": (0.9, 0.1), "bits_keyboard": (0.02, 0.5)}


def rect(x0, y0, x1, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


# --- main board ---------------------------------------------------------------------------


def main_plate(m):
    w, h = lay.BW / 2 / lay.SX, lay.BH / 2 / lay.SY
    k = inart.UNDER
    v = k / (1 + k)
    cut = [geo.cylinder("t", 1.8, -5, 5, "z", None, (X(x), Y(y)), 16) for x, y in lay.SCREWS]
    a = lay.HOLE / 2
    x, y = X(lay.SPEAKER[0]), Y(lay.SPEAKER[1])
    cut.append(geo.box("t", (2 * a, 2 * a, 10), (x, y, -5), None, 0))
    ob = plate(
        "bits_mainboard", rect(-w, -h, w, h), -lay.THICK, 0, m["board"], cut, (0, v, 1, 1), (0, 0, k, v), (-w, -h, w, h)
    )
    ob.data.transform(main_frame())
    return ob


def small(k):
    """Everything small that stays on the board."""
    for col, x, y, d, way, lean in lay.DISCS:
        disc(k.px(x, y, 0, way), col, d, lean)
    for col, x, y, px, py, d in lay.LONG:  # lying nearer the edge on long bent leads
        k.px(px, py, 1.0).tube([(d * q, z) for q, z in ((0.31, 0), (0.465, 0.35), (0.5, 0.95), (0.5, 1.45), (0.465, 2.05), (0.31, 2.4))], col, "z", 20)  # fmt: skip
        k.on(0, 0)
        for s in (-1, 1):
            a, c = X(x + s * 25), X(px + s * 22)
            k.wire(
                [
                    (a, Y(y), -0.2),
                    (a, Y(y), 1.9),
                    (a, Y(y + 5), 2.3),
                    (c, Y(py - d * 4), 2.3),
                    (c, Y(py - d * 2.6), 2.2),
                ],
                0.3,
            )
    disc(k.px(*lay.SMALL, 0.6, 20), "disc", 5.0, 84, 1.8)
    x, y = lay.SMALL
    for (a, b), s in zip(lay.SMALL_LEGS, (-1, 1), strict=True):
        k.on(0, 0).wire([(X(a), Y(b), -0.2), (X(a), Y(b), 1.6), (X(x + s * 16), Y(y - 6), 1.8)], 0.3)
    for x, y in lay.BEADS:
        k.px(x, y).tube([(0.6, 1.4), (1.7, 2.2), (2.1, 3.6), (1.6, 5.2), (0.5, 6.0)], "bluedisc", "z", 12)
        for s in (-1, 1):
            k.wire([(s * 1.2, 0, -0.2), (s * 0.8, 0, 2.2)], 0.28)
    for x, y, d, h, lean, way in lay.CANS:
        k.px(x, y, 0.4, way, lean).can(d, h, "blue", strip="sleeve")
        for s in (-1, 1):
            k.px(x + s * 12, y).wire([(0, 0, -0.2), (0, 0, 1.6)], 0.3)
    for x, y, ln, t in lay.SIPS:
        k.px(x, y, 0, 90 * t).box(ln, 2.0, 5.6, "lightblue", z=0.9, taper=0.3)
        for i in range(round(ln / 2.54)):
            k.box(0.5, 0.35, 1.2, "pin", x=(i - (round(ln / 2.54) - 1) / 2) * 2.55, z=-0.2)
    for x, y, t, i in lay.AXIAL:
        k.px(x, y, 0, 90 * t).axial(6.4, 1.2, 10.2, strip=f"res{i}")
    k.px(*lay.DIODE, 0, 24).axial(3.8, 0.85, 8.2, strip="diode", n=6)
    for x, y, turn in lay.TO92:
        k.px(x, y, 0, turn)
        c = [(2.35 * math.cos(math.radians(a)), 2.35 * math.sin(math.radians(a))) for a in range(-40, 221, 26)]
        lo, hi = (k._add([(p, q, z) for p, q in c]) for z in (1.8, 6.4))
        for i in range(len(c)):
            j = (i + 1) % len(c)
            k.poly([lo + i, lo + j, hi + j, hi + i], "transistor")
        k.poly([hi + i for i in range(len(c))], "transistor")
        for q in (-1.27, 0, 1.27):
            k.wire([(q, 0, -0.2), (q, 0, 1.9)], 0.24)
    # trimmer resistor, trimmer capacitor, the two crystals
    k.px(*lay.TRIMMER).box(8.6, 8.2, 2.0, "white", z=0.5, taper=0.2)
    k.tube([(3.9, 2.5), (3.9, 3.7), (3.2, 4.1)], "silver", "z", 20)
    k.box(4.4, 1.0, 0.06, "black", z=4.1)
    k.box(1.0, 4.4, 0.06, "black", z=4.1)
    for q in (-3, 3):
        k.box(3.2, 1.6, 1.4, "silver", x=-5.2, y=q, z=0.3)
    k.px(*lay.VARICAP).tube([(4.2, 0.3), (4.2, 3.8), (3.3, 4.4)], "clear", "z", 20)
    k.tube([(3.6, 4.41), (3.2, 5.2), (1.5, 5.5), (1.5, 8.2), (1.1, 8.6)], "brass", "z", 16)
    k.box(2.4, 0.5, 0.06, "black", z=8.6)
    k.px(*lay.XTAL, 0.4).box(12.4, 9.2, 4.6, "silver", z=0, top="xtal", taper=0.8)
    k.box(1.0, 9.6, 3.8, "tin", x=6.4, z=0.3)
    for q in (-2.6, 2.6):
        k.wire([(6.6, q, 2.0), (8.0, q, 2.0), (8.3, q, -0.6)], 0.35)
    k.px(*lay.XTAL2).box(4.0, 8.4, 11.6, "silver", z=0.8, taper=0.7)
    k.box(4.8, 9.4, 0.7, "tin", z=0.3)
    # strip of long pins for the keyboard: they pass through the board
    x, y, n = lay.KEY_ROW
    k.px(x, y).box(n * 2.54, 2.4, 2.4, "black", z=0.05)
    for i in range(n):
        q = (i - (n - 1) / 2) * 2.55
        k.box(0.6, 0.6, 3.1, "tin", x=q, z=0)
        k.box(0.6, 0.6, 6.6, "tin", x=q, z=-lay.THICK - 6.4, floor=True)
    # reset button
    k.px(*lay.RESET).box(13.6, 10.6, 5.0, "clear", z=0.3, taper=0.3)
    k.box(11.6, 8.6, 3.0, "socket", z=5.3, taper=0.4)
    k.box(9.4, 6.6, 6.4, "chip", z=8.3, taper=0.3)


def sockets(k):
    """Rear ends of the connectors whose faces the closed model shows, with their pins."""
    # round body of the RGB socket, square one of the tape socket
    k.px(594, 104, 8.6).tube([(7.6, 8.2), (7.6, -3.4), (6.2, -3.4), (6.2, -5.0)], "chip", "y", 24)
    for s in (-1, 1):
        k.px(594, 104).box(3.0, 9.0, 6.6, "chip", x=s * 8.1, y=3.6, z=0.2)
    for i, q in enumerate((-5, -2.5, 0, 2.5, 5)):
        k.wire(
            [(q, -4.8, 2.5 - abs(i - 2) * 2.2), (q, -6.4, 2.0 - abs(i - 2) * 2.2), (q * 1.15, -7.0, -8.8)], 0.42, "tin"
        )
    k.px(784, 104).box(18.6, 13.0, 9.6, "chip", y=1.7, z=0.2)
    for s in (-1, 1):  # a wide notch in the top
        k.box(5.0, 13.0, 5.0, "chip", x=s * 6.8, y=1.7, z=9.8, taper=0.2)
    for i in range(7):
        q = (i - 3) * 2.3
        k.wire([(q, -4.6, 9 - abs(i - 3) * 1.6), (q, -6.0, 8.4 - abs(i - 3) * 1.6), (q * 1.1, -6.4, -0.2)], 0.42, "tin")
    for x, n in lay.HEADERS:
        for i in range(n):
            q = x + (i - (n - 1) / 2) * 25.1
            for y, z in zip(lay.HEAD_ROWS, (3.4, 5.9), strict=True):
                k.on(X(q), 0).wire([(0, Y(74), z), (0, Y(y - 2), z), (0, Y(y), z - 0.6), (0, Y(y), -0.2)], 0.32, "tin")
    k.px(1912, 104, 4.6).tube([(4.5, 0.4), (4.5, -3.0), (3.6, -3.6)], "chip", "y", 20)


def main_board(m, uv, rects):
    """The bare board with its small parts, and the loose groups {id: [objects]}."""
    frame = main_frame()
    fixed = Kit(uv, rects, frame)
    small(fixed)
    sockets(fixed)
    pads = [(X(x), Y(y)) for x, y, _ in inart.pins()] + [(X(x), Y(y)) for x, y in inart.leads() if y != lay.KEY_ROW[1]]
    fixed.bumps(pads, -lay.THICK - 0.01)
    kits = {"fixed": fixed}
    for name, ref, x, y, n, wide, turn, socket, _ in lay.CHIPS:
        k = kits.setdefault("ic_logic" if name == "fixed" else name, Kit(uv, rects, frame))
        if socket:  # the socket stays behind on the board
            ln = n / 2 * 2.54
            fixed.px(x, y, 0, turn)
            for s in (-1, 1):
                fixed.box(3.4, ln + 0.6, 3.6, "socket", x=s * 7.6)
                fixed.box(11.8, 2.4, 3.0, "socket", y=s * (ln / 2 - 1))
                for i in range(n // 2):
                    fixed.box(1.3, 1.3, 0.05, "pin", x=s * 7.8, y=(i - (n / 2 - 1) / 2) * 2.54, z=3.6)
        k.px(x, y, 0, turn).dip(n, 15.24 if wide else 7.62, ref, z=3.6 if socket else 0)
    kits |= {
        "speaker": speaker(Kit(uv, rects, frame)),
        "regulator": regulator(Kit(uv, rects, frame)),
        "screws_board": board_screws(Kit(uv, rects, frame)),
    }
    metal = Kit(uv, rects, frame)
    modulator(metal)
    out = {n: [k.make("bits_" + n, m["bits"])] for n, k in kits.items()}
    glue = Kit(uv, rects, frame)
    cone_glue(glue)
    out["speaker"].append(glue.make("bits_glue", m["glue"]))
    out["modulator"] = [metal.make("bits_modulator", m["metal"])]
    out["fixed"].insert(0, main_plate(m))
    return out


def speaker(k):
    """60 mm loudspeaker; its square magnet pot fills a hole in the board."""
    k.px(*lay.SPEAKER)
    a = lay.MAGNET / 2
    for s in (-1, 1):  # legs of the basket
        k.box(5, 17, 4.4, "black", x=s * 14.5, z=0.1, taper=-0.2)
        k.box(17, 5, 4.4, "black", y=s * 14.5, z=0.1, taper=-0.2)
    k.tube(
        [
            (17, 1.2),
            (28.6, 6.0),
            (31.0, 7.2),
            (31.0, 9.0),
            (30.4, 9.6),
            (29.4, 9.9),
            (28.4, 9.6),
            (27.6, 9.2),
            (26.9, 9.6),
            (26.1, 9.1),
            (25.4, 9.3),
            (24.8, 8.8),
        ],
        "black",
        "z",
        56,
    )
    # the cone itself, sampled from its own woven picture
    u0, v0, u1, v1 = k.rects["cone"][0]
    rings = []
    for r, z in ((24.8, 8.82), (6.6, 4.6)):
        rings.append(k._add([(r * math.cos(math.tau * i / 40), r * math.sin(math.tau * i / 40), z) for i in range(40)]))

    def tex(r, i):
        return (
            (u0 + u1) / 2 + (u1 - u0) * 0.5 * r / 26 * math.cos(math.tau * i / 40),
            (v0 + v1) / 2 + (v1 - v0) * 0.5 * r / 26 * math.sin(math.tau * i / 40),
        )

    k.f[-1:] = []  # the flat end of the rim gives way to the cone
    k.t[-1:] = []
    for i in range(40):
        j = i + 1
        k.poly(
            [rings[0] + i, rings[0] + j % 40, rings[1] + j % 40, rings[1] + i],
            [tex(24.8, i), tex(24.8, j), tex(6.6, j), tex(6.6, i)],
        )
    k.box(2 * a, 2 * a, 7.4, "dark", z=-6.2, floor=True, taper=0.0)
    k.px(*lay.SPEAKER, 0, 0, 180).tube([(11, 6.2), (11, 7.0), (10.6, 7.2)], "silver", "z", 32)
    k.tube([(1.4, 7.2), (1.4, 7.22)], "brass", "z", 10)
    return k


def cone_glue(k):
    """Dome of the loudspeaker and its two flexible leads under shiny black glue."""
    k.px(*lay.SPEAKER).tube(
        [(7.9, 4.6), (7.6, 5.4), (6.8, 6.4), (6.0, 7.2), (4.8, 7.9), (3.4, 8.3), (2.0, 8.55), (0.6, 8.6)],
        "transistor",
        "z",
        28,
    )
    for a in (-32, 212):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        way = ((6.5, 5.9), (9, 6.2), (12, 6.7), (15.5, 7.5), (18.3, 8.25), (19.4, 8.3))
        k.px(*lay.SPEAKER).wire([(q * c, q * s, z) for q, z in way], 1.25, "transistor", 12)
        k.on(X(lay.SPEAKER[0]) + 19.0 * c, Y(lay.SPEAKER[1]) + 19.0 * s).tube(
            [(1.7, 7.6), (1.7, 8.7), (1.3, 9.3), (0.5, 9.6)], "transistor", "z", 12
        )


def regulator(k):
    """5-volt regulator bolted to its black heat sink, with the insulating sheet under it."""
    x, y = lay.SINK
    k.px(x, y).box(24.4, 24.4, 0.4, "insulator", z=0.02)
    k.box(21.4, 22.4, 1.6, "black", z=0.45, floor=True)
    for s in (-1, 1):
        k.box(21.4, 1.5, 13.0, "black", y=s * 5.6, z=2.05)
        for i in range(5):
            k.box(1.7, 6.2, 13.0, "black", x=(i - 2) * 4.9, y=s * 8.4, z=2.05)
    k.box(12.6, 9.4, 1.2, "tin", x=-0.6, z=2.05)
    k.px(*lay.REG).box(8.8, 9.6, 3.4, "transistor", x=1.4, z=2.95, top="regulator", taper=0.2)
    for q in (-2.54, 0, 2.54):
        k.wire([(5.6, q, 4.4), (8.8, q, 4.4), (10.7, q, 3.2), (10.7, q, -0.4)], 0.5, "tin")
    k.px(1682, lay.REG[1]).tube([(3.0, 3.25), (3.0, 4.6), (2.6, 5.0), (1.9, 6.6)], "silver", "z", 12)
    k.box(2.6, 0.5, 0.05, "black", z=6.6)
    return k


def modulator(k):
    """Tin box that turns the picture into a television channel."""
    x, y, w, d, h = lay.CAN
    k.px(x, y).box(w - 0.6, d - 0.6, h - 0.4, "silver", z=0.3, floor=True)
    k.box(w, d, 6.0, "silver", z=h - 6.0, taper=0.15)
    for s in (-1, 1):  # folded tabs of the lid
        for i in range(4):
            k.box(3.0, 0.4, 1.4, "tin", x=(i - 1.5) * 9.6, y=s * (d / 2 + 0.1), z=h - 7.2)
    k.label("astec", 31, 17.2, -0.4, 2.6, h + 0.03)
    k.px(380, 173).tube([(2.5, h - 1.0), (2.5, h + 0.06)], "black", "z", 24)  # a hole through label and lid
    for a, b in ((-1, -1), (1, -1), (-1, 1), (1, 1)):  # feet through the board
        k.px(x, y).box(1.6, 0.5, 2.6, "tin", x=a * (w / 2 - 3), y=b * (d / 2 - 0.4), z=-2.2)


def board_screws(k):
    for x, y in lay.SCREWS:
        k.px(x, y, 0.05).screw(3.0, 0, 1.9)
        k.tube([(0.3, -10), (1.35, -8.4), (1.35, 0)], "steel", "z", 8)
    return k


# --- keyboard board ---------------------------------------------------------------------------


def switches():
    """Middle of every key switch in the case frame."""
    return [
        (prints.QX + (a + b) / 2 * prints.U, prints.QY + (2 - r) * prints.U, n) for n, a, b, r, _, _ in prints.keys()
    ]


def keyboard(m, uv, rects):
    f = key_frame()
    x0, x1, y0, y1 = (0 - lay.KX0) / lay.KSX, (lay.KW - lay.KX0) / lay.KSX, lay.KY(lay.KH), lay.KREAR
    sx = lambda p: (p - lay.KX0) / lay.KSX  # noqa: E731
    a, b, c, d = lay.SLOT
    cut = [geo.prism("t", rect(sx(a), lay.KY(d), sx(c), lay.KY(b)), "z", -5, 5, None)]
    cut += [geo.cylinder("t", r / lay.KSX, -5, 5, "z", None, (sx(x), lay.KY(y)), 16) for x, y, r in lay.HOLES]
    bare = inart.BARE / (1 + inart.BARE)
    ob = plate(
        "bits_keyboard",
        rect(x0, y0, x1, y1),
        -lay.KZ[1],
        KZ,
        m["keyboard"],
        cut,
        (0, bare, 1, 1),
        (0, 0, inart.BARE, bare),
        (x0, y0, x1, y1),
    )
    ob.data.transform(f)
    k = Kit(uv, rects, f)
    k.bumps(
        [(sx(x), lay.KY(y)) for x, y in inart.key_pads() if not 480 < x < 2220 or y < 1100],
        KZ + 0.01,
        0.95,
        1.2,
        down=False,
    )
    k.bumps([(sx(x), lay.KY(y)) for x, y in inart.small_pads()], KZ + 0.01, 0.75, 1.0, down=False)
    # small dark screws of the switch frame, and the peg
    for x, y in lay.KEY_SCREWS:
        k.on(sx(x), lay.KY(y), KZ).tube([(2.0, 0), (2.0, 0.7), (1.3, 1.3)], "steel", "z", 12)
        k.box(2.0, 0.45, 0.05, "black", z=1.3)
        k.box(0.45, 2.0, 0.05, "black", z=1.3)
    x, y = lay.PEG
    k.on(sx(x), lay.KY(y), KZ).tube([(1.9, 0), (1.9, 1.6), (1.4, 2.0)], "black", "z", 12)
    p, q, y0f, y1f = lay.FOAM
    k.on((sx(p) + sx(q)) / 2, (y0f + y1f) / 2, KZ).box(sx(q) - sx(p), y1f - y0f, 6.5, "foam", taper=0.2)
    # side of the keys: 4051, wire links, switches
    g = Kit(uv, rects, bits.Matrix.Identity(4))
    zc = lay.KZ[1] + 0.03
    g.on(lay.KX(lay.IC[0]), lay.KY(lay.IC[1]), zc, 90).dip(16, 7.62, "4051")
    for x, a, b in lay.LINKS:
        g.on(lay.KX(x), 0).wire(
            [
                (0, lay.KY(a), zc - 0.2),
                (0, lay.KY(a) - 0.4, zc + 0.6),
                (0, lay.KY(b) + 0.4, zc + 0.6),
                (0, lay.KY(b), zc - 0.2),
            ],
            0.34,
            "tin",
        )
    webs(g, zc)
    for x, y, name in switches():
        switch(g, x, y, zc)
        if name == "SPACE":
            for s in (-1, 1):
                guide(g, x, y, zc, s)
    ribbon(g)
    return [ob, k.make("bits_kbparts", m["bits"]), g.make("bits_kbkeys", m["bits"])]


def switch(k, x, y, z):
    """Low plate, four-sided housing with a rib from each corner, and the plunger: an open square tube with its contact strip."""
    k.on(x, y, z).box(19.04, 19.04, 2.6, "chip")
    r = math.sqrt(2)
    k.on(x, y, z, 45).tube([(7.8 * r, 2.6), (5.5 * r, 8.0), (4.5 * r, 8.0, "plunger"), (4.5 * r, 9.2, "plunger"), (3.5 * r, 9.2, "plunger"), (3.5 * r, 4.2, "socket")], "chip", "z", 4)  # fmt: skip
    for i in range(4):
        k.on(x, y, z, 45 + 90 * i).wire([(12.4, 0, 2.5), (11.0, 0, 3.9), (6.6, 0, 8.5)], 0.75, "chip")
        k.on(x, y, z, 90 * i).box(1.5, 1.5, 0.9, "socket", x=8.2, y=5.6, z=2.6)
    k.on(x, y, z).box(1.5, 0.5, 4.2, "spring", y=0.6, z=4.2)


def webs(k, z):
    """Black bridges between housings that stand further apart than their neighbours."""
    at = sorted((-y, x) for x, y, _ in switches())
    for (v, a), (w, b) in zip(at, at[1:], strict=False):
        if v == w and 19.5 < b - a < 26:
            k.on((a + b) / 2, -v, z).box(b - a - 19.05, 19.0, 2.6, "chip")


def guide(k, x, y, z, s):
    """Flat bracket that guides one end of the space bar: a bar from the row behind, a foot turned outwards and a gusset."""
    k.on(x, y, z).box(6.2, 15.8, 2.4, "chip", x=s * 55.5, y=1.6)
    k.box(9.4, 5.8, 2.4, "chip", x=s * 63.3, y=-3.4)
    k.box(1.6, 5.8, 5.4, "chip", x=s * 67.0, y=-3.4, taper=0.2)
    n = k._add([(s * p, q, h) for h in (0, 2.4) for p, q in ((58.6, -0.5), (64.8, -0.5), (58.6, 5.8))])
    flip = -1 if s < 0 else 1
    k.poly([n + 3, n + 4, n + 5][::flip], "chip")
    k.poly([n + 1, n + 2, n + 5, n + 4][::flip], "chip")


def ribbon(k):
    """14-way flat cable from the key side round the rear edge to its socket over the slot; case frame."""
    a, b = (lay.KX(p) for p in lay.RIBBON)
    way = [
        (138.5, 0.2),
        (139.4, 1.2),
        (142, 1.7),
        (146.6, 1.5),
        (148.95, 0.7),
        (149.1, -0.6),
        (148.95, -1.9),
        (146.0, -2.7),
        (141.0, -3.3),
        (136.0, -4.0),
        (133.0, -4.6),
    ]
    pts = [geo.Vector((0, y, z)) for y, z in way]
    u0, v0, u1, v1 = k.rects["ribbon"][0]
    v = (v0 + v1) / 2
    k.on(0, 0)
    up = []
    for i in range(len(pts)):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        up.append(geo.Vector((0, -t.z, t.y)) * 0.35)
    for s in (1, -1):
        p = k._add([(a, q.y + u.y * s, q.z + u.z * s) for q, u in zip(pts, up, strict=True)])
        r = k._add([(b, q.y + u.y * s, q.z + u.z * s) for q, u in zip(pts, up, strict=True)])
        for i in range(len(pts) - 1):
            idx, tex = [p + i, r + i, r + i + 1, p + i + 1], [(u0, v), (u1, v), (u1, v), (u0, v)]
            k.poly(idx[::-s], tex[::-s])
    for x in (a, b):  # sides
        n = k._add([(x, q.y + u.y * s, q.z + u.z * s) for s in (1, -1) for q, u in zip(pts, up, strict=True)])
        m = len(pts)
        for i in range(m - 1):
            idx = [n + i, n + i + 1, n + m + i + 1, n + m + i]
            k.poly(idx[::-1] if x == a else idx, "edge" if x == b else "ribbon")
    # socket: the long pins of the main board go into it
    x, y, n = lay.KEY_ROW
    cx, cy = -X(x), lay.frame()[0][1] + Y(y)
    k.on(cx, cy, 0, 0, 180).box(n * 2.54 + 1.6, 5.4, 3.4, "plug", z=2.6, floor=True, taper=0.1)
    k.box(n * 2.54 + 1.6, 2.6, 1.8, "plug", y=1.2, z=6.0)
    for i in range(n):
        q = (i - (n - 1) / 2) * 2.55
        k.box(1.2, 1.2, 0.05, "socket", x=q, z=6.02)
        k.wire([(q, 2.5, 5.0), (q, 4.4, 4.9), (q, 6.4, 4.6)], 0.38, "tin")


def keyboard_bolts(m, uv, rects):
    k = Kit(uv, rects, key_frame())
    for x, y in lay.KEY_BOLTS:
        k.on(-lay.KX(x), lay.KY(y), KZ + 0.02).screw(3.4, 0, 2.0)
        k.tube([(0.3, -9.5), (1.4, -8), (1.4, 0)], "steel", "z", 8)
    return [k.make("bits_kbscrews", m["bits"])]


def cap_stems(m, uv, rects):
    """Stem under every cap; it sits on the plunger."""
    k = bits.Kit(uv, rects)
    for x, y, _ in switches():
        k.at(x, y, 10.25).box(6.0, 6.0, 4.2, "socket", floor=True)
    return [k.make("bits_stems", m["bits"])]
