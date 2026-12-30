"""Desk mates of the H500: HP EliteDisplay E232 monitor, Dell KB216 keyboard, Logitech M100 mouse, and the leads between them.
Each is modelled standing at its own origin, front -Y, z 0 the desk. Sizes and what is estimated: sources.md.
"""

import math

import geo
import pipeline as pl
from machines.ultra20 import ports as up
from machines.h500 import desk_art as pic
from machines.h500.live import tag
from machines.h500.case import flat, lathe, picture, rect, ring, tint

BACK, UP = (-1, 0, 0), (0, 0, 1)


def materials(a, m):
    m |= {
        "mshell": pl.material("mshell", "#29292c", 0.5, grain=a, normal=0.25),
        "silver": pl.material("silver", "#929397", 0.38, 0.4, grain=a, normal=0.08),
        "screen": pl.material("screen", "#101214", 0.3),
        "tube": pl.material("tube", "#101214", 0.3),
        "keys": pl.material("keys", "#ffffff", 0.48, tex=f"{a}/h500_keys.png"),
        "mtop": pl.material("mtop", "#3a3c40", 0.44),
    }
    return m


# --- monitor ---------------------------------------------------------------

MW, MH, LIFT = 549.3, 336.9, 122.0
PIC_W, PIC_H, SIDE, CHIN = 509.2, 286.4, 20.05, 31.0
TILT = -3.0
CN = -78.0  # the DisplayPort socket among the downward ones: its place is ESTIMATED
MZ = LIFT + CHIN + PIC_H / 2  # centre of the picture
HZ = LIFT + MH / 2


def monitor(m, arts):
    def lp(w, h, r, y, cz=HZ, n=4):
        return geo.xz(geo.rrect(w, h, r, n, 0, cz), y)

    p = []
    # front frame, silver band round the side, black back that tapers off
    p.append(geo.loft("bez", [lp(PIC_W + 1.0, PIC_H + 1.0, 0.4, 3.4, MZ), lp(PIC_W + 1.0, PIC_H + 1.0, 0.4, 0.6, MZ), lp(PIC_W + 2.4, PIC_H + 2.4, 0.9, 0, MZ),
                              lp(MW - 2.2, MH - 2.2, 7, 0), lp(MW - 0.4, MH - 0.4, 8, 1.0), lp(MW - 0.4, MH - 0.4, 8, 5.4)], m["mshell"], False, False))  # fmt: skip
    p.append(
        geo.loft(
            "band",
            [
                lp(MW - 1.6, MH - 1.6, 7.6, 5.0),
                lp(MW, MH, 8, 5.6),
                lp(MW, MH, 8, 14.6),
                lp(MW - 1.6, MH - 1.6, 7.6, 15.2),
            ],
            m["silver"],
            False,
            False,
        )
    )
    back = geo.loft(
        "mback",
        [
            lp(MW - 1.0, MH - 1.0, 8, 14.8),
            lp(MW - 1.4, MH - 1.4, 8, 18.5),
            lp(MW - 8, MH - 8, 10, 22.5),
            lp(MW - 60, MH - 46, 26, 31),
            lp(MW - 150, MH - 120, 40, 36),
            lp(MW - 240, MH - 200, 40, 37.5),
        ],
        m["mshell"],
        False,
        True,
    )
    geo.shade(back, math.radians(40))
    geo.cut(back, [geo.prism("c", rect(-132, LIFT - 5, 132, LIFT + 78, 3, 2), "y", 21, 60, m["mshell"])])
    p.append(back)
    screen, edge = geo.crt_glass(PIC_W + 1, PIC_H + 1, 0.0, 2.6, MZ, (PIC_W, PIC_H), m["screen"], m["tube"], 1)
    edge.data.materials.clear()
    edge.data.materials.append(m["mshell"])
    edge.name = "pborder"
    p.append(edge)
    p.append(picture(m, arts, "hpwhite", 13, 13, (0, -0.07, LIFT + 15.5), (1, 0, 0), UP, "decal"))
    p.append(picture(m, arts, "mword", 34, 4, (-MW / 2 + 34, -0.07, LIFT + 14), (1, 0, 0), UP, "decal"))
    p.append(picture(m, arts, "mbtn", 76, 9, (MW / 2 - 60, -0.07, LIFT + 12), (1, 0, 0), UP, "decal"))
    lamp = lathe("mled", [(0.95, -0.16), (0.95, 0.1)], "y", m["mshell"], (MW / 2 - 28.6, LIFT + 12.1), 12, True, False)
    p += tag("lamp_monitor", tint(lamp, m, arts, "dark"))
    # slot line near the top, on the sloping part of the back
    top = LIFT + MH
    zv = top - 41
    for i in range(5):
        c = geo.Vector((-192 + 96 * i, 0, zv))
        hit, loc, n, _ = back.ray_cast(geo.Vector((c.x, 80, zv)), geo.Vector((0, -1, 0)))
        n = n.normalized() if hit else geo.Vector((0, 1, 0))
        u = geo.Vector((0, -n.z, n.y)).normalized()
        p.append(picture(m, arts, "mvent", 96, 4, (c.x, loc.y + 0.5, zv), BACK, u, "decal"))
    # recess for the leads with the rating label, lock slot and clips; mounting pad behind the stand
    p.append(picture(m, arts, "rating", 140, 21, (4, 21.08, LIFT + 46), BACK, UP))
    p.append(lathe("lockr", [(5.4, 21), (5.4, 22.4), (4.4, 23)], "y", m["mshell"], (58, LIFT + 24), 16))
    p.append(
        tint(
            flat("locks", rect(54.8, LIFT + 23, 61.2, LIFT + 25.2, 0.8, 2), "y", 23.05, m["mshell"], (0, 1, 0)),
            m,
            arts,
            "void",
        )
    )
    for x in (34, -58):
        p.append(geo.box("clip", (10, 6, 8), (x, 24, LIFT + 14), m["mshell"], 1.0, 1))
    p.append(geo.box("conn", (190, 14, 14), (0, 28, LIFT + 63), m["mshell"], 1.0, 1))
    for x, w, h in ((CN, 16, 5), (-46, 15, 4.5), (-10, 17, 9)):  # their order is not visible in any photo
        p.append(tint(geo.box("cn", (w, h, 1), (x, 28, LIFT + 62), m["mshell"], 0), m, arts, "mid"))
    p.append(geo.box("pad", (118, 5, 118), (0, 39, HZ - 55), m["mshell"], 2.0, 2))
    p.append(tint(geo.box("lockl", (2, 9, 5), (-MW / 2 + 7, 19, HZ - 6), m["mshell"], 0), m, arts, "void"))
    for ob in [*p, screen]:
        geo.move(ob, (0, 0, 0), (TILT, 0, 0), (0, 36, HZ))
    p += stand(m, arts)
    return p, screen


LEAN, FOOT = 8.0, 24.0  # degrees back; front face of the column where it meets the base


def stand(m, arts):
    s = m["silver"]
    # column: a slab bowed on its front, leaning back; 0 at the foot
    top = 330.0
    out = []

    def sect(w, t):
        bow = [(-w / 2 + w * i / 6, -9 * math.sin(math.pi * i / 6)) for i in range(7)]
        return [(w / 2 - 1.2, t), (-w / 2 + 1.2, t), (-w / 2, t - 1.2), *bow, (w / 2, t - 1.2)]

    rows = [(sect(112, 15), 6), (sect(112, 15), top - 1), (sect(110, 14), top)]
    col = geo.loft("col", [geo.xy(q, z) for q, z in rows], s)
    geo.shade(col, math.radians(30))
    geo.cut(col, [geo.box("c", (40, 80, 64), (0, 0, 37), s, 0)])
    out.append(col)
    out.append(picture(m, arts, "hpblack", 45, 45, (0, 15.08, top - 76), BACK, UP, "decal"))
    out.append(tint(geo.box("rail", (52, 2, 150), (0, -9.4, top - 172), s, 0.5, 1), m, arts, "dark"))
    for ob in out:
        geo.move(ob, (0, FOOT, 0), (-LEAN, 0, 0), (0, 0, 0))
    out.append(tint(geo.box("hinge", (62, 24, 70), (0, 48, HZ - 35), s, 3, 2), m, arts, "dark"))
    # base plate, a little bent, with the turning disc's line
    bw, bd = 213.0, 189.0
    rows = []
    for i in range(9):
        x = -bw / 2 + bw * i / 8
        z = 7.5 - 4.2 * (2 * i / 8 - 1) ** 2
        rows.append((x, z))
    prof = [*[(x, z) for x, z in rows], *[(x, max(0.0, z - 4.5)) for x, z in reversed(rows)]]
    base = geo.prism("base", prof, "y", 30 - bd / 2, 30 + bd / 2, s, 0.8, 1)
    out.append(base)

    def bend(x):
        return 7.5 - 4.2 * (2 * x / bw) ** 2

    a, b = ring(68, 40), ring(67.2, 40)
    bm = (
        [geo.Vector((x, y + 30, bend(x) + 0.06)) for x, y in a],
        [geo.Vector((x, y + 30, bend(x) + 0.06)) for x, y in b],
    )
    out.append(tint(geo.loft("dring", list(bm), s, False, False), m, arts, "grey"))
    if out[-1].data.polygons[0].normal.z < 0:
        out[-1].data.flip_normals()
    return out


def far_monitor(m):
    k = m["mshell"]
    p = [
        geo.loft(
            "f",
            [
                geo.xz(geo.rrect(w, h, 1, 1, 0, cz), y)
                for w, h, cz, y in (
                    (PIC_W, PIC_H, MZ, 2.8),
                    (PIC_W, PIC_H, MZ, 0),
                    (MW, MH, HZ, 0),
                    (MW, MH, HZ, 18),
                    (MW - 60, MH - 46, HZ, 31),
                    (MW - 240, MH - 200, HZ, 38),
                )
            ],
            k,
            False,
            True,
        )
    ]
    for ob in p:
        geo.move(ob, (0, 0, 0), (TILT, 0, 0), (0, 36, HZ))
    legs = [geo.box("f", (36, 20, 88), (s * 38, 2, 0), k, 0) for s in (-1, 1)] + [
        geo.box("f", (112, 22, 242), (0, 3, 88), k, 0)
    ]
    p += [geo.move(o, (0, FOOT, 0), (-LEAN, 0, 0)) for o in legs]
    p += [geo.box("f", (213, 189, 6), (0, 30, 0), k, 0), geo.box("f", (60, 24, 70), (0, 48, HZ - 35), k, 0)]
    return p


# --- keyboard ----------------------------------------------------------------

KW, KD = pic.KW, pic.KD
KT = math.tan(math.radians(4.0))
FRONT_Z = 11.2


def deck(y):
    return FRONT_Z + (y + KD / 2) * KT


def spread(ob, arts):
    """The one picture of the keyboard's top, projected straight down."""
    lay = pl.layer(ob.data, "art").data
    me = ob.data
    for lp in me.loops:
        c = me.vertices[lp.vertex_index].co
        lay[lp.index].uv = (min(max(c.x / KW + 0.5, 0.0005), 0.9995), min(max(c.y / KD + 0.5, 0.002), 0.998))
    return ob


def keyboard(m, arts):
    k = m["keys"]

    def outline(inset, r=3.2):
        return geo.rrect(KW - 2 * inset, KD - 2 * inset, r, 3)

    loops = [geo.xy(outline(3, 2), 2.2), geo.xy(outline(0.6), lambda x, y: 3.2 + 0.2 * (y + KD / 2) * KT), geo.xy(outline(0), lambda x, y: deck(y) - 2.2),
             geo.xy(outline(0.5), lambda x, y: deck(y) - 0.7), geo.xy(outline(1.6), lambda x, y: deck(y))]  # fmt: skip
    out = [spread(geo.loft("kcase", loops, k), arts)]
    geo.shade(out[0], math.radians(35))
    for x0, y0, x1, y1, _s in pic.keys():
        a, b = (x0 - pic.KX) / pic.PX - KW / 2, (x1 - pic.KX) / pic.PX - KW / 2
        c, d = KD / 2 - (y1 - pic.KY) / pic.PX, KD / 2 - (y0 - pic.KY) / pic.PX
        t = 2.0 if y0 < 100 else 3.3

        def lp(i, h, r, a=a, b=b, c=c, d=d):
            return geo.xy(rect(a + i, c + i, b - i, d - i, r, 1), lambda x, y: deck(y) + h)

        ob = geo.loft("caps", [lp(-0.15, -0.3, 1.3), lp(0.1, t - 0.45, 1.3), lp(0.6, t, 1.0)], k, False, True)
        out.append(spread(ob, arts))
    for x in (-KW / 2 + 30, KW / 2 - 30):
        for y in (-KD / 2 + 12, KD / 2 - 14):
            f = geo.box("kfoot", (28, 9, 2.6 + (deck(y) - FRONT_Z) * 0.2), (x, y, 0), k, 0.6, 1)
            lay = pl.layer(f.data, "art").data
            for q in lay:
                q.uv = (0.5, 0.88)
            out.append(f)
    for x, name in ((1493, "num"), (1569, "caps"), (1646, "scroll")):
        c = ((x - pic.KX) / pic.PX - KW / 2, KD / 2 - (102 - pic.KY) / pic.PX)
        lens = geo.face("klamp", geo.xy(ring(0.5, 12, *c), lambda a, b: deck(b) + 0.05), UP, m["keys"])
        out += tag("lamp_" + name, tint(lens, m, arts, "dark"))
    return out


KCORD = ((1187 - 902) / pic.PX, KD / 2, 11.5)


def far_keyboard(m):
    y0, y1 = -KD / 2, KD / 2
    prof = [
        (y0 + 2, 1),
        (y0, 8),
        (y0 + 2, deck(y0) + 1.0),
        (y0 + 4, deck(y0) + 3),
        (y1 - 24, deck(y1 - 24) + 3),
        (y1 - 3, deck(y1) + 1),
        (y1, deck(y1) - 2),
        (y1 - 1, 2),
    ]
    return [geo.prism("f", prof, "x", -KW / 2, KW / 2, m["mshell"])]


# --- mouse ------------------------------------------------------------------

ML = 113.0
# half widths of the top view against the distance from the front, both read off the maker's straight-down photo
OUT = [
    (0.0, 0.14),
    (0.012, 0.25),
    (0.035, 0.335),
    (0.1, 0.409),
    (0.2, 0.452),
    (0.3, 0.480),
    (0.45, 0.500),
    (0.6, 0.491),
    (0.7, 0.471),
    (0.8, 0.427),
    (0.9, 0.330),
    (0.96, 0.220),
    (0.99, 0.115),
    (1.0, 0.05),
]
MWD = 62.0


def smooth(pts, t):
    """Catmull-Rom through (t, value) stations."""
    i = next((i for i in range(1, len(pts)) if t <= pts[i][0]), len(pts) - 1)
    (a, p), (b, q) = pts[i - 1], pts[i]
    (a0, p0), (b1, q1) = pts[max(i - 2, 0)], pts[min(i + 1, len(pts) - 1)]
    f = (t - a) / (b - a)
    m0 = (q - p0) / max(b - a0, 1e-6) * (b - a)
    m1 = (q1 - p) / max(b1 - a, 1e-6) * (b - a)
    return (
        (2 * f**3 - 3 * f * f + 1) * p + (f**3 - 2 * f * f + f) * m0 + (3 * f * f - 2 * f**3) * q + (f**3 - f * f) * m1
    )


# height of the back along the middle (ESTIMATED profile, 38 mm at its top)
HIGH = [
    (0, 9.2),
    (0.012, 14.5),
    (0.035, 19),
    (0.1, 24.5),
    (0.25, 31.4),
    (0.45, 36.8),
    (0.6, 38),
    (0.75, 35.4),
    (0.88, 27.5),
    (0.96, 17.5),
    (0.99, 11.8),
    (1.0, 9.2),
]


def mpoint(t, s):
    """Point of the shell: t from the front, s from -1 to 1 across."""
    w, h = smooth(OUT, t), smooth(HIGH, t)
    edge = 9.0 + 14.5 * math.sin(math.pi * t)  # the seam arches: the side is tallest in the middle
    z = edge + (h - edge) * (1 - abs(s) ** 2.7)
    return geo.Vector((s * w * MWD, ML / 2 - t * ML, z))


WELL_W, WELL_L, WELL_Y = 13.2, 20.4, ML / 2 - 0.19 * ML


def on_shell(x, y, up_=0.1):
    """Point of the shell above (x, y)."""
    t = (ML / 2 - y) / ML
    s = max(-1, min(1, x / (smooth(OUT, t) * MWD)))
    return mpoint(t, s) + geo.Vector((0, 0, up_))


def stadium(x, y, inset=0.0):
    """Where the ray from the well's middle towards (x, y) meets its outline, drawn in by `inset`."""
    r, h = WELL_W / 2 - inset, (WELL_L - WELL_W) / 2
    d = math.hypot(x, y)
    x, y = x / d, y / d
    if abs(y) * r <= h * abs(x):
        k = r / abs(x)
    else:  # the round end: |k(x, y) - (0, h)| = r
        b = h * abs(y)
        k = b + math.sqrt(b * b - h * h + r * r)
    return k * x, k * y


def well_rays(ts, ss):
    """The patch of the shell round the well: its grid indices and its rim as (t, s), three steps an edge."""
    j0, j1 = ts.index(0.07), ts.index(0.31)
    i0, i1 = ss.index(-0.5), ss.index(0.5)
    path = [(j0, i) for i in range(i0, i1)] + [(j, i1) for j in range(j0, j1)]
    path += [(j1, i) for i in range(i1, i0, -1)] + [(j, i0) for j in range(j1, j0, -1)]
    return (j0, j1, i0, i1), path


def mshell(m, ts, ss):
    """The dark lid, with a true opening for the wheel."""
    (j0, j1, i0, i1), path = well_rays(ts, ss)
    bm = geo.bmesh.new()
    g = [
        [bm.verts.new(mpoint(t, s)) if not (j0 < j < j1 and i0 < i < i1) else None for i, s in enumerate(ss)]
        for j, t in enumerate(ts)
    ]
    more, ring_ = {}, []
    for a, b in zip(path, path[1:] + path[:1], strict=True):
        (ta, sa), (tb, sb) = ((ts[q[0]], ss[q[1]]) for q in (a, b))
        mid = [(ta + (tb - ta) * k / 3, sa + (sb - sa) * k / 3) for k in (1, 2)]
        vs = [bm.verts.new(mpoint(*q)) for q in mid]
        more[a, b], more[b, a] = vs, vs[::-1]
        ring_ += [((ta, sa), g[a[0]][a[1]]), *zip(mid, vs, strict=True)]
    for j in range(len(ts) - 1):
        for i in range(len(ss) - 1):
            if j0 <= j < j1 and i0 <= i < i1:
                continue
            c = [(j, i), (j + 1, i), (j + 1, i + 1), (j, i + 1)]
            vs = []
            for a, b in zip(c, c[1:] + c[:1], strict=True):
                vs += [g[a[0]][a[1]], *more.get((a, b), ())]
            bm.faces.new(vs)
    loops = [[v for _, v in ring_]]
    for f in (0.45, 0.8, 1.0):
        lp = []
        for (t, s), _ in ring_:
            x, y = s * smooth(OUT, t) * MWD, ML / 2 - t * ML - WELL_Y
            u, v = stadium(x, y, 0.3)
            lp.append(bm.verts.new(on_shell(x + (u - x) * f, WELL_Y + y + (v - y) * f, 0)))
        loops.append(lp)
    n = len(ring_)
    for p, q in zip(loops, loops[1:], strict=False):
        for i in range(n):
            bm.faces.new((p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]))
    geo.bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # "caps": left out of the weighted normals, so that the gloss follows the true curve and not the cut faces
    top = geo._link("caps_mtop", bm, m["mtop"])
    if sum(p.normal.z * p.area for p in top.data.polygons) < 0:
        top.data.flip_normals()
    geo.shade(top, math.pi)
    top.data.normals_split_custom_set_from_vertices([mnormal(v.co) for v in top.data.vertices])
    return top


def mnormal(p):
    """Outward direction of the shell at a point of it."""
    t = min(max((ML / 2 - p.y) / ML, 0.002), 0.998)
    s = min(max(p.x / (smooth(OUT, t) * MWD), -1), 1)
    e = 0.0015
    a = mpoint(t + e, s) - mpoint(t - e, s)
    b = mpoint(t, min(s + 0.01, 1)) - mpoint(t, max(s - 0.01, -1))
    n = a.cross(b).normalized()
    return n if n.z >= 0 else -n


def mwheel(m, arts):
    """Raised rim, dark well and the rubber wheel: a smooth barrel whose cross grooves are printed."""
    n, loops = 56, []
    for inset, z in ((0, -0.3), (0.05, 0.3), (0.35, 0.62), (0.8, 0.66), (1.2, 0.4), (1.5, -0.3), (1.7, -4.5)):
        lp = []
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = stadium(math.cos(a) * WELL_W, math.sin(a) * WELL_L, inset)
            lp.append(on_shell(x, WELL_Y + y, z))
        loops.append(lp)
    seat = geo.loft("mrim", loops[:6], m["print"], False, False)
    pit = geo.loft("mpit", loops[5:], m["print"], False, True)
    for ob in (seat, pit):
        geo.shade(ob, math.radians(60))
    out = [tint(seat, m, arts, "black"), tint(pit, m, arts, "void")]
    zc = on_shell(0, WELL_Y).z - 6.1
    prof = [
        (-3.5, 5.0),
        (-3.4, 7.0),
        (-2.95, 8.2),
        (-2.1, 9.0),
        (-1.05, 9.4),
        (0, 9.5),
        (1.05, 9.4),
        (2.1, 9.0),
        (2.95, 8.2),
        (3.4, 7.0),
        (3.5, 5.0),
    ]
    bm = geo.bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    u0, v0, u1, v1 = arts["mwheel"][0]
    turn = [math.radians(-78 + 156 * k / 26) for k in range(27)]
    g = [[bm.verts.new((x, WELL_Y + r * math.sin(a), zc + r * math.cos(a))) for x, r in prof] for a in turn]
    for k in range(26):
        for i in range(len(prof) - 1):
            f = bm.faces.new((g[k][i], g[k][i + 1], g[k + 1][i + 1], g[k + 1][i]))
            for lp, (a, b) in zip(f.loops, ((k, i), (k, i + 1), (k + 1, i + 1), (k + 1, i)), strict=True):
                lp[lay].uv = (u0 + (u1 - u0) * (prof[b][0] / 7 + 0.5), v0 + (v1 - v0) * a / 26)
    wheel = geo._link("wheel", bm, m["print"])
    if sum(p.normal.z * p.area for p in wheel.data.polygons) < 0:
        wheel.data.flip_normals()
    geo.shade(wheel, math.radians(80))
    return [*out, wheel]


def mouse(m, arts):
    ts = [
        0.0,
        0.004,
        0.012,
        0.025,
        0.045,
        0.07,
        0.10,
        0.14,
        0.19,
        0.25,
        0.31,
        0.37,
        0.43,
        0.49,
        0.55,
        0.61,
        0.66,
        0.71,
        0.755,
        0.795,
        0.83,
        0.862,
        0.89,
        0.915,
        0.937,
        0.956,
        0.972,
        0.985,
        0.994,
        1.0,
    ]
    ss = [-1, -0.97, -0.9, -0.75, -0.5, -0.25, 0, 0.25, 0.5, 0.75, 0.9, 0.97, 1]
    top = mshell(m, ts, ss)
    rim = [mpoint(t, -1) for t in ts] + [mpoint(t, 1) for t in reversed(ts)]

    def low(k, z):
        return [geo.Vector((p.x * k, p.y * k, z(p.z) if callable(z) else z)) for p in rim]

    # a tall wall that draws in towards the base, and the black strip between it and the lid
    side = geo.loft(
        "mside",
        [
            low(0.86, 0.6),
            low(0.90, 1.2),
            low(0.945, 3.0),
            low(0.975, lambda z: 3.0 + (z - 5.4) * 0.45),
            low(0.995, lambda z: z - 2.4),
            low(0.985, lambda z: z - 2.0),
        ],
        m["mtop"],
        True,
        False,
    )
    strip = geo.loft(
        "mstrip",
        [low(0.985, lambda z: z - 2.1), low(0.975, lambda z: z - 0.6), low(0.998, lambda z: z + 0.05)],
        m["print"],
        False,
        False,
    )
    for ob in (side, strip):
        geo.shade(ob, math.radians(60))
    out = [top, side, tint(strip, m, arts, "black")]

    # the wheel in its well, the seam before and behind it
    out += mwheel(m, arts)
    yw, on = WELL_Y, on_shell
    for a, b in ((yw + WELL_L / 2 - 0.2, ML / 2 - 1.0), (yw - 38, yw - WELL_L / 2 + 0.2)):
        n = 8
        bm = geo.bmesh.new()
        v = [[bm.verts.new(on(x, a + (b - a) * i / n, 0.1)) for x in (-0.28, 0.28)] for i in range(n + 1)]
        for p, q in zip(v, v[1:], strict=False):
            bm.faces.new((p[0], p[1], q[1], q[0]))
        s = geo._link("mseam", bm, m["print"])
        if s.data.polygons[0].normal.z < 0:
            s.data.flip_normals()
        out.append(tint(s, m, arts, "void"))
    # the maker's mark towards the palm
    yl = ML / 2 - 0.757 * ML
    out.append(geo.wrap_decal("logi", lambda u, v: on(14 * u, yl + 11 * v, 0.14), m["decal"], arts["logi"][0], 4, 4))
    out.append(
        tint(
            lathe("mrelief", [(2.6, ML / 2 - 2), (2.4, ML / 2 + 5), (1.8, ML / 2 + 9)], "y", m["print"], (0, 12), 10),
            m,
            arts,
            "black",
        )
    )
    return out


def far_mouse(m):
    def lp(k, z):
        return [
            geo.Vector((x * w * MWD * k, ML / 2 - t * ML * k - (1 - k) * ML / 2, z))
            for x, t, w in (
                (-1, 0.03, 0.33),
                (-1, 0.3, 0.45),
                (-1, 0.62, 0.49),
                (-1, 0.86, 0.4),
                (-1, 0.99, 0.12),
                (1, 0.99, 0.12),
                (1, 0.86, 0.4),
                (1, 0.62, 0.49),
                (1, 0.3, 0.45),
                (1, 0.03, 0.33),
            )
        ]

    return [geo.loft("f", [lp(0.95, 0), lp(1.0, 10), lp(0.82, 27), lp(0.45, 36.5)], m["mshell"], False, True)]


# --- plugs ------------------------------------------------------------------


def dp_plug(m, cord=3.1):
    """DisplayPort cable plug: the connector standard's mating size, the grip's shape ESTIMATED."""
    prof = [
        (18.6, 8.6, 1.6, 6.5),
        (20.4, 10.4, 2.0, 7.4),
        (20.4, 10.4, 2.0, 30),
        (18.4, 9.6, 2.6, 35),
        (10, 7.8, 3.4, 39),
        (cord * 2.5, cord * 2.5, 3, 42),
        (cord * 2.1, cord * 2.1, 3, 54),
    ]
    face = up.chamfer(0, 0, 15.6, 4.3, 0.3, 1.5)
    return [geo.loft("dpp", [up._oval(*p) for p in prof], m["cable"]), geo.prism("dps", face, "y", -2.4, 7, m["steel"])]
