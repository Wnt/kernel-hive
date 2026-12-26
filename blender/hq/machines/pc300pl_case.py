"""Plastic of the IBM PC 300PL 6862: lid, ribbed module, ribbed front, bezels, and the drive fronts behind them.

Local frame: x 0 in the middle, y 0 the plane of the front ribs, z 0 the desk. Sources: pc300pl.sources.md.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from parts import mark, wide

from machines import pc300pl_live as live
from machines.ibm5160_art import LOGO

W, H, REAR = 450.0, 128.0, 433.0  # REAR + 16.5 of bezel bow = 450 deep
STEP_X, STEP_Z, FOOT = -129.0, 120.0, 3.0  # left module: its right edge, its top; lower edge of the plastic
SEAM_X, SEAM_Z, LOW_Z = 51.0, 69.0, 28.5  # joints between the three bezels, foot of the lowest
PITCH, RIB = 6.0, 3.0
BACK = 22.5  # the bezels reach this far back from their face
T = 2.5


def bow(x):
    return -(16.5 - 0.000335 * (x - 33) ** 2)


def spread(a, b, step=9.0):
    n = max(1, round(abs(b - a) / step))
    return [a + (b - a) * i / n for i in range(n + 1)]


def dense(poly, n):
    """Cut the sides of a closed polygon; n[i] pieces for side i."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        out += [(p[0] + (q[0] - p[0]) * k / n[i], p[1] + (q[1] - p[1]) * k / n[i]) for k in range(n[i])]
    return out


def slab(name, rows, back, mat, shade=26):
    """A bowed face from a grid of points, its edge carried back to y = back (None: a face only)."""
    import bmesh

    bm = bmesh.new()
    vs = [[bm.verts.new(p) for p in r] for r in rows]
    for a, b in zip(vs, vs[1:], strict=False):
        for i in range(len(a) - 1):
            bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    if back is not None:
        rim = [*vs[0][:-1], *(r[-1] for r in vs[:-1]), *vs[-1][:0:-1], *(r[0] for r in vs[:0:-1])]
        far = [bm.verts.new((v.co.x, back, v.co.z)) for v in rim]
        for i, v in enumerate(rim):
            k = (i + 1) % len(rim)
            bm.faces.new((v, rim[k], far[k], far[i]))
    ob = geo._link(name, bm, mat)
    geo.shade(ob, math.radians(shade))
    return ob


def trim(ob, *ways):
    """Drop the faces that look one of these ways: undersides of ribs and the like, which lie against another part."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    gone = [f for f in bm.faces if any(f.normal.dot(geo.Vector(w)) > 0.99 for w in ways)]
    bmesh.ops.delete(bm, geom=gone, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def facing(ob, at, inward=False):
    """Turn every face of an open skin away from a point (or towards it): the far bake looks along the normals."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.normal_update()
    for f in bm.faces:
        if (f.normal.dot(f.calc_center_median() - geo.Vector(at)) < 0) != inward:
            f.normal_flip()
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def rib_v(x, z0, z1, m, over=False):
    """One front rib; `over` turns it over the top edge and runs it to the rear."""
    if over:
        r = 2.2
        p = [(RIB, z0), (0.5, z0), (0, z0 + 0.5), (0, z1 - r), (0.65, z1 - 0.65), (r, z1), (REAR - 0.5, z1), (REAR, z1 - 0.5), (REAR, z1 - RIB), (RIB, z1 - RIB)]
        return geo.prism("rib", p, "x", x, x + RIB, m["cream"])
    p = [(x, RIB), (x + 0.15, 0.4), (x + 0.55, 0), (x + RIB - 0.55, 0), (x + RIB - 0.15, 0.4), (x + RIB, RIB)]
    return trim(geo.prism("rib", p, "z", z0, z1, m["cream"]), (0, 1, 0))


def module(m):
    """Ribbed left module: base walls 3 mm behind the rib faces, 16 ribs over the top, 19 along the side."""
    k = m["cream"]
    x0, xs = -W / 2, -W / 2 + RIB
    top = geo.box("mtop", (STEP_X - xs, REAR - RIB, T), ((STEP_X + xs) / 2, (REAR + RIB) / 2, STEP_Z - RIB - T), k, 0)
    out = [top]
    for i in range(16):
        out.append(rib_v(x0 + 0.4 + PITCH * i, FOOT, STEP_Z, m, True))
    zs = [FOOT + 0.6 + PITCH * i for i in range(19)]
    for z in zs:
        p = [(xs, z), (x0 + 0.4, z + 0.15), (x0, z + 0.55), (x0, z + RIB - 0.55), (x0 + 0.4, z + RIB - 0.15), (xs, z + RIB)]
        out.append(geo.prism("srib", p, "y", 0.8, REAR, k))
    # wall behind the ribs: closed bands, and between them the rows with three groups of four vent dashes
    open_rows = [zs[i] + RIB + 0.6 for i in range(2, 16)]
    gaps = sorted([REAR - y0 - 4 - 10.2 * j for y0 in (22, 104) for j in range(4)] + [28 + 9.4 * j for j in range(4)])
    edges = [FOOT, *(v for z in open_rows for v in (z, z + 1.8)), STEP_Z - RIB]

    def wall(ya, yb, za, zb):
        ob = geo.box("mside", (1.0, yb - ya, zb - za), (xs + 0.5, (ya + yb) / 2, za), k, 0)
        out.append(trim(ob, (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)))

    for za, zb in zip(edges[::2], edges[1::2], strict=True):
        wall(RIB, REAR, za, zb)
    for z in open_rows:
        ya = RIB
        for g in gaps:
            wall(ya, g - 3.8, z, z + 1.8)
            ya = g + 3.8
        wall(ya, REAR, z, z + 1.8)
    out.append(geo.box("fill_side", (0.4, 412, 108), (xs + 1.3, 212, 5), m["void"], 0))
    return out


def front(m):
    """Ribbed front wall with its vent slots; two pieces, the joint at x -107."""
    k, out = m["cream"], []
    x1, split = 221.0, -107.2
    for a, b, top in ((-W / 2 + RIB, split - 0.5, STEP_Z - RIB), (split + 0.5, SEAM_X, 66.0), (SEAM_X, x1, 30.0)):
        wall = geo.box("fwall", (b - a, T, top - FOOT), ((a + b) / 2, RIB + T / 2, FOOT), k, 0)
        slots = [x for x in (-W / 2 + 0.4 + PITCH * i + RIB + 1.5 for i in range(3, 25)) if a + 2 < x < b - 2 and x < -84]
        if slots:
            geo.cut(wall, [geo.box("s", (2.6, 12, 6.2), (x, RIB, FOOT + 2.4), None, 0) for x in slots])
        out += [wall, geo.box("flip", (b - a, RIB + 0.4, 2.0), ((a + b) / 2, RIB / 2 + 0.2, FOOT), k, 0.4, 1)]
    for i in range(16, 75):
        x = -W / 2 + 0.4 + PITCH * i
        if abs(x + 1.5 - split) < 0.6 or x + RIB > x1 + 0.5:
            continue
        out.append(rib_v(x, FOOT + 1.6, 67 if x < SEAM_X else LOW_Z + 1.5, m))
    out.append(geo.box("fill_front", (150, 0.4, 14), (-146, RIB + T + 0.8, FOOT + 0.5), m["void"], 0))
    out.append(geo.box("fjoint", (1.0, 1, 62), (split, RIB + T, FOOT + 0.4), m["dark"], 0))
    return out


def right_band(m):
    """The right side below the lid: five ribs, set in 4 mm."""
    k, x = m["cream"], 221.0
    out = [geo.box("band", (1.1, REAR - RIB, 28.4 - FOOT), (x - RIB - 0.55, (REAR + RIB) / 2, FOOT), k, 0)]
    for i in range(5):
        z = FOOT + 0.4 + 5.2 * i
        p = [(x - RIB, z), (x - 0.4, z + 0.15), (x, z + 0.55), (x, z + 2.45), (x - 0.4, z + 2.85), (x - RIB, z + RIB)]
        out.append(geo.prism("brib", p, "y", 0.8, REAR, k))
    return out


def lid(m, arts):
    """Lid with its right wall and the small step at the module: one section run back from the bowed joint."""
    k = m["cream"]
    r = 2.0
    top = [(x, H) for x in spread(STEP_X + r, W / 2 - r, 16)]
    out_ = [(STEP_X, STEP_Z - 2.6), (STEP_X, H - r), (STEP_X + 0.6, H - 0.6), *top, (W / 2 - 0.6, H - 0.6), (W / 2, H - r), (W / 2, LOW_Z)]
    inn = [(W / 2 - T, LOW_Z), (W / 2 - T, H - T), *((x, H - T) for x, _ in reversed(top)), (STEP_X + T, H - T), (STEP_X + T, STEP_Z - 2.6)]
    sec = out_ + inn

    def at(d):
        return [geo.Vector((x, bow(x) + BACK + d, z)) for x, z in sec]

    ob = geo.loft("lid", [at(0.25), [geo.Vector((x, REAR, z)) for x, z in sec]], k)
    geo.shade(ob, math.radians(28))
    out = [ob]
    # dark joint towards the bezels
    seam = [[(x, bow(x) + BACK - 0.4, z), (x, bow(x) + BACK + 0.4, z)] for x, z in ((x, H - 0.75) for x in spread(STEP_X + 1.2, W / 2 - 1.2, 16))]
    out.append(slab("lseam", seam, None, m["dark"]))
    out.append(geo.box("lseam2", (0.5, 0.9, H - LOW_Z - 1.5), (W / 2 - 0.6, bow(225) + BACK, LOW_Z + 0.6), m["dark"], 0))

    def line(x0, y0, x1, y1, w=0.7):
        return geo.box("lline", (abs(x1 - x0) + w, abs(y1 - y0) + w, 0.12), ((x0 + x1) / 2, (y0 + y1) / 2, H - 0.05), m["line"], 0)

    for a, b in ((-114, -72), (166, 207)):  # the two rear tabs
        out += [line(a, 393, a, 432), line(b, 393, b, 432), line(a + 2, 421, b - 2, 421, 0.3), line(a + 2, 426, b - 2, 426, 0.3)]
    s = (33, 206, 63.5, 236.5)
    out += [line(s[0], s[1], s[2], s[1], 0.5), line(s[0], s[3], s[2], s[3], 0.5), line(s[0], s[1], s[0], s[3], 0.5), line(s[2], s[1], s[2], s[3], 0.5)]
    out.append(cbm.plate(m, arts, "windows", 17, 20.5, (-118.4, 35, H + 0.08), (1, 0, 0), (0, 1, 0)))
    return out


def shell(name, x0, x1, z0, z1, m, step=11.0, r=0.9):
    """Hollow bezel moulding: bowed face, 2.5 mm walls, open at the back."""
    xs = spread(x0, x1, step)
    f = [(x, bow(x)) for x in xs]
    g = [(x1, bow(x1) + BACK - 0.25), (x0, bow(x0) + BACK - 0.25)]
    ob = geo.prism(name, [*f, g[0], *((x, bow(x) + BACK - 0.25) for x in reversed(xs[1:-1])), g[1]], "z", z0, z1, m["cream"], r, 2)
    inner = [(x, bow(x) + T) for x in xs]
    inner[0], inner[-1] = (x0 + T, bow(x0) + T), (x1 - T, bow(x1) + T)
    geo.cut(ob, [geo.prism("s", inner + [(x1 - T, 40), (x0 + T, 40)], "z", z0 + T, z1 - T, None)])
    return ob


def tub(name, outer, inner, y_in, mat, sharp=24, lip=1.5):
    """Walls from an opening in a bowed face back to a flat inner opening."""
    a = [geo.Vector((x, bow(x) + 0.05, z)) for x, z in outer]
    b = geo.xz(inner, y_in)
    ob = geo.loft(name, [a, b, geo.xz(inner, y_in + lip)] if lip else [a, b], mat, False, False)
    geo.shade(ob, math.radians(sharp))
    # an open skin comes out with its faces turned away from the hollow, which bakes the light of the wrong side
    xs, zs = [p[0] for p in outer], [p[1] for p in outer]
    return facing(ob, ((min(xs) + max(xs)) / 2, y_in / 2, (min(zs) + max(zs)) / 2 + 6), True)


def floppy(m, arts):
    k = m["cream"]
    ob = shell("fbezel", STEP_X, SEAM_X - 0.25, SEAM_Z + 0.25, H, m)
    o = [(-74, 108), (36.5, 108), (36.5, 98), (4.3, 98), (4.3, 81.5)]
    i = [(-58, 105.8), (35.6, 105.8), (35.6, 97.2), (0, 97.2), (-0.6, 96.6)]
    n = [14, 1, 4, 2, 7]
    for q in range(12):  # the lower left is one long sweep outside and nearly a corner inside
        s, c = math.sin(math.radians(7.5 * q)), math.cos(math.radians(7.5 * q))
        o.append((-46 - 28 * s, 108 - 26.5 * c))
        i.append((-44 - 14 * s**0.3, 105.8 - 9.2 * c**0.3))
        n.append(1)
    out, inn = dense(o, n), dense(i, n)
    geo.cut(ob, [geo.prism("s", out, "y", -30, 2, None)])
    y = bow(-10) + 15
    parts = [ob, tub("fscoop", out, inn, y, k)]
    slot = [(-58.4, 96.2), (36, 96.2), (36, 106.2), (-58.4, 106.2)]
    back = geo.box("fill_slot", (94.4, 0.2, 10), (-11.2, FD_Y - 1.25, 96.2), m["void"], 0)
    geo.cut(back, [geo.box("s", (90.2, 4, 4.0), (-13.1, FD_Y - 1.25, 99.2), None, 0)], m["void"])
    parts.append(back)
    parts.append(geo.loft("fslot", [geo.xz(slot, y + 1), geo.xz(slot, FD_Y - 1.15)], m["dark"], False, False))
    # the shutter inside the slot: it hangs from its upper edge and gives way to the diskette
    parts += live.tag("flap_fd0", geo.box("fshutter", (92, 0.8, 6.0), (-11, y + 5, 99.6), m["dark"], 0))
    # eject button in its dimple
    x, z = 17.0, 87.0
    f = bow(x)
    ring = [geo.xz([(x + r * math.cos(t), z + r * math.sin(t)) for t in (2 * math.pi * q / 24 for q in range(24))], y) for r, y in ((6.3, f - 0.12), (5.4, f + 0.5), (4.9, f + 1.4), (4.9, f + 2.2))]
    geo.cut(ob, [geo.cylinder("s", 6.25, f - 3, f + 6, "y", None, (x, z), 24)])
    parts.append(facing(geo.loft("fdimple", ring, k, False, True), (x, f - 10, z), True))
    parts += live.tag("button_fd0", geo.cylinder("feject", 4.6, f - 3.4, f + 2, "y", m["blue"], (x, z), 24, 0.7))
    # lamp: a metal-rimmed hole on the scooped floor
    t = (88.0 - 81.5) / (96.6 - 81.5)
    c = geo.Vector((-40.6, bow(-40) * (1 - t) + y * t, 88.0))
    nrm = geo.Vector((0, -(96.6 - 81.5), y - bow(-40))).normalized()
    up = geo.Vector((0, nrm.z, -nrm.y))
    for r, d, mat in ((2.3, 0.12, "pins"), (1.55, 0.2, "void")):
        pts = [c + nrm * d + geo.Vector((r * math.cos(a), 0, 0)) + up * r * math.sin(a) for a in (2 * math.pi * q / 16 for q in range(16))]
        parts.append(geo.face("flamp", pts, nrm, m[mat]))
    live.tag("lamp_fd0", parts[-1])  # the hole inside the metal rim
    return parts + badge(m)


def badge(m):
    """Raised eight-bar letters."""
    x0, z1, w = -119.0, 119.3, 28.0
    p, h = 11.7 / 7.75, 11.7 / 7.75 * 0.6
    out = []
    for r, bars in enumerate(LOGO):
        for a, b, c, e in bars:
            t = z1 - r * p
            q = [(x0 + a * w / 1000, t), (x0 + b * w / 1000, t), (x0 + c * w / 1000, t - h), (x0 + e * w / 1000, t - h)]
            y = bow((q[0][0] + q[1][0]) / 2)
            f = [(sum(v[0] for v in q) / 4 + (u - sum(v[0] for v in q) / 4) * 0.94, z + (0.12 if z < t else -0.12)) for u, z in q]
            out.append(geo.loft("badge", [geo.xz(q, y + 0.05), geo.xz(f, y - 0.55)], m["blue"], False, True))
    return [geo.join(out, "badge")]


def cdrom(m, arts):
    """Bezel with its funnel; the drive front itself is `cd_drive`."""
    ob = shell("cbezel", SEAM_X + 0.25, W / 2, SEAM_Z + 0.25, H, m)
    o, i = [(61, 119), (209.5, 119), (209.5, 73.4), (61, 73.4)], [(62.2, 117), (207.8, 117), (207.8, 75.4), (62.2, 75.4)]
    n = [18, 3, 18, 3]
    geo.cut(ob, [geo.prism("s", dense(o, n), "y", -30, 14, None)])
    geo.cut(ob, [geo.box("s", (158, 40, 8), (135, 18.5, SEAM_Z - 2), None, 0)])  # room for the drive when the cover lifts
    return [ob, tub("cfunnel", dense(o, n), dense(i, n), CD_Y - 1.0, m["cream"], lip=0)]


CD_Y = -0.5  # face of the CD-ROM drive
FD_Y = 11.5  # face of the diskette drive, behind the slot of the bezel


def cd_drive(m, arts):
    """The LG drive of the reference: tray door above, controls below. Origin of the maths: its lower left corner."""
    k, y = m["drive"], CD_Y
    x0, z0 = 61.0, 75.0
    body = geo.box("cdface", (148, 6, 42.5), (x0 + 74, y + 3, z0), k, 0.6, 2)
    tray = geo.box("cdtray", (129.7, 3, 17.6), (132.5, y + 0.5, 97.8), k, 0.5, 2)
    gap = geo.box("cdgap", (130.6, 1, 18.5), (132.5, y + 0.35, 97.35), m["line"], 0)
    live.hollow(body, y - 2, y + 9, m["dark"])
    live.hollow(gap, y - 2, y + 3, m["dark"])
    out = [body, gap, *live.tag("tray_cd", tray, *live.tray(m, y + 2.5)), *live.slides(m, y + 7)]
    out.append(geo.cylinder("cdphone", 3.3, y - 0.9, y + 1, "y", m["dark"], (77.6, 86.4), 20, 0.4))
    out.append(geo.cylinder("cdhole", 1.75, y - 0.95, y + 1, "y", m["void"], (77.6, 86.4), 14))
    out.append(geo.box("cdwslot", (13.4, 1, 5.0), (95, y + 0.4, 84.0), m["line"], 0))
    out.append(geo.cylinder("cdwheel", 5.6, 84.6, 88.2, "z", k, (95, y + 3.6), 26, 0.3))
    out += live.tag("lamp_cd", geo.box("cdled", (5.0, 1, 1.9), (154.7, y + 0.3, 83.7), m["lampoff"], 0.2, 1))
    out.append(geo.cylinder("cdpin", 0.8, y - 0.06, y + 1, "y", m["void"], (158.4, 90.3), 10))
    for x in (170, 188):
        out.append(geo.box("cdbgap", (13.4, 1, 6.6), (x, y + 0.4, 80.8), m["line"], 0))
        out.append(geo.box("cdbtn", (12.2, 3, 5.4), (x, y - 0.3, 81.4), k, 0.5, 2))
    live.tag("button_cd", out[-1])
    axes = ((1, 0, 0), (0, 0, 1))
    prints = wide(m, arts, "x32", 10, (125.6, y - 1.06, 106.2), *axes), wide(m, arts, "max", 8.4, (136.6, y - 1.06, 105.8), *axes)
    out += live.tag("tray_cd", *prints)
    out += [mark(m, arts, n, h, (x, y - 0.08, z)) for n, h, x, z in (("phones", 2.8, 77.6, 91.6), ("wedge", 2.2, 95, 91.0), ("skip", 2.0, 170, 90.6), ("eject", 2.0, 188, 90.6))]
    # plain bodies of the two drives; they stay in the chassis when the cover lifts off
    out.append(live.hollow(geo.box("cdbody", (146, 194, 41), (x0 + 74, y + 6 + 97, z0 + 0.7), m["zinc"], 0.6, 1), y - 2, y + 156, m["dark"]))
    fd = [geo.box("fdbody", (101.6, 146, 25.4), (-14, FD_Y + 73, 86.2), m["zinc"], 0.6, 1)]
    fd.append(geo.box("fdface", (101.6, 1.2, 25.0), (-14, FD_Y - 0.5, 86.4), m["collar"], 0.3, 1))
    for ob in fd:  # the slot that takes the diskette
        geo.cut(ob, [geo.box("s", (92, 64, 4.0), (-14, FD_Y + 30, 99.2), None, 0)], m["void"])
    out += fd
    out.append(geo.box("fdeject", (9, 1.0, 6.0), (17, FD_Y - 1.4, 88), m["black"], 0.3, 1))
    out.append(wide(m, arts, "cd", 11, (131, y - 0.08, 85.4), *axes))
    return out


def low_bezels(m, arts):
    """Blank bezel, the wing that slopes down to the ribs, and the blue bar with the name."""
    k = m["cream"]
    ob = shell("blank", SEAM_X + 0.25, W / 2, LOW_Z, SEAM_Z - 0.25, m)
    for z, y in ((SEAM_Z - 3, -1.5), (LOW_Z, 1.0)):  # room for the drive when the cover lifts
        geo.cut(ob, [geo.box("s", (158, 40, 8), (135, y + 20, z - 4), None, 0)])
    y0 = bow(SEAM_X)
    out = [ob]
    lo = [(SEAM_X - 0.35, y0, LOW_Z), (SEAM_X - 0.35, y0, SEAM_Z - 0.4), (-14, -0.9, SEAM_Z - 0.4), (-14, -0.9, 40.0)]
    out.append(geo.hull("wing", lo, [(x, RIB + 0.5, z) for x, _, z in lo], k, 0.5, 2))
    out.append(geo.box("bseam", (0.7, 6, SEAM_Z - LOW_Z), (SEAM_X, y0 + 4.6, LOW_Z + 0.5), m["dark"], 0))
    out.append(geo.box("bseam", (0.7, 6, H - SEAM_Z - 1.2), (SEAM_X, y0 + 4.6, SEAM_Z), m["dark"], 0))
    out.append(slab("hseam", [[(x, bow(x) + d, SEAM_Z) for x in spread(SEAM_X, W / 2 - 1, 16)] for d in (0.9, 5)], None, m["dark"]))
    out.append(geo.box("jseam", (T, 0.7, H - LOW_Z), (W / 2 - T, bow(225) + BACK, LOW_Z), m["dark"], 0))
    # blue bar: upper face nearly upright, the lower two fifths falling back a little
    x0, x1, z0, fold, z1 = -110.0, 36.0, 50.0, 57.5, SEAM_Z - 0.6

    def dep(x, z):
        return bow(x) + (1.0 + (z1 - z) * 0.03 if z >= fold else 1.33 + (fold - z) * 0.06)

    rows = []
    for z, dx, d in ((z0, 3.4, 0.7), (z0 + 0.5, 2.2, 0.2), (z0 + 1.4, 0.9, 0), (z0 + 3.4, 0, 0), (fold, 0, 0), (fold + 0.02, 0, 0), (z1 - 0.6, 0, 0), (z1, 0, 0.5)):
        rows.append([geo.Vector((x, dep(x, z) + d, z)) for x in spread(x0 + dx, x1, 8)])
    out.append(slab("bluebar", rows, 2.0, m["bar"], 14))
    rect, asp = arts["bar"]
    w = 65.6
    h = w / asp

    def on(u, v):
        x, z = -73.4 + u * w, fold - 0.4 + v * h
        return (x, dep(x, z) - 0.09, z)

    out.append(geo.wrap_decal("d_bar", on, m["decal"], rect, 8, 2))
    return out


def controls(m, arts):
    """Power button in its ring, the three raised signs and their lamps, the Intel sticker."""
    k, x, z = m["cream"], -202.0, 93.0

    def ring(r, y, n=32):
        return geo.xz([(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)

    out = [geo.loft("pring", [ring(10.0, RIB + 0.4), ring(10.0, 0.6), ring(10.0, -0.3), ring(9.6, -0.7), ring(9.0, -0.6), ring(7.5, 2.6), ring(7.5, 5)], k, False, False)]
    btn = geo.loft("pbutton", [ring(7.0, 5), ring(7.0, -0.2), ring(6.5, -0.9), ring(4.6, -1.35), ring(2.2, -1.55)], m["white"], False, True)
    geo.shade(btn, math.radians(50))
    out += [btn, geo.cylinder("fill_pring", 7.6, 4.0, 4.4, "y", m["void"], (x, z), 20)]
    sx, r = -208.2, 0.5
    # flat seats fill the grooves behind the signs

    def arc(z, a0, a1, step, rx, rz):
        return [(sx + rx * math.cos(math.radians(a)), z + rz * math.sin(math.radians(a))) for a in range(a0, a1 + 1, step)]

    # power: a closed ring with a stroke through its top. Disk: an upright cylinder
    out += [geo.pipe("sign", arc(73.4, 90, 450, 24, 2.7, 2.7), r, -0.35, k, 5), geo.pipe("sign", [(sx, 74.0), (sx, 78.0)], r, -0.35, k, 5)]
    out.append(geo.pipe("sign", arc(63.0, 0, 360, 24, 2.3, 1.1), r * 0.9, -0.35, k, 5))
    out.append(geo.pipe("sign", [(sx - 2.3, 63.0), *arc(59.0, 180, 360, 30, 2.3, 1.1), (sx + 2.3, 63.0)], r * 0.9, -0.35, k, 5))
    for a, b in ((-2.4, 0), (1.8, 2.5), (1.8, -2.5)):
        out.append(geo.box("sign", (2.2, 1.6, 2.0), (sx + a, 0, 48.5 + b - 1.0), k, 0.3, 1))
    for p in ([(sx - 2.4, 48.5), (sx, 48.5)], [(sx + 1.8, 51), (sx, 51), (sx, 46), (sx + 1.8, 46)]):
        out.append(geo.pipe("sign", p, 0.4, -0.2, k, 6))
    for name, z1 in (("lamp_power", 73.8), ("lamp_hd", 61.3), ("lamp_net", 49.1)):
        out.append(geo.box("lampseat", (3.2, 2.2, 5.4), (-202.6, 1.9, z1 - 2.7), k, 0.4, 1))
        out += live.tag(name, geo.cylinder("lamp", 1.1, 0.72, 2, "y", m["void"], (-202.6, z1), 14))
    out.append(geo.box("stickseat", (19.4, 2.0, 24.4), (212.0, 0.6, FOOT + 0.8), m["pins"], 0.2, 1))
    out.append(cbm.plate(m, arts, "intel", 19, 24, (212.0, -0.5, FOOT + 13.0)))
    return out


def plastic(m, arts):
    """Everything that comes away with the cover."""
    f = front(m)
    mod = module(m)
    hole = [geo.cylinder("s", 9.7, -3, RIB + T + 0.05, "y", None, (-202, 93), 24)]
    for ob in [*f, *mod]:  # the ring is let into the ribs
        if ob.name.startswith("rib") and any(abs(v.co.x + 202) < 10 for v in ob.data.vertices):
            geo.cut(ob, [geo.cylinder("s", 9.7, -3, RIB + 0.1, "y", None, (-202, 93), 24)])
        elif ob.name.startswith("fwall") and ob.data.vertices[0].co.x < -110:
            geo.cut(ob, hole)
    return [*mod, *f, *right_band(m), *lid(m, arts), *floppy(m, arts), *cdrom(m, arts), *low_bezels(m, arts), *controls(m, arts)]


__all__ = ["bow", "cd_drive", "mark", "pl", "plastic"]
