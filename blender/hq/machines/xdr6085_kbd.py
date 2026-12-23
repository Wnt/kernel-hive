"""Keyboard, mouse and mouse pad of the Xerox 6085 / 1186. Sources: xdr6085.sources.md.

Keyboard frame: x 0 in the middle, y 0 at the front edge, z 0 the desk; modelled lying flat, then tipped up by
its two screw feet. Mouse frame: middle of the mouse at 0, 0, its cord leaving towards +y.
"""

import math

import geo
import keyboard as kb
from commodore import plate

from machines import xdr6085_art as print_art

U = kb.U
CW, CD, NOSE, BACK = 483.0, 187.0, 15.6, 32.0  # case: width, depth, height at the front and at the rear
SLOPE = math.degrees(math.atan((BACK - NOSE) / CD))  # 5 degrees with the feet in
RISE = 6.0  # and 11 with the feet out
TOP = (6.0, 4.6)
KY = 116.4  # rear edge of the key field
MAIN, LEFT, NUM = -154.0, -216.0, 142.2  # left edges of the three key blocks
FIELD = 14.75 * U
# function strip: pitch of its keys, width of the gaps between the groups 4 / 4 / 2
FP, GAP = 25.5, 13.5
FXS = [i * FP + (i >= 4) * GAP + (i >= 8) * GAP for i in range(10)]
STRIP_W = 10 * FP + 2 * GAP
SINK = 5.2
PAD = (216.0, 279.0)


def ztop(y):
    return NOSE + y * (BACK - NOSE) / CD


def keys():
    """(caps with legends, low slabs of the stepped keys)."""
    caps, slabs = [], []

    def add(x, r, s, w=1.0, tone="light", h=1, step=None):
        """`step` = (offset, width) of the raised part of a stepped key, in units."""
        px, pw = x, w * U
        if step:
            slabs.append(kb.Key(x, r * U, w * U, h * U, (), tone, 2, 0))
            px, pw = x + step[0] * U, step[1] * U
        caps.append(kb.Key(px, r * U, pw, h * U, print_art.legend(s) if s else (), tone, r, 0.6 if s and pw < 1.3 * U else 0.0))
        return x + w * U

    for r, (a, b) in enumerate((("STOP", "DEL"), ("UNDO", "AGAIN"), ("FIND", "COPY"), ("SAME", "MOVE"), ("HELP", "EDIT"))):
        x = add(LEFT, r, a, 1, "dark")
        add(x, r, b, 1.5, "dark", step=(0.2, 1.0) if r == 0 else None)
    x = MAIN
    for s in ("ESC", "!\n1", "@\n2", "#\n3", "$\n4", "%\n5", "^\n6", "&\n7", "*\n8", "(\n9", ")\n0", "—\n-", "+\n="):
        x = add(x, 0, s)
    add(x, 0, "BKSP", 1.75, "dark")
    x = add(MAIN, 1, "TAB", 1.5, "dark")
    for s in (*"QWERTYUIOP", "{\n[", "}\n]"):
        x = add(x, 1, s)
    # Return: a two-row key with a shoulder to the left in its upper row
    caps.append(kb.Key(x + 0.25 * U, U, U, 2 * U, print_art.legend("RETURN"), "dark", 1, 0.0))
    caps.append(kb.Key(x, U, 0.62 * U, U, (), "dark", 5, 0.0))
    x = add(MAIN, 2, "LOCK", 1.75, "dark", step=(0, 1.2))
    for s in (*"ASDFGHJKL", ":\n;", "\"\n'", "~\n`"):
        x = add(x, 2, s)
    x = add(MAIN, 3, "SHIFT", 2.25, "dark", step=(0.5, 1.2))
    for s in (*"ZXCVBNM", "<\n,", ">\n.", "?\n/"):
        x = add(x, 3, s)
    add(x, 3, "SHIFT", 2.5, "dark", step=(0.5, 1.45))
    add(MAIN, 4, "META\n(ALT)", 1.5, "dark")
    caps.append(kb.Key(MAIN + 2.8 * U, 4 * U, 9.0 * U, U, (), "bar", 4, 0))
    add(MAIN + 13 * U, 4, "EXPAND", 1.75, "dark")
    for r, row in enumerate((("+~", "-~Num\nLock", "x~Scroll\nLock", "/~Break"), ("PrtSc", "7~Home", "8~u", "9~PgUp"), ("NEXT", "4~l", "5~", "6~r"),
                             ("", "1~End", "2~d", "3~PgDn"))):  # fmt: skip
        for i, s in enumerate(row):
            if s:
                dark = r == 0 or i == 0
                add(NUM + i * U, r, s if s in ("PrtSc", "NEXT") else "num:" + s, 1, "dark" if dark else "light", 2 if s == "NEXT" else 1)
    x = add(NUM, 4, "num:0~Ins", 2, step=(0.5, 1.5))
    x = add(x, 4, "num:.~|")
    add(x, 4, "num:,~\\")
    return caps, slabs


def layout():
    return keys()[0]


def stem(k):
    """Middle of a key in the flat keyboard frame."""
    return k.x + k.w / 2, KY - k.y - k.h / 2


def seat(ob):
    return kb.tilt_onto(ob, SLOPE, KY, ztop(KY) - SINK)


def rise(ob):
    return geo.move(ob, (0, 0, 0), (RISE, 0, 0), (0, 6, 0))


def flat(name, w, d, x, y, z0, z1, mat, r=0.4, seg=1):
    """Slab lying on the case top: x, y its middle, z0 and z1 above the top."""
    ob = geo.box(name, (w, d, z1 - z0), (0, 0, z0), mat, r, seg)
    return geo.move(ob, (x, y, ztop(y)), (SLOPE, 0, 0))


def solid(m):
    """Outside of the case without its key wells."""
    case = geo.prism("kcase", [(0.6, 4.4), (0, 6.0), (0, ztop(0)), (CD, BACK), (CD, 8), (CD - 3, 4.4)], "x", -CW / 2, CW / 2, m["ivory"])
    # round the four upright corners, then every edge
    case = round_plan(case, 6.0)
    geo.bevel(case, 1.3, 2, 40)
    return case


def wells(z0):
    """Cutters of the three key fields, down to z0 under the key plane."""
    return [seat(geo.prism("well", geo.rrect(b + 2.6, 5 * U + 2.6, 1.2, 2, a + b / 2, -2.5 * U), "z", z0, 40, None)) for a, b in ((LEFT, 2.5 * U), (MAIN, FIELD), (NUM, 4 * U))]


def key_caps(m, arts):
    caps, slabs = keys()
    kb.assign(caps, arts["keys"])
    white = arts["keys"]["white"]
    for k in slabs:
        k.rect = white
    mats = {"light": m["key"], "dark": m["keydark"], "bar": m["ivory"]}
    sculpt = {0: (1.0, 5), 1: (0.4, 2.5), 2: (0, 0), 3: (0, -2), 4: (0.3, -4), 5: (0.25, 2.5)}
    low = kb.caps("caps_low", slabs, mats, white, (2.6, 2.4), 7.0, 0.3, {2: (0, 0)}, 1.4, False, 1, False)
    top = kb.caps("caps", caps, mats, white, TOP, 13.2, 0.7, sculpt, 1.8, True, 2, False)

    # lamp window in the Lock cap
    lamp = geo.box("lamp", (4.6, 1.5, 0.3), (MAIN + 10.0, -2 * U - 6.4, 13.05), m["hood"], 0)
    return [seat(low), seat(top), seat(lamp)]


def cover_parts(m, arts):
    """What is fixed to the top of the case: fillers, function strip, logo."""
    out = []
    for a, b in ((1.5, 2.8), (11.8, 13.0)):  # the two blank fillers beside the space bar
        f = geo.box("filler", ((b - a) * U - 0.6, U + 1.4, 9), (MAIN + (a + b) / 2 * U, -4.55 * U, -3.6), m["ivory"], 0.6, 2)
        out.append(seat(f))
    out += strip(m, arts)
    n = geo.Vector((0, -math.sin(math.radians(SLOPE)), math.cos(math.radians(SLOPE))))
    up = geo.Vector((0, n.z, -n.y))
    y = 141.0
    rect, asp = arts["logo_g"]
    out.append(geo.decal("d_klogo", 8.7 * asp, 8.7, geo.Vector((155.0, y, ztop(y))) + n * 0.08, (1, 0, 0), up, m["decal"], rect))
    return out


def feet(m, xs=(-205, 205), y=168):
    """Screw feet, turned out."""
    out = []
    for x in xs:
        n_ = 36
        ring = lambda r, z, rib=0.0, x=x: [geo.Vector((x + (r - rib * (i % 2)) * math.cos(2 * math.pi * i / n_), y + (r - rib * (i % 2)) * math.sin(2 * math.pi * i / n_), z)) for i in range(n_)]  # noqa: E731
        foot = geo.loft("kfoot", [ring(11, -11.5), ring(12, -10.5, 0.7), ring(12, 2, 0.7), ring(9, 2.2), ring(9, 8)], m["ivory"])
        geo.shade(foot, math.radians(25))
        out.append(foot)
    return out


def pads(m, top=5.5):
    return [geo.cylinder("kpad", 7, 0.8, top, "z", m["black"], (x, 14), 16) for x in (-200, 0, 200)]


def keyboard(m, arts):
    case = solid(m)
    for well in wells(-3.4):
        geo.cut(case, [well], m["pit"])
    return [rise(ob) for ob in (case, *key_caps(m, arts), *cover_parts(m, arts), *feet(m), *pads(m))]


def round_plan(ob, r):
    """Bevel only the upright edges at the four corners of the case."""
    import bmesh  # not there in the art stage

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    es = [e for e in bm.edges if abs(e.verts[0].co.x - e.verts[1].co.x) < 0.01 and abs(e.verts[0].co.z - e.verts[1].co.z) > 7]
    bmesh.ops.bevel(bm, geom=es, offset=r, segments=5, profile=0.5, affect="EDGES")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def strip(m, arts):
    """Function keys: grooved cover plates behind, ribbed black keys, the paper strip in front."""
    x0 = -STRIP_W / 2 - 12.4
    mid, out = x0 + STRIP_W / 2, []
    ya, yb = 147.0, CD + 2.4
    top = flat("fplate", STRIP_W, yb - ya, mid, (ya + yb) / 2, -9, 0.7, m["ivory"], 0.5, 1)
    out.append(top)
    out.append(flat("fwell", STRIP_W + 0.6, 12.8, mid, 140.7, -1, 0.16, m["void"], 0))
    for gx in (FXS[4] - GAP, FXS[8] - GAP):
        out.append(flat("fbridge", GAP + 0.1, 13.4, x0 + gx + GAP / 2 - 0.25, 140.6, -1, 0.7, m["ivory"], 0.3))
    edges = sorted({*FXS, *(x + FP for x in FXS)})[1:-1]
    for e in edges:
        out.append(flat("fgroove", 0.7, yb - ya - 1.6, x0 + e - 0.2, (ya + yb) / 2 + 0.6, 0.4, 0.78, m["void"], 0))
    for x in FXS:
        out.append(flat("fkey", FP - 1.4, 11.2, x0 + x + FP / 2 - 0.4, 140.8, -1, 3.0, m["fkey"], 0.7, 2))
        ribs = []
        for i in range(10):  # diagonal ribs, cut off by the edges of the key
            c = -11.2 + 2.49 * i
            a, b = max(c - 2.2, -11.2), min(c + 2.2, 11.2)
            if b - a < 1.2:
                continue
            ya_, yb_ = (a - c) / 2.2 * 4.6, (b - c) / 2.2 * 4.6
            q = [(a - 0.4, ya_), (a + 0.4, ya_), (b + 0.4, yb_), (b - 0.4, yb_)]
            ribs.append(geo.loft("frib", [geo.xy(q, 2.95), geo.xy(q, 3.45)], m["fkey"], False, True))
        ob = geo.join(ribs, "fribs")
        out.append(geo.move(ob, (x0 + x + FP / 2 - 0.4, 140.8, ztop(140.8)), (SLOPE, 0, 0)))
    out.append(flat("fpaperbed", STRIP_W, 7.8, mid, 130.2, -1, 0.2, m["void"], 0))
    n = geo.Vector((0, -math.sin(math.radians(SLOPE)), math.cos(math.radians(SLOPE))))
    out.append(plate(m, arts, "strip", STRIP_W - 0.4, 7.4, geo.Vector((mid, 130.2, ztop(130.2))) + n * 0.3, (1, 0, 0), (0, n.z, -n.y)))
    return out


def lifted(x, y, z):
    """A point of the flat keyboard frame after it is tipped up."""
    a = math.radians(RISE)
    return (x, 6 + (y - 6) * math.cos(a) - z * math.sin(a), (y - 6) * math.sin(a) + z * math.cos(a))


def mouse(m, arts):
    """Hawley-style wedge on a thin base strip: flanks and palm end slope from near the desk up to a level top."""
    w, ln, h = 57.0, 95.0, 31.8

    def lp(i, z, ya, yb, r):
        """Rounded rectangle from ya to yb, inset i at the sides."""
        return geo.xy(geo.rrect(w - 2 * i, yb - ya, r, 4, 0, (ya + yb) / 2), z)

    a, b = -ln / 2, ln / 2
    base = geo.loft("mbase", [lp(1.6, 0.8, a + 1.6, b - 1.6, 8), lp(0.8, 1.6, a + 0.8, b - 0.8, 9), lp(0.8, 5.0, a + 0.8, b - 0.8, 9)], m["ivory"])
    loops = [lp(0.6, 5.2, a + 0.6, b - 0.6, 7), lp(0, 5.9, a, b, 7), lp(0.2, 7.4, a + 0.3, b - 0.3, 7)]
    loops += [lp(5.7, h - 1.7, a + 11.6, b - 6.4, 5), lp(6.6, h - 0.5, a + 13.4, b - 7.4, 4.6), lp(8.2, h, a + 16.0, b - 9.0, 4)]
    body = geo.loft("mbody", loops, m["ivory"])
    geo.shade(body, math.radians(33))
    joint = geo.loft("mjoint", [lp(1.4, 4.8, a + 1.4, b - 1.4, 8.6), lp(1.4, 5.7, a + 1.4, b - 1.4, 8.6)], m["void"], False, False)
    out = [base, joint, body]
    for s in (-1, 1):
        x, y = s * 9.6, b - 23.5
        out.append(geo.prism("mgap", geo.rrect(11.0, 25.0, 3.4, 4, x, y), "z", h - 2, h + 0.05, m["void"]))
        out.append(geo.prism("mbutton", geo.rrect(10.0, 24.0, 3.0, 3, x, y), "z", h - 2, h + 2.2, m["button"], 0.9, 1))
    out.append(geo.cylinder("mboot", 3.0, b - 3, b + 8, "y", m["hood"], (0, 9), 12, 0.8))
    return out


# --- the cord to the display's pedestal ----------------------------------------------------------

HOOD_X, HOOD_Z = -139.0, 17.0  # middle of the plug at the rear of the case


def cord_plug(m):
    """Grey hood of the keyboard cord with a ribbed latch at each side; keyboard frame, before it is tipped up."""
    y, z, x = CD + 1.6, HOOD_Z, HOOD_X
    body = [(-8.2, 0), (-8.2, 6), (-6.0, 17.5), (6.0, 17.5), (8.2, 6), (8.2, 0)]
    out = [geo.prism("khood", [(x + a, y + b) for a, b in body], "z", z - 5.5, z + 5.5, m["coil"], 0.9, 2)]
    for s in (-1, 1):
        lever = [(8.9, 2.0), (10.4, 2.0)]
        for i in range(10):  # saw teeth along the outer edge
            lever += [(12.0, 4.0 + 1.3 * i), (11.3, 5.2 + 1.3 * i)]
        lever += [(12.0, 17.2), (10.6, 16.6), (10.6, 9.0), (8.9, 7.6)]
        q = [(x + s * a, y + b) for a, b in lever]
        out.append(geo.prism("klatch", q if s > 0 else q[::-1], "z", z - 4.6, z + 4.6, m["coil"]))
        out.append(geo.box("kbridge", (3.4, 2.0, 5.0), (x + s * 8.6, y + 7.6, z - 2.5), m["coil"], 0))
    return [rise(ob) for ob in out]


def coil(name, pts, r, wire, mat, dark, per=14):
    """Cord wound tight, each turn against the next, round a smooth path. Only the outer half of the wire is made,
    since the turns close the inside. Returns the parts and the wire's two ends."""
    import bmesh

    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for i in range(1, len(p) - 2):
        a, b, c, d = p[i - 1 : i + 3]
        for s in range(40):
            t = s / 40
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    path.append(p[-2])
    run = [0.0]
    for a, b in zip(path, path[1:], strict=False):
        run.append(run[-1] + (b - a).length)
    turns = round(run[-1] / (2 * wire * 1.01))
    loops, j, side, ends, plugs = [], 0, None, [], []
    steps = turns * per
    for i in range(steps + 1):
        at = run[-1] * i / steps
        while j < len(path) - 2 and run[j + 1] < at:
            j += 1
        ax = (path[j + 1] - path[j]).normalized()
        mid = path[j] + ax * (at - run[j])
        side = ax.cross(geo.Vector((0, 0, 1))) if side is None else side
        side = (side - ax * side.dot(ax)).normalized()
        t = 2 * math.pi * i / per
        out = side * math.cos(t) + ax.cross(side) * math.sin(t)
        loops.append([mid + out * (r + wire * math.cos(q)) + ax * wire * math.sin(q) for q in (math.pi / 2, math.pi / 6, -math.pi / 6, -math.pi / 2)])
        if i in (0, steps):  # the hollow in the middle is dark, a little way in
            ends.append(mid + out * r)
            c, u, v = mid + ax * (4 if i == 0 else -4), side * (r + 0.4), ax.cross(side) * (r + 0.4)
            hole = [c + u * math.cos(math.pi * q / 5) + v * math.sin(math.pi * q / 5) for q in range(10)]
            plugs.append(geo.loft("coilend", [hole, [q + ax * 0.2 for q in hole]], dark))
    ob = geo.loft(name, loops, mat, False, False)
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=list(bm.faces)[3::4], context="FACES")  # the side towards the axis
    bm.to_mesh(ob.data)
    bm.free()
    geo.shade(ob, math.radians(75))
    return [ob, *plugs], ends


def pad(m, arts):
    """The dotted sheet; its far corner lifts a little, as paper does."""
    w, h = PAD
    ob = plate(m, arts, "pad", w, h, (0, 0, 0.7), (1, 0, 0), (0, 1, 0))
    under = geo.box("padedge", (w - 0.2, h - 0.2, 0.4), (0, 0, 0.2), m["white"], 0)
    return [ob, under]


def far(mat):
    """Silhouette solids for the far version."""
    z = [ztop(y) - 0.3 for y in (0, CD)]  # under the real top, which must stay the ground of the prints
    out = [geo.prism("f", [(0, 5), (0, z[0]), (CD, z[1]), (CD, 6)], "x", -CW / 2, CW / 2, mat)]
    for a, b in ((LEFT, 2.5 * U), (MAIN, FIELD), (NUM, 4 * U)):
        y0, y1 = KY - 5 * U, KY
        out.append(geo.prism("f", [(y0, ztop(y0) - 1), (y0 + 2, ztop(y0) + 7.6), (y1 - 2, ztop(y1) + 8.6), (y1, ztop(y1) - 1)], "x", a, a + b, mat))
    out.append(geo.prism("f", [(134.5, ztop(134.5) - 1), (134.5, ztop(134) + 3), (146, ztop(146) + 3), (146, ztop(146) - 1)], "x", -STRIP_W / 2 - 12.4, STRIP_W / 2 - 12.4, mat))
    return [rise(o) for o in out]


def far_mouse(mat):
    a, b = -47.5, 47.5
    low = [(-30.5, a - 2, 0.8), (30.5, a - 2, 0.8), (30.5, b + 2, 0.8), (-30.5, b + 2, 0.8)]  # hides the blur of the map round its foot
    mid = [(-28.3, a, 7), (28.3, a, 7), (28.3, b, 7), (-28.3, b, 7)]
    top = [(-22, a + 13, 31.8), (22, a + 13, 31.8), (22, b - 7.5, 31.8), (-22, b - 7.5, 31.8)]
    return [geo.loft("f", [[geo.Vector(p) for p in q] for q in (low, mid, top)], mat)]


def far_lines(mat):
    """Far bake only: joints of the function strip, wide enough for the coarse far map."""
    x0, y0, y1 = -STRIP_W / 2 - 12.4, 148.0, CD + 1.6
    edges = sorted({*FXS, *(x + FP for x in FXS)})[1:-1]
    return [rise(flat("l", 2.0, y1 - y0, x0 + e - 0.2, (y0 + y1) / 2, 0.5, 0.95, mat, 0)) for e in edges]


def far_pad(mat):
    return [geo.box("f", (*PAD, 0.5), (0, 0, 0), mat, 0)]
