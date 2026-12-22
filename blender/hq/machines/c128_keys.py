"""Keyboard of the Commodore 128: 92 keys in six wells on a 19.05 mm grid.

Key frame: x across, y = -s with s the distance down the slope from the ridge; `c128_case.tilted`
puts it on the panel. Rows, wells and spans fitted to "Commodore-128.jpg" and a top view.
"""

import math

import geo
import pipeline as pl

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

U = 19.05
S0, S1 = 17.2, 46.5  # slope distance of the top row and of the number row
X = {"esc": -198.8, "help": -83.8, "arrows": 31.1, "f": 122.6, "main": -197.4, "pad": 122.1}
NUM = {"!1": "Blk\nOrng", '"2': "Wht\nBrn", "#3": "Red\nL Red", "$4": "Cyn\nD Gry", "%5": "Pur\nM Gry", "&6": "Grn\nL Grn",
       "'7": "Blu\nL Blu", "(8": "Yel\nL Gry", ")9": "Rvs\nOn", "0": "Rvs\nOff"}  # fmt: skip
SPACE = (X["main"] + 3.5 * U, X["main"] + 12.5 * U)


def key_list():
    """Each key: x, s (left and upper edge), w, h in mm, sculpt row, top and front legend, tone."""
    out = []

    def row(x, s, r, ents, tone="light"):
        for w, top, front, *h in ents:
            out.append({"x": x, "s": s, "w": w * U, "h": (h[0] if h else 1) * U, "row": r, "top": top, "front": front, "tone": tone})
            x += w * U

    row(X["esc"], S0, 0, [(1, t, None) for t in ("ESC", "TAB", "ALT", "CAPS\nLOCK")], "dark")
    row(X["help"], S0, 0, [(1, t, None) for t in ("HELP", "LINE\nFEED", "40/80\nDISPLAY", "NO\nSCROLL")], "dark")
    row(X["arrows"], S0, 0, [(1, t, None) for t in ("^u", "^d", "^l", "^r")], "dark")
    row(X["f"], S0, 0, [(1, f"F{i}", f"F{i + 1}") for i in (1, 3, 5, 7)], "dark")
    x, s = X["main"], S1
    row(x, s, 1, [(1, "^larr", None), *((1, "\n".join(k), v) for k, v in NUM.items()), (1, "+", "+"), (1, "-", "-"), (1, "£", "£"), (1, "CLR\nHOME", None), (1, "INST\nDEL", None)])
    row(x, s + U, 2, [(1.5, "CONTROL", None), *((1, c, c) for c in "QWERTYUIOP@*"), (1, "^uarr", "π"), (1.5, "RESTORE", None)])
    row(x, s + 2 * U, 3, [(1, "RUN\nSTOP", None), (1, "SHIFT\nLOCK", None), *((1, c, c) for c in "ASDFGHJKL"), (1, "(\n:", None), (1, ")\n;", None), (1, "=", None), (2, "RETURN", None)])
    row(x, s + 3 * U, 4, [(1, "C=", None), (1.5, "SHIFT", None), *((1, c, c) for c in "ZXCVBNM"), (1, "<\n,", None), (1, ">\n.", None), (1, "?\n/", None), (1.5, "SHIFT", None), (1, "CRSRv", None), (1, "CRSRh", None)])
    x = X["pad"]
    row(x, s, 1, [(1, c, None) for c in "789+"])
    row(x, s + U, 2, [(1, c, None) for c in "456-"])
    row(x, s + 2 * U, 3, [(1, "1", None), (1, "2", None), (1, "3", None), (1, "ENTER|", None, 2)])
    row(x, s + 3 * U, 4, [(2, "0", None), (1, ".", None)])
    return out


KH, SKIRT = 11.3, -3.6  # cap height and its skirt below the panel
TOPH, BACK = 12.2, 1.9  # depth of the top; it sits this far behind the middle


def top_size(k):
    return k["w"] - 6.4, k["h"] - U + TOPH


def front_size(k):
    return k["w"] - 1.0, 11.0


def caps(m, arts):
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for k, art in zip(key_list(), arts["keys"], strict=True):
        cx, cy = k["x"] + k["w"] / 2, -(k["s"] + k["h"] / 2)
        tw, th = top_size(k)
        bw, bh = k["w"] - 1.0, k["h"] - 1.0
        lift, tilt = (0.6, 0.6, 0.1, 0.0, 0.3)[k["row"]], math.tan(math.radians((4, 4, 1.5, -1, -4)[k["row"]]))
        z0, z1 = SKIRT, SKIRT + KH + lift
        dish = 1.15 if k["w"] < 1.2 * U else 0.8

        def ring(w, h, r, z, dy, d=0.0, top=True, cx=cx, cy=cy, tilt=tilt, tw=tw):
            out = []
            for px, py in geo.rrect(w, h, r, 2):
                zz = z + (py * tilt if top else 0) - d * (1 - min(1, (2 * px / tw) ** 2))
                out.append(Vector((cx + px, cy + dy + py, zz)))
            return out

        rings = [ring(bw - 0.3, bh - 0.3, 0.9, z0, 0, top=False), ring(tw + 1.3, th + 1.1, 2.3, z1 - 1.0, BACK, dish * 0.55),
                 ring(tw - 0.4, th - 0.5, 2.0, z1, BACK, dish),
                 ring(tw * 0.72, th - 1.8, 1.8, z1, BACK, dish), ring(tw * 0.36, th - 2.8, 1.2, z1, BACK, dish)]  # fmt: skip
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        n = len(vs[0])
        fw, _ = front_size(k)
        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            for j in range(n):
                q = (j + 1) % n
                f = bm.faces.new((a[j], a[q], b[q], b[j]))
                f.smooth = True
                if art["front"] and i == 0 and j == n - 1:
                    u0, v0, u1, v1 = art["front"]
                    za, zb = z0, z1 - 1.0
                    for lp in f.loops:
                        s, t = (lp.vert.co.x - cx) / fw + 0.5, min(1, max(0, (lp.vert.co.z - za) / (zb - za)))
                        lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)
                elif i >= 1:
                    top_uv(f, lay, art["top"], cx, cy + BACK, tw, th)
                else:
                    for lp in f.loops:
                        lp[lay].uv = art["blank"]
        f = bm.faces.new(vs[-1])
        f.smooth = True
        top_uv(f, lay, art["top"], cx, cy + BACK, tw, th)
    me = bpy.data.meshes.new("caps")
    bm.normal_update()
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(50))
    return ob


def top_uv(f, lay, rect, cx, cy, tw, th):
    u0, v0, u1, v1 = rect
    for lp in f.loops:
        s = min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1)
        t = min(max((lp.vert.co.y - cy) / th + 0.5, 0), 1)
        lp[lay].uv = (u0 + (u1 - u0) * s, v0 + (v1 - v0) * t)


def spacebar(m, blank):
    """Nine units wide: flat sloping front face, softly crowned top, ends that lean in."""
    x0, x1 = SPACE[0] + 0.5, SPACE[1] - 0.5
    yc = -(S1 + 4.5 * U)
    prof = [(-9.0, SKIRT), (-9.0, SKIRT + 2), (-4.4, 5.4), (-3.9, 6.1), (-3.0, 6.5), (0.4, 7.0), (3.4, 6.9), (6.0, 6.2), (6.7, 5.5), (9.0, SKIRT + 2), (9.0, SKIRT)]
    ends = [(x0, 1.3), (x0 + 0.3, 0.4), (x0 + 1.2, 0.0), (x1 - 1.2, 0.0), (x1 - 0.3, 0.4), (x1, 1.3)]
    rows = []
    for n, (x, i) in enumerate(ends):
        s = -1 if n < 3 else 1
        rows.append([Vector((x - s * max(0, z - SKIRT - 2) * 0.30, yc + y * (1 - i / 9), z - i * 0.5 * (z > 3))) for y, z in prof])
    ob = geo.loft("space", rows, m["key"])
    bm = bmesh.new()  # its underside would share the top's place in the planar AO map
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.5], context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    for d in pl.layer(ob.data, "art").data:
        d.uv = blank
    geo.shade(ob, math.radians(24))
    return ob


def frame(m):
    """Steel plate that carries the switches, seen dark between the keys, and its two screwed edges."""
    p = []
    for x0, x1, s0, s1 in ((-205, 205, 12, 146),):
        p.append(geo.box("plate", (x1 - x0, s1 - s0, 1.2), ((x0 + x1) / 2, -(s0 + s1) / 2, -9.2), m["dark"], 0))
        p.append(geo.box("kbpcb", (x1 - x0 - 6, s1 - s0 - 8, 1.6), ((x0 + x1) / 2, -(s0 + s1) / 2, -13.0), m["pcb"], 0))
    return p
