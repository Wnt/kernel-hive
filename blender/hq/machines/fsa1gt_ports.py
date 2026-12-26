"""Panasonic FS-A1GT: sockets, slots, side controls and leads. Frame of the machine as in fsa1gt_case.py; a socket is
drawn looking to the rear (+y). What is proved by a photo and what is an ESTIMATE: fsa1gt.sources.md.
"""

import math

import commodore
import geo
import ports
from machines import fsa1gt_case as case
from machines import fsa1gt_live as live
from machines import tv_fidelity14 as tv
from machines.fsa1gt_case import DISK, HALF, JOY, SLOT, WINDOW
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

FACE = 209.8  # depth of the socket panel's face; the sockets stand behind round holes in it
SEAT = 203.6  # depth of the sockets' own faces
ROW = 17.0
SVIDEO, RGB, MIDI_OUT, MIDI_IN, JACK, PRINTER = 166.0, 144.0, 120.0, 101.0, 83.5, 52.0


def metals(m):
    """Names the shared connector code asks for."""
    return m | {"steel": m["nickel"], "dark": m["soft"], "black": m["soft"], "print": m["plate"], "cable": m["lead"]}


def lathe(name, turns, mat, x=0.0, z=0.0, n=14, cap0=True, cap1=True, y=0.0):
    """Turned part along y: turns are (radius, depth)."""
    rings = [geo.xz([(x + r * math.cos(math.tau * (i + 0.5) / n), z + r * math.sin(math.tau * (i + 0.5) / n)) for i in range(n)], y + d) for r, d in turns]
    ob = geo.loft(name, rings, mat, cap0, cap1)
    geo.shade(ob, math.radians(38))
    return ob


def din5(m, x, z, y):
    """180 degree five-pin socket (MIDI): a black insert without a metal ring."""
    commodore.DIN.setdefault(5, [(a, a) for a in (0, -45, -90, -135, 180)])
    return commodore.din(m, (x, y, z), "y", 5, 7.9, 18)


def printer(m, x, z):
    """14-pin ribbon connector: bright shell, seven gold contacts a row, two screws, long wire bails hanging open."""
    y = FACE - 5.2
    p = [geo.box("pflange", (39.4, 1.0, 11.4), (x, y, z - 5.7), m["steel"], 0), ports.dshell(m, 23.3, 8.8, x, z, y, 6.6, 0.6, 0.6)]
    p.append(ports.plate("pback", ports.dshape(23.4, 8.9), x, z, y + 1.2, m["void"]))
    p.append(geo.box("ptongue", (18.4, 4.4, 2.6), (x, y + 3.4, z - 1.3), m["dark"], 0.4, 1))
    for i in range(7):
        for s in (-1, 1):
            p.append(geo.box("pin", (1.1, 4.0, 0.25), (x + (i - 3) * 2.16, y + 3.4, z + s * 1.42 - 0.125), m["gold"], 0))
    for s in (-1, 1):
        a = x + s * 16.8
        p.append(lathe("pscrew", [(2.3, 0), (2.3, 1.2), (1.7, 1.8)], m["steel"], a, z + 1.6, 10, False, True, y + 0.4))
        p.append(geo.box("pslot", (3.0, 0.1, 0.6), (a, y + 2.26, z + 1.3), m["void"], 0))
        k = [(-2.2, 0.6, 1.0), (-2.4, 7.5, -3.6), (-2.9, 13.0, -10.0), (-1.1, 14.5, -13.0), (1.1, 14.5, -13.0), (2.9, 13.0, -10.0), (2.4, 7.5, -3.6), (2.2, 0.6, 1.0)]
        p.append(geo.tube("bail", [(a + u, y + v, z + w) for u, v, w in k], 0.5, m["steel"], 5, 2))
    return p


def rear(m, arts):
    m = metals(m)
    # panel of the lower half: it fills the surround of the upper one and runs down to the underside
    a, b, top = WINDOW
    e, f = a - 3.6, b + 3.6
    face = geo.prism("sockets", [(e, 2.2), (f, 2.2), (f, 12.7), (b - 0.4, 12.7), (b - 0.4, top - 0.4), (a + 0.4, top - 0.4), (a + 0.4, 12.7), (e, 12.7)], "y", SEAT - 2.4, FACE, m["base"])
    holes = [(SVIDEO, ROW, 6.75), (RGB, ROW, 9), (MIDI_OUT, ROW, 9), (MIDI_IN, ROW, 9), (JACK, 15.0, 6)]
    geo.cut(face, [geo.cylinder("t", r, 190, 215, "y", None, (x, z), 24) for x, z, r in holes] + [geo.box("t", (40, 25, 13), (PRINTER, 202, 10), None, 0)], m["base"])
    p = [face, geo.box("backing", (b - a - 4, 0.6, 24), ((a + b) / 2, SEAT - 3.0, 5.0), m["void"], 0)]
    p += printer(m, PRINTER, ROW)
    p += din5(m, MIDI_OUT, ROW + 1.4, SEAT + 1.4) + din5(m, MIDI_IN, ROW + 1.4, SEAT + 1.4)
    p.append(geo.box("board", (62, 5.6, 1.6), (103, SEAT - 0.2, 8.6), m["board"], 0))  # the circuit board shows under the MIDI pair
    p.append(geo.box("jackbody", (8.0, 4.0, 5.6), (JACK, SEAT - 0.6, 12.2), m["socket"], 0.4, 1))
    p.append(lathe("jackring", [(3.4, 0), (3.4, 1.0), (2.0, 1.0), (2.0, -1.0)], m["steel"], JACK, 15.0, 12, False, True, SEAT + 1.4))
    p += commodore.din(m, (RGB, SEAT + 1.0, ROW), "y", 8, 7.4, 18)
    p.append(lathe("ring", [(8.5, -2), (8.5, 1.6), (7.5, 1.6), (7.5, -2)], m["steel"], RGB, ROW, 18, False, False, SEAT))
    p += ports.minidin(m, arts, SVIDEO, ROW, SEAT + 1.0, "svideo")
    for n, x, z in (("ports1", 110.5, 28.9), ("ports2", 106.0, 5.0)):
        p.append(mark(m, arts, n, arts["h"][n], (x, FACE + 0.06, z), (-1, 0, 0), (0, 0, 1)))
    # rear cartridge slot: thin collar as wide as the lid flap above it, the bare connector deep inside
    a, b, top = SLOT
    x, z = (a + b) / 2, (2.2 + top) / 2
    ring = lambda i, yy: geo.xz(geo.rrect(b - a - 2 * i, top - 2.2 - 2 * i, max(1.6 - i * 0.4, 0.4), 2, x, z), yy)  # noqa: E731
    p.append(geo.loft("collar", [ring(0, 199), ring(0, 211.4), ring(0.6, 212.0), ring(2.0, 212.0), ring(2.5, 211.5), ring(2.5, 186)], m["base"], False, False))
    p.append(geo.box("slotback", (b - a - 4, 0.6, top - 6), (x, 186.2, 5.2), m["void"], 0))
    p.append(geo.box("connector", (74, 9, 8.4), (x, 188, 9.6), m["soft"], 0.8, 1))
    # cord grip in the notch of the wall, then a ribbed sleeve
    x, z = case.CORD
    p.append(lathe("grommet", [(6.2, 201), (6.2, 208.6), (5.6, 209.4)], m["cord"], x, z, 18, False))
    turns = [(4.7, 209)]
    for i in range(6):
        r = 4.7 - i * 0.24
        turns += [(r, 211.6 + i * 3.6), (r - 0.9, 211.8 + i * 3.6), (r - 0.9, 212.8 + i * 3.6), (r - 0.24, 213.0 + i * 3.6)]
    p.append(lathe("sleeve", [*turns, (3.0, 234)], m["cord"], x, z, 12, False))
    return p


def sides(m, arts):
    m = metals(m)
    p = []
    for i, (y, ref, z0) in enumerate(((JOY[0], HALF, 4.8), (JOY[1], 205.4, 3.0))):  # nine-pin sockets for joysticks
        z = 16.4
        q = [geo.box("jrecess", (31.0, 4.0, 23.0 - z0), (0, -7.7, z0 - z), m["base"], 0), *ports.dsub(m, arts, 9, 0, 0, -5.8, male=True, posts=False)]
        q.append(mark(m, arts, f"port{i + 1}", 2.4, (0, -5.64, 7.0 - z), (-1, 0, 0), (0, 0, 1)))
        for o in q:
            geo.move(o, (ref, y, z), (0, 0, -90))
        p += q
    # disk drive: grey shutter behind the slit
    a, b, z = DISK
    p.append(geo.box("drivebox", (0.6, b - a + 3, 35.5), (201.0, (a + b) / 2, 3.0), m["base"], 0))  # front of the drive's metal box
    p.append(geo.box("driveback", (0.6, b - a + 3, 11), (201.0, (a + b) / 2, z - 5.5), m["void"], 0))
    geo.cut(p[-1], [geo.box("t", (4, b - a + 0.6, 7.8), (201.0, (a + b) / 2, z - 3.6), None, 0)], m["void"])
    p += live.slit(m)
    p.append(geo.box("shutter", (0.8, b - a - 1, 6.0), (202.3, (a + b) / 2, z - 2.4), m["flap"], 0.3, 1))
    return p


# --- plugs and leads -------------------------------------------------------------------------------


def phono(m, col):
    """Moulded phono plug of the AV lead: round pin, metal cup, barrel with fine rings at its rear, latticed relief."""
    turns = [(4.9, 2.2), (5.6, 2.9), (5.6, 13.5)]
    for i in range(5):
        y = 14.0 + i * 1.5
        turns += [(5.2, y), (5.2, y + 0.5), (5.6, y + 0.7), (5.6, y + 1.2)]
    p = [lathe("pin", [(1.6, 3), (1.6, -8.4), (0.9, -9.0)], m["nickel"], n=8, cap0=False), lathe("cup", [(4.4, 4), (4.4, 0), (1.5, 0)], m["nickel"], n=12, cap0=False, cap1=False),
         lathe("barrel", [*turns, (5.3, 22), (4.2, 24.4), (2.3, 25), (2.1, 39)], m[col], n=12)]
    for i in range(5):  # rings of the relief, joined by narrow webs on alternating sides
        y, r = 26.4 + i * 2.7, 3.7 - i * 0.2
        p.append(lathe("lattice", [(2.1, y - 0.1), (r, y), (r, y + 1.4), (2.1, y + 1.5)], m[col], n=10, cap0=False, cap1=False))
        w, h = (1.8, 2 * r) if i % 2 else (2 * r, 1.8)
        p.append(geo.box("web", (w, 2.0, h), (0, y - 0.8, -h / 2), m[col], 0))
    return p


def av_plug(m, x, y, z):
    """Eight-pin plug pushed home: stepped collar, grained barrel with fine rings at its rear, squarish ribbed relief."""
    turns = [(7.6, 3.0), (7.6, 5.6), (8.7, 6.2), (8.7, 20.5)]
    for i in range(4):
        q = 21.0 + i * 1.5
        turns += [(8.2, q), (8.2, q + 0.5), (8.7, q + 0.7), (8.7, q + 1.2)]
    p = [lathe("sleeve", [(6.9, -1), (6.9, 3.4)], m["steel"], x, z, 16, False, False, y), lathe("plug", [*turns, (7.6, 27.8), (5.0, 28.6)], m["lead"], x, z, 16, True, True, y)]
    box = lambda w, h, d: geo.xz(geo.rrect(w, h, 1.0, 1, x, z), y + d)  # noqa: E731
    loops = []
    for i in range(10):
        w, h, d = 10.6 - i * 0.34, 7.6 - i * 0.2, 28.4 + i * 1.8
        loops += [box(w - 1.2, h - 1.2, d), box(w, h, d + 0.1), box(w, h, d + 1.1), box(w - 1.2, h - 1.2, d + 1.2)]
    return [*p, geo.loft("ribs", loops, m["lead"])]


PHONO_END = 39.0


def turn(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


def pair(pts, r=1.7):
    """Middle lines of the two cores of a flat cord lying on its side."""
    p = [Vector(q) for q in pts]
    out = []
    for s in (-1, 1):
        line = []
        for i, q in enumerate(p):
            d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
            line.append(q + Vector((-d.y, d.x, 0)).normalized() * s * r * 0.86)
        out.append(line)
    return out


def cables(m, pc, at_tv):
    m = metals(m)
    q = []
    # AV lead in the eight-pin socket: flat twin cord all the way, its two halves part before the phono plugs
    x, y, z = pc[0] + RGB, pc[1] + SEAT + 1.0, pc[2] + ROW
    q += av_plug(m, x, y, z)
    split = (250.0, 62.0, 1.9)
    right, left = pair([(x, y + 44, z), (x + 3, y + 54, z - 5), (x + 24, y + 62, 3.2), (x + 58, y + 58, 1.9), (x + 92, y + 58, 1.9), split], 1.75)
    for col, (px, py, rz), line in (("yellow", (236, 196, 14), left), ("white", (272, 182, -20), right)):
        a = math.radians(rz)
        q += turn(phono(m, col), (px, py, 5.7), rz + 180)
        ex, ey = px + PHONO_END * math.sin(a), py - PHONO_END * math.cos(a)
        t = 5 if col == "white" else -3
        end = [(split[0] + t, split[1] + 30, 1.8), (ex + 14 * math.sin(a), ey - 14 * math.cos(a), 2.4), (ex, ey, 5.5), (ex - 4 * math.sin(a), ey + 4 * math.cos(a), 5.7)]
        q.append(geo.tube("avlead", [*line, *end], 1.75, m["lead"], 6, 5))
    # power: captive two-core cord, over the rear edge of the desk
    x, y, z = pc[0] + case.CORD[0], pc[1] + 232, pc[2] + case.CORD[1]
    q += [geo.tube("cord", line, 1.7, m["cord"], 6, 4) for line in pair([(x, y, z), (x - 3, y + 12, z - 4), (x - 22, y + 30, 2.4), (x - 62, y + 40, 1.9), (-222, 60, 1.9), (-232, 130, 1.9), (-226, 250, 1.9), (-214, 372, 1.9)])]
    q += turn(tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, 372 - at_tv[1], 3.4)]), at_tv)
    return q
