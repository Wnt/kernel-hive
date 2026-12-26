"""Sheet metal of the 7151 console: end panels, hood, upright face, desk panels, table, frame, covers."""

import math

import geo
from machines import ibm7094_layout as lay
from machines.ibm7094_kit import K, box

W = lay.W


def face(k, x=0.0, v=0.0, d=0.0):
    """Frame on the upright face: x across, y up the slope, z out of it."""
    u = lay.UP
    c, s = math.cos(lay.TILT), math.sin(lay.TILT)
    return k.on((x, lay.FOOT[0] + u[1] * v - c * d, lay.FOOT[1] + u[2] * v + s * d), (1, 0, 0), u)


def desk(k, x=0.0, s=0.0, d=0.0):
    """Frame on the desk panel at `s` mm down from the upright face: y points to the rear, z out of it."""
    b = lay.BACK
    v = lay.DESK - s
    return k.on((x, lay.JOINT[0] + b[1] * v - b[2] * d, lay.JOINT[1] + b[2] * v + b[1] * d), (1, 0, 0), b)


def ends(m):
    """End panels that carry everything; their upper edge follows the desk panel and stands a little proud."""
    out = []
    y0, y1 = lay.JOINT[0], lay.REAR
    prof = [(y0, 8), (y1, 8), (y1, 796), (lay.FOOT[0], 796), (y0, 754)]
    for s in (-1, 1):
        a, b = sorted((s * W, s * (W + lay.SLAB)))
        out.append(geo.prism("end", prof, "x", a, b, m["cream"], 1.6, 2))
        for y in (y0 + 40, y1 - 40):
            out.append(geo.cylinder("foot", 13, 0, 9, "z", m["black"], (s * (W + 11), y), 10))
    return out


def hood(m, arts, mat):
    """Sides, roof and rear of the upper part."""
    x0, z0 = W - 0.8, lay.FOOT[1]
    lip = lay.FOOT[0] + 68
    prof = [(lay.FOOT[0], z0), (lay.REAR - 6, z0), (lay.REAR - 6, lay.TOP - 5), (lip, lay.TOP - 5)]
    out = []
    for s in (-1, 1):
        a, b = sorted((s * x0, s * (x0 - 10)))
        out.append(geo.prism("side", prof, "x", a, b, m["cream"], 1.2, 2))
    out.append(box("roof", -x0, x0, lip - 3, lay.REAR - 6, lay.TOP - 14, lay.TOP, m["cream"], 2.0))
    out.append(box("back", -x0 + 10, x0 - 10, lay.REAR - 12, lay.REAR - 7, z0, lay.TOP - 8, m["cream"], 1.0))
    return out


def plate(m, arts, mat):
    """Upright face with the opening for the engineer's panel."""
    a, b = lay.CE[0] - lay.C + 8, lay.CE[1] - lay.C - 8
    v0, v1 = lay.vy(lay.CE[3]) + 8, lay.vy(lay.CE[2]) - 8
    w, top = W - 11, lay.RISE - 12
    k = K(arts, mat)
    face(k)
    for x0, x1, y0, y1 in ((-w, a, 0, top), (b, w, 0, top), (a, b, 0, v0), (a, b, v1, top)):
        k.slab(x0, x1, y0, y1, -3, 0, "cream")
    d = -27
    for x0, x1, y0, y1 in ((a - 2, a, v0, v1), (b, b + 2, v0, v1), (a, b, v0 - 2, v0), (a, b, v1, v1 + 2)):
        k.slab(x0, x1, y0, y1, d, -3, "gate")
    return [k.out("face_plate")]


def desks(m, arts, mat):
    """Left desk panel with the keys, and the plain lid at the right."""
    out = []
    for n, x0, x1 in (("deskleft", -W + 1, lay.LID - 1), ("desklid", lay.LID + 1, W - 1)):
        k = K(arts, mat)
        desk(k, 0, lay.DESK)
        k.slab(x0, x1, 2, lay.DESK - 1.5, -3, 0, "desk", 0.8)
        for s0, s1 in ((2, 5), (lay.DESK - 5, lay.DESK - 2)):
            k.slab(x0, x1, s0, s1, -20, -3, "desk")
        out.append(k.out(n))
    k = K(arts, mat)
    desk(k, 0, lay.DESK)
    k.slab(-W + 2, W - 2, -2, lay.DESK, -60, -58, "void")
    k.slab(-W + 2, W - 2, lay.DESK - 5, lay.DESK, -58, -4, "void")
    out.append(k.out("deskpan"))
    return out


def table(m, arts, mat):
    """The white table over its full width with the dark wedge under it, and the box with the hour meters."""
    f, (y, z) = lay.FRONT, lay.JOINT
    out = [box("table", -W, W, f, y - 1, z - 25, z, m["table"], 2.2, 3)]
    prof = [(f + 8, z - 26), (y - 2, z - 26), (y - 2, z - 118), (f + 14, z - 30)]
    out.append(geo.prism("wedge", prof, "x", -W + 6, W - 6, m["kick"], 0.8, 1))
    for s in (-1, 1):
        a, b = sorted((s * (W - 6), s * (W - 1)))
        out.append(geo.prism("wedge_end", prof, "x", a, b, m["cream"], 0.8, 1))
    x0, x1, y0, y1 = 520, 712, -470, -345
    k = K(arts, mat)
    k.on((0, 0, z), (1, 0, 0), (0, 1, 0))
    k.slab(x0 + 6, x1 - 6, y0 + 8, y1 - 4, 0, 9, "black")
    k.slab(x0, x1, y0, y1, 9, 58, "white", 1.6)
    k.on(((x0 + x1) / 2, y0, z + 34))
    for x in (-54, 52):
        k.slab(x - 19, x + 19, -6.5, 6.5, 0, 1.4, "steel")
        k.label("hours", 34, 9, x, 0, 1.6)
    k.tube([(6, 0), (6, 3), (4, 4), (4, 6)], "steel", "z", 14)
    out.append(k.out("meters"))
    return out


def covers(m, arts, mat):
    """Kick plate in front, its upper sheet, eight gate doors at the rear."""
    out = [box("kickplate", -W + 3, W - 3, -62, -58, lay.BOTTOM + 14, 606, m["kick"], 1.0)]
    y = lay.REAR
    for i in range(lay.GATES):
        x = W - 42 - lay.GATE_W * (i + 0.5)
        k = K(arts, mat)
        k.on((x, y, lay.GATE_Z[0]), (-1, 0, 0), (0, 0, 1))
        w, h = lay.GATE_W / 2 - 1.5, lay.GATE_Z[1] - lay.GATE_Z[0]
        k.slab(-w, w, 0, h, -14, 0, "gate", 1.5)
        k.slab(-16, 16, 14, 26, 0, 3, "steel", 0.8)
        out.append(k.out(f"gate_{i + 1}"))
    return out


def frame(m, arts, mat):
    """Welded frame between the end panels."""
    k = K(arts, mat)
    y0, y1, b = -56, lay.REAR - 16, lay.BOTTOM
    for y in (y0 + 13, y1 - 13):
        k.slab(-W, W, y - 13, y + 13, b, b + 26, "frame")
        k.slab(-W, W, y - 13, y + 13, 764 if y > 0 else 606, 780 if y > 0 else 632, "frame")
    for x in (-W + 13, -80, 262, W - 13):
        k.slab(x - 13, x + 13, y0, y0 + 24, b + 26, 606, "frame")
    for x in (-W + 13, W - 13):
        k.slab(x - 13 - 14 * (x > 0), x + 13 + 14 * (x < 0), y1 - 24, y1, b + 26, 764, "frame")
        k.slab(x - 13, x + 13, y0 + 26, y1 - 26, b, b + 26, "frame")
    for x in (-510, 470):
        k.slab(x - 34, x + 34, y0 - 3, y0, b - 2, b + 30, "steel")
    k.slab(-W + 28, W - 28, y0 + 26, y1 - 26, b + 2, b + 5, "void")
    return [k.out("framework")]
