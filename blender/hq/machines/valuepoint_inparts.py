"""Parts inside the IBM PS/ValuePoint 6384 /D: system board, riser, modules, power supply, trays, drives.
Cables and chassis: valuepoint_incase.py.
Unit frame of valuepoint_case. Places: valuepoint_layout.py; sources and estimates: valuepoint.sources.md, "Inside".
"""

import math

import bits
import geo
import pipeline as pl
from inside import cable, chip, crystal, header, plated, shroud, small

from machines import valuepoint_case as case
from machines import valuepoint_layout as lay

ZB = lay.ZB
LEAN = 38.0  # the memory modules lean towards the riser

__all__ = ["plated"]


class Kit(bits.Kit):
    def __init__(self, arts):
        super().__init__(arts["vi_uv"], arts["vi"])

    def bar(self, x0, x1, y0, y1, z0, z1, col, top=None, floor=True):
        self.at((x0 + x1) / 2, (y0 + y1) / 2, z0).box(x1 - x0, y1 - y0, z1 - z0, col, top=top, floor=floor)
        return self

    def flat(self, pts, w, side, rect):
        """Flat cable through points, w wide along `side`, painted on both faces; the red wire is at the +side edge."""
        half = geo.Vector(side).normalized() * (w / 2)
        u0, v0, u1, v1 = self.rects[rect][0]
        u, path = (u0 + u1) / 2, [geo.Vector(p) for p in pts]
        for lift in (0.0, 0.9):
            rows = []
            for i, p in enumerate(path):
                d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
                o = d.cross(half).normalized() * lift
                rows.append(self._add([p - half + o, p + half + o]))
            for a, b in zip(rows, rows[1:], strict=False):
                q, uv = [a, a + 1, b + 1, b], [(u, v0), (u, v1), (u, v1), (u, v0)]
                self.poly(q if lift else q[::-1], uv if lift else uv[::-1])


def faces(ob, uv, pick):
    """Texture places by face normal: `pick(normal)` gives None (edge colour) or a function of the corner."""
    la = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        fn = pick(f.normal)
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            la[li].uv = fn(c) if fn else uv
    return ob


def on(rect, s, t):
    u0, v0, u1, v1 = rect
    return u0 + (u1 - u0) * s, v0 + (v1 - v0) * t


# --- system board -----------------------------------------------------------------------------


def slot(k, q, tall, pic, col="conn"):
    """Edge socket that runs front to back; q = middle x, y, width, length."""
    k.at(q[0], q[1], ZB, 90).box(q[3], q[2], tall, col, z=0.05)
    k.label(pic, q[3], q[2] - 1.0, z=tall + 0.07)


def simm_socket(k, q):
    x, y, _, ln = q
    k.at(x, y, ZB).box(7.0, ln + 8, 5.2, "conn", z=0.05)
    k.at(x, y, ZB + 4.4, 0, LEAN).box(6.4, ln + 2, 5.4, "conn")
    k.at(x, y, ZB + 4.4, 0, LEAN)
    k.m = k.m @ bits.Matrix.Rotation(math.pi / 2, 4, "Z")
    k.label("sslot", ln, 5.8, z=5.45)
    for s in (-1, 1):  # latches
        k.at(x, y + s * (ln / 2 + 3.0), ZB + 4.4, 0, LEAN).box(6.2, 3.0, 14.0, "conn")
        k.box(1.2, 5.0, 11.0, "tin", x=-3.4, y=-s * 0.6, z=1)


def board(m, arts):
    x0, x1, y0, y1 = lay.BOARD
    top, back = arts["vi"]["main"][0], arts["vi"]["mainback"][0]

    def pick(n):
        if abs(n.z) < 0.5:
            return None
        if n.z > 0:
            return lambda c: on(top, (c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0))
        return lambda c: on(back, 1 - (c.x - x0) / (x1 - x0), (c.y - y0) / (y1 - y0))

    ob = geo.prism("bits_board", [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], "z", ZB - 1.6, ZB, m["bits"])
    faces(ob, arts["vi_uv"]["pcbedge"], pick)
    k = Kit(arts)
    for ref, q in lay.CHIPS.items():
        k.at(q[0][0], q[0][1], ZB)
        chip(k, ref, q)
    for x, y, along, dark in lay.small():
        k.at(x, y, ZB)
        small(k, along, 2.4, 1.35, dark, 0.7)
    slot(k, lay.RISER, 14.5, "rslot")
    slot(k, lay.VLB, 14.5, "vslot")
    slot(k, lay.CACHE, 11.0, "cslot")
    for q in lay.SIMMS:
        simm_socket(k, q)
    for q in lay.VEM:  # empty sockets for more video memory
        k.at(q[0], q[1], ZB).box(q[2], q[3], 6.5, "conn", z=0.05)
        k.label("vem", q[2] - 0.6, q[3] - 0.6, z=6.6)
    k.at(lay.FEATURE[0], lay.FEATURE[1], ZB, 90)
    header(k, 13, 2, 6.0)
    for (x, y, w, ln), n in ((lay.IDE, 20), (lay.FLOPPY, 17)):
        k.at(x, y, ZB, 90)
        shroud(k, ln, w - 0.6, 9.0, "conn", 1.0, 0.05)
        for i in range(n):
            for s in (-1, 1):
                k.box(0.64, 0.64, 6.4, "gold", x=(i - (n - 1) / 2) * 2.54, y=s * 1.27, z=1.6)
    x, y, w, ln = lay.POWER
    k.at(x, y, ZB, 90).box(ln, 8.4, 3.6, "natural", z=0.05)
    k.box(ln, 1.5, 11.5, "natural", y=3.6, z=0.05)
    for i in range(12):
        k.box(1.1, 1.1, 10.8, "tin", x=(i - 5.5) * 3.96, z=3.6)
    k.at(*lay.CPU[:2], ZB).box(48.6, 48.6, 5.6, "pga", z=0.05)
    k.label("pga", 48.6, 48.6, z=5.7)
    k.at(*lay.CELL, ZB).tube([(12.0, 0.05), (12.0, 5.4), (11.4, 5.8), (10.3, 5.8), (10.3, 2.0)], "conn", "z", 28)
    for n, p in (*lay.JUMPERS.items(), *lay.LAMPS.items()):
        k.at(*lay.at(*p), ZB, 0 if n in lay.LAMPS else 90)
        header(k, 2 if n in lay.LAMPS else 3, 1, 6.0)
        if n in lay.JUMPERS:
            k.box(5.0, 2.5, 5.6, "black", x=1.27, z=2.4)
    for i, (a, h) in enumerate(lay.CANS):
        k.at(a - 191.6, h + 96, ZB, i * 40).can(6.3, 11.0, "bluecap")
    for a, h, turn in lay.LYING:
        k.at(a - 191.6, h + 96, ZB + 3.3, turn).tube(
            [(2.7, -6), (3.1, -5.5), (3.1, 5.4), (2.6, 6, "captop")], "bluecap", "x", 14
        )
        for s in (-1, 1):
            k.wire([(-6, s * 1.2, 0), (-7.6, s * 1.2, -0.4), (-8.0, s * 1.2, -3.2)], 0.3)
    for a, h in lay.XTAL:
        k.at(a - 191.6, h + 96, ZB)
        crystal(k, True)
    a, h, w, d = lay.STICKER
    k.at(a - 191.6, h + 96, ZB + 0.06, 90).label("boardbar", d, w)
    for p in lay.SCREWS:
        x, y = lay.at(*p)
        k.at(x, y, ZB).screw(3.6, 0.0, 2.6)
        k.at(x, y, 3.3).tube([(3.4, 0), (3.4, ZB - 1.6 - 3.3)], "plate", "z", 6)
    for n, (u, w, d) in lay.PORTS.items():  # bodies behind the shield
        tall = 14.6 if n == "J6" else 12.4
        k.at(202 - u, 415.2 - d / 2, ZB).box(w, d, tall, "conn", z=0.1, taper=0.3)
        for s in (-1, 1):
            k.box(5.0, 7.0, 1.0, "tin", x=s * (w / 2 - 3.2), y=d / 2 - 4.0, z=tall + 0.1)
    for u in (207.2, 225.6):
        k.at(202 - u, 407.6, ZB).box(14.2, 15.0, 13.4, "tin", z=0.1, taper=0.4)
    return [ob, k.make("bits_onboard", m["bits"])]


def cell(m, arts):
    k = Kit(arts)
    k.at(*lay.CELL, ZB).tube([(10.0, 2.1), (10.0, 5.0), (9.6, 5.3)], "tin", "z", 30)
    k.box(5.4, 14.0, 0.5, "plate", x=0, y=5.4, z=5.35)
    return [k.make("bits_cell", m["bits"])]


def processor(m, arts):
    k = Kit(arts)
    k.at(*lay.CPU[:2], ZB + 5.9).box(44.5, 44.5, 3.2, "ceramic", top="cpu", floor=True)
    for i in range(17):
        for j in range(17):
            if min(i, j, 16 - i, 16 - j) < 3:
                k.wire([((i - 8) * 2.54, (j - 8) * 2.54, 0.1), ((i - 8) * 2.54, (j - 8) * 2.54, -3.4)], 0.24, "gold", 3)
    return [k.make("bits_cpu", m["bits"])]


def upright(k, pic, ln, h, thick=1.3):
    """Module on edge in the frame of k: length along y, contacts down."""
    a, t = ln / 2, thick / 2
    k.box(thick, ln, h, "darkgreen", floor=True)
    t += 0.04
    k.quad([(-t, a, 0), (-t, -a, 0), (-t, -a, h), (-t, a, h)], pic)
    k.quad([(t, -a, 0), (t, a, 0), (t, a, h), (t, -a, h)], pic)


def memory(m, arts, i):
    k = Kit(arts)
    x, y, *_ = lay.SIMMS[i]

    def frame():
        return k.at(x, y, ZB + 5.6, 0, LEAN)

    frame()
    upright(k, "simm", 108.0, 25.4)
    n = 6 if i == 0 else 8
    for j in range(n):  # one side carries the chips
        frame()
        k.box(3.2, 9.4, 15.6, "chip", x=-2.3, y=(j - (n - 1) / 2) * (96 / n), z=7.4, taper=0.2, floor=True)
        for s in (0, 1):
            k.box(1.6, 7.8, 0.8, "tin", x=-1.4, y=(j - (n - 1) / 2) * (96 / n), z=6.7 + s * 16.2)
    return [k.make(f"bits_ram{i}", m["bits"])]


def cache(m, arts):
    k = Kit(arts)
    x, y, *_ = lay.CACHE
    k.at(x, y, ZB + 5.0)
    upright(k, "cachecard", 118.0, 27.0)
    for j in range(5):
        k.at(x, y, ZB + 5.0).box(3.0, 9.0, 17.6, "chip", x=2.2, y=(j - 2) * 22, z=8, taper=0.2, floor=True)
        for i in range(14):
            for s in (-1, 1):
                k.box(1.2, 1.3, 0.55, "tin", x=1.2, y=(j - 2) * 22 + s * 5.0, z=8.6 + i * 1.22)
    return [k.make("bits_cache", m["bits"])]


# --- riser ------------------------------------------------------------------------------------


def riser(m, arts):
    (y0, y1), (z0, z1), x = lay.RISER_Y, lay.RISER_Z, lay.RX
    pts = [(y0, z0), (y1, z0), (y1, z1), (lay.RISER_LOW, z1), (lay.RISER_LOW, lay.RISER_STEP), (y0, lay.RISER_STEP)]
    ob = geo.prism("bits_riser", pts, "x", x - 0.8, x + 0.8, m["bits"])
    p, n = arts["vi"]["riserp"][0], arts["vi"]["risern"][0]

    def pick(v):
        if abs(v.x) < 0.5:
            return None
        r, back = (p, False) if v.x > 0 else (n, True)
        return lambda c: on(r, (1 - (c.y - y0) / (y1 - y0)) if back else (c.y - y0) / (y1 - y0), (c.z - z0) / (z1 - z0))

    faces(ob, arts["vi_uv"]["tanedge"], pick)
    k, mid = Kit(arts), sum(lay.SLOT_Y) / 2
    for z, s in ((lay.SLOT_LEFT, 1), *((q, -1) for q in lay.SLOT_Z)):
        k.at(x + s * 0.8, mid, z, 90, 0, 90 * s).box(138, 8.8, 11.0, "conn")
        k.label("isa", 138, 8.8, z=11.05)
    k.at(x + 0.8, 336, 86, 90, 0, 90).box(62, 8.0, 8.5, "conn")  # short connector of the manual's exploded view
    k.box(6, 9.4, 6.0, "conn", y=0.4)
    return [ob, k.make("bits_slots", m["bits"])]


# --- power supply -----------------------------------------------------------------------------


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    body = geo.box("psubox", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), m["zinc"], 0.8, 1)
    geo.cut(body, [geo.box("s", (124, 40, 72), (119, y1 + 1, 8), None, 0)], m["void"])  # behind the fan and the sockets
    vents = [
        geo.prism("s", geo.rrect(3.4, 17.5, 1.65, 3, 174 - 7.1 * i, z), "y", y0 - 4, y0 + 4, None)
        for i in range(10)
        for z in (31, 53, 75)
        if not (z == 75 and i > 7)
    ]
    geo.cut(body, vents, m["void"])
    zinc = m["zinc"]
    out = [body, geo.box("seam", (x1 - x0 + 0.5, 0.7, 14), ((x0 + x1) / 2, y0 + 18, z1 - 13.8), zinc, 0)]
    out.append(geo.box("seam", (x1 - x0 - 1, 0.7, 0.4), ((x0 + x1) / 2, y1 - 11.6, z1 - 0.1), zinc, 0))
    k = Kit(arts)
    k.at(131, 382, z1 + 0.12).label("yellow", 78, 45)
    k.at(108, 341, z1 + 0.12).label("rating", 56, 29)
    k.at(97, 322, z1 + 0.12).label("boardbar", 36, 7)
    k.at(113, y0 + 9, z1).screw(2.8, 0, 1.0)
    for x, y in (
        (174, y0 + 9),
        (52, y0 + 9),
        (166, y1 - 5.6),
        (50, y1 - 5.6),
    ):  # sheet hooks of the lid, each in its slot
        k.bar(x - 3.2, x + 3.2, y - 1.6, y + 1.6, z1 + 0.02, z1 + 0.05, "black")
        k.bar(x - 2.4, x + 0.6, y - 0.6, y + 1.5, z1, z1 + 0.8, "steel")
    k.at(x0 - 0.2, y0 + 9, 77.5, 0, -90).tube(
        [(6.8, 0), (6.8, 2.0), (5.0, 2.4)], "natural", "z", 16
    )  # bush of the leads
    k.at(93, y0 + 0.2, 62, 0, 0, 90).tube([(8, 0), (8, 2.0), (5.4, 6)], "black", "z", 14)  # bush of the mains lead
    k.at(107, y0 + 0.2, 79, 0, 0, 90).tube([(4.4, 0), (4.4, 0.9), (2.6, 1.0), (2.2, 2.4)], "steel", "z", 14)
    out.append(k.make("bits_psu", m["bits"]))
    out.append(spare(m, arts))
    return out


def spare(m, arts):
    """The lead no drive of this machine needs: a long loose loop with its white plug, laid over the supply's front."""
    x0, _, y0, *_ = lay.PSU
    k = Kit(arts)
    base = [(x0 - 2, y0 + 9, 80), (x0 + 1, y0 + 4, 92), (62, y0 - 9, 101), (104, y0 - 20, 97), (146, y0 - 18, 93), (169, y0 - 2, 94), (164, y0 + 17, 93), (138, y0 + 25, 90.5), (112, y0 + 24, 90)]  # fmt: skip
    for i, c in enumerate(("wyellow", "black", "black", "wred")):
        o = i - 1.5
        pts = [
            (
                x + (0 if n == 0 else o * 0.7),
                y + o * (1.0 if n < 6 else -2.2) * (0.5 if n == 0 else 1),
                z + (0.5 * o if n < 6 else 0),
            )
            for n, (x, y, z) in enumerate(base)
        ]
        pts[-1] = (112, y0 + 24 - o * 4.6, 90.6)
        k.at()
        cable(k, pts, 1.0, c, 6, 5)
    k.bar(94, 112, y0 + 14.4, y0 + 33.6, lay.PSU[5] + 0.3, lay.PSU[5] + 9.2, "natural")
    for i in range(4):
        k.at(93.96, y0 + 24 + (i - 1.5) * 4.6, 90.6, 0, -90).tube([(1.5, 0), (1.5, 0.03)], "black", "z", 10)
    return k.make("bits_spare", m["bits"])


def power_switch(m, arts):
    """Switch behind the front button; its lead to the supply is in valuepoint_incase.leads."""
    k = Kit(arts)
    k.bar(157, 184, 41, 67, 5.6, 27, "smdr")
    k.bar(158, 183, 39.2, 41, 4.6, 27.2, "plate")
    # threaded bush, spring, stepped shaft
    k.at(171, 39.2, 14.5, 0, 0, 90).tube(
        [(4.2, 0), (4.2, 5), (2.6, 5.1), (2.6, 13), (1.9, 13.2), (1.9, 15), (2.6, 15.2), (2.6, 20), (1.9, 20.2), (1.9, 22), (2.6, 22.2), (2.6, 29)],
        "black",
        "z",
        12,
    )  # fmt: skip
    turns = [
        (171 + 3.6 * math.cos(a), 33.6 - a * 0.34, 14.5 + 3.6 * math.sin(a))
        for a in (math.pi / 5 * i for i in range(31))
    ]
    k.at().wire(turns, 0.4, "steel", 4)
    k.at(171, 33.9, 14.5, 0, 0, 90).tube([(6.0, 0), (6.0, 0.7), (3.0, 0.8)], "steel", "z", 14)
    k.at(172, 67, 16, 0, 0, -90).tube(
        [(6.4, 0), (6.4, 3), (4.8, 6)], "black", "z", 12
    )  # sleeve of the lead; the lead itself is a loose wire
    return [k.make("bits_switch", m["bits"])]


# --- trays and drives -------------------------------------------------------------------------


def tray35(m, arts):
    """Tray of the two 3.5-inch drives with the rail over the riser, one welded part in the parts list."""
    z = m["zinc"]
    x0, x1, y0, y1, h = lay.TRAY35
    out = [geo.box("shelf", (x1 - x0 + 2.5, y1 - y0 - 2, 1.0), ((x0 + x1) / 2 + 1.25, (y0 + y1) / 2 + 1, h - 1), z, 0)]
    geo.cut(
        out[0],
        [
            geo.box("s", (w, d, 9), (x, y, h - 5), None, 0)
            for x, y, w, d in ((-40, 80, 30, 46), (6, 80, 30, 46), (-17, 150, 60, 34))
        ],
        z,
    )
    side = geo.prism("sheet", [(y0 + 2, h - 1), (y1, h - 1), (y1, 130), (y0 + 2, 130)], "x", x0, x0 + 1.0, z)
    geo.cut(
        side, [geo.cylinder("s", 2.2, x0 - 5, x0 + 5, "x", None, (y, q), 10) for y in (60, 120) for q in (90, 120)], z
    )
    out.append(side)
    out.append(
        geo.prism("sheet", [(y0 + 2, h - 1), (y1, h - 1), (y1 - 14, 101), (y0 + 2, 101)], "x", x1 + 1.5, x1 + 2.5, z)
    )
    bx0, bx1, by0, by1, bz0, bz1 = lay.BAR
    t = 1.2
    pts = [
        (bx0, bz0),
        (bx0 + t, bz0),
        (bx0 + t, bz1 - t),
        (bx1 - t, bz1 - t),
        (bx1 - t, bz0),
        (bx1, bz0),
        (bx1, bz1 - 1),
        (bx1 - 1, bz1),
        (bx0 + 1, bz1),
        (bx0, bz1 - 1),
    ]
    rail = geo.prism("rail", pts, "y", by0, by1, z)
    out.append(rail)
    out.append(geo.box("tab", (25, 11, 1.1), (bx1 + 12, by1 - 4, bz0 + 2.6), z, 0))
    k = Kit(arts)
    for y in (196, 232, 266, 300, 336, 372, 392):  # holes along the rail
        k.at(-76, y, bz1 + 0.05).tube([(1.7, 0), (1.7, 0.03)], "black", "z", 10)
    for y0_, y1_ in ((238, 290), (344, 396)):  # clips that hold the riser's upper edge
        k.bar(-69, -61.0, y0_, y1_, 131, 137.5, "cream")
        k.bar(-69, -61.0, y0_, y1_, 122, 131, "cream", floor=True)
    for y in (60, 120):
        for q in (90, 120):
            k.at(x0, y, q, 0, -90).tube([(3.0, 0), (3.0, 1.2), (1.8, 2.0)], "black", "z", 10)
    out.append(k.make("bits_tray35", m["bits"]))
    return out


def tray_screw(m):
    x, y, z = lay.BAR[1] + 14, lay.BAR[3] - 4, lay.BAR[4] + 3.8
    return [geo.cylinder("hex", 4.6, z, z + 1.0, "z", m["black"], (x, y), 16), geo.cylinder("hex", 3.6, z + 1, z + 4.4, "z", m["black"], (x, y), 6, 0.4),
            geo.cylinder("hex", 1.6, z - 7, z, "z", m["black"], (x, y), 8)]  # fmt: skip


def tray525(m):
    """Cage of the two large bays: a low shelf between two tall sheets whose folded tabs carry the upper drive."""
    z = m["zinc"]
    x0, x1, y0, y1, h = lay.TRAY525
    top = 106.0

    def hole(a, b, c, d, r=0.0):
        return geo.prism(
            "s",
            geo.rrect(b - a, d - c, r, 4, (a + b) / 2, (c + d) / 2) if r else [(a, c), (b, c), (b, d), (a, d)],
            "z",
            h - 5,
            h + 5,
            None,
        )

    deck = geo.box("deck", (x1 - x0, y1 - 62, 1.0), ((x0 + x1) / 2, (62 + y1) / 2, h - 1), z, 0)
    cuts = [hole(83, 178, 69, 99, 5), hole(147, 168, 110, 139), hole(54, 74, 111, 140), hole(85, 136, 155, 166, 2)]
    geo.cut(deck, [*cuts, hole(58, 163, 180, 192, 2)], z)
    disc = geo.cylinder("dimple", 5.0, h, h + 0.35, "z", z, (113, 125), 20)
    out = [deck, disc]
    for a, b in ((105, 122), (57, 83)):  # tabs that reach out through the front frame
        out.append(geo.prism("decktab", geo.rrect(b - a, 38, 1.5, 3, (a + b) / 2, 43.5), "z", h - 1, h, z))
    for a, b, c, d in ((147, 148, 112, 137), (54, 55, 113, 138)):  # tabs folded down at the two square holes
        out.append(geo.box("fold", (b - a, d - c, 9), ((a + b) / 2, (c + d) / 2, h - 10), z, 0))
    outer = geo.prism("sheet", [(y0, h - 1), (y1 - 8, h - 1), (y1, h + 10), (y1, top), (y0, top)], "x", x1 - 1, x1, z)
    wins = [(72, 86, 70, 94), (144, 164, 70, 94)]
    geo.cut(outer, [geo.box("s", (9, b - a, d - c), (x1, (a + b) / 2, c), None, 0) for a, b, c, d in wins], z)
    geo.cut(outer, [geo.box("s", (9, 11, 11), (x1, 182, 71), None, 0)], z)
    geo.cut(
        outer,
        [
            geo.cylinder("s", 1.8, x1 - 5, x1 + 5, "x", None, (a, b), 12)
            for a, b in ((66, 78), (102, 60), (136, 52), (174, 92))
        ],
        z,
    )
    inner = geo.prism("sheet", [(y0, h - 1), (y1 - 8, h - 1), (y1, h + 10), (y1, top), (y0, top)], "x", x0, x0 + 1, z)
    geo.cut(inner, [geo.box("s", (9, b - a, d - c), (x0, (a + b) / 2, c), None, 0) for a, b, c, d in wins], z)
    out += [outer, inner, geo.cylinder("pin", 1.4, x1 - 4, x1 - 0.5, "x", m["steel"], (182, 73.6), 10)]
    for a, b, _, d in wins:  # tabs folded inwards out of the windows
        out.append(geo.box("fold", (9.0, b - a - 3, 1.0), (x1 - 5.0, (a + b) / 2, d - 1), z, 0))
        out.append(geo.box("fold", (9.0, b - a - 3, 1.0), (x0 + 5.0, (a + b) / 2, d - 1), z, 0))
    return out


def drive525(m, arts, front):
    u0, u1, z0, z1 = case.UPPER
    a, b, y = case.X(u0) + 3, case.X(u1) - 3, case.FLOOR - 1 + 150
    k = Kit(arts)
    k.bar(a, b, y - 3, y - 1, z0 + 3, z1 - 3, "alu")
    k.bar(a + 6, a + 62, y - 1, y + 5, z0 + 6, z0 + 7.6, "pcbback")  # board edge that takes the cable
    k.bar(a + 9, a + 53, y + 1, y + 5.2, z0 + 5.9, z0 + 7.7, "gold")
    k.bar(b - 34, b - 10, y - 8, y, z0 + 6, z0 + 17, "natural")
    return [*front, k.make("bits_525", m["bits"])]


def drive35(m, arts, front):
    u0, u1, z0, z1 = case.FDD
    a, b, y = case.X(u0) + 3, case.X(u1) - 3, case.FLOOR + 2.4 + 140
    k = Kit(arts)
    k.bar(a, b, y - 3, y - 1, z0 + 3, z1 - 3, "alu")
    k.bar(a + 8, a + 56, y - 7, y + 0.6, z0 + 5, z0 + 13, "conn")
    k.bar(b - 18, b - 5, y - 6, y + 0.4, z0 + 5, z0 + 12, "natural")
    k.at(-33, 145.6, z1 - 0.83, 180).label("alps", 48, 14)
    k.at(-46, 76, z1 - 0.83, 90).label("ibmpn", 64, 13)
    k.at(-10, 80, z1 - 0.88).box(2.2, 9, 0.5, "alu")
    return [*front, k.make("bits_35", m["bits"])]


HDD = (-68.3, 33.3, 41.0, 186.0, 78.0, 103.4)


def hard_disk(m, arts):
    """3.5-inch AT disk; the photo shows only its rear and its grey body, so its lid is plain."""
    x0, x1, y0, y1, z0, z1 = HDD
    z = m["zinc"]
    c = ((x0 + x1) / 2, (y0 + y1) / 2)
    body = geo.box("hddbody", (x1 - x0, y1 - y0, 13), (*c, z0 + 5), z, 1.2, 2)
    lid = geo.prism("hddlid", geo.rrect(x1 - x0 - 3, y1 - y0 - 12, 10, 4, c[0], c[1] - 3), "z", z0 + 18, z1, z, 1.0, 2)
    k = Kit(arts)
    k.bar(x0 + 2, x1 - 2, y0 + 3, y1 - 1, z0 + 1.6, z0 + 3.2, "pcbback")
    k.at()
    k.quad(
        [
            (x1 - 2, y0 + 3, z0 + 1.55),
            (x0 + 2, y0 + 3, z0 + 1.55),
            (x0 + 2, y1 - 1, z0 + 1.55),
            (x1 - 2, y1 - 1, z0 + 1.55),
        ],
        "hddpcb",
    )
    k.bar(-47, 5, y1 - 9, y1 + 0.4, z0 + 3.2, z0 + 12, "conn")
    k.bar(9.5, 32.5, y1 - 10, y1 + 0.4, z0 + 3.2, z0 + 14.4, "natural")
    for x in (x0 + 7, x1 - 7):
        for y in (y0 + 10, c[1] - 4, y1 - 17):
            k.at(x, y, z1).screw(2.4, 0, 1.2)
    return [body, lid, k.make("bits_hdd", m["bits"])]
