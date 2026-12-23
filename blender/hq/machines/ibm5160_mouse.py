"""PC Mouse of Mouse Systems (model M3), its metal pad and its serial plug, for the IBM 5160 desk set.

An optical mouse with three buttons that reads a grid printed on the pad. Visi On and Windows 1 are both driven by one.
Mouse frame: origin under its middle, buttons and cord to +Y, millimetres. Sources: ibm5160.sources.md, "Mouse".
"""

import math

import commodore as cbm
import geo
import ports

W, L = 67.0, 95.0
JOINT, REAR, FRONT, CREASE = 8.0, 31.0, 21.5, 2.0  # joint of the halves; heights at both ends; where the top starts to fall
BUTTONS, BW, BL, BY = (-20.5, -0.5, 19.5), 12.2, 34.0, 23.5
PAD = (235.0, 197.0, 2.0)
CORD = (0.0, L / 2, 9.0)
RIGHT, UP = (1, 0, 0), (0, 1, 0)


def ztop(y):
    return REAR - max(y - CREASE, 0) * (REAR - FRONT) / (L / 2 - CREASE)


def half(name, pts, mat):
    ob = geo.prism(name, ports.rounded(pts, 4.5, 3), "x", -W / 2, W / 2, mat, 4.0, 3)
    geo.shade(ob, math.radians(40))
    return ob


def on_top(name, w, ln, x, y, rows, mat):
    """Long button shape on the sloping top; rows = [(inset, lift)]."""
    loops = [geo.xy(geo.rrect(w - 2 * i, ln - 2 * i, (w - 2 * i) / 2 - 0.01, 6, x, y), lambda a, b, d=d: ztop(b) + d) for i, d in rows]
    ob = geo.loft(name, loops, mat, False, True)
    geo.shade(ob, math.radians(50))
    return ob


def mouse(m, arts):
    h = L / 2
    base = geo.prism("mbase", geo.rrect(W, L, 4.4, 4), "z", 1.0, JOINT - 0.4, m["msoft"], 0.7, 1)
    core = geo.prism("mjoint", geo.rrect(W - 1.4, L - 1.4, 4, 4), "z", JOINT - 1.0, JOINT + 1.0, m["mline"], 0)
    top = half("mtop", [(-h, -8), (h, -8), (h, FRONT), (CREASE, REAR), (-h, REAR)], m["msoft"])
    geo.cut(top, [geo.box("c", (W + 9, L + 9, 24), (0, 0, JOINT - 23.6), None, 0)], m["msoft"])
    out = [base, core, top]
    for x in BUTTONS:
        out.append(on_top("mgap", BW + 1.0, BL + 1.0, x, BY, [(0, -0.6), (0, 0.06)], m["mline"]))
        out.append(on_top("mbutton", BW, BL, x, BY, [(0, -0.4), (0, 1.2), (0.5, 1.9), (1.5, 2.3)], m["mbutton"]))
    out.append(cbm.plate(m, arts, "pcmouse", 23, 12, (17.0, -33.0, REAR + 0.1), RIGHT, UP))
    for y in (-34, 36):
        out.append(geo.box("mfoot", (50, 13, 1.2), (0, y, 0), m["rubber"], 0))
    out.append(geo.cylinder("mboot", 2.6, h - 3, h + 1.5, "y", m["mcord"], (CORD[0], CORD[2]), 12, 0.4))
    return out


def pad(m, arts):
    w, d, t = PAD
    rim = geo.prism("pad", geo.rrect(w, d, 9, 5), "z", 0, t, m["padrim"], 0.4, 1)
    return [rim, cbm.plate(m, arts, "pad", w - 4, d - 4, (0, 0, t + 0.08), RIGHT, UP)]


def serial_box(m, x, y, z):
    """The converter in the cord: a box with a 25-pin socket, standing on end in the serial card. Returns parts and where the cord leaves."""
    s = [(16.0, 40.0, 1.0, 6.0), (16.0, 40.0, 1.0, 11.0), (19.6, 47.0, 1.4, 11.2), (19.6, 47.0, 1.4, 58.0), (17.0, 42.0, 1.4, 66.0)]
    out = [ports.grip("sbox", [(w, h, r, y + e) for w, h, r, e in s], m["msoft"], x, z)]
    out.append(geo.box("snose", (12.4, 6.6, 53.0), (x, y + 3.4, z - 26.5), m["steel"], 0.6, 1))
    for q in (-1, 1):
        out.append(geo.cylinder("sscrew", 2.6, y + 6, y + 12, "y", m["steel"], (x, z + q * 23.5), 10, 0.4))
    # socket for the lead of its small mains adapter, which is left out like the other mains leads
    out += [ports.turned("sjack", [(ports.circle(4.6, 20), y + 66.05), (ports.circle(4.4, 20), y + 66.1)], m["void"], x, z - 5, False, True),
            ports.turned("sjackpin", [(ports.circle(2.7, 16), y + 66.1), (ports.circle(2.7, 16), y + 66.4), (ports.circle(1.5, 16), y + 66.4)], m["steel"], x, z - 5)]  # fmt: skip
    return out, (x, y + 66.0, z + 15.5)


def far(mat):
    h = L / 2
    return [geo.prism("f", [(-h, 1), (h, 1), (h, FRONT), (CREASE, REAR), (-h, REAR)], "x", -W / 2, W / 2, mat, 2.0, 1)]


def far_pad(mat):
    return [geo.prism("f", geo.rrect(PAD[0], PAD[1], 9, 2), "z", 0, PAD[2], mat, 0)]
