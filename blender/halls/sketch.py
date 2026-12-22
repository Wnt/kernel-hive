"""Draw quick pictures of a concept: stills and look-around panoramas.

    blender -b --python blender/halls/sketch.py -- <concept> <out-dir>
        [--part aula|room] [--only VIEW,VIEW] [--width 960] [--samples 48]
        [--pano] [--threads 8] [--gpu METAL] [--font file.ttf]

A concept is blender/halls/concepts/<concept>.py with two functions, aula(kit,
helper) and room(kit, helper). See concepts/README.md for what they return.
Writes <out>/sketches/<concept>-<part>-<view>.png, or -pano.png.
"""

import argparse
import importlib
import json
import math
import sys
import time
from pathlib import Path

import bpy
import mathutils
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "concepts")]
import bake  # noqa: E402
from kit import Kit  # noqa: E402


class Helper:
    """What a concept needs to know about the collection."""

    def __init__(self, layout):
        self.layout = layout
        self.rooms = layout["museum"]["rooms"]
        self.by_key = {m["key"]: m for m in layout["museum"]["machines"]}
        self.machines = []
        self.towers = set()  # ids of machines with a cabinet standing on the floor

    def keys(self, room):
        """The machines of one era, oldest first."""
        return [m["key"] for m in self.layout["museum"]["machines"] if m["room"] == room]

    def machine(self, kit, key, x, y, z, ry=0.0):
        """Stand a machine at x, z on a top at height y. It faces +z and is about
        1.2 m wide with its card, 0.8 deep and 0.4 high above the top. Those with
        a tower need free space down to y - 0.72 on their right, x 0.4 to 0.76."""
        # The exported machines are modelled as standing on a 0.72 m desk.
        with kit.at(x, y - 0.72, z, ry):
            frame = kit.stack[-1].copy()
        self.machines.append((self.by_key[key]["id"], frame))


def finish(material, spec):
    """Add a mirror coat or transparency to a plain material."""
    if "gloss" not in spec:
        return
    tree = material.node_tree
    output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    shader = output.inputs[0].links[0].from_socket
    for kind, amount in (("ShaderNodeBsdfGlossy", spec["gloss"]),
                         ("ShaderNodeBsdfTransparent", 1 - spec["alpha"])):
        if amount:
            other = tree.nodes.new(kind)
            if "Roughness" in other.inputs:
                other.inputs["Roughness"].default_value = 0.06
            mix = tree.nodes.new("ShaderNodeMixShader")
            mix.inputs[0].default_value = amount
            tree.links.new(shader, mix.inputs[1])
            tree.links.new(other.outputs[0], mix.inputs[2])
            shader = mix.outputs[0]
    tree.links.new(shader, output.inputs[0])


def add_geometry(kit, out):
    names = list(kit.materials)
    materials = []
    for name in names:
        materials.append(bake.surface_material(name, kit.materials[name], out))
        finish(materials[-1], kit.materials[name])
    number = {name: i for i, name in enumerate(names)}
    vertices, faces, which, tile, base = [], [], [], [], 0
    for name, points, uv, _, _, rows in kit.big:
        faces += bake.band_faces(points, rows, base)
        which += [number[name]] * (len(faces) - len(which))
        vertices.append(points)
        tile.append(uv)
        base += len(points)
    if faces:
        big = bake.make_object("big", np.concatenate(vertices), faces, materials, which, np.concatenate(tile))
        big.data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
    vertices, faces, which, tile, base = [], [], [], [], 0
    for name, points, group, uv, _ in kit.small:
        faces += [[base + i for i in face] for face in group]
        which += [number[name]] * len(group)
        vertices.append(points)
        tile.append(uv)
        base += len(points)
    if faces:
        small = bake.make_object("small", np.concatenate(vertices), faces, materials, which, np.concatenate(tile))
        small.data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        small.data.set_sharp_from_angle(angle=math.radians(35))


def add_machines(helper, out, screens, cards):
    index, read = bake.read_exhibits(out)
    lit, screen = bake.exhibit_materials(out, screens)
    v, t, c, f, m, base = [], [], [], [], [], 0
    for exhibit, frame in helper.machines:
        for part in ("body", "card") if cards else ("body",):
            p, uv, colour, face = read(index[exhibit][part])
            v.append(p @ frame[:3, :3].T + frame[:3, 3])
            t.append(np.column_stack([uv[:, 0], 1 - uv[:, 1]]))
            c.append(colour)
            f.append(face + base)
            m.append((colour[face[:, 0], 3] > 0.5).astype(int))
            base += len(p)
    if not v:
        return
    ob = bake.make_object("machines", np.concatenate(v), np.concatenate(f).tolist(), [lit, screen],
                          np.concatenate(m), np.concatenate(t))
    albedo = ob.data.color_attributes.new("albedo", "BYTE_COLOR", "POINT")
    albedo.data.foreach_set("color_srgb", np.concatenate(c).astype(np.float32).ravel())


def link(ob):
    bpy.context.scene.collection.objects.link(ob)
    return ob


def add_lights(kit):
    for centre, facing, w, h, watts, colour in kit.lights:
        data = bpy.data.lights.new("area", "AREA")
        data.shape, data.size, data.size_y = "RECTANGLE", w, h
        data.energy, data.color = watts, colour
        ob = link(bpy.data.objects.new("area", data))
        ob.location = bake.turned(centre)
        ob.rotation_euler = mathutils.Vector(bake.turned(facing)).to_track_quat("-Z", "Y").to_euler()
        ob.visible_camera = False
        ob.visible_glossy = False  # its fitting is what a polished floor should show
    for centre, radius, watts, colour in kit.points:
        data = bpy.data.lights.new("point", "POINT")
        data.shadow_soft_size, data.energy, data.color = radius, watts, colour
        link(bpy.data.objects.new("point", data)).location = bake.turned(centre)


def add_sign(sign, font):
    """{text, pos, rotY, height, color, emit, depth}: letters centred on pos, facing +z."""
    curve = bpy.data.curves.new("sign", "FONT")
    curve.body = sign["text"]
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.size = sign["height"] * 1.4  # letters are about 0.7 of the size
    curve.extrude = sign.get("depth", 0.02) / 2
    if font:
        curve.font = font
    spec = {"color": sign.get("color", "#ffffff"), "emit": sign.get("emit", 0), "tex": None}
    curve.materials.append(bake.surface_material("sign", spec))
    ob = link(bpy.data.objects.new("sign", curve))
    ob.location = bake.turned(sign["pos"])
    ob.rotation_euler = (math.pi / 2, 0, sign.get("rotY", 0))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("concept")
    parser.add_argument("out", type=Path)
    parser.add_argument("--part", choices=("aula", "room"), default="aula")
    parser.add_argument("--era", type=int, help="which era's room, 0 to 7")
    parser.add_argument("--only", help="views to draw, separated by commas")
    parser.add_argument("--width", type=int, default=960)
    parser.add_argument("--samples", type=int, default=48)
    parser.add_argument("--pano", action="store_true", help="the whole sphere, width by width / 2")
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--gpu", choices=("METAL", "OPTIX", "CUDA", "HIP"))
    parser.add_argument("--font", help="a .ttf for the signs")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    started = time.time()

    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    helper = Helper(json.loads((args.out / "layout.json").read_text()))
    index, read = bake.read_exhibits(args.out)
    helper.towers = {i for i, parts in index.items() if read(parts["body"])[0][:, 1].min() < 0.6}
    kit = Kit()
    spec = getattr(importlib.import_module(args.concept), args.part)(
        kit, helper, *([] if args.era is None else [args.era]))
    add_geometry(kit, args.out)
    add_machines(helper, args.out, spec.get("screens", 1.0), spec.get("cards", True))
    add_lights(kit)
    for i, (points, colour, strength) in enumerate(kit.glow):  # light through a doorway to the next hall
        material = bake.surface_material(f"glow{i}", {"color": "#ffffff", "emit": strength, "tex": None})
        material.node_tree.nodes["Emission"].inputs["Color"].default_value = (*colour, 1)
        bake.make_object(f"glow{i}", points, [(0, 1, 2, 3)], [material], [0])
    font = bpy.data.fonts.load(args.font) if args.font else None
    for sign in spec.get("signs", []):
        add_sign(sign, font)

    world = bpy.data.worlds.new("sky")
    scene.world = world
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs[0].default_value = (*spec.get("sky", (0, 0, 0)), 1)
    if "sun" in spec:  # facing, watts per square metre, colour
        facing, strength, colour = spec["sun"]
        data = bpy.data.lights.new("sun", "SUN")
        data.energy, data.color, data.angle = strength, colour, math.radians(1.5)
        ob = link(bpy.data.objects.new("sun", data))
        ob.rotation_euler = mathutils.Vector(bake.turned(facing)).to_track_quat("-Z", "Y").to_euler()

    scene.render.engine = "CYCLES"
    if args.gpu:
        preferences = bpy.context.preferences.addons["cycles"].preferences
        preferences.compute_device_type = args.gpu
        preferences.get_devices()
        for device in preferences.devices:
            device.use = device.type != "CPU"  # the CPU beside it gains nothing
        scene.cycles.device = "GPU"
        print("drawing on", ", ".join(d.name for d in preferences.devices if d.use), flush=True)
    scene.cycles.samples = args.samples
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 4
    scene.cycles.transparent_max_bounces = 24  # glass behind glass
    scene.cycles.sample_clamp_indirect = 8
    scene.cycles.use_light_tree = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = args.threads
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = spec.get("look", "AgX - Medium High Contrast")
    scene.view_settings.exposure = spec.get("exposure", 0.0)

    folder = args.out / "sketches"
    folder.mkdir(exist_ok=True)
    camera = link(bpy.data.objects.new("camera", bpy.data.cameras.new("camera")))
    scene.camera = camera
    views = spec["views"]
    chosen = args.only.split(",") if args.only else list(views)
    if args.pano:
        chosen = chosen[:1]
    for name in chosen:
        eye, at, fov = views[name]
        direction = np.asarray(at, float) - np.asarray(eye, float)
        data = camera.data
        if args.pano:
            direction[1] = 0  # the horizon stays level
            data.type = "PANO"
            # Blender 5 moved this from the Cycles add-on to the camera itself.
            (data if hasattr(data, "panorama_type") else data.cycles).panorama_type = "EQUIRECTANGULAR"
        else:
            data.type = "PERSP"
            data.sensor_fit = "VERTICAL"
            data.angle_y = math.radians(fov)
        data.clip_start, data.clip_end = 0.05, 500
        camera.location = bake.turned(eye)
        camera.rotation_euler = mathutils.Vector(bake.turned(direction)).to_track_quat("-Z", "Y").to_euler()
        scene.render.resolution_x = args.width
        scene.render.resolution_y = args.width // 2 if args.pano else args.width * 9 // 16
        scene.render.resolution_percentage = 100
        scene.render.image_settings.file_format = "PNG"
        scene.render.filepath = str(folder / f"{args.concept}-{args.part}{'' if args.era is None else args.era}-{'pano' if args.pano else name}.png")
        bpy.ops.render.render(write_still=True)
        print(f"[{time.time() - started:5.0f}s] {scene.render.filepath}", flush=True)


main()
