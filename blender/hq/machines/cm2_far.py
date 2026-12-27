"""Far version of the CM-2: its silhouette with the grooves, the band of fins and the channels; dark, as a machine that is off."""

import geo
from machines import cm2_layout as lay
from machines.cm2_shape import quads, slab


IN = 15.0  # the far planes of the fins lie behind their edges: the bake then shows the dark sheet, not broken bits of thin lines


def solids(mat):
    out = []
    for t in lay.TOWERS:
        sx, sy = t
        for cube, (z0, z1) in enumerate(lay.CUBES):
            out.append(slab("door", t, lay.DOOR, (lay.FACE - lay.THICK, lay.FACE), (z0, z1), mat))
            out.append(slab("cover", t, (lay.SIDE - lay.THICK, lay.SIDE), lay.COVER, (z0, z1), mat))
            top = lay.H - 1 if cube else z1 - 2
            out.append(slab("core", t, (lay.WALL_X, lay.FRAME_X), (lay.WALL_Y, lay.FRAME_Y), (z0, top), mat))
        z0, z1 = lay.CUBES[0][1] - 2, lay.CUBES[1][0]
        x, y, a, b = sx * (lay.FIN_X - IN), sy * (lay.FIN_Y - IN), sx * lay.WALL_X, sy * lay.WALL_Y
        out.append(
            quads(
                "band",
                [
                    ([(a, y, z0), (x, y, z0), (x, y, z1), (a, y, z1)], (0, sy, 0)),
                    ([(x, b, z0), (x, y, z0), (x, y, z1), (x, b, z1)], (sx, 0, 0)),
                ],
                mat,
            )
        )
        x0, x1, y1, b0, b1 = lay.BASE
        out.append(slab("base", t, (0, x1), (0, y1), (0, b1 + 7), mat))
    w, y, v, x = lay.WALL_X, lay.FIN_Y - IN, lay.WALL_Y, lay.SIDE - 50
    f = []
    for s in (-1, 1):
        f.append(([(-w, s * y, 135), (w, s * y, 135), (w, s * y, lay.CAP[0]), (-w, s * y, lay.CAP[0])], (0, s, 0)))
        z0, z1 = lay.CUBES[0][1] - 2, lay.CUBES[1][0]
        for a, c in ((135, z0), (z1, lay.H - 48)):
            out.append(geo.box("flank", (60, 2 * v, c - a), (s * (x - 30), 0, a), mat, 0))
        k = s * (lay.FIN_X - IN)
        f.append(([(k, -v, z0), (k, v, z0), (k, v, z1), (k, -v, z1)], (s, 0, 0)))
        out.append(
            geo.box("cap", (2 * w, 86, lay.H - 1 - lay.CAP[0]), (0, s * (lay.FACE - 28 - 43), lay.CAP[0]), mat, 0)
        )
        out.append(geo.box("flank_cap", (48, 2 * v, 47), (s * (lay.SIDE - 34), 0, lay.H - 48), mat, 0))
    z = lay.H - 59
    f.append(([(-w, -650, z), (w, -650, z), (w, 650, z), (-w, 650, z)], (0, 0, 1)))
    f.append(([(-690, -v, z - 1), (690, -v, z - 1), (690, v, z - 1), (-690, v, z - 1)], (0, 0, 1)))
    out.append(quads("channels", f, mat))
    return out
