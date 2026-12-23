"""Philips NMS 8250: its three printed boards with everything on them, from the places in nms8250_layout.

SCALED     places, chip types and pin counts from the component drawings of the service manual.
           Looks of the parts from the photographs of opened machines listed in nms8250.sources.md.
           Copper on the solder side of the analog unit and the power supply: nms8250_copper.
ESTIMATED  heights of the parts, the copper of the main board (drawn as a plain pattern), date codes.
"""

import math

import bits
import geo
import pipeline as pl
from machines import nms8250_layout as lay
from machines.nms8250_wires import Kit, wire

W2, W6 = 7.62, 15.24
ZB, ZV, ZP = lay.ZB, lay.ZV, lay.ZP


def sheet_uv(name, x, y):
    ox, oy, k, b = lay.SHEET[name]
    w, h = lay.SHEET_SIZE
    return (ox + (x - b[0]) * k) / w, 1 - (oy + (b[3] - y) * k) / h


def plate(m, name, pts, z, holes=()):
    """Printed board with its top at z; the picture of the top, the solder side underneath."""
    ob = geo.prism("bits_" + name, pts, "z", z - lay.THICK, z, m["boards"])
    if holes:
        geo.cut(ob, [geo.cylinder("t", 1.75, z - 4, z + 4, "z", None, q, 10) for q in holes], m["boards"])
    me = ob.data
    uv = pl.layer(me, "art").data
    x0, y0, x1, y1 = lay.SHEET[name][3]
    for f in me.polygons:
        side = abs(f.normal.z) < 0.5
        for li in f.loop_indices:
            c = me.vertices[me.loops[li].vertex_index].co
            x, y = (x0 + 1.5, y0 + 1.5) if side else (min(max(c.x, x0), x1), min(max(c.y, y0), y1))
            uv[li].uv = sheet_uv(name if f.normal.z > 0.5 else name + "_u", x, y)
    return ob


# --- small parts --------------------------------------------------------------------


def ceramic(k, lean, dia=8.2):
    """Flat orange disc capacitor, its leads along x of the kit."""
    keep = k.m
    for s in (-1, 1):
        k.wire([(s * 2.5, 0, -0.2), (s * 2.3, 0.2, 2.2)], 0.3)
    k.m = keep @ op_turn(-lean) @ up(dia * 0.5 + 1.0)
    r = dia / 2
    k.tube([(r * 0.6, -1.3), (r * 0.94, -0.9), (r, 0), (r * 0.94, 0.9), (r * 0.6, 1.3)], "ceramic", "y", 10)
    k.m = keep


def op_turn(deg, axis="X"):
    return bits.Matrix.Rotation(math.radians(deg), 4, axis)


def up(z):
    return bits.Matrix.Translation((0, 0, z))


def can(k, x, y, z, dia, h, lean=None, strip="can", turn=0):
    """Capacitor standing on the board, or bent over towards `lean` degrees."""
    if lean is None:
        k.at(x, y, z, turn).can(dia, h, "cap", strip)
        return
    a = math.radians(lean)
    for s in (-1, 1):
        q = (x - s * 1.2 * math.sin(a), y + s * 1.2 * math.cos(a))
        k.at()
        k.wire(
            [(*q, z - 0.2), (*q, z + 2.2), (q[0] + 2.4 * math.cos(a), q[1] + 2.4 * math.sin(a), z + dia / 2 + 0.5)], 0.3
        )
    k.at(x + 2.2 * math.cos(a), y + 2.2 * math.sin(a), z + dia / 2 + 0.4, lean, 84).can(dia, h, "cap", strip, 0)


def to92(k, x, y, z, turn=0):
    k.at(x, y, z, turn)
    for q in (-2.5, 0, 2.5):
        k.wire([(q, 0, -0.2), (q, 0, 1.6), (q * 0.5, 0, 3.4)], 0.28)
    r = 2.4
    pts = [(r * math.cos(math.pi * i / 7), r * math.sin(math.pi * i / 7)) for i in range(8)]
    n = k._add([(a, b - 1, 3) for a, b in pts] + [(a, b - 1, 8) for a, b in pts])
    for i in range(8):
        j = (i + 1) % 8
        k.poly([n + i, n + j, n + 8 + j, n + 8 + i], "transistor")
    k.poly([n + 8 + i for i in range(8)], "transistor")
    k.poly([n + i for i in reversed(range(8))], "transistor")


def axial(k, x, y, z, along, kind, i=0, span=10.0):
    k.at(x, y, z, 0 if along else 90)
    if kind == "d":
        k.axial(4.2, 1.0, span, strip="diode")
    else:
        k.axial(6.2, 1.15, span, strip=f"res{i % 4}")


def plug(k, x, y, z, n, pitch, along):
    """White wire header with its pins."""
    k.at(x, y, z, 0 if along else 90)
    w = n * pitch + 2.0
    k.box(w, 6.4 if pitch < 4 else 7.4, 1.8, "nylon")
    k.box(w, 1.2, 7.4, "nylon", y=-2.6 if pitch < 4 else -3.1)
    for i in range(n):
        k.box(0.9, 0.9, 9.0 if pitch < 4 else 13.0, "pin", x=(i - (n - 1) / 2) * pitch, y=0.4)


def pin_header(k, x, y, z, n):
    """Two rows of n gold pins in a black strip, along x."""
    k.at(x, y, z).box(n * 2.54, 5.0, 2.5, "header")
    for i in range(n):
        for s in (-1, 1):
            k.box(0.64, 0.64, 8.6, "gold", x=(i - (n - 1) / 2) * 2.54, y=s * 1.27)


# --- main board ----------------------------------------------------------------------


def main_board(m, uv, rects):
    x0, y0, x1, y1 = lay.MAIN
    holes = [lay.PAGE[p](x, y) for p, x, y in lay.HOLES]
    ob = plate(m, "main", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ZB, holes)
    k = Kit(uv, rects)
    for part, ref, x, y, n, _ in lay.main_chips():
        if part is None:
            k.at(x, y, ZB, 90).soldered(n, W2, ref)
        elif n == 28:
            socket(k, x, y, n)
    for i, (p, x, y) in enumerate(lay.DISCS):
        k.at(*lay.PAGE[p](x, y), ZB, 90 + (i * 47 % 21) - 10)
        ceramic(k, (24, -18, 40, 8, -32, 30, 12)[i % 7])
    for i, (p, x, y, dia, h, lean) in enumerate(lay.CANS):
        can(k, *lay.PAGE[p](x, y), ZB, dia, h, lean, turn=i * 71)
    for p, x, y, turn in lay.TO92:
        to92(k, *lay.PAGE[p](x, y), ZB, turn)
    for i, (p, x, y, along, kind) in enumerate(lay.AXIAL):
        axial(k, *lay.PAGE[p](x, y), ZB, along, kind, i)
    for p, x, y, w in lay.SIPS:
        k.at(*lay.PAGE[p](x, y), ZB).box(w, 2.4, 6.0, "black", z=0.5)
    for n, p, x, y, c in lay.HEADERS:
        x, y = lay.PAGE[p](x, y)
        k.at(x, y, ZB, 90 if n == "MG" else 0).box(c * 2.54, 5.0, 2.5, "header")
        if n == "MG":
            continue
        for i in range(c):
            for s in (-1, 1):
                k.box(0.64, 0.64, 8.6, "gold", x=(i - (c - 1) / 2) * 2.54, y=s * 1.27)
    for _, p, x, y, c, pitch, along in lay.PLUGS:
        plug(k, *lay.PAGE[p](x, y), ZB, c, pitch, along)
    # relay, coil, trimmers, crystals, switch
    k.at(*lay.A(548, 229), ZB).box(11.4, 13.4, 11.6, "black", taper=0.4)
    k.at(*lay.A(642, 428), ZB).tube([(4.6, 0), (4.6, 9.0), (4.0, 9.8)], "black", "z", 16)
    for q in ((740, 290), (652, 522)):
        k.at(*lay.A(*q), ZB).box(6.6, 6.6, 3.0, "blue", z=0.4)
        k.tube([(2.0, 3.4), (2.0, 4.2)], "white", "z", 10)
    for q in (lay.A(899, 408), lay.B(1097, 690), lay.B(1342, 1912)):
        k.at(*q, ZB).tube([(3.4, 0), (3.4, 4.0), (1.4, 4.0, "brass"), (1.4, 3.6, "brass")], "ceramic", "z", 14)
    k.at(*lay.A(507, 700), ZB, 90).box(11, 4.4, 13.0, "crystal", z=0.5, taper=0.5)
    x, y = lay.B(1366, 1842)
    k.at(x + 4.4, y, ZB).box(11.0, 13.6, 4.4, "crystal", z=0.2, taper=0.5)
    k.at(*lay.B(1300, 420), ZB).tube([(1.5, 0.6), (1.5, 8.0)], "crystal", "z", 10)
    x, y = lay.A(1553, 1030)
    k.at(x, y, ZB).box(8.0, 8.0, 7.0, "black", z=0.2)
    k.box(6.4, 5.6, 3.6, "nylon", z=7.2, taper=0.4)
    k.box(3.0, 3.0, 4.0, "nylon", z=10.8, taper=0.3)
    for x, w, d, h in lay.BODIES:  # what stands behind the round and the D-shaped sockets
        k.at(x, 321 - d / 2, ZB).box(w, d, h, "black", taper=0.2)
    k.at(-47.8, 316.6, ZB).box(42, 8.0, 9.4, "black")
    return [ob, k.make("bits_main", m["bits"], 62)]


def socket(k, x, y, n):
    """Chip socket that stays on the board: open frame with its contacts."""
    ln = n / 2 * 2.54
    k.at(x, y, ZB)
    for s in (-1, 1):
        k.box(ln + 0.6, 3.4, 3.6, "socket", y=s * W6 / 2)
        k.box(2.4, W6 - 3.4, 3.0, "socket", x=s * (ln / 2 - 0.9))
        for i in range(n // 2):
            k.box(1.3, 1.1, 0.05, "pin", x=(i - (n / 2 - 1) / 2) * 2.54, y=s * W6 / 2, z=3.6)


def chips(m, uv, rects):
    """{part: [object]} of the chips that come out on their own."""
    kits = {}
    for part, ref, x, y, n, _ in lay.main_chips():
        if part:
            k = kits.setdefault(part, Kit(uv, rects))
            wide = W6 if n >= 28 else W2
            k.at(x, y, ZB, 90).dip(n, wide, ref, False, 3.6 if n == 28 else 0)
            if ref == "IC118":  # the one with a paper label in the photographs
                k.at(x, y, ZB + 3.6 + 4.24, 180).label("extbasic", 20, 8.4)  # reads from the rear
    k = kits["ic_msx"] = Kit(uv, rects)
    x, y = lay.PAGE["A"](*lay.MSX[1:])
    k.at(x, y, ZB).box(20, 14, 2.6, "chip", z=0.35, top="msx", taper=0.25, floor=True)
    for dx, dy, sx, sy in flat_pins():
        a, b = (0.15, 0) if sy else (0, 0.15)
        ends = [
            (dx - sx * 2.2, dy - sy * 2.2, 1.6),
            (dx - sx * 0.9, dy - sy * 0.9, 1.6),
            (dx - sx * 0.6, dy - sy * 0.6, 0.12),
            (dx + sx * 0.4, dy + sy * 0.4, 0.12),
        ]
        for p, q in zip(ends, ends[1:], strict=False):
            pts = [
                (p[0] - a, p[1] - b, p[2]),
                (p[0] + a, p[1] + b, p[2]),
                (q[0] + a, q[1] + b, q[2]),
                (q[0] - a, q[1] - b, q[2]),
            ]
            n = k._add(pts if sy < 0 or sx > 0 else pts[::-1])
            k.poly([n, n + 1, n + 2, n + 3][:: -1 if sy < 0 or sx > 0 else -1], "pin")
    k = kits["ic_vdp"] = Kit(uv, rects)
    x, y = lay.PAGE["B"](*lay.VDP[1:])
    k.at(x, y, ZB).box(57.4, 17.0, 3.9, "chip", z=0.6, top="vdp", taper=0.3, floor=True)
    for i in range(32):
        px = (i - 15.5) * 1.778
        for s in (-1, 1):
            k.at(x + px, y, ZB, 0 if s > 0 else 180)
            k.box(1.0, 1.4, 0.3, "pin", y=9.1, z=2.4)
            k.box(1.0, 0.3, 1.5, "pin", y=9.6, z=1.0)
            k.box(0.5, 0.3, 1.2, "pin", y=9.6, z=-0.2)
    k.at(x, y, ZB + 4.5).box(38, 11.6, 1.2, "alu", top="heatsink")
    for s in (-1, 1):
        k.box(38, 1.2, 8.0, "alu", y=s * 6.4)
    return {n: [k.make("bits_" + n, m["bits"], 30)] for n, k in kits.items()}


def flat_pins():
    out = [((i - 14.5) * 0.65, s * 9.0, 0, s) for i in range(30) for s in (-1, 1)]
    return out + [(s * 12.0, (i - 9.5) * 0.65, s, 0) for i in range(20) for s in (-1, 1)]


def battery(m, uv, rects):
    x, y = lay.PAGE["B"](*lay.BATTERY[1:3])
    d, w = lay.BATTERY[3:]
    k = Kit(uv, rects)
    for i in (-1, 0, 1):  # three cells in one blue sleeve
        k.at(x + i * w / 3, y, ZB + d / 2 + 0.35).tube(
            [(d / 2 - 0.8, -w / 6), (d / 2, -w / 6 + 0.8), (d / 2, w / 6 - 0.8), (d / 2 - 0.8, w / 6)], "blue", "x", 20
        )
    k.at(x, y, ZB + d + 0.4).label("nicd", w * 0.8, 4.4)
    for s in (-1, 1):
        k.at(x + s * (w / 2 + 0.3), y, ZB).box(0.4, 5, d / 2 + 2, "pin", z=-0.2)
    return [k.make("bits_battery", m["bits"])]


# --- analog unit ---------------------------------------------------------------------------


def analog_board(m, uv, rects):
    holes = [lay.PAGE[p](x, y) for p, x, y in lay.V_HOLES]
    ob = plate(m, "analog", list(reversed(lay.ANALOG)), ZV, holes)
    k = Kit(uv, rects)
    for ref, p, x, y, n, turn, _ in lay.V_CHIPS:
        k.at(*lay.PAGE[p](x, y), ZV, turn).soldered(n, W2, ref)
    for i, (p, x, y, dia, h, *blue) in enumerate(lay.V_CANS):
        can(k, *lay.PAGE[p](x, y), ZV, dia, h, strip="cansky" if blue else "can", turn=i * 83)
    for p, x, y, turn in lay.V_TO92:
        to92(k, *lay.PAGE[p](x, y), ZV, turn)
    for i, (p, x, y, stand) in enumerate(lay.V_RES):
        axial(k, *lay.PAGE[p](x, y), ZV, not stand, "r", i)
    for i, (p, x, y) in enumerate(lay.V_DISC):
        k.at(*lay.PAGE[p](x, y), ZV, i * 90 % 180)
        q = k.m
        for s in (-1, 1):
            k.wire([(s * 2.5, 0, -0.2), (s * 2.2, 0, 2.6)], 0.3)
        k.m = q @ op_turn((-1) ** i * 14)
        k.box(7.4, 2.6, 7.0, ("beige", "ceramic", "green")[i % 3], z=1.4, taper=0.5)
    for p, xa, ya, xb, yb in lay.V_WIRE:
        a, b = lay.PAGE[p](xa, ya), lay.PAGE[p](xb, yb)
        k.at().wire([(*a, ZV - 0.2), (*a, ZV + 0.7), (*b, ZV + 0.7), (*b, ZV - 0.2)], 0.3, "pin", 4)
    for n, p, x, y, c, pitch, along in lay.V_PLUGS:
        plug(k, *lay.PAGE[p](x, y), ZV, c, pitch, along)
    # delay line, coil, crystal, two trimmers
    k.at(*lay.D(831, 1390), ZV).box(9.0, 32, 26, "tape", z=0.6, taper=0.6)
    k.at(*lay.D(415, 960), ZV).tube([(4.0, 0.4), (4.0, 8.0), (3.4, 8.6)], "black", "z", 14)
    k.at(*lay.D(1072, 1300), ZV).box(5.0, 11.4, 13.0, "crystal", z=0.5, taper=0.5)
    k.at(*lay.D(475, 1520), ZV).tube(
        [(5.4, 0.3), (5.6, 1.0), (5.6, 6.2), (5.0, 6.8), (2.6, 6.8), (2.6, 5.8)], "nylon", "z", 18
    )
    k.box(4.2, 0.9, 0.1, "grey", z=5.85)  # slot of VR301
    k.at(*lay.D(262, 1455), ZV).box(3.6, 9.0, 6.6, "nylon", z=0.3, taper=0.3)
    k.at(*lay.D(1030, 1050), ZV).tube(
        [(3.4, 0), (3.4, 4.0), (1.4, 4.0, "brass"), (1.4, 3.6, "brass")], "green", "z", 14
    )
    for q in (lay.D(150, 290), lay.D(330, 290)):
        k.at(*q, ZV).box(4, 9.4, 6.4, "green", z=0.6, taper=0.6)
    # tail of the SCART socket: two rows of contacts in blue walls
    x = -18.4
    k.at(x, 312, ZV).box(46.0, 10.0, 15.4, "blueplug", z=1.0)
    for i in range(11):
        k.at(x + 1.0 + (i - 5) * 3.81, 0, ZV)
        k.box(0.9, 12.6, 13.4, "blueplug", y=301.4, z=1.2)
        k.box(1.7, 1.0, 11.0, "cu", x=1.9 if i < 10 else 0, y=299.6, z=2.4)
        k.box(1.7, 1.0, 5.2, "cu", x=1.9 if i < 10 else 0, y=296.4, z=0.6)
    for x, col in ((65.6, "yellow"), (44.8, "yellow"), (30.2, "white")):  # moulded bodies of the phono sockets
        k.at(x, 315.6, ZV).box(10.6, 13.0, 13.8, col, z=0.2)
        k.box(6.2, 3.0, 2.6, col, y=-3, z=14.0)
        k.box(7.0, 0.2, 6.4, "socket", y=-6.6, z=1.4)
        for q in (-2.2, 0, 2.2):
            k.box(0.9, 1.6, 6.0, "pin", x=q, y=-6.2, z=0.4)
    # two loose wires on the board, brown and yellow, as in the photographs
    for pts, col in (
        ([(355, 415), (440, 560), (520, 760), (470, 960), (300, 1330)], "phenol"),
        ([(1260, 420), (1400, 380), (1600, 470), (1800, 560)], "yellow"),
    ):
        q = [lay.C(*a) for a in pts]
        wire(k, [(*q[0], ZV), *((*a, ZV + 3.2) for a in q[1:-1]), (*q[-1], ZV)], 0.8, col, 6)
    for x, y in holes[:2] + holes[3:6] + holes[10:]:
        k.at(x, y, ZV).screw(2.9)
    # folded bracket over the SCART socket
    a = [
        (327.0, ZV + 1),
        (327.0, ZV + 19.6),
        (307, ZV + 19.6),
        (302, ZV + 17.4),
        (301.4, ZV + 18.2),
        (306.6, ZV + 20.6),
        (328.0, ZV + 20.6),
        (328.0, ZV + 1),
    ]
    br = geo.prism("scartplate", a, "x", -18.4 - 31, -18.4 + 31, m["zinc"])
    geo.cut(br, [geo.box("t", (48.6, 6, 18.2), (-18.4, 327.5, 42.7), None, 0)], m["zinc"])
    wings = [
        geo.box("scartplate", (7.6, 1.0, 17.6), (-18.4 + t * 27.2, 301.9, ZV + 0.4), m["zinc"], 0) for t in (-1, 1)
    ]
    for t in (-1, 1):
        k.at(-18.4 + t * 27.2, 301.4, ZV + 6, 0, 0, 90).tube(
            [(2.6, 0), (2.6, 2.0), (1.5, 2.0), (1.5, 4.6)], "gold", "z", 6
        )
    return [ob, br, *wings, k.make("bits_analog", m["bits"], 62)]


def modulator(m, uv, rects):
    """Tin can of the aerial modulator on the analog unit, open seam round its lid."""
    x0, y0, x1, y1 = lay.MODULATOR
    y1 = 325.6
    w, d, cx, cy, h = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2, 19.6
    k = Kit(uv, rects)
    k.at(cx, cy + 6, ZV + h + 1.25).label("modlabel", 22, 10)
    k.at(cx - 9, y0 + 9, ZV + h + 1.22).tube([(2.6, 0), (2.6, 0.04)], "black", "z", 14)
    k.at(cx + 7, y0 + 8, ZV + h + 1.22).tube([(2.2, 0), (2.2, 0.04)], "brass", "z", 14)
    for i in range(5):
        k.at(x0 + 5 + i * 5.2, y0 - 1.0, ZV).wire([(0, 1.4, 3.2), (0, 0, 3.2), (0, 0, -1.8)], 0.5)
    return [
        geo.box("modcan", (w, d, h), (cx, cy, ZV + 0.3), m["tin"], 0.4, 1),
        geo.box("modlid", (w + 0.8, d + 0.6, 5.0), (cx, cy, ZV + h - 3.8), m["tin"], 0.6, 2),
        k.make("bits_mod", m["bits"]),
    ]


# --- power supply -----------------------------------------------------------------------------


def supply_board(m, uv, rects):
    x0, y0, x1, y1 = lay.SUPPLY
    ob = plate(m, "supply", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], ZP, [lay.E(*q) for q in lay.P_HOLES])
    k = Kit(uv, rects)
    for x, y, dia, h, kind in lay.P_CANS:
        x, y = lay.E(x, y)
        big = dia > 15
        k.at(x, y, ZP, 200 if big else 40)
        top = "nylon" if kind == "white" else "cu" if big else "captop"
        r = dia / 2
        k.tube(
            [
                (r * 0.94, 0.2),
                (r, 1),
                (r * 0.96, 2.6),
                (r, 4),
                (r, h - 0.8),
                (r * 0.9, h),
                (r * 0.86, h),
                (r * 0.86, h - 0.5, top),
            ],
            "cap",
            "z",
            28 if big else 14,
            "bigcan" if big else "can",
        )
        if kind == "white":
            k.at(x + 1, y - 1, ZP + h - 0.5).tube([(2.1, 0.02), (2.1, 0.06)], "red", "z", 12)
    for i, (x, y) in enumerate(lay.P_DIODES):  # stand off the board on bent legs
        x, y = lay.E(x, y)
        for s in (-1, 1):
            k.at(x, y, ZP).wire(
                [(s * 9, 0, -0.2), (s * 9, 0, 8.4 + i % 2), (s * 7.4, 0, 9.6), (s * 4, 0, 9.6)], 0.62, "pin", 5
            )
        k.at(x, y, ZP + 9.6).tube([(2.4, -4.6), (2.7, -4.2), (2.7, 4.2), (2.4, 4.6)], "black", "x", 12, "bigdiode")
    for x, y in lay.P_SMALL:
        k.at(*lay.E(x, y), ZP, 90).axial(5.2, 1.35, 12, strip="smalldiode")
    for x, y in lay.P_LINKS:
        k.at(*lay.E(x, y), ZP, 90).wire([(-2.1, 0, -0.2), (-2.1, 0, 0.9), (2.1, 0, 0.9), (2.1, 0, -0.2)], 0.4)
    for x, y, along in lay.P_FUSES:
        k.at(*lay.E(x, y), ZP, 0 if along else 90)
        for s in (-1, 1):
            k.box(6.0, 6.6, 1.0, "cu", x=s * 8)
            for t in (-1, 1):
                k.box(5.0, 0.5, 8.0, "cu", x=s * 8, y=t * 2.9, z=1)
        q = k.m
        k.m = q @ up(5.2)
        k.tube(
            [(2.5, -10), (2.5, -5.4, "glass"), (2.3, -5.4, "glass"), (2.3, 5.4), (2.5, 5.4), (2.5, 10)], "pin", "x", 12
        )
    for _, x, y, n, pitch, along in lay.P_PLUGS:
        x, y = lay.E(x, y)
        k.at(x, y, ZP, 0 if along else 90)
        w = n * pitch
        k.box(w, 7.2, 4.0, "nylon")
        for i in range(n):
            k.box(1.2, 1.2, 11, "pin", x=(i - (n - 1) / 2) * pitch)
    x, y = lay.E(60, 440)  # nylon wire holder
    k.at(x, y, ZP).box(9, 9, 5, "nylon", taper=0.8)
    k.wire([(0, 0, 4), (5, 0, 14), (4, 0, 24), (0, 0, 31), (-3, 0, 24), (-2, 0, 12), (-3, 0, 4)], 1.5, "nylon", 6)
    k.at(x, y, ZP + 30).tube([(1.4, 0), (2.6, 1.6), (2.6, 3.4), (1.4, 5)], "nylon", "z", 10)
    sinks = [*sink(m["sink"], lay.SINK, 48.0, 6), *sink(m["zinc"], lay.SINK2, 40.0, 8, 0.9)]
    for q, h in (((1075, 262), 20), ((1075, 560), 18)):  # the two regulators, screwed flat to the webs
        x, y = lay.E(*q)
        k.at(x, y, ZP).box(4.4, 10.4, 9.5, "transistor", z=h - 9.5)
        k.box(1.3, 10.4, 6.4, "plate", x=1.4, z=h)
        for t in (-2.54, 0, 2.54):
            k.box(0.6, 0.9, h - 9.5, "pin", y=t)
    return [ob, *sinks, k.make("bits_supply", m["bits"], 62)]


def sink(mat, s, h, fins, t=1.3):
    """Extruded heat sink standing on end: a web along y with fins to both sides, close together near its ends."""
    a, b, c, d, web = s
    (x0, y1), (x1, y0) = lay.E(a, d), lay.E(c, b)
    x0, x1 = sorted((x0, x1))
    y0, y1 = sorted((y0, y1))
    wx = lay.E(0, web)[0]
    out = [geo.box("web", (t * 1.4, y1 - y0, h), (wx, (y0 + y1) / 2, ZP + 0.4), mat, 0)]
    ln = y1 - y0
    each = fins // 2
    for i in range(each):
        for y in (y0 + 0.7 + i * ln * 0.105, y1 - 0.7 - i * ln * 0.105):
            out.append(geo.box("fin", (x1 - x0, t, h), ((x0 + x1) / 2, y, ZP + 0.4), mat, 0))
    return out
