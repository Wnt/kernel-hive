"""What sketch.py and cook.py share: materials, meshes, the packed old exhibits
and baking light with Cycles."""

import json
import math
from pathlib import Path

import bpy
import numpy as np

TEX = Path(__file__).resolve().parent / "tex"
GAP = 6  # pixels between two pieces on the lightmap


def texture_file(name):
    return TEX / Path(name).name


def linear(hexa):
    c = np.array([int(hexa[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def turned(points):
    """Viewer frame (y up) to Blender frame (z up)."""
    p = np.asarray(points)
    return np.stack([p[..., 0], -p[..., 2], p[..., 1]], axis=-1)


def surface_material(name, spec):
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
            image.image = bpy.data.images.load(str(texture_file(spec["tex"])), check_existing=True)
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
            pw = min(size - GAP, int(math.ceil(long[i] * density)) + 2)
            ph = int(math.ceil(short[i] * density)) + 2
            if x + pw + GAP > size:
                x, y, shelf = 0, y + shelf + GAP, 0
            if y + ph + GAP > size or pw + GAP > size:
                return None
            rects[i] = (x + GAP // 2, y + GAP // 2, pw, ph)
            x += pw + GAP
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
    bpy.ops.render.render(write_still=True, scene=scene.name)  # a second one gets another name
    result = bpy.data.images.load(path)
    out = np.empty(size * size * 4, np.float32)
    result.pixels.foreach_get(out)
    return np.maximum(out.reshape(size, size, 4)[..., :3], 0)
