"""Rear of the IBM PS/ValuePoint 6384: zinc sheet, power supply face, card slots, type label, connectors.

`u` runs from the left edge as seen from behind and `z` up from the desk, both as measured in the rectified
photo; the frame's x is 202 - u. Sources: valuepoint.sources.md.
"""

import math

import geo
import ports
from commodore import plate

from machines.valuepoint_case import D, FACE, H, W

RIGHT, UP = (-1, 0, 0), (0, 0, 1)
FAN = (65.5, 45.6)  # middle of the fan grille
SLOTS = (113.8, 93.5, 73.2, 52.9)  # heights of the four card slots
PORTZ = 14.8
BACK = FACE - 1.7  # plane of the connector shield


def X(u):
    return W / 2 - u


def quad(name, u0, u1, z0, z1, y0, y1, mat=None, r=0.0):
    pts = geo.rrect(u1 - u0, z1 - z0, max(r, 0.01), 3 if r else 0, X((u0 + u1) / 2), (z0 + z1) / 2) if r else [
        (X(u0), z0), (X(u1), z0), (X(u1), z1), (X(u0), z1)]  # fmt: skip
    return geo.prism(name, pts, "y", y0, y1, mat)


def poly(name, pts, y0, y1, mat=None):
    return geo.prism(name, [(X(u), z) for u, z in pts], "y", y0, y1, mat)


def disc(name, u, z, r, y0, y1, mat=None, n=20, b=0.0):
    return geo.cylinder(name, r, y0, y1, "y", mat, (X(u), z), n, b)


def hexscrew(m, u, z, turn, y=FACE):
    """Black hex head with a cross recess and its collar."""
    x = X(u)
    out = [disc("collar", u, z, 4.3, y - 0.2, y + 0.9, m["black"], 16), geo.cylinder("hexhead", 3.6, y, y + 4.0, "y", m["black"], (x, z), 6)]
    for a in (0, 90):
        out.append(geo.move(geo.box("slit", (4.2, 0.2, 0.9), (x, y + 4.02, z - 0.45), m["void"], 0), (0, 0, 0), (0, a, 0), (x, 0, z)))
    for ob in out[1:]:
        geo.move(ob, (0, 0, 0), (0, turn, 0), (x, 0, z))
    return out


def arc_slot(r0, r1, a0, a1, y0, y1, rc=1.0):
    """Cutter: ring segment round the fan with rounded corners; angles as seen from behind, degrees."""
    n = max(3, round((a1 - a0) / 6))
    c0, c1 = math.degrees(rc / r0), math.degrees(rc / r1)
    q = 0.29  # one point more on each corner
    pts = [(r1 - rc, a0), (r1 - q * rc, a0 + q * c1)] + [(r1, a0 + c1 + (a1 - a0 - 2 * c1) * i / n) for i in range(n + 1)] + [(r1 - q * rc, a1 - q * c1), (r1 - rc, a1), (r0 + rc, a1), (r0 + q * rc, a1 - q * c0)]
    pts += [(r0, a1 - c0 - (a1 - a0 - 2 * c0) * i / n) for i in range(n + 1)] + [(r0 + q * rc, a0 + q * c0), (r0 + rc, a0)]
    return poly("s", [(FAN[0] + r * math.cos(math.radians(a)), FAN[1] + r * math.sin(math.radians(a))) for r, a in pts], y0, y1)


def supply(m, arts):
    """Bright plate of the power supply: fan grille, mains outlet, voltage selector, mains inlet."""
    y0, y1 = FACE - 0.9, FACE + 0.35
    out = []
    outline = [(18.4, 26), (29.5, 14.2), (42, 14.2), (48.6, 7.2), (80.5, 7.2), (87, 13.2), (151.5, 13.2), (156.6, 18), (156.6, 75.4), (149.6, 82.3), (26.4, 82.3), (18.4, 74.6)]
    pl_ = poly("psuplate", outline, y0, y1, m["bright"])
    cuts = []
    # spokes (their middle directions) and half widths, off the straight photo
    spokes = (56.0, 151.0, 237.0, 329.0)
    for r0, r1, hw in ((16.2, 21.0, 1.6), (23.9, 28.8, 1.55), (32.0, 36.7, 1.55)):
        for i, s in enumerate(spokes):
            e = spokes[(i + 1) % 4] + (360 if i == 3 else 0)
            d = math.degrees(hw / ((r0 + r1) / 2))
            cuts.append(arc_slot(r0, r1, s + d, e - d, y0 - 2, y1 + 2))
    for a, b in ((28.5, 62), (121, 151), (208, 231), (311, 332)):
        cuts.append(arc_slot(41.4, 45.8, a, b, y0 - 2, y1 + 2))
    cuts.append(quad("s", 117.5, 145.7, 13.8, 74.5, y0 - 2, y1 + 2))  # the three mains parts sit in one opening
    geo.cut(pl_, cuts, m["bright"])
    out.append(pl_)
    out.append(quad("fill_fan", 24, 106, 9, 82, FACE - 16, FACE - 15, m["void"]))
    for i in range(7):  # the fan itself, just visible
        a = math.radians(51.4 * i)
        c, s = math.cos(a), math.sin(a)
        p = [(15, -2), (36, -9), (37, 5), (15, 6)]
        q = [(FAN[0] + r * c - t * s, FAN[1] + r * s + t * c) for r, t in p]
        out.append(poly("blade_fan", q, FACE - 9.45, FACE - 9.4, m["dark"]))
    for u in (28, 99.5):
        out += [dome(m, u, 82.4, 3.0, y1, 1.4), cross(m, arts, u, 82.4, 3.4, y1 + 1.46)]
    out.append(geo.decal("d_rating", 37, 4, (X(134), y1 + 0.06, 80.3), RIGHT, UP, m["decal"], arts["vp_rating"][0]))
    out += sockets(m, arts, y1)
    return out


def dome(m, u, z, r, y, h, n=10):
    """Rounded screw head."""
    s = [(ports.circle(r, n), y - 0.2), (ports.circle(r, n), y + h * 0.5), (ports.circle(r * 0.75, n), y + h * 0.92), (ports.circle(r * 0.4, n), y + h)]
    return ports.turned("tinscrew", s, m["steel"], X(u), z, False, True)


def cross(m, arts, u, z, s, y):
    return geo.decal("d_cross", s, s, (X(u), y, z), RIGHT, UP, m["decal"], arts["cross"][0])


def flange(u, z, w, h, flat, ear):
    """Six-sided flange with rounded ears: w over the ears, h high, `flat` the length of its level sides."""
    p = [(-flat / 2, -h / 2), (flat / 2, -h / 2), (w / 2, -ear), (w / 2, ear), (flat / 2, h / 2), (-flat / 2, h / 2), (-w / 2, ear), (-w / 2, -ear)]
    return [(u + a, z + b) for a, b in ports.rounded(p, 3.2, 3)]


def shifted(pts, u, z):
    return [(u + a, z + b) for a, b in pts]


def sockets(m, arts, y):
    """C13 outlet above, selector in the middle, C14 inlet below: one black moulding with raised rims."""
    out, u = [], 131.6
    zo, zi, zs = 62.2, 23.8, 43.6
    # outlet: well for the plug's shroud, tongue with three slots; the cut corners point down
    f = poly("outlet", flange(u, zo, 50.4, 28.4, 29, 5.4), y - 0.4, y + 2.6, m["black"])
    geo.bevel(f, 0.7, 1)
    well = poly("outbox", shifted(ports.iec_outline(32.4, 24.6, 6.4), u, zo), y - 18, y + 1.8, m["black"])
    geo.cut(f, [poly("s", shifted(ports.iec_outline(30.2, 22.6, 6), u, zo), y - 9, y + 9)])
    geo.cut(well, [poly("s", shifted(ports.iec_outline(30.2, 22.6, 6), u, zo), y - 14, y + 9)], m["void"])
    tongue = poly("tongue", shifted(ports.iec_outline(23.2, 15.6, 4.2), u, zo), y - 15, y + 1.7, m["socket"])
    geo.cut(tongue, [quad("s", u + a - 1.3, u + a + 1.3, zo + b - 2.8, zo + b + 2.8, y - 8, y + 9) for a, b in ((-7, 2), (7, 2), (0, -2.4))], m["void"])
    out += [f, well, tongue]
    # inlet
    f = poly("inlet", flange(u, zi, 50.4, 25.4, 27, 5.0), y - 0.4, y + 2.6, m["black"])
    geo.bevel(f, 0.7, 1)
    rim = poly("inrim", shifted(ports.iec_outline(30.4, 23.4, 5.2, 3.4), u, zi), y - 18, y + 4.6, m["black"])
    geo.bevel(rim, 0.6, 1, 50)
    hole = shifted(ports.iec_outline(24.6, 16.8, 4.6, 1.4), u, zi)
    geo.cut(f, [poly("s", shifted(ports.iec_outline(28, 21, 4.8), u, zi), y - 9, y + 9)])
    geo.cut(rim, [poly("s", hole, y - 11, y + 9)], m["void"])
    out += [f, rim]
    for a, b in ((-7, 2), (7, 2), (0, -2)):
        out.append(quad("blade", u + a - 1, u + a + 1, zi + b - 2, zi + b + 2, y - 12, y + 0.6, m["steel"]))
    # selector between them
    out.append(quad("selbox", u - 13.4, u + 13.4, zs - 7.4, zs + 7.4, y - 12, y - 1.2, m["black"]))
    fr = quad("selframe", u - 13.6, u + 13.6, zs - 7.6, zs + 7.6, y - 0.4, y + 1.6, m["black"], 0.8)
    geo.cut(fr, [quad("s", u - 7.4, u + 7.6, zs - 3.4, zs + 3.4, y - 3, y + 9)], m["void"])
    out += [fr, quad("selector", u - 6.8, u + 7.0, zs - 2.9, zs + 2.9, y - 1.4, y + 0.5, m["red"], 0.4)]
    for a in (-4.4, -1.9, 0.4):
        out.append(quad("selrib", u + a - 0.45, u + a + 0.45, zs - 2.8, zs + 2.8, y + 0.4, y + 1.0, m["red"]))
    out.append(geo.decal("d_115", 2.9, 5.6, (X(u + 4.0), y + 0.56, zs), RIGHT, UP, m["decal"], arts["vp_115"][0]))
    for du, z, h in ((-20.4, zo, 2.6), (20.6, zo, 2.6), (-20.4, zi, 2.6), (20.6, zi, 2.6), (-16.8, zs, 0), (18.2, zs, 0)):
        out += [disc("tinscrew", u + du, z, 3.5, y + h - 0.2, y + h + 0.5, m["steel"], 14), dome(m, u + du, z, 2.7, y + h, 1.7), cross(m, arts, u + du, z, 3.6, y + h + 1.76)]
    return out


def slots(m):
    """Card slots with their blank covers: one beside the supply, four in the riser's frame."""
    out = []
    # riser frame: set back behind the opening, bent flange on its right
    y = FACE - 9
    fr = quad("slotframe", 262, 372, 36, 128, y - 1, y, m["bright"])
    geo.cut(fr, [quad("s", 267.4, 363.6, z - 5.9, z + 5.9, y - 4, y + 4) for z in SLOTS], m["bright"])
    out.append(fr)
    for z in SLOTS:
        out.append(quad("blankslot", 265.6, 366, z - 8.8, z + 8.8, y - 2.2, y - 1.2, m["blankm"]))
        out.append(quad("tab", 363.8, 368.6, z + 5.2, z + 9.4, y - 0.1, y + 1.0, m["blankm"], 0.8))
        out.append(geo.cylinder("tabscrew", 2.3, X(368.4), X(364.0), "x", m["black"], (y + 3.6, z + 8.0), 10))
    out.append(quad("slotwall", 264.2, 265.0, 36, 126, y, FACE - 0.6, m["zinc"]))
    out.append(quad("slotwall", 367.4, 368.2, 34, 126, y, FACE - 0.4, m["zinc"]))
    out.append(quad("slotlip", 365.6, 368.2, 34, 125, FACE - 1.0, FACE + 0.1, m["zinc"], 0.8))
    out.append(quad("slotroof", 264, 368, 126, 126.8, y, FACE - 0.6, m["zinc"]))
    ledge = geo.prism("slotsill", [(y, 41), (FACE - 1.5, 36.4), (FACE - 1.5, 35.4), (y, 40)], "x", X(367), X(264.6), m["zinc"])
    out.append(ledge)
    # single slot
    y = FACE - 12
    fr = quad("slotframe", 153, 262, 98, 130, y - 1, y, m["bright"])
    geo.cut(fr, [quad("s", 158.4, 250.5, 112.2, 123.4, y - 4, y + 4)], m["bright"])
    out += [fr, quad("blankslot", 157, 253, 109, 126, y - 2.2, y - 1.2, m["blankm"]), quad("tab", 247.6, 253.6, 111, 121, y - 0.1, y + 1.0, m["blankm"], 1.0)]
    out.append(quad("slotroof", 156, 258, 127, 127.8, y, FACE - 0.6, m["zinc"]))
    out += [geo.cylinder("tabscrew", 2.3, X(256.6), X(252.4), "x", m["black"], (y + 3.6, 107), 10)]
    # the rolled lip under the single opening
    q = [(FACE - 1.0, 91.2), (FACE + 0.2, 91.2), (FACE + 0.6, 94), (FACE + 0.4, 97), (FACE - 1.0, 99.6), (FACE - 4, 101.4), (y, 102.0), (y, 100.8), (FACE - 4.4, 100.2), (FACE - 1.9, 98.8), (FACE - 0.8, 96.6)]
    lip = geo.prism("rolledlip", q, "x", X(254.4), X(160), m["zinc"])
    geo.shade(lip, math.radians(40))
    out.append(lip)
    return out


def panel(m):
    """The zinc sheet with every opening cut through."""
    ob = poly("rearpanel", [(2.4, 2.6), (W - 2.4, 2.6), (W - 2.4, H - 4.6), (W - 9, H - 2.4), (9, H - 2.4), (2.4, H - 4.6)], FACE - 1.0, FACE, m["zinc"])
    holes = [poly("s", [(20.4, 27), (30.4, 16.2), (43, 15.6), (49.4, 8.2), (79.8, 8.2), (86.4, 14.8), (110, 15.2), (110, 81.2), (28, 81.2), (20.4, 74)], FACE - 9, FACE + 9), quad("s", 113, 150, 15, 77, FACE - 9, FACE + 9),
             poly("s", [(156, 92), (156, 126), (157, 127.4), (158.6, 127.4), (159.6, 125.6), (255, 125.6), (256, 127.4), (257.4, 127.4), (258.4, 126), (258.4, 92), (257, 91), (255.4, 92), (255.4, 101), (159, 101), (159, 92), (157.5, 91)],
                  FACE - 9, FACE + 9),
             quad("s", 264.8, 366.4, 35.6, 126, FACE - 9, FACE + 9), quad("s", 198.6, 387.0, 6.4, 23.4, FACE - 9, FACE + 9, None, 0.8)]  # fmt: skip
    for u, z in ((171.5, 134.5), (249.5, 134.5), (279.5, 134.5), (353.5, 134.5), (377.5, 110), (377, 50)):
        holes.append(disc("s", u, z, 1.6, FACE - 9, FACE + 9, None, 12))
    holes.append(quad("s", 8.6, 10.2, 77.4, 88, FACE - 9, FACE + 9))
    geo.cut(ob, holes, m["zinc"])
    out = [ob]
    for u in (58, 76):  # half punched discs with a slot
        out += [disc("knockgap", u, 120.6, 5.4, FACE - 0.4, FACE + 0.05, m["blankz"], 16), disc("knock", u, 120.6, 4.9, FACE - 0.4, FACE + 0.5, m["zinc"], 16),
                quad("slit", u - 3, u + 3, 119.6, 121.8, FACE + 0.3, FACE + 0.56, m["void"], 1.0)]  # fmt: skip
    for u, w in ((2.2, 5.6), (W - 7.8, 5.6)):  # the cover's lower hooks at both corners
        out.append(quad("hook", u, u + w, 3.4, 15, FACE - 1.0, FACE + 0.3, m["zinc"], 0.4))
    for u, z, t in ((17.8, 83.6, 10), (156.8, 83.4, 25), (17.8, 18.6, 40), (131.4, 5.8, 5)):
        out += hexscrew(m, u, z, t)
    # dark sheets: nothing of the hollow case shows through the holes
    out.append(quad("fill_rear", 4, W - 4, 4, H - 4, FACE - 24, FACE - 23, m["void"]))
    return out


PORTS = {"kbd": 207.2, "mouse": 225.6, "b": 250.4, "a": 282.8, "lpt": 327.4, "vga": 373.4}


def connectors(m, arts):
    """The row of connectors on its bright shield, the printed strip over it."""
    out, y, z = [], BACK, PORTZ
    out.append(quad("shield", 197.6, 388, 5.4, 24.4, y - 0.9, y, m["tin"]))
    out.append(quad("striprim", 197.6, 388.4, 23.5, 34.7, FACE, FACE + 0.3, m["plate"], 0.4))
    out.append(plate(m, arts, "vp_ports", 190, 10.8, (X(293), FACE + 0.36, 29.1), RIGHT, UP))
    for n in ("kbd", "mouse"):  # black round sockets with a thin steel shell inside
        x = X(PORTS[n])
        ring = [(ports.circle(r, 26), yy) for r, yy in ((7.0, y - 1), (7.0, y + 2.0), (6.6, y + 2.5), (5.4, y + 2.5), (5.4, y))]
        out.append(ports.turned("mdring", ring, m["black"], x, z))
        shell = [(ports.circle(r, 26), yy) for r, yy in ((5.4, y + 2.1), (5.0, y + 2.1), (5.0, y))]
        out.append(ports.turned("mdshell", shell, m["tin"], x, z))
        out.append(ports.plate("mdface", ports.circle(5.02, 26), x, z, y + 0.12, m["plate"], arts["vp_md6"][0], (10, 10)))
    p = {"print": m["plate"], **m}
    for n in ("a", "b"):
        out += ports.dsub(p, arts, 9, X(PORTS[n]), z, y, male=True)
    out += ports.dsub(p, arts, 25, X(PORTS["lpt"]), z, y, "vp_db25")
    out += ports.dsub(p, arts, 15, X(PORTS["vga"]), z, y, "vp_hd15", size=(16.9, 8.3, 24.99))
    return out


def label(m, arts):
    return [plate(m, arts, "vp_type", 97, 50.5, (X(210.5), FACE + 0.12, 64.9), RIGHT, UP)]


def rear(m, arts):
    return panel(m) + supply(m, arts) + slots(m) + connectors(m, arts) + label(m, arts)


__all__ = ["BACK", "D", "FACE", "PORTS", "PORTZ", "X", "rear"]
