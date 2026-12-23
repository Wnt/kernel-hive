"""Cords of the FM TOWNS desk set: keyboard, mouse, picture and mains, every one with its plug in the socket.

World frame of the desk set. `tower`, `mon`, `keys` and `mouse` are where fmtowns.py puts the local frames.
"""

import math

import geo
import ports

from machines import fmtowns_input as inp
from machines import fmtowns_monitor as mo
from machines import fmtowns_rear as rear
from machines.fmtowns_tower import D


def din_plug(m, x, y, z):
    """Right-angled keyboard plug in the front socket (y is the tower's face); its cord leaves to the left, as in the photos of a set."""
    st = lambda r, q: geo.xz(ports.circle(r, 16, x, z), q)  # noqa: E731
    nose = geo.loft("dinnose", [st(4.6, y + 1.6), st(4.6, y - 1.4)], m["steel"], False, False)
    head = geo.loft("dinhead", [st(5.0, y - 1.0), st(6.0, y - 1.4), st(6.0, y - 15), st(5.2, y - 17.4), st(3.4, y - 18.6)], m["dark"])
    arm = [(5.4, 5), (5.4, 17), (4.6, 17.6)]
    rib = [(4.1 - 0.12 * i - (0.6 if i % 2 else 0), 18 + 1.5 * i + (0.7 if i % 2 else 0)) for i in range(8)]
    lay = geo.loft("dinarm", [geo.yz(ports.circle(r, 14, y - 11.4, z), x - q) for r, q in arm + rib], m["dark"])
    geo.shade(lay, math.radians(30))
    return [nose, head, lay], (x - 27, y - 11.4, z)


def pad_plug(m, x, y, z):
    """Mouse plug: steel shell of a nine-way connector and a flat grey grip with ribbed sides."""
    lp = lambda w, h, r, q: geo.xz(geo.rrect(w, h, r, 3, x, z), y - q)  # noqa: E731
    shell = geo.loft("padshell", [geo.xz(ports.at(ports.dshape(17.6, 9.0), x, z), y - q) for q in (-7, 7.4)], m["steel"])
    grip = geo.loft("padgrip", [lp(20.5, 11.6, 2.4, 6.4), lp(21.4, 12.4, 2.6, 7.2), lp(21.4, 12.4, 2.6, 41), lp(18.4, 11.6, 4, 43.4)], m["mouseplug"])
    out = [shell, grip]
    for i in range(9):
        out.append(geo.box("padrib", (7.4, 0.8, 0.5), (x, y - 17 - 1.7 * i, z + 6.05), m["groove"], 0))
    for q in (11.5, 37):
        out.append(geo.box("padhole", (2.2, 2.2, 0.3), (x, y - q, z + 6.1), m["black"], 0))
    neck = []
    for i in range(5):
        r = 6.2 - 0.45 * i
        neck += [(r, 43 + 2.6 * i), (r, 44.6 + 2.6 * i), (r - 0.9, 44.8 + 2.6 * i), (r - 0.9, 45.5 + 2.6 * i)]
    boot = geo.loft("padneck", [geo.xz(ports.circle(r, 12, x, z), y - q) for r, q in neck], m["mouseplug"])
    geo.shade(boot, math.radians(30))
    return [*out, boot], (x, y - 56, z)


def video_plug(m, x, y, z, up):
    """Fifteen-way plug with thumbscrews; `up` when it stands on end as on the tower."""
    parts = ports.dsub_plug(m, 0, 0, 0, 38, 15.5, 30, "black", 33.32, 7.6, 3.2, 8)
    return [geo.move(o, (x, y, z), (0, 90 if up else 0, 0)) for o in parts], (x, y + 45, z)


def mains_plug(m, x, y, z):
    """Monitor's plug in the tower's outlet: flat pins and an earth pin, seated."""
    st = [(25, 25, 4, y + 0.3), (25, 25, 4, y + 14), (21, 20, 5, y + 17), (13, 14, 6, y + 28), *ports.relief(10.6, y + 28.2, y + 44, 3, 8.4)]
    return [ports.grip("mplug", st, m["black"], x, z)], (x, y + 44, z)


def loose_plug(m, x, y):
    """Mains plug of the tower lying on the desk, pins backwards: no wall is modelled."""
    z = 12.6
    st = [(13, 13, 6, y), (21, 18, 5, y + 10), (25, 24, 4, y + 13), (25, 24, 4, y + 27)]
    out = [ports.grip("wplug", [*ports.relief(9.4, y - 16, y, 3, 11.4)[:12], *st], m["black"], x, z)]
    for s in (-1, 1):
        out.append(geo.box("wpin", (1.5, 17, 6.3), (x + s * 6.3, y + 35, z + 0.4), m["steel"], 0.3, 1))
    out.append(geo.cylinder("wpin", 2.4, y + 27, y + 46, "y", m["steel"], (x, z - 6.4), 10))
    return out, (x, y - 16, z)


def coil(a, b, r, turns, mat, sides=8):
    """Tightly wound cord between two points along x: slanted ribs, two rings a turn."""
    rings = []
    for i in range(2 * turns + 1):
        x = a[0] + (b[0] - a[0]) * i / (2 * turns)
        q = r - 2.0 * (i % 2)
        rings.append([(x + 1.6 * math.cos(2 * math.pi * j / sides), a[1] + q * math.sin(2 * math.pi * j / sides), a[2] - 0.1 + q * math.cos(2 * math.pi * j / sides)) for j in range(sides)])
    ob = geo.loft("coil", [[geo.Vector(p) for p in ring] for ring in rings], mat)
    geo.shade(ob, math.radians(50))
    return ob


def cables(m, arts, tower, mon, keys, mouse):
    tx, ty, tz = tower
    k = m["black"]
    out = []
    # keyboard: straight out of the rear, a coil behind the case, then into the socket at the tower's lower left
    plug, (px, py, pz) = din_plug(m, tx - 55.2, ty - 0.2, tz + 14.3)
    kx, ky = keys[0] + inp.X(inp.CORD_U), keys[1]
    r, lane, z = 6.2, ky + 13, 8.4
    a, b = (kx - 24, lane, z), (kx - 210, lane, z)
    out += [*plug, geo.cylinder("kbgland", 4.4, ky - 1, ky + 5, "y", m["dark"], (kx, 11.6), 12)]
    out.append(geo.tube("kcord", [(kx, ky + 1, 11.6), (kx, ky + 7, 11.0), (kx - 5, lane - 0.5, 6.6), (a[0] + 5, lane + 4, 4.6), (a[0], a[1] + r, a[2])], 2.2, k, 7, 5))
    out.append(coil(a, b, r + 1.6, 58, k, 7))
    out.append(geo.tube("kcord", [(b[0], b[1] + r, b[2]), (b[0] - 8, lane + 7, 5), (b[0] - 14, lane + 17, 3.4), (b[0], lane + 28, 2.6), (b[0] + 40, lane + 34, 2.6), (px - 22, py - 4, 7), (px - 9, py, pz - 1.5), (px - 1, py, pz), (px + 4, py, pz)], 2.2, k, 7, 5))
    # mouse: into the right one of the two pad sockets
    plug, (qx, qy, qz) = pad_plug(m, tx + 46.8, ty + 8.4, tz + 15.3)
    out += plug
    t = math.radians(inp.MOUSE_TURN)
    nose = lambda d, zz: (mouse[0] - d * math.sin(t), mouse[1] + d * math.cos(t), zz)  # noqa: E731
    g = m["mouseplug"]
    out.append(geo.tube("mcord", [nose(54, 10.4), nose(60, 10.2), nose(74, 5), nose(96, 2.7), (qx + 100, qy + 6, 2.7), (qx + 126, qy + 44, 2.7), (qx + 100, qy + 70, 2.7),
                                  (qx + 64, qy + 46, 2.7), (qx + 34, qy - 4, 2.7), (qx + 12, qy - 24, 4), (qx + 1, qy - 16, 9), (qx, qy - 3, qz), (qx, qy + 3, qz)], 2.5, g, 7, 5))  # fmt: skip
    # picture: display socket to the RGB socket of the tower
    vx, vz = mo.VIDEO
    p1, e1 = video_plug(m, mon[0] + vx, mon[1] + mo.D - 7.4, mon[2] + vz, False)
    u, uz = rear.RGB
    p2, e2 = video_plug(m, tx - u, ty + rear.ZINC, tz + uz, True)
    back = max(e1[1], e2[1])
    out += p1 + p2
    out.append(geo.tube("video", [(e1[0], e1[1] - 2, e1[2]), (e1[0], e1[1] + 9, e1[2] - 1), (e1[0] + 5, e1[1] + 34, e1[2] - 34), (e1[0] + 22, back + 52, 22), (e1[0] + 60, back + 62, 4.2), (e2[0] - 87, back + 64, 4.2), (e2[0] - 47, back + 65, 12.4),
                                  (e2[0] - 14, back + 58, 34), (e2[0] - 2, back + 50, e2[2] * 0.55), (e2[0], e2[1] + 26, e2[2] - 26), (e2[0], e2[1] + 7, e2[2] - 1), (e2[0], e2[1] - 2, e2[2])], 3.8, k, 7, 4))  # fmt: skip
    # mains: the display's fixed cord goes to the outlet of the tower, the tower's own cord ends in a plug on the desk
    p, e = mains_plug(m, tx - rear.OUTLET[0], ty + D - 3.4, tz + rear.OUTLET[1])
    out += p
    cx, cz = mon[0] + mo.CORD[0], mon[2] + mo.CORD[1]
    y1 = mon[1] + mo.D + 24
    out.append(geo.tube("mains", [(cx, y1 - 2, cz), (cx, y1 + 8, cz - 1), (cx + 3, y1 + 28, cz - 26), (cx + 14, y1 + 40, cz * 0.4), (cx + 36, y1 + 44, 8), (cx + 74, y1 + 42, 4), (20, y1 + 40, 4), (e[0] - 60, y1 + 38, 4),
                                  (e[0] - 14, e[1] + 40, 6), (e[0] - 1, e[1] + 16, 16), (e[0], e[1] + 4, e[2] - 0.6), (e[0], e[1] - 2, e[2])], 3.7, k, 6, 4))  # fmt: skip
    p, w = loose_plug(m, tx + 6, ty + D + 236)
    out += p
    gx, gy, gz = tx + rear.CORD[0], ty + D + 25, tz + rear.CORD[1]
    out.append(geo.tube("mains", [(gx, gy - 2, gz), (gx, gy + 7, gz - 1), (gx + 3, gy + 26, 14.5), (gx + 6, gy + 42, 11.8), (gx + 6, gy + 66, 4), (gx - 2, gy + 118, 4), (w[0], w[1] - 34, 5), (w[0], w[1] - 5, w[2] - 0.6), (w[0], w[1] + 2, w[2])], 3.7, k, 6, 4))
    return out
