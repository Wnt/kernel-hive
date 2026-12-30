"""Rear of the Lisa 2: louvred back panel with card slot covers and mains bay, and the port plate
that belongs to the card cage behind it. Places are millimetres on the rectified square-on photo of
840155874994/04: u from the panel's left edge as seen from behind, v down from its top edge.
"""

import math

import geo
from machines.lisa.case import D, funnel
from parts import mark

LF = (-1, 0, 0)  # "right" for anyone reading the rear
PW, PH = 458.0, 280.5
TOP = 283.3
PLATE = 379.0  # face of the port plate


def U(u):
    return PW / 2 - u


def V(v):
    return TOP - v


def rect(u0, v0, u1, v1, r, y, seg=4):
    return geo.xz(geo.rrect(u1 - u0, v1 - v0, r, seg, U((u0 + u1) / 2), V((v0 + v1) / 2)), y)


def panel(m, arts):
    """The back panel: a tray 2.5 mm thick, 13 mm deep, open at the bottom for the port plate."""
    c, d = m["case"], m["dark"]

    def ring(y, e=0.0):
        t = 2.4 - math.sqrt(max(0, 2.4**2 - max(0, 2.4 - (D - y)) ** 2)) + e
        return geo.xz(geo.rrect(PW - 2 * t, PH - 2 * t, (3, 7.5, 7.5, 3), 4, 0, TOP - PH / 2), y)

    ob = geo.loft("back", [ring(y) for y in (D, D - 0.25, D - 0.9, D - 2.4, D - 13)], c)
    geo.cut(ob, [geo.loft("s", [ring(y, 2.5) for y in (D - 2.5, D - 3.4, D - 5, D - 20)], None)], c)
    # notch round the ports, down through the lower rim
    geo.cut(ob, [geo.prism("s", geo.rrect(284, 60, (0, 2.5, 2.5, 0), 4, U(228.7), V(239.6) - 30), "y", D - 30, D + 5, None)], c)
    y = D - 7
    tall = {i: 8.0 for i in range(70)} | {i: 19.0 for i in (*range(13, 18), *range(54, 59))}
    bars = [(16.0 + 6.02 * i, t, 45.7) for i, t in tall.items()]
    bars += [(16.0 + 6.02 * i, 50.0, 88.2) for i in (*range(11), *range(62, 69))]
    bars += [(16.0 + 6.02 * i, 91.0, 129.0) for i in range(62, 70)]
    bars += [(87.8 + 6.06 * i, 196.4, 234.0) for i in range(47)]
    geo.cut(ob, [geo.box("s", (3.0, 20, b - a), (U(u + 1.5), y, V(b)), None, 0) for u, a, b in bars], c)
    parts = [ob]
    # slot covers for the three expansion cards in their recess, a plain field and a sloped sill below
    u0, v0, u1, v1 = 5.2, 113.6, 81.2, 257.0
    geo.cut(ob, [geo.loft("s", [rect(u0, v0, u1, v1, 2.6, q) for q in (D + 5, D - 20)], None)], c)
    parts.append(funnel("cardbay", [rect(u0, v0, u1, v1, 2.6, D), rect(u0 + 0.5, v0 + 0.5, u1 - 0.5, v1 - 0.5, 2.3, D - 0.6),
                                    rect(u0 + 3.6, v0 + 2.2, u1 - 1.6, v1 - 4.0, 2.0, D - 9), rect(10.2, 117.0, 79.4, 231.0, 0.8, D - 9.02),
                                    rect(10.4, 117.2, 79.2, 230.8, 0.8, D - 12)], c, 1.4, -0.9))  # fmt: skip
    for i in range(3):
        a = 10.6 + i * 22.9
        parts.append(geo.box("slotcover", (22.4, 1.8, 113.4), (U(a + 11.4), D - 11.6, V(230.8)), m["cover"], 0.5, 2))
    # mains bay: sloped to the right and below, window for the inlet
    q0, q1 = (1148 - 18) / 3, (1376 - 18) / 3
    geo.cut(ob, [geo.loft("s", [rect(q0, 196.3, q1, 257.0, 2.6, y_) for y_ in (D + 5, D - 20)], None)], c)
    parts.append(funnel("mainsbay", [rect(q0, 196.3, q1, 257.0, 2.6, D), rect(q0 + 0.5, 196.8, q1 - 0.5, 256.5, 2.3, D - 0.6),
                                     rect(387.0, 199.6, 433.4, 240.2, 2.2, D - 14), rect(391.2, 208.2, 431.6, 235.4, 0.8, D - 14.02),
                                     rect(391.4, 208.4, 431.4, 235.2, 0.8, D - 16.5)], c, 1.4, -0.9))  # fmt: skip
    # tray for the brightness and focus knobs
    geo.cut(ob, [geo.box("s", (9.4, 12, 37.6), (U(436.6), D, V(87.2)), None, 0.8, 1)], c)
    parts.append(geo.box("knobtray", (11, 1.4, 39.4), (U(436.6), D - 6.0, V(88.1)), c, 0.2, 1))
    geo.cut(parts[-1], [geo.cylinder("s", 3.4, D - 12, D, "y", None, (U(435.7), V(v)), 14) for v in (58.0, 78.4)], c)
    parts.append(mark(m, arts, "i_sun", 9.0, (U(447.6), D + 0.08, V(58.6)), LF))
    parts.append(mark(m, arts, "i_focus", 9.0, (U(447.6), D + 0.08, V(78.8)), LF))
    # badge at the bottom of a shallow recess
    bx, bz = U(229.2), V(69.0)
    geo.cut(ob, [geo.prism("s", geo.rrect(18.2, 17.2, 1.4, 4, bx, bz), "y", D - 1.0, D + 3, None)], c)
    parts.append(mark(m, arts, "rear", 17.2, (bx, D - 0.94, bz), LF))
    # captive thumbscrews: collar, knurled barrel, turned end
    for u in (105.0, 353.6):
        x, z = U(u), V(10.4)
        geo.cut(ob, [geo.cylinder("s", 6.4, D - 9, D + 3, "y", None, (x, z), 24)], c)
        parts.append(geo.cylinder("washer", 5.9, D - 3.2, D - 0.8, "y", m["steel"], (x, z), 24, 0.4))
        n = 36
        pts = [(x + (3.9 if i % 2 else 3.55) * math.cos(2 * math.pi * i / n), z + (3.9 if i % 2 else 3.55) * math.sin(2 * math.pi * i / n))
               for i in range(n)]  # fmt: skip
        parts.append(geo.prism("knurl", pts, "y", D - 1, D + 11, m["steel"]))
        parts.append(geo.cylinder("tip", 3.5, D + 10, D + 13, "y", m["steel"], (x, z), 18, 0.9))
        parts.append(geo.box("fill_thumb", (13, 1, 13), (x, D - 4.5, z - 6.5), d, 0))
    return parts


# --- connectors: each built round its own origin, mating face towards +Y -------------------------


def dee(w, h, r, slant=1.35, seg=3):
    """D-shaped outline, wide side up."""
    out = []
    for (px, pz), (qx, qz), (nx, nz) in (
        ((w / 2, h / 2), (w / 2 - slant, -h / 2), (-w / 2 + slant, -h / 2)),
        ((w / 2 - slant, -h / 2), (-w / 2 + slant, -h / 2), (-w / 2, h / 2)),
        ((-w / 2 + slant, -h / 2), (-w / 2, h / 2), (w / 2, h / 2)),
        ((-w / 2, h / 2), (w / 2, h / 2), (w / 2 - slant, -h / 2)),
    ):
        a, p, b = geo.Vector((px, pz)), geo.Vector((qx, qz)), geo.Vector((nx, nz))
        u, v = (a - p).normalized() * r, (b - p).normalized() * r
        for j in range(seg + 1):
            t = j / seg
            q = p + u * (1 - t) ** 2 + v * t**2
            out.append((q.x, q.y))
    return out


def holes(m, rows, z0, y, pitch=2.76, r=0.62, mat="void"):
    """Rows of contact holes as one object. rows: (count, z)."""
    obs = []
    for n, z in rows:
        for i in range(n):
            x = (i - (n - 1) / 2) * pitch
            pts = [(x + r * math.cos(k * math.pi / 3), z0 + z + r * math.sin(k * math.pi / 3)) for k in range(6)]
            ob = geo.loft("hole", [geo.xz(pts, y)], m[mat], cap1=False)
            for v in (ob.data.polygons[0],):
                if v.normal.y < 0:
                    ob.data.flip_normals()
            obs.append(ob)
    return geo.join(obs, "holes")


def db25(m, insert="ivory"):
    """25-way socket: plated flange and shell, insert with 13 over 12 holes, two jackscrews."""
    st = m["steel"]
    out = [geo.box("flange", (53.0, 1.0, 12.5), (0, -0.5, -6.25), st, 0.4, 1)]
    a, b = dee(40.6, 9.4, 2.4), dee(38.9, 7.9, 2.0)
    i1 = dee(38.0, 7.0, 1.7)
    out.append(geo.loft("shell", [geo.xz(a, 0), geo.xz(a, 0.5), geo.xz(b, 1.6), geo.xz(b, 5.6), geo.xz(dee(38.5, 7.5, 1.9), 5.9),
                                  geo.xz(i1, 5.7), geo.xz(i1, 5.0)], st, cap0=False, cap1=False))  # fmt: skip
    out.append(geo.loft("insert", [geo.xz(i1, 5.1), geo.xz(i1, 5.15)], m[insert], cap0=False))
    out.append(holes(m, ((13, 1.42), (12, -1.42)), 0, 5.2, mat="void" if insert == "ivory" else "grey"))
    out += [jackscrew(m, x) for x in (-23.5, 23.5)]
    return out


def jackscrew(m, x):
    hexa = [(x + 2.6 * math.cos(math.pi * k / 5), 2.6 * math.sin(math.pi * k / 5)) for k in range(10)]
    bore = [(x + 1.3 * math.cos(math.pi * k / 5), 1.3 * math.sin(math.pi * k / 5)) for k in range(10)]
    ob = geo.loft("jackscrew", [geo.xz(hexa, 0), geo.xz(hexa, 4.6), geo.xz([(x + (p - x) * 0.86, z * 0.86) for p, z in hexa], 5.2),
                                geo.xz(bore, 5.2), geo.xz(bore, 3.0)], m["steel"], cap0=False)  # fmt: skip
    return ob


def de9(m):
    """The mouse socket: black plastic block, two latch holes, a deep D with nine sockets."""
    d = m["dark"]
    ob = geo.box("de9", (31.6, 7, 12.6), (0, -2.4, -6.3), d, 0.7, 2)
    geo.cut(ob, [geo.prism("s", dee(18.6, 9.4, 2.4), "y", -2.5, 9, None)], d)
    geo.cut(ob, [geo.cylinder("s", 1.7, -4, 9, "y", None, (x, 0), 12) for x in (-12.5, 12.5)], d)
    tongue = geo.prism("tongue", dee(16.2, 7.2, 1.8), "y", -3, 0.6, d, 0.3, 1)
    return [ob, tongue, holes(m, ((5, 1.42), (4, -1.42)), 0, 0.66, mat="grey")]


def rca(m):
    """Video socket: plated barrel, light insulator, centre contact hole."""
    st = m["steel"]
    n = 20

    def c(r, y):
        return geo.xz([(r * math.cos(2 * math.pi * i / n), r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)

    barrel = geo.loft("barrel", [c(4.15, -3), c(4.15, 8.2), c(3.9, 8.6), c(3.4, 8.6), c(3.4, 7.8)], st, cap0=False, cap1=False)
    ins = geo.loft("insul", [c(3.4, 8.0), c(1.6, 8.0), c(1.6, 5.0)], m["pink"], cap0=False)
    core_ = geo.cylinder("contact", 1.5, 4.8, 5.4, "y", m["void"], (0, 0), 12)
    nut = geo.cylinder("nut", 5.6, -4.4, -2.8, "y", st, (0, 0), 6, 0.3)
    return [nut, barrel, ins, core_]


def iec(m):
    """Mains inlet, C14: rounded black rim; only the well inside has the two cut corners, beside the earth blade."""
    d = m["dark"]
    w, h, k = 24.0, 27.6, 5.0  # stands on end: the earth blade is towards the left

    def rim(e, y):
        return geo.xz(geo.rrect(w - 2 * e, h - 2 * e, 4.6 - e, 3), y)

    def well(y):
        """The same number of points as the rim: straight cuts at -x, nearly square corners at +x."""
        a, b = w / 2 - 3.2, h / 2 - 3.2
        out = []
        for p in rim(0, y):
            sx, sz = math.copysign(1, p.x), math.copysign(1, p.z)
            t = math.atan2(abs(p.z) - (h / 2 - 4.6), abs(p.x) - (w / 2 - 4.6)) / (math.pi / 2)
            c = k if sx < 0 else 0.7
            out.append((sx * (a - c * t), sz * (b - c * (1 - t))))
        return geo.xz(out, y)

    ob = geo.loft("inlet", [rim(0, -2), rim(0, 2.4), rim(0.5, 3.0), well(3.0), well(-11)], d)
    out = [ob, geo.box("backing", (w - 5, 1, h - 5), (0, -10.6, -h / 2 + 2.5), m["void"], 0)]
    for x, z in ((-3.6, 0.0), (2.8, 7.0), (2.8, -7.0)):
        out.append(geo.box("blade", (4.2, 11, 2.0), (x, -5.8, z - 1.0), m["steel"], 0.35, 1))
    return out


def put(parts, u, y, v):
    """Seat a connector (built facing +Y) in the rear at u, v; X is mirrored by the view alone."""
    for p in parts:
        geo.move(p, (U(u), y, V(v)))
    return parts


MOUSE_AT = (228.5, 255.2)


def ports(m, arts):
    """Bottom edge of the card cage: painted plate with every socket, on its bright rail."""
    st = m["steel"]
    y = PLATE
    plate = geo.box("portplate", (284.6, 1.2, 33.5), (U(228.7), y - 0.6, V(270.0)), m["sheet"], 0)
    cuts = [((346 - 18) / 3, 255.0, 12.6, 0), ((420 - 18) / 3, 255.0, 12.6, 0)]
    geo.cut(plate, [geo.cylinder("s", w / 2, y - 6, y + 4, "y", None, (U(u), V(v)), 24) for u, v, w, _ in cuts], m["sheet"])
    wide = [(180.3, 255.0, 54.6, 14.4), (MOUSE_AT[0], MOUSE_AT[1], 33.0, 13.8), (277.0, 255.4, 54.6, 13.2), (336.8, 255.4, 55.0, 13.2)]
    geo.cut(plate, [geo.box("s", (w, 10, h), (U(u), y, V(v) - h / 2), None, 0) for u, v, w, h in wide], m["sheet"])
    out = [plate, geo.box("fill_ports", (284, 1, 33), (U(228.7), y - 6.5, V(269.8)), m["void"], 0)]
    for u, v in ((180.3, 255.0), (277.0, 255.6), (336.8, 255.6)):
        out += put(db25(m, "dark" if u < 200 else "ivory"), u, y + 0.4, v)
    out += put(de9(m), MOUSE_AT[0], y + 1.2, MOUSE_AT[1])
    out += put(rca(m), (420 - 18) / 3, y - 0.4, 255.0)
    # reset: a sunken push button in a black sleeve
    ru, rv = (346 - 18) / 3, 255.0
    n = 24

    def c(r, yy):
        return geo.xz([(U(ru) + r * math.cos(2 * math.pi * i / n), V(rv) + r * math.sin(2 * math.pi * i / n)) for i in range(n)], yy)

    out.append(geo.loft("reset", [c(6.6, y), c(6.6, y + 0.9), c(6.2, y + 1.2), c(5.2, y + 1.2), c(5.0, y - 2.4), c(4.6, y - 2.4),
                                  c(4.5, y - 0.6), c(4.0, y - 0.2)], m["dark"], cap0=False))  # fmt: skip
    # the rolled aluminium rail the cage is pulled by, and its flat front
    prof = [(y - 1, V(268.4)), (y + 1.4, V(268.4)), (y + 3.4, V(269.2)), (y + 4.6, V(271.0)), (y + 4.8, V(273.0)), (y + 4.8, V(279.8)), (y - 1, V(279.4))]
    rail = geo.prism("rail", prof, "x", U(369.6), U(87.8), st, 0.3, 1)
    out.append(rail)
    for u, name in (((346 - 18) / 3, "Reset"), ((420 - 18) / 3, "Video Out"), (180.3, "Parallel"), (MOUSE_AT[0], "Mouse"),
                    (277.0, "Serial A"), (336.8, "Serial B")):  # fmt: skip
        out.append(mark(m, arts, "n_" + name, 3.4, (U(u), y + 0.1, V(245.2)), LF))
    out.append(mark(m, arts, "warn", 7.0, (U(97.6), y + 0.1, V(247.6)), LF))
    return out


def inner(m, arts):
    """What shows through the back panel but stays when it comes off: mains inlet, picture knobs."""
    out = [geo.box("inletplate", (46, 1.2, 33), (U(411.4), D - 19.0, V(238.6)), m["sheet"], 0)]
    geo.cut(out[0], [geo.box("s", (20, 8, 24), (U(403.4), D - 19, V(221.8) - 12), None, 0)], m["dark"])
    out += put(iec(m), 403.4, D - 18.2, 221.8)
    out.append(mark(m, arts, "power", 16.0, (U(425.2), D - 18.2, V(221.0)), LF))
    for v in (58.0, 78.4):
        rod = geo.cylinder("knob", 2.9, -16, 2.6, "y", m["white"], (0, 0), 14, 0.6)
        geo.cut(rod, [geo.box("s", (0.9, 2, 8), (0, 2.8, -4), None, 0)], m["white"])
        out.append(geo.move(rod, (U(435.7), D, V(v))))
    return out
