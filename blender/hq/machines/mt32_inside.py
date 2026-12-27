"""Inside the MT-32: main board with its chips, chassis, switch board, display unit, regulator. In the synthesizer's coordinates."""

import math

import bits
import geo
import pipeline as pl
from machines import mt32_board as bd
from machines import mt32_case as case
from machines import mt32_layout as lay

LEAN = math.degrees(math.atan2(-lay.OUT[0], lay.OUT[1]))  # turn about x that lays a flat board along the sloping face
INNER = 150.5  # inner sides of the case


def metals(a):
    return {
        "bits": pl.material("bits", "#ffffff", 0.5, tex=f"{a}/mt32_inside.png"),
        "sheet": pl.material("sheet", "#8e9584", 0.5, grain=a, normal=0.2),
    }


def kit(arts):
    return bits.Kit(arts["in"]["patch"], arts["in"]["rects"])


def slab(k, x0, x1, y0, y1, z0, z1, top, under, edge):
    """Board: printed face up, solder side down."""
    k.quad([(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], top)
    k.quad([(x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)], under)
    for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))):
        n = k._add([(*a, z0), (*b, z0), (*b, z1), (*a, z1)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def chip(k, name):
    x, y, pins, wide, turn, _, lines = bd.DIPS[name]
    k.at(*bd.spot(x, y), rz=turn)
    k.dip(pins, wide, name if isinstance(lines, str) else f"{lines}{pins}")


def chips(arts, role):
    k = kit(arts)
    for n, q in bd.DIPS.items():
        if q[5] == role:
            chip(k, n)
    return k


def qfp(arts, name):
    k = kit(arts)
    x, y, w, d, ow, od, nx, ny = bd.QFPS[name]
    k.at(*bd.spot(x, y))
    k.box(w, d, 2.7, "chip", z=0.35, top=name, taper=0.25)
    u0, v0, u1, v1 = k.rects["row"][0]
    for s in (-1, 1):
        for along, half, out, n in (((1, 0), w / 2, (d / 2, od / 2), nx), ((0, 1), d / 2, (w / 2, ow / 2), ny)):
            rows = [(out[0] - 0.3, 1.7), (out[0] + 0.9, 1.6), (out[0] + 1.9, 0.25), (out[1], 0.15)]
            pts = []
            for q, z in rows:
                for t in (-half + 0.3, half - 0.3):
                    pts.append((along[0] * t + (1 - along[0]) * s * q, along[1] * t + (1 - along[1]) * s * q, z))
            m = k._add(pts)
            for i in range(3):
                f = [m + 2 * i, m + 2 * i + 1, m + 2 * i + 3, m + 2 * i + 2]
                uv = [
                    (u0, v0 + (v1 - v0) * i / 3),
                    (u0 + (u1 - u0) * n / 30, v0 + (v1 - v0) * i / 3),
                    (u0 + (u1 - u0) * n / 30, v0 + (v1 - v0) * (i + 1) / 3),
                    (u0, v0 + (v1 - v0) * (i + 1) / 3),
                ]
                if (s > 0) == (along[0] == 1):
                    f, uv = f[::-1][-4:], uv[::-1]
                    f = [m + 2 * i + 2, m + 2 * i + 3, m + 2 * i + 1, m + 2 * i]
                k.poly(f, uv)
                k.poly(f[::-1], uv[::-1])
    return k


def la32(arts):
    k = kit(arts)
    x, y, w = bd.LA32
    k.at(*bd.spot(x, y))
    k.box(w, w, 2.4, "ceramic", z=1.1, floor=True)
    k.box(21.7, 21.7, 0.5, "steel2", z=3.5, top="la32", taper=0.2)
    for i in range(11):
        for j in range(11):
            if min(i, j, 10 - i, 10 - j) < 3 and (i + j) % 2 == 0:
                k.box(0.6, 0.6, 1.4, "gold", x=(i - 5) * 2.54, y=(j - 5) * 2.54, z=-0.2)
    return k


def cpu(arts):
    k = kit(arts)
    x, y, pins, wide = bd.CPU
    k.at(*bd.spot(x, y))
    ln = pins / 2 * 2.54
    k.box(wide - 1.3, ln + 1.0, 2.6, "ceramic", z=1.2, top="cpu", floor=True)
    k.box(11.4, 13.6, 0.4, "lid", z=3.8, y=0.2)
    for s in (-1, 1):
        for i in range(pins // 2):
            k.box(0.35, 1.1, 2.4, "gold", x=s * (wide / 2), y=-ln / 2 + 1.27 + i * 2.54, z=1.0)
            k.box(0.3, 0.5, 1.4, "gold", x=s * (wide / 2), y=-ln / 2 + 1.27 + i * 2.54, z=-0.3)
    return k


def mainboard(m, arts):
    """The board with everything that is not named on its own, sockets included."""
    k = kit(arts)
    k.at()
    x0, y1 = bd.LEFT, bd.REAR
    slab(k, x0, x0 + bd.W, y1 - bd.D, y1, bd.TOP - bd.THICK, bd.TOP, "main", "main_b", "pcbedge")
    for n, q in bd.DIPS.items():
        if q[5] in ("main", "opto"):
            chip(k, n)
    x, y, w = bd.SIP
    k.at(*bd.spot(x, y)).box(w, 2.6, 6.5, "chip", z=1)
    for x, y, d, h in bd.CANS:
        k.at(*bd.spot(x, y)).can(d, h)
        k.box(0.35, d * 0.8, 0.05, "capgrey", z=0.4 + h)
        k.box(d * 0.8, 0.35, 0.05, "capgrey", z=0.4 + h)
    for x, y, turn in bd.FILMS:
        k.at(*bd.spot(x, y), rz=turn)
        k.box(6.6, 2.8, 6.8, "film", z=1.6, taper=0.5, floor=True)
        for s in (-1, 1):
            k.box(0.5, 0.5, 2, "pin", x=s * 2.5, z=-0.1)
    for i, (x, y, turn) in enumerate(bd.DISCS):
        k.at(*bd.spot(x, y), rz=turn)
        col = "disco" if i in (13, 18, 19, 20, 21, 23, 26) else "discy"
        for s in (-1, 1):
            k.wire([(s * 2.5, 0, -0.2), (s * 2.0, 0.2, 2.2)], 0.3)
        r = 3.6
        keep = k.m.copy()
        k.m = (
            k.m
            @ bits.Matrix.Translation((0, 0.6, 1.4))
            @ bits.Matrix.Rotation(math.radians(-24), 4, "X")
            @ bits.Matrix.Translation((0, 0, r))
        )
        k.tube([(r * 0.55, -1.2), (r * 0.93, -0.8), (r, 0), (r * 0.93, 0.8), (r * 0.55, 1.2)], col, "y", 12)
        k.m = keep
    for x, y, turn, look in bd.AXIALS:
        k.at(*bd.spot(x, y), rz=turn)
        big = look in ("teal", "brown")
        k.axial(
            9.5 if big else 5.4 if look != "diode" else 3.8,
            1.9 if big else 1.05 if look != "diode" else 0.9,
            15 if big else 9.5,
            look,
        )
        for s, c in ((-0.28, "red"), (0.0, "brown"), (0.24, "gold")) if look in ("r1", "r2") else ():
            k.tube([(1.09, s * 5.4 - 0.3), (1.09, s * 5.4 + 0.3)], c, "x", 8)
    for x, y, turn in bd.TRANSISTORS:
        k.at(*bd.spot(x, y), rz=turn).box(4.6, 3.6, 4.8, "transistor", z=2.6, taper=0.2, floor=True)
        for i in (-1, 0, 1):
            k.box(0.45, 0.45, 2.8, "pin", x=i * 1.27, z=-0.1)
    for x, y, turn in bd.BEADS:  # two ferrite sleeves on one hoop of wire
        k.at(*bd.spot(x, y), rz=turn)
        for s in (-1, 1):
            k.tube([(1.75, 0.4), (1.75, 6.6)], "bead", "z", 10)
            k.m = k.m @ bits.Matrix.Translation((4.8, 0, 0))
        k.at(*bd.spot(x, y), rz=turn)
        k.wire([(0, 0, 6.5), (0.4, 0, 7.8), (2.4, 0, 8.3), (4.4, 0, 7.8), (4.8, 0, 6.5)], 0.4)
    for x, y, w, d in bd.CRYSTALS.values():
        k.at(*bd.spot(x, y)).box(w, d, 4.0, "xtal", z=0.5, taper=0.7)
    for n, (x, y, w, d) in bd.PLUGS.items():
        k.at(*bd.spot(x, y)).box(w, d, 7.0 if n != "CN3" else 5.6, "amberplug" if n == "CN3" else "nylon")
        k.box(w - 1.6, 1.4, 0.05, "black", y=-0.6, z=7.0 if n != "CN3" else 5.6)
    x, y, w, d = bd.CN5
    k.at(*bd.spot(x, y)).box(w, d, 9, "nylon")
    k.box(1.5, d - 2.4, 0.05, "black", x=-0.5, z=9)
    x, y = bd.SWITCH
    k.at(*bd.spot(x, y))
    k.box(11, 24, 11.5, "swwhite", y=-3, z=0.3, taper=0.3)
    k.box(12.4, 5, 12.2, "swblue", y=8.6, z=0.2, taper=0.2)
    k.box(4.4, 13, 4.4, "swwhite", y=16.6, z=5.6, floor=True)
    turns = 7
    k.wire(
        [
            (3.6 * math.cos(math.tau * i / 10), 11.4 + 9.4 * i / (10 * turns), 7.8 + 3.6 * math.sin(math.tau * i / 10))
            for i in range(10 * turns + 1)
        ],
        0.35,
        "steel2",
    )
    x, y, w, d, h = bd.TRIPLET
    k.at(*bd.spot(x, y))
    for i in (-1, 0, 1):  # three square housings with dark joints
        k.box(21.6, d, h, "jackbody", x=i * 22.2, y=-1.1, taper=0.4)
    k.box(w - 1, 6, h - 4, "black", y=2.2, z=1)
    x, y, w, d, h = bd.DCJACK
    k.at(*bd.spot(x, y)).box(w, d - 3, h, "jackbody", y=-3.4, taper=0.5)
    for x in bd.AUDIO.values():
        k.at(*bd.spot(x, 15.5)).box(11.6, 27, 13.2, "jackbody", y=-1.5, taper=0.3)
        k.box(4.5, 14, 0.3, "black", y=-3, z=13.2)
        k.box(11.8, 2.6, 8, "redtail", y=-16.2, z=0.4)
    return k.make("bits_main", m["bits"])


def screw_set(m, arts):
    k = kit(arts)
    for x, y in bd.SCREWS:
        k.at(*bd.spot(x, y))
        k.tube([(1.45, -6), (1.45, 0.3), (2.9, 0.3), (2.9, 1.3), (1.9, 2.0)], "black", "z", 12)
        for w, d in ((3.2, 0.7), (0.7, 3.2)):
            k.box(w, d, 0.05, "pin", z=2.0)
    return k.make("bits_screws", m["bits"])


def chassis(m, arts):
    """Paint inside, side walls (low behind, high at the front), top flange with three half-round notches, seven posts, seven screws from below."""
    y1, y0, z = lay.REAR - 1, -94.0, lay.FLOOR + 1
    out = [geo.box("liner", (2 * INNER, y1 - y0, 0.12), (0, (y0 + y1) / 2, z), m["sheet"], 0)]
    wall = geo.box("wall_liner", (2 * INNER, 0.12, 39.6), (0, y1 - 0.06, z), m["sheet"], 0)
    geo.cut(wall, case.wall_cuts())
    flange = geo.box("flange", (2 * INNER, 9, 1), (0, y1 - 4.4, 46), m["case"], 0)
    geo.cut(
        flange, [geo.cylinder("c", 4.4, 40, 50, "z", None, (bd.spot(x, 0)[0], y1 - 9), 20) for x in (4.3, 42.0, 220.3)]
    )
    out += [wall, flange]
    side = [(y1 - 14, z), (y1 - 14, 15), (-2, 15), (-1, 16), (-1, 34), (-2.5, 36), (-88, 36), (-90, 34), (-90, z)]
    out += [
        geo.prism("side", side, "x", s * INNER - 0.5 - s * 0.5, s * INNER + 0.5 - s * 0.5, m["sheet"]) for s in (-1, 1)
    ]
    k = kit(arts)
    for x, y in bd.SCREWS:
        px, py, _ = bd.spot(x, y)
        k.at(px, py).tube(
            [(3.2, z + 0.1), (3.2, bd.TOP - bd.THICK), (1.6, bd.TOP - bd.THICK), (1.6, z + 2)], "hexpost", "z", 6
        )
        k.at(px, py, lay.FLOOR, rx=180).tube([(2.8, 0), (2.8, 1.0), (1.8, 1.7)], "black", "z", 12)
    for x, y in ((-140, 95), (140, 95), (-140, -85), (0, -85), (140, -85)):
        k.at(x, y, lay.FLOOR, rx=180).tube([(2.8, 0), (2.8, 1.0), (1.8, 1.7)], "black", "z", 12)
    out.append(k.make("bits_posts", m["bits"]))
    return out


def regulator(m, arts):
    """7805 bolted to the side wall, its three legs down in a white plug."""
    k = kit(arts)
    x, y, z = INNER - 1.0, -21.0, 23.0
    k.at(x, y, z, ry=-90).box(15.5, 10.4, 1.3, "steel2", x=-2, z=0.1, floor=True)
    k.box(9.4, 10.2, 3.2, "chip", x=-5, z=1.4, taper=0.3)
    k.tube([(2.9, 1.4), (2.9, 2.6), (1.8, 3.2)], "steel2", "z", 6)
    k.at(x - 2.4, y, 14.2).box(7, 9.4, 3.2, "nylon", x=-0.4, z=-6.0, floor=True)
    for i in (-1, 0, 1):
        k.box(0.7, 0.9, 3.4, "pin", y=i * 2.5, z=-3)
    return k.make("bits_reg", m["bits"])


def on_face(k, x, s, d):
    """Next parts lie on the sloping face: x right, y up the slope, z out of it."""
    return k.at(*case.face(x, s, d), rx=LEAN)


def switchboard(m, arts):
    """Brown board behind the front panel: ten key switches and the green lamp; the potentiometer's board broken off its right end."""
    k = kit(arts)
    x0, x1 = -43.0, 107.0
    on_face(k, (x0 + x1) / 2, 22.0, -9.6)
    w = (x1 - x0) / 2
    slab(k, -w, w, -17.5, 17.5, 0, 1.6, "sw", "sw_b", "phenb")
    for _, x, row, _ in lay.BUTTONS:
        on_face(k, x, lay.ROWS[row], -8.0).box(6.2, 6.2, 3.2, "tact", taper=0.1)
        k.tube([(1.7, 3.2), (1.7, 4.3)], "black", "z", 12)
    on_face(k, lay.LED[0], lay.LED[1], -8.0).box(4.6, 2.2, 5.0, "greenled")
    for x in (-20, 5.0, 24, 46, 70, 98):
        on_face(k, x, 22.0, -8.0).axial(4, 0.95, 9.5, "r2")
    for x in (103.5, 46, -4):
        for s in (7.5, 36.5):
            on_face(k, x, s, -9.6)
            k.m = k.m @ bits.Matrix.Rotation(math.pi, 4, "X")
            k.tube([(2.8, 0), (2.8, 1.0), (1.8, 1.8)], "steel2", "z", 12)
            k.box(3, 0.6, 0.05, "black", z=1.8)
            k.box(0.6, 3, 0.05, "black", z=1.8)
    kx, ks = lay.KNOB
    on_face(k, 125.8, 24.6, -9.6)
    slab(k, -17.3, 17.3, -11, 11, 0, 1.6, "sw", "vr_b", "phenb")
    on_face(k, kx, ks, -8.0).box(12, 12.6, 4.4, "pot", taper=0.2)
    return k.make("bits_switches", m["bits"])


def shaft(m, arts):
    k = kit(arts)
    on_face(k, *lay.KNOB, -3.6).tube([(3.4, 0), (3.4, 4), (3.0, 4), (3.0, 9)], "steel2", "z", 14)
    return k.make("bits_shaft", m["bits"])


def display(m, arts):
    """Character display: board, black frame, the glass; ribbons leave at its left end."""
    k = kit(arts)
    x0, x1, s0, s1 = lay.LCD
    xm, sm = (x0 + x1) / 2, (s0 + s1) / 2
    on_face(k, xm, sm, -9.0)
    slab(k, -44, 44, -12.8, 12.8, 0, 1.6, "sw", "lcd_b", "pcbedge")
    k.box(80, 20, 4.6, "bezel", z=1.6, taper=0.3)
    k.box(72, 11.6, 2.4, "reflect", z=6.2)
    k.box(5, 12, 5, "nylon", x=-41, z=1.6)
    for x in (-24, 0, 24):  # chips under black drops on the back
        on_face(k, xm + x, sm, -9.0)
        k.m = k.m @ bits.Matrix.Rotation(math.pi, 4, "X")
        k.box(12, 9, 1.6, "chip", taper=1.2)
    return k.make("bits_display", m["bits"])
