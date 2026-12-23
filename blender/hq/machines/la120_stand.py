"""LA120 pedestal: pan under the housing, two sheet-metal legs on square tubes, the electronics box between them, cords."""

import math

import geo
from machines import la120_case as case
from parts import connector, mark

FLOOR = -666.0  # the floor in the housing's frame
TUBE = (-650.0, -624.6)  # foot tubes, 1 in square
OUT = 307.0  # outer face of the legs
BOX = (30.0, 257.0, -385.0)  # electronics box between the legs: front, rear, bottom
REAR = 257.0


def pan(m):
    a = geo.rrect(628, 509, 3, 2, 0, 12.5)
    b = geo.rrect(614, 466, 3, 2, 0, 23)
    ob = geo.loft("pan", [geo.xy(b, -33), geo.xy(b, -31.5), geo.xy(a, -0.5), geo.xy(a, 2)], m["stand"])
    geo.cut(ob, [geo.box("s", (420, 26, 80), (0, -3, -50), None, 0)], m["dark"])  # paper slot
    return ob


def slots(s):
    """Two rows of eleven upright vents in the flank of a leg."""
    out = []
    for z0, z1 in ((-246.5, -205), (-299, -257)):
        for i in range(11):
            pts = geo.rrect(4.0, z1 - z0, 1.95, 2, 40 + 8.45 * i, (z0 + z1) / 2)
            out.append(geo.prism("s", pts, "x", s * OUT - 2.6, s * OUT + 2.6, None))
    return out


def leg(m, s):
    k = m["stand"]

    def bx(name, a, b, y0, y1, z0, z1, mat=k, r=0.0):
        x0, x1 = sorted((s * a, s * b))
        return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 1)

    side = bx("leg", 284, OUT, -85, REAR, TUBE[1], -33, r=1.2)
    geo.cut(side, slots(s), m["slot"])
    parts = [side, bx("leg_post", 274, 285, 228, REAR, TUBE[1], -33.2), bx("leg_channel", 280, 285, -70, 20, TUBE[1] + 6, -36)]
    tube = bx("foot", 281.9, OUT, -278, 273, *TUBE, r=1.6)
    parts.append(tube)
    for y in (-278.6, 273.6):
        parts.append(bx("foot_cap", 283, OUT - 1.1, y - 1.2, y + 1.2, TUBE[0] + 1, TUBE[1] - 1, m["rubber"], 0.8))
    x = s * 294.4
    for y in (-182, 214):
        parts.append(geo.cylinder("foot_stem", 6, FLOOR + 11, TUBE[0] + 1, "z", m["steel"], (x, y), 10))
        prof = [(20.5, 0), (24, 2), (24, 8.5), (25, 9), (25, 10.5), (20, 13)]
        parts.append(geo.loft("foot_pad", [geo.xy([(x + r * c, y + r * d) for c, d in RING], FLOOR + z) for r, z in prof], m["rubber"]))
    return parts


RING = [(math.cos(0.3927 * i), math.sin(0.3927 * i)) for i in range(16)]


def housing(m, arts):
    """The box of the electronics: plain front sheet with the mains entry at its left, a door behind."""
    k = m["stand"]
    y0, y1, z0 = BOX
    parts = [geo.box("box", (560, y1 - y0 - 8, -33 - z0), (0, (y0 + y1) / 2 - 2, z0), k, 0)]
    parts.append(geo.box("box_front", (526, 3, -34 - z0), (0, y0 - 1.5, z0), k, 0.8, 1))
    # mains entry in the set-back strip beside the left leg
    x, f = -271.5, y0
    parts.append(geo.box("switch_frame", (14, 3, 37), (x, f - 0.5, -306), m["dark"], 0.6, 1))
    rock = geo.prism("switch", [(f - 2, -304), (f - 5.5, -304), (f - 3, -287.5), (f - 3.4, -271), (f - 2, -271)], "x", x - 5, x + 5, m["knob"])
    parts += [rock, geo.box("inlet", (22, 5, 30), (x + 3, f - 2, -357), m["dark"], 1.2, 1)]
    ax = ((1, 0, 0), (0, 0, 1))
    front = y0 - 3.1
    parts.append(geo.cylinder("fuse", 8.5, front - 11, front + 1, "y", m["dark"], (-209, -349), 20, 1.0))
    parts.append(geo.box("fuse_slot", (10, 0.6, 1.6), (-209, front - 11.1, -349.8), m["void"], 0))
    parts += [mark(m, arts, "amp", 12, (-209, front - 0.05, -329), *ax), mark(m, arts, "fuse", 39, (-167, front - 0.05, -349.5), *ax)]
    # rear door
    door = geo.box("door", (546, 2.5, 361), (0, y1 - 1.5, z0 - 9), k, 1.0, 1)
    geo.cut(door, [geo.box("s", (124, 20, 66), (3, y1 + 2, -151), None, 0)], k)
    parts.append(door)
    parts.append(geo.box("door_dish", (124, 1, 66), (3, y1 - 6, -151), k, 0))
    rim = geo.box("door_rim", (128, 2.2, 70), (3, y1 + 0.4, -153), k, 0.6, 1)
    geo.cut(rim, [geo.box("s", (118, 30, 60), (3, y1, -148), None, 0)], k)
    parts.append(rim)
    rear = ((-1, 0, 0), (0, 0, 1))
    parts.append(mark(m, arts, "name", 38, (3, y1 - 5.4, -118), *rear))
    parts += [mark(m, arts, "oval", 27, (-232, y1 + 0.1, -94.5), *rear), mark(m, arts, "small", 22, (-232, y1 + 0.1, -127), *rear)]
    for x in (-265, 265):
        parts.append(geo.cylinder("door_screw", 5.5, y1 - 0.5, y1 + 2, "y", m["steel"], (x, -46), 14, 0.6))
        parts.append(geo.box("door_screw_slot", (7, 0.5, 1.2), (x, y1 + 1.95, -46.6), m["void"], 0))
    # labels on the sloping rear flange of the pan
    n = geo.Vector((0, 31, -11)).normalized()
    up = (0, 11, 31)
    mid = geo.Vector((0, 261.6, -16)) + n * 0.25
    for name, h, x in (("round", 20, 196), ("rate", 21, 82), ("power", 20, -75), ("listed", 21, -185), ("class", 21, -265)):
        parts.append(mark(m, arts, name, h, (x, mid.y, mid.z), (-1, 0, 0), up))
    # signal cable: socket under the box, near the right-hand leg seen from behind
    under = [geo.move(p, (0, 0, 0)) for p in connector(m, -228, 0, 53, 12.5, 0)]
    for p in under:
        geo.move(p, (0, 215, z0 - 2), (90, 0, 0))
    return parts + under


def cords(m):
    """Mains cord from the front of the box round the left leg; signal cable from under the box: both run off along the floor behind."""
    k = m["rubber"]
    x, f, z0 = -268.5, BOX[0], BOX[2]
    parts = [geo.box("plug", (17, 27, 24), (x, f - 16, -354), k, 3, 2)]
    parts.append(geo.tube("mains", [(x, f - 28, -343), (x, f - 44, -348), (x, f - 46, -372), (x + 1, f - 18, -400), (x + 2, f + 60, -412), (x + 2, f + 170, -430),
                                    (x + 4, f + 208, -520), (x + 4, f + 226, FLOOR + 40), (x + 6, f + 262, FLOOR + 5), (x + 26, f + 330, FLOOR + 4),
                                    (x + 70, f + 400, FLOOR + 4)], 3.6, k, 8, 5))  # fmt: skip
    parts.append(geo.box("clamp", (12, 14, 12), (-279, f + 172, -437), k, 2, 1))
    parts.append(geo.box("signal_hood", (56, 16, 34), (-228, 215, z0 - 42), k, 2.5, 2))
    parts.append(geo.tube("signal", [(-228, 215, z0 - 40), (-228, 216, z0 - 70), (-226, 224, -560), (-222, 244, FLOOR + 40), (-214, 290, FLOOR + 6), (-190, 350, FLOOR + 5),
                                     (-140, 420, FLOOR + 5)], 4.6, k, 8, 5))  # fmt: skip
    return parts


def far(m):
    k = m["case"]
    out = [geo.hull("f", [(-307, -210, -33), (307, -210, -33), (307, 256, -33), (-307, 256, -33)], [(-314, -242, 0), (314, -242, 0), (314, 267, 0), (-314, 267, 0)], k)]
    out.append(geo.box("f", (548, REAR - 28, -33 - BOX[2]), (0, (REAR + 28) / 2, BOX[2]), k, 0))
    for s in (-1, 1):
        x = s * 295.5
        out.append(geo.box("f", (23, 342, -33 - TUBE[1]), (x, 86, TUBE[1]), k, 0))
        out.append(geo.box("f", (25, 551, 25.4), (s * 294.4, -2.5, TUBE[0]), k, 0))
        out += [geo.cylinder("f", 24.5, FLOOR, TUBE[0], "z", k, (s * 294.4, y), 8) for y in (-182, 214)]
    return out


__all__ = ["case", "cords", "far", "housing", "leg", "pan"]
