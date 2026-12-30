"""Far version of the CM-5: the step line of three cabinets with the wells of the lamp panels, as open skins."""

from machines.cm5 import layout as lay
from machines.cm5.shape import mesh


def box(x0, x1, y0, y1, z0, z1, sides):
    """The asked faces of a box: f(ront) b(ack) l(eft) r(ight) t(op) u(nder)."""
    q = {
        "f": [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], "b": [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)],
        "l": [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], "r": [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
        "t": [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], "u": [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)],
    }  # fmt: skip
    return [q[s] for s in sides]


def cabinet(i):
    k, T, W, H = lay.KICK[0], lay.SHEET, lay.W, lay.H
    y0, y1, z0, z1 = lay.WINDOW
    xr, xw, xb = lay.right(i), lay.WINDOW_X, lay.BOARD_X
    last, first = i == lay.COUNT - 1, i == 0
    c, d = lay.CORNER, lay.DOOR
    left = lay.LEFT
    q = box(left, W, 0, lay.RETURN, k, H, "fr") + (box(left, W, 0, lay.LEFT_RETURN, k, H, "l") if first else [])
    q += box(left, W, 0, T, k, H, "tu") + box(W - T, W, T, lay.RETURN, k, H, "tu")  # rims of the covers
    q += [
        [(W, y0, k), (xw, y0, k), (xw, y0, H), (W, y0, H)],
        [(W - T, y0, lay.ROOF), (W - T, y0, H), (W - T, T, H), (W - T, T, lay.ROOF)],
    ]
    q += [[(W - T, T, lay.ROOF), (W - T, T, H), (left, T, H), (left, T, lay.ROOF)]]
    q += box(xw - 30, xw, y0, y1, z1, lay.ROOF, "rtu") + box(xw - 30, xw, y0, y1, k, z0, "rtu")
    q += [[(xb + 4, y0, z0), (xb + 4, y1, z0), (xb + 4, y1, z1), (xb + 4, y0, z1)]]
    q += [
        [(xb, y0, z0), (xb, y0, z1), (xw, y0, z1), (xw, y0, z0)],
        [(xw, y1, z0), (xw, y1, z1), (xb, y1, z1), (xb, y1, z0)],
    ]
    q += [
        [
            (c[0], 27, lay.ROOF),
            (xw, 27, lay.ROOF),
            (xw, 514, lay.ROOF),
            (xr, 514, lay.ROOF),
            (xr, c[3], lay.ROOF),
            (c[0], c[3], lay.ROOF),
        ]
    ]
    q += box(d[0], xr, 600, lay.REAR, k, H, "bu") + box(c[1], d[0], 600, lay.REAR, d[3], H, "b")
    q += box(c[0], c[1], c[2], c[3], d[3], H, "bl") + [
        [(c[1], c[3], d[3]), (c[1], c[3], H), (c[1], lay.REAR, H), (c[1], lay.REAR, d[3])]
    ]
    q += box(c[0], xr, c[3], lay.REAR, lay.ROOF, H, "t") + [
        [(c[0], c[3], lay.ROOF), (xr, c[3], lay.ROOF), (xr, c[3], H), (c[0], c[3], H)]
    ]
    q += box(0, d[0], d[1], lay.PROUD, d[2], d[3], "blrtu")
    if not first:  # what shows from behind through the slit beside the neighbour
        q += box(left, left + 1, 0, T, k, H, "l") + box(c[0], c[0] + 1, T, c[2], 0, lay.ROOF, "l")
    q += box(left, W, 0, T, lay.ROOF - 40, H, "b") + box(W - T, W, T, lay.RETURN, k, H, "lb")
    if last:
        a, b, x = lay.TOWER
        q += box(x, W, a, b, k, H, "brtu") + [[(xw, a, k), (W, a, k), (W, a, H), (xw, a, H)]]
    q += box(40, xw - 4, 24, 512, 0, 62, "fr") + box(40, xr - 4, 24, 700, 0, 62, "bl")
    ox, oy, _ = lay.origin(i)
    return [[(x + ox, y + oy, z) for x, y, z in p] for p in q]


def solids(mat):
    return [mesh("far_shell", [p for i in range(lay.COUNT) for p in cabinet(i)], mat)]
