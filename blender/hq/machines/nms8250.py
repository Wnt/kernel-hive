"""Philips NMS 8250 (MSX2) with its keyboard, a Philips CM8833 monitor and the Philips MSX mouse,
for the stations msx2 and symbos. Desk set: computer, monitor on top of it, keyboard, mouse,
RGB lead, keyboard lead, mouse lead, two mains cords. Every size and its source is in
nms8250.sources.md; the case is in nms8250_case.py, connectors and leads in nms8250_rear.py,
keyboard and mouse in nms8250_keys.py, the monitor in philips_cm8833.py, prints in *_art.py.

How the case opens:
  1. five screws come out of the rear flange and two from the tongues under the rear half (they
     stay in the model with the cover).
  2. panel_cover, one bent sheet of top, sides and rear flange with the frames of the cartridge
     slots, slides back, 350 mm: the tongues under the case do not let it go straight up.
The plastic front with drive, buttons and strip, the plated chassis with its full-height sides,
the bar over the drives and the slot guides, and the black connector panel stay. The room for
the boards is bay "computer", up to the bar.
"""

import math

import geo
import pipeline as pl
from commodore import swatch
from machines import nms8250_art as prints
from machines import nms8250_case as case
from machines import nms8250_keys as kb
from machines import nms8250_live as live
from machines import nms8250_rear as rear
from machines import paint, place
from machines import philips_cm8833 as cm

try:
    import bmesh
    import bpy
    from mathutils import Matrix, Vector
    from mathutils.bvhtree import BVHTree
except ImportError:
    bmesh = bpy = Matrix = Vector = BVHTree = None

AT_PC, AT_KB, AT_MOUSE = (0, -165, 10), (-14, -392, 1.2), (252, -376, 0.6)
AT_MON = (0, -156, AT_PC[2] + case.H + 1.6)


def art(a):
    return prints.artwork(a, kb.key_list(), kb.top)


def materials(a):
    atlas = f"{a}/nms8250_prints.png"
    m = {n: pl.material(n, c, 0.5) for n, c in {**prints.SWATCH, **prints.GLOSS}.items()}
    m |= {
        "front": pl.material("front", "#67676b", 0.42, 0.35, grain=a, normal=0.06),
        "cover": pl.material("cover", "#55565b", 0.5, 0.25, grain=a, normal=0.08),
        "cab": pl.material("cab", "#d9d6cc", 0.52, grain=a, normal=0.14),
        "steel": pl.material("steel", "#bfbfbb", 0.36, 0.85),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/nms8250_keys.png", grain=a, normal=0.08),
        "screen": pl.material("screen", "#3a3d40", 0.12),
        "tube": pl.material("tube", "#3a3d40", 0.12),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=atlas, blend=True),
        "prints": pl.material("prints", "#ffffff", 0.5, tex=atlas),
        "matt": pl.material("matt", "#0d0d0f", 0.95),
        "gloss": pl.material("gloss", "#ffffff", 0.12, tex=atlas),
    }
    m["prints"]["flat"], m["gloss"]["flat"] = m["plate"]["flat"], m["stripblack"]["flat"]
    m["key"]["flat"] = pl.srgb("#8f8d84")[:3]
    return m


def seen(parts):
    """Drops what faces down, which nobody sees on a desk: more of the map for the rest."""
    for ob in parts:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.normal_update()
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.normal.z < -0.95], context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
    return parts


def unseen(parts, glass=None):
    """Drops the faces nobody can see from any side while these parts stand alone: ends inside sockets, backs against other parts.
    A face stays if one ray from it, on either side, gets out. Prints do not hide anything."""
    turn = math.pi * (3 - math.sqrt(5))
    ways = []
    for i in range(160):
        z = 1 - (2 * i + 1) / 160
        ways.append(Vector((math.sqrt(1 - z * z) * math.cos(turn * i), math.sqrt(1 - z * z) * math.sin(turn * i), z)))
    co, tri, src = [], [], []
    own = len(parts)
    kept = ("fill_well", "flap")  # seen when a flap is open
    parts = [*parts, *([glass] if glass else [])]
    for k, ob in enumerate(parts):
        ob.data.calc_loop_triangles()
        n = len(co)
        co += [ob.matrix_world @ v.co for v in ob.data.vertices]
        for t in ob.data.loop_triangles:
            tri.append(tuple(n + v for v in t.vertices))
            src.append((k, t.polygon_index))
    solid = [t for t, (k, _) in zip(tri, src, strict=True) if not parts[k].name.startswith("d_")]
    tree = BVHTree.FromPolygons(co, solid)
    open_ = set()
    for t, key in zip(tri, src, strict=True):
        if key in open_:
            continue
        a, b, c = (co[i] for i in t)
        nrm = (b - a).cross(c - a)
        if nrm.length < 1e-9 or parts[key[0]].name.startswith(("d_", *kept)):
            open_.add(key)
            continue
        nrm.normalize()
        for u, v in ((1 / 3, 1 / 3), (0.9, 0.05), (0.05, 0.9), (0.05, 0.05), (0.48, 0.48), (0.48, 0.04), (0.04, 0.48)):
            q = a + (b - a) * u + (c - a) * v
            if any(tree.ray_cast(q + nrm * (0.02 if w.dot(nrm) > 0 else -0.02), w)[0] is None for w in ways):
                open_.add(key)
                break
    parts = parts[:own]
    for k, ob in enumerate(parts):
        gone = {i for i in range(len(ob.data.polygons)) if (k, i) not in open_}
        if gone:
            bm = bmesh.new()
            bm.from_mesh(ob.data)
            bm.faces.ensure_lookup_table()
            bmesh.ops.delete(bm, geom=[bm.faces[i] for i in gone], context="FACES")
            bm.to_mesh(ob.data)
            bm.free()
    for ob in [ob for ob in parts if not len(ob.data.polygons)]:
        parts.remove(ob)
        bpy.data.objects.remove(ob)
    return parts


def build(a, arts):
    m = materials(a)
    p = arts["p"]
    top = case.cover(m, p)
    rest = [*case.front(m, p), *case.tray(m, p), *rear.panel(m, p), *case.fills(m)]
    keys = [*kb.case(m, p), kb.keycaps(m, arts), kb.filler(m, arts["blank"]["d"])]
    mouse = kb.mouse(m, p)
    mon, glass = cm.monitor(m, p)
    for parts, at in ((top, AT_PC), (rest, AT_PC), (keys, AT_KB), (mouse, AT_MOUSE), (mon, AT_MON), ([glass], AT_MON)):
        place(parts, at)
    leads = rear.leads(m, AT_PC, AT_MON, AT_KB, AT_MOUSE)
    bpy.context.view_layer.update()
    top, rest, keys, mouse, mon, leads = (
        unseen(q, glass if q is mon else None) for q in (top, rest, keys, mouse, mon, leads)
    )
    uv = p["swatch"]
    for parts in (top, rest, keys, mouse, mon, leads):
        swatch(parts, {n: uv[n] for n in prints.GLOSS}, m["gloss"])
        swatch(parts, {n: uv[n] for n in prints.SWATCH}, m["prints"])

    def far():
        # the leads stay out of the far version, and what they plug into must show: out of the bake's way
        if "cables" in bpy.data.objects:
            bpy.data.objects["cables"].data.transform(Matrix.Translation((0, 0, -9000)))
        return seen(
            [
                *place(case.far(m), AT_PC),
                *place(kb.far(m), AT_KB),
                *place(kb.far_mouse(m), AT_MOUSE),
                *place(cm.far(m), AT_MON),
            ]
        )

    x, y, z = AT_PC
    return {
        "groups": {"computer": rest, "keyboard": keys, "monitor": mon, "mouse": mouse, "cables": leads},
        "glass": glass, "ground": paint(m["front"]), "far": far, "far_size": 2048, "noao": ("cables",),
        "ao_size": {"keyboard": (2048, 1024), "computer": (2048, 2048), "monitor": (2048, 2048), "mouse": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {"panel_cover": {"of": "computer", "parts": top, "pivot": (x, y + case.D, z + 60), "move": (0, 350, 0), "order": 1}},
        "controls": live.controls(rest, keys, mon, AT_PC),
        "bays": {"computer": ((x - 180, y + 36, z + 6), (x + 172, y + 316, z + 67))},
    }  # fmt: skip


from machines.nms8250_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "geo", "open_art", "open_kit"]
