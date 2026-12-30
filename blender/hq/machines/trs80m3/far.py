"""Far version of the TRS-80 Model III: the silhouette in about 1100 triangles; colour and print are baked onto it."""

import geo
from machines.kaypro import case as kaypro_case
from machines.trs80m3 import base as trs80m3_base
from machines.trs80m3 import case as tc


def far(m, desk):
    k = m["case"]
    x, z = tc.TUBE
    v = [
        (-219.0, 18.5, 0),
        (297.0, 18.5, 0),
        (275.4, 340, 0),
        (-6.05, 340, 0),
        (-51, 90, 0),
        (-66, 71, 0),
        (-206, 51, 0),
        (-222, 42, 0),
    ]
    body = geo.prism("f", tc.outline(v), "x", -270, 270, k)

    def ring(y):
        p = tc.section(y)
        return [geo.Vector((p[i][0], tc.lean(p[i][1], y), p[i][1])) for i in (0, 1, 2, 5, 8, 14, 20, 23, 26, 30)]

    tc.meet(body, geo.loft("t", [ring(y) for y in (-260, -40, 330)], None))
    a, b, c, d = tc.SCREEN
    geo.cut(body, [tc.onface(geo.box("s", (b - a, 70, d - c), ((a + b) / 2, 5, c), None, 0))], k)
    lip = [
        geo.Vector((px, geo.tube_y(px - x, pz, z, *tc.GLASS) + 1.0, pz))
        for px, pz in kaypro_case.barrel(252, 199.6, 17, 8.0, x, z, 2, 6)
    ]
    rim = geo.xz(geo.rrect_n(b - a, d - c, 5, 2, 6, (a + b) / 2, (c + d) / 2), 0.6)
    out = [body, tc.onface(geo.loft("f", [rim, lip], k, False, False))]
    for x0, x1, v0, v1 in ((-190, 59, 36, 111), (-190, 72, 55, 92), (93, 151, 36, 111), (-146, 6, 15, 32)):
        lo = [(x0, v0, -1), (x1, v0, -1), (x1, v1, -1), (x0, v1, -1)]
        hi = [(x0 + 3, v0 + 4, 12), (x1 - 3, v0 + 4, 12), (x1 - 3, v1 - 2, 12), (x0 + 3, v1 - 2, 12)]
        out.append(tc.ondeck(geo.hull("f", lo, hi, k)))
    out += [geo.cylinder("f", 12, 0, 15, "z", k, p, 6) for p in trs80m3_base.FEET]
    out += trs80m3_base.far_cord(k)
    return desk(out)
