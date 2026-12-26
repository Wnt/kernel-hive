"""Star keyboard, two-button mouse and the cables.

Keyboard frame: x from the middle, y from the front edge (0) to the rear, z from the desk. The upper cover and the keys are
laid out flat (x, distance up the slope, height over the cover) and set on the slope by `lay`.
"""

import math

import geo
import keyboard as kb
from machines import star8010_art as sa
from parts import mark

W, D, FRONT, SLOPE = 488.0, 208.0, 31.0, 9.0  # width, length up the slope, height of the front edge, degrees
BAND = 13.0  # height of the upper cover's edge
X0, ROW0 = -147.0, 128.0  # left end and rear edge of the black block in the flat frame
WALL = 2.5
TAN = math.tan(math.radians(SLOPE))
U = kb.U


def lay(ob):
    return geo.move(ob, (0, 0, FRONT), (SLOPE, 0, 0))


def plan(inset, r, y0=0.0, y1=D):
    return geo.rrect(W - 2 * inset, y1 - y0 - 2 * inset, max(r - inset, 1), 6, 0, (y0 + y1) / 2)


def raised(s):
    """Height of the raised field over the rim: it dies away toward the rear."""
    return 0.35 + 1.75 * max(0.0, min(1.0, (175 - s) / 160))


def cutter(x0, x1, y0, y1, r=1.0):
    """Key opening from the block's own millimetres, y down."""
    g = 0.9
    pts = geo.rrect(x1 - x0 + 2 * g, y1 - y0 + 2 * g, r, 2, X0 + (x0 + x1) / 2, ROW0 - (y0 + y1) / 2)
    return geo.prism("s", pts, "z", -30, 30, None)


def openings():
    """Five openings; the black block and the space bar share one."""
    a, b = 2.68 * U, 11.68 * U
    g = 0.9
    main = [(0, 0), (14.5 * U, 0), (14.5 * U, 4 * U), (b, 4 * U), (b, 5 * U), (a, 5 * U), (a, 4 * U), (0, 4 * U)]
    grow = [(-g, -g), (g, -g), (g, g), (g, g), (g, g), (-g, g), (-g, g), (-g, g)]
    pts = [(X0 + x + p, ROW0 - (y + q)) for (x, y), (p, q) in zip(main, grow, strict=True)]
    return [geo.prism("s", pts, "z", -30, 30, None), cutter(1.38 * U, 13.38 * U, -2 * U, -U), cutter(-57, -57 + 2.5 * U, 0, 4 * U),
            cutter(287.6, 287.6 + 3.5 * U, 0, 4 * U)]  # fmt: skip


def cover(m, arts):
    """Upper cover: shell with the raised field and the key openings, all in the flat frame."""
    c = m["case"]
    rings = [(0.3, -BAND), (0, -BAND + 0.6), (0, -3.2), (0.45, -1.5), (1.5, -0.4), (3.2, 0)]
    ob = geo.loft("kcover", [geo.xy(plan(i, 9), z) for i, z in rings], c)
    inner = [geo.xy(plan(WALL, 9), -60), geo.xy(plan(WALL, 9), -4.5), geo.xy(plan(WALL + 1.6, 9), -WALL)]
    geo.cut(ob, [geo.loft("s", inner, None)], c)

    def field(i, f, z=0.0):
        pts = geo.rrect(W - 26 - 2 * i, D - 33 - 2 * i, 9 - i, 6, 0, 12 + (D - 33) / 2)
        return geo.xy(pts, lambda x, y: z + f * raised(y))

    pad = geo.loft("kfield", [field(-4.2, 0, -0.6), field(-4.2, 0, 0.0), field(-3.9, 0.13), field(-0.4, 0.15), field(0.4, 0.3),
                              field(1.1, 0.75), field(2.4, 1.0)], c)  # fmt: skip
    for ob_, inner_ in ((ob, c), (pad, c)):
        for tool in openings():
            geo.cut(ob_, [tool], inner_)
    s = ROW0 + 32
    strip = mark(m, arts, "kplate", 10, (X0 - 26.5, s, raised(s) + 0.12), (1, 0, 0), (0, 0.99994, -0.0109))
    return [lay(o) for o in (ob, pad, strip)]


def lower(m):
    """Lower cover, a wedge-shaped tray drawn in toward the desk; slot in the rear for the two cables."""
    c = m["case"]
    cos, sin = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    y0, y1 = BAND * sin, D * cos + BAND * sin

    def seam(y):
        return FRONT + (y - y0) * TAN - BAND * cos - 0.6

    def pts(i):
        return geo.rrect(W - 2 * i, y1 - y0 - 2 * i, max(9 - i, 1.5), 6, 0, (y0 + y1) / 2)

    def at(i, f, floor=5.0):
        return geo.xy(pts(i), lambda x, y: floor + (seam(y) - floor) * f)

    ob = geo.loft("ktray", [at(16, 0), at(13.6, 0.03), at(1.6, 0.6), at(0.5, 0.75), at(0.4, 1)], c)
    geo.cut(ob, [geo.loft("s", [at(17, 0, 7.5), at(3.2, 0.62, 7.5), at(3.0, 1.5, 7.5)], None)], c)
    slot = geo.prism("s", geo.rrect(290, 11, 5, 4, 0, 40), "y", y1 - 18, y1 + 9, None)  # drawn in figure 4-3
    geo.cut(ob, [slot], c)
    parts = [ob, geo.box("fill_slot", (300, 2, 16), (0, y1 - 12, 32), m["void"], 0)]
    for x in (-205, 205):
        for y in (24, y1 - 24):
            parts.append(geo.box("kfoot", (18, 13, 6), (x, y, 0), m["rubber"], 1.5, 2))
    parts.append(lay(geo.box("switchplate", (W - 24, D - 22, 1.2), (0, D / 2, -8.5), m["dark"], 0)))
    return parts


def return_key(m, rect):
    """L-shaped return key: its outline drawn in through the same steps as the square caps."""
    (x0, x1, x2), (y0, y1, y2) = sa.RET
    out = [(x0, -y0), (x0, -y1), (x1, -y1), (x1, -y2), (x2, -y2), (x2, -y0)]
    out = [(a * U, b * U) for a, b in out]
    n = len(out)
    cy = -(y0 + y2) / 2 * U
    tilt = math.tan(math.radians(-5))
    loops = []
    for dx, dn, up, z in ((0.45, 0.45, 0.45, 0), (1.9, 5.2, 1.4, 11.7), (2.3, 5.6, 1.8, 12.4), (2.9, 6.2, 2.4, 12.6)):
        lp = []
        for i, (a, b) in enumerate(out):
            # side faces draw in by dx, front faces by dn, rear faces by up
            pa, nx = out[i - 1], out[(i + 1) % n]
            vert = pa if abs(pa[0] - a) < 1e-6 else nx
            hor = nx if vert is pa else pa
            sx = 1 if a < (x0 + x2) / 2 * U or a == x1 * U else -1
            front = b == out[3][1] or b == out[1][1]
            lp.append((a + sx * dx, b + (dn if front else -up)))
            del hor
        # round every corner a little
        rounded = []
        for i, p in enumerate(lp):
            p, q, s = geo.Vector(p), geo.Vector(lp[i - 1]), geo.Vector(lp[(i + 1) % n])
            r = min(1.6 if z > 5 else 0.7, (p - q).length * 0.45, (p - s).length * 0.45)
            a, b = p + (q - p).normalized() * r, p + (s - p).normalized() * r
            rounded += [a, (a + b) / 4 + p / 2, b]
        loops.append([geo.Vector((v.x, v.y, z + ((v.y - cy) * tilt if z > 5 else 0))) for v in rounded])
    ob = geo.loft("caps_ret", loops, m["key"])
    uv = ob.data.uv_layers.new(name="art").data
    w, h = (x2 - x0) * U, (y2 - y0) * U
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        uv[lp.index].uv = (rect[0] + (rect[2] - rect[0]) * (c.x - x0 * U) / w, rect[1] + (rect[3] - rect[1]) * (c.y + y2 * U) / h)
    return ob


def caps(m, arts):
    ks, low = sa.keys()
    kb.assign(ks, arts["keys"])
    blank = arts["keys"]["white"]
    shape = {0: (0.5, 2), 1: (1.6, 1), 2: (0.4, -3), 3: (0.0, -6), 4: (0.4, -9), 5: (-1.2, -7)}
    out = []
    for tone in "abc":
        mine = [k for k in ks if k.tone == tone and k.h < 1.5 * U and k.w != 1.15 * U]
        tall = [k for k in ks if k.tone == tone and k.h > 1.5 * U]
        for n, some in enumerate((mine, tall)):
            if some:
                sculpt = shape if n == 0 else {2: (0.9, -3), 4: (0.3, -5)}
                out.append(kb.caps("caps", some, {tone: m["key"]}, blank[tone], sa.CUT, 12.2, 1.9, sculpt, 1.9, True, 2, False))
    steps = []
    for a, b, r in low:  # one moulding under each of LOCK and SHIFT: its shoulders show beside the raised legend pad
        k = kb.Key(a * U, r * U, (b - a) * U, U, [], "a", r + 1, 0)
        k.rect = blank["a"]
        steps.append(k)
    out.append(kb.caps("caps_low", steps, {"a": m["key"]}, blank["a"], (4.6, 5.0), 8.2, 1.25, {3: (0.0, -6), 4: (0.2, -9)}, 1.4, False, 2, False))
    pads, lift = [], 6.8  # the raised pads with the words, standing on those mouldings
    for q in ks:
        if q.w == 1.15 * U:
            k = kb.Key(q.x + 1.9, q.y + 1.0, q.w - 3.8, U - 4.0, q.items, "a", q.row, q.dish)
            k.rect = q.rect
            pads.append(k)
    top = (sa.CUT[0] - 3.8, sa.CUT[1] - 4.0)
    ob = kb.caps("caps_pad", pads, {"a": m["key"]}, blank["a"], top, 12.2 - lift, 0.9, {3: (0.0, -6), 4: (0.4, -9)}, 1.9, True, 2, False)
    out.append(geo.move(ob, (0, 0, lift)))
    out.append(return_key(m, arts["keys"]["ret"]))
    return [lay(geo.move(o, (X0, ROW0, -4.5))) for o in out]


def keyboard(m, arts):
    return [*lower(m), *caps(m, arts)], cover(m, arts)


# --- mouse: own frame, the cable end is +y ------------------------------------------------

MW, ML, MH = 57.0, 84.0, 36.0


def mouse(m):
    c = m["case"]
    foot = [(-MW / 2, -ML / 2), (MW / 2, -ML / 2), (MW / 2 - 4, ML / 2), (-MW / 2 + 4, ML / 2)]
    top = [(-21, -29), (21, -29), (19.6, 35.5), (-19.6, 35.5)]

    def outline(t, r, inset=0.0):
        """Foot (t 0) to top (t 1), corners rounded by r, drawn in by inset."""
        pts = [geo.Vector((a + (c_ - a) * t, b + (d - b) * t)) for (a, b), (c_, d) in zip(foot, top, strict=True)]
        pts = [p - geo.Vector((math.copysign(inset, p.x), math.copysign(inset, p.y))) for p in pts]
        out = []
        for n, p in enumerate(pts):
            a, b = p + (pts[n - 1] - p).normalized() * r, p + (pts[(n + 1) % 4] - p).normalized() * r
            out += [a * (1 - q) ** 2 + p * 2 * q * (1 - q) + b * q * q for q in (0, 0.2, 0.4, 0.6, 0.8, 1)]
        return out

    def tip(y):
        return MH - 1.5 + 0.045 * (y + 24)

    loops = [geo.xy(outline(0, 14), 5), geo.xy(outline(0.9, 12), lambda x, y: 5 + 0.9 * (tip(y) - 5))]
    for inset, down in ((0.3, 1.5), (1.1, 0.5), (2.4, 0.0)):
        loops.append(geo.xy(outline(1, 11, inset), lambda x, y, down=down: tip(y) - down))
    body = geo.loft("mouse", loops, c)
    parts = [body]
    plate = [(v.x * 1.02, v.y * 1.02) for v in outline(0, 14)]
    parts.append(geo.prism("mouseplate", plate, "z", 1, 5.6, m["rubber"], 0.6, 1))
    for x in (-10.9, 10.9):
        ob = geo.loft("button", [geo.xy(geo.rrect(w, h, r, 4, x, 17), lambda px, py, z=z: tip(py) + z)
                                 for w, h, r, z in ((12.4, 26, 4, -1.5), (12.4, 26, 4, 1.4), (11.6, 25.2, 3.7, 2.2), (9.6, 23.2, 3, 2.6))], m["grey"])  # fmt: skip
        parts.append(ob)
    return parts


# --- cables ---------------------------------------------------------------------------------


def hood(m, tail, x, y, z):
    """Small strain relief where a cable enters a hood that faces +y."""
    return geo.cylinder("relief", tail, y, y + 9, "y", m["rubber"], (x, z), 12)


def wire(name, pts, r, mat, n=8, per=6):
    ob = geo.tube(name, pts, r, mat, n, per)
    geo.shade(ob, math.radians(75))
    return ob


def wall_plug(m, x, y, z):
    """Three-pin American mains plug lying on the floor, its blades to +x."""
    k = m["rubber"]
    parts = [geo.box("mainsplug", (30, 26, 24), (x, y, z), k, 5, 2)]
    for dy in (-6.35, 6.35):
        parts.append(geo.box("blade", (17, 1.5, 6.4), (x + 22, y + dy, z + 11.5), m["steel"], 0))
    parts.append(geo.cylinder("earth", 2.4, x + 13, x + 33, "x", m["steel"], (y, z + 5), 10))
    return parts
