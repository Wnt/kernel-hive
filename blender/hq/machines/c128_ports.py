"""Connectors of the Commodore 128 set. Parts here face +y round their own origin, as seen from
behind the machine: +x is on the left. `turn` swings them to the right flank of the case.

DE-9 dimensions: DIN 41652 / MIL-C-24308 shell size 1 (shell 16.9 x 8.4 mm, screws 25.0 mm, pins 2.77 / 2.84 mm).
"""

import math

import commodore as cbm
import geo
from machines import c128_case as cc
from machines.c128_art import RAISED
from parts import wide

try:
    from mathutils import Vector
except ImportError:
    Vector = None

LEFT = (-1, 0, 0)
PITCH, ROWS = 2.77, 2.84
SERIAL, VIDEO, RGBI = (6.3, 21.9), (-13.9, 21.9), (-102.35, 19.6)
PORT1 = 13.1  # y of control port 1
DEZ = 13.6


def dee(w, h, r=2.2, n=3):
    """D outline, wide side up."""
    lean = h * math.tan(math.radians(10))
    return [(x * (1 - 2 * lean / w * (0.5 - z / h)), z) for x, z in geo.rrect(w, h, r, n)]


def span(s):
    """Width of a raised word with the margin of its picture."""
    return (RAISED[s] or 1.6) + 0.8


def put(parts, at):
    for o in parts:
        geo.move(o, at)
    return parts


def turn(parts, y, z, x=cc.PANEL):
    """Swing parts that face +y so that they face +x, their origin at (x, y, z)."""
    for o in parts:
        geo.move(o, (x, y, z), (0, 0, -90))
    return parts


def de9_male(m):
    """Control port: black plastic shroud, nine pins, the row of five on top."""
    ring = [(20.6, 13.0, -0.2), (20.6, 13.0, 0.0), (19.0, 11.4, 0.0), (17.4, 9.6, -1.2), (17.2, 9.4, -7.0)]
    p = [geo.loft("fill_dsub", [geo.xz(dee(a, b, 2.4), y) for a, b, y in ring], m["socket"], False, True)]
    for k, z in ((5, ROWS / 2), (4, -ROWS / 2)):
        for i in range(k):
            p.append(geo.cylinder("fill_pin", 0.5, -7, -1.8, "y", m["steel"], ((i - (k - 1) / 2) * PITCH, z), 6))
    return p


def de9_female(m):
    """RGBI socket: steel flange and shell, black insert with nine holes, two hex jackscrews."""
    w, h = 16.3, 7.9
    p = [geo.box("fill_flange", (30.8, 1.0, 12.5), (0, -0.5, -6.25), m["steel"], 0.4, 1)]
    ring = [(w + 0.9, h + 0.9, 0), (w + 0.9, h + 0.9, 5.4), (w + 0.4, h + 0.4, 5.9), (w - 0.4, h - 0.4, 5.9)]
    p.append(geo.loft("fill_shell", [geo.xz(dee(a, b), y) for a, b, y in ring], m["steel"], False, False))
    p.append(geo.loft("fill_face", [geo.xz(dee(w - 0.5, h - 0.5), y) for y in (0.4, 5.7)], m["socket"], False, True))
    for k, z in ((5, ROWS / 2), (4, -ROWS / 2)):
        for i in range(k):
            p.append(geo.cylinder("fill_hole", 0.8, 5.6, 5.76, "y", m["void"], ((i - (k - 1) / 2) * PITCH, z), 6))
    for s in (-1, 1):
        p.append(geo.cylinder("fill_nut", 2.75, 0, 5.0, "y", m["steel"], (s * 12.5, 0), 6))
        p.append(geo.cylinder("fill_bore", 1.35, 4.9, 5.06, "y", m["void"], (s * 12.5, 0), 8))
    return p


def fill(parts):
    """The sockets sit on the main board, so the opened case has only their holes."""
    for o in parts:
        if not o.name.startswith("fill_"):
            o.name = "fill_" + o.name
    return parts


def edge(m, cx, z, n, pitch, gaps, y):
    """Bare board edge with its contacts, as at the cassette and the user port."""
    w = n * pitch + 4
    p = [geo.box("fill_pcb", (w, 26, 1.6), (cx, y - 13, z - 0.8), m["pcb"], 0)]
    for i in range(n):
        p.append(geo.box("fill_finger", (2.5, 8, 0.12), (cx + ((n - 1) / 2 - i) * pitch, y - 4.2, z + 0.8), m["gold"], 0))
    for i in gaps:
        p.append(geo.box("fill_key", (1.2, 7, 1.9), (cx + ((n - 1) / 2 - i - 0.5) * pitch, y - 3.4, z - 0.95), m["void"], 0))
    return p


def rear(m, arts, low):
    """Rear openings: positions from the brochure's square rear view, fitted camera."""
    b = cc.REAR
    base, p = [], []

    def hole(x0, x1, z0, z1, r=0.5, d=12.0):
        geo.cut(low, [geo.prism("h", geo.rrect(x1 - x0, z1 - z0, r, 2, (x0 + x1) / 2, (z0 + z1) / 2), "y", b - d, b + 6, None)], m["case"])

    def shroud(x0, x1, z0, z1, depth):
        """Dark walls that run in from the opening to the connector; they belong to the board."""
        for x, s in ((x0, -1), (x1, 1)):
            p.append(geo.box("fill_wall", (1.0, depth, z1 - z0 + 1), (x + s * 0.6, b - 2.7 - depth / 2, z0), m["dark"], 0))
        p.append(geo.box("fill_wall", (x1 - x0 + 2, depth, 0.8), ((x0 + x1) / 2, b - 2.7 - depth / 2, max(z0, 4.6)), m["dark"], 0))
        p.append(geo.box("fill_wall", (x1 - x0 + 2, depth, 0.8), ((x0 + x1) / 2, b - 2.7 - depth / 2, z1), m["dark"], 0))

    def text(s, x, z):
        p.append(wide(m, arts, "e" + s, span(s), (x, b + 0.06, z), LEFT))

    def dark(x0, x1, z0, z1, d):
        p.append(geo.box("fill_dark", (x1 - x0 + 3, 1, z1 - z0 + 3), ((x0 + x1) / 2, b - d, max(z0 - 1.5, 4.6)), m["void"], 0))

    # expansion port: 44-contact slot in a steel hood
    hole(79.1, 151.9, 6.4, 29.8)
    shroud(79.1, 151.9, 6.6, 29.6, 24)
    dark(79.1, 151.9, 6, 30, 26)
    x = 115.5
    for q, w, z in ((x, 74.0, 29.8), (x, 74.0, 5.8)):
        p.append(geo.box("fill_hood", (w, 24, 0.6), (q, b - 14, z), m["black"], 0))
    for s in (-1, 1):
        p.append(geo.box("fill_hood", (0.6, 24, 24), (x + s * 37, b - 14, 6), m["black"], 0))
    p.append(geo.box("fill_slot", (66.0, 9, 11.0), (x - 1.0, b - 21.5, 13.6), m["socket"], 0.6, 1))
    p.append(geo.box("fill_mouth", (58.0, 0.3, 2.4), (x - 1.0, b - 16.95, 17.9), m["void"], 0))
    for i in range(22):
        for z in (17.4, 20.8):
            p.append(geo.decal("fill_contact", 1.3, 0.75, (x - 1.0 + (10.5 - i) * 2.54, b - 16.75, z), LEFT, (0, 0, 1), m["gold"], (0, 0, 0, 0)))
    text("EXPANSION PORT", 114.6, 31.9)
    # cassette and user port: board edges
    hole(18.8, 70.8, 4.3, 19.4)
    shroud(18.8, 70.8, 4.6, 19.2, 25)
    dark(18.8, 70.8, 4.4, 19.4, 28)
    p += edge(m, 44.8, 13.2, 6, 3.96, (1,), b - 5)
    text("CASSETTE", 44.1, 22.0)
    hole(-200.2, -121.9, 4.3, 19.4)
    shroud(-200.2, -121.9, 4.5, 19.2, 25)
    dark(-200.2, -121.9, 4.4, 19.4, 28)
    p += edge(m, -161.0, 12.6, 12, 3.96, (0, 9), b - 5)
    text("USER PORT", -161.7, 21.7)
    # serial bus and composite video: DIN sockets behind a bevelled ring in the case
    for (x, z), n, s in ((SERIAL, 6, "SERIAL"), (VIDEO, 8, "VIDEO")):
        ring = [[(x + q * math.cos(math.tau * i / 36), z + q * math.sin(math.tau * i / 36)) for i in range(36)] for q in (8.6, 9.4)]
        geo.cut(low, [geo.loft("h", [geo.xz(ring[0], b - 8), geo.xz(ring[0], b - 1.7), geo.xz(ring[1], b + 0.02), geo.xz(ring[1], b + 5)], None)], m["case"])
        p += fill(cbm.din(m, (x, b - 2.3, z), "y", n, 8.5, 22))
        text(s, 5.0 if n == 6 else -14.6, 8.6)
    # channel switch and modulator output
    hole(-47.2, -36.5, 17.1, 25.7, 0.2)
    p.append(geo.box("fill_can", (16, 1, 12), (-41.8, b - 6, 15.4), m["void"], 0))
    p.append(geo.box("fill_swslot", (7.4, 0.5, 3.4), (-41.8, b - 5.4, 19.7), m["socket"], 0))
    p.append(geo.box("fill_swknob", (2.6, 3.2, 2.6), (-43.6, b - 4.4, 20.1), m["black"], 0.3, 1))
    text("L-H", -42.9, 13.2)
    x, z = -67.6, 25.0
    geo.cut(low, [geo.cylinder("h", 6.0, b - 8, b + 5, "y", None, (x, z), 30)], m["case"])
    p += [geo.cylinder("fill_rfback", 6.4, b - 7, b - 4.2, "y", m["black"], (x, z), 22), geo.loft("fill_rf", [geo.xz([(x + q * math.cos(math.tau * i / 24), z + q * math.sin(math.tau * i / 24)) for i in range(24)], b + d) for q, d in ((4.3, -5), (4.3, 1.4), (3.7, 1.4), (3.7, -4))], m["steel"], False, False),
          geo.cylinder("fill_rfi", 3.65, b - 4.5, b + 0.6, "y", m["black"], (x, z), 18), geo.cylinder("fill_rfc", 1.6, b, b + 0.75, "y", m["void"], (x, z), 12)]  # fmt: skip
    text("RF", x - 0.9, 13.2)
    # RGBI
    hole(-120.4, -84.3, 8.8, 27.6, 0.3)
    dark(-120.4, -84.3, 8.8, 27.6, 14)
    p += put(de9_female(m), (RGBI[0], b - 7.2, RGBI[1]))
    text("RGBI", -104, 30.7)
    return base, p


def side(m, arts, low):
    """Right flank: an upright panel sunk into the chamfered side, two control ports, reset, switch, power."""
    x, p = cc.PANEL, []
    y0, y1, z0, z1 = -2.9, 139.4, 4.2, 27.2
    geo.cut(low, [geo.loft("t", [geo.yz([(y0, z0 - 2), (y1 - 0.8, z0 - 2), (y1 - 5.2, z1), (y0, z1)], x), geo.yz([(y0, z0 - 2), (y1 + 18.8, z0 - 2), (y1 + 14.4, z1), (y0, z1)], x + 14)], None)], m["case"])
    base = [geo.box("panel", (2.2, y1 - y0 + 2.5, z1 - z0 + 3.4), (x - 1.12, (y0 + y1) / 2 + 1.25, z0 - 0.3), m["case"], 0)]
    panel = base[0]
    # solid ramp that closes the rear end of the recess
    ramp = [Vector((q, y1 - 0.75 + (q - x) * 1.4 - (z - z0) * 0.176, z)) for q, z in ((x - 2.2, z0 - 0.4), (x + 0.2, z0 - 0.4), (x + 7.0, 19.7), (x + 7.4, z1 + 0.6), (x - 2.2, z1 + 0.6))]
    base.append(geo.loft("ramp", [ramp, [v + Vector((0, 3.0, 0)) for v in ramp]], m["case"]))

    def hole(a, b, c, d, r=0.4):
        for ob in (panel, low):
            geo.cut(ob, [geo.prism("h", geo.rrect(b - a, d - c, r, 2, (a + b) / 2, (c + d) / 2), "x", x - 9, x + 12, None)], m["case"])

    def text(s, y, z):
        p.append(wide(m, arts, "e" + s, span(s), (x + 0.06, y, z), (0, 1, 0)))

    for i, y in enumerate((PORT1, PORT1 + 32.2)):
        for ob in (panel, low):
            t = geo.loft("h", [[Vector((q, y - a, DEZ + c)) for a, c in dee(20.7, 13.1, 2.4)] for q in (x - 9, x + 12)], None)
            geo.cut(ob, [t], m["case"])
        p += turn(de9_male(m), y, DEZ, x - 0.6)
        text(f"CONTROL PORT {i + 1}", y - 0.7, 5.3)
    hole(82.4, 93.4, 7.6, 18.2, 0.3)
    p.append(geo.box("fill_well", (1, 13, 13), (x - 8, 87.9, 6.5), m["void"], 0))
    p.append(geo.box("fill_reset", (8.4, 4.4, 5.0), (x - 4.6, 88.4, 10.3), m["reset"], 0.6, 2))
    text("RESET", 87.8, 5.6)
    hole(96.1, 110.5, 7.6, 22.6, 0.3)
    p.append(geo.box("fill_well", (1, 17, 18), (x - 8, 103.3, 6.2), m["void"], 0))
    rock = [(x - 7, 8.0), (x - 0.4, 8.0), (x - 0.9, 12), (x - 2.6, 16.2), (x + 0.9, 21.2), (x + 0.4, 22.2), (x - 7, 22.2)]
    p.append(geo.loft("fill_rocker", [[Vector((a, y, z)) for a, z in rock] for y in (96.8, 109.8)], m["black"]))
    text("I", 94.8, 19.0)
    text("O", 94.8, 9.1)
    text("ON", 112.2, 19.6)
    text("OFF", 113.0, 6.8)
    # power: a square five-way socket, its top front corner cut off
    q = [(113.9, 9.5), (134.4, 9.5), (134.4, 26.4), (117.2, 26.4), (113.9, 23.2)]
    for ob in (panel, low):
        geo.cut(ob, [geo.prism("h", q, "x", x - 9, x + 14, None)], m["case"])
    p.append(geo.box("fill_well", (1, 24, 20), (x - 8, 124.1, 8), m["void"], 0))
    p.append(geo.box("fill_plate", (0.6, 19.6, 16.6), (x - 6.4, 124.2, 9.7), m["steel"], 0))
    ins = [(115.4, 13.2), (116.6, 12.0), (128.6, 12.0), (129.8, 13.2), (129.8, 26.2), (118.4, 26.2), (115.4, 23.0)]
    p.append(geo.prism("fill_power", ins, "x", x - 8, x - 1.2, m["socket"], 0.4, 1))
    # five blades: one upright in the middle and four round it, and the key slot at the top
    for dy, dz, a, ln, th in ((0.2, 0.5, 90, 4.0, 1.1), (-3.4, 3.3, 45, 3.6, 1.2), (3.6, 3.3, -45, 3.6, 1.2), (-2.9, -2.9, 52, 3.8, 1.2), (2.9, -2.9, -52, 3.8, 1.2), (0.4, 6.0, 0, 3.6, 2.0)):
        o = geo.box("fill_pin", (0.12, ln, th), (0, 0, -th / 2), m["void"], 0)
        p.append(geo.move(o, (x - 1.2, 122.6 + dy, 19.1 + dz), (a, 0, 0)))
    text("POWER", 124.0, 6.7)
    return base, p


# --- plugs -------------------------------------------------------------------


def de9_hood(m, mat, long=30.0, wide=31.0, tall=15.4, female=False):
    """Moulded DE-9 plug pushed home on a socket whose mating edge is at y = 0; returns (parts, rear end)."""
    p = [geo.loft("skirt", [geo.xz(dee(18.2, 9.9), y) for y in (-4.0, 2.4)], m["steel"], False, False)]
    arc = geo.edge_arc(1.4, 2)
    loops = [geo.xz(geo.rrect(wide - 2 * i, tall - 2 * i, 2.0, 3), 1.6 + a) for i, a in arc]
    loops += [geo.xz(geo.rrect(wide - 2 * i, tall - 2 * i, 2.0, 3), 1.6 + long * 0.55 - 0) for i in (0,)]
    loops += [geo.xz(geo.rrect(wide * 0.62, tall * 0.94, 2.4, 3), 1.6 + long * 0.9), geo.xz(geo.rrect(wide * 0.5, tall * 0.7, 2.4, 3), 1.6 + long)]
    p.append(geo.loft("hood", loops, mat))
    return p, 1.6 + long


def relief(mat, y, long, r0, r1, n=6):
    """Strain relief of separate rings on the lead."""
    p = [geo.cylinder("relief", r1 * 0.8, y - 1, y + long, "y", mat, (0, 0), 10)]
    for i in range(n):
        r = r0 + (r1 - r0) * i / (n - 1)
        a = y + i * long / n
        p.append(geo.cylinder("ring", r, a, a + long / n * 0.64, "y", mat, (0, 0), 10))
    return p


def lead(m, name, pts, r, mat, n=8, per=6):
    return geo.tube(name, pts, r, mat, n, per)
