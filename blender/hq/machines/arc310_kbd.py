"""Archimedes keyboard, 103 keys, in its BBC version (red function keys, owl plate).

Built flat on the plane of the deck and then tipped up by TILT. Flat frame, millimetres: x 0 is the
left edge of the Caps Lock key, y 0 the front edge of the bottom key row, z 0 the deck round the keys.
Positions were solved from photograph 198671434196/01.jpg, see arc310.sources.md.
"""

import math

import geo
import keyboard as kb
import ports
from commodore import plate
from parts import mark

from machines import arc310_art as print_art

U = kb.U
TILT = 5.3
X0, X1, Y0, Y1, Y2 = -27.0, 458.0, -22.0, 165.0, 183.0  # outer edges; the middle reaches back to Y2
FRONT = 14.0  # height of the deck above the desk at the front edge
RISE = 2.0  # key panel above the deck
PX0, PX1, PY0, PY1 = -4.5, 435.0, -5.6, 136.0  # foot of the key panel
TOP = (6.2, 4.6)
NAV, PAD = 292.5, 356.2
SOCKET, RESET, CORD = 327.1, 348.8, 75.5  # rear: mouse socket, reset button, cord (behind F2 to F4)
TRAY, SZ = (316.2, 360.4, -13.6, 10.7), -0.5  # shallow recess round socket and button; height of the socket
BOX = 13.4  # height of the boxes at the rear


def ground(y):
    """Flat-frame height of the desk under y."""
    return -(FRONT + (y - Y0) * math.tan(math.radians(TILT)))


def keys():
    out = []

    def put(x, y, s, w=1.0, h=1.0, tone="light", row=2):
        tw, th = w * U - TOP[0], h * U - TOP[1]
        out.append(kb.Key(x, -(y + h * U), w * U, h * U, print_art.legend(s, tw, th), tone, row, 0.75))
        return x + w * U

    def run(x, y, row, *spec):
        for s in spec:
            x = put(x, y, *s, row=row) if isinstance(s, tuple) else put(x, y, s, row=row)
        return x

    d = "dark"
    run(0, 0, 4, ("*CapsLock", 1.5, 1, d))
    x = run(2.5 * U, 0, 4, ("Alt", 1.5, 1, d))
    out.append(kb.Key(x, -U, 7 * U, U, (), "light", 4, 0))
    run(x + 7 * U, 0, 4, ("Alt", 1.5, 1, d))
    run(13.5 * U, 0, 4, ("Ctrl", 1.5, 1, d))
    run(0, U, 3, ("Shift", 2.25, 1, d), *"ZXCVBNM", "<,", ">.", "?/", ("Shift", 2.75, 1, d))
    run(0, 2 * U, 2, ("Ctrl", 1.75, 1, d), *"ASDFGHJKL", ":;", "\"'", ("Return", 2.25, 1, d))
    run(0, 3 * U, 1, ("Tab", 1.5, 1, d), *"QWERTYUIOP", "{[", "}]", ("|\\", 1.5))
    run(0, 4 * U, 1, "~`", "!1", "@2", "#3", "$4", "%5", "^6", "&7", "*8", "(9", ")0", "_-", "+=", "¤£", ("a:b", 1, 1, d))
    y = 112.0
    put(0, y, "Esc", tone=d, row=0)
    for i in range(12):
        put(34.35 + 87.6 * (i // 4) + U * (i % 4), y, f"F{i + 1}", tone="red", row=0)
    run(NAV - 0.9, y, 0, ("Print", 1, 1, d), ("*Scroll\nLock", 1, 1, d), ("Break", 1, 1, d))
    run(NAV, 4 * U, 1, ("Insert", 1, 1, d), ("Home", 1, 1, d), ("Page\nUp", 1, 1, d))
    run(NAV, 3 * U, 1, ("Delete", 1, 1, d), ("Copy", 1, 1, d), ("Page\nDown", 1, 1, d))
    run(NAV + U, U, 3, ("a:u", 1, 1, d))
    run(NAV, 0, 4, ("a:l", 1, 1, d), ("a:d", 1, 1, d), ("a:r", 1, 1, d))
    run(PAD, 4 * U, 1, ("*Num\nLock", 1, 1, d), ("/", 1, 1, d), ("*8"[0], 1, 1, d), ("#", 1, 1, d))
    run(PAD, 3 * U, 1, "7", "8", "9", ("-", 1, 1, d))
    run(PAD, 2 * U, 2, "4", "5", "6", ("+", 1, 1, d))
    run(PAD, U, 3, "1", "2", "3")
    run(PAD, 0, 4, ("0", 2), ".")
    put(PAD + 3 * U, 0, "Enter", 1, 2, d, 3)
    return out


def wells(ks):
    """Cutters: one opening a block of keys, 0.5 mm wider than the block."""

    def hole(x0, x1, y0, y1):
        return geo.prism("s", geo.rrect(x1 - x0 + 1.0, y1 - y0 + 1.0, 0.7, 1, (x0 + x1) / 2, (y0 + y1) / 2), "z", -9.0, 9, None)

    a = [hole(0, 1.5 * U, 0, U - 0.6), hole(2.5 * U, 12.5 * U, 0, U - 0.6), hole(13.5 * U, 15 * U, 0, U - 0.6)]
    b = [hole(0, 15 * U, U - 0.4, 5 * U)]
    c = [hole(0, U, 112, 112 + U), *(hole(q, q + 4 * U, 112, 112 + U) for q in (34.35, 121.95, 209.55)), hole(NAV - 0.9, NAV + 3 * U - 0.9, 112, 112 + U)]
    e = [hole(NAV, NAV + 3 * U, 3 * U, 5 * U), hole(NAV, NAV + 3 * U, 0, U - 0.6), hole(PAD, PAD + 4 * U, 0, 5 * U)]
    return [a, b, c, e, [hole(NAV + U, NAV + 2 * U, U - 0.4, 2 * U)]]


def case(m):
    k, n = m["kcase"], 4

    def lp(x0, x1, y0, y1, r, z):
        return geo.xy(geo.rrect(x1 - x0, y1 - y0, r, n, (x0 + x1) / 2, (y0 + y1) / 2), z)

    def out(i, z, r=5.0):
        return lp(X0 + i, X1 - i, Y0 + i, Y1 - i, max(r - i, 1), z)

    def pan(i, z):
        return lp(PX0 + i, PX1 - i, PY0 + i, PY1 - i, 2.2, z)

    lps = [out(9, lambda x, y: ground(y) + 1.5), out(1.2, lambda x, y: ground(y) + 6.6), out(0.6, lambda x, y: ground(y) + 7.0), out(0.6, lambda x, y: ground(y) + 7.6),
           out(0, lambda x, y: ground(y) + 8.0), *(out(i, a - 2.6) for i, a in reversed([(i, 2.6 - a) for i, a in geo.edge_arc(2.6, 3)])),
           pan(0, 0), pan(1.2, RISE - 0.4), pan(1.8, RISE)]  # fmt: skip
    ob = geo.loft("kcase", lps, k)
    for tools in wells(None):
        geo.cut(ob, tools, m["void"])
    geo.shade(ob, math.radians(28))
    # the middle of the rear reaches back past the two ears
    ya, yb = Y1 - 8, Y2
    prof = [(ya, ground(ya) + 1.6), (yb - 6, ground(yb) + 1.6), (yb, ground(yb) + 7), (yb, ground(yb) + 7.1), (yb, 0.6), (yb - 1.5, 2.2), (145, 1.4), (142, 3.0), (139.5, 3.0), (137.5, 0), (137.5, -3), (ya, -3)]
    parts = [ob, geo.prism("shelf", prof, "x", 9.6, 308.6, k)]
    top = [(133.8, -1), (141.6, BOX - 1.0), (143.0, BOX), (yb - 0.6, BOX - 0.8), (yb + 1, BOX - 2.4), (yb + 1, ground(yb) + 7), (yb - 5, ground(yb) + 1.6), (ya, ground(ya) + 1.6), (ya, -1)]
    left = geo.prism("kboxl", top, "x", -5.6, 10, k, 0.8, 2)
    right = geo.prism("kboxr", top, "x", 308, 436, k, 0.8, 2)
    # pivot holes of the strip holder, which is left out (sources: "not modelled")
    geo.cut(left, [geo.cylinder("s", 1.7, 7, 14, "x", None, (146.4, 5.6), 12)], m["void"])
    geo.cut(right, [geo.cylinder("s", 1.7, 304, 311, "x", None, (146.4, 5.6), 12)], m["void"])
    lx0, lx1, ly0, ly1 = 318.0, 429.0, 159.0, 175.5
    geo.cut(right, [geo.box("s", (lx1 - lx0, ly1 - ly0, 4), ((lx0 + lx1) / 2, (ly0 + ly1) / 2, BOX - 0.85), None, 0)], k)
    x0, x1, z0, z1 = TRAY
    geo.cut(right, [geo.prism("s", geo.rrect(x1 - x0, z1 - z0, 2.0, 2, (x0 + x1) / 2, (z0 + z1) / 2), "y", yb - 0.5, yb + 5, None)], k)
    geo.cut(right, [geo.prism("s", geo.rrect(11.9, 11.9, 0.8, 1, SOCKET, SZ), "y", yb - 9, yb + 3, None),
                    geo.box("s", (22.0, 12, 22.6), (348.3, yb - 3, z0 + 0.9), None, 0)], m["void"])  # fmt: skip
    parts += [left, right]
    # blank places in the bottom row
    for x in (1.5 * U, 12.5 * U):
        parts.append(geo.box("blank", (U - 1.4, U - 0.6, 3), (x + U / 2, U / 2 + 0.2, RISE - 2.4), k, 0.4, 1))
    return parts


def ribs(m):
    """The ribbed strip behind the main block: one zigzag skin."""
    p, x = 1.95, 0.6
    pts = [(x, 1.0)]
    while x < 430.5:
        pts += [(x + 0.35, RISE + 0.95), (x + 1.2, RISE + 0.95), (x + 1.55, RISE + 0.12)]
        x += p
        pts.append((x, RISE + 0.12))
    pts.append((x, 1.0))
    a, b = ([geo.Vector((q, y, z)) for q, z in pts] for y in (96.6, 110.9))
    ob = geo.loft("kribs", [a, b], m["kcase"], False, False)
    ends = [geo.box("ribend", (x - 0.6, 0.35, 0.95), ((x + 0.6) / 2, y, RISE - 0.05), m["kcase"], 0) for y in (96.4, 111.1)]
    return [ob, *ends]


def seat(ob):
    """From the flat frame to the desk, the middle of the outline at x 0, the front edge at y 0."""
    geo.move(ob, (-(X0 + X1) / 2, 0, 0))
    return kb.tilt_onto(ob, TILT, -Y0, -ground(0))


def spot(x, y, z):
    a = math.radians(TILT)
    return (x - (X0 + X1) / 2, -Y0 + y * math.cos(a) - z * math.sin(a), -ground(0) + y * math.sin(a) + z * math.cos(a))


SCULPT = {0: (1.6, 5), 1: (1.0, 5), 2: (0.0, 1), 3: (0.0, -3), 4: (0.3, -7)}
CAPH = 9.6


def keyboard(m, arts):
    ks = keys()
    kb.assign(ks, arts["keys"])
    mats = {"light": m["key"], "dark": m["keydark"], "red": m["keyred"]}
    caps = kb.caps("caps", ks, mats, arts["keys"]["white"], TOP, CAPH, 0.9, SCULPT, 1.7, True, 2, skirt=False)
    geo.move(caps, (0, 0, RISE - 0.6))
    out = [*case(m), *ribs(m), caps]
    r, u = (1, 0, 0), (0, 1, 0)
    out.append(plate(m, arts, "bbc", 75.5, 19.8, (393.2, 121.4, RISE + 0.12), r, u))
    z = BOX - 0.8
    out.append(plate(m, arts, "strip", 110.6, 16.2, (373.5, 167.2, z), r, u))
    # second legends on the front of three caps
    for x, y, s, row, w in ((NAV + 2 * U - 0.9, 112, "Pause", 0, 1), (NAV + U, 3 * U, "End", 1, 1), (13.5 * U, 0, "Action", 4, 1.5)):
        h = CAPH + SCULPT[row][0]
        lift = -(U - TOP[1] + 1.0) / 2 * math.tan(math.radians(SCULPT[row][1]))  # the sculpted top tilts
        a, b = (0.55, 2.0), ((TOP[1] - 1.0) / 2 + 0.9, h - 0.9 + lift)
        t = 0.55
        at = (x + (w * U / 2 if w == 1 else 9.0), y + a[0] + (b[0] - a[0]) * t - 0.14, RISE - 0.6 + a[1] + (b[1] - a[1]) * t)
        out.append(mark(m, arts, "f_" + s, 2.8 if s == "Pause" or s == "End" else 2.8, at, r, (0, b[0] - a[0], b[1] - a[1])))
    # a lamp in the right rear corner of three keys, flush in the dished top
    for i, (x, y, w, row) in enumerate(((0, 0, 1.5, 4), (NAV + U - 0.9, 112, 1, 0), (PAD, 4 * U, 1, 1))):
        tw, th = w * U - TOP[0], U - TOP[1]
        dz, tilt = SCULPT[row]
        px, py = tw / 2 - 2.35, th / 2 - 1.85
        z = RISE - 0.6 + CAPH + dz - 0.75 * (1 - (2 * px / tw) ** 2) + py * math.tan(math.radians(tilt))
        dot = geo.cylinder(f"lamp{i}", 1.1, -1.0, 0.14, "z", m["keylamp"], (0, 0), 14)
        geo.move(dot, (x + w * U / 2 + px, y + U / 2 + 0.9 + py, z), (tilt, 0, 0))
        out.append(dot)
    # rear: mouse socket, reset button, cord grommet
    out += button(m)
    out.append(ports.plate("mdface", geo.rrect(12.2, 12.2, 0.8, 1), SOCKET, SZ, Y2 - 3.6, m["plate"], arts["minidin"][0], (12, 12)))
    out.append(ports.grip("kgrommet", ports.relief(9, Y2 - 1, Y2 + 14, 4, 6.4), m["cord"], CORD, -9))
    return [seat(o) for o in out] + feet(m)


def button(m):
    """RESET: a square dished cap with four small bars."""
    y, z = Y2 + 1.2, -0.1

    def ring(g, d, r):
        return geo.xz(geo.rrect(19.4 - 2 * g, 20.0 - 2 * g, r, 1, RESET, z), y + d)

    out = [geo.loft("reset", [ring(0, -6, 1.6), ring(0, -0.6, 1.6), ring(0.6, 0, 1.4), ring(1.9, 0, 1.2), ring(2.6, -0.9, 1.0)], m["kcase"], False, True)]
    return out + [geo.box("resetbar", (7.0, 0.7, 0.7), (RESET, y - 0.65, z + 1.8 * i), m["kcase"], 0) for i in (-1.4, -0.4, 0.6, 1.6)]


def feet(m):
    return [geo.cylinder("kfoot", 7, 0, 2.2, "z", m["rubber"], (x, y), 12) for x in (-205, 205) for y in (24, 178)]


def cord_end():
    return spot(CORD, Y2 + 13, -9)


def socket_at():
    return spot(SOCKET, Y2 - 4.9, SZ)


def far(mat):
    w = X1 - X0

    def lp(i, z):
        return geo.xy(geo.rrect(w - 2 * i, Y1 - Y0 - 2 * i, 3, 1, (X0 + X1) / 2, (Y0 + Y1) / 2), z)

    body = geo.loft("f", [lp(8, lambda x, y: ground(y) + 1), lp(0, lambda x, y: ground(y) + 8), lp(0, -1.5), lp(1.5, 0)], mat)
    out = [body]

    def block(x0, x1, y0, y1, h=9.6):
        a = geo.xy(geo.rrect(x1 - x0, y1 - y0, 1, 1, (x0 + x1) / 2, (y0 + y1) / 2), -1)
        b = geo.xy(geo.rrect(x1 - x0 - 5, y1 - y0 - 4, 1, 1, (x0 + x1) / 2, (y0 + y1) / 2 + 0.8), RISE + h)
        out.append(geo.loft("f", [a, b], mat))

    block(0, 15 * U, 0, 5 * U)
    block(PAD, PAD + 4 * U, 0, 5 * U)
    block(NAV, NAV + 3 * U, 3 * U, 5 * U)
    block(NAV, NAV + 3 * U, 0, U)
    block(NAV + U, NAV + 2 * U, U, 2 * U)
    for a, b in ((0, U), (34.35, 34.35 + 4 * U), (121.95, 121.95 + 4 * U), (209.55, 209.55 + 4 * U), (NAV - 0.9, NAV + 3 * U - 0.9)):
        block(a, b, 112, 112 + U, 10.6)
    top = [(133.8, -1), (141.6, BOX - 1), (Y2, BOX - 1), (Y2, ground(Y2) + 3), (150, ground(150) + 3)]
    out += [geo.prism("f", top, "x", a, b, mat) for a, b in ((-5.6, 10), (308, 436))]
    out.append(geo.prism("f", [(140, -1), (141, 2.6), (Y2, 2), (Y2, ground(Y2) + 3), (150, ground(150) + 3)], "x", 9, 309, mat))
    return [seat(o) for o in out]
