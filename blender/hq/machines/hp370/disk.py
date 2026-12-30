"""HP 7958A disc drive, 130 Mbyte, HP-IB: the box under the computer. Rear measured from a photo squared to 5 pixels a millimetre."""

import math

import geo
import ports as pt
from machines.hp370 import layout as L
from machines.hp370.case import bezel, bx, cover, fuse, inlet, mark, ribbon, RIGHT, stud, thumbscrew

F, B = -L.DD / 2, L.DD / 2
Y = B - 3.0


def x_(p):
    return L.W / 2 - p / 5


def z_(p):
    return L.DH - 1.0 - p / 5


FAN = (x_(888), z_(355))


def fan(m):
    """The fan behind its wire guard: three rings on four pairs of spokes that end in screwed ears."""
    x, z = FAN
    c = pt.circle
    out = [pt.turned("fanwell", [(c(41.5, 40), Y + 0.02), (c(41.5, 40), Y - 14)], m["black"], x, z)]
    out.append(pt.plate("fanback", c(41.5, 40), x, z, Y - 13.5, m["black"]))
    out.append(
        pt.turned(
            "hub", [(c(22.5, 32), Y - 13), (c(22.5, 32), Y - 5), (c(20.5, 32), Y - 4)], m["hub"], x, z, False, True
        )
    )
    for i in range(5):
        a = 2 * math.pi * i / 5
        p = [(math.cos(a + q) * r, math.sin(a + q) * r) for q, r in ((0, 22), (0.55, 22), (0.75, 40.5), (0.25, 40.5))]
        out.append(pt.plate("blade", p, x, z, Y - 9, m["fan"]))
    for r in (24.0, 31.0, 37.5):
        ring = [
            (x + r * math.cos(2 * math.pi * i / 20), Y + 1.6, z + r * math.sin(2 * math.pi * i / 20)) for i in range(21)
        ]
        out.append(geo.tube("guard", ring, 0.9, m["steel"], 4, 1))
    for i in range(4):
        a = math.pi / 4 + i * math.pi / 2
        u, v = math.cos(a), math.sin(a)
        for s in (-2.6, 2.6):
            q = [(x + u * r - v * s, y, z + v * r + u * s) for r, y in ((14, Y + 2.8), (52, Y + 2.8))]
            out.append(geo.tube("spoke", q, 1.0, m["steel"], 4, 1))
        ear = [(-6.5, -7.5), (4.0, -7.5), (9.0, -3.5), (9.0, 3.5), (4.0, 7.5), (-6.5, 7.5)]
        ear = [(x + u * (a_ + 48) - v * b_, z + v * (a_ + 48) + u * b_) for a_, b_ in ear]
        out.append(geo.prism("ear", ear, "y", Y, Y + 1.0, m["steel"]))
        out.append(stud("earscrew", 4.4, Y + 1.0, Y + 4.4, m["steel"], (x + u * 50, z + v * 50)))
    return out


def rear(m, arts):
    w = L.W / 2
    face = bx(-w + 18.5, w - 18.5, Y - 1.4, Y, 4.6, L.DH - 3.4, m["cream"], 0, 1, "rearplate")
    x0, x1 = x_(296), x_(208)
    geo.cut(face, [bx(x0, x1, Y - 8, Y + 5, z_(96), z_(38)), geo.cylinder("c", 41.3, Y - 8, Y + 5, "y", None, FAN, 40),
                   geo.prism("c", geo.rrect(30.4, 24.0, 2.4, 2, x_(1449), z_(472)), "y", Y - 8, Y + 5, None),
                   bx(x_(1214), x_(1152), Y - 8, Y + 5, z_(551), z_(492))], m["shade"])  # fmt: skip
    out = [face]
    for s in (-1, 1):  # the cover's turned-in edges
        out.append(
            bx(
                *sorted((s * (w - 18.6), s * (w - 0.8))),
                B - 1.4,
                B - 0.2,
                4.6,
                L.DH - 1.4,
                m["cream"],
                0,
                1,
                "coveredge",
            )
        )
        out.append(stud("cscrew", 3.4, B - 0.3, B + 1.8, m["steel"], (s * (w - 12.4), z_(520))))
    out += [bx(x0, x1, Y - 7, Y - 6.4, z_(96), z_(38), m["black"], 0, 1, "well"), bx(x0 + 3, x1 - 1, Y - 6.4, Y - 5.8, z_(62), z_(54), m["shade"], 0, 1, "wheel"),
            bx(x_(246), x_(232), Y - 6, Y - 5, z_(64), z_(48), m["white"], 0, 1, "wheelno")]  # fmt: skip
    out += ribbon(m, arts, x_(566), z_(68), Y)
    out += fan(m)
    out += inlet(m, x_(1449), z_(472), Y - 0.4, 30.0, 23.6, False)
    out += fuse(m, x_(1286), z_(526), Y + 0.2, 7.6)
    out.append(bx(x_(1214), x_(1152), Y - 7, Y - 4, z_(551), z_(492), m["red"], 0, 1, "voltsel"))
    out.append(bx(x_(1212), x_(1186), Y - 4.2, Y - 1.4, z_(545), z_(500), m["black"], 0.4, 1, "voltsel"))
    for a, b in ((923, 41), (623, 578), (1330, 376)):
        out.append(stud("rscrew", 4.4, Y, Y + 2.2, m["steel"], (x_(a), z_(b)), 14))
        out.append(
            geo.decal("d_cross", 4.4, 4.4, (x_(a), Y + 2.3, z_(b)), RIGHT, (0, 0, 1), m["decal"], arts["cross"][0])
        )
    f = Y + 0.07

    def sheet(name, w_, h_, a, b, mat="print"):
        out.append(geo.decal("d_" + name, w_, h_, (x_(a), f, z_(b)), RIGHT, (0, 0, 1), m[mat], arts[name][0]))

    sheet("d_label", 56.0, 38.0, 255, 297)
    sheet("d_green", 56.4, 27.4, 258, 473)
    for n, h, a, b in (("d_addr", 2.9, 260, 112), ("d_ib", 2.9, 548, 124), ("d_fcc", 38.0, 516, 298), ("d_caution", 20.6, 1250, 79), ("d_fuse1", 62.0, 1219, 298), ("d_fuse2", 44.0, 1456, 254),
                       ("d_volt", 7.4, 1185, 578), ("d_fuse", 7.4, 1286, 590), ("d_line", 12.0, 1452, 574)):  # fmt: skip
        out.append(mark(m, arts, n, h, (x_(a), f, z_(b)), RIGHT))
    return out


def unit(m, arts):
    """(front, body)"""
    front = bezel(m, arts, F, L.DH - (L.Z1 - L.Z0) - 0.5, 13, "b_disk", L.DH - 22.5, "lamp_hd")
    for ob in front:
        if ob.name.startswith("live_button"):
            ob.name = "live_button_disc"
    w = L.W / 2
    body = cover(m, F + L.BZ + 0.5, B, 4.0, L.DH)
    body.append(bx(-w + 2.4, w - 2.4, F + L.BZ - 3, B - 4, 3.2, 4.4, m["cream"], 0, 1, "floor"))
    for x in (-w + 26, w - 26):
        for y in (F + 30, B - 30):
            body.append(geo.cylinder("foot", 8.0, 0.0, 3.4, "z", m["dark"], (x, y), 14))
    body.append(bx(-w + 4, w - 4, Y - 16, Y - 15, 5, L.DH - 4, m["black"], 0, 1, "fill_rear"))
    return front, body + rear(m, arts)


__all__ = ["B", "FAN", "Y", "thumbscrew", "unit", "x_", "z_"]
