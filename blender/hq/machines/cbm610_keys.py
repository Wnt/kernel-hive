"""CBM 610 keyboard: 94 caps with a dished top, a sloping front with the graphics print, and their openings in the deck.
Flat frame of the deck: x as in cbm610_case, y = -distance down the slope from the rear edge of the F key opening."""

import math

import geo
import keyboard as kb
from machines import cbm610_case as case

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

U = 19.05
X0, XA, XO, XP = -187.0, 23.4, 111.9, 112.1  # left edge of the F, arrow, operator and pad blocks
V0 = 0.5  # top edge of the F row
V1 = 32.15  # top edge of the ESC row
TOP = (12.6, 11.4)  # cap top of a single key
Z0, Z1 = -4.0, 10.6  # foot and edge of the top, over the deck

# legend, width in units, front graphic; a leading "~" is a dark cap
ROWS = [
    ("X", V1, 0, [("~ESC", 1, ""), ("!\n1", 1, "left4"), ("@\n2", 1, "lower4"), ("#\n3", 1, "top1"), ("$\n4", 1, "bot1"), ("%\n5", 1, "left1"),
                  ("up\n6", 1, "right1"), ("&\n7", 1, "qul"), ("*\n8", 1, "qll"), ("(\n9", 1, "qdiag"), (")\n0", 1, "qlr"), ("–", 1, "qur"),
                  ("+\n=", 1, "triUL"), ("£\nleft", 1, "triUR"), ("~INS\nDEL", 1, "")]),
    ("X", V1 + U, 0, [("~TAB", 1.5, ""), *((c, 1, g) for c, g in zip("QWERTYUIOP[]", "disc ring h1 h2 v1 v2 aSE aSW cTL cTR cBL cBR".split(), strict=True))]),
    ("X", V1 + 2 * U, 0.25, [("~SHIFT\nLOCK", 1.5, ""), *((c, 1, g) for c, g in zip("ASDFGHJKL", "spade heart h1b h2b v1b v2b aNE aNW x".split(), strict=True)),
                             (":\n;", 1, "chkL"), ("”\n,", 1, "chkD"), ("π", 1, "chk")]),
    ("X", V1 + 3 * U, 0.25, [("~SHIFT", 2, ""), *((c, 1, g) for c, g in zip("ZXCVBNM", "diam club h hh v vv dn".split(), strict=True)),
                             ("<\n,", 1, "up"), (">\n.", 1, ""), ("?\n/", 1, ""), ("~SHIFT", 1.5, ""), ("~C=", 1, "")]),
    ("X", V1 + 4 * U, 1.5, [("~CTRL", 1.5, ""), ("space", 9, "")]),
    ("X", V0, 0, [(f"~F{i}", 1, "") for i in range(1, 11)]),
    ("A", V0, 0, [("down", 1, ""), ("up", 1, ""), ("left", 1, ""), ("right", 1, "")]),
    ("O", V0, 0, [("~CLR\nHOME", 1, ""), ("~OFF\nRVS", 1, ""), ("~NORM\nGRAPH", 1, ""), ("~RUN\nSTOP", 1, "")]),
    ("P", V1, 0, [("?", 1, "top1"), ("CE", 1, "upper"), ("*", 1, "lower2"), ("/", 1, "bot1")]),
    ("P", V1 + U, 0, [("7", 1, "left1"), ("8", 1, "left3"), ("9", 1, "right2"), ("–", 1, "right1")]),
    ("P", V1 + 2 * U, 0, [("4", 1, "teeU"), ("5", 1, "teeD"), ("6", 1, "teeL"), ("+", 1, "teeR")]),
    ("P", V1 + 3 * U, 0, [("1", 1, "cSE"), ("2", 1, "cSW"), ("3", 1, "plus")]),
    ("P", V1 + 4 * U, -0.5, [("0", 1.5, "cNE"), (".", 1, "cNW"), ("00", 1, "")]),
]  # fmt: skip
SCULPT = {0: (0.8, 5), 1: (0.9, 5), 2: (0.2, 1), 3: (0.0, -3), 4: (0.2, -6), 5: (0.6, -8)}  # lift, tilt of the top by row


def key_list():
    out = []
    left = {"X": X0, "A": XA, "O": XO, "P": XP}
    for block, v, u0, spec in ROWS:
        x = left[block] + u0 * U
        row = 0 if v == V0 else round((v - V1) / U) + 1
        for text, w, g in spec:
            k = {"x": x, "v": v, "w": w * U, "h": U, "text": text.lstrip("~"), "dark": text[0] == "~", "front": g, "row": row, "kind": ""}
            if k["text"] == "space":
                k["kind"], k["text"] = "space", ""
            out.append(k)
            x += w * U
    out.append({"x": X0 + 13.5 * U, "v": V1 + U, "w": 1.25 * U, "h": 2 * U, "text": "RETURN", "dark": True, "front": "", "row": 2, "kind": "return"})
    out.append({"x": XP + 3 * U, "v": V1 + 3 * U, "w": U, "h": 2 * U, "text": "ENTER", "dark": False, "front": "", "row": 5, "kind": "enter"})
    return out


def top_size(k):
    return k["w"] - U + TOP[0], k["h"] - U + TOP[1] - (3.0 if k["kind"] == "space" else 0)


def wells():
    g = 0.5

    def rect(x0, x1, v0, v1):
        return [(x0 - g, -v1 - g), (x1 + g, -v1 - g), (x1 + g, -v0 + g), (x0 - g, -v0 + g)]

    a, q = V1, X0
    main = [(q - g, -a + g), (q - g, -a - 2 * U - g), (q + 0.25 * U - g, -a - 2 * U - g), (q + 0.25 * U - g, -a - 4 * U - g), (q + 1.5 * U - g, -a - 4 * U - g),
            (q + 1.5 * U - g, -a - 5 * U - g), (q + 12 * U + g, -a - 5 * U - g), (q + 12 * U + g, -a - 4 * U - g), (q + 14.75 * U + g, -a - 4 * U - g),
            (q + 14.75 * U + g, -a - U - g), (q + 15 * U + g, -a - U - g), (q + 15 * U + g, -a + g)]  # fmt: skip
    p = XP
    pad = [(p - g, -a + g), (p - g, -a - 4 * U + g), (p - 0.5 * U - g, -a - 4 * U + g), (p - 0.5 * U - g, -a - 5 * U - g), (p + 4 * U + g, -a - 5 * U - g), (p + 4 * U + g, -a + g)]
    return [main, pad, rect(X0, X0 + 10 * U, V0, V0 + U), rect(XA, XA + 4 * U, V0, V0 + U), rect(XO, XO + 4 * U, V0, V0 + U)]


def fillet(pts, seg):
    """Polygon with round corners: pts = (x, y, r), counter-clockwise."""
    out = []
    n = len(pts)
    for i, (x, y, r) in enumerate(pts):
        p, a, b = Vector((x, y)), Vector(pts[i - 1][:2]), Vector(pts[(i + 1) % n][:2])
        u, v = (a - p).normalized(), (b - p).normalized()
        c = p + (u + v) * r
        for j in range(seg + 1):
            t = math.pi / 2 * j / seg
            out.append(c - v * r * math.cos(t) * 1.0 - u * r * math.sin(t))
    return [(q.x, q.y) for q in out]


def outline(k, side, back, front, r, seg=3):
    """Outline of a cap with its sides drawn in; round the key's own top left corner, y down the deck negative."""
    w, h = k["w"], k["h"]
    if k["kind"] == "return":
        q = 0.25 * U  # the lower half is narrower on the left
        pts = [(q + side, -h + front, r), (w - side, -h + front, r), (w - side, -back, r), (side, -back, r), (side, -U + front, min(r, 2.3)), (q + side, -U + front, min(r, 2.3))]
        c = fillet(pts, seg)
        return c
    return geo.rrect(w - 2 * side, h - back - front, r, seg, w / 2, -(h + back - front) / 2)


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    dished = {}
    for k, rect in zip(key_list(), arts["keys"], strict=True):
        lift, tilt = SCULPT[k["row"]]
        zt = Z1 + lift
        slope = math.tan(math.radians(tilt))
        tw, th = top_size(k)
        s = (U - TOP[0]) / 2
        space = k["kind"] == "space"
        back, front = 1.9, U - TOP[1] - 1.9 + (3.0 if space else 0)
        cy = -(k["h"] + back - front) / 2
        dish = 0.0 if space else 1.0
        r = 1.6 if space else 3.7

        def ring(ds, df, db, rad, z, bowl=0.0, top=False, k=k, slope=slope, cy=cy):
            out = []
            for x, y in outline(k, ds, db, df, rad):
                a, b = (x - k["w"] / 2), (y - cy)
                e = min(1.0, (2 * abs(a) / tw) ** 2 * 0.55 + (2 * abs(b) / th) ** 2 * 0.45) if bowl else 0
                out.append(bm.verts.new((k["x"] + x, -k["v"] + y, z + (b * slope if top else 0) - bowl * (1 - e))))
            return out

        rings = [ring(0.45, 0.45, 0.45, 1.1, Z0), ring(s - 1.0, front - 1.0, back - 0.7, r, zt - 1.5, 0, True),
                 ring(s - 0.25, front - 0.25, back - 0.2, r, zt - 0.25, 0, True), ring(s + 0.35, front + 0.35, back + 0.35, r, zt, 0.0, True),
                 ring(s + 2.4, front + 2.4, back + 2.4, r * 0.75, zt, dish, True)]  # fmt: skip
        if not space and k["kind"] != "return":
            rings.append(ring(s + 3.8, front + 3.8, back + 3.8, r * 0.3, zt, dish, True))
        n = len(rings[0])
        faces = []
        for i, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
            faces += [(bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])), i >= 2) for j in range(n)]
        faces.append((bm.faces.new(rings[-1]), True))
        for ri, rg in enumerate(rings[3:]):
            for v in rg:
                a, b = v.co.x - k["x"] - k["w"] / 2, v.co.y + k["v"] - cy
                f = dish * (0.6 if ri == 0 else 1)
                dished[v] = Vector((-f * 4.4 * a / tw**2 * tw / 13, -slope - f * 3.6 * b / th**2 * th / 13, 1)).normalized()
        u0, v0, u1, v1 = rect or (*arts["blank"][k["dark"]], *arts["blank"][k["dark"]])
        side = arts["side"][k["dark"]]
        for f, is_top in faces:
            f.smooth = True
            for lp in f.loops:
                a = (lp.vert.co.x - k["x"] - k["w"] / 2) / tw + 0.5
                b = (lp.vert.co.y + k["v"] - cy) / th + 0.5
                lp[lay].uv = (u0 + (u1 - u0) * min(max(a, 0), 1), v0 + (v1 - v0) * min(max(b, 0), 1)) if is_top else side
    bm.normal_update()
    bm.verts.index_update()
    nors = {v.index: n for v, n in dished.items()}
    me = bpy.data.meshes.new("caps")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(50))
    nor = [Vector(c.vector) for c in me.corner_normals]
    for p in me.polygons:
        if all(v in nors for v in p.vertices):
            for li in p.loop_indices:
                nor[li] = nors[me.loops[li].vertex_index]
    me.normals_split_custom_set(nor)
    return ob


def prints(m, arts):
    """White graphics on the sloping fronts."""
    out = []
    for k in key_list():
        if not k["front"]:
            continue
        lift, tilt = SCULPT[k["row"]]
        front = U - TOP[1] - 1.9
        slope = math.tan(math.radians(tilt))
        # the front runs from (0.45 in, Z0 up) to (front - 1 in, zt - 1.5 up)
        z1 = Z1 + lift - 1.5 - slope * (TOP[1] / 2 + 1)
        a, b = Vector((0, -k["h"] + 0.45, Z0)), Vector((0, -k["h"] + front - 1.0, z1))
        up = (b - a).normalized()
        nor = Vector((0, -up.z, up.y))
        c = a + (b - a) * 0.68 + nor * 0.09 + Vector((k["x"] + k["w"] / 2, -k["v"], 0))
        out.append(geo.decal("front", 3.6, 3.0, c, (1, 0, 0), up, m["decal"], arts["g_" + k["front"]][0]))
    return out


def keyboard(m, arts):
    parts = [caps(m, arts), *prints(m, arts)]
    parts.append(geo.box("keyplate_steel", (382, 134, 1.2), (0, -64, -8.4), m["void"], 0))
    parts.append(geo.box("fill_keywell", (379, 130, 0.8), (0, -64, -6.2), m["void"], 0))
    return [case.on_deck(p) for p in parts]


__all__ = ["kb", "key_list", "keyboard", "top_size", "wells"]
