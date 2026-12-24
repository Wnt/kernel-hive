"""Board, card cage, batteries, display and small units inside the DataRover 840, in the lying frame of datarover_layout.py. The board's two
sides have kits of their own: `Rear` with u, v and the height over the battery side, `Front` with a = 178.4 - u, v and the height over the
display side. Places: datarover_board.py. Sources and estimates: datarover.sources.md, "Inside"."""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import datarover_board as lay
from machines import datarover_layout as case
from machines.datarover_unit import block, rod
from machines.palm_inboard import legs

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

BACK, FACE = -10.2, -9.0  # the board's two sides
CAGE = (87.4, 178.6, 17.2, 83.4)  # u and v
CARDS = ((-20.8, -15.7), (-26.6, -21.5))
PACK = (4.6, 43.0, -75.4, -4.8, -31.5, -11.2)  # x, y, z of the battery
CELL = (22.6, -98.9, -22.4, 8.4, 34.2)  # middle of the backup cell, radius, length
SPEAKER = (35.0, -95.2, 13.8)


class Rear(Kit):
    def make(self, name, mat, angle=40):
        ob = super().make(name, mat, angle)
        ob.data.transform(Matrix(((1, 0, 0, 0), (0, -1, 0, 0), (0, 0, -1, BACK), (0, 0, 0, 1))))
        return ob


class Front(Kit):
    def make(self, name, mat, angle=40):
        ob = super().make(name, mat, angle)
        ob.data.transform(Matrix(((-1, 0, 0, 178.4), (0, -1, 0, 0), (0, 0, 1, FACE), (0, 0, 0, 1))))
        return ob


def slab(m, uv, rects):
    ob = geo.prism("bits_slab", [(u, -v) for u, v in lay.OUTLINE], "z", BACK, FACE, m["bits"])
    geo.cut(ob, [geo.cylinder("h", 1.6, BACK - 1, FACE + 1, "z", None, (u, -v), 16) for u, v in lay.BOARD_HOLES], m["bits"])
    at = pl.layer(ob.data, "art").data
    for f in ob.data.polygons:
        f.use_smooth = False
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            if abs(f.normal.z) < 0.5:
                at[li].uv = uv["pcbedge"]
                continue
            s, r = (c.x - 45.8) / 132.6, rects["rear"][0]
            if f.normal.z > 0:
                s, r = 1 - s, rects["front"][0]
            at[li].uv = (r[0] + (r[2] - r[0]) * s, r[1] + (r[3] - r[1]) * -c.y / 101.1)
    return ob


# --- kinds of parts --------------------------------------------------------


def smalls(k, rows):
    for x, y, ln, w, lying, look in rows:
        k.at(x, y, 0, 0 if lying else 90)
        h = {"res": 0.55, "beige": 1.7, "blue": 0.6, "tin": 0.5, "yellow": 1.6}.get(look, 0.9 if ln < 3.5 else 1.8)
        k.box(ln * 0.6, w * 0.94, h, look)
        for s in (-1, 1):
            k.box(ln * 0.2, w * 0.94, h + 0.03, "silver", x=s * ln * 0.4)


def sops(k, rows):
    for x, y, turn, n, ln, w, label in rows:
        k.at(x, y, 0, turn)
        h = 1.0 if ln < 3.5 else 1.6
        fine = 0.65 if n == 8 and ln < 6 else 1.27 if ln >= 4.4 else (ln - 0.5) / max(1, n - 1) if n > 1 else 1
        if n == 2 and ln >= 6:
            fine = 4.0
        legs(k, n, fine, w / 2, 1.0, min(0.42, fine * 0.5), h * 0.6)
        k.box(w, ln, h, "chip", z=0.1, taper=0.12, top=label or None)


def can(k, u, v, dia, h, col, face):
    r = dia / 2
    k.at(u, v)
    if dia >= 6 and col == "silver":
        k.box(dia + 0.4, dia + 0.4, 1.2, "chip")
    elif dia == 10:
        k.box(10.4, 10.4, 1.6, "chip")
    else:
        k.box(dia * 0.9, dia * 0.9, 0.9, "chip")
    n = 20 if dia > 5 else 14
    k.tube([(r * 0.92, 0.9), (r, 1.4), (r, h - 0.7), (r * 0.9, h - 0.15), (r * 0.82, h)], col, "z", n)
    if col != "silver":
        k.tube([(r * 0.86, h - 0.2), (r * 0.84, h + 0.02)], "silver", "z", n)
    disc(k, r * 0.83, h + 0.05, face, 180)


def disc(k, r, z, face, turn=0, n=20):
    """Round printed lid out of the square picture `face`."""
    u0, v0, u1, v1 = k.rects[face][0]
    pts = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    j = k._add([(r * x, r * y, z) for x, y in pts])
    k.poly([j + i for i in range(n)], [((u0 + u1) / 2 + (u1 - u0) / 2 * (x * c + y * s), (v0 + v1) / 2 + (v1 - v0) / 2 * (y * c - x * s)) for x, y in pts])


def quad_chip(k, x, y, n, pitch, side, h, face, reach=1.3):
    for r in (0, 90):
        k.at(x, y, 0, r)
        legs(k, n, pitch, side / 2, reach, pitch * 0.45, h * 0.55, "tin")
    k.at(x, y).box(side, side, h - 0.35, "chip", z=0.3, taper=0.15, top=face)


def flat_chip(k, x, y, n, ln, w, face, gap=0):
    """Memory chip with its legs along the two long sides."""
    k.at(x, y, 0, 90)
    pitch = ln / (n + gap)
    for s in (-1, 1):
        for i in range(n):
            j = i - (n - 1) / 2
            p = (j + (gap / 2 if j > 0 else -gap / 2)) * pitch
            for q0, q1, z0, z1 in ((w / 2 - 0.05, w / 2 + 0.4, 0.5, 0.5), (w / 2 + 0.4, w / 2 + 0.55, 0.5, 0.12), (w / 2 + 0.55, w / 2 + 1.1, 0.12, 0.12)):
                q = k._add([(s * q0, p - 0.18, z0), (s * q1, p - 0.18, z1), (s * q1, p + 0.18, z1), (s * q0, p + 0.18, z0)])
                k.poly([q, q + 1, q + 2, q + 3] if s > 0 else [q + 3, q + 2, q + 1, q], "tin")
    k.at(x, y).box(ln, w, 1.0, "chip", z=0.12, taper=0.08, top=face)


# --- battery side ----------------------------------------------------------


def power_parts(k):
    at = lay.AT
    u, v = at["INV"]
    k.at(u - 0.6, v).box(26, 15.4, 5.6, "former", z=0.4, taper=1.6)
    k.at(u, v).box(14.6, 19, 6.9, "alu", z=0.2, taper=0.25, top="f_inv")
    k.at(at["INV_EDGE"][0], v).box(1.1, 19.4, 8.2, "ledge")
    for y in (-7, -2, 4, 8):
        k.box(0.7, 1.8, 1.6, "silver", x=0.8, y=y, z=2 + (y % 3))
    k.tube([(1.0, 5.0), (2.4, 5.4), (2.0, 6.6), (0.5, 7.4)], "foam", "z", 10)
    u, v = at["TTO"]
    k.at(u, v).box(13.2, 11.0, 2.2, "former", taper=0.3)
    k.box(10.6, 12.8, 5.0, "former", z=1.8, taper=0.3)
    k.at(u + 0.3, v).box(5.6, 13.8, 7.6, "tape", z=0.6, taper=0.25, top="f_tto")
    for s in (-1, 1):
        for i in range(4):
            k.at(u + s * 6.9, v - 4.5 + 3 * i).box(1.2, 0.8, 0.3, "silver")
    u, v = at["POTTED"]
    k.at(u, v).box(7.4, 7.4, 4.0, "former", taper=0.5)
    k.tube([(3.0, 3.8), (2.9, 4.3), (1.8, 4.7), (0.4, 4.8)], "potted", "z", 18)
    for u, v, dia, h, face in lay.COILS:
        r = dia / 2
        k.at(u, v).box(dia + 0.7, dia + 0.7, 0.9, "chip", taper=0.6)
        k.tube([(r * 0.96, 0.8), (r, 1.1), (r, h - 0.5), (r * 0.92, h - 0.1), (r * 0.8, h - 0.1)], "coil", "z", 24)
        disc(k, r * 0.78, h - 0.05, face)
    u, v = at["TRS"]
    k.at(u, v).box(10.8, 7.0, 1.0, "cream")
    for s in (-1, 1):
        k.box(10.8, 1.1, 3.8, "ferrite", y=s * 2.95, z=0.4)
        k.box(1.7, 7.0, 3.8, "ferrite", x=s * 4.55, z=0.4)
        k.box(1.4, 1.0, 0.3, "silver", x=s * 6.2, y=2)
        k.box(1.4, 1.0, 0.3, "silver", x=s * 6.2, y=-2)
    k.tube([(1.9, -2.9), (1.9, 2.9)], "coilred", "x", 14)
    u, v = at["RELAY"]
    k.at(u, v).box(9.2, 6.8, 3.4, "chip", z=0.2, taper=0.12, top="f_relay")
    for i in range(8):
        k.at(u - 3.7 + 1.06 * i, v + 3.9).box(0.45, 1.2, 0.9, "silver")
    u, v = at["OPTO"]
    k.at(u, v).box(4.2, 5.2, 2.4, "chip", z=0.1, taper=0.12, top="f_opto")
    for x in (-1.27, 1.27):
        for y in (-3.2, 3.2):
            k.box(0.6, 1.4, 0.5, "silver", x=x, y=y)
    k.at(*at["D508"]).box(1.7, 2.8, 1.0, "chip", taper=0.1)
    k.box(0.5, 4.0, 0.3, "silver")


def plugs(k):
    at = lay.AT
    u, v = at["CNPC"]  # two rows of springs for the edge of the cage's board
    k.at(u, v).box(6.6, 50.6, 6.6, "cream")
    k.box(3.2, 57.0, 4.2, "cream", taper=0.3)
    for s in (-1, 1):
        for y0, ln in ((-13.4, 23.2), (12.8, 24.4)):
            k.box(0.9, ln, 0.06, "goldpin", x=s * 2.0, y=y0, z=6.6)
        for i in range(64):
            k.box(0.9, 0.3, 0.5, "tin", x=s * 3.7, y=-24.6 + 0.78 * i)
    for i in range(18):
        if abs(i - 8.5) > 1:
            k.box(1.0, 0.8, 0.05, "creamlow", y=-23.4 + 2.75 * i, z=6.6)
    u, v = at["CNFLEX"]
    k.at(u, v).box(6.0, 14.6, 2.7, "cream", taper=0.15)
    k.box(2.2, 15.8, 1.9, "cream", x=-2.6)
    for i in range(10):
        k.box(3.0, 0.45, 0.35, "tin", x=4.2, y=-5.4 + 1.2 * i)
    u, v = at["CNLOOM"]
    k.at(u, v).box(5.4, 11.4, 3.2, "cream", taper=0.15)
    for i in range(7):
        k.box(1.2, 0.5, 0.3, "tin", x=-3.2, y=-3.9 + 1.3 * i)
        k.box(0.1, 0.9, 1.1, "black", x=2.72, y=-3.9 + 1.3 * i, z=1.0)
    for n, w, d, h in (("SPK_PLUG", 3.6, 5.4, 5.0), ("TEL_PLUG", 4.2, 5.4, 6.0)):
        k.at(*at[n]).box(w, d, h, "white", taper=0.1)
        k.box(w - 1.0, d - 1.4, 0.05, "creamlow", z=h)
    k.at(*at["FERRITE"]).box(3.2, 3.8, 2.4, "ferrite", taper=0.1)
    k.at(*at["CHIPCAP"]).box(3.0, 4.0, 2.4, "ferrite", taper=0.1)
    # the Magic Bus port on the right-hand wall
    u, v = at["BUS"]
    for i in range(14):
        k.at(u - 3.6, v - 4.9 + 0.76 * i).box(3.6, 0.36, 0.4, "tin", z=0.1)
    k.at(u + 2.4, v)
    w, d = 9.6, 11.6
    for y in (-1, 1):
        k.box(w, 0.4, 5.2, "steel", y=y * d / 2, z=0.1)
    k.box(w, d - 1.8, 0.4, "steel", z=6.6)
    for s in (-1, 1):
        q = k._add([(-w / 2, s * d / 2, 5.3), (w / 2, s * d / 2, 5.3), (w / 2, s * (d / 2 - 1.1), 7.0), (-w / 2, s * (d / 2 - 1.1), 7.0)])
        k.poly([q, q + 1, q + 2, q + 3] if s < 0 else [q + 3, q + 2, q + 1, q], "steel")
    k.box(w - 2, d - 3.6, 3.4, "socket", x=-1, z=1.9)
    for i in range(7):
        k.box(0.1, 0.45, 1.4, "gold", x=w / 2 - 1.95, y=-2.9 + 0.97 * i, z=2.9)


def rear_wall(k):
    """What looks out through the rear wall: power, headphones, the telephone jack on its leads, the light switch; and the reset button."""
    at = lay.AT
    k.at(56.0, 8.0).box(10.6, 11.4, 10.4, "plastic", taper=0.2)
    k.box(5.0, 3.0, 4.6, "plastichi", x=2.4, y=7.0, taper=0.1)
    k.at(56.0, 0, 15.5 + BACK).tube([(4.6, 0.6), (4.6, 2.6)], "plastic", "y", 24)
    k.at(68.2, 9.6).box(5.6, 13.0, 6.2, "plastic", taper=0.2)
    k.box(1.4, 4.0, 1.0, "tin", y=8.4)
    k.at(68.2, 0, 14.1 + BACK).tube([(2.9, 0.6), (2.9, 3.4)], "plastic", "y", 20)
    for s, y in ((-1, 6), (1, 2.5), (1, 12)):
        k.at(68.2 + s * 3.2, y).box(1.0, 1.6, 0.8, "solder")
    k.at(170.0, 4.6, 2.2).box(8.6, 4.8, 5.4, "silver", taper=0.1)
    k.at(*at["RESET"]).box(4.0, 5.4, 2.6, "cream", taper=0.1)
    k.box(2.6, 3.0, 0.5, "steel", z=2.6)
    k.box(1.4, 1.2, 0.05, "black", z=3.12)
    for x in (-2.6, 2.6):
        for y in (-1.6, 1.6):
            k.box(1.4, 0.8, 0.25, "silver", x=x, y=y)
    u, v = at["IRDA"]
    k.at(u, v).box(12.6, 4.6, 4.4, "plastic", taper=0.25)
    for x in (-4.6, -1.5, 1.5, 4.6):
        k.box(0.9, 2.6, 0.3, "silver", x=x, y=2.8)
        k.at(u + x * 0.75, v + 0.6, 4.35).tube([(1.2, 0), (0.7, 0.35)], "plastic", "z", 10)
        k.at(u, v)
    k.at(*at["OSC"]).box(11.0, 4.2, 2.6, "chip", z=0.1, taper=0.15)
    for x in (-4.4, 4.4):
        for y in (-2.6, 2.6):
            k.box(1.2, 1.2, 0.3, "silver", x=x, y=y)
    # telephone jack: a black box behind the wall, its leads through a sleeve to the white plug
    k.at(152.2, 6.0, 0.6).box(19.4, 7.4, 11.6, "plastic", taper=0.2)
    k.box(17, 1.2, 10, "plastichi", y=-3.4, z=0.8)
    u, v = at["TEL_PLUG"]
    k.at(154.0, 13.6, 4.6, 25).tube([(1.4, -6.6), (3.2, -5.2), (3.4, 0), (3.2, 5.2), (1.4, 6.6)], "sleeve", "x", 16)
    for s, col in ((-0.7, "wirered"), (0.7, "wireblack")):
        k.at().wire([(u + s, v + 0.6, 5.8), (u + s, v + 2.6, 7.4), (u - 1.5, v + 5.6 + s, 7.6), (160.6, 16.6 + s, 5.0)], 0.6, col, 7)
        k.wire([(148.2, 11.0 + s, 4.6), (145.0, 10.8 + s, 5.4), (143.0, 10.4, 7 + s), (143.2, 9.4, 8 + s)], 0.6, col, 7)


def board(m, uv, rects):
    k = Rear(uv, rects)
    smalls(k, lay.SMALL)
    sops(k, lay.SOP)
    for q in lay.CANS:
        can(k, *q)
    for u, v, lying in lay.DIODES:
        k.at(u, v, 0, 0 if lying else 90).box(4.6, 3.6, 2.2, "chip", z=0.1, taper=0.2, top="f_diode")
        for s in (-1, 1):
            k.box(1.3, 2.2, 1.0, "silver", x=s * 2.7, taper=0.05)
    power_parts(k)
    plugs(k)
    for u, v in lay.LUGS:
        k.at(u, v).tube([(2.1, 0.0), (2.1, 0.7), (1.7, 1.1)], "screwblack", "z", 16)
        for w, d in ((2.2, 0.45), (0.45, 2.2)):
            k.box(w, d, 0.05, "black", z=1.1)
    f = Front(uv, rects)
    smalls(f, lay.FRONT_SMALL)
    sops(f, lay.FRONT_SOP)
    at = lay.FRONT_AT
    quad_chip(f, *at["UCB"], 12, 0.5, 7, 1.5, "f_ucb", 1.0)
    for n in ("DRAM_1", "DRAM_2"):
        flat_chip(f, *at[n], 22, 20.9, 11.6, "f_dram", 3)
    a, v = at["CNTB"]
    f.at(a, v).box(4.6, 15.6, 1.9, "cream", taper=0.1)
    f.box(1.6, 14.0, 1.0, "cream", x=2.8)
    for i in range(8):
        f.box(2.8, 0.4, 0.3, "tin", x=4.4, y=-4.6 + 1.3 * i)
    a, v = at["CNLCD"]
    f.at(a, v).box(5.2, 36.6, 2.0, "cream", x=-1.4, taper=0.1)
    f.box(2.2, 33.4, 1.2, "cream", x=1.6)
    for i in range(40):
        f.box(2.4, 0.32, 0.3, "tin", x=3.6, y=-15.6 + 0.8 * i)
    for a, v in lay.CAGE_SCREWS:
        f.at(a, v).tube([(2.4, 0.0), (2.4, 0.4), (1.9, 0.45), (1.9, 1.0), (1.5, 1.5)], "brass", "z", 16)
        for w, d in ((2.0, 0.4), (0.4, 2.0)):
            f.box(w, d, 0.05, "black", z=1.5)
    for a, v in ((6.0, 95.9), (6.0, 85.7), (3.4, 3.6), (66.6, 10.8), (78.6, 10.8)):
        f.at(a, v).tube([(1.3, 0), (0.9, 0.5), (0.3, 0.7)], "solder", "z", 10)
    return [slab(m, uv, rects), k.make("bits_rear", m["bits"]), f.make("bits_front", m["bits"])]


def jacks(m, uv, rects):
    k = Rear(uv, rects)
    rear_wall(k)
    return [k.make("bits_jacks", m["bits"])]


def processor(m, uv, rects):
    k = Rear(uv, rects)
    quad_chip(k, *lay.AT["CPU"], 52, 0.5, 28, 3.4, "f_cpu")
    return [k.make("bits_cpu", m["bits"])]


def roms(m, uv, rects):
    k = Rear(uv, rects)
    for n, f in (("ROM_H", "f_romh"), ("ROM_L", "f_roml")):
        flat_chip(k, *lay.AT[n], 22, 18.2, 10, f)
    return [k.make("bits_roms", m["bits"])]


def glaciers(m, uv, rects):
    f = Front(uv, rects)
    for n in ("GLACIER_1", "GLACIER_2"):
        quad_chip(f, *lay.FRONT_AT[n], 32, 0.4, 14, 1.5, "f_glacier", 1.0)
    return [f.make("bits_glacier", m["bits"])]


def film(m):
    """A sheet that lies over the processor and sags a little between its edges."""
    pts = [Vector((u, -v, BACK - 3.9)) for u, v in lay.FILM]
    top = [p - Vector((0, 0, 0.14)) for p in pts]
    return [geo.loft("film", [top, pts], m["film"])]


# --- card cage -------------------------------------------------------------


def cage(m, uv, rects):
    u0, u1, v0, v1 = CAGE
    lo, hi = -27.3, BACK - 1.1
    k = Kit(uv, rects)
    y0, y1 = -v1, -v0
    for y, w in ((y0 + 2.4, 4.8), (y1 - 2.4, 4.8)):  # the two rails with their grooves
        s = 1 if y < -50 else -1
        k.at((u0 + u1) / 2, y).box(u1 - u0, 1.6, hi - lo, "plastic", y=-s * 1.6, z=lo, floor=True)
        for z in (lo, -21.4, -15.6, hi - 1.0):
            k.box(u1 - u0, w, 1.0, "plastic", z=z if z != -15.6 else -15.5, floor=True)
        for x in (-34, -14, 8, 30):
            k.box(8, 0.8, 2.0, "plastichi", x=x, y=-s * 2.6, z=-24, floor=True)
        for x in (-14.5, 24.6):  # bright washers and nuts of the long screws
            k.at((u0 + u1) / 2 + x, y, lo - 0.4).box(4.4, 2.8, 0.5, "tin", floor=True)
            k.tube([(1.1, -0.5), (1.1, 0.1)], "gold", "z", 6)
    k.at(170.0, -50.3).box(13.5, 62, 1.2, "plastic", z=hi - 1.2, floor=True)
    # contact block: pins to the small boards, plate with the earthing springs
    k.at(99.6, -50.3).box(6.4, 56.4, hi - lo - 1.4, "plastichi", z=lo + 0.8, floor=True)
    k.at(108.4, -50.3).box(11.6, 58.4, 0.4, "bronze", z=hi - 0.9, floor=True)
    for i in range(8):
        k.box(3.0, 2.8, 0.1, "gold", x=1.0, y=-20.6 + 5.6 * i + (3 if i > 3 else 0), z=hi - 0.5)
    for row, z in enumerate((-25.0, -23.6, -19.2, -17.8)):
        for i in range(34):
            k.at(94.4 - 0.5 * (row % 2), -50.3 - 21.0 + 1.27 * i, z).box(4.6, 0.4, 0.35, "tin", floor=True)
    for u, z0 in ((91.8, lo + 0.4), (89.2, lo + 1.6)):
        k.at(u, -51.5).box(0.9, 52.6, hi - z0 - 0.4, "pcb", z=z0, floor=True)
        for i in range(40):
            k.box(0.5, 0.45, 1.0, "tin", x=-0.6, y=-24.5 + 1.25 * i, z=z0 + 1.0, floor=True)
    k.at(89.2, -51.5).box(1.1, 50.0, 3.0, "goldpin", z=hi - 1.4, floor=True)
    # rods from the eject buttons
    for z in (-24.6, -18.6):
        k.at().wire([(108, y1 + 0.9, z), (184 - 8.6, y1 + 0.9, z)], 0.6, "steel", 8)
    out = [k.make("bits_cage", m["bits"])]
    # ejector levers: two bent steel plates over the contact block, outlines from the photo
    z = lo - 0.1
    plates = (
        ([(99.4, -83.0), (109.0, -83.0), (109.4, -76.0), (112.4, -74.6), (112.4, -28.2), (107.0, -28.0), (106.6, -46.0), (104.0, -58.0), (103.0, -71.0), (99.6, -80.0)], z),
        ([(98.4, -45.0), (99.6, -58.6), (103.2, -58.6), (104.4, -47.0), (107.6, -45.0), (107.4, -33.0), (105.8, -16.6), (101.8, -16.6), (99.0, -33.0), (95.2, -38.4)], z - 0.75),
    )
    for pts, q in plates:
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, [*pts[1:], pts[0]], strict=True))
        out.append(geo.prism("lever", pts if area > 0 else pts[::-1], "z", q - 0.55, q, m["steel"], 0.12, 1))
    for x, y in ((98.2, -42.2), (102.4, -65.0)):
        out.append(rod("rivet", "z", z - 1.9, z - 0.4, (x, y), 1.5, m["plastic"], 16, 0.2))
    return out


def blank(m, slot, flap):
    """Dummy card that keeps the dust out; its grip is the flap seen from outside."""
    lo, hi = CARDS[slot]
    x0, x1 = 113.6, 182.2 - 0.6 * slot
    out = [block("blank", (x0, -79.8, lo + 1.0), (x1, -26.4, hi - 1.0), m["plasticgloss"], 0.3, 1)]
    for y in (-79.8, -27.6):
        out.append(block("blank", (x0, y, lo + 0.4), (x1 - 1, y + 1.2, hi - 0.4), m["plastic"], 0.2, 1))
    out.append(block("blank", (x1 - 2.0, -82.0, lo + 0.5), (x1 - 0.3, -28.0, hi - 0.4), m["plastic"], 0.2, 1))
    return [*out, *flap]


# --- battery end -----------------------------------------------------------


def holder(m, uv, rects):
    """Black frame that holds both batteries and the speaker."""
    p, z1 = m["plastic"], -30.4
    out = [
        block("holder", (4.0, -77.6, -10.9), (44.9, -4.2, -9.9), p),
        block("holder", (43.8, -107.0, z1), (44.9, -4.2, -9.9), p),
        block("holder", (6.4, -77.8, z1), (44.9, -76.6, -9.9), p),
        block("holder", (4.0, -107.0, -13.9), (44.9, -89.6, -12.9), p),
        block("holder", (6.4, -90.4, z1), (44.9, -89.4, -9.9), p),
        block("holder", (4.0, -90.4, -18.0), (9.6, -76.6, -16.6), p),
        *(block("holder", (x, -4.4, -10.9), (x + 0.8, -2.6, -6.0), p) for x in (14.6, 24.0)),
    ]
    k = Kit(uv, rects)
    x, y = 22.0, -98.3
    k.at(x, y, -13.93, 0, 180, 0).label("t_cr", 26, 9)
    for dx, dy in ((0, -20), (14, -36), (14, -60)):
        k.at(18 + dx * 0.6, dy - 8, -10.93, 0, 180).tube([(0.9, -0.02), (0.9, 0.03)], "black", "z", 12)
    k.at(16.6, -45, -10.9, 0, 180).tube([(2.0, 0), (2.0, 0.5), (1.6, 0.8)], "screwblack", "z", 14)
    # the spring of the backup cell and the two gold springs of the battery
    pts = [(43.4 - 6.0 * i / 60, CELL[1] + (2.0 + 4.6 * (1 - i / 60)) * math.cos(i * math.pi / 6), CELL[2] + (2.0 + 4.6 * (1 - i / 60)) * math.sin(i * math.pi / 6)) for i in range(61)]
    k.at().wire(pts, 0.42, "steel", 6)
    k.box(0.4, 9, 9, "steel", x=5.6, y=CELL[1], z=CELL[2] - 4.5, floor=True)
    for x in (11.0, 38.0):
        k.at().wire([(x, -76.4, -16.0), (x, -75.9, -21.0), (x, -75.5, -23.0), (x, -76.2, -25.6)], 0.55, "gold", 6)
    return [*out, k.make("bits_holder", m["bits"])]


def speaker(m, uv, rects):
    x, y, r = SPEAKER
    k = Kit(uv, rects)
    k.at(x, y, -8.6).tube([(5.6, -0.6), (6.0, 0.0), (6.0, 2.2), (r, 2.6), (r, 5.0), (r - 1.0, 5.1)], "steel", "z", 32)
    k.tube([(r - 1.0, 5.12), (4.4, 4.6), (4.3, 5.0), (0.3, 5.3)], "cone", "z", 32)
    for s in (-1, 1):
        k.box(2.4, 1.6, 0.5, "solder", x=s * 2.2, y=9.4, z=2.0, floor=True)
    return [k.make("bits_speaker", m["bits"])]


def control_board(m, uv, rects):
    """Strip along the left end: contrast, power switch, microphone and the left OPTION button. Only its plug shows in the photo: ESTIMATE."""
    k = Kit(uv, rects)
    k.at(21.4, -44.6).box(37.6, 72.0, 1.0, "pcb", z=-9.0, floor=True)
    k.at(37.4, -72.6).box(7.6, 4.0, 2.4, "cream", z=-8.0)
    k.at(10.0, -29.3).box(8.4, 8.4, 1.6, "chip", z=-8.0)
    k.tube([(2.4, -6.4), (2.4, -3.0)], "white", "z", 14)
    k.at(6.0, -50.4).box(4.6, 14.0, 2.6, "tin", z=-8.0)
    k.at(34.8, -28.9).box(6.0, 6.0, 1.8, "tin", z=-8.0)
    k.tube([(1.7, -6.2), (1.7, -5.4)], "black", "z", 14)
    k.at(34.8, -11.4).tube([(3.0, -8.0), (3.0, -5.6), (2.6, -5.4)], "tin", "z", 18)
    for i, (x, y) in enumerate(((22, -40), (26, -52), (18, -60), (28, -62), (22, -24), (14, -66), (30, -44))):
        k.at(x, y, -8.0, 90 * (i % 2)).box(1.4, 1.2, 0.8, "cap")
        for s in (-1, 1):
            k.box(0.4, 1.2, 0.84, "silver", x=s * 0.9)
    return [k.make("bits_control", m["bits"])]


def pack(m):
    """The camcorder battery: 7.2 V, two cells under a black skin with a groove for the guide."""
    x0, x1, y0, y1, z0, z1 = PACK
    ob = block("pack", (x0, y0, z0), (x1, y1, z1), m["plastic"], 1.6, 3)
    geo.cut(ob, [block("c", (x0 - 1, y0 - 1, -20.4), (x0 + 1.0, y1 - 18, -18.4), None), block("c", (x1 - 1.0, y0 - 1, -20.4), (x1 + 1, y1 - 18, -18.4), None)])
    out = [ob, block("pack", (x0 + 13, y1 - 0.2, -24.0), (x0 + 24, y1 + 1.4, -18.0), m["plastic"], 0.4, 2)]
    for x in (11.0, 38.0):
        out.append(block("steel_pack", (x - 1.2, y0 - 0.06, -25.0), (x + 1.2, y0 + 0.5, -18.0), m["steel"]))
    return out


def cell(m, uv, rects):
    x, y, z, r, ln = CELL
    k = Kit(uv, rects)
    k.at(x, y, z, 180)
    h = ln / 2
    k.tube([(r - 0.8, -h + 0.0), (r, -h + 0.6), (r, h - 0.8), (r - 0.6, h)], "cell", "x", 32, "cr123")
    k.tube([(3.2, h), (3.2, h + 0.9), (2.8, h + 1.1)], "cellsteel", "x", 20)
    return [k.make("bits_cell", m["bits"])]


# --- display ---------------------------------------------------------------


def display(m, uv, rects):
    """LCD module with its touch glass; the outline, 118 x 86 mm, and the back are ESTIMATE."""
    x, y, z = case.PICTURE
    k = Kit(uv, rects)
    w, d = 118.0, 86.0
    lo, hi = -6.7, z - 0.06
    k.at(x, y)
    rw, rd = case.RASTER[0] / 2 + 1.0, case.RASTER[1] / 2 + 1.0
    k.box(w, d, hi - lo - 0.4, "lcdframe", z=lo, floor=True)
    for s in (-1, 1):  # bezel round the glass
        k.box(w / 2 - rw, d, 0.4, "lcdframe", x=s * (w / 2 + rw) / 2, z=hi - 0.4)
        k.box(2 * rw, d / 2 - rd, 0.4, "lcdframe", y=s * (d / 2 + rd) / 2, z=hi - 0.4)
    k.box(w - 8, d - 8, 0.15, "lcdback", z=lo - 0.15, floor=True)
    k.box(18, 60, 0.7, "pcb", x=44, z=lo - 0.7, floor=True)
    for i in range(8):
        k.box(3.2, 5.6, 0.5, "chip", x=44, y=-26 + 7.4 * i, z=lo - 1.1, floor=True)
    # the ribbon to the main board and the lead of the touch glass
    x0 = x + w / 2 - 3.0
    pts = [(x0, lo - 0.75), (x0 + 5.0, lo - 1.1), (x0 + 8.4, lo - 1.0)]
    for y0, ln, face in ((-31.5, 26.0, "flex"), (-72.2, 8.0, None)):
        for (a, p), (b, q) in zip(pts, pts[1:], strict=False):
            for side in (0, 0.12):
                j = k.at()._add([(a, y0 - ln / 2, p + side), (a, y0 + ln / 2, p + side), (b, y0 + ln / 2, q + side), (b, y0 - ln / 2, q + side)])
                k.poly([j, j + 1, j + 2, j + 3] if side == 0 else [j + 3, j + 2, j + 1, j], "flex" if face else "flexgrey")
    return [k.make("bits_display", m["bits"])]
