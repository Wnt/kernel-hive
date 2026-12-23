"""The works of the ThinkPad X200 in the machine frame of x200_case.py: system board with its two faces, processor, cooler and fan,
ExpressCard cage, steel plates, and the small units round the board (memory, disk, wireless card, I/O card, speaker, coin cell).
Places: x200_layout.py; pictures: x200_inart.py; sources: x200.sources.md, "Inside".
ESTIMATE: heights and thicknesses; they are stacked to fill the closed case.
"""

import math

import geo
import pipeline as pl
from bits import Kit
from machines import x200_inart as pictures
from machines import x200_layout as lay
from machines.ibm5160_boards import Kit as Frame

T, L = lay.TOP, lay.LOW
KEYBACK = (-144.0, -59.5, 144.0, 92.5)  # what the picture of the keyboard's back covers
PALM = (-134.0, -92.0, 134.0, -44.0)


class Bench(Kit):
    """A Kit that can also build hanging from the underside, and rings of pins."""

    poly_bar = Frame.poly_bar

    def box(self, *a, **q):
        super().box(*a, **q)
        return self

    def low(self, x, y, z=L, turn=0):
        """Next parts hang from height z; labels read upright from below, with the machine's rear up."""
        return self.at(x, y, z, 180 + turn, 0, 180)

    def plate(self, pts, z0, z1, col, top=None):
        """Upright prism over an outline that runs counterclockwise."""
        n = self._add([(x, y, z) for z in (z0, z1) for x, y in pts])
        c = len(pts)
        for i in range(c):
            j = (i + 1) % c
            self.poly([n + i, n + j, n + c + j, n + c + i], col)
        self.poly([n + i for i in reversed(range(c))], col)
        self.poly([n + c + i for i in range(c)], top or col)

    def screw(self, r=2.4, z=0.0, h=1.0, col="steel"):
        self.tube([(r, z), (r, z + h * 0.6), (r * 0.8, z + h)], col, "z", 10)
        for w, d in ((r * 1.0, 0.45), (0.45, r * 1.0)):
            self.box(w, d, 0.05, "black", z=z + h)


class Works:
    def __init__(self, a, arts):
        self.m = pl.material("inside", "#ffffff", 0.55, 0, tex=f"{a}/x200_inside.png", shine=f"{a}/x200_shine.png")
        self.rects, self.patch = arts["xt"]["rects"], {k: tuple(v) for k, v in arts["xt"]["patch"].items()}
        # plain colours for solid objects; `swatch` turns them into patches of the picture in the end
        self.c = {
            n: pl.material("x_" + n, "#808080", 0.5) for n in ("mag", "magdark", "black", "blackp", "steel", "alu")
        }
        self.uv = {"x_" + n: self.patch[n] for n in self.c}

    def kit(self):
        return Bench(self.patch, self.rects)

    def at(self, sheet, x, y):
        """Place of the atlas that shows the point x, y of the machine."""
        u0, v0, u1, v1 = self.rects[sheet][0]
        x0, y0, x1, y1 = {"floor": pictures.FLOOR, "keyback": KEYBACK, "palm": PALM}.get(sheet, lay.AREA)
        p, q = (x - x0) / (x1 - x0), (y - y0) / (y1 - y0)
        if sheet in ("low", "keyback", "palm"):  # drawn as seen from below
            p = 1 - p
        p, q = (min(max(c, 0.001), 0.999) for c in (p, q))
        return u0 + (u1 - u0) * p, v0 + (v1 - v0) * q

    def dress(self, ob, side, top=None, bottom=None, only=None):
        """Colour of an object: the pictures `top` and `bottom` on what looks up and down, the patch `side` elsewhere.
        With `only`, faces that fail the test keep what they have."""
        me = ob.data
        if only is None:
            me.materials.clear()
        if self.m.name not in me.materials:
            me.materials.append(self.m)
        slot = me.materials.find(self.m.name)
        uv = pl.layer(me, "art").data
        for f in me.polygons:
            if only and not only(f):
                continue
            f.material_index = slot
            sheet = top if f.normal.z > 0.5 else bottom if f.normal.z < -0.5 else None
            for li in f.loop_indices:
                c = me.vertices[me.loops[li].vertex_index].co
                uv[li].uv = self.at(sheet, c.x, c.y) if sheet else self.patch[side]
        return ob

    def slab(self, name, pts, z0, z1, side, top=None, bottom=None, holes=()):
        ob = geo.prism(name, pts, "z", z0, z1, None)
        ob.data.materials.append(self.m)
        if holes:
            geo.cut(ob, list(holes))
        return self.dress(ob, side, top, bottom)


def hole(x, y, r, n=14):
    return geo.cylinder("c", r, -40, 40, "z", None, (x, y), n)


def hbox(x0, x1, y0, y1, z0=-40, z1=40):
    return geo.box("c", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), None, 0)


def ring(cx, cy, r, n=24, a0=0.0, a1=360.0):
    return [(cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n)]  # fmt: skip


# --- system board -------------------------------------------------------------------------------------


def bare(w):
    holes = [hole(x, y, r) for x, y, r, _ in lay.HOLES if y - r > lay.FRONT]
    holes += [hbox(x - a / 2, x + a / 2, y - b / 2, y + b / 2) for x, y, a, b in lay.SLOTS]
    holes.append(geo.prism("c", lay.WINDOW, "z", -40, 40, None))
    return w.slab("bits_board", lay.OUTLINE, L, T, "pcbg", "top", "low", holes)


def chips(k, table, place):
    for name, x, y, a, b, h, legs, n, pic in table:
        place(x, y)
        lift = 0.1 if legs else 0.0
        top = pic[2:] if pic.startswith("c:") else pic
        k.box(a, b, h - lift, "chip", z=lift, top=top, taper=0.12)
        if not legs:
            continue
        out = {"lqfp": 1.0, "bios": 1.4, "so8": 1.1, "fet": 0.45, "qfn": 0.25, "tsop": 0.7}[name]
        for along, half, span in (("x", a / 2, b), ("y", b / 2, a)):
            if legs not in (along, "q"):
                continue
            pitch = min(1.27, (span - 0.8) / max(1, n - 1))
            for i in range(n):
                q, t = (i - (n - 1) / 2) * pitch, pitch * 0.45
                for s in (-1, 1):
                    p = s * (half + out / 2)
                    k.box(
                        *((out, t) if along == "x" else (t, out)),
                        min(0.35, h * 0.3),
                        "pin",
                        *((p, q) if along == "x" else (q, p)),
                    )


def blocks(k, table, place):
    for x, y, a, b, h, col, ends in table:
        place(x, y)
        k.box(a, b, h, col, taper=min(0.4, h * 0.2))
        e = 0.6
        for s in (-1, 1):
            if ends == "x":
                k.box(e, b * 0.6, h * 0.55, "pin", x=s * (a / 2 + e / 2))
            else:
                k.box(a * 0.6, e, h * 0.55, "pin", y=s * (b / 2 + e / 2))


def bits_of(k, side, place):
    """The small parts: a body between two bright ends."""
    for x, y, a, b, kind in lay.small(side):
        if a * b < 0.55:
            continue  # the smallest are only drawn
        place(x, y)
        big = a * b > 3
        h = 1.2 if big and kind == "n" else 0.9 if big else 0.55
        col = "captan" if kind == "n" else "resistor"
        if a > b:
            k.box(a, b * 0.94, h * 0.94, "solder")
            k.box(a * 0.62, b, h, col)
        else:
            k.box(a * 0.94, b, h * 0.94, "solder")
            k.box(a, b * 0.62, h, col)


def upper(w):
    """Everything soldered to the upper side."""
    k = w.kit()

    def up(x, y, turn=0):
        return k.at(x, y, T, turn)

    chips(k, lay.TOP_CHIPS, up)
    blocks(k, lay.TOP_BLOCKS, up)
    bits_of(k, "top", up)
    x, y, size, mould = lay.ICH
    up(x, y).box(size, size, 0.7, "ichgreen", top="ich")
    q = w.rects["ich"][0]
    e = (size - mould) / 2 / size
    u0, v0, u1, v1 = (
        q[0] + (q[2] - q[0]) * e,
        q[1] + (q[3] - q[1]) * e,
        q[2] - (q[2] - q[0]) * e,
        q[3] - (q[3] - q[1]) * e,
    )
    k.box(mould, mould, 1.1, "chip", z=0.7, taper=0.4)
    f = mould / 2 - 0.45
    k.quad([(-f, -f, 1.82), (f, -f, 1.82), (f, f, 1.82), (-f, f, 1.82)], (u0, v0, u1, v1))
    up(13.8, -20.2).label("kbctag", 8, 8, z=1.22)
    # connectors: display lead, keyboard, a small one, the flat one for the cards on the right
    for x, y, a, b, h, n in (
        (-59.4, 45.9, 17.0, 5.6, 2.3, 25),
        (5.0, 9.0, 5.0, 15.0, 2.2, 20),
        (24.8, -16.0, 4.6, 5.6, 1.8, 6),
    ):
        up(x, y).box(a, b, h * 0.45, "socket")
        long = a > b
        for s in (-1, 1):
            k.box(a if long else 0.8, 0.8 if long else b, h, "socket", x=0 if long else s * (a / 2 - 0.4), y=s * (b / 2 - 0.4) if long else 0)  # fmt: skip
            k.box(0.9 if long else a, b if long else 0.9, h, "socket", x=s * (a / 2 - 0.45) if long else 0, y=0 if long else s * (b / 2 - 0.45))  # fmt: skip
        k.box(a - 3 if long else 1.6, 1.6 if long else b - 3, h * 0.8, "socket")
        for i in range(n):
            q = (i - (n - 1) / 2) * ((a if long else b) - 4) / (n - 1)
            for s in (-1, 1):
                k.box(
                    *((0.3, 0.5) if long else (0.5, 0.3)), h * 0.84, "gold", *((q, s * 0.85) if long else (s * 0.85, q))
                )
                k.box(
                    *((0.3, 0.8) if long else (0.8, 0.3)),
                    0.3,
                    "pin",
                    *((q, s * (b / 2 + 0.3)) if long else (s * (a / 2 + 0.3), q)),
                )
    up(27.8, -38.2).box(6.4, 25.4, 2.6, "socket")
    k.box(2.0, 24.0, 0.5, "wgrey", x=-1.8, z=2.6)
    k.box(3.0, 26.6, 2.0, "wgrey", x=-3.4)
    for i in range(30):
        k.box(1.0, 0.3, 0.3, "pin", x=3.6, y=(i - 14.5) * 0.8)
    up(-54.0, -53.4).box(6.0, 6.5, 3.0, "white")  # plug of the coin cell
    k.box(4.0, 1.4, 1.2, "socket", y=-2.7, z=1.0)
    # contacts of the card bay
    up(-75.0, -59.5).box(9.0, 32.0, 2.2, "socket", x=-1.5)
    k.box(5.0, 36.0, 3.4, "socket", x=5.5)
    for i in range(24):
        k.box(1.6, 0.35, 0.3, "pin", x=8.8, y=(i - 11.5) * 1.3)
    # serial ATA socket of the disk, half above and half below the board
    k.at(41.0, 23.5, -13.9).box(8.0, 41.0, 5.6, "socket")
    for y, b in ((-9.6, 13.0), (6.4, 17.0)):
        k.box(1.4, b, 1.2, "socket", x=3.7, y=y, z=2.2)
        for i in range(int(b / 1.27) - 1):
            k.box(0.6, 0.5, 0.2, "gold", x=3.6, y=y - b / 2 + 1.4 + 1.27 * i, z=3.4)
    return k.make("bits_upper", w.m)


def lower(w):
    """Everything soldered to the underside. X runs to the left in the frame of a hanging part."""
    k = w.kit()
    low = k.low
    chips(k, lay.LOW_CHIPS, low)
    blocks(k, lay.LOW_BLOCKS, low)
    bits_of(k, "low", low)
    x, y, s = lay.GMCH
    low(x, y).box(s, s, 1.2, "gmch", top="gmch")
    a, b, c, d = lay.GMCH_DIE
    low(a, b).box(c, d, 2.0, "die", taper=0.15)
    for i in range(6):  # capacitors round the die
        for q in (-13.4, 13.4):
            low(x + q, y - 10 + 4 * i).box(1.7, 0.9, 1.7, "captan")
            low(x - 10 + 4 * i, y + q).box(0.9, 1.7, 1.7, "captan")
    # memory: two sockets back to back
    y0, y1 = lay.MEMORY_Y
    mid = (y0 + y1) / 2
    for n, (x, way) in enumerate(lay.MEMORY):
        low(x, mid).box(6.6, y1 - y0, 1.5, "socket")
        k.box(4.4, y1 - y0, 3.0, "socket", x=way * 1.1, z=1.5)  # towards the other socket; the contacts face away
        k.box(2.2, y1 - y0, 1.0, "socket", x=-way * 2.2, z=3.5)
        for i in range(50):
            q = -33.5 + 1.34 * i
            k.box(2.4, 0.5, 0.3, "gold", x=-way * 4.2, y=q)
            k.box(2.0, 0.4, 0.2, "gold", x=-way * 2.2, y=q, z=1.55)
        if n:
            low(x, mid, L, 90).label("socktag", 40, 3.6, y=-way * 1.1, z=4.52)
        for s in (-1, 1):  # sprung arms that hold the module
            low(x, mid + s * 36.2)
            k.box(20.0, 0.7, 3.4, "steel", x=-way * 12.0)
            k.box(4.0, 4.0, 1.0, "steel", x=-way * 14.0, y=-s * 0.2)
            k.box(3.4, 2.2, 0.6, "steel", x=-way * 20.6, y=s * 0.4, z=3.4)
    # docking connector, reaching through the bottom of the case
    x, y, a, b = lay.DOCK
    low(x, y).box(a, b, 3.0, "socket")
    k.box(a - 6, b - 3.4, 3.6, "socket", z=3.0)
    for s in (-1, 1):
        k.box(a - 14, 0.9, 0.2, "wgrey", y=s * 2.3, z=6.6)
        for i in range(8):
            k.box(1.8, 0.7, 2.6, "steel", x=-20 + 5.7 * i, y=s * 6.7)
    # battery contacts, SIM card, coil, isolating transformer
    low(-29.0, 48.0).box(22.4, 6.0, 4.6, "socket")
    for i in range(8):
        k.box(0.9, 5.6, 0.7, "gold", x=-9.4 + 2.7 * i, y=5.6, z=2.4)
    low(-59.5, 45.4).box(18.0, 19.0, 0.4, "socket")
    k.box(16.4, 13.0, 1.4, "steel", y=-2.4)
    for i in range(3):
        k.box(2.0, 4.6, 1.0, "gold", x=-4 + 4 * i, y=6.0)
    low(26.3, 36.2).tube([(4.6, 0.2), (4.6, 0.8), (4.2, 1.0), (4.2, 3.4), (3.7, 3.7)], "coil", "z", 18)
    low(-108.5, 23.2).box(17.6, 7.6, 3.6, "chip", taper=0.2)
    for s in (-1, 1):
        for i in range(4):
            k.box(1.0, 1.4, 0.8, "pin", x=-6.9 + 4.6 * i, y=s * 4.4)
    for x, y, a, b, h, n in ((-83.5, 31.0, 9.0, 5.0, 3.6, 5), (-84.5, 23.6, 7.6, 4.0, 2.6, 3)):  # mains lead, fan
        low(x, y).box(a, b, h, "cream", taper=0.2)
        k.box(a - 1.6, 1.4, 0.05, "socket", z=h, y=0.6)
        for i in range(n):
            k.box(0.6, 1.2, 0.5, "pin", x=(i - (n - 1) / 2) * 1.6, y=-b / 2 - 0.6)
    # card sockets: one at the window, two along the right-hand edge
    for x, y, long, short, across in (
        (4.5, 21.8, 31.0, 8.0, True),
        (32.6, -32.5, 31.0, 8.6, False),
        (32.6, -67.0, 30.0, 8.6, False),
    ):
        low(x, y, L, 0 if across else 270).box(long, short, 3.6, "socket", taper=0.2)
        for i in range(26):
            k.box(0.4, 0.9, 0.3, "gold", x=-long / 2 + 2 + (long - 4) * i / 25, y=-short / 2 - 0.4)
        k.box(long - 3, 1.0, 1.2, "black", y=short / 2 + 0.02, z=1.0)
        for s in (-1, 1):
            k.box(2.4, 5.0, 1.0, "pin", x=s * (long / 2 + 1.0), y=-1)
    for x, y in ((-17.0, 17.8), (-70.7, 26.4)):
        low(x, y).box(4.2, 2.8, 2.2, "gold", taper=0.5)
    low(-139.3, -70.5).box(3.0, 8.0, 2.4, "steel")
    k.box(1.6, 5.0, 0.3, "orange", z=2.4)
    # bodies of the sockets at the left-hand edge; their mouths are the closed machine's own
    for y, a, z0, z1, x1, col in (
        (25.2, 13.3, -13.0, -7.0, -131.0, "steel"),
        (-51.5, 13.3, -15.7, -9.8, -131.0, "steel"),
        (-31.5, 15.6, -15.9, -6.9, -132.0, "steel"),
        (-2.0, 31.0, -15.8, -8.2, -136.4, "socket"),
    ):
        k.at((-143.4 + x1) / 2, y, z0).box(x1 + 143.4, a, z1 - z0, col, floor=True)
    k.at(-139.9, -31.5, -17.3).box(15.0, 15.8, 0.3, "steel", floor=True)
    k.at(-139.4, -2.0, -16.0).box(6.0, 26.0, 0.4, "steel", floor=True)
    return k.make("bits_lower", w.m)


def processor(w):
    k = w.kit()
    x, y, s = lay.CPU
    k.low(x, y).box(s, s, 1.2, "cpugreen", top="cpu")
    a, b, c, d = lay.CPU_DIE
    k.low(a, b).box(c, d, 2.0, "die", taper=0.15)
    return k.make("bits_cpu", w.m)


# --- cooling ------------------------------------------------------------------------------------------

FAN, FR = (-107.4, 69.2), 32.4
PIPE = [(-139.0, 40.0), (-133.5, 32.0), (-124.0, 19.5), (-113.0, 8.0), (-104.0, -4.0), (-98.0, -17.0), (-93.5, -31.0), (-90.5, -45.0), (-90.0, -54.0)]  # fmt: skip


def fan_outline(grow=0.0):
    r = FR + grow
    return [
        *ring(*FAN, r, 26, -115, 125),
        (-124.0, 97.0 + grow),
        (-136.4, 90.0 + grow),
        (-136.4, 38.0 - grow),
        (-122.0, 38.6 - grow),
    ]


def heatsink(w):
    """Copper plates on both chips, one flat heat pipe, the fins at the side, and the copper sheet that closes the fan from below."""
    k = w.kit()
    z = -12.3
    x, y, _ = lay.CPU
    k.plate(
        [(x - 15, y - 13), (x + 15, y - 15), (x + 16, y + 13), (x + 8, y + 15), (x - 13, y + 13)], z - 0.8, z, "copper"
    )
    for hx, hy in lay.COOLER_HOLES:
        k.at().poly_bar((x + (hx - x) * 0.5, y + (hy - y) * 0.5, z - 0.85), (hx, hy, z - 0.85), 9.0, 0.8, "copper")
        k.at(hx, hy).tube([(1.7, z), (1.7, L - 0.05)], "steel", "z", 10)
        k.low(hx, hy, z - 0.8).screw(3.6, 0, 1.2)
    x, y, _ = lay.GMCH
    k.at().plate(
        [(x - 15, y - 14), (x + 14, y - 15), (x + 15, y + 12), (x + 3, y + 15), (x - 15, y + 13)], z - 0.7, z, "copper"
    )
    for hx, hy in lay.COOLER_LOW:
        k.at().poly_bar((x + (hx - x) * 0.4, y + (hy - y) * 0.4, z - 0.75), (hx, hy, z - 0.75), 6.0, 0.7, "copper")
        k.at(hx, hy).tube([(1.5, z), (1.5, L - 0.05)], "steel", "z", 10)
        k.low(hx, hy, z - 0.7).screw(2.7, 0, 1.0)
    for x, y in ((lay.CPU[0] + 11, lay.CPU[1] - 9), (lay.CPU[0] - 12, lay.CPU[1] - 4)):  # raised fields of the plate
        k.at(x, y).box(5, 8, 0.4, "copper", z=z - 1.2, floor=True)
    # heat pipe: a flat tube with round sides
    pts = [geo.Vector((*p, 0)) for p in PIPE]
    path = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for t in (0, 0.25, 0.5, 0.75):
            path.append(
                0.5
                * (
                    2 * p1
                    + (p2 - p0) * t
                    + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t
                    + (3 * p1 - p0 - 3 * p2 + p3) * t**3
                )
            )
    path.append(pts[-1])
    rows, cz = [], z - 2.1
    k.at()
    for i, p in enumerate(path):
        d = (path[min(i + 1, len(path) - 1)] - path[max(i - 1, 0)]).normalized()
        s = geo.Vector((-d.y, d.x, 0))
        f = 0.55 if i in (0, len(path) - 1) else 1.0
        rows.append(
            k._add(
                [
                    p + s * a * f + geo.Vector((0, 0, cz + b * f))
                    for a, b in (
                        (-4, -0.5),
                        (-3.2, -1.25),
                        (3.2, -1.25),
                        (4, -0.5),
                        (4, 0.5),
                        (3.2, 1.25),
                        (-3.2, 1.25),
                        (-4, 0.5),
                    )
                ]
            )
        )
    for i, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
        for j in range(8):
            k.poly(
                [a + j, a + (j + 1) % 8, b + (j + 1) % 8, b + j],
                "pipegrey" if 5 < i < 26 and j in (1, 0, 2) else "pipe",
            )
    k.poly([rows[0] + j for j in reversed(range(8))], "pipe")
    k.poly([rows[-1] + j for j in range(8)], "pipe")
    # fins between two sheets
    for i in range(41):
        k.at(-140.2, 39.5 + 1.1 * i).box(6.0, 0.3, 8.0, "fin", z=-15.5)
    k.at(-140.2, 61.5).box(6.4, 46.0, 0.35, "blackp", z=-7.6, floor=True)  # black film with a small label
    k.box(4.6, 11.0, 0.04, "white", y=11.0, z=-7.25)
    k.box(6.4, 46.0, 0.35, "pipegrey", z=-15.8, floor=True)
    ob = k.make("bits_heatsink", w.m)
    sheet = w.slab("bits_sheet", fan_outline(0.1), -15.75, -15.3, "copper", None, None, [hole(*FAN, 23.0, 36)])
    k = w.kit()
    for deg in (-70, 20, 110):
        a = math.radians(deg)
        k.low(FAN[0] + 29.4 * math.cos(a), FAN[1] + 29.4 * math.sin(a), -15.75).screw(1.5, 0, 0.5)
    return [ob, sheet, k.make("bits_sheetscrews", w.m)]


def fan(w):
    """Black housing, open round the rotor on both sides."""
    cx, cy = FAN
    house = w.slab(
        "bits_house",
        fan_outline(),
        -15.25,
        -7.2,
        "blackp",
        None,
        None,
        [hole(cx, cy, 24.6, 40), hbox(-150, -130, 39.5, 84, -14.6, -8.0)],
    )
    k = w.kit()
    for z, turn, place in ((-9.4, 0, k.at), (-13.6, 0, None)):
        if place:
            k.at(cx, cy, z)
        else:
            k.low(cx, cy, z)
        n = 30
        u0, v0, u1, v1 = w.rects["fan"][0]
        q = ring(0, 0, 24.4, n)
        i = k._add([(x, y, 0) for x, y in q])
        k.poly(
            list(range(i, i + n)),
            [((u0 + u1) / 2 + x / 50 * (u1 - u0), (v0 + v1) / 2 + y / 50 * (v1 - v0)) for x, y in q],
        )
        k.tube([(10.2, 0.05), (10.2, 1.5), (9.6, 1.9)], "rotor", "z", 26)
        q = ring(0, 0, 6.8, n)
        u0, v0, u1, v1 = w.rects["fanlabel"][0]
        if place:
            i = k._add([(x, y, 1.95) for x, y in q])
            k.poly(
                list(range(i, i + n)),
                [((u0 + u1) / 2 + x / 13.9 * (u1 - u0), (v0 + v1) / 2 + y / 13.9 * (v1 - v0)) for x, y in q],
            )
    k.at()
    for i, col in enumerate(("wred", "wblack", "yellow")):  # lead to the board
        k.wire(
            [
                (cx + 14, cy - 27.6 + i * 0.6, -14.2),
                (cx + 19, cy - 33.0 + i * 0.7, -13.6),
                (-84.6 + i * 1.5, 27.6, -12.4),
                (-84.6 + i * 1.5, 25.6, -11.8),
            ],
            0.4,
            col,
            5,
        )
    return [house, k.make("bits_rotor", w.m)]


# --- plates and cages ------------------------------------------------------------------------------------


def shield(w):
    """Steel over the board: the holder of the display lead, the strips round the window, the sheet beside the disk, and the frame
    that the cooler's screws pull against."""
    z0, z1 = -7.4, -6.95
    x, y, _ = lay.CPU
    out = [
        w.slab("bits_s1", [(-93.0, 14.0), (-42.0, 12.0), (-42.0, 19.0), (22.0, 19.0), (22.0, 57.0), (17.0, 57.0), (17.0, 54.0), (-10.6, 54.0), (-10.6, 57.0), (-32.0, 57.0), (-32.0, 36.0), (-88.0, 36.0), (-93.0, 32.0)], z0, z1, "steel", None, None,
               [hbox(-10.4, 17.0, 25.5, 51.5), hole(-80.0, 20.0, 1.2), hole(-20.0, 50.0, 1.2)]),
        w.slab("bits_s2", [(-79.0, 40.5), (-39.5, 40.5), (-39.5, 51.8), (-79.0, 51.8)], z0, z1, "steel", None, None, [hbox(-69.0, -50.0, 41.8, 50.4), hole(-73.2, 46, 1.5), hole(-45.5, 46, 1.5)]),
        w.slab("bits_s3", [(36.0, -9.0), (47.0, -9.0), (47.0, 43.0), (36.0, 43.0)], z0, z1, "alu", None, None, [hole(42.6, -5 + 5.1 * i, 1.7) for i in range(10)]),
        w.slab("bits_s4", geo.rrect(34, 33, 4, 3, x, y), -7.75, z1, "steel", None, None, [geo.prism("c", geo.rrect(23, 20.5, 3, 3, x, y), "z", -40, 40, None)]),
    ]  # fmt: skip
    k = w.kit()
    for hx, hy in lay.COOLER_HOLES:
        k.at().poly_bar((x + (hx - x) * 0.62, y + (hy - y) * 0.62, z0 - 0.2), (hx, hy, z0 - 0.2), 7.4, 0.5, "steel")
        k.at(hx, hy, z0 - 1.0).tube([(3.7, 0), (3.7, 1.55), (1.3, 1.6)], "steel", "z", 16)
    for hx, hy in ((-73.2, 46), (-45.5, 46)):
        k.at(hx, hy, z1).screw(2.4, 0, 0.35, "resistor")
    k.at().poly_bar((22, 24, z0 + 0.05), (37, 24, z0 + 0.05), 9.0, 0.4, "steel")
    k.poly_bar((-93, 24, z0 + 0.05), (-88, 40.8, z0 + 0.05), 5.0, 0.4, "steel")
    return [*out, k.make("bits_shield", w.m)]


def cage(w):
    """ExpressCard cage: a steel frame with a black plastic tray inside, on the front left corner of the board."""
    holes = [
        hbox(-140.5, -108.5, -66.0, -44.0),
        hbox(-140.5, -108.5, -90.0, -70.5),
        hbox(-94.0, -80.5, -68.0, -44.0),
        hbox(-104.0, -98.5, -52.0, -43.0),
        hbox(-104.0, -98.5, -72.0, -56.0),
        hbox(-104.0, -100.0, -90.0, -78.0),
    ]
    steel = w.slab(
        "bits_cage",
        [(-146.0, -94.2), (-94.0, -94.2), (-94.0, -80.0), (-76.0, -80.0), (-76.0, -40.6), (-146.0, -40.6)],
        -3.7,
        -3.3,
        "steel",
        None,
        None,
        holes,
    )
    k = w.kit()
    for x0, x1, y0, y1 in ((-146, -76, -41.0, -40.6), (-146, -94, -94.2, -93.8)):
        k.at((x0 + x1) / 2, (y0 + y1) / 2).box(x1 - x0, y1 - y0, 4.4, "steel", z=-8.0, floor=True)
    k.at(-111.5, -67.4, -9.0).box(68.0, 52.0, 1.0, "blackp")
    for y in (-68.3, -91.4, -43.0):
        k.at(-111.0, y, -8.0).box(66.0, 2.6, 4.2, "blackp")
    k.at(-106.4, -67.4, -8.0).box(3.0, 48.0, 4.0, "blackp")
    k.at(-124.5, -56, -8.0).box(9, 9, 1.4, "blackp", taper=1).screw(2.2, 1.4, 0.5)
    k.at(-124.5, -80, -8.0).box(9, 9, 1.4, "blackp", taper=1).screw(2.2, 1.4, 0.5)
    k.at(-120.0, -42.8, -3.3).box(9.0, 1.4, 0.5, "steel")
    k.at(-120.0, -92.0, -3.3).box(9.0, 1.4, 0.5, "steel")
    for x, y in ((-78.6, -42.8), (-78.6, -77.6)):
        k.at(x, y, -3.3).screw(1.7, 0, 0.4)
    return [steel, k.make("bits_tray", w.m)]
