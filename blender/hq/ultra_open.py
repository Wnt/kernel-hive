"""The inside of the Sun Ultra 20, part by part, for the machine that opens.

SCALED    everything seen from the open side: Sun's straight-on photo Ultra20_leftopen_zoom.jpg
          (1.68 px a mm at the motherboard, 1.73 at the drives), checked against the board's
          ATX size of 244 x 305 mm and the rear openings in ultra.py.
MEASURED  standard sizes: 3.5-inch drive 147 x 101.6 x 25.4, 5.25-inch drive 146 x 41.3,
          DIMM 133.35 x 30.5, 92 mm fan, Socket 939 package 40 x 40 mm.
ESTIMATED every depth away from the open side, wire routes, undersides, the power supply's inside.
Order of removal: user guide 819-2146, chapter 4.
"""

import math

import geo
import openable as op
import pipeline as pl
import ultra_ports as ports
import ultra
import ultra_in_art
from parts import mark
from ultra import FOOT, SLAB, B, D, F, H, W, block, mesh_sheet, px, rx, turn

CX = 88.0  # component face of the motherboard; it faces the open side, -X
XO = W / 2


def uv1(x, y):
    """Pixel of the upper board crop (100,270, four times enlarged) -> mm on the board."""
    return (x / 4 - 18) / 1.6803, (y / 4 - 18) / 1.6623


def uv2(x, y):
    """The same for the lower crop (100,540)."""
    return (x / 4 - 18) / 1.6803, (y / 4 + 252) / 1.6623


def yz(u, v):
    return 209.6 - u, 315.0 - v


def near(x, y):
    """Pixel of the drive crop (400,120, four times enlarged) -> y, z on the plane of the drive fronts."""
    return (68 - x / 4) / 1.73, 218.8 + (328 - y / 4) / 1.73


class Kit:
    def __init__(self, m, arts):
        self.m, self.arts = m, arts

    def ink(self, ob, colour):
        """Plain colour from the atlas: no draw call of its own."""
        u0, v0, u1, v1 = self.arts["in_c_" + colour][0]
        ob.data.materials.clear()
        ob.data.materials.append(self.m["ins"])
        lay = pl.layer(ob.data, "art")
        for p in ob.data.polygons:
            p.material_index = 0
        for lp in lay.data:
            lp.uv = ((u0 + u1) / 2, (v0 + v1) / 2)
        return ob

    def box(self, x0, x1, y0, y1, z0, z1, colour, r=0.0, seg=1):
        ob = block("b", x0, x1, min(z0, z1), max(z0, z1), min(y0, y1), max(y0, y1), None, r, seg)
        return self.metal(ob, colour)

    def metal(self, ob, colour):
        if colour in self.m:
            ob.data.materials.clear()
            ob.data.materials.append(self.m[colour])
            for p in ob.data.polygons:
                p.material_index = 0
            return ob
        return self.ink(ob, colour)

    def chip(self, u, v, w, h, t, colour, base=0.0, r=0.0):
        """Box on the motherboard: centre, size along and down the board, height."""
        y, z = yz(u, v)
        return self.box(CX - base - t, CX - base, y - w / 2, y + w / 2, z - h / 2, z + h / 2, colour, r)

    def can(self, u, v, r, t0, t1, colour, n=12):
        return self.metal(geo.cylinder("c", r, CX - t1, CX - t0, "x", None, yz(u, v), n), colour)

    def pic(self, name, x, y, z, w, h, right=(0, -1, 0), up=(0, 0, 1)):
        return geo.decal("p", w, h, (x, y, z), right, up, self.m["ins"], self.arts["in_" + name][0])

    def disc(self, name, x, y, z, r):
        """Round label facing the open side."""
        ob = geo.loft(
            "disc", [geo.yz([(y - r * math.cos(t), z + r * math.sin(t)) for t in turn(28)], x)], None, True, False
        )
        ob = self.ink(ob, "white")
        u0, v0, u1, v1 = self.arts["in_" + name][0]
        lay = ob.data.uv_layers["art"].data
        for lp in ob.data.loops:
            c = ob.data.vertices[lp.vertex_index].co
            lay[lp.index].uv = (u0 + (u1 - u0) * ((y - c.y) / r / 2 + 0.5), v0 + (v1 - v0) * ((c.z - z) / r / 2 + 0.5))
        return ob

    def on_board(self, name, u, v, w, h, t):
        y, z = yz(u, v)
        return self.pic(name, CX - t - 0.08, y, z, w, h)

    def wire(self, pts, r, colour, n=5, per=4):
        return self.metal(geo.tube("w", pts, r, None, n, per), colour)

    def screw(self, x, y, z, r=3.2):
        """Pan head facing the open side."""
        rings = [geo.yz([(y + q * math.cos(t), z + q * math.sin(t)) for t in turn(10)], x - d)
                 for q, d in ((r, 0), (r, 1.4), (r * 0.7, 2.1))]  # fmt: skip
        head = geo.loft("s", rings, self.m["steel"], False, True)
        return [head, self.box(x - 2.3, x - 1.9, y - r * 0.5, y + r * 0.5, z - 0.4, z + 0.4, "black"),
                self.box(x - 2.3, x - 1.9, y - 0.4, y + 0.4, z - r * 0.5, z + r * 0.5, "black")]  # fmt: skip

    def strap(self, pts, w, t, side, colour, per=5, flat=None):
        """Flat cable of width w along pts, its width along `side`, or square to the normal `flat`."""
        path = geo.tube("path", pts, 0.01, None, 4, per)  # only for its smooth centre line
        co = [v.co.copy() for v in path.data.vertices]
        geo.bpy.data.objects.remove(path)
        mid = [sum(co[i : i + 4], geo.Vector()) / 4 for i in range(0, len(co), 4)]
        s = geo.Vector(side).normalized()
        loops = []
        for i, q in enumerate(mid):
            d = (mid[min(i + 1, len(mid) - 1)] - mid[max(i - 1, 0)]).normalized()
            if flat:
                n = geo.Vector(flat)
                s = n.cross(d).normalized()
            else:
                n = d.cross(s)
                n = n.normalized() if n.length > 1e-3 else geo.Vector((1, 0, 0))
            loops.append([q + s * a * w / 2 + n * b * t / 2 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        return self.metal(geo.loft("strap", loops, None), colour)


# --- chassis -------------------------------------------------------------------


def case(k):
    m, y0 = k.m, F + SLAB + 0.7
    z0, zt = FOOT, H - 25.8
    out = [k.box(-XO + 1.2, XO - 1.2, y0, B - 1, z0, z0 + 1.2, "galv")]
    for s in (-1, 1):  # base tray's walls
        out.append(k.box(s * XO, s * (XO - 1.1), y0, B, z0, z0 + 14.8, "silver", 0.4))
    # folded top cover: a flat channel
    t = 1.2
    prof = [(-XO, zt), (-XO, H - 1.6), (-XO + 1.6, H), (XO - 1.6, H), (XO, H - 1.6), (XO, zt), (XO - t, zt),
            (XO - t, H - 2.2), (XO - 2.2, H - t), (-XO + 2.2, H - t), (-XO + t, H - 2.2), (-XO + t, zt)]  # fmt: skip
    top = geo.loft("top", [geo.xz(prof, y0), geo.xz(prof, B)], m["silver"])
    out.append(top)
    out.append(k.box(XO - 1.1, XO, y0 + 0.4, B, z0 + 15.3, H - 26.2, "silver", 0.4))
    # the motherboard tray, and the raised field in front of it
    out.append(k.box(XO - 3.2, XO - 2, y0 + 3, B - 6, 8, H - 24, "sheet"))
    field = geo.prism("f", geo.rrect(152, 300, 12, 4, -127, 178), "x", XO - 5.4, XO - 3, None)
    out.append(k.ink(field, "sheet"))
    out += [k.box(XO - 5.7, XO - 5.3, y - 6, y + 6, z - 6, z + 6, "grey") for y, z in ((-176, 134), (-176, 44))]
    # frame round the opening: top rail with its gasket, bottom rail, rear and front strips
    fx = -XO + 2.6
    out.append(k.box(fx, fx + 1, y0, B - 1.5, 399, H - 24, "silver"))
    out.append(k.box(fx, fx + 14, y0, B - 1.5, H - 24.6, H - 23.6, "silver"))
    out.append(k.box(fx, fx + 1, y0, B - 1.5, z0 + 1, 21, "silver"))
    out.append(k.box(fx, fx + 1, B - 20, B - 1.5, 21, 399, "silver"))
    out.append(k.box(fx, fx + 1, y0, y0 + 20, 21, 399, "silver"))
    out.append(k.box(fx, fx + 9, B - 20.8, B - 20, 21, 399, "silver"))
    for a, b in ((30, 180), (-150, -10)):
        out.append(k.box(fx - 0.5, fx, a, b, 400, 404.5, "gasket"))
        out.append(k.box(fx - 0.5, fx, a, b, 7, 11, "gasket"))
    for i in range(9):  # catches the side panel hooks into
        z = 46 + 40 * i
        for y in (B - 10.5, y0 + 9):
            out.append(k.box(fx - 0.15, fx, y - 3.6, y + 3.6, z - 3.4, z + 3.4, "char"))
            out.append(k.box(fx - 0.5, fx - 0.1, y - 3.6, y + 1.4, z - 2, z + 2, "silver"))
    for i in range(7):
        y = -178 + 60 * i
        out.append(k.box(fx - 0.15, fx, y - 6, y + 6, 14, 18, "char"))
        out.append(k.box(fx - 0.5, fx - 0.1, y - 6, y + 3, 14.8, 17.2, "silver"))
    out += front_sheet(k)
    out += bay(k)
    for u, v in HOLES:
        y, z = yz(u, v)
        out.append(k.metal(geo.cylinder("st", 3, CX + 1.7, XO - 3, "x", None, (y, z), 6), "gold"))
    return out


HOLES = [uv1(305, 105), uv1(1188, 103), uv1(1668, 100), uv2(160, 912), uv2(1195, 905), uv2(1677, 905), uv2(1675, 75),
         (17, 162)]  # fmt: skip


def front_sheet(k):
    """Steel front of the chassis behind the bezel, with the two bays and the air holes."""
    m, y = k.m, F + SLAB + 0.9
    sheet = block("sheet", -XO + 2.6, XO - 2.6, 8, H - 5, y, y + 1, m["silver"], 0, 1)

    def hole(x0, x1, z0, z1, r=2):
        return geo.prism("h", geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), "y", y - 5, y + 5, None)

    air = [(-78, 78, 24, 92), (-78, 78, 100, 180), (-60, 78, 190, 290)]
    geo.cut(sheet, [hole(-74, 74, 370.5, 412.5, 1), hole(-70, 74, 341, 364, 1), *(hole(*a) for a in air)])
    out = [sheet]
    for x0, x1, z0, z1 in air:
        pts = [(x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x1 + 1, z1 + 1), (x0 - 1, z1 + 1)]
        out.append(mesh_sheet("air", pts, y + 0.5, m["mesh"], 5.6))
    return out


def bay(k):
    """Bracket of the DVD drive and the front I/O board, with the wire lever that locks the drive."""
    x, yf = -76.0, F + 20
    (ya, z1), (yb, _), (_, za), (_, zb) = near(690, 95), near(1115, 0), near(0, 295), near(0, 488)
    z1 = 411.0
    pts = [(ya, za), (yb + 3, za), (yb, za - 3), (yb, zb), (yf, zb), (yf, z1), (ya, z1)]
    out = [k.metal(geo.prism("bay", pts, "x", x - 0.6, x + 0.6, None), "silver"),
           k.metal(geo.prism("bay", pts, "x", -x - 0.6, -x + 0.6, None), "silver"),
           k.box(x, -x, yf, yb, zb - 0.6, zb + 0.6, "silver"), k.box(x, -x, yf, ya, 367.6, 368.8, "silver")]  # fmt: skip
    # foot flange screwed to the tray
    out.append(k.box(75, XO - 3, yf, -100, zb - 1.2, zb, "silver"))
    w = [near(888, 230), near(888, 145), near(905, 138), near(1125, 138), near(1135, 160)]
    v = [near(1200, 160), near(1212, 138), near(1430, 138), near(1445, 150), near(1445, 230)]
    for path in (w, v):
        out.append(k.wire([(x - 2.4, a, b) for a, b in path], 1.1, "steel", 6, 3))
    (y0, z0), (y1, z2) = near(1120, 208), near(1222, 152)
    out.append(k.box(x - 5, x - 1, y1, y0, z0, z2, "lime", 1.2, 2))
    y, z = near(1275, 366)
    out.append(k.metal(geo.cylinder("knob", 5.6, x - 5.5, x - 0.5, "x", None, (y, z), 20, 0.6), "lime"))
    out += k.screw(x - 5.4, y, z, 3)
    for a, b in ((1420, 1560),):
        (p0, q0), (p1, q1) = near(a, 440), near(b, 403)
        out.append(k.box(x - 0.9, x - 0.5, p1, p0, q0, q1, "steel", 0.2))
        out.append(k.box(x - 1.1, x - 0.7, p1 + 10, p0, q0, q1, "char"))
    return out


def side_panel(k):
    """Left cover: a sheet with folded edges, the logo outside, two captive thumbscrews."""
    y0, y1, z0, z1 = F + SLAB + 1.1, B, FOOT + 15.3, H - 26.2
    pan = block("panel", -XO, -XO + 2.4, z0, z1, y0, y1, k.m["silver"], 0.8, 2)
    geo.cut(pan, [block("h", -XO + 1.1, -XO + 8, z0 + 1.2, z1 - 1.2, y0 + 1.2, y1 - 1.2, None, 0, 1)])
    out = [pan, mark(k.m, k.arts, "side", 86, (-XO - 0.15, F + 0.485 * D, 236), (0, -1, 0))]
    x = -XO + 1.7
    for z in (62, 230, 392):  # stiffening strips and hooks on the inside
        out.append(k.box(x - 0.6, x, y0 + 30, y1 - 30, z - 4, z + 4, "silver"))
    for i in range(8):
        z = 52 + 45 * i
        out.append(k.box(x - 0.6, x + 0.6, y0 + 3, y0 + 9, z - 4, z + 4, "galv"))
    return out


# --- units -----------------------------------------------------------------------


def psu(k):
    """AcBel 400 W supply, 300-1794: 150 x 140 x 85 mm."""
    x0, x1, y0, y1, z0, z1, t = -54, 94, 84, B - 5.2, 325.6, 409.6, 1.0

    def ring(e, y):
        return geo.xz([(x0 + e, z0 + e), (x1 - e, z0 + e), (x1 - e, z1 - e), (x0 + e, z1 - e)], y)

    can = geo.loft("can", [ring(t, y1), ring(0, y1), ring(0, y0), ring(t, y0)], None, False, False)
    out = [k.metal(can, "galv"), k.box(x0 + t, x1 - t, y0, y0 + 1, z0 + t, z1 - t, "galv")]
    f = x0 - 0.1
    out.append(k.pic("psu", f, 126, 366, 66, 68))
    out.append(k.pic("warn", f, 178, 353, 15.6, 32.4))
    out.append(k.pic("bar", f, 164.5, 362, 8, 54))
    cx, cz = 42, 367  # intake fan in the front end
    out += fan_face(k, (cx, y0, cz), 36)
    out.append(k.box(-16, 10, y0 - 1.5, y0, 338, 362, "black", 0.8))
    for x, z in ((x0 + 6, z0 + 6), (x0 + 6, z1 - 6), (x1 - 6, z0 + 6)):
        out += [k.metal(geo.cylinder("s", 2.6, y0 - 1.4, y0, "y", None, (x, z), 8), "steel")]
    return out


def fan_face(k, at, r):
    """Round grille in a sheet facing the front: dark hole with rings."""
    cx, y, cz = at
    out = [k.metal(geo.cylinder("hole", r, y - 0.15, y + 0.2, "y", None, (cx, cz), 28), "black")]
    for q in (r - 1, r * 0.72, r * 0.44, r * 0.2):
        pts = [(cx + q * math.cos(t), y - 0.8, cz + q * math.sin(t)) for t in [*turn(24), 0.0]]
        out.append(k.wire(pts, 0.7, "steel", 4, 1))
    for a in (45, 135):
        c, s = math.cos(math.radians(a)) * r, math.sin(math.radians(a)) * r
        out.append(k.wire([(cx - c, y - 0.6, cz - s), (cx + c, y - 0.6, cz + s)], 0.7, "steel", 4, 1))
    return out


def fan(k):
    """92 mm rear fan, 370-7956, in its white snap-in bracket."""
    cx, cz, y0, y1, h = -31, 241, 194, 219, 46
    ang = [math.radians(-90 + 360 * (i + 0.5) / 28) for i in range(28)]
    out = []

    def sq(y, e=0.0):
        return geo.xz(geo.rrect(2 * h - 2 * e, 2 * h - 2 * e, 5, 6, cx, cz), y)

    def ro(y, r=43.0):
        return geo.xz([(cx + r * math.cos(t), cz + r * math.sin(t)) for t in ang], y)

    body = geo.loft("fan", [ro(y0), sq(y0), sq(y0 + 4), sq(y0 + 4.1, 2.5), sq(y1 - 4.1, 2.5), sq(y1 - 4), sq(y1), ro(y1)],
                    None, closed=True)  # fmt: skip
    out.append(k.metal(body, "char"))
    out += rotor(k, (cx, y0 + 6, cz), 42, "y")
    for a in (30, 150, 270):  # struts that carry the motor
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(k.wire([(cx + 14 * c, y1 - 3, cz + 14 * s), (cx + 43 * c, y1 - 3, cz + 43 * s)], 1.8, "char", 4, 1))
    out.append(k.metal(geo.cylinder("mot", 17, y1 - 5, y1 - 1, "y", None, (cx, cz), 20), "char"))
    disc = [(cx + 14.2 * math.cos(t), cz + 14.2 * math.sin(t)) for t in turn(24)]
    out.append(ports.plate(k.m, {"fanlbl": k.arts["in_fanlbl"]}, "fanlbl", disc, y1 - 0.9, mat="ins"))
    x0 = cx - h
    for a, b in ((-45, -28), (-14, 16), (30, 45)):
        out.append(k.box(x0 - 3.5, x0 - 0.5, y0 + 10, y1 + 5, cz + a, cz + b, "white", 0.5))
    out.append(k.box(x0 - 3.5, x0 + 2 * h, y1, y1 + 2, cz - 47, cz - 41, "white", 0.5))
    out.append(k.box(x0 - 3.5, x0 + 2 * h, y1, y1 + 2, cz + 41, cz + 47, "white", 0.5))
    for z in (cz - 35, cz + 35):
        out.append(k.box(x0 - 5.5, x0 - 3, y1 - 12, y1 + 4, z - 8, z + 8, "white", 0.8))
    for i, c in enumerate(("red", "blue", "gold", "black")):  # lead with its plug, coiled at the frame
        o = i * 1.3
        out.append(k.wire([(x0 + 4, y0 - 1, cz + 30 + o), (x0 + 2, y0 - 8, cz + 44 + o), (x0 + 16, y0 - 14, cz + 56),
                           (x0 + 36, y0 - 18 - o, cz + 54), (x0 + 50, y0 - 24 - o, cz + 40)], 0.7, c, 4, 4))  # fmt: skip
    out.append(k.box(x0 + 48, x0 + 55, y0 - 31, y0 - 20, cz + 34, cz + 41, "white", 0.4))
    return out


def rotor(k, at, r, axis, blades=7, hub=15.0, colour="black"):
    """Fan wheel: hub plus twisted blades. axis y faces the front, axis x the open side."""
    cx, cy, cz = at
    out = []

    def put(q, a, d):
        u, v = q * math.cos(a), q * math.sin(a)
        return (cx + u, cy + d, cz + v) if axis == "y" else (cx + d, cy + u, cz + v)

    rim = [[put(q, t, d) for t in turn(20)] for q, d in ((hub, 12), (hub, 1), (hub - 1.5, 0))]
    out.append(k.metal(geo.loft("hub", [[geo.Vector(p) for p in lp] for lp in rim], None), colour))
    for i in range(blades):
        a0, loops = 2 * math.pi * i / blades, []
        for j in range(5):
            q = hub - 1 + (r - 1 - hub) * j / 4
            a = a0 + 0.10 * j
            wide, lift = 0.80, 9.5
            lp = [put(q, a, 1), put(q, a + wide * 0.5, 3.4), put(q, a + wide, lift),
                  put(q, a + wide, lift + 1), put(q, a + wide * 0.5, 4.6), put(q, a, 2)]  # fmt: skip
            loops.append([geo.Vector(p) for p in lp])
        out.append(k.metal(geo.loft("blade", loops, None), colour))
    return out


def heatsink(k):
    """Heat-pipe cooler 310-0036: copper base, aluminium fins, fan in a deep black frame."""
    cy, cz = 36.5, 208.6
    out = [k.box(76, 80.2, cy - 21, cy + 21, cz - 21, cz + 21, "copper", 0.6),
           k.box(71, 76, cy - 34, cy + 34, cz - 36, cz + 36, "alu", 0.5)]  # fmt: skip
    for i in range(24):
        y = cy - 36.8 + i * 3.2
        out.append(k.box(34, 71, y - 0.35, y + 0.35, cz - 39, cz + 39, "alu"))
    for z in (-24, -8, 8, 24):
        s = 1 if z in (-24, 8) else -1
        pts = [(73.5, cy - s * 30, cz + z), (73.5, cy + s * 34, cz + z), (68, cy + s * 47, cz + z),
               (56, cy + s * 51, cz + z), (45, cy + s * 46, cz + z), (42, cy + s * 34, cz + z), (42, cy - s * 39, cz + z)]  # fmt: skip
        out.append(k.wire(pts, 3.0, "copper", 8, 3))
    ang = [math.radians(-90 + 360 * (i + 0.5) / 40) for i in range(40)]

    def sq(x, e=0.0, r=13):
        return geo.yz(geo.rrect(92 - 2 * e, 92 - 2 * e, r, 9, cy, cz), x)

    def ro(x, r):
        return geo.yz([(cy + r * math.cos(t), cz + r * math.sin(t)) for t in ang], x)

    loops = [
        ro(33, 41),
        sq(33),
        sq(12),
        sq(11.8, 1.5),
        sq(8.2, 1.5),
        sq(8),
        sq(-16),
        sq(-18, 1.6, 12),
        ro(-18, 41.5),
        ro(-12, 40.5),
    ]
    out.append(k.metal(geo.loft("frame", loops, None, closed=True), "char"))
    out += rotor(k, (0, cy, cz), 39.5, "x", 7, 16)
    out.append(k.disc("hub", -0.4, cy, cz, 14.5))
    x = -18.6
    for q in (37.5, 31, 24, 16.5):
        pts = [(x, cy + q * math.cos(t), cz + q * math.sin(t)) for t in [*turn(28), 0.0]]
        out.append(k.wire(pts, 0.75, "steel", 5, 1))
    for a in (45, 135, 225, 315):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        out.append(
            k.wire([(x - 0.8, cy + 9 * c, cz + 9 * s), (x - 0.8, cy + 50 * c, cz + 50 * s)], 0.75, "steel", 5, 1)
        )
        out.append(
            k.metal(geo.cylinder("scr", 3.6, x - 1.6, x + 1, "x", None, (cy + 50.5 * c, cz + 50.5 * s), 10), "black")
        )
    for s in (-1, 1):  # spring clip over the retention frame
        out.append(k.box(60, 80, cy + s * 41, cy + s * 42.4, cz - 9, cz + 9, "steel", 0.3))
    out.append(k.box(34, 58, cy - 47, cy - 43, cz + 6, cz + 14, "black", 1))
    return out


def cpu(k):
    cy, cz = 36.5, 208.6
    return [k.box(82.4, 83.8, cy - 20, cy + 20, cz - 20, cz + 20, "green"),
            k.box(80.2, 82.4, cy - 18, cy + 18, cz - 18, cz + 18, "steel", 0.5),
            k.pic("lid", 80.1, cy, cz, 34, 34),
            k.box(83.8, 86.4, cy - 17.6, cy + 17.6, cz - 17.6, cz + 17.6, "gold")]  # fmt: skip


def dimm(k, n):
    """184-pin memory module n, pulled straight out of its slot."""
    z = 315 - (388 / 4 - 18) / 1.6623 + (n - 1) * 9.93
    cy, x1 = yz(uv1(1140, 0)[0], 0)[0], CX - 3.5
    x0, half, cx = x1 - 30.5, 133.35 / 2, x1 - 30.5 / 2
    out = [k.box(x0, x1, cy - half, cy + half, z - 0.55, z + 0.55, "green")]
    out.append(k.pic("dimm", cx, cy, z + 0.6, 133.35, 30.5, (0, -1, 0), (-1, 0, 0)))
    out.append(k.pic("dimm", cx, cy, z - 0.6, 133.35, 30.5, (0, 1, 0), (-1, 0, 0)))
    for s in (-1, 1):
        for i in range(9):
            y = cy - 57 + i * 14.2
            a, b = sorted((z + s * 0.6, z + s * 1.7))
            out.append(k.box(cx - 5.5, cx + 5.5, y - 5.6, y + 5.6, a, b, "char"))
    return out


def graphics(k):
    """nVidia Quadro FX 1400: the card's own bracket and sockets come from the rear panel.

    Laid out on a photograph of the card, squared up: u runs from the bracket, v towards the
    edge connector, h away from the component side, which faces down in a tower.
    """
    z, y1, y0, x1, x0 = 151.0, 210.5, 9.5, 78.0, -24.0
    zf = z - 0.8

    def bit(u, v, w, d, h0, h1, colour, r=0.0, seg=1):
        return k.box(x0 + v - d / 2, x0 + v + d / 2, y1 - u - w / 2, y1 - u + w / 2, zf - h1, zf - h0, colour, r, seg)

    def tilted(u, v, w, d, h, deg, colour):
        ob = bit(u, v, w, d, 0, h, colour)
        return geo.move(ob, rot=(0, 0, deg), about=(x0 + v, y1 - u, 0))

    def can(u, v, r, h, colour, h0=0.0, n=14):
        return k.metal(geo.cylinder("cap", r, zf - h, zf - h0, "z", None, (x0 + v, y1 - u), n), colour)

    out = [k.box(x0, x1, y0, y1, zf, z + 0.8, "green")]
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    out.append(k.pic("gpu", cx, cy, z + 0.86, y1 - y0, x1 - x0, (0, 1, 0), (-1, 0, 0)))
    out.append(k.pic("gpuf", cx, cy, zf - 0.06, y1 - y0, x1 - x0, (0, -1, 0), (-1, 0, 0)))
    for a, b in ((40, 51), (53, 130)):  # edge connector, its hook and the SLI fingers
        out.append(k.box(x1, x1 + 6.5, y1 - b, y1 - a, z - 0.7, z + 0.7, "gold"))
    out.append(k.box(x1, x1 + 5, y1 - 145, y1 - 133, z - 0.7, z + 0.7, "gold"))
    out.append(k.box(x0 - 4, x0 + 3, y1 - 49, y1 - 36, z - 0.85, z + 0.85, "gold"))
    # cooler: black duct, silver cover with a round opening, fan with nVidia's hub
    fu, fv, fr = 62, 62, 24.5
    hole = (x0 + fv, y1 - fu)
    plate = [
        (41, 28),
        (113, 28),
        (125, 33),
        (132, 43),
        (132, 84),
        (122, 84),
        (122, 93),
        (57, 91),
        (45, 86),
        (35, 70),
        (36, 51),
    ]
    duct = [(34, 32), (44, 24), (116, 24), (130, 36), (130, 97), (46, 97), (31, 84)]
    for name, pts, h0, h1, colour in (("duct", duct, 1.2, 10.4, "black"), ("cover", plate, 10.4, 11.4, "alu")):
        ob = geo.prism(name, [(x0 + v, y1 - u) for u, v in pts], "z", zf - h1, zf - h0, k.m["dark"])
        geo.cut(ob, [geo.cylinder("h", fr, zf - 40, zf - max(h0, 3), "z", None, hole, 36)])
        out.append(k.metal(ob, colour))
    out.append(can(fu, fv, 10.8, 10.9, "char", 3, 24))
    out.append(k.pic("nvhub", *hole, zf - 11.0, 15.2, 15.2, (0, -1, 0), (-1, 0, 0)))
    for i in range(9):
        t = 2 * math.pi * i / 9
        loops = []
        for q, o in ((10.4, 0.0), (17, 0.14), (23.6, 0.34)):
            pts = [(q, o, 9.6), (q, o + 0.52, 5.0), (q, o + 0.52, 4.4), (q, o, 9.0)]
            loops.append(
                [geo.Vector((hole[0] + r * math.cos(t + a), hole[1] + r * math.sin(t + a), zf - h)) for r, a, h in pts]
            )
        out.append(k.metal(geo.loft("bl", loops, None), "grey"))
    out.append(k.pic("nvbadge", x0 + 60, y1 - 110, zf - 11.5, 25, 25 * 27 / 24, (0, -1, 0), (-1, 0, 0)))
    for u, v in ((39, 34), (119, 34), (45, 86), (118, 91)):
        out.append(can(u, v, 1.7, 12.0, "steel", 11, 10))
    # memory, chokes, polymer capacitors with their coloured half-moon
    for u, v, w, d in ((82, 17, 12, 9), (98, 17, 12, 9), (149, 64, 12, 11), (149, 80, 12, 11)):
        out.append(bit(u, v, w, d, 0, 1.2, "black"))
    for u, v, deg in ((45, 22, 45), (34, 35, 45), (131, 21, -45), (146, 34, -45)):
        out.append(tilted(u, v, 12, 9, 1.2, deg, "black"))
    for u, v in ((184, 42), (186, 58)):
        out.append(bit(u, v, 13, 12, 0, 4.2, "ribbon", 0.6))
    for u, v, r, h, c in ((142, 12, 4.8, 9, "teal"), (155, 20, 4.8, 9, "teal"), (166, 29, 4.2, 8, "blue"), (165, 40, 4.6, 9, "purple"),
                          (153, 51, 4.6, 9, "purple"), (166, 58, 4.8, 9, "purple"), (164, 73, 5, 10, "purple"),
                          (177, 75, 5, 10, "purple"), (194, 74, 5, 10, "purple"), (169, 9, 4, 5, "purple"),
                          (186, 28, 4.2, 6, "blue"), (183, 19, 2.8, 5, "purple"), (60, 10, 3.2, 5, "char"),
                          (37, 90, 3.2, 5, "char")):  # fmt: skip
        out.append(can(u, v, r, h, "alu"))
        moon = [(x0 + v + r * 0.96 * math.sin(t), y1 - u + r * 0.96 * math.cos(t)) for t in
                (math.radians(-70 + 20 * i) for i in range(8))]  # fmt: skip
        out.append(k.metal(geo.prism("moon", moon, "z", zf - h - 0.08, zf - h, None), c))
    # bracket end: bridge guide, S-video can, fan plug with its lead
    out.append(bit(23, 5, 24, 3.4, 0, 4.5, "ivory", 0.4))
    out.append(bit(10.5, 13.5, 12, 13, 0, 11, "alu", 0.4))
    out.append(bit(29, 47, 6.5, 11, 0, 5, "white", 0.4))
    out.append(bit(27, 80, 9, 6, 0, 6, "white", 0.4))
    for c, o in (("red", 0.0), ("black", 1.5)):
        pts = [
            (27, 78, 6),
            (16, 80 - o, 7),
            (12, 71, 7),
            (17, 65 + o, 7),
            (27, 64, 7),
            (32, 72 + o, 8),
            (38, 71 + o, 8),
        ]
        out.append(k.wire([(x0 + v, y1 - u, zf - h) for u, v, h in pts], 0.6, c, 5, 4))
    zc = rx(0, 560 + 552 / 3)[1]
    for a in (350, 636):  # DVI bodies behind the bracket
        x = rx(70 + a / 3, 0)[0]
        out.append(k.box(x - 13, x + 13, 199, B - 8, zc - 5, zf, "white", 0.4))
        out.append(k.box(x - 18, x + 18, 205, B - 8, zc - 4.5, zf, "alu", 0.4))
    return out


def hdd(k, n):
    """Seagate SATA drive in Sun's bracket 540-3024; the front faces the open side."""
    z = near(0, 1028 if n == 1 else 1270)[1]
    ya, yb = near(655, 0)[0], near(1428, 0)[0]
    y0, y1, x = -111 - 50.8, -111 + 50.8, -76.0
    out = [
        k.box(x + 9, x + 156, y0, y1, z - 9, z + 12.7, "alu", 1.0),
        k.box(x + 12, x + 150, y0 + 2, y1 - 2, z + 12.6, z + 13.2, "steel"),
    ]
    out.append(k.pic("disk", x + 74, -111, z + 13.3, 76, 53, (0, 1, 0), (-1, 0, 0)))
    out.append(k.metal(geo.cylinder("hub", 11, z + 13.1, z + 13.6, "z", None, (x + 128, -111), 20), "alu"))
    out.append(k.box(x + 60, x + 154, y0 + 1, y1 - 1, z - 11.4, z - 10.2, "green"))
    out.append(k.pic("diskpcb", x + 107, -111, z - 11.5, 98, 92, (0, 1, 0), (1, 0, 0)))
    for u, v, a, b in ((80, -100, 18, 18), (110, -130, 14, 20), (128, -90, 10, 8)):
        out.append(k.box(x + u, x + u + a, v - b / 2, v + b / 2, z - 12.7, z - 11.4, "black"))
    out.append(k.box(x + 154, x + 160, -135, -95, z - 11, z - 6, "black"))
    for y, s in ((y0, -1), (y1, 1)):  # arms along the sides
        out.append(k.box(x + 1, x + 130, y, y + s * 1.1, z - 7, z + 7, "steel"))
        for u in (24, 66, 112):
            out.append(
                k.metal(
                    geo.cylinder("s", 2.8, min(y + s, y + s * 2.4), max(y + s, y + s * 2.4), "y", None, (x + u, z), 8),
                    "steel",
                )
            )
    # front: logo end, embossed plate with its latch window, handle
    p0, p1, w0, w1 = near(735, 0)[0], near(1212, 0)[0], near(1125, 0)[0], near(1178, 0)[0]
    out.append(k.box(x, x + 9, p0, ya, z - 13, z + 13, "latch", 0.8))
    out.append(k.pic("logo", x - 0.1, (ya + p0) / 2, z, abs(ya - p0) - 0.6, 15.6))
    out.append(k.box(x - 0.8, x + 9, p1, p0 + 1.5, z - 13.4, z + 13.4, "steel", 0.5, 2))
    out.append(k.pic("spud", x - 0.9, (w0 + p0) / 2, z, abs(p0 - w0) - 2, 13.6))
    out.append(k.box(x - 1.0, x, w1, w0, z - 5.4, z + 5.4, "white", 0.4))
    out.append(k.box(x - 1.4, x, w1 + 1, w0 - 1, z - 3.2, z + 3.2, "black", 0.3))
    out.append(k.box(x, x + 9, yb, p1, z - 13, z + 13, "latch", 1.2, 2))
    d0, d1 = near(1228, 0)[0], near(1335, 0)[0]
    ring = [
        (d0, z + 9),
        (d0, z - 9),
        (d1 + 8, z - 9),
        (d1 + 2.5, z - 6.4),
        (d1, z),
        (d1 + 2.5, z + 6.4),
        (d1 + 8, z + 9),
        (d0, z + 9),
    ]
    out.append(k.wire([(x - 0.2, a, b) for a, b in ring], 0.9, "char", 5, 2))
    return out


def cage(k):
    """Folded steel cage of the two disks; the flanges beside the drives face the open side."""
    x0, x1 = -74, 79
    ya, yb, z0, z1 = -52.5, -171, 196.5, 283.5
    out = []
    for z, e in ((z1, 0), (z0, 0)):
        out.append(k.box(x0 + e, x1, yb, ya, z - 0.6, z + 0.6, "galv"))
    out.append(k.box(x0, x0 + 1, ya, ya + 8, z0, z1, "silver"))
    out.append(k.box(x0, x1, ya - 0.6, ya + 0.6, z0, z1, "galv"))
    out.append(k.box(x0, x0 + 1, yb - 25, yb, z0, z1, "silver"))
    out.append(k.box(x0, x1, yb - 0.6, yb + 0.6, z0, z1, "galv"))
    for z in (near(0, 1028)[1], near(0, 1270)[1]):  # runners
        for y, s in ((ya, -1), (yb, 1)):
            for d in (-9, 9):
                out.append(
                    k.box(x0 + 6, x1 - 4, min(y, y + s * 2.6), max(y, y + s * 2.6), z + d - 0.4, z + d + 0.4, "galv")
                )
    out.append(k.box(x0 + 4, x1 - 20, yb + 4, ya - 4, z1 - 3.6, z1 - 0.7, "black", 0.8))
    out.append(k.box(86, XO - 6, -78, -160, z1 + 0.6, z1 + 9, "silver"))
    out.append(k.box(x1 - 0.6, 87, -78, -160, z1 - 0.6, z1 + 0.6, "silver"))
    for y in (-85, -154):
        out += k.screw(86, y, z1 + 5, 2.4)
    return out


def backplane(k):
    y0, y1, z0, z1, x = -157, -57, 176, 285, 85.0
    out = [k.box(x, x + 1.6, y0, y1, z0, z1, "green"), k.pic("bkpln", x - 0.08, -107, 230.5, 100, 109)]
    for z in (near(0, 1028)[1], near(0, 1270)[1]):
        out.append(k.box(x - 6, x, -138, -92, z - 11.5, z - 5.5, "char", 0.4))
    y, z = -86, 182
    out.append(k.box(x - 9, x, y - 11, y + 11, z - 5, z + 5, "ivory", 0.6))
    for y, c in ((-118.8, "sata"), (-139, "sgreen")):
        out.append(k.box(x - 9, x, y - 6.5, y + 6.5, z - 2.8, z + 3.2, c, 0.6))
    for y, z in ((-98, 204), (-96, 186), (-70, 196)):
        out.append(k.metal(geo.cylinder("cap", 3.4, x - 8, x, "x", None, (y, z), 12), "steel"))
    for y, z, a, b in ((-86, 203, 10, 9), (-135, 206, 4, 9), (-146, 206, 8, 8), (-146, 196, 8, 6)):
        out.append(k.box(x - 2, x, y - a / 2, y + a / 2, z - b / 2, z + b / 2, "char"))
    for y in (-61.5, -152.5):
        out += k.screw(x, y, 181, 2.8)
    return out


def dvd(k):
    x, y0, y1, z0, z1 = 73, F + 18.8, near(445, 0)[0], 371, 411.6
    out = [
        k.box(-x, x, y0 + 5, y1, z0, z1, "steel", 0.7, 2),
        k.box(-x, x, y0 + 1, y0 + 5, z0 + 0.4, z1 - 0.4, "char", 1, 2),
    ]
    out.append(k.box(-64, 64, y0 + 0.2, y0 + 1.2, z0 + 20, z0 + 34, "black", 0.5))
    out.append(k.box(40, 54, y0 - 0.2, y0 + 1.2, z0 + 7, z0 + 13, "grey", 0.5))
    out.append(k.box(-60, -56, y0, y0 + 1.2, z0 + 8, z0 + 11, "lime", 0.3))
    out.append(k.box(-x + 8, x - 8, y0 + 20, y1 - 30, z1, z1 + 0.5, "steel"))
    out.append(k.box(20, 60, y1, y1 + 1.6, z0 + 5, z0 + 14, "black"))
    out.append(k.pic("ide", 40, y1 + 1.7, z0 + 9.5, 38, 6, (-1, 0, 0), (0, 0, 1)))
    out.append(k.box(-14, 8, y1, y1 + 1.6, z0 + 5, z0 + 14, "ivory"))
    out.append(k.box(-46, -34, y1, y1 + 1.6, z0 + 5, z0 + 11, "black"))
    return out


def io_board(k):
    """Front I/O board 370-7957 in its bracket; the sockets come from the front panel."""
    y0, y1, z = F + 20.5, F + 92, 344.6
    out = [
        k.box(-66, 70, y0, y1, z - 0.8, z + 0.8, "green"),
        k.pic("io", 2, (y0 + y1) / 2, z + 0.9, 136, 71, (1, 0, 0), (0, 1, 0)),
    ]
    out.append(k.box(-69, 73, y0, y1 - 8, z - 5, z - 4, "silver"))
    for x in (-69, 72):
        out.append(k.box(x, x + 1, y0, y1 - 8, z - 5, z + 14, "silver"))
    zc = px(0, 273)[1]
    for a, b, c in ((214, 254, "black"), (262, 302, "black"), (320, 357, "steel"), (374, 410, "steel"),
                    (424, 448, "white"), (456, 480, "white"), (160, 177, "black")):  # fmt: skip
        x0, x1 = px(a, 0)[0], px(b, 0)[0]
        out.append(k.box(x0, x1, F + 9, F + 34, z + 0.8, zc + 5.5, c, 0.4))
    for x, w, c in ((-40, 26, "ivory"), (-6, 26, "yellow"), (32, 40, "black")):
        out.append(k.box(x - w / 2, x + w / 2, y1 - 14, y1 - 5, z + 0.8, z + 9, c, 0.4))
    for x, y in ((-20, y0 + 38), (12, y0 + 36), (44, y0 + 40), (58, y0 + 30)):
        out.append(k.metal(geo.cylinder("cap", 3, z + 0.8, z + 8, "z", None, (x, y), 12), "steel"))
    return out


# --- motherboard ---------------------------------------------------------------------

BIG, MID, SMALL = 4.4, 3.4, 2.6
CAPS1 = ((380, 235, MID, "cyan"), (355, 287, MID, None), (575, 563, MID, "cyan"), (575, 622, MID, "cyan"),
         (585, 783, MID, "cyan"), (585, 845, MID, "cyan"), (460, 893, MID, "cyan"), (427, 172, SMALL, None),
         (365, 540, SMALL, None), (810, 592, MID, "purple"), (825, 647, MID, "purple"), (825, 702, MID, "purple"),
         (825, 758, MID, "purple"), (825, 813, MID, "purple"), (825, 870, MID, "purple"), (825, 925, MID, "purple"),
         (830, 978, SMALL, None), (972, 103, MID, "purple"), (1322, 103, MID, "purple"), (1535, 103, MID, "purple"),
         (797, 455, BIG, None), (870, 473, BIG, None), (1548, 442, BIG, None), (1528, 1108, SMALL, None),
         (280, 1020, BIG, None), (450, 1085, MID, None))  # fmt: skip
CAPS2 = ((225, 125, SMALL, None), (415, 272, MID, None), (610, 272, MID, None), (405, 410, MID, None),
         (462, 410, MID, None), (595, 410, MID, None), (767, 410, MID, None), (885, 410, MID, None),
         (165, 415, MID, None), (108, 385, SMALL, None), (113, 430, SMALL, None), (588, 548, MID, None),
         (885, 545, MID, None), (405, 680, MID, "cyan"), (405, 820, MID, "cyan"), (585, 943, SMALL, None),
         (1300, 573, MID, None), (1445, 570, MID, None), (1448, 887, MID, None))  # fmt: skip


def cap(k, u, v, r, tag):
    h = {BIG: 13, MID: 9, SMALL: 7}[r]
    out = [k.can(u, v, r, 0, h, "steel", 14), k.can(u, v, r * 1.02, 0, h * 0.12, "black", 10)]
    if tag:
        y, z = yz(u, v)
        half = [
            (y + r * 0.97 * math.cos(t), z + r * 0.97 * math.sin(t))
            for t in [math.radians(-50 + 20 * i) for i in range(9)]
        ]
        out.append(k.ink(geo.loft("tag", [geo.yz(half, CX - h - 0.08)], None, True, False), tag))
    return out


def coil(k, u, v, flat):
    """Ring choke standing on edge: ribbed copper winding."""
    y, z = yz(u, v)
    loops, n = [], 36
    for i in range(n):
        a, r = 2 * math.pi * i / n, 3.5 if i % 2 else 4.3
        c, s, ring = math.cos(a), math.sin(a), []
        for j in range(6):
            b = math.pi / 3 * j
            q, d = 8.2 + r * math.cos(b), r * math.sin(b) * 0.95
            ring.append(
                geo.Vector((CX - 11.5 + q * s, y + q * c, z + d) if flat else (CX - 11.5 + q * s, y + d, z + q * c))
            )
        loops.append(ring)
    return k.metal(geo.loft("coil", loops, None, closed=True), "copper")


def mainboard(k):
    out = [k.box(CX + 0.05, CX + 1.65, 209.6 - 244, 209.6, 10, 315, "edge")]
    out.append(k.pic("board", CX, 209.6 - 122, 162.5, 244, 305))
    for x, y, r, tag in CAPS1:
        out += cap(k, *uv1(x, y), r, tag)
    for x, y, r, tag in CAPS2:
        out += cap(k, *uv2(x, y), r, tag)
    out.append(coil(k, *uv1(718, 547), True))
    for x, y in ((753, 660), (760, 793), (765, 922), (520, 590)):
        out.append(coil(k, *uv1(x, y), False))
    # memory sockets with their latches: two black, two blue
    for y, c in ((190, "black"), (255, "black"), (322, "blue"), (388, "blue")):
        u, v = uv1(1140, y)
        for s in (-1, 1):  # the slot itself stays open for the module
            out.append(k.chip(u, v + s * 2.1, 139, 2.6, 8, c))
            out.append(k.chip(u + s * 71.5, v, 6.5, 6.4, 13, "white", 0, 0.6))
        out.append(k.chip(u, v, 139, 2, 3, c))
    # Socket 939 in its retention frame
    u, v = 209.6 - 36.5, 315 - 208.6
    out.append(k.chip(u, v, 43, 46, 2.6, "ivory", 0, 0.4))
    out.append(
        k.wire(
            [(CX - 3, 36.5 - 23.5, 208.6 + 22), (CX - 3, 36.5 - 23.5, 208.6 - 24), (CX - 3, 36.5 - 18, 208.6 - 25)],
            0.9,
            "steel",
            5,
            1,
        )
    )
    for s in (-1, 1):
        out.append(k.chip(u, v + s * 33, 76, 6, 11, "black", 0, 0.8))
        out.append(k.chip(u + s * 35, v, 6, 60, 9, "black", 0, 0.8))
        out.append(k.chip(u + s * 39, v, 3, 14, 7, "black", 0, 0.5))
    # expansion slots
    for y in (207, 341, 478, 613):
        u, v = uv2(623.5, y)
        out += [k.chip(u, v, 84.8, 7.4, 11, "ivory", 0, 0.3), k.on_board("pci", u, v, 84, 7, 11)]
    u, v = 40 + 44.5, 162.4
    for s in (-1, 1):
        out.append(k.chip(u, v + s * 2.4, 89, 2.7, 11, "black", 0, 0.2))
    out.append(k.chip(u, v, 89, 2.2, 3.4, "black"))
    out.append(k.chip(u + 47, v, 5, 6, 9, "black", 0, 0.5))
    for y in (752, 889):
        u, v = uv2(462, y)
        for s in (-1, 1):
            out.append(k.chip(u, v + s * 2.4, 25, 2.7, 11, "black", 0, 0.2))
        out.append(k.chip(u, v, 25, 2.2, 7, "black"))
    # power inlets, disk and floppy headers
    u, v = uv1(517, 100)
    out += [k.chip(u, v, 51, 9.6, 12, "ivory", 0, 0.5), k.on_board("atx", u, v, 50, 8.4, 12)]
    u, v = uv1(515, 445)
    out += [k.chip(u, v, 18, 9.6, 12, "ivory", 0, 0.5), k.on_board("eps", u, v, 17, 8.4, 12)]

    def header(x, y, w, h, colour, name, upright):
        u, v = uv2(x, y)
        a, b = (h, w) if upright else (w, h)
        out.append(k.chip(u, v, a, b, 9, colour, 0, 0.3))
        yy, zz = yz(u, v)
        r, up = ((0, 0, -1), (0, -1, 0)) if upright else ((0, -1, 0), (0, 0, 1))
        out.append(k.pic(name, CX - 9.08, yy, zz, w - 4, h - 3.6, r, up))

    header(1597, 310, 58, 9, "white", "ide", True)
    header(1672, 310, 58, 9, "black", "ide", True)
    header(1675, 728, 40, 9, "black", "fdd", True)
    header(1470, 963, 50, 9, "black", "fdd", False)
    header(1255, 640, 20, 8, "ivory", "eps", False)
    header(1222, 578, 12, 6, "yellow", "eps", False)
    header(990, 928, 20, 6, "black", "eps", False)
    for y in (535, 622, 820, 935, 1045):
        u, v = uv1(1660, y)
        out += [k.chip(u, v, 10, 5.6, 6, "white", 0, 0.3), k.on_board("fanhdr", u, v, 9, 2.6, 6)]
    for y, c in ((447, "sata"), (505, "sgreen")):
        u, v = uv2(1490, y)
        out.append(k.chip(u, v, 7, 13, 9, c, 0, 0.6))
    # chips that keep their names
    for name, x, y, w, h, t in (("ati", 222, 622, 23, 23, 1.8), ("via", 663, 778, 14, 20, 1.6), ("smsc", 1325, 818, 20, 14, 1.8),
                                ("ram", 192, 812, 22, 10, 1.4), ("seg", 940, 755, 13, 13, 7)):  # fmt: skip
        u, v = uv2(x, y)
        out += [
            k.chip(u, v, w, h, t, "black" if name != "seg" else "grey"),
            k.on_board(name, u, v, w - 0.2, h - 0.2, t),
        ]
    u, v = uv2(1548, 887)
    out += [k.can(u, v, 5.6, 0, 6, "black", 18), k.can(u, v, 1.2, 6, 6.1, "white", 8)]
    u, v = uv2(1137, 743)
    out.append(k.chip(u, v, 18, 18, 3, "tan", 0, 0.5))
    u, v = uv2(1483, 767)
    out.append(k.can(u, v, 11.4, 0, 3, "black", 24))
    out.append(k.chip(u, v - 11, 4, 3, 7, "steel"))
    u, v = uv2(1310, 318)
    y, z = yz(u, v)
    die = k.box(CX - 2, CX, y - 19, y + 19, z - 19, z + 19, "char")
    out.append(geo.move(die, rot=(45, 0, 0), about=(0, y, z)))
    for u, v in HOLES:
        out += k.screw(CX - 0.1, *yz(u, v), 3.6)
    out += port_bodies(k)
    return out


def port_bodies(k):
    """What stands on the board behind the sockets of the rear panel."""
    y0, y1 = 206, B - 9.6
    z = [rx(0, 60 + 1385 / 3)[1], rx(0, 560 + 63 / 3)[1], rx(0, 560 + 205 / 3)[1], rx(0, 560 + 365 / 3)[1]]
    x = rx(70 + 196 / 3, 0)[0]
    out = [k.box(x - 6, CX, y0, y1, z[0] - 16, z[0] + 16, "blue", 0.4)]
    out.append(k.box(50, CX, y0, y1, z[1] - 7.5, z[1] + 7.5, "black", 0.4))
    out.append(k.box(50, CX, y0 - 6, y1, z[2] - 8.2, z[2] + 8.2, "steel", 0.4))
    out.append(k.box(66, CX, y0 - 6, y1, z[3] - 8.2, z[3] + 8.2, "steel", 0.4))
    return out


def chipset_sink(k):
    y, z = yz(*uv2(1310, 318))
    out = [k.box(CX - 5, CX - 2.1, y - 20, y + 20, z - 20, z + 20, "char", 0.4)]
    for i in range(12):
        q = y - 19.4 + i * 3.45
        for j in range(4):
            a = z - 20 + j * 10.2
            out.append(k.box(CX - 17, CX - 5, q, q + 1.3, a, a + 9.2, "char"))
    return [geo.move(ob, rot=(45, 0, 0), about=(0, y, z)) for ob in out]


def bios(k):
    y, z = yz(*uv2(1137, 743))
    return [k.box(CX - 5, CX - 2.6, y - 7, y + 7, z - 7, z + 7, "char", 0.4), k.pic("bios", CX - 5.1, y, z, 10.5, 10.5)]


def battery(k):
    u, v = uv2(1483, 767)
    y, z = yz(u, v)
    return [k.can(u, v, 10, 2.2, 5.4, "steel", 28), k.disc("battery", CX - 5.5, y, z, 9.4)]


# --- wiring ---------------------------------------------------------------------------


def cable_power(k):
    out = []
    ya, za = yz(*uv1(517, 100))
    cols = ("orange", "orange", "black", "red", "black", "red", "black", "blue", "teal", "black", "yellow", "red")
    for i, c in enumerate(cols):
        t = (i - 5.5) / 5.5
        y = ya + 22.5 - i * 4.1
        for r in (0, 1):
            col = c if r == 0 else cols[(i * 5 + 3) % 12]
            z = za + 2.1 - 4.2 * r
            out.append(k.wire([(0 + 6 * t, 84, 350 + 3 * t - 2 * r), (-4 + 5 * t, 66, 340 + 3 * r), (22 + 4 * t, 74 + 4 * t, 320 - r),
                               (44 + 3 * t, (y + 88) / 2, 300 - 2 * r + 4 * t), (60, y - 5, z - 7), (66, y, z), (77, y, z)], 0.95, col, 5, 4))  # fmt: skip
    out.append(k.box(64, 75.8, ya - 25.4, ya + 25.4, za - 4.6, za + 4.6, "ivory", 0.8))
    yb, zb = yz(*uv1(515, 445))
    for i in range(8):
        a, r = i % 4, i // 4
        y, z = yb + 6.3 - a * 4.2, zb + 2.1 - 4.2 * r
        out.append(k.wire([(4 + i, 84, 344), (2 + i, 64, 330), (30, 88 + i, 310), (52, 122 + a, 284 + 2 * r), (64, y, z + 4),
                           (77, y, z)], 0.95, "yellow" if r == 0 else "black", 5, 4))  # fmt: skip
    out.append(k.box(64, 75.8, yb - 8.8, yb + 8.8, zb - 4.6, zb + 4.6, "ivory", 0.8))
    for i, c in enumerate(("yellow", "black", "black", "red")):  # to the disk backplane
        o = i * 2.2
        out.append(k.wire([(-6, 84, 356 - o), (-2, 50, 350 - o), (10, 0, 340 - o), (34, -32, 322), (60, -40 - o, 280), (68, -40 - o, 200),
                           (66, -44 - o, 172), (60, -62, 160 + o), (62, -80 - o, 160), (74, -79.6 - i * 4.3, 178), (77, -79.6 - i * 4.3, 182)],
                          0.95, c, 5, 4))  # fmt: skip
        out.append(k.wire([(-10, 84, 358 - o), (-12, 60, 366 - o), (-10, 20, 378 - o), (-6 + i, 0, 380), (-10 + i * 4.8, -14, 380.5),
                           (-10 + i * 4.8, -22, 380.5)], 0.95, c, 5, 4))  # fmt: skip
    out.append(k.box(64, 75.9, -97, -75, 177.6, 186.4, "ivory", 0.8))
    out.append(k.box(-14, 8, -23.4, -12, 376.4, 384.6, "white", 0.8))
    for at, r in (((-3, 66, 341), 9.5),):
        pts = [
            (at[0] + r * math.cos(t), at[1] + 0.1 * r * math.sin(t), at[2] + r * math.sin(t)) for t in [*turn(12), 0.0]
        ]
        out.append(k.wire(pts, 1.0, "white", 5, 1))
    return out


def cable_sata(k):
    out = []
    for i, (ys, y) in enumerate(((447, -118.8), (505, -139))):
        y0, z0 = yz(*uv2(1490, ys))
        x = 66 - 4 * i
        out.append(k.box(64, 74, y0 - 4, y0 + 4, z0 - 6, z0 + 6, "red", 0.8))
        out.append(k.box(68, 75.9, y - 7, y + 7, 178.5, 186, "red", 0.8))
        pts = [(66, y0, z0), (58 - 3 * i, y0 - 6, z0), (x - 10, -40, z0 - 1), (x - 8, -84 - 10 * i, z0), (x - 4, -112 - 14 * i, z0 + 12),
               (x + 2, y, 136), (x + 2, y, 164), (69, y, 182)]  # fmt: skip
        out.append(k.strap(pts, 8, 2.2, (0, 0, 1), "red", 5, (1, 0, 0)))
    return out


def cable_ide(k):
    """The ribbon folded lengthwise between the DVD drive and the primary header, with its green tab."""
    y0, z0 = yz(*uv2(1672, 310))
    out = [k.strap([(40, -16, 380), (42, -6, 368), (56, -10, 348), (70, -30, 330), (75, -40, 300), (76, -41, 220), (75, -41, 160),
                    (72, -34, z0 + 8), (74, y0, z0)], 17, 2.6, (0.25, 1, 0), "ribbon", 5)]  # fmt: skip
    out.append(k.box(20, 60, -23, -14, 376, 385.5, "black", 0.5))
    out.append(k.box(71, 78.9, y0 - 4.4, y0 + 4.4, z0 - 28, z0 + 28, "black", 0.5))
    out.append(
        k.strap(
            [(69.5, y0 + 15, z0 + 20), (64, y0 + 16, z0 + 6), (60, y0 + 15, z0 - 16)], 28, 0.8, (0, 1, 0), "sgreen", 4
        )
    )
    for z in (300, 210):
        out.append(k.box(71, 81, -51, -31, z - 12, z + 12, "char", 1))
    return out


def cable_front(k):
    """Leads of the front I/O board: two blue FireWire cables, black USB, grey audio."""
    y0, y1 = yz(*uv2(1000, 0))[0], F + 92
    out = []
    for i in (0, 1):
        o = 8 * i
        out.append(k.wire([(26 + o, y1 - 2, 349), (24 + o, -120, 351), (40, -84, 350 - o), (70, -56 - 0.6 * o, 330 - o), (83, -52 - o, 280),
                           (84, -52 - o, 160), (84, -52 - o, 60), (82, -46 - o, 24 - 0.4 * o), (76, -20, 15 - 0.2 * o), (72 - o, 40, 15),
                           (72 - o, 92, 17), (74 - o, y0 + 16, 24)], 3.4, "sky", 8, 4))  # fmt: skip
    yu, zu = yz(*uv2(1222, 578))
    out.append(k.wire([(-6, y1 - 2, 349), (0, -118, 346), (30, -80, 338), (66, -50, 310), (76, -47, 240), (76, -46, 130), (72, -38, 84),
                       (66, -8, 66), (66, yu - 14, zu - 2), (75, yu, zu)], 2.6, "black", 7, 4))  # fmt: skip
    ya, za = yz(*uv1(400, 455))
    out.append(k.wire([(-40, y1 - 2, 349), (-34, -112, 342), (0, -60, 334), (20, 10, 326), (30, 60, 319), (44, 118, 317), (52, 158, 306),
                       (62, 164, 276), (76, ya, za)], 1.9, "grey", 6, 4))  # fmt: skip
    for (y, z), w in (((yu, zu), 12), ((ya, za), 12), ((y0 + 16, 24), 24)):
        out.append(k.box(68, 78.9, y - w / 2, y + w / 2, z - 3, z + 3, "black", 0.5))
    return out


# --- the kit ---------------------------------------------------------------------------


def shift(step, *v):
    return (op.move, step, v)


def hinge(step, at, axis, deg):
    return (op.hinge, step, at, axis, deg)


def during(a, b, motion):
    """The motion runs between the shares a and b of its step."""
    return (*motion, {"span": (a, b)})


def spread(moves):
    """Motions of one step follow each other in equal shares of it, unless during() sets the time."""
    out = []
    for i, (fn, step, *rest) in enumerate(moves):
        if isinstance(rest[-1], dict):
            out.append(fn(step, *rest[:-1], **rest[-1]))
            continue
        same = [j for j, q in enumerate(moves) if q[1] == step]
        n = same.index(i)
        out.append(fn(step, *rest, span=(n / len(same), (n + 1) / len(same))))
    return out


STEPS = (
    "Open the side panel",
    "Remove the front bezel",
    "Unplug the cables",
    "Drives and front I/O",
    "Power supply",
    "Graphics card and fan",
    "Heatsink and memory",
    "Drive cage",
    "Motherboard",
    "Chips",
)


def ultra20_open_art(a):
    return ultra_in_art.artwork(a, uv1, uv2)


def ultra20_open(a, arts):
    m = materials(a)
    k = Kit(m, arts)
    by = ultra.Parts()
    ultra.front(m, arts, by)
    ultra.rear(m, arts, by)
    ultra.feet(m, by["case"])
    for ob in by.pop("fake"):
        geo.bpy.data.objects.remove(ob)
    lid = -XO
    x0, x1, z0, z1 = ultra.MESH  # fine dark screen behind the bezel's mesh, ESTIMATED from its dark look
    pts = [(x0 - 1, z0 - 1), (x1 + 1, z0 - 1), (x1 + 1, z1 + 1), (x0 - 1, z1 + 1)]
    by["bezel"] += [mesh_sheet("screen", pts, F + y, m["meshd"], 1.9, at=(y, y / 2)) for y in (9, 11.5)]
    parts = []

    def add(pid, objs, name, moves=(), note="", parent=None, ao=(512, 512), mates=()):
        parts.append(op.Part(pid, name, objs, spread(moves), parent, ao, mates, note=note))

    add(
        "base",
        [*by["case"], *case(k)],
        "Chassis",
        note="Zinc-coated steel. The motherboard is fixed to the right-hand wall.",
        ao=(1024, 1024),
    )
    add("panel_side", [*side_panel(k), *by["thumbs"]], "Side panel",
        [shift(1, 0, 24, 0), hinge(1, (lid, 0, 19.3), (0, 1, 0), -90), shift(1, -70, -24, -16)],
        "Two green thumbscrews at the back; then the panel slides back and tilts away.")  # fmt: skip
    add(
        "panel_bezel",
        by["bezel"],
        "Front bezel",
        [shift(2, 0, -310, 0)],
        "Unclips from four tabs once the side panel is off.",
    )
    add(
        "cable_sata",
        cable_sata(k),
        "SATA cables",
        [during(0.3, 0.55, shift(3, -190, 0, 0)), during(0.55, 0.8, shift(3, 0, -70, 390))],
        "From the motherboard to the SATA backplane.",
        ao=None,
    )
    add(
        "cable_ide",
        cable_ide(k),
        "IDE ribbon cable",
        [during(0.2, 0.45, shift(3, -250, 0, 0)), during(0.45, 0.75, shift(3, 0, -25, 330))],
        "Connects the DVD drive to the motherboard.",
        ao=None,
    )
    add(
        "cable_front",
        cable_front(k),
        "Front panel cables",
        # last of the three: back from behind the drive cage first, then out past it
        [during(0.4, 0.52, shift(3, 0, 15, 0)), during(0.52, 0.8, shift(3, -200, 0, 0)), during(0.8, 1, shift(3, 0, -275, 150))],
        "USB, FireWire, audio and the power button to the motherboard.",
        ao=None,
    )
    for n in (1, 2):
        add(f"hdd_{n}", hdd(k, n), f"Hard disk {n}", [shift(4, -250 - 40 * (n - 1), 0, 0)],
            "250 GB SATA disk in Sun's bracket. It pulls out of the side.")  # fmt: skip
    add(
        "cdrom",
        dvd(k),
        "DVD drive",
        [shift(4, 0, -235, 0)],
        "Slides out through the front once the green latch is lifted.",
    )
    add("io_board", [*by["io"], *io_board(k)], "Front I/O board", [during(0, 0.1, shift(4, 0, 0, 2.5)), during(0.1, 1, shift(4, 0, -195, 0))],
        "USB, FireWire, audio and the power button.")  # fmt: skip
    add("psu", [*by["psu"], *psu(k)], "Power supply",
        [shift(5, 0, -14, -9), shift(5, -230, 0, 0), shift(5, 0, 150, 215)], "AcBel 400 W, Sun part number 300-1794.")  # fmt: skip
    add(
        "cable_power",
        cable_power(k),
        "Power cables",
        # the leads swing back about their exit from the supply, so that they clear the drive cage in step 5
        [during(0, 0.1, shift(3, -26, 0, 0)), during(0.1, 0.2, hinge(3, (-6, 84, 350), (1, 0, 0), 8))],
        "Leave the box together with the power supply.",
        parent="psu",
        ao=None,
    )
    add("card_quadro", [*by["card"], *graphics(k)], "Graphics card", [shift(6, 0, -11, 0), shift(6, -60, -9, 0), shift(6, -280, 0, -40), hinge(6, (27, 110, 150), (0, 1, 0), 70)],
        "nVidia Quadro FX 1400, PCI Express x16.")  # fmt: skip
    add(
        "fan",
        fan(k),
        "System fan",
        [during(0, 0.3, shift(6, 0, -13, 0)), during(0.3, 1, shift(6, -220, 0, 0))],
        "92 mm Delta fan that blows out of the back.",
    )
    add("heatsink", heatsink(k), "CPU heatsink and fan", [shift(7, -350, 0, 0)],
        "Heat pipes, aluminium fins and an AVC fan.")  # fmt: skip
    for n in (1, 2):
        add(
            f"ram_{n}",
            dimm(k, n),
            f"Memory {n}",
            [shift(7, -270, 0, 16 * (n - 1))],
            "512 MB DDR400 ECC.",
        )
    add(
        "drive_cage",
        cage(k),
        "Drive cage",
        [during(0, 0.1, shift(8, 0, 3, 0)), during(0.1, 0.5, shift(8, -60, 0, 0)), during(0.5, 1, shift(8, -90, -3, 0))],
        "Holds the two hard disks above the lower grille.",
    )
    add(
        "backplane",
        backplane(k),
        "SATA backplane",
        [shift(8, -60, 0, 0)],
        "The disks plug straight into its connectors.",
    )
    add("mainboard", [*by["ports"], *mainboard(k)], "Motherboard", [shift(9, 0, -16, 0), shift(9, -200, 0, 0)],
        "Tyan Tomcat K8E (S2865) with the nVidia nForce4 Ultra chipset.", ao=(1024, 1024))  # fmt: skip
    add("ic_opteron", cpu(k), "AMD Opteron processor", [shift(10, -70, 0, 0)],
        "Socket 939, one 64-bit core.", "mainboard")  # fmt: skip
    add(
        "heatsink_chipset",
        chipset_sink(k),
        "Chipset heatsink",
        [shift(10, -40, 0, 0)],
        "Sits on the nForce4 Ultra, turned 45 degrees.",
        parent="mainboard",
    )
    add(
        "ic_bios",
        bios(k),
        "BIOS chip",
        [shift(10, -40, 0, 0)],
        "In a socket, so it can be replaced.",
        parent="mainboard",
    )
    add(
        "battery",
        battery(k),
        "CR2032 battery",
        [shift(10, -40, 0, 0)],
        "Keeps the clock and settings when the machine is off.",
        parent="mainboard",
    )
    return {"parts": parts, "steps": STEPS, "at": (292, 40, 0),
            "replaces": ["system", "cables", "monitor", "keyboard", "mouse", "screen"]}  # fmt: skip


def materials(a):
    m = ultra.materials(a)
    m["black"] = m["door"] = m["dark"]  # each material of a part is a draw call
    m["meshd"] = pl.material("meshd", "#3a3a3c", 0.6, tex=f"{a}/u20_mesh.png", blend=True)
    m["ins"] = pl.material("ins", "#ffffff", 0.48, tex=f"{a}/u20_in.png")
    return m
