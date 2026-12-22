"""Commodore 64, the 1982 PAL "breadbin", for the stations c64 (GEOS) and c64basic.
Desk set: computer, 1702 monitor and 1541 drive (both in commodore.py), cables.

SECONDARY  outer size 404 x 216 x 75 mm (c64-wiki; rigpix.com says 402 x 205 x 74, which
           fits the case without the port shrouds at the rear).
SCALED     from the 19.05 mm key pitch in Commons "Tastiera Commodore 64.JPG": key rows,
           wells, panel line, ribs, badge places. Rear openings from "Boden C64.jpg" and
           "Commodore-64-Computer-BR.jpg", right side from "Commodor 64-IMG 6981.jpg",
           key shape and legends from "Commodore-64-Computer-FL/FR.jpg".
ESTIMATED  slope of the key panel, side draft, all depths of relief, cable runs.
"""

import math

import c64_art as print_art
import commodore as cbm
import geo
import pipeline as pl

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

U = 19.05
W, FRONT, REAR, PART = 404.0, -103.0, 103.0, 28.0
SLOPE, REARSLOPE = 8.6, 3.0
WALL = 2.5  # ESTIMATED, in line with the edges seen in "C64 open.jpg"
GAP, CORNER = 0.3, 4.5  # half the parting line, vertical corner radius
BREAK = 62.0  # where the key slope meets the flatter ribbed strip
TOP_ROW = 31.5  # y of the upper edge of the number row
TS, TR = math.tan(math.radians(SLOPE)), math.tan(math.radians(REARSLOPE))


def ztop(y):
    z = 50.77 + (min(y, BREAK) + 86.0) * TS
    return z + max(0, y - BREAK) * TR


# --- keys -------------------------------------------------------------------

XA, XB = -187.6, -191.6  # left edge of rows 1-2 and of rows 3-4
SHORT = {"!1": "BLK", '"2': "WHT", "#3": "RED", "$4": "CYN", "%5": "PUR", "&6": "GRN", "'7": "BLU", "(8": "YEL",
         ")9": "RVS\nON", "0": "RVS\nOFF"}  # fmt: skip


def key_list():
    """Each key: x (left, case frame), row, width in units, top and front legend, colour."""
    out = []

    def row(x, r, ents):
        for w, top, front in ents:
            out.append({"x": x, "row": r, "w": w * U, "top": top, "front": front, "bg": print_art.CAP})
            x += w * U

    one = [(1, "larr", None)]
    for k, name in SHORT.items():
        one.append((1, "\n".join(k), name))
    one += [(1, c, c) for c in "+-£"] + [(1, "CLR\nHOME", None), (1, "INST\nDEL", None)]
    row(XA, 0, one)
    row(XA, 1, [(1.5, "CTRL", None), *((1, c, c) for c in "QWERTYUIOP@*"), (1, "uarr", "π"), (1.5, "RESTORE", None)])
    row(XB, 2, [(1, "RUN\nSTOP", None), (1, "SHIFT\nLOCK", None), *((1, c, c) for c in "ASDFGHJKL"),
                (1, "[\n:", None), (1, "]\n;", None), (1, "=", None), (2, "RETURN", None)])  # fmt: skip
    row(XB, 3, [(1, "C=", None), (1.5, "SHIFT", None), *((1, c, c) for c in "ZXCVBNM"), (1, "<\n,", None),
                (1, ">\n.", None), (1, "?\n/", None), (1.5, "SHIFT", None), (1, "CRSRv", None), (1, "CRSRh", None)])  # fmt: skip
    for r in range(4):
        row(139.8, r, [(1.5, f"f{2 * r + 1}", f"f{2 * r + 2}")])
        out[-1]["bg"] = print_art.FCAP
    return out


KH = 13.6  # cap height from its skirt
SKIRT = -4.6  # skirt below the panel surface
TOP = 11.3
BACK = 2.4  # the top sits this much behind the middle of the cap


def top_size(w):
    return w - 5.6, TOP


def front_size(w):
    run = (U - 1.0) / 2 - (TOP + 1.3) / 2 + BACK
    return w - 1.0, math.hypot(run, KH - 3.2)


def c64_art(a):
    return print_art.artwork(a, key_list(), top_size, front_size)


def keycaps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k, art in zip(key_list(), arts["keys"], strict=True):
        cx, cy = k["x"] + k["w"] / 2, -(k["row"] + 0.5) * U
        tw, th = top_size(k["w"])
        bw, bh = k["w"] - 1.0, U - 1.0
        lift = (0.7, 0.2, 0.0, 0.2)[k["row"]]
        tilt = math.tan(math.radians((4, 1.5, -1, -4)[k["row"]]))
        z0, z1 = SKIRT, SKIRT + KH + lift
        dish = 0.95 if k["w"] < 1.2 * U else 0.7

        def ring(w, h, r, z, dy, d=0.0, top=True, cx=cx, cy=cy, tilt=tilt, tw=tw):
            out = []
            for px, py in geo.rrect(w, h, r, 3):
                zz = z + (py * tilt if top else 0) - d * (1 - min(1, (2 * px / tw) ** 2))
                out.append(Vector((cx + px, cy + dy + py, zz)))
            return out

        rings = [
            ring(bw, bh, 1.0, z0, 0, top=False),
            ring(bw, bh, 1.0, z0 + 2, 0, top=False),
            ring(tw + 1.5, th + 1.3, 3.2, z1 - 1.2, BACK),
            ring(tw + 0.6, th + 0.5, 3.0, z1 - 0.35, BACK),
            ring(tw - 0.5, th - 0.6, 2.8, z1, BACK, 0.03),
            ring(tw * 0.78, th - 1.8, 2.4, z1, BACK, dish),
            ring(tw * 0.42, th - 2.8, 1.6, z1, BACK, dish),
        ]
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vs[0])
        fw, _ = front_size(k["w"])
        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            for j in range(n):
                q = (j + 1) % n
                f = bm.faces.new((a[j], a[q], b[q], b[j]))
                f.smooth = True
                if art["front"] and i == 1 and j == n - 1:
                    u0, v0, u1, v1 = art["front"]
                    za, zb = z0 + 2, vs[2][0].co.z
                    for lp in f.loops:
                        s, t = (lp.vert.co.x - cx) / fw + 0.5, (lp.vert.co.z - za) / (zb - za)
                        lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
                elif art["top"] and i >= 3:
                    top_uv(f, lay, art["top"], cx, cy + BACK, tw, th)
                else:
                    for lp in f.loops:
                        lp[lay].uv = art["blank"]
        f = bm.faces.new(vs[-1])
        f.smooth = True
        if art["top"]:
            top_uv(f, lay, art["top"], cx, cy + BACK, tw, th)
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(60))
    return ob


def top_uv(f, lay, rect, cx, cy, tw, th):
    u0, v0, u1, v1 = rect
    for lp in f.loops:
        s = min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1)
        t = min(max((lp.vert.co.y - cy) / th + 0.5, 0), 1)
        lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)


def spacebar(m, blank):
    """Low roof section: long front face, rounded crown, short back."""
    x0, x1, yc = -137.5, 33.0, -4.5 * U
    prof = [(-9.0, SKIRT), (-9.0, SKIRT + 2), (-3.4, 6.2)]
    prof += [(-3.4 + 5.2 * i / 5, 6.2 + 1.7 * math.sin(math.pi * (0.12 + 0.6 * i / 5)) - 0.6) for i in range(1, 6)]
    prof += [(6.4, 6.0), (9.0, SKIRT + 2), (9.0, SKIRT)]
    loops = []
    for inset, x in ((1.6, 0.0), (0.5, 0.25), (0.0, 1.0)):
        loops.append((x0 + x, inset))
    ends = loops + [(x1 - (x - x0), i) for x, i in reversed(loops)]
    rows = []
    for n, (x, i) in enumerate(ends):
        s = -1 if n < 3 else 1
        rows.append(
            [Vector((x - s * max(0, z - SKIRT) * 0.27, yc + y * (1 - i / 9), z - i * (z > 0))) for y, z in prof]
        )
    ob = geo.loft("space", rows, m["key"])
    bm = bmesh.new()  # its underside would share the top's place in the planar AO map
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    lay = pl.layer(ob.data, "art")
    for d in lay.data:
        d.uv = blank
    geo.shade(ob, math.radians(40))
    return ob


# --- case -------------------------------------------------------------------


def arc(cx, cy, r, a0, a1, n):
    return [
        (
            cx + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
            cy + r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]


def shell(name, prof, mat, flat_z, r, draft, wall=0.0, over=0.0):
    """Side profile run across the width; the flanks round over by r except at flat_z,
    the parting line, and lean by draft(z). With `wall` it is the hollow of that shell,
    running past the parting line by `over`."""
    n = len(prof)

    def inset(d):
        d += wall
        out = []
        for i, p in enumerate(prof):
            a, b = Vector(prof[i - 1]), Vector(prof[(i + 1) % n])
            q = Vector(p)
            ea, eb = (q - a).normalized(), (b - q).normalized()
            na, nb = Vector((ea.y, -ea.x)), Vector((eb.y, -eb.x))
            if abs(p[1] - flat_z) < 0.01:
                out.append((p[0] - d * (1 if p[0] > 0 else -1), p[1] + over))
                continue
            v = na + nb
            v = v / max(v.dot(na), 0.4)
            q = q + v * d
            out.append((q.x, q.y))
        return out

    rows = []
    for i, adv in geo.edge_arc(r, 4):
        rows.append((W / 2 - wall - adv, inset(i)))
    rows = [(-x, p) for x, p in rows] + list(reversed(rows))
    loops = [[Vector((x * draft(z), y, z)) for y, z in p] for x, p in rows]
    return geo.loft(name, loops, mat)


def upper_profile():
    p = [(FRONT + 0.4, PART + GAP), (FRONT, 31)]
    p += arc(FRONT + 20, 31, 20, 180, 90 + SLOPE, 9)[1:]
    p += [(BREAK - 6, ztop(BREAK - 6)), (BREAK, ztop(BREAK)), (BREAK + 5, ztop(BREAK + 5))]
    p += arc(89.5, ztop(89.5) - 5.6, 5.6, 93, 11, 6)
    p += [(REAR - 0.4, PART + GAP)]
    return p


def lower_profile():
    p = [(REAR - 0.4, PART - GAP), (REAR - 1.6, 11)]
    p += arc(REAR - 8.8, 10.2, 7.2, -5, -90, 5)
    p += arc(FRONT + 9.5, 10.6, 7.6, -90, -174, 5)
    p += [(FRONT + 0.4, PART - GAP)]
    return p


def case(m, hollow=False):
    kinds = (("upper", upper_profile(), PART + GAP, lambda z: 1 - (z - PART) * 0.00036, -6),
             ("lower", lower_profile(), PART - GAP, lambda z: 1 - (PART - z) * 0.0006, 6))  # fmt: skip
    up, low = (shell(n, p, m["case"], z, CORNER, lean) for n, p, z, lean, _ in kinds)
    if hollow:
        for ob, (_, p, z, lean, over) in zip((up, low), kinds, strict=True):
            geo.cut(ob, [shell("in", p, None, z, CORNER, lean, WALL, over)], m["case"])
        lip = [geo.xy(geo.rrect(W - 2 * WALL - d, REAR - FRONT - 1.2 - 2 * WALL - d, 3, 3), z)
               for d, z in ((0.4, PART - 4), (0.4, PART + 2.4), (3.2, PART + 2.4), (3.2, PART - 4))]  # fmt: skip
        lip = geo.loft("lip", lip, m["case"], closed=True)
        cbm.paint(lip, m["groove"], lambda f: abs(f.normal.z) < 0.5 and f.normal.dot(f.center) > 0)
        return up, low, lip
    cbm.paint(low, m["seam"], lambda f: f.normal.z > 0.9 and f.center.z > PART - 1)
    core = geo.prism("core", geo.rrect(W - 1.6, REAR - FRONT - 2.2, 3, 3), "z", PART - 2.5, PART + 2.5, m["seam"])
    return up, low, core


def tilted(ob, y=TOP_ROW):
    m = Matrix.Translation(Vector((0, y, ztop(y)))) @ Matrix.Rotation(math.radians(SLOPE), 4, "X")
    ob.data.transform(m)
    return ob


def ribs(up, m, end=5.2):
    """Six grooves over the full width that run a little way down both flanks."""
    x, tools = W / 2, []
    for i in range(6):
        y = 68.3 + i * 3.45
        z = ztop(y)
        pts = [(-x - 2, z + 4), (-x - 2, z - 9), (-x + end, z - 9), (-x + end, z - 1.5), (x - end, z - 1.5),
               (x - end, z - 9), (x + 2, z - 9), (x + 2, z + 4)]  # fmt: skip
        tools.append(geo.prism("rib", pts, "y", y - 0.72, y + 0.72, None))
    geo.cut(up, tools, m["groove"])
    vents = []
    for i in range(1, 6):
        y = 68.3 + i * 3.45
        for x0, x1 in ((-36, 40), (44, 118)):
            vents.append(geo.box("vent", (x1 - x0, 1.44, 0.3), ((x0 + x1) / 2, y, ztop(y) - 1.4), m["dark"], 0))
    return vents


def pill(m, x0, x1, name, arts, plate_w):
    """Moulded oval rim standing in the ribs with a printed plate in it."""
    yc, h = 76.9, 9.4
    cx, w = (x0 + x1) / 2, x1 - x0
    z = ztop(yc)
    rim = geo.loft("rim", [
        geo.xy(geo.rrect(w + 3, h + 3, h / 2 + 1.4, 8, cx, 0), -3), geo.xy(geo.rrect(w + 3, h + 3, h / 2 + 1.4, 8, cx, 0), 0.0),
        geo.xy(geo.rrect(w + 2.2, h + 2.2, h / 2 + 1, 8, cx, 0), 0.8), geo.xy(geo.rrect(w + 0.7, h + 0.7, h / 2 + 0.3, 8, cx, 0), 0.8),
        geo.xy(geo.rrect(w + 0.2, h + 0.2, h / 2 + 0.05, 8, cx, 0), 0.1)], m["case"], False, False)  # fmt: skip
    face = geo.loft("face", [geo.xy(geo.rrect(w + 0.4, h + 0.4, h / 2 + 0.1, 8, cx, 0), 0.15)] * 1
                    + [geo.xy(geo.rrect(w * 0.98, h * 0.9, h / 2 * 0.9, 8, cx, 0), 0.25)], m["plate"], False, True)  # fmt: skip
    planar_uv(face, arts[name][0], cx, 0, plate_w, h + 0.4)
    out = [rim, face]
    for o in out:
        o.data.transform(Matrix.Translation(Vector((0, yc, z))) @ Matrix.Rotation(math.radians(REARSLOPE), 4, "X"))
    return out


def planar_uv(ob, rect, cx, cy, w, h):
    u0, v0, u1, v1 = rect
    lay = pl.layer(ob.data, "art")
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        s, t = min(max((c.x - cx) / w + 0.5, 0), 1), min(max((c.y - cy) / h + 0.5, 0), 1)
        lay.data[lp.index].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)


def computer(m, arts, hollow=False):
    """Lists of objects: lid, base, side and rear connectors, and `fill`, which only the
    closed model needs. `hollow` gives the shells walls, for the model that opens."""
    up, low, core = case(m, hollow)
    parts = [up]
    parts += ribs(up, m, 1.9 if hollow else 5.2)
    # key wells: one stepped outline for the main block, one slot for the function keys
    r, g = [-i * U for i in range(6)], 0.9
    a0, b0, a1, b1 = XA - g, XB - g, XA + 16 * U + g, XB + 16 * U + g
    s0, s1 = -137.5 - g, 33 + g
    pts = [(a0, r[0] + g), (a0, r[2] + g), (b0, r[2] + g), (b0, r[4] - g), (s0, r[4] - g), (s0, r[5] - g),
           (s1, r[5] - g), (s1, r[4] - g), (b1, r[4] - g), (b1, r[2] - g), (a1, r[2] - g), (a1, r[0] + g)]  # fmt: skip
    geo.cut(up, [tilted(geo.prism("well", pts, "z", -13, 8, None))], m["dark"])
    f0, f1 = 139.8 - g, 139.8 + 1.5 * U + g
    slot = [(f0, r[0] + g), (f0, r[4] - g), (f1, r[4] - g), (f1, r[0] + g)]
    geo.cut(up, [tilted(geo.prism("well", slot, "z", -13, 8, None))], m["dark"])
    # hairline round the key panel
    x, y0, y1 = 194.5, 9.0, -(-TOP_ROW + -74.0) - 2 * TOP_ROW
    y1 = (-74.0 - TOP_ROW) / math.cos(math.radians(SLOPE))
    ring = [geo.xy(geo.rrect(2 * x + d, y0 - y1 + d, 3 + d / 2, 4, 0, (y0 + y1) / 2), z) for d, z in
            ((0.45, -0.7), (0.45, 2), (-0.45, 2), (-0.45, -0.7))]  # fmt: skip
    geo.cut(up, [tilted(geo.loft("line", ring, None, closed=True))], m["groove"])
    geo.shade(up, math.radians(28))
    parts += pill(m, -176.5, -67.5, "b64", arts, 109)
    parts += pill(m, 134, 160, "bpower", arts, 26)
    y, x = 76.9, 154.6
    parts.append(geo.cylinder("ledbase", 4.5, ztop(y) - 1, ztop(y) + 1.6, "z", m["dark"], (x, y), 24, 0.5))
    dome = [geo.xy([(x + q * math.cos(2 * math.pi * i / 20), y + q * math.sin(2 * math.pi * i / 20)) for i in range(20)],
                   ztop(y) + 1.5 + z) for q, z in ((2.6, 0), (2.6, 1.3), (2.3, 2.3), (1.6, 3.1), (0.6, 3.5))]  # fmt: skip
    parts.append(geo.loft("led", dome, m["led"]))
    side = side_ports(m, arts, up, low, core)
    base, rear, fill = rear_ports(m, up, low, core)
    base += [low, core]
    for sx in (-1, 1):
        for sy in (-1, 1):
            base.append(geo.cylinder("foot", 6.5, 0, 5, "z", m["dark"], (sx * 172, sy * 76 + 2), 18, 0.8))
    return {"lid": parts, "base": base, "side": side, "rear": rear, "fill": fill}


def keys(m, arts):
    out = [keycaps(m, arts), spacebar(m, arts["capblank"])]
    return [tilted(o) for o in out]


def cut_both(up, low, make, inner):
    for ob in (up, low):
        geo.cut(ob, [make()], inner)


def side_ports(m, arts, up, low, core):
    """Right flank: two joystick ports, mains switch and power DIN in one black recess."""
    y0, y1, z0, z1 = -13.0, 88.0, 8.0, 32.5
    x = W / 2
    cy, cz, w, h = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0

    def tool(grow=0.0):
        a, b = geo.rrect(w + grow, h + grow, 3.6 + grow / 2, 5, cy, cz), geo.rrect(w - 2.4, h - 2.4, 2.6, 5, cy, cz)
        return geo.loft("t", [geo.yz(b, x - 6), geo.yz(a, x + 4)], None)

    cut_both(up, low, tool, m["case"])
    geo.cut(core, [geo.box("t", (12, w - 1, 20), (x, cy, PART - 10), None, 0)], m["seam"])
    p = [geo.box("panel", (2, w + 1, h + 1), (x - 5.4, cy, z0 - 0.5), m["black"], 0)]
    xf = x - 4.4

    def put(s, y, z, hh):
        rect, asp = arts[s]
        p.append(geo.decal("d", hh * asp, hh, (xf + 0.08, y, z), (0, 1, 0), (0, 0, 1), m["decal"], rect))

    for i, y in enumerate((4.0, 36.0)):
        out = [geo.yz([(y + q * (a if b > 0 else a * 0.86), 17 + q * b) for a, b in geo.rrect(18.5, 10.5, 2.2, 3)], xx)
               for q, xx in ((1.0, xf - 1), (1.0, xf + 2.6), (0.94, xf + 3.0), (0.86, xf + 3.0), (0.84, xf + 0.4))]  # fmt: skip
        p.append(geo.loft("dsub", out, m["black"]))
        for k in range(9):
            top = k < 5
            yy = y + ((k - 2) * 2.75 if top else (k - 6.5) * 2.75)
            p.append(geo.cylinder("pin", 0.45, xf + 0.3, xf + 1.5, "x", m["steel"], (yy, 18.6 if top else 15.6), 6))
        put("CONTROL", y, 28.4, 2.1)
        put(f"PORT {i + 1}", y, 25.4, 2.1)
    p.append(geo.box("swf", (1.2, 14, 14.5), (xf + 0.4, 57.5, 10), m["void"], 0.4, 1))
    rock = geo.prism(
        "rocker", [(51.6, 11), (63.4, 11), (63.4, 23.6), (51.6, 23.6)], "x", xf - 1, xf + 3.4, m["black"], 0.6, 2
    )
    geo.move(rock, (0, 0, 0), (0, 7, 0), (xf, 57.5, 17))
    p.append(rock)
    put("ON", 57.5, 27.2, 2.1)
    p += din(m, xf, 75.5, 19.0, 8.6, "x", 7)
    return p


def din(m, at, u, z, r, axis, pins, s=1):
    """DIN socket: dark collar, sunken face and pin holes. Axis x faces +x, y faces +y."""
    o = []
    for q0, d0, d1, mat in ((r, -1, 2.0, "black"), (r * 0.80, -1, 2.15, "void")):
        o.append(geo.cylinder("din", q0, at + d0, at + d1, axis, m[mat], (u, z), 28, 0.0))
    o.append(geo.cylinder("dinf", r * 0.72, at, at + 2.3, axis, m["socket"], (u, z), 24, 0.3))
    for i in range(pins):
        a = math.radians(-30 + 240 * i / max(1, pins - 1))
        o.append(geo.cylinder("ph", 0.75, at + 2, at + 2.5, axis, m["void"],
                              (u + r * 0.46 * math.cos(a), z + r * 0.46 * math.sin(a)), 8))  # fmt: skip
    o.append(geo.box("key", (2.4, 0.5, 1.6) if axis == "y" else (0.5, 2.4, 1.6),
                     (u, at + 2.3, z - r * 0.66) if axis == "y" else (at + 2.3, u, z - r * 0.66), m["void"], 0))  # fmt: skip
    return o


def rear_ports(m, up, low, core):
    """Rear face at +y; seen from behind +x is on the left."""
    base, p, fill = [], [], []
    b = REAR

    def hole(x0, x1, z0, z1, depth, r=0.6):
        pts = geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2)
        for ob in (up, low, core):
            zs = [v.co.z for v in ob.data.vertices]
            if z1 > min(zs) and z0 < max(zs):
                geo.cut(ob, [geo.prism("h", pts, "y", b - depth, b + 5, None)], m["void"])

    # cartridge, cassette and user port: three-sided shrouds that stick out below
    for x0, x1, z1 in ((83.3, 161.5, 28.0), (-99.0, -43.7, 21.5), (-189.8, -103.5, 21.5)):
        hole(x0 + 2.6, x1 - 2.6, 6.2, z1, 34)
        for x in (x0 + 1.3, x1 - 1.3):
            base.append(geo.box("wall", (2.6, 14, z1 - 3.6), (x, b + 1, 3.6), m["case"], 0.5, 2))
        base.append(geo.box("sill", (x1 - x0, 14, 2.6), ((x0 + x1) / 2, b + 1, 3.6), m["case"], 0.5, 2))
    fill.append(geo.box("fill_cart", (66, 8, 9), (122.4, b - 20, 13), m["socket"], 0.6, 1))
    fill.append(geo.box("fill_cartslot", (60, 1, 3), (122.4, b - 15.8, 16), m["void"], 0))
    for i in range(12):
        fill.append(geo.box("fill_shield", (1.5, 24, 4), (91.5 + i * 5.6, b - 13, 6.4), m["gold"], 0))
    for x0, x1, n, pitch in ((-90, -52, 6, 3.96), (-178, -115, 12, 3.96)):
        cx = (x0 + x1) / 2
        fill.append(geo.box("fill_pcb", (x1 - x0, 32, 1.6), (cx, b - 16, 13.4), m["pcb"], 0))
        for i in range(n):
            x = cx + (i - (n - 1) / 2) * pitch
            fill.append(geo.box("fill_finger", (2.6, 9, 0.12), (x, b - 5.4, 15.0), m["gold"], 0))
    hole(58.5, 69.5, 15, 29.0, 4)
    p.append(geo.box("rfsw", (5, 3, 6), (62.5, b - 2.5, 17), m["black"], 0.5, 1))
    hole(34, 46, 13, 27.5, 6, 5.6)
    p.append(geo.cylinder("rf", 4.6, b - 6, b + 1.5, "y", m["steel"], (40, 20), 20, 0.4))
    p.append(geo.cylinder("rfi", 3.2, b - 5, b + 1.7, "y", m["void"], (40, 20), 16))
    p.append(geo.cylinder("rfc", 1.3, b - 5, b + 1.9, "y", m["steel"], (40, 20), 10))
    for x, n in ((2, 8), (-27.5, 6)):
        hole(x - 9.8, x + 9.8, 9.4, 29.4, 7, 9.0)
        p += din(m, b - 5.6, x, 19.0, 8.8, "y", n)
    return base, p, fill


# --- desk set ---------------------------------------------------------------


def materials(a):
    g = {"grain": a}
    return {
        **cbm.materials(a),
        "case": pl.material("case", "#c0b59f", 0.56, normal=0.2, **g),
        "groove": pl.material("groove", "#8d8169", 0.7),
        "seam": pl.material("seam", "#4d4538", 0.8),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/c64_keys.png", grain=a, normal=0.06),
        "led": pl.material("led", "#8e1410", 0.16),
        "pcb": pl.material("pcb", "#2f5a3c", 0.5),
        "gold": pl.material("gold", "#c9b98c", 0.35, 0.6),
    }


def place(parts, loc, rz=0.0):
    for p in parts:
        geo.move(p, loc, (0, 0, rz))
    return parts


AT_C64, AT_MON, AT_DRIVE = (-90, -190, 0), (-90, -30, 0), (236, 66, 0)


def c64(a, arts):
    m = materials(a)
    unit = place([o for part in computer(m, arts).values() for o in part], AT_C64)
    caps = place(keys(m, arts), AT_C64)
    mon, glass = cbm.monitor1702(m, arts)
    place([*mon, glass], AT_MON)
    drive = place(cbm.drive1541(m, arts), AT_DRIVE)
    cables = cbm.cables(m, AT_C64, AT_MON, AT_DRIVE)

    def far():
        mat = m["case"]
        up = [
            (FRONT, 28),
            (FRONT, 34),
            (FRONT + 6, 45),
            (FRONT + 17, 50.8),
            (BREAK, ztop(62)),
            (94, 74.5),
            (REAR, 28),
            (98, 3),
            (-98, 3),
        ]
        out = [geo.prism("f", up, "x", -W / 2 + 1, W / 2 - 1, mat)]
        for x0, x1, r0, r1 in ((-189, 115, 0, 4), (-137, 33, 4, 5), (140, 168, 0, 4)):
            k = geo.box("f", (x1 - x0, (r1 - r0) * U - 1, 14), ((x0 + x1) / 2, -(r0 + r1) / 2 * U, SKIRT), mat, 0)
            for v in k.data.vertices:
                if v.co.z > 0:
                    v.co.y += 1 if v.co.y > -(r0 + r1) / 2 * U else 3
            out.append(tilted(k))
        place(out, AT_C64)
        return [*out, *place(cbm.far_monitor(m), AT_MON), *place(cbm.far_drive(m), AT_DRIVE)]

    for g in (unit, mon, drive, cables):
        cbm.swatch(g, arts["swatch"], m["flat"])
    base = m["case"].node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value[:]
    return {
        "groups": {"computer": unit, "keys": caps, "monitor": mon, "drive": drive, "cables": cables},
        "glass": glass, "ground": base, "far": far, "noao": ("cables",),
        "ao_size": {"keys": (2048, 1024), "computer": (2048, 2048), "monitor": (1024, 1024)},
        "planar": {"keys": ("key",)},
    }  # fmt: skip
