"""Monitor of the CBM 8032: front frame, grained mask with its well, 12 inch tube, rear shell with vents, hump and brightness
control. Two sloping planes rule it: FRONT and BACK; `at(plane)` takes a point (x, up the slope, depth into the case)."""

import commodore
import geo
from machines import cbm8032_kit as kit

try:
    from mathutils import Matrix, Vector
except ImportError:
    Matrix = Vector = None

# half width and (y, z) at the foot and at the top
FRONT = (196.8, 165.3, (215.3, 159.1), (236.2, 413.8))
BACK = (187.0, 158.9, (475.3, 143.3), (477.9, 376.6))
SEAM = 22.0
TUBE = (0.0, 128.2, 8.6, 500.0)  # middle x, middle up the slope, depth of the apex behind the mask, radius of the glass
RASTER = (262.0, 214.0)


def frame(plane):
    """Matrix of a sloping face: local x, y = into the case, z = up the slope."""
    a, b = Vector((0, *plane[2])), Vector((0, *plane[3]))
    u = (b - a).normalized()
    n = Vector((0, u.z, -u.y))
    return Matrix.Translation(a) @ Matrix(((1, 0, 0, 0), (0, n.y, u.y, 0), (0, n.z, u.z, 0), (0, 0, 0, 1)))


def on(ob, plane):
    ob.data.transform(frame(plane))
    return ob


def outline(plane, d=0.0, r=5.0, seg=3):
    """Trapezoid of a face, moved in by d: points (x, up the slope)."""
    w0, w1, a, b = plane
    h = (Vector(b) - Vector(a)).length
    pts = [(-w0, 0), (w0, 0), (w1, h), (-w1, h)]
    return kit.round_poly(kit.inset_poly(pts, d) if d else pts, max(r - d, 0.8), seg)


def section(t, d=0.0, r=5.0, seg=3, dy=0.0):
    """Cross-section of the cabinet, t = 0 front plane, 1 rear plane."""
    a = [frame(FRONT) @ Vector((x, dy, s)) for x, s in outline(FRONT, d, r, seg)]
    b = [frame(BACK) @ Vector((x, dy, s)) for x, s in outline(BACK, d, r, seg)]
    return [p.lerp(q, t) for p, q in zip(a, b, strict=True)]


L = 255.0  # about the way from front to rear


def front(m):
    """Front frame, 22 deep, open to the rear; its rim is stepped in for the mask."""
    lp = [section(adv / L, ins) for ins, adv in geo.edge_arc(3.0, 3)][::-1]
    lp = [section(SEAM / L, 0), *lp]
    o = [geo.loft("frame", [*lp, *bezel_lips(), section(SEAM / L, 3.4)], m["paint"], closed=True)]
    return o


def bezel_lips():
    """The cream border: 20 wide at the sides, 9 above and below, then a step back to the mask."""

    def lip(e, dy):
        return [frame(FRONT) @ Vector((x, dy, s)) for x, s in mask_line(e)]

    return [lip(-0.6, 0.0), lip(0.0, 0.5), lip(0.0, 6.0)]


def mask_line(e=0.0, r=4.0):
    """Outline of the mask, `e` smaller all round."""
    pts = [(-177.0 + e, 9.2 + e), (177.0 - e, 9.2 + e), (145.8 - e, 246.8 - e), (-145.8 + e, 246.8 - e)]
    return kit.round_poly(pts, r, 3)


def well(e, r, dy, bow, depth=False):
    """Ring of the well: rounded, its sides bowed; with `depth` it lies on the glass, dy in front of it."""
    x, s, apex, rad = TUBE
    p = commodore.bowed(250.0 + 2 * e, 199.0 + 2 * e, r, 0, s, bow, 6, 5)
    return [Vector((x + q.x, (geo.tube_y(q.x, q.z, s, apex, rad) if depth else 0) + dy, q.z)) for q in p]


def mask(m):
    """Coarse-grained mask, and the smooth well that runs back to the glass."""
    pts = mask_line(0.25)
    a = geo.loft("mask", [geo.xz(pts, 1.6), geo.xz(pts, 4.4)], m["bezel"])
    geo.cut(a, [geo.loft("c", [well(8.2, 31, -3, 2.0), well(8.2, 31, 9, 2.0)], None)])
    rings = [well(8.6, 31, 4.2, 2.0), well(8.6, 31, 1.7, 2.0), well(8.0, 31, 1.6, 2.0), well(6.9, 30, 2.3, 2.1), well(3.6, 27, 9, 2.6),
             well(1.0, 24, -2.6, 3.2, True), well(0.2, 23, -2.4, 3.4, True), well(-0.6, 22, -1.0, 3.4, True), well(-0.6, 22, 0.6, 3.4, True)]  # fmt: skip
    b = geo.loft("well", rings, m["smooth"], False, False)
    return [on(a, FRONT), on(b, FRONT)]


def tube(m):
    x, s, apex, rad = TUBE
    glass, edge = geo.crt_face(274, 226, rad, apex, s, RASTER, m["screen"], m["tube"])
    neck = geo.prism("fill_tube", geo.rrect(272, 222, 20, 2, x, s), "y", 50, 51, m["void"])
    return on(glass, FRONT), [on(edge, FRONT), on(neck, FRONT)]


PITCH = 9.69
VENTS = ((30, 140.5, 167.7, 206.4), (9, 150.3, 90.0, 141.6), (9, -72.2, 90.0, 141.6), (9, 150.2, 25.5, 63.7), (20, 34.2, 25.5, 63.7))
KNOB = (54.8, 39.7)


def shell(m, arts):
    """Rear shell: one hollow moulding from the seam to the back wall."""
    w = 3.0
    lp = [section((SEAM + 0.9) / L, 0.35), section((SEAM + 1.6) / L, 0)]
    lp += [section(1 - adv / L, ins) for ins, adv in reversed(geo.edge_arc(2.6, 3))]
    ob = geo.loft("shell", lp, m["paint"], True, True)
    inner = geo.loft("c", [section(SEAM / L - 0.1, w), section(1 - w / L, w)], None)
    geo.cut(ob, [inner], m["inner"])

    def hole(pts, d0=-12.0, d1=12.0):
        return on(geo.prism("s", [(x, s) for x, s in pts], "y", d0, d1, None), BACK)

    geo.cut(ob, [hole(kit.slot(3.6, b - a, x0 - i * PITCH, (a + b) / 2, 2)) for n, x0, a, b in VENTS for i in range(n)])
    geo.cut(ob, [hole(geo.rrect(97, 74, 3, 2, 0, 116.8))])
    geo.cut(ob, [hole([(KNOB[0] + 8.9 * c, KNOB[1] + 8.9 * s) for c, s in _circle(24)])])
    geo.cut(ob, [geo.box("c", (300, 190, 40), (0, 350, 130), None, 0)])
    o = [ob]
    # recessed dish of the brightness control; BACK's depth axis points to the rear
    dish = [(6.0, -12.6), (9.0, -3.2), (9.3, 0.06), (8.8, -0.5), (7.2, -2.6), (5.2, -3.7), (4.75, -4.2), (4.7, -12.0)]
    o.append(on(kit.lathe("dish", dish, *KNOB, m["paint"], 24), BACK))
    o[-1].data.polygons[-1].material_index = 0
    commodore.paint(o[-1], m["void"], lambda f: f.index == len(o[-1].data.polygons) - 1)
    o.append(on(kit.lathe("shaft", [(2.4, -11.5), (2.4, -1.6), (2.0, -1.2)], *KNOB, m["white"], 14), BACK))
    # floor of the seam: without it one looks through the gap between frame and shell
    q = [section((SEAM - 1.0) / L, 1.0), section((SEAM + 2.4) / L, 1.0), section((SEAM + 2.4) / L, 1.8), section((SEAM - 1.0) / L, 1.8)]
    o.append(geo.loft("seam", q, m["paint"], closed=True))
    # hump over the neck of the tube
    ring = [(51.4, 40.2, 5, 0, -1.0), (51.4, 40.2, 5, 0, 0.4), (50.4, 39.2, 5, 0, 1.0), (39.6, 27.8, 4, 0.2, 46.6), (38.2, 26.4, 3.4, 0.2, 48.0)]
    lp = [geo.xz(geo.rrect(2 * a, 2 * b, r, 3, 0, 116.8 + dz), d) for a, b, r, dz, d in ring]
    hump = geo.loft("hump", lp, m["paint"])
    geo.cut(hump, [geo.prism("c", geo.rrect(62, 28.5, 0.8, 1, 0, 114.8), "y", 47.4, 52, None)])
    geo.cut(hump, [geo.loft("c", [geo.xz(geo.rrect(97, 74, 3, 2, 0, 116.8), -3), geo.xz(geo.rrect(73, 49, 2, 2, 0, 117), 44.5)], None)], m["inner"])
    o.append(on(hump, BACK))
    o.append(on(kit.label(m, arts, "hv", 56, 25, 0.4, (0.3, 47.55, 115.2), 0), BACK))
    edge = Vector((0, 46.6, 117.0 + 27.8))  # rear edge of the hump's sloping top
    d = (Vector((0, 1.0, 117.0 - 0.2 + 39.2)) - edge).normalized()  # up that slope, towards the case
    at = edge + d * 19.7 + Vector((1.2, 0, 0))
    o.append(on(commodore.rounded(m, arts, "csa", 52.5, 33, 2.6, at + Vector((0, d.z, -d.y)) * 0.15, (-1, 0, 0), d), BACK))
    back = geo.prism("fill_back", outline(BACK, 12, 4, 1), "y", -15, -14, m["void"])
    o.append(on(back, BACK))
    return o


def _circle(n):
    import math

    return [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
