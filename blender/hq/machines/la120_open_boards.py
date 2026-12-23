"""The circuit boards of the LA120: logic and power board, regulator board, the two key boards.

Each is made flat with its upper left corner at (0, 0), x to the right, y upward, parts toward +z, and then stood up where it
belongs. Places: la120_layout.py.
"""

import math

import bits
import geo
from machines import la120_art as la
from machines import la120_case as case
from machines import la120_layout as lay
from machines.vt100_boards import board, drop, ring, stand
from machines.vt100_inside_art import chip_name


def chip(k, x, y, q, up=True):
    """Chip of a layout row in mm; `up`: its rows run up the board, the notch at the top."""
    _, _, pins, wide, _, kind = q
    k.at(x, y, 0, 180 if up else -90)
    if kind == "p":
        return
    k.dip(pins, wide, chip_name(q), kind == "r")


def part(k, x, y, up, col):
    """Small two-ended part: r resistor, d diode, g green, w white, c yellow bead."""
    k.at(x, y, 0, 90 if up else 0)
    ln, r = (6.2, 1.15) if col in "rg" else (4.6, 1.0) if col == "d" else (5.4, 1.3)
    tone = {"r": f"band{round(x * 7 + y) % 3}", "d": "cap", "g": "darkgreen", "w": "white", "c": "capor"}[col]
    z = r + 0.3
    k.m = k.m @ bits.Matrix.Translation((0, 0, z))
    k.tube([(r * 0.7, -ln / 2), (r, -ln / 2 + 0.6), (r, ln / 2 - 0.6), (r * 0.7, ln / 2)], tone, "x", 6)
    k.box(9.2, 0.5, 0.45, "pin", z=-0.2)
    for s in (-1, 1):
        k.box(0.5, 0.5, z, "pin", x=s * 4.4, z=-z)
    if col == "r":
        tones = ("red", "brass", "yellowcap", "black", "orangew")
        for i, dx in enumerate((-1.6, -0.5, 0.6)):
            ring(k, r * 1.05, dx, 0, tones[(round(x + y) * (i + 2)) % 5], 0.45)
    elif col == "d":
        ring(k, r * 1.05, 1.4, 0, "captop", 0.5)


def axial(k, x, y, ln, r, up, col, z=None, stripes=False):
    k.at(x, y, 0, 90 if up else 0).axial(ln, r, ln + 5, col, z=z, n=10)
    if stripes:
        for i, dx in enumerate((-0.3, -0.12, 0.06, 0.3)):
            ring(
                k,
                r * 1.04,
                dx * ln,
                r + 0.35 if z is None else z,
                ("wbrown", "red", "gold", "black")[(i + round(x)) % 4],
                1.3,
            )


def to3(k, x, y, z, up):
    """Steel-can power transistor with its two screws."""
    k.at(x, y, z, 90 if up else 0)
    pts = case.round_off([(-20, 0, 4.4), (0, -14.5, 13), (20, 0, 4.4), (0, 14.5, 13)], 5)
    lo, hi = k._add([(a, b, 0.2) for a, b in pts]), k._add([(a, b, 2.0) for a, b in pts])
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        k.poly([lo + i, lo + j, hi + j, hi + i], "crystal")
    k.poly([hi + i for i in range(n)], "crystal")
    k.tube([(10.6, 2.0), (10.4, 7.2), (9.4, 8.2)], "crystal", "z", 20)
    for s in (-1, 1):
        s0 = k.m
        k.m = k.m @ bits.Matrix.Translation((s * 15.1, 0, 2.0))
        k.screw(2.9, 0, 2.2)
        k.m = s0


def to220(k, x, y, z, way):
    """Flat power transistor screwed to the heat sink; legs to the l, r or d of the board."""
    k.at(x, y, z, {"r": 0, "l": 180, "d": -90}[way])
    k.box(16, 10.2, 1.3, "tin", x=-0.6, z=0.1)
    k.box(9.4, 10.0, 4.3, "transistor", x=2.6, z=0.3, taper=0.25)
    s0 = k.m
    k.m = k.m @ bits.Matrix.Translation((-5.2, 0, 1.4))
    k.screw(2.8, 0, 1.9)
    k.m = s0
    for q in (-1, 0, 1):
        k.box(6.0, 0.9, 0.5, "pin", x=10, y=q * 2.54, z=1.8)
        k.box(0.5, 0.9, z + 1.8, "pin", x=12.8, y=q * 2.54, z=-z)


def sink(m, name, q, holes=(), notch=None):
    """Aluminium bracket: a plate a little off the board, without its turned-out edges."""
    x0, y0, x1, y1 = q
    ob = geo.box(name, (x1 - x0, y1 - y0, 2.0), ((x0 + x1) / 2, -(y0 + y1) / 2, 3.2), m["alu"], 0)
    if holes:
        geo.cut(ob, [geo.cylinder("s", 2.9, 0, 9, "z", None, (x, -y), 8) for x, y in holes], m["alu"])
    for c in notch or ():
        a, b, c1, d = c
        geo.cut(ob, [geo.box("s", (c1 - a, d - b, 12), ((a + c1) / 2, -(b + d) / 2, -2), None, 0)], m["alu"])
    return ob


def white_plug(k, x, y, cols, rows, wires, turn=0, pitch=6.3, drop_=24):
    """White Mate-N-Lok plug in its header, the leads cut a little above it, tied."""
    k.at(x, y, 0, turn)
    w, d = cols * pitch + 2, rows * pitch + 2
    k.box(w + 1.6, d + 1.6, 9, "nylon", z=0.1, taper=0.2)
    k.box(w, d, 8, "nylon", z=9.1, taper=0.2)
    for s in (-1, 1):
        k.box(2.4, 5, 15, "nylon", x=s * (w / 2 + 1.6), z=0.4)
    n = 0
    for i in range(cols):
        for j in range(rows):
            u, v = (i - (cols - 1) / 2) * pitch, (j - (rows - 1) / 2) * pitch
            k.box(pitch * 0.62, pitch * 0.62, 0.05, "black", x=u, y=v, z=17.1)
            if n < len(wires):
                a = 6.283 * n / max(1, len(wires))
                k.wire(
                    [
                        (u, v, 15),
                        (u * 0.8, v * 0.8, 24),
                        (2.2 * math.cos(a), 2.2 * math.sin(a), 24 + drop_ * 0.6),
                        (2.2 * math.cos(a), 2.2 * math.sin(a), 24 + drop_),
                    ],
                    1.0,
                    wires[n],
                    5,
                )
                n += 1
    k.at(x, y, 24 + drop_ * 0.72, turn).tube([(3.6, 0), (3.6, 2.2)], "tie", "z", 10)


def logic(m, arts):
    br, k = arts["in_boards"], bits.Kit(arts["in_uv"], arts["in_rects"])
    ob = board(m, br, "logic", lay.LW, lay.LH)
    for q in lay.CHIPS.values():
        chip(k, q[0], -q[1], q)
    for x, y, up, col in lay.SMALL:
        part(k, x, -y, up, col)
    lx, rx = lay.LEFT_SINK, lay.RIGHT_SINK
    x4, y4 = lay.J4
    out = [
        sink(m, "sink_left", lx),
        sink(
            m,
            "sink_right",
            rx,
            lay.SINK_HOLES,
            [(x4 - 24, rx[1] - 2, x4 + 22, y4 + 20), (rx[0] + 77, y4 + 24, rx[0] + 87, 124)],
        ),
        *(  # both flanges run on over the gap, from the left plate to the right one
            geo.box("sink_flange", (rx[2] - lx[0], 2.0, lay.FLANGE), ((lx[0] + rx[2]) / 2, -y, 3.2), m["alu"], 0.5, 1)
            for y in (lx[1], lx[3])
        ),
    ]
    top = 5.2
    for x, y, up in lay.TO3:
        to3(k, x, -y, top, up)
    for x, y, way in lay.TO220:
        to220(k, x, -y, top, way)
    for x, y, ln, w in lay.CEMENT:
        axial(k, x, -y, ln, w / 2 - 0.4, False, "cement", z=top + w / 2 + 0.6)
    for x, y, ln, r in lay.WATT:
        axial(k, x, -y, ln * 0.72, r * 0.86, True, "band1", stripes=True)
    for x, y, ln, w in lay.YELLOW:
        axial(k, x, -y, ln * 0.8, w / 2 - 0.3, True, "yellowcap")
        ring(k, w / 2 * 0.93, -ln * 0.18, w / 2 + 0.05, "black", 1.4)
    for x, y, ln, w, up in lay.BLUE:
        axial(k, x, -y, ln, w / 2, up, "bluecap")
    for x, y, w, h in lay.FILM:
        k.at(x, -y).box(w, h, 11 if w > 10 else 8, "yellowcap", z=0.4, taper=0.5)
    for x, y in lay.METALCAN:
        k.at(x, -y).tube([(4.6, 0.8), (4.6, 1.3), (4.1, 1.5), (4.1, 6.0), (3.5, 6.6)], "captop", "z", 14)
    for x, y in lay.UPRIGHT:
        axial(k, x, -y, 15, 2.6, True, "band0", stripes=True)
    x, y, w, h = lay.CRYSTAL
    k.at(x, -y).box(w, h, 4.6, "crystal", z=0.5, taper=0.6)
    drop(k, lay.E42[0], -lay.E42[1], "bluecap", 9)
    for x, y, h in lay.FUSES:
        for s in (-1, 1):
            k.at(x, -y + s * h * 0.36).box(8.4, 8.4, 2, "clipdark", z=0.1)
            for t in (-1, 1):
                k.box(0.7, 7.4, 8, "clipdark", x=t * 3.7, z=2)
            k.at(x, -y, 6.4).tube(
                [(3.2, s * h * 0.28), (3.2, s * h * 0.47)][:: 1 if s > 0 else -1], "clipdark", "y", 12
            )
        k.at(x, -y, 6.4).tube([(2.9, -h * 0.28), (2.9, h * 0.28)], "fuseglass", "y", 12)
    white_plug(k, *(lay.J5[0], -lay.J5[1]), 3, 1, ("red", "wwhite"))
    white_plug(
        k,
        *(lay.J4[0], -lay.J4[1]),
        4,
        3,
        ("yellowcap", "black", "bluecap", "bluecap", "black", "yellowcap", "bluecap", "black"),
        drop_=34,
    )
    white_plug(k, *(lay.J2[0], -lay.J2[1]), 2, 3, ("darkgreen", "yellowcap", "black", "bluecap"))
    k.at(lay.J3[0], -lay.J3[1], top).box(30, 8, 8, "black")
    rainbow = ("wbrown", "red", "orangew", "yellowcap", "darkgreen", "bluecap", "wgrey", "wwhite", "black")
    for i in range(9):
        k.wire(
            [((i - 4) * 1.5, 0, 7), ((i - 4) * 1.5, 2, 24), ((i - 4) * 1.5, 14, 34), ((i - 4) * 1.5, 34, 36)],
            0.7,
            rainbow[i],
            5,
        )
    x, y = lay.J7
    k.at(x, -y).box(7, 15, 8, "red", z=0.2, taper=0.3)
    k.wire([(0, 0, 7), (1, -8, 16), (0, -30, 20), (-4, -52, 18)], 3.0, "wgrey", 8)
    x, y = lay.J6  # flat cable of the print head in its black header
    k.at(x, -y).box(33, 7, 9, "black", z=0.2)
    way = [((-14, 0, 9), (14, 0, 9)), ((-15, 4, 28), (13, 4, 28)), ((-34, 34, 38), (-6, 40, 38))]
    marks = [0.0]
    for i in range(1, 13):  # white with thin pink lines
        marks += [i / 13 - 0.005, i / 13 + 0.005]
    marks += [1.0]
    for off, turn in ((0.0, 1), (0.35, -1)):
        for i, (a, b) in enumerate(zip(marks, marks[1:])):
            q = [[u + (v - u) * t for u, v in zip(*w)] for w in way for t in (a, b)]
            n = k._add([(c[0], c[1] - off, c[2] - off * 0.6) for c in q])
            for r in (0, 2):
                k.poly([n + r, n + r + 1, n + r + 3, n + r + 2][::turn], "wpink" if i % 2 else "wwhite")
    x, y = lay.J8  # blue header with two latches, grey ribbon to the 25-pin socket
    k.at(x, -y).box(56, 9, 9, "jblue", z=0.2)
    k.box(50, 7, 7, "jblue", z=9.2, y=-1)
    for s in (-1, 1):
        k.box(3.2, 15, 7, "jblue", x=s * 30.5, y=-6, z=0.4)
        k.box(3.2, 5, 12, "jblue", x=s * 31.5, y=-13, z=0.4)
    n = k._add([(-23, -4, 14), (9, -4, 14), (-23, -16, 17), (9, -16, 17), (-23, -36, 14), (9, -36, 14)])
    for a in (0, 2):
        k.poly([n + a, n + a + 2, n + a + 3, n + a + 1], "wgrey")
        k.poly([n + a + 1, n + a + 3, n + a + 2, n + a], "wgrey")
    x, y = lay.J9  # option header
    k.at(x, -y).box(7.4, 62, 8.4, "jblue", z=0.2)
    k.box(5.0, 58, 0.06, "black", z=8.6)
    for i in range(20):
        for s in (-1, 1):
            k.box(0.7, 0.7, 0.9, "gold", x=s * 1.27, y=(i - 9.5) * 2.54, z=8.6)
    for x, y in lay.SCREWS:
        k.at(x, -y, 5.2 if y < 128 else 0)
        k.screw(3.6, 0, 2.4)
    # standing in the bay: seen from the rear, so x runs to -x
    x, y, z = lay.BOARD_AT
    return stand([ob, *out, k.make("bits_logic", m["inside"])], (-1, 0, 0), (0, 0, 1), (0, 1, 0), (x, y, z))


def regulator(m, arts, at):
    """Regulator board on its aluminium foot, standing across the tray of the supply."""
    br, k = arts["in_boards"], bits.Kit(arts["in_uv"], arts["in_rects"])
    ob = board(m, br, "regulator", lay.RW, lay.RH)
    for q in lay.REG_CHIPS:
        chip(k, q[0], -q[1], q, False)
    for i, (x, y) in enumerate(lay.REG_SMALL):
        part(k, x, -y, False, "rrdrrg"[i % 6])
    for x, y, ln, w in lay.REG_POWER:
        axial(k, x, -y, ln, w / 2, False, "cement", z=9)
    for x, y, d in lay.REG_CANS:
        k.at(x, -y).can(d, 21, "canblue")
    for x, y, w, h in lay.REG_BOX:
        k.at(x, -y).box(w, h, 7, "yellowcap" if w > 9 else "cap", z=0.4, taper=0.5)
    white_plug(
        k, lay.REG_J1[0], -lay.REG_J1[1], 4, 3, ("red", "black", "yellowcap", "orangew", "bluecap", "wwhite"), drop_=14
    )
    white_plug(k, lay.REG_J2[0], -lay.REG_J2[1], 3, 2, ("yellowcap", "black", "bluecap", "darkgreen"), drop_=14)
    y0, y1 = 84, lay.RH
    out = [geo.box("sink", (lay.RW - 3, y1 - y0, 3), (lay.RW / 2, -(y0 + y1) / 2, 1.0), m["alu"], 0.4, 1),
           geo.box("sink", (lay.RW - 3, 3, 20), (lay.RW / 2, -y1 + 1.5, 1.0), m["alu"], 0.4, 1)]  # fmt: skip
    for x, y in lay.REG_TO3:
        to3(k, x, -y - 1, 4.0, True)
    obs = [ob, *out, k.make("bits_regulator", m["inside"])]
    return stand(obs, (0, 0, -1), (0, -1, 0), (-1, 0, 0), at)


def keys(m, arts):
    """Both key boards under the caps, with the switches and their black frame; in the frame of the keyboard panel's slope."""
    br, k = arts["in_boards"], bits.Kit(arts["in_uv"], arts["in_rects"])
    top = -17.0  # face of the boards below the panel's face
    out = []
    for name, x, s, w, h, chips, plugs in (
        ("keyboard", lay.KEY_X, lay.KEY_S, lay.KW, lay.KH, lay.KEY_CHIPS, lay.KEY_J),
        ("pad", lay.PAD_X, lay.PAD_S, lay.NW, lay.NH, lay.PAD_CHIPS, [lay.PAD_J]),
    ):
        ob = board(m, br, name, w, h)
        kk = bits.Kit(arts["in_uv"], arts["in_rects"])
        for q in chips:
            chip(kk, q[0], -q[1], q, name == "pad")
        if name == "keyboard":
            for i, (px, py) in enumerate(lay.KEY_SMALL):
                part(kk, px, -py, True, "rrrcrd"[i % 6])
        for px, py in plugs:
            kk.at(px, -py).box(10.5, 22, 5, "black", z=0.1)
            kk.box(8, 20, 4, "wgrey", z=5.1)
        out += [geo.move(o, (x, s, top)) for o in (ob, kk.make("bits_" + name, m["inside"]))]
    caps, low = la.keys()
    for q in (*caps, *low):
        if q in low:
            continue
        x, y = q.x + q.w / 2, -(q.y + q.h / 2)
        k.at(x, y, top).box(15.4, 15.4, 9.5, "switchblack", z=0.1, taper=0.6)
        k.box(6.5, 6.5, 5.5, "switchblack", z=9.6)
    frame = geo.box("keyframe", (324, 104, 1.6), (-4, 76, top + 7.6), m["sheet"], 0)
    pad = geo.box("keyframe", (80, 98, 1.6), (218, 82, top + 7.6), m["sheet"], 0)
    for x, y in ((-160, 126), (-160, 40), (152, 126), (152, 40), (186, 128), (250, 128), (186, 36), (250, 36)):
        k.at(x, y, top).tube([(3.4, 0), (3.4, 8.8), (1.8, 8.8), (1.8, 10.4)], "black", "z", 8)
    out += [frame, pad, k.make("bits_switches", m["inside"])]
    return [case.tilt(o) for o in out]
