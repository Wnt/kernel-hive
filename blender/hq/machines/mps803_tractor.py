"""Pin feed tractor unit TU-803, fitted to the printer: beige frame with its ribbed paper guide and two cheeks, square drive shaft,
two sliding pin wheels under black paper holders, paper wheel in the middle. Service manual pages 2-10, 2-11 and 6-12 and photographs.
All in the body frame of mps803_layout.py."""

import math

import bits
import geo
from machines import mps803_layout as lay
from machines.mps803_case import slab
from machines.mps803_mech import star


def ribbon_of(path, d):
    """Closed outline of a sheet of thickness `d` under a path of (s, t)."""
    low = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        n = math.dist(a, b)
        low.append((p[0] + (b[1] - a[1]) / n * d, p[1] - (b[0] - a[0]) / n * d))
    return [*path, *reversed(low)]


def frame(m):
    c = m["case"]
    w = 126.4
    out = [geo.prism("tu_frame", ribbon_of(lay.TROUGH, 1.8), "x", -w, w, c)]
    crest = lay.TROUGH[6:]
    for x in lay.GUIDES:  # ribs on the slope behind, on which the paper slides
        rib = [(s, t + 1.4) for s, t in crest]
        out.append(geo.prism("tu_rib", [*rib, (crest[-1][0] - 1, crest[-1][1]), *[(s, t - 0.5) for s, t in reversed(crest)]], "x", x - 0.7, x + 0.7, c))
    cs, ct = lay.SHAFT
    for sx in (-1, 1):
        a, b = sorted((sx * 126.2, sx * 128.4))
        arc = [(cs + 11 * math.cos(math.radians(d)), ct + 11 * math.sin(math.radians(d))) for d in range(-20, 201, 20)]
        side = [(37.5, 6.0), (42.0, 4.2), (76.0, 4.4), (92.0, 4.4), (91.6, 11.5), (79.5, 16.4), (76, 20), *arc, (47, 15), (38.5, 14.0)]
        out.append(geo.prism("tu_end", side, "x", a, b, c, 0.4, 1))
        hx, hw, ht = lay.HOOKS
        out.append(geo.prism("tu_hook", [(97.4, 6.2), (99.6, 6.6), (98.8, 0), (96.9, ht - 1.4), (92.4, ht - 1.6), (92.4, ht + 0.4), (95.4, ht + 0.8), (96.8, 0)], "x", sx * hx - hw / 2, sx * hx + hw / 2, c))
        out.append(geo.box("tu_link", (4, 12, 2.2), (sx * 126.6, 93.5, 5.0), c, 0.4, 1))
        # front hook, down through the hole in the body cover onto the platen shaft
        ps, pt, _ = lay.PLATEN
        hook = [(50, 7.5), (44, 7.5), (43.0, -4), (ps + 6.4, pt + 8), (ps + 6.6, pt), (ps + 4.4, pt - 5.6), (ps, pt - 7.2), (ps - 3.4, pt - 6.4), (ps - 1.6, pt - 4.5),
                (ps + 2.8, pt - 3.6), (ps + 4.3, pt), (ps + 2.6, pt + 3.8), (ps - 1.2, pt + 4.4), (ps + 1.8, pt + 9), (47.4, -3)]  # fmt: skip
        out.append(geo.prism("tu_front", hook, "x", sx * 125.6 - 2.2, sx * 125.6 + 2.2, c))
    return out


def cheek(m, sx):
    """End cover: its outside tapers towards the nose, so that the platen knob stays free. Hollow on the inner side."""
    x0, x1, nose = lay.CHEEK_X
    pts = lay.CHEEK

    def out_x(s):
        return nose + (x1 - nose) * min(max((s - 55.0) / 6.0, 0), 1)

    fine = []  # more points along the slope, for the taper
    for p, q in zip(pts, [*pts[1:], pts[0]], strict=True):
        n = 4 if math.dist(p, q) > 30 else 1
        fine += [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n) for i in range(n)]
    cs, ct = sum(p[0] for p in fine) / len(fine), sum(p[1] for p in fine) / len(fine)

    def ring(d, x):
        r = []
        for s, t in fine:
            q = math.dist((s, t), (cs, ct))
            f = (q - d) / q
            y, z = cs + (s - cs) * f, ct + (t - ct) * f
            r.append((sx * (x if x else out_x(s) - (0 if d > 1.4 else 0.9)), y, z))
        return r

    return geo.loft("tu_cheek", [ring(1.7, 139.5), ring(1.7, x0), ring(0.2, x0), ring(0, x0 + 0.3), ring(0, None), ring(1.5, None)], m["case"])


def drive(m, arts):
    """Shafts, gears, bearings and the paper wheel."""
    cs, ct = lay.SHAFT
    a = 3.1
    out = [geo.prism("tu_shaft", [(cs + p * a, ct + q * a) for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))], "x", -137, 137, m["steel"], 0.4, 1),
           geo.cylinder("tu_shaft", 1.6, -127, 127, "x", m["steel"], lay.ROD, 10)]  # fmt: skip
    k = bits.Kit(arts["flat"])
    k.at(0, cs, ct)
    for q in (-1, 1):
        k.tube([(10, q * 127.3 - 1.8), (10, q * 127.3 + 1.8)], "ivory", "x", 24)
    k.tube([(5, -17), (lay.WHEEL - 1, -17), (lay.WHEEL, -16.4), (lay.WHEEL, -6.6), (lay.WHEEL - 1, -6), (5, -6)], "hood", "x", 40)
    for s, t in ((-5.6, 6), (5.6, -6)):
        k.box(9, 2, 2.4, "hood", x=-21, y=s, z=t)
    out.append(k.make("bits_wheel", m["print"], 30))
    out.append(geo.prism("tu_gear", star(10.6, 1.4, 26, cs, ct), "x", -138, -131, m["knob"]))
    ps, pt = lay.PLATEN[:2]
    out.append(geo.prism("tu_gear", star(9.6, 1.4, 22, ps + 11.6, pt + 26.2), "x", -138, -131, m["knob"]))
    return out


def arc(r, a0, a1, n):
    cs, ct = lay.SHAFT
    return [(cs + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), ct + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def feeder(m, arts, sx):
    """Pin wheel and its frame, without the paper holder."""
    cs, ct = lay.SHAFT
    x0, x1 = lay.HOLDER
    k = bits.Kit(arts["flat"])
    k.at(0, cs, ct)
    lo, hi = sorted((sx * (x0 + 1.5), sx * (x1 - 3)))
    k.tube([(lay.WHEEL - 0.6, lo), (lay.WHEEL, lo + 0.6), (lay.WHEEL, hi - 0.6), (lay.WHEEL - 0.6, hi)], "hood", "x", 36)
    for i in range(8):
        k.at(sx * lay.PIN, cs, ct, 0, 0, 45 * i + 8)
        k.tube([(1.9, lay.WHEEL - 1), (1.9, lay.WHEEL + 1.4), (0.9, lay.WHEEL + 3.2)], "tooth", "z", 10)
    k.at()
    xm = sx * (x0 + x1 - 3) / 2
    k.box(x1 - x0 - 5, 20, 5.4, "hood", x=xm, y=cs + 1, z=5.6)  # foot of the frame, on the trough
    k.box(x1 - x0 - 5, 6, 16, "hood", x=xm, y=cs + 16.6, z=6.4)
    k.at(sx * (x1 - 1.4), cs - 8, 31, 0, 0, 40).tube([(1.5, 0), (1.5, 9)], "zinc", "z", 8)  # spring of the holder
    return [k.make("bits_feeder", m["print"], 30)]


def holder(m, sx):
    """Paper holder: a black shell over the edge of the paper, with the slot for the pins. Hinged behind."""
    x0, x1 = lay.HOLDER
    r0, r1 = lay.WHEEL + 1.9, lay.WHEEL + 5.2
    a0, a1 = 168, 58
    out = []

    def bow(xa, xb, ri, ro, b0, b1, n=14):
        pts = arc(ro, b0, b1, n) + arc(ri, b1, b0, n)
        return geo.prism("holder", pts, "x", *sorted((sx * xa, sx * xb)), m["knob"], 0.4, 1)

    gap = (lay.PIN - 2.6, lay.PIN + 2.6)
    out.append(bow(x0, gap[0], r0, r1, a0, a1))
    out.append(bow(gap[1], x1, r0, r1, a0, a1))
    out.append(bow(gap[0] - 0.4, gap[1] + 0.4, r0, r1, 96, a1, 5))
    out.append(bow(gap[0] - 0.4, gap[1] + 0.4, r0, r1, a0, a0 - 14, 2))
    out.append(bow(x0 + 2.4, gap[0] - 1.4, r1 - 0.3, r1 + 1.1, a0 - 12, a1 + 10))
    out.append(bow(gap[1] + 1.4, x1 - 2.2, r1 - 0.3, r1 + 1.1, a0 - 12, a1 + 10))
    out.append(bow(lay.PAPER / 2 + 1.0, x1, r0, r1, a0 + 30, a0 - 3, 4))  # beside the paper it reaches further down
    return out


def pivot():
    """Hinge line of the paper holders (s, t)."""
    return arc(lay.WHEEL + 3.5, 58, 58, 1)[0]


__all__ = ["cheek", "drive", "feeder", "frame", "holder", "pivot", "slab"]
