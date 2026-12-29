"""Covers of the RS/6000 S80: the system rack with its two front and two rear covers and the little door of the operator panel, and the I/O racks with
their deep front doors, louvred rear doors and stabilizer plates. Places from one straight front photograph and IBM's drawings."""

from machines import rs6000s80_layout as lay
from machines.ibmz14_pic import ibm_bars
from machines.rs6000s80_art import HOLE
from machines.rs6000s80_kit import jambs, letters, plane, rect, shell, slab, wall

TILE = (HOLE[0] * 4, HOLE[1] * 4)
VOID = 1  # number of the dark material in the covers


def slot(x0, x1, z0, z1, deep=36.0, lean=20.0, open_end=False):
    """One of the slanting air slots: its floor rises inwards, its left end runs in at an angle."""
    a, m = x0 + lean, z0 + (z1 - z0) * 0.55
    out = [([(x0, 0, z0), (x1, 0, z0), (x1, deep, m), (a, deep, m)], (0, -1, 1), VOID), ([(a, deep, m), (x1, deep, m), (x1, deep, z1), (a, deep, z1)], (0, -1, 0), VOID),
           ([(x0, 0, z1), (x1, 0, z1), (x1, deep, z1), (a, deep, z1)], (0, 0, -1), VOID), ([(x0, 0, z0), (x0, 0, z1), (a, deep, z1), (a, deep, m)], (1, -1, 0), 0)]  # fmt: skip
    if not open_end:
        out.append(([(x1, 0, z0), (x1, deep, m), (x1, deep, z1), (x1, 0, z1)], (-1, 0, 0), 0))
    return out


def mark(sheet, at, d=0.0):
    x, z, h = at
    sheet.raised([[(x + u * h, z + v * h) for u, v in p] for p in ibm_bars()], d, 0.8, "ibm")


def half(front, upper):
    """Polygons of one cover of the system rack and its perforated fields."""
    z0, z1 = (lay.SPLIT + 2, lay.H) if upper else (lay.FOOT, lay.SPLIT - 2)
    w, e = lay.CEC, 4.0
    slots = [(*lay.SLOT_X, *s) for s in (lay.SLOTS_UP if upper else lay.SLOTS_LOW)]
    mesh = [lay.MESH_UP] if upper else list(lay.MESH_LOW)
    seam = [(lay.SEAM - 0.9, lay.SEAM + 0.9, z0 + e, z1 - e)]
    holes = slots + mesh + seam
    polys = shell(-w, w, z0, z1, 0, lay.COVER)
    if upper and front:
        x0, x1, a, b = lay.DOOR
        p = lay.PULL
        holes += [(x0 - 1.6, x1 + 1.6, a - 1.6, b + 1.6), (p[0][0], p[1][0], p[0][1], p[2][1])]
        polys += jambs(x0 - 1.6, x1 + 1.6, a - 1.6, b + 1.6, 0, 43, VOID)
        polys.append(([(p[2][0], 0, p[2][1]), (p[1][0], 0, p[2][1]), (p[1][0], 0, p[1][1])], (0, -1, 0)))
        polys += jambs(p[0][0], p[1][0], p[0][1], p[2][1], 0, 30, VOID) + rect(
            p[0][0], p[1][0], p[0][1], p[2][1], 30, VOID
        )
    polys += plane(-w + e, w - e, z0 + e, z1 - e, 0, holes)
    polys += rect(lay.SEAM - 1, lay.SEAM + 1, z0 + e, z1 - e, 3, VOID)
    for s in slots:
        polys += slot(*s)
    for x0, x1, a, b in mesh:
        polys += rect(x0 - 4, x1 + 4, a - 4, b + 4, 26, VOID)
    return polys, [q for m in mesh for q in rect(*m, 0.5)]


def cover(m, front, upper):
    """One hung cover: (its objects)."""
    polys, mesh = half(front, upper)
    n = f"cover_{'front' if front else 'rear'}_{'upper' if upper else 'lower'}"
    return [
        wall(n, "cec", polys, [m["paint"], m["void"]], not front),
        wall(n + "_mesh", "cec", mesh, [m["mesh"]], not front, TILE),
    ]


def panel_door(m):
    """The door of the operator panel with its perforated band."""
    x0, x1, z0, z1 = lay.DOOR
    a, b, c, d = lay.BAND
    polys = shell(x0, x1, z0, z1, 0, 13, 0, 1.5) + plane(x0 + 1.5, x1 - 1.5, z0 + 1.5, z1 - 1.5, 0, [(a, b, c, d)])
    polys += plane(x0, x1, z0, z1, 13, [(a, b, c, d)], 0, (0, 1, 0))
    return [
        wall("panel_door", "cec", polys, [m["paint"]]),
        wall("panel_door_mesh", "cec", rect(a, b, c, d, 0.3), [m["mesh"]], tile=TILE),
    ]


def operator(m, sheet):
    """The operator panel behind that door."""
    x0, x1, z0, z1 = lay.PANEL
    sheet.slab(x0, x1, 25, 42.8, z0, z1, "operator", "case")
    kx, kz = (x1 - x0) / 355, (z1 - z0) / 550
    at = lambda x, y: (x0 + (x - 1418) * kx, z0 + (876 - y) * kz)  # noqa: E731
    for px, py in ((1589, 517), (1626, 517), (1626, 577)):
        x, z = at(px, py)
        sheet.rod(x, 0, z, 3.9, 25.2, 21.5, "grey", n=14)
    x, z = at(1465, 634.5)
    sheet.block(x - 9, x + 9, 21, 25.5, z - 9, z + 9, "tray")
    return at


def body(m):
    """Sides and top of the system rack; a joint marks where the top cover sits on the frame."""
    w, d1 = lay.CEC - 1.5, lay.DEEP["cec"] - lay.COVER
    return [slab("side_covers", "cec", -w, w, lay.COVER, d1, lay.SIDE_Z, lay.TOP - 1.5, m["paint"], 2.5), slab("top_cover", "cec", -w, w, lay.COVER, d1, lay.TOP + 1.5, lay.H, m["paint"], 3)]  # fmt: skip


def casters(sheet, unit):
    """Four swivel casters, their forks and wheels."""
    xs = (-222, 211) if unit == "cec" else (-257, 255)
    under = lay.SIDE_Z if unit == "cec" else lay.RBODY_Z
    e = 94 if unit == "cec" else 146  # clear of the doors, which reach lower than the frame
    for x in xs:
        for y in (e, lay.DEEP[unit] - e):
            r = 41.0
            sheet.block(x - 40, x + 40, y - 40, y + 40, under - 2, under + 6, "rack")
            for s in (-1, 1):
                sheet.block(x + s * 22 - 3, x + s * 22 + 3, y - 26, y + 26, r - 16, max(under, r * 2) + 3, "rack")
            sheet.rod(0, y, r, r, x - 17, x + 17, "rubber", "x", 20)
            sheet.rod(0, y, r, 9, x - 30, x + 30, "zinc2", "x", 8)


# --- an I/O rack -------------------------------------------------------------------------------------------------------------------
def rack(unit, m, sheet):
    """Frame of the rack: skin, mounting uprights and the column behind the hinges of the door."""
    w, z0, z1 = lay.IO, lay.RBODY_Z, lay.H
    d0, d1 = lay.DOOR_D, lay.DEEP[unit] - lay.REAR_D
    a, b, lo, hi = -301.0, 179.0, 134.0, lay.EIA
    polys = [([(s * w, d0, z0), (s * w, d1, z0), (s * w, d1, z1), (s * w, d0, z1)], (s, 0, 0)) for s in (-1, 1)]
    polys += [([(-w, d0, z), (w, d0, z), (w, d1, z), (-w, d1, z)], (0, 0, s)) for z, s in ((z0, -1), (z1, 1))]
    polys += plane(-w, w, z0, z1, d0, [(a, b, lo, hi)]) + plane(
        -w, w, z0, z1, d1, [(a, 189, lo, hi), (192, 303, lo, hi)], 0, (0, 1, 0)
    )
    k = d1 - 330
    polys += [([(a, d0, lo), (a, d1, lo), (a, d1, hi), (a, d0, hi)], (1, 0, 0), VOID), ([(b, d0, lo), (b, k, lo), (b, k, hi), (b, d0, hi)], (-1, 0, 0), VOID),
              ([(189, k, lo), (189, d1, lo), (189, d1, hi), (189, k, hi)], (-1, 0, 0), VOID), ([(b, k, lo), (303, k, lo), (303, k, hi), (b, k, hi)], (0, 1, 0), VOID),
              ([(192, k, lo), (192, d1, lo), (192, d1, hi), (192, k, hi)], (1, 0, 0), VOID), ([(303, k, lo), (303, d1, lo), (303, d1, hi), (303, k, hi)], (-1, 0, 0), VOID),
              ([(a, d0, lo), (303, d0, lo), (303, d1, lo), (a, d1, lo)], (0, 0, 1), VOID), ([(a, d0, hi), (303, d0, hi), (303, d1, hi), (a, d1, hi)], (0, 0, -1), VOID)]  # fmt: skip
    for z in (372, 625, 878, 1131, 1210):  # screws of the hinge strip
        sheet.bolt(196, z, d0, 4.5, 1.5, "zinc2")
    for z in (1450, 805, 226):  # catches for the latch of the door
        sheet.block(-323, -309, d0 - 0.4, d0, z - 30, z + 30, "rack")
    for z in (1330, 300):  # plates of the hinges
        sheet.block(266, 299, d0 - 0.4, d0, z - 28, z + 28, "rack")
    return [wall(f"rack_{unit}", unit, polys, [m["paint"], m["void"]])]


def stabilizer(sheet):
    """Plate on the floor under the front edge with its bracket and two thumbscrews."""
    x0, x1 = -166, 162
    sheet.block(x0, x1, 101, 104, 5, lay.RBODY_Z - 8, "rack")
    sheet.block(-330, 330, -86, 104, 0.6, 5, "rack")
    for x in (x0 + 24, x1 - 24):
        sheet.bolt(x, 30, 101, 11, 9, "case2", 16)


def front_door(unit, m, sheet, name):
    w, z0, z1, deep, e = lay.IO, lay.FOOT, lay.H, lay.DOOR_D, 4.0
    a, b, lo, hi = lay.BLADE
    x0 = lay.RSLOT_X
    mesh = (-w + 7, *lay.RMESH[1:])
    slots = [(x0, w, *s) for s in lay.RSLOTS]
    polys = [q for q in shell(-w, w, z0, z1, 0, deep) if q[1][0] <= 0]  # the right side is cut by the slots
    zs = sorted({z0, z1, *(z for s in lay.RSLOTS for z in s)})
    for p, q in zip(zs, zs[1:]):
        cut = any(s[0] <= p < s[1] for s in lay.RSLOTS)
        d = 36 if cut else e
        polys.append(([(w, d, p), (w, deep, p), (w, deep, q), (w, d, q)], (1, 0, 0)))
        if not cut:
            g, h = (p + e if p == z0 else p), (q - e if q == z1 else q)
            polys.append(([(w, e, p), (w, e, q), (w - e, 0, h), (w - e, 0, g)], (1, -1, 0)))
    polys += plane(-w + e, w - e, z0 + e, z1 - e, 0, [mesh, *slots, lay.BLADE])
    for s in slots:
        polys += slot(*s, open_end=True)
    g = a + lay.GROOVE
    polys += [([(g, 24, lo), (b, 0, lo), (b, 0, hi), (g, 24, hi)], (-0.15, -1, 0)), ([(g, 24, lo), (g, 44, lo), (g, 44, hi), (g, 24, hi)], (-1, 0, 0)), ([(a, 0, lo), (a, 44, lo), (a, 44, hi), (a, 0, hi)], (1, 0, 0), VOID),
              ([(a, 44, lo), (g, 44, lo), (g, 44, hi), (a, 44, hi)], (0, -1, 0), VOID)]  # fmt: skip
    for z, s in ((lo, 1), (hi, -1)):
        polys += [
            ([(g, 0, z), (b, 0, z), (g, 24, z)], (0, 0, s)),
            ([(a, 0, z), (g, 0, z), (g, 44, z), (a, 44, z)], (0, 0, s)),
        ]
    # the inner side: a flange all round and the pan behind the closed part
    polys += plane(-w, w, z0, z1, deep, [(-w + 24, w - 24, z0 + 24, z1 - 24)], 0, (0, 1, 0))
    c = lay.RMESH[1] + 2
    polys += rect(c, w - 24, z0 + 24, z1 - 24, 62, 0, (0, 1, 0)) + [
        ([(c, 1, z0 + 24), (c, 62, z0 + 24), (c, 62, z1 - 24), (c, 1, z1 - 24)], (-1, 0, 0))
    ]
    polys += [
        ([(w - 24, 62, z0 + 24), (w - 24, deep, z0 + 24), (w - 24, deep, z1 - 24), (w - 24, 62, z1 - 24)], (-1, 0, 0))
    ]
    out = [
        wall("door", unit, polys, [m["paint"], m["void"]]),
        wall("door_mesh", unit, rect(*mesh, 0.5), [m["mesh"]], tile=TILE),
    ]
    x = -w
    sheet.block(x - 1.6, x + 0.4, 34, 65, 887, 1016, "case2")
    sheet.block(x - 5, x - 1, 40, 59, 900, 975, "case")
    mark(sheet, lay.RIBM)
    q = lay.RNAME
    out.append(letters("name", name, q[0], q[1], q[2], q[3], unit, 0, m["white"]))
    return out


def rear_door(unit, m, sheet):
    """Plain sheet with two louvred fields along its top."""
    w, z0, z1, deep = lay.IO, lay.RBODY_Z, lay.H, lay.REAR_D
    fields = [(-266, -21, 1300, 1540), (-5, 240, 1300, 1540)]
    polys = shell(-w, w, z0, z1, 0, deep) + plane(-w + 4, w - 4, z0 + 4, z1 - 4, 0, fields)
    polys += plane(-w, w, z0, z1, deep, [(-w + 26, w - 26, z0 + 26, z1 - 26)], 0, (0, 1, 0))
    n = 14
    for x0, x1, a, b in fields:
        h = (b - a) / n
        for i in range(n):
            z = a + i * h
            polys.append(([(x0, 0, z), (x1, 0, z), (x1, 15, z + h * 0.95), (x0, 15, z + h * 0.95)], (0, -1, 0.6)))
            polys.append(([(x0, 0, z), (x1, 0, z), (x1, 0, z + 3), (x0, 0, z + 3)], (0, -1, 0)))
        polys += jambs(x0, x1, a, b, 0, 15)
    sheet.block(-306, -282, -3, 0.5, 850, 960, "case2")
    sheet.block(-300, -288, -10, -2, 870, 940, "case")
    return [wall("rear_door", unit, polys, [m["paint"]], True)]
