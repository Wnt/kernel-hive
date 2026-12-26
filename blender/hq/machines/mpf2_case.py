"""The MPF-II itself: case, keys, sockets. Frame: x = 0 the middle, y = 0 the front edge, 250 the rear, z = 0 the desk.
Sizes and the picture behind each: mpf2.sources.md."""

import math

import geo
from machines import mpf2_art as prints
from parts import mark

W, D, H = 185.0, 250.0, 32.0  # W at the seam, the widest place
FOOT = 1.0  # rubber feet under the case (estimate)
SEAM = 15.3  # upper and lower half meet here
TOP, TOE = 88.8, 89.6  # half width at the top face and at the underside
WALL = 2.6
UPZ, UPY, LEFT, REARUP = (0, 0, 1), (0, 1, 0), (-1, 0, 0), (0, 0, 1)
FRONT_AT, REAR_AT = 5.0, 246.6  # faces of the two end panels
PLATE = (0.27, 50.4, 158.0, 60.4, 29.4)  # key plate: middle x, y, width, depth, height of its face
LIP = (0.3, 50.6, 164.6, 65.0)  # opening round it with its soft edge
# rear sockets, x of each (seen from the front) and heights
POWER, TV, EAR, MIC, MONITOR = 67.7, -11.5, -26.6, -38.0, -53.0
ZP, ZTV, ZJ, ZM, ZPRINT = 14.8, 18.0, 13.6, 16.5, 26.0
CART = (160.5, 233.8, 6.0, 18.5)  # opening of the cartridge socket on the left: y, y, z, z
PRINTER, KEYB = 121.9, 85.7  # y of the two pin headers
HEADERS = (53.5, 153.0, 4.5)  # printed strip they stand in: y, y, z of its lower edge; its upper edge is the seam
ZH = 12.05  # middle of the headers
PLATE_AT = (-2.8, 125.5)  # rating plate underneath


def section(i=0.0, seg=4):
    """Cross-section (x, z) shrunk by `i`: both halves spread towards the seam. Counter-clockwise, front view."""
    k1, k2 = (W / 2 - TOE) / (SEAM - FOOT), (W / 2 - TOP) / (H - SEAM)  # x gained a mm of height
    c1, c2 = i * math.hypot(1, k1), i * math.hypot(1, k2)
    z0, z1 = FOOT + i, H - i
    low = lambda z: TOE + (z - FOOT) * k1 - c1  # noqa: E731
    up = lambda z: W / 2 - (z - SEAM) * k2 - c2  # noqa: E731
    zk = SEAM + (c1 - c2) / (k1 + k2)
    toe, knee, top = (low(z0), z0), (low(zk), zk), (up(z1), z1)
    small = 0.8 if i > 2.95 else 3.0  # the end panels have nearly sharp lower corners

    def bend(p, a, b, r):
        """Round the corner p between the points a and b."""
        s, e = ((p[0] + (q[0] - p[0]) * r / math.dist(p, q), p[1] + (q[1] - p[1]) * r / math.dist(p, q)) for q in (a, b))
        f = [(k / seg, 1 - k / seg) for k in range(seg + 1)]
        return [tuple(u * u * s[n] + 2 * u * v * p[n] + v * v * e[n] for n in (0, 1)) for v, u in f]

    right = [*bend(toe, (0, z0), knee, small), *bend(knee, toe, top, 1.0), *bend(top, knee, (0, z1), max(3.6 - i, 0.7))]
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


LEAN = -math.degrees(math.atan2(W / 2 - TOE, SEAM - FOOT))


def lip(m):
    """Raised bead along the lower edge of the upper half, up and round the cartridge opening; notched over the headers."""
    y0, y1, _, z1 = CART
    k = (W / 2 - TOP) / (H - SEAM)
    b, r, out = 1.3, 0.85, 0.5  # r + r + b is the height of the step
    s, up = SEAM + 0.2, z1

    # inner line runs along the seam and round the opening, outer line `b` further out: quads between them
    a, e = 3.6, D - 3.1
    inner = [(a, s), (KEYB - 2, s), (KEYB + 2, s), (PRINTER - 2, s), (PRINTER + 2, s), (y0 - b - r, s)]
    outer = [(y, s + b) for y, _ in inner[:-1]] + [(y0 - b - r, s + b)]
    n = 4
    c0 = [(y0 - b - r + (r * math.sin(math.pi / 2 * i / n)), s + b + r * (1 - math.cos(math.pi / 2 * i / n))) for i in range(1, n + 1)]
    c1 = [(y0 - b + (r + b) * (1 - math.cos(math.pi / 2 * i / n)), up + b - (r + b) * (1 - math.sin(math.pi / 2 * i / n))) for i in range(n + 1)]
    i0 = [(y0 - (b + r) * (1 - i / n), s) for i in range(1, n + 1)]
    i1 = [(y0 + r * (1 - math.cos(math.pi / 2 * i / n)), up - r * (1 - math.sin(math.pi / 2 * i / n))) for i in range(n + 1)]
    turn = lambda ps: [(y0 + y1 - y, z) for y, z in reversed(ps)]  # noqa: E731
    inner = [*inner, *i0, *i1, *turn(i1), *turn(i0), (y1 + b + r, s), (e, s)]
    outer = [*outer, *c0, *c1, *turn(c1), *turn(c0), (y1 + b + r, s + b), (e, s + b)]

    def at(q, d):
        return (-(W / 2 - (q[1] - SEAM) * k) - d, *q)

    rows = [[at(p, -0.3) for p in inner], [at(p, out) for p in inner], [at(p, out) for p in outer], [at(p, -0.3) for p in outer]]
    cut = [i for i, p in enumerate(inner[:6]) if p[0] in (KEYB - 2, PRINTER - 2)]  # left open: the key notches
    parts, i = [], 0
    for j in (*cut, len(inner) - 1):
        parts.append(geo.loft("lip", [[row[q] for row in reversed(rows)] for q in range(i, j + 1)], m["case"]))
        i = j + 1
    return geo.join(parts, "lip")


def _open_edge(ob, x, y, w, d):
    """Take away the cut wall of the key opening: it hides under `key_rim`, and edge-on it shows through as a dotted line."""
    bm = geo.bmesh.new()
    bm.from_mesh(ob.data)
    walls = []
    for f in bm.faces:
        c = f.calc_center_median()
        if abs(f.normal.z) < 0.1 and c.z > SEAM + 5 and abs(c.x - x) < w / 2 + 0.1 and abs(c.y - y) < d / 2 + 0.1:
            walls.append(f)
    geo.bmesh.ops.delete(bm, geom=walls, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def halves(m, arts):
    """(upper half with its prints, lower half with its openings)."""
    low, top = geo.halve(shell(m), "z", SEAM, 0.35)
    # upper half: key opening, slots, lamp
    x, y, w, d = LIP
    geo.cut(top, [geo.prism("t", geo.rrect(w, d, 6.0, 5, x, y), "z", 20, 40, None)])
    _open_edge(top, x, y, w, d)
    slots = [geo.prism("t", geo.rrect(1.75, 29.8, 0.85, 3, -2.3 + i * 4.035, 181.8), "z", 24, 40, None) for i in range(21)]
    geo.cut(top, slots)
    geo.cut(top, [geo.cylinder("t", 3.0, 24, 40, "z", None, (76.4, 204.9), 24)])
    y0, y1, z0, z1 = CART
    geo.cut(top, [geo.box("t", (12, y1 - y0, 30), (-W / 2, (y0 + y1) / 2, z1 - 30), None, 0)])
    for yy in (PRINTER, KEYB):  # key notch over each header
        geo.cut(top, [geo.box("t", (12, 4.0, 8), (-W / 2, yy, SEAM + 1.3 - 8), None, 0)])
    p = [top, lip(m), *key_rim(m)]
    p.append(geo.box("baffle", (92, 40, 0.8), (38, 184, 27.6), m["baffle"], 0))  # what shows in the slots
    p += lamp(m)
    p.append(mark(m, arts, "name", arts["h"]["name"], (23.0, 205.65, H - 0.39), (1, 0, 0), UPY))
    p.append(mark(m, arts, "mpf", arts["h"]["mpf"], (60.45, 204.9, H - 0.39), (1, 0, 0), UPY))
    # lower half: cartridge socket, header openings, vents
    geo.cut(low, [geo.box("t", (26, y1 - y0, 30), (-W / 2, (y0 + y1) / 2, z0), None, 0)])
    a, b, c = HEADERS
    sunk = geo.box("t", (2.0, b - a, 16), (0, 0, c - 10.0), None, 0)
    geo.move(sunk, (side_x(10.0), (a + b) / 2, 10.0), (0, LEAN, 0))
    geo.cut(low, [sunk], m["strip"])
    for yy in (PRINTER, KEYB):
        geo.cut(low, [geo.box("t", (30, 25.0, 12), (-W / 2, yy, ZH - 3.25), None, 0)])
    vents = [geo.prism("t", geo.rrect(26, 2.0, 0.2, 1, -57.5, 150 - i * 4.05), "z", -3, 6, None) for i in range(12)]
    geo.cut(low, vents, m["void"])
    x, y = PLATE_AT
    geo.cut(low, [geo.box("t", (49, 30.5, 4), (x, y, FOOT - 3.5), None, 0)])
    screws = ((72, 13), (-75, 14), (-60, 220), (60, 220))
    geo.cut(low, [geo.cylinder("t", 4.0, -3, FOOT + 1.6, "z", None, at, 16) for at in (*screws, (-2, 13))])
    q = [low]
    q.append(mark(m, arts, "caution", 26.0, (x, y + 28.6, FOOT - 0.05), LEFT, UPY))
    q.append(mark(m, arts, "rating", arts["h"]["rating"], (x, y, FOOT + 0.45), LEFT, UPY))
    for i, at in enumerate((*screws, (-2, 13))):
        q.append(geo.cylinder("screw", 2.8, FOOT + 0.5, FOOT + 1.7, "z", m["screw"] if i < 4 else m["gold"], at, 12 if i < 4 else 6, 0.3))
        q += [geo.box("slot", (u, v, 0.1), (*at, FOOT + 0.42), m["void"], 0) for u, v in ((3.4, 0.7), (0.7, 3.4))]
    for sx in (-73, 73):
        q.append(geo.cylinder("foot", 5.0, 0, FOOT + 0.3, "z", m["rubber"], (sx, 237), 14, 0.3))
    # the printed strip: words low, an arrow towards the rear over each
    k = (W / 2 - TOE) / (SEAM - FOOT)
    for s, yy in (("CARTRIDGE", 143.0), ("PRINTER", 103.0), ("R.C.B.", 62.6)):
        for n, z in ((s, 6.7), ("tri", 12.4)):
            q.append(mark(m, arts, n, arts["h"][n], (side_x(z) + 0.95, yy, z), (0, -1, 0), (-k, 0, 1)))
    return p, q


def key_rim(m):
    """Soft edge that rolls down to the key plate."""
    x, y, w, d = LIP
    px, py, pw, pd, z = PLATE
    t = H - 0.45

    def lp(k, zz, r):
        return geo.xy(geo.rrect(w + (pw - w) * k, d + (pd - d) * k, r, 5, x + (px - x) * k, y + (py - y) * k), zz)

    ring = [lp(-0.14, t + 0.02, 6.4), lp(0.0, t + 0.07, 6.0), lp(0.12, t + 0.12, 5.7), lp(0.32, t + 0.08, 5.1), lp(0.62, t - 0.5, 4.0), lp(0.88, t - 1.4, 3.0), lp(1.0, z - 0.4, 2.4), lp(0.95, z - 1.6, 2.6)]
    return [geo.loft("keyrim", ring, m["case"], False, False)]


def lamp(m):
    r = [(2.5, 26.5), (2.5, 30.2), (2.2, 31.2), (1.5, 31.95), (0.7, 32.3)]
    dome = [geo.xy([(76.4 + q * math.cos(math.pi * i / 9), 204.9 + q * math.sin(math.pi * i / 9)) for i in range(18)], z) for q, z in r]
    return [geo.loft("lamp", dome, m["lampoff"], False, True)]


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
            p.append(mark(m, arts, f"p{i}", arts["h"][f"p{i}"], (kx, ky + (5.0 if len(up) < 2 else 5.15), z + 0.05), (1, 0, 0), UPY))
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


def phono(m, x, z, y, inner, outer):
    """Phono socket standing free in a round hole: nickel sleeve, insulator, centre hole. `y` is the face of the panel."""
    at, f = (x, z), PHONO_FACE
    p = [geo.loft("sleeve", [ring(4.25, y - 7, at), ring(4.25, f - 0.3, at), ring(4.0, f, at), ring(3.35, f, at), ring(3.35, f - 2, at)], m[outer], False, False)]
    p.append(geo.cylinder("insul", 3.35, y - 4, f - 0.5, "y", m[inner], at, 18))
    p.append(geo.cylinder("bore", 1.65, f - 0.6, f - 0.46, "y", m["void"], at, 12))
    return p


def jack(m, x, y):
    """3.5 mm socket, its nickel collar flush in the panel."""
    at = (x, ZJ)
    p = [geo.box("jackbody", (9.6, 14, 10.4), (x, y - 9.6, ZJ - 5.2), m["black"], 0.3, 1)]
    p.append(geo.loft("collar", [ring(3.3, y - 2.6, at), ring(3.3, y + 0.3, at), ring(3.0, y + 0.6, at), ring(2.2, y + 0.5, at), ring(1.85, y - 0.2, at)], m["tin"], False, False))
    p.append(geo.loft("jackbore", [ring(1.86, y - 0.2, at), ring(1.86, y - 2.5, at)], m["void"], False, True))
    return p


PHONO_FACE, POWER_FACE = REAR_AT + 2.5, REAR_AT + 0.4


def shroud(w, h, c):
    """The power inlet's outline: wide side up, both lower corners cut in."""
    x, z = w / 2, h / 2
    pts = [(-x, -z + c), (-x + c * 0.9, -z), (x - c * 0.9, -z), (x, -z + c), (x, z - 0.8), (x - 0.8, z), (-x + 0.8, z), (-x, z - 0.8)]
    return [(POWER + a, ZP + b) for a, b in pts]


def rear(m, arts):
    """Rear plate, glossy black film, and the sockets that stand behind it."""
    y = REAR_AT
    plate = geo.loft("rearplate", [geo.xz(section(3.0), v) for v in (y - 1.2, y)], m["gloss"])
    holes = [geo.prism("t", shroud(21.0, 12.1, 3.2), "y", y - 4, y + 4, None), *(geo.cylinder("t", 3.4, y - 4, y + 4, "y", None, (x, ZJ), 20) for x in (EAR, MIC)),
             geo.cylinder("t", 5.5, y - 4, y + 4, "y", None, (TV, ZTV), 24), geo.cylinder("t", 5.7, y - 4, y + 4, "y", None, (MONITOR, ZM), 24)]  # fmt: skip
    geo.cut(plate, holes)
    p = [plate]
    # power inlet: black D-shaped housing with a well, nine pins at its bottom
    f = POWER_FACE
    b = geo.prism("inlet", shroud(20.3, 11.4, 3.0), "y", f - 17, f, m["black"])
    geo.cut(b, [geo.prism("t", shroud(18.3, 9.6, 2.5), "y", f - 4, f + 4, None)])
    p.append(b)
    p.append(geo.decal("d_power", 14.4, 7.2, (POWER, f - 3.95, ZP), LEFT, UPZ, m["plate"], arts["power"][0]))
    p += phono(m, TV, ZTV, y, "tan", "tin") + phono(m, MONITOR, ZM, y, "black", "dark")
    # brass bush seen behind the monitor socket, darkness behind the television's
    p.append(geo.loft("bush", [ring(5.7, y - 1.3, (MONITOR, ZM)), ring(4.3, y - 2.2, (MONITOR, ZM))], m["gold"], False, False))
    p.append(geo.loft("dark", [ring(5.6, y - 1.3, (TV, ZTV)), ring(4.2, y - 4.0, (TV, ZTV))], m["void"], False, False))
    for x in (EAR, MIC):
        p += jack(m, x, y)
    # modulator can: a stand-in only
    p.append(geo.box("fill_modulator", (68, 24, 18), (15.6, y - 26, 7), m["tin"], 0.4, 1))
    for s, x in (("POWER", POWER), ("TV", TV), ("EAR", EAR), ("MIC", MIC), ("MONITOR", MONITOR)):
        p.append(mark(m, arts, s, arts["h"][s], (x, y + 0.06, ZPRINT), LEFT, UPZ))
    return p


def left(m, arts):
    """Cartridge socket set back in its opening, and the two pin headers of the left side."""
    y0, y1, z0, z1 = CART
    x, yy, zz = -W / 2 + 2.8, (y0 + y1) / 2, (z0 + z1) / 2
    body = geo.prism("cart", geo.rrect(69, 10.5, 1.4, 3, yy, zz), "x", x, x + 9, m["slate"])
    p = [body, geo.decal("cardslot", 64.8, 2.2, (x - 0.05, yy, zz), (0, -1, 0), UPZ, m["void"], (0, 0, 0, 0))]
    for s in (-1, 1):  # a row of 25 cells above and below the card slot
        p.append(geo.decal("d_cells", 66.0, 3.3, (x - 0.05, yy, zz + s * 2.75), (0, -1, 0), (0, 0, s), m["plate"], arts["cells"][0]))
    for s in (-1, 1):
        p.append(geo.decal("hole", 1.5, 1.5, (x - 0.04, yy + s * 33.4, zz), (0, -1, 0), UPZ, m["void"], (0, 0, 0, 0)))
    for cy in (PRINTER, KEYB):
        cz = ZH
        p.append(geo.box("header", (2.5, 24.6, 6.4), (side_x(cz) + 9.6, cy, cz - 3.2), m["black"], 0))
        for i in range(8):
            for s in (-1, 1):
                p.append(geo.box("pin", (3.6, 0.64, 0.64), (side_x(cz) + 7.4, cy + (i - 3.5) * 2.54, cz + s * 1.27 - 0.32), m["sheet"], 0))
    p.append(geo.box("fill_board", (160, 226, 1.6), (0, 128, 5.4), m["void"], 0))
    p.append(geo.box("fill_dark", (0.4, 96, 11.5), (side_x(ZH) + 11.2, 103, 4.4), m["void"], 0))
    p.append(geo.box("fill_dark", (0.4, y1 - y0 + 3, 15), (x + 9.4, yy, 4.6), m["void"], 0))
    return p


def far(m):
    k = m["case"]
    s = section(0, 1)
    return [geo.loft("f", [geo.xz(s, 5.6), geo.xz(s, D)], k)]  # bake rays must start clear of the keyboard; just behind the panel face, or its prints take this colour
