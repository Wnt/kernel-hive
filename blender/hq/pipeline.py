"""Materials, UVs, AO bake, LOD bake and GLB export for the HQ hero machines."""

import functools
import math
import os

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

GRAIN_MM = 60.0  # one grain tile covers this much plastic
SPECK_MM = 180.0  # and one tile of granite specks


def use_device(sc):
    """Bake on the graphics chip when there is one. HQ_DEVICE=CPU, GPU or GPU+CPU overrides."""
    want = os.environ.get("HQ_DEVICE", "GPU")
    sc.cycles.device = "CPU"
    prefs = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("METAL", "OPTIX", "CUDA") if want != "CPU" else ():
        try:
            prefs.compute_device_type = kind
        except TypeError:  # not in this build
            continue
        prefs.refresh_devices()
        if any(d.type == kind for d in prefs.devices):
            for d in prefs.devices:
                d.use = d.type == kind or (want == "GPU+CPU" and d.type == "CPU")
            sc.cycles.device = "GPU"
            break
    used = [d.name for d in prefs.devices if d.use] if sc.cycles.device == "GPU" else ["CPU"]
    print("[hq] cycles on", sc.cycles.device, used, flush=True)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    use_device(sc)
    sc.render.threads_mode = "FIXED"
    sc.render.threads = 6
    sc.cycles.use_denoising = False  # this build has no OIDN; leaving it on bakes black


def srgb(hexa):
    c = [int(hexa[i : i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c) + (1.0,)


def image(path, data=False):
    im = bpy.data.images.load(path, check_existing=True)
    if data:
        im.colorspace_settings.name = "Non-Color"
    return im


@functools.cache
def green_mean(path):
    px = image(path, True).pixels[:]
    return sum(px[1::4]) / len(px[1::4])


def material(name, color, rough=0.6, metal=0.0, tex=None, grain=None, normal=0.35, blend=False,
             speck=None, shine=None):  # fmt: skip
    """PBR material. `tex` samples UV 'art' and multiplies `color`; `grain` is the
    art dir holding grain_n/grain_r, sampled in millimetre-true UV 'grain'.
    `speck` is a colour tile of SPECK_MM on the same UV: granite-look plastics.
    `shine` goes with `tex`: green is roughness, blue metalness."""
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    nt = m.node_tree
    p = nt.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = srgb(color)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    mean = 1.0
    if speck:
        px = image(speck).pixels[:]
        mean = sum(px[0::4097]) / len(px[0::4097])
    m["flat"] = [c * mean for c in srgb(color)[:3]]
    if tex and blend:
        m["print"] = 1  # see-through ink on a surface of its own, just clear of the case
    if tex and not blend:
        m["sheet_tex"], m["sheet_flat"] = tex, m["flat"]  # tint_ground reads the sheet, unless the machine sets "flat"

    def node(kind, **kw):
        n = nt.nodes.new(kind)
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def tex_node(path, layer, data):
        t = node("ShaderNodeTexImage", image=image(path, data))
        nt.links.new(node("ShaderNodeUVMap", uv_map=layer).outputs[0], t.inputs[0])
        return t

    if tex or speck:
        t = tex_node(tex or speck, "art" if tex else "grain", False)
        if speck:
            mp = node("ShaderNodeMapping")
            mp.inputs["Scale"].default_value = (GRAIN_MM / SPECK_MM,) * 3
            uv = t.inputs[0].links[0].from_socket
            nt.links.new(uv, mp.inputs["Vector"])
            nt.links.new(mp.outputs[0], t.inputs[0])
        mix = node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
        mix.inputs["Factor"].default_value = 1.0
        nt.links.new(t.outputs["Color"], mix.inputs["A"])
        mix.inputs["B"].default_value = srgb(color)
        nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
        if blend:
            nt.links.new(t.outputs["Alpha"], p.inputs["Alpha"])
            m.blend_method = "BLEND"
    if shine:
        sep = node("ShaderNodeSeparateColor")
        nt.links.new(tex_node(shine, "art", True).outputs["Color"], sep.inputs["Color"])
        nt.links.new(sep.outputs["Green"], p.inputs["Roughness"])
        nt.links.new(sep.outputs["Blue"], p.inputs["Metallic"])
    if grain:
        n = node("ShaderNodeNormalMap", uv_map="grain")
        n.inputs["Strength"].default_value = normal
        nt.links.new(tex_node(f"{grain}/grain_n.png", "grain", True).outputs[0], n.inputs["Color"])
        nt.links.new(n.outputs[0], p.inputs["Normal"])
        sep = node("ShaderNodeSeparateColor")
        nt.links.new(tex_node(f"{grain}/grain_r.png", "grain", True).outputs[0], sep.inputs["Color"])
        mul = node("ShaderNodeMath", operation="MULTIPLY")
        mul.inputs[1].default_value = min(1.0, rough / green_mean(f"{grain}/grain_r.png"))  # a glTF factor stops at 1
        nt.links.new(sep.outputs["Green"], mul.inputs[0])
        nt.links.new(mul.outputs[0], p.inputs["Roughness"])
    return m


def layer(me, name):
    return me.uv_layers.get(name) or me.uv_layers.new(name=name)


def grain_uv(ob):
    """Box projection at true scale, so the moulded texture is the same size everywhere."""
    me = ob.data
    lay = layer(me, "grain")
    for p in me.polygons:
        n = [abs(c) for c in p.normal]
        ax = n.index(max(n))
        a, b = ((1, 2), (0, 2), (0, 1))[ax]
        for li in p.loop_indices:
            co = me.vertices[me.loops[li].vertex_index].co
            lay.data[li].uv = (co[a] / GRAIN_MM, co[b] / GRAIN_MM)


def order_layers(ob, names=("grain", "ao", "art")):
    """glTF TEXCOORD index is layer order, and join() needs matching layers."""
    me = ob.data
    keep = {}
    for n in names:
        lay = me.uv_layers.get(n)
        buf = [0.0] * (2 * len(me.loops))
        if lay:
            lay.data.foreach_get("uv", buf)
        keep[n] = buf
    while me.uv_layers:
        me.uv_layers.remove(me.uv_layers[0])
    for n in names:
        me.uv_layers.new(name=n)
    for n in names:
        me.uv_layers[n].data.foreach_set("uv", keep[n])


def tris(ob):
    ob.data.calc_loop_triangles()
    return len(ob.data.loop_triangles)


def _part_overlaps(ob, size=2048, part=True):
    """Smart-project lays parallel faces of one connected part (a step, the floor of a recess) over each other, and each then
    wears the other's shade as a dark stripe. Gives such faces an island of their own (unless `part` is false); returns how many there were."""
    import numpy as np

    me = ob.data
    me.calc_loop_triangles()
    lay = me.uv_layers["ao"]
    uv = np.zeros(len(me.loops) * 2, "f4")
    lay.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    px = uv * size
    own = np.full((size, size), -1, "i4")
    clash = {}
    for t in me.loop_triangles:
        p = px[list(t.loops)]
        lo, hi = np.floor(p.min(0)).astype(int).clip(0, size - 1), np.ceil(p.max(0)).astype(int).clip(1, size)
        if (hi <= lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
        side = [(x - q[0]) * (r[1] - q[1]) - (r[0] - q[0]) * (y - q[1]) for r, q in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]))]
        eps = 0.3 * max(1.0, float(np.ptp(p, 0).max()))
        inside = np.logical_and.reduce([s > eps for s in side]) | np.logical_and.reduce([s < -eps for s in side])
        cell = own[lo[1] : hi[1], lo[0] : hi[0]]
        for k in cell[inside & (cell >= 0) & (cell != t.polygon_index)]:
            pair = (int(k), t.polygon_index)
            clash[pair] = clash.get(pair, 0) + 1
        cell[inside] = t.polygon_index
    move = set()  # the smaller of each pair moves
    for (a, b), n in sorted(clash.items(), key=lambda q: -q[1]):
        if n >= 6 and a not in move and b not in move:
            move.add(min(a, b, key=lambda i: me.polygons[i].area))
    if not move or not part:
        return len(move)
    edges = {}
    for i in move:
        for e in me.polygons[i].edge_keys:
            edges.setdefault(e, []).append(i)
    seen, k = set(), 0
    for i in sorted(move):  # neighbours in one plane stay together
        if i in seen:
            continue
        k += 1
        todo, n0 = [i], me.polygons[i].normal
        seen.add(i)
        while todo:
            p = me.polygons[todo.pop()]
            for li in p.loop_indices:
                lay.data[li].uv.x += 2 * k
            for j in (j for e in p.edge_keys for j in edges[e]):
                if j not in seen and me.polygons[j].normal.dot(n0) > 0.99:
                    seen.add(j)
                    todo.append(j)
    print(f"[hq] {ob.name}: {len(move)} overlapping faces moved apart in the shade map", flush=True)
    return len(move)


def _fill_map(ob):
    """Stretch a layout that was packed into a narrow strip over the whole shade map, and say so in the log: in a strip the
    parts get a texel or two each and come out nearly black."""
    import numpy as np

    lay = ob.data.uv_layers["ao"].data
    uv = np.zeros(len(lay) * 2, "f4")
    lay.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    lo, span = uv.min(0), np.maximum(np.ptp(uv, 0), 1e-6)
    if span.min() > 0.6 and lo.min() > -0.01 and (lo + span).max() < 1.01:
        return
    print(f"[hq] WARNING: shade map of '{ob.name}' was packed into {span[0]:.0%} x {span[1]:.0%}; stretched to fill it", flush=True)
    lay.foreach_set("uv", (0.004 + (uv - lo) / span * 0.992).ravel())


def ao_unwrap(ob, margin=0.004, planar=()):
    """Smart-project UVs for the AO map. Faces whose material is in `planar` (keycaps:
    thousands of slivers) take a straight-down projection in the upper two thirds."""
    me = ob.data
    me.uv_layers.active = me.uv_layers["ao"]
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.pack_islands(margin=margin)  # smart_project alone spills over the edge
    bpy.ops.object.mode_set(mode="OBJECT")
    # the packer itself may lay one island over another; by their boxes (AABB) it cannot, at the price of some room
    # if the same faces keep landing on each other, a wider gap makes it choose another layout
    for shape, gap in (("CONCAVE", 1), ("AABB", 1), ("AABB", 1), ("AABB", 1.5), ("CONCAVE", 1.5)):
        if not _part_overlaps(ob):
            break
        bpy.ops.object.mode_set(mode="EDIT")
        bpy.ops.uv.select_all(action="SELECT")
        bpy.ops.uv.pack_islands(margin=margin * gap, shape_method=shape)
        bpy.ops.object.mode_set(mode="OBJECT")
    else:
        if left := _part_overlaps(ob, part=False):
            raise RuntimeError(f"{ob.name}: {left} faces still lie over others in the shade map after five packings")
    _fill_map(ob)
    if not planar:
        return
    lay = me.uv_layers["ao"].data
    top = [p for p in me.polygons if me.materials[p.material_index].name in planar]
    ids = {p.index for p in top}
    co = [me.vertices[v].co for p in top for v in p.vertices]
    x0, x1 = min(c.x for c in co) - 1, max(c.x for c in co) + 1
    y0, y1 = min(c.y for c in co) - 1, max(c.y for c in co) + 1
    for p in me.polygons:
        for li in p.loop_indices:
            if p.index in ids:
                c = me.vertices[me.loops[li].vertex_index].co
                lay[li].uv = ((c.x - x0) / (x1 - x0), 0.35 + 0.65 * (c.y - y0) / (y1 - y0))
            else:
                lay[li].uv.y *= 0.34


def _hide_prints():
    """See-through prints would shade the surface under their own ink; returns an undo."""
    saved = []
    for m in bpy.data.materials:
        if m.use_nodes and m.blend_method == "BLEND":
            p = m.node_tree.nodes["Principled BSDF"].inputs["Alpha"]
            src = [ln.from_socket for ln in p.links]
            for ln in list(p.links):
                m.node_tree.links.remove(ln)
            saved.append((m, p, src, p.default_value))
            p.default_value = 0.0

    def undo():
        for m, p, src, v in saved:
            p.default_value = v
            for sock in src:
                m.node_tree.links.new(sock, p)

    return undo


def _bake_target(ob, img):
    """Point every material of `ob` at `img` for baking; returns an undo."""
    added = []
    for m in ob.data.materials:
        n = m.node_tree.nodes.new("ShaderNodeTexImage")
        n.image = img
        m.node_tree.nodes.active = n
        added.append((m, n))
    return lambda: [m.node_tree.nodes.remove(n) for m, n in added]


def soften(img, w, h):
    """3x3 blur (the bake margin is wider), then `even_out`, to take the sampling grain out."""
    import numpy as np

    a = pixels(img)
    b = sum(np.roll(a, (i, j), (0, 1)) for i in (-1, 0, 1) for j in (-1, 0, 1)) / 9
    b[..., :3] = b[..., :3] ** 0.85
    b[..., 3] = 1
    img.pixels.foreach_set(even_out(b).astype("f4").ravel())


def pixels(img):
    """The image as an (h, w, 4) array; foreach_get is far quicker than a Python list."""
    import numpy as np

    a = np.empty(len(img.pixels), dtype="f4")
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4)


def even_out(b, r=4, step=0.055):
    """Average each texel with near neighbours of about its own value: clears the cloudy
    sampling noise off flat covers and leaves contact shadows sharp."""
    import numpy as np

    v = b[..., 0]
    total, count = np.zeros_like(v), np.zeros_like(v)
    for i in range(-r, r + 1):
        for j in range(-r, r + 1):
            n = np.roll(v, (i, j), (0, 1))
            near = np.abs(n - v) <= step
            total += np.where(near, n, 0)
            count += near
    out = b.copy()
    out[..., :3] = (total / count)[..., None]
    return out


def _bake_underside(ob, floor, under):
    """Bake again, without the desk, what lies on it face down: a machine lifted for a look has light under it."""
    import bmesh

    def piece(low):
        o = ob.copy()
        o.data = ob.data.copy()
        bpy.context.collection.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        turn = o.matrix_world.to_3x3()
        gone = [f for f in bm.faces if ((turn @ f.normal).z < -0.6 and (o.matrix_world @ f.calc_center_median()).z < under) != low]
        bmesh.ops.delete(bm, geom=gone, context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        return o

    low, rest = piece(True), piece(False)  # the rest still shades it
    ob.hide_render = floor.hide_render = True
    if low.data.polygons:
        bpy.ops.object.select_all(action="DESELECT")
        low.select_set(True)
        bpy.context.view_layer.objects.active = low
        bpy.ops.object.bake(type="AO", margin=3, uv_layer="ao", use_clear=False)
    ob.hide_render = floor.hide_render = False
    for o in (low, rest):
        me = o.data
        bpy.data.objects.remove(o)
        bpy.data.meshes.remove(me)


def bake_ao(ob, path, size=(1024, 1024), samples=40, distance=90.0, floor=None, under=40):
    """Contact and cavity darkening for one part, everything else in the scene occludes; `floor` is the desk it stands on, `under` how high (mm) its underside reaches."""
    sc = bpy.context.scene
    if not sc.world:
        sc.world = bpy.data.worlds.new("w")
    sc.world.light_settings.distance = distance
    sc.cycles.samples = samples
    ob.data.uv_layers.active = ob.data.uv_layers["ao"]
    img = bpy.data.images.new(ob.name + "_ao", *size)
    img.colorspace_settings.name = "Non-Color"
    show = _hide_prints()
    undo = _bake_target(ob, img)
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    bpy.ops.object.bake(type="AO", margin=6, uv_layer="ao")
    if floor:
        _bake_underside(ob, floor, under)
    undo()
    show()
    soften(img, *size)
    img.filepath_raw, img.file_format = path, "PNG"
    img.save()
    return img


def _occlusion_group():
    g = bpy.data.node_groups.get("glTF Material Output")
    if not g:
        g = bpy.data.node_groups.new("glTF Material Output", "ShaderNodeTree")
        g.interface.new_socket("Occlusion", in_out="INPUT", socket_type="NodeSocketFloat")
    return g


def attach_ao(ob, img):
    """Give `ob` its own copies of its materials, wired to its AO map."""
    for slot in ob.material_slots:
        m = slot.material.copy()
        m.name = f"{ob.name}.{slot.material.name.split('.')[-1]}"
        slot.material = m
        if m.blend_method == "BLEND" or m.get("noao"):
            continue
        nt = m.node_tree
        uv = nt.nodes.new("ShaderNodeUVMap")
        uv.uv_map = "ao"
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = img
        sep = nt.nodes.new("ShaderNodeSeparateColor")
        out = nt.nodes.new("ShaderNodeGroup")
        out.node_tree = _occlusion_group()
        nt.links.new(uv.outputs[0], t.inputs[0])
        nt.links.new(t.outputs[0], sep.inputs[0])
        nt.links.new(sep.outputs["Red"], out.inputs["Occlusion"])


def export(obs, path, extras=None):
    root = bpy.data.objects.new("machine", None)
    for k, v in (extras or {}).items():
        root[k] = v
    bpy.context.collection.objects.link(root)
    root.scale = (0.001,) * 3
    for o in obs:
        o.parent = o.parent or root
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root, *obs]:
        o.select_set(True)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    bpy.ops.export_scene.gltf(
        filepath=path, export_format="GLB", use_selection=True, export_apply=True,
        export_yup=True, export_animations=False, export_skins=False, export_morph=False,
        export_lights=False, export_cameras=False, export_image_format="AUTO",
        export_extras=True,
    )  # fmt: skip


def _paint_at(ob, face, at, m, sheets):
    """Colour of an opaque material at a world point of a face: read from its printed sheet or swatches, else its "flat"."""
    import numpy as np
    from mathutils.interpolate import poly_3d_calc

    lay = ob.data.uv_layers.get("art")
    if not m.get("sheet_tex") or not lay or list(m["flat"]) != list(m["sheet_flat"]):
        return m["flat"]
    if m["sheet_tex"] not in sheets:
        sheets[m["sheet_tex"]] = pixels(image(m["sheet_tex"], False))[..., :3]
    px = sheets[m["sheet_tex"]]
    w = poly_3d_calc([ob.data.vertices[v].co for v in face.vertices], ob.matrix_world.inverted() @ at)
    u = sum(k * lay.data[li].uv.x for k, li in zip(w, face.loop_indices, strict=True))
    v = sum(k * lay.data[li].uv.y for k, li in zip(w, face.loop_indices, strict=True))
    y, x = int(v * px.shape[0]), int(u * px.shape[1])
    if not (0 <= y < px.shape[0] and 0 <= x < px.shape[1]):
        return m["flat"]
    c = np.median(px[max(0, y - 2) : y + 3, max(0, x - 2) : x + 3].reshape(-1, 3), 0)
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    return [float(a * b) for a, b in zip(c, m["flat"], strict=True)]


def tint_ground(obs, ground):
    """Corner colour "ground" on every print: the paint found just behind it."""
    bpy.context.view_layer.update()
    sc, dg = bpy.context.scene, bpy.context.evaluated_depsgraph_get()
    sheets, names = {}, {o.name for o in obs}
    for ob in obs:
        me = ob.data
        blend = {i for i, m in enumerate(me.materials) if m.blend_method == "BLEND"}
        if not blend:
            continue
        col = me.color_attributes.new("ground", "FLOAT_COLOR", "CORNER")
        for f in me.polygons:
            if f.material_index not in blend:
                continue
            at, n, tint = ob.matrix_world @ f.center, f.normal, ground[:3]
            for _ in range(8):  # step through other prints, and through the far shell if it lies between
                ok, at, _n, i, hit, _m = sc.ray_cast(dg, at - n * 0.02, -n, distance=12)
                if not ok:
                    break
                if hit.name not in names:
                    continue
                face = hit.data.polygons[i]
                m = hit.data.materials[face.material_index]
                if m.blend_method != "BLEND":
                    tint = _paint_at(hit, face, at, m, sheets)
                    break
            for li in f.loop_indices:
                col.data[li].color = (*tint, 1)


def flat_colour(obs, ground):
    """Colour bakes read metal and see-through ink as black: make both plain paint."""
    tint_ground(obs, ground)
    for m in {m for o in obs for m in o.data.materials}:
        nt = m.node_tree
        p = nt.nodes["Principled BSDF"]
        p.inputs["Metallic"].default_value = 0
        if m.blend_method != "BLEND":
            continue
        if m.get("far"):  # perforated metal: one average tone, not ink on the case colour
            for ln in [*p.inputs["Base Color"].links, *p.inputs["Alpha"].links]:
                nt.links.remove(ln)
            p.inputs["Base Color"].default_value = (*m["far"], 1)
            p.inputs["Alpha"].default_value = 1
            continue
        for ln in list(p.inputs["Alpha"].links):
            alpha, colour = ln.from_socket, p.inputs["Base Color"].links[0].from_socket
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            under = nt.nodes.new("ShaderNodeAttribute")
            under.attribute_name = "ground"
            nt.links.new(under.outputs["Color"], mix.inputs["A"])
            nt.links.new(alpha, mix.inputs["Factor"])
            nt.links.new(colour, mix.inputs["B"])
            nt.links.new(mix.outputs["Result"], p.inputs["Base Color"])
            nt.links.remove(ln)
        p.inputs["Alpha"].default_value = 1


def islands(ob, size):
    """Which island of the shade map each texel belongs to, as (size, size) numbers; -1 between them."""
    import numpy as np

    me = ob.data
    me.calc_loop_triangles()
    uv = np.zeros(len(me.loops) * 2, "f4")
    me.uv_layers["ao"].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    root = list(range(len(me.polygons)))

    def find(i):
        while root[i] != i:
            root[i] = root[root[i]]
            i = root[i]
        return i

    at = {}
    for p in me.polygons:  # faces that share a vertex at one place of the map are one island
        for li in p.loop_indices:
            key = (me.loops[li].vertex_index, round(float(uv[li][0]) * 1e4), round(float(uv[li][1]) * 1e4))
            root[find(p.index)] = find(at.setdefault(key, p.index))
    own = np.full((size, size), -1, "i4")
    for t in me.loop_triangles:
        p = uv[list(t.loops)] * size
        lo, hi = np.floor(p.min(0)).astype(int).clip(0, size - 1), np.ceil(p.max(0)).astype(int).clip(1, size)
        if (hi <= lo).any():
            continue
        x, y = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
        side = [(x - q[0]) * (r[1] - q[1]) - (r[0] - q[0]) * (y - q[1]) for r, q in ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]))]
        inside = np.logical_and.reduce([s >= -0.5 for s in side]) | np.logical_and.reduce([s <= 0.5 for s in side])
        own[lo[1] : hi[1], lo[0] : hi[0]][inside] = find(t.polygon_index)
    return own


def fill_misses(a, steps=60, own=None):
    """Where the silhouette had nothing behind it, spread the neighbouring paint inwards: first within each island of the map
    (`own`, from `islands`), as the next one may be another part in another colour, then into what is left."""
    import numpy as np

    on = a[..., 3:] > 0.5
    a = a * on
    for _ in range(4 * steps if own is not None else 0):
        n, b = np.zeros_like(on, "f4"), np.zeros_like(a)
        for s in ((0, 1), (0, -1), (1, 0), (-1, 0)):
            near = np.roll(on, s, (0, 1)) & (np.roll(own, s, (0, 1)) == own)[..., None] & (own >= 0)[..., None]
            n += near
            b += np.roll(a, s, (0, 1)) * near
        new = ~on & (n > 0)
        if not new.any():
            break
        a = np.where(new, b / np.maximum(n, 1), a)
        on = on | new
    for _ in range(steps):
        if on.all():
            break
        shifts = ((0, 1), (0, -1), (1, 0), (-1, 0))
        n = sum(np.roll(on, s, (0, 1)).astype("f4") for s in shifts)
        b = sum(np.roll(a, s, (0, 1)) for s in shifts) / np.maximum(n, 1)
        a = np.where(on, a, b)
        on = on | (n > 0)
    a[..., 3] = 1
    return a


def _face_out(highs, far):
    """Turn round every open skin of the far mesh whose faces look the other way from the machine's own surface beside them:
    Blender can only guess the outside of an open skin, and the bake then hits things behind it. Where two parts touch, their
    faces share a plane and look opposite ways: the one that agrees with the skin counts."""
    import bmesh
    from mathutils.bvhtree import BVHTree

    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    trees = [(BVHTree.FromObject(o, dg), o.matrix_world.inverted(), o.matrix_world.to_3x3()) for o in highs if o.data.polygons]
    bm = bmesh.new()
    bm.from_mesh(far.data)
    bm.faces.ensure_lookup_table()
    seen, turned = set(), 0
    for f0 in bm.faces:
        if f0.index in seen:
            continue
        seen.add(f0.index)
        skin, todo = [], [f0]
        while todo:
            f = todo.pop()
            skin.append(f)
            for g in (g for e in f.edges for g in e.link_faces if g.index not in seen):
                seen.add(g.index)
                todo.append(g)
        if len(skin) < 3 or not any(e.is_boundary for f in skin for e in f.edges):
            continue
        vote = 0.0
        for f in skin:
            at, n = far.matrix_world @ f.calc_center_median(), far.matrix_world.to_3x3() @ f.normal
            near = []
            for tree, inv, turn in trees:
                _, _, _, d = tree.find_nearest(inv @ at, 14)
                if d is not None:
                    near += [(q, (turn @ no).dot(n)) for _, no, _, q in tree.find_nearest_range(inv @ at, d + 0.2)]
            near = [x for x in near if abs(x[1]) > 0.7]
            if near:
                least = min(near)[0]
                vote += f.calc_area() * max(side for d, side in near if d <= least + 0.1)
        if vote < -0.3 * sum(f.calc_area() for f in skin):
            bmesh.ops.reverse_faces(bm, faces=skin)
            turned += 1
    if turned:
        print(f"[hq] far: {turned} open skins turned to face outwards", flush=True)
        bm.to_mesh(far.data)
    bm.free()


def _without_prints(highs):
    """Copies of the machine without its see-through prints, for the far version's shade: the rim of every print sheet would
    show as a thin dark outline. Returns (objects, undo)."""
    import bmesh

    out, hidden = [], []
    for ob in highs:
        ink = {i for i, m in enumerate(ob.data.materials) if m.get("print") and not m.get("far")}
        if not ink:
            out.append(ob)
            continue
        o = ob.copy()
        o.data = ob.data.copy()
        bpy.context.collection.objects.link(o)
        bm = bmesh.new()
        bm.from_mesh(o.data)
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in ink], context="FACES")
        bm.to_mesh(o.data)
        bm.free()
        ob.hide_render = True
        hidden.append((ob, o))
        out.append(o)

    def undo():
        for ob, o in hidden:
            me = o.data
            bpy.data.objects.remove(o)
            bpy.data.meshes.remove(me)
            ob.hide_render = False

    return out, undo


def bake_far(highs, far, art_dir, size=1024):
    """Bake the finished machine's colour (x AO) onto its silhouette mesh, 1 material."""
    from pathlib import Path

    sc = bpy.context.scene
    _face_out(highs, far)
    order_layers(far, ("ao",))
    ao_unwrap(far, 0.006)
    sc.render.bake.use_selected_to_active = True
    sc.render.bake.cage_extrusion = 14
    sc.render.bake.max_ray_distance = 40
    maps = {}
    m = bpy.data.materials.new("far")
    m.use_nodes = True
    far.data.materials.clear()
    far.data.materials.append(m)
    for p in far.data.polygons:
        p.material_index = 0
    for kind, samples in (("DIFFUSE", 12), ("AO", 128)):
        img = bpy.data.images.new("far_" + kind, size, size, alpha=True)
        img.generated_color = (0, 0, 0, 0)
        undo = _bake_target(far, img)
        sc.cycles.samples = samples
        bpy.ops.object.select_all(action="DESELECT")
        plain, back = _without_prints(highs) if kind == "AO" else (highs, None)
        for o in plain:
            if o.data.polygons:
                o.select_set(True)
        far.select_set(True)
        bpy.context.view_layer.objects.active = far
        kw = {"pass_filter": {"COLOR"}} if kind == "DIFFUSE" else {}
        bpy.ops.object.bake(type=kind, margin=4, uv_layer="ao", **kw)  # hidden prints would bake black here
        undo()
        if back:
            back()
        img.filepath_raw = str(Path(art_dir) / f"far_{kind}.png")
        img.file_format = "PNG"
        img.save()
        maps[kind] = img
    sc.render.bake.use_selected_to_active = False

    own = islands(far, size)
    px = {k: fill_misses(pixels(v), own=own) for k, v in maps.items()}
    px["AO"] = even_out(px["AO"])
    out = px["DIFFUSE"].copy()
    out[..., :3] *= 0.35 + 0.65 * px["AO"][..., :3]
    img = bpy.data.images.new("far_color", size, size)
    img.pixels.foreach_set(out.astype("f4").ravel())
    img.filepath_raw, img.file_format = str(Path(art_dir) / "far_color.png"), "PNG"
    img.save()
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Roughness"].default_value = 0.6
    t = m.node_tree.nodes.new("ShaderNodeTexImage")
    t.image = img
    m.node_tree.links.new(t.outputs[0], p.inputs["Base Color"])
    return far
