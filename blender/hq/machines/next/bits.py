"""Pieces that several parts of the NeXT set share: the raised cube badge, holes, prints and the
moulded plugs of its cords. Millimetres; rear faces look to +Y, so +X is on the viewer's left there."""

import math

import geo
import parts as small
import pipeline as pl
import ports

from machines.next import art as next_art

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

BACK = ((-1, 0, 0), (0, 0, 1))  # right and up of a print read from behind


def badge(m, arts, w, at, right=(1, 0, 0), up=(0, 0, 1), h=1.1):
    """The cube logo: a glossy six-sided plate standing h proud, printed with its facets and letters."""
    c, r, u = geo.Vector(at), geo.Vector(right).normalized(), geo.Vector(up).normalized()
    n = r.cross(u)
    u0, v0, u1, v1 = arts["cube"][0]
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")

    def pt(p, d, k=1.0):
        x, y = p[0] / 1000 - 0.5, 0.64 - p[1] / 1000
        return c + r * x * w * k + u * y * w * k + n * d

    def uv(p):
        return (u0 + (u1 - u0) * p[0] / 1000, v1 - (v1 - v0) * p[1] / 1280)

    q = next_art.HEX
    foot, rim, top = ([bm.verts.new(pt(p, d, k)) for p in q] for d, k in ((-0.6, 1.03), (h - 0.35, 1.03), (h, 0.985)))
    mid = bm.verts.new(pt(next_art.INNER, h, 0.985))
    faces = []
    for a, b in ((foot, rim), (rim, top)):
        for i in range(6):
            j = (i + 1) % 6
            faces.append((bm.faces.new((a[i], b[i], b[j], a[j])), (q[i], q[i], q[j], q[j])))
    for i, j, k in ((5, 0, 1), (1, 2, 3), (3, 4, 5)):
        faces.append((bm.faces.new((mid, top[i], top[j], top[k])), (next_art.INNER, q[i], q[j], q[k])))
    for f, ps in faces:
        for lp, p in zip(f.loops, ps, strict=True):
            lp[lay].uv = uv(p)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new("badge")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("badge", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["gloss"])
    if sum((p.normal.dot(n) for p in me.polygons if p.index >= 12), 0) < 0:
        me.flip_normals()
    return ob


def rear_print(m, arts, name, w, x, z, y):
    return small.wide(m, arts, name, w, (x, y + 0.06, z), *BACK)


def hole(w, h, x, z, y0, y1, r=1.0, seg=2):
    """Cutter for a rounded opening through a rear wall."""
    return geo.prism("c", geo.rrect(w, h, r, seg, x, z), "y", y0, y1, None)


def patch(name, w, h, x, z, y, mat, rect=None, r=0.5):
    """Flat piece in a rear opening, looking backwards."""
    return ports.plate(name, geo.rrect(w, h, r, 1), x, z, y, mat, rect, (w, h))


def w3_plate(m, arts, x, z, y, face, flange="steel", size=(53.0, 12.6)):
    """13W3 socket on its flange: shell of 25-pin size, contact face, two hexagonal posts."""
    w, h, screws = ports.DSUB[25]
    out = [geo.prism("flange", geo.rrect(*size, 1.2, 2, x, z), "y", y - 1.0, y, m[flange])]
    out.append(ports.dshell(m, w, h, x, z, y))
    out.append(ports.plate("dface", ports.dshape(w + 0.1, h + 0.1), x, z, y + 4.6, m["print"], arts[face][0], (w + 0.4, h + 0.4)))
    return out + [ports.standoff(m, x + s * screws / 2, z, y) for s in (-1, 1)]


# --- plugs: every one points its cord to +Y ---------------------------------------------------


def dplug(m, arts, x, z, y, w, ln=33.0, screws=47.04, cords=(0.0,), cord=7.0, nose=None):
    """NeXT's moulded D plug: flange, body with four sharp rings, collars, knurled thumbscrews.
    `cords` are the offsets of the cords that leave it; returns the parts and the ends of the cords."""
    y0 = y + 6.2
    s = [(w + 5, 15.6, 3, y0), (w + 5, 15.6, 3, y0 + 1.6), (w + 0.6, 13.6, 2.6, y0 + 2.6), (w - 1.2, 13.4, 2.6, y0 + 16)]
    q = y0 + 16.2
    for _ in range(4):
        s += [(w - 2.6, 12.4, 2.4, q), (w - 0.6, 14.0, 2.6, q + 1.0), (w - 0.6, 14.0, 2.6, q + 1.5)]
        q += 2.6
    s += [(w - 2.6, 12.4, 2.4, q), (w - 2.6, 12.4, 2.4, y0 + ln - 1.4), (w - 5, 10.4, 2, y0 + ln)]
    out = [ports.grip("dplug", s, m["plugb"], x, z)]
    if nose:
        out.append(geo.prism("dnose", ports.at(ports.dshape(nose[0] - 0.6, nose[1] - 0.6), x, z), "y", y + 0.4, y0 + 0.5, m["steel"]))
    ends = []
    for dx in cords:
        out.append(ports.turned("collar", [(ports.circle(r, 14), y0 + ln + d) for r, d in ((6.1, -1), (6.1, 11), (5.4, 12), (cord / 2 - 0.1, 12.1))], m["plugb"], x + dx, z))
        ends.append((x + dx, y0 + ln + 11.5, z))
    for t in (-1, 1):
        n = 14
        knurl = [((3.5 - 0.35 * (i % 2)) * math.cos(2 * math.pi * i / n), (3.5 - 0.35 * (i % 2)) * math.sin(2 * math.pi * i / n)) for i in range(n)]
        out.append(ports.turned("thumb", [(knurl, y0 + ln - 2), (knurl, y0 + ln + 6.6), (ports.circle(2.7, n), y0 + ln + 7.4)], m["plugb"], x + t * screws / 2, z, False, True))
        out.append(geo.cylinder("thumbpin", 1.5, y - 1, y0 + 1, "y", m["steel"], (x + t * screws / 2, z), 8))
    out.append(small.mark(m, arts, "plugmark", 10.5, (x, y0 + 9, z + 6.86), (-1, 0, 0), (0, -1, 0)))
    return out, ends


def din(m, x, z, y, cord=4.6):
    """Mini-DIN plug: round body with three rings. The cord leaves at y + 31."""
    c = ports.circle
    s = [(c(5.0, 16), y + 0.2), (c(5.0, 16), y + 3), (c(5.9, 16), y + 3.4), (c(5.9, 16), y + 12)]
    for i in range(3):
        q = y + 12.2 + i * 2.8
        s += [(c(4.9, 16), q), (c(5.7, 16), q + 0.9), (c(5.7, 16), q + 1.8), (c(4.9, 16), q + 2.4)]
    s += [(c(4.4, 16), y + 22), (c(cord / 2 + 0.7, 16), y + 31), (c(cord / 2 - 0.1, 16), y + 31.2)]
    body = ports.turned("mdplug", s, m["plugb"], x, z, True)
    geo.shade(body, math.radians(34))
    return [body, ports.turned("mdtip", [(c(4.5, 14), y - 0.6), (c(4.5, 14), y + 0.6)], m["steel"], x, z)], (x, y + 30.6, z)


def mains(m, x, z, y):
    """C13 plug of the mains cord with its stepped rings; the cord leaves at y + 49."""
    s = [(23.4, 16.4, 3, y - 7), (23.4, 16.4, 3, y + 2), (26, 19.6, 4, y + 2.4), (26, 19.6, 4, y + 20)]
    for i in range(3):
        w, h, q = 23 - 2.6 * i, 17.4 - 1.6 * i, y + 20.4 + i * 3.4
        s += [(w - 1.6, h - 1.6, 4, q), (w, h, 4.4, q + 0.8), (w, h, 4.4, q + 2.8)]
    s += [(13, 12, 5.5, y + 31), *ports.relief(10.4, y + 31.2, y + 49, 3, 8.6)]
    return [ports.grip("iecplug", s, m["plugb"], x, z)], (x, y + 48.6, z)


def spline(pts, per):
    """Catmull-Rom through pts, `per` steps a span: the path geo.tube follows."""
    p = [geo.Vector(q) for q in pts]
    p, out = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]], []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for t in (s / per for s in range(per)):
            out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    return [*out, p[-2]]


def coiled(m, before, axis, after, big, wire, pitch, loose=1.4, per=14):
    """One cord: a straight lead, tight round turns along `axis` that open a little over the last six, and a
    lead again. Both leads join the coil at its foot, in the direction of the turn there. The section keeps its
    place against the axis from turn to turn, with most of its corners on the outside, where it is seen."""
    path = spline(axis, 24)
    run = [0.0]
    for a, b in zip(path, path[1:], strict=False):
        run.append(run[-1] + (b - a).length)
    turns = round((run[-1] - 6 * pitch * (loose - 1) / 2) / pitch)
    gaps = [pitch * (1 + (loose - 1) * max(0.0, (i - turns + 6.5) / 6)) for i in range(turns)]
    fit, s, at, j = run[-1] / sum(gaps), 0.0, [], 0  # stretched so that a whole number of turns fits
    for i in range(turns * per + 1):
        while j < len(run) - 2 and run[j + 1] < s:
            j += 1
        q = path[j].lerp(path[j + 1], (s - run[j]) / (run[j + 1] - run[j]))
        k = min(j + 1, len(path) - 2)
        t = (path[k + 1] - path[k - 1]).normalized()
        u = t.cross(geo.Vector((0, 0, 1))).normalized()
        a = 2 * math.pi * i / per - math.pi / 2
        out = u * math.cos(a) + u.cross(t) * math.sin(a)
        at.append((q + out * big, out, t))
        s += gaps[min(i // per, turns - 1)] * fit / per

    def lead(pts, frame):
        """Rings of a straight part, starting from the coil; the frame is carried along without twist."""
        _, out, side = frame
        got = []
        for k in range(1, len(pts)):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[k - 1]).normalized()
            out = (out - d * out.dot(d)).normalized()
            side = d.cross(out) if d.cross(out).dot(side) > 0 else out.cross(d)
            got.append((pts[k], out, side))
        return got

    head = lead(spline([*before, at[0][0]], 5)[::-1], at[0])[::-1]
    tail = lead(spline([at[-1][0], *after], 5), at[-1])
    ring = [math.radians(v) for v in (0, 50, 105, 180, 255, 310)]
    loops = [[p + o * wire * math.cos(v) + t * wire * math.sin(v) for v in ring] for p, o, t in (*head, *at, *tail)]
    ob = geo.loft("caps_coil", loops, m["cable"])  # by this name build.py leaves its smooth normals alone
    geo.shade(ob, math.radians(85))
    return ob


def wall_plug(m, x, y, z):
    """Three-pin mains plug (NEMA 5-15) lying on the desk, its pins towards +Y; the cord enters at y."""
    s = [(8.6, 8.0, 3.8, y - 14), (9.6, 9.0, 4, y), (15, 14, 5, y + 2), (24, 21, 7, y + 14), (25, 22, 7, y + 27), (24, 21, 7, y + 28)]
    out = [ports.grip("wallplug", s, m["plugb"], x, z)]
    out += [geo.box("blade", (1.5, 17, 6.4), (x + s * 6.35, y + 36, z + 2.6 - 3.2), m["steel"], 0) for s in (-1, 1)]
    return [*out, geo.cylinder("blade", 2.4, y + 27, y + 48, "y", m["steel"], (x, z - 6.0), 8)]


def ferrite(m, a, b, rad=10.2):
    """Round choke moulded on a cord between two points; its middle is ribbed."""
    a, b = geo.Vector(a), geo.Vector(b)
    d, ln = (b - a).normalized(), (b - a).length
    s = d.cross(geo.Vector((0, 0, 1))).normalized()
    t = s.cross(d)
    prof = [(4.2, 0), (rad - 1.2, 0.4), (rad, 1.6), (rad, ln * 0.24)]
    for i in range(4):
        q = ln * (0.28 + 0.115 * i)
        prof += [(rad - 1.3, q), (rad - 1.3, q + ln * 0.03), (rad, q + ln * 0.04), (rad, q + ln * 0.095)]
    prof += [(rad, ln - 1.6), (rad - 1.2, ln - 0.4), (4.2, ln)]
    n = 10
    loops = [[a + d * q + s * r * math.cos(2 * math.pi * k / n) + t * r * math.sin(2 * math.pi * k / n) for k in range(n)] for r, q in prof]
    ob = geo.loft("ferrite", loops, m["plugb"])
    geo.shade(ob, math.radians(34))
    return ob


def tiles(name, m, arts, corner, right, down, nx, ny, plain=()):
    """Perforated steel as a grid of tiles, each showing the same picture; `plain` ones are solid sheet."""
    out = []
    c, r, d = (geo.Vector(v) for v in (corner, right, down))
    for i in range(nx):
        for j in range(ny):
            mid = c + r * (i + 0.5) + d * (j + 0.5)
            if (i, j) in plain:
                q = [mid + r * a + d * b for a, b in ((-0.5, -0.5), (0.5, -0.5), (0.5, 0.5), (-0.5, 0.5))]
                out.append(geo.face(name, q, r.cross(-d), m["zinc"]))
            else:
                out.append(geo.decal(name, r.length, d.length, mid, r, -d, m["print"], arts["perf"][0]))
    return out


def shaded(ob, deg):
    geo.shade(ob, math.radians(deg))
    return ob


__all__ = ["badge", "coiled", "din", "dplug", "ferrite", "hole", "mains", "patch", "pl", "rear_print", "shaded", "tiles", "w3_plate", "wall_plug"]
