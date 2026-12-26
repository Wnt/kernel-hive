"""Circuit boards of the Indigo2: video board, the two boards of the XZ graphics, processor board with its module and memory, bus
backplane with the front fan. Places: indigo2_inlayout.py; heights of chips and connectors are estimates (indigo2.sources.md, "Inside").
"""

from machines import gateway_boards
from machines import indigo2_inart as inart
from machines import indigo2_inlayout as ly
from machines.dc5800_units import bx

FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
SLOT = ((0, 1, 0), (-1, 0, 0), (0, 0, 1))  # own x to the rear, own y to the open side, parts up
MODULE = ((0, -1, 0), (1, 0, 0), (0, 0, 1))  # own x to the front, own y to the right
WALL = ((0, -1, 0), (0, 0, 1), (-1, 0, 0))  # own x to the front, own y up, parts to the open side
LIFT = 21.6  # the module's upper face above the processor board, less its thickness


def Kit(arts, at=(0, 0, 0), axes=FLAT):
    """Board kit whose own x, y and z point along `axes`."""
    return gateway_boards.Kit({"gwin": arts["xt"]}, (at, tuple(zip(*axes, strict=True))))


def legs(n):
    return min((8, 14, 20, 30, 40), key=lambda q: abs(q - n))


def chips(k, lot):
    """Flat packs and small outline chips from above; y counts down from the upper edge."""
    for x, y, w, h, name in lot:
        k.at(x, -y, 0)
        if name == "prom":
            k.box(w + 3, h + 3, 4.0, "slot", z=0.1, taper=0.4)
            k.label("prom", w, h, z=4.12)
        elif min(w, h) >= 10.5:
            k.pack(w, h, 0, legs(w / 1.0), legs(h / 1.0), inart.key(name, w, h), 0)
        elif w >= h:
            k.small(w, h, legs(w / 1.3), inart.key(name, w, h))
        else:
            k.box(w - 0.6, h, 2.0, "chip", z=0.2, top=inart.key(name, w, h))
            for s in (1, -1):
                q = [
                    (s * (w / 2 + 0.9), -s * (h / 2 - 0.4), 0.06),
                    (s * (w / 2 + 0.9), s * (h / 2 - 0.4), 0.06),
                    (s * (w / 2 - 0.3), s * (h / 2 - 0.4), 1.2),
                    (s * (w / 2 - 0.3), -s * (h / 2 - 0.4), 1.2),
                ]
                k.quad(q, f"legs{legs(h / 1.3)}")


def bits(k, small, up=-1):
    for x, y, w, h, c in small:
        k.at(x, up * y, 0).box(w, h, 1.4 if w * h > 5 else 0.9, c, z=0.05)


def cans(k, lot):
    for x, y, w, h in lot:
        k.at(x, -y, 0).box(w, h, 4.6, "steel", z=0.3, taper=0.5)


def slotboard(m, arts, name):
    """One of the boards that lie in the card cage, with the edge that plugs into the backplane."""
    k = Kit(arts, (ly.EDGE_X - ly.W3, ly.FRONT_Y, ly.BOARD_Z[name]), SLOT)
    w, h, n = ly.L3, ly.W3, ly.NARROW[name]
    outline = [(0, -h), (ly.NOTCH, -h), (ly.NOTCH, n - h), (w, n - h), (w, 0), (0, 0)]
    gateway_boards.sheet(k, name, outline, (0, -h, w, 0), "pcbe")
    chips(k, {"gr5": ly.GR5, "vb2": ly.VB2, "video": ly.VIDEO}[name])
    bits(k, ly.small(name))
    if name == "gr5":
        for x, y, a, b, t, c in ly.GR5_PLUGS:
            k.at(x, -y, 0).box(a, b, t, c, z=0.1, top="gio")
        k.at(71, -91.6, 0).box(22, 2.2, 6.0, "worange", z=0.2)
    elif name == "vb2":
        for x, y, a, b, t, c in ly.VB2_PLUGS:
            k.at(x, -y, 0).box(a, b, t, c, z=0.1, top="white")
        cans(k, (ly.VB2_CAN,))
        x, y = 146, 5  # its counterpart hangs below and joins the two boards of the set
        k.at(x, -y, -1.6 - 9.0).box(116, 7.4, 8.9, "sblack", floor=True)
        for x, y in ly.POSTS:
            k.at(x, -y, ly.BOARD_Z["gr5"] - ly.BOARD_Z["vb2"] + 0.1).tube([(3.0, 0), (3.0, 18.4)], "white", "z", 6)
    else:
        cans(k, ly.VIDEO_CANS)
    if name != "gr5":
        for x, y in ly.POSTS:
            k.at(x, -y, 0).screw(3.0, 0.1, 1.6)
    if name == "gr5":
        k.at(77, -h - 0.6, -1.7).box(120, 1.4, 1.8, "gilt", floor=True)
    return [k.make(f"bits_{name}", m["inside"])]


def module(m, arts):
    """R4600 module: ceramic processor under a black pin cooler, four cache chips, its program in a brown socket."""
    x, y, z = ly.MOD_AT
    k = Kit(arts, (x + ly.MH, y, z + LIFT - 5.0), MODULE)
    w, h = ly.MW, ly.MH
    k2 = [(0, -h), (w, -h), (w, 0), (0, 0)]
    gateway_boards.sheet(k, "module", k2, (0, -h, w, 0), "pcbe")
    chips(k, ly.MOD)
    taken = [q[:4] for q in (*ly.MOD, ly.CPU, ly.SOCKET, ly.MOD_CAN, *ly.MOD_CHIPS)] + [
        (a, b, 10, 10) for a, b in (*ly.MOD_SCREWS, *ly.MOD_HOLES)
    ]
    bits(k, ly.scatter("module", taken, (42, 14, 157, 118), 90))
    x, y, a, b = ly.CPU
    k.at(x, -y, 0).box(a + 2, b + 2, 3.4, "sblack", z=0.1)
    k.at(x, -y, 3.5).box(a, b, 3.0, "ceramic")
    for dx, dy, p, q in ((18, 19, 4, 4), (0, 17, 6, 1.4), (0, -19, 12, 1.6), (-19, 0, 1.4, 4), (18.6, 0, 1.4, 4)):
        k.at(x + dx, -y + dy, 6.5).box(p, q, 0.12, "gold")
    x, y, a, b = ly.SINK
    k.at(x, -y, 6.5).box(a, b, 2.0, "sblack")
    for i in range(9):
        for j in range(7):
            k.at(x + (i - 4) * (a - 1.6) / 8, -y + (j - 3) * (b - 1.8) / 6, 8.5).box(1.6, 1.8, 10.0, "sblack")
    x, y, a, b = ly.SOCKET
    k.at(x, -y, 0).box(a, b, 3.0, "sock", z=0.1)
    for s in (-1, 1):
        k.at(x, -y + s * (b / 2 - 1.5), 3.1).box(a, 3.0, 2.6, "sock")
        k.at(x + s * (a / 2 - 1.5), -y, 3.1).box(3.0, b - 6, 2.6, "sock")
    k.at(x, -y, 3.1).box(a - 6.4, b - 6.4, 2.0, "chip")
    k.label("prom", 10, 10, z=2.06)
    cans(k, (ly.MOD_CAN,))
    for x, y, a, b in ly.MOD_CAPS:
        k.at(x, -y, 0).box(a, b, 3.0, "tant", z=0.1, taper=0.3)
    for x, y, a, b in ly.MOD_CHIPS:
        k.at(x, -y, 0).box(a, b, 2.0, "cap", z=0.1, taper=0.2)
    for x, y in ly.MOD_SCREWS:
        k.at(x, -y, 0).tube([(3.5, 0.1), (3.5, 1.2), (2.6, 2.4), (0.6, 2.6)], "steel", "z", 14)
        k.at(x, -y, 1.6 - LIFT).tube([(2.4, 0), (2.4, LIFT - 6.6)], "steel", "z", 8)
    k.at(101, -5.6, -9.0).box(106, 7.4, 7.3, "sblack", floor=True)
    return [k.make("bits_module", m["inside"])]


def mainboard(m, arts):
    k = Kit(arts, (0, 0, ly.MAIN_Z))
    x0, y0, x1, y1 = ly.MAIN
    outline = [(x0, -124.0), (-108.0, -124.0), (-108.0, y0), (x1, y0), (x1, y1), (x0, y1)]
    gateway_boards.sheet(k, "main", outline, ly.MAIN, "pcbe")
    chips(k, [(x, -y, w, h, name) for x, y, w, h, name in ly.MAINCHIPS])
    furniture(k)
    bits(k, ly.main_small(), 1)
    mid, ln = sum(ly.SIMM_X) / 2, ly.SIMM_X[1] - ly.SIMM_X[0]
    for y in ly.SIMM_Y:
        k.at(mid, y, 0).box(ln + 8, 5.4, 6.0, "sblack", z=0.1, top="simmslot")
        for s in (-1, 1):
            k.at(mid + s * (ln / 2 + 2), y, 6.1).box(4.0, 5.0, 7.0, "sblack")
            k.at(mid + s * (ln / 2 - 0.6), y + 1.6, 6.1).box(1.6, 0.8, 5.0, "steel")
    x, y, _ = ly.MOD_AT
    k.at(x + ly.MH - 5.6, y - 101, 0).box(7.4, 106, 7.0, "sblack", z=0.1)  # socket of the processor module
    k.at(-83.6, 42, 0).box(9.0, 290, 8.4, "sblack", z=0.1)  # socket of the backplane
    for y in (188, 160, 132):  # leads of the power supply
        k.at(77, y, 0).box(9.0, 24, 12.0, "white", z=0.1)
        for i in range(5):
            k.at(77, y + (i - 2) * 4.2, 12.1).box(2.4, 2.4, 0.06, "slot")
    k.at(76, -84, 0).box(9.0, 56, 9.0, "slot", z=0.1)  # disk bus
    for x, w, d, h in (
        (62, 36, 13, 19),
        (31, 14, 12, 10),
        (5.5, 14, 14, 10),
        (-13, 40, 16, 14),
        (-81.7, 58, 14, 9),
        (-169, 66, 12, 13),
    ):  # rear sockets from inside
        k.at(x, 217 - d / 2, 0).box(w, d, h, "tin" if w > 34 else "sblack", z=0.1)
    riser(k)
    for i in range(6):
        k.at(-60 + 14 * i, -146, 0).tube([(4.0, 0), (4.0, 9.6), (3.6, 10)], "sblack", "z", 12)
    return [k.make("bits_main", m["inside"]), soundboard(m, arts)]


def furniture(k):
    """What is no chip on the processor board: crystals, program memories, coils, the clock with its battery."""
    cans(k, [(x, -y, w, h) for x, y, w, h in ly.MAIN_CANS])
    for x, y in ly.MAIN_PROMS:
        k.at(x, y, 0).box(9.0, 9.0, 3.4, "sblack", z=0.1, taper=0.3)
        k.at(x, y, 3.42).box(7.0, 7.0, 0.1, "ivory")
    for x, y in ly.MAIN_COILS:
        k.at(x, y - 6, 4.6).tube([(1.0, -4), (1.0, 0), (4.2, 0), (4.2, 12), (1.0, 12), (1.0, 16)], "plug", "y", 12)
    for x, y in ly.MAIN_TANTS:
        k.at(x, y, 0).box(7.0, 4.2, 3.0, "tant", z=0.1, taper=0.3)
    for x, y in ly.MAIN_BLUES:
        k.at(x, y, 0).box(19.0, 2.0, 7.0, "packblue", z=0.4)
    x, y, w, h = ly.CLOCK
    k.at(x, y, 0).box(w, h, 8.4, "sblack", z=0.6, taper=0.3)
    k.at(32, 194, 0).box(44, 7, 9.0, "ivory", z=0.1)  # plug of the upright board


def soundboard(m, arts):
    """Small board with the two sound converters, plugged on top of the processor board."""
    x0, y0, x1, y1 = ly.AUDIO
    box = (x0, y0, x1, y1)
    b = Kit(arts, (0, 0, ly.MAIN_Z + ly.AUDIO_Z))
    gateway_boards.sheet(b, "audio", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], box, "pcbe")
    b.at((x0 + x1) / 2, y0 + 6.5, -1.7 - 6.4).box(66, 9, 6.3, "sblack", floor=True)
    for x in (-150, -172):
        b.at(x, y1 - 17, 0).pack(18, 18, 0, 20, 20, inart.key("codec", 18, 18), 0)
    b.at(x1 - 2.4, y1 - 42, 0).box(3.0, 44, 6.0, "ivory", z=0.1)
    for i in range(5):
        b.at(x1 - 8 - 7.4 * i, y1 - 3.4, 0).box(6.0, 6.0, 7.0, "red", z=0.1)
    return b.make("bits_sound", m["inside"])


def riser(k):
    """Upright board behind the upper row of rear sockets; its solder side looks to the front."""
    x0, x1, y, z0, z1 = -8.0, 84.0, 199.0, 9.0, 98.0
    bx(k, x0, x1, y, y + 1.6, z0, z1, "pcbe")
    k.at().quad([(x0, y - 0.05, z0), (x1, y - 0.05, z0), (x1, y - 0.05, z1), (x0, y - 0.05, z1)], "riser")
    for x, z, w, h in (
        (72.4, 88.8, 15, 15),
        (51.7, 88.7, 15, 15),
        (72.5, 63.5, 15, 15),
        (51.7, 63.4, 15, 15),
        (31.3, 78.0, 12, 40),
        (5.5, 71.2, 12, 54),
    ):
        bx(
            k,
            x - w / 2,
            x + w / 2,
            y + 1.6,
            220.6,
            z - ly.MAIN_Z - h / 2,
            z - ly.MAIN_Z + h / 2,
            "sblack" if w > 12 else "tin",
        )


def memory(m, arts):
    """Four modules in the bank the guide fills first, chips to the front."""
    k = Kit(arts)
    x0, x1 = ly.SIMM_X
    z = ly.MAIN_Z + 3.0
    for i in ly.FITTED:
        y = ly.SIMM_Y[i]
        bx(k, x0, x1, y - 0.65, y + 0.65, z, z + 26, "pcbe")
        for s, name in ((-1, "simm"), (1, "simm_b")):
            q = [(x0, z), (x1, z), (x1, z + 26), (x0, z + 26)]
            q = q if s < 0 else [q[1], q[0], q[3], q[2]]
            k.at().quad([(a, y + s * 0.68, b) for a, b in q], name)
        for j in range(9):
            x = x0 + 9.5 + 11.1 * j
            bx(k, x - 4.2, x + 4.2, y - 3.0, y - 0.7, z + 7.6, z + 22.4, "chip")
    return [k.make("bits_ram", m["inside"])]


def backplane(m, arts):
    """Gold sheet wall with the green bus board on it: two brown bus slots, two black graphics slots, coloured resistor packs."""
    k = Kit(arts, (ly.BP_X, ly.BP_Y, ly.BP_Z + ly.BP[1]), WALL)
    w, h = ly.BP
    gateway_boards.sheet(k, "bp", [(ly.BP_A, -h), (w, -h), (w, 0), (ly.BP_A, 0)], (0, -h, w, 0), "pcbe")
    a, b = ly.LONG
    top = ly.BP_Z + h
    for z in (80.4, 60.1, 100.7):
        k.at((a + b) / 2, z - top, 0).box(b - a, 8.0, 3.4, "buscol", z=0.1, top="bus")
    a, b = ly.SHORT
    for z in (71.0, 50.6, 30.4):
        k.at((a + b) / 2, z - top, 0).box(b - a, 7.4, 3.4, "plug", z=0.1, top="gio")
    for i, (a, b, c) in enumerate(ly.PACKS):
        k.at((a + b) / 2, -3.6, 0).box(b - a, 2.4, 3.2, {"wyellow": "yellow", "wred": "red"}[c], z=0.1)
        k.at((a + b) / 2, -7.4, 0).box(b - a, 2.4, 3.2, ("sblack", "yellow", "sblack", "sblack")[i], z=0.1)
    a, b = ly.BLUES
    for j in range(3):
        for i in range(3):
            k.at(a + 10.5 + 21 * i - (3 if j == 1 else 0), -5.0 - 4.4 * j, 0).box(20, 2.4, 3.2, "packblue", z=0.1)
    for x, y in ly.BP_SCREWS:
        k.at(x, -y, 0).tube([(3.4, 0.1), (3.4, 1.2), (2.4, 2.2), (0.6, 2.4)], "steel", "z", 12)
    k.at()
    k2 = Kit(arts)
    bx(k2, ly.BP_X + 4.4, ly.BP_X + 5.6, -118.0, 182.0, 24.0, 117.4, "brass")
    x0, x1 = ly.BP_X - 1.0, ly.BP_X + 5.6
    bx(k2, x0, x1, -118.0, 182.0, 117.4, 118.4, "brass")
    k2.at().quad([(x0, 182, 118.42), (x0, -118, 118.42), (x1, -118, 118.42), (x1, 182, 118.42)], "chromate")
    bx(k2, ly.BP_X - 2.0, ly.BP_X + 4.4, 181.0, 182.0, 30.0, 117.4, "brassd")
    for y in (-60, 20, 100):
        k2.at(ly.BP_X + 3.0, y, 60).box(2.4, 6, 6, "brassd", floor=True)
    return [k.make("bits_bp", m["inside"]), k2.make("bits_bpwall", m["inside"]), *fan(m, arts)]


def fan(m, arts):
    """The fan stands aslant in the opening of the front box, on a gold bracket of the backplane."""
    c, d = 0.77, 0.638  # along the fan, and across it
    k = Kit(arts, (-167.0, -174.0, 68.4), ((c, -d, 0), (0, 0, 1), (-d, -c, 0)))  # faces the front left corner
    k.at().fan(86.0, 18.0, 40.0, 17.0, 7, "", -9.0)
    for s in (-1, 1):  # frame of the bracket behind the fan
        k.at(s * 39, 0, -11.2).box(8, 88, 1.2, "brass", floor=True)
        k.at(0, s * 41, -11.2).box(70, 6, 1.2, "brass", floor=True)
    k2 = Kit(arts)
    bx(k2, -128.0, -84.0, -133.4, -132.4, 26.0, 112.6, "brassd")
    z0, z1 = 112.6, 113.8
    plate = [(-122.0, -133.4), (-201.0, -133.4), (-201.0, -136.0), (-124.0, -199.8), (-122.0, -199.8)]
    n = k2.at()._add([(x, y, z) for z in (z1, z0) for x, y in plate])
    top = range(n, n + 5)
    u0, v0, u1, v1 = k2.rects["chromate"][0]
    k2.poly(list(top), [(u0 + (u1 - u0) * (x + 202) / 82, v0 + (v1 - v0) * (y + 201) / 70) for x, y in plate])
    k2.poly([q + 5 for q in reversed(top)], "brassd")
    for i in range(5):
        j = (i + 1) % 5
        k2.poly([n + i, n + 5 + i, n + 5 + j, n + j], "brassd")
    (xa, ya), (xb, yb) = plate[2:4]  # its lip along the fan
    n = k2.at()._add([(xa, ya, z0 - 9), (xb, yb, z0 - 9), (xb, yb, z0), (xa, ya, z0)])
    k2.poly([n, n + 1, n + 2, n + 3], "brassd")
    k2.poly([n + 3, n + 2, n + 1, n], "brassd")
    bx(k2, -122.6, -88.0, -140.0, -124.0, z0, z1, "brass")
    bx(k2, -89.4, -78.0, -124.0, -117.0, 100.0, z1, "brass")
    bx(k2, -89.4, -88.0, -140.0, -118.0, 88.0, z0, "brassd")
    return [k.make("bits_fan", m["inside"]), k2.make("bits_fanplate", m["inside"])]
