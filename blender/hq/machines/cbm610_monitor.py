"""Separate 12-inch green monitor for the CBM 610: a Commodore DM 602, the badge-engineered Philips BM 7500 ("Monitor 80").

THE PAIRING IS NOT CONFIRMED. The brochure of the B128 only says "works with user supplied monitor". This is the one green
Commodore composite monitor whose size and shape could be documented; see cbm610.sources.md.

DOCUMENTED 280 H x 305 W x 305 D mm (Philips leaflet, BM 7502 in the same cabinet); 11 x 12 x 11 1/2 in (Magnavox 7BM613, same).
SCALED     front, flanks and roof from the two pictures of the 7BM613 in the Magnavox brochure of 1987.
ESTIMATE   the rear, the badge on the chin, the glass radius.
Origin: middle of the front edge at desk level, y to the rear."""

import math

import geo

try:
    from mathutils import Vector
except ImportError:
    Vector = None

W, H, D = 305.0, 280.0, 305.0
Z0, CHIN = 15.0, 43.4  # lower edge of the case, groove over the chin
CZ = 162.0  # middle of the picture
RADIUS, APEX = 500.0, 16.0
GLASS, RASTER = (252.0, 194.0), (224.0, 168.0)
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


def monitor(m, arts):
    k = m["mon"]
    p = [body(m), *front(m, arts)]
    p += front_parts(m, arts)
    p += rear(m, arts)
    p.append(geo.loft("seamring", [rr(W - 4, Z0 + 2, H - 2, 4, 58), rr(W - 4, Z0 + 2, H - 2, 4, 66)], m["black"], False, False))
    base = geo.loft("base", [rr(284, 2.5, 20, 4, 14), rr(286, 2, 20, 4, 18), rr(286, 2, 20, 4, 250)], k)
    p.append(base)
    p.append(geo.box("footbar", (150, 7, 8), (0, 24, 1.0), m["black"], 1.2, 1))  # the fold-out stand, folded in
    for s in (-1, 1):
        for y in (40, 225):
            p.append(geo.cylinder("mfoot", 8, 0, 3, "z", m["rubber"], (s * 118, y), 16))
    screen, edge = geo.crt_face(*GLASS, RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 14)
    return [*p, edge], screen


def front(m, arts):
    """Front moulding: 62 mm deep, thin rim, sunk frame that slopes in to the tube, plain chin."""
    outer = [rr(W - 1.0, Z0 + 0.5, H - 0.5, 4, 61.6), rr(W, Z0, H, 4.5, 61), rr(W, Z0, H, 4.5, 3)]
    outer += [rr(W - 2 * i, Z0 + i, H - i, 4.5, 3 - 3 * math.sqrt(max(0, 1 - (1 - i / 2.4) ** 2))) for i in (0.6, 1.4, 2.4)]
    x0, x1, a, b = -146.6, 146.6, CHIN, H - 13.0
    mid = lambda i, y: geo.xz(geo.rrect_n(x1 - x0 - 2 * i, b - a - 2 * i, 2.4, 5, 6, 0, (a + b) / 2), y)  # noqa: E731
    # the frame is stitched from its own loops: the outer ones have fewer points
    shell = geo.loft("front", outer, m["mon"], False, True)
    tool = geo.loft("t", [mid(0, -5), mid(0, 2.0), mid(1.2, 3.0), tube_loop(262, 203, 26, 9.0, 3), tube_loop(253, 193, 23, 22, 3), tube_loop(253, 193, 23, 90, 3)], None)
    geo.cut(shell, [tool])
    geo.cut(shell, [geo.box("t", (320, 3, 0.9), (0, 0, CHIN - 2.0), None, 0)])
    geo.shade(shell, math.radians(24))
    mask = geo.loft("mask", [tube_loop(262, 203, 26, 9.0 - 0.02, 3), tube_loop(249, 190, 22, 13, 3), tube_loop(243, 184, 21, None, 3.2), tube_loop(240, 181, 20, None, 3.2)], m["monmask"], False, False)
    geo.shade(mask, math.radians(60))
    return [shell, mask]


def front_parts(m, arts):
    o = []
    y = -0.12

    def put(name, h, x, z):
        rect, asp = arts[name]
        return geo.decal("d_m", h * asp, h, (x, y, z), (1, 0, 0), (0, 0, 1), m["decal"], rect)

    plate = geo.box("badge", (45, 1.6, 9.4), (-122, 0.2, 24.6), m["badge"], 0.4, 1)
    o.append(plate)
    rect, asp = arts["mark_mon"]
    o.append(geo.decal("d_mm", 38, 38 / asp, (-122, -0.72, 29.3), (1, 0, 0), (0, 0, 1), m["decal"], rect))
    o += [put("nCONTRAST", 1.9, 50, 31.4), put("nBRIGHTNESS", 1.9, 76.5, 31.4), put("nPOWER", 1.9, 110.4, 34.6)]
    for x in (50, 76.5):  # thumb wheels that look out under the chin
        o.append(geo.cylinder("wheel", 8.0, x - 7.0, x + 7.0, "x", m["knob"], (12.0, 19.4), 20, 0))
    frame = geo.box("pframe", (19.4, 3, 9.6), (111, -0.2, 22.4), m["knob"], 0.6, 1)
    btn = geo.box("pbtn", (16.6, 5, 7.0), (111, -1.6, 23.7), m["mon"], 0.9, 2)
    o += [frame, btn, geo.box("led", (4.6, 2.4, 3.0), (126, -0.5, 25.6), m["green"], 0.4, 1)]
    return o


def body(m):
    """Rear cover: straight to y = 150, then the roof falls and the flanks close in."""
    k = m["mon"]
    rows = [rr(W - 1.2, Z0 + 0.6, H - 0.6, 4, 62.4), rr(W - 0.4, Z0 + 0.2, H - 0.2, 4.5, 63.2), rr(W - 0.8, Z0 + 0.4, H - 0.6, 4.5, 148), rr(W - 4, Z0 + 1, H - 3, 5, 151)]
    rows += [rr(236, 24, 212, 8, D - 14), rr(232, 26, 209, 8, D - 9), rr(226, 29, 206, 7, D - 8)]
    ob = geo.loft("mbody", rows, k)
    # vents in the sloping roof
    tools = []
    for y in (166, 197, 228, 259):
        tools += [geo.box("t", (4.0, 22, 26), ((i - 12) * 8.0, y + 11, H - 12 - (y + 11 - 151) * 0.46 - 12), None, 0) for i in range(25)]
    geo.cut(ob, tools, m["void"])
    tools = [geo.box("t", (5.0, 20, 5), ((i - 9.5) * 9.6, 170, Z0 - 2), None, 0) for i in range(20)]
    geo.cut(ob, tools, m["void"])
    geo.shade(ob, math.radians(26))
    return ob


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
    o.append(geo.decal("p_mon", 74, 40, (0, y + 0.14, 140), LEFT, (0, 0, 1), m["plate"], arts["label_mon"][0]))
    for sx, sz in ((-100, 192), (100, 192), (-100, 40), (100, 40)):
        o.append(geo.cylinder("mscrew", 3.4, y - 1, y + 0.9, "y", m["steel"], (sx, sz), 14, 0))
        o.append(geo.box("mcross", (4.4, 0.2, 0.9), (sx, y + 0.95, sz - 0.45), m["void"], 0))
    return o


def far(m):
    k = m["mon"]
    out = [geo.loft("f", [rr(W, Z0, H, 4, 62, seg=1), rr(W, Z0, H, 4, 150, seg=1), rr(236, 24, 212, 8, D - 14, seg=1), rr(226, 29, 206, 7, D - 8, seg=1)], k)]
    f = geo.box("f", (W, 62, H - Z0), (0, 31, Z0), k, 0)
    geo.cut(f, [geo.loft("t", [rr(290, CHIN + 2, H - 14, 2, -4, seg=1), rr(262, CZ - 101, CZ + 101, 20, 9, seg=1), rr(246, CZ - 94, CZ + 94, 18, 34, seg=1)], None)])
    return [*out, f, geo.box("f", (286, 236, 18), (0, 132, 0), k, 0)]
