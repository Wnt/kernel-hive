"""The power supply and television modulator of the SAM Coupé, and all leads of the desk.
Supply: x = 0 the middle, y = 0 the middle (rear +y), z = 0 the desk. Sizes and sources: sam.sources.md."""

import geo
from commodore import plate
from machines import sam_ports as ports
from machines import tv_fidelity14 as tv

PW, PD, BASE, PH = 147.5, 170.0, 9.2, 54.7
HX, HY = PW / 2, PD / 2
EXIT = 15.0  # height of the leads at the rear
DC_X, TV_X, AC_X = -20.0, -37.0, 14.5


def slots_side():
    return [-HY + 34.4 + i * 6.3 for i in range(14)]


def supply(m, arts):
    def lp(i, z, r=5.0):
        return geo.xy(geo.rrect(PW - 2 * i, PD - 2 * i, max(r - i, 0.8), 3), z)

    shell = geo.loft("psu", [lp(0.5, BASE), lp(0.1, BASE + 0.5), *(lp(0.9 + i, PH - v) for i, v in reversed(geo.edge_arc(3.6, 3)))], m["psu"])
    geo.cut(shell, [geo.loft("t", [lp(2.6, BASE - 3), lp(3.4, PH - 2.6)], None)], m["psu"])
    low = PH - 19.0
    tools = [geo.box("t", (25, 3.2, 30), (s * (HX - 21.7 + 12.5), y, low), None, 0) for s in (-1, 1) for y in slots_side()]
    geo.cut(shell, tools, m["psu"])
    xs = [(i - 9) * 6.13 for i in range(19)]
    geo.cut(shell, [geo.box("t", (3.1, 25, 30), (x, -HY + 21.6 - 12.5, low), None, 0) for x in xs], m["psu"])
    geo.cut(shell, [geo.box("t", (3.1, 20, 30), (x + 0.6, HY - 6.4 + 10, low), None, 0) for x in xs], m["psu"])
    p = [shell]
    p.append(geo.box("fill_works", (PW - 10, PD - 10, PH - BASE - 6), (0, 0, BASE), m["psuin"], 0))
    # sunk label: a black outline of its bed, then the label
    p.append(geo.box("bed", (134.8, 26.8, 0.3), (0, HY - 36.6, PH - 0.22), m["void"], 0))
    p.append(plate(m, arts, "psulabel", 134, 26, (0, HY - 36.6, PH + 0.14), (1, 0, 0), (0, 1, 0)))
    # black lower half
    lower = geo.loft("psubase", [lp(6.6, 1.6), lp(5.6, 2.8), lp(2.2, BASE + 0.2)], m["soft"])
    side = [geo.box("t", (12, 3.4, 9), (s * (HX - 2), -HY + 29 + i * 7.1, 0.5), None, 0) for s in (-1, 1) for i in range(19)]
    geo.cut(lower, side + [geo.box("t", (3.2, 12, 9), ((i - 8.5) * 6.4, -HY + 2, 0.5), None, 0) for i in range(18)], m["void"])
    geo.cut(lower, [geo.box("t", (3.2, 61, 5), (-5.4 + i * 6.55, -HY + 58.3, 0), None, 0) for i in range(9)], m["void"])
    holes = [(52.6, 152.5), (-10.9, 152.5), (64.0, 16.6), (20.5, 16.3), (-64.0, 16.5)]
    geo.cut(lower, [geo.cylinder("t", 4.3, 0, 6, "z", None, (x, y - HY), 16) for x, y in holes], m["void"])
    x0, x1, y0, y1 = -8.4, 50.5, 103 - HY, 154 - HY
    geo.cut(lower, [geo.box("t", (x1 - x0 - 1.6, 0.8, 2), ((x0 + x1) / 2, y0, 0.5), None, 0), geo.box("t", (x1 - x0 - 12, 0.8, 2), ((x0 + x1) / 2, y1, 0.5), None, 0), geo.box("t", (0.8, y1 - y0 - 6, 2), (x0, (y0 + y1) / 2 - 3, 0.5), None, 0), geo.box("t", (0.8, y1 - y0 - 6, 2), (x1, (y0 + y1) / 2 - 3, 0.5), None, 0)], m["void"])
    p.append(lower)
    for x, y in ((52.9, 164), (-58, 163), (49.4, 15.8), (-50.2, 15.8)):
        p.append(geo.cylinder("pad", 3.6, 0, 1.9, "z", m["black"], (x, y - HY), 12))
    p.append(geo.cylinder("pad", 6.2, 1.35, 2.2, "z", m["black"], (0.4, 111 - HY), 20))
    p.append(plate(m, arts, "psuunder", 55, 54.5, (-35.4, 60.6 - HY, 1.5), (-1, 0, 0), (0, 1, 0)))
    # rear: grip of the mains lead, grommet of the low-voltage lead, phono socket for the television
    p.append(geo.box("grip", (27, 12, 13), (22.6, HY + 1.0, EXIT - 6.5), m["soft"], 0.8, 1))
    p.append(geo.cylinder("grommet", 5.0, HY - 2, HY + 3.0, "y", m["black"], (DC_X, EXIT), 16))
    p.append(geo.cylinder("socket", 6.0, HY - 2, HY + 0.6, "y", m["black"], (TV_X, EXIT), 18))
    p.append(geo.cylinder("sleeve", 4.1, HY - 2, HY + 6.0, "y", m["nickel"], (TV_X, EXIT), 16))
    return p


def ring(r, y, n=16):
    return ports.circle(r, y, (0, 0), n)


def shift(parts, loc):
    for o in parts:
        geo.move(o, loc)
    return parts


DIN_END, PHONO_END = 37.0, 31.0


def din_plug(m):
    """Moulded 6-pin plug round its own origin, facing +y; it is pushed home in a socket whose panel is at y = 0."""
    p = [geo.cylinder("sleeve", 6.75, -2.7, 1.2, "y", m["nickel"], (0, 0), 16)]
    p.append(geo.loft("plug", [ring(q, y, 20) for q, y in ((7.0, 0.5), (7.7, 1.0), (7.7, 9.5), (7.2, 11.5), (5.4, 14.0), (4.2, 15.0), (3.4, 34.5), (2.8, DIN_END))], m["lead"]))
    p += [geo.loft("rib", [ring(q, 15.6 + i * 3.7 + d, 12) for q, d in ((4.2, 0), (5.3 - i * 0.16, 0.3), (5.3 - i * 0.16, 2.0), (4.2, 2.3))], m["lead"]) for i in range(5)]
    return p


def phono_plug(m):
    p = [geo.loft("cup", [ring(4.3, 0.8), ring(4.8, 1.0), ring(4.8, 7.5), ring(3, 7.5)], m["nickel"], True, False)]
    p.append(geo.loft("tail", [ring(q, y) for q, y in ((5.2, 6.4), (5.6, 6.9), (5.6, 17), (5.0, 18), (3.5, 19), (2.4, PHONO_END))], m["lead"]))
    return p + [geo.cylinder("rib", 6.0, 8.2 + i * 2.2, 9.2 + i * 2.2, "y", m["lead"], (0, 0), 14) for i in range(4)]


def cables(m, at_pc, at_tv, at_psu):
    p = []
    px, py = at_psu[0], at_psu[1] + HY
    # low voltage and picture: from the supply to POWER, down between the supply and the television
    x, y, z = at_pc[0] + ports.POWER[0], at_pc[1] + ports.POWER[1], at_pc[2] + ports.POWER[2]
    p += shift(din_plug(m), (x, y, z))
    e = y + DIN_END - 2
    lane = (px + PW / 2 + at_tv[0] - tv.W / 2) / 2
    p.append(geo.tube("power", [(px + DC_X, py + 1, EXIT), (px + DC_X, py + 14, EXIT - 2), (px + DC_X + 10, py + 32, 9), (px + 26, py + 42, 9.6), (lane - 12, py + 30, 5), (lane, py + 2, 2.8), (lane, py - 60, 2.8),
                                (lane + 1, e + 50, 3.2), (lane - 1, e + 30, 13), (x, e + 10, z - 1.5), (x, e, z)], 2.7, m["lead"], 7, 4))  # fmt: skip
    # aerial lead: phono plug at the supply, coaxial plug in the set, coming from the +x side of its socket
    p += shift(phono_plug(m), (px + TV_X, py + 0.6, EXIT))
    (ax, ay, az), _ = tv.AERIAL
    ax, ay, az = ax + at_tv[0], ay + at_tv[1], az + at_tv[2]
    p += shift(tv.coax_plug(m), (ax, ay, az))
    s, e = py + PHONO_END - 2, ay + tv.PLUG_END - 2
    b = at_tv[1]
    p.append(geo.tube("aerial", [(px + TV_X, s, EXIT), (px + TV_X, s + 12, EXIT - 3), (px + TV_X + 6, s + 40, 3.4), (px + 2, b + 246, 8.6), (px + 40, b + 278, 8.2), (px + 90, b + 296, 2.6), (ax - 10, b + 302, 2.6),
                                 (ax + 26, b + 290, 14), (ax + 29, b + 264, 46), (ax + 14, b + 240, 65), (ax + 2, e + 9, az), (ax, e, az)], 2.3, m["lead"], 7, 4))  # fmt: skip
    # mains leads of the supply and of the set, over the rear edge of the desk
    p.append(geo.tube("psumains", [(px + AC_X, py + 6, EXIT), (px + AC_X, py + 18, EXIT - 3), (px + AC_X - 2, py + 44, 3.4), (px + AC_X - 6, py + 120, 3.4), (px + AC_X - 4, 330, 3.4)], 3.0, m["lead"], 7, 4))
    p += shift(tv.mains(m, [(tv.CORD[0] + 3, tv.CORD[1] + 26, 10), (tv.CORD[0] + 14, tv.CORD[1] + 60, 3.4), (tv.CORD[0] + 12, 330 - at_tv[1], 3.4)]), at_tv)
    return p


def far(m):
    return [geo.loft("f", [geo.xy(geo.rrect(PW - i, PD - i, 4, 1), z) for i, z in ((12, 1.6), (0, BASE), (2, PH - 3), (8, PH))], m["psu"])]
