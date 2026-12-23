"""Power Mac G5 enclosure: the bent aluminium skins with their handles and feet, the side panels, and the perforated front and rear.

Own frame: middle of the case at x = y = 0, desk z = 0, front -Y, mm; +X is the machine's left, where the side panel comes off.
The hole pattern is not drawn hole by hole: `Lattice` lays one strip of faces a row of holes, each hole a whole tile of a small
periodic texture, so that holes can be left out one by one round the ports as on the real sheet. Pitch, rows and gaps were read
from the vector drawing of the rear and the front in Apple's service manual (4 570 and 4 467 drawn holes); see g5.sources.md.
"""

import math

import geo

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, H, D = 206.0, 511.0, 475.0  # Apple's specifications
X, Y, MID = W / 2, D / 2, H / 2
T = 3.2  # thickness of the bent skin
R = 30.0  # its outer corner
SEAM = 56.0  # height of the joint with the side panels, from the desk and from the top
HU, HV = 3.07, 2.866  # half the hole pitch across and down
HALF, BEND = 215.5, 12.0  # half height of the perforated sheets and the radius on which they turn into deck and floor
FACE_Y = Y - 12.0  # the perforated sheets stand back from the rim
FACE_X = 98.9
VALLEY = 476.0  # upper edge of the sides between the handles

ARC = 32.0  # radius on which a handle runs into the valley: a quarter circle, measured on the square photo of the side


def quarter(n):
    """Rear edge of the front handle in the side view: (distance from the front edge, height)."""
    arc = [math.pi / 2 * i / n for i in range(n + 1)]
    return [(SEAM, H), *[(SEAM + ARC * (1 - math.cos(a)), VALLEY + ARC * (1 - math.sin(a))) for a in arc]]


CURVE = quarter(14)


def curve_y(z):
    """Depth of a handle's strip at height z."""
    for (y0, z0), (y1, z1) in zip(CURVE, CURVE[1:], strict=False):
        if z >= z1:
            return y0 + (y1 - y0) * (z0 - z) / (z0 - z1)
    return CURVE[-1][0]


def mesh(name, bm, mat, smooth=None):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for q in mat if isinstance(mat, (list, tuple)) else (mat,):
        me.materials.append(q)
    geo.shade(ob, geo.SMOOTH if smooth is None else smooth)
    return ob


def pit(ob):
    """Walls of a hollow: Blender turns the faces of an open tube outwards, and the shade map would come out black."""
    ob.data.flip_normals()
    return ob


def ring(seg, curve):
    """Section of the skin from the upper joint over the top, down the closed side and under to the lower joint: (x, z, nx, nz)."""
    zs = [H - SEAM, VALLEY]
    zs += [z for _y, z in reversed(curve[:-1]) if VALLEY < z < H - R]
    zs.append(H - R)
    up = [(X, z, 1.0, 0.0) for z in zs]
    for i in range(1, seg + 1):
        a = math.pi / 2 * i / seg
        up.append((X - R + R * math.cos(a), H - R + R * math.sin(a), math.cos(a), math.sin(a)))
    down = [(-x, z, -nx, nz) for x, z, nx, nz in reversed(up)]
    return [*up, *down, *[(x, H - z, nx, -nz) for x, z, nx, nz in reversed(down)], *[(x, H - z, nx, -nz) for x, z, nx, nz in reversed(up)]]


def skin(name, mat, seg=14, curve=CURVE, bevel=0.6, thick=True):
    """The enclosure's one bent sheet. Above and below the box it is cut out between the front and the rear strip: handles and feet."""
    rows = ring(seg, curve)
    bm = bmesh.new()
    lay = {}

    def depth(z):
        return curve_y(max(z, H - z))

    def vert(i, k, inner):
        key = (i, k, inner)
        if key not in lay:
            x, z, nx, nz = rows[i]
            a = depth(z)
            t = T if inner else 0.0
            lay[key] = bm.verts.new((x - nx * t, (-Y, -Y + a, Y - a, Y)[k], z - nz * t))
        return lay[key]

    cells = set()
    for i in range(len(rows) - 1):
        z = (rows[i][1], rows[i + 1][1])
        low = all(H - VALLEY - 1e-6 <= q <= VALLEY + 1e-6 for q in z)
        cells |= {(i, k) for k in range(3) if k != 1 or low}
    for i, k in cells:
        a = [(i, k), (i + 1, k), (i + 1, k + 1), (i, k + 1)]
        bm.faces.new([vert(*q, False) for q in a])
        if not thick:
            continue
        bm.faces.new([vert(*q, True) for q in reversed(a)])
        for (p, q), near in (((a[0], a[1]), (i, k - 1)), ((a[1], a[2]), (i + 1, k)), ((a[2], a[3]), (i, k + 1)), ((a[3], a[0]), (i - 1, k))):
            if near not in cells:
                bm.faces.new((vert(*q, False), vert(*p, False), vert(*p, True), vert(*q, True)))
    if thick:
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    else:
        for f in bm.faces:
            f.normal_update()
            c = f.calc_center_median() - Vector((0, 0, MID))
            if f.normal.dot(Vector((c.x, 0, c.z))) < 0:
                f.normal_flip()
    ob = mesh(name, bm, mat)
    if thick and bevel:
        geo.bevel(ob, bevel, 1, 60)
    return ob


class Lattice:
    """One perforated face. `side` -1 front, +1 rear; lattice places (u, v) count half pitches from the middle, u to the right of
    whoever looks at the face, v downwards; a hole stands where u + v is `odd`. `blank` holds (u0, u1, v0, v1) without holes, which
    plates of their own fill; `rounds` circles (u, v, radius mm) cut out of the sheet."""

    def __init__(self, side, parity, blank=(), rounds=(), keep=lambda u, v: True):
        self.side, self.parity, self.blank, self.rounds, self.keep = side, parity, blank, rounds, keep
        self.skip = set()

    def at(self, u, v, inset=0.0):
        s = -v * HV
        a = abs(s) - (HALF - BEND)
        y, z = 0.0, s
        ny, nz = 1.0, 0.0
        if a > 0:
            t = min(a / BEND, math.pi / 2)
            z = math.copysign(HALF - BEND + BEND * math.sin(t), s)
            y = BEND * (1 - math.cos(t))
            ny, nz = math.cos(t), math.copysign(math.sin(t), s)
        return self.spot(u * HU, y + inset * ny, z - inset * nz)

    def spot(self, x, y, z):
        """Place from (mm to the viewer's right, mm behind the face, mm above the middle)."""
        return Vector((-self.side * x, self.side * (FACE_Y - y), MID + z))

    def wide(self, v, s):
        """Half width of the sheet at a row's edge towards s (+1 the viewer's right): round corners on the access side, and on the
        closed side straight on to the skin."""
        if s == self.side:
            return 99.7 / HU
        d = abs(v * HV) - (HALF - 9.0)
        return (FACE_X if d <= 0 else FACE_X - 7.0 + math.sqrt(max(0.0, 49.0 - min(d, 7.0) ** 2))) / HU

    def holes(self, v):
        """Columns of the holes in row v."""
        n = 29 if (v + self.parity) % 2 else 28
        out = []
        for u in range(-n, n + 1, 2):
            if any(a - 1 + 1e-6 < u < b + 1 - 1e-6 and c < v < d for a, b, c, d in self.blank) or not self.keep(u, v) or (u, v) in self.skip:
                continue
            if any(math.hypot((u - a) * HU, (v - b) * HV) < r - 3.5 for a, b, r in self.rounds):
                continue  # its whole cell lies in the opening; `sheet` cuts the others along the rim
            out.append(u)
        return out

    def sheet(self, name, perf, plain, last=77):
        bm = bmesh.new()
        uv = bm.loops.layers.uv.new("art")

        def quad(u0, u1, v0, v1, w0, w1):
            """Plain metal from u0..u1 at the upper edge v0 to w0..w1 at the lower edge v1."""
            if max(u1 - u0, w1 - w0) < 1e-4:
                return
            f = bm.faces.new([bm.verts.new(self.at(*p)) for p in ((u0, v0), (w0, v1), (w1, v1), (u1, v0))])
            f.material_index = 1
            f.smooth = True

        near = {v: set(self.holes(v)) for v in range(-last - 1, last + 2)}
        for v in range(-last, last + 1):
            hs = self.holes(v)
            spans, x = [], None
            for u in hs:
                if x is not None and spans[-1][1] == u - 1:
                    spans[-1][1] = u + 1
                else:
                    spans.append([u - 1, u + 1])
                x = u
            a, b = v - 0.5, v + 0.5
            for u0, u1, lone in self._runs(hs, v, near):
                for pts in self._clip(u0, u1, a, b):
                    f = bm.faces.new([bm.verts.new(self.at(*p)) for p in pts])
                    f.material_index = 0
                    f.smooth = True
                    for lp, (u, w) in zip(f.loops, pts, strict=True):  # two pictures, one above the other: see g5_art.perforation
                        lp[uv].uv = ((u - hs[0] + 1) / 2, (0.5 - (w - v) / 2 + (0 if lone else 1)) / 2)
            edges = [q for s in spans for q in s]
            gaps = list(zip([None, *edges[1::2]], [*edges[0::2], None], strict=True))
            for u0, u1 in gaps:
                self._fill(quad, u0, u1, a, b)
        ob = mesh(name, bm, (perf, plain))
        self._face(ob)
        return ob

    def _clip(self, u0, u1, a, b):
        """A run of holes from u0 to u1 in the row a..b, as faces (four corners each) that stop at the round openings."""
        disc = [r for r in self.rounds if math.hypot(max(u0 - r[0], r[0] - u1, 0) * HU, max(a - r[1], r[1] - b, 0) * HV) < r[2]]
        if not disc:
            return [[(u0, a), (u0, b), (u1, b), (u1, a)]]
        out, n = [], 4
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            left, right = (u0, u0), (u1, u1)
            for cu, cv, r in disc:
                w = [math.sqrt(max(0.0, r * r - ((e - cv) * HV) ** 2)) / HU for e in (p, q)]
                if max(w) == 0:
                    continue
                stop = [min(u1, max(u0, cu - k)) for k in w]
                if stop[0] - left[0] > 1e-4 or stop[1] - left[1] > 1e-4:
                    out.append([(left[0], p), (left[1], q), (stop[1], q), (stop[0], p)])
                left = tuple(min(u1, max(u0, cu + k)) for k in w)
            if right[0] - left[0] > 1e-4 or right[1] - left[1] > 1e-4:
                out.append([(left[0], p), (left[1], q), (right[1], q), (right[0], p)])
        return out

    @staticmethod
    def _runs(hs, v, near):
        """Halves of the holes' cells joined into runs (u0, u1, lone): lone where a neighbour above or below is missing."""
        out = []
        for u in hs:
            for a, b, n in ((u - 1, u, u - 1), (u, u + 1, u + 1)):
                lone = n not in near[v - 1] or n not in near[v + 1]
                if out and out[-1][1] == a and out[-1][2] == lone:
                    out[-1][1] = b
                else:
                    out.append([a, b, lone])
        return out

    def corners(self, name, z, r, mat, n=4):
        """The four bits of sheet between a square blank zone and an opening with round corners."""
        w, h = (z[1] - z[0]) / 2 * HU, (z[3] - z[2]) / 2 * HV
        cx, cz = (z[0] + z[1]) / 2 * HU, -(z[2] + z[3]) / 2 * HV
        out = []
        for sx in (-1, 1):
            for sz in (-1, 1):
                arc = [(w - r + r * math.sin(math.pi / 2 * i / n), h - r + r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)]
                for p, q in zip(arc, arc[1:], strict=False):
                    pts = [self.spot(cx + sx * a, 0, cz + sz * b) for a, b in ((w, h), p, q)]
                    out.append(geo.face(name, pts, (0, self.side, 0), mat))
        return out

    def _face(self, ob):
        """Turn the faces outwards."""
        c = Vector((0, 0, MID))
        flip = [p.index for p in ob.data.polygons if p.normal.dot(Vector((0, self.side * 200, (p.center - c).z))) < 0]
        if flip:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.reverse_faces(bm, faces=[bm.faces[i] for i in flip])
            bm.to_mesh(ob.data)
            bm.free()

    def _fill(self, quad, u0, u1, a, b):
        """Plain metal between two runs of holes, round whatever is cut out there; None is the edge of the sheet."""

        def inside(p, q):
            return (u0 is None or q > u0 + 1e-6) and (u1 is None or p < u1 - 1e-6)

        disc = [r for r in self.rounds if inside(r[0], r[0]) and a < r[1] + r[2] / HV and b > r[1] - r[2] / HV]
        n = 4 if disc else 1
        for i in range(n):
            p, q = a + (b - a) * i / n, a + (b - a) * (i + 1) / n
            out = [(c[0], c[0], c[1], c[1]) for c in self.blank if p >= c[2] - 1e-6 and q <= c[3] + 1e-6 and inside(c[0], c[1])]
            for cu, cv, r in disc:
                w = [math.sqrt(max(0.0, r * r - ((e - cv) * HV) ** 2)) / HU for e in (p, q)]
                if max(w) > 0:
                    out.append((cu - w[0], cu - w[1], cu + w[0], cu + w[1]))
            at = (-self.wide(p, -1), -self.wide(q, -1)) if u0 is None else (u0, u0)
            for c in sorted(out):
                quad(at[0], c[0], p, q, at[1], c[1])
                at = c[2:]
            end = (self.wide(p, 1), self.wide(q, 1)) if u1 is None else (u1, u1)
            quad(at[0], end[0], p, q, at[1], end[1])

    def plate(self, name, zone, mat, depth=2.0):
        """Solid piece of the sheet that fills a blank zone, for the openings to be cut through."""
        u0, u1, v0, v1 = zone
        a, b = self.spot(u0 * HU, 0, -v1 * HV), self.spot(u1 * HU, depth, -v0 * HV)
        lo, hi = [min(p, q) for p, q in zip(a, b, strict=True)], [max(p, q) for p, q in zip(a, b, strict=True)]
        return geo.box(name, [q - p for p, q in zip(lo, hi, strict=True)], ((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]), mat, 0)

    def edge(self, name, mat, depth=9.0):
        """Folded rim of the sheet, seen in the slit beside it, and its plain back."""
        n = 6
        prof = [-77.6 + (155.2) * i / n for i in range(n + 1)]
        prof = sorted({*prof, *(s * v for s in (-1, 1) for v in (71.0, 72.5, 74.0, 75.5, 77.6))})
        out = []
        for s in (-1, 1):
            loops = [[self.at(s * self.wide(v, s), v, t) for v in prof] for t in (0.0, depth)]
            bm = bmesh.new()
            vs = [[bm.verts.new(p) for p in lp] for lp in loops]
            for i in range(len(prof) - 1):
                f = bm.faces.new((vs[0][i], vs[0][i + 1], vs[1][i + 1], vs[1][i]))
                f.normal_update()
                if f.normal.x * -self.side * s < 0:
                    f.normal_flip()
            out.append(mesh(name, bm, mat))
        s = -self.side  # plain metal behind the round corners of the access side
        for k in (-1, 1):
            rows = [k * v for v in (68, 70, 71.5, 73, 74.5, 76, 77.6)]
            out.append(geo.loft("rim_back", [[self.at(s * u, v, t) for u, t in ((26, 1.0), (31.9, 1.0), (31.9, 2.0), (26, 2.0))] for v in rows], mat))
        return out


def rects(zones, half=(29.4, 77.0)):
    """The perforated face as few rectangles, for the far version and the inner side: (u0, u1, v0, v1) round the blank zones."""
    vs = sorted({-half[1], half[1], *(v for z in zones for v in z[2:])})
    out = []
    for a, b in zip(vs, vs[1:], strict=False):
        u = -half[0]
        for z in sorted(z for z in zones if z[2] <= a and z[3] >= b):
            if z[0] > u:
                out.append((u, z[0], a, b))
            u = max(u, z[1])
        if u < half[0]:
            out.append((u, half[0], a, b))
    return out


def flat_perf(name, lat, zones, perf, back=0.0, inward=False):
    """Coarse perforated sheet of whole rectangles; v is clipped to the flat part and the bends take two rows of faces."""
    bm = bmesh.new()
    uv = bm.loops.layers.uv.new("art")
    knee = (HALF - BEND) / HV
    half = knee + BEND * math.pi / 4 / HV
    for u0, u1, a, b in rects(zones):
        cuts = [a, *[k for k in (-half, -knee, knee, half) if a < k < b], b]
        for p, q in zip(cuts, cuts[1:], strict=False):
            pts = [(u0, p), (u0, q), (u1, q), (u1, p)]
            f = bm.faces.new([bm.verts.new(lat.at(*c, back)) for c in pts])
            for lp, (u, v) in zip(f.loops, pts, strict=True):
                lp[uv].uv = (0.5 + (u - (1 - lat.parity % 2)) / 2, 0.5 - v / 2)
            f.normal_update()
            if (f.normal.y * lat.side < 0) != inward:
                f.normal_flip()
    return mesh(name, bm, perf)


OPEN = ((-213, 213, 393, 450), (-213, 213, 101, 382))  # the two openings behind the panel: drives above, board below


def side_panel(m):
    """The access panel: 3 mm sheet flush with the skin, with the raised rail on its inside that fits the openings of the frame."""
    z0, z1 = SEAM + 0.25, H - SEAM - 0.25
    ob = geo.box("side_door", (3.0, D - 0.2, z1 - z0), (X - 1.5, 0, z0), m["alu"], 0)
    geo.bevel(ob, 0.5, 1)
    a, b, c, d = -210, 210, OPEN[1][2] + 3, OPEN[0][3] - 3
    rail = geo.prism("side_door_rail", geo.rrect(b - a, d - c, 20, 5, 0, (c + d) / 2), "x", 96.6, X - 3.0, m["alu"])
    geo.cut(rail, [geo.prism("c", geo.rrect(396, 266, 12, 4, 0, c + 11 + 133), "x", 90, 110, None)])
    geo.cut(rail, [geo.prism("c", geo.rrect(396, 40, 10, 4, 0, d - 10 - 20), "x", 90, 110, None)])
    return [ob, rail]


def deck(m, up):
    """Plain sheet between front and rear on top of the box, and the same below as its floor."""
    z = MID + HALF if up else MID - HALF
    y = FACE_Y - BEND
    return geo.box("deck" if up else "floor_sheet", (2 * (FACE_X - 0.4), 2 * y, 1.6), (0, 0, z - 1.6 if up else z), m["alu"], 0)


def frame(m):
    """Frame behind the access panel: a flat face with the two openings, each flanged inwards."""
    out = []
    z0, z1 = MID - HALF + 1.7, MID + HALF - 1.7
    ob = geo.prism("frame", geo.rrect(2 * (FACE_Y - 1.0), z1 - z0, 8, 3, 0, (z0 + z1) / 2), "x", 94.4, 95.8, m["alu"])
    for a, b, c, d in OPEN:
        q = geo.rrect(b - a, d - c, 22, 5, (a + b) / 2, (c + d) / 2)
        geo.cut(ob, [geo.prism("c", q, "x", 85, 100, None)])
        out.append(geo.loft("frame_lip", [geo.yz(q, 95.0), geo.yz(q, 86.5)], m["alu"], False, False))
    for y in (-157, -2, 150):  # slots for the tabs of the air deflector
        for z in (OPEN[1][2] - 5, OPEN[1][3] + 5.5):
            out.append(geo.prism("frame_slot", geo.rrect(24, 4, 1.9, 3, y, z), "x", 95.6, 95.9, m["dark"]))
    out.append(geo.prism("frame_label", geo.rrect(160, 9, 2, 2, 0, 80), "x", 95.6, 95.95, m["pale"]))
    return [ob, *out]
