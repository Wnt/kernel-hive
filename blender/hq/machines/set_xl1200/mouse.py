"""Three-button mouse Logitech P7-3F of the Symbolics XL1200's console. Outline 66.7 x 95.2 x 25.4 mm: MEASURED by the Computer History
Museum on its P7-3F-SS01. The shape follows small pictures: a box with a flat top that falls towards the lead, and three square dark keys
beside each other at the lead's end. Its side and underside are estimates.

Own frame: x 0 the middle, lead at +Y, the table at z 0."""

import math

import geo

W, D, H = 66.7, 95.2, 25.4
NOSE = 15.0  # height at the end of the lead
LOW = 0.9
CORD = (0.0, D / 2 + 8, 8.0)


def top_z(y):
    """The top is level over the palm, then falls to the nose."""
    y0 = -8.0
    return H if y < y0 else H - (H - NOSE) * (y - y0) / (D / 2 - y0)


def mouse(m):
    y0, y1 = -D / 2, D / 2

    def ring(q, drop, level=None, r=5.0):
        out = []
        for x, y in geo.rrect_n(W - 2 * q, D - 2 * q, max(r - q, 1.0), 4, 6):
            out.append(geo.Vector((x, y, level if level is not None else top_z(y) - drop)))
        return out

    loops = [
        ring(2.2, 0, LOW),
        ring(0.6, 0, LOW + 0.3),
        ring(0, 0, LOW + 1.4),
        ring(0.5, 0, 7.0),
        ring(0.6, 0, 7.15),
        ring(1.2, 3.0),
        ring(1.6, 1.2),
        ring(2.6, 0.25),
        ring(3.8, 0),
    ]
    out = [geo.loft("mouse", loops, m["shell"], True, True)]
    geo.shade(out[0], math.radians(34))
    line = [ring(0.42, 0, 6.8), ring(0.42, 0, 7.3)]
    out.append(geo.loft("mouse_line", line, m["slit"], False, False))
    a = math.degrees(math.atan2(NOSE - H, y1 + 8.0))
    for x in (-19.6, 0.0, 19.6):
        y = 29.0
        frame = geo.box("mouse_gap", (17.4, 14.4, 0.7), (0, 0, -0.5), m["void"], 0.0)
        key = geo.box("mouse_key", (16.2, 13.2, 2.6), (0, 0, -0.9), m["mousekey"], 0.9, 2)
        out += [geo.move(q, (x, y, top_z(y)), (a, 0, 0)) for q in (frame, key)]
    out.append(geo.box("mouse_pad", (40, 6, 1.0), (0, y0 + 14, 0), m["rubber"], 0.3, 1))
    out.append(geo.box("mouse_pad", (40, 6, 1.0), (0, y1 - 14, 0), m["rubber"], 0.3, 1))
    out.append(geo.cylinder("mouse_relief", 3.0, y1 - 1.6, y1 + 9, "y", m["tan"], (0, CORD[2]), 12, 0.6))
    return out


def far(mat):
    prof = [(-D / 2, 1), (D / 2, 1), (D / 2, NOSE), (-8, H), (-D / 2, H)]
    return [geo.prism("f", prof, "x", -W / 2, W / 2, mat)]
