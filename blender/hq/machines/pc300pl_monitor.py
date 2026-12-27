"""IBM G42 (6540-02N) 14 inch colour display. Local frame: x 0 in the middle, y 0 the face at its two side edges, z 0 the foot.

Only the front and part of the rear are proved by photos; the depths of the side, the top and the stand are ESTIMATES
(pc300pl.sources.md, photo request 87). Everything about the picture tube is in the block below.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports
from parts import mark

from machines.ibm_live import tag
from machines.pc300pl_case import facing, slab, spread, trim

# --- picture tube, millimetres
GLASS_W, GLASS_H = 288.0, 211.0  # visible outline inside the bezel
GLASS_CORNER = 6.0
TUBE_RADIUS = 580.0  # sphere, from the bend of the picture's edges in an oblique photo
PICTURE = (274.0, 203.0)  # lit area, 13.4 in across; leaves 7 mm of black at the sides, 4 above and below
APEX = -5.0  # depth of the middle of the glass

W, H, STAND, D = 359.0, 325.0, 42.0, 395.0  # head, stand under it, total depth
BOW = 16.0
CZ = STAND + 176.0  # middle of the glass
SEAM_Z = STAND + 39.5


def face(x):
    return -BOW * (1 - (2 * x / W) ** 2)


def ring(w, h, r, cz, y, cx=0.0):
    """Closed loop of a rounded rectangle; y is a depth or a function of x, z."""
    pts = geo.rrect_n(w, h, r, 3, 9, cx, cz)
    return [geo.Vector((x, y(x, z) if callable(y) else y, z)) for x, z in pts]


def bezel(m, arts):
    k = m["mon"]
    zm = STAND + H / 2

    def glass(x, z):
        return geo.tube_y(x, z, CZ, APEX, TUBE_RADIUS)

    def f(d):
        return lambda x, z: face(x) + d

    oz = STAND + 325 - (45 + 253.6) / 2  # middle of the recess
    loops = [ring(GLASS_W, GLASS_H, GLASS_CORNER, CZ, lambda x, z: glass(x, z) + 1.5), ring(GLASS_W, GLASS_H, GLASS_CORNER, CZ, lambda x, z: glass(x, z) - 0.6),
             ring(GLASS_W + 1.2, GLASS_H + 1.0, GLASS_CORNER, CZ, lambda x, z: glass(x, z) - 1.4),
             ring(311, 206, 4.5, oz, f(2.0)), ring(312.6, 207.2, 5, oz, f(0.7)), ring(314.5, 208.6, 6, oz, f(0))]  # fmt: skip
    for t in (0.33, 0.66):
        w, h = 314.5 + (W - 7 - 314.5) * t, 208.6 + (H - 7 - 208.6) * t
        loops.append(ring(w, h, 6 - 1.5 * t, oz + (zm - oz) * t, f(0)))
    loops += [ring(W - 2 * i, H - 2 * i, 4.5 - i * 0.9, zm, f(a)) for i, a in geo.edge_arc(3.5, 3)]
    loops += [ring(W, H, 4.5, zm, 44.5), ring(W - 3, H - 3, 4, zm, 45.5)]
    ob = geo.loft("bezel", loops, k, False, False, True)  # closed at the back only while the hollows of the buttons are cut
    flat_faces(ob)
    geo.cut(ob, [geo.cylinder("s", r, face(x) - 5, face(x) + 6, "y", None, (x, STAND + KNOBS), n) for x, r, n in HOLLOWS])
    open_back(ob)
    geo.shade(ob, math.radians(24))
    out = [ob]
    # joint above the control strip, round the front and along the sides
    out.append(slab("cseam", [[(x, face(x) - 0.06, SEAM_Z + d) for x in spread(-W / 2 + 3, W / 2 - 3, 14)] for d in (-0.4, 0.4)], None, m["line"]))
    out += [geo.box("cseams", (0.12, 40, 0.8), (s * W / 2, 24, SEAM_Z - 0.4), m["line"], 0) for s in (-1, 1)]
    return out + controls(m, arts)


def on_face(m, arts, name, w, x, z):
    """A print that follows the bow."""
    rect, asp = arts[name]
    h = w / asp
    return geo.wrap_decal("d_" + name, lambda u, v: (x + u * w, face(x + u * w) - 0.12, z + v * h), m["decal"], rect, 6, 1)


KNOBS = 22.8  # height of the row of buttons
HOLLOWS = ((21.7, 5.5, 24), (36.8, 5.5, 24), (53.2, 5.5, 24), (100.5, 10.3, 32))  # x, radius, sides


def flat_faces(ob):
    """Triangles before the cut: pieces of a bent four-sided face would leave a crease."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) == 4])
    bm.to_mesh(ob.data)
    bm.free()


def open_back(ob):
    """Take the closing band behind the front out again; it is never seen."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if max(v.co.y for v in f.verts) > 45.4 and min(v.co.y for v in f.verts) < 20], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()


def controls(m, arts):
    out = [on_face(m, arts, "logo_crt", 29, 0, STAND + 325 - 20)]
    z = STAND + KNOBS

    def turn(name, x, st, mat, n=24, cap=True, follow=False):
        y = face(x)
        ob = geo.loft(name, [[geo.Vector((px, (face(px) if follow else y) + d, pz)) for px, pz in ports.circle(r, n, x, z)] for r, d in st], m[mat], False, cap)
        geo.shade(ob, math.radians(40))
        return facing(ob, (x, y - 10, z), True) if name in ("bdish", "bgap", "pdish", "pgap") else ob

    for i in range(8):
        out += tag(f"lamp_adjust_{i}", turn("dot", -70.9 + 8.33 * i, [(2.0, 0.4), (2.0, -0.12), (1.6, -0.14)], "void", 12))
    for x, c, n in ((21.7, "greyknob", "minus"), (36.8, "greyknob", "plus"), (53.2, "enter", None)):
        # a dished hollow, a dark gap, and the button standing just proud of the bezel
        out.append(turn("bdish", x, [(5.5, 0), (5.1, 0.25), (4.3, 1.9)], "knobwall", 24, False, True))
        out.append(turn("bgap", x, [(4.35, 1.9), (3.9, 1.95)], "dark", 24, False, True))
        out.append(turn("btn", x, [(3.95, 2.4), (3.95, -0.1), (3.55, -0.55), (2.0, -0.7)], c, 24))
        out.append(mark(m, arts, n or "return", {"minus": 1.6, "plus": 3.4, None: 3.0}[n], (x, face(x) - 0.8, z)))
    x = 100.5
    out.append(turn("pdish", x, [(10.3, 0), (9.8, 0.3), (8.7, 2.4)], "knobwall", 32, False, True))
    out.append(turn("pgap", x, [(8.75, 2.4), (8.2, 2.45)], "dark", 32, False, True))
    out.append(turn("pbtn", x, [(8.25, 3), (8.25, -0.9), (7.7, -1.6), (4.0, -2.0)], "greyknob", 32))
    out.append(turn("lring", 117.7, [(2.4, 0.2), (2.4, -0.14), (1.7, -0.12)], "dark", 16))
    out += tag("lamp_monitor", turn("lamp", 117.7, [(1.6, 0.4), (1.5, -0.6), (0.8, -1.0)], "unlit", 12))
    zi = STAND + 13.0
    out += [on_face(m, arts, "icons", 68, -41.8, zi), on_face(m, arts, "bracket", 18, 29.2, STAND + 13.2)]
    out.append(mark(m, arts, "power", 5.0, (117.7, face(117.7) - 0.12, zi)))
    return out


def shell(m):
    """Smooth middle part: its rear edge bellies back at two thirds of the way down and curls in to the bezel at the foot."""
    k = m["mon"]
    z = STAND
    p = [(44, z + 322), (126, z + 321), (133, z + 319), (138, z + 313), (150, z + 255), (163, z + 190), (170, z + 130), (166, z + 85), (150, z + 48), (122, z + 22), (88, z + 7), (60, z + 2.5), (44, z + 2)]
    ob = geo.prism("mshell", p, "x", -W / 2 + 4, W / 2 - 4, k, 5, 3)
    out = [ob]
    for s in (-1, 1):
        for y, zz in ((66, z + 214), (62, z + 34)):  # latch notches
            geo.cut(ob, [geo.box("s", (8, 5.5, 11), (s * (W / 2 - 4), y, zz), None, 0)], m["dark"])
    return out


def ribs_box(m, w, y0, y1, z0, z1, side_from, back_skip=(), top=True):
    """Box with level ribs along its sides and upright ribs down its rear, 5 mm pitch."""
    k, q = m["mon"], 5.0
    out = [geo.box("rbox", (w - 4, y1 - y0 - 2, z1 - z0), (0, (y0 + y1 - 2) / 2, z0), k, 0)]
    n = int((z1 - z0 - 6) / q)
    for i in range(n):
        z = z1 - 8 - q * i
        for s in (-1, 1):
            a, b = s * (w / 2 - 2.2), s * w / 2
            rib = geo.prism("rib", [(a, z), (b, z + 0.4), (b, z + 2.2), (a, z + 2.6)], "y", side_from, y1, k)
            out.append(trim(rib, (-s, 0, 0), (0, -1, 0)))
    n = int((w - 4) / q)
    x0 = -(n - 1) * q / 2
    for i in range(n):
        x = x0 + q * i
        for a, b in rib_spans(x, z0, z1, back_skip):
            out.append(trim(geo.prism("rib", [(x - 1.3, y1 - 2.2), (x - 1.0, y1), (x + 1.0, y1), (x + 1.3, y1 - 2.2)], "z", a, b, k), (0, -1, 0)))
    return out, [x0 + q * (i + 0.5) for i in range(n - 1)]


def rib_spans(x, z0, z1, skips):
    spans = [(z0, z1)]
    for sx0, sx1, sz0, sz1 in skips:
        if sx0 < x < sx1:
            spans = [p for a, b in spans for p in ((a, min(b, sz0)), (max(a, sz1), b)) if p[1] - p[0] > 1]
    return spans


def vents(m, cells):
    """Black openings on the floor of the grooves: (centre, right, up, w, h)."""
    import bmesh

    bm = bmesh.new()
    for c, r, u, w, h in cells:
        c, r, u = geo.Vector(c), geo.Vector(r) * w / 2, geo.Vector(u) * h / 2
        bm.faces.new([bm.verts.new(c + r * a + u * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    me = geo.bpy.data.meshes.new("vents")
    bm.to_mesh(me)
    bm.free()
    ob = geo.bpy.data.objects.new("vents", me)
    geo.bpy.context.collection.objects.link(ob)
    me.materials.append(m["void"])
    return ob


LABEL = (-62.0, 98.0, 74.0, 118.0)  # recess for the rating label: x0, x1, z0, z1 over the head's foot
CORDS = (0.0, 98.0, 40.0, 74.0)  # ends under the rule between the label's middle and right columns (M/04)
MAINS, VIDEO = (50.0, 55.0), (21.0, 55.0)  # x, z over the foot


def rear(m, arts):
    z, k = STAND, m["mon"]
    lab, cor = (LABEL[0], LABEL[1], z + LABEL[2], z + LABEL[3]), (CORDS[0], CORDS[1], z + CORDS[2], z + CORDS[3])
    up, _ = ribs_box(m, 262, 120, 274, z + 196, z + 314, 120)
    lo, xl = ribs_box(m, 306, 120, D - BOW, z + 40, z + 205, 130, (lab, cor))
    out = up + lo
    y1 = D - BOW
    # plain foot plate under the ribs, sloping in; its front end lies inside the shell (M/03 shows no gap there)
    p = [(92, z + 41), (y1 - 1, z + 41), (y1 - 2, z + 30), (y1 - 14, z + 8), (130, z + 6), (92, z + 9)]
    out.append(geo.prism("mfoot", p, "x", -152, 152, k, 2, 2))
    cut = [geo.box("s", (a[1] - a[0], 5 if a is lab else 34, a[3] - a[2]), ((a[0] + a[1]) / 2, y1 - 2 + 1, a[2]), None, 0) for a in (lab, cor)]
    for c in cut:
        geo.cut(lo[0], [c])
    x, zz = (lab[0] + lab[1]) / 2, (lab[2] + lab[3]) / 2
    out.append(cbm.plate(m, arts, "crt_label", 156, 42, (x, y1 - 3.4, zz - 1.0), (-1, 0, 0), (0, 0, 1)))
    # floor of the recess: two dark openings side by side, the cords' collars in them (M/04)
    for (x, h), r in ((MAINS, 7.6), (VIDEO, 5.4)):
        out.append(geo.face("cwell", geo.xz(geo.rrect(21.5, 20, 2, 1, x, z + h), y1 - 17.6), (0, 1, 0), m["void"]))
        ring = ports.circle(r, 12, x, z + h)
        out.append(geo.loft("collar", [geo.xz(ring, y1 - 17.6), geo.xz(ring, y1 - 9)], m["cord"], False, True))
        geo.shade(out[-1], math.radians(40))
    out.append(mark(m, arts, "hipot", 9, (23, y1 - 8.2, z + 20), (-1, 0, 0), (0, 0.4, 1)))
    cells = []
    f = y1 - 1.95
    for x in xl:
        for i in range(24):
            zc = z + 46 + 6.6 * i
            if zc > z + 198 or any(a - 3 < x < b + 3 and c - 3 < zc < d + 3 for a, b, c, d in (lab, cor)):
                continue
            if zc < z + 76 or abs(x) > 104:
                cells.append(((x, f, zc), (1, 0, 0), (0, 0, 1), 2.3, 3.2))
    for s in (-1, 1):
        for w, ya, yb, zt, n in ((262, 150, 262, z + 314, 20), (306, 190, 372, z + 205, 30)):
            for i in range(1, n):
                zc = zt - 8 - 5 * i + 3.9
                if zc < z + 46 and w == 306:
                    continue
                cells += [((s * (w / 2 - 1.95), y, zc), (0, 1, 0), (0, 0, 1), 16.0, 1.7) for y in range(ya + 8, yb, 20)]
    out.append(vents(m, cells))
    return out


def stand(m):
    """Tilt pedestal, an estimate: oblong foot, round neck."""
    k = m["mon"]

    def lp(w, d, r, z, cy=150):
        return geo.xy(geo.rrect(w, d, r, 6, 0, cy), z)

    foot = geo.loft("sfoot", [lp(230, 214, 60, 0), lp(236, 220, 62, 1.5), lp(236, 220, 62, 9), lp(228, 212, 60, 13), lp(168, 160, 60, 21), lp(150, 144, 60, 26), lp(146, 140, 60, 30)], k)
    geo.shade(foot, math.radians(40))
    saddle = geo.loft("ssaddle", [lp(158, 152, 60, 29), lp(178, 178, 62, 36), lp(190, 196, 62, 46)], k)
    return [foot, saddle, geo.loft("sgap", [lp(143, 137, 60, 27), lp(143, 137, 60, 34)], m["dark"], False, False)]


BADGE = {}  # where the badge lies on the sheet of prints, for bold_logo


def monitor(m, arts):
    BADGE["rect"] = arts["logo_crt"][0]
    glass, edge = geo.crt_face(GLASS_W + 12, GLASS_H + 12, TUBE_RADIUS, APEX, CZ, PICTURE, m["screen"], m["tube"], corner=2.0)
    return [*bezel(m, arts), *shell(m), *rear(m, arts), *stand(m), edge], glass


def bold_logo():
    """Far bake only, the near file is already written: the badge takes the print with thicker bars, or it comes out too pale."""
    import os

    x0, y0, x1, y1 = BADGE["rect"]
    ob = geo.bpy.data.objects["monitor"]
    me, uv = ob.data, ob.data.uv_layers["art"].data
    ink = next(i for i, q in enumerate(me.materials) if q.blend_method == "BLEND")
    old = next(n.image for n in me.materials[ink].node_tree.nodes if n.type == "TEX_IMAGE")
    me.materials.append(pl.material("logofar", "#ffffff", 0.5, tex=os.path.join(os.path.dirname(old.filepath), "pc_logo_far.png"), blend=True))
    for p in me.polygons:
        if p.material_index == ink and all(x0 - 1e-5 <= uv[i].uv.x <= x1 + 1e-5 and y0 - 1e-5 <= uv[i].uv.y <= y1 + 1e-5 for i in p.loop_indices):
            p.material_index = len(me.materials) - 1
            for i in p.loop_indices:
                uv[i].uv = ((uv[i].uv.x - x0) / (x1 - x0), (uv[i].uv.y - y0) / (y1 - y0))


def far(k):
    """Silhouette with few triangles; faces that meet another part are left out."""
    bold_logo()
    z = STAND
    zm, oz = z + H / 2, z + 325 - 149.3

    def lp(w, h, cz, y, r=4):
        pts = geo.rrect_n(w, h, r, 1, 4, 0, cz)
        return [geo.Vector((x, y(x, zz) if callable(y) else y, zz)) for x, zz in pts]

    def glass(x, zz):
        return geo.tube_y(x, zz, CZ, APEX, TUBE_RADIUS)

    loops = [lp(GLASS_W, GLASS_H, CZ, lambda x, q: glass(x, q) - 0.5), lp(314, 208, oz, lambda x, q: face(x))]
    loops += [lp(W, H, zm, lambda x, q: face(x) + 1), lp(W, H, zm, 46), lp(W - 12, H - 12, zm, 46)]
    p = [(46, z + 322), (138, z + 318), (170, z + 130), (150, z + 48), (122, z + 22), (88, z + 7), (46, z + 2)]
    out = [geo.loft("f", loops, k, False, False), geo.prism("f", p, "x", -W / 2 + 4, W / 2 - 4, k)]
    y1 = D - BOW
    low = [(88, z + 8), (y1 - 14, z + 8), (y1, z + 30), (y1, z + 205), (120, z + 205), (120, z + 60)]
    out += [geo.box("f", (262, 154, 118), (0, 197, z + 196), k, 0), geo.prism("f", low, "x", -153, 153, k)]
    for ob in out[1:]:
        trim(ob, (0, -1, 0))
    st = [(232, 216, 0), (232, 216, 9), (164, 156, 19.5), (146, 140, 26), (182, 180, 46)]
    rings = [geo.xy(geo.rrect(a, b, 60, 3, 0, 150), q) for a, b, q in st]
    out += [facing(geo.loft("f", rings[:4], k, False, False), (0, 150, 0)), facing(geo.loft("f", rings[3:], k, False, False), (0, 150, 60))]
    return out
