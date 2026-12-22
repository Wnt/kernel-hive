"""Bake one hall and write what the viewer loads.

    blender -b --python blender/halls/bake.py -- <museum|spiral|house> <out-dir>
        [--size 4096] [--samples 96] [--threads 12] [--gpu METAL]

out-dir must already hold layout.json (make_layout.mjs) and exhibits.bin
(pack_exhibits.py). Writes <hall>.json, <hall>.bin and <hall>-light.png: the
light is stored as the square root of radiance over the hall's own maximum.
"""

import argparse
import json
import math
import sys
import time
from pathlib import Path

import bpy
import mathutils
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import halls  # noqa: E402
from kit import Kit  # noqa: E402



def texture_file(out, name):
    """"room/pine-albedo.jpg" and "generated:brick" both live flat in <out>/tex."""
    base = name.split(":")[1] + ".jpg" if name.startswith("generated:") else name.split("/")[-1]
    return out / "tex" / base


def linear(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def turned(points):
    """Viewer frame (y up) to Blender frame (z up)."""
    p = np.asarray(points)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], axis=-1)


def surface_material(name, spec, out_dir=None):
    material = bpy.data.materials.new(name)
    material.use_nodes = True
    nodes, links = material.node_tree.nodes, material.node_tree.links
    nodes.clear()
    out = nodes.new("ShaderNodeOutputMaterial")
    base = (*linear(spec["color"]), 1)
    if spec["emit"]:
        shader = nodes.new("ShaderNodeEmission")
        shader.inputs["Color"].default_value = base
        shader.inputs["Strength"].default_value = spec["emit"] * spec.get("bakeEmit", 1)
    else:
        shader = nodes.new("ShaderNodeBsdfDiffuse")
        shader.inputs["Color"].default_value = base
        if spec["tex"]:
            image = nodes.new("ShaderNodeTexImage")
            image.image = bpy.data.images.load(str(texture_file(out_dir, spec["tex"])), check_existing=True)
            uv = nodes.new("ShaderNodeUVMap")
            uv.uv_map = "tile"
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1
            links.new(uv.outputs[0], image.inputs[0])
            links.new(image.outputs[0], mix.inputs["A"])
            mix.inputs["B"].default_value = base
            links.new(mix.outputs["Result"], shader.inputs["Color"])
    links.new(shader.outputs[0], out.inputs[0])
    return material


def make_object(name, vertices, faces, materials, face_material, uv=None):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata(turned(vertices).tolist(), [], faces)
    for material in materials:
        mesh.materials.append(material)
    mesh.polygons.foreach_set("material_index", np.asarray(face_material, np.int32))
    if uv is not None:
        layer = mesh.uv_layers.new(name="tile")
        corner = np.empty(len(mesh.loops), np.int32)
        mesh.loops.foreach_get("vertex_index", corner)
        layer.data.foreach_set("uv", np.asarray(uv, np.float32)[corner].ravel())
    ob = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def pack_lightmap(quads, size):
    """One rectangle per quad, as dense as the page allows. Returns pixel rects."""
    w = np.array([q[3] for q in quads])
    h = np.array([q[4] for q in quads])
    swap = h > w
    long, short = np.where(swap, h, w), np.where(swap, w, h)
    order = np.lexsort((-long, -short))

    def attempt(density):
        x = y = shelf = 0
        rects = np.zeros((len(quads), 4), int)
        for i in order:
            pw = min(size, int(math.ceil(long[i] * density)) + 2)
            ph = int(math.ceil(short[i] * density)) + 2
            if x + pw + 2 > size:
                x, y, shelf = 0, y + shelf + 2, 0
            if y + ph + 2 > size or pw + 2 > size:
                return None
            rects[i] = (x, y, pw, ph)
            x += pw + 2
            shelf = max(shelf, ph)
        return rects

    low, high = 1.0, 400.0
    for _ in range(22):
        middle = (low + high) / 2
        low, high = (middle, high) if attempt(middle) is not None else (low, middle)
    print(f"lightmap {size}px at {low:.1f} px/m for {len(quads)} pieces")
    return attempt(low), swap


def band_faces(points, rows, base=0):
    """The quads between rows of points."""
    n = len(points) // rows
    return [(base + k * n + i, base + k * n + i + 1, base + (k + 1) * n + i + 1, base + (k + 1) * n + i)
            for k in range(rows - 1) for i in range(n - 1)]


def lightmap_uv(rect, swap, size, points, rows=2):
    """For rows of points; the light runs by distance, along the rows and across them."""
    grid = points.reshape(rows, -1, 3)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(grid, axis=1), axis=2).mean(axis=0))])
    rise = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(grid, axis=0), axis=2).mean(axis=1))])
    run, rise = np.tile(run / run[-1], rows), np.repeat(rise / rise[-1], grid.shape[1])
    x, y, w, h = rect
    x0, x1, y0, y1 = (x + 0.5) / size, (x + w - 0.5) / size, (y + 0.5) / size, (y + h - 0.5) / size
    if swap:
        run, rise = rise, run
    return np.column_stack([x0 + run * (x1 - x0), y0 + rise * (y1 - y0)])


def read_exhibits(out):
    index = json.loads((out / "exhibits-index.json").read_text())
    raw = (out / "exhibits.bin").read_bytes()

    def read(entry):
        n, t, o = entry["vertices"], entry["triangles"], entry["offset"]
        p = np.frombuffer(raw, "<i2", n * 4, o).reshape(-1, 4)[:, :3] / index["scale"]
        o += n * 8
        uv = np.frombuffer(raw, "<u2", n * 2, o).reshape(-1, 2) / 65535
        o += n * 4
        c = np.frombuffer(raw, "u1", n * 4, o).reshape(-1, 4) / 255
        o += n * 4
        return p, uv, c, np.frombuffer(raw, "<u2", t * 3, o).reshape(-1, 3).astype(np.int64)

    return index["exhibits"], read


def exhibit_materials(out, screen_strength):
    atlas = bpy.data.images.load(str(out / "atlas.png"))
    made = []
    for lit in (True, False):
        material = bpy.data.materials.new("exhibit" if lit else "screen")
        material.use_nodes = True
        nodes, links = material.node_tree.nodes, material.node_tree.links
        nodes.clear()
        output = nodes.new("ShaderNodeOutputMaterial")
        image = nodes.new("ShaderNodeTexImage")
        image.image = atlas
        uv = nodes.new("ShaderNodeUVMap")
        uv.uv_map = "tile"
        links.new(uv.outputs[0], image.inputs[0])
        if lit:
            colour = nodes.new("ShaderNodeVertexColor")
            colour.layer_name = "albedo"
            mix = nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1
            shader = nodes.new("ShaderNodeBsdfDiffuse")
            links.new(image.outputs[0], mix.inputs["A"])
            links.new(colour.outputs[0], mix.inputs["B"])
            links.new(mix.outputs["Result"], shader.inputs["Color"])
        else:
            shader = nodes.new("ShaderNodeEmission")
            shader.inputs["Strength"].default_value = screen_strength
            links.new(image.outputs[0], shader.inputs["Color"])
        links.new(shader.outputs[0], output.inputs[0])
        made.append(material)
    return made


def bake_vertices(ob, name="light"):
    mesh = ob.data
    attribute = mesh.color_attributes.new(name, "FLOAT_COLOR", "POINT")
    mesh.color_attributes.active_color = attribute
    mesh.color_attributes.render_color_index = mesh.color_attributes.find(name)
    select(ob)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"},
                        target="VERTEX_COLORS")
    values = np.empty(len(mesh.vertices) * 4, np.float32)
    mesh.color_attributes[name].data.foreach_get("color", values)
    return values.reshape(-1, 4)[:, :3]


def select(ob):
    bpy.ops.object.select_all(action="DESELECT")
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def denoise(pixels):
    """OIDN through the compositor."""
    size = pixels.shape[0]
    source = bpy.data.images.new("noisy", size, size, float_buffer=True)
    source.colorspace_settings.name = "Non-Color"
    source.pixels.foreach_set(np.dstack([pixels, np.ones((size, size, 1), np.float32)]).ravel())
    path = bpy.app.tempdir + "clean.exr"
    scene = bpy.data.scenes.new("denoise")
    scene.render.resolution_x = scene.render.resolution_y = size
    scene.render.resolution_percentage = 100
    scene.view_settings.view_transform = "Raw"
    if hasattr(scene, "compositing_node_group"):  # Blender 5
        tree = scene.compositing_node_group = bpy.data.node_groups.new("denoise", "CompositorNodeTree")
        tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        done = tree.nodes.new("NodeGroupOutput")
    else:
        scene.use_nodes = True
        tree = scene.node_tree
        tree.nodes.clear()
        done = tree.nodes.new("CompositorNodeComposite")
    image = tree.nodes.new("CompositorNodeImage")
    image.image = source
    clean = tree.nodes.new("CompositorNodeDenoise")
    if "HDR" in clean.inputs:
        clean.inputs["HDR"].default_value = True
    else:
        clean.use_hdr = True
    tree.links.new(image.outputs[0], clean.inputs[0])
    tree.links.new(clean.outputs[0], done.inputs[0])
    scene.render.image_settings.file_format = "OPEN_EXR"
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True, scene="denoise")
    result = bpy.data.images.load(path)
    out = np.empty(size * size * 4, np.float32)
    result.pixels.foreach_get(out)
    return np.maximum(out.reshape(size, size, 4)[..., :3], 0)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("hall", choices=("museum", "spiral", "house"))
    parser.add_argument("out", type=Path)
    parser.add_argument("--size", type=int, default=4096)
    parser.add_argument("--samples", type=int, default=96)
    parser.add_argument("--threads", type=int, default=12)
    parser.add_argument("--gpu", choices=("METAL", "OPTIX", "CUDA", "HIP"), help="bake on the GPU")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    started = time.time()

    def log(*words):
        print(f"[{time.time() - started:5.0f}s]", *words, flush=True)

    layout = json.loads((args.out / "layout.json").read_text())
    kit = Kit()
    hall = getattr(halls, args.hall)(kit, layout)  # exposure, sky, signs, cards...

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    if args.gpu:
        preferences = bpy.context.preferences.addons["cycles"].preferences
        preferences.compute_device_type = args.gpu
        preferences.get_devices()
        for device in preferences.devices:
            device.use = True
        scene.cycles.device = "GPU"
    scene.cycles.samples = args.samples
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 4
    scene.cycles.diffuse_bounces = 4
    scene.cycles.sample_clamp_indirect = 8
    scene.cycles.use_light_tree = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = args.threads
    world = bpy.data.worlds.new("sky")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (*hall["sky"], 1)

    names = list(kit.materials)
    materials = [surface_material(name, kit.materials[name], args.out) for name in names]
    number = {name: i for i, name in enumerate(names)}

    # Big pieces, one lightmap rectangle each.
    quads = kit.big
    rects, swap = pack_lightmap(quads, args.size)
    vertices = np.concatenate([q[1] for q in quads])
    tile = np.concatenate([q[2] for q in quads])
    light_uv = np.concatenate([lightmap_uv(r, s, args.size, q[1], q[5]) for r, s, q in zip(rects, swap, quads)])
    faces, big_materials, base = [], [], 0
    for name, points, _, _, _, rows in quads:
        faces += band_faces(points, rows, base)
        big_materials += [number[name]] * (len(faces) - len(big_materials))
        base += len(points)
    big = make_object("big", vertices, faces, materials, big_materials, tile)
    layer = big.data.uv_layers.new(name="light")
    faces = np.array(faces)
    layer.data.foreach_set("uv", light_uv[faces.ravel()].astype(np.float32).ravel())
    big.data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))

    # Small pieces, light in the vertices.
    # A flat face takes its light a little inside its corners: the corners
    # themselves mostly touch another surface, where it is pitch dark.
    sv, sb, sf, st, sm, base = [], [], [], [], [], 0
    for name, p, group, t, flat in kit.small:
        for face in group:
            corners = [base + i for i in face]
            sf.append(corners)
            sm.append(number[name])
        sv.append(p)
        sb.append(p + (p.mean(0) - p) * 0.14 if flat else p)
        st.append(t)
        base += len(p)
    small = make_object("small", np.concatenate(sb), sf, materials, sm, np.concatenate(st))

    # The machines.
    index, read = read_exhibits(args.out)
    lit, screen = exhibit_materials(args.out, hall["screens"])
    mv, mt, mc, mf, mm, spans, base = [], [], [], [], [], [], 0
    for machine in layout[args.hall]["machines"]:
        c, s = math.cos(machine["rotY"]), math.sin(machine["rotY"])
        turn = np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
        for part in ("body", "card") if hall["cards"] else ("body",):
            p, uv, colour, f = read(index[machine["id"]][part])
            mv.append(p @ turn.T + np.array(machine["pos"]))
            mt.append(np.column_stack([uv[:, 0], 1 - uv[:, 1]]))
            mc.append(colour)
            mf.append(f + base)
            mm.append((colour[f[:, 0], 3] > 0.5).astype(int))
            spans.append((machine["key"], part, base, len(p)))
            base += len(p)
    machines = make_object("machines", np.concatenate(mv), np.concatenate(mf).tolist(),
                           [lit, screen], np.concatenate(mm), np.concatenate(mt))
    machines.data.polygons.foreach_set("use_smooth", np.ones(len(machines.data.polygons), bool))
    albedo = machines.data.color_attributes.new("albedo", "BYTE_COLOR", "POINT")
    albedo.data.foreach_set("color_srgb", np.concatenate(mc).astype(np.float32).ravel())
    log(len(quads), "big,", len(sf), "small faces,", base, "machine vertices")

    for centre, facing, w, h, watts, colour in kit.lights:
        data = bpy.data.lights.new("area", "AREA")
        data.shape, data.size, data.size_y = "RECTANGLE", w, h
        data.energy, data.color = watts, colour
        ob = bpy.data.objects.new("area", data)
        ob.location = turned(centre)
        direction = turned(facing)
        ob.rotation_euler = mathutils.Vector(direction).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(ob)
    for centre, radius, watts, colour in kit.points:
        data = bpy.data.lights.new("point", "POINT")
        data.shadow_soft_size, data.energy, data.color = radius, watts, colour
        ob = bpy.data.objects.new("point", data)
        ob.location = turned(centre)
        scene.collection.objects.link(ob)
    for i, (points, colour, strength) in enumerate(kit.glow):
        material = surface_material(f"glow{i}", {"color": "#ffffff", "emit": strength, "tex": None})
        material.node_tree.nodes["Emission"].inputs["Color"].default_value = (*colour, 1)
        make_object(f"glow{i}", points, [(0, 1, 2, 3)], [material], [0])

    target = bpy.data.images.new("target", args.size, args.size, float_buffer=True)
    target.colorspace_settings.name = "Non-Color"
    for material in materials:
        node = material.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = target
        material.node_tree.nodes.active = node
    big.data.uv_layers.active = big.data.uv_layers["light"]
    scene.render.bake.margin = 2
    scene.render.bake.margin_type = "EXTEND"
    select(big)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="IMAGE_TEXTURES")
    pixels = np.empty(args.size * args.size * 4, np.float32)
    target.pixels.foreach_get(pixels)
    pixels = pixels.reshape(args.size, args.size, 4)[..., :3]
    log("lightmap baked")
    pixels = denoise(pixels)
    bpy.context.window.scene = scene
    log("lightmap denoised")
    scene.cycles.samples = args.samples
    small_light = bake_vertices(small)
    log("furniture baked")
    # Several face corners meet in each vertex and are averaged, so few samples do.
    scene.cycles.samples = max(8, args.samples // 4)
    machine_light = bake_vertices(machines)
    log("machines baked")

    top = hall["range"]
    print("light percentiles", np.percentile(pixels, (5, 25, 50, 75, 95, 99.5)).round(2),
          "machines", np.percentile(machine_light, (5, 50, 95, 99.5)).round(2), "range", top)

    def pack(light):
        return np.round(np.sqrt(np.clip(light / top, 0, 1)) * 255).astype("u1")

    light_image = bpy.data.images.new("light8", args.size, args.size)
    light_image.colorspace_settings.name = "Non-Color"
    encoded = np.ones((args.size, args.size, 4), np.float32)
    encoded[..., :3] = pack(pixels) / 255
    light_image.pixels.foreach_set(encoded.ravel())
    light_image.filepath_raw = str(args.out / f"{args.hall}-light.png")
    light_image.file_format = "PNG"
    light_image.save()

    # One binary file: a mesh per material for big and small, then machine light.
    blob, meshes = bytearray(), []

    def put(array):
        offset = len(blob)
        raw = array.tobytes()
        blob.extend(raw + b"\0" * (-len(raw) % 4))
        return offset

    big_materials = np.array(big_materials)
    for i, name in enumerate(names):
        chosen = faces[big_materials == i]
        if len(chosen):
            used, corner = np.unique(chosen, return_inverse=True)
            corner = corner.reshape(-1, 4).astype("<u4")
            meshes.append({
                "material": name, "kind": "big", "vertices": len(used), "indices": corner.size * 6 // 4,
                "position": put(vertices[used].astype("<f4")),
                "uv": put(tile[used].astype("<f4")),
                "light": put(light_uv[used].astype("<f4")),
                "index": put(corner[:, [0, 1, 2, 0, 2, 3]].reshape(-1)),
            })
    all_v, all_t = np.concatenate(sv), np.concatenate(st)
    small_bytes = pack(small_light)
    for i, name in enumerate(names):
        triangles = [(f[0], f[k], f[k + 1]) for f, m in zip(sf, sm) if m == i
                     for k in range(1, len(f) - 1)]
        if not triangles:
            continue
        triangles = np.array(triangles)
        used, inverse = np.unique(triangles, return_inverse=True)
        light = np.column_stack([small_bytes[used], np.zeros(len(used), "u1")])
        meshes.append({
            "material": name, "kind": "small", "vertices": len(used), "indices": triangles.size,
            "position": put(all_v[used].astype("<f4")),
            "uv": put(all_t[used].astype("<f4")),
            "light": put(light.astype("u1")),
            "index": put(inverse.reshape(-1).astype("<u4")),
        })
    machine_bytes = pack(machine_light)
    exhibits = {}
    for key, part, start, count in spans:
        light = np.column_stack([machine_bytes[start:start + count], np.zeros(count, "u1")])
        exhibits.setdefault(key, {})[part] = put(light.astype("u1"))
    for spec in kit.materials.values():
        if spec["tex"]:
            spec["tex"] = texture_file(args.out, spec["tex"]).name
    (args.out / f"{args.hall}.bin").write_bytes(bytes(blob))
    (args.out / f"{args.hall}.json").write_text(json.dumps({
        "range": top, "materials": kit.materials, "meshes": meshes, "exhibitLight": exhibits,
        "exposure": hall["exposure"], "background": hall["background"],
        "screens": hall["screens"], "signs": hall["signs"], "view": hall.get("view", {}),
    }))
    log("written", round(len(blob) / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
