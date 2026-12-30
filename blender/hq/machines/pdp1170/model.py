"""DEC PDP-11/70 in its two racks as shown at the Living Computer Museum, with a VT100 on a table.
World frame: floor z = 0 (not a desk top), middle of the two racks x = 0, front -Y, millimetres.
Left rack: name board, blank, TU56 DECtape, two RL02, two blanks. Right rack (processor): name board,
open bay, RL02, 5.25 in blank, operator's console, two black covers. VT100: the finished machine
`vt100`, imported and only moved. Sizes and photos: sources.md.

How it comes apart:
1. panel_cover: the two black covers on the processor drawer pull straight forward, 200 mm.
2. panel_console: the console moulding with its panel and switches, forward 200 mm (screws from behind).
3. panel_blank_low, panel_blank_mid (left rack), panel_blank_top, panel_blank_cpu: snap off forward, 200 mm.
4. panel_door_left, panel_door_right: rear doors, hinged at the viewer's left seen from the front, 100 deg.
5. panel_end_left, panel_end_right: lift 25 mm off their hooks, then away sideways; shown as 300 mm sideways.
6. panel_top_left, panel_top_right: raised covers over the roof openings, up 150 mm.
The VT100 keeps its own panels (door, top, keyboard top)."""

import geo
import pipeline as pl
from commodore import swatch
from machines import merge, paint, place
from machines.pdp1170 import art as pdp1170_art
from machines.vt100 import model as vt100
from machines.pdp1170 import front as pf
from machines.pdp1170 import rack as pr
from machines.pdp1170_racks import live

DESK = (-720.0, -960.0)  # middle of the table on the floor
SPOT = (DESK[0], DESK[1] + 40, pr.TABLE[2])  # where the VT100's own desk frame lands


def art(a):
    out = pdp1170_art.artwork(a)
    out["vt100"] = vt100.art(a)
    return out


def materials(a):
    g = {"grain": a}
    m = {
        "black": pl.material("black", "#18181a", 0.72, normal=0.45, **g),
        "cream": pl.material("cream", "#d3cdbe", 0.55, normal=0.7, **g),
        "paint": pl.material("paint", "#ffffff", 0.45, tex=f"{a}/pdp1170_paint.png"),  # gloss held down below
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/pdp1170_decals.png", blend=True),
        "steel": pl.material("steel", "#b9b7b0", 0.35, 0.9),
        "void": pl.material("void", "#040404", 1.0),
    }
    m["paint"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1
    m["black"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.2  # else a lamp in front greys the sheets
    for name, c in pdp1170_art.PLAIN.items():
        if name not in m:
            m[name] = pl.material("p_" + name, "#%02x%02x%02x" % c, 0.4)
    m["table"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.1
    return m


def ground(a):
    """Prints lying on the paint atlas: note the atlas colour behind each as "ground" for the far bake.
    The shared bake knows one flat colour a material, white for the atlas, and does not replace this layer."""
    import bpy
    import numpy as np
    from mathutils.geometry import barycentric_transform

    img = bpy.data.images.load(f"{a}/pdp1170_paint.png", check_existing=True)
    w, h = img.size
    px = np.empty(w * h * 4, "f4")
    img.pixels.foreach_get(px)
    px = px.reshape(h, w, 4)
    root, sc = bpy.data.objects["machine"], bpy.context.scene
    size = root.scale[:]
    root.scale = (1, 1, 1)  # millimetres while measuring
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()

    def colour(hit, i, at):
        me = hit.data
        mat = me.materials[me.polygons[i].material_index]
        if "paint" not in mat.name.split("."):
            return mat["flat"][:3]
        lay, p, best = me.uv_layers["art"].data, hit.matrix_world.inverted() @ at, None
        ids = list(me.polygons[i].loop_indices)
        for j in range(1, len(ids) - 1):
            tri = (ids[0], ids[j], ids[j + 1])
            v = [me.vertices[me.loops[k].vertex_index].co for k in tri]
            q = barycentric_transform(p, *v, (1, 0, 0), (0, 1, 0), (0, 0, 1))
            if best is None or min(q) > best[0]:
                best = (min(q), [sum(q[n] * lay[tri[n]].uv[c] for n in range(3)) for c in (0, 1)])
        u, v = (min(max(c, 0), 0.9999) for c in best[1])
        c = px[int(v * h), int(u * w), :3]
        return [x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in map(float, c)]

    for ob in [o for o in root.children if o.name.split(".")[0] in ("racks", "console", "table", "tray_rl0", "tray_rl1", "tray_rl2")]:
        me = ob.data
        blend = {i for i, x in enumerate(me.materials) if x.blend_method == "BLEND"}
        col = me.color_attributes.new("ground", "FLOAT_COLOR", "CORNER")
        for f in me.polygons:
            if f.material_index not in blend:
                continue
            at, n, tint = ob.matrix_world @ f.center, f.normal, None
            for _ in range(4):
                ok, at, _n, i, hit, _m = sc.ray_cast(dg, at - n * 0.02, -n, distance=12)
                if not ok:
                    break
                if hit.data.materials[hit.data.polygons[i].material_index].blend_method != "BLEND":
                    tint = colour(hit, i, at)
                    break
            for li in f.loop_indices:
                col.data[li].color = (*(tint or (0.2, 0.21, 0.21)), 1)  # nothing behind: a grille, light comes through
    root.scale = size
    bpy.context.view_layer.update()


RL02 = ((1, 21), (0, 18), (0, 12))  # rack and lowest rack unit of disk drives 0, 1 and 2
SLOT = (52, 427, 3.2)  # far version: the row of openings in the pull as one line, left, right, height


def slots():
    """Before the far bake (the near version is already written): the 3 mm openings in the pulls are finer than
    its pixels and lie at the end of its rays, so they came out as broken dashes. They go behind the pull, whose
    floor comes 3 mm nearer, and the long middle one becomes an even strip that only the far slot face sees."""
    import bpy

    root = bpy.data.objects["machine"]
    size = root.scale[:]
    root.scale = (1, 1, 1)
    bpy.context.view_layer.update()
    f, dark = pr.FACE, pl.material("far_slot", "#4a4844", 1.0)
    for unit, (i, k) in enumerate(RL02):
        ob = next(o for o in root.children if o.name.split(".")[0] == f"tray_rl{unit}")
        me, mw = ob.data, ob.matrix_world.copy()
        back = mw.inverted()
        me.materials.append(dark)
        void = {n for n, x in enumerate(me.materials) if "void" in x.name.split(".")}
        at = [mw @ v.co for v in me.vertices]
        x0, z0 = pr.LEFT[i] + (pr.PITCH - pf.W) / 2, pr.RACK0 + k * pf.U + 0.6 + pf.TEN
        mid = x0 + 238
        long = set()
        for q in me.polygons:
            if q.material_index in void and all(abs(at[v].x - mid) < 76 and abs(at[v].y - f + 15.4) < 0.6 and -198 < at[v].z - z0 < -188 for v in q.vertices):
                q.material_index = len(me.materials) - 1
                long |= set(q.vertices)
        assert len(long) >= 8, "disk drive slot not found"
        for n, p in enumerate(at):
            if n in long:
                p.x = x0 + (SLOT[0] - 3 if p.x < mid else SLOT[1] + 3)
                p.y = f - (55 if p.y < f - 15.4 else 54.5)
                p.z = z0 - 194 + (3 if p.z > z0 - 193 else -3)
            elif x0 + 20 < p.x < x0 + 458 and -232 < p.z - z0 < -188:
                if f - 15.9 < p.y < f - 14.9:
                    p.y = f + 6
                elif f - 14.1 < p.y < f - 12.3:
                    p.y -= 3
        for v, p in zip(me.vertices, at, strict=True):
            v.co = back @ p
        me.update()
    root.scale = size
    bpy.context.view_layer.update()


def terminal(a, arts):
    """The finished VT100, moved onto the table, with near-identical materials merged."""
    kit = vt100.build(a, arts)
    parts = [o for g in kit["groups"].values() for o in g] + [o for d in kit["panels"].values() for o in d["parts"]]
    mats = {s.name: s for o in parts for s in o.data.materials}
    for old, new in (("pop", "case"), ("matt", "void"), ("rubber", "dark"), ("step", "dark")):
        merge([o for o in parts if o not in kit["groups"]["cables"]], [(mats[old], mats[new])])
    merge(kit["groups"]["cables"], [(mats["matt"], mats["rubber"])])
    place([*parts, kit["glass"]], SPOT)
    for d in kit["panels"].values():
        d["pivot"] = tuple(p + q for p, q in zip(d["pivot"], SPOT, strict=True))
    kit["bays"] = {n: tuple(tuple(p + q for p, q in zip(c, SPOT, strict=True)) for c in b) for n, b in kit["bays"].items()}
    return kit


def units(m, arts):
    """Everything in and round the two racks by name, in place; the opened version (pdp1170_racks/inside.py) sorts the
    same objects its own way. Returns (units, roof covers, rear doors, end panels)."""

    def rack(i, k, parts):
        """Place a unit whose lower edge is k rack units up in rack i."""
        return place(parts, (pr.LEFT[i] + (pr.PITCH - pf.W) / 2, pr.FACE, pr.RACK0 + k * pf.U + 0.6))

    ten, five = 6 * pf.U - 1.2, 3 * pf.U - 1.2
    out = {
        "blank_low": rack(0, 0, pf.blank(m, ten)), "blank_mid": rack(0, 6, pf.blank(m, ten)),
        "blank_top": rack(0, 30, pf.blank(m, ten)), "blank_cpu": rack(1, 18, pf.blank(m, five)),
        "cover": rack(1, 0, pf.cover(m)), "console": rack(1, 12, pf.console(m, arts)),
        "rl02_2": live.drive(m, arts["plain"], 2, rack(0, 12, pf.rl02(m, arts, 2, badge=False))),
        "rl02_1": live.drive(m, arts["plain"], 1, rack(0, 18, pf.rl02(m, arts, 1))),
        "tu56": rack(0, 24, pf.tu56(m, arts)), "rl02_0": live.drive(m, arts["plain"], 0, rack(1, 21, pf.rl02(m, arts, 0))), "frame": live.bays(m, arts["plain"]),
    }  # fmt: skip
    lids, doors = [], []
    for i, x0 in enumerate(pr.LEFT):
        out["frame"] += pr.frame(m, x0, i == 1)
        fixed, lid = pr.roof(m, arts, x0, i == 1)
        out["frame"] += fixed
        lids.append(lid)
        doors.append(pr.rear_door(m, arts, x0))
        out["frame"] += place(pf.masthead(m, arts, i == 1), (x0 + (pr.PITCH - 502) / 2, pr.FACE - 18, 1709))
    # dark strip closing the slit between the racks, all but the top, where the photo shows light through it
    out["frame"].append(geo.box("joint", (11.6, 3, pr.TOP - 130), (0, -300, 34), m["black"], 0))
    ends = [pr.end_panel(m, s) for s in (-1, 1)]
    out["loops"] = pr.loops(m)
    return out, lids, doors, ends


def build(a, arts, desk_set=True):
    """`desk_set` False leaves the VT100 out: pdp1170_racks/model.py."""
    vt = terminal(a, arts["vt100"]) if desk_set else {"groups": {}, "panels": {}, "bays": {}, "ao_size": {}, "planar": {}}
    m = materials(a)
    unit, lids, doors, ends = units(m, arts)
    low, midb, topb, cpub = (unit.pop(n) for n in ("blank_low", "blank_mid", "blank_top", "blank_cpu"))
    covers, console = unit.pop("cover"), unit.pop("console")
    body = [o for obs in unit.values() for o in obs]
    u, v = pf.U, m["void"]
    # black behind the fronts, but for the places of the two drives in the left rack
    for x0, z0, z1 in ((pr.LEFT[0], 96, 621), (pr.LEFT[0], 1157, 1680), (pr.LEFT[1], 96, 1010)):
        body.append(geo.box("fill_core", (400, 600, z1 - z0), (x0 + pr.PITCH / 2, 0, z0), v, 0))
    desk = place(pr.table(m), (*DESK, 0))

    own = [*body, *low, *midb, *topb, *cpub, *covers, *console, *(o for g in (*lids, *doors, *ends) for o in g)]
    uv = {"p_" + n: c for n, c in arts["plain"].items()}
    swatch(own, uv, m["paint"])
    # the table keeps a paint without a picture: the paint atlas is far from square, and Blender packs a shade map by the shape of
    # the picture on the part, so that the table's lay in half its width

    def far():
        ground(a)
        slots()
        c = m["cream"]
        out = []
        t = pr.TOP

        def slab(x0, x1, y0, y1, z0, z1):
            out.append(geo.box("f", (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), c, 0))

        r0, f, w = pr.RACK0, pr.FACE, pf.W
        for i, x0 in enumerate(pr.LEFT):
            a0, a1 = x0 + 6, x0 + pr.PITCH - 6
            if i == 0:
                slab(a0, a1, f - 1, pr.REAR + 21, 30, t)
            else:
                slab(a0, a1, f - 1, pr.REAR + 21, 30, pr.BAY)
                slab(a0, a0 + 34, f - 1, pr.REAR, pr.BAY, pr.RACK1)
                slab(a1 - 34, a1, f - 1, pr.REAR, pr.BAY, pr.RACK1)
                slab(a0, a1, pr.REAR, pr.REAR + 21, pr.BAY, pr.RACK1)
                slab(a0, a1, f - 1, pr.REAR + 21, pr.RACK1, t)
            slab(x0 + 9.5, x0 + pr.PITCH - 9.5, f - 28, f, 1709, 1807)
            slab(x0 + pr.PITCH / 2 - 178, x0 + pr.PITCH / 2 + 178, -266, 346, t, t + 14)
            p = x0 + (pr.PITCH - w) / 2
            units = ((0, 12, 18), (12, 24, 40), (24, 30, 21), (30, 36, 18)) if i == 0 else ((0, 12, 46), (18, 21, 18), (21, 27, 40))
            for k0, k1, d in units:
                slab(p, p + w, f - d, f, r0 + k0 * u, r0 + k1 * u)
            if i == 1:
                z = r0 + 12 * u
                prof = [(f, z), (f - 16, z), (f - 19, z + 22), (f - 64, z + 40), (f - 38, z + 266), (f, z + 266)]
                out.append(geo.prism("f", prof, "x", p, p + w, c))
            for s in (-1, 1):  # one block for the front and the rear leveller
                slab(x0 + pr.PITCH / 2 + s * 190 - 18, x0 + pr.PITCH / 2 + s * 190 + 18, f + 16, pr.REAR - 42, 0, 30)
        for i, k in RL02:  # a line of its own for the openings in each pull
            p, z = pr.LEFT[i] + (pr.PITCH - w) / 2, r0 + k * u + 0.6 + pf.TEN - 194
            out.append(geo.face("f", [geo.Vector((p + x, f - 41.5, z + v)) for x, v in ((SLOT[0], -SLOT[2] / 2), (SLOT[1], -SLOT[2] / 2), (SLOT[1], SLOT[2] / 2), (SLOT[0], SLOT[2] / 2))], (0, -1, 0), c))
        for s in (-1, 1):
            lo, hi = sorted((s * (pr.PITCH - 2), s * (pr.PITCH + 1 + pr.END)))
            slab(lo, hi, -385, pr.REAR, 34, t + 1)
        for o in pr.table({"table": c}, False):
            for q in (o,):
                out.append(q)
                geo.move(q, (*DESK, 0))
        x0, z = pr.LEFT[0] + (pr.PITCH - w) / 2, r0 + 24 * u + pf.TEN + 0.6
        for x in (180, 410):  # reels
            out.append(geo.cylinder("f", 52, f - 31, f - 20, "y", c, (x0 + x, z - 194), 16))
        for x in (117.6, 345.6):  # tape heads
            slab(x0 + x - 13.5, x0 + x + 13.5, f - 37, f - 20, z - 131, z - 80)
        out.append(geo.cylinder("f", 128, t - 172, t - 144, "z", c, (pr.PITCH / 2, 40), 16))  # fan
        return [*out, *place(vt["far"](), SPOT)] if desk_set else out

    x = pr.LEFT[1]
    slide = {"axis": (1, 0, 0), "deg": 0, "move": (0, -200, 0)}
    panels = {
        "panel_cover": {"of": "racks", "parts": covers, "pivot": (260, -390, 356), **slide, "order": 1},
        "panel_console": {"of": "console", "parts": console, "pivot": (260, -390, 756), **slide, "order": 2},
        "panel_blank_low": {"of": "racks", "parts": low, "pivot": (-260, -363, 223), **slide, "order": 3},
        "panel_blank_mid": {"of": "racks", "parts": midb, "pivot": (-260, -363, 490), **slide, "order": 3},
        "panel_blank_top": {"of": "racks", "parts": topb, "pivot": (-260, -363, 1557), **slide, "order": 3},
        "panel_blank_cpu": {"of": "racks", "parts": cpub, "pivot": (260, -363, 957), **slide, "order": 3},
        "panel_door_left": {"of": "racks", "parts": doors[0], "pivot": (-pr.PITCH + 9, pr.REAR + 21, 900), "axis": (0, 0, 1), "deg": 100, "order": 4},
        "panel_door_right": {"of": "racks", "parts": doors[1], "pivot": (x + 9, pr.REAR + 21, 900), "axis": (0, 0, 1), "deg": 100, "order": 4},
        "panel_end_left": {"of": "racks", "parts": ends[0], "pivot": (-540, 0, 900), "move": (-300, 0, 25), "order": 5},
        "panel_end_right": {"of": "racks", "parts": ends[1], "pivot": (540, 0, 900), "move": (300, 0, 25), "order": 5},
        "panel_top_left": {"of": "racks", "parts": lids[0], "pivot": (-260, 40, 1824), "move": (0, 0, 150), "order": 6},
        "panel_top_right": {"of": "racks", "parts": lids[1], "pivot": (260, 40, 1824), "move": (0, 0, 150), "order": 6},
        **{n: d | {"order": d["order"] + 6} for n, d in vt["panels"].items()},
    }
    return {
        "groups": {"racks": body, "console": [], "table": desk, **vt["groups"]},
        "panels": panels,
        "bays": {"cpu": ((60, -320, 100), (460, 320, 870)), "memory": ((-460, -320, 100), (-60, 320, 612)), **vt["bays"]},
        "glass": vt.get("glass"), "controls": live.controls({"racks": body, "console": console}), "ground": paint(m["black"]), "far": far, "noao": (),
        "ao_size": {"racks": (2048, 2048), "console": (2048, 2048), "table": (512, 512), **vt["ao_size"]},
        "planar": vt["planar"],
    }  # fmt: skip
