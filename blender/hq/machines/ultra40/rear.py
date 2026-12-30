"""Ultra 40 tower, rear: what differs from the Ultra 45's, whose case it shares (ultra45_rear).

Positions were read off Sun's Ultra40_rear_zoom.jpg at 5.124 px a mm; the same hole fields lie in the same places to 0.5 mm.
"""

import geo
from machines.ultra20 import desk as ultra
from machines.ultra20 import ports
from machines.ultra40 import live
from machines.ultra45 import rear
from machines.ultra45.case import block, rect

PLATE, CARDS, ell, dim, supply = rear.PLATE, rear.CARDS, rear.ell, rear.dim, rear.supply
RIVETS = tuple(q for q in rear.RIVETS if q[0] != -56.2)  # the two beside the Ultra 45's lock slot are not there
STAPLE, HOLES = (-69.8, 247.7), ((-57.8, 186.2), (-57.8, 84.9))
JACKS = (  # x, z, colour
    (65.1, 388.9, "in"), (52.9, 388.9, "rose"), (65.1, 373.2, "orange"), (52.9, 373.2, "out"),
    (65.1, 357.6, "white"), (52.9, 357.6, "coal"),
)  # fmt: skip
SPDIF = ((342.3, "optout", "coal"), (326.3, "optin", "amberjack"))
USB = [(x, z) for z in (267.9, 248.9, 229.9) for x in (67.6, 59.9)]
VIDEO, SCREW = (44.2, 146.2), 145.1
IO = (45.3, 217.3, 28.4, 190.1)  # left, bottom, width, height of the printed field


def field():
    """The big field reaches further down here; two round holes and the staple's slot take the place of some cells."""
    own, _, _ = rear.fields()
    rows = {r: (0, 13) for r in range(45)}
    rows |= {r: (0, 11 + r % 2) for r in range(33, 41)}
    rows |= {r: (11, 13) for r in range(45, 74)}
    rows |= {49: (13, 13), 50: (12, 13), 70: (12, 13), 71: (13, 13)}
    out = rear.Holes(rows, *own.at, *own.step)
    out.tight = True
    return out


def panel(m, arts):
    x, z = STAPLE
    cuts = [rect(x - 2.2, x + 2.2, z - 15.4, z + 15.4, 2.1, 5), *(rear.ring(*q, 2.1, 16) for q in HOLES)]
    return rear.panel(m, arts, field(), RIVETS, cuts, staple)


def staple(m):
    """The padlock staple is pushed in: in the photo its slot is dark with only the bar's grey glint."""
    (x, z), y = STAPLE, rear.PANEL
    out = [block("fill_staple", x - 3, x + 3, y - 7, y - 6, z - 17, z + 17, m["dark"]),
           geo.tube("staple", [(x, y - 3.4, z - 13), (x, y - 3.4, z + 13)], 1.7, m["dark"], 8, 1)]  # fmt: skip
    return out + [geo.cylinder("fill_hole", 2.3, y - 1.4, y - 1.1, "y", m["dark"], q, 12) for q in HOLES]


def io(m, arts, box):
    p, y = [], PLATE
    x, z, w, h = box  # stored lying down: the picture's left is the plate's lower end
    p.append(geo.decal("io", h, w, (x + w / 2, y + 0.06, z + h / 2), (0, 0, -1), (-1, 0, 0), m["decal"], arts["io"][0]))
    for x, z, c in JACKS:
        p += ultra.jack(m, arts, (x, z), y, 1, c, 3.6)[:2]
        p.append(geo.face("hole", [(q, y + 0.35, v) for q, v in rear.ring(x, z, 1.8)], (0, 1, 0), m["dark"]))
    for z, optical, coax in SPDIF:
        p += toslink(m, arts, 65.7, z, y, optical) + rca(m, arts, 52.1, z, y, coax)
    p += rear.network(m, arts, 64.3, 299.0, y, live.NETWORK)
    for x, z in USB:
        p += rear.lined(m, arts, "usbk", rect(x - 2.75, x + 2.75, z - 6.35, z + 6.35, 0.3, 1), y)
    return p


def toslink(m, arts, x, z, y, name):
    """Optical socket: a black frame with a coloured, crossed shutter set back in it."""
    a, b = rect(x - 4.35, x + 4.35, z - 5.1, z + 5.1, 0.3, 1), rect(x - 3.5, x + 3.5, z - 3.9, z + 3.9, 0.3, 1)
    rows = [geo.xz(a, y - 0.5), geo.xz(a, y + 1.0), geo.xz(b, y + 1.0), geo.xz(b, y + 0.2)]
    return [geo.loft("opt", rows, m["dark"], False, False), ports.plate(m, arts, name, b, y + 0.25)]


def rca(m, arts, x, z, y, colour):
    """Phono socket: nickel collar, coloured insulator, hole."""

    def at(r, d):
        return geo.xz(rear.ring(x, z, r, 20), y + d)

    out = [
        geo.loft(
            "rca", [at(4.4, -0.5), at(4.4, 7.4), at(4.1, 7.8), at(3.3, 7.8), at(3.1, 7.2)], m["steel"], False, False
        )
    ]
    out.append(
        ultra.paint(geo.loft("rcai", [at(3.1, 7.3), at(1.6, 7.3), at(1.6, 5.0)], None, False, False), m, arts, colour)
    )
    out.append(geo.face("hole", [(q, y + 5.2, v) for q, v in rear.ring(x, z, 1.7)], (0, 1, 0), m["dark"]))
    return out


def cards(m, arts):
    """The third slot, PCI-E 1, holds the graphics card: two DVI-I sockets and the three-pin stereo socket on a dark bracket."""
    p, y, z = rear.covers(m, 2), CARDS, SCREW
    p.append(ultra.paint(block("bracket", -31.6, 65.6, y - 1.0, y + 0.1, z - 6.6, z + 6.6, None), m, arts, "bracket"))
    for x in (VIDEO[0], 3.4):
        p += ports.dvi(m, arts, x, VIDEO[1], y + 0.1)
    return p + ports.svideo(m, arts, -23.1, 145.6, y - 0.6)
