"""PDP-11/70: the two H960 racks (frame, rails, end panels, tops, rear doors, feet) and the table.
World frame: floor z = 0, middle of the pair x = 0, front -y, millimetres."""

import math

import geo
from machines import pdp1170_art as pa
from machines.pdp1170_front import U
from parts import mark

PITCH, END = 521.0, 19.0  # one rack to the next; thickness of an end panel
TOP, REAR = 1813.0, 377.0
RACK0, RACK1 = 90.0, 90.0 + 36 * U  # the 63 in of rack space
FACE = -345.0  # front of the rack rails
LEFT = (-PITCH, 0.0)  # left edges of the two racks
BAY = 1290.6  # floor of the open bay in the processor rack
WINDOWS = ((-148.0, 1347.0), (148.0, 1347.0), (-148.0, 548.0), (148.0, 548.0))
WIN = (142.0, 135.0)


def frame(m, x0, bay):
    """Uprights, head and foot of one rack; `bay` drills the rails where they show."""
    b, out = m["black"], []
    x1, inner = x0 + PITCH - 6, x0 + 6
    for a, s in ((inner, 1), (x1, -1)):
        lo, hi = sorted((a, a + s * 28))
        rail = geo.box("rail", (hi - lo, 3, RACK1 - RACK0), ((lo + hi) / 2, FACE + 1.5, RACK0), b, 0)
        if bay:
            c = a + s * 19.6
            zs = [BAY + U * k + d for k in range(9) for d in (6.35, 22.2, 38.1)]
            geo.cut(rail, [geo.cylinder("s", 3.6, FACE - 5, FACE + 9, "y", None, (c, z), 8) for z in zs], b)
        out.append(rail)
        out.append(geo.box("web", (3, 45, RACK1 - RACK0), (a + s * 1.5, FACE + 24, RACK0), b, 0))
        out.append(geo.box("post", (45, 45, TOP - 8 - RACK0), (a + s * 22.5, REAR - 45, RACK0), b, 1, 1))
        out.append(geo.box("side", (1, REAR - FACE - 110, TOP - 8 - RACK0), (a + s * 1, 16, RACK0), b, 0))
    mid, w = x0 + PITCH / 2, PITCH - 12
    out.append(geo.box("foot_rail", (w, 40, 58), (mid, FACE + 10, 30), b, 2, 1))
    out.append(geo.box("foot_rail", (w, 40, 58), (mid, REAR - 45, 30), b, 2, 1))
    for s in (-1, 1):
        out.append(geo.box("sill", (40, REAR - FACE - 60, 50), (mid + s * (w / 2 - 20), 14, 34), b, 0))
    # head: a stepped black surround behind the name board
    out.append(geo.box("head", (w, 34, TOP - RACK1 - 4), (mid, FACE + 11, RACK1 + 1), b, 1.5, 1))
    out.append(geo.box("head_step", (w - 6, 14, 13), (mid, FACE - 12, RACK1 + 4), b, 1.5, 1))
    for s in (-1, 1):
        out.append(geo.box("head_side", (3.5, 14, TOP - RACK1 - 8), (mid + s * (w / 2 - 1.8), FACE - 12, RACK1 + 4), b, 0.8, 1))
    for s in (-1, 1):  # bolts at the foot, then the levellers
        for z in (44, 72):
            out.append(geo.cylinder("bolt", 4.5, FACE - 13, FACE - 8, "y", m["steel"], (mid + s * 205, z), 6))
        for y in (FACE + 34, REAR - 60):
            c = (mid + s * 190, y)
            out.append(geo.cylinder("foot", 21, 0, 9, "z", m["cord_grey"], c, 18, 2))
            out.append(geo.cylinder("foot", 15, 9, 15, "z", m["cord_grey"], c, 14))
            out.append(geo.cylinder("stem", 6, 14, 34, "z", m["steel"], c, 8))
    return out


def roof(m, arts, x0, fan):
    """Top plate with the round opening of the fan, two rails and the raised cover over it."""
    b, mid = m["black"], x0 + PITCH / 2
    plate = geo.box("top", (PITCH - 12, REAR - FACE - 32, 3), (mid, 29, TOP - 6), b, 0)
    geo.cut(plate, [geo.cylinder("s", 125, TOP - 20, TOP + 10, "z", None, (mid, 40), 32)], b)
    out = [plate]
    for s in (-1, 1):
        out.append(geo.box("top_rail", (22, 610, 14), (mid + s * 165, 40, TOP - 3), b, 1.5, 1))
    lid = geo.box("top_cover", (356, 612, 3), (mid, 40, TOP + 11), b, 1, 1)
    if fan:
        n = 32
        for z, bulge in ((TOP - 98, 14), (TOP - 150, -20)):  # two shallow wire guards; no blades can be seen in the photo
            def ring(r, h):
                return [geo.Vector((mid + r * math.cos(2 * math.pi * i / n), 40 + r * math.sin(2 * math.pi * i / n), h)) for i in range(n)]

            out.append(geo.loft("fan_ring", [ring(r, z + d) for r, d in ((125, 0), (128, 0), (128, 4), (125, 4))], m["steel"], closed=True))
            ob = geo.loft("fan_guard", [ring(125, z + 2), ring(80, z + 2 + bulge * 0.7), ring(34, z + 2 + bulge)], m["decal"], cap0=False)
            lay, (u0, v0, u1, v1) = ob.data.uv_layers.new(name="art").data, arts["fan"][0]
            for lp in ob.data.loops:
                p = ob.data.vertices[lp.vertex_index].co
                lay[lp.index].uv = (u0 + (u1 - u0) * ((p.x - mid) / 250 + 0.5), v0 + (v1 - v0) * ((p.y - 40) / 250 + 0.5))
            out.append(ob)
        out.append(geo.cylinder("fan_hub", 33, TOP - 146, TOP - 86, "z", m["cord_black"], (mid, 40), 20, 3))
        for i in range(4):
            t = math.pi / 4 + math.pi / 2 * i
            out.append(geo.cylinder("fan_stay", 3, TOP - 150, TOP - 6, "z", m["steel"], (mid + 129 * math.cos(t), 40 + 129 * math.sin(t)), 6))
    return out, [lid]


def end_panel(m, side):
    """Pale sheet-steel side with folded front and rear edges and a closed top."""
    c, x = m["cream"], side * (PITCH + 1)
    z0, z1 = 34.0, TOP + 1
    y0, y1 = -385.0, REAR
    s = side
    # section in plan: outer skin, front fold returning inwards, step, and the same at the back
    sec = [(x + s * END, y0), (x + s * END, y1), (x, y1), (x, y1 - 24), (x + s * (END - 1.5), y1 - 24),
           (x + s * (END - 1.5), y0 + 26), (x + s * 5, y0 + 26), (x + s * 5, y0 + 14), (x - s * 3, y0 + 14), (x - s * 3, y0)]  # fmt: skip
    ob = geo.prism("end", sec, "z", z0, z1, c)
    geo.bevel(ob, 1.6, 2, 50)
    # closed top edge over the folds
    lo, hi = sorted((x - s * 3, x + s * END))
    return [ob, geo.box("end_cap", (hi - lo, y1 - y0, 3), ((lo + hi) / 2, (y0 + y1) / 2, z1 - 2), c, 1, 2)]


def rear_door(m, arts, x0):
    """Full-height black door hinged on its right side (seen from behind), with four grilles."""
    b, mid = m["black"], x0 + PITCH / 2
    w, z0, z1 = 503.0, 62.0, RACK1 + 100
    ob = geo.box("door", (w, 20, z1 - z0), (mid, REAR + 11, z0), b, 3, 2)
    geo.cut(ob, [geo.box("s", (w - 3, 24, z1 - z0 - 3), (mid, REAR + 8, z0 + 1.5), None, 0)], b)
    out = [ob]
    for x, z in WINDOWS:
        geo.cut(ob, [geo.box("s", (WIN[0], 40, WIN[1]), (mid + x, REAR + 12, z - WIN[1] / 2), None, 0)], b)
        out.append(mark(m, arts, "grille", WIN[1] + 1, (mid + x, REAR + 19.4, z), (-1, 0, 0), (0, 0, 1)))
    out.append(geo.box("stiffener", (128, 8, z1 - z0 - 40), (mid, REAR + 13, z0 + 20), b, 0.8, 1))
    out.append(geo.box("latch", (22, 2, 40), (mid + 226, REAR + 21.9, 924), b, 0.8, 1))
    out.append(geo.cylinder("latch", 8, REAR + 21, REAR + 29, "y", m["steel"], (mid + 226, 944), 14, 1))
    for z in (200, 900, 1600):
        out.append(geo.cylinder("hinge", 5, z, z + 60, "z", m["steel"], (mid - w / 2 + 3, REAR + 21), 10))
    return out


def loops(m):
    """The two cables that hang below the processor rack."""
    a = [(130, -368, 118), (160, -370, 62), (235, -372, 16), (315, -372, 13), (385, -370, 58), (415, -368, 118)]
    b = [(232, -380, 118), (246, -384, 66), (290, -386, 30), (340, -386, 29), (385, -384, 60), (404, -380, 118)]
    return [geo.tube("loop", a, 7, m["cord_black"], 8, 5), geo.tube("loop", b, 7.5, m["cord_grey"], 8, 5)]


def bar(name, p, q, s, mat, soft=True):
    """Square steel tube of side s between two points in one upright plane."""
    p, q = geo.Vector(p), geo.Vector(q)
    d = (q - p).normalized()
    a = d.cross(geo.Vector((1, 0, 0)))
    a = a.normalized() if a.length > 0.1 else geo.Vector((0, 1, 0))
    b = d.cross(a).normalized()
    k = s / 2
    ring = [a * k + b * k, a * k - b * k, a * -k - b * k, a * -k + b * k]
    ob = geo.loft(name, [[p + r for r in ring], [q + r for r in ring]], mat)
    if soft:
        geo.bevel(ob, 1.5, 1, 40)
    return ob


TABLE = (1000.0, 660.0, 745.0)


def table(m, fine=True):
    """Black glass on a black tube frame whose legs meet at the waist."""
    w, d, h = TABLE
    t = m["table"]
    out = [geo.box("glass", (w, d, 8), (0, 0, h - 8), t, 2 if fine else 0, 2)]
    zt, zw, y = h - 22, 430.0, d / 2 - 25
    for s in (-1, 1):
        x = s * (w / 2 - 60)
        for f in (-1, 1):
            out += [bar("leg", (x, f * y, zt + 6), (x, f * 15, zw), 26, t, fine), bar("leg", (x, f * 15, zw), (x, f * y, 0), 26, t, fine)]
        out.append(bar("cross", (x, -y, zt), (x, y, zt), 25, t, fine))
        out.append(bar("cross", (x, -y * 0.55, 190), (x, y * 0.55, 190), 22, t, fine))
    for f in (-1, 1):
        out.append(bar("long", (-w / 2 + 60, f * y, zt), (w / 2 - 60, f * y, zt), 25, t, fine))
    out.append(bar("long", (-w / 2 + 60, -135, 575), (w / 2 - 60, -135, 575), 18, t, fine))
    out.append(bar("long", (-w / 2 + 60, 0, 190), (w / 2 - 60, 0, 190), 22, t, fine))
    return out
