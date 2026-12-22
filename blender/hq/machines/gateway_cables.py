"""Leads of the Gateway 2000 desk set: keyboard, mouse and the display's captive video cable, with their plugs at the tower.
Desk frame, millimetres. Sources: gateway.sources.md.
"""

import geo
import ports

from machines import gateway_kbd as kbd
from machines import gateway_monitor as mon
from machines import gateway_mouse as mouse
from machines import gateway_rear as rear


def path(pts, per=20, tol=0.22):
    """Smooth centripetal curve through pts, then only the points it needs: many in the bends, few on the straights."""
    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    fine = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        t0 = 0.0
        t1 = t0 + (b - a).length ** 0.5
        t2 = t1 + (c - b).length ** 0.5
        t3 = t2 + (d - c).length ** 0.5
        for s in range(per):
            t = t1 + (t2 - t1) * s / per
            q = [a * ((t1 - t) / (t1 - t0)) + b * ((t - t0) / (t1 - t0)), b * ((t2 - t) / (t2 - t1)) + c * ((t - t1) / (t2 - t1)), c * ((t3 - t) / (t3 - t2)) + d * ((t - t2) / (t3 - t2))]
            u = q[0] * ((t2 - t) / (t2 - t0)) + q[1] * ((t - t0) / (t2 - t0))
            v = q[1] * ((t3 - t) / (t3 - t1)) + q[2] * ((t - t1) / (t3 - t1))
            fine.append(u * ((t2 - t) / (t2 - t1)) + v * ((t - t1) / (t2 - t1)))
    fine.append(p[-2])

    def thin(lo, hi):
        a, d = fine[lo], (fine[hi] - fine[lo]).normalized()
        far, at = 0.0, 0
        for i in range(lo + 1, hi):
            e = fine[i] - a
            e = (e - d * e.dot(d)).length
            if e > far:
                far, at = e, i
        return [*thin(lo, at), *thin(at, hi)] if far > tol else [fine[lo]]

    return [*thin(0, len(fine) - 1), fine[-1]]


def lead(name, pts, rad, mat, n, tol=0.27):
    return geo.tube(name, path(pts, 20, tol), rad, mat, n, 1)


def vga_plug(m, x, y, z):
    """Moulded plug of the display's cable: a block with cross ribs, two thumbscrews."""
    s = [(31, 14.6, 1.6, 5.6)]
    for i in range(4):
        d = 13.0 + 4.6 * i
        s += [(32, 15.6, 1.6, d), (30.4, 14.0, 1.2, d + 0.5), (30.4, 14.0, 1.2, d + 1.7), (32, 15.6, 1.6, d + 2.1)]
    s += [(32, 15.6, 1.6, 34), (30, 13.6, 2.4, 35.4)]
    out = [ports.grip("vhood", [(w, h, r, y + d) for w, h, r, d in s], m["hood"], x, z), ports.grip("vrelief", ports.relief(11, y + 35, y + 50, 3, 9.2), m["hood"], x, z)]
    for q in (-1, 1):
        out.append(geo.cylinder("vthumb", 2.7, y + 6, y + 11, "y", m["hood"], (x + q * 12.5, z), 12, 0))
    return out


def mouse_plug(m, x, y, z):
    """Round barrel with a groove, as on the Mouse 2.0."""
    r = [(4.6, 0.0), (5.3, 0.1), (5.3, 7.4), (4.9, 7.6), (4.9, 8.4), (6.3, 8.6), (6.5, 9.4), (6.5, 25), (5.6, 27.4), (3.6, 29), (2.6, 31)]
    b = ports.turned("mplug", [(ports.circle(a, 16), y + d) for a, d in r], m["mcord"], x, z, False, True)
    geo.shade(b, 0.6)
    return [b, ports.turned("mdtip", [(ports.circle(4.6, 14), y - 1.0), (ports.circle(4.6, 14), y + 0.4)], m["steel"], x, z)]


def drop(x, y, z, side=-1, far=0.0):
    """A lead leaving a plug at (x, y, z): out, over in one bend, down and away over the desk; from the desk upwards."""
    f = far
    return [(x + side * 78, y + 28 + f, 0), (x + side * 40, y + 36 + f, 3), (x + side * 16, y + 38 + f, 18), (x + side * 6, y + 38 + f, 48), (x + side * 1, y + 37 + f, z * 0.55 + 10),
            (x, y + 34 + f * 0.8, z - 34), (x, y + 24 + f * 0.6, z - 11), (x, y + 10, z - 1.2), (x, y, z)]


def cables(m, tower, screen, keys, mice):
    tx, ty = tower[0], tower[1]
    y = ty + rear.TRAY + 0.8 + 0.9
    # keyboard: round the left of the display and along the back of the desk
    kx, ky, kz = kbd.cord_start()
    kx, ky = kx + keys[0], ky + keys[1]
    px, qx, pz = tx + rear.X(31.9), tx + rear.X(46.9), rear.T(160.1)
    out = ports.minidin_plug(m, px, pz, y, "orange", 24)

    def desk(pts, r):
        return [(a, b, max(c + r + 0.1, r + 0.1)) for a, b, c in pts]

    d = drop(px, y + 33, pz, -1, 6)
    out.append(lead("kcord", [(kx, ky - 4, kz), (kx, ky + 7, kz - 0.6), (kx - 4, ky + 16, kz - 4), (kx - 16, ky + 23, 4.4), (kx - 40, ky + 26, 2.7), (kx - 72, ky + 34, 2.7), (kx - 98, ky + 62, 2.7), (-258, 0, 2.7), (-257, 110, 2.7),
                              (-240, 200, 2.7), (-190, 256, 2.7), (-100, 280, 2.7), (60, 286, 2.7), (200, 280, 2.7), *desk(d[:3], 2.6), *d[3:]], 2.6, m["cord"], 8))  # fmt: skip
    # mouse: between display and tower
    out += mouse_plug(m, qx, y, pz)
    a = mouse.CORD
    sx, sy = a[0] + mice[0], a[1] + mice[1]
    d = drop(qx, y + 30, pz, -1, 0)
    out.append(lead("mcord", [(sx, sy - 2, a[2]), (sx, sy + 7, a[2] - 0.5), (sx - 3, sy + 17, a[2] - 4), (sx - 14, sy + 30, 2.2), (214, -178, 2.2), (184, -110, 2.2), (174, 0, 2.2), (178, 130, 2.2), (198, 215, 2.2), (236, 254, 2.2),
                              *desk(d[:3], 2.1), *d[3:]], 2.1, m["mcord"], 8))  # fmt: skip
    # display: captive cable, its ferrite barrel close to the plug
    ex, ey, ez = (p + q for p, q in zip(mon.EXIT, screen, strict=True))
    vx, vz = tx + rear.X(rear.VGA_U), rear.T(rear.SLOT0 + rear.PITCH * rear.VGA_SLOT)
    vy = ty + rear.TRAY + 0.4
    out += vga_plug(m, vx, vy, vz)
    e = vy + 49
    out.append(lead("vcable", [(ex, ey - 3, ez), (ex, ey + 9, ez - 0.6), (ex, ey + 22, ez - 7), (ex + 1, ey + 30, ez - 24), (ex + 4, ey + 36, 38), (ex + 14, ey + 42, 13), (ex + 40, ey + 46, 4.4), (ex + 110, ey + 50, 4.4),
                               (vx - 150, e + 26, 4.4), (vx - 70, e + 38, 4.4), (vx - 26, e + 38, 7), (vx - 7, e + 34, 24), (vx, e + 31, vz - 68), (vx, e + 31, vz - 36), (vx, e + 24, vz - 17), (vx, e + 11, vz - 4), (vx, e, vz)], 4.1, m["cable"], 10))  # fmt: skip
    out.append(geo.tube("ferrite", [(vx, e + 31, vz - 68), (vx, e + 31, vz - 52), (vx, e + 31, vz - 36)], 9.0, m["cable"], 18, 1))
    return out
