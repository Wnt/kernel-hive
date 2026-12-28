"""Far version of the PDP-1: boxes for the main frame and tables, the console's slopes, the typewriter and the hood of the display."""

import geo
from machines import pdp1_console as con
from machines import pdp1_desk as desk
from machines import pdp1_layout as lay
from machines import pdp1_typewriter as tw


def box(name, x0, x1, y0, y1, z0, z1, mat):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, 0)


def solids(mat):
    W, L = lay.W, lay.L
    out = [box("f", -W, W, 0, L, lay.BOT, lay.H, mat)]
    out.append(box("f", -270, 270, 110, L - 110, 0, lay.BOT, mat))
    hw, d, t, top = lay.SHELF
    out.append(geo.prism("f", [(-hw, -d), (hw, -d), (lay.SHELF_WALL, 0), (-lay.SHELF_WALL, 0)], "z", top - t, top, mat))
    A, B, C = lay.A, lay.B, lay.C
    prof = [(0, A[1]), A, B, C, (-8, 700), (0, 700)]
    out.append(geo.prism("f", prof, "x", -lay.WB + 6, lay.WB - 6, mat))
    x0, x1, z0, z1 = lay.RACK
    out.append(box("f", x0, x1, -40, 0, z0, z1, mat))
    for s in (-1, 1):
        for p in (con.BIN_UP, con.BIN_LOW):
            q = [(-s * x, z) for x, z in (p if s < 0 else p[::-1])]
            out.append(geo.prism("f", q, "y", -41, 0, mat))
        out.append(box("f", min(s * 121, s * 231), max(s * 121, s * 231), -4, 0, 1106, 1275, mat))
    out.append(box("f", -117, 114, -49, 0, 1103, 1186, mat))
    out.append(box("f", -26, 23, -43, 0, 1186, 1254, mat))
    for t, q, a, b in ((lay.TTABLE, 56, 42, 42), (lay.DTABLE, 34, 58, 45)):
        (x, y), (w, d), z = t["at"], t["size"], t["top"]
        out.append(box("f", x, x + w, y, y + d, z - t["t"], z, mat))
        for i in (x + a, x + w - a):
            for k in (y + b, y + d - b):
                out.append(box("f", i - q / 2, i + q / 2, k - q / 2, k + q / 2, 0, z - t["t"], mat))
    (x, y), (w, d), z = lay.DTABLE["at"], lay.DTABLE["size"], lay.DTABLE["top"]
    ins, y0, z0 = desk.CAB
    out.append(box("f", x + ins + 20, x + w - ins - 20, y + y0 - 7, y + d - 56, z0, z - 34, mat))
    p = [q for i, q in enumerate(tw.SHELL) if i in (0, 2, 6, 9, 10, 12, 14, 17, 19, 21)]
    s = geo.prism("f", p, "x", -tw.HW, tw.HW, mat)
    car = box("f", -210, 334, 92, 176, 190, 262, mat)
    x, y, z = lay.TYPE["at"]
    for o in (s, car, tw.sheet({"pd_paper": mat})):
        geo.move(o, (x, y, z), (0, 0, lay.TYPE["rz"]))
        out.append(o)
    a, b, h = lay.FRONT
    a2, b2, h2 = lay.REAR
    ring = lambda a, b, h, y: [geo.Vector((x, y, z)) for x, z in ((-b, 0), (-a, -h), (a, -h), (b, 0), (a, h), (-a, h))]  # noqa: E731
    g = lay.FACE
    inner = 5.0
    hood = geo.loft(
        "f",
        [
            ring(a - inner, b - inner, h - inner, g + 3),
            ring(a - inner, b - inner, h - inner, 0),
            ring(a, b, h, 0),
            ring(a2, b2, h2, lay.DEEP_B),
        ],
        mat,
    )
    hood.data.transform(desk.hood_matrix())
    out.append(hood)
    cx, cy, _ = desk.at_hood((0, 300, 0))
    out.append(geo.cylinder("f", 110, lay.DTABLE["top"], lay.DTABLE["top"] + 40, "z", mat, (cx, cy), 12))
    return out
