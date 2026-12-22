"""Panasonic FS-A1GT: sockets, slots, side controls and leads. Frame of the machine as in fsa1gt_case.py; a socket is
drawn looking to the rear (+y). What is proved by a photo and what is an ESTIMATE: fsa1gt.sources.md.
"""

import math

import commodore
import geo
import ports
from machines import fsa1gt_case as case
from machines import tv_fidelity14 as tv
from machines.fsa1gt_case import DISK, HUMP, JOY, SLOT, SWITCH, WINDOW

try:
    from mathutils import Vector
except ImportError:
    Vector = None

PANEL = 203.6  # depth of the socket panel's face
ROW = 30.0
RGB, SVIDEO, VIDEO, AUDIO, MIDI_IN, MIDI_OUT, PRINTER = 146.0, 163.5, 176.5, 189.0, 126.5, 107.5, 76.0


def metals(m):
    """Names the shared connector code asks for."""
    return m | {"steel": m["nickel"], "dark": m["soft"], "black": m["soft"], "print": m["plate"], "cable": m["lead"]}


def din5(m, x, z, y):
    """180 degree five-pin socket (MIDI)."""
    commodore.DIN.setdefault(5, [(a, a) for a in (0, -45, -90, -135, 180)])
    return commodore.din(m, (x, y, z), "y", 5, 8.8, 20)


def printer(m, x, z, y):
    """14-pin ribbon connector with its wire clips; size from the connector family."""
    w, h = 24.0, 10.6
    p = [geo.box("pflange", (44, 1.2, 15.0), (x, y + 0.2, z - 7.5), m["steel"], 0.3, 1), ports.dshell(m, w, h, x, z, y + 0.6, 6.0, 0.6, 0.8)]
    p.append(ports.plate("pback", ports.dshape(w + 0.1, h + 0.1), x, z, y + 0.9, m["void"]))
    p.append(geo.box("ptongue", (18.2, 5.0, 3.6), (x, y + 3.2, z - 1.8), m["dark"], 0.4, 1))
    for i in range(7):
        for s in (-1, 1):
            p.append(geo.box("pin", (0.9, 4.6, 0.25), (x + (i - 3) * 2.16, y + 3.2, z + s * 1.9 - 0.125), m["gold"], 0))
    for s in (-1, 1):
        a = x + s * 17.4
        p.append(geo.tube("clip", [(a, y + 1.6, z - 4.6), (a, y + 7.0, z - 4.0), (a - s * 1.4, y + 8.6, z), (a, y + 7.0, z + 4.0), (a, y + 1.6, z + 4.6)], 0.55, m["steel"], 6, 4))
        p.append(geo.box("clipfoot", (3.4, 2.2, 11.4), (a, y + 1.3, z - 5.7), m["steel"], 0.4, 1))
    return p


def rear(m, arts):
    m = metals(m)
    a, b, c, d = WINDOW
    x, z = (a + b) / 2, (c + d) / 2
    p = [geo.box("sockets", (b - a + 4, 1.6, d - c + 4), (x, PANEL - 0.8, c - 2), m["base"], 0)]
    # the wall below the openings belongs to the lower half, so that the upper one lifts clear
    for x0, x1, z1 in ((a + 0.15, b - 0.15, c), (SLOT[0] - 0.8, SLOT[1] + 0.8, SLOT[2] - 0.2), (case.CORD[0] - 4.2, case.CORD[0] + 4.2, case.CORD[1])):
        p.append(geo.box("sill", (x1 - x0, 3.4, z1 - 8.2), ((x0 + x1) / 2, 205.25, 8.2), m["case"], 0.3, 1))
    p += printer(m, PRINTER, ROW, PANEL)
    p += din5(m, MIDI_OUT, ROW, PANEL + 1.2) + din5(m, MIDI_IN, ROW, PANEL + 1.2)
    p += commodore.din(m, (RGB, PANEL + 1.2, ROW), "y", 8, 8.8, 20)
    p += ports.minidin(m, arts, SVIDEO, ROW, PANEL + 1.0, "svideo")
    p += commodore.rca(m, VIDEO, ROW, PANEL + 0.4, 1, "yellow", 5.4) + commodore.rca(m, AUDIO, ROW, PANEL + 0.4, 1, "cream", 5.4)
    # rear cartridge slot: a collar that stands out of the wall, two spring flaps inside
    a, b, c, d = SLOT
    x, z, y = (a + b) / 2 + 0.0, (c + d) / 2, 207.0
    ring = lambda w, h, r, yy, q=0.0: geo.xz(geo.rrect(w, h, r, 3, x, z + q), yy)  # noqa: E731
    w, h = b - a, d - c
    p.append(geo.loft("collar", [ring(153, 33, 2.0, y - 0.4), ring(153, 33, 2.0, y + 8.6), ring(151.6, 31.6, 1.6, y + 9.4), ring(w + 3, h + 3, 1.6, y + 9.4), ring(w, h, 1.0, y + 7.6), ring(w, h, 1.0, y - 13)], m["base"], False, False))
    for s in (-1, 1):
        p.append(geo.box("flap", (w - 0.6, 1.2, h / 2 - 0.25), (x, y - 1.5, z + (0.12 if s > 0 else -h / 2 + 0.12)), m["soft"], 0.3, 1))
    p.append(geo.box("fill_slot", (w + 2, 0.6, h + 2), (x, y - 13.2, c - 1), m["void"], 0))
    # cord grip
    x, z = case.CORD
    p.append(geo.cylinder("grommet", 6.4, 204, 209.2, "y", m["soft"], (x, z), 18, 0.8))
    p += [geo.cylinder("relief", 4.4 - i * 0.22, 209 + i * 3.6, 211.4 + i * 3.6, "y", m["soft"], (x, z), 12, 0.3) for i in range(5)]
    p.append(geo.cylinder("relief", 3.0, 208, 227, "y", m["soft"], (x, z), 10))
    return p


def sides(m, arts):
    m = metals(m)
    p = []
    for y in JOY:  # two sockets for joysticks, nine pins, in the right edge of the deck
        q = [geo.box("jrecess", (36, 1.4, 14.6), (0, -6.4, -7.3), m["base"], 0), *ports.dsub(m, arts, 9, 0, 0, -5.8, male=True, posts=False)]
        for o in q:
            geo.move(o, (case.HALF, y, 16.4), (0, 0, -90))
        p += q
    y, z = SWITCH
    p.append(geo.box("swback", (0.8, 19, 11.4), (-HUMP + 5.6, y, z - 5.7), m["void"], 0))
    knob = geo.box("switch", (8.4, 8.6, 9.6), (-HUMP + 1.2, y - 3.9, z - 4.8), m["ivory"], 0.7, 2)
    p.append(knob)
    p += [geo.box("grip", (0.5, 0.7, 7.6), (-HUMP - 3.05, y - 6.4 + i * 1.7, z - 3.8), m["ivory"], 0.2, 1) for i in range(4)]
    # disk drive: shutter behind the slit, lamp, button is part of the plate
    a, b, z = DISK
    p.append(geo.box("shutter", (0.8, b - a + 2, 6.0), (HUMP - 5.6, (a + b) / 2, z - 3.0), m["soft"], 0))
    p.append(geo.box("shutterlip", (1.0, b - a - 3, 0.9), (HUMP - 5.2, (a + b) / 2, z + 0.9), m["rib"], 0.2, 1))
    return p


# --- plugs and leads -------------------------------------------------------------------------------


def circle(r, y, n=16):
    return geo.xz([(r * math.cos(math.tau * i / n), r * math.sin(math.tau * i / n)) for i in range(n)], y)


def phono(m, col):
    """Long moulded phono plug of the AV lead: round pin, metal cup, cylindrical grip, latticed relief."""
    p = [geo.cylinder("pin", 1.6, -9.0, 3, "y", m["nickel"], (0, 0), 10, 0.6),
         geo.loft("cup", [circle(4.1, -0.4), circle(4.4, 0), circle(4.4, 4)], m["nickel"], False, False), geo.loft("cupface", [circle(4.1, -0.3), circle(1.8, -0.1)], m["soft"], False, False)]
    p.append(geo.loft("grip", [circle(5.0, 2.6), circle(5.6, 3.2), circle(5.6, 20), circle(5.2, 21.4), circle(4.2, 24), circle(3.9, 24.6), circle(3.0, 25), circle(2.3, 39)], m[col]))
    for i in range(5):
        p.append(geo.cylinder("ring", 3.9 - i * 0.26, 26.4 + i * 2.6, 27.8 + i * 2.6, "y", m[col], (0, 0), 12, 0.3))
    return p


PHONO_END = 39.0


def turn(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts


def twin(m, pts, mat, r=1.7):
    """Flat two-core cord lying on its side."""
    p = [Vector(q) for q in pts]
    out = []
    for s in (-1, 1):
        line = []
        for i, q in enumerate(p):
            d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]
            line.append(q + Vector((-d.y, d.x, 0)).normalized() * s * r * 0.86)
        out.append(geo.tube("cord", line, r, m[mat], 6, 5))
    return out


def cables(m, pc, at_tv):
    m = metals(m)
    q = []
    # AV lead: round plug in the RGB/AV socket, yellow and white phono plugs lie free beside the set
    x, y, z = pc[0] + RGB, pc[1] + PANEL + 1.2, pc[2] + ROW
    q += commodore.din_plug(m, x, y, z)
    fork = (252.0, 60.0, 2.4)
    q.append(geo.tube("avlead", [(x, y + 33, z), (x + 3, y + 44, z - 7), (x + 26, y + 52, 6), (x + 60, y + 46, 2.8), (x + 92, y + 40, 2.6), fork], 2.4, m["lead"], 8, 6))
    q.append(geo.box("fork", (7, 13, 4.4), (fork[0] + 0.6, fork[1] + 1, 0.2), m["lead"], 1.6, 2))
    for col, (px, py, rz) in (("yellow", (236, 196, 14)), ("cream", (272, 182, -20))):
        a = math.radians(rz)
        q += turn(phono(m, col), (px, py, 5.7), rz + 180)
        ex, ey = px + PHONO_END * math.sin(a), py - PHONO_END * math.cos(a)
        q.append(geo.tube("tail", [(fork[0] + (3 if col == "cream" else -2), fork[1] + 6, 2.2), (fork[0] + (13 if col == "cream" else -7), fork[1] + 32, 1.8), (ex + 14 * math.sin(a), ey - 14 * math.cos(a), 2.6), (ex, ey, 5.5), (ex - 4 * math.sin(a), ey + 4 * math.cos(a), 5.7)], 1.6, m["lead"], 7, 6))
    # power: captive two-core cord, over the rear edge of the desk
    x, y, z = pc[0] + case.CORD[0], pc[1] + 224, pc[2] + case.CORD[1]
    q += twin(m, [(x, y, z), (x - 3, y + 12, z - 5), (x - 26, y + 25, 3.2), (x - 72, y + 30, 1.9), (-222, 40, 1.9), (-232, 120, 1.9), (-226, 250, 1.9), (-214, 372, 1.9)], "lead")
    q += turn(tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, 372 - at_tv[1], 3.4)]), at_tv)
    return q
