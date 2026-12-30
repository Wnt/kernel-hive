"""Rear of the HP Visualize B160L, seen from behind (+x is on the left), sorted by what each piece belongs to.

  plate     rear plate of the main tray with its handle, legends, lock loop, card bay and the covers of the two empty slots
  screws    the four thumbscrews
  ports     recessed sheet with the sockets of the main board, which leaves with the board
  scsi      sheet of the storage tray with the narrow SCSI socket and the blank wide place
  inlet     mains inlet of the power supply
  fill      dark stand-ins behind the openings, for the closed model only

Owner's guide page 24: wide SCSI is an option board on the B160L (Figure 66 on page 165 shows the blank plate) and
100BaseT belongs to the B132L+ and B180L only, so their socket and label are left out.
"""

import math

import geo
import hp_ports as hpp
import ports as pt
from hp_ports import EDGE, HOLES, LEGEND, SCSI, SLOTS, TRAY, Y
from parts import mark

T = 2.2  # rear plate
LEFT, UP = (-1, 0, 0), (0, 0, 1)
PORTS, SCSIW, BAY, INLET = (
    (-58, 177, 22.6, 59.4),
    (60.4, 194, 71.2, 88.6),
    (-188.6, -86, 58, 101.6),
    (-119.4, -86, 17.6, 58.5),
)
YS, YB = Y - 7.0, Y - 15.0  # faces of the SCSI sheet and of the card bay
SLOTZ = (92.6, 75.4)


def _open(ob, y, r, deep=30.0, inner=None, grow=0.0):
    x0, x1, z0, z1 = r
    box = geo.box("c", (x1 - x0 + 2 * grow, deep, z1 - z0 + 2 * grow), ((x0 + x1) / 2, y, z0 - grow), None, 0)
    geo.cut(ob, [box], inner)


def recess(name, r, y, mat, y1=Y - T - 0.15, t=1.0, sides="lrtb"):
    """Sheet-metal tub that opens to the rear; its floor's face is at `y`."""
    x0, x1, z0, z1 = r
    a, b = t if "r" in sides else 0, t if "l" in sides else 0
    c, d = t if "b" in sides else 0, t if "t" in sides else 0
    ob = geo.box(
        name, (x1 - x0 + a + b, y1 - y + t, z1 - z0 + c + d), ((x0 - a + x1 + b) / 2, (y - t + y1) / 2, z0 - c), mat, 0
    )
    q = 0.02
    geo.cut(ob, [geo.box("c", (x1 - x0 + (0 if a else 9), y1 - y + 9, z1 - z0 + (0 if c and d else 9)),
                         ((x0 + x1) / 2 - (0 if a else 4.4), (y + y1 + 9) / 2, z0 + q - (0 if c else 9)), None, 0)])  # fmt: skip
    return ob


def text(m, arts, name, area):
    x0, z0, x1, z1 = area
    at = ((x0 + x1) / 2, Y + 0.56, (z0 + z1) / 2)
    return geo.decal("d_" + name, x0 - x1, z1 - z0, at, LEFT, UP, m["decal"], arts[name][0])


def plate(m, arts):
    ob = geo.prism("plate", EDGE, "y", Y - T, Y, m["case"])
    for r in (PORTS, SCSIW, BAY, INLET):
        _open(ob, Y, r)
    for x, z in SLOTS:
        _open(ob, Y, (x - 3.1, x + 3.1, z - 1.6, z + 1.6), 12)
    _open(ob, Y, (122.6, 136.0, 98.4, 114), 12)  # notch for the upper thumbscrew's clip
    geo.cut(ob, [geo.prism("h", pt.circle(r, 10 if r > 2 else 8, x, z), "y", Y - 6, Y + 3, None) for x, z, r in HOLES])
    geo.shade(ob, math.radians(38))
    p = [ob]
    p.append(geo.box("legend", (134.5, 0.8, 7.0), (127.3, Y + 0.1, 89.1), m["case"], 0.25, 1))
    p.append(geo.box("legend", (242.6, 0.8, 8.2), (58.8, Y + 0.1, 59.7), m["case"], 0.25, 1))
    p += [text(m, arts, "scsi", SCSI), text(m, arts, "rear", LEGEND)]
    p += [mark(m, arts, n, h, (x, Y + 0.06, z), LEFT) for n, h, x, z in
          (("ac", 29.0, -73.2, 46.0), ("esd", 19.4, -190.4, 19.8), ("1", 6.0, -79.0, 93.4), ("2", 6.0, -78.0, 73.4))]  # fmt: skip
    # handle, clip of the upper thumbscrew, the lock loop
    pts = [
        (-71.4, Y - 2, 98.4),
        (-71.0, Y + 12, 98.4),
        (-69.6, Y + 22, 94),
        (-69.4, Y + 24, 60),
        (-69.6, Y + 22, 28),
        (-71, Y + 12, 23.4),
        (-71.4, Y - 2, 23.4),
    ]
    p.append(geo.tube("handle", pts, 3.9, m["steel"], 12, 4))
    clip = [(136, 111), (136, 102.4), (134, 99.6), (129.3, 98.6), (124.6, 99.6), (122.6, 102.4), (122.6, 111)]
    p.append(geo.prism("clip", clip, "y", Y - 3.4, Y - 1.6, m["steel"], 0.2, 1))
    for z in (101.4, 19):  # the corners behind the right-hand thumbscrews
        p.append(geo.box("corner", (13, 1.5, 18), (-213, Y - 9, z - 9), m["steel"], 0.3, 1))
    arc = [math.pi * i / 14 for i in range(15)]
    loop = [(166 + 11.2 * math.cos(a), Y - 2 + 14 * max(0, math.sin(a)) ** 0.7) for a in arc]
    hole = [(166 + 7.4 * math.cos(a), Y + 0.4 + 7.6 * max(0, math.sin(a)) ** 0.7) for a in arc]
    ring = geo.prism("loop", loop, "z", 105.4, 107.6, m["steel"])
    geo.cut(ring, [geo.prism("c", hole, "z", 100, 112, None)])
    return [*p, ring, *bay(m)]


def bay(m):
    """Recess of the two card slots and, open below it, of the mains inlet."""
    ob = recess("bay", BAY, YB, m["rear"], sides="lrt")
    for z in SLOTZ:
        _open(ob, YB, (-185.4, -95.6, z - 6.3, z + 6.3), 6)
    p = [
        ob,
        geo.box("bayside", (1, Y - T - 0.15 - YB + 1, 41.0), (-119.9, (YB - 1 + Y - T - 0.15) / 2, 17.0), m["case"], 0),
    ]
    p.append(
        geo.box("bayside", (1, Y - T - 0.15 - YB + 1, 41.0), (-85.5, (YB - 1 + Y - T - 0.15) / 2, 17.0), m["case"], 0)
    )
    p.append(
        geo.box("bayside", (70, Y - T - 0.15 - YB + 1, 1), (-154, (YB - 1 + Y - T - 0.15) / 2, 57.0), m["rear"], 0)
    )
    face = geo.box("bayside", (33.4, 1, 41), (-102.7, YB - 0.5, 17.3), m["case"], 0)  # painted sheet round the inlet
    _open(face, YB, (-114.7, -94.5, 32.2, 60.4), 9)
    p.append(face)
    for z in SLOTZ:  # both slots empty: plain pressed covers (c74, c85; owner's guide page 14)
        p.append(geo.box("cover", (93, 0.9, 13.4), (-140.8, YB - 1.6, z - 6.9), m["steel"], 0.2, 1))
        p.append(geo.box("cover", (87.6, 1.6, 10.4), (-140.8, YB - 0.6, z - 5.2), m["steel"], 0.7, 2))  # pressed field
    p.append(geo.cylinder("stud", 1.6, -187, -180.5, "x", m["brass"], (YB + 5, 84.2), 10))
    ledge = [
        (-88, 33),
        (-88, 29.6),
        (-93.4, 29.6),
        (-95.4, 26.6),
        (-113.8, 26.6),
        (-115.8, 29.6),
        (-119, 29.6),
        (-119, 33),
    ]
    p.append(geo.prism("ledge", ledge, "y", YB - 1, YB + 7, m["case"], 0.4, 1))
    p.append(geo.box("ledge", (33.4, 14.6, 1.0), (-102.7, YB + 6.4, 16.8), m["case"], 0))
    return p


def screws(m):
    at = ((129.3, 105, Y - 1.6), (205.4, 26.6, Y), (-213.4, 101.6, Y - 8), (-210.6, 21.4, Y - 8))
    return [hpp.thumb(m, x, z, y) for x, z, y in at]


VENTS = (
    [(121 - 8 * i, 58.0) for i in range(5)]
    + [(117 - 8 * i, 51.4) for i in range(4)]
    + [(121 - 8 * i, 44.2) for i in range(5)]
)
VENTS += [(24.6 - 8 * i, 55.6) for i in range(7)]


def ports(m, arts):
    """The main board's sheet: two rows of sockets."""
    y, p = TRAY, []
    ob = recess("tub", PORTS, y, m["rear"])
    holes = [geo.prism("h", pt.circle(2.75, 10, x, min(z, 56.4)), "y", y - 5, y + 2, None) for x, z in VENTS]
    geo.cut(ob, [*holes, geo.prism("h", pt.circle(1.5, 10, 77.2, 51.4), "y", y - 5, y + 2, None)])
    geo.cut(ob, [geo.box("c", (17.6, 9, 15.4), (43.8, y, 26.3), None, 0)])
    p.append(ob)
    for x in (161.0, 144.6):  # line in, line out in their hexagon nuts
        p.append(
            pt.turned("jnut", [(pt.circle(4.9, 6), y), (pt.circle(4.9, 6), y + 2.2)], m["brass"], x, 53.6, False, True)
        )
        p += pt.jack(m, x, 53.6, y + 2, 3.2, 1.9, 2.4, "brass")
        p[-1] = pt.plate("ahole", pt.circle(1.9, 12), x, 53.6, y + 3.2, m["black"])
    p += pt.dsub(m, arts, 25, 152.0, 34.0, y, "db25")
    p += pt.dsub(m, arts, 0, 102.0, 34.0, y, "evc", size=(25.2, 8.3, 34.8))
    p.append(geo.cylinder("toc", 1.5, y, y + 1.2, "y", m["blue"], (77.2, 34.0), 10, 0.3))
    for z in (50.6, 35.6):
        ring = [(pt.circle(r, 20), y + d) for r, d in ((6.7, -0.5), (6.7, 1.6), (6.0, 2.4), (4.8, 1.0), (4.8, -1))]
        p.append(pt.turned("ps2ring", ring, m["steel"], 65.0, z))
        p.append(pt.plate("ps2", pt.circle(4.8, 20), 65.0, z, y + 0.3, m["print"], arts["minidin"][0], (9.6, 9.6)))
    p += pt.rj45(m, 43.8, 34.0, y + 0.8, 17.0, 14.8)
    p += pt.screw(m, arts, 30.0, 50.0, y, 2.9, 1.8)
    p += hpp.dee(m, arts, 5.0, 34.4, y)
    for z in (52.6, 34.4):
        p += pt.dsub(m, arts, 9, -40.6, z, y, male=True)
    return p


def scsi(m, arts):
    """Narrow socket, a screw, and the blank plate where a wide SCSI board would bring its socket out."""
    y, up = YS, 0.8
    p = [recess("tub", SCSIW, y, m["rear"])]
    p.append(geo.box("bracket", (55.6, up, 13.2), (163.6, y + up / 2, 72.8), m["steel"], 0.2, 1))
    p.extend(hpp.high_density(m, arts, "hd50", 164.2, 79.6, y + up, 33.4, 38.2))
    for x, q in ((186.2, 1), (142.4, -1)):
        p.append(geo.box("hdear", (1.6, 7.0, 11.6), (x - q * 0.6, y + 4, 73.8), m["steel"], 0.3, 1))
        for z in (73.8, 84.6):
            p.append(geo.box("hdear", (5.4, 7.0, 0.9), (x + q * 1.8, y + 4, z), m["steel"], 0, 1))
        p += pt.screw(m, arts, x + q * 3.0, 79.6, y + up, 1.9, 1.4, n=10)
    p.append(geo.cylinder("torx", 3.7, y, y + 2.6, "y", m["brass"], (131.2, 79.6), 18, 0.9))
    p.append(mark(m, arts, "cross", 4.4, (131.2, y + 2.65, 79.6), LEFT))
    p.append(geo.box("bracket", (65.0, up, 13.2), (93.6, y + up / 2, 72.8), m["steel"], 0.2, 1))
    k = 1.6
    field = [(pt.dshape(49.6 - 2 * a, 10.4 - 2 * a, 2.4), y + up + d) for a, d in ((0, -0.2), (0, 0.2), (k * 0.6, 0.9))]
    p.append(pt.turned("blank", field, m["steel"], 94.0, 79.4, False, True))
    for x in (122.6, 65.0):
        p += pt.screw(m, arts, x, 79.4, y + up, 2.5, 1.5, n=12)
    return p


def inlet(m):
    """C14 inlet on end."""
    y = YB
    ob = geo.box("inlet", (19.6, 14, 27.4), (-104.6, y - 4.6, 32.6), m["black"], 0.6, 1)
    hole = [(-c, a) for a, c in pt.iec_outline(24.6, 16.8, 4.6)]
    geo.cut(ob, [geo.prism("c", pt.at(hole, -104.6, 46.3), "y", y - 10, y + 8, None)])
    return [ob, *(geo.move(b, (-104.6, 0, 46.3), (0, 90, 0)) for b in pt.blades(m, 0, 0, y + 1.8))]


def fill(m):
    d = m["dark"]
    core = geo.prism(
        "fill_core",
        [(205, 113), (205, 98), (215, 96), (214, 19), (199, 17), (199, 8), (-219, 8), (-219, 113)],
        "y",
        Y - 6.6,
        Y - 5,
        d,
    )
    for r in (PORTS, SCSIW, BAY, INLET):
        _open(core, Y, r, grow=1.2)
    for z in (93, 1):  # the corner brackets behind the thumbscrews stay in sight
        _open(core, Y, (-230, -205, z, z + 34 if z > 9 else 21))
    x0, x1, z0, z1 = PORTS
    p = [core, geo.box("fill_ports", (x1 - x0, 1, z1 - z0), ((x0 + x1) / 2, TRAY - 14, z0), d, 0)]
    p.append(geo.box("fill_bay", (100, 1, 40), (-137, YB - 5, 60), d, 0))
    return p


def rear(m, arts):
    return {"plate": plate(m, arts), "screws": screws(m), "ports": ports(m, arts), "scsi": scsi(m, arts),
            "inlet": inlet(m), "fill": fill(m)}  # fmt: skip
