"""Boards, midplanes, power supplies, fan trays and drives inside the Onyx2 rack, stood up from onyx2_layout.py. y is the DEPTH from
the foremost point of the rack, as in the other files of this machine."""

import math

from machines import onyx2_layout as lay
from machines.onyx_boards import PLAIN, REAR, Kit
from machines.onyx2_rear import CX, CZ, Y

MID = Y - 2 - lay.DEPTH - 11  # rear face of the midplanes
GFX_Z, CPU_Z = 1361.0, 258.0  # their lower edges


def kit(arts, origin=(0, 0, 0), axes=PLAIN):
    return Kit({"xt": arts["xt"]}, origin, axes)


def rear_kit(arts, x, z):
    """a runs from the panel inwards, h upwards, the component side looks to the right as one stands behind the rack."""
    return kit(arts, (x, Y - 2, z), REAR)


def fins(k, a, h, w, d, up, n, z=0.0, base="aludark", col="finlight"):
    k.at(a, h, z).box(w, d, 4, base)
    t = w / n * 0.45
    for i in range(n):
        k.at(a - w / 2 + t / 2 + (w - t) * i / (n - 1), h, z + 4).box(t, d, up - 4, col)


def fill(k, b, pcb):
    for kind, a, h, w, d, up in b.parts:
        k.at(a, h)
        if kind == "dimm":  # empty socket with its release tab
            k.box(w, d, up, "slot", top="slottop")
            k.at(a, h + (d / 2 + 3) * (1 if d > 100 else -1)).box(w, 6, up + 4, "tab")
        elif kind == "chip":
            k.box(w, d, up, "chip")
        elif kind == "fins":
            fins(k, a, h, w, d, up, max(8, round(w / 5.5)))
        elif kind == "fins2":  # low black heat sink, its fins along the board
            k.box(w, d, 4, "sink")
            for i in range(4):
                k.at(a, h - d / 2 + d * (i + 0.5) / 4, 4).box(w, d / 9, up - 4, "sink")
        elif kind == "pga":
            k.box(w, d, up, "zinc", top="pga")
        elif kind == "sinkp":
            k.box(w, d, up, "sink", top="sinkp")
        elif kind == "bar":
            k.box(w, d, up, "alu", floor=True)
        elif kind in ("cap", "can"):
            k.tube([(w / 2, 0), (w / 2, up - 1), (w * 0.42, up)], "red" if kind == "cap" else "copper", "z", 8)
    for h, ln in b.plugs:
        k.block(b.w - 6, b.w + 9, h - ln / 2, h + ln / 2, -3, 15, "cream")
        x = b.w + 9.1
        k.picture([(x, h - ln / 2, -1), (x, h - ln / 2, 13), (x, h + ln / 2, 13), (x, h + ln / 2, -1)], "din")


def board(arts, name, x, z):
    b, k = lay.BOARDS[name], rear_kit(arts, x, z)
    w, h, t = b.w, b.h, 2.2
    k.at()
    k.quad([(0, 0, 0), (w, 0, 0), (w, h, 0), (0, h, 0)], name)
    k.quad([(w, 0, -t), (0, 0, -t), (0, h, -t), (w, h, -t)], "back_" + name)
    edge = "pcbnode" if name == "node" else "pcb"
    n = k._add([(p, q, r) for r in (-t, 0) for p, q in ((0, 0), (w, 0), (w, h), (0, h))])
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + i, n + j, n + 4 + j, n + 4 + i], edge)
    fill(k, b, edge)
    if name == "node":
        for q in (360, 342, 66, 48):  # tabs that take the power, figure 3-19
            k.block(w, w + 9, q - 7, q + 7, -2, 0, "goldpin")
    elif h > 300:  # rails along the upper and lower edge with the levers' seats
        for q in (4, h - 4):
            k.block(2, w - 2, q - 3, q + 3, 0, 7, "alu")
    k.at()
    return k


def make(k, name, m):
    return [k.make("bits_" + name, m["inside"])]


# -- the node board's own loose parts ------------------------------------------------------------------------------------------

NODE_X, NODE_Z = CX(424), CZ(905)
HIMMS = ((63.5, 42), (164.8, 42))  # middle of each processor module, a and h
DIMMS = [(p[1], p[2]) for p in lay.BOARDS["node"].parts if p[0] == "dimm" and p[4] > 100][:4]


def himm(m, arts, i):
    """Processor module: a green board face down on the node board under a heat sink that covers it whole (figure 2-2)."""
    k = rear_kit(arts, NODE_X, NODE_Z)
    a, h = HIMMS[i]
    k.at(a, h, 2).box(98, 68, 2, "pcb", floor=True)
    k.at(a, h, 4).box(98, 67, 5, "aludark")
    for r in range(3):
        for c in range(17):
            k.at(a - 48 + 6 * c, h + 23 * (r - 1), 9).box(2.6, 21, 17, "finlight")
    for s in (-24, 24):
        for u in (-24, 24):
            k.at(a + s, h + u, 9).tube([(5, 0), (5, 19), (3.4, 21)], "zincdark", "z", 10)
    return make(k, f"himm_{i}", m)


def dimm(m, arts, i):
    k = rear_kit(arts, NODE_X, NODE_Z)
    a, h = DIMMS[i]
    k.at(a, h, 5).box(1.4, 160, 29, "simm", floor=True)
    for s in (-1, 1):
        for q in range(9):
            if q != 4:
                k.at(a + s * 1.7, h - 68 + 17 * q, 13).box(2, 13, 16, "dram", floor=True)
    return make(k, f"dimm_{i}", m)


# -- what stays in the rack or slides out of the front -------------------------------------------------------------------------


def midplane(m, arts, which):
    """Printed board across the module; the boards plug into its rear."""
    z, h, plugs, tall = (GFX_Z, lay.GFX_H, lay.GFX_PLUGS, "mid_gfx") if which == "gfx" else (CPU_Z, lay.CPU_H, lay.CPU_PLUGS, "mid_cpu")
    w = lay.WIDE - 4
    k = kit(arts, (w / 2 - 1, MID, z), ((-1, 0, 0), (0, 0, 1), (0, 1, 0)))  # as seen from behind
    k.at()
    k.quad([(0, 0, 0), (w, 0, 0), (w, h - 10, 0), (0, h - 10, 0)], tall)
    k.block(0, w, 0, h - 10, -4, -0.05, "pcb")
    for x, q, ln in plugs:
        k.block(x - 5.5, x + 5.5, q - ln / 2, q + ln / 2, 0, 8, "cream")
        k.picture([(x - 5.5, q - ln / 2, 8.1), (x + 5.5, q - ln / 2, 8.1), (x + 5.5, q + ln / 2, 8.1), (x - 5.5, q + ln / 2, 8.1)], "din")
    if which == "gfx":  # ground bar with its seven screws
        k.block(56, 400, 6, 62, 0, 4, "bus")
        for x in (68, 98, 140, 188, 300, 332, 364):
            k.at(x, 32, 4).tube([(9, 0), (9, 2)], "yellow", "z", 14)
            k.at(x, 32, 6).tube([(5.5, 0), (5.5, 3)], "orange", "z", 8)
    return make(k, tall, m)


def supply(m, arts, z0, h, x0=-214.0, x1=130.0, y0=170.0, y1=560.0):
    """Power supply: a plain box with a perforated top and a wide pull along its foot (figure 10-40)."""
    k = kit(arts)
    k.block(x0, x1, y0, y1, z0, z0 + h, "zinc")
    k.tiled((x0 + 6, y0 + 6, z0 + h + 0.1), (x1 - x0 - 12, 0, 0), (0, y1 - y0 - 12, 0), 3, 6, "perf")
    k.block(x0 + 14, x1 - 14, y0 - 1.2, y0, z0 + 40, z0 + h - 10, "alu")
    k.picture([(x0 + 40, y0 - 1.4, z0 + h - 70), (x0 + 110, y0 - 1.4, z0 + h - 70), (x0 + 110, y0 - 1.4, z0 + h - 30), (x0 + 40, y0 - 1.4, z0 + h - 30)], "label")
    for x in (x0 + 4, x1 - 10):  # the pull: two arms and a rail
        k.block(x, x + 6, y0 - 40, y0, z0 + 14, z0 + 30, "alu")
    k.block(x0 + 4, x1 - 4, y0 - 44, y0 - 36, z0 + 12, z0 + 32, "alu")
    k.block(x0 + 24, x0 + 50, y0 - 6, y0, z0 + 40, z0 + 58, "carrier")
    k.block(x1 - 34, x1 - 30, y0 - 2.6, y0, z0 + h - 24, z0 + h - 20, "red")
    for x in (x0 + 7, x1 - 7):
        for z in (z0 + 50, z0 + h - 8):
            k.at(x, y0, z).tube([(4, -5), (4, 0)], "zincdark", "y", 10)
    return make(k, "supply", m)


def tray(m, arts, z0, h, x0=-218.0, x1=216.0, y0=170.0, y1=620.0):
    """Nine fans in a tray that slides in under the supply and blows upwards (figure 10-44)."""
    k = kit(arts)
    for a in ((x0, x1, y0, y0 + 2), (x0, x1, y1 - 2, y1), (x0, x0 + 2, y0, y1), (x1 - 2, x1, y0, y1)):
        k.block(*a, z0, z0 + h, "alu")
    px, py = (x1 - x0) / 3, (y1 - y0) / 3
    for i in range(3):
        for j in range(3):
            cx, cy, r = x0 + px * (i + 0.5), y0 + py * (j + 0.5), 60.0
            n, z = 20, z0 + h - 14
            k.at()
            ring = k._add([(cx + r * math.cos(2 * math.pi * q / n), cy + r * math.sin(2 * math.pi * q / n), z) for q in range(n)])
            low = k._add([(cx + r * math.cos(2 * math.pi * q / n), cy + r * math.sin(2 * math.pi * q / n), z - 30) for q in range(n)])
            hx, hy = px / 2 - 1, py / 2 - 1
            edge = []
            for q in range(n):
                c, s = math.cos(2 * math.pi * q / n), math.sin(2 * math.pi * q / n)
                f = max(abs(c), abs(s))
                edge.append((cx + hx * c / f, cy + hy * s / f, z))
            out = k._add(edge)
            for q in range(n):
                w = (q + 1) % n
                k.poly([ring + q, out + q, out + w, ring + w], "fan")
                k.poly([ring + w, low + w, low + q, ring + q], "fan")
            k.poly([low + q for q in range(n)], "void")
            for b in range(7):
                k.at(cx, cy, z - 18, rz=b * 360 / 7)
                v = k._add([(20, -7, 0), (57, -16, 0), (57, 14, 12), (20, 8, 12)])
                k.poly([v, v + 1, v + 2, v + 3], "blade")
            k.at(cx, cy, z - 22).tube([(23, 0), (23, 20), (20, 22)], "hub", "z", 14)
            for e in (0, 90):  # finger guard: two bars across
                k.at(cx, cy, z + 1, rz=45 + e).box(150, 2, 2, "zincdark")
    k.at((x0 + x1) / 2 + 60, y0, z0 + h / 2).tube([(9, -9), (9, 0)], "carrier", "y", 12)
    k.at(x1 - 40, y0, z0 + h / 2).tube([(12, -8), (12, 0)], "zincdark", "y", 14)
    return make(k, "tray", m)


def drive(m, arts, x, y0, z0=620.0, z1=736.0):
    """Disk behind its sled."""
    k = kit(arts)
    k.block(x - 21, x + 21, y0, y0 + 150, z0, z1, "drive")
    k.picture([(x + 21.1, y0 + 30, z0 + 24), (x + 21.1, y0 + 120, z0 + 24), (x + 21.1, y0 + 120, z0 + 84), (x + 21.1, y0 + 30, z0 + 84)], "drivelabel")
    k.block(x - 8, x + 8, y0 + 150, y0 + 156, z0 + 30, z1 - 30, "carrier")
    return make(k, "drive", m)


def box(m, arts, x0, x1, y0, y1, z0, z1, col="zinc"):
    k = kit(arts)
    k.block(x0, x1, y0, y1, z0, z1, col)
    return make(k, "box", m)



