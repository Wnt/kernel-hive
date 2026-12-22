"""Connector bodies, screws and plugs of the Ultra 20. Faces come from ultra_ports_art.py.

Everything here faces the rear (+Y) at depth y; seen from behind, the art's left is +X.
"""

import math

import geo
import pipeline as pl


def ring(n, a=0.0):
    return [a + 2 * math.pi * i / n for i in range(n)]


def chamfer(cx, cz, w, h, top, low):
    """Eight-cornered outline with different corner cuts above and below."""
    x, z = w / 2, h / 2
    pts = [
        (-x + low, -z),
        (x - low, -z),
        (x, -z + low),
        (x, z - top),
        (x - top, z),
        (-x + top, z),
        (-x, z - top),
        (-x, -z + low),
    ]
    return [(cx + a, cz + b) for a, b in pts]


def grow(pts, d):
    """The outline moved outwards by d (convex, counter-clockwise)."""
    out, n = [], len(pts)
    for i, p in enumerate(pts):
        a, b = pts[i - 1], pts[(i + 1) % n]
        n1 = geo.Vector((p[1] - a[1], a[0] - p[0])).normalized()
        n2 = geo.Vector((b[1] - p[1], p[0] - b[0])).normalized()
        m = (n1 + n2) / max(1e-3, 1 + n1.dot(n2))
        out.append((p[0] + m.x * d, p[1] + m.y * d))
    return out


def plate(m, arts, name, pts, y, right=-1, box=None, mat="print"):
    """Flat outline in the front plane that carries a whole picture of the atlas."""
    rect = arts[name][0]
    ob = geo.loft(name, [geo.xz(pts, y)], m[mat], True, False)
    x0, x1, z0, z1 = box or (
        min(p[0] for p in pts),
        max(p[0] for p in pts),
        min(p[1] for p in pts),
        max(p[1] for p in pts),
    )
    if ob.data.polygons[0].normal.y * right > 0:
        ob.data.flip_normals()
    lay = pl.layer(ob.data, "art")
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        a, b = (c.x - x0) / (x1 - x0), (c.z - z0) / (z1 - z0)
        if right < 0:
            a = 1 - a
        lay.data[lp.index].uv = (rect[0] + (rect[2] - rect[0]) * a, rect[1] + (rect[3] - rect[1]) * b)
    return ob


def shell(m, pts, t, y0, y1, depth, mat="steel", lip=0.3):
    """Thin-walled socket: outline pts is the opening, t the wall, depth how far one sees in."""
    out = grow(pts, t)
    loops = [
        geo.xz(out, y0),
        geo.xz(out, y1 - lip),
        geo.xz(grow(out, -lip), y1),
        geo.xz(pts, y1),
        geo.xz(pts, y1 - depth),
    ]
    return geo.loft("shell", loops, m[mat], False, False)


def phillips(m, arts, x, z, y, r=3.6, tall=1.8):
    """Pan-head screw with its cross recess."""
    loops = [geo.xz([(x + q * math.cos(t), z + q * math.sin(t)) for t in ring(11)], y + d)
             for q, d in ((r, -0.6), (r, tall * 0.45), (r * 0.86, tall * 0.8), (r * 0.62, tall))]  # fmt: skip
    head = geo.loft("ph", loops, m["steel"], False, False)
    top = [(x + r * 0.62 * math.cos(t), z + r * 0.62 * math.sin(t)) for t in ring(11)]
    return [head, plate(m, arts, "cross", top, y + tall, box=(x - r * 0.62, x + r * 0.62, z - r * 0.62, z + r * 0.62))]


def rivet(m, x, z, y, r=2.9):
    """Blind rivet: a low dome with the hole its mandrel leaves."""
    loops = [geo.xz([(x + q * math.cos(t), z + q * math.sin(t)) for t in ring(10)], y + d)
             for q, d in ((r, -0.2), (r * 0.8, 0.8), (r * 0.36, 0.9))]  # fmt: skip
    hole = [(x + r * 0.36 * math.cos(t), z + r * 0.36 * math.sin(t)) for t in ring(10)]
    return [
        geo.loft("rv", loops, m["steel"], False, False),
        geo.loft("rh", [geo.xz(hole, y + 0.9)], m["dark"], True, False),
    ]


def standoff(m, x, z, y, tall=4.6):
    """Hexagonal jack nut with its thread."""
    hexa = [(x + 2.7 * math.cos(t), z + 2.7 * math.sin(t)) for t in ring(6, math.pi / 6)]
    hole = [(x + 1.3 * math.cos(t), z + 1.3 * math.sin(t)) for t in ring(10)]
    return [geo.prism("nut", hexa, "y", y - 0.5, y + tall, m["steel"]),
            geo.loft("nh", [geo.xz(hole, y + tall + 0.03)], m["dark"], True, False)]  # fmt: skip


def dvi(m, arts, x, z, y):
    """DVI-I socket: steel shell with its two cut corners up, white face, two jack nuts."""
    face = chamfer(x, z, 24.4, 7.2, 1.7, 0.7)
    out = [shell(m, face, 0.9, y - 0.5, y + 5.4, 1.4), plate(m, arts, "dvi", face, y + 4.1)]
    return [*out, *standoff(m, x - 16.4, z, y), *standoff(m, x + 16.4, z, y)]


def vga(m, arts, x, z, y):
    """HD-15 standing on its end in a stadium-shaped opening; the long side is towards -X."""
    slot = geo.rrect(9.6, 34.7, 4.75, 5, x, z)
    out = [geo.loft("vgab", [geo.xz(grow(slot, 0.5), y + 0.12), geo.xz(slot, y + 0.06)], m["galv"], False, False),
           geo.loft("vgah", [geo.xz(slot, y + 0.05)], m["dark"], True, False),
           geo.prism("vgap", geo.rrect(7.6, 32.4, 3.6, 4, x, z), "y", y - 0.5, y + 0.7, m["steel"])]  # fmt: skip
    a, b, w = 7.9, 6.9, 3.2
    face = [(x - w, z - a + 0.8), (x - w + 0.9, z - a), (x + w - 0.8, z - b), (x + w, z - b + 0.9),
            (x + w, z + b - 0.9), (x + w - 0.8, z + b), (x - w + 0.9, z + a), (x - w, z + a - 0.8)]  # fmt: skip
    face = [face[i] for i in (0, 1, 2, 3, 4, 5, 6, 7)]
    out += [
        shell(m, face, 0.8, y, y + 5.6, 1.0),
        plate(m, arts, "vga", face, y + 4.8, box=(x - 3.5, x + 3.5, z - 7.8, z + 7.8)),
    ]
    for s in (-1, 1):
        out += phillips(m, arts, x, z + s * 12.4, y + 0.7, 2.7, 1.7)
    return out


def usb(m, arts, x, z, y, white):
    face = chamfer(x, z, 5.1, 12.6, 0.3, 0.3)
    return [shell(m, face, 0.55, y - 0.5, y + 1.6, 3.2), plate(m, arts, "usbw" if white else "usbk", face, y - 1.5)]


def rj45(m, arts, x, z, y):
    face = chamfer(x, z, 12.0, 13.4, 0.3, 0.3)
    return [shell(m, face, 0.6, y - 0.5, y + 1.6, 3.6), plate(m, arts, "rj", face, y - 1.9)]


def svideo(m, arts, x, z, y):
    def c(r):
        return [(x + r * math.cos(t), z + r * math.sin(t)) for t in ring(24)]

    rim = [geo.xz(c(q), y + d) for q, d in ((6.4, -0.5), (6.4, 3.4), (6.0, 3.9), (5.2, 3.9), (4.8, 3.4), (4.8, 1.0))]
    return [geo.loft("svid", rim, m["steel"], False, False), plate(m, arts, "svid", c(4.8), y + 1.0)]


def inlet(m, x, z, y):
    """IEC 60320 C14 inlet: raised frame, deep well with two cut corners, three flat pins."""
    well = chamfer(x, z + 0.3, 25.0, 17.6, 1.6, 5.2)
    rim = chamfer(x, z, 31.2, 24.1, 0.8, 0.8)
    mid = chamfer(x, z + 0.2, 26.6, 19.2, 1.9, 5.6)
    loops = [geo.xz(rim, y - 1), geo.xz(rim, y + 2.6), geo.xz(grow(rim, -0.6), y + 3.2), geo.xz(mid, y + 3.2),
             geo.xz(well, y + 2.4), geo.xz(well, y - 11)]  # fmt: skip
    out = [geo.loft("iec", loops, m["black"], False, True)]
    for dx, dz, h in ((-7, 1.6, 4.0), (7, 1.6, 4.0), (0, -2.8, 4.6)):
        out.append(geo.box("pin", (1.9, 12, h), (x + dx, y - 5.2, z + dz - h / 2), m["steel"], 0.35, 1))
    return out


def mains_switch(m, arts, x, z, y):
    """Rocker in its frame, resting on I (the viewer's left, +X)."""
    hole, rim = chamfer(x, z, 16.2, 11.6, 0.3, 0.3), chamfer(x, z, 21.5, 14.8, 0.7, 0.7)
    loops = [
        geo.xz(rim, y - 1),
        geo.xz(rim, y + 1.6),
        geo.xz(grow(rim, -0.5), y + 2.1),
        geo.xz(hole, y + 2.1),
        geo.xz(hole, y - 3),
    ]
    prof = [(x - 7.8, y - 2), (x + 7.8, y - 2), (x + 7.8, y + 0.9), (x, y + 2.3), (x - 7.8, y + 5.0)]
    out = [geo.loft("sw", loops, m["black"], False, False)]
    rock = geo.loft("rock", [geo.xy(prof, z - 5.5), geo.xy(prof, z + 5.5)], m["black"])
    out.append(geo.bevel(rock, 0.4, 2, 20) or rock)
    for name, a, b in (("swi", (x + 7.8, y + 0.9), (x, y + 2.3)), ("swo", (x, y + 2.3), (x - 7.8, y + 5.0))):
        d = geo.Vector((b[0] - a[0], b[1] - a[1], 0))
        n = geo.Vector((-d.y, d.x, 0)).normalized()
        n = n if n.y > 0 else -n
        c = geo.Vector(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, z)) + n * 0.1
        out.append(geo.decal(name, 6, 6, c, d, (0, 0, 1), m["decal"], arts[name][0]))
    return out


# --- plugs, mating face at the origin, body towards +Y ---------------------------


def _oval(w, h, r, y, n=3, z=0.0):
    return geo.xz(geo.rrect(w, h, min(r, w / 2 - 0.05, h / 2 - 0.05), n, 0, z), y)


def usb_plug(m, arts, cord=2.2, mat="cable"):
    """The moulded plug of the Type 7 keyboard, read off photographs of one."""
    prof = [(14.4, 6.6, 1.4, 1.2), (15.6, 7.8, 1.8, 2.0), (15.9, 8.1, 1.8, 6), (15.9, 8.1, 1.8, 22), (13.6, 7.6, 2.2, 28),
            (8.6, 6.6, 2.6, 34), (6.4, 5.8, 2.6, 38), (cord * 2.5, cord * 2.5, 2.6, 41), (cord * 2.1, cord * 2.1, 2.6, 47)]  # fmt: skip
    body = geo.loft("uplug", [_oval(*p) for p in prof], m[mat])
    out = [body, geo.box("ushell", (12, 9, 4.5), (0, -2.6, -2.25), m["steel"], 0.3, 1)]
    for s in (1, -1):
        out.append(geo.decal("grip", 12, 22, (0, 13.2, s * 4.12), (s, 0, 0), (0, -1, 0), m["decal"], arts["grip"][0]))
    return out


def dvi_plug(m, cord=4.0, mat="cable"):
    """DVI cable plug. Mating size from the DVI standard; the grip's shape is ESTIMATED."""
    prof = [(38.6, 13.6, 2.2, 5.6), (40.0, 15.2, 2.6, 6.8), (40.0, 15.2, 2.6, 22), (34.0, 14.4, 4.0, 30), (18.0, 12.4, 5.0, 38),
            (12.6, 11.4, 5.6, 43), (cord * 2.6, cord * 2.6, 5.0, 46), (cord * 2.2, cord * 2.2, 4.2, 60)]  # fmt: skip
    out = [geo.loft("dplug", [_oval(*p) for p in prof], m[mat])]
    out.append(geo.prism("dshell", chamfer(0, 0, 26.6, 9.4, 1.9, 0.9), "y", 0.6, 6, m["steel"]))
    for s in (-1, 1):
        out.append(geo.cylinder("thumb", 3.3, 21, 36, "y", m[mat], (s * 16.4, 0), 12))
    return out


def fan_grille(m, x0, z0, st, y, hole=6.2, r=0.9):
    """Square-punched guard, twelve by twelve with the corner cells left solid."""
    bm = geo.bmesh.new()
    hub = geo.rrect(hole, hole, r, 1)
    for i in range(12):
        for j in range(12):
            cx, cz, h = x0 + st * (i + 0.5), z0 + st * (j + 0.5), st / 2
            solid = i in (0, 11) and j in (0, 1, 10, 11)
            corner = {(a, b): bm.verts.new((cx + a * h, y, cz + b * h)) for a in (-1, 1) for b in (-1, 1)}
            sq = [corner[c] for c in ((1, -1), (1, 1), (-1, 1), (-1, -1))]
            if solid:
                bm.faces.new(sq)
                continue
            inner = [bm.verts.new((cx + p[0], y, cz + p[1])) for p in hub]
            deep = [bm.verts.new((cx + p[0], y - 1.2, cz + p[1])) for p in hub]
            for k in range(4):  # hub runs in pairs: the two ends of each corner's cut
                a, b, c = inner[2 * k], inner[2 * k + 1], inner[(2 * k + 2) % 8]
                bm.faces.new((sq[k], b, a))
                bm.faces.new((sq[k], sq[(k + 1) % 4], c, b))
            for k in range(8):
                n = (k + 1) % 8
                bm.faces.new((inner[k], inner[n], deep[n], deep[k]))
    geo.bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.02)
    return geo._link("grille", bm, m["galv"])
