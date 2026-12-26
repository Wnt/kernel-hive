"""The column ring of the CRAY X-MP: hollow doors, the flat panels inside the C, roof plates, webs between the columns, the two end
cabinets with their name plate and control panel, and the open column with its module stack. Frames: crayxmp_layout.py."""

import math

import geo
from machines import crayxmp_layout as lay
from machines import place

try:
    from mathutils import Vector
except ImportError:
    Vector = None


def plate(name, pts, axis, a, b, mat, r=0.0, seg=1):
    """Upright prism on a plan outline given in either direction."""
    q = [(p[0], p[1]) for p in pts]
    if sum(u[0] * v[1] - v[0] * u[1] for u, v in zip(q, q[1:] + q[:1], strict=True)) < 0:
        q.reverse()
    return geo.prism(name, q, axis, a, b, mat, r, seg)


def turn(parts, phi):
    return place(parts, (0, 0, 0), phi)


def bent(name, x0, x1, z0, z1, out, back, mat, n=8, r=0.0):
    """Slab that follows the hollow of a door, from `out` in front of its face to `back` behind it."""
    xs = [x0 + (x1 - x0) * i / n for i in range(n + 1)]
    pts = [(x, lay.hollow(x) - out) for x in xs] + [(x, lay.hollow(x) + back) for x in reversed(xs)]
    return plate(name, pts, "z", z0, z1, mat, r, 1)


def door(m, colour):
    """A door in its own frame, front -Y: extruded black frame, and a sheet set 1.5 mm back in it (none for the clear one)."""
    z0, z1 = lay.DOOR
    b, s, t = lay.HALF, lay.SIDE, lay.RAIL
    f = m["cx_frame"]
    out = [bent("rail", -b, b, z, z + t, 0, 20, f, 8, 0.8) for z in (z0, z1 - t)]
    for x0, x1 in ((-b, -b + s), (b - s, b)):
        out.append(bent("stile", x0, x1, z0 + t - 0.5, z1 - t + 0.5, 0, 20, f, 1, 0.8))
    if colour:
        out += [skin(m[colour], 1.5), skin(m[colour], 6.0, True)]
    return out


def skin(mat, back, flip=False, name="sheet"):
    """Curved sheet of a door as one skin, `back` behind the face of its frame."""
    n, b = 8, lay.HALF - lay.SIDE + 1
    xs = [-b + 2 * b * i / n for i in range(n + 1)]
    z0, z1 = lay.DOOR[0] + lay.RAIL - 1, lay.DOOR[1] - lay.RAIL + 1
    return faces(name, [[(x, lay.hollow(x) + back, z0) for x in xs], [(x, lay.hollow(x) + back, z1) for x in xs]], mat, flip)


def faces(name, rows, mat, flip=False):
    """Open skin through rows of points, seen from the side where the first row runs left to right and the next lies above it."""
    import bmesh
    import bpy

    bm = bmesh.new()
    lay_uv = bm.loops.layers.uv.new("art")
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            q = (a[i], a[i + 1], b[i + 1], b[i])
            fc = bm.faces.new(q[::-1] if flip else q)
            for lp in fc.loops:
                lp[lay_uv].uv = (0, 0)
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    geo.shade(ob)
    return ob


def inner_panel(m):
    """Flat panel inside the C, frame of column phi = 0: its face looks along +Y, toward the axis. Returns (frame, sheet)."""
    y, b = -lay.CHORD_IN, lay.HALF_IN
    z0, z1 = lay.DOOR
    f = m["cx_frame"]
    out = [geo.box("rail", (2 * b, 12, lay.RAIL), (0, y - 6, z), f, 0.8, 1) for z in (z0, z1 - lay.RAIL)]
    out += [geo.box("stile", (20, 12, z1 - z0 - 2 * lay.RAIL + 1), (s * (b - 10), y - 6, z0 + lay.RAIL - 0.5), f, 0.8, 1) for s in (-1, 1)]
    return out, geo.box("sheet", (2 * b - 40, 4, z1 - z0 - 2 * lay.RAIL), (0, y - 3.5, z0 + lay.RAIL), m["yellow"], 0)


def web(m):
    """Radial plate between two columns, at the joint phi = 0. Its edge shows in the gap between the doors."""
    z0, z1 = lay.DOOR[0], lay.DOOR[1] - 6
    y0, y1 = -(lay.R - 7), -(lay.RIN + 4)
    return geo.box("web", (4.4, y1 - y0, z1 - z0), (0, (y0 + y1) / 2, z0), m["cx_frame"], 0)


def roof(m):
    """Roof plate of a column between the backs of its door and its inner panel, and half the screws at its two seams."""
    a = math.tan(math.radians(lay.STEP / 2))
    n, z = 8, lay.H - 5
    y1 = -(lay.CHORD_IN + 12.5)
    e = (lay.CHORD - 21) * a - 0.8
    xs = [-e + 2 * e * i / n for i in range(n + 1)]
    pts = [(x, lay.hollow(x) + 20.5) for x in xs] + [(-y1 * a - 0.8, y1), (y1 * a + 0.8, y1)]
    out = [plate("roof", pts, "z", z, lay.H - 1, m["cx_roof"], 0.6, 1)]
    for r in (350, 632):
        for s in (-1, 1):
            out.append(geo.cylinder("dot", 5, lay.H - 1.2, lay.H + 0.6, "z", m["cx_void"], (s * (r * a - 13), -r), 8))
    return out


def inset(path, d):
    """An open path moved d to its left, corners mitred."""
    out = []
    for i, p in enumerate(path):
        p = Vector(p)
        a = (p - Vector(path[i - 1])).normalized() if i else None
        b = (Vector(path[i + 1]) - p).normalized() if i + 1 < len(path) else None
        a, b = a or b, b or a
        na, nb = Vector((-a.y, a.x)), Vector((-b.y, b.x))
        n = (na + nb).normalized()
        out.append(tuple(p + n * (d / max(0.3, n.dot(na)))))
    return out


def rounded(a, b, c, r, n=5):
    """a -> b -> c with the corner b rounded by r."""
    a, b, c = Vector(a), Vector(b), Vector(c)
    u, v = (a - b).normalized(), (c - b).normalized()
    half = u.angle(v) / 2
    t = r / math.tan(half)
    mid = b + (u + v).normalized() * (r / math.sin(half))
    p0, p1 = b + u * t - mid, b + v * t - mid
    w = p0.angle(p1)
    arc = [mid + (p0 * math.sin(w * (1 - i / n)) + p1 * math.sin(w * i / n)) / math.sin(w) for i in range(n + 1)]
    return [tuple(a), *(tuple(q) for q in arc), tuple(c)]


def folded(name, path, side, t, z0, z1, mat, lift=0.0, r=0.0):
    """Sheet t thick standing on a plan path; `side` = 1 when the machine lies to the left of the path."""
    outer = inset(path, -side * lift) if lift else path
    return plate(name, outer + inset(outer, side * t)[::-1], "z", z0, z1, mat, r, 1)


def end_face(s):
    """Frame of an end face: outer corner, unit vector toward the axis, unit normal outward. s = 1 is the arm with the control panel."""
    o, i = Vector(lay.polar(lay.R_END, s * lay.END)), Vector(lay.polar(lay.R_END_IN, s * lay.END))
    u = (i - o).normalized()
    n = Vector((-u.y, u.x))
    return o, u, n if n.dot(Vector(lay.polar(1, s * (lay.END + 20)))) > 0 else -n


def on_end(s, a, z, out=0.0):
    o, u, n = end_face(s)
    p = o + u * a + n * out
    return (p.x, p.y, z)


def end_box(name, s, a0, a1, z0, z1, d0, d1, mat, r=0.6):
    """Box on an end face, from a0 to a1 along it and from depth d0 to d1 (outward)."""
    q = [on_end(s, a, 0, d)[:2] for a, d in ((a0, d0), (a1, d0), (a1, d1), (a0, d1))]
    return plate(name, q, "z", z0, z1, mat, r, 1)


def end_cabinet(m, arts, s):
    """One end of the C. Returns (cover, fixed): the cover is one sheet folded round the outer corner, with what is fixed to it."""
    J, E = lay.polar(lay.R, s * 135), lay.polar(lay.R_END, s * lay.END)
    I, K = lay.polar(lay.R_END_IN, s * lay.END), lay.polar(lay.RIN, s * 135)
    z0, z1 = lay.DOOR
    side = 1 if s > 0 else -1
    j = (Vector(J) - Vector(E)).normalized()
    near = tuple(Vector(E) + j * 122)
    path = rounded(near, E, I, 11)
    skin = folded("cover", path, side, 2, z0 + 15, z1 - 15, m["yellow"])
    a0, a1, h0, h1 = lay.PANEL
    geo.cut(skin, [end_box("c", s, a0, a1, h0, h1, -30, 30, None, 0)], m["cx_grey"])
    f = m["cx_frame"]
    cover = [skin]
    long = rounded(tuple(Vector(E) + j * 144), E, I, 11)
    cover.append(folded("cap", long, side, 14, z1 - 15.5, z1, f, 1.2, 0.8))
    cover.append(folded("foot", long, side, 6, z0, z0 + 15.5, f, 1.2, 0.8))
    q = [tuple(Vector(E) + j * d) for d in (121.5, 144)]
    cover.append(folded("stile", q, side, 16, z0 + 15, z1 - 15, f, 1.2))
    # frame of the name plate: two rails that stand out at the sides, and one above
    for x in (a0 - 5, a1 + 5):
        cover.append(end_box("rail", s, x - 5, x + 5, h0 - 7, h1 + 1, -3, 9, m["cx_alu"], 0.8))
        cover.append(end_box("rail", s, x - 4.9, x + 4.9, h0 - 6.9, h1 + 0.9, 8.5, 10.5, m["cx_black"], 0.6))
    cover.append(end_box("top", s, a0, a1, h1 - 13, h1, -2, 7, m["cx_black"], 0.8))
    b0, b1, y0, y1 = lay.BLANK
    cover.append(end_box("blank", s, b0, b1, y0, y1, -1, 2, m["cx_black"], 0.7))
    c = on_end(s, (a0 + a1) / 2, (h0 + h1) / 2, -4 if s > 0 else -0.5)
    o, u, n = end_face(s)
    right = u if s > 0 else -u  # as read from the opening
    cover.append(geo.decal("print", a1 - a0, h1 - h0, c, (*right, 0), (0, 0, 1), m["print"], arts["control" if s > 0 else "plate"]))
    if s > 0:
        cover += controls(m, s)
    else:
        cover.append(end_box("low", s, a0, a1, h0, h0 + 7, -2, 7, m["cx_black"], 0.8))
    # the narrow inner side, the plinth and the roof
    fixed = []
    fixed.append(folded("inner", [I, K], side, 10, z0, z1, f, 0, 0))
    w = (Vector(K) - Vector(I)).normalized()
    fixed.append(folded("strip", [tuple(Vector(I) + w * 16), tuple(Vector(I) + w * 38)], side, 3, z0 + 17, z1 - 17, m["yellow"], 0.6))
    fixed.append(folded("lip", [tuple(Vector(I) + w * 1), tuple(Vector(I) + w * 7)], side, 3, z0 + 4, z1 - 4, m["cx_alu"], 1.6))
    k = Vector(E) - Vector(end_face(s)[2]) * 4 + Vector(end_face(s)[1]) * 5
    foot = [tuple(Vector(J) * 0.955), tuple(k), tuple(Vector(I) - Vector(end_face(s)[2]) * 4), tuple(Vector(K) * 1.02)]
    fixed.append(plate("plinth", foot, "z", 0, z0 - 1, m["cx_black"], 1.5, 1))
    top = [tuple(Vector(J) * 0.972), tuple(Vector(E) - n * 15 + u * 14), tuple(Vector(I) - n * 15 - u * 6), tuple(Vector(K) * 1.045)]
    fixed.append(plate("roof", top, "z", lay.H - 5, lay.H - 1, m["cx_roof"], 0.6, 1))
    for r in (350, 632):
        p = lay.polar(r, s * (135 + math.degrees(13 / r)))
        fixed.append(geo.cylinder("dot", 5, lay.H - 1.2, lay.H + 0.6, "z", m["cx_void"], p, 8))
    # aluminium corner piece that shows where the seat meets the plinth
    p = Vector(J) * 0.985
    fixed.append(folded("corner", [tuple(p), tuple(p + (Vector(E) - Vector(J)).normalized() * 26)], side, 4, z0 - 15, z0 - 2, m["cx_alu"], 1.5))
    return cover, fixed


def controls(m, s):
    """Lamps, toggle switches, knob and screws, at the places of the drawn panel."""
    from machines import crayxmp_art as pa

    a0, a1, h0, h1 = lay.PANEL
    o, u, n = end_face(s)
    ang = math.degrees(math.atan2(n.x, -n.y))
    out = []

    def rod(name, rad, x, y, d0, d1, mat, sides=10, tip=1.0):
        ring = [(math.cos(2 * math.pi * i / sides), math.sin(2 * math.pi * i / sides)) for i in range(sides)]
        loops = [[Vector((rad * k * c, -d, rad * k * q)) for c, q in ring] for d, k in ((d0, 1), (d1, tip))]
        ob = geo.loft(name, loops, mat, cap0=False)
        ob.data.transform(geo.Matrix.Translation(Vector(on_end(s, a0 + x, h1 - y, -4))) @ geo.Matrix.Rotation(math.radians(ang), 4, "Z"))
        out.append(ob)
        return ob

    for i, (x, y) in enumerate(pa.LAMPS):
        rod("ring", 4.6, x, y, 0, 1.2, m["cx_void"], 12)
        rod(f"lens_{i}", 3.4, x, y, 1, 3.6, m["cx_lens"], 10, 0.6)
        rod(f"glow_{i}", 1.3, x, y, 3.4, 4.0, m["cx_glow"], 6)
    for x, y in pa.SWITCHES:
        rod("nut", 4.4, x, y, 0, 2.4, m["cx_bright"], 6)
        rod("neck", 2.9, x, y, 2, 6, m["cx_bright"], 8)
        t = geo.tube("lever", [(0, 0, 0), (0, -6, 2.2), (0, -12.5, 4.8)], 1.5, m["cx_bright"], 6, 1)
        t.data.transform(geo.Matrix.Translation(Vector(on_end(s, a0 + x, h1 - y, 1))) @ geo.Matrix.Rotation(math.radians(ang), 4, "Z"))
        out.append(t)
    rod("knob", 8.2, *pa.KNOB, 0, 11, m["cx_black"], 18, 0.96)
    rod("cap", 4.6, *pa.KNOB, 10.5, 11.6, m["cx_grey"], 14, 0.95)
    for x, y in pa.SCREWS:
        rod("screw", 3.4, x, y - 1, 0, 9, m["cx_bright"], 8, 0.7)
    return out


def open_column(m, arts):
    """Behind the clear door, frame of column phi = 0: chassis sheet, module edges, wires. 144 cold-plate edges make 72 modules."""
    y = -(lay.CHORD - SAGBACK)
    z0, z1 = lay.STACK0, lay.STACK0 + STACKH
    out = []
    for i in range(4):
        h = STACKH / 4
        out.append(geo.decal("print", 256, h, (0, y, z0 + h * (i + 0.5)), (1, 0, 0), (0, 0, 1), m["print"], arts["stack"]))
    out.append(geo.box("head", (256, 3, lay.DOOR[1] - 10 - z1), (0, y - 0.5, z1), m["cx_grey"], 0))
    out.append(geo.box("sill", (256, 14, 26), (0, y - 2, z0 - 28), m["cx_black"], 1, 1))
    out.append(geo.box("sill", (256, 3, z0 - lay.DOOR[0]), (0, y + 1, lay.DOOR[0]), m["cx_alu"], 0))
    out.append(geo.box("tab", (74, 5, 12), (0, y - 4, lay.DOOR[1] - 30), m["cx_black"], 1, 1))
    for x, c in ((-80, "cx_red"), (-52, "cx_red"), (-12, "cx_grey"), (42, "cx_red"), (72, "cx_black")):
        out.append(geo.cylinder("post", 3.6, y - 8, y, "y", m[c], (x, z1 + 24), 8))
    bars, wires, plugs = [], [], []
    p = lay.PITCH
    for i in range(lay.MODULES):
        for j in (0, 1):
            z = z0 + (i + 0.5 * j + 0.25) * p
            bars.append((-78, 46, y - 15, y, z - 1.7, z + 1.7))
            for x, k in ((-115, i * 7 + j * 3), (79, i * 5 + j * 4 + 1)):
                if k % 11 not in (2, 9):  # soft red sleeves of uneven length, photo 241
                    plugs.append((x + k % 4, x + 15 + k * 3 % 7, y - 3 - k % 5, y, z - 2.6, z + 2.4))
            d = 2.6 * math.sin(i * 0.9 + 2 * math.sin(i * 0.31))
            wires.append([(55, y - 10, z + 0.6), (61, y - 16, z - 3.4 + d * 0.5), (69, y - 17, z - 5.0 + d), (76, y - 12, z - 2.2 + d), (82, y - 6, z + 1.2)])
    # two dark cords tie the plates together from top to bottom; in short lengths, for the shade map
    cut = STACKH / 24
    cords = [(x - 1, x + 1, y - 16.6, y - 15.2, z0 + cut * i, z0 + cut * (i + 1)) for x in (-38, 14) for i in range(24)]
    out.append(slabs("cords", cords, m["cx_wire"]))
    out.append(slabs("bars", bars, m["cx_bar"]))
    out.append(slabs("plugs", plugs, m["cx_red"]))
    for w, c in ((wires, "cx_white"),):
        out.append(ribbons("wires", w, 1.25, m[c]))
    return out


STACKH = lay.MODULES * lay.PITCH
SAGBACK = 44.0  # the chassis sheet lies this far behind the chord of the door


def slabs(name, rows, mat):
    """Many small boxes (x0, x1, y0, y1, z0, z1) as one mesh, without backs and ends."""
    vs, fs = [], []
    for x0, x1, y0, y1, a, b in rows:
        k = len(vs)
        vs += [(x0, y1, a), (x1, y1, a), (x1, y0, a), (x0, y0, a), (x0, y0, b), (x1, y0, b), (x1, y1, b), (x0, y1, b)]
        fs += [(k + 3, k + 2, k + 5, k + 4), (k, k + 1, k + 2, k + 3), (k + 4, k + 5, k + 6, k + 7)]
    return raw(name, vs, fs, mat)


def ribbons(name, rows, half, mat):
    """Flat wires: strips `half` to each side of their path in height, facing front."""
    vs, fs = [], []
    for path in rows:
        k = len(vs)
        for x, y, z in path:
            vs += [(x, y, z - half), (x, y, z + half)]
        fs += [(k + 2 * i, k + 2 * i + 2, k + 2 * i + 3, k + 2 * i + 1) for i in range(len(path) - 1)]
    return raw(name, vs, fs, mat)


def raw(name, vs, fs, mat):
    import bpy

    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    geo.shade(ob)
    return ob
