"""Full-travel keyboards: sculpted, dished keycaps with real printed legends."""

import math

import art
import geo
import pipeline as pl

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
except ImportError:
    bmesh = bpy = Matrix = Vector = None

U = 19.05


class Key:
    """x, y: top-left corner in key units-mm (y grows toward the typist). `notch` = (width, height, corner) makes an L of
    the w x h box, e.g. (4.8, 19.05, "bl") for an ISO Return."""

    def __init__(self, x, y, w=U, h=U, items=(), tone="a", row=2, dish=0.9, notch=None):
        self.notch = notch
        self.x, self.y, self.w, self.h = x, y, w, h
        self.items, self.tone, self.row, self.dish = items, tone, row, dish


def row(x, y, spec, **kw):
    """spec: list of (width_u, items[, tone]); returns keys and the end x."""
    keys = []
    for ent in spec:
        w, items = ent[0] * U, ent[1]
        if items is not None:
            opts = dict(kw)
            if len(ent) > 2:
                opts["tone"] = ent[2]
            keys.append(Key(x, y, w, U, items, **opts))
        x += w
    return keys, x


def legends(keys, path, ink, spec, top, ppm=7.6, size=(2048, 1024)):
    """Art stage: every keytop into one atlas. Blank tops share a white texel."""
    rects = []
    at = art.Atlas(*size, bg=(255, 255, 255, 255), pad=3)
    blank = at.add(art.Image.new("RGB", (12, 12), (255, 255, 255)))
    mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
    for k in keys:
        tw, th = k.w - top[0], k.h - top[1]
        rects.append(at.add(art.keytop(tw, th, k.items, ink, spec, ppm)) if k.items else mid)
    at.im.convert("RGB").save(path)
    return {"white": mid, "rects": rects}


def assign(keys, made):
    """Blender stage: hand each key the atlas rect `legends` gave it."""
    for k, r in zip(keys, made["rects"], strict=True):
        k.rect = r


def caps(name, keys, mats, white, top=(6.2, 4.4), height=9.0, back=0.8, sculpt=None, r_top=1.6, fine=False, seg=3, skirt=True, plain=False):
    """All caps as one object. `plain` leaves out two of the rings, about a third of the triangles, for keys never seen close. `skirt=False` leaves out the step at the foot, for keys sunk in a well. `fine` shades the dish by its formula, not by its few faces. `top` = how much narrower the top is than the pitch."""
    sculpt = sculpt or {0: (1.0, 6), 1: (0.9, 6), 2: (0.2, 2), 3: (0.0, -2), 4: (0.3, -6)}
    bm = bmesh.new()
    dished = []
    lay = bm.loops.layers.uv.new("art")
    tones = list(mats)
    for k in keys:
        cx, cy = k.x + k.w / 2, -(k.y + k.h / 2)
        tw, th = k.w - top[0], k.h - top[1]
        dz, tilt = sculpt.get(k.row, (0, 0))
        zt = height + dz

        def ring(w, h, r, z, dy=0.0, dish=0.0, tilt=tilt, tw=tw, cx=cx, cy=cy):
            t = math.tan(math.radians(tilt))
            out = []
            for px, py in geo.ell(w, h, k.notch, r, seg) if k.notch else geo.rrect(w, h, r, seg):
                zz = z - dish * (1 - (2 * px / tw) ** 2) + (py * t if dish or z > 4 else 0)
                out.append(Vector((cx + px, cy + dy + py, zz)))
            return out

        rings = [
            ring(k.w - 0.9, k.h - 0.9, 0.7, 0.0),
            ring(k.w - 1.1, k.h - 1.1, 0.8, 2.0, 0.05),
            ring(tw + 1.0, th + 1.0, r_top + 0.3, zt - 0.9, back),
            ring(tw + 0.2, th + 0.2, r_top, zt - 0.2, back),
            ring(tw - 0.7, th - 0.7, r_top, zt, back, 0.02),
            ring(tw * 0.8, th - 1.6, r_top, zt, back, k.dish),
            ring(tw * 0.42, th - 2.4, r_top * 0.6, zt, back, k.dish),
        ]
        if k.notch:  # its middle is no rectangle: the dish keeps to the outline instead
            rings[5:] = [ring(tw - 1.6, th - 1.6, r_top, zt, back, k.dish), ring(tw - 3.4, th - 3.4, r_top * 0.6, zt, back, k.dish)]
        if plain:
            del rings[4], rings[1]
        elif not skirt:
            del rings[1]
        top_ring = len(rings) - 3
        vs = [[bm.verts.new(p) for p in r] for r in rings]
        slope = math.tan(math.radians(tilt))
        for ring_vs in vs[top_ring + 1 :] if k.dish else ():
            dished += [(v, (-8 * k.dish * (v.co.x - cx) / tw**2, -slope, 1)) for v in ring_vs]
        for v in vs[top_ring]:
            dished.append((v, (-5 * k.dish * (v.co.x - cx) / tw**2, -slope, 1)))
        n = len(vs[0])
        faces = []
        for i, (a, b) in enumerate(zip(vs, vs[1:], strict=False)):
            for j in range(n):
                q = (j + 1) % n
                faces.append((bm.faces.new((a[j], a[q], b[q], b[j])), i >= top_ring - 2))
        faces.append((bm.faces.new(vs[-1]), True))
        u0, v0, u1, v1 = k.rect
        for f, is_top in faces:
            f.material_index = tones.index(k.tone)
            f.smooth = True
            for lp in f.loops:
                if is_top:
                    a = min(max((lp.vert.co.x - cx) / tw + 0.5, 0), 1)
                    b = min(max((lp.vert.co.y - cy - back) / th + 0.5, 0), 1)
                    lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)
                else:
                    lp[lay].uv = white[:2]
    me = bpy.data.meshes.new(name)
    bm.normal_update()
    bm.verts.index_update()
    dished = {v.index: n for v, n in dished}
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    for t in tones:
        me.materials.append(mats[t])
    geo.shade(ob, math.radians(50))
    if fine:
        nor = [Vector(c.vector) for c in me.corner_normals]
        for p in me.polygons:
            if all(v in dished for v in p.vertices):
                for li in p.loop_indices:
                    nor[li] = Vector(dished[me.loops[li].vertex_index]).normalized()
        me.normals_split_custom_set(nor)
    return ob


def well(keys, z0, z1, grow=1.0, r=1.2):
    """Cutter around a rectangular block of keys."""
    x0, x1 = min(k.x for k in keys) - grow, max(k.x + k.w for k in keys) + grow
    y0, y1 = min(k.y for k in keys) - grow, max(k.y + k.h for k in keys) + grow
    pts = geo.rrect(x1 - x0, y1 - y0, r, 2, (x0 + x1) / 2, -(y0 + y1) / 2)
    return geo.prism("well", pts, "z", z0, z1, None)


def tilt_onto(ob, angle, y, z):
    """Lay an object built on the flat z=0 key plane onto the sloped case top."""
    ob.data.transform(Matrix.Translation(Vector((0, y, z))) @ Matrix.Rotation(math.radians(angle), 4, "X"))
    return ob


__all__ = ["Key", "U", "assign", "caps", "legends", "pl", "row", "tilt_onto", "well"]
