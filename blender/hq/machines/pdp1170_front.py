"""PDP-11/70: what is mounted in the two racks. Each function builds one unit round the lower left
corner of its place in the rack: x to the right 0..483 (19 in), z up, y = 0 the face of the rack rails
and negative toward the viewer. Sizes: pdp1170.sources.md."""

import math

import geo
from machines import pdp1170_art as pa
from machines import pdp1170_racks_live as live
from parts import mark, wide

W, U = 482.6, 44.45
TEN = 6 * U - 1.2  # height of a 10.5 in unit, less the gap to the next
Q = -90  # rotation helper: art is drawn from the top left


def quad(name, x0, z0, x1, z1, y, mat, rect):
    return geo.decal(name, x1 - x0, z1 - z0, ((x0 + x1) / 2, y, (z0 + z1) / 2), (1, 0, 0), (0, 0, 1), mat, rect)


def tray(name, mouth, floor, y0, y1, mat, t=1.6):
    """Hollow let into a front: thin moulding from the mouth (w, h, r, cx, cz) at y0 back to its floor at y1."""
    def lp(s, y, d=0.0, seg=3):
        w, h, r, cx, cz = s
        return geo.xz(geo.rrect(w + 2 * d, h + 2 * d, r + d, seg, cx, cz), y)

    return geo.loft(name, [lp(floor, y1 + t, t), lp(mouth, y0 + 1.2, t), lp(mouth, y0 + 1.2, 0.1), lp(mouth, y0 + 0.05), lp(floor, y1)], mat)


def hole(s, y0, y1, grow=0.2):
    w, h, r, cx, cz = s
    return geo.prism("s", geo.rrect(w + 2 * grow, h + 2 * grow, r + grow, 3, cx, cz), "y", y0, y1, None)


def shell(name, w, h, r, y0, y1, mat, cx, cz, edge=6.0, wall=2.5):
    """Moulded front cover: rounded front edge, open at the back."""
    loops = [geo.xz(geo.rrect(w - 2 * i, h - 2 * i, max(r - i, 1), 4, cx, cz), y0 + a) for i, a in geo.edge_arc(edge, 4)]  # the first loop closes the face at y0
    loops.append(geo.xz(geo.rrect(w, h, r, 4, cx, cz), y1))
    loops.append(geo.xz(geo.rrect(w - 2 * wall, h - 2 * wall, max(r - wall, 0.8), 4, cx, cz), y1))
    loops.append(geo.xz(geo.rrect(w - 2 * wall, h - 2 * wall, max(r - wall, 0.8), 4, cx, cz), y0 + wall))
    return geo.loft(name, loops, mat)


# --- blank panels ---------------------------------------------------------------------


def blank(m, h):
    """Black textured panel in a pale moulded frame."""
    cx, cz, y = W / 2, h / 2, -18.0
    lp = [(W, h, 3, 0), (W, h, 3, y + 1), (W - 2, h - 2, 2.4, y), (W - 9.6, h - 9.6, 9, y), (W - 11, h - 11, 8.4, y + 1.2), (W - 11, h - 11, 8.4, y + 3.4), (W - 11, h - 11, 8.4, 0)]
    frame = geo.loft("blank", [geo.xz(geo.rrect(a, b, r, 4, cx, cz), d) for a, b, r, d in lp], m["cream"], closed=True)
    pts = geo.rrect(W - 10.6, h - 10.6, 8.6, 4, cx, cz)
    return [frame, geo.prism("insert", pts, "y", y + 3.2, y + 6, m["black"])]


def cover(m):
    """Two frameless black covers on the processor's drawer, one over the other, standing proud."""
    out = []
    for i in (0, 1):
        z = i * 6 * U + 0.6
        out.append(geo.box("cover", (497, 46, TEN), (W / 2, -23, z), m["black"], 3, 2))
        geo.cut(out[-1], [geo.box("s", (493, 60, TEN - 4), (W / 2, 9, z + 2), None, 0)], m["black"])
    return out


# --- RL02 disk drive --------------------------------------------------------------------


def rl02(m, arts, unit, badge=True, inside=True):
    """Cartridge drive with its unit plug: one pale front moulding with the pull and four keys, each a lamp. `inside` False:
    without the plain body behind the front."""
    d, top, cx, cz = -40.0, TEN, W / 2, TEN / 2
    front = shell("rl_front", W, TEN, 5, d, 0, m["cream"], cx, cz, 7)

    def at(x0, z0, x1, z1, r):  # from the top left, as measured
        return (x1 - x0, z1 - z0, r, (x0 + x1) / 2, top - (z0 + z1) / 2)

    pull, keys = at(22, 190, 456, 231, 2), at(328, 134, 419, 179, 1.5)
    for s in (pull, keys):
        geo.cut(front, [hole(s, d - 9, d + 12)], m["cream"])
    out = [front]
    out.append(tray("rl_pull", pull, at(45, 191, 451, 215, 2), d, d + 26, m["cream"]))
    out.append(tray("rl_keys", keys, at(333, 137, 417, 167, 1), d, d + 9, m["cream"]))
    for i in range(20):  # openings along the top of the pull
        x = 52 + 10.5 * i + (180 if i > 9 else 0)
        out.append(geo.box("rl_slot", (6, 0.6, 3), (x, d + 24.6, top - 195), m["void"], 0))
    out.append(geo.box("rl_slot", (150, 0.6, 2), (238, d + 24.6, top - 194), m["void"], 0))
    for i, (tone, word) in enumerate((("load", "load"), ("ready", "ready" + str(unit)), ("fault", "fault"), ("load", "prot"))):
        x = 344.2 + 20.6 * i
        out.append(geo.box("rl_key", (17, 12, 17), (x, d + 4, top - 163.6), m[tone], 1.0, 2))
        live.mark(f"lamp_{list(live.KEYS)[i]}_{unit}", out[-1])
        out.append(mark(m, arts, word, 15.5, (x, d - 2.12, top - 155.1)))
    if badge:
        out.append(wide(m, arts, "digital_rl", 62, (68, d - 0.12, top - 150)))
        out.append(mark(m, arts, "rl02", 10.4, (120, d - 0.12, top - 149.4)))
    if not inside:
        return out
    # the drive behind it, on its slides
    out.append(geo.box("fill_drive", (440, 600, TEN - 12), (W / 2, 302, 3), m["sheet"], 2, 1))
    out.append(geo.box("rl_lid", (444, 330, 5), (W / 2, 168, TEN - 10), m["sheet"], 2, 2))
    return out


# --- TU56 dual DECtape --------------------------------------------------------------------


def rocker(m, x, z, y, tone, w=13.6, h=37.0, tip=0.0):
    """Waisted paddle with its ridge at mid height, tipped a little one way."""
    rows = [(-h / 2, 0, w * 0.62), (-h * 0.40, -3.2, w * 0.66), (0, -11.0, w), (h * 0.40, -3.2, w * 0.66), (h / 2, 0, w * 0.62)]
    loops = [[geo.Vector((x - k / 2, y + v, z + s)), geo.Vector((x + k / 2, y + v, z + s)),
              geo.Vector((x + w / 2, y + 6, z + s)), geo.Vector((x - w / 2, y + 6, z + s))] for s, v, k in rows]  # fmt: skip
    ob = geo.loft("rocker", loops, m[tone])
    if tip:
        geo.move(ob, rot=(tip, 0, 0), about=(x, y + 4, z))
    return ob


def hub(m, x, z, y, turn, r=37.5):
    """Six split fingers of length r round a boss; they grip the reel."""
    out = [geo.cylinder("hub", 8, y - 13, y + 1, "y", m["hub"], (x, z), 14, 1)]
    for i in range(6):
        for s in (-1, 1):
            pts = [(7, 3.9 * s), (14, 7.2 * s), (r, 4.8 * s), (r, 0.7 * s), (r - 8, 1.4 * s), (13, 3.3 * s), (8.5, 0.6 * s)]
            t = math.radians(turn + 60 * i)
            c, k = math.cos(t), math.sin(t)
            q = [(x + a * c - b * k, z + a * k + b * c) for a, b in pts]
            tips = [0, 0, -5, -3, 0, 0, 0]
            lo = [geo.Vector((a, y, b)) for a, b in q]
            hi = [geo.Vector((a, y - 11.5 - g, b)) for (a, b), g in zip(q, tips, strict=True)]
            out.append(geo.loft("finger", [lo, hi], m["hub"]))
    return out


def reel(m, arts, x, z, y):
    """DECtape reel, 104 mm: a plain ring with the maker's name pressed in."""
    n = 40
    prof = [(33.5, 0), (33.5, -17), (34.5, -18), (50.6, -18), (52, -16.6), (52, -12), (49.5, -11), (49.5, -7), (52, -6), (52, 0)]
    loops = [[geo.Vector((x + r * math.cos(2 * math.pi * i / n), y + d, z + r * math.sin(2 * math.pi * i / n))) for i in range(n)] for r, d in prof]
    # the print is a ring too: a square one would cover the hole in the far version
    name = geo.loft("reel_name", [[geo.Vector((x + r * math.cos(2 * math.pi * i / n), y - 18.1, z + r * math.sin(2 * math.pi * i / n))) for i in range(n)] for r in (50.4, 34.7)], m["decal"], cap0=False, cap1=False)
    if name.data.polygons[0].normal.y > 0:
        name.data.flip_normals()
    lay, (u0, v0, u1, v1) = name.data.uv_layers.new(name="art").data, arts["reel"][0]
    for lp in name.data.loops:
        p = name.data.vertices[lp.vertex_index].co
        lay[lp.index].uv = (u0 + (u1 - u0) * ((p.x - x) / 104 + 0.5), v0 + (v1 - v0) * ((p.z - z) / 104 + 0.5))
    return [geo.loft("reel", loops, m["reel"], closed=True), name]


def guide(m, x0, side, z0, y, depth):
    """Quarter-round tape guide: outer edge an arc, inner edge cut to the arch round the head."""
    arc = [(47 * math.cos(t) * 1.0, 59 * math.sin(t)) for t in [math.pi / 2 * i / 9 for i in range(10)]]
    pts = [(0, 0), *arc, (-14, 59), (-11.5, 57), (-5, 51), (-1.4, 43), (0, 33)]
    pts = [(x0 + side * a, z0 + b) for a, b in pts]
    ob = geo.prism("guide", pts, "y", y, y - depth, m["tape"])
    geo.bevel(ob, 0.7, 1, 40)
    return ob


def tu56(m, arts):
    top, cx, cz, face = TEN, W / 2, TEN / 2, -12.0
    y = -20.0
    lp = [(W, TEN, 2.5, 0), (W, TEN, 2.5, y + 1), (W - 2, TEN - 2, 2, y), (W - 9.4, TEN - 11.4, 11, y), (W - 11, TEN - 13, 10.4, y + 1), (W - 11, TEN - 13, 10.4, 0)]
    frame = geo.loft("tu_frame", [geo.xz(geo.rrect(a, b, r, 4, cx, cz - (0 if a > W - 5 else 1.6)), d) for a, b, r, d in lp], m["cream"], closed=True)
    out = [frame, geo.prism("tu_face", geo.rrect(W - 10, TEN - 12, 11, 4, cx, cz - 1.6), "y", face, face + 3, m["black"])]
    for x in (15.5, W - 15.5):  # pale blocks in the lower corners
        out.append(geo.box("tu_corner", (25, 9, 19), (x, y + 4.7, 3), m["cream"], 0.8, 1))
    for n, x0 in enumerate((26.0, 254.0)):
        out.append(quad("tape", x0, top - 67.3, x0 + 201.5, top - 13.3, face - 0.1, m["decal"], arts["tape"][0]))
        for dx, tip in ((32, 10), (119, 0), (169, 10)):
            sx, sz = x0 + dx, top - 40.7
            out += [geo.box("tu_well", (15.5, 1, 39.5), (sx, face - 0.2, sz - 19.75), m["void"], 0), rocker(m, sx, sz, face - 1, "lever", tip=tip)]
        for dx, word in ((14.0, "write"), (186.5, "remote")):  # windows of the two lamps, all but black when dark
            name = "write" if word == "write" else "remote_select"
            out += live.mark(f"lamp_{name}_{('left', 'right')[n]}", geo.box("tu_lamp", (13.6, 0.6, 38.5), (x0 + dx, face - 0.3, top - 40.7 - 19.25), m["tapelamp"], 0))
            out.append(mark(m, arts, "tape_" + word, 12, (x0 + dx, face - 0.75, top - 40.7)))
        ux, uz = x0 + 90, top - 41
        well = tray("tu_unit", (25, 25, 1.5, ux, uz), (15, 12, 1, ux, uz), face - 2.2, face - 0.3, m["tape"], 0.8)
        out += [well, mark(m, arts, "n0", 4.6, (ux, face - 0.5, uz))]
        # head: white pressure block between the two guides
        hx, hz = x0 + 91.6, top - 131
        out.append(geo.box("tu_plate", (162, 1.2, 62), (hx + (1 if n == 0 else -7), face - 0.8, hz - 4), m["plate"], 0))
        out.append(geo.box("tu_arch", (62, 1, 58), (hx, face - 1.7, hz - 6), m["void"], 0))
        head = geo.prism("head", [(hx - 13.5, hz), (hx + 13.5, hz), (hx + 13.5, hz + 48), (hx + 5, hz + 52.4), (hx - 5, hz + 52.4), (hx - 13.5, hz + 48)], "y", face - 1, face - 25, m["head"])
        geo.bevel(head, 1, 2, 40)
        out += [head, guide(m, hx - 30.5, -1, hz - 7, face - 1, 15), guide(m, hx + 30.5, 1, hz - 7, face - 1, 15)]
        for sx in (-1, 1):
            for a, b in ((40, 16), (66, 26)):
                out.append(geo.cylinder("tu_screw", 2.6, face - 16.8, face - 15, "y", m["hub"], (hx + sx * a, hz - 7 + b - (7 if a == 40 else 0)), 8))
        lx, rx = (65, 180) if n == 0 else (293, 410)
        out += [*hub(m, lx, top - 194, face, 90), *hub(m, rx, top - 194, face, 75, 31.0), *reel(m, arts, rx, top - 194, face - 1)]
        for sx in (-37.5, 37.5):
            out.append(geo.cylinder("tu_post", 4.2, face - 3, face, "y", m["void"], (lx + sx, top - 194), 10))
    for n, x in (("n5", 25), ("n6", 452)):
        out += [geo.box("tu_tag", (22, 0.8, 22), (x, face - 0.2, top - 107), m["void"], 0), mark(m, arts, n, 14, (x, face - 0.75, top - 96))]
    out.append(geo.box("fill_tape", (430, 240, TEN - 16), (cx, 110, 6), m["sheet"], 0))
    return out


# --- operator's console ---------------------------------------------------------------------

NOSE, NZ = -61.0, 46.6  # foremost line of the moulding: depth and height
LEAN = math.degrees(math.atan2(21, 210))  # the panel leans back by this
SLOPE = 92.0  # middle of the panel, up the slope from the nose
SINK = 9.0  # the acrylic lies this far behind the moulding


def lean(ob):
    """From an upright frame (y 0 the front, z up from the nose) onto the sloping front."""
    return geo.move(ob, (W / 2, NOSE, NZ), (-LEAN, 0, 0))


def moulding(m):
    c = m["cream"]
    prof = [(0, 0), (-15.2, 0), (-18, 22), (NOSE, NZ), (-40, 256.6), (-37.5, TEN - 2.4), (-34, TEN), (0, TEN)]  # traced from a video frame square to the side
    ob = geo.prism("con_shell", prof, "x", 0, W, c)
    geo.bevel(ob, 2.2, 2, 20)
    # hollow from behind, following the front 3 mm inside
    inner = [(20, 3), (-12.2, 3), (-15, 23.8), (NOSE + 4, NZ), (-36.8, 254), (-34, TEN - 3), (20, TEN - 3)]
    geo.cut(ob, [geo.prism("s", inner, "x", 3, W - 3, None)], c)

    def lp(w, h, r, y, dz=0.0):
        return geo.xz(geo.rrect(w, h, r, 5, 0, SLOPE + 2 + dz), y)

    def edge(w, h, r, y, z0):
        """Outer line of the window: its lower corners run square down to the nose at height z0."""
        out = []
        for p in lp(w, h, r, y):
            s = 1 if p.x > 0 else -1
            low = p.z < SLOPE + 2 - h / 2 + r + 0.01
            q = (p.x - s * (w / 2 - r), p.z - (SLOPE + 2 - h / 2 + r))
            out.append(geo.Vector((s * (w / 2 - 2) + q[0] * 2 / r, y, z0 + 2 + q[1] * 2 / r)) if low else p)
        return out

    # the sides and the sill are one sweep from the sunken panel out to the front edge
    rim = geo.loft("con_rim", [lp(457, 159, 13, SINK + 3), edge(470.5, 171.5, 17.5, 0.5, 0.6), edge(468, 169, 17, 0.2, 1.0), lp(455, 157, 13, SINK), lp(454, 156, 12.6, SINK + 3)], c, closed=True)
    lean(rim)
    mouth = [(-211.3, 68), (-211.3, 60), (-217.3, NZ - 1), (-211.3, 23.5), (211.3, 23.5), (217.3, NZ - 1), (211.3, 60), (211.3, 68)]
    # the trough first: cut after the window it empties the whole body
    geo.cut(ob, [geo.prism("s", [(x + W / 2, z) for x, z in mouth], "y", -110, -8, None)], c)
    geo.cut(ob, [lean(geo.loft("s", [edge(469, 170, 17, -12, 0.8), edge(469, 170, 17, 0, 0.8), lp(456, 158, 13, SINK + 6)], None))], c)
    geo.cut(rim, [geo.prism("s", [(W / 2 + x, z) for x, z in mouth], "y", -110, -30, None)], c)
    # cheeks and floor of the switch trough
    cheeks = []
    for s in (-1, 1):
        x = W / 2 + s * 212.3
        rows = [(-1, 23.5, -20.6), (5, NZ - 2.5, -56.6), (5, NZ, -60), (-1, 59.4, -50.4)]  # follows the edge of the opening
        cheeks.append(geo.loft("con_cheek", [[geo.Vector((x + s * d, f + 0.3, z)), geo.Vector((x + s * (d + 3), f + 2.5, z)),
                                              geo.Vector((x + s * (d + 3), -8, z)), geo.Vector((x - s * 1.8, -8, z)),
                                              geo.Vector((x - s * 1.8, f + 4.5, z))] for d, z, f in rows], c))  # closes on the end switch behind the edge
    cheeks.append(geo.box("con_floor", (418, 12, 2), (W / 2, -10, 21.5), m["pit"], 0))
    return [ob, rim, *cheeks]


def paddle(m, x, tone, up):
    """One switch: full width where it leaves the panel, waisted at the ridge, full again below."""
    ridge = (-66, 48.5) if up else (-67, 37)
    a, b = geo.Vector((-49.6, 61.6)), geo.Vector(ridge)  # leaves the panel right at its lower edge
    c = geo.Vector((-46, 22.8))
    path = [(a, 1.0), (a.lerp(b, 0.45), 0.97), (a.lerp(b, 0.78), 0.80), (b + geo.Vector((1.2, 2.2)), 0.68),
            (b + geo.Vector((0.0, 0.0)), 0.665), (b + geo.Vector((1.4, -2.0)), 0.68), (b.lerp(c, 0.5), 0.84), (c, 1.0)]  # fmt: skip
    w, loops = pa.PITCH / 2 - 0.25, []
    for p, k in path:
        loops.append([geo.Vector((x - w * k, p.x, p.y)), geo.Vector((x + w * k, p.x, p.y)),
                      geo.Vector((x + w, -28, p.y)), geo.Vector((x - w, -28, p.y))])  # fmt: skip
    ob = geo.loft("paddle", loops, m[tone])
    ob.data.materials.append(m[tone + "_edge"])  # worn bright line along the ridge
    for k in (3, 4):
        ob.data.polygons[4 * k].material_index = 1
    return ob


def knob(m, arts, x, z, turn, y=SINK):
    """Black pointer knob: a round skirt drawn in to a flat grip with a white line."""
    n = 24
    loops = []
    for r, half, d in ((10.4, 10.4, 0), (10.2, 10.0, -3), (9.9, 8.6, -7), (10.0, 6.4, -11), (10.6, 5.2, -14.4), (10.2, 4.8, -15)):
        lp = []
        for i in range(n):
            t = 2 * math.pi * i / n
            lp.append(geo.Vector((r * math.cos(t), y + d, max(-half, min(half, r * math.sin(t))))))
        loops.append(lp)
    ob = geo.loft("knob", loops, m["knob"])
    line = geo.decal("pointer", 2.4, 11.2, (4.6, y - 15.1, 0), (0, 0, 1), (-1, 0, 0), m["decal"], arts["pointer"][0])
    out = []
    for o in (ob, line):
        geo.move(o, (x, 0, z), (0, turn, 0))
        out.append(lean(o))
    return out


def console(m, arts):
    pw, ph = pa.PANEL
    out = moulding(m)

    def at(x, y):
        """Print coordinates (from the top left of the acrylic) -> upright frame."""
        return x - pw / 2, SLOPE + ph / 2 - y

    pts = [geo.Vector((x, SINK, z)) for x, z in geo.rrect(pw + 0.6, ph + 0.6, 12.6, 5, 0, SLOPE)]
    sheet = geo.face("con_panel", pts, (0, -1, 0), m["paint"])
    lay = sheet.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["panel"][0]
    for lp in sheet.data.loops:
        co = sheet.data.vertices[lp.vertex_index].co
        fu, fv = (co.x + pw / 2) / pw, (co.z - SLOPE + ph / 2) / ph
        lay[lp.index].uv = (u0 + (u1 - u0) * min(1, max(0, fu)), v0 + (v1 - v0) * min(1, max(0, fv)))
    out.append(lean(sheet))
    back = geo.box("con_board", (458, 3, 160), (0, SINK + 3, SLOPE - 78), m["sheet"], 0)
    out.append(lean(back))
    lx, lz = at(46.3, 34.3)
    out.append(lean(wide(m, arts, "pdp_console", 60, (lx, SINK - 0.12, lz))))
    out.append(lean(wide(m, arts, "strip", 299, (-83, -0.12, SLOPE + 97.5))))
    for name, (x, y) in zip(live.CONSOLE, pa.lamps(), strict=True):
        u, v = at(x, y)
        pts = [geo.Vector((u + 3.5 * math.cos(math.pi * i / 6), SINK - 0.15, v + 3.5 * math.sin(math.pi * i / 6))) for i in range(12)]
        out += live.mark("lamp_" + name, lean(geo.face("lamp", pts, (0, -1, 0), m["gel"])))
    kx, kz = at(30.7, 105.5)
    ring = [(9.8, 0), (9.6, -2.6), (8.6, -3.4), (6.4, -3.0), (6.0, -1.6), (0.4, -1.6)]
    n = 24
    loops = [[geo.Vector((kx + r * math.cos(2 * math.pi * i / n), SINK + d, kz + r * math.sin(2 * math.pi * i / n))) for i in range(n)] for r, d in ring]
    out += [lean(geo.loft("keylock", loops, m["knob"])), lean(mark(m, arts, "key", 14, (kx, SINK - 1.75, kz)))]
    for (x, y), turn in (((427, 53), 114), ((427, 105), -20)):
        out += knob(m, arts, *at(x, y), turn)
    for i in range(30):
        x = W / 2 - pw / 2 + pa.bit(i)
        if i < 22:
            g = next(k for k, (a, b) in enumerate(pa.GROUPS) if a <= i < b)
            tone = "key_red" if g % 2 == 0 else "key_purple"
        else:
            tone = "key_white" if i == 22 else ("key_red" if i % 2 else "key_purple")
        out.append(paddle(m, x, tone, i in pa.RAISED))
    out.append(geo.box("con_dark", (418, 3, 44), (W / 2, -13, 24), m["pit"], 0))
    return out


# --- masthead -------------------------------------------------------------------------------


def masthead(m, arts, cpu):
    """Name board, 502 x 98, round its lower left corner; pale frame, tinted window, black rebate."""
    w, h, cx, cz = 502.0, 98.0, 251.0, 49.0
    lp = [(w, h, 1.5, 6), (w, h, 1.5, -9), (w - 1.6, h - 1.6, 1.2, -10), (w - 10, h - 7, 9, -10), (w - 11, h - 8, 8.6, -9), (w - 11, h - 8, 8.6, 6)]
    out = [geo.loft("mast_frame", [geo.xz(geo.rrect(a, b, r, 4, cx, cz), d) for a, b, r, d in lp], m["cream"], closed=True)]
    mw, mh = pa.MAST
    pts = [geo.Vector((x, -6.5, z)) for x, z in geo.rrect(mw + 0.4, mh + 0.4, 8.8, 4, cx, cz)]
    sheet = geo.face("mast_face", pts, (0, -1, 0), m["paint"])
    lay = sheet.data.uv_layers.new(name="art").data
    u0, v0, u1, v1 = arts["mast_cpu" if cpu else "mast_plain"][0]
    for q in sheet.data.loops:
        co = sheet.data.vertices[q.vertex_index].co
        fu, fv = (co.x - cx + mw / 2) / mw, (co.z - cz + mh / 2) / mh
        lay[q.index].uv = (u0 + (u1 - u0) * min(0.999, max(0.001, fu)), v0 + (v1 - v0) * min(0.999, max(0.001, fv)))
    out.append(sheet)
    out.append(geo.box("mast_back", (w - 6, 3, h - 5), (cx, -3, 2.5), m["black"], 0))
    if cpu:
        out.append(wide(m, arts, "digital_mast", 79, (78, -6.62, h - 41)))
        out.append(wide(m, arts, "pdp_mast", 68.6, (162.5, -6.62, h - 41.5)))
    return out
