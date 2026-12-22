"""What is behind the rear door of the KS10: the Massbus transition plate with the console socket,
the 861C power control, and the console (CTY) cable. Cabinet frame as in ks10_case.py; the parts
are drawn as seen from behind (x to the right there), then turned round by `turned`."""

import math

import geo
from machines import ks10_sheet as sh
from machines.ks10_case import RACK_BACK
from parts import mark

PLATE_Y, PLATE_X, PLATE_Z = 480.0, -54.0, 1228.0  # face and middle of the transition plate; height from C2 and C6
CTL_Y, CTL_X, CTL_Z = 732.0, -56.0, 233.0
STEP = 30.0  # how far the 861C's box stands out of its mounting ears
CTY = (34.3 - 241.3, 19.5 - 35.0 - 0.0)  # middle of the CTY socket from the plate's middle, rear view
KLINIK = (CTY[0], 18.3)
MASSBUS = (("LP", 125.3), ("TAPE", 262.8), ("DISK", 401.9))


def turned(parts, x, y, z):
    for p in parts:
        geo.move(p, (x, y, z), (0, 0, 180))
    return parts


def dee(w, h, y, cx, cz, r=1.8):
    """D outline, the wide side up."""
    t = h / 2 * math.tan(math.radians(10))
    q = [(-w / 2 + t, -h / 2), (w / 2 - t, -h / 2), (w / 2 + t, h / 2), (-w / 2 - t, h / 2)]
    out = []
    for i, p in enumerate(q):
        p, a, b = geo.Vector(p), geo.Vector(q[i - 1]), geo.Vector(q[(i + 1) % 4])
        u, v = (a - p).normalized(), (b - p).normalized()
        out += [p + u * r, p + (u + v) * r * 0.3, p + v * r]
    return [geo.Vector((cx + p.x, y, cz + p.y)) for p in out]


def dsub(m, arts, x, z):
    """25-way socket: plated flange, shell, 25 holes, two hexagon posts 47.04 mm apart."""
    s = m["steel"]
    parts = [geo.prism("dflange", geo.rrect(53, 12.5, 2, 2, x, z), "y", -1.2, 0.2, s),
             geo.loft("dshell", [dee(38.6, 8.4, -1, x, z), dee(38.6, 8.4, -6, x, z), dee(37.8, 7.6, -6, x, z), dee(37.8, 7.6, -5.4, x, z)], s, cap0=False),
             mark(m, arts, "dface", 7.4, (x, -5.5, z))]  # fmt: skip
    for q in (-23.52, 23.52):
        parts.append(sh.rod("jackpost", 2.7, -6.4, -1, x + q, z, m["gold"], 6, 0.3))
        parts.append(sh.rod("jackhole", 1.3, -6.46, -6, x + q, z, m["black"], 8))
    return parts


def zif(m, arts, x, z):
    """Zero-insertion-force Massbus connector on its 108 x 35 mm mounting plate."""
    k = m["char"]
    parts = [geo.prism("zifplate", geo.rrect(108, 35, 2.5, 2, x, z), "y", -4, 0, k, 0.5, 1),
             sh.box("zifbody", x - 40, x + 27, -14, -3.9, z - 14.5, z + 14.5, k, 0.8, 1),
             mark(m, arts, "zif", 26, (x - 7, -14.15, z))]  # fmt: skip
    for i in range(3):  # toothed cam housing at the right end
        parts.append(geo.prism("tooth", [(x + 27, z - 13.5 + 9 * i), (x + 35, z - 13.5 + 9 * i), (x + 29.5, z - 9 + 9 * i), (x + 35, z - 4.5 + 9 * i),
                                         (x + 27, z - 4.5 + 9 * i)], "y", -13, -3.9, k))  # fmt: skip
    for a in (-47.9, 47.9):
        for b in (-11.5, 11.5):
            parts.append(sh.rod("screw", 3.4, -6, -4, x + a, z + b, m["steel"], 8, 0.7))
    return parts


def transition(m, arts):
    k = m["char"]
    plate = sh.box("transition", -241.3, 241.3, 0, 2, -35, 35, k)
    geo.cut(plate, [sh.box("c", x - 21, x + 21, -4, 6, z - 6, z + 6, None) for x, z in (CTY, KLINIK)])
    parts = [plate, sh.box("tlip", -241.3, 241.3, 0, 26, 34, 35.5, k), sh.box("tlip", -241.3, 241.3, 0, 26, -35.5, -34, k)]
    for x0, x1 in ((-241.3, -239.3), (239.3, 241.3)):
        # arm towards the viewer: full height at the plate, a sloping gusset, then a low bar to the rear post
        far = PLATE_Y - RACK_BACK
        parts.append(geo.prism("arm", [(0, 35), (0, -35), (far + 3, -35), (far + 3, -6), (-92, -6), (-14, 35)], "x", x0, x1, k))
        s = 1 if x0 < 0 else -1  # its end turned over in front of the post, held by one screw
        a, b = sorted((x0, x0 - s * 26))
        parts.append(sh.box("tab", a, b, far + 2.2, far + 4.2, -35, -6, k))
        parts.append(sh.rod("screw", 5.5, far - 3, far, x0 - s * 15, -20, m["steel"], 14, 1.0))
    parts += dsub(m, arts, *CTY) + dsub(m, arts, *KLINIK)
    for n, x in MASSBUS:
        parts += zif(m, arts, x - 241.3, 7.2)
        parts.append(mark(m, arts, "t_" + n, 4.6, (x - 241.3 - 4, -0.15, -15.6)))
    parts.append(mark(m, arts, "t_KLINIK", 4.6, (KLINIK[0], -0.15, 28.6)))
    parts.append(mark(m, arts, "t_CTY", 4.6, (CTY[0], -0.15, 0.6)))
    return turned(parts, PLATE_X, PLATE_Y, PLATE_Z)


def control(m, arts):
    """861C: 482.6 x 133 mm, 12 outlets, three remote sockets, switch, breaker, two lamps."""
    s, k = m["steel"], m["black"]
    parts = [sh.box("ctlface", -222, 222, 0, 2, -65, 65, s), sh.box("ctlbox", -220.5, 220.5, 2, 190, -64.5, 64.5, m["dark"]),
             *(sh.box("ctlside", *sorted((q * 220.5, q * 222)), 2, STEP + 2, -65, 65, s) for q in (-1, 1))]
    for a in (-1, 1):
        x0, x1 = sorted((a * 222, a * 241.3))
        parts.append(sh.box("ear", x0, x1, STEP, STEP + 2, -66.5, 66.5, s))
        for z in (-31.8, 31.8):
            parts.append(sh.rod("screw", 5, STEP - 3, STEP, a * 233, z, s, 14, 0.8))
    parts.append(mark(m, arts, "strip861", 19, (0, -0.15, 54)))
    for i, x in enumerate((-194, -155, -116, -77.5, 161, 200)):
        for z in (21, -19.5):
            pts = [(x + px, z + max(-14.3, min(14.3, pz))) for px, pz in ((17 * math.cos(q), 17 * math.sin(q)) for q in (math.tau * j / 28 for j in range(28)))]
            parts.append(geo.prism("outlet", pts, "y", -2.4, 0.4, m["face"]))
            up = 1 if i in (1, 3, 4) else -1
            parts.append(mark(m, arts, "outlet", 28.5, (x, -2.55, z), (up, 0, 0), (0, 0, up)))
        parts.append(sh.rod("screw", 2.8, -1.4, 0, x, -41, s, 8, 0.5))
    for x in (-136, 180):
        parts.append(mark(m, arts, "noload", 4, (x, -0.15, 0.8)))
    for x in (22, 87, 107):  # three-way remote sockets
        parts.append(sh.box("remote", x - 4, x + 4, -7, 0, 15, 36, m["nylon"], 0.6, 1))
        for z in (20, 25.5, 31):
            parts.append(sh.rod("way", 2, -7.1, -6, x, z, k, 8))
    parts += [sh.rod("toggle", 6.8, -2.6, 0, 53, 25, m["zinc"], 6), sh.rod("toggle", 4.4, -7, 0, 53, 25, s, 18, 0.6)]
    parts += [sh.rod("toggle", 2.9, -7.1, -6, 53, 25, k, 14), sh.rod("toggle", 1.7, -17, -5, 53, 26, s, 12, 0.7)]
    parts.append(geo.prism("breaker", geo.rrect(56, 17, 8, 4, 50, -21), "y", -3, 0, m["face"]))
    for x in (31, 50, 69):
        parts.append(sh.box("handle", x - 5, x + 5, -15, -2, -34, -20, k, 1, 1))
        parts.append(mark(m, arts, "off", 3.2, (x, -15.2, -24.2)))
    parts.append(sh.box("handle", 27, 73, -14, -10, -35.5, -31, k, 0.8, 1))
    for x in (10, 90):
        parts.append(sh.rod("lamp", 8, -3, 0, x, -22, s, 16, 0.8))
        parts.append(sh.rod("lamp", 5.6, -8, -2, x, -22, m["nylon"], 12, 2))
        parts += [sh.rod("screw", 3, -1.6, 0, 50 + (x - 50) / 2, z, s, 8, 0.5) for z in (-4, -48)]
    return turned(parts, CTL_X, CTL_Y, CTL_Z)


def cable(m, comm, at, spot, rim):
    """Console line: from the CTY socket over its arm, down the cable space, out under the foot rail, along the
    floor and up behind the table, over its rear edge into the terminal's COMM. connector. `comm` = that
    connector and `spot` = where the terminal's origin stands, `rim` = the table's rear edge; at = the cabinet."""
    h, s = m["hood"], m["steel"]
    ax, ay, _ = at
    x, y, z = (p + q for p, q in zip(comm, spot, strict=True))
    parts = [sh.box("hoodshell", x - 5.6, x + 5.6, y + 2.6, y + 9.5, z - 20.4, z + 20.4, s, 0.5, 1),
             sh.box("hood", x - 7.6, x + 7.6, y + 9.5, y + 36, z - 26.6, z + 26.6, h, 2.5, 2)]  # fmt: skip
    for q in (-23.5, 23.5):
        parts.append(sh.rod("thumb", 2.9, y + 7.8, y + 9.6, x, z + q, s, 12))
    parts.append(geo.cylinder("relief", 5.6, y + 34, y + 47, "y", h, (x, z), 16, 1.0))
    px, pz = PLATE_X - CTY[0] + ax, PLATE_Z + CTY[1]
    py = PLATE_Y + ay
    parts += [sh.box("hoodshell", px - 20.4, px + 20.4, py + 6.4, py + 11, pz - 5.6, pz + 5.6, s, 0.5, 1),
              sh.box("hood", px - 26.6, px + 26.6, py + 11, py + 36, pz - 7.6, pz + 7.6, h, 2.5, 2)]  # fmt: skip
    for q in (-23.5, 23.5):
        parts.append(sh.rod("thumb", 2.9, py + 7, py + 11.2, px + q, pz, s, 12))
    parts.append(geo.cylinder("relief", 5.6, py + 34, py + 47, "y", h, (px, pz), 16, 1.0))
    r = 3.9
    top = PLATE_Z + 8  # clear of the arm's low bar
    over = ax + PLATE_X + 241.3  # the arm's plane
    way = [(px, py + 40, pz), (px, py + 62, pz), (px + 6, py + 98, pz + 10), (over - 12, py + 122, top + 4), (over, py + 130, top + 6),
           (over + 20, py + 134, top - 6), (over + 48, py + 130, top - 60), (over + 58, py + 120, top - 160), (over + 56, py + 116, 800),
           (over + 60, py + 112, 400), (over + 58, py + 108, 130), (over + 62, py + 106, 34), (over + 88, py + 104, r + 4), (over + 124, py + 106, r),
           (over + 230, py + 128, r), (over + 380, py + 230, r), (x - 420, rim + 150, r), (x - 170, rim + 168, r), (x - 60, rim + 130, r),
           (x - 14, rim + 74, 30), (x - 4, rim + 46, 130), (x, rim + 36, 420), (x, rim + 34, z - 140), (x, rim + 32, z - 54), (x, y + 66, z - 12), (x, y + 54, z - 1),
           (x, y + 40, z)]  # fmt: skip
    parts.append(geo.tube("ctycable", way, r, m["cable"], 10, 4))
    return parts
