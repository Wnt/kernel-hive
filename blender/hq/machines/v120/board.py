"""System board of the Sun Fire V120 with what is plugged into it, and the PGX64 card. Places come from inlayout.py; heights without
a source are estimates (sources.md, "Inside").
"""

import math

from machines.gateway import boards as gateway_boards
from machines.v120 import inlayout as lay
from machines.dc5800.units import bx, pic
from machines.v120.inart import CARD_CANS, CARD_PARTS, small_card
from machines.v120.layout import RI, USB, VGA
from machines.v120.rear import SCSI

ZB = lay.ZB
FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))


def Kit(arts, at=(0, 0, 0), rows=FLAT):
    return gateway_boards.Kit({"gwin": arts["inside"]}, (at, rows))


def top(k, name, x, y, z, w, h, turn=False):
    """Print seen from above; `turn` for one that is read from the machine's left."""
    r, u = ((0, 1, 0), (-1, 0, 0)) if turn else ((1, 0, 0), (0, 1, 0))
    pic(k, name, (x, y, z), r, u, h if turn else w, w if turn else h)


def smd(k, x, y, r=3.1, h=5.4):
    """Aluminium capacitor on its black foot."""
    k.at(x, y, 0).box(r * 2.05, r * 2.05, 0.9, "plastic", z=0.1)
    k.tube([(r, 0.9), (r, h - 0.5), (r - 0.5, h)], "tin", "z", 10)


def chips(k):
    for name, px, py in lay.BGA:
        x, y = lay.spot(px, py)
        name = name.removesuffix("b") if name == "sme2300b" else name
        k.at(x, y, 0).box(35, 35, 2.4, "chip", z=0.5, top=name, taper=0.4)
    for px, py, w, h, t, name, _ in lay.CHIPS:
        x, y, a, b = lay.field(px, py, w, h)
        k.at(x, y, 0).box(a, b, t, "chip", z=0.2, top=name or ("chipw" if a > b else "chip"), taper=0.3)
    for px, py, w, h, col in lay.CRYSTALS:
        x, y, a, b = lay.field(px, py, w, h)
        k.at(x, y, 0).box(a, b, 3.4, col, z=0.2, taper=0.5)
    for p in lay.CANS:
        smd(k, *lay.spot(*p))
    for px, py, col in lay.TALL:
        x, y = lay.spot(px, py)
        k.at(x, y, 0).tube([(4.6, 0.3), (5.0, 0.9), (5.0, 14.4), (4.4, 15.0, "tin")], col, "z", 14)
    x, y, w, h = lay.field(*lay.COIL)  # toroid on edge, yellow and black wire
    for i in range(12):
        t = math.tau * i / 12
        k.at(x, y + (h / 2 - 2.4) * math.cos(t), 8.2 + 6.0 * math.sin(t)).box(w, 3.1, 3.1, "wyellow" if i % 2 else "ink", z=-1.5, floor=True)


def small(k):
    for x, y, a, b, c in lay.scatter():
        if a * b > 2:
            k.at(x, y, 0).box(a, b, 0.9 if c == "tan" else 1.2, c)


def plugs(k):
    """Headers, power sockets, fan plugs."""
    for q in lay.BLOCKS:
        x, y, w, h = lay.field(*q)
        k.at(x, y, 0).box(w, h, 2.4, "plastic", z=0.2)
        n, m = max(1, round(w / 2.54)), max(1, round(h / 2.54))
        for i in range(n):
            for j in range(m):
                k.at(x + (i - (n - 1) / 2) * 2.54, y + (j - (m - 1) / 2) * 2.54, 2.4).box(0.64, 0.64, 5.6, "gilt")
    for q, col, z in ((lay.POWER, "white", 11.0), (lay.POWER2, "white", 7.0)):
        x, y, w, h = lay.field(*q)
        k.at(x, y, 0).box(w, h, z, col, z=0.2)
        n = 10
        for i in range(n):
            for j in range(2 if z > 8 else 1):
                k.at(x + (i - (n - 1) / 2) * w / (n + 0.3), y + ((j - 0.5) * h * 0.46 if z > 8 else 0), z + 0.2).box(w / n * 0.62, w / n * 0.62, 0.06, "ink")
    for p in lay.FAN_PLUGS:
        x, y, w, h = lay.field(*p)
        k.at(x, y, 0).box(w, h, 6.0, "white", z=0.2)
    k.at(*lay.FAN3_PLUG, 0).box(9.6, 5.8, 2.0, "white", z=0.1)
    for q in (lay.CARD_PLUG, lay.CD_PLUG):
        x, y, w, h = lay.field(*q)
        for s in (-1, 1):
            k.at(x, y + s * (h / 2 - 0.6), 0).box(w, 1.2, 7.0, "plastic", z=0.2)
            k.at(x + s * (w / 2 - 0.8), y, 0).box(1.6, h - 2.4, 7.0, "plastic", z=0.2)
        k.at(x, y, 0).box(w - 3.2, h - 2.4, 1.4, "plastic", z=0.2)


def slots(k):
    """Leaning memory sockets with cream levers, the socket that holds the graphics card flat, processor socket, disk sockets."""
    y0, y1 = lay.DIMM_Y
    ym = (y0 + y1) / 2
    for x in lay.DIMM_X:
        k.at(x + 1.2, ym, 0).box(9.6, y1 - y0 + 5, 4.0, "slot", z=0.2)
        k.at(x, ym, 7.2, ry=-(90 - lay.LEAN)).box(7.0, y1 - y0 + 5, 7.0, "slot", z=-3.4, floor=True)
        for y, s in ((y0 - 5, -1), (y1 + 5, 1)):
            k.at(x, y, 7.4, ry=-(90 - lay.LEAN)).box(5.6, 5.4, 11.0, "slot", z=-4.0, floor=True)
            k.at(x, y + s * 3.4, 8.0, ry=-(90 - lay.LEAN), rx=-s * 16).box(4.6, 3.0, 13.0, "cream", z=-3.0, floor=True)
    a, b, c, d = lay.PCI
    z = lay.PCB + 0.8 - ZB
    bx(k, a, b, c, d, z - 5.0, z + 5.0, "slot")
    pic(k, "pcimouth", (b + 0.06, (c + d) / 2, z), (0, 1, 0), (0, 0, 1), d - c, 10.0)
    for y in (c + 2.5, d - 2.5):
        bx(k, a + 3, b - 0.5, y - 2.4, y + 2.4, 0.2, z - 5.0, "slot")
    bx(k, a + 2.0, a + 5.0, c + 4, d - 4, 0.2, z - 5.0, "slot")
    for i in range(30):
        y = c + 6 + 2.8 * i
        k.at().wire([(a - 0.2, y, z + 3.0), (a - 3.4, y, z + 1.0), (a - 3.8, y, 0.2)], 0.4, "tin", 3)
    x, y = lay.CPU
    k.at(x, y, 0).box(51, 54, 3.4, "cream", z=0.2)
    bx(k, x - 28.6, x - 27.0, y - 26, y + 24, 1.6, 3.2, "tin")
    for a, b in lay.SCA:
        y0, y1 = lay.SCA_Y
        z0, z1 = (q - ZB for q in lay.SCA_Z)
        bx(k, a, b, y0, y1, z0, z1, "slot")
        pic(k, "sca", ((a + b) / 2, y0 - 0.06, (z0 + z1) / 2 + 0.4), (1, 0, 0), (0, 0, 1), b - a - 2, 8.6)
        for s in (a - 2.6, b + 2.6):
            bx(k, s - 2.5, s + 2.5, y0 + 2, y1, z0, z1 - 4.0, "slot")


def ports(k):
    """Cans and housings of the connectors behind the rear sheet."""
    x, z = SCSI
    bx(k, x - 26, x + 26, RI - 15, RI - 1.4, 0.2, z + 4.4 - ZB, "ink")
    bx(k, x - 34, x + 34, RI - 5.0, RI - 1.2, 0.2, z + 5.4 - ZB, "nickel")
    for i in range(34):
        q = x + (i - 16.5) * 1.42
        k.at().wire([(q, RI - 15, z + 2.0 - ZB), (q, RI - 18.0, z - 1.0 - ZB), (q, RI - 18.4, 0.1)], 0.34, "tin", 3)
    for x, _ in USB:
        bx(k, x - 6.6, x + 6.6, RI - 15.5, RI - 3.6, 0.2, 7.4, "nickel")


def board(m, arts):
    k = Kit(arts, (0, 0, ZB))
    gateway_boards.sheet(k, "board", lay.OUTLINE, lay.BOX, "pcbd")
    for x, y in lay.SCREWS:
        k.at(x, y, 0).screw(3.2, 0.05, 2.0)
    chips(k)
    small(k)
    plugs(k)
    slots(k)
    ports(k)
    return [k.make("bits_board", m["inside"])]


def crop(k, name, box, z):
    """Part of the picture of a whole module, laid over a raised thing on it."""
    a, b, c, d = box
    u0, v0, u1, v1 = k.rects[name][0]
    u, v = lambda x: u0 + (u1 - u0) * x / 133.35, lambda y: v0 + (v1 - v0) * y / 43.0
    k.at().quad([(a, b, z), (c, b, z), (c, d, z), (a, d, z)], (u(a), v(b), u(c), v(d)))


def memory(m, arts):
    """512 MB module, leaning over to the left in the first socket."""
    t = math.radians(lay.LEAN)
    c, s = math.cos(t), math.sin(t)
    y0, y1 = lay.DIMM_Y
    # a to the front, h up along the module, parts on its upper face
    k = Kit(arts, (lay.DIMM_X[0] + 1.2, (y0 + y1) / 2 + 66.67, 11.4), ((0, -c, s), (-1, 0, 0), (0, s, c)))
    pts = [(0, 0), (133.35, 0), (133.35, 43), (0, 43)]
    gateway_boards.sheet(k, "dimm", pts, (0, 0, 133.35, 43.0), "leaf")
    for i in range(9):
        k.at(10.5 + 13.9 * i, 43 - 12.7, 0)
        k.box(10.2, 18.6, 1.2, "chip", z=0.02)
        crop(k, "dimm", (5.4 + 13.9 * i, 21.0, 15.6 + 13.9 * i, 39.6), 1.24)
    for q in ((8, 25.0, 35, 36.6), (89, 23.8, 122, 37.4)):  # the two labels lie across the chips
        crop(k, "dimm", q, 1.32)
    return [k.make("bits_dimm", m["inside"])]


def nvram(m, arts):
    """Clock and settings chip with its battery, in a green carrier."""
    x0, x1, y0, y1 = lay.NVRAM
    k = Kit(arts, (0, 0, ZB))
    bx(k, x0, x1, y0 + 6, y1, 3.0, 10.4, "nvram")
    bx(k, x0 + 1, x1 - 1, y0 + 0.6, y0 + 6, 0.4, 3.4, "nvram")
    for i in range(16):
        bx(k, x0 + 2.6 + 2.4 * i, x0 + 3.4 + 2.4 * i, y0 + 1.6, y0 + 2.4, 3.4, 9.6, "tin")
    bx(k, x0 + 4, x1 - 4, y0 + 9, y1 - 3, 10.4, 17.0, "chip")
    top(k, "nvram", (x0 + x1) / 2, (y0 + y1) / 2 + 3, 17.06, x1 - x0 - 8.4, y1 - y0 - 12.6)
    return [k.make("bits_nvram", m["inside"])]


def processor(m, arts):
    x, y = lay.CPU
    k = Kit(arts, (0, 0, ZB))
    bx(k, x - 24.8, x + 24.8, y - 24.8, y + 24.8, 5.0, 7.2, "ceramic")
    pic(k, "cpu_b", (x, y, 4.96), (-1, 0, 0), (0, 1, 0), 49.5, 49.5)
    k.at(x, y, 0).box(47, 47, 0.9, "cpulid", z=7.2, top="cpu")
    for i in range(20):
        for j in range(20):
            if max(abs(i - 9.5), abs(j - 9.5)) > 8 and (i + j) % 2 == 0:
                bx(k, x + (i - 9.5) * 2.4 - 0.25, x + (i - 9.5) * 2.4 + 0.25, y + (j - 9.5) * 2.4 - 0.25, y + (j - 9.5) * 2.4 + 0.25, 3.8, 5.0, "gilt")
    return [k.make("bits_cpu", m["inside"])]


def heatsink(m, arts):
    """Copper fins under a grey hood that is open towards the fan and the rear, a spring clip over the middle."""
    x0, x1, y0, y1, z1 = lay.SINK
    z0 = ZB + 8.4
    k = Kit(arts)
    bx(k, x0, x1, y0, y1, z1 - 1.0, z1, "sink")
    for x, s in ((x0, 1), (x1, -1)):
        bx(k, min(x, x + s), max(x, x + s), y0, y1, z0 + 1, z1 - 1.0, "sink")
    bx(k, x0 + 1, x1 - 1, y0 + 1, y1 - 1, z0, z1 - 1.0, "copperd")
    for y, r in ((y0 + 0.94, (1, 0, 0)), (y1 - 0.94, (-1, 0, 0))):
        pic(k, "fins", ((x0 + x1) / 2, y, (z0 + z1) / 2), r, (0, 0, 1), x1 - x0 - 2, z1 - z0 - 2)
    bx(k, x0 + 3, x1 - 3, y0 + 18, y0 + 33, z1, z1 + 0.6, "strap")
    x = (x0 + x1) / 2
    for y, s in ((y0, -1), (y1, 1)):  # ends of the clip that hook on the socket
        bx(k, x - 5, x + 5, min(y, y + s * 1.0), max(y, y + s * 1.0), z0 - 2, z0 + 15, "nickel")
        if s > 0:
            bx(k, x - 5, x + 5, y + 1.0, y + 12, z0 + 14, z0 + 15, "nickel")
    return [k.make("bits_sink", m["inside"])]


def card(m, arts):
    """PGX64: parts up, contacts to the left, blue socket at the rear."""
    x0, x1, y0, y1 = lay.CARD
    tip, a, b = lay.GOLD
    z = lay.PCB + 1.6
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, b), (tip + 0.6, b), (tip, b - 0.6), (tip, a + 0.6), (tip + 0.6, a), (x0, a)]
    k = Kit(arts, (0, 0, z))
    gateway_boards.sheet(k, "pgx64", pts, (tip, y0, x1, y1), "leaf")
    for name, x, y, w, h, t in CARD_PARTS:
        k.at(x, y, 0).box(w, h, t, "chip", z=0.2, top=name, taper=0.3)
    for x, y in CARD_CANS:
        smd(k, x, y, 2.9, 5.4)
    for x, y, a_, b_, c in small_card():
        k.at(x, y, 0).box(a_, b_, 1.0, c)
    k.at(-105.0, 405.0, 0).box(11.4, 4.6, 3.4, "tin", z=0.2, taper=0.6)
    x, zv = VGA
    bx(k, x - 15.4, x + 15.4, RI - 12.5, RI - 2.2, 0.2, zv + 5.4 - z, "bluevga")
    for s in (-1, 1):
        bx(k, x + s * 13.6 - 3.0, x + s * 13.6 + 3.0, RI - 9, RI - 2.2, 0.0, 3.0, "tin")
    return [k.make("bits_card", m["inside"])]

