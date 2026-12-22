"""Sockets and controls round the tray of the Commodore Plus/4, and the video lead. Each wall has its own upright
frame: x as the wall runs, y out of it, z up from the tray's underside; `Wall.fix` leans it and puts it in place.
Sources: plus4.sources.md. What stands for the board behind the openings is named fill_<what>."""

import math

import commodore as cbm
import geo
from parts import mark, wide

from machines.plus4_case import flat

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

BACK = (-1, 0, 0)  # to the right for someone facing the wall


class Wall:
    def __init__(self, at, lean, turn):
        self.at, self.lean, self.turn = at, lean, turn

    def fix(self, obs):
        for o in obs:
            geo.move(o, (0, 0, 0), (-self.lean, 0, 0))
            geo.move(o, self.at, (0, 0, self.turn))
        return obs


REAR = Wall((0, 191.95, 0), 6.75, 0)
RIGHT = Wall((145.25, 0, 0), 9.65, -90)  # x runs to the front: x = -y of the case
LEFT = Wall((-145.25, 0, 0), 9.65, 90)  # x runs to the rear


def ring(x, z, r, y, n=24):
    return geo.xz([(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)], y)


def bed(x0, x1, z0, z1, d):
    """Cutter for a shallow sunk field with round corners."""
    return geo.prism("bed", geo.rrect(x1 - x0, z1 - z0, 0.9, 2, (x0 + x1) / 2, (z0 + z1) / 2), "y", -d, 4, None)


def hole(x, z, r, d=0.0):
    """Cutter for a round opening, `d` wider at its mouth."""
    return geo.loft("hole", [ring(x, z, q, y, 28) for q, y in ((r, -9), (r, -2.0), (r + d, -0.75), (r + d, 5))], None)


def slot(x0, x1, z0, z1, deep=-9):
    return geo.prism("slot", geo.rrect(x1 - x0, z1 - z0, 0.6, 1, (x0 + x1) / 2, (z0 + z1) / 2), "y", deep, 5, None)


# mini-DIN pins as seen from outside, key way up
MINI = {8: [(-1.75, 1.6), (0, 1.6), (1.75, 1.6), (-2.1, -0.15), (0, -0.15), (2.1, -0.15), (-0.75, -1.95), (0.75, -1.95)],
        7: [(-2.1, 1.75), (0, 1.75), (2.1, 1.75), (-2.1, -0.2), (2.1, -0.2), (-0.9, -1.95), (0.9, -1.95)]}  # fmt: skip


def mini_din(m, x, z, pins):
    """Mini-DIN socket: metal ring in a black body, square pin holes, key block and notches."""

    def turned(what, prof, mat, cap=False):
        return geo.loft(what, [ring(x, z, r, y) for r, y in prof], m[mat], False, cap)

    out = [turned("body", ((6.9, -4), (6.9, -2.2), (4.9, -2.2)), "black"),
           turned("shell", ((4.8, -3), (4.8, -0.3), (4.5, -0.3), (4.5, -1.3)), "steel"),
           turned("gap", ((4.5, -1.3), (4.4, -5), (3.75, -5)), "void"),
           turned("core", ((3.75, -5), (3.75, -1.1), (3.6, -0.9)), "socket", True)]  # fmt: skip
    v, f = [], []

    def flat(cx, cz, w, h):
        f.append(list(range(len(v), len(v) + 4)))
        v.extend((x - cx - a * w / 2, -0.86, z + cz + b * h / 2) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)))

    for a, b in MINI[pins]:
        flat(a, b, 0.95, 1.05)
    if pins == 7:
        flat(0, -0.3, 1.9, 1.3)
    flat(0, 3.5, 1.7, 1.1)
    for s in (-1, 1):
        c, q = (s * 0.79, -0.61), (0.61, s * 0.79)  # a bite out of the rim, square to it
        f.append(list(range(len(v), len(v) + 4)))
        v.extend((x - r * c[0] - t * q[0], -0.86, z + r * c[1] + t * q[1]) for r, t in ((2.95, -0.6 * s), (2.95, 0.6 * s), (3.9, 0.6 * s), (3.9, -0.6 * s)))
    me = bpy.data.meshes.new("pins")
    me.from_pydata(v, [], f)
    me.materials.append(m["void"])
    ob = bpy.data.objects.new("pins", me)
    bpy.context.collection.objects.link(ob)
    return [*out, ob]


def power_din(m, x, z):
    """7-pin DIN in a square body."""
    way = [(math.cos(math.tau * i / 32), math.sin(math.tau * i / 32)) for i in range(32)]
    rnd = [(x + 7.3 * c, z + 7.3 * s) for c, s in way]
    sq = [(x + c * r, z + s * r) for c, s in way for r in [min(8.65 / max(abs(c), abs(s)), 11.9)]]
    return [geo.loft("sq", [geo.xz(sq, -7), geo.xz(sq, -1.4), geo.xz(rnd, -1.4)], m["socket"], False, False), *cbm.din(m, (x, -1.4, z), "y", 7)]


def name(m, arts, s, x, z, h=1.9):
    return mark(m, arts, s, h * 1.5, (x, -0.45, z), BACK)


def rear(m, arts, ob):
    """Cut the rear wall of the tray `ob`; returns the sockets and the moulded names."""
    k, out, fix = m["case"], [], REAR.fix

    def cut(*tools):
        for t in tools:
            geo.cut(ob, fix([t]), k)

    # sunk fields: the socket's, and under it the name's own, a ridge between them
    for x0, x1, top, s, at in ((115.6, 135.0, 26.0, "POWER", 125.2), (89.4, 108.8, 26.0, "SERIAL", 99), (69.9, 86.0, 21.4, "CASSETTE", 78),
                               (-108.6, -78.3, 21.4, None, 0), (-138.2, -118, 26.0, "VIDEO", -127.7)):  # fmt: skip
        cut(bed(x0, x1, 7.4, top, 0.8), bed(x0, x1, 3.6, 6.9, 0.5))
        if s:
            out.append(name(m, arts, s, at, 5.25))
    out += [name(m, arts, "JOY 0", -85.6, 5.25), name(m, arts, "JOY 1", -101.4, 5.25)]
    cut(slot(125.2 - 8.7, 125.2 + 8.7, 17 - 8.7, 17 + 8.7))
    out += power_din(m, 125.2, 17)
    for x, z, n in ((99, 17.2, 6), (-127.7, 17.2, 8)):
        cut(hole(x, z, 8.7, 0.6))
        out += cbm.din(m, (x, -1.6, z), "y", n, 8.65)
    for x, n in ((78, 7), (-85.6, 8), (-101.4, 8)):
        cut(hole(x, 14.2, 6.2, 0.9))
        out += mini_din(m, x, 14.2, n)
    # user port: the bare edge of the board above a sill that hangs below the tray
    cut(slot(-3.5, 66.3, 1.2, 20.6, -14))
    out.append(geo.box("sill", (70.6, 18.5, 3.6), (31.4, -9, -2.6), k, 0.4, 1))
    out.append(geo.move(name(m, arts, "USER PORT", 31.4, 22.6), (0, 0.5, 0)))
    out += user_edge(m)
    # memory expansion
    cut(slot(-71, -9.2, 7.0, 26.4, -14), bed(-71, -9.2, 3.4, 6.7, 0.5))
    out.append(name(m, arts, "MEMORY EXPANSION", -40, 5.0))
    y = -23.0  # deep enough for the nose of the 1551's plug
    out.append(geo.box("fill_socket", (52, 9, 9.6), (-40, y - 4.6, 10.4), m["black"], 0.3, 1))
    edge = wide(flat(m), arts, "edge50", 48.4, (-40, y - 0.04, 15.2), BACK)
    edge.name = "fill_edge50"
    out.append(edge)
    out.append(geo.box("fill_board2", (60, 14, 1.6), (-40, y - 5, 8.7), m["pcb"], 0))
    out.append(geo.box("fill_floor2", (61.6, 27, 1), (-40, -15, 5.7), m["dark"], 0))
    for sx in (-1, 1):  # ends of the metal shield round the socket
        out.append(geo.box("fill_shield", (0.8, 20, 13), (-40 + sx * 30.4, -14, 10), m["zinc"], 0))
    fix(out)
    out.append(geo.box("fill_back", (270, 1, 17), (0, 157.5, 3.4), m["black"], 0))
    return out


def user_edge(m):
    """Board edge with 12 gold fingers a side, in tongues of 2, 8 and 2."""
    out, z, p, x0 = [], 10.2, 3.96, 31.4
    pts = [(x0 + 34, -16), (x0 - 34, -16), (x0 - 34, -8)]
    for a, b in ((-6, -4.1), (-3.9, 3.9), (4.1, 6)):
        lo, hi = x0 + a * p, x0 + b * p
        pts += [(lo, -8), (lo, -3.2), (lo + 0.7, -2.6), (hi - 0.7, -2.6), (hi, -3.2), (hi, -8)]
    pts.append((x0 + 34, -8))
    out.append(geo.prism("fill_edge", pts, "z", z, z + 1.6, m["pcb"]))
    for i in range(12):
        cx = x0 + (i - 5.5) * p
        for zz, up in ((z + 1.63, 1), (z - 0.03, -1)):
            out.append(geo.face("fill_finger", [Vector((cx + a * 0.75, b, zz)) for a, b in ((-1, -11), (1, -11), (1, -2.9), (-1, -2.9))], (0, 0, up), m["gold"]))
    out.append(geo.box("fill_floor", (69, 13, 0.6), (x0, -9, 1.3), m["dark"], 0))
    return out


def sides(m, arts, ob):
    """RESET and the power switch on the right, RF and its channel switch on the left."""
    k, a, b = m["case"], [], []
    for t in (bed(-137.6, -126.4, 6.9, 19.0, 0.7), bed(-137.6, -126.4, 3.2, 6.4, 0.5), bed(-158.6, -141.8, 6.9, 22.0, 0.7), bed(-158.6, -141.8, 3.2, 6.4, 0.5),
              slot(-136.6, -127.4, 8.6, 18.0), slot(-156.7, -143.4, 7.9, 21.2)):  # fmt: skip
        geo.cut(ob, RIGHT.fix([t]), k)
    a.append(geo.box("knob", (4.3, 7, 4.6), (-132, -3.4, 9.2), m["cream"], 0.4, 2))
    a.append(geo.box("fill_reset", (10.4, 1, 11), (-132, -7, 8), m["black"], 0))
    # rocker, OFF end pressed; (x, y) seen from above
    rock = [(-156.0, -6), (-156.0, 0.9), (-150, -1.6), (-144.1, -0.4), (-144.1, -6)]
    a.append(geo.prism("rocker", rock, "z", 8.6, 20.5, m["black"], 0.3, 2))
    a.append(geo.box("fill_switch", (14.4, 1, 14.4), (-150, -7, 7.6), m["black"], 0))
    a += [name(m, arts, "RESET", -132, 4.8), name(m, arts, "ON", -154.6, 4.8), name(m, arts, "OFF", -146.0, 4.8)]
    for t in (bed(131, 158, 6.9, 22.5, 0.7), bed(131, 158, 3.2, 6.4, 0.5), hole(150.6, 15.2, 6.6), slot(132.0, 140.8, 12.4, 19.6)):
        geo.cut(ob, LEFT.fix([t]), k)
    prof = ((4.3, -7), (4.3, -0.3), (4.0, 0), (3.6, 0), (3.5, -0.5))
    b.append(geo.loft("rf", [ring(150.6, 15.2, r, y) for r, y in prof], m["steel"], False, False))
    b.append(geo.cylinder("rfcore", 3.55, -6, -0.5, "y", m["rfcore"], (150.6, 15.2), 20))
    b.append(geo.cylinder("rfhole", 1.6, -6, -0.45, "y", m["void"], (150.6, 15.2), 12))
    b.append(geo.box("fill_rf", (28, 1, 15.5), (145, -6.6, 7), m["black"], 0))
    b.append(geo.box("hl", (4.2, 4.6, 5.6), (134.6, -3.6, 13.2), m["socket"], 0.3, 1))
    b += [name(m, arts, "RF", 150.6, 4.8), name(m, arts, "H-L", 136.4, 4.8)]
    return RIGHT.fix(a) + LEFT.fix(b)


def video_lead(m, pc, mon):
    """From VIDEO to the three phono sockets on the back of the 1702. `pc`, `mon`: places on the desk."""
    p = cbm.din_plug(m, 0, 0, 0)
    for o in p:  # the socket's face leans back a little; the plug follows it
        geo.move(o, (0, -4.1, 17.2))
        geo.move(o, (0, 0, 0), (-REAR.lean, 0, 0))
        geo.move(o, (pc[0] - 127.7, pc[1] + REAR.at[1], pc[2]))
    ax, ay, az, q = pc[0] - 127.7, pc[1] + REAR.at[1], pc[2], math.radians(REAR.lean)

    def out(d):
        d -= 4.1
        return (ax, ay + d * math.cos(q) + 17.2 * math.sin(q), az + 17.2 * math.cos(q) - d * math.sin(q))

    mx, my, side = mon[0] + 137, mon[1] + 373.5, mon[0] - 212
    mid = (mon[0] - 40, my + 92, 6)
    p.append(geo.tube("av", [out(32), out(46), (ax - 8, ay + 66, 4), (ax - 45, ay + 104, 2.8), (side, mon[1] + 40, 2.8), (side, mon[1] + 200, 2.8), (side + 6, my - 10, 2.8),
                             (side + 50, my + 78, 2.8), (mon[0] - 110, my + 100, 2.8), mid], 2.6, m["cable"], 7, 5))  # fmt: skip
    for px, z, c in ((1.6, 264, "white"), (18.3, 228, "yellow"), (-15.1, 228, "red")):
        x, z = mx + px, z + 7
        p.append(geo.loft("phono", [ring(x, z, r, my + d, 14) for r, d in ((4.9, 1.6), (5.3, 2.2), (5.3, 14), (4.2, 18), (3.0, 24), (2.6, 30))], m["cable"]))
        p.append(geo.loft("band", [ring(x, z, 5.45, my + d, 14) for d in (4, 6.5)], m[c], False, False))
        p.append(geo.tube("lead", [mid, (mid[0] + 50, mid[1] + 4, 10), (x - 40, my + 96, 90), (x - 6, my + 66, z - 34), (x, my + 40, z - 2), (x, my + 22, z)], 1.7, m["cable"], 6, 4))
    return p
