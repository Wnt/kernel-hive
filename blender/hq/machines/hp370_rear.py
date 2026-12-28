"""Rear of the HP 9000 Model 370: chassis, power supply cover, and the plates of the four card slots.

From the top: 1 system interface board with its high-speed HP-IB cable, 2 processor and 3 memory behind the system bus cover, 4 video
board 98550A. Positions are pixels of a square photo of the rear (hp370.sources.md), turned to millimetres by the layout.
"""

import math

import geo
import ports as pt
from machines import hp370_layout as L
from machines.hp370_case import RIGHT, bnc, bx, fuse, handle, hil, inlet, mark, ribbon, thumbscrew

Y = L.YP
T = 1.2


def plate(m, name, x0, x1, top, foot, mat="steel"):
    """Sheet steel between two photo columns and two photo rows."""
    return bx(L.px(x1), L.px(x0), Y - T, Y, L.pz(foot), L.pz(top), m[mat], 0, 1, name)


def drill(m, ob, spots, r=2.4, n=7):
    geo.cut(ob, [geo.cylinder("c", r, Y - 6, Y + 6, "y", None, (L.px(x), L.pz(y)), n) for x, y in spots], m["shade"])


def tabs(m, xs, row):
    """Contact springs along the foot of a plate."""
    return [
        bx(L.px(x + 13), L.px(x - 13), Y - 0.2, Y + 0.7, L.pz(row + 3), L.pz(row - 8), m["steel"], 0, 1, "tab")
        for x in xs
    ]


def studs(m, arts, out, spots):
    for x, y in spots:
        out += thumbscrew(m, arts, L.px(x), L.pz(y), Y)


def cable_end(m, x, z):
    """The clamp of the high-speed HP-IB cable: it leaves the interface board here, for good."""
    out = [bx(x - 9, x + 9, Y, Y + 8, z - 9, z + 6, m["steel"], 1.0, 1, "clamp")]
    return out


CLAMP = (L.px(328), L.pz(120))


def interface(m, arts):
    """Slot 1: system interface board, version with the thin LAN socket."""
    out, _, spots = [], None, L.holes()[2]
    face = plate(m, "ifplate", 222, 1265, 86, 229)
    drill(m, face, spots)
    a, b = L.px(790), L.pz(153)
    geo.cut(face, [bx(a - 8.7, a + 8.7, Y - 6, Y + 6, b - 6.6, b + 6.6)], m["shade"])
    out = [face]
    x, z = L.px(561), L.pz(156)
    out += pt.dsub(m, arts, 9, x, z, Y, "db9")
    x, z = L.px(687), L.pz(157)
    c = pt.circle
    out.append(
        pt.turned(
            "rca", [(c(4.9, 16), Y), (c(4.9, 16), Y + 7), (c(4.2, 16), Y + 7), (c(4.2, 16), Y + 1)], m["steel"], x, z
        )
    )
    out.append(
        pt.turned(
            "rcain",
            [(c(3.4, 12), Y), (c(3.4, 12), Y + 6.4), (c(1.6, 12), Y + 6.4), (c(1.6, 12), Y + 2)],
            m["pinkish"],
            x,
            z,
        )
    )
    out.append(pt.plate("rcahole", c(4.25, 18), x, z, Y + 1.1, m["black"]))
    out += hil(m, L.px(790), L.pz(153), Y)
    out += ribbon(m, arts, L.px(1008), L.pz(150), Y)
    out += bnc(m, L.px(432), L.pz(153), Y, 6.4, False)
    out += cable_end(m, *CLAMP)
    out.append(pt.standoff(m, L.px(335), L.pz(192), Y, 5, 4.2))
    out.append(handle(m, L.px(735), L.px(468), L.pz(103), Y))
    studs(m, arts, out, ((252, 125), (1250, 138)))
    f = Y + 0.07
    for n, h, a, b in (("r_lan", 2.6, 426, 202), ("r_rs", 2.6, 561, 203), ("r_spk", 2.6, 682, 203), ("r_hil", 2.6, 786, 206), ("r_ib", 2.6, 1002, 102), ("r_kybd", 3.0, 789, 102),
                       ("r_sys", 13.0, 1188, 178)):  # fmt: skip
        out.append(mark(m, arts, n, h, (L.px(a), f, L.pz(b)), RIGHT))
    return out + tabs(m, (490, 520, 555, 1020, 1062, 1100), 229)


def terminator(m):
    """The 50 ohm cap on the LAN socket, as in the photo of a machine without a network cable."""
    x, z, c = L.px(432), L.pz(153), pt.circle
    s = [
        (c(7.4, 20), Y + 3.0),
        (c(7.4, 20), Y + 12),
        (c(6.2, 20), Y + 12.6),
        (c(6.2, 20), Y + 19),
        (c(5.4, 20), Y + 20),
    ]
    return [pt.turned("cap50", s, m["steel"], x, z, True, True)]


def bus(m, arts):
    """Slots 2 and 3: cover plate that carries the two-connector system bus inside."""
    face = plate(m, "busplate", 222, 1265, 230, 519)
    drill(m, face, L.holes()[1])
    out = [face, handle(m, L.px(628), L.px(375), L.pz(368), Y)]
    studs(m, arts, out, ((256, 290), (1241, 290), (256, 446), (1241, 446)))
    out.append(mark(m, arts, "r_up", 23.0, (L.px(832), Y + 0.07, L.pz(352)), RIGHT))
    for a, b in ((623, 300), (1040, 300), (623, 470), (1040, 470)):
        out.append(geo.cylinder("busnut", 2.6, Y, Y + 1.8, "y", m["steel"], (L.px(a), L.pz(b)), 6))
    return out + tabs(m, (440, 478, 515, 800, 840, 880), 519)


def video(m, arts):
    """Slot 4: 98550A colour video board, its three sockets for the monitor."""
    face = plate(m, "vidplate", 222, 1265, 520, 659)
    drill(m, face, L.holes()[0])
    out = [face]
    for x, n in ((893, "r_R"), (992, "r_G"), (1091, "r_B")):
        out += bnc(m, L.px(x), L.pz(587), Y, 8.2)
        out.append(mark(m, arts, n, 2.4, (L.px(x), Y + 0.07, L.pz(537)), RIGHT))
    out.append(handle(m, L.px(722), L.px(455), L.pz(597), Y))
    studs(m, arts, out, ((256, 580), (1244, 580)))
    out.append(mark(m, arts, "r_video", 9.4, (L.px(1206), Y + 0.07, L.pz(620)), RIGHT))
    return out + tabs(m, (398, 432, 470, 870, 905, 945, 1040), 659)


def psu_cover(m, arts):
    """Access cover of the power supply: slots all over it, held by two captive screws."""
    face = plate(m, "psucover", 1272, 1752, 87, 660)
    r = 3.3
    tools = []
    for x, a, b in L.slits():
        c, h = (L.pz(a) + L.pz(b)) / 2, L.pz(a) - L.pz(b)
        tools.append(geo.prism("c", geo.rrect(2 * r, h, r - 0.02, 2, L.px(x), c), "y", Y - 6, Y + 6, None))
    tools.append(geo.prism("c", geo.rrect(22.8, 30.8, 3.2, 3, L.px(1544), L.pz(527)), "y", Y - 6, Y + 6, None))
    tools.append(bx(L.px(1669), L.px(1626), Y - 6, Y + 6, L.pz(198), L.pz(141)))
    tools.append(geo.cylinder("c", 5.7, Y - 6, Y + 6, "y", None, (L.px(1654), L.pz(535)), 24))
    geo.cut(face, tools, m["shade"])
    out = [face]
    studs(m, arts, out, ((1333, 107), (1735, 107)))
    f = Y + 0.07
    # that sheet starts at photo column 1620 and row 125, 12 pixels a millimetre, and lies on its left side
    w, h = 28.0, 111.0
    out.append(
        geo.decal(
            "d_psu", h, w, (L.px(1620) - w / 2, f, L.pz(125) - h / 2), (0, 0, -1), RIGHT, m["decal"], arts["r_psu"][0]
        )
    )
    out.append(mark(m, arts, "r_ftz", 8.0, (L.px(1545), f, L.pz(637)), RIGHT))
    clip = geo.box("cordclip", (5.0, 6.0, 9.0), (0, 0, -4.5), m["steel"], 0.6, 1)
    out.append(geo.move(clip, (L.px(1503), Y + 2.2, L.pz(462)), (0, 45, 0)))
    return out


def psu_face(m, arts):
    """What sits on the supply itself and shows through its cover."""
    x, z = L.px(1544), L.pz(527)
    out = inlet(m, x, z, Y - 0.2, 22.2, 30.2)
    out += fuse(m, L.px(1654), L.pz(535), Y - 0.4, 5.3)
    x0, x1, z0, z1 = L.px(1668), L.px(1627), L.pz(197), L.pz(142)
    out.append(bx(x0, x1, Y - 7, Y - 4.4, z0, z1, m["red"], 0, 1, "voltsel"))
    out.append(bx(x0 + 2, x1, Y - 5, Y - 1.8, z0 + 1, z0 + 5, m["red"], 0.4, 1, "voltsel"))
    a, b = L.px(1752) + 0.5, L.px(1272) - 0.5
    # the print of the supply's own face, in four pieces round the inlet
    u0, v0, u1, v1 = arts["supply"][0]
    c, d = 8.0, 126.0
    for x0, x1, z0, z1 in (
        (a, x - 10.6, c, d),
        (x + 10.6, b, c, d),
        (x - 10.6, x + 10.6, z + 14.6, d),
        (x - 10.6, x + 10.6, c, z - 14.6),
    ):
        us = [u0 + (u1 - u0) * (b - q) / (b - a) for q in (x1, x0)]
        vs = [v0 + (v1 - v0) * (q - c) / (d - c) for q in (z0, z1)]
        out.append(
            geo.decal(
                "psuback",
                x1 - x0,
                z1 - z0,
                ((x0 + x1) / 2, Y - 8.2, (z0 + z1) / 2),
                RIGHT,
                (0, 0, 1),
                m["print"],
                (us[0], vs[0], us[1], vs[1]),
            )
        )
    return out


def chassis(m):
    """Floor pan with its turned-up sides, the post between cards and supply, and the feet."""
    w, s = L.W / 2, m["steel"]
    out = [bx(-w + 2.4, w - 2.4, L.F + L.BZ - 4, L.B - 1.5, 3.4, 4.8, s, 0, 1, "floor")]
    out.append(bx(-w + 2.4, w - 2.4, L.B - 2.8, L.B - 1.5, 3.4, 7.4, s, 0.4, 1, "floorlip"))
    for q in (-1, 1):
        out.append(bx(*sorted((q * (w - 2.4), q * (w - 3.6))), L.F + L.BZ, Y - 2, 4.8, 24.0, s, 0, 1, "floorside"))
    x = L.px(1268)
    out.append(bx(x - 0.8, x + 0.8, L.F + 60, Y - 2, 4.8, 126.0, s, 0, 1, "wall"))
    for x in (-w + 26, w - 26):
        for y in (L.F + 30, L.B - 30):
            out.append(geo.cylinder("foot", 8.0, 0.0, 3.6, "z", m["dark"], (x, y), 14))
    out.append(bx(-w + 4, w - 4, Y - 9.4, Y - 8.8, 5.0, 127.0, m["black"], 0, 1, "fill_rear"))
    return out


def cord(m):
    """Cord connector standing upright in the inlet."""
    x, z = L.px(1544), L.pz(527)
    ob = pt.iec_plug(m, 0, 0, Y)
    return [geo.move(ob, (x, 0, z), (0, 90, 0))]


__all__ = ["CLAMP", "bus", "chassis", "cord", "interface", "math", "psu_cover", "psu_face", "terminator", "video"]
