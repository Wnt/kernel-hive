"""Separate 12-inch green monitor for the CBM 610: the Philips "COMPUTER MONITOR" that stands behind a working 610 in a film.

THE PAIRING IS A PRESENT-DAY OWNER'S, not one Commodore documented: the brochure only says "works with user supplied monitor".
The type number is not legible, so none is given. See cbm610.sources.md.

SCALED     the whole front, from two frames of the film (V monitor/monokromi-edesta, V case/kone-naytto-ja-levyasema); the scale is
           the visible glass, taken as that of a 12 in tube. That makes the front 305 mm wide.
ESTIMATE   everything behind the front, the feet, the depth, the glass radius.
Origin: middle of the front edge at desk level, y to the rear."""

import math

import geo

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, D = 305.0, 262.0, 305.0
Z0, CHIN = 9.0, 38.0  # lower edge of the case, top of the ledge over the chin
OPEN = (265.0, 207.0)  # black opening in the flat rim
CZ = 150.5  # its middle, and that of the picture
RADIUS, APEX = 500.0, 17.0
GLASS, RASTER = (246.0, 191.0), (208.0, 156.0)
FACE = -6.5  # front of the chin
KNOBS = (47.0, 76.0, 104.0)
VIDEO, CORD = (62.0, D - 8.0, 66.0), (-92.0, D - 8.0, 58.0)
LEFT = (-1, 0, 0)


def rr(w, z0, z1, r, y, x=0.0, seg=4):
    return geo.xz(geo.rrect(w, z1 - z0, r, seg, x, (z0 + z1) / 2), y)


def tube_loop(w, h, r, y, bow):
    """Rounded opening of the mask, its sides bulging like the edge of the tube. y None: follow the glass."""
    out = []
    for x, z in geo.rrect_n(w, h, r, 5, 6):
        if abs(abs(x) - w / 2) < abs(abs(z) - h / 2):
            x += math.copysign(bow * (1 - (2 * z / h) ** 2), x)
        else:
            z += math.copysign(bow * (1 - (2 * x / w) ** 2), z)
        out.append(Vector((x, geo.tube_y(x, z, 0, APEX, RADIUS) + 0.8 if y is None else y, z + CZ)))
    return out


def ribs(name, xs, w, quad, mat):
    """Bars between the slots of a grille: the four-sided profile `quad` (y, z), w wide, at every x."""
    return [geo.loft(name, [geo.yz(quad, x - w / 2), geo.yz(quad, x + w / 2)], mat) for x in xs]


def monitor(m, arts):
    p = [body(m), *front(m), *chin(m, arts), *rear(m, arts)]
    p.append(geo.loft("seamring", [rr(W - 4, Z0 + 2, H - 2, 4, 58), rr(W - 4, Z0 + 2, H - 2, 4, 66)], m["black"], False, False))
    for s in (-1, 1):
        for y in (22, 225):
            p.append(geo.cylinder("mfoot", 9, 0, Z0 + (0.5 if y < 100 else 8), "z", m["rubber"], (s * 118, y), 16))
    p.append(geo.box("mled", (5.6, 1.6, 3.6), (141.5, -0.1, 58.2), m["ledgreen"], 0.4, 1))
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 14)
    return [*p, edge], screen


def front(m):
    """Flat narrow rim; inside it everything is black: a deep sloping wall, a step, and a frame that follows the tube."""
    outer = [rr(W - 1.0, 30.5, H - 0.5, 4, 61.6), rr(W, 30, H, 4.5, 61), rr(W, 30, H, 4.5, 2.4)]
    outer += [rr(W - 2 * i, 30 + i, H - i, 4.5, 2.4 - 2.4 * math.sqrt(max(0, 1 - (1 - i / 2.0) ** 2))) for i in (0.5, 1.2, 2.0)]
    shell = geo.loft("front", outer, m["mon"], False, True)
    lp = lambda dw, r, y: geo.xz(geo.rrect_n(OPEN[0] - dw, OPEN[1] - dw, r, 5, 6, 0, CZ), y)  # noqa: E731
    steps = [lp(0, 5, -5), lp(0, 5, 1.6), lp(3, 5, 2.4), lp(15, 11, 12.6), lp(17, 12, 12.6), tube_loop(239, 184, 21, 14.6, 3), tube_loop(239, 184, 21, 90, 3)]
    geo.cut(shell, [geo.loft("t", steps, None)], m["monmask"])
    geo.shade(shell, math.radians(24))
    mask = geo.loft("mask", [tube_loop(239.2, 184.2, 21, 14.5, 3), tube_loop(237.4, 182.4, 21, 15.6, 3), tube_loop(234, 179, 20, None, 3), tube_loop(231, 176, 19, None, 3)], m["monmask"], False, False)
    geo.shade(mask, math.radians(50))
    return [shell, mask]


def chin(m, arts):
    """The part under the picture stands forward: a sloping ledge, an upright face with the print, and slots in its lower bevel."""
    foot, edge = (-1.4, 10.4), (FACE, 20.4)
    prof = [(61, Z0), (2, Z0), foot, edge, (FACE, 32.4), (-6.0, 33.0), (-5.0, 33.1), (-5.0, 33.7), (0.8, CHIN), (61, CHIN)]
    mid = (20.0, 23.0)
    draw_in = lambda q: [(y + q * (1 if y < 20 else 0), z + math.copysign(q, mid[1] - z)) for y, z in prof]  # noqa: E731
    half = W / 2 + 0.9
    rows = [geo.yz(draw_in(q), -half - d) for d, q in ((0, 0.9), (-0.35, 0.25), (-1, 0))]
    rows += [geo.yz(draw_in(q), half + d) for d, q in ((-1, 0), (-0.35, 0.25), (0, 0.9))]
    ob = geo.loft("chin", rows, m["mon"])
    back = lambda z: foot[0] + (edge[0] - foot[0]) * (z - foot[1]) / (edge[1] - foot[1])  # noqa: E731
    z0, z1, x0, x1 = 11.9, 19.2, -127.0, 130.6
    geo.cut(ob, [geo.box("t", (x1 - x0, 20, z1 - z0), ((x0 + x1) / 2, -4, z0), None, 0)], m["void"])
    geo.cut(ob, [geo.cylinder("t", 6.9, -12, 2, "y", None, (x, 16.6), 28) for x in KNOBS], m["void"])
    geo.shade(ob, math.radians(30))
    quad = [(back(z0 - 0.2), z0 - 0.2), (back(z1 + 0.2), z1 + 0.2), (4, z1 + 0.2), (4, z0 - 0.2)]
    n = 67
    pitch = (x1 - x0) / n
    xs = [x0 + pitch * i for i in range(1, n)]
    o = [ob, *ribs("rib", [x for x in xs if all(abs(x - k) > 7.7 for k in KNOBS)], 1.95, quad, m["mon"])]
    for x in KNOBS:
        ring = lambda r, y, x=x: geo.xz([(x + r * math.cos(math.tau * i / 22), 16.4 + r * math.sin(math.tau * i / 22)) for i in range(22)], y)  # noqa: E731
        o.append(geo.loft("knob", [ring(5.1, 1), ring(5.0, -8.8), ring(4.6, -9.7), ring(3.9, -10.0)], m["black"], False))

    def put(name, w, x, z):
        rect, asp = arts[name]
        return geo.decal("d_m", w, w / asp, (x, FACE - 0.08, z), (1, 0, 0), (0, 0, 1), m["decal"], rect)

    rect, asp = arts["mon_badge"]
    o.append(geo.box("badge", (43.5, 1.0, 43.5 / asp), (-111.2, FACE - 0.1, 22.2), m["black"], 0.25, 1))
    o.append(geo.decal("p_badge", 43.1, 43.1 / asp, (-111.2, FACE - 0.62, 22.2 + 21.75 / asp), (1, 0, 0), (0, 0, 1), m["plate"], rect))
    o.append(put("mon_name", 50.4, -58.0, 27.0))
    o += [put("mon_" + n, 4.4, x, 27.6) for n, x in (("on", 43.4), ("vol", 50.0), ("sun", KNOBS[1]), ("con", KNOBS[2]))]
    return o


def body(m):
    """Rear cover (ESTIMATE): straight to y = 150, then the roof falls and the flanks close in."""
    k = m["mon"]
    rows = [rr(W - 1.2, Z0 + 0.6, H - 0.6, 4, 62.4), rr(W - 0.4, Z0 + 0.2, H - 0.2, 4.5, 63.2), rr(W - 0.8, Z0 + 0.4, H - 0.6, 4.5, 148), rr(W - 4, Z0 + 1, H - 3, 5, 151)]
    rows += [rr(236, 20, 198, 8, D - 14), rr(232, 22, 195, 8, D - 9), rr(226, 25, 192, 7, D - 8)]
    ob = geo.loft("mbody", rows, k)
    slope = lambda y: H - 3 - (y - 151) * (H - 3 - 198) / (D - 14 - 151)  # noqa: E731
    bars = []
    for y0 in (166, 197, 228, 259):  # four openings, each closed again with bars: no slivers between the slots
        y1 = y0 + 22
        geo.cut(ob, [geo.box("t", (196, 22, 40), (0, y0 + 11, slope(y1) - 14), None, 0)], m["void"])
        quad = [(y0 - 0.1, slope(y0 - 0.1)), (y1 + 0.1, slope(y1 + 0.1)), (y1 + 0.1, slope(y1) - 7), (y0 - 0.1, slope(y0) - 7)]
        bars += ribs("bar", [(i - 11.5) * 8.0 for i in range(24)], 4.0, quad, k)
    geo.shade(ob, math.radians(26))
    return geo.join([ob, *bars], "mbody")


def rear(m, arts):
    y = D - 8.0
    o = []

    def put(name, h, x, z):
        rect, asp = arts[name]
        return geo.decal("d_m", h * asp, h, (x, y + 0.12, z), LEFT, (0, 0, 1), m["decal"], rect)

    ring = lambda r, d, x, z, n=22: geo.xz([(x + r * math.cos(math.tau * i / n), z + r * math.sin(math.tau * i / n)) for i in range(n)], y + d)  # noqa: E731
    x, z = VIDEO[0], VIDEO[2]
    o.append(geo.loft("phonoseat", [ring(q, d, x, z) for q, d in ((7, 0), (7, 1.0), (4.2, 1.2), (4.1, 6), (3.3, 6), (3.3, 1.4))], m["steel"], False, False))
    o.append(geo.face("phonoin", ring(3.3, 1.5, x, z), (0, 1, 0), m["yellow"]))
    o.append(geo.face("phonohole", ring(1.3, 1.6, x, z, 12), (0, 1, 0), m["void"]))
    o.append(put("nVIDEO IN", 2.3, x, z + 12))
    for i, t in enumerate(("V-HOLD", "HEIGHT", "WIDTH")):
        hx = 34 - i * 17
        o.append(geo.face("trim", ring(3.4, 0.05, hx, z, 18), (0, 1, 0), m["void"]))
        o.append(geo.cylinder("trimmer", 2.4, y - 2, y + 0.3, "y", m["white"], (hx, z), 14))
        o.append(geo.box("trimslot", (3.6, 0.3, 0.7), (hx, y + 0.35, z - 0.35), m["void"], 0))
        o.append(put("n" + t, 2.3, hx, z + 8.4))
    o.append(geo.decal("p_mon", 74, 40, (0, y + 0.14, 128), LEFT, (0, 0, 1), m["plate"], arts["label_mon"][0]))
    for sx, sz in ((-100, 180), (100, 180), (-100, 37), (100, 37)):
        o.append(geo.cylinder("mscrew", 3.4, y - 1, y + 0.9, "y", m["steel"], (sx, sz), 14, 0))
        o.append(geo.box("mcross", (4.4, 0.2, 0.9), (sx, y + 0.95, sz - 0.45), m["void"], 0))
    return o


def far(m):
    k = m["mon"]
    out = [geo.loft("f", [rr(W, Z0, H, 4, 62, seg=1), rr(W, Z0, H, 4, 150, seg=1), rr(236, 20, 198, 8, D - 14, seg=1), rr(226, 25, 192, 7, D - 8, seg=1)], k)]
    f = geo.box("f", (W, 62, H - CHIN), (0, 31, CHIN), k, 0)
    geo.cut(f, [geo.loft("t", [rr(OPEN[0], CZ - OPEN[1] / 2, CZ + OPEN[1] / 2, 5, -4, seg=1), rr(OPEN[0] - 2, CZ - OPEN[1] / 2 + 1, CZ + OPEN[1] / 2 - 1, 5, 2, seg=1), rr(241, CZ - 93, CZ + 93, 20, 14.5, seg=1), rr(236, CZ - 90, CZ + 90, 18, 34, seg=1)], None)])
    c = geo.prism("f", [(62, Z0), (1.4, Z0), (FACE + 0.4, 20.4), (FACE + 0.4, 33), (0.4, CHIN), (62, CHIN)], "x", -W / 2 - 0.8, W / 2 + 0.8, k)
    return [*out, f, c]
