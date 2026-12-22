"""NeXT Sound Box N4004. Local frame: middle x 0, front foot of the sloping face y 0, desk z 0; rear upright.
A flat face plate lies on a hollow body with a thin line between them. Sources: next.sources.md."""

import math

import geo
import parts as small
import ports

from machines import next_bits as bits

W, FACE, TILT, THICK = 155.0, 155.0, 52.0, 9.0
FOOT = 1.6  # rubber feet
C, S = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
Y1 = 112.0  # rear wall
ROW = 14.6
PHONES, LEFT, RIGHT, COMP, KEYS, MIC = 59.5, 43.0, 26.4, -8.3, -42.7, -59.8


def on_face(u, v, d=0.0):
    """Point u from the middle, v up the sloping face, d out of it."""
    return geo.Vector((u, 4.0 + v * C - d * S, FOOT + 1.0 + v * S + d * C))


def sound_box(m, arts):
    # face plate: a rounded slab built lying down, then tipped up
    def lp(i, z, r):
        return geo.xy(geo.rrect(W - 2 * i, FACE - 2 * i, r, 3, 0, FACE / 2), z)

    t = THICK
    plate = geo.loft("faceplate", [lp(1.8, -t, 2), lp(0.6, -t + 0.4, 3), lp(0, -t + 1.4, 3.4), lp(0, -2.4, 3.4), *(lp(q, -a, 3.4 - q * 0.4) for q, a in reversed(geo.edge_arc(2.4, 4)))], m["case"])
    plate.data.transform(tip())
    geo.shade(plate, math.radians(30))
    # body: side outline, one millimetre inside the plate all round
    a, b = on_face(0, 3.0, -t - 0.9), on_face(0, FACE - 2.0, -t - 0.9)
    prof = [(a.y + 5.0, FOOT), (a.y, FOOT + 2.0), (a.y, a.z), (b.y, b.z), (Y1, b.z - 2.0), (Y1, FOOT)]
    body = geo.prism("soundbody", ports.rounded(prof, 2.2, 2), "x", -W / 2 + 1.0, W / 2 - 1.0, m["case"])
    geo.bevel(body, 1.2, 2, 50)
    neck = [(p.y, p.z) for p in (on_face(0, 8, -t + 0.6), on_face(0, FACE - 7, -t + 0.6), on_face(0, FACE - 7, -t - 2.5), on_face(0, 8, -t - 2.5))]
    out = [plate, geo.prism("soundneck", neck, "x", -W / 2 + 3, W / 2 - 3, m["groove"])]
    # thin line round the port field, then the openings
    y = Y1
    ring = geo.prism("c", geo.rrect(147.4, 31.4, 3.4, 3, 0, 20.0), "y", y - 0.6, y + 1, None)
    geo.cut(ring, [geo.prism("c", geo.rrect(146.6, 30.6, 3.0, 3, 0, 20.0), "y", y - 2, y + 2, None)])
    geo.cut(body, [ring], m["groove"])
    cone = [ports.turned("c", [(ports.circle(4.8, 20), y - 5), (ports.circle(7.0, 20), y + 0.01), (ports.circle(7.0, 20), y + 1)], None, x, ROW, True, True) for x in (PHONES, LEFT, RIGHT, MIC)]
    cone += [bits.hole(47.6, 12.4, COMP, ROW, y - 6, y + 2, 2.2), bits.hole(13.4, 13.4, KEYS, ROW + 0.6, y - 6, y + 2, 1.8)]
    geo.cut(body, cone, m["smooth"])
    out.append(bits.shaded(body, 30))
    out += sockets(m, arts, y)
    for n, w, x, z in (("phones", 11, PHONES, 28), ("left", 9.4, LEFT + 0.6, 28), ("line", 6.2, (LEFT + RIGHT) / 2, 28.2), ("right", 9.4, RIGHT - 0.6, 28), ("cube", 11.6, COMP + 1, 28.6),
                       ("keys", 18, KEYS + 1.4, 28), ("mic", 5.4, MIC, 28)):  # fmt: skip
        out.append(bits.rear_print(m, arts, "i_" + n, w, x, z, y))
    # front prints
    face_up, n = geo.Vector((0, C, S)), on_face(0, 0, 0.07) - on_face(0, 0)
    (u0, v0, u1, v1), asp = arts["grille"]
    for s in (-1, 1):  # two halves: the shared far bake looks for the paint behind the middle of a print
        rect = (u0, v0, (u0 + u1) / 2, v1) if s < 0 else ((u0 + u1) / 2, v0, u1, v1)
        out.append(geo.decal("grille", 71, 142 / asp, on_face(s * 35.5, FACE - 12.7 - 11 * 3.175) + n, (1, 0, 0), face_up, m["decal"], rect))
    out.append(bits.badge(m, arts, 16.4, on_face(0.0, 17.5), (1, 0, 0), face_up, 0.9))
    for sx in (-1, 1):
        for yy in (28.0, 97.0):
            out.append(geo.box("pad", (20, 15, 2.0), (sx * 62, yy, 0), m["rubber"], 0))
    out.append(small.wide(m, arts, "sound", 104, (0, 60, FOOT - 0.06), (-1, 0, 0), (0, 1, 0)))
    return out


def tip():
    """Matrix that stands the plate, built lying with its face at z 0, on the slope."""
    return geo.Matrix.Translation(on_face(0, 0)) @ geo.Matrix.Rotation(math.radians(TILT), 4, "X")


def sockets(m, arts, y):
    c, out = ports.circle, []
    for x in (PHONES, MIC):
        out += ports.jack(m, x, ROW, y - 5, 3.0, 1.9, 3.6)
    for x in (LEFT, RIGHT):
        s = [(c(4.3, 20), y - 5), (c(4.3, 20), y - 0.2), (c(4.1, 20), y + 0.2), (c(3.7, 20), y + 0.2), (c(3.5, 20), y - 1.4)]
        out.append(ports.turned("rca", s, m["gold"], x, ROW))
        out.append(ports.turned("rcacore", [(c(3.6, 16), y - 1.2), (c(1.7, 16), y - 1.0), (c(1.6, 16), y - 4)], m["black"], x, ROW, False, True))
        out.append(ports.turned("rcaring", [(c(1.95, 14), y - 0.9), (c(1.6, 14), y - 0.9), (c(1.55, 14), y - 2.6)], m["steel"], x, ROW))
    out.append(geo.prism("flange", geo.rrect(48, 12.8, 1, 1, COMP, ROW), "y", y - 5.4, y - 4.4, m["steel"]))
    out += ports.dsub(m, arts, 19, COMP, ROW, y - 4.4, "dsub19")
    out.append(geo.prism("mdplate", geo.rrect(14, 14, 1, 1, KEYS, ROW + 0.6), "y", y - 5.8, y - 4.4, m["steel"]))
    return out + ports.minidin(m, arts, KEYS, ROW, y - 3.4, "md6")


def far(mat):
    t = THICK
    # the front lies 0.5 mm back: level with the plate it would hide the paint behind the print from the bake
    a, b, c, d = (on_face(0, v, q) for v, q in ((0, -0.5), (FACE, -0.5), (FACE, -t), (0, -t)))
    prof = [(a.y, a.z), (b.y, b.z), (c.y, c.z), (Y1, c.z - 5), (Y1, 1), (d.y + 4, 1), (d.y, d.z)]
    return [geo.prism("f", prof, "x", -W / 2, W / 2, mat, 1.2, 1)]
