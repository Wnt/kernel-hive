"""Front insert of the graphite Power Mac G4: pinstriped layers behind a dark clear frame, drive doors, speaker, buttons."""

import math

import geo
import pipeline as pl

from machines import g4_apple as ga
from machines import g4_shell as sh

Z0, Z1 = 110.0, 319.0


def on(x, z, h=0.0):
    """Point on the blue front, raised by h."""
    return geo.Vector((x, -(sh.face("end", x, z - sh.MID) + h), z))


def patch(name, mat, x0, x1, z0, z1, h, rect=None, nx=2, nz=6):
    ob = geo.wrap_decal(name, lambda u, v: on((x0 + x1) / 2 + u * (x1 - x0), (z0 + z1) / 2 + v * (z1 - z0), h), mat, rect or (0, 0, 1, 1), nx, nz)
    geo.shade(ob)
    return ob


def ring(name, stations, z, mat, x=0.0, n=28, cap=True):
    """Turned part looking forward: (radius, height) stations."""
    y = on(x, z).y
    loops = [[(x + r * math.cos(2 * math.pi * i / n), y - h, z + r * math.sin(2 * math.pi * i / n)) for i in range(n)] for r, h in stations]
    ob = geo.loft(name, loops, mat, False, cap)
    geo.shade(ob, math.radians(34))
    return ob


def disc_print(ob, x, z, r, rect):
    lay = pl.layer(ob.data, "art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        u, v = 0.5 + (c.x - x) / (2 * r), 0.5 + (c.z - z) / (2 * r)
        lay[lp.index].uv = (rect[0] + (rect[2] - rect[0]) * u, rect[1] + (rect[3] - rect[1]) * v)


def _mark(m, arts, name, h, x, z, d):
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, on(x, z, d), (1, 0, 0), (0, 0, 1), m["decal"], rect)


def front(m, arts):
    s = m["sheet"]
    parts = [patch("f_back", m["frame"], -85, 85, Z0 + 3, Z1 - 3, 0.35)]
    parts.append(patch("f_door1", s, -82, 82, 274.2, 312.2, 0.75, arts["door1"][0]))
    parts.append(patch("f_door2", s, -82, 82, 234.4, 271.8, 0.75, arts["door2"][0]))
    parts.append(patch("f_lower", s, -82, 82, 115.0, 232.0, 0.75, arts["lower"][0]))
    cz, w, h = (Z0 + Z1) / 2, 177.0, Z1 - Z0

    def lp(i, r, d):
        return [on(x, z, d) for x, z in geo.rrect_n(w - 2 * i, h - 2 * i, r, 5, 8, 0, cz)]

    frame = geo.loft("f_frame", [lp(0, 9, -0.3), lp(0.2, 9, 1.2), lp(1.2, 8, 2.0), lp(3.4, 6.5, 2.0), lp(5.0, 5.5, 1.4), lp(5.6, 5, 0.6)], m["frame"], False, False)
    geo.shade(frame, math.radians(30))
    parts.append(frame)
    # button of the optical drive's door: a short bright bar
    pill = [geo.rrect(18 - 2 * i, 5.4 - 2 * i, 2.6 - i, 4, 0, 280.0) for i in (0, 0.2, 1.2)]
    parts.append(geo.loft("f_eject", [[on(x, z, d) for x, z in p] for p, d in zip(pill, (0.6, 1.8, 2.6), strict=True)], m["rim"]))
    r = 18.0  # speaker
    parts.append(ring("f_bezel", [(21.0, 0.6), (21.0, 1.4), (20.2, 2.0), (19.0, 1.9), (r, 0.9)], 200, m["frame"], cap=False))
    mesh = ring("f_mesh", [(r, 1.0), (r * 0.6, 1.5), (r * 0.02, 1.7)], 200, s)
    disc_print(mesh, 0, 200, r, arts["speaker"][0])
    parts.append(mesh)
    # power, reset and interrupt
    parts.append(ring("f_well", [(8.4, 0.7), (8.2, 1.3), (7.2, 1.2), (7.0, 0.2)], 154, m["frame"], cap=False))
    parts.append(ring("f_power", [(6.8, 0.4), (6.7, 1.9), (5.8, 2.4), (3, 2.0)], 154, m["btn"]))
    parts.append(_mark(m, arts, "power", 9.4, 0, 154, 2.5))
    for x, n in ((-8.0, "reset"), (8.0, "nmi")):
        parts.append(ring("f_small", [(4.0, 0.7), (3.9, 1.6), (3.3, 2.0), (2.8, 1.2), (2.6, 1.8), (1.4, 2.0)], 123, m["btn"], x, 18))
        parts.append(_mark(m, arts, n, 3.8, x, 123, 2.1))
    parts.append(ga.mark("d_apple", lambda u, v: on(17 * u, 337 + 17 * v, 0.12), m["decal"], arts["apple_front"][0], grow=0.03, n=2, per=1))
    return parts
