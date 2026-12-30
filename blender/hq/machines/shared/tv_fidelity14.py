"""Fidelity 14 inch colour television with eight programme keys (UK, early 1980s), for the home computers
that came with only an aerial lead. Knows nothing of the machine that borrows it.

  materials(a, decals)  its materials; `decals` is the path of the atlas that holds tv_fidelity14_art.pictures()
  television(m, arts, raster=RASTER) -> (parts, glass, aerial): x = 0 the middle, y = 0 the front frame, rear +y, z = 0 the desk.
                        `aerial` is (point, direction) of the aerial socket: the face a plug pushes against.
  coax_plug(m)          the plug for it, round its own origin, facing +y; its lead starts at PLUG_END
  mains(m, pts)         the captive mains lead from the rear of the set through pts
  far(m)                the plain version

`m` must also hold decal, plate, screen, tube; `arts` name -> (rect, width / height) of each picture and "h": name -> height in mm. Run commodore.swatch over the
parts with tv_fidelity14_art.SWATCH in the atlas: that folds the small plain parts into one draw.
Sizes are scaled from photos by a common camera fit, set by a 14 inch tube: SCALED, 3 percent. Table: spectrum/sources.md.
"""

import math

import geo
import pipeline as pl
from commodore import bowed
from machines.shared import tv_fidelity14_art as prints
from parts import mark, wide

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

W, TOP, SEAM = 344.0, 334.0, 49.0
YT, YB, ZK = 139.0, 188.0, 214.0  # the cabinet is YT deep at the top, YB below the kink at ZK
GZ, RASTER = 190.3, (285.0, 213.75)
# the picture tube: glass, its radius, depth of its middle. Solved from the edge of the glass in a straight and an
# oblique photo: radius 500 to 900 fits, 580 is usual for 14 in; the middle stands 16 mm out of the front frame.
GLASS, RADIUS, APEX = (286.0, 214.6), 580.0, -16.0
LEAN = math.degrees(math.atan2(15, 29))  # the control panel leans back at the top
PANEL = 37.6  # its height along the slope
AERIAL = ((-106.0, 187.0, 70.0), (0, 1, 0))
PLUG_END = 33.0
CORD = (128.0, 197.0, 13.0)
LEFT = (-1, 0, 0)
_BAKE = pl.bake_far


def finer(m, k):
    """The shared grain at 1/k of its size: this cabinet is moulded finer."""
    nt = m.node_tree
    for t in [n for n in nt.nodes if n.type == "TEX_IMAGE"]:
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (k, k, k)
        nt.links.new(t.inputs[0].links[0].from_socket, mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], t.inputs[0])
    return m


def materials(a, decals):
    g = {"grain": a}
    out = {n: pl.material(n, c, 0.55) for n, c in prints.SWATCH.items()} | {
        "tvcase": finer(pl.material("tvcase", "#2d2c2c", 0.5, normal=0.16, **g), 2.6),
        "tvbase": finer(pl.material("tvbase", "#30302f", 0.5, normal=0.14, **g), 2.6),
        "tvgloss": pl.material("tvgloss", "#0b0b0c", 0.24),
        "tvwindow": pl.material("tvwindow", "#0a0708", 0.3),
        "tvnickel": pl.material("tvnickel", "#c9c7c0", 0.3, 0.9),
    }
    # the stripes lie behind the smoked window: no gloss of their own, and darker, or the light bleaches them
    out["tvbars"] = pl.material("tvbars", "#a8a8a8", 0.6, tex=decals, blend=True)
    for n in ("tvwindow", "tvbars"):  # near black from everywhere, as in the photos
        out[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.06
    return out


def matte_far(ob, gloss=0.075, lift=0.03):
    """After pipeline.bake_far. Its one glossy material makes everything black look grey, window and knobs too.
    So nearly all gloss goes, and what it added to the plastic is put into the picture instead, but not into the
    black parts. The far version then has the tones of the near one."""
    import numpy as np

    for m in ob.data.materials:
        m.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = gloss
        for t in [n for n in m.node_tree.nodes if n.type == "TEX_IMAGE"]:
            px = np.empty(len(t.image.pixels), "f4")
            t.image.pixels.foreach_get(px)
            c = px.reshape(-1, 4)[:, :3]
            c = np.where(c < 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
            k = np.clip((c.max(1, keepdims=True) - 0.0045) / 0.0075, 0, 1)
            c = c + lift * k * k * (3 - 2 * k)
            px.reshape(-1, 4)[:, :3] = np.clip(np.where(c < 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055), 0, 1)
            t.image.pixels.foreach_set(px)
            t.image.save()
    return ob


def bake_far(highs, far, art_dir, size=2048, drop=None):
    """In place of pipeline.bake_far for a machine with this set: `pl.bake_far = tv.bake_far` in its far(). The metal of
    the hanging plug is left out, which would smear into a white patch on the rear, then matte_far. `drop(point,
    material name)` tells what else to leave out."""
    clean = []
    for o in highs:
        q = o.copy()
        q.data = o.data.copy()
        bpy.context.collection.objects.link(q)
        names = [k.name.removeprefix(o.name + ".") for k in q.data.materials]  # attach_ao puts the group's name in front
        bm = bmesh.new()
        bm.from_mesh(q.data)
        out = [f for f in bm.faces if names[f.material_index].startswith("tvnickel") or (drop and drop(o.matrix_basis @ f.calc_center_median(), names[f.material_index]))]
        print(f"[hq] far without {len(out)} faces of {o.name}")
        bmesh.ops.delete(bm, geom=out, context="FACES")
        bm.to_mesh(q.data)
        bm.free()
        clean.append(q)
        o.hide_render = True
    _BAKE(clean, far, art_dir, size)
    for q in clean:
        bpy.data.objects.remove(q)
    return matte_far(far)


def round_(x, z, r, n=12):
    """n points round (x, z) in the front plane."""
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def turned(name, rings, mat, x=0.0, z=0.0, n=12, cap0=False, cap1=True):
    """Turned part along y through (radius, y): only the ends one can see are closed."""
    return geo.loft(name, [geo.xz(round_(x, z, r, n), y) for r, y in rings], mat, cap0, cap1)


def flat(name, w, h, x, y, z, mat, right=(1, 0, 0), up=(0, 0, 1)):
    """Plain rectangle standing on (x, z), for what shows one face only."""
    return geo.decal(name, w, h, Vector((x, y, z)) + Vector(up) * h / 2, right, up, mat, (0, 0, 0, 0))


def cross_screw(m, x, z, y0, y, r, w, t):
    """Cross-head screw seen from the rear, its head at y."""
    p = [turned("screw", ((r, y0), (r, y - 0.4), (r - 0.4, y)), m["tvscrew"], x, z)]
    return p + [flat("cross", u, v, x, y + 0.1, z - v / 2, m["tvvoid"], LEFT) for u, v in ((w, t), (t, w))]


def outline(levels, y):
    """Loop in the front plane through (half width, z), from the bottom up; y may depend on z."""
    f = y if callable(y) else (lambda z: y)
    right = [Vector((w, f(z), z)) for w, z in levels]
    return right + [Vector((-p.x, p.y, p.z)) for p in reversed(right)]


def folded(ob, ring):
    """Close the open end `ring` of a loft (right side up, left side down) with one strip a level: the end is not flat."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    v = [min(bm.verts, key=lambda q, p=p: (q.co - p).length) for p in ring]
    n = len(v)
    for i in range(n // 2 - 1):
        f = bm.faces.new((v[i], v[i + 1], v[n - 2 - i], v[n - 1 - i]))
        f.material_index = 0
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    return ob


def flank(z):
    return YB if z <= ZK else YB + (YT - YB) * (z - ZK) / (TOP - ZK)


def leaning(parts):
    """From a drawing on the front plane (z = 0 the upper edge of the control panel) into the slope."""
    for o in parts:
        geo.move(o, (0, 0, SEAM), (-LEAN, 0, 0))
    return parts


def corner(w, z, cx, cz, r):
    """The wide shallow cut of an upper corner, right side: soft at the flank, sharp at the top."""
    p = Vector((w, z - cz))
    d = Vector((-cx, cz)).normalized() * r
    a, b = p - Vector((0, r)), p + d
    return [tuple(a), tuple(a / 4 + p / 2 + b / 4), tuple(b), (w - cx, z)]


def cabinet(m):
    def lv(i, w=W / 2, top=TOP, bottom=SEAM, cx=13.0, cz=5.0, r=3.0):
        h = w - i
        return [(h, bottom + i), (h, 120), (h, ZK), *corner(h, top - i, cx, cz, r)]

    face = lv(0, 166.2, 327.7, 53.4, 6.7, 2.2, 0.5)  # inner edge of the frame, then the dark groove and the second lip
    lip = lv(0, 164.9, 326.4, 54.5, 6.2, 2.0, 0.5)
    lip1 = lv(0, 163.4, 323.8, 56.5, 4.6, 1.2, 0.4)
    floor_ = lv(0, 160.4, 318.8, 62.6, 0.8, 0.5, 0.1)
    loops = [outline(floor_, 15.4), outline(floor_, 14), outline(lip1, 1.4), outline(lip, 0.7), outline(lip, 4.5), outline(face, 4.5), outline(face, 0),
             outline(lv(1.6), 0), outline(lv(0.4), 0.5), outline(lv(0), 1.6), outline(lv(0), flank), outline(lv(3.6), lambda z: flank(z) + 0.1), outline(lv(3.6), lambda z: flank(z) - 6), outline(lv(6.5), lambda z: flank(z) - 6)]  # fmt: skip
    p = [geo.loft("cab", loops, m["tvcase"], False, False)]
    p[0].data.materials.append(m["tvvoid"])  # the groove in the frame and the joint round the rear cover read as dark lines
    for f in p[0].data.polygons:
        ys = [p[0].data.vertices[v].co for v in f.vertices]
        if all(abs(v.y - 4.5) < 0.01 for v in ys) or all(abs(v.y - flank(v.z) + 6) < 0.01 for v in ys):
            f.material_index = 1
    # speaker field on the left flank: slots, black where the oval opening lies behind them
    tools, zs = [], [102.6 + i * 5.13 for i in range(23)]
    for z in zs:
        tools.append(geo.box("t", (4.0, 72.5, 2.8), (-W / 2, 138.3, z - 1.35), None, 0))
    shell = geo.box("spk", (2.4, 80, 122), (-W / 2 + 1.2, 138.3, 98), m["tvcase"], 0)
    geo.cut(p[0], [geo.box("t", (8, 79.6, 121.6), (-W / 2, 138.3, 98.2), None, 0)], m["tvcase"])
    geo.cut(shell, tools, m["tvcase"])  # shallow blind slots; dark only where the oval lies behind them
    p.append(shell)
    for z in zs:
        q = 1 - ((z - 159.5) / 42.5) ** 2
        if q > 0.02:
            h = 28.0 * q**0.36
            for a, b_ in ((-h, -0.9), (0.9, h)) if h > 4 else ():
                p.append(geo.decal("oval", b_ - a, 2.7, (-W / 2 + 1.94, 145 - (a + b_) / 2, z), (0, -1, 0), (0, 0, 1), m["tvvoid"], (0, 0, 0, 0)))
    # bezel floor with the hole for the tube
    floor = geo.box("floor", (322, 2, 258), (0, 15, 61.6), m["tvcase"], 0)
    geo.cut(floor, [geo.loft("t", [bowed(301, 239, 24, y, 186.6, 3, 4, 2) for y in (8, 24)], None)], m["tvcase"])
    p.append(floor)
    ring = [(301, 236, 25, 16.0, 4), (301, 236, 25, 0.5, 4), (300.2, 235.2, 24.6, -1.4, 4), (298.4, 233.4, 23.8, -2.2, 4), (296, 231, 22.6, -2.0, 4)]
    mask = [bowed(w, h, r, y, 188.2, b_, 9, 8) for w, h, r, y, b_ in ring]
    for w, h, r, back in ((279.6, 206.8, 14, -0.7), (278.4, 205.6, 13.5, 0.1), (278, 205.2, 13.4, 1.5)):  # the lip lies on the glass
        mask.append([Vector((q.x, geo.tube_y(q.x, q.z, GZ, APEX, RADIUS) + back, q.z)) for q in bowed(w, h, r, 0, GZ, 1.5, 9, 8)])
    p.append(geo.loft("mask", mask, m["tvgloss"], False, False))
    geo.shade(p[-1], math.radians(38))
    return p


# lower edge of the rear cover, right side: (half width, z) from the straight foot out to the flank
RIM_LOW = ((143.5, 6.0), (143.5, 11.0), (146.5, 11.0), (150.0, 13.8), (166.0, 17.9), (167.5, 19.6))
SLOTS = (-66.6, -54.4, -42.2, -30.0, -17.8, -5.5, 6.7, 18.9)
SQUARE = ((-1, -1), (1, -1), (1, 1), (-1, 1))
KNOB_Z = 30.6  # height of their level shafts
KNOBS = ((43.3, "VOLUME"), (70.1, "BRIGHTNESS"), (96.9, "CONTRAST"), (123.7, "COLOUR"))


def controls(m, arts):
    """Plinth with the leaning control panel."""
    c, s = math.cos(math.radians(LEAN)), math.sin(math.radians(LEAN))
    foot = (-PANEL * s, SEAM - PANEL * c)
    top = SEAM - 3.6  # a dark joint 3.6 mm high is left under the cabinet
    front = -3.6 * s / c
    # the underside rises toward the front; the flanks end higher than the middle, over a soft edge
    prof = [(front, top), foot, (foot[0] + 1.8, 11.5), (YB, 8.5), (YB, top)]
    side = [(front + 5.5, top - 1.0), (foot[0] + 5.5, foot[1] + 2.5), (foot[0] + 8.5, 15.2), (YB, 12.2), (YB, top - 1.0)]

    def rib(d, up, low):
        """Section d mm in from the flank."""
        q = [(a[0] + (b[0] - a[0]) * d / 8, a[1] + (b[1] - a[1]) * d / 8) for a, b in zip(side, prof, strict=True)]
        q[0], q[4] = (q[0][0], top - up), (YB, top - up)
        q[2], q[3] = (q[2][0], q[2][1] - low), (YB, q[3][1] - low)
        return q

    ribs = [(0, 1.0, 0), (0.35, 0.35, 0.8), (1.0, 0, 1.5), (3.0, 0, 1.5), (8, 0, 0)]
    body = geo.loft("plinth", [geo.yz(rib(*q), -W / 2 + q[0]) for q in ribs] + [geo.yz(rib(*q), W / 2 - q[0]) for q in reversed(ribs)], m["tvbase"])
    geo.cut(body, [geo.loft("t", [outline([(w + g, z - g) for (w, z), g in zip(RIM_LOW, (0.9, 0.9, 0.9, 0.9, 0.9, 0.9), strict=True)] + [(168.4, 60)], y) for y in (181.5, 190)], None)], m["tvvoid"])
    pan = geo.loft("pan", [geo.xy(geo.rrect(2 * w, 174, 2, 1, 0, 97), z) for w, z in ((143, 5.6), (146.5, 12))], m["tvbase"])
    dent = [geo.box("t", (w, 12, h), (x, 0, z - h), None, 0) for x, z, w, h in ((-115.2, -10.4, 64.4, 19.0), *((x, -10.4, 6.0, 19.2) for x in SLOTS), (147.9, -10.4, 5.2, 19.2))]
    dent += [geo.cylinder("t", 9.9, -8, 9, "y", None, (x, -20.6), 20) for x, _ in KNOBS]
    geo.cut(body, leaning(dent), m["tvsoft"])
    q = []
    # programme display: dark window set back, two keys, print
    q.append(flat("window", 64.4, 19, -115.2, 1.4, -29.4, m["tvwindow"]))
    q.append(mark(m, arts, "tv_logo", arts["h"]["tv_logo"], (-133.7, 1.32, -16.0)))
    q.append(mark({"decal": m["tvbars"]}, arts, "tv_bars", arts["h"]["tv_bars"], (-137.6, 1.32, -24.2)))
    q.append(mark(m, arts, "tv_sel", arts["h"]["tv_sel"], (-97.4, 1.32, -20.4)))
    for x in (-103.5, -91.6):
        q.append(flat("well", 5.4, 12.2, x, 1.2, -26.7, m["tvvoid"]))
        k = [geo.xz([(x + 0.3 + i * w / 2, -20.6 + j * h / 2) for i, j in SQUARE], y) for w, h, y in ((4.4, 11.4, 2), (4.4, 11.0, -0.2), (3.6, 7.6, -1.2))]
        q.append(geo.loft("key", k[::-1], m["tvblack"], True, False))
    q.append(wide(m, arts, "tv_made", 22.1, (-135.9, -0.06, -32.8)))
    for i, x in enumerate(SLOTS):
        q.append(flat("deep", 5.9, 19.1, x, 5.2, -29.55, m["tvvoid"]))
        q.append(geo.box("rail", (5.5, 1.0, 9.0), (x, 3.4, -19.9), m["tvblack"], 0))  # the key: a flat upper half, a step, the thicker lower half
        k = [geo.xz([(x + i * (2.7 - e / 2), -24.8 + j * (4.5 - e / 2)) for i, j in SQUARE], y) for e, y in ((0, 4.6), (0, 1.3), (0.7, 0.9))]
        q.append(geo.loft("rail", k[::-1], m["tvsoft"], True, False))
        if i == 0:
            q.append(geo.box("flag", (5.5, 1.6, 2.5), (x, 1.5, -20.6), m["tvred"], 0))
        q.append(mark(m, arts, f"tv_{i + 1}", 2.6, (x, -0.06, -6.6)))
    knobs = []
    for x, name in KNOBS:
        q.append(turned("wellring", ((9.86, 0.2), (9.86, 6)), m["tvvoid"], x, -20.6, 20))
        # the knob itself is level: only its well leans with the panel
        knobs.append(turned("knob", ((6.9, -5.0), (6.9, -9.0), (4.2, -14.2), (3.5, -14.4), (3.45, -24.3), (2.7, -25.2)), m["tvgloss"], x, KNOB_Z, 18))
        q.append(wide(m, arts, "tv_" + name, arts["tv_" + name][1] * 2.6, (x, -0.06, -6.7)))
    q.append(flat("deep", 5.1, 19.1, 147.9, 5.2, -29.55, m["tvvoid"]))
    wedge = [(5, -11.2), (0, -11.2), (-6.4, -14.4), (-7.0, -26.4), (-5.0, -30.4), (0, -28.0), (5, -26.0)]  # level above and below, face along the slope
    q.append(geo.prism("power", wedge, "x", 145.8, 150.0, m["tvblack"], 0.35, 1))
    q.append(wide(m, arts, "tv_POWER", 13.4, (148.2, -0.06, -6.7)))
    seam = geo.loft("seam", [geo.xy(geo.rrect(W - 2.4, YB - 6, 1, 1, 0, YB / 2), z) for z in (SEAM - 4.5, SEAM + 1.5)], m["tvvoid"])
    out = [body, pan, seam, *knobs, *leaning(q)]
    for x in (-131, 131):
        for y in (4, 176):
            out.append(geo.loft("foot", [geo.xy(round_(x, y, r, 16), z) for r, z in ((8.7, 0), (9.5, 0.8), (9.5, 6.4))], m["tvrubber"], True, False))
    return out


def programme_lamp(parts, at, group="monitor"):
    """`lamp_monitor` for a kit's "controls": the red mark in key 1, lit while the set is on and that programme is chosen (every photo
    with a red mark shows a running set, and only the chosen key has one). Gives the mark a dark lens; call it after `swatch`."""
    flag = next(o for o in parts if o.name.split(".")[0] == "flag")
    flag.data.materials.clear()
    flag.data.materials.append(pl.material("tvlens", "#4d1219", 0.35))
    flag.data.polygons.foreach_set("material_index", [0] * len(flag.data.polygons))
    p = leaning([geo.box("s", (1, 1, 1), (SLOTS[0], 0.7, -19.8), None, 0)])[0]  # the middle of its face
    v = sum((c.co for c in p.data.vertices), Vector()) / 8 + Vector(at)
    bpy.data.objects.remove(p)
    return {"lamp_monitor": {"of": group, "parts": [flag], "at": tuple(v), "on": "#ff2436"}}


# --- back cover ------------------------------------------------------------------

EDGE1, EDGE2 = (206.0, 309.5), (318.0, 262.8)  # lower rear edges of the two sloping tops (y, z)
A1 = math.degrees(math.atan2(17.5, 69))
A2 = math.degrees(math.atan2(41.7, 110))
UNDER = ((318.0, 128.7), math.degrees(math.atan2(22.4, 74)))  # rear edge and rise of the underside of the neck


def on_slope(parts, edge, angle):
    """From a flat drawing (y = 0 the lower edge, z = 0 the surface) onto a sloping top."""
    for o in parts:
        geo.move(o, (0, *edge), (-angle, 0, 0))
    return parts


def arc(w, z, r, up=True, n=4):
    """Rounded corner of a section, right side: the upper one ends at height z, the lower one starts there."""
    a = [math.pi / 2 * i / n for i in range(n + 1)]
    if up:
        return [(w - r + r * math.cos(t), z - r + r * math.sin(t)) for t in a]
    return [(w - r + r * math.sin(t), z + r - r * math.cos(t)) for t in a]


def mirrored(pts, y):
    right = [Vector((w, y(z) if callable(y) else y, z)) for w, z in pts]
    return right + [Vector((-v.x, v.y, v.z)) for v in reversed(right)]


def bend(p, edge, q, n=3):
    """Rings that round `edge` between p and q; without p and q themselves."""
    return [[a * (1 - t) ** 2 + e * 2 * t * (1 - t) + b * t * t for a, e, b in zip(p, edge, q, strict=True)] for t in (i / (n + 1) for i in range(1, n + 1))]


def toward(p, q, d):
    """From ring p, d mm toward ring q."""
    return [a + (b - a).normalized() * min(d, 0.45 * (b - a).length) for a, b in zip(p, q, strict=True)]


def back(z):
    """Depth of the cover's rear: foot strip, slope, upright face, slope; the folds are soft."""
    knots = ((-20, 185.4), (8, 196.0), (22, 201.3), (70, 244.0), (215.5, 244.0), (309.5, 206.0), (340, 193.7))

    def raw(q):
        for (z0, y0), (z1, y1) in zip(knots, knots[1:], strict=False):
            if q <= z1:
                return y0 + (y1 - y0) * (q - z0) / (z1 - z0)
        return knots[-1][1]

    return sum(raw(z + d) for d in (-4, -2, 0, 2, 4)) / 5


def grille(m, y0, y1, deep, up=1):
    """Row of 23 slots in the plane z = 0 that looks up (1) or down (-1): the tool for one recess, and the bars between the
    slots. Far fewer triangles than 23 cuts, the same look."""
    n, x0, step, w, h = 23, -62.4, 5.67, 2.8, y1 - y0
    span = (n - 1) * step + w
    tool = geo.box("t", (span, h, deep + 4), (x0 + (span - w) / 2, (y0 + y1) / 2, -deep if up > 0 else -4), None, 0)
    bars, b = [], (step - w) / 2
    for i in range(n - 1):
        x = x0 + (i + 0.5) * step
        bars.append(flat("bar", 2 * b, h, x, y0, 0, m["tvcase"], (up, 0, 0), (0, 1, 0)))
        bars += [flat("bar", h, deep, x + e * b, (y0 + y1) / 2, -deep if up > 0 else 0, m["tvvoid"], (0, e, 0)) for e in (-1, 1)]
    return tool, bars


def cover(m, arts):
    # flat rim inside the cabinet's edge, a small fillet, the raised body with soft edges
    zs = (22, 63, 70, 77, 208.5, 215.5, 222.5)
    foot = lambda z: flank(z) - 1.5  # noqa: E731
    body_w = lambda z, d=0.0: 137.5 - d + max(0.0, 70 - z) * 0.13  # noqa: E731
    rim = [*RIM_LOW, *((167.5, z) for z in zs)]
    rim += [(167.5, 319.5), *corner(167.5, 329.5, 12.5, 4.8, 3)]
    b_low = [(140.0, 6.0), (140.2, 11.0), (141.0, 12.5), (142.3, 14.2), (143.3, 16.4), (body_w(19.6), 19.6)]
    a = [(142.0, 6.0), (142.2, 11.0), (144.0, 12.0), (147.0, 14.2), (155.6, 17.0), (157.6, 19.6)] + [(157.6, z) for z in zs] + arc(157.6, 327.0, 5)
    b = b_low + [(body_w(z), z) for z in zs] + arc(137.5, 309.5, 6)
    c = [(w - 5, z) for w, z in b_low] + [(body_w(z, 5), z) for z in zs] + arc(132.5, 304.5, 2)
    ra, rb, rc = mirrored(a, foot), mirrored(b, back), mirrored(c, back)
    r0 = mirrored(rim, foot)
    out, wall0, wall1 = toward(ra, r0, 3), toward(ra, rb, 3), toward(rb, ra, 5)
    one = geo.loft("cover", [mirrored(rim, 100), r0, out, *bend(out, ra, wall0, 2), wall0, wall1, *bend(wall1, rb, rc), rc], m["tvcase"], True, False)
    folded(one, rc)
    p = [one]
    # aerial recess: the bulge is missing here, a shelf at z 52, open up to the neck; a deeper channel at its outer end
    x0, x1 = -111.5, -18.0
    geo.cut(one, [geo.prism("t", [(212.7, 52.4), (196, 8), (195, 5), (262, 5), (262, 52.4)], "x", x0 - 1, x1, None)], m["tvcase"])
    geo.cut(one, [geo.box("t", (x1 - x0, 82, 50), ((x0 + x1) / 2, 180 + 41, 52), None, 0)], m["tvcase"])
    geo.cut(one, [geo.prism("t", [(180, 102), (180, 46), (204, 23), (262, 23), (262, 102)], "x", -133, x0 + 0.5, None)], m["tvcase"])
    vents = []
    for i in range(42):  # those under a screw channel are shorter: they start below its round end
        x = -112.3 + i * 224.6 / 41
        y = -22.6 if min(abs(x + 93), abs(x - 92)) < 6.4 else -37.3
        vents.append(geo.box("t", (2.7, -2.3 - y, 8), (x, (y - 2.3) / 2, -4), None, 0))
    geo.cut(one, on_slope(vents, EDGE1, A1), m["tvvoid"])
    for x in (-93, 92):  # screws driven from the rear, each at the head of a channel with a level floor and a round end
        plan = [(x + 5, 140.5), *((x + 5 * math.cos(math.pi * i / 10), 176 + 5 * math.sin(math.pi * i / 10)) for i in range(11)), (x - 5, 140.5)]
        geo.cut(one, [geo.prism("t", plan, "z", 313.4, 340, None)], m["tvsoft"])
        p += cross_screw(m, x, 319.0, 142, 146, 3.6, 4.2, 0.9)
    geo.cut(one, [geo.box("t", (6.4, 12, 6.4), (-122.6, 242, 200), None, 0)], m["tvvoid"])
    geo.cut(one, [geo.cylinder("t", 4.0, 232, 260, "y", None, (-121.8, 121), 16)], m["tvvoid"])
    geo.shade(one, math.radians(33))
    # second step: the box over the neck of the tube
    a = [*arc(110.7, 106.3, 6, False), (111, 214.5), *arc(113, 304.5, 6)]
    b = [*arc(83.6, 128.7, 4, False), (83.6, 257), *arc(83.6, 262.8, 4)]
    c = [*arc(80.1, 132.2, 1, False), (80.1, 257), *arc(80.1, 259.3, 1)]
    wide_ = [*arc(114.2, 102.8, 6, False), (114.5, 214.5), *arc(116.5, 306, 6)]
    na, nb, nc = mirrored(a, back), mirrored(b, EDGE2[0]), mirrored(c, EDGE2[0])
    f0 = mirrored(wide_, lambda z: back(z) + 0.05)
    w0, w1 = toward(na, nb, 4), toward(nb, na, 3.6)
    two = geo.loft("neck", [mirrored(wide_, lambda z: back(z) - 6), f0, *bend(f0, na, w0, 2), w0, w1, *bend(w1, nb, nc), nc], m["tvcase"])
    rows = ((-106, -88.5), (-85.5, -68.0), (-65.0, -47.5), (-44.5, -26.5))
    for y0, y1 in rows:
        tool, bars = grille(m, y0, y1, 4)
        geo.cut(two, on_slope([tool], EDGE2, A2), m["tvvoid"])
        p += on_slope(bars, EDGE2, A2)
    geo.cut(two, [geo.box("t", (3.0, 16, 12), (x, EDGE2[0] - 2, EDGE2[1] - 5), None, 0) for x in (-10.6, 10.6)], m["tvvoid"])
    geo.cut(two, [geo.box("t", (87.4, 4, 51.4), (0.2, EDGE2[0] + 1, 161.7), None, 0)], m["tvcase"])
    geo.cut(two, [geo.box("t", (6.6, 12, 7.8), (-57, EDGE2[0], 247.8), None, 0)], m["tvvoid"])
    tool, bars = grille(m, -71, -23, 6, -1)
    for o in (tool, *bars):
        geo.move(o, (0, *UNDER[0]), (UNDER[1], 0, 0))
    geo.cut(two, [tool], m["tvvoid"])
    p += bars
    geo.shade(two, math.radians(33))
    p.append(two)
    p.append(geo.decal("sunk", 87.2, 51.2, (0.2, EDGE2[0] - 0.95, 187.4), LEFT, (0, 0, 1), m["tvgloss"], (0, 0, 0, 0)))
    p.append(mark(m, arts, "tv_warn", 51.0, (0.2, EDGE2[0] - 0.9, 187.4), LEFT))
    for x in (102, 0, -101.5):
        p += cross_screw(m, x, 15.5, 190, 201.8, 3.0, 3.8, 0.8)
    return p + niche(m, arts)


def niche(m, arts):
    """Aerial socket and tuning levers in the sunk field under the neck."""
    (x, y, z), _ = AERIAL
    p, y0 = [], 180.0

    for r, dz, k in ((7.0, 11, "tvvoid"), (6.6, 2, "tvsoft")):
        p.append(geo.face("hole", geo.xz(round_(x + 1.5, z + dz, r, 20), y0 + 0.12), (0, 1, 0), m[k]))
    p.append(turned("sleeve", ((5.1, y0), (5.1, y), (4.55, y), (4.55, y0 + 0.4)), m["tvnickel"], x, z, 16, False, False))
    p.append(geo.face("insul", geo.xz(round_(x, z, 4.6), y0 + 0.6), (0, 1, 0), m["tvtan"]))
    p.append(turned("contact", ((1.7, y0), (1.7, y - 1), (1.15, y - 1), (1.15, y0 + 1)), m["tvnickel"], x, z, 10, False, False))
    p += cross_screw(m, x + 1.8, z - 9.4, y0, y0 + 1.0, 3.6, 4.2, 0.9)
    p.append(mark(m, arts, "tv_ant", 11.0, (x + 14.4, y0 + 0.08, z + 6), LEFT))
    for cx in (-55.0, -67.8, -80.6):
        for d in (-2.4, 2.4):
            p.append(flat("slit", 0.7, 27, cx + d, 185.5, 52.17, m["tvvoid"], up=(0, 1, 0)))
        p.append(geo.box("lever", (3.6, 27, 0.5), (cx, 199, 52.0), m["tvblack"], 0))
        p.append(geo.loft("nub", [geo.xy(round_(cx, 187.5, r, 10), z) for r, z in ((1.9, 52), (1.9, 54.8), (1.3, 55.4))], m["tvblack"], False, True))
    lean = Vector((0, 16.7, 44.4)).normalized()
    f = lambda zz: 196 + (zz - 8) * 0.376 + 0.15  # noqa: E731
    p.append(mark(m, arts, "tv_tune", 12.8, (-63.3, f(37.2), 37.2), LEFT, lean))
    return p


def coax_plug(m):
    """Moulded aerial plug pushed home against a socket face at y = 0."""
    p = [turned("nose", ((4.45, 6.0), (4.45, -5.5)), m["tvnickel"], n=16)]
    p.append(turned("grip", ((5.8, 3.4), (6.4, 4.0), (6.4, 16.4), (5.8, 17.0)), m["tvblack"], cap0=True, cap1=False, n=16))
    p += [turned("rib", ((6.4, y), (6.9, y), (6.9, y + 1.2), (6.4, y + 1.2)), m["tvblack"], cap1=False, n=16) for y in (5.4, 8.0, 10.6, 13.2)]
    return [*p, turned("tail", ((5.8, 16.5), (5.4, 21), (3.0, PLUG_END)), m["tvblack"], n=16)]


def aerial_lead(m):
    """The set's own thin lead from its loop aerial: out of the cover, one turn, plug hanging free."""
    p = [geo.tube("loop", [(-121.8, 236, 121), (-122.4, 249, 119), (-127, 251.5, 112), (-134, 251.5, 94), (-132, 250.5, 74), (-121, 250, 64), (-108.5, 250, 71), (-105, 251, 86),
                           (-109.5, 253, 101), (-119, 255.5, 109), (-128.4, 256.6, 106.4), (-132.6, 255, 99.6), (-130.2, 252.8, 93.6), (-124.8, 252, 87.3)], 1.9, m["tvlead"], 7, 3)]  # fmt: skip
    q = coax_plug(m)
    for o in q:  # facing down to the left, its lead end up, as in the photo of the rear
        geo.move(o, (-104.6, 252.0, 64.0), (90, 0, 41))
    return p + q


def mains(m, pts):
    x, y, z = CORD
    p = [turned("grommet", ((4.6, y - 3), (4.6, y + 2.1), (4.1, y + 2.6)), m["tvblack"], x, z, 14)]
    return [*p, geo.tube("tvmains", [(x, y, z), (x, y + 10, z - 2), *pts], 3.3, m["tvlead"], 8, 5)]


def television(m, arts, raster=RASTER):
    """`raster` is the size of the lit picture in mm: the glass round it stays dark. The mask leaves 278 x 205 mm of it free."""
    glass, edge = geo.crt_face(*GLASS, RADIUS, APEX, GZ, raster, m["screen"], m["tube"], 11)
    p = [edge, *cabinet(m), *controls(m, arts), *cover(m, arts), *aerial_lead(m)]
    return p, glass, AERIAL


def far(m):
    for q in bpy.data.materials:  # called after the near export: bright metal would leave pale spots on the rear wall
        if "tvnickel" in q.name:
            q.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.004, 0.004, 0.004, 1)
    k = m["tvcase"]
    lv = [(W / 2, SEAM), (W / 2, ZK), (W / 2, TOP - 5), (W / 2 - 13, TOP)]
    side = [(W / 2, 12.2), *lv[1:]]  # from the joint in front straight down to the plinth's rear corner
    face = [(166.2, 53.4), (166.2, ZK), (166.2, 325.5), (159.5, 327.7)]
    edge = [(160.4, 62.6), (160.4, ZK), (160.4, 317.5), (159.0, 318.8)]
    inner = [(141, GZ - 106), (143, GZ), (141, GZ + 104), (139, GZ + 106)]
    rear = mirrored([(146, 8), (137.5, 70), (137.5, 215.5), (137.5, 309.5)], back)
    # first a rim behind the glass: without it one looks past its edge into the shell
    a = [outline([(w - 14, GZ + (z - GZ) * 0.88) for w, z in inner], 13), outline(inner, 12), outline([(w + 9, z + (z - GZ) * 0.12) for w, z in inner], -1),
         outline(edge, 14), outline(face, 0), outline(lv, 0), outline(side, flank), rear]  # fmt: skip
    c = [mirrored([(110, 106), (110, 214), (110, 304)], lambda z: back(z) - 3), mirrored([(83.6, 128.7), (83.6, 257), (83.6, 262.8)], EDGE2[0])]
    # the plinth with its leaning panel and cut lower corners, as in controls()
    ends = [(0, SEAM), (-11.3, 18.1), (-8.3, 15.2), (YB, 12.2)]
    mid = [(0, SEAM), (-16.8, 15.6), (-15.0, 11.5), (YB, 8.5)]
    foot = geo.loft("f", [geo.yz(q, x) for q, x in ((ends, -W / 2), (mid, 8 - W / 2), (mid, W / 2 - 8), (ends, W / 2))], m["tvbase"])
    bm = bmesh.new()
    bm.from_mesh(foot.data)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if len({round(abs(v.co.x)) for v in f.verts}) <= 2 and any(v.co.y > 180 for v in f.verts) and any(v.co.z > 40 for v in f.verts) and abs(f.normal.x) < 0.5], context="FACES")
    bm.to_mesh(foot.data)  # its top lies inside the cabinet
    bm.free()
    feet = [geo.loft("f", [geo.xy(geo.rrect(17, 17, 0, 1, x, 4), z) for z in (0, 12)], m["tvrubber"], False, False) for x in (-131, 131)]
    return [folded(geo.loft("f", a, k, False, False), rear), geo.loft("f", c, k, False), foot, *feet]


__all__ = ["AERIAL", "CORD", "bake_far", "matte_far", "PLUG_END", "RASTER", "aerial_lead", "coax_plug", "far", "mains", "materials", "television"]
