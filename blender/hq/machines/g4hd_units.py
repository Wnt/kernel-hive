"""What stands in the case of the Power Mac G4 (FW 800): power supply, carriers and drives, fans, loudspeaker, the board
behind the power button, leads and plugs. Places: g4hd_layout.py; sources: g4hd.sources.md, "Inside".
"""

import math

import geo

from machines import g4hd_layout as lay
from machines.g4_units import DRIVE, MAIN, blades, bundle, neg, tray
from machines.g4hd_board import UNIT, X, Y, Z, Kit


def screw(k, at, right, up, r=2.8, h=1.7):
    k.axes(at, right, up).pan(r, h)


def rim(k, w, h, t, tall, col, z=0.0):
    """Four walls round a rectangle in the present frame."""
    for s in (-1, 1):
        k.box(w, t, tall, col, y=s * (h - t) / 2, z=z, floor=True)
        k.box(t, h - 2 * t, tall, col, x=s * (w - t) / 2, z=z, floor=True)


def loop(k, r, z, wire, col, n=28):
    pts = [(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n), z) for i in range(n + 1)]
    k.wire(pts, wire, col, 4)


# --- power supply ----------------------------------------------------------------------------------------------------


def power_supply(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    k = Kit(arts)
    k.block(x0, x1, y0, y1, z0, z1, "psu")
    k.pic("psu", (x1 + 0.1, y1 - 40.0, z1 - 43.0), Y, Z, 50, 60)
    for z in (z0 + 0.6, z1 - 2.0):  # folded seams
        k.block(x1, x1 + 0.6, y0, y1, z, z + 1.4, "psu")
    k.block(x1, x1 + 0.7, y0, y0 + 8.0, z0, z1, "psu")
    for y, z in ((y0 + 4, z1 - 10), (y0 + 60, z0 + 7), (y1 - 6, z0 + 7), (y1 - 6, z1 - 8)):
        screw(k, (x1 + 0.6, y, z), Y, Z, 2.4, 1.3)
    k.block(x1 - 12, x1 + 6, y0 - 6, y0 + 0.2, z0 + 52, z0 + 66, "steelgrey")  # tab that holds it in the case
    xc = (x0 + x1) / 2
    for z in (z0 + 31, z1 - 31):  # two small fans blow through its front
        k.axes((xc, y0 - 0.1, z), X, Z)
        k.tube([(26.5, 0), (26.5, 0.1)], "black", "z", 24)
        blades(k, 3.2, 25, 7, 9.0)
        for r in (12, 19, 26):
            loop(k, r, 5.0, 0.55, "plate", 20)
        for a in (0, 1):
            k.box(52 if a else 1.0, 1.0 if a else 52, 0.8, "plate", z=4.6)
    k.block(-80, -44, y1, 182.6, 252.6, 276, "psu")  # neck of the mains inlet
    k.block(-66, -46, 18, 40, z0 - 2.0, z0, "nylon", 0.3)  # bushing of the leads
    return [k.make("bits_psu", m["inside"])]


# --- carriers and drives -----------------------------------------------------------------------------------------------


def optical_carrier(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.CAGE
    k = Kit(arts)
    tray(k, x0, x1, y0, y1, z0, z1, "cage", ("-y", "+y"))
    k.block(x0, x1, y0 + 2, y1, 205.4, 206.4, "cage")
    k.pic("cageside", (x1 + 0.1, (y0 + y1) / 2, (z0 + z1) / 2), Y, Z, y1 - y0, z1 - z0)
    k.pic("cageside", (x0 - 0.1, (y0 + y1) / 2, (z0 + z1) / 2), neg(Y), Z, y1 - y0, z1 - z0)
    k.pic("laser", (24, (y0 + y1) / 2 - 2, z1 + 0.08), Y, neg(X), 136, 40)
    for y in (-140, -90, -40):
        for x in (-50, -30):
            k.at(x, y, z1).pan(1.6, 0.7)
    # screen over the lower bay; the upper one is open where the plugs go in
    u0, v0, u1, v1 = k.rects["rearcover"][0]
    half = (u0, v0, u1, (v0 + v1) / 2)
    k.block(x0, x1, y1 - 1.0, y1, z0, 206.0, "cage")
    for turn, y in ((neg(X), y1 + 0.05), (X, y1 - 1.05)):
        k.axes((0, y, (z0 + 206.0) / 2), turn, Z)
        k.quad([(-75, -21, 0), (75, -21, 0), (75, 21, 0), (-75, 21, 0)], half)
    for s in (-1, 1):
        k.block(s * 72 - 3.4, s * 72 + 3.4, y1 - 1, y1, 206, z1, "cage")
        k.block(s * 74.6 - 0.8, s * 74.6 + 0.8, y0 - 0.8, y0 + 0.4, z0 + 2, z1 - 2, "cage")
    screw(k, (x1, y1 - 8, z0 + 4), Y, Z, 2.4, 1.0)
    k.block(x1, x1 + 4.8, y0 + 8, y0 + 18, z1 - 9, z1 - 8, "cage")  # captive screw towards the button board
    k.at(x1 + 2.4, y0 + 13, z1 - 8).pan(2.4, 3.0)
    return [k.make("bits_cage", m["inside"])]


def super_drive(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    k = Kit(arts)
    k.block(x0, x1, y0 + 5, y1, z0, z1, "plate")
    k.block(x0, x1, y0, y0 + 5, z0, z1, "bezel")
    k.pic("bezel", (0, y0 - 0.1, (z0 + z1) / 2), X, Z, 146, z1 - z0)
    k.pic("bezel", (0, y0 - 0.1, (z0 + z1) / 2), X, Z, 146, z1 - z0)
    k.block(-66, 66, y0 + 22, y1 - 30, z1, z1 + 0.4, "steelgrey")
    k.block(-60, 60, y0 + 14, y1 - 12, z0 - 0.4, z0, "hd")
    for s in (-1, 1):
        for y in (-120, -40):
            screw(k, (s * 73.0, y, z0 + 10), (0, s, 0), Z, 1.6, 0.3)
    k.block(-6, 50, y1, y1 + 6, 211, 220, "black")  # forty contacts, power, jumpers, sound
    k.block(-64, -42, y1, y1 + 6, 210, 220, "ivory")
    k.block(-34, -20, y1, y1 + 4, 211, 218, "chip")
    k.block(56, 68, y1, y1 + 4, 211, 218, "chip")
    return [k.make("bits_optical", m["inside"])]


def hard_disk(m, arts):
    """120 GB disk standing on end, its lid with the label towards the door."""
    x0, x1, y0, y1, z0, z1 = lay.REAR_DISK
    yc, zc = (y0 + y1) / 2, (z0 + z1) / 2
    k = Kit(arts)
    k.block(x0 + 3, x1 - 4, y0, y1, z0, z1, "hd")
    k.axes((x1 - 4, yc, zc), Y, Z)
    k.slab(geo.rrect(y1 - y0 - 3, z1 - z0 - 4, 9, 4), 0, 4.0, "hd", "plate")
    k.pic("disk", (x1 + 0.06, yc, zc + 22), Y, Z, 88, 58)
    for y in (y0 + 6, y1 - 6):
        for z in (z0 + 8, zc, z1 - 8):
            screw(k, (x1, y, z), Y, Z, 2.0, 0.6)
    k.block(x0 + 1.4, x0 + 3, y0 + 4, y1 - 4, z0 + 2, z1 - 34, "boardgreen")
    for y, z, w, h in ((70, 140, 22, 22), (110, 150, 14, 20), (90, 180, 18, 12)):
        k.block(x0, x0 + 1.4, y - w / 2, y + w / 2, z - h / 2, z + h / 2, "chip")
    k.block(x0 + 3, x0 + 13, 74, 130, z0 - 0.6, z0, "black")
    k.block(x0 + 3, x0 + 13, 50, 70, z0 - 0.6, z0, "ivory")
    return [k.make("bits_disk", m["inside"])]


def rear_carrier(m, arts):
    """Upright carrier: two deep channels with rows of holes and slots, bridges above and below, the lever at the left."""
    x0, x1, y0, y1, z0, z1 = lay.REAR_BAY
    s = m["zinc"]
    out = []
    for a, b, inner in ((y0, y0 + 5.0, 1), (y1 - 5.0, y1, -1)):
        side = geo.box("carrier", (x1 - x0, 1.0, z1 - z0 - 6), ((x0 + x1) / 2, a + 0.5 if inner > 0 else b - 0.5, z0 + 3), s, 0)  # fmt: skip
        dots = [geo.prism("s", _circle(2.6, 8, x, z), "y", a - 4, b + 4, None)
                for x in (x0 + 10, x1 - 9) for z in [z0 + 16 + 12.6 * i for i in range(11)]]  # fmt: skip
        slots = [geo.prism("s", _slot((x0 + x1) / 2, z0 + 24 + 25 * i, 7, 15), "y", a - 4, b + 4, None) for i in range(5)]  # fmt: skip
        geo.cut(side, dots + slots)
        out.append(side)
        out.append(geo.box("carrier", (1.0, 5.0, z1 - z0 - 6), (x1 - 0.5, (a + b) / 2, z0 + 3), s, 0))
    for o in out:
        geo.move(o, UNIT)
    k = Kit(arts)
    k.block(x0, x0 + 1.0, y0 + 1, y1 - 1, z0 + 20, z1 - 14, "steelgrey")
    k.block(x0, x1, y0, y1, z1 - 3, z1 - 2, "steelgrey")
    k.block(x0 + 1, x1 - 8, y0 + 1, y0 + 8, z0 + 3, z0 + 4, "steelgrey")
    k.block(x0 + 1, x1 - 8, y1 - 8, y1 - 1, z0 + 3, z0 + 4, "steelgrey")
    k.block(x1 - 4, x1 + 1.4, y0 - 2.4, y0 - 1.4, 160, 184, "steelgrey", 0.3)  # lever
    k.block(x1 - 3, x1 - 2, y0 - 2.4, y0 + 0.4, 164, 180, "steelgrey")
    for y, d in ((y0 - 0.05, X), (y1 + 0.05, neg(X))):
        for z in (128, 214):
            screw(k, (-47, y, z), d, Z, 2.8, 1.2)
    return [*out, k.make("bits_carrier", m["inside"])]


def _circle(r, n, x, z):
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def _slot(x, z, w, h):
    return [(x + a, z + b) for a, b in geo.rrect(w, h, min(w, h) / 2 - 0.05, 4)]


def front_carrier(m, arts):
    """Empty in this configuration: a low steel frame for two more disks, one above the other."""
    x0, x1, y0, y1, z0, z1 = lay.FRONT_BAY
    s = m["zinc"]
    out = []
    for x in (x0 + 0.5, x1 - 0.5):
        side = geo.box("carrier", (1.0, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, z0), s, 0)
        geo.cut(side, [geo.prism("s", _circle(2.8, 8, y0 + 10 + 12 * i, z), "x", x - 5, x + 5, None) for i in range(9) for z in (z0 + 11, z0 + 45)]
                + [geo.prism("s", _slot(y0 + 20 + 25 * i, z, 15, 6), "x", x - 5, x + 5, None) for i in range(4) for z in (z0 + 24, z0 + 58)])  # fmt: skip
        out.append(side)
    for o in out:
        geo.move(o, UNIT)
    k = Kit(arts)
    k.block(x0 + 1, x1 - 1, y0, y1, z1 - 1.0, z1, "steelgrey")
    for x in (x0 + 1, x1 - 7):
        for z in (z0, z0 + 33):
            k.block(x, x + 6, y0 + 2, y1 - 2, z, z + 1.0, "steelgrey")
    k.block(x0 + 1, x1 - 1, y1 - 1, y1, z0 + 26, z0 + 38, "steelgrey")
    k.block(x0 + 1, x1 - 1, y0, y0 + 1, z0 + 26, z0 + 38, "steelgrey")
    k.block(x1, x1 + 6, y0 + 40, y0 + 62, z1 - 12, z1 - 11, "steelgrey", 0.3)  # lever
    k.block(x1, x1 + 1, y0 + 42, y0 + 60, z1 - 22, z1 - 11, "steelgrey")
    return [*out, k.make("bits_frontbay", m["inside"])]


# --- fans, loudspeaker, buttons ------------------------------------------------------------------------------------------


def lower_fan(m, arts):
    """120 mm fan on a steel bracket with the grille pressed out of it; a wire guard at the rear."""
    x0, x1, y0, y1, z0, z1 = lay.FAN
    fx, fz = (x0 + x1) / 2, (z0 + z1) / 2
    k = Kit(arts)
    # bracket at the front
    n = 40
    circ = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    sq = [(max(-60, min(60, 90 * a)), max(-60, min(60, 90 * b))) for a, b in circ]

    def web(face, back, outer, inner, col, rows=False):
        """Flat ring between two outlines, both faces and the edges."""
        a = [k._add([(p, q, z) for p, q in o]) for o, z in ((outer, back), (outer, face), (inner, face), (inner, back))]
        for r0, r1 in zip(a, a[1:] + a[:1], strict=True):
            for i in range(n):
                j = (i + 1) % n
                k.poly([r0 + i, r0 + j, r1 + j, r1 + i], col)

    def rad(r):
        return [(r * a, r * b) for a, b in circ]

    k.axes((fx, y0, fz), X, Z)  # own z looks to the front
    web(0.0, -1.0, sq, rad(56), "steelgrey")
    for r in (16, 27, 38, 49):
        web(0.0, -1.0, rad(r + 1.5), rad(r - 1.5), "steelgrey")
    k.tube([(9, -1.0), (9, 0.0)], "steelgrey", "z", 20)
    for turn in range(3):
        k.axes((fx, y0, fz), (math.cos(math.pi / 3 * turn), 0, math.sin(math.pi / 3 * turn)), (-math.sin(math.pi / 3 * turn), 0, math.cos(math.pi / 3 * turn)))  # fmt: skip
        k.box(112, 3.0, 1.0, "steelgrey", z=-1.0, floor=True)
    k.block(x0, x1, y0, y0 + 12, z1 - 1, z1, "steelgrey")
    k.block(x1 - 1, x1, y0, y0 + 10, z0, z1, "steelgrey")
    # black frame, blades, guard
    k.axes((fx, y1 - 36.4, fz), neg(X), Z)  # own z looks to the rear
    web(34.0, 0.0, [(p * 0.985, q * 0.985) for p, q in sq], rad(56.5), "fan")
    blades(k, 27, 55, 7, 21.0, "fanlabel")
    for r in (18, 27, 36, 45, 54):
        loop(k, r, 35.4, 0.75, "plate")
    for a in (45, 135):
        c, s = 62 * math.cos(math.radians(a)), 62 * math.sin(math.radians(a))
        k.wire([(-c, -s, 34.8), (c, s, 34.8)], 0.8, "plate", 5)
    for a in (-1, 1):
        for b in (-1, 1):
            k.axes((fx + 52.5 * a, y1 - 2.4, fz + 52.5 * b), neg(X), Z).pan(3.4, 2.0)
    return [k.make("bits_fan", m["inside"])]


def optical_fan(m, arts):
    """The fan that cools the battery side of the board: 60 mm, in a wall of grey foam on the door; its orange plug."""
    y0, y1, z0, z1 = lay.OPT_FAN
    yc, zc, w, h = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0
    k = Kit(arts)
    k.axes((89.6, yc, zc), Y, (0, 0, -1))
    rim(k, w, h, 7.0, 13.6, "foam")
    k.box(w - 14, h - 14, 9.6, "fan", z=0.4)
    n = 32
    circ = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    half = (w - 14.4) / 2
    sq = [(max(-half, min(half, 60 * a)), max(-half - 3, min(half + 3, 64 * b))) for a, b in circ]

    def web(outer, inner):
        a, b = (k._add([(p, q, 12.0) for p, q in o]) for o in (outer, inner))
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], "steelgrey")

    k.tube([(27.6, 10.02), (27.6, 10.04)], "black", "z", 28)
    blades(k, 11.2, 23.4, 7, 9.0)
    web(sq, [(24.6 * a, 24.6 * b) for a, b in circ])
    web([(18 * a, 18 * b) for a, b in circ], [(15.8 * a, 15.8 * b) for a, b in circ])
    k.tube([(9.0, 11.6), (9.0, 12.0)], "steelgrey", "z", 20)
    keep = k.m.copy()
    for a in range(4):
        k.on(yc, zc, 0, 45 + 90 * a)
        k.m.translation = keep.translation
        k.box(20, 2.2, 0.5, "steelgrey", x=16.5, z=11.5)
    for a, b in ((-1, -1), (1, 1)):
        k.axes((89.6 - 12.0, yc + a * 21, zc - b * 27), Y, (0, 0, -1)).pan(3.0, 1.8)
    # lead and plug
    py, pz = lay.at(*lay.FAN_B)
    for i, c in enumerate(("wred", "wblack")):
        k.lead([(80, y1 - 8, 236 + 2 * i), (78.4, y1 - 2, 238 + 2 * i), (78.4, y1 + 3, 247 + 2 * i), (75.4, py - 7, pz + 1 + 2 * i), (71, py - 2, pz - 1 + 2 * i)], 0.8, c, 5, 4)  # fmt: skip
    k.on(py, pz, 5.8).box(7.4, 6.0, 8.0, "orange", floor=True, taper=0.2)
    return [k.make("bits_opticalfan", m["inside"])]


def loudspeaker(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.SPEAKER
    k = Kit(arts)
    # box with rounded edges, its flat back to the case
    k.axes((0, y1, 0), neg(X), Z)
    ring = geo.rrect(x1 - x0, z1 - z0, 6, 4, -(x0 + x1) / 2, (z0 + z1) / 2)
    cx, cz = -(x0 + x1) / 2, (z0 + z1) / 2
    inner = [(cx + (p - cx) * 0.95, cz + (q - cz) * 0.95) for p, q in ring]
    a = [k._add([(p, q, d) for p, q in o]) for o, d in ((inner, -(y1 - y0) + 7), (ring, -(y1 - y0) + 9), (ring, -2.0), (inner, 0.0))]  # fmt: skip
    n = len(ring)
    for r0, r1 in zip(a, a[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([r0 + i, r0 + j, r1 + j, r1 + i], "boxwhite")
    k.poly([a[-1] + i for i in range(n)], "boxwhite")
    k.poly([a[0] + i for i in reversed(range(n))], "boxwhite")
    k.at()
    for x, z, r in (
        (x1 - 18, 326, 10.5),
        (x0 + 16, 322, 3.6),
    ):  # the driver shows through one hole, the other is its port
        k.axes((x, y1, z), neg(X), Z)
        k.tube([(r, 0), (r, 0.12), (r * 0.86, 0.12, "shade"), (r * 0.8, 0.16, "chip")], "steelgrey", "z", 22)
    # collar towards the grille of the front panel
    k.axes((0, y0 + 8, 330), X, Z).tube([(23, 0), (23, 7.4), (19, 7.4, "chip"), (12, 2.0, "chip")], "chip", "z", 24)
    k.block(x0 - 8, x0, y0 + 16, y0 + 17.2, 320, 334, "boxwhite")  # screw tab
    screw(k, (x0 - 4.4, y0 + 17.2, 327), neg(X), Z, 2.6, 1.6)
    return [k.make("bits_speaker", m["inside"])]


def button_board(m, arts):
    """Narrow board in a steel shield behind the power button and the headphone jack."""
    x0, x1, y0, y1, z0, z1 = lay.BUTTONS
    k = Kit(arts)
    tray(k, x0, x1, y0, y1, z0, z1, "plate", ("+z", "-y"))
    k.block(x0 + 1.4, x1 - 1.4, y0 + 1, y1 - 1.6, z1 - 5.0, z1 - 3.4, "boardgreen")
    k.block(-8, 18, y1 - 11, y1 - 2.4, z1 - 3.4, z1 + 3.0, "chip")
    for i in range(5):
        k.block(-5 + 4.4 * i, -4.2 + 4.4 * i, y1 - 7.4, y1 - 6.6, z1 + 3.0, z1 + 3.05, "gold")
    for x in (x0 + 14, x1 - 12):  # black pegs
        k.at(x, y0 + 9, z1 - 3.4).tube([(3.4, 0), (3.4, 2.4), (1.8, 2.4), (1.8, 5.0)], "chip", "z", 12)
    k.block(x1 - 15, x1 - 4, y0 + 1, y0 + 13, z0 + 3, z1 - 5.0, "black")  # jack
    k.block(-7, 7, y0 + 1, y0 + 7, z0 + 4, z1 - 5.0, "chip")  # switch and lamp
    for i in range(6):
        k.block(-32 + 5 * i, -30 + 5 * i, y0 + 6, y0 + 7.4, z1 - 3.4, z1 - 2.4, "mlcc" if i % 2 else "chip")
    for x in (x0 + 24, x1 - 26):
        k.block(x - 5, x + 5, y1, y1 + 0.2, z0 + 7, z0 + 13, "shade")
    return [k.make("bits_buttons", m["inside"])]


# --- leads and plugs ----------------------------------------------------------------------------------------------------

RISE, TIE = (-64.0, 30.0, 226.0), (50.0, 27.0, 50.0)  # top and loose end of the bundle
OPT_PLUG = (-53.0, 12.4, 215.0)
DISK_PLUG = (-52.0, 60.0, 90.0)


def leads(m, arts):
    """The bundle of the power supply down behind the optical carrier and over the floor, with its branches to the drives."""
    k = Kit(arts)
    bundle(
        k,
        [RISE, (-67, 30.5, 180), (-68, 30.6, 110), (-62, 30.4, 66), (-46, 31, 51), (-10, 30.5, 49), TIE],
        MAIN,
        1.6,
        1.9,
    )
    for at, ax in (((-68, 30.6, 150), Z), ((-66, 30.5, 84), Z), ((0, 28.8, 49), X)):  # cable ties
        if ax == Z:
            k.at(*at).box(5.6, 18.4, 2.6, "nylon", floor=True, taper=0.2)
            k.box(3.4, 4, 3.4, "nylon", x=3.8, y=5)
        else:
            k.at(*at).box(2.6, 18.6, 6.4, "nylon", z=-3.2, floor=True, taper=0.2)
            k.box(3.4, 4, 2.6, "nylon", y=5, z=3.0)
    k.at(RISE[0], RISE[1], RISE[2] - 1.4).box(6.4, 19.0, 3.0, "nylon", floor=True, taper=0.3)
    x, y, z = OPT_PLUG
    bundle(k, [(-63, 30, 196), (-57, 27, 190), (-52, 26, 196), (x, 24, 208), (x, 21.6, z)], [DRIVE], 1.9, 0)
    k.block(x - 10.4, x + 10.4, y - 3.8, y + 7.6, z - 4.4, z + 4.6, "plug", 0.4)
    x, y, z = DISK_PLUG
    bundle(k, [(-66, 34, 74), (-60, 44, 62), (-54, 54, 62), (x, y - 1, 72), (x, y, z - 7)], [DRIVE], 1.9, 0)
    k.block(x - 4.6, x + 4.6, y - 10, y + 10, z - 7.4, z + 7.0, "plug", 0.4)
    return [k.make("bits_leads", m["inside"])]


def power_plug(m, arts):
    k = Kit(arts)
    k.px(*lay.POWER, 8.4, 90).box(54.0, 12.2, 15.0, "chip", floor=True, taper=0.3)
    k.box(8, 2.0, 12, "chip", y=6.8, z=1)
    k.box(9, 0.1, 4, "white", y=-6.16, z=5)
    for i in range(12):
        for q in (-2.2, 2.2):
            k.box(2.8, 2.8, 0.2, "black", x=-23.1 + 4.2 * i, y=q, z=15.0)
    return [k.make("bits_powerplug", m["inside"])]


def ribbon_plug(k, w=55.4, blue=True):
    """Ribbon connector over a header, in the frame of on(): coloured body, black strain relief."""
    k.box(w, 6.4, 9.0, "ideblue" if blue else "chip", z=-4.4, floor=True)
    k.box(w + 3, 8.8, 4.0, "ideblue" if blue else "chip", z=4.6, floor=True)
    k.box(w - 2, 5.6, 4.6, "chip", z=8.6, taper=0.4)


def optical_plug(m, arts):
    """Board end of the optical drive's flat cable, with a flap of the ribbon to pull it by."""
    k = Kit(arts)
    k.px(*lay.ATA33, 9.6)
    ribbon_plug(k)
    k.on(0, 0, 0)
    y, z = lay.at(*lay.ATA33)
    k.ribbon([(lay.FACE - 21, y, z), (lay.FACE - 29, y, z + 0.5), (lay.FACE - 37, y, z - 2.0), (lay.FACE - 44, y, z - 7.0)], 50, Y, 3, t=0.5)  # fmt: skip
    return [k.make("bits_opticalplug", m["inside"])]


def drive_plug(k):
    """The drive end, plugged into the back of the optical drive."""
    y = lay.DRIVE[3] + 6
    k.block(-6, 50, y, y + 8, 211.4, 219.6, "chip", 0.3)
    k.block(-5, 49, y + 8, y + 11, 213, 218, "chip", 0.3)


def disk_plug(m, arts):
    """Plug of the ATA 100 cable: it goes in from the hinge, flat along the board."""
    y, z = lay.at(*lay.ATA100)
    k = Kit(arts)
    k.block(lay.FACE - 9.4, lay.FACE - 0.6, y - 28, y + 28, z - 14.0, z - 4.4, "ideblue", 0.0)
    k.block(lay.FACE - 7.6, lay.FACE - 2.4, y - 26, y + 26, z - 17.6, z - 14.0, "chip")
    return [k.make("bits_diskplug", m["inside"])]


def fan_plug(m, arts):
    k = Kit(arts)
    k.px(*lay.FAN_A, 5.8).box(8.0, 6.2, 8.0, "orange", floor=True, taper=0.2)
    return [k.make("bits_fanplug", m["inside"])]


def small_plugs(m, arts):
    """Plugs of the button board's ribbon and of the loudspeaker, side by side on the board."""
    k = Kit(arts)
    k.px(*lay.PANEL, 9.6).box(15.0, 6.6, 9.4, "chip", z=-4.0, floor=True, taper=0.2)
    k.box(16.4, 3.0, 2.0, "chip", z=5.4)
    k.px(*lay.SPEAK, 5.8).box(8.0, 6.2, 8.0, "orange", floor=True, taper=0.2)
    return [k.make("bits_smallplugs", m["inside"])]


def disk_ribbon(m, arts):
    """The black flat cable from the rear disk down to the floor and towards the hinge; it stays in the case."""
    k = Kit(arts)
    x, y = lay.REAR_DISK[0] + 8.0, 102.0
    k.block(x - 4.6, x + 4.6, y - 28, y + 28, 88.4, 97.0, "chip", 0.3)
    k.block(x - 3.0, x + 3.0, y - 26, y + 26, 85.4, 88.4, "chip")
    k.ribbon([(x, y, 85.6), (x, y, 72), (x + 5, y, 52), (x + 20, y, 42.0), (x + 50, y, 40.4), (34, y - 4, 40.6), (54, y - 12, 42.6)], 50, Y, 4, t=0.5)  # fmt: skip
    k.pic("tab", (0, y + 4, 41.4), Y, neg(X), 40, 13)
    k.block(-24, -20, y - 28, y + 28, 41.6, 43.0, "chip", 0.2)  # clamp
    return [k.make("bits_diskribbon", m["inside"])]


def front_wiring(m, arts):
    """Ribbon of the button board and lead of the loudspeaker: down the far wall and over the floor in their guides."""
    k = Kit(arts)
    y = -134.0
    k.block(-5, 15, -150.4, -143.6, 275.1, 280.6, "chip", 0.3)
    k.ribbon([(5, -147, 280.4), (0, -146, 285.0), (-24, -141, 285.4), (-62, y, 284.0), (-82, y, 276), (-86.6, y, 262)], 12.7, Y, 4, t=0.5)  # fmt: skip
    k.ribbon([(-86.6, y, 262), (-86.6, y, 160), (-86.6, y, 64)], 12.7, Y, 1, t=0.5)
    k.ribbon([(-86.6, y, 64), (-84.6, y, 48), (-74, y, 41.4), (-40, y, 40.4), (-10, y + 4, 40.6), (14, y + 8, 44.0)], 12.7, Y, 4, t=0.5)  # fmt: skip
    run = [(-41.4, -112, 312), (-60, -112, 311), (-82, -114, 300), (-86, -116, 280), (-86, -117, 160), (-86, -117, 62), (-80, -117, 43), (-60, -116, 41.4), (-10, -110, 41.4), (14, -106, 45.0)]  # fmt: skip
    for d in (-0.95, 0.95):
        k.lead([(a, b + d, c) for a, b, c in run], 0.85, "wblack", 5, 3)
    for z in (240, 110):
        k.block(-88, -85.2, -124, -121, z, z + 5, "nylon", 0.3)
    return [k.make("bits_frontwiring", m["inside"])]


__all__ = ["DRIVE", "MAIN", "RISE", "TIE", "UNIT"]
