"""Small electronic parts for the insides of the HQ machines.

A `Kit` collects boxes, tubes, chips, resistors and capacitors into ONE mesh with ONE
material: every face samples a flat colour patch or a label of the machine's `inside`
atlas (`patches` in the artwork stage), so a full circuit board stays at a few draws.
Units and axes as in geo.py; `kit.at` places the next parts.
"""

import math

try:
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bpy = Matrix = Vector = None

import geo

# colour name -> sRGB; the artwork stage paints one patch for each
PATCHES = {
    "chip": (43, 42, 44), "socket": (27, 27, 29), "pin": (186, 186, 180), "solder": (205, 207, 204),
    "disc": (150, 86, 48), "cap": (26, 26, 30), "captop": (196, 198, 200), "capgrey": (150, 146, 140),
    "bead": (58, 60, 66), "resistor": (190, 142, 92), "white": (226, 224, 214), "red": (150, 40, 34),
    "black": (30, 30, 31), "gold": (196, 170, 104), "plate": (178, 180, 178), "glass": (176, 186, 184),
    "crystal": (188, 190, 190), "pcbedge": (92, 104, 62), "pcbback": (30, 78, 52), "phenol": (104, 54, 32),
    "brass": (176, 150, 92), "transistor": (36, 36, 38), "blue": (52, 92, 150), "darkgreen": (20, 52, 44),
}  # fmt: skip


class Kit:
    def __init__(self, uv, rects=None):
        self.uv, self.rects = uv, rects or {}
        self.v, self.f, self.t, self.m = [], [], [], Matrix.Identity(4)

    def at(self, x=0, y=0, z=0, rz=0.0, ry=0.0, rx=0.0):
        self.m = Matrix.Translation((x, y, z))
        for deg, ax in ((rz, "Z"), (ry, "Y"), (rx, "X")):
            if deg:
                self.m = self.m @ Matrix.Rotation(math.radians(deg), 4, ax)
        return self

    def _add(self, pts):
        n = len(self.v)
        self.v += [self.m @ Vector(p) for p in pts]
        return n

    def poly(self, idx, col):
        """`col` is a patch name or one uv a corner."""
        self.f.append(idx)
        self.t.append([self.uv[col]] * len(idx) if isinstance(col, str) else col)

    def quad(self, pts, rect):
        n = self._add(pts)
        u0, v0, u1, v1 = self.rects[rect][0] if isinstance(rect, str) else rect
        self.poly([n, n + 1, n + 2, n + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])

    def label(self, name, w, h, x=0, y=0, z=0):
        """Printed face looking up."""
        self.quad(
            [
                (x - w / 2, y - h / 2, z),
                (x + w / 2, y - h / 2, z),
                (x + w / 2, y + h / 2, z),
                (x - w / 2, y + h / 2, z),
            ],
            name,
        )

    def box(self, w, d, h, col, x=0, y=0, z=0, top=None, taper=0.0, floor=False):
        """Box standing on z, `taper` narrower at the top."""
        a, b, t = w / 2, d / 2, taper
        n = self._add([(x - a, y - b, z), (x + a, y - b, z), (x + a, y + b, z), (x - a, y + b, z),
                       (x - a + t, y - b + t, z + h), (x + a - t, y - b + t, z + h), (x + a - t, y + b - t, z + h),
                       (x - a + t, y + b - t, z + h)])  # fmt: skip
        for i in range(4):
            j = (i + 1) % 4
            self.poly([n + i, n + j, n + 4 + j, n + 4 + i], col)
        if top and top in self.rects:
            u0, v0, u1, v1 = self.rects[top][0]
            self.poly([n + 4, n + 5, n + 6, n + 7], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])
        else:
            self.poly([n + 4, n + 5, n + 6, n + 7], top or col)
        if floor:
            self.poly([n + 3, n + 2, n + 1, n], col)

    def tube(self, prof, col, axis="z", n=12, strip=None):
        """Turned part along `axis`: prof = (radius, distance[, colour of the band after it])."""
        rings = []
        for q in prof:
            r, d = q[0], q[1]
            ring = []
            for i in range(n):
                a = 2 * math.pi * i / n
                c, s = r * math.cos(a), r * math.sin(a)
                ring.append({"z": (c, s, d), "x": (d, c, s), "y": (s, d, c)}[axis])
            rings.append(self._add(ring))
        lo, hi = prof[0][1], prof[-1][1]
        for k, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
            band = prof[k][2] if len(prof[k]) > 2 else col
            for i in range(n):
                j = (i + 1) % n
                uv = band
                if strip and band == col:
                    u0, v0, u1, v1 = self.rects[strip][0]
                    x0, x1 = ((prof[q][1] - lo) / (hi - lo) for q in (k, k + 1))
                    y1, y0 = 1 - i / n, 1 - (i + 1) / n
                    uv = [(u0 + (u1 - u0) * x, v0 + (v1 - v0) * y) for x, y in ((x0, y1), (x0, y0), (x1, y0), (x1, y1))]
                self.poly([a + i, a + j, b + j, b + i], uv)
        last = prof[-1][2] if len(prof[-1]) > 2 else col
        self.poly([rings[0] + i for i in reversed(range(n))], col)
        self.poly([rings[-1] + i for i in range(n)], last)

    def wire(self, pts, r=0.35, col="pin", n=4):
        """Thin lead through points."""
        rings = []
        for i, p in enumerate(pts):
            d = Vector(pts[min(i + 1, len(pts) - 1)]) - Vector(pts[max(i - 1, 0)])
            s = d.cross(Vector((0.31, 0.52, 0.79))).normalized()
            u = d.cross(s).normalized()  # this way round the faces look outwards
            rings.append(
                self._add(
                    [
                        Vector(p) + (s * math.cos(2 * math.pi * k / n) + u * math.sin(2 * math.pi * k / n)) * r
                        for k in range(n)
                    ]
                )
            )
        for a, b in zip(rings, rings[1:], strict=False):
            for i in range(n):
                j = (i + 1) % n
                self.poly([a + i, a + j, b + j, b + i], col)

    # --- components; origin is the middle, on the board ----------------------

    def dip(self, pins, wide, label=None, socket=False, z=0.0):
        """Chip with its pins along y. wide = 7.62 or 15.24 mm between the rows."""
        ln = pins / 2 * 2.54
        bw = wide - 1.3
        if socket:
            self.box(wide + 2.2, ln + 0.6, 3.6, "socket", z=z)
            z += 3.6
        z0, h = z + 0.5, 3.7
        a, b = bw / 2, ln / 2 + 0.5
        n = self._add([(sx * (a - i), sy * (b - i), zz) for zz, i in ((z0, 0.35), (z0 + h * 0.45, 0), (z0 + h, 0.35))
                       for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])  # fmt: skip
        for k in (0, 4):
            for i in range(4):
                j = (i + 1) % 4
                self.poly([n + k + i, n + k + j, n + k + 4 + j, n + k + 4 + i], "chip")
        self.poly([n + 3, n + 2, n + 1, n], "chip")
        top = "chip"
        if label:
            u0, v0, u1, v1 = self.rects[label][0]
            top = [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
        self.poly([n + 8, n + 9, n + 10, n + 11], top)
        zp = z0 + h * 0.45
        foot = -3.2 if socket else -0.2  # legs show once the chip is lifted
        for s in (-1, 1):
            for i in range(pins // 2):
                y = -ln / 2 + 1.27 + i * 2.54
                x0, x1 = s * (a - 0.1), s * (wide / 2 + 0.25)
                q = 0.7
                k = self._add([(x0, y - q, zp), (x0, y + q, zp), (x1, y + q, zp), (x1, y - q, zp),
                               (x1, y + q, zp - 1.6), (x1, y - q, zp - 1.6), (x1, y + 0.28, zp - 2.2), (x1, y - 0.28, zp - 2.2),
                               (x1, y + 0.28, z + foot), (x1, y - 0.28, z + foot)])  # fmt: skip
                for idx in ((0, 3, 2, 1), (3, 5, 4, 2), (5, 7, 6, 4), (7, 9, 8, 6)):
                    self.poly([k + j for j in idx], "pin")

    def axial(self, length, r, span, col="resistor", strip=None, z=None, n=8):
        """Resistor, diode or ferrite bead lying along x with bent leads."""
        z = r + 0.35 if z is None else z
        keep = self.m
        self.m = keep @ Matrix.Translation((0, 0, z))
        h = length / 2
        self.tube([(r * 0.6, -h), (r, -h + r * 0.4), (r, h - r * 0.4), (r * 0.6, h)], col, "x", n, strip)
        self.m = keep
        for s in (-1, 1):
            self.wire([(s * h * 0.95, 0, z), (s * (span / 2 - 0.5), 0, z), (s * span / 2, 0, -0.2)], 0.32)
        return self

    def disc(self, dia=8.0, lean=50.0, th=2.6):
        """Ceramic disc on two leads along x, leaning over towards +y."""
        keep = self.m
        for s in (-1, 1):
            self.wire([(s * 2.5, 0, -0.2), (s * 2.1, 0.3, 1.9)], 0.3)
        self.m = (
            keep
            @ Matrix.Translation((0, 0, 1.6))
            @ Matrix.Rotation(math.radians(-lean), 4, "X")
            @ Matrix.Translation((0, 0, dia * 0.45))
        )
        r = dia / 2
        self.tube(
            [(r * 0.55, -th / 2), (r * 0.93, -th * 0.33), (r, 0), (r * 0.93, th * 0.33), (r * 0.55, th / 2)],
            "disc",
            "y",
            12,
        )
        self.m = keep

    def can(self, dia, h, col="cap", strip=None, z=0.4):
        """Upright electrolytic capacitor."""
        r = dia / 2
        self.tube(
            [
                (r * 0.9, z),
                (r, z + 0.5),
                (r * 0.93, z + 1.3),
                (r, z + 1.9),
                (r, z + h - 0.5),
                (r * 0.86, z + h, "captop"),
            ],
            col,
            "z",
            14,
            strip,
        )

    def screw(self, r=2.6, z=0.0, h=1.8):
        self.tube([(r, z), (r, z + h * 0.5), (r * 0.6, z + h)], "solder", "z", 12)
        for w, d in ((r * 1.1, 0.5), (0.5, r * 1.1)):
            self.box(w, d, 0.06, "black", z=z + h)

    def make(self, name, mat, angle=40):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        lay = me.uv_layers.new(name="art").data
        i = 0
        for uvs in self.t:
            for uv in uvs:
                lay[i].uv = uv
                i += 1
        me.materials.append(mat)
        ob = bpy.data.objects.new(name, me)
        bpy.context.collection.objects.link(ob)
        geo.shade(ob, math.radians(angle))
        return ob
