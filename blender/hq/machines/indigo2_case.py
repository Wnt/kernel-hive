"""Case of the Indigo2: lid with its ribbed left side and front part, base tray with the foot rail, and the ribs that they share
with the door and the bezel (indigo2_front). Places: indigo2_layout.
"""

import geo

from machines import dl380g9_kit as kit
from machines import indigo2_kit as ik
from machines import indigo2_layout as lay
from machines.indigo2_layout import CORNER, DEEP, DOOR_BACK, LOW, SEAM, STRIP_BACK, TOP, B, F, L, R

HEM = TOP - 1.7  # where the rounded upper edge begins
WALL = 9.0  # thickness of the lid's left side with its ribs


def ribs(m, rows, start, ends, **where):
    """Ribs `rows` along the front and the right side; `start` is a path to walk before it."""
    out = []
    for i in rows:
        z0, z1 = lay.rib(i)
        way = ik.course(z0, **where)
        if way:
            out += ik.rib("rib", start + way, z0, z1, m["teal"], ends, crown=i == 0)
    return out


def section():
    """Outline of the lid's rear end: smooth right side, rounded shoulders, comb of ribs on the left. (x, z)"""
    p = (R, B, 1, 0, lay.line_right(B))
    out = [(R + ik.swell(p, z), z) for z in ik.heights(p, LOW, HEM)]
    top = max(0.0, ik.swell(p, HEM))
    out += [(R + top - i, TOP + d) for i, d in ik.ROLL[1:]]
    out += [(L + i, TOP + d) for i, d in reversed(ik.ROLL)]
    for i in range(16):
        z0, z1 = lay.rib(i)
        out += [(L, z1)] if i else []
        out += [(L, z0), (L + DEEP, z0)]
        if i < 15:
            out.append((L + DEEP, lay.rib(i + 1)[1]))
    out += [(L + WALL, LOW + 0.4), (L + WALL, TOP - 3.4), (R - 3.6, TOP - 3.4), (R - 3.6, LOW)]
    clean = []
    for q in out:
        if not clean or abs(q[0] - clean[-1][0]) + abs(q[1] - clean[-1][1]) > 0.02:
            clean.append(q)
    return clean


def lid(m):
    """Top, both sides and the ribbed part of the front on the left, one moulding."""
    t = m["teal"]
    a = ik.left() + ik.corner(-1) + ik.front(L + CORNER, SEAM, 24)
    c = ik.right(STRIP_BACK, B)
    out = [ik.skin("lidfront", a, LOW, HEM, t), ik.skin("lidside", c, LOW, HEM, t)]
    edge, pa = ik.crown("lidcrown", a, t)
    out.append(edge)
    edge, pc = ik.crown("lidcrown", c, t)
    out.append(edge)
    top = [*pa, (SEAM, DOOR_BACK), (SEAM + lay.TILT_X, STRIP_BACK), *pc]
    out.append(kit.sheet("lidtop", top, [], TOP, TOP - 3.0, t, axis="z"))
    out += ribs(m, range(16), ik.left() + ik.corner(-1), (False, True), xa=L + CORNER, xb=SEAM)
    out += ribs(m, range(8, 16), [], (False, False), ya=STRIP_BACK, yb=B)
    out.append(ik.cap("lidend", a[-1], LOW, HEM, DOOR_BACK, t, (1, 0, 0)))
    out.append(kit.sheet("lidrear", section(), [], B, B - 0.5, t, rim=False))
    return out + lining(m)


def lining(m):
    """Inner faces: seen at the rear rim and when the lid is off."""
    t = m["teal"]
    x0, x1, z = L + WALL, R - 3.6, TOP - 3.4
    y0 = -200.0
    out = [
        kit.sheet("lidin", kit.rect(x0, x1, y0, B), [], z, z + 0.4, t, axis="z", rim=False),
        kit.sheet("lidin", kit.rect(y0, B, LOW, z), [], x0, x0 - 0.4, t, axis="x", rim=False),
        kit.sheet("lidin", kit.rect(y0, B, LOW, z), [], x1, x1 + 0.4, t, axis="x", rim=False),
        kit.sheet("lidin", kit.rect(x0, SEAM, LOW, z), [], y0 - 22.4, y0 - 22.8, t, rim=False),
        kit.sheet("lidin", kit.rect(y0 - 22.4, y0, LOW, z), [], x0, x0 - 0.4, t, axis="x", rim=False),
        kit.sheet("lidin", kit.rect(x0, SEAM, y0 - 22.4, y0), [], z, z + 0.4, t, axis="z", rim=False),
    ]
    out.append(kit.sheet("lidlow", kit.rect(x0 - 2.8, x0, F + 7, B), [], LOW, LOW + 0.4, t, axis="z", rim=False))
    out.append(
        kit.sheet("lidlow", kit.rect(R - 3.6, R + 1.2, STRIP_BACK, B), [], LOW, LOW + 0.4, t, axis="z", rim=False)
    )
    return out


def around():
    return (
        ik.left() + ik.corner(-1) + ik.front(L + CORNER, R - CORNER, 999) + ik.corner(1) + ik.right(F + CORNER, B, 999)
    )


def tray(m):
    """Base tray: foot rail all round, floor, feet."""
    t = m["teal"]
    a, b = lay.RAIL
    way = around()
    out = [
        ik.rib("rail", way, a, b, t, (True, True))[0],
        ik.grid("railin", [[ik.at(p, -DEEP, z) for p in way] for z in (b - 0.4, LOW + 1.0)], t),
        kit.block("railrear", L + 0.4, R - 0.4, B - 11.0, B - 0.6, a, b, t, 0.7, 2),
        kit.block("railrear", L + 7.0, R - 4.0, B - 11.6, B - 3.4, b - 0.4, 11.8, t, 0.7, 2),
        kit.block("floor", L + 4.0, R - 4.0, F + 4.0, B - 2.0, a + 0.3, a + 2.6, t),
    ]
    out.append(kit.block("railgap", 85.0, 210.0, F + DEEP - 0.35, F + DEEP + 1.0, 8.9, 11.7, m["dark"]))
    for x in (L + 32, R - 32):
        for y in (F + 34, B - 34):
            out.append(geo.cylinder("foot", 9.0, 0.0, a + 0.4, "z", m["rubber"], (x, y), 18, 0.6))
    return out


def far(m):
    """The whole machine as plain blocks for the far version: smooth wedge on the right, ribs drawn by the bake."""
    t = m["teal"]
    body = kit.block("f", L, R, F, B - 10, lay.RAIL[0], TOP, t)
    out = [body]
    wedge = [(-169.0, HEM, 0.0), (R, 72.0, 0.0), (R, HEM, lay.JUT), (0.0, HEM, 3.0)]
    out.append(geo.face("f", [(x, F - 0.6 - o, z) for x, z, o in wedge], (0, -1, 0), t))
    out.append(kit.block("f", lay.PANEL[0], lay.PANEL[1], B - 10, B - 9.6, 8, 111, m["galv"]))
    return out
