"""Three-button Acorn mouse. Local frame: x 0 in the middle, y 0 the palm end, +y towards the cord."""

import math

import geo
import ports

W, L = 66.0, 100.0
KINK, TOPZ, PALM, NOSE = 52.0, 33.0, 30.0, 16.0  # where the back bends; heights there, at the palm, at the cord
SLOPE = (TOPZ - NOSE) / (L - KINK)
CORD = (9.0, L, 8.0)


def top(y):
    return TOPZ - SLOPE * (y - KINK) if y > KINK else PALM + (TOPZ - PALM) * y / KINK


def plan(g, r=7.0):
    """Outline with rounded corners, `g` inside the edge, and the two places where the back bends."""
    pts = geo.rrect(W - 2 * g, L - 2 * g, r - g, 4, 0, L / 2)
    return [*pts[:5], (W / 2 - g, KINK), *pts[5:15], (g - W / 2, KINK), *pts[15:]]


KNEE = (5, 16)  # their places in the list


def mouse(m):
    k = m["mousec"]
    split = 0.70  # height of the seam as a part of the height
    r = 2.4

    def ring(g, f):
        return geo.xy(plan(g), lambda x, y: f(y))

    def seam(y):
        return top(y) * split

    low = geo.loft("mlow", [ring(2.4, lambda y: 0.8), ring(0.6, lambda y: 2.2), ring(0.4, lambda y: 3.4), ring(0.4, lambda y: seam(y) - 0.25)], k, True, False)
    gap = geo.loft("mgap", [ring(1.0, lambda y: seam(y) - 0.6), ring(1.0, lambda y: seam(y) + 0.6)], m["grout"], False, False)
    ups = [ring(1.0, lambda y: seam(y) + 0.25), ring(0, lambda y: seam(y) + 0.25)]
    ups += [ring(g, lambda y, a=a: top(y) - a) for g, a in reversed(geo.edge_arc(r, 3))]
    out = [low, gap, geo.loft("mup", ups, k, False, False)]
    last, (a, b) = ups[-1], KNEE
    n = len(last)
    for idx in (range(a, b + 1), [*range(b, n), *range(0, a + 1)]):  # the bent back, as two flat faces
        out.append(geo.face("mtop", [last[q] for q in idx], (0, 0, 1), k))
    # button panel: a flat field a little below the back, edged by a fine line
    tilt = -math.degrees(math.atan(SLOPE))
    y0, y1 = 55.0, 86.5

    def lay(ob, y):
        return geo.move(ob, (0, y, top(y)), (tilt, 0, 0))

    ln = (y1 - y0) / math.cos(math.radians(tilt))
    yc = (y0 + y1) / 2
    for w, d, x, y in ((57, 0.35, 0, ln / 2), (57, 0.35, 0, -ln / 2), (0.35, ln, 28.5, 0), (0.35, ln, -28.5, 0)):
        out.append(lay(geo.box("mline", (w, d, 0.06), (x, y, -0.01), m["grout"], 0), yc))
    for x in (-19.6, 0, 19.6):
        out.append(lay(geo.box("mbgap", (14.4, 16.8, 0.05), (x, 0, 0.0), m["black"], 0), 74.5))
        p = [(-7.9, -0.3), (-7.9, 1.0), (-7.5, 1.5), (3.0, 1.9), (7.5, 1.1), (7.9, 0.7), (7.9, -0.3)]
        out.append(lay(geo.prism("mbtn", p, "x", x - 6.75, x + 6.75, m["mbutton"], 0.35, 1), 74.5))
    x, y, z = CORD
    out.append(ports.grip("mrelief", ports.relief(8.6, y - 1, y + 17, 6, 5.8), m["cord"], x, z))
    return out


def far(mat):
    pts = [(0, 1), (0, PALM), (KINK, TOPZ), (L, NOSE), (L, 1)]
    return [geo.prism("f", pts, "x", -W / 2, W / 2, mat)]
