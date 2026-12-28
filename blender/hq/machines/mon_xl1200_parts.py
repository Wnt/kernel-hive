"""Components on the boards inside the Symbolics console display: one mesh a board, every face from the atlas of mon_xl1200_inart.
Places come from mon_xl1200_layout.py."""

import math

import geo

from machines import ibm5160_boards as xt

try:
    from mathutils import Matrix
except ImportError:
    Matrix = None

ABOVE = ((1, 0, 0), (0, 1, 0), (0, 0, 1))  # seen from above, the rear up
FRONT = ((1, 0, 0), (0, 0, -1), (0, 1, 0))  # rows of the matrix: a to the right, h up, parts to the front
REAR = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))  # seen from behind


class Kit(xt.Kit):
    def lying(self, r, ln, col, z=None, n=14, band=None):
        """Can on its side along x."""
        keep = self.m
        self.m = keep @ Matrix.Translation((0, 0, r + 0.4 if z is None else z))
        h = ln / 2
        prof = [
            (r * 0.86, -h, "band"),
            (r, -h + 0.5),
            (r, -h + 2.0),
            (r * 0.93, -h + 2.6),
            (r, -h + 3.2),
            (r, h - 0.5),
            (r * 0.8, h),
        ]
        self.tube(prof if band is None else [*prof[:5], (r, h - 6, band), *prof[5:]], col, "x", n)
        self.m = keep
        for s in (-1, 1):
            q = r + 0.4 if z is None else z
            self.wire([(s * h * 0.96, 0, q), (s * (h + 2.2), 0, q), (s * (h + 2.8), 0, -0.2)], 0.35)

    def ring(self, r0, r1, z, col, axis="z", n=20, seg=8, x=0, y=0):
        """Ring of radius r0, r1 thick, its middle at the height z."""
        pts = []
        for i in range(n + 1):
            q = 2 * math.pi * i / n
            c, s = r0 * math.cos(q), r0 * math.sin(q)
            pts.append({"z": (x + c, y + s, z), "x": (x, y + c, z + s), "y": (x + c, y, z + s)}[axis])
        self.wire(pts, r1, col, seg)

    def turned(self, prof, col, axis="z", n=16, x=0, y=0, z=0):
        keep = self.m
        self.m = keep @ Matrix.Translation((x, y, z))
        self.tube(prof, col, axis, n)
        self.m = keep


def res(k, col, ln=6.4, r=1.25, span=11.0):
    k.axial(ln, r, span, col, n=6)


def _coils(k, kind, kw):
    if kind == "toroid":
        r = kw["r"]
        k.ring(r * 0.68, r * 0.34, r * 0.36 + 1, kw["col"], n=18, seg=8)
        if r > 12:
            k.box(r * 2.0, 7, 5, "ivory", y=-r * 0.8, z=0.2)
            k.box(6, r * 2.1, 4, "ivory", z=0.2)
    elif kind == "ring":
        k.turned([(13.5, 0.2), (13.5, 9), (12.6, 10)], "ivory", n=20)
        k.turned([(10.6, 10), (10.6, 10.6)], "yellowbox", n=20)
        k.box(5, 30, 2.0, "ivory", z=10.6)
    elif kind == "bobbin":
        r = kw["r"]
        k.turned([(r, 0.4), (r, 26)], "blackplastic", n=20)
        k.turned([(r * 1.06, 26), (r * 1.06, 28.4), (r * 0.98, 29)], "white", n=20)
        k.turned([(2.4, 29), (2.4, 29.1)], "black", n=8)
        for s in (-1, 1):
            k.box(2.2, r * 0.36, 0.3, "copper", y=s * r * 0.72, z=28.95)
    elif kind == "transformer":
        k.box(56, 52, 6, "blackplastic", z=0.4)
        k.box(50, 42, 26, "blackplastic", z=6)
        k.box(52, 13, 9, "heat", y=22, z=16)
        k.box(52, 13, 9, "heat", y=-22, z=16)
        k.box(17.5, 53, 34.4, "tape", z=2)
        k.quad([(-13, 14, 36.6), (13, 14, 36.6), (13, 22, 36.6), (-13, 22, 36.6)], "tapemark")
    elif kind == "coil_core":
        k.box(15.6, 19, 12, "white", z=0.4)
        k.box(12, 13, 5, "yellowbox", z=12)
        k.box(4.4, 17, 6, "tincan", z=12.2)
    elif kind == "driver":
        k.box(25, 27, 5, "ivory", z=0.4)
        k.turned([(13.4, 5), (13.4, 20), (12.6, 21)], "ivory", n=20)
        k.box(8.4, 32, 24, "yellowbox", y=4, z=1)
    elif kind == "linearity":
        k.box(13.6, 17, 14, "ivory", y=-9, z=0.4)
        k.turned([(5.0, 14.4), (5.0, 15.6), (2, 15.8)], "cap", n=16, y=-9)
        k.turned([(4.0, -10), (4.0, 10)], "copper", "y", 12, y=12, z=6)
        k.turned([(2.6, -13), (2.6, 13)], "blackplastic", "y", 10, y=12, z=6)


def _blocks(k, kind, kw):
    if kind == "orangecap":
        k.box(kw["w"], kw["d"], kw["h"], kw.get("col", "orangecap"), z=0.4, taper=1.0)
        if kw.get("col") == "yellowbox":
            k.label("x2", 30, 14, z=kw["h"] + 0.45)
    elif kind == "boxcap":
        k.box(kw["w"], kw["d"], kw["h"], "ivory", z=0.4, taper=0.3)
    elif kind == "yellowcap":
        k.box(5.4, 2.5, 6.0, "yellowcap", z=1.6, taper=0.2)
        for s in (-1, 1):
            k.wire([(s * 2.5, 0, -0.2), (s * 2.5, 0, 2.0)], 0.28)
    elif kind == "yellowdip":
        k.box(5.6, 3.0, 4.6, "yellowdip", z=1.0, taper=1.0)
    elif kind == "mica":
        k.box(12.0, 4.4, 9.0, kw.get("col", "mica"), z=1.2, taper=1.5)
    elif kind == "block":
        k.box(kw["w"], kw["d"], kw["h"], kw["col"], z=0.4)
    elif kind == "multi":
        k.box(9.6, 5.0, 10, kw.get("col", "white"), z=0.4)
        k.turned([(1.1, 10.4), (1.1, 10.8)], "brass", n=8, x=3.2)
    elif kind == "pot":
        k.box(9.6, 9.6, 5.4, kw["col"], z=0.4)
        k.turned([(2.4, 5.8), (2.4, 6.3)], "black", n=10)
    elif kind == "focus":  # stands on edge, its knob to the side
        k.box(3.0, 25.0, 25.0, "white", z=0.6, taper=0.2)
        k.turned([(12.2, 1.4), (12.2, 5.0), (9, 5.6)], "ivory", "x", 20, z=13)
        k.turned([(3.4, 5.6), (3.4, 13.0), (2.8, 13.6)], "ivory", "x", 12, z=13)
    elif kind == "mate":
        k.box(21, 27.6, 13, "ivory", z=0.4)
        for i in range(3):
            for j in range(4):
                x, y = (i - 1) * 6.35, (j - 1.5) * 6.35
                k.turned([(2.5, 13.4), (2.5, 13.5)], "gold", n=10, x=x, y=y)
                k.turned([(1.2, 13.5), (1.2, 13.6)], "black", n=8, x=x, y=y)
    elif kind == "strip":
        n = kw["n"]
        ln = n * (3.96 if n > 8 else 6.4)
        k.box(ln, 3.0 if n > 8 else 8, 4.4, kw["col"], z=0.4)
        for i in range(n):
            x = (i - (n - 1) / 2) * ln / n
            if n > 8:
                k.box(1.1, 1.1, 11.5, "pin", x=x, z=1)
            else:
                k.turned([(2.3, 4.8), (2.3, 9.4)], kw["col"], n=10, x=x)
                k.turned([(1.0, 9.4), (1.0, 9.5)], "black", n=6, x=x)
    elif kind == "header":
        k.box(kw["n"] * 4.4, 6, 8.5, "redbrown" if kw["n"] > 2 else "red", z=0.4)
    elif kind == "sink":  # finned plate with its transistor
        k.box(13, 28, 1.4, "plate", z=1)
        for s in (-1, 1):
            for i in range(4):
                k.box(9, 5.4, 1.2, "plate", x=s * 9.5, y=(i - 1.5) * 7.4, z=5.0)
            k.box(1.2, 28, 6, "plate", x=s * 6.0, z=1)
        k.box(10, 9, 4.2, "transistor", z=2.4)
        k.turned([(2.4, 0), (2.4, 2.4)], "solder", n=10, y=8, z=2.4)


def _round(k, kind, kw):
    if kind == "can":
        k.can(kw["d"], kw["h"], kw["col"])
        if kw["col"] == "cap" and kw["d"] > 15:
            k.box(kw["d"] * 0.36, 0.3, kw["h"] * 0.86, "band", y=-kw["d"] / 2, z=3)
    elif kind == "can_lying":
        k.lying(kw["r"], kw["ln"], kw["col"], n=12 if kw["r"] < 5 else 18)
    elif kind == "choke":
        res(k, "yellowbox", 13, 2.9, 19)
        k.turned([(3.0, -1.6), (3.0, 1.6)], "ivory", "x", 8, z=3.25)
    elif kind == "speaker":
        k.turned([(20.6, 0.4), (20.6, 9.0), (19.4, 10.6), (19.4, 11.0)], "speaker", n=36)
        n = 36
        c, r = k._add([(0, 0, 11.1)]), k.rects["cone"][0]
        q = k._add(
            [(19.4 * math.cos(2 * math.pi * i / n), 19.4 * math.sin(2 * math.pi * i / n), 11.05) for i in range(n)]
        )
        del c
        uv = [
            (
                (r[0] + r[2]) / 2 + (r[2] - r[0]) * 0.47 * math.cos(2 * math.pi * i / n),
                (r[1] + r[3]) / 2 + (r[3] - r[1]) * 0.47 * math.sin(2 * math.pi * i / n),
            )
            for i in range(n)
        ]
        k.poly([q + i for i in range(n)], uv)
    elif kind == "trim":
        k.turned([(6.3, 0.4), (6.3, 11), (5.6, 11.8)], "tincan", n=18)


def fit(k, b):
    """Every loose component of a board."""
    for kind, a, h, turn, kw in b.bits:
        k.at(a, h, 0, turn)
        if kind in ("toroid", "ring", "bobbin", "transformer", "coil_core", "driver", "linearity"):
            _coils(k, kind, kw)
        elif kind in ("can", "can_lying", "choke", "speaker", "trim"):
            _round(k, kind, kw)
        elif kind.startswith("sip"):
            k.box(
                kw["n"] * 2.54, 2.4, 6.2, {"w": "whitesip", "r": "redsip", "y": "yellowsip"}[kind[3]], z=0.8, taper=0.2
            )
        elif kind == "res":
            res(k, "resistor")
        elif kind == "bigres":
            res(k, "resistor", 10, 2.2, 15)
        elif kind == "teal":
            res(k, "tealres", 13, 2.6, 18)
        elif kind == "bluer":
            res(k, "bluer", 12, 2.2, 17)
        elif kind == "bigbrown":
            res(k, kw.get("col", "mica"), kw["w"], 4.2, kw["w"] + 5)
        elif kind == "diode":
            res(k, "black", 5.4, 1.3, 10.5)
        elif kind == "bead":
            res(k, "bead", 9.6, 1.7, 17)
        elif kind == "disc":
            k.disc(6.0, 20, 2.2)
        elif kind == "to220":
            k.box(16, 22, 2.0, "plate", z=0.6)
            k.box(10, 9, 4.2, "transistor", y=-4, z=2.6)
            k.turned([(3.4, 2.6), (3.4, 4.4)], "solder", n=12, y=5)
        else:
            _blocks(k, kind, kw)


def chips(k, b):
    for a, h, n, wide, turn, label, kind, socket in b.dips:
        k.at(a, h, 0, turn)
        if kind == "empty":
            k.box(wide + 2.2, n * 1.27 + 0.4, 4.2, "gold")
            k.label("empty14", wide + 2.2, n * 1.27 + 0.4, z=4.22)
        elif kind == "switch":
            k.box(9.4, 22, 7.6, "redsip", z=0.4)
            k.label("switches", 9.4, 22, z=8.02)
        else:
            k.dip(n, wide, f"ic:{label}:{n}:{kind}", socket)
        if (
            b.name == "ctrl" and n < 28 and kind != "tin" and wide < 11
        ):  # a small yellow capacitor at the head of each chip
            k.at(a, h + n * 1.27 + 3.2, 0).box(5.4, 2.5, 6.0, "yellowcap", z=0.6, taper=0.2)


def sheet(k, b, pts=None):
    """The board, printed face at z = 0."""
    pts = pts or [(0, 0), (b.w, 0), (b.w, b.h), (0, b.h)]
    u0, v0, u1, v1 = k.rects[b.name][0]
    edge = {"supp": "pcbg", "neck": "pcbn"}.get(b.name, "pcbd")
    k.at()
    n = k._add([(x, y, 0) for x, y in pts])
    k.poly([n + i for i in range(len(pts))], [(u0 + (u1 - u0) * x / b.w, v0 + (v1 - v0) * y / b.h) for x, y in pts])
    n = k._add([(x, y, -1.6) for x, y in pts])
    k.poly([n + i for i in reversed(range(len(pts)))], edge)
    for i, (x, y) in enumerate(pts):
        x1, y1 = pts[(i + 1) % len(pts)]
        n = k._add([(x, y, -1.6), (x1, y1, -1.6), (x1, y1, 0), (x, y, 0)])
        k.poly([n, n + 1, n + 2, n + 3], edge)


def triangulated(ob):
    """The boards' many-cornered faces as triangles, before anything else touches them."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bm.to_mesh(ob.data)
    bm.free()
    return ob


__all__ = ["ABOVE", "FRONT", "REAR", "Kit", "chips", "fit", "geo", "sheet", "triangulated"]
