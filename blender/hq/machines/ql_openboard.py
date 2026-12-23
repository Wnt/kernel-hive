"""The main board of the Sinclair QL with everything on it, and its loose chips.

SCALED     places: ql_layout.py.  Shapes and colours: photos of an opened Issue 6 machine, see ql.sources.md.
ESTIMATE   heights of the parts over the board, the reset switch, the bodies of the NET jacks behind the case.
"""

import math

import bits
import geo
import inside
from machines import ql_case as case
from machines import ql_layout as lay
from machines import ql_ports as ports
from machines.sam_open_board import sheet, to92

ZB = lay.ZB


def on(k, page, px, py, rz=0.0, z=0.0):
    x, y = lay.at(page, px, py)
    return k.at(x, y, ZB + z, rz)


def dab(k, w, d, x, y, z, col, down=False):
    """Flat patch, for what is only ever seen from one side."""
    n = k._add([(x + s * w / 2, y + t * d / 2, z) for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    k.poly([n + 3, n + 2, n + 1, n] if down else [n, n + 1, n + 2, n + 3], col)


def ring(k, x, y, z, r, col, n=16, h=0.05):
    k.at(x, y, z).tube([(r, 0), (r, h)], col, "z", n)


def axials(k):
    for i, (name, page, px, py, up, kind) in enumerate(lay.AXIAL):
        on(k, page, px, py, 90 if up else 0)
        if kind == "r":
            k.axial(
                6.2,
                1.14,
                10.16,
                "resistor",
                "r90" if name == "R90" else "b0" if name == "R51" else f"r{i * 7 % 4}",
                n=6,
            )
        elif kind == "g":
            k.axial(5.0, 1.25, 10.16, "resistor", "g0", n=6)
        elif kind == "d":
            k.axial(4.2, 0.95, 10.16, "resistor", "d0", n=6)
        elif kind == "y":
            k.axial(6.2, 1.14, 10.16, "resistor", "y0", n=6)
        elif kind in ("green", "coil"):
            k.axial(8.6, 1.9, 13.0, "greenbead" if kind == "green" else "copper", n=8)


def cans(k):
    for i, (_, page, px, py, flat, ln, dia) in enumerate(lay.LYING):
        on(k, page, px, py, (0 if flat else 90) + (180 if i % 2 else 0))
        r, h = dia / 2, ln / 2
        z = r + 0.2
        keep = k.m
        k.m = keep @ bits.Matrix.Translation((0, 0, z))
        k.tube(
            [
                (r * 0.55, -h, "black"),
                (r * 0.94, -h, "capblue"),
                (r, -h + 0.5),
                (r, h - 2.6),
                (r * 0.92, h - 2.0),
                (r, h - 1.4),
                (r, h - 0.4),
                (r * 0.9, h, "captop"),
                (r * 0.5, h, "captop"),
            ],
            "capblue",
            "x",
            14,
            "elec",
        )
        k.m = keep
        for s in (-1, 1):
            k.wire([(s * h, 0, z), (s * (h + 1.4), 0, z), (s * (h + 1.6), 0, -0.2)], 0.34)
    for i, (_, page, px, py, dia, h, col) in enumerate(lay.STANDING):
        on(k, page, px, py, i * 37 % 90)
        if col == "bead2":  # dipped tantalum bead
            r = dia / 2
            k.tube([(r * 0.4, 0.6), (r * 0.95, 1.8), (r, 3.4), (r * 0.8, 5.4), (r * 0.3, h)], col, "z", 10)
        else:
            k.can(dia, h, "capblue", "elec")


def transistors(k):
    for _, page, px, py, turn in lay.SMALL:
        on(k, page, px, py, turn)
        to92(k)


def crystals(k, tin):
    """HC-18 cans on their leads and the small tuning-fork crystal lying down; `tin` = kit of the bare metal."""
    for name, page, px, py, flat in lay.CRYSTALS:
        on(k, page, px, py, 0 if flat else 90)
        for s in (-1, 1):
            k.wire([(s * 2.45, 0, -0.2), (s * 2.45, 0, 2.0)], 0.25)
        k.m = (
            k.m
            @ bits.Matrix.Translation((0, 0, 0.8))
            @ bits.Matrix.Rotation(math.radians(-8 if name == "X1" else -14), 4, "X")
        )
        tin.m = k.m
        inside.crystal(tin, True, 11.0, 12.6)
        if name == "X4":
            keep = k.m
            k.m = keep @ bits.Matrix.Rotation(math.radians(90), 4, "X")
            k.label("mhz", 7.6, 9.6, 0, 6.4, 1.72)
            k.m = keep
    on(k, *lay.X2, -20)
    k.wire([(-3.4, 0.5, -0.2), (-3.2, 0.5, 1.4), (-2.0, 0.4, 1.7)], 0.22)
    k.wire([(-3.4, -0.5, -0.2), (-3.2, -0.5, 1.4), (-2.0, -0.4, 1.7)], 0.22)
    k.m = k.m @ bits.Matrix.Translation((0, 0, 1.7))
    tin.m = k.m
    tin.tube([(1.2, -2.0), (1.5, -1.8), (1.5, 5.4), (1.1, 6.0)], "crystal", "x", 10)


def sockets(k):
    """They stay on the board when their chips come out; the one of the processor is dark red."""
    for part, _, page, px, py, pins, wide, high, *_ in lay.CHIPS:
        if not high:
            continue
        col = "socketred" if part == "ic_cpu" else "socket"
        on(k, page, px, py)
        ln, w = pins * 1.27, 15.24 if wide else 7.62
        for s in (-1, 1):
            k.box(3.2, ln + 0.4, high, col, x=s * w / 2)
            k.box(w - 3.2, 2.2, high - 0.5, col, y=s * (ln / 2 - 1.0))
            for i in range(pins // 2):
                dab(k, 1.1, 1.3, s * w / 2, (i - (pins / 2 - 1) / 2) * 2.54, high + 0.04, "pin")
        k.box(w - 3.2, 2.2, high - 0.5, col)


def bus(k):
    """White 64-way connector of the expansion slot: its mouth looks to the left end of the case."""
    y0, y1, z = 20.6, 111.0, ZB + 0.1
    cy, ln = (y0 + y1) / 2, y1 - y0
    k.at(0, 0, 0)
    k.box(9.0, ln, 10.6, "viking", x=88.2, y=cy, z=z, floor=True)
    for s in (-1, 1):
        k.box(9.4, 5.2, 11.4, "viking", x=88.6, y=cy + s * (ln / 2 - 2.0), z=z)
        ring(k, 88.6, cy + s * (ln / 2 - 2.0), z + 11.4, 1.4, "black")
        k.at(0, 0, 0).box(8.0, 2.0, 7.4, "viking", x=79.8, y=cy + s * (ln / 2 - 3.6), z=z + 1.4, floor=True)
    k.box(8.0, ln - 5.2, 1.5, "viking", x=79.8, y=cy, z=z + 8.7, floor=True)
    k.box(8.0, ln - 5.2, 1.5, "viking", x=79.8, y=cy, z=z + 0.2, floor=True)
    k.box(0.1, ln - 9.0, 7.0, "coil", x=83.62, y=cy, z=z + 1.7)
    k.label("viking", 7.6, 76.0, 79.8, cy, z + 10.24)
    for i in range(32):
        y = 105.2 - 2.54 * i
        for x, h in ((95.6, 3.0), (98.14, 6.2)):
            k.wire([(92.4, y, ZB + h), (x, y, ZB + h), (x, y, ZB - 0.2)], 0.32, "pinrow")
        for h in (4.0, 6.6):
            k.box(0.5, 0.7, 0.6, "gold", x=83.3, y=y, z=ZB + h)


def rom_port(k):
    """Black edge connector for ROM cartridges; its mouth is right behind the case's small cover."""
    x, z = 136.6, ZB + 0.1
    k.at(x, 0, z)
    k.box(43.4, 14.0, 1.6, "black", y=121.6, floor=True)
    k.box(43.4, 14.0, 1.6, "black", y=121.6, z=8.6, floor=True)
    for s in (-1, 1):
        k.box(2.4, 14.0, 7.0, "black", x=s * 20.5, y=121.6, z=1.6)
    k.box(38.6, 1.0, 7.0, "socket", y=115.6, z=1.6)
    k.box(43.4, 4.0, 10.8, "black", y=112.8, taper=0.5)
    for i in range(15):
        for h in (2.6, 6.6):
            k.box(1.1, 8.0, 0.35, "gold", x=(i - 7) * 2.54, y=120.2, z=h, floor=True)
    k.at(0, 0, 0)
    for i in range(16):
        u = 117.2 + 2.54 * i
        k.wire([(u, 111.0, ZB + 6.6), (u, 108.7, ZB + 6.4), (u, 108.7, ZB - 0.2)], 0.36, "pinrow")
        k.wire([(u, 111.0, ZB + 9.0), (u, 106.4, ZB + 8.6), (u, 106.4, ZB - 0.2)], 0.36, "pinrow")


def six_ways(k):
    """What the four serial and control sockets look like from inside the case."""
    for x in case.SER.values():
        k.at(x, 0, ZB)
        for s in (-1, 1):
            k.box(2.6, 12.6, 10.6, "black", x=s * 9.9, y=122.4, taper=0.2)
            k.box(1.6, 4.4, 12.4, "black", x=s * 7.8, y=117.2)
        k.box(17.2, 13.0, 5.3, "black", y=122.6)
        k.box(14.0, 4.6, 1.6, "black", y=117.0, z=11.6, floor=True)
        k.box(13.8, 0.1, 6.2, "socket", y=115.95, z=5.3)
        for i in range(6):
            u = (i - 2.5) * 1.9
            k.wire([(u, 116.2, 10.2), (u, 115.2, 7.4), (u, 115.4, 3.2), (u, 117.4 + 2.2 * (i % 2), 1.2)], 0.3, "copper")


def modulator(k, tin):
    """Two tin halves, the maker's label and the hole over the tuning core."""
    x0, x1, y0, y1, top = lay.MOD
    cx, cy, w, d = (x0 + x1) / 2, (y0 + y1) / 2, x1 - x0, y1 - y0
    k.at(cx, cy, ZB)
    tin.at(cx, cy, ZB).box(w - 0.8, d - 0.8, 8.0, "tinbox", z=0.2)
    tin.box(w, d, top - ZB - 7.4, "tinbox", z=7.4, taper=0.25, floor=True)
    for s in (-1, 1):  # joint of the halves and the slots in the rim of the upper one
        k.box(w - 1.0, 0.06, 0.5, "coil", y=s * (d / 2 - 0.37), z=6.9)
        for i in (-1, 0, 1):
            k.box(1.3, 0.06, 2.8, "black", x=i * 13.0, y=s * d / 2, z=7.4)
    k.label("astec", 29.6, 15.4, -1.6, 2.6, top - ZB + 0.04)
    for r, col, h in ((2.7, "steelgrey", 0.05), (2.3, "black", 0.07), (1.2, "coil", 0.09), (0.5, "black", 0.11)):
        ring(k, cx + 14.0, cy - 5.4, top, r, col, 18, h)


def rear(k):
    """Bodies of the sockets behind the closed model's own faces, reset switch, plug for the regulator."""
    for x, _ in ports.NETS:
        k.at(x, 0, ZB).box(11.4, 8.4, 10.4, "black", y=120.4, taper=0.2)
        k.box(11.8, 1.9, 1.2, "black", y=125.5)
        k.box(13.4, 5.0, 1.74, "edgedark", y=127.3, z=-1.67)  # edge of the board, as dark as in the closed model
        for s in (-1, 0, 1):
            k.box(1.8, 0.3, 7.0, "tin", x=s * 3.4, y=116.1, z=0)
        k.box(3.4, 6.4, 0.3, "tin", x=1.0, y=120.4, z=10.4)
    x0, x1, y0, y1 = lay.SWITCH
    k.at(0, (y0 + y1) / 2, ZB).box(14.0, 8.6, 8.8, "black", x=x0 + 8.0, taper=0.15)
    k.box(x1 - x0 - 17.0, 2.6, 2.6, "steelgrey", x=(x0 + 15.0 + x1 - 2.0) / 2, y=2.2, z=4.4, floor=True)
    for i in range(6):
        k.box(0.8, 0.3, 1.6, "tin", x=x0 + 3 + i * 2.0, y=-4.5)
    x, y = lay.MOLEX
    k.at(x, y, ZB).box(8.4, 5.2, 9.6, "molex", taper=0.1)
    for i in range(3):
        k.box(1.5, 1.6, 0.05, "black", x=(i - 1) * 2.54, z=9.6)
    for x, y in lay.HBC:
        k.at(x, y, ZB).box(18.6, 5.2, 4.6, "socket", taper=0.1)
        for i in range(7):
            for s in (-1, 1):
                k.box(1.0, 1.0, 0.05, "gold", x=(i - 3) * 2.54, y=s * 1.27, z=4.6)


def headers(k):
    for _, page, a, b, n in lay.ROWS:
        x = (lay.X(page, a) + lay.X(page, b)) / 2
        w = n * 2.54 + 4.4
        k.at(x, lay.ROW_Y, ZB)
        for s in (-1, 1):
            k.box(w, 1.5, 8.4, "black", y=s * 1.7)
            k.box(1.6, 1.9, 8.4, "black", x=s * (w - 1.6) / 2)
        k.box(w - 3.2, 1.9, 4.6, "socket")
        for i in range(n):
            k.box(0.9, 0.4, 2.6, "tin", x=(i - (n - 1) / 2) * 2.54, y=0.7, z=4.6)
            k.box(1.1, 0.06, 1.1, "viking", x=(i - (n - 1) / 2) * 2.54, y=-2.47, z=6.4, floor=True)
    k.at(*lay.LED_PLUG, ZB).box(2.6, 15.6, 5.6, "black", taper=0.05)
    for i in range(6):
        k.box(0.64, 0.64, 4.6, "gold", y=(i - 2.5) * 2.54, z=5.6)
    k.at(329.6, 126.5, ZB).box(9.0, 0.3, 3.7, "black")  # dark foot under the aerial socket


def mainboard(m, arts, own):
    """[objects] of the board; `own` = the closed model's sockets, which are soldered to it."""
    holes = [(x, y, 4.3) for x, y in lay.POSTS] + [(x, y, 1.7) for x, y in lay.BOARD_SCREWS]
    ob = sheet("board", lay.OUTLINE, ZB, lay.THICK, m["boards"], arts["boards"], "top", "solder", lay.BOARD, holes)
    k, tin = (bits.Kit(arts["in_uv"], arts["in"]) for _ in range(2))
    for f in (axials, cans, transistors, sockets, bus, rom_port, six_ways, rear, headers):
        f(k)
    for f in (crystals, modulator):
        f(k, tin)
    for part, ref, page, px, py, pins, wide, _, rows, _ in lay.CHIPS:
        if part == "mainboard":
            short(on(k, page, px, py), pins, 15.24 if wide else 7.62, "RAM" if rows == lay.RAM_LINES else ref)
    return [ob, k.make("bits_fixed", m["bits"]), tin.make("bits_tin", m["plated"]), *own]


def short(k, pins, wide, ref):
    """Chip whose body ends 0.8 mm past the last pin on either side less than bits.dip makes it: 19.3 mm with 16 pins."""
    first = len(k.v)
    k.dip(pins, wide, ref)
    y0 = k.m.translation.y
    ends = pins * 1.27 + 0.5
    for v in k.v[first : first + 12]:  # the twelve corners of the body
        v.y = y0 + (v.y - y0) * (ends - 1.0) / ends


def board_screws(m, arts):
    k = bits.Kit(arts["in_uv"], arts["in"])
    for x, y in lay.BOARD_SCREWS:
        k.at(x, y, ZB).tube([(3.4, 0), (3.4, 0.5)], "fibre", "z", 16)
        k.tube([(2.7, 0.5), (2.7, 1.4), (1.6, 2.2, "rustdark")], "rust", "z", 14)
        for w, d in ((2.8, 0.6), (0.6, 2.8)):
            k.box(w, d, 0.05, "black", z=2.18)
        k.tube([(1.0, -5.0), (1.4, -4.4), (1.4, 0)], "pin", "z", 8)
    return [k.make("bits_bscrews", m["bits"])]


def chips(m, arts):
    out = {}
    for part, ref, page, px, py, pins, wide, high, *_ in lay.CHIPS:
        if part == "mainboard":
            continue
        k = out.setdefault(part, bits.Kit(arts["in_uv"], arts["in"]))
        on(k, page, px, py, 0, high).dip(pins, 15.24 if wide else 7.62, ref)
        if part == "ic_8302":
            pull_ups(on(k, page, px, py, 0, high))
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def pull_ups(k):
    """Two resistors soldered over the ZX8302, seen on two of the machines in the photos: joint above, one lead to each row."""
    joint = (-1.6, 0.0, 4.75)
    k.wire([(-4.2, 0.3, 4.6), joint, (0.9, -0.1, 4.7)], 0.55, "solder")
    for a, b, end in (
        ((-4.0, 0.0), (-2.1, -12.2), [(-1.6, -20.0), (-2.6, -21.0), (-6.4, -21.1)]),
        ((0.8, -0.3), (6.4, -16.0), [(7.0, -21.4), (7.3, -22.6)]),
    ):
        d = math.atan2(-6.0, 0.7 if end[-1][0] < 0 else 0.4)
        c, s = math.cos(d), math.sin(d)
        up, low = ((b[0] - q * c, b[1] - q * s) for q in (3.0, -3.0))
        z = 5.5
        bow = [(3.6, -1.6)] if end[-1][0] > 0 else []
        k.wire([(*p, z - 0.6) for p in (a, *bow)] + [(*up, z)], 0.3)
        k.wire([(*low, z), *((*p, z - 0.5) for p in end[:-1]), (*end[-1], 4.6)], 0.3)
        side = -1 if end[-1][0] < 0 else 1
        k.wire([(*end[-1], 4.6), (side * 7.9, end[-1][1], 3.4), (side * 7.9, end[-1][1], 1.4)], 0.3)
        keep = k.m
        k.m = keep @ bits.Matrix.Translation((*b, z)) @ bits.Matrix.Rotation(d, 4, "Z")
        k.tube([(0.7, -3.1), (1.14, -2.6), (1.14, 2.6), (0.7, 3.1)], "resistor", "x", 6, "r3")
        k.m = keep


# --- heat sink ----------------------------------------------------------------------------------


def heat_sink(m, arts):
    x0, x1, y0, y1 = lay.SINK
    z0, zf, z1 = lay.SINK_Z
    ob = case.bx(x0, x1, y0 + 0.6, y1, z0, zf, m["sink"], 0, "sinkbase")
    x, y = lay.MOLEX
    geo.cut(
        ob,
        [
            case.bx(x - 6.4, x + 6.4, y - 4.2, y1 + 4, z0 - 3, zf + 3),
            geo.cylinder("t", 5.4, z0 - 4, zf + 4, "z", None, (411.5, y0 - 1.0), 24),
        ],
        m["sink"],
    )
    out = [ob]
    for i, f in enumerate(lay.FINS):
        p = [(y0 + (6.4 if i == 8 else 0), zf - 1.0), (y1, zf - 1.0), (y1, z1), (y0 + (6.4 if i == 8 else 0), z1)]
        out.append(geo.prism("fin", p, "x", f - 0.65, f + 0.65, m["sink"], 0.25, 1))
    k = bits.Kit(arts["in_uv"], arts["in"])
    k.at(x, 101.4, zf + 0.02).box(10.0, 9.0, 4.4, "transistor", taper=0.2)
    k.m = k.m @ bits.Matrix.Rotation(math.pi, 4, "Z")
    k.label("7805", 9.4, 8.4, 0, 0, 4.42)
    k.at(x, 0, zf)
    k.box(10.0, 6.6, 1.3, "tin", y=93.7, z=0.02)
    for i in (-1, 0, 1):
        k.wire([(i * 2.54, 105.8, 2.4), (i * 2.54, y - 0.8, 2.4), (i * 2.54, y, 1.6), (i * 2.54, y, -5.6)], 0.5, "gold")
    k.at(x, 93.6, zf + 1.3).tube([(3.9, 0), (3.9, 0.5)], "steelgrey", "z", 16)
    k.tube([(3.0, 0.5), (3.0, 1.6), (2.4, 2.4), (1.4, 2.7)], "black", "z", 16)
    for w, d in ((2.8, 0.6), (0.6, 2.8)):
        k.box(w, d, 0.05, "coil", z=2.7)
    return [*out, k.make("bits_sink", m["bits"])]
