"""The main board of the SAM Coupé with everything on it, its loose chips and the 256 KB memory card.

SCALED     places: sam_layout.py.  Shapes and colours: photos of an opened machine (retrohax.net), see sam.sources.md.
ESTIMATE   heights of the parts over the board; the bodies of the sockets behind the port panel.
"""

import math

import bits
import geo
import inside
import pipeline as pl
from machines import sam_layout as lay
from machines import sam_ports as ports

X, Y, ZB, S = lay.X, lay.Y, lay.ZB, lay.S


def grow(k, s=S):
    k.m = k.m @ bits.Matrix.Scale(s, 4)
    return k


def on(k, px, py, rz=0.0, z=0.0):
    """Next part on the board at a place of the table; from here on in real millimetres."""
    return grow(k.at(X(px), Y(py), ZB + z, rz))


def sheet(name, pts, z, thick, mat, boards, top, under, box, holes=()):
    """Circuit board: outline in mm (counter-clockwise), pictures of both sides. box = x0, x1, y0, y1 of the picture."""
    ob = geo.prism("bits_" + name, pts, "z", z - thick, z, mat)
    if holes:
        geo.cut(ob, [geo.cylinder("t", r, z - 5, z + 5, "z", None, (x, y), 20) for x, y, r in holes], mat)
    la = pl.layer(ob.data, "art").data
    x0, x1, y0, y1 = box
    for f in ob.data.polygons:
        up = f.normal.z
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            s, t = (c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0)
            if abs(up) < 0.5 or (up < 0 and not under):
                la[li].uv = boards["edge"]
                continue
            u0, v0, u1, v1 = boards[top if up > 0 else under]
            la[li].uv = (u0 + (u1 - u0) * (s if up > 0 else 1 - s), v0 + (v1 - v0) * t)
    return ob


def drop(k, col, r=1.5, th=0.8):
    """Small dipped capacitor: a drop on two splayed legs."""
    for s in (-1, 1):
        k.wire([(s * 2.5, 0, -0.2), (s * 2.3, 0, 1.0), (s * 0.7, 0, 3.6)], 0.26)
    keep = k.m
    k.m = keep @ bits.Matrix.Diagonal((1, th, 1, 1))
    k.tube([(r * 0.55, 2.9), (r * 0.95, 3.7), (r, 4.5), (r * 0.7, 5.7), (r * 0.25, 6.6)], col, "z", 10)
    k.m = keep


def lens(k, col, w, h, th, z, lean=0.0, legs=1.4):
    """Flat round or oval capacitor, w wide and h high, with its middle at height z."""
    for s in (-1, 1):
        k.wire([(s * 2.5, 0, -0.2), (s * 2.4, 0, 0.8), (s * legs, 0, z - h * 0.32)], 0.28)
    keep = k.m
    k.m = keep @ bits.Matrix.Translation((0, 0, z)) @ bits.Matrix.Rotation(math.radians(lean), 4, "X")
    k.m = k.m @ bits.Matrix.Diagonal((w / 2, 1, h / 2, 1))
    k.tube([(0.6, -th / 2), (0.92, -th * 0.34), (1, 0), (0.92, th * 0.34), (0.6, th / 2)], col, "y", 14)
    k.m = keep


SHAPES = {
    "mint": lambda k: drop(k, "dropgreen"),
    "tan": lambda k: drop(k, "tan", 1.7),
    "violet": lambda k: lens(k, "violet", 6.8, 2.8, 2.6, 4.6),
    "maroon": lambda k: lens(k, "maroon", 7.4, 7.4, 1.7, 5.4, -14),
    "capgrey": lambda k: lens(k, "capgrey", 5.0, 4.4, 2.2, 4.4, 0, 1.0),
}


def to92(k):
    """Small transistor: a half round body, its flat side to the front."""
    pts = [(2.35 * math.cos(t), 2.35 * math.sin(t)) for t in (math.pi * (-0.17 + 1.34 * i / 9) for i in range(10))]
    n = k._add([(x, y, z) for z in (2.8, 7.6) for x, y in pts])
    for i in range(10):
        j = (i + 1) % 10
        k.poly([n + i, n + j, n + 10 + j, n + 10 + i], "transistor")
    k.poly([n + 10 + i for i in range(10)], "transistor")
    for q in (-1.27, 0, 1.27):
        k.wire([(q, 0, 2.9), (q, 0, -0.2)], 0.25)


def small_parts(k):
    for i, (_, x, y, up, kind) in enumerate(lay.AXIAL):
        on(k, x, y, 90 if up else 0)
        strip = f"a{i * 7 % 4}" if kind == "a" else f"{kind}0"
        ln, r = {"d": (4.2, 0.95), "k": (7.4, 1.7)}.get(kind, (6.3, 1.2))
        k.axial(ln, r, 12.7, "resistor", strip, n=6)
    for i, (n, x, y, up) in enumerate(lay.CANS):
        on(k, x, y, (90 if up else 0) + i * 23 % 40, 0).can(5.3, 11.2, strip="can")
    for i, (_, x, y, up, dia, kind) in enumerate(lay.DISCS):
        on(k, x, y, 90 if up else 0)
        if kind == "disc":
            k.disc(dia, (4, -9, 12, -5, 7)[i % 5], 2.4)
        else:
            SHAPES[kind](k)
    for _, x, y, up in lay.SMALL:
        on(k, x, y, 90 if up else 0)
        to92(k)
    for i, (_, x, y) in enumerate(lay.CRYSTALS):
        on(k, x, y)
        inside.crystal(k, False, 11.0, 13.0 if i == 0 else 12.6)
    for _, x, y, n, col in lay.ROWS:
        if col:
            on(k, x + (n - 1) * 8.05, y).box(n * 2.54, 2.4, 5.4, col, z=0.5)
            for i in range(n):
                k.box(0.5, 0.3, 0.7, "pin", x=(i - (n - 1) / 2) * 2.54)
    on(k, 97, 250).box(18.0, 29.2, 14.5, "delay", top="delay", taper=0.2)
    on(k, 115, 402).box(9.8, 9.6, 5.0, "black", taper=0.3)
    coil = [(3.5, 5.0, "tan"), (3.5, 6.2, "tan")]
    for i in range(5):
        z = 6.4 + i * 1.5
        coil += [(3.6, z, "copper"), (4.3, z + 0.3, "copper"), (4.3, z + 0.9, "copper"), (3.6, z + 1.2, "tan")]
    k.tube([*coil, (3.5, 15.4, "tan"), (2.4, 15.5, "black"), (2.4, 13.5, "black")], "tan", "z", 14)
    on(k, 299, 414).tube(
        [(3.4, 0.3), (3.4, 2.4), (3.0, 2.9, "tan"), (1.5, 2.9, "brass"), (1.5, 3.3, "brass")], "tan", "z", 14
    )
    k.box(2.4, 0.5, 0.05, "black", z=3.3)
    for x, y in ((1128, 330), (1531, 440)):  # round white stickers of the maker's inspection
        on(k, x, y).tube([(6.0, 0.05), (6.0, 0.16)], "white", "z", 24)
    x = (lay.KEY_PLUGS[0][1] + 8 * 16.1 + 60, 442)
    on(k, *x).box(9.5, 3.8, 0.14, "white")


def sockets(k):
    """The sockets stay on the board when their chips come out."""
    for _, _, x, y, pins, wide, soc, *_ in lay.CHIPS:
        if not soc:
            continue
        on(k, x, y, 90)
        ln, w = pins * 1.27, 15.24 if wide else 7.62
        for s in (-1, 1):
            k.box(3.0, ln + 0.4, 3.2, "socket", x=s * w / 2)
            k.box(w - 3.0, 2.2, 2.8, "socket", y=s * (ln / 2 - 1.0))
            for i in range(pins // 2):
                k.box(1.1, 1.3, 0.05, "pin", x=s * w / 2, y=(i - (pins / 2 - 1) / 2) * 2.54, z=3.2)
    on(k, *lay.ASIC)
    for s in (-1, 1):  # brown carrier socket of the 84-pin chip
        k.box(35.6, 2.4, 7.4, "plccbrown", y=s * 16.6)
        k.box(2.4, 30.8, 7.4, "plccbrown", x=s * 16.6)
        for i in range(21):
            t = (i - 10) * 1.27
            k.box(0.6, 0.9, 6.4, "gold", x=t, y=s * 15.1)
            k.box(0.9, 0.6, 6.4, "gold", x=s * 15.1, y=t)
            k.box(0.7, 0.5, 0.06, "black", x=t, y=s * 16.6, z=7.4)
            k.box(0.5, 0.7, 0.06, "black", x=s * 16.6, y=t, z=7.4)
    k.box(30.8, 30.8, 1.6, "plccbrown")


def key_plug(k, x, y, n, network=False):
    """Upright socket for a tail of the keyboard; the rear one has a blue resistor network along its back."""
    on(k, x + (n - 1) * 8.05, y)
    w = n * 2.54 + 2.0
    for s in (-1, 1):
        k.box(w, 1.5, 8.6, "black", y=s * 1.9)
        k.box(1.0, 2.4, 8.6, "black", x=s * (w - 1.0) / 2)
    k.box(w - 2, 2.4, 5.0, "socket")
    for i in range(n):
        k.box(0.9, 0.1, 4.6, "chip", x=(i - (n - 1) / 2) * 2.54, y=-2.7, z=1.0)
        k.box(0.8, 0.6, 1.6, "tin", x=(i - (n - 1) / 2) * 2.54, y=0.7, z=5.0)
    if network:
        k.box(w - 0.6, 1.7, 8.4, "bluesip", y=3.75, z=1.2, taper=0.25, floor=True)
        for i in range(n):
            k.box(0.5, 0.3, 1.3, "pin", x=(i - (n - 1) / 2) * 2.54, y=3.75)


def drive_plug(k, x, y):
    """32-pin connector for a disk drive, open to the front."""
    on(k, x, y)
    w = 41.0
    for z in (0.3, 9.3):
        k.box(w, 11.6, 1.2, "cream", y=-2.6, z=z, floor=True, top="harting" if z > 5 else None)
    for s in (-1, 1):
        k.box(1.3, 11.6, 7.8, "cream", x=s * (w - 1.3) / 2, y=-2.6, z=1.5)
        k.box(5.6, 6.2, 9.6, "cream", x=s * (w / 2 + 2.9), y=0.4, z=0.3, taper=0.2)
        k.box(2.2, 2.2, 0.05, "black", x=s * (w / 2 + 2.9), y=0.4, z=9.9)
    k.box(w - 2.6, 3.4, 7.8, "cream", y=1.5, z=1.5)
    k.box(w - 2.7, 0.1, 7.7, "socket", y=-0.25, z=1.5)
    for i in range(16):
        for z in (4.0, 6.54):
            k.box(0.64, 5.4, 0.64, "gold", x=(i - 7.5) * 2.54, y=-2.9, z=z, floor=True)
        k.wire([((i - 7.5) * 2.54, 3.0, 6.5), ((i - 7.5) * 2.54, 4.2, 6.5), ((i - 7.5) * 2.54, 4.2, 0)], 0.3)


def ramp(k, x0, x1, a, b, foot, col):
    """Block between x0 and x1 whose top slopes from a = (y, z) at the rear to b at the front."""
    n = k._add([(x, y, z) for x in (x0, x1) for y, z in ((a[0], foot), (b[0], foot), b, a)])
    k.poly([n + 3, n + 2, n + 1, n], col)
    k.poly([n + 4, n + 5, n + 6, n + 7], col)
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], col)


def din(k, x, yp):
    """DIN socket from inside: a black hood that slopes to the front, two cheeks and the silver contact between them."""
    k.at(x, 0, ZB)
    k.box(18.6, 2.6, 19.2, "black", y=yp - 1.0, z=0.4)
    k.box(17.4, 4.0, 12.0, "black", y=yp - 4.2, z=0.2)
    ramp(k, -5.6, 5.6, (yp - 2.2, 18.8), (yp - 8.6, 14.6), 10.4, "black")
    for s in (-1, 1):
        a, b = sorted((s * 3.0, s * 8.7))
        ramp(k, a, b, (yp - 6.0, 13.0), (yp - 15.4, 5.6), 0.2, "black")
        k.at(x + s * 6.6, yp - 13.4, ZB).tube([(1.5, 0.2), (1.5, 8.6), (1.0, 9.2)], "black", "z", 10)
        k.at(x, 0, ZB)
        k.wire([(s * 1.9, yp - 8.0, 10.6), (s * 2.3, yp - 12.0, 7.4), (s * 2.5, yp - 15.6, -0.2)], 0.5, "silver")
    ramp(k, -1.5, 1.5, (yp - 6.2, 11.6), (yp - 15.0, 4.4), 3.0, "silver")
    k.box(3.0, 0.5, 4.6, "silver", y=yp - 15.0, z=-0.2, floor=True)


def rear_bodies(k):
    """What the sockets of the port panel look like from inside."""
    yp = 253.0  # they end just in front of the panel
    for x, _ in ports.DINS.values():
        din(k, x, yp)
    x, z = ports.SCART[0], ports.SCART[1] - ZB
    k.at(x, 0, ZB).box(49.0, 7.4, 16.6, "black", y=yp - 3.0, z=z - 8.3, taper=0.3)
    k.box(46.0, 3.4, 15.0, "socket", y=yp - 8.2, z=z - 7.8, taper=0.2)
    for s in (-1, 1):
        k.box(8.4, 5.4, 8.6, "black", x=s * 28.4, y=yp - 3.0, z=0.2, taper=0.4)
    for row, n, py, zz in ((0, 10, 85, 5.0), (1, 11, 117, 11.4)):
        for i in range(n):
            u = (i - (n - 1) / 2) * 4.0
            k.wire([(u, yp - 9, zz), (u, Y(py) + 1.2, zz - 0.3), (u, Y(py), zz - 2.6), (u, Y(py), -0.2)], 0.62, "tin")
    x, z = ports.EXP[0], ports.EXP[1] - ZB
    k.at(x, 0, ZB).box(88.0, 5.2, 10.4, "cream", y=yp - 2.4, z=0.3, taper=0.2)
    k.box(84.0, 0.1, 6.4, "socket", y=yp - 5.02, z=2.0)
    for s in (-1, 1):
        k.at(x, 0, ZB).box(5.4, 11.0, 8.0, "cream", x=s * 46.4, y=yp - 5.0, z=0.3, taper=0.2)
        k.at(x + s * 46.4, yp - 6.0, ZB + 8.3).tube([(1.5, 0), (1.5, 0.05)], "black", "z", 10)
    k.at(x, 0, ZB)
    for py, zz in ((72, 4.6), (90, 8.4)):
        for i in range(32):
            u = X(1196) - x + i * 16.1 * lay.MM
            k.wire([(u, yp - 4.8, zz), (u, Y(py) + 0.8, zz), (u, Y(py), zz - 0.9), (u, Y(py), -0.2)], 0.4)
    x = ports.JOY[0]
    k.at(x, 0, ZB).box(31.0, 3.0, 12.4, "black", y=yp - 1.6, z=0.2)
    k.box(20.6, 9.6, 10.2, "black", y=yp - 7.4, z=0.2, taper=0.3)
    k.box(26.0, 8.0, 3.0, "black", y=yp - 8.0, z=0.2)
    for n, py, zz in ((4, 146, 4.2), (5, 162, 7.2)):
        for i in range(n):
            u = (i - (n - 1) / 2) * 2.86
            k.wire([(u, yp - 12.0, zz), (u, Y(py), zz), (u, Y(py), -0.2)], 0.36)
    k.at(ports.JACK[0], 0, ZB).box(8.0, 15.4, 8.8, "black", y=yp - 8.0, z=0.2, taper=0.3)
    k.at(ports.JACK[0], yp - 1.0, ZB + ports.JACK[1] - ZB).tube([(3.0, 0), (3.0, 3.4)], "black", "y", 14)
    x, z = ports.SWITCH[0], ports.SWITCH[1] - ZB
    k.at(x, 0, ZB).box(9.0, 14.8, 11.4, "white", y=Y(205), z=0.2, taper=0.3)
    k.box(9.4, 7.0, 9.6, "bluesw", y=Y(138), z=0.2, taper=0.2)
    k.box(5.0, 7.6, 5.0, "bluesw", y=Y(96), z=z - 2.5, floor=True)
    k.box(8.6, 5.0, 6.4, "bluesw", y=yp + 0.6, z=z - 3.2, floor=True)
    for at, col in ((ports.BREAK, "white"), (ports.RESET, "pushred")):
        z = at[1] - ZB
        k.at(at[0], 0, ZB).box(8.4, 13.4, 9.4, "switchmetal", y=Y(113), z=0.2, taper=0.15)
        k.box(3.2, 3.0, 0.05, "black", y=Y(113) - 1.0, z=9.6)
        k.at(at[0], Y(72) - 0.2, ZB + z).tube(
            [(1.6, 0), (1.6, 4.0), (3.6, 4.0, col), (3.6, yp + 3.0 - Y(72), col)], "tin", "y", 12
        )


def mainboard(m, arts, rear):
    """[objects] of the board; `rear` = the closed model's sockets, which are soldered to it."""
    boards = arts["boards"]
    x0, y0, x1, y1 = lay.FRAME
    hole = (X(lay.POST_HOLE[0]), Y(lay.POST_HOLE[1]), lay.POST_HOLE[2] * lay.MM)
    ob = sheet("board", [(X(x), Y(y)) for x, y in lay.OUTLINE[::-1]], ZB, lay.THICK, m["boards"], boards, "top", "solder", (X(x0), X(x1), Y(y1), Y(y0)),
               [hole, *((X(x), Y(y), 1.8) for x, y in lay.SCREWS)])  # fmt: skip
    k = bits.Kit(arts["in_uv"], arts["in"])
    small_parts(k)
    sockets(k)
    for ref, x, y, n in lay.KEY_PLUGS:
        key_plug(k, x, y, n, ref == "CON1")
    for _, x, y in lay.DRIVE_PLUGS:
        drive_plug(k, x, y)
    for part, ref, x, y, pins, wide, _, right, _ in lay.CHIPS:
        if part == "mainboard":
            on(k, x, y, -90 if right else 90).dip(pins, 15.24 if wide else 7.62, ref)
    on(k, lay.CARD_PINS[1], lay.CARD_PINS[2])
    for y, z in ((1.3, 0.2), (-1.3, 0.2)):
        k.box(33.0, 2.4, 2.4, "black", y=y, z=z)
    for i in range(13):
        u = (i - 6) * 2.54
        for y, z in ((1.3, 5.0), (-1.3, 2.46)):
            k.wire([(u, y, -0.2), (u, y, z), (u, -13.6, z)], 0.36)
    rear_bodies(k)
    return [ob, k.make("bits_fixed", m["bits"]), *rear]


def board_screws(k):
    for x, y in lay.SCREWS:
        k.at(X(x), Y(y), ZB).screw(2.9, 0, 1.9)
        k.tube([(1.45, -7.5), (1.45, 0)], "pin", "z", 8)


def chips(m, arts):
    out = {}
    for part, ref, x, y, pins, wide, soc, right, _ in lay.CHIPS:
        if part != "mainboard":
            k = out.setdefault(part, bits.Kit(arts["in_uv"], arts["in"]))
            on(k, x, y, -90 if right else 90, 3.2 * S if soc else 0).dip(pins, 15.24 if wide else 7.62, ref)
    k = out["ic_asic"] = bits.Kit(arts["in_uv"], arts["in"])
    on(k, *lay.ASIC, 0, 3.4)
    inside.legs(k, 21, (26.7, 26.7), (14.65, 14.65), 2.4, 0.35, 0, 0.6)
    k.box(29.3, 29.3, 2.1, "chip", z=0.3, taper=-0.1, floor=True)
    k.box(29.3, 29.3, 2.1, "chip", z=2.4, taper=0.2, top="ASIC")
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def ram_card(m, arts):
    """256 KB card on the pins at the front of the board."""
    x0, x1, y0, y1 = lay.CARD
    z = lay.CARD_Z
    ob = sheet(
        "card",
        [(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
        z,
        1.6,
        m["boards"],
        arts["boards"],
        "card",
        "cardback",
        lay.CARD,
    )
    k = bits.Kit(arts["in_uv"], arts["in"])
    cx = X(lay.CARD_PINS[1])
    grow(k.at(cx, y1 - 4.4, z)).box(33.6, 8.4, 5.6, "black", taper=0.1)
    for i in range(13):
        for h in (1.6, 4.1):
            k.box(0.9, 0.05, 0.9, "socket", x=(i - 6) * 2.54, y=4.24, z=h)
    for _, x, y in lay.CARD_CHIPS:
        grow(k.at(x, y, z, 90)).dip(20, 7.62, "card")
    grow(k.at(x1 - 4.6, 76.0, z, 90)).can(5.0, 11.0, strip="can")
    return [ob, k.make("bits_ram", m["bits"])]
