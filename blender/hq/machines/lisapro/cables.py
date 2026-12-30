"""The ProFile's two leads: the flat data cable to the Lisa's Parallel port and the mains cord.

Run after figure 2 of the Lisa 2 Owner's Guide: the flat cable hangs down beside the rear panel, lies in
a wide bend on the desk and comes back up into the port; the mains cord leaves to the same side.
Points are on the desk.
"""

import math

import geo
from machines.lisa import rear as lisa_rear

WIDE, THICK = 31.8, 1.1
MADE = 25  # conductors


def spline(pts, per):
    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    out = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return [*out, p[-2]]


def flat(m, rect, pts, way, per=5):
    """Flat cable through `pts`; `way` is the direction (degrees in plan) across it at each point."""
    path = spline(pts, per)
    n = len(path)
    ang = [w[0] for w in spline([(w, 0, 0) for w in way], per)]
    loops = []
    for i, q in enumerate(path):
        d = (path[min(i + 1, n - 1)] - path[max(i - 1, 0)]).normalized()
        a = math.radians(ang[i])
        side = geo.Vector((math.cos(a), math.sin(a), 0))
        side = (side - d * side.dot(d)).normalized()
        up = side.cross(d)
        w, t = side * WIDE / 2, up * THICK / 2
        loops.append([q - w - t, q + w - t, q + w + t, q - w + t])
    ob = geo.loft("ribbon", loops, m["pf"])
    lay = ob.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = rect
    v = (v0 + v1) / 2
    for f in ob.data.polygons:
        for li in f.loop_indices:
            k = ob.data.loops[li].vertex_index % 4
            lay[li].uv = (u0 + 0.0005 if k in (0, 3) else u1 - 0.0005, v)
    geo.shade(ob, math.radians(50))
    ob.vertex_groups.new(name=geo.ROUND).add(range(len(ob.data.vertices)), 1.0, "REPLACE")
    return ob


def hood(m, tall=24.0, deep=15.0, aside=0.0):
    """25-way plug whose cable leaves at the bottom. Mating face at y = 0, seen from the rear; the cable
    leaves below, `aside` of the middle."""
    out = [geo.prism("nose", lisa_rear.dee(38.6, 7.6, 2.0), "y", 0.3, 7.0, m["steel"])]
    pts = [
        (-27.4, 7.6),
        (-27.4, -7.6),
        (-20 + aside / 2, -9.4),
        (-17.2 + aside, -tall),
        (17.2 + aside, -tall),
        (20 + aside / 2, -9.4),
        (27.4, -7.6),
        (27.4, 7.6),
    ]
    b = geo.prism("hood", pts, "y", 6.6, 6.6 + deep, m["ivory"])
    geo.bevel(b, 1.4, 2)
    out.append(b)
    for s in (-1, 1):
        out.append(geo.cylinder("thumb", 2.6, 6.6 + deep - 1, 6.6 + deep + 1.6, "y", m["steel"], (s * 23.5, 0), 10))
        out.append(geo.box("cross", (4.0, 0.1, 0.7), (s * 23.5, 6.6 + deep + 1.6, -0.35), m["void"], 0))
    return out


def nema(m, end, rz):
    """Grounded wall plug lying on the desk, its cord at `end`."""
    body = geo.loft("plug", [geo.xz(geo.rrect(w, h, r, 3), y) for w, h, r, y in ((9, 9, 4, 0), (12, 12, 4, 6), (24, 22, 6, 14), (26, 24, 6, 20), (26, 24, 6, 32), (25, 23, 6, 33))],
                    m["cord"])  # fmt: skip
    out = [body]
    for s in (-1, 1):
        out.append(geo.box("prong", (1.5, 17, 6.4), (s * 6.35, 41, -1), m["brass"], 0))
    out.append(geo.cylinder("prong", 2.4, 32, 53, "y", m["brass"], (0, -8.6), 8))
    for p in out:
        geo.move(p, end, (0, 0, rz))
    return out


def leads(m, arts, seat):
    """`seat(x, y, z)` turns a place on the ProFile into one on the desk. Returns (data cable, mains cord)."""
    import ports
    from machines.lisapro import case

    tilt = seat.tilt
    fy = case.FACE_Y
    # data cable
    top = hood(m, 17.0, 15.0, -3.0)
    at = seat(case.DB25[0], fy + 4.6, case.DB25[1] + 0.6)
    for p in top:
        geo.move(p, at, (tilt, 0, 0))
    u, v = 180.3, 255.0
    low = hood(m, 17.0, 13.0)
    port = (lisa_rear.U(u), -105 + lisa_rear.PLATE + 6.2, lisa_rear.V(v))
    for p in low:
        geo.move(p, port)
    a = seat(case.DB25[0] - 3, fy + 4.6 + 14.0, case.DB25[1] - 14)
    x, y, z = a
    px, py, _ = port
    path = [a, (x - 1, y + 0.5, z - 4), (x - 11.5, y + 3, z - 18), (x - 12, y + 9, z - 50), (x - 12, 281, 312), (x - 12, 294, 272), (x - 10, 297, 170), (x - 6, 298, 70), (x, 304, 18), (x + 17, 322, 2.4),
            (x + 61, 343, 1.0), (x + 115, 344, 1.0), (px - 26, 338, 1.0), (px - 4, 320, 1.6), (px, py + 18, 5.0), (px, py + 13, 13.5)]  # fmt: skip
    way = [0, 0, 0, 0, 0, 0, 0, 0, -8, -38, -78, -96, -124, -158, -180, -180]
    data = [*top, *low, flat(m, arts["ribbon"][0], path, way)]
    # mains cord: straight moulded connector, then down behind the Lisa
    plug = ports.iec_plug({**m, "black": m["cord"]}, 0, 0, 0)
    q = seat(case.INLET[0], fy, case.INLET[1])
    geo.move(plug, q, (tilt, 0, 0))
    e, f = seat(case.INLET[0], fy + 57, case.INLET[1]), seat(case.INLET[0], fy + 72, case.INLET[1] - 3)
    end = (-268.0, 392.0, 12.2)
    cord = geo.tube("mains", [e, f, (f[0] + 3, f[1] + 14, f[2] - 34), (f[0] + 5, f[1] + 12, f[2] - 120), (f[0] + 2, f[1] + 12, 160), (f[0] - 4, f[1] + 20, 50), (f[0] - 22, f[1] + 40, 6),
                              (f[0] - 60, f[1] + 58, 3.4), (end[0] + 34, end[1] + 6, 6), (end[0] + 8, end[1] + 1, 11.4), end], 3.4, m["cord"], 7, 4)  # fmt: skip
    return data, [plug, cord, *nema(m, end, 82)]
