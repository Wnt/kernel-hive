"""The full-height front door of the p5 550Q: a charcoal frame with a black glass-like panel at the top, the blue handle under it, a
field that slants back from the right to the left, and three ledges at the foot. Shape and places SCALED from the front of IBM's
picture of the deskside p5-520, which has the same door; depths ESTIMATE, by eye from the same picture.
"""

import geo
from parts import mark, wide

from machines.p5550q_kit import DOOR, FRONT, X, rect, slab

LOW, TOP = 5.0, 531.0
DEEP = 28.0  # of the field at its left edge
RISE = 1.6  # climb of the ledges for each millimetre of depth
XF0, XF1 = X(44.5), X(190.5)  # the field
XE = X(6.4)  # inner edge of the left frame
GLASS = (X(31.3), X(200.4), 361.0, 530.4)
GRIP = (X(31.3), X(109.7), 342.0, 360.4)
LEDGES = ((77.0, None), (43.0, 70.0), (10.0, 36.0))  # upper edge of each ledge, underside of the one above
HINGE = (X(201.0), FRONT + DOOR, 0.0)


def scoop(z0, z1, flat_top=False):
    """Cutter behind one opening: the slanting left wall, the field, the rising ledge and the underside of the next one."""

    def ring(z, k):
        plan = [(XE, 0.0), (XE, -5.0), (XF1, -5.0), (XF1, 0.0), (XF0, DEEP)]
        return [geo.Vector((x, FRONT + d, z + k * d)) for x, d in plan]

    return geo.loft("c", [ring(z0, RISE), ring(z1, 0.0 if flat_top else RISE)], None)


def strip():
    """Cutter of the slanting wall beside the glass."""
    d = DEEP * (GLASS[0] - XE) / (XF0 - XE)
    plan = [(XE, FRONT), (XE, FRONT - 5), (GLASS[0], FRONT - 5), (GLASS[0], FRONT + d)]
    return geo.prism("c", plan, "z", GLASS[2] - 0.5, 521.0, None)


def frame(m, back=True):
    s = m["door"]
    ob = geo.box("doorframe", (201.0, DOOR, TOP - LOW), (0, FRONT + DOOR / 2, LOW), s, 1.6 if back else 0, 2)
    for z0, z1 in LEDGES:
        geo.cut(ob, [scoop(z0, z1 or GLASS[2], z1 is None)], s)
    geo.cut(ob, [strip()], s)
    if not back:
        return [ob]
    # hollow back between ribs, as in IBM's drawing of the open door
    y0, y1 = FRONT + DEEP + 4.5, FRONT + DOOR + 5
    rows = [(20, 96), (100, 180), (184, 262), (266, 346), (350, 432), (436, 518)]
    geo.cut(
        ob,
        [slab("c", a, b, z0, z1, y0, y1, None) for z0, z1 in rows for a, b in ((-94, -34), (-31, 31), (34, 94))],
        m["doorin"],
    )
    return [ob]


def glass(m, arts):
    x0, x1, z0, z1 = GLASS
    ob = slab("glass", x0, x1, z0, z1, FRONT - 0.8, FRONT + 1.4, m["gloss"], 0.7, 2)
    return [ob, wide(m, arts, "ibm", 34.0, (X(162.4), FRONT - 0.86, 508.0))]


def handle(m):
    """Bowed metal-blue plate below the glass; a hollow behind its lower edge takes the fingers."""
    x0, x1, z0, z1 = GRIP
    n, loops = 12, []
    for d, inset in ((3.0, 0.0), (0.6, 0.0), (0.0, 0.6)):
        top = [(x0 + inset + (x1 - x0 - 2 * inset) * i / n, z1 - inset) for i in range(n + 1)]
        low = [(x, z0 + inset) for x, _z in reversed(top)]
        loops.append(
            [geo.Vector((x, FRONT - 0.4 + d + 9.0 * ((x - x0) / (x1 - x0) - 0.35) ** 2, z)) for x, z in top + low]
        )
    ob = geo.loft("handle", loops, m["handle"])
    return [ob, slab("handleback", x0 + 1, x1 - 1, z0 + 4, z1, FRONT + 3.5, FRONT + 9, m["door"])]


def fittings(m):
    """Hinge pins at the right, catches on the left edge of the back."""
    y = FRONT + DOOR
    out = [
        geo.cylinder("hingepin", 3.0, z, z + 14, "z", m["black"], (HINGE[0] - 4.5, y + 0.2), 10) for z in (26.0, 466.0)
    ]
    for z in (120.0, 420.0):
        out.append(slab("catch", -97.0, -89.0, z, z + 16, y - 6, y + 3.0, m["black"], 0.6))
    return out


def door(m, arts):
    out = frame(m) + glass(m, arts) + handle(m) + fittings(m)
    # the badge stands on the topmost ledge, which rises to the rear: its foot is at the front
    up = geo.Vector((0, 1.0, RISE)).normalized()
    y = 11.0
    normal = geo.Vector((0, -RISE, 1.0)).normalized()
    at = geo.Vector((X(58.0), FRONT + y, LEDGES[0][0] + RISE * y)) + normal * 0.12
    out.append(mark(m, arts, "badge", 14.2, at, (1, 0, 0), up))
    return out


def far(m, k):
    x0, x1, z0, z1 = GLASS
    grip = geo.prism("f", rect(*GRIP), "y", FRONT + 0.4, FRONT + 8, k)
    return [*frame(m, False), geo.prism("f", rect(x0, x1, z0, z1), "y", FRONT - 0.8, FRONT + 1, k), grip]
