"""HP EliteDisplay E232: 23-inch 16:9 panel on its height-adjusting stand. Head 549.3 x 336.9 x 49.6 mm (reseller
sheet, see sources); details scaled from video frames of a real E232 (e232-*). Own frame: x = 0 middle, y = 0 the
bezel's face, z = 0 the desk; the head hangs 110 mm above it and leans back 3 degrees."""

import math

import geo
from machines import dl380g9_live as live
from machines.dl380g9_kit import BACK, X, block, ink, paint, rect

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, PIC, PICZ = 549.3, 336.9, (509.2, 286.4), 4.85
PZ, LEAN = 110 + H / 2, -3.0
FOOT = (213, 189, 41)  # width, depth, middle in y
Q = H / 2


def bow(z):
    return max(0.0, 1 - (z / Q) ** 2)


def rear_y(z):
    return 15 + 28.5 * bow(z)


def band_y(z):
    return 13.5 + 6.5 * bow(z)


def head(m):
    n = 7

    def lp(i, y, r):
        return geo.xz(geo.rrect_n(W - 2 * i, H - 2 * i, r, 4, n), 0) if y is None else [
            Vector((v.x, y(v.z) if callable(y) else y, v.z)) for v in geo.xz(geo.rrect_n(W - 2 * i, H - 2 * i, r, 4, n), 0)]  # fmt: skip

    ow, oh = PIC[0] + 1.0, PIC[1] + 1.0

    def op(g, y):
        return [Vector((v.x, y, v.z)) for v in geo.xz(geo.rrect_n(ow + 2 * g, oh + 2 * g, 0.4 + g, 4, n, 0, PICZ), 0)]

    front = geo.loft("bezel", [op(0, 3.2), op(0.2, 0.8), op(1.0, 0), lp(1.2, 0.0, 6), lp(0.3, 0.4, 7), lp(0, 1.4, 7), lp(0, 5.2, 7),
                               lp(0.7, 5.5, 6.5), lp(0.7, 6.1, 6.5)], m["shell"], False, False)  # fmt: skip
    side = geo.loft("mband", [lp(0.5, 5.9, 6.6), lp(0.1, 6.2, 7), lp(0.1, lambda z: band_y(z), 7), lp(0.8, lambda z: band_y(z) + 0.5, 6.5)],
                    m["silver"], False, False)  # fmt: skip
    rows = [lp(0.8, lambda z: band_y(z) + 0.3, 6.5), lp(1.6, lambda z: band_y(z) + 1.4, 6)]
    for i, k in ((4, 0.32), (9, 0.62), (15, 0.84), (23, 0.96), (32, 1.0)):
        rows.append(lp(i, lambda z, k=k: band_y(z) + 1.4 + (rear_y(z) - band_y(z) - 1.4) * k, 6 + 0.45 * i))
    back = geo.loft("mback", rows, m["shell"], False, False)
    straps(back, "z", len(rows[-1]))
    return front, side, back


def straps(ob, axis, n):
    """Closes the last loop (n points) with level strips, for a face whose bow depends on x or z alone: no kinks run
    towards the corners."""
    import bmesh

    k, across, out = (0, 1, 2) if axis == "x" else (2, 0, 1)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.verts.ensure_lookup_table()
    vs = [bm.verts[len(bm.verts) - n + i] for i in range(n)]
    rows = []
    for v in sorted(vs, key=lambda v: v.co[k]):
        if rows and abs(rows[-1][0].co[k] - v.co[k]) < 2e-3:
            rows[-1].append(v)
        else:
            rows.append([v])
    for r in rows:
        r.sort(key=lambda v: v.co[across])
    for lo, hi in zip(rows, rows[1:], strict=False):
        f = bm.faces.new([*lo, *hi[::-1]])
        f.normal_update()
        if f.normal[out] < 0:
            f.normal_flip()
    bm.to_mesh(ob.data)
    bm.free()


def monitor(m, arts):
    sh, p = m["shell"], []
    front, side, back = head(m)
    # room for the connectors along the lower edge, and the USB pocket in the side
    geo.cut(back, [block("c", -126, 126, 16, 70, -Q - 6, -93, None), block("c", -250, -204, 24, 60, -30, 26, None, 3, 2),
                   block("c", -222, 222, rear_y(123) - 3.5, 60, 121, 125.4, None)], m["shell"])  # fmt: skip
    geo.shade(back, math.radians(24))
    p += [front, side, back]
    yv = rear_y(123)
    p.append(block("ventb", -222, 222, yv - 3.4, yv - 3.0, 121, 125.4, m["dark"]))
    for i in range(56):
        x = -220 + 8 * i
        u = [(x - 0.8, yv - 3.2), (x - 0.8, yv - 0.6), (x + 0.8, yv - 0.6), (x + 0.8, yv - 3.2)]
        p.append(geo.loft("rib", [geo.xy(u, z) for z in (121.2, 125.2)], sh, False, False))
    glass, edge = geo.crt_glass(PIC[0] + 1, PIC[1] + 1, 0.0, 2.6, PICZ, (381.87, 286.4), m["screen"], m["tube"], 1)
    p.append(edge)
    p.append(ink(m, arts, "elite", 4, (-W / 2 + 27, -0.1, -Q + 21), X))
    p.append(ink(m, arts, "hpsilver", 15.5, (0, -0.1, -Q + 14.6), X))
    for i in range(5):
        p.append(ink(m, arts, "key", 6, (152 + 16.5 * i, -0.1, -Q + 13), X))
    p.append(ink(m, arts, "pwr", 5, (240, -0.1, -Q + 13), X))
    lens = geo.cylinder("mled", 0.95, -0.16, 0.1, "y", None, (246, -Q + 13), 12)
    p += live.tag("lamp_monitor", paint(lens, m, arts, "ink"))
    recess(m, arts, p)
    # mount: raised square, swivel block
    y = rear_y(0)
    plate = geo.loft(
        "plate",
        [
            geo.xz(geo.rrect(w, w, r, 3, 0, -6), d)
            for w, r, d in ((125, 4, y - 5), (125, 4, y + 1.0), (123.6, 3.4, y + 1.6))
        ],
        sh,
        False,
        True,
    )
    p.append(plate)
    p.append(block("neck", -31, 31, y, y + 17, -38, 24, sh, 3, 2))
    out = [geo.move(o, (0, 0, PZ), (LEAN, 0, 0)) for o in [*p, glass]]
    glass = out.pop()
    out += stand(m, arts)
    return out, glass


def recess(m, arts, p):
    """Ceiling with the downward sockets, rating strip, lock slot, clips. The order of the sockets is an ESTIMATE."""
    c, y = -93, 26.0
    st, k = m["silver"], m["dark"]
    for x, w, d in ((84, 28, 14), (30, 17.5, 6), (3, 16.5, 5.4), (-34, 31, 11), (-72, 12, 10.6)):
        p.append(
            block(
                "msock",
                x - w / 2,
                x + w / 2,
                y - d / 2,
                y + d / 2,
                c - (4.2 if w == 31 else 0.7),
                c + 1,
                sh_or(m, w),
                1.0,
                1,
            )
        )
        if w == 31:
            p.append(paint(block("mvga", x - 8, x + 8, y - 3.8, y + 3.8, c - 5.4, c, None, 1.5), m, arts, "blue"))
        else:
            p.append(block("mhole", x - w / 2 + 1.4, x + w / 2 - 1.4, y - d / 2 + 1.2, y + d / 2 - 1.2, c - 0.8, c, k))
    for s in (-1, 1):
        p.append(geo.cylinder("post", 2.6, c - 5, c, "z", st, (-34 + s * 12.4, y), 6))
    p.append(geo.decal("mrating", 132, 19, (6, 16.1, -116), BACK, (0, 0, 1), m["print"], arts["mrating"][0]))
    p.append(geo.cylinder("lock", 5.6, 15, 18.5, "y", m["shell"], (75, -147), 16, 0.8))
    p.append(block("lockh", 71.6, 78.4, 18, 18.6, -148.4, -145.6, k))
    for x in (51, -38):
        p.append(block("mclip", x - 5.2, x + 5.2, 15, 25, -159, -150, m["shell"], 1.0, 1))
    p.append(block("mslot", -65, -61, 16, 16.2, -159, -152, k))
    # two USB sockets on the inner wall of the side pocket, towards the edge
    for z in (-14, 10):
        p.append(block("usbs", -204.9, -200, 30.4, 37.4, z - 7.2, z + 7.2, m["silver"], 0.4))
        p.append(block("usbh", -205.0, -204.4, 31.2, 36.6, z - 6.2, z + 6.2, k))
        p.append(paint(block("usbt", -205.1, -204.4, 32.2, 33.8, z - 5.4, z + 5.4, None), m, arts, "white"))


def sh_or(m, w):
    return m["dark"] if w == 28 else m["silver"]


def stand(m, arts):
    s = m["silver"]
    fw, fd, fy = FOOT

    def arch(x):  # the plate is bowed: it stands on its short sides
        return 4.0 * (1 - (2 * x / fw) ** 2)

    def rim(i, r, h):
        return geo.xy(geo.rrect_n(fw - 2 * i, fd - 2 * i, r, 4, 8, 0, fy), lambda x, y: arch(x) + h)

    f = geo.loft(
        "foot", [rim(1.0, 4, 0.9), rim(0, 5, 1.6), rim(0, 5, 3.4), rim(0.3, 5, 4.0), rim(1.0, 4, 4.3)], s, False, False
    )
    straps(f, "x", len(geo.rrect_n(10, 10, 1, 4, 8)))
    geo.shade(f, math.radians(30))
    pad = [geo.xy(geo.rrect_n(fw - 7, fd - 7, 3, 4, 8, 0, fy), z) for z in (0.0, lambda x, y: arch(x) + 1.0)]
    p = [f, geo.loft("footpad", pad, m["dark"], True, False)]
    # the swivel's joint shows as a circle
    ring = [[Vector((r * math.cos(a), 47 + r * math.sin(a), 4.3 + arch(r * math.cos(a)) + 0.12)) for a in (math.pi * i / 24 for i in range(48))]
            for r in (62.6, 62.0)]  # fmt: skip
    o = geo.loft("swivel", ring, m["dark"], False, False)
    if o.data.polygons[0].normal.z < 0:
        o.data.flip_normals()
    p.append(o)
    # column: flat back, bowed front, leaning backwards
    rows = []
    for i in range(9):
        t = i / 8
        z, yb = 5 + 305 * t, 64 + 33 * t + 5 * math.sin(math.pi * t)
        w, d = 58 - 2.5 * t, 29 - 3 * t
        sec = [(-w, yb - 0.8), (-w + 0.8, yb), (w - 0.8, yb), (w, yb - 0.8), (w, yb - 7)]
        sec += [(w * q, yb - 7 - (d - 7) * (1 - q * q) ** 0.8) for q in (0.86, 0.6, 0.25, -0.25, -0.6, -0.86)] + [
            (-w, yb - 7)
        ]
        rows.append(geo.xy(sec, z))
    col = geo.loft("column", rows, s, True, True)
    geo.cut(col, [block("w", -18.5, 18.5, 0, 160, 36, 98, None, 1.5, 1)])
    geo.bevel(col, 0.7, 1, 50)
    p.append(col)
    p.append(block("rail", -13, 13, 60, 74, 118, 296, m["dark"]))

    def at(u, v):
        z = 244 + 44 * v
        t = (z - 5) / 305
        return -44 * u, 64 + 33 * t + 5 * math.sin(math.pi * t) + 0.3, z

    p.append(geo.wrap_decal("mark", at, m["decal"], arts["hpblack"][0], 1, 8))
    return p


def vga_at():
    """Where the VGA socket looks out, in the monitor's own frame (y, z before the lean is applied)."""
    a = math.radians(LEAN)
    y, z = 26.0, -98.0
    return -34.0, y * math.cos(a) - z * math.sin(a), PZ + y * math.sin(a) + z * math.cos(a)


def far_monitor(m):
    fw, fd, fy = FOOT
    p = [
        geo.loft(
            "f",
            [
                geo.xz(rect(-W / 2, W / 2, -Q, Q), 3.2),  # just behind the picture, which would not show else
                geo.xz(rect(-W / 2, W / 2, -Q, Q), 14),
                geo.xz(rect(-W / 2 + 14, W / 2 - 14, -Q + 14, Q - 14), 38),
            ],
            m["shell"],
        )
    ]
    p = [geo.move(o, (0, 0, PZ), (LEAN, 0, 0)) for o in p]
    col = geo.loft("f", [geo.xy(rect(-58, 58, a, b), z) for a, b, z in ((36, 64, 4), (71, 97, 310))], m["silver"])
    geo.cut(col, [block("w", -18.5, 18.5, 0, 160, 36, 98, None)])
    p.append(col)
    p.append(block("f", -fw / 2, fw / 2, fy - fd / 2, fy + fd / 2, 0, 7, m["silver"]))
    return p


__all__ = ["far_monitor", "monitor", "vga_at"]
