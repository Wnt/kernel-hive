"""LA120 printing works as far as they show through the clear cover, and the fanfold paper with its pile."""

import geo
from machines import la120_art as la
from machines import la120_case as case

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

HOLES = (la.PAPER_X - la.PAPER_W / 2 + 6.35, la.PAPER_X + la.PAPER_W / 2 - 6.35)


def lean(z, off=0.0):
    """Depth of the paper between the print line and the top of the tractors."""
    return 18.0 + (z - 86) * 0.24 + off


def tractor(m, s, x):
    """Pin-feed tractor; s = -1 on the left. The door in front of the pins has two wide ends and a slot."""
    g = m["tractor"]
    a, b = 9.0, 17.0  # half width of the stem, reach of the ends
    pts = [(-a, 100), (-b, 96), (-b, 88), (b, 88), (b, 96), (a, 101), (a, 137), (b, 142), (b, 151), (-b, 151), (-b, 142), (-a, 137)]
    pts = case.round_off([(x + p, z, 2.0) for p, z in pts], 2)
    door = geo.loft("tractor_door", [[Vector((u, lean(z, d), z)) for u, z in pts] for d in (-8, -4.5)], g)
    geo.bevel(door, 0.8, 1, 50)
    slot = geo.rrect(5, 38, 2.4, 3, x, 119)
    geo.cut(door, [geo.loft("s", [[Vector((u, lean(z, d), z)) for u, z in slot] for d in (-20, 10)], None)], m["dark"])
    out = [door]
    prof = [(lean(86, 3), 86), (lean(152, 3), 152), (lean(152, 34), 152), (lean(86, 34), 86)]
    x0, x1 = sorted((x + s * 14, x - s * 12))
    out.append(geo.prism("tractor_body", prof, "x", x0, x1, g, 1.5, 1))
    x0, x1 = sorted((x + s * 14, x + s * 24))
    out.append(geo.prism("tractor_hub", [(lean(100, 0), 100), (lean(118, 0), 118), (lean(118, 22), 118), (lean(100, 22), 100)], "x", x0, x1, m["rubber"], 1.5, 1))
    out.append(geo.box("tractor_latch", (12, 8, 8), (x + s * 21, lean(144, -2), 140), g, 1.2, 1))
    out += [geo.cylinder("pin", 1.6, lean(z, -5), lean(z, 3), "y", m["dark"], (x, z), 8) for z in (106.35, 119.05, 131.75)]
    return out


def works(m):
    parts = [*tractor(m, -1, HOLES[0]), *tractor(m, 1, HOLES[1])]
    parts.append(geo.prism("shaft_square", geo.rrect(9, 9, 0.8, 1, 47, 147), "x", -219.4, 219.4, m["gold"]))
    parts.append(geo.cylinder("shaft_round", 4.5, -219.4, 219.4, "x", m["steel"], (36, 109), 12))
    plate = case.round_off([(-2, 30, 6), (10, 92, 20), (30, 150, 16), (72, 157, 8), (150, 150, 8), (160, 30, 6)], 3)
    for s in (-1, 1):
        a, b = sorted((s * 215.5, s * 217))  # the clear cover swings past them
        parts.append(geo.prism("side_plate", plate, "x", a, b, m["gold"]))
        parts.append(geo.cylinder("side_screw", 6, 84.5, 88, "z", m["steel"], (s * 205, 46), 6))
    parts.append(geo.box("print_bar", (438, 30, 22), (0, 45, 62), m["steel"], 1.0, 1))
    parts.append(geo.box("rear_sheet", (442, 1.5, 98), (0, 73.5, 60), m["inner"], 0))
    parts.append(geo.box("ribbon", (410, 0.8, 13), (0, 9, 48), m["ribbon"], 0))
    parts.append(geo.box("guide", (438, 14, 5), (0, -8, 42), m["dark"], 0.6, 1))
    parts.append(geo.cylinder("carriage_rod", 5, -222, 222, "x", m["steel"], (-14, 54), 12))
    parts.append(geo.box("head", (26, 20, 26), (-150, -3, 52), m["dark"], 2, 2))
    parts.append(geo.box("head_fins", (18, 6, 7), (-150, -6, 78), m["steel"], 0.6, 1))
    parts.append(geo.box("fill_floor", (446, 62, 2), (0, -38, 40), m["void"], 0))
    parts.append(geo.box("fill_floor", (446, 160, 2), (0, 100, 40), m["void"], 0))
    parts.append(geo.box("fill_front", (446, 2, 44), (0, -48, 40), m["void"], 0))
    return parts


def strip(name, pts, mat, v):
    """A band of the web along (y, z) points; v(i) gives the pair of texture heights of span i."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    x0, x1 = la.PAPER_X - la.PAPER_W / 2, la.PAPER_X + la.PAPER_W / 2
    rows = [(bm.verts.new((x0, y, z)), bm.verts.new((x1, y, z))) for y, z in pts]
    for i, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
        f = bm.faces.new((a[0], a[1], b[1], b[0]))
        f.smooth = True
        lo, hi = v(i)
        for lp, uv in zip(f.loops, ((0, lo), (1, lo), (1, hi), (0, hi)), strict=True):
            lp[lay].uv = uv
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(mat)
    return ob


def at_length(c, n):
    """Point of a measured curve at length n."""
    for (y0, z0, a), (y1, z1, b) in zip(c, c[1:], strict=False):
        if n <= b + 1e-6:
            t = (n - a) / (b - a)
            return y0 + (y1 - y0) * t, z0 + (z1 - z0) * t
    return c[-1][:2]


def web(m, per=5, up=la.INCH):
    """The paper from the pile to the print line (blank, one inch of the drawn sheet over and over), then the printed sheet."""
    over = la.curve(la.OVER, per)
    total = over[-1][2]
    lens = [q[2] for q in over]
    printed = strip("paper", [q[:2] for q in over], m["paper"], lambda i: tuple((la.INCH + n / total * (la.SHEET - la.INCH)) / la.SHEET for n in lens[i : i + 2]))
    c = la.curve(la.UP, 12)
    end = c[-1][2]
    steps = [0.0]
    n = end % up
    while n <= end + 0.01:
        steps.append(n)
        n += up
    inch = la.INCH / la.SHEET
    pts = [at_length(c, q) for q in steps]
    first = 1 - (steps[1] - steps[0]) / la.INCH
    blank = strip("paper_up", pts, m["paper"], lambda i: (inch * first if i == 0 else 0.0, inch))
    return [printed, blank]


def pile(m, floor):
    """Fanfold pack on the floor between the legs."""
    h = 58
    ob = geo.box("pile", (la.PAPER_W, 279.4, h), (la.PAPER_X, 69, floor), m["bulk"], 0)
    top = geo.face("pile_top", [(la.PAPER_X + a * la.PAPER_W / 2, 69 + b * 139.7, floor + h + 0.3) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], (0, 0, 1), m["bulk"])
    lines = [geo.box("pile_line", (la.PAPER_W + 0.6, 280, 0.5), (la.PAPER_X, 69, floor + z), m["sheet"], 0) for z in (9, 17.5, 26, 36, 47)]
    return [ob, top, *lines]
