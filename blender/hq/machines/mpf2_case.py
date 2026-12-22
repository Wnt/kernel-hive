"""The MPF-II itself: case, keys, sockets. Frame: x = 0 the middle, y = 0 the front edge, 250 the rear, z = 0 the desk.
Sizes and the picture behind each: mpf2.sources.md."""

import math

import geo
from machines import mpf2_art as prints
from parts import mark

W, D, H = 185.0, 250.0, 32.0  # W at the seam, the widest place
FOOT = 1.0  # rubber feet under the case (estimate)
SEAM = 14.0  # upper and lower half meet here
TOP, TOE = 88.0, 87.8  # half width at the top face and at the underside
WALL = 2.6
UPZ, UPY, LEFT, REARUP = (0, 0, 1), (0, 1, 0), (-1, 0, 0), (0, 0, 1)
FRONT_AT, REAR_AT = 5.0, 246.6  # faces of the two end panels
PLATE = (0.27, 50.4, 158.0, 60.4, 29.4)  # key plate: middle x, y, width, depth, height of its face
LIP = (0.3, 50.6, 164.6, 65.0)  # opening round it with its soft edge
# rear sockets, x of each (seen from the front) and height; heights are estimates
POWER, TV, EAR, MIC, MONITOR, SCREW = 66.0, -12.4, -26.0, -37.0, -52.0, -70.0
ZP, ZC = 16.0, 15.5
CART = (163.6, 237.0, 3.6, 19.6)  # frame of the cartridge socket on the left: y, y, z, z
PRINTER, KEYB = 125.4, 88.4  # y of the two pin headers
HEADERS = (60.0, 153.0, 4.2, 13.0)
ZH = 9.4


def section(i=0.0, seg=4):
    """Cross-section (x, z) shrunk by `i`: both halves spread towards the seam. Counter-clockwise, front view."""
    k1, k2 = (W / 2 - TOE) / (SEAM - FOOT), (W / 2 - TOP) / (H - SEAM)  # x gained a mm of height
    c1, c2 = i * math.hypot(1, k1), i * math.hypot(1, k2)
    z0, z1 = FOOT + i, H - i
    low = lambda z: TOE + (z - FOOT) * k1 - c1  # noqa: E731
    up = lambda z: W / 2 - (z - SEAM) * k2 - c2  # noqa: E731
    zk = SEAM + (c1 - c2) / (k1 + k2)
    toe, knee, top = (low(z0), z0), (low(zk), zk), (up(z1), z1)

    def bend(p, a, b, r):
        """Round the corner p between the points a and b."""
        s, e = ((p[0] + (q[0] - p[0]) * r / math.dist(p, q), p[1] + (q[1] - p[1]) * r / math.dist(p, q)) for q in (a, b))
        f = [(k / seg, 1 - k / seg) for k in range(seg + 1)]
        return [tuple(u * u * s[n] + 2 * u * v * p[n] + v * v * e[n] for n in (0, 1)) for v, u in f]

    right = [*bend(toe, (0, z0), knee, 3.0), *bend(knee, toe, top, 1.0), *bend(top, knee, (0, z1), max(3.6 - i, 0.7))]
    return right + [(-x, z) for x, z in reversed(right)]


def side_x(z):
    """x of the left wall at height z below the seam."""
    return -(TOE + (z - FOOT) * (W / 2 - TOE) / (SEAM - FOOT))


def shell(m):
    """The case as one tube, open at both ends, with the thin raised rim at each end; sawn at the seam."""
    rim = 0.45
    ys = [(0.0, 0.7), (0.25, 0.2), (0.7, 0.0), (3.0, 0.0), (3.5, rim), (D - 3.0, rim), (D - 2.5, 0.12), (D - 0.6, 0.12), (D, 0.6)]
    outer = [geo.xz(section(i), y) for y, i in ys]
    inner = [geo.xz(section(i), y) for y, i in ((D, 2.6), (D - 0.4, 2.9), (REAR_AT + 2, 2.9), (REAR_AT + 2, WALL + rim), (FRONT_AT + 2, WALL + rim), (FRONT_AT + 2, 3.2), (0.4, 3.2), (0.0, 2.9))]
    return geo.loft("case", [*outer, *inner], m["case"], closed=True)


def halves(m, arts):
    """(upper half with its prints, lower half with its openings)."""
    low, top = geo.halve(shell(m), "z", SEAM, 0.35)
    # upper half: key opening, slots, lamp
    x, y, w, d = LIP
    geo.cut(top, [geo.prism("t", geo.rrect(w, d, 6.0, 5, x, y), "z", 20, 40, None)])
    slots = [geo.prism("t", geo.rrect(1.75, 29.8, 0.85, 3, -2.3 + i * 4.035, 181.8), "z", 24, 40, None) for i in range(21)]
    geo.cut(top, slots)
    geo.cut(top, [geo.cylinder("t", 3.0, 24, 40, "z", None, (76.4, 204.9), 24)])
    y0, y1, z0, z1 = CART
    geo.cut(top, [geo.box("t", (12, y1 - y0, 30), (-W / 2, (y0 + y1) / 2, z1 - 30), None, 0)])
    p = [top, *key_rim(m)]
    p.append(geo.box("baffle", (92, 40, 0.8), (38, 184, 27.6), m["baffle"], 0))  # what shows in the slots
    p += lamp(m)
    p.append(mark(m, arts, "name", arts["h"]["name"], (23.0, 205.65, H - 0.39), (1, 0, 0), UPY))
    p.append(mark(m, arts, "mpf", arts["h"]["mpf"], (60.45, 204.9, H - 0.39), (1, 0, 0), UPY))
    # lower half: cartridge socket, header openings, vents
    geo.cut(low, [geo.box("t", (26, y1 - y0, 30), (-W / 2, (y0 + y1) / 2, z0), None, 0)])
    a, b, c, e = HEADERS
    lean = -math.degrees(math.atan2(W / 2 - TOE, SEAM - FOOT))
    sunk = geo.box("t", (2.0, b - a, 9.4), (0, 0, -4.7), None, 0)
    geo.move(sunk, (side_x(8.6), (a + b) / 2, 8.6), (0, lean, 0))
    geo.cut(low, [sunk])
    for yy in (PRINTER, KEYB):
        geo.cut(low, [geo.box("t", (30, 24.4, 7.6), (-W / 2, yy, ZH - 3.8), None, 0)])
    vents = [geo.prism("t", geo.rrect(26, 1.8, 0.4, 1, cx, 126 + i * 4.3), "z", -3, 6, None) for i in range(12) for cx in (-4, 40)]
    geo.cut(low, vents, m["void"])
    q = [low]
    q.append(mark(m, arts, "caution", 26.0, (-52, 120.0, FOOT - 0.05), (1, 0, 0), (0, -1, 0)))
    q.append(mark(m, arts, "rating", arts["h"]["rating"], (-52, 147.6, FOOT - 0.05), (1, 0, 0), (0, -1, 0)))
    for sx in (-1, 1):
        for yy in (18, 232):
            q.append(geo.cylinder("foot", 5.0, 0, FOOT + 0.3, "z", m["rubber"], (sx * 68, yy), 14, 0.3))
        for yy in (30, 220):
            q.append(geo.cylinder("screw", 2.6, FOOT - 0.12, FOOT + 0.3, "z", m["screw"], (sx * 60, yy), 10))
    return p, q


def key_rim(m):
    """Soft edge that rolls down to the key plate."""
    x, y, w, d = LIP
    px, py, pw, pd, z = PLATE
    t = H - 0.45

    def lp(k, zz, r):
        return geo.xy(geo.rrect(w + (pw - w) * k, d + (pd - d) * k, r, 5, x + (px - x) * k, y + (py - y) * k), zz)

    ring = [lp(-0.14, t - 0.05, 6.4), lp(0.0, t + 0.07, 6.0), lp(0.12, t + 0.12, 5.7), lp(0.32, t + 0.08, 5.1), lp(0.62, t - 0.5, 4.0), lp(0.88, t - 1.4, 3.0), lp(1.0, z - 0.4, 2.4), lp(0.95, z - 1.6, 2.6)]
    return [geo.loft("keyrim", ring, m["case"], False, False)]


def lamp(m):
    r = [(2.5, 26.5), (2.5, 30.2), (2.2, 31.2), (1.5, 31.95), (0.7, 32.3)]
    dome = [geo.xy([(76.4 + q * math.cos(math.pi * i / 9), 204.9 + q * math.sin(math.pi * i / 9)) for i in range(18)], z) for q, z in r]
    return [geo.loft("lamp", dome, m["ledon"], False, True)]


def keys(m, arts):
    """Key plate, keys and their print: they hang in the upper half."""
    x, y, w, d, z = PLATE
    p = [geo.prism("keyplate", geo.rrect(w, d, 2.2, 4, x, y), "z", z - 1.4, z, m["keyplate"])]
    for i, (n, kx, ky, kw, up) in enumerate(prints.small_keys()):
        c = m["reset"] if n == "RESET" else m["key"]
        p.append(geo.decal("gap", kw + 0.7, prints.CD + 0.7, (kx, ky, z + 0.03), (1, 0, 0), UPY, m["void"], (0, 0, 0, 0)))
        lp = lambda e, zz, r=0.55, kw=kw, kx=kx, ky=ky: geo.xy(geo.rrect(kw - e, prints.CD - e, r, 2, kx, ky), zz)  # noqa: E731
        p.append(geo.loft("cap", [lp(0, z - 0.3), lp(0.1, z + 1.9), lp(0.45, z + 2.4), lp(0.95, z + 2.55, 0.4)], c, False, True))
        if n != "RESET":
            p.append(mark(m, arts, f"s{i}", arts["h"][f"s{i}"], (kx, ky, z + 2.58), (1, 0, 0), UPY))
        if up:
            p.append(mark(m, arts, f"p{i}", arts["h"][f"p{i}"], (kx, ky + (4.6 if len(up) < 2 else 4.75), z + 0.05), (1, 0, 0), UPY))
    return p


def front(m, arts):
    """Smoked panel set back in the open front, with the two badges."""
    p = [geo.loft("frontpanel", [geo.xz(section(3.1), y) for y in (FRONT_AT, FRONT_AT + 1.8)], m["gloss"])]
    y = FRONT_AT - 0.05
    p.append(mark(m, arts, "front", arts["h"]["front"], (-71.0, y, 16.6), (1, 0, 0), UPZ))
    p.append(mark(m, arts, "hexes", arts["h"]["hexes"], (69.4, y, 16.6), (1, 0, 0), UPZ))
    return p


def ring(r, y, at, n=20):
    return geo.xz([(at[0] + r * math.cos(2 * math.pi * i / n), at[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)], y)


def phono(m, x, y):
    """Phono socket: nut, nickel sleeve, white insulator, centre hole. `y` is the face of the panel."""
    at = (x, ZC)
    p = [geo.loft("sleeve", [ring(5.4, y, at), ring(5.4, y + 1.0, at), ring(4.15, y + 1.2, at), ring(4.15, y + 7.6, at), ring(3.9, y + 8, at), ring(3.35, y + 8, at), ring(3.35, y + 1, at)], m["nickel"], False, False)]
    p.append(geo.cylinder("insul", 3.35, y - 4, y + 7.0, "y", m["white"], at, 18))
    p.append(geo.cylinder("bore", 1.65, y + 6.9, y + 7.04, "y", m["void"], at, 12))
    return p


def jack(m, x, y):
    """3.5 mm socket, its collar just through the panel."""
    at = (x, ZC)
    p = [geo.box("jackbody", (9.6, 15, 10.4), (x, y - 9.6, ZC - 5.2), m["black"], 0.3, 1)]
    p.append(geo.loft("collar", [ring(3.6, y - 2, at), ring(3.6, y + 0.8, at), ring(3.2, y + 1.1, at), ring(1.9, y + 1.1, at), ring(1.9, y - 5, at)], m["black"], False, True))
    return p


PHONO_FACE, POWER_FACE = REAR_AT + 8.0, REAR_AT + 0.4


def rear(m, arts):
    """Rear plate and what stands behind it. Seen in the pictures of the inside; from outside an estimate."""
    y = REAR_AT
    plate = geo.loft("rearplate", [geo.xz(section(3.0), v) for v in (y - 1.2, y)], m["sheet"])
    holes = [geo.box("t", (20.4, 6, 12.4), (POWER, y, ZP - 6.2), None, 0), *(geo.cylinder("t", 3.7, y - 4, y + 4, "y", None, (x, ZC), 20) for x in (EAR, MIC)),
             *(geo.cylinder("t", 4.9, y - 4, y + 4, "y", None, (x, ZC), 20) for x in (TV, MONITOR))]  # fmt: skip
    geo.cut(plate, holes)
    p = [plate]
    # power inlet: black housing with a well, nine pins at its bottom
    f = POWER_FACE
    b = geo.box("inlet", (20.0, 17, 12.0), (POWER, f - 8.5, ZP - 6.0), m["black"], 0.5, 1)
    geo.cut(b, [geo.box("t", (17.6, 8, 9.6), (POWER, f, ZP - 4.8), None, 0)])
    p.append(b)
    p.append(geo.decal("d_power", 17.4, 9.4, (POWER, f - 3.95, ZP), LEFT, UPZ, m["plate"], arts["power"][0]))
    for x in (TV, MONITOR):
        p += phono(m, x, y)
    for x in (EAR, MIC):
        p += jack(m, x, y)
    # modulator can and the bracket of the monitor socket stand on the main board: stand-ins only
    p.append(geo.box("fill_modulator", (68, 24, 18), (15.6, y - 26, 7), m["tin"], 0.4, 1))
    # the regulator is screwed to the plate
    p.append(geo.cylinder("screw", 3.0, y - 0.1, y + 1.5, "y", m["screw"], (SCREW, 18.0), 14, 0.5))
    p += [geo.box("slot", (u, 0.1, v), (SCREW, y + 1.5, 18.0 - v / 2), m["void"], 0) for u, v in ((3.6, 0.7), (0.7, 3.6))]
    for s, x in (("POWER", POWER), ("TV", TV), ("EAR", EAR), ("MIC", MIC), ("MONITOR", MONITOR)):
        p.append(mark(m, arts, s, arts["h"][s], (x, y + 0.06, 24.6), LEFT, UPZ))
    return p


def left(m):
    """Cartridge socket and the two pin headers of the left side."""
    y0, y1, z0, z1 = CART
    x, yy, zz = -W / 2 + 0.9, (y0 + y1) / 2, (z0 + z1) / 2
    body = geo.box("cart", (15, y1 - y0 - 0.5, z1 - z0 - 0.5), (x + 7.5, yy, z0 + 0.25), m["slate"], 0.5, 1)
    geo.cut(body, [geo.box("t", (16, 64.8, 3.8), (x, yy, zz - 1.9), None, 0)], m["void"])
    p = [body]
    for i in range(25):
        for s in (-1, 1):
            p.append(geo.box("contact", (6, 0.9, 0.35), (x + 4.2, yy + (i - 12) * 2.54, zz + s * 1.55 - 0.17), m["gold"], 0))
    for cy in (PRINTER, KEYB):
        cz = ZH
        p.append(geo.box("header", (2.5, 20.3, 5.1), (side_x(cz) + 9.6, cy, cz - 2.55), m["black"], 0))
        for i in range(8):
            for s in (-1, 1):
                p.append(geo.box("pin", (7.4, 0.64, 0.64), (side_x(cz) + 5.2, cy + (i - 3.5) * 2.54, cz + s * 1.27 - 0.32), m["gold"], 0))
    p.append(geo.box("fill_board", (160, 226, 1.6), (0, 128, 5.4), m["void"], 0))
    p.append(geo.box("fill_dark", (0.4, 96, 9.5), (side_x(ZH) + 11.2, 107, 4.4), m["void"], 0))
    return p


def far(m):
    k = m["case"]
    s = section(0, 1)
    return [geo.loft("f", [geo.xz(s, 5.6), geo.xz(s, D)], k)]  # bake rays must start clear of the keyboard; just behind the panel face, or its prints take this colour
