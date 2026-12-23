"""Octane: the rear. Grey die-cast frame with fan grille and labels, system module, XIO module, PCI blank, power supply.
Each module is a function that returns its own objects, so that it can slide out later. x is the viewer's right seen from the
FRONT, so the system module, left from behind, has positive x. Places read from BACK with its solved camera."""

import math

import geo
import ports
from parts import mark

from machines import octane_case as case
from machines import octane_shape as s

OUT = ((-1, 0, 0), (0, 0, 1))  # right and up of a print that faces the rear


def say(m, arts, name, h, x, z, y=0.12):
    return mark(m, arts, name, h, (x, y, z), *OUT)


def turned90(parts, x, z):
    """Connectors are made level; on the Octane they stand. The wide side of the D goes to the viewer's right."""
    for p in parts:
        geo.move(p, (0, 0, 0), (0, -90, 0), (x, 0, z))
    return parts


def oct_screw(m, arts, x, z, y, r=3.0):
    return ports.screw(m, arts, x, z, y, r, 1.7, "steel", 12)


# --- frame -----------------------------------------------------------------


def roofline(inset, x0, x1, n, y=0.0):
    """Points along the top of the case at the rear, `inset` below the skin."""
    out = []
    for x in case.lerp(x0, x1, n):
        q = min(abs(x), s.EDGE)
        z = s.roof(math.copysign(q, x), y, False)
        if abs(x) > s.EDGE:
            z = z - s.R * math.cos(s.SLOPE) + math.sqrt(max(0.0, s.R**2 - (abs(x) - s.W + s.R) ** 2))
        out.append((x, z - inset))
    return out


GR = (-7.0, 319.0, 43.5)  # fan opening


def frame(m, arts):
    g = m["cast"]
    out = []
    xe = 136.7
    side = [(xe, 367), (xe, 3), (-xe, 3), (-xe, 367)]
    arc = []
    for sd in (-1, 1):
        zr = s.roof(sd * s.EDGE, 0)
        cx, cz = s.W - s.R, zr - s.R * math.cos(s.SLOPE)
        a = [(sd * (cx + (s.R - 2.7) * math.cos(t)), cz + (s.R - 2.7) * math.sin(t)) for t in (0.0, 0.3, 0.65, 1.0, 1.42)]
        arc.append(a)
    top = arc[0] + [(x, s.roof(x, 0, False) - 2.8) for x in (-100, -80, -50, -25, 0, 25, 50, 80, 100)] + arc[1][::-1]
    body = geo.prism("frame", [side[2], side[3], *top, side[0], side[1]], "y", -9, 1.0, g)
    holes = [
        geo.box("s", (66.0, 40, 329.6), (95.8, 0, 32.4), None, 0),  # system module
        geo.box("s", (51.6, 40, 331.0), (-103.2, 0, 32.0), None, 0),  # XIO module
        geo.box("s", (130.0, 40, 69), (-6.6, 0, 162.5), None, 0),  # PCI
        geo.box("s", (132.0, 40, 120.5), (-6.6, 0, 37), None, 0),  # power supply
        geo.box("s", (42, 40, 30), (-6.6, 0, 7.0), None, 2, 1),  # mains inlet
    ]
    holes.append(geo.cylinder("s", 50.5, -20, 9, "y", None, GR[:2], 40))  # the fan
    holes.append(pocket(-112.0, -80.0, 362.0, 391.0, -1.8, 7.5))
    for h in holes:
        geo.cut(body, [h], g)
    out.append(body)
    # label beam, proud of the rest: a step at the right end only, at the left it runs out to the case's corner
    beam = [(-73, 362.0), *((x, s.roof(x, 0, False) - 3.0) for x in (-73, -40, 0, 40, 80, 105)), *arc[1][::-1], (xe, 362.0)]
    b = geo.prism("frame_beam", beam, "y", 0.5, 6.6, g, 0.9, 2)
    geo.cut(b, [geo.box("s", (18.6, 12, 7), (30.6, 8, s.roof(30, 0) - 8), None, 0.6, 1)], m["black"])
    geo.cut(b, [geo.cylinder("s", 3.6, -3, 9, "y", None, (85.5, 383.5), 20)], m["black"])
    geo.cut(b, [pocket(104.0, 140.0, 355.0, 389.5, 3.4, 7.0)], g)
    out.append(b)
    for x, y in ((-95.6, -1.7), (110.4, 3.5)):
        out.append(ports.plate("frame_hole", ports.circle(2.2, 12), x, 378.0, y, m["black"]))
    out.append(ports.turned("frame_screw", [(ports.circle(3.4, 16), 1.0), (ports.circle(3.4, 16), 1.6), (ports.circle(2.6, 16), 0.9)], m["steel"], -78.6, 386.0, False, True))
    out.append(label(m, arts))
    out += grille(m, arts)
    for x, z in ((104.5, 14.3), (-122.0, 21.0)):
        out.append(ports.turned("rivet", [(ports.circle(3.4, 16), 0.9), (ports.circle(3.1, 16), 1.7), (ports.circle(1.5, 16), 1.8), (ports.circle(1.3, 16), 0.9)], m["steel"], x, z, False, True))
    return out


def pocket(x0, x1, z0, z1, y, r):
    """Cutter for the shallow round-cornered pocket behind a latch; open at the bottom."""
    q = [(r * math.cos(t), r * math.sin(t)) for t in (0, 0.39, 0.785, 1.18, math.pi / 2)]
    pts = [(x0, z0), (x1, z0)] + [(x1 - r + a, z1 - r + b) for a, b in q] + [(x0 + r - a, z1 - r + b) for a, b in q[::-1]]
    return geo.prism("s", pts, "y", y, 20, None)


def label(m, arts):
    """The large plate: 133 x 29 mm, dark silver with light print."""
    rect = arts["plate"][0]
    pts = geo.rrect(133, 28.6, 2.0, 3)
    ob = ports.plate("frame_label", pts, 0, 0, 0, m["print"], rect, (133, 28.6))
    # it leans with the beam, 0.7 degrees
    return geo.move(ob, (7.0, 6.75, 380.2), (0, 0, 0))


def slat(name, x0, x1, z0, z1, m, cut_right, boss=None):
    """One cast louvre: it grows out of the plate in a fillet, its upper side slopes, its end is cut at a slant. With `boss`
    the outline swells round the hub in the same casting."""
    h = z1 - z0
    out = []
    q = [(0, 1), (0.38, 0.92), (0.71, 0.71), (0.92, 0.38), (1, 0)]
    r = 2.6
    for y, grow, slope in ((3.02, 1.9, 0.0), (3.5, 0.7, 0.0), (4.8, 0.0, 0.03), (8.6, -0.2, 0.26), (9.7, -0.8, 0.34), (10.1, -2.0, 0.40)):
        a, b = z0 - grow, z1 + grow - h * slope
        lf = x0 + grow

        def rt(z, y=y, grow=grow):
            return x1 + cut_right * (z0 + h - z) / h + (y - 3) * 0.30 - grow

        pts = [(lf - r + r * u, b - r + r * v) for u, v in q] + [(lf - r + r * u, a + r - r * v) for u, v in q[::-1]]
        low, up = [], []
        if boss:
            cx, cz, br = boss
            br += grow * 0.8
            for t in (-2, -1.55, -1.2, -0.8, -0.4, 0, 0.4, 0.8, 1.2, 1.55, 2):  # smooth swelling over and under the bar
                k = math.sqrt(max(0.0, 1 - t * t)) if abs(t) < 0.85 else 0.527 * max(0.0, (2 - abs(t)) / 1.15) ** 2.6
                low.append((cx - t * br, min(a, cz - br * k)))
                up.append((cx - t * br, max(b, cz + br * k)))
            low.sort(reverse=True)
            up.sort()
        pts += low
        pts += [(rt(a) + r - r * u, a + r - r * v) for u, v in q]
        pts += [(rt(b) + r - r * u, b - r + r * v) for u, v in q[::-1]]
        pts += up
        out.append(geo.xz(pts, y))
    ob = geo.loft(name, out, m["cast"], False, True)
    geo.shade(ob, math.radians(38))
    return ob


def grille(m, arts):
    """Fan grille, one casting with the frame: plate that curves in at the opening, four louvres that shorten downwards, the boss."""
    g = m["cast"]
    cx, cz, r = GR
    c = ports.circle
    plate = geo.box("grille", (138.0, 3.0, 131.5), (-6.8, 1.6, 230.5), g, 0)
    geo.cut(plate, [geo.cylinder("s", 49.5, -4, 8, "y", None, (cx, cz), 48)], g)
    geo.cut(plate, [geo.box("s", (99.5, 3, 40), (-6.0, 3.0, 228.0), None, 0)], g)
    out = [plate]
    out.append(ports.turned("grille_lip", [(c(49.6, 48), 3.1), (c(47.4, 48), 2.7), (c(45.4, 48), 1.5), (c(44.0, 48), -0.6), (c(r, 48), -4.0)], g, cx, cz))
    for i, (z1, z0, x1) in enumerate(((351.5, 334.6, -74.6), (326.0, 309.2, -71.4), (301.0, 284.4, -66.6), (277.0, 260.0, -61.4))):
        out.append(slat("grille_slat", 62.0, x1, z0, z1, m, 1.5 + 1.3 * i, (-7.4, 318.6, 14.2) if i == 1 else None))
    dome = [(c(q, 32), y) for q, y in ((13.6, 9.0), (13.0, 10.6), (11.6, 12.0), (8.6, 13.4), (4.6, 14.2))]
    out.append(ports.turned("grille_boss", dome, g, -7.4, 318.6, False, True))
    # guard wires and the fan
    for q in (18, 24.5, 31, 37.5):
        out.append(ring("fan_guard", q, -5.6, 0.75, m["rod"], cx, cz, 34, 3))
    for i in range(12):
        a = math.radians(30 * i + 15)
        out.append(geo.pipe("fan_guard", [(cx + math.cos(a) * 15, cz + math.sin(a) * 15), (cx + math.cos(a + 0.06) * 44, cz + math.sin(a + 0.06) * 44)], 0.7, -6.6, m["rod"], 3))
    out += fan(m, cx, cz, 45, -8.5, 19)
    for x in (52.8, -64.4):
        out.append(ports.turned("grille_rivet", [(c(3.2, 14), 3.0), (c(3.0, 14), 4.0), (c(1.4, 14), 4.0), (c(1.2, 14), 3.2)], m["steel"], x, 281.8, False, True))
    # CPU labels under the lowest louvre
    out.append(ports.plate("cpu_label", geo.rrect(97, 21.2, 0.6, 1), -6.1, 246.8, 1.75, m["print"], arts["cpu"][0], (97, 21.2)))
    return out


def ring(name, r, y, wire, mat, x, z, n=36, k=6):
    """Wire ring facing the rear."""
    loops = []
    for i in range(n):
        a = 2 * math.pi * i / n
        c, q = math.cos(a), math.sin(a)
        loops.append([(x + c * (r + wire * math.cos(2 * math.pi * j / k)), y + wire * math.sin(2 * math.pi * j / k), z + q * (r + wire * math.cos(2 * math.pi * j / k))) for j in range(k)])
    ob = geo.loft(name, loops, mat, False, False, True)
    geo.shade(ob, math.radians(100))  # four sides, still round
    return ob


def fan(m, x, z, r, y, hub, blades=7):
    """Black axial fan behind an opening: ring, blades and hub, with a dark sheet behind."""
    out = [geo.cylinder("fill_fan", r + 2, y - 14, y - 13, "y", m["black"], (x, z), 32)]
    out.append(geo.cylinder("fan_hub", hub, y - 11, y - 1.5, "y", m["fan"], (x, z), 20, 0))
    for i in range(blades):
        a = 2 * math.pi * i / blades
        p = []
        for q, w, d in ((hub - 1, 0.42, 0.0), (r * 0.72, 0.40, 0.10), (r - 1, 0.36, 0.22)):
            for e, dy in ((-w, -9.0), (w, -2.5)):
                p.append((x + q * math.cos(a + e + d), y + dy, z + q * math.sin(a + e + d)))
        g = [[p[0], p[1]], [p[2], p[3]], [p[4], p[5]]]
        out.append(case.skin("fan_blade", [g], m["fan"], 0.8, 40, (0, 1, 0)))
    return out


# --- latches ---------------------------------------------------------------


def latch(m, arts, x, z, outline, neck=None):
    """Blue-black plastic latch head, slightly domed; its captive cross-head screw lies sunk in a round recess (m-17)."""
    y = 9.0

    def loop(k, yy):
        return geo.xz([(x + a * k, z + b * k) for a, b in outline], yy)

    def hole(r, yy):
        w = [math.atan2(b, a) for a, b in outline]
        return geo.xz([(x + r * math.cos(t), z + r * math.sin(t)) for t in w], yy)

    skin = [loop(1, y), loop(1, y + 5.6), loop(0.985, y + 6.9), loop(0.94, y + 7.7), loop(0.80, y + 8.2), hole(5.0, y + 8.5), hole(4.6, y + 8.2), hole(4.5, y + 6.0)]
    ob = geo.loft("latch", skin, m["latch"])
    case.outwards(ob)
    geo.shade(ob, math.radians(40))
    out = [ob]
    if neck:
        nx, nz, nw, nh = neck
        out.append(geo.box("latch_neck", (nw, y + 5, nh), (x + nx, (y + 5) / 2 - 1, z + nz - nh / 2), m["latch"], 1.6, 2))
    c = ports.circle
    out.append(ports.turned("latch_screw", [(c(4.0, 18), y + 6.0), (c(4.0, 18), y + 7.2), (c(3.4, 18), y + 7.7)], m["steel"], x, z, False, True))
    out.append(geo.decal("d_cross", 4.4, 4.4, (x, y + 7.75, z), *OUT, m["decal"], arts["cross"][0]))
    return out


def _round(pts, n):
    out = []
    for i, p in enumerate(pts):
        r = p[2] if len(p) > 2 else 0
        if not r:
            out.append(p[:2])
            continue
        a, b = pts[i - 1], pts[(i + 1) % len(pts)]
        la, lb = math.dist(a[:2], p[:2]), math.dist(b[:2], p[:2])
        ta, tb = min(r, la * 0.49), min(r, lb * 0.49)  # two roundings on one side must not overlap
        q0 = (p[0] + (a[0] - p[0]) / la * ta, p[1] + (a[1] - p[1]) / la * ta)
        q1 = (p[0] + (b[0] - p[0]) / lb * tb, p[1] + (b[1] - p[1]) / lb * tb)
        for k in range(n + 1):
            t = k / n
            out.append(tuple((1 - t) ** 2 * q0[j] + 2 * t * (1 - t) * p[j] + t * t * q1[j] for j in (0, 1)))
    return out


# --- system module ---------------------------------------------------------


def rca(m, x, z, y, colour):
    """Phono socket: black washer, nickel barrel, coloured insert."""
    c = ports.circle
    out = [geo.cylinder("rca_ring", 5.1, y - 0.2, y + 0.8, "y", m["black"], (x, z), 18, 0)]
    out.append(ports.turned("rca", [(c(4.1, 18), y + 0.5), (c(4.1, 18), y + 6.6), (c(3.8, 18), y + 7.5), (c(3.1, 18), y + 7.8)], m["nickel"], x, z, False, False))
    out.append(ports.turned("rca_insert", [(c(3.1, 18), y + 7.7), (c(1.7, 18), y + 7.7), (c(1.55, 18), y + 3)], m[colour], x, z, False, False))
    out.append(ports.plate("rca_hole", c(1.65, 12), x, z, y + 4.5, m["black"]))
    return out


def shutter(m, x, z, y):
    """Dust plug in an optical socket."""
    st = [(11.0, 10.0, 1.0, y), (11.0, 10.0, 1.0, y + 6.6), (9.0, 7.6, 1.6, y + 9.2)]
    out = [geo.box("optical", (12.2, 1.6, 13.4), (x - 0.5, y + 0.2, z - 6.7), m["black"], 0.4, 1)]
    out.append(ports.grip("optical_plug", st, m["black"], x, z))
    return out


# cut-out for the SCSI socket and the bracket in it, level: (along, across)
CUTOUT = [(24.2, 6.2), (24.2, 7.8), (33.0, 7.8), (33.0, -7.8), (24.2, -7.8), (24.2, -6.2)]
CUTOUT += [(-a, b) for a, b in CUTOUT[::-1]]
EAR = [(24.2, 5.6), (24.6, 7.0), (28.6, 7.0), (28.6, 5.2), (30.8, 5.2), (30.8, 7.0), (32.2, 7.0), (32.2, -7.0), (30.8, -7.0), (30.8, -5.2), (28.6, -5.2), (28.6, -7.0), (24.6, -7.0), (24.2, -5.6)]
EAR += [(-a, b) for a, b in EAR[::-1]]


def scsi68(m, arts, x, z, y):
    """68-way high-density SCSI socket, made level: its flat bracket lies in a cut-out of the plate; the posts stand 57 mm apart."""
    out = []
    f, o = ports.dshape(42.6, 6.4, 1.0), ports.dshape(44.6, 8.4, 1.4)
    out.append(ports.turned("scsi_shell", [(ports.dshape(47, 10.2, 1.6), y - 0.5), (ports.dshape(47, 10.2, 1.6), y + 0.3), (o, y + 0.6), (o, y + 5.0), (f, y + 5.0), (f, y + 1)], m["steel"], x, z))
    out.append(ports.plate("scsi_face", f, x, z, y + 4.4, m["print"], arts["scsi68"][0], (42.8, 6.6)))
    out.append(ports.plate("scsi_ear", EAR, x, z, y - 0.55, m["steel"]))
    c = ports.circle
    for q in (-1, 1):
        post = [(c(2.9, 16), y - 0.6), (c(2.9, 16), y + 3.6), (c(2.3, 16), y + 4.0), (c(1.3, 16), y + 4.0), (c(1.3, 16), y + 1.5)]
        out.append(ports.turned("scsi_post", post, m["steel"], x + q * 28.4, z))
        out.append(ports.plate("scsi_hole", c(1.3, 10), x + q * 28.4, z, y + 1.7, m["black"]))
    return out


# Ethernet: the opening in the zinc plate, notch to the left seen from behind (m-16, OG figure 1-2)
RJ = [(103.2, -7.7), (103.2, 7.7), (112.8, 7.7), (112.8, 5.4), (115.0, 5.4), (115.0, 4.2), (118.0, 4.2), (118.0, -4.2), (115.0, -4.2), (115.0, -5.4), (112.8, -5.4), (112.8, -7.7)]
RJ_Z = 150.0


def ethernet(m):
    body = geo.box("rj45", (18.4, 13, 18.4), (110.6, -7.6, RJ_Z - 9.2), m["black"], 0)
    geo.cut(body, [geo.prism("c", [(a, RJ_Z + b) for a, b in RJ], "y", -12.5, 4, None)], m["black"])
    out = [body]
    for i in range(8):
        out.append(geo.box("rj45_contact", (0.4, 7, 0.45), (104.6, -6.6, RJ_Z + (i - 3.5) * 1.02 - 0.2), m["gold"], 0))
    for q in (-1, 1):  # shield tongues at the ends of the opening
        out.append(geo.box("rj45_shield", (5.0, 6, 0.4), (107.4, -3.6, RJ_Z + q * 7.2 - 0.2), m["rod"], 0))
    return out


def serial(m, x, z, y):
    """DE-9 plug, made level: nine short pins whose tips stand clear of the dark floor."""
    c = ports.circle
    w, h, screws = ports.DSUB[9]
    out = [ports.dshell(m, w, h, x, z, y), ports.plate("serial_face", ports.dshape(w + 0.1, h + 0.1), x, z, y + 1.6, m["dark"])]
    for px, pz, _r in ports.rows(9):
        out.append(ports.turned("serial_pin", [(c(0.46, 5), y + 1.5), (c(0.4, 5), y + 3.9)], m["gold"], x + px, z + pz, False, True))
    return out + [ports.standoff(m, x + q * screws / 2, z, y) for q in (-1, 1)]


def ps2(m, arts, x, z, y):
    c = ports.circle
    prof = [(c(5.8, 32), y - 1), (c(5.8, 32), y + 0.3), (c(5.5, 32), y + 0.6), (c(4.8, 32), y + 0.6), (c(4.75, 32), y - 2)]
    return [ports.turned("ps2_ring", prof, m["steel"], x, z), ports.plate("ps2_face", c(4.75, 32), x, z, y - 0.8, m["print"], arts["ps2"][0], (9.6, 9.6))]


def centronics_c(m, arts, x, z, y):
    """IEEE 1284-C 36-way socket, made level."""
    out = []
    f, o = ports.dshape(27.4, 5.0, 0.8), ports.dshape(29.6, 7.0, 1.2)
    out.append(ports.turned("par_shell", [(ports.dshape(31.4, 8.6, 1.4), y), (ports.dshape(31.4, 8.6, 1.4), y + 0.6), (o, y + 0.8), (o, y + 5.0), (f, y + 5.0), (f, y + 1)], m["steel"], x, z))
    out.append(ports.plate("par_face", f, x, z, y + 3.6, m["print"], arts["par36"][0], (27.6, 5.2)))
    for q in (-1, 1):
        out.append(geo.box("par_clip", (2.6, 3.2, 9.4), (x + q * 17.2, y + 1.6, z - 4.7), m["steel"], 0.6, 1))
    return out


MODULE = (63.4, 128.2, 33.2, 360.6)  # x0, x1, z0, z1


def system_module(m, arts):
    x0, x1, z0, z1 = MODULE
    out = [sheet("system_plate", x0, x1, z0, z1, m["sheet"], arts, "zinc_a")]
    holes = [geo.prism("s", [(a, RJ_Z + b) for a, b in RJ], "y", -4, 4, None)]
    holes.append(geo.prism("s", [(113.6 + b, 195.6 + a) for a, b in CUTOUT], "y", -4, 4, None))
    holes += [geo.cylinder("s", 2.6, -4, 3, "y", None, (x, z), 14) for x, z in ((111.5, 348.6), (111.5, 336.0), (111.8, 323.6))]
    geo.cut(out[0], holes, m["dark"])
    for x, z in ((111.5, 348.6), (111.5, 336.0)):
        out += ports.jack(m, x, z, 0, 3.7, 1.75, 2.6, "nickel")
    out += ports.jack(m, 111.8, 323.6, 0, 3.7, 1.2, 1.6, "nickel")
    out.append(ports.turned("washer", [(ports.circle(4.8, 20), 0.1), (ports.circle(4.6, 20), 0.6), (ports.circle(3.6, 20), 0.6)], m["steel"], 111.8, 323.6))
    for z, a, b in ((309.4, "red", "white"), (295.4, "red", "white"), (277.6, "red", "white")):
        out += rca(m, 110.9, z, 0, a) + rca(m, 97.1, z, 0, b)
    out += shutter(m, 112.6, 256.6, 0) + shutter(m, 112.2, 242.4, 0)
    out += turned90(scsi68(m, arts, 113.6, 195.6, 0.1), 113.6, 195.6)
    out.append(geo.box("fill_scsi", (18, 1, 70), (113.6, -3.4, 160.6), m["black"], 0))
    out += ethernet(m)
    out += turned90(centronics_c(m, arts, 114.5, 115.0, 0.1), 114.5, 115.0)
    out += oct_screw(m, arts, 115.0, 135.6, 0.2, 2.9) + oct_screw(m, arts, 114.2, 95.0, 0.2, 1.7)
    for x in (112.4, 98.2):
        out += ps2(m, arts, x, 85.4, 1.0)
    for x in (113.0, 94.1):
        out += turned90(serial(m, x, 56.6, 0.1), x, 56.6)
    # handle
    hx = 93.0
    h = handle([(hx, -2, 233.0), (hx, 17, 236.5), (hx, 33, 231), (hx, 39.5, 219), (hx, 40, 206), (hx, 40, 176), (hx, 39.5, 166), (hx, 32, 155.5), (hx, 16, 153.5), (hx, -2, 157)], 4.7, m["black"])
    out.append(h)
    for x, z, r in ((104.6, 302.4, 2.8), (104.8, 269.6, 2.8), (66.9, 357.0, 3.0), (66.6, 36.4, 3.0), (105.2, 81.2, 1.8)):
        out += oct_screw(m, arts, x, z, 0.1, r)
    # signs
    for name, h_, x, z in (("mic", 6.2, 102.9, 348.4), ("spk", 7.0, 100.0, 336.2), ("slash", 5.4, 94.2, 336.2), ("head", 7.4, 87.6, 336.4),
                           ("dc", 3.9, 99.4, 323.6), ("t_10VDC 0.5A", 2.2, 85.0, 323.4), ("t_IN", 2.2, 119.6, 309.0), ("t_R", 3.0, 119.4, 302.4),
                           ("t_OUT", 2.2, 120.3, 295.4), ("in", 5.4, 85.6, 308.8), ("t_L", 3.0, 87.2, 302.0), ("t_LINE", 2.2, 78.4, 302.0), ("out", 5.4, 85.0, 295.0),
                           ("lan", 5.6, 95.2, 150.0), ("t_COAXIAL", 2.0, 102.2, 285.8), ("in2", 5.4, 119.2, 278.4), ("out", 5.4, 84.0, 278.0), ("t_DIGITAL", 2.2, 74.8, 278.0),
                           ("t_IN", 2.0, 110.2, 269.8), ("t_OUT", 2.0, 96.6, 269.8), ("t_IN", 2.9, 101.8, 257.4), ("adat", 5.4, 98.6, 249.8), ("t_OUT", 2.9, 98.8, 242.6),
                           ("scsi", 6.5, 101.6, 189.4), ("par", 4.0, 104.8, 113.8), ("tri", 2.2, 88.3, 85.5), ("kbd", 2.7, 82.7, 85.5), ("tri", 2.2, 75.7, 85.5), ("mouse", 5.4, 71.6, 86.0),
                           ("n2", 4.6, 121.4, 56.6), ("n1", 4.6, 83.2, 56.6)):  # fmt: skip
        out.append(say(m, arts, name, h_ + 0.0, x, z, 0.55))
    b = [(118.6, 336.6), (122.8, 336.6), (122.8, 323.6), (118.6, 323.6)]
    for p, q in zip(b, b[1:], strict=False):
        out.append(geo.box("d_line", (max(abs(p[0] - q[0]), 0.35), 0.1, max(abs(p[1] - q[1]), 0.35)), ((p[0] + q[0]) / 2, 0.55, min(p[1], q[1]) - 0.17), m["black"], 0))
    # latches, one at each end
    top = _round([(-10.0, 7.0, 6), (-3, 10.8, 6), (6.4, 10.2, 5), (8.6, 2.0, 4), (7.0, -9.0, 5), (4.6, -16.0, 2.5), (-5.0, -16.4, 2.5), (-9.0, -5.0, 6)], 3)
    low = _round([(-9.0, 13.6, 2), (4.6, 13.6, 2), (8.8, 4.0, 5), (9.4, -7.2, 6), (0, -10.4, 6), (-9.0, -8.2, 4)], 3)
    out += latch(m, arts, 126.0, 376.6, top)
    out += latch(m, arts, 126.4, 17.4, low, (-1.0, 20.5, 11.5, 17))
    out.append(geo.cylinder("latch_rod", 2.2, 36, 356, "z", m["steel"], (131.6, -3.5), 8))
    return out


def handle(pts, r, mat, n=14):
    ob = geo.tube("handle", pts, r, mat, n, 3)
    geo.shade(ob, math.radians(70))
    return ob


def sheet(name, x0, x1, z0, z1, mat, arts=None, tone=None, y=0.0, t=1.0, flange=10.0):
    """Zinc-coated plate with its folded edges forward."""
    ob = geo.box(name, (x1 - x0, t, z1 - z0), ((x0 + x1) / 2, y - t / 2, z0), mat, 0.4, 1)
    parts = [ob]
    for x in (x0 + 0.5, x1 - 0.5):
        parts.append(geo.box(name, (1.0, flange, z1 - z0 - 1), (x, y - flange / 2 - 0.3, z0 + 0.5), mat, 0))
    return geo.join(parts, name)


# --- XIO module ------------------------------------------------------------


def d13w3(m, arts, x, z, y):
    """13W3: the 25-way shell with three coaxial contacts."""
    return ports.dsub(m, arts, 25, x, z, y, "13w3")


def xio_module(m, arts):
    """Four option slots in two columns: a graphics board on the left (seen from behind), blanks on the right."""
    out = [sheet("xio_plate_a", -101.0, -78.2, 33.0, 361.6, m["gilt"], arts)]
    for z0, z1 in ((33.0, 196.2), (197.4, 361.6)):
        out.append(sheet("xio_blank", -128.2, -105.4, z0, z1, m["gilt"], arts))
        out.append(geo.box("xio_fold", (22.6, 1.4, 1.4), (-116.8, 0.5, z1 - 1.5), m["steel"], 0.5, 1))
    out += turned90(d13w3(m, arts, -87.5, 277.6, 0.1), -87.5, 277.6)
    out += turned90(ports.dsub(m, arts, 9, -87.4, 221.4, 0.1, "db9f"), -87.4, 221.4)
    for z in (326.4, 174.4):  # dished holes for the board's compression screws
        c = ports.circle
        out.append(ports.turned("dish", [(c(6.0, 18), 0.1), (c(5.4, 18), 0.8), (c(4.2, 18), 0.6), (c(2.6, 18), 0.25)], m["steel"], -87.2, z))
        out.append(ports.plate("dish_hole", geo.rrect(2.9, 4.6, 1.4, 3), -87.2, z, 0.3, m["black"]))
    out += oct_screw(m, arts, -86.2, 45.2, 0.1, 2.9)
    for x, z in ((-112.4, 323.0), (-112.4, 229.0), (-112.2, 158.6), (-111.5, 71.9)):
        out += oct_screw(m, arts, x, z, 0.1, 2.9)
    for x, z, r in ((-122.0, 349.0, 1.3), (-122.8, 203.8, 1.3), (-122.6, 211.0, 0.6), (-123.0, 191.0, 0.6), (-122.9, 178.6, 1.4), (-121.9, 51.5, 1.4), (-122.2, 38.9, 0.6)):
        out.append(ports.plate("pinhole", ports.circle(r, 10), x, z, 0.12, m["black"]))
    out.append(say(m, arts, "crt", 4.6, -89.6, 311.0))
    out.append(say(m, arts, "stereo", 4.4, -84.9, 241.0))
    # the rod between the columns, and the two latches it joins
    out.append(geo.box("xio_rod", (2.6, 5.0, 352), (-103.2, -2.0, 24), m["rod"], 0.6, 1))
    out.append(geo.box("fill_xio", (4.2, 1, 328), (-103.2, -7.0, 33), m["black"], 0))
    out.append(geo.box("xio_strap", (2.4, 15, 26), (-102.8, 7.4, 336), m["steel"], 0.8, 1))
    out.append(geo.box("xio_strap", (2.4, 15, 30), (-103.8, 7.4, 26), m["steel"], 0.8, 1))
    up = _round([(12.4, 9.4, 3), (-2, 11.4, 6), (-15, 8.6, 9), (-19.0, -3, 8), (-19.2, -13.4, 4), (0, -14.4, 10), (13.0, -13.6, 3.5)], 3)
    dn = _round([(19.6, 13.2, 4), (0, 14.4, 8), (-13.0, 12.6, 4), (-13.6, 0, 6), (-11.8, -9.4, 4), (0, -11.4, 8), (14.0, -7.0, 10), (18.8, 2.0, 6)], 3)
    out += latch(m, arts, -95.6, 378.6, up)
    out += latch(m, arts, -114.6, 13.6, dn, (4.0, 23.5, 19, 20))
    return out


# --- PCI blank and power supply --------------------------------------------


def pci_blank(m, arts):
    x0, x1, z0, z1 = -70.6, 57.4, 167.0, 231.0
    p = [(x0, z0 + 2), (x0 + 6, z0 + 2), (x0 + 6, z0), (x0 + 18, z0), (x0 + 18, z0 + 2.4), (x1 - 18, z0 + 2.4), (x1 - 18, z0), (x1 - 6, z0), (x1 - 6, z0 + 2), (x1, z0 + 2)]
    p += [(x1, z1 - 8), (x1 - 1.0, z1 - 8), (x1 - 1.0, 247), (x1 - 3.6, 251.6), (x1 - 8.4, 251.6), (x1 - 11.4, 247), (x1 - 11.4, z1 - 5), (x1 - 13.4, z1 - 5), (x1 - 13.4, z1)]
    p += [(x0 + 15.6, z1), (x0 + 15.6, z1 - 5), (x0 + 13.6, z1 - 5), (x0 + 13.6, 247), (x0 + 10.6, 251.6), (x0 + 5.0, 251.6), (x0 + 2.0, 247), (x0 + 2.0, z1 - 8), (x0, z1 - 8)]
    out = [geo.prism("pci_plate", p, "y", 3.2, 4.2, m["gilt"], 0.2, 1)]
    for x, z in ((51.2, 245.2), (-62.2, 245.2)):
        out += oct_screw(m, arts, x, z, 4.2, 3.4)
    for x in (33.0, -45.0):
        out.append(ports.turned("pci_dimple", [(ports.circle(1.7, 14), 4.25), (ports.circle(1.5, 14), 4.6), (ports.circle(0.8, 14), 4.7)], m["gilt"], x, 184.0, False, True))
    out.append(geo.box("fill_pci", (126, 1, 62), (-6.6, -5, 166), m["black"], 0))
    return out


PSU = (-72.0, 59.0, 37.0, 157.4, 38.0)
FAN = (-6.6, 99.2)


def supply(m, arts):
    """Power supply: a box 38 mm proud with its fan, wire guard, bent rod handle and the mains inlet underneath."""
    x0, x1, z0, z1, d = PSU
    sm = m["gilt"]
    face = geo.box("psu_face", (x1 - x0, 1.2, z1 - z0), ((x0 + x1) / 2, d - 0.6, z0), sm, 0.5, 1)
    cx, cz = FAN
    # the sheet leaves a ring and four spokes: four openings with cut corners
    q = [(-35, 54.5, 3), (32, 54.5, 3), (51, 45, 3), (24, 26), (10, 32), (-9, 32), (-20, 30)]
    for a in range(4):
        t = math.radians(90 * a)
        pts = [(cx - u * math.cos(t) - v * math.sin(t), cz - u * math.sin(t) + v * math.cos(t)) for u, v in _round(q, 2)]
        geo.cut(face, [geo.prism("s", pts, "y", d - 6, d + 6, None)], sm)
    out = [face]
    out.append(geo.box("psu_top", (x1 - x0 - 1.0, d + 4, 1.2), ((x0 + x1) / 2, (d - 4) / 2 - 0.4, z1 - 1.2), sm, 0.4, 1))
    for x in (x0 + 0.6, x1 - 0.6):
        out.append(geo.box("psu_side", (1.2, d + 4, z1 - z0 - 1.4), (x, (d - 4) / 2 - 0.4, z0), sm, 0.4, 1))
    out.append(geo.box("psu_lip", (130, 1.2, 5), (-6.6, -0.4, 157.6), m["steel"], 0.4, 1))
    out.append(geo.box("fill_supply", (x1 - x0 - 3, 1, z1 - z0 - 3), ((x0 + x1) / 2, d - 21, z0 + 1), m["black"], 0))
    out.append(geo.loft("fan_ring", [geo.xz(ports.circle(r, 32, cx, cz), y) for r, y in ((57, d - 1.4), (54.5, d - 1.4), (54.5, d - 20))], m["fan"], False, False))
    out += fan(m, cx, cz, 53, d - 3, 23, 7)
    for i in range(8):
        out.append(ring("psu_guard", 7.6 + 7.28 * i, d + 4.6, 0.95, m["steel"], cx, cz, (18, 22, 28, 32, 38, 42, 46, 50)[i], 4))
    for q in (-1, 1):  # two bent wires behind the rings, each from corner screw to corner screw past the middle (m-13)
        pts = [(-52.5, 1.6, 50.5), (-49.0, 1.8, 47.0), (-45.5, 2.9, 41.5), (-30, 2.9, 25.5), (-13.5, 2.9, 8.8), (-6.5, 2.9, 3.6)]
        pts = [*pts, (0, 2.9, 2.2), *((-a, b, c) for a, b, c in pts[::-1])]
        wire = geo.tube("psu_guard", [(cx + a, d + b, cz + q * c) for a, b, c in pts], 0.95, m["steel"], 5, 2)
        geo.shade(wire, math.radians(80))
        out.append(wire)
    for sx, sz in ((-1, 1), (1, -1)):
        out += oct_screw(m, arts, cx + sx * 52.5, cz + sz * 52.5, d + 1.4, 3.5)
    # handle: from the upper left screw to the lower right one, as seen from behind
    a, b = (cx + 52.5, cz + 52.5), (cx - 52.5, cz - 52.5)
    pts = [(a[0], d + 1, a[1]), (a[0], d + 16, a[1]), (a[0] - 1.0, d + 27, a[1] - 1.5), (a[0] - 8, d + 34, a[1] - 9), (a[0] - 18, d + 35, a[1] - 19)]
    pts += [(b[0] + 22, d + 35, b[1] + 22), (b[0] + 8, d + 35, b[1] + 8.5), (b[0] + 1.5, d + 31.5, b[1] + 1.5), (b[0], d + 23, b[1]), (b[0], d + 1, b[1])]
    out.append(handle(pts, 3.6, m["black"], 14))
    for x, z in (a, b):
        out.append(ports.turned("psu_eye", [(ports.circle(5.0, 16), d + 0.2), (ports.circle(5.0, 16), d + 2.2), (ports.circle(3.4, 16), d + 2.6)], m["steel"], x, z, False, True))
    for x in (70.5, -83.4):
        out += thumb(m, arts, x, 21.6)
    out += inlet(m, -6.6, 21.5)
    return out


def thumb(m, arts, x, z):
    """Knurled captive thumbscrew."""
    n = 28

    def star(r, d):
        return [(r - (d if i % 2 else 0)) * 1.0 for i in range(n)]

    def loop(r, d, y):
        q = star(r, d)
        return geo.xz([(x + q[i] * math.cos(2 * math.pi * i / n), z + q[i] * math.sin(2 * math.pi * i / n)) for i in range(n)], y)

    ob = geo.loft("thumbscrew", [loop(7.2, 0, 1.2), loop(7.2, 0.45, 1.8), loop(7.2, 0.45, 11.6), loop(6.6, 0, 12.4), loop(5.0, 0, 12.4), loop(4.8, 0, 11.6)], m["steel"], False, True)
    tab = geo.box("thumb_tab", (14, 1.2, 17), (x - math.copysign(5.5, x), 1.0, z - 8.5), m["gilt"], 0.4, 1)
    return [tab, ob, geo.decal("d_cross", 6.0, 6.0, (x, 11.72, z), *OUT, m["decal"], arts["cross"][0])]


def inlet(m, x, z):
    """IEC C14 under the supply, earth pin down (OG figure 1-2)."""
    o, i = ports.iec_outline(28.0, 21.0, 5.0), ports.iec_outline(24.6, 17.4, 4.2)
    c = [(o, -0.8), (o, 0.9), (i, 0.9), (i, -16.0)]
    out = [ports.turned("inlet", c, m["black"], x, z, False, True)]
    return out + ports.blades(m, x, z, -1.0)
