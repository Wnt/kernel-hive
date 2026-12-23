"""System board of the HP Compaq dc5800 with what plugs into it: processor, its clamp, northbridge cooler, memory, battery.
Built from dc5800_layout.py. Machine frame as in dc5800_front.py. Sources: dc5800.sources.md, "Inside".
"""

import math
from types import SimpleNamespace

import geo

from machines import dc5800_layout as lay
from machines.ibm5160_boards import Kit, sheet

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

AT = (-68.0, 155.3, 5.9)  # front lower corner of the board's component side
AXES = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # rows of the frame: X runs to the rear, Y up, height towards the open side


def frame(arts):
    return Kit(arts, AT, AXES)


def spot(p, h=0.0):
    """Board place -> machine (x, y, z)."""
    return (AT[0] + h, AT[1] + p[0], AT[2] + p[1])


def ring_coil(k, p, a, b, turned, core):
    """Wound ring lying flat, a x b mm."""
    k.at(*p, 0, 90 if turned else 0)
    keep = k.m
    k.m = keep @ Matrix.Diagonal((a / b, 1, 1, 1))
    r, n = b / 2 - 0.7, 12
    k.tube(
        [(r * 0.95, 0.8), (r, 1.6), (r, 6.6), (r * 0.92, 7.4), (r * 0.62, 7.4, "ink"), (r * 0.58, 6.0, "ink")],
        core,
        "z",
        n,
    )
    k.m = keep
    for deg in (-48, -16, 16, 48, 132, 164, 196, 228):
        t = math.radians(deg)
        c, s = math.cos(t), math.sin(t)
        q = [(c * w * a / b, s * w, z) for w, z in ((r * 0.62, 0.5), (r * 0.62, 7.7), (r + 0.3, 7.7), (r + 0.3, 0.3))]
        k.wire(q, 0.6, "copper", 4)


def cube(k, p):
    """Square ferrite coil of the processor's supply, its winding seen through the top."""
    k.at(*p)
    k.box(11, 11, 6.0, "ferrite", z=0.4)
    for s in (-1, 1):
        k.box(11, 2.2, 3.4, "ferrite", y=s * 4.4, z=6.4)
        k.box(2.6, 6.6, 3.4, "ferrite", x=s * 4.2, z=6.4)
    for i in range(4):
        k.at(p[0] - 2.2 + 1.45 * i, p[1], 7.6).tube([(0.85, -3.2), (0.85, 3.2)], "coil", "y", 6)


def legs(k, n, half, reach, along, z):
    """Row of flat pins: each one slanting face from the body to the board, on both sides."""
    for s in (-1, 1):
        for i in range(n):
            q = (i - (n - 1) / 2) * along
            pts = [
                (s * half, q - along * 0.22, z),
                (s * half, q + along * 0.22, z),
                (s * (half + reach), q + along * 0.22, 0.1),
                (s * (half + reach), q - along * 0.22, 0.1),
            ]
            u = k.uv["pin"]
            k.quad(pts if s < 0 else pts[::-1], (*u, *u))


def chip(k, n, x, y, a, b, h, sides, name):
    p = lay.at(n, x, y, h)
    k.at(*p, 0, 180)
    k.box(a, b, h - 0.1, "chip", z=0.1, top="ic:" + name if name else None, taper=0.05)
    pitch = 0.65 if max(a, b) > 8 else 1.27
    if sides in ("x", "both"):
        legs(k, int((b - 0.6) / pitch), a / 2, 1.0, pitch, h * 0.5)
    if sides in ("y", "both"):
        k.at(*p, 0, 90)
        legs(k, int((a - 0.6) / pitch), b / 2, 1.0, pitch, h * 0.5)


def can(k, n, x, y, dia, h, sleeve):
    k.at(*lay.at(n, x, y, h))
    r = dia / 2
    k.tube([(r * 0.96, 0.1), (r, 0.8), (r, h - 0.5), (r * 0.86, h, "captop")], sleeve, "z", 12)
    if sleeve != "polymer":  # score marks
        for a, b in ((r * 1.1, 0.24), (0.24, r * 1.1)):
            k.box(a, b, 0.05, "grey", z=h)
        if sleeve in ("ink", "plum"):  # light band of the minus pole
            k.box(0.12, r * 0.7, h - 2, "grey", x=-r * 0.99, z=1)
    else:
        k.box(r * 0.6, r * 1.2, 0.05, "sky", x=-r * 0.42, z=h)


def header(k, n, x, y, a, b, colour, h):
    """Pins at 2.54 mm in a shrouded or bare block."""
    p, w, d = lay.at(n, x, y, h), a * 2.54, b * 2.54
    k.at(*p)
    if h >= 8:  # shroud with a key gap
        k.box(w + 1.6, d + 1.6, 2.2, colour)
        for s in (-1, 1):
            k.box(w + 2.6, 0.9, h, colour, y=s * (d / 2 + 0.9))
            k.box(0.9, d + 2.6, h, colour, x=s * (w / 2 + 0.9))
    else:
        k.box(w, d, 2.5, colour or "ink")
        if h:
            k.box(w if a > b else 0.8, 0.8 if a > b else d, h, colour, y=d / 2 if a > b else 0, x=0 if a > b else w / 2)
    for i in range(a):
        for j in range(b):
            k.box(0.64, 0.64, 7.4, "gold", x=(i - (a - 1) / 2) * 2.54, y=(j - (b - 1) / 2) * 2.54, z=1.2)


def sata(k, n, x, y, colour):
    k.at(*lay.at(n, x, y, 8), 0, 180)
    k.box(16.8, 6.2, 2.0, colour, z=0.2)
    for s in (-1, 1):
        k.box(16.8, 1.0, 8.2, colour, y=s * 2.6, z=0.2)
        k.box(1.2, 6.2, 8.2, colour, x=s * 7.8, z=0.2)
    k.box(10.6, 1.2, 7.0, colour, z=1)
    k.box(9.0, 0.1, 5.4, "gold", y=-0.65, z=2)
    k.box(1.2, 2.0, 7.0, colour, x=-5.6, y=1.0, z=1)


def slots(k):
    for x, y, w, kind in lay.SLOTS:
        body, deep = ("ivory", 9.0) if kind == "pci" else ("socket", 7.4)
        k.at(x, y, 0, 180).box(w, deep, 11.2, body, z=0.2, top="slot:" + kind)
        if kind == "x16":  # latch at the front end
            k.box(9, 5, 5, "socket", x=w / 2 + 4.4, z=0.2)
            k.box(3, 6, 13, "socket", x=w / 2 + 8, z=2)
    for i, y in enumerate(lay.DIMMS):
        light = i % 2
        k.at(lay.DIMM_X, y, 0, 180).box(140, 6.4, 8.8, "ivory" if light else "ink", z=0.2, top=f"dimm:{light}")
        for s in (-1, 1):  # white levers, closed on the modules
            k.box(6.4, 5.6, 6.5, "ivory", x=s * 73.0, z=0.2)
            k.box(5.0, 4.0, 13.5, "ivory", x=s * 72.6, z=6.5, taper=0.5)
            k.box(4.4, 5.8, 2.6, "ivory", x=s * 73.8, z=20.0)


def socket(k):
    """LGA775 socket and its stiffener. The clamp and its lever are parts of their own."""
    x, y = lay.CPU
    k.at(x, y, 0, 180)
    k.box(41, 41, 3.0, "socket", z=0.2)
    k.label("contacts", 38, 38, z=3.24)
    for s in (-1, 1):
        k.box(41, 2.4, 1.6, "socket", y=s * 19.8, z=3.2)
        k.box(2.4, 37, 1.6, "socket", x=s * 19.8, z=3.2)
        k.box(3.0, 56, 1.6, "frame", x=s * 22.6, z=0.2)
        k.box(1.0, 50, 4.6, "frame", x=s * 23.8, z=0.2)
        k.box(46, 6.0, 1.6, "frame", y=s * 25.0, z=0.2)
        for t in (-1, 1):  # eyes of the clamp's hinge and of the lever's shaft
            k.box(5.0, 1.2, 6.0, "frame", x=t * 14, y=s * 28.2, z=0.2)


def rear_blocks(k):
    """Bodies of the rear sockets, between their faces and the board. In machine places, given as x, z."""

    def body(x0, x1, z0, z1, y0, y1, col):
        k.at((y0 + y1) / 2 - AT[1], (z0 + z1) / 2 - AT[2], x0 - AT[0]).box(y1 - y0, z1 - z0, x1 - x0, col)

    body(-68, -34.5, 91.2, 108, 395.5, 417.6, "tin")
    body(-68, -34.5, 110.5, 126, 397, 417.6, "tin")
    body(-68, -37.6, 131, 163, 409, 424.8, "vgablue")
    body(-68, -50, 135, 159, 402, 409, "vgablue")
    body(-53.4, -37.6, 167, 200, 409, 424.8, "tealport")
    body(-68, -53.4, 170, 197, 402, 424.8, "tealport")
    body(-68, -54.4, 167.4, 199, 405, 423.4, "ink")
    body(-68, -43.4, 201.4, 214.4, 401, 424.6, "tin")
    for z in (134, 160, 170, 197):  # angle brackets of the D sockets
        body(-68, -62, z - 3, z + 3, 398, 409, "tin")


def board(m, arts):
    k = frame(arts)
    b = SimpleNamespace(name="board", w=lay.W, h=lay.H)
    sheet(k, b, list(lay.OUTLINE))
    for x, y, a, c, h, col in lay.small():
        if h < 0.5:
            continue  # flat resistors are left to the print
        along = a > c
        k.at(x, y).box(a if along else a * 0.9, c * 0.9 if along else c, h * 0.96, "solder")
        k.box(a * 0.6 if along else a, c if along else c * 0.6, h, col)
    for q in lay.CANS:
        can(k, *q)
    for n, x, y, a, c, t, core in lay.RINGS:
        ring_coil(k, lay.at(n, x, y, 8), a, c, t, core)
    for n, x, y, _ in lay.CUBES:
        cube(k, lay.at(n, x, y, 9))
    for q in lay.CHIPS:
        chip(k, *q)
    for n, x, y, a, c, tab in lay.FETS:
        p = lay.at(n, x, y, 2)
        dx, dy = ((0, 0), (-1, 0), (1, 0), (0, -1), (0, 1))[tab]
        k.at(*p).box(a, c, 2.2, "chip", z=0.1, taper=0.15)
        if tab:
            k.box(
                1.2 if dx else a * 0.8,
                1.2 if dy else c * 0.8,
                0.6,
                "solder",
                x=dx * (a / 2 + 0.5),
                y=dy * (c / 2 + 0.5),
                z=0.05,
            )
    x, y = lay.ICH
    k.at(x, y, 0, 180).box(31, 31, 0.9, "pcbg", z=0.3)
    k.box(26, 26, 1.1, "chip", z=1.2, taper=0.3)
    k.label("ich", 31, 31, z=2.32)
    slots(k)
    socket(k)
    for q in lay.SATA:
        sata(k, *q)
    for q in lay.HEADERS:
        header(k, *q)
    for p, w, face in ((lay.ATX, 12, "atx"), (lay.ATX12, 2, "atx12")):
        k.at(*p, 0, 180).box(w * 4.2 + 1.2, 9.6, 12.4, "cream", z=0.2, top=face)
        k.box(4.0, 1.4, 8.0, "cream", y=5.4, z=3.4)
    k.at(*lay.FLOPPY).box(6.0, 48, 2.4, "ink", z=0.2)
    for s in (-1, 1):
        k.box(1.0, 50, 9, "ink", x=s * 3.9, z=0.2)
        k.box(8.8, 1.2, 9, "ink", y=s * 25, z=0.2)
    for i in range(17):
        for s in (-1, 1):
            if (i, s) != (14, 1):
                k.box(0.64, 0.64, 6.4, "gold", x=s * 1.27, y=(i - 8) * 2.54, z=1.4)
    k.at(*lay.BUTTON).box(6, 6, 3.4, "ink", z=0.1)
    k.tube([(1.9, 3.4), (1.9, 5.0)], "button", "z", 10)
    for n, x, y, a, c in lay.CRYSTALS:
        k.at(*lay.at(n, x, y, 3)).box(a, c, 3.4, "tin", z=0.2, taper=0.4)
    n, x, y = 2, 1055, 700  # clear CMOS and password jumper
    k.at(*lay.at(n, x, y, 6)).box(2.6, 5.2, 6.2, "turquoise", z=1.2)
    x, y = lay.BATTERY  # holder of the coin cell
    k.at(x, y).tube([(11.0, 0.2), (11.0, 3.6), (10.2, 3.6), (10.2, 2.2)], "ink", "z", 24)
    k.box(9, 3.4, 5.6, "ink", y=11.2, z=0.2)
    k.box(5, 1.0, 6.4, "tin", y=-10.6, z=0.2)
    for p in lay.SCREWS:
        k.at(*lay.at(*p)).tube([(4.0, 0.05), (4.0, 0.9), (3.4, 2.0), (1.9, 2.2), (1.7, 1.2, "hole")], "tin", "z", 14)
    rear_blocks(k)
    return k.make("bits_board", m["inside"])


# --- what plugs in -----------------------------------------------------------------------------------


def clamp(m, arts):
    """Load plate over the processor: a steel frame, hinged at its lower edge; and the place of that hinge."""
    k = frame(arts)
    x, y = lay.CPU
    k.at(x, y, 0, 180)
    z = 7.0
    for s in (-1, 1):
        k.box(9.5, 51, 1.4, "frame", x=s * 17.6, z=z, floor=True)
        k.box(25.7, 10.5, 1.4, "frame", y=s * 20.2, z=z, floor=True)
        k.box(1.0, 44, 2.6, "frame", x=s * 21.9, z=z - 1.6, floor=True)
        k.box(7, 5, 1.2, "frame", x=s * 9.0, y=27, z=z - 0.4, floor=True)
    k.box(8, 6, 1.2, "frame", y=-27.6, z=z - 0.4, floor=True)
    hinge = spot((x, y - 28.2), 5.2)
    return k.make("bits_clamp", m["inside"]), hinge


def lever(m, arts):
    """Bent wire that presses the clamp down; it turns about its shaft at the upper edge."""
    k = frame(arts)
    x, y = lay.CPU
    k.at(x, y, 0, 180)
    z = 5.2
    pts = [
        (18, -28.2, z),
        (5, -28.2, z),
        (4, -28.2, z + 3.4),
        (-4, -28.2, z + 3.4),
        (-5, -28.2, z),
        (-25.2, -28.2, z),
        (-26.6, -27, z),
        (-26.8, 10, z),
        (-26.8, 19, z),
        (-28.6, 21.6, z + 0.4),
        (-31.6, 21.4, z + 0.6),
        (-33.0, 18.6, z + 0.6),
        (-33.0, 9, z + 0.6),
    ]
    k.wire(pts, 1.0, "tin", 6)
    return k.make("bits_lever", m["inmetal"]), spot((x, y + 28.2), z)


def processor(m, arts):
    k = frame(arts)
    k.at(*lay.CPU, 0, 180)
    k.box(37.5, 37.5, 1.2, "pcbg", z=3.4)
    k.quad([(18.75, -18.75, 3.38), (-18.75, -18.75, 3.38), (-18.75, 18.75, 3.38), (18.75, 18.75, 3.38)], "lands")
    k.box(33.4, 33.4, 1.2, "lid", z=4.6, taper=0.2)
    k.box(29.4, 29.4, 2.4, "lid", z=5.8, taper=0.3)
    k.label("ihs", 28.6, 28.6, z=8.22)
    return k.make("bits_cpu", m["inmetal"])


def bridge(m, arts):
    """Northbridge with its finned block and the wire that holds it."""
    k = frame(arts)
    x, y = lay.BRIDGE
    k.at(x, y).box(37, 37, 1.2, "pcbg", z=0.4, floor=True)
    k.box(16, 16, 1.4, "chip", z=1.6)
    k.box(45, 50, 3.6, "alu", z=3.0, floor=True)
    for i in range(14):
        h = 25.0 if i != 7 else 8.0
        k.box(45, 1.1, h - 6.6, "alu", y=-24.4 + 48.8 * i / 13, z=6.6)
    clip = [
        (-24.5, 21, 0.6),
        (-24.5, 21, 9),
        (-23.6, 19, 10.6),
        (-22.8, 2.0, 12.4),
        (22.8, 2.0, 12.4),
        (23.6, -17, 10.6),
        (24.8, -29, 9),
        (24.8, -31, 0.6),
    ]
    k.wire(clip, 0.9, "tin", 6)
    return k.make("bits_bridge", m["inmetal"])


def memory(m, arts, i):
    """Module i (0 is nearest the processor), printed on both sides, eight chips on one."""
    k = frame(arts)
    y, w, h, z = lay.DIMMS[i], 133.35, 30.0, 3.0
    x0, x1 = lay.DIMM_X - w / 2, lay.DIMM_X + w / 2
    k.at()
    for s, name in ((-1, "ram_b"), (1, "ram_a")):  # -1 looks down
        a, b = (x0, x1) if s < 0 else (x1, x0)
        q = y + s * 0.65
        k.quad([(a, q, z), (b, q, z), (b, q, z + h), (a, q, z + h)], name)
    u = (*k.uv["ramgreen"], *k.uv["ramgreen"])
    c = [(x0, z), (x1, z), (x1, z + h), (x0, z + h)]
    for (a, za), (b, zb) in zip(c, [*c[1:], c[0]], strict=True):
        k.quad([(a, y - 0.65, za), (a, y + 0.65, za), (b, y + 0.65, zb), (b, y - 0.65, zb)], u)
    for j in range(8):
        x = x0 + 11 + 15.4 * j + (4 if j > 3 else 0)
        k.at(x, y - 1.25, z + 13.6).box(8, 1.1, 11.4, "chip", floor=True)
    return k.make("bits_ram", m["inside"])


def cell(m, arts):
    k = frame(arts)
    k.at(*lay.BATTERY, 2.4, 180).tube([(9.6, 0), (10, 0.5), (10, 2.7), (9.4, 3.2)], "captop", "z", 28)
    k.label("battery", 12.5, 12.5, z=3.24)
    return k.make("bits_cell", m["inmetal"])


__all__ = ["AT", "board", "bridge", "cell", "clamp", "frame", "geo", "lever", "memory", "processor", "spot"]
