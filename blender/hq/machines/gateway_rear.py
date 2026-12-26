"""Rear of the P5-133 tower. Positions are the ones read off the rectified photograph: `X(u)` from u mm to the right of the
left edge as seen from behind, `T(d)` from d mm below the top. Sources: gateway.sources.md.
"""

import math

import geo
import ports
from commodore import plate

from machines import gateway_case as case

T, D = case.T, case.D
FACE = D - 1.2  # painted rear sheet
PSU = FACE - 1.4  # power supply's own plate
TRAY = FACE - 9.0  # floor of the sunken field with the slots
R, U = (-1, 0, 0), (0, 0, 1)
SLOT0, PITCH = 281.9, 20.32


def X(u):
    return 89.0 - u


def rect(u0, u1, d0, d1, r, y, seg=3):
    return geo.xz(geo.rrect(u1 - u0, d1 - d0, r, seg, X((u0 + u1) / 2), T((d0 + d1) / 2)), y)


def hole(u, d, r, y0=-6, y1=6, n=16):
    return geo.cylinder("s", r, FACE + y0, FACE + y1, "y", None, (X(u), T(d)), n)


def sheet(m):
    """Rear wall with the openings for the supply, the slots and the ports."""
    c = m["paint"]
    ob = geo.box("rear", (175.6, 1.0, 430.2), (0, FACE - 0.5, case.FOOT + 1.4), c, 0)
    geo.cut(ob, [geo.loft("s", [rect(20, 155.8, 20, 87.7, 5, y) for y in (FACE - 6, FACE + 6)], None)], c)
    arc = [(X(112.7 + 38 * math.sin(a)), T(53.85 - 40.2 * math.cos(a))) for a in [2 * math.pi * i / 72 for i in range(72)]]
    arc = [(x, min(T(13.7), max(T(94), z))) for x, z in arc]
    geo.cut(ob, [geo.prism("s", [(X(112.7) + (x - X(112.7)), z) for x, z in arc if abs(x - X(112.7)) < 21.4], "y", FACE - 6, FACE + 6, None)], c)
    geo.cut(ob, [geo.loft("s", [rect(21.4, 128.3, 114, 415, 5, y) for y in (FACE - 6, FACE + 6)], None)], c)
    lip = [rect(21.4, 128.3, 114, 415, 5, FACE), rect(22.0, 127.7, 114.6, 414.4, 4.6, TRAY), rect(20.4, 129.3, 113, 416, 5, TRAY), rect(20.4, 129.3, 113, 416, 5, FACE - 0.9)]
    wall = geo.loft("traywall", lip, c, False, False, True)  # a closed ring: the full bake turns an open strip inside out
    geo.shade(wall, math.radians(30))
    floor = geo.box("trayfloor", (107, 1, 302), (X(74.85), TRAY - 0.5, T(415.4)), c, 0)
    cuts = [geo.box("s", (100.4, 6, 11.4), (X(77), TRAY, T(SLOT0 + PITCH * i) - 5.7), None, 0) for i in range(7)]
    cuts.append(geo.box("s", (101, 6, 152), (X(73.3), TRAY, T(268)), None, 0))
    geo.cut(floor, cuts, c)
    out = [ob, wall, floor]
    for i in range(7):  # pressed ribs of the bars between the slots
        out.append(geo.box("rib", (97, 1.1, 2.2), (X(76), TRAY + 0.1, T(SLOT0 + PITCH * (i - 0.5)) - 1.1), c, 0.5, 1))
    for u, d in ((42.8, 103.5), (103.1, 103.5), (8.7, 135.5), (136.8, 136.5), (136.6, 196), (8.9, 219.7), (8.7, 309.3), (8.3, 394.4), (136.5, 269.2), (136.5, 416.3)):
        ring = [(ports.circle(3.5, 14), FACE - 0.1), (ports.circle(3.2, 14), FACE + 0.7), (ports.circle(1.5, 14), FACE + 0.8), (ports.circle(1.2, 14), FACE + 0.1)]
        t = ports.turned("eyelet", ring, c, X(u), T(d))
        geo.shade(t, math.radians(40))
        out += [t, geo.cylinder("eyehole", 1.25, FACE - 0.4, FACE + 0.25, "y", m["void"], (X(u), T(d)), 10)]
    rect_, _ = m["arts"]["perf"]
    out.append(geo.decal("d_perf", 214, 24, (X(152.95), FACE + 0.06, T(310.6)), (0, 0, -1), (-1, 0, 0), m["decal"], rect_))
    return out


def hexscrew(m, arts, u, d, y=None):
    x, z, y = X(u), T(d), FACE if y is None else y
    h = [(ports.circle(4.4, 18), y), (ports.circle(4.4, 18), y + 0.8)]
    out = [ports.turned("washer", h, m["steel"], x, z, False, True)]
    a, b = ports.circle(3.7, 6), ports.circle(3.2, 6)
    out.append(ports.turned("hexhead", [(a, y + 0.7), (a, y + 2.8), (b, y + 3.2)], m["steel"], x, z, False, True))
    out.append(geo.decal("d_cross", 4.4, 4.4, (x, y + 3.26, z), R, U, m["decal"], arts["cross"][0]))
    return out


def supply(m, arts):
    """The power supply's plate behind its opening: inlet, voltage switch, 42 slots."""
    p = geo.box("psu", (140, 1, 84), (X(88), PSU - 0.5, T(95.8)), m["psu"], 0)
    bars = []
    for i in range(14):
        for d0, d1 in ((23.9, 40.6), (46.7, 63.6), (69.9, 86.6)):
            bars.append(geo.prism("s", geo.rrect(2.9, d1 - d0, 0.95, 1, X(80.3 + 5.27 * i), T((d0 + d1) / 2)), "y", PSU - 4, PSU + 3, None))
    geo.cut(p, bars, m["void"])
    x, z = X(47.4), T(33.6)
    geo.cut(p, [geo.box("s", (25.6, 8, 20.6), (x, PSU, z - 10.3), None, 0), geo.box("s", (15, 8, 7), (X(47.6), PSU, T(51.8) - 3.5), None, 0)], m["void"])
    out = [p]
    # lozenge flange: two ears round the screws, joined to the block in the middle
    right = [(13.2, -10.9), *((20.2 + 4.7 * math.cos(a), 4.7 * math.sin(a)) for a in (-1.0, -0.35, 0.35, 1.0)), (13.2, 10.9)]
    pts = right + [(-px, -pz) for px, pz in right]
    body = geo.prism("inlet", [(x + a, z + b) for a, b in pts], "y", PSU - 16, PSU + 2.6, m["socket"], 0.5, 1)
    geo.cut(body, [geo.prism("s", [(x + a, z + b) for a, b in ports.iec_outline(24.8, 17.4, 5.0)], "y", PSU - 14, PSU + 5, None)], m["black"])
    out += [body, *ports.blades(m, x, z, PSU + 3.6)]
    for u in (27.3, 67.5):
        out += ports.screw(m, arts, X(u), z, PSU + 2.5, 2.4, 0.9)
    for u in (30.4, 64.5):
        out += ports.screw(m, arts, X(u), T(52), PSU, 2.7, 0.8)
    xs, zs = X(47.65), T(51.8)
    fr = geo.box("vframe", (16.1, 3, 8.0), (xs, PSU, zs - 4), m["socket"], 0.4, 1)
    geo.cut(fr, [geo.box("s", (13.4, 4, 6.4), (xs, PSU + 2, zs - 3.2), None, 0)], m["void"])
    out += [fr, geo.box("vslide", (13.0, 1.6, 6.0), (xs, PSU + 0.6, zs - 3), m["red"], 0.2, 1), geo.box("vslide", (4.6, 1.8, 5.2), (xs + 3.0, PSU + 1.6, zs - 2.6), m["red"], 0.3, 1)]
    rect_, asp = arts["t_115"]
    out.append(geo.decal("d_115", 3.0 * asp, 3.0, (xs - 3.0, PSU + 1.46, zs), (0, 0, -1), (-1, 0, 0), m["decal"], rect_))
    out.append(plate(m, arts, "volt", 19.3, 7.3, (X(46.6), PSU + 0.06, T(60.7)), R, U))
    for u, d in ((45.4, 17), (159.1, 28.1), (158.9, 91.9), (20.9, 90.9)):
        out += hexscrew(m, arts, u, d)
    return out


def upright(parts, x, z):
    """Connectors are built lying down round the origin; here the D-subs stand on end, the longer row to the right."""
    return [geo.move(p, (x, 0, z), (0, -90, 0)) for p in parts]


def io(m, arts):
    """The board's own ports in their bright spring shield, and the blank plate beside it."""
    y = TRAY + 0.8
    st = m["shield"]
    a = geo.box("ioport", (35.4, 0.6, 153.4), (X(39.8), y - 0.6, T(268.2)), st, 0)
    geo.cut(a, [geo.cylinder("s", 5.6, y - 4, y + 4, "y", None, (X(u), T(160.1)), 24) for u in (31.9, 46.9)], m["dark"])
    b = geo.box("ioblank", (66.8, 0.6, 153.8), (X(91.1), y - 0.9, T(268.4)), st, 0)
    out = [a, b, geo.box("iostep", (0.5, 0.5, 153), (X(57.7), y - 0.3, T(268.2)), m["dark"], 0)]
    for d in (122.1, 138.1, 162.9, 187.5, 212.1, 236.9, 252.9):
        out.append(geo.box("tabslot", (4.2, 0.2, 7.0), (X(66.8), y - 0.55, T(d) - 3.5), m["dark"], 0))
        out.append(geo.box("tab", (3.0, 1.0, 6.2), (X(67.1), y - 0.3, T(d) - 3.1), st, 0.2, 1))
    for u in (31.6, 49.8):
        out += upright(ports.dsub(m, arts, 9, 0, 0, y, None, True), X(u), T(136.4))
        out.append(geo.box("cutline", (11.6, 0.15, 31.6), (X(u), y - 0.02, T(136.4) - 15.8), m["dark"], 0))
        out.append(geo.box("cutfill", (11.1, 0.25, 31.1), (X(u), y - 0.02, T(136.4) - 15.55), st, 0))
    out += upright(ports.dsub(m, arts, 25, 0, 0, y, "db25", False), X(49.8), T(197.1))
    out.append(geo.box("cutline", (11.6, 0.15, 53.6), (X(49.8), y - 0.02, T(197.1) - 26.8), m["dark"], 0))
    out.append(geo.box("cutfill", (11.1, 0.25, 53.1), (X(49.8), y - 0.02, T(197.1) - 26.55), st, 0))
    for u in (31.9, 46.9):
        out += ports.minidin(m, arts, X(u), T(160.1), y, "minidin", 4.4, 0.9)
        for q in (45, 135) if u < 40 else (225, 315):  # spring fingers on the outer side of the socket
            f = geo.box("finger", (1.2, 0.3, 2.6), (0, y, 5.9), m["dark"], 0)
            out.append(geo.move(f, (X(u), 0, T(160.1)), (0, q, 0)))
    for d in (152.6, 166.4):  # two more spring tabs between the round sockets
        out += [geo.box("tabslot", (3.6, 0.2, 3.4), (X(39.4), y - 0.05, T(d) - 1.7), m["dark"], 0), geo.box("tab", (2.2, 0.5, 2.9), (X(39.4), y + 0.05, T(d) - 1.2), st, 0)]
    for n, u, d, w, right, up in (("i_com", 40.6, 129.4, 8.0, (0, 0, 1), (1, 0, 0)), ("i_mouse", 55.4, 161.2, 3.6, R, U), ("i_keys", 31.7, 171.6, 9.0, (0, 0, -1), (-1, 0, 0)),
                                  ("i_print", 39.6, 174.0, 8.4, (0, 0, -1), (-1, 0, 0)), ("t_B", 38.6, 136.9, 1.8, (0, 0, -1), (-1, 0, 0)), ("t_A", 42.8, 136.9, 1.8, (0, 0, -1), (-1, 0, 0))):  # fmt: skip
        rect_, asp = arts[n]
        out.append(geo.decal("d_" + n, w, w / asp, (X(u), y + 0.05, T(d)), right, up, m["decal"], rect_))
    return out


VGA_U, VGA_SLOT = 57.3, 2


def slots(m, arts):
    out, y = [], TRAY + 0.4
    for i in range(7):
        d = SLOT0 + PITCH * i
        z = T(d)
        c = geo.box("bracket", (100.6, 1.0, 10.9), (X(77), y - 0.5, z - 5.45), m["shield"], 0)
        out.append(c)
        if i == VGA_SLOT:
            geo.cut(c, [geo.cylinder("s", 5.75, y - 4, y + 4, "y", None, (X(84.7), z), 24)], m["dark"])
        if i == 1:
            line = geo.loft("oval", [rect(35.4, 119.6, d - 4.5, d + 4.5, 4.4, y + e) for e in (0.0, 0.5)] + [rect(36.4, 118.6, d - 3.7, d + 3.7, 3.6, y + 0.5)], m["shield"], False, True)
            geo.shade(line, math.radians(20))
            out.append(line)
        elif i == VGA_SLOT:
            x = X(VGA_U)
            out += ports.dsub(m, arts, 15, x, z, y, "vga", False, True, 1, (16.3, 7.8, 24.99))
            sv = ports.minidin(m, arts, X(84.7), z, y, "svideo", 4.7, 1.0)
            out += [*sv, geo.box("blanked", (6, 0.3, 7), (X(74.7), y, z - 3.5), m["shield"], 0.1, 1)]
            rca = [(ports.circle(4.6, 18), y), (ports.circle(4.6, 18), y + 1.2), (ports.circle(4.1, 18), y + 1.4), (ports.circle(4.1, 18), y + 8.6), (ports.circle(3.7, 18), y + 9), (ports.circle(3.1, 18), y + 9)]
            o = ports.turned("rca", rca, m["steel"], X(109.6), z)
            geo.shade(o, math.radians(30))
            core = ports.turned("rcacore", [(ports.circle(3.2, 18), y + 8.6), (ports.circle(1.5, 18), y + 8.6), (ports.circle(1.5, 18), y + 2)], m["yellow"], X(109.6), z)
            out += [o, core, geo.cylinder("rcahole", 1.55, y + 1, y + 3, "y", m["black"], (X(109.6), z), 12)]
            for n, u in (("t_svid", 91.4), ("t_comp", 116.0)):
                rect_, asp = arts[n]
                out.append(geo.decal("d_" + n, 8.6, 8.6 / asp, (X(u), y + 0.05, z), (0, 0, -1), (-1, 0, 0), m["decal"], rect_))
        else:
            for s in (-1, 1):
                out.append(geo.box("brib", (79, 0.6, 0.9), (X(75.2), y - 0.05, z + s * 4.2 - 0.45), m["shield"], 0))
        out.append(geo.cylinder("bscrew", 1.7, X(127.6), X(124.4), "x", m["steel"], (y + 4.2, z + 8.2), 8))
    return out


def labels(m, arts):
    y = FACE + 0.05
    cw = ((0, 0, -1), (-1, 0, 0))  # turned a quarter: read with the head to the right
    out = [plate(m, arts, "lot", 64, 15.4, (X(12.1), y, T(55)), *cw), plate(m, arts, "ce", 19, 12.8, (X(32), y, T(97.6)), *cw),
           plate(m, arts, "type", 100.7, 23.5, (X(154.35), y, T(146.9)), *cw)]  # fmt: skip
    for n, u, d in (("net", 15.4, 307), ("mon", 132.8, 325.5), ("joy", 15.4, 387)):
        out.append(plate(m, arts, n, 6.4, 19, (X(u), y, T(d)), R, U))
    return out


def cover_screws(m, arts):
    out = []
    for u, d in ((149.1, 7.0), (50.8, 427.6)):
        out += hexscrew(m, arts, u, d, D)
    return out


def flange_holes(m):
    """Threaded eyelets that show through the cover's flange, without screws in the reference unit."""
    out = []
    for u, d in ((44.2, 6.7), (171.9, 44.8), (171.3, 216.4), (171.3, 387.7), (148.5, 426.4)):
        ring = [(ports.circle(4.1, 16), D + 0.05), (ports.circle(3.7, 16), D + 0.35), (ports.circle(1.9, 16), D + 0.35), (ports.circle(1.6, 16), D + 0.1)]
        out.append(ports.turned("feye", ring, m["shield"], X(u), T(d)))
        out.append(geo.cylinder("feyehole", 1.7, D - 0.4, D + 0.2, "y", m["void"], (X(u), T(d)), 12))
    for u, d in ((39.2, 425.0), (102.4, 424.6)):
        out.append(geo.cylinder("notcheye", 1.5, FACE - 0.2, FACE + 0.2, "y", m["void"], (X(u), T(d)), 12))
    return out


def panel(m, arts):
    m = {**m, "arts": arts}
    return [*sheet(m), *supply(m, arts), *io(m, arts), *slots(m, arts), *labels(m, arts)]
