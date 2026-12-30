"""Case of the TRS-80 Model III: the upper shell in one piece, the pan, the picture-tube frame, the tube and the name plate.

Case frame in millimetres: x right, front -Y, z up from the desk, y 0 about where the face meets the keyboard; trs80m3.desk
moves it onto the middle of the footprint. The sizes come from nine photographs solved together (sources.md)."""

import math

import geo
from machines.kaypro import case as kaypro_case

try:
    import bmesh
    import bpy
except ImportError:
    bmesh = bpy = None

SEAM = 32.4  # where the upper shell stands on the pan
LEAN, SLOPE, FALL = 10.2, 8.33, 10.85  # degrees: the face backwards, the keyboard deck, the top
FACE0, DECK0 = (0.0, -49.7, 97.1), (0.0, -200.7, 51.3)  # origins of the two sloping frames
WALL = 3.4
PORTS = (270.0, 296.0)  # the notch for the mains lead in the rear edge of the pan
NOTCH = (-216.5, -136.0)


def onface(ob):
    """From a frame that stands upright (x, y into the machine, z up) onto the leaning face."""
    return geo.move(ob, FACE0, (-LEAN, 0, 0))


def ondeck(ob):
    """From a flat frame (x, y up the slope, z off the deck) onto the keyboard slope."""
    return geo.move(ob, DECK0, (SLOPE, 0, 0))


def facept(x, d, u):
    a = math.radians(LEAN)
    return (x, FACE0[1] + d * math.cos(a) + u * math.sin(a), FACE0[2] - d * math.sin(a) + u * math.cos(a))


def outline(verts, inset=0.0, seg=6):
    """Polygon of (a, b, radius), counter-clockwise, drawn in by `inset` and rounded; a rounded corner gives seg + 1 points."""
    n = len(verts)
    lines = []
    for i in range(n):
        (ax, ay, _), (bx, by, _) = verts[i], verts[(i + 1) % n]
        ln = math.hypot(bx - ax, by - ay)
        dx, dy = (bx - ax) / ln, (by - ay) / ln
        lines.append((ax - dy * inset, ay + dx * inset, dx, dy))
    out = []
    for i in range(n):
        px, py, ax, ay = lines[i - 1]
        qx, qy, bx, by = lines[i]
        cr = ax * by - ay * bx
        t = ((qx - px) * by - (qy - py) * bx) / cr
        cx, cy = px + ax * t, py + ay * t
        r = verts[i][2]
        if not r:
            out.append((cx, cy))
            continue
        r = max(r - inset if cr > 0 else r + inset, 0.1)
        turn = math.atan2(cr, ax * bx + ay * by)
        d = r * abs(math.tan(turn / 2))
        side = 1 if cr > 0 else -1
        mx, my = cx - ax * d - ay * r * side, cy - ay * d + ax * r * side  # middle of the arc
        a0 = math.atan2(cy - ay * d - my, cx - ax * d - mx)
        for k in range(seg + 1):
            a = a0 + turn * k / seg
            out.append((mx + r * math.cos(a), my + r * math.sin(a)))
    return out


def side(inset=0.0):
    """The case from the side, (y, z): bull nose, slope, hollow, face, and the leaning rear; the top is left open upwards."""
    v = [
        (-222.6, 12.0, 0),
        (298.9, 12.0, 0),
        (275.4, 340.0, 0),
        (-6.05, 340.0, 0),
        (-54.07, 72.77, 26),
        (-222.6, 48.1, 17),
    ]
    return outline(v, inset, 8)


def section(y, inset=0.0):
    """Half-round tunnel at depth y, (x, z): side walls, rounded upper corners, the faintly bowed top."""
    t = min(1.0, max(0.0, (y + 40.0) / 330.0))
    w0, s = 239.5 - 4.5 * t, 0.0305 + 0.0265 * t
    w0 -= 3.0 * min(1.0, max(0.0, (-40.0 - y) / 182.0))  # the plan draws in a little towards the nose
    top = 318.2 - math.tan(math.radians(FALL)) * (max(y, -40.0) + 9.5)
    w1 = w0 - s * (top - SEAM)
    lo = 5.0
    v = [(-w0 - s * (SEAM - lo), lo, 0), (w0 + s * (SEAM - lo), lo, 0), (w1, top, 23), (-w1, top, 23)]
    p = outline(v, inset, 8)
    corner, rest = p[2:11], p[11:20]
    row = [(corner[-1][0] + (rest[0][0] - corner[-1][0]) * k / 12, corner[-1][1]) for k in range(1, 12)]
    bow = 3.6 - 1.6 * t
    out = [p[0], p[1], *corner, *row, *rest]
    return [(x, z + (bow * (1 - (x / w1) ** 2) if z > top - 30 and abs(x) < w1 else 0.0)) for x, z in out]


def lean(z, y):
    """The cross joints of the rear lean a little, as its wall does."""
    return y - 0.061 * (z - 269.0) if y > 60 else y


def tunnel(name, inset=0.0, stations=None, step=2.0):
    st = stations or [(-260, 0), (-222, 0), (-40, 0), (100, 0), (246.6, 0), (247.0, step), (330, step)]
    return geo.loft(name, [[geo.Vector((x, lean(z, y), z)) for x, z in section(y, inset + d)] for y, d in st], None)


def volume(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    v = bm.calc_volume(signed=True)
    bm.free()
    return v


def outward(ob):
    """Turn the skin of a closed mesh round when it faces inwards: Blender guesses wrongly on thin bent shapes."""
    if volume(ob) < 0:
        ob.data.flip_normals()
    return ob


def carve(ob, cutters, inner):
    """geo.cut with a check. Blender's exact solver tells inside from outside at the outermost corner of the body, and where many
    nearly flat faces meet there it can guess wrong and add the cutter. The volume shows it; turned, the body has another
    outermost corner, so each try turns body and cutter another way."""
    before, was = ob.data.copy(), volume(ob)
    for turn in ((0, 0, 0), (0, 90, 0), (0, 0, 90), (31, 17, 0), (47, 0, 29), (0, 61, 40), (-35, 25, 70)):
        tools = []
        for c in cutters:
            t = c.copy()
            t.data = c.data.copy()
            bpy.context.collection.objects.link(t)
            tools.append(geo.move(t, (0, 0, 0), turn))
        geo.move(ob, (0, 0, 0), turn)
        geo.cut(ob, tools, inner)
        if 0 < volume(ob) < was:
            for i in (2, 1, 0):  # and back, the last turn first
                geo.move(ob, (0, 0, 0), tuple(-v if k == i else 0 for k, v in enumerate(turn)))
            break
        ob.data = before.copy()
    else:
        raise ValueError(f"carve() failed on '{ob.name}'")
    for c in cutters:
        bpy.data.objects.remove(c)
    geo.shade(ob)


def meet(ob, other):
    """Keep only what lies in both."""
    other.data.materials.clear()
    for k in ob.data.materials:
        other.data.materials.append(k)
    m = ob.modifiers.new("i", "BOOLEAN")
    m.object, m.operation, m.solver = other, "INTERSECT", "EXACT"
    geo.apply_mods(ob)
    bpy.data.objects.remove(other)
    return ob


def soften(ob, r, seg, keep):
    """Round the sharp edges whose middle passes `keep`."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
    bmesh.ops.dissolve_limit(bm, angle_limit=math.radians(0.5), verts=bm.verts, edges=bm.edges)
    es = [
        e
        for e in bm.edges
        if len(e.link_faces) == 2
        and e.calc_face_angle() > math.radians(35)
        and keep((e.verts[0].co + e.verts[1].co) / 2)
    ]
    bmesh.ops.bevel(
        bm, geom=es, offset=r, segments=seg, profile=0.5, affect="EDGES", clamp_overlap=False, miter_outer="ARC"
    )
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob)
    return ob


# --- openings --------------------------------------------------------------------

SCREEN = (-219.5, 56.5, 0.0, 213.0)  # on the face: x from, to, height from, to
BAYS = ((73.2, 217.2, 138.5, 213.5), (73.4, 217.4, 0.0, 75.5))  # upper and lower drive
KEYS = (-219.0, 219.0, 0.0, 123.7)  # on the deck


def flared(x0, x1, z0, z1, r, y0=-6.0, y1=16.0, e=0.9):
    """Cutter for an opening in an upright wall at y 0, with a small rounded edge."""

    def ring(g, y):
        return geo.xz(geo.rrect(x1 - x0 + 2 * g, z1 - z0 + 2 * g, r + g, 4, (x0 + x1) / 2, (z0 + z1) / 2), y)

    return geo.loft("s", [ring(e, y0), ring(e, 0.0), ring(0.3 * e, 0.4 * e), ring(0, e), ring(0, y1)], None)


XG = [s * v for v in (164.2, 98.6, 33.0) for s in (-1, 1)]  # middles of the vent groups
VENT = [153.6 + 5.72 * i for i in range(11)]  # their slots, by depth


def shell(m):
    """Upper case: one moulding from the nose to the rear wall."""
    ob = meet(geo.prism("shell", side(), "x", -270, 270, m["case"]), tunnel("t"))
    soften(ob, 8.0, 4, lambda p: p.z > 14 and p.y + 0.061 * (p.z - 269) > 251)
    soften(ob, 4.6, 4, lambda p: p.z > 14 and p.y < 240)
    carve(ob, [geo.box("s", (600, 700, 60), (0, 40, SEAM - 60), None, 0)], m["inner"])
    band(ob, m)
    vents(ob, m)
    for x0, x1, z0, z1, r in ((*SCREEN, 6.5), *((*b, 7.0) for b in BAYS)):
        carve(ob, [onface(flared(x0, x1, z0, z1, r))], m["case"])
    x0, x1, v0, v1 = KEYS
    well = [
        geo.xy(geo.rrect(x1 - x0 + 2 * g, v1 - v0 + 2 * g, 6 + g, 4, 0, (v0 + v1) / 2), z)
        for g, z in ((0.9, 5), (0.9, 0), (0.3, -0.4), (0, -0.9), (0, -14))
    ]
    carve(ob, [ondeck(geo.loft("s", well, None))], m["case"])
    a, b = NOTCH
    lead = geo.prism("s", geo.rrect(b - a - 3, 60, 5, 3, (a + b) / 2, 34.0), "y", 262, 320, None)
    carve(ob, [lead], m["case"])
    hollow = meet(geo.prism("s", side(WALL), "x", -270, 270, None), tunnel("t", WALL))
    carve(ob, [geo.move(hollow, (0, 0, -0.01))], m["inner"])
    ob.data.validate()
    a, b = a + 1.5, b - 1.5
    # the moulding lines the notch as far as the plate of the leads
    lining = [geo.box("lining", (2.0, 25.5, 34.0), (x, 281.0, SEAM), m["case"], 0) for x in (a - 1, b + 1)]
    return [ob, *lining, geo.box("lining", (b - a + 4, 25.5, 2.0), ((a + b) / 2, 281.0, 64.0), m["case"], 0)]


def band(ob, m):
    """The sunk band over the top and round both upper edges."""

    def low(y):
        return 270.4 - 0.2 * (y - 142.0)

    pick = [
        i for i, q in enumerate(section(141.0, 1.8)) if i > 1 and q[1] > low(141.0) + 1
    ]  # the same points at both ends

    def arch(y, d, out=False):
        z, pts = low(y), section(y, d)
        p = [pts[i] for i in pick]
        w = p[0][0] + 0.7
        if out:
            p = [(q[0] * 1.06, q[1] + 14) for q in p]
            w *= 1.06
        return [(w, z), *p, (-w, z)]

    rings = []
    for y in (141.0, 215.0):
        inner, outer = arch(y, 1.8), arch(y, 0.0, True)
        rings.append(
            [geo.Vector((x, lean(z, y), z)) for x, z in inner]
            + [geo.Vector((x, lean(z, y), z)) for x, z in outer[::-1]]
        )
    carve(ob, [outward(geo.loft("s", rings, None))], m["case"])


def vents(ob, m):
    """Slots of the band, and the row of slots before the rear edge."""
    cuts = [geo.box("s", (50.5, 2.7, 60), (x, y, 230 + (180 - y) * 0.19), None, 0) for x in XG for y in VENT]
    cuts += [
        geo.box("s", (60, 2.7, 60), (s * 236.6, y, 274.6 - 0.2 * (y - 142)), None, 0) for s in (-1, 1) for y in VENT
    ]
    carve(ob, cuts, m["dull"])
    rows = [geo.box("s", (3.4, 15.0, 40), (x + (i - 3.5) * 6.7, 270.4, 240), None, 0) for x in XG for i in range(8)]
    carve(ob, rows, m["dull"])
    ob.data.validate()


# --- frame and tube --------------------------------------------------------------

TUBE = (-81.5, 105.3)  # middle of the glass on the face: x, height
GLASS = (2.0, 500.0)  # how deep its middle lies behind the face, and its radius: a 12 inch tube
RASTER = (202.0, 156.0)


def frame(m):
    """Black tapered frame between the opening and the glass, and the shell of the tube behind it."""
    x, z = TUBE
    a, b, c, d = SCREEN
    cx, cz, w, h = (a + b) / 2, (c + d) / 2, b - a, d - c

    def lp(g, y, r):
        return geo.xz(geo.rrect_n(w - 2 * g, h - 2 * g, r, 4, 8, cx, cz), y)

    def lip(w_, h_, r, e):
        return [
            geo.Vector((px, geo.tube_y(px - x, pz, z, *GLASS) + e, pz))
            for px, pz in kaypro_case.barrel(w_, h_, r, 8.0, x, z)
        ]

    loops = [
        lp(-2.6, 5.4, 8),
        lp(-2.6, 3.7, 8),
        lp(0.4, 3.6, 6),
        lp(1.6, 3.2, 5),
        lp(3.4, 3.8, 5),
        lip(257, 204.6, 19, -3.0),
        lip(253, 200.6, 17.5, -1.6),
        lip(252, 199.6, 17, 1.4),
    ]
    return [onface(geo.loft("bezel", loops, m["bezel"], False, False))]


def tubeback(m):
    x, z = TUBE

    def lip(w_, h_, r, e):
        return [
            geo.Vector((px, geo.tube_y(px - x, pz, z, *GLASS) + e, pz))
            for px, pz in kaypro_case.barrel(w_, h_, r, 8.0, x, z)
        ]

    def flat(w_, h_, y, r=30.0):
        return geo.xz(kaypro_case.barrel(w_, h_, r, 8.0, x, z), y)

    return onface(
        geo.loft(
            "fill_tube",
            [lip(266, 213, 18, 1.0), flat(270, 217, 34, 24), flat(262, 210, 44), flat(150, 120, 120)],
            m["void"],
            True,
        )
    )


def glass(m):
    """(picture, unlit border), one curved face, leaning with the front."""
    a, b = geo.crt_face(264, 211, GLASS[1], GLASS[0], TUBE[1], RASTER, m["screen"], m["tube"], 10)
    for ob in (a, b):
        onface(geo.move(ob, (TUBE[0], 0, 0)))
    return a, b


def badge(m, arts):
    u, x = 108.7, 144.8
    plate = geo.box("badge", (144.3, 1.5, 15.3), (x, -0.45, u - 7.65), m["black"], 0.4, 1)
    art = geo.decal("badgeart", 143.5, 14.5, (x, -1.22, u), (1, 0, 0), (0, 0, 1), m["plate"], arts["badge"][0])
    return [onface(plate), onface(art)]
