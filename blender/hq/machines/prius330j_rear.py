"""Rear of the system unit. It is drawn lying, as the maker's photos of the opened sister show it: x along the height of the
standing case with its top at +150, z across it with the cover side at +39; `stand_up` then turns it into the frame of the case.
Order of the sockets after the FLORA 330 DK3 of 2001, sockets after the FLORA 330 DC6 of November 1998. Sources:
prius330j.sources.md.
"""

import geo
import ports
from parts import mark

from machines.prius330j_case import D, H, W, b

Y = D - 1.6  # outer face of the rear sheet
ROW = -27.0  # height of the socket row
AT = {
    "par": 43.0,
    "lan": 93.0,
    "kb": 113.0,
    "ms": 128.0,
    "ser": 151.0,
    "usb": 174.0,
    "a0": 187.5,
    "a1": 198.5,
    "a2": 209.5,
    "dc": 220.0,
    "dfp": 243.0,
    "vga": 280.0,
}
OPENINGS = ((158.0, 267.0, 14.0, 31.0), (158.0, 267.0, -9.0, 8.0))
INLET = (57.0, 9.0)
BACK, UP = (-1, 0, 0), (0, 0, 1)


def X(name):
    return H / 2 - (AT[name] if isinstance(name, str) else name)


def stand_up(parts):
    for p in parts:
        geo.move(p, (0, 0, H / 2), (0, -90, 0))
    return parts


def point(name, y, z=ROW):
    """The place of a socket in the frame of the standing case."""
    return (-z, y, H / 2 + X(name))


def sheet(m):
    z = m["zinc"]
    ob = geo.prism("rearsheet", geo.rrect(H - 1.0, W - 1.0, 1.4, 2), "y", Y - 1.2, Y, z)
    x0, x1, z0, z1 = X(146.0), X(9.0), -7.5, 31.0
    tools = [b("c", x0, x1, Y - 5, Y + 2, z0, z1, None)]
    tools += [b("c", X(q), X(p), Y - 5, Y + 2, lo, hi, None) for p, q, lo, hi in OPENINGS]
    c = geo.cylinder
    tools += [
        b("c", X("lan") - 7.6, X("lan") + 7.6, Y - 5, Y + 2, ROW - 6.5, ROW + 6.5, None),
        b("c", X("usb") - 7.1, X("usb") + 7.1, Y - 5, Y + 2, ROW - 8, ROW + 8, None),
    ]
    tools += [
        c("c", r, Y - 5, Y + 2, "y", None, (X(n), ROW), 16)
        for n, r in (("kb", 5.6), ("ms", 5.6), ("a0", 3.4), ("a1", 3.4), ("a2", 3.4), ("dc", 5.0))
    ]
    geo.cut(ob, tools, z)
    lip = [geo.box("lip", (H - 2, 1.0, 1.2), (0, Y + 0.4, s * (W / 2 - 1.8) - 0.6), z, 0) for s in (-1, 1)]
    return [ob, *lip]


def supply(m, arts):
    """Rear wall of the power supply behind its opening: rocker switch, inlet, square holes for the air."""
    z = m["zinc"]
    out = [b("psuwall", X(146.5), X(8.5), Y - 2.6, Y - 1.2, -8, 31.5, z)]
    geo.cut(out[0], [b("c", X(57) - 14, X(57) + 14, Y - 5, Y + 2, -1, 19, None)], z)
    x, h = X(19.0), 9.0
    out.append(geo.box("switchrim", (15, 2.4, 21), (x, Y - 0.4, h - 10.5), m["black"], 0.6, 1))
    rock = [(Y - 1, h - 8), (Y + 2.8, h - 8), (Y + 1.0, h), (Y + 1.4, h + 8), (Y - 1, h + 8)]
    out.append(geo.prism("rocker", rock, "x", x - 5, x + 5, m["dark"]))
    out.append(geo.box("rockdot", (0.8, 0.2, 4.2), (x, Y + 2.35, h - 7), m["bright"], 0))
    ix, iz = X(INLET[0]), INLET[1]
    o, i = ports.iec_outline(30, 23, 5), ports.iec_outline(25, 17.6, 5)
    rim = [(o, Y - 1.4), (o, Y + 1.4), (i, Y + 1.4), (i, Y - 15)]
    out.append(ports.turned("inlet", rim, m["black"], ix, iz, False, True))
    for s in (-1, 1):
        out.append(geo.box("inletear", (10, 1.6, 13), (ix + s * 19, Y - 0.6, iz - 6.5), m["black"], 0.5, 1))
        out += ports.screw(m, arts, ix + s * 20.0, iz, Y + 0.2, 2.6, 1.2)
    out += ports.blades(m, ix, iz, Y)
    out.append(mark(m, arts, "vents", 18.6, (X(112.0), Y - 1.14, iz + 1.0), BACK))
    for q, w in ((12.0, 26.0), (143.0, 26.0), (143.0, -4.0)):
        out += ports.screw(m, arts, X(q), w, Y - 1.2, 3.0, 1.6)
    return out


def sockets(m, arts):
    y = Y
    out = ports.dsub(m, arts, 25, X("par"), ROW, y, "db25")
    out += ports.rj45(m, X("lan"), ROW, y + 0.4)
    for n in ("kb", "ms"):
        out += ports.minidin(m, arts, X(n), ROW, y, n)
    out += ports.dsub(m, arts, 9, X("ser"), ROW, y, male=True)
    for q in (-4.6, 4.6):
        ring = [
            (geo.rrect(w, h, 0.4, 1, 0, 0), d)
            for w, h, d in ((14.4, 7.0, y - 0.4), (14.4, 7.0, y + 0.9), (13.2, 5.8, y + 0.9), (13.2, 5.8, y - 8))
        ]
        out.append(ports.turned("usb", ring, m["steel"], X("usb"), ROW + q, False, False))
        out.append(ports.plate("usbback", geo.rrect(13.2, 5.8, 0.4, 1), X("usb"), ROW + q, y - 7.6, m["void"]))
        out.append(geo.box("tongue", (11, 6, 1.7), (X("usb"), y - 4, ROW + q + 0.5), m["beige"], 0))
    for n in ("a0", "a1", "a2"):
        out += ports.jack(m, X(n), ROW, y, 3.8, 1.8, 1.6, "black")
    ring = [(ports.circle(r, 20), d) for r, d in ((5.4, y - 0.4), (5.4, y + 1.6), (3.3, y + 1.6), (3.0, y - 7))]
    out.append(ports.turned("dcjack", ring, m["black"], X("dc"), ROW, False, True))
    out.append(geo.cylinder("dcpin", 1.05, y - 7, y + 0.4, "y", m["steel"], (X("dc"), ROW), 10, 0.4))
    out += dfp(m, arts, X("dfp"), ROW, y)
    out += ports.dsub(m, arts, 15, X("vga"), ROW, y, "vga", size=(16.8, 8.3, 25.0))
    return out


def dfp(m, arts, x, z, y):
    """The digital flat panel port: ribbon-type socket of 20 contacts between two spring clips and two screws."""
    out = [
        geo.box("dfpframe", (34, 1.4, 10.4), (x, y + 0.1, z - 5.2), m["steel"], 0.4, 1),
        ports.dshell(m, 19.0, 5.6, x, z, y + 0.6, 5.0, 0.6, 0.9),
    ]
    out.append(ports.plate("dfpface", ports.dshape(19.1, 5.7), x, z, y + 3.4, m["print"], arts["dfp"][0], (19.2, 5.8)))
    for s in (-1, 1):
        out.append(geo.box("dfpclip", (2.6, 5.4, 9.6), (x + s * 14.6, y + 2.6, z - 4.8), m["steel"], 0.4, 1))
        out += ports.screw(m, arts, x + s * 18.6, z, y, 2.2, 1.2)
    return out


def slots(m, arts):
    """Two plain blank covers in the openings of the expansion slots, each with its screw."""
    out = []
    for p, q, lo, hi in OPENINGS:
        out.append(b("blank", X(q) - 1.5, X(p) + 1.5, Y - 2.2, Y - 1.2, lo - 0.8, hi + 0.8, m["steel"]))
        for s in (0, 1):
            x = X(p) - 4 if s else X(q) + 4
            out.append(b("blankend", x - 2.5, x + 2.5, Y - 1.3, Y - 0.6, lo + 2, hi - 2, m["steel"], 0.2))
    for q, w in ((151.5, 22.0), (151.5, -4.0), (6.0, -33.5), (294.0, 33.0)):
        out += ports.screw(m, arts, X(q), w, Y, 3.1, 1.7)
    return out


def rear(m, arts):
    return stand_up([*sheet(m), *supply(m, arts), *sockets(m, arts), *slots(m, arts)])


__all__ = ["ROW", "X", "Y", "point", "rear", "stand_up"]
