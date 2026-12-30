"""Rear of the Iomega Jaz: the recessed panel with two SCSI sockets, ID switch, termination, supply socket and switch, and the leads.
Seen from the front, x to the right: the ID switch is at +x. Frame of jaz1gb.shell unless said otherwise."""

import math

import geo
import ports
from parts import mark

D = 207.0
DEEP = 6.6  # of the recess
Y = D - DEEP
SOCKET, UPPER, LOWER = 16.8, 22.4, 10.4  # middle of the SCSI sockets and their heights
PWR = (-34.2, 15.0)
SWITCH = (-57.4, -42.0, 8.6, 17.4)
STATION = (-600.0, 60.0, 720.0)  # where the drive stands in the station of tdz2000: kumppanit.json
HOST = (30.0, 275.0, 304.4)  # SCSI socket of the tower: layout.json
BACK = (-1, 0, 0)  # reading direction of a print seen from behind


def recess():
    return geo.box("s", (122, 2 * DEEP, 26.5), (0, D - DEEP + DEEP, 4.0), None, 0)


def panel(m, arts):
    d = m["dark"]
    out = []
    for z in (UPPER, LOWER):
        out.append(geo.box("hdplate", (51, 0.6, 10.6), (SOCKET, Y + 0.3, z - 5.3), m["steel"], 0))
        out += socket(m, arts, z)
        out += [_screw(m, SOCKET + s * 23.6, z) for s in (-1, 1)]
    # ID switch: a black block with a figure in its window and a push key above and below
    x, z0, z1 = 49.5, 13.6, 27.6
    out.append(geo.box("idblock", (12.6, 2.2, z1 - z0), (x, Y + 0.9, z0), m["black"], 0.4, 1))
    out.append(ports.plate("digit", geo.rrect(4, 5, 0.3, 1), x, 20.6, Y + 2.08, m["print"], arts["digit"][0], (4, 5)))
    out += [geo.box("idkey", (4.6, 1.6, 2.6), (x, Y + 2.3, z), m["wheel"], 0.4, 1) for z in (14.4, 24.2)]
    out.append(mark(m, arts, "idtext", 1.9, (49.0, Y + 0.12, 8.2), BACK))
    # termination: a lamp and a slide of three places
    out.append(geo.cylinder("termlamp", 1.5, Y - 0.5, Y + 0.9, "y", m["lampoff"], (-12.8, 10.5), 14, 0.5))
    out.append(geo.box("termslot", (6.8, 0.2, 2.6), (-19.3, Y + 0.05, 9.2), d, 0))
    out.append(geo.box("termslide", (2.2, 1.6, 2.2), (-19.3, Y + 0.6, 9.4), m["black"], 0.2, 1))
    out += [
        mark(m, arts, n, h, (x, Y + 0.12, z), BACK)
        for n, h, x, z in (("ways", 1.4, -19.3, 13.3), ("term", 2.0, -17.6, 17.2), ("term_sign", 1.9, -17.6, 20.8))
    ]
    # supply socket and rocker
    x, z = PWR
    c = ports.circle
    out.append(
        ports.turned(
            "pwring",
            [(c(6.6, 24), Y - 0.5), (c(6.6, 24), Y + 1.6), (c(5.8, 24), Y + 1.6), (c(5.2, 24), Y - 2)],
            m["steel"],
            x,
            z,
        )
    )
    out.append(ports.plate("pwrface", c(5.5, 24), x, z, Y + 0.5, m["print"], arts["power"][0], (11, 11)))
    out.append(mark(m, arts, "pwr", 2.1, (x, Y + 0.12, 25.6), BACK))
    x0, x1, z0, z1 = SWITCH
    out.append(geo.box("rockerbed", (x1 - x0, 0.6, z1 - z0), ((x0 + x1) / 2, Y + 0.2, z0), d, 0))
    xm = (x0 + x1) / 2
    pts = [(x0 + 0.7, Y), (x0 + 0.7, Y + 1.4), (xm, Y + 2.0), (x1 - 0.7, Y + 4.2), (x1 - 0.7, Y)]  # pressed at I
    out.append(geo.prism("rocker", pts, "z", z0 + 0.7, z1 - 0.7, m["black"], 0.3, 1))
    out += [mark(m, arts, n, 1.7, (q, Y + 0.12, 20.4), BACK) for n, q in (("off", x1 - 2.6), ("on", x0 + 2.8))]
    return out


def socket(m, arts, z):
    """High-density 50-way socket with a spring latch at each end; its shell is that of ports.scsi50."""
    d, y, c = ports.dshape, Y + 0.5, m["steel"]
    f, o, q = d(32.2, 5.8, 0.8), d(34.0, 7.6, 1.2), d(35.6, 8.6, 1.4)
    out = [
        ports.turned(
            "hdshell",
            [(q, y - 0.4), (q, y + 0.5), (o, y + 0.7), (o, y + 5.2), (f, y + 5.2), (f, y + 0.5)],
            c,
            SOCKET,
            z,
        )
    ]
    out.append(ports.plate("hdface", f, SOCKET, z, y + 4.4, m["print"], arts["scsi50"][0], (32.4, 6.2)))
    for s in (-1, 1):
        a = SOCKET + s * 19.8
        out.append(geo.box("latch", (2.0, 5.6, 7.4), (a, y + 2.8, z - 3.7), c, 0.4, 1))
        out += [geo.box("latch", (3.4, 1.0, 1.8), (a + s * 1.4, y + 5.0, z + k - 0.9), c, 0.3, 1) for k in (-3.2, 3.2)]
    return out


def _screw(m, x, z):
    return ports.turned(
        "hdscrew",
        [
            (ports.circle(1.8, 12), Y + 0.5),
            (ports.circle(1.8, 12), Y + 1.4),
            (ports.circle(1.2, 12), Y + 1.9),
            (ports.circle(0.6, 12), Y + 1.3),
        ],
        m["steel"],
        x,
        z,
        False,
        True,
    )


def plug(m, x, y, z):
    """High-density SCSI plug: shell, flat body with its latches, relief. The lead leaves at y + 42."""
    s = [
        (33.0, 6.2, 0.8, y - 1),
        (33.0, 6.2, 0.8, y + 2.4),
        (45.0, 10.4, 1.6, y + 2.6),
        (45.0, 10.4, 1.6, y + 24),
        (40.0, 10.0, 2.0, y + 27),
    ]
    s += [(13.0, 9.4, 3, y + 31)] + ports.relief(9.4, y + 31.4, y + 42, 3, 8.4)
    out = [ports.grip("scsiplug", s, m["cable"], x, z)]
    out += [geo.box("plugkey", (1.8, 12, 5.4), (x + k * 23.0, y + 12, z - 2.7), m["cable"], 0.5, 1) for k in (-1, 1)]
    return out


def leads(m):
    """In the frame of the finished drive (origin on the desk): the SCSI lead to the tower, a terminator on the second socket is not needed as
    the drive ends the chain itself, and the start of the supply's lead, which goes over the edge of the desk to its brick."""
    mid, up = -D / 2, 2.4
    y = Y + mid + 5.6
    x, z = SOCKET, LOWER + up
    hx, hy, hz = (a - b for a, b in zip(HOST, STATION, strict=True))
    out = plug(m, x, y, z) + plug(m, hx, hy + 5.4, hz)
    edge = 350.0 - STATION[1]  # the rear edge of the desk
    a, b = y + 42, hy + 5.4 + 42
    pts = [
        (x, a - 3, z),
        (x, a + 12, z - 1),
        (x + 3, a + 60, 6.0),
        (x + 14, (a + edge) / 2 + 20, 4.4),
        (x + 30, edge - 30, 4.4),
        (x + 36, edge - 2, 5.2),
        (x + 40, edge + 14, -4),
        (x + 46, edge + 20, -40),
    ]
    pts += [
        (x + 90, edge + 34, -300),
        (x + 190, edge + 44, -520),
        (hx - 190, b + 74, hz - 130),
        (hx - 60, b + 62, hz - 70),
        (hx - 8, b + 36, hz - 16),
        (hx, b + 10, hz - 1),
        (hx, b - 3, hz),
    ]
    out.append(geo.tube("scsilead", pts, 4.2, m["cable"], 8, 9))
    # supply: round plug and thin lead down behind the desk
    px, pz = PWR[0], PWR[1] + up
    py = Y + mid + 1.0
    s = [
        (10.4, 10.4, 5.1, py),
        (13.0, 13.0, 5.0, py + 1.0),
        (13.0, 12.6, 5.0, py + 20),
        (9.0, 9.0, 4.4, py + 23),
    ] + ports.relief(7.4, py + 23.4, py + 32, 3, 6.0)
    out.append(ports.grip("pwrplug", s, m["button"], px, pz))
    q = py + 32
    pts = [
        (px, q - 3, pz),
        (px, q + 10, pz - 1),
        (px - 6, q + 60, 3.4),
        (px - 14, edge - 20, 2.4),
        (px - 15, edge + 2, 2.6),
        (px - 16, edge + 12, -8),
        (px - 16, edge + 14, -60),
        (px - 10, edge + 16, -400),
    ]
    pts += [
        (px - 2, edge + 20, 8 - STATION[2]),
        (px + 10, edge + 40, 3 - STATION[2]),
        (px + 40, edge + 62, 3 - STATION[2]),
    ]
    out.append(geo.tube("pwrlead", pts, 2.4, m["button"], 6, 7))
    return out + brick(m, px + 40, edge + 62 + 70)


def brick(m, x, y):
    """The supply on the floor behind the desk. No picture shows it: size and shape are an ESTIMATE, without marks."""
    ob = geo.box("brick", (72, 128, 42), (x, y + 6, 0.3 - STATION[2]), m["button"], 4, 2)
    geo.shade(ob, math.radians(40))
    return [ob]
