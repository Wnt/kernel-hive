"""Far version of the PDP-7: the bays with their doors as one skin, the sloping console, the table and the teleprinter."""

import geo
from machines import pdp7_cabinet as cab
from machines import pdp7_layout as lay
from machines import pdp7_teletype as tty
from machines.pdp7_front import mouth, slab


def solids(mat):
    X, HX = lay.W / 2, lay.BAY / 2
    y, x = lay.FACE, lay.IN / 2
    out = []
    for s in (-1, 1):
        a, b = sorted((s * X, s * HX))
        seam = s * (HX + (X - lay.END)) / 2
        out.append(slab("bay", a, seam - 2.5, 0, lay.D, lay.SKIRT, lay.H - 8, mat))
        out.append(slab("bay", seam + 2.5, b, 0, lay.D, lay.SKIRT, lay.H - 8, mat))
        out.append(slab("bay_top", a, b, 0, lay.D, lay.H - 8, lay.H, mat))
        c, d = sorted((s * HX, s * (HX - cab.SIDE)))
        lo, hi = lay.NOTCH
        p = [
            (lay.MID, lay.MID0),
            (lay.MID, lo),
            (lay.MID + 62, lo),
            (lay.MID + 62, hi),
            (lay.MID, hi),
            (lay.MID, lay.H - 8),
            (1, lay.H - 8),
            (1, lay.MID0),
        ]
        out.append(geo.prism("plate", p, "x", c, d, mat))
        box = slab("box", x - 104, x - 0.5, y - 3, y + 90, lay.READ0, lay.TAPE0 - 6, mat)
        hole = mouth(x - 0.5, lay.READ0 + 1, lay.TAPE0 - 7)
        geo.cut(box, [geo.prism("mouth", hole, "y", y - 9, y + 74, None)])
        if s < 0:
            box.data.transform(geo.Matrix.Scale(-1, 4, (1, 0, 0)))
            box.data.flip_normals()
        out.append(box)
        for i in range(2):
            q = s * (HX + 92 + i * (lay.BAY - 184))
            for cy in (125, 563):
                out.append(slab("caster", q - 16, q + 16, cy - 5, cy + 49, 0, lay.SKIRT, mat))
    for q in (-160, 160):
        for cy in (125, 563):
            out.append(slab("caster", q - 16, q + 16, cy - 5, cy + 49, 0, lay.SKIRT, mat))
    out.append(slab("core", -HX, -2.5, y + 97, lay.D, lay.MID0, lay.H - 8, mat))
    out.append(slab("core", 2.5, HX, y + 97, lay.D, lay.MID0, lay.H - 8, mat))
    out.append(slab("top", -HX, HX, lay.MID, lay.D, lay.H - 8, lay.H, mat))
    out.append(slab("upper", -x, x, y, y + 97, lay.TAPE0, lay.H - 8, mat))
    out.append(slab("strips", -x, x, y - 9, y, lay.CTRL0, lay.STRIP1, mat))
    out.append(slab("low", -x, x, y, y + 97, lay.MID0, lay.TABLE, mat))
    z = lay.READ0
    out.append(slab("shelf", -x, x, y - 7, y + 97, z - 6, z, mat))
    out.append(slab("reader", -131, 124, y - 5, y + 97, z, z + 78, mat))
    out.append(slab("reader", -119, -52, y + 22, y + 97, z + 78, z + 173, mat))
    out.append(slab("reader", -52, 124, y - 1, y + 97, z + 80, z + 168, mat))
    w, h = lay.CON
    con = slab("console", -w / 2, w / 2, 0, 60, -h, 0, mat)
    out.append(geo.move(con, (0, lay.CON_TOP[1], lay.CON_TOP[2]), (-lay.SLOPE, 0, 0)))
    for s in (-1, 1):
        a, b = sorted((s * (lay.BAY - lay.IND[0] / 2), s * (lay.BAY + lay.IND[0] / 2)))
        out.append(slab("head", a, b, -5, 0, lay.HEAD, lay.H - 8, mat))
    out.append(slab("decks", HX + 11, X - 38, -9, 0, lay.RTAPE1 - 44, lay.RTAPE1, mat))
    for x0, top, y0, hubs in ((-x, lay.STRIP0, y, (0, 1, 2, 3)), (lay.BAY - x, lay.RTAPE1, 0, (1, 3))):
        for i in hubs:
            q = geo.cylinder("reel", 48.5, y0 - 21.8, y0, "y", mat, (x0 + lay.HUBS[i], top - lay.HUB_Z), 14)
            out.append(q)
    t = lay.TABLE
    out.append(geo.prism("table", cab.plan(), "z", t - lay.THICK, t, mat))
    out.append(geo.prism("frame", cab.plan(42), "z", t - lay.THICK - 22, t - lay.THICK, mat))
    return out + printer(mat)


def printer(mat):
    W, D, H, B, S = tty.W, tty.D, tty.H, tty.B + 1.5, tty.SPLIT
    d0, d1 = tty.DECK
    out = [geo.prism("case", [(-D, 0), d0, d1, (-60, 112), (D, 104), (D, 0)], "x", -W, S, mat)]
    out.append(geo.prism("cover", [(-D, 0), d0, *tty.crown(128, H - 7, D, 108, 4), (D, 0)], "x", S, W, mat))
    zt = H - 4
    out.append(
        geo.prism(
            "lid", [(-95, 111), (-33, zt - 10), (-13, zt), *tty.crown(120, zt, D - 1, 104, 4)], "x", -W + 2, S, mat
        )
    )
    keys = slab("keys", -217, 93, 22, 120, 0, 10, mat)
    out += tty.on_deck([keys], 0)
    path = [(-10, 190), (0, zt + 14), (16, zt + 48), (44, zt + 78), (84, zt + 92), (120, zt + 84), (146, zt + 60)]
    out.append(tty.sheet(path, 3, mat))
    out = [geo.move(o, (0, 0, B)) for o in out]
    x = 202.5
    arch = [
        (-x, 30),
        (-x, B),
        (x, B),
        (x, 30),
        (x - 34, 30),
        (x - 34, 60),
        (x - 70, 98),
        (-x + 70, 98),
        (-x + 34, 60),
        (-x + 34, 30),
    ]
    out.append(geo.prism("stand", arch, "y", 57, 59, mat))
    for s in (-1, 1):
        a, b = sorted((s * x, s * (x - 2)))
        out.append(slab("stand", a, b, 57, D, 30, B, mat))
        c = s * (x - 15)
        out.append(
            geo.prism("foot", [(D + 5, 0), (D + 5, 52), (57, 56), (-225, 24), (-228, 0)], "x", c - 17.5, c + 17.5, mat)
        )
    out.append(slab("stand", -x, x, D - 2, D, 30, B, mat))
    return tty.put(out)
