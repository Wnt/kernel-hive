"""Bake one part of a concept for the walkable museum.

    blender -b --python blender/halls/cook.py -- <concept> <aula|room0..room7> <out-dir>
        [--size 4096] [--samples 96] [--gpu METAL] [--threads 8] [--font file.ttf] [--hq dir]

out-dir holds the old exhibits: exhibits.bin, exhibits-index.json, atlas.png.
Writes <part>.json, <part>.bin and <part>-light.png. Every part is complete in
itself (its machines are in the .bin), so the page can fetch them one by one.

--hq names the directory of the exact models and their manifest.json. A station
that has one casts the shadow of that model, and the page shows the exact model
instead of the old exhibit.
"""

import argparse
import importlib
import json
import math
import sys
import time
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import mathutils
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE / "concepts")]
import bake  # noqa: E402
import bare  # noqa: E402
import cables  # noqa: E402
import collection  # noqa: E402
import seams  # noqa: E402
from kit import Kit  # noqa: E402

DESK = 0.72  # the old exhibits are modelled on a desk, the exact ones from their feet up
AIM = 99.9  # percentile of the light that is still told apart from white
BRIGHTEST = 9  # a lamp's own patch may burn out; 256 steps stretched over it would leave bands elsewhere
HIDDEN = 0.3  # a point that sees this share of backs lies behind something
UNEVEN = 0.14  # how far inside its corners a loose flat face takes its light


def rows_of(piece):
    return piece[5] if len(piece) > 5 else 2


def grid_faces(count, rows, base):
    n = count // rows
    low = (np.arange(rows - 1)[:, None] * n + np.arange(n - 1)).ravel() + base
    return np.column_stack([low, low + 1, low + n + 1, low + n])


EDGE = 0.02  # points of the lightmap


def grid_uv(rect, swap, size, points, rows):
    """Along the rows and across them the light runs by distance."""
    grid = points.reshape(rows, -1, 3)

    def share(line):
        run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
        return run / max(run[-1], 1e-9)

    across = np.tile(share(grid.mean(0)), rows)
    up = np.repeat(share(grid.mean(1)), grid.shape[1])
    x, y, w, h = rect
    if swap:
        across, up = up, across
    # The middle of the outermost points lies just inside, or the baker may miss them.
    x0, y0, w, h = x + 0.5 - EDGE, y + 0.5 - EDGE, w - 1 + 2 * EDGE, h - 1 + 2 * EDGE
    return np.column_stack([(x0 + across * w) / size, (y0 + up * h) / size])


def big_pieces(kit, number, size):
    fine = [kit.materials[piece[0]].get("fine", 1) for piece in kit.big]
    rects, swap = bake.pack_lightmap([(*piece[:3], piece[3] * f, piece[4] * f) for piece, f in zip(kit.big, fine)], size)
    faces, which, light, base = [], [], [], 0
    for piece, rect, turned in zip(kit.big, rects, swap):
        made = grid_faces(len(piece[1]), rows_of(piece), base)
        faces.append(made)
        which.append(np.full(len(made), number[piece[0]]))
        light.append(grid_uv(rect, turned, size, piece[1], rows_of(piece)))
        base += len(piece[1])
    return {"points": np.concatenate([p[1] for p in kit.big]), "tile": np.concatenate([p[2] for p in kit.big]),
            "light": np.concatenate(light), "faces": np.concatenate(faces), "which": np.concatenate(which),
            "rects": rects, "swap": swap}


def small_pieces(kit, number):
    points, sample, tile, faces, which, base = [], [], [], [], [], 0
    for name, p, group, uv, flat in kit.small:
        faces += [[base + i for i in face] for face in group]
        which += [number[name]] * len(group)
        points.append(p)
        # The corners themselves mostly touch another surface, where it is pitch dark.
        sample.append(p + (p.mean(0) - p) * UNEVEN if flat else p)
        tile.append(uv)
        base += len(p)
    return {"points": np.concatenate(points), "sample": np.concatenate(sample), "tile": np.concatenate(tile),
            "faces": faces, "which": np.array(which)}


def bare_screen(p, colour, faces):
    """Flat panels have a pane of glass over the picture, black here: bring the picture before it."""
    screen = colour[:, 3] > 0.5
    lit = screen[faces[:, 0]]
    if not lit.any():
        return p
    a, b, c = p[faces[lit][0]]
    normal = np.cross(b - a, c - a)
    normal *= np.sign(normal[2]) / np.linalg.norm(normal)
    middle = p[screen].mean(0)
    a, b, c = (p[faces[~lit][:, i]] for i in range(3))
    across = np.cross(b - a, c - a)
    slope = across @ normal
    with np.errstate(divide="ignore", invalid="ignore"):
        ahead = ((a - middle) * across).sum(1) / slope
    hit = middle + np.nan_to_num(ahead)[:, None] * normal
    inside = np.abs(slope) > 1e-9
    for u, v in ((a, b), (b, c), (c, a)):
        inside &= (np.cross(v - u, hit - u) * across).sum(1) >= 0
    covers = ahead[inside & (ahead > 0) & (ahead < 0.04)]
    if len(covers):
        p = p.copy()
        p[screen] += normal * (covers.max() + 0.002)
    return p


def split_long(p, uv, colour, faces, longest=0.11):
    """The same surface with no edge longer than `longest` metres: a cabinet's side is
    two triangles, and the dark of one corner would run across the whole of it."""
    for _ in range(6):
        pairs = np.sort(faces[:, [0, 1, 1, 2, 2, 0]].reshape(-1, 2), axis=1)
        edges, which = np.unique(pairs, axis=0, return_inverse=True)
        long = np.linalg.norm(p[edges[:, 0]] - p[edges[:, 1]], axis=1) > longest
        if not long.any() or len(p) + long.sum() > 65000:
            break
        number = np.full(len(edges), -1)
        number[long] = len(p) + np.arange(long.sum())
        middle = number[which.reshape(-1, 3)]
        p, uv, colour = (np.concatenate([v, (v[edges[long, 0]] + v[edges[long, 1]]) / 2]) for v in (p, uv, colour))
        new = [faces[(middle < 0).all(1)]]
        for turn in range(3):  # each triangle turned so that the split edges come first
            f, m = np.roll(faces, -turn, 1), np.roll(middle, -turn, 1)
            one = (m[:, 0] >= 0) & (m[:, 1] < 0) & (m[:, 2] < 0)
            two = (m[:, 0] >= 0) & (m[:, 1] >= 0) & (m[:, 2] < 0)
            for at, corners in ((one, (0, 3, 2)), (one, (3, 1, 2)), (two, (3, 1, 4)), (two, (0, 3, 4)), (two, (0, 4, 2))):
                new.append(np.column_stack([f, m])[at][:, corners])
        all_ = (middle >= 0).all(1)
        for corners in ((0, 3, 5), (3, 1, 4), (5, 4, 2), (3, 4, 5)):
            new.append(np.column_stack([faces, middle])[all_][:, corners])
        faces = np.concatenate(new)
    return p, uv, colour, faces


def buried(p, faces, rays=20):
    """Which corners lie inside or right under another part of the same machine. No light
    gets there, and their dark would spread over the face they belong to."""
    tree = BVHTree.FromPolygons(p.tolist(), faces.tolist())
    a, b, c = (p[faces[:, i]] for i in range(3))
    across = np.cross(b - a, c - a)
    normal = np.zeros_like(p)
    for i in range(3):
        np.add.at(normal, faces[:, i], across)
    normal /= np.maximum(np.linalg.norm(normal, axis=1, keepdims=True), 1e-12)
    rng = np.random.default_rng(3)
    ball = rng.normal(size=(rays, 3))
    ball /= np.linalg.norm(ball, axis=1, keepdims=True)
    out = np.zeros(len(p), bool)
    for i, (at, n) in enumerate(zip(p, normal)):
        start, blocked = Vector(at + n * 0.0008), 0
        for way in ball * 0.98 + n:
            _, facing, _, far = tree.ray_cast(start, Vector(way).normalized(), 0.6)
            blocked += far is not None and (far < 0.012 or facing.dot(Vector(way)) > 0)
        out[i] = blocked > rays * 0.45
    return out


def spread(light, faces, dark):
    """Gives the buried corners the light of the nearest others on the same surface."""
    ends = np.concatenate([faces[:, [0, 1]], faces[:, [1, 2]], faces[:, [2, 0]]])
    ends = np.concatenate([ends, ends[:, ::-1]])
    light, dark = light.copy(), dark.copy()
    for _ in range(12):
        near = ends[dark[ends[:, 0]] & ~dark[ends[:, 1]]]
        if not len(near):
            break
        total, count = np.zeros_like(light), np.zeros(len(light))
        np.add.at(total, near[:, 0], light[near[:, 1]])
        np.add.at(count, near[:, 0], 1)
        got = count > 0
        light[got] = total[got] / count[got, None]
        dark[got] = False
    return light


def exhibit_pieces(helper, out, exact, cards):
    index, read = bake.read_exhibits(out)
    pieces = []
    blank = next(parts["card"] for parts in index.values() if "card" in parts)  # they are all alike
    for order, (station, frame) in enumerate(helper.machines):
        if station in collection.show():
            index[station] = {"card": blank}
        elif station in exact:  # a newer station has nothing among the old exhibits
            index.setdefault(station, {}).setdefault("card", blank)
        for part in ("body", "card") if cards else ("body",):
            entry = index.get(station, {}).get(part)
            if entry is None or (part == "body" and station in exact):
                continue
            p, uv, colour, faces = read(entry)
            if part == "body":
                p, uv, colour, faces = cables.relay(station, bare_screen(p, colour, faces), uv, colour, faces)
                p, uv, colour, faces = split_long(p, uv, colour, faces)
            elif helper.placed[order] in helper.cards:
                at, turn = helper.cards[helper.placed[order]]
                c, s = np.cos(turn), np.sin(turn)
                p = (p - (p[:, 0].mean(), p[:, 1].min(), p[:, 2].mean())) @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]]) + at
            elif station in helper.solid:
                p = p + collection.clear_card(p.min(0), p.max(0), helper.solid[station])
            data = b"".join([np.column_stack([np.round(p * helper.scale), np.zeros(len(p))]).astype("<i2").tobytes(),
                             np.round(uv * 65535).astype("<u2").tobytes(), np.round(colour * 255).astype("u1").tobytes(),
                             faces.astype("<u2").tobytes()])
            pieces.append({"order": order, "part": part, "points": p @ frame[:3, :3].T + frame[:3, 3],
                           "uv": np.column_stack([uv[:, 0], 1 - uv[:, 1]]), "colour": colour, "faces": faces,
                           "buried": buried(p, faces) if part == "body" else np.zeros(len(p), bool),
                           "raw": data})
    return pieces


# -- in Blender ---------------------------------------------------------------
def sign_piece(kit, sign, font, order):
    """Letters become a small mesh of their own, so they are lit like the rest."""
    curve = bpy.data.curves.new("sign", "FONT")
    curve.body = sign["text"]
    curve.align_x, curve.align_y = "CENTER", "CENTER"
    curve.size = sign["height"] * 1.4  # letters are about 0.7 of the size
    curve.extrude = sign.get("depth", 0.02) / 2
    curve.resolution_u = 8
    if font:
        curve.font = font
    ob = bpy.data.objects.new("sign", curve)
    bpy.context.scene.collection.objects.link(ob)
    mesh = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    p = np.empty(len(mesh.vertices) * 3)
    mesh.vertices.foreach_get("co", p)
    p = p.reshape(-1, 3)
    # The faces of a letter must not share corners with its edges, or their light runs together.
    # Round a bend the edges do share them, or each would show as a stripe.
    corners, faces, turns = [], [], {}
    for polygon in mesh.polygons:
        face = []
        for v in polygon.vertices:
            for normal, corner in turns.setdefault(v, []):
                if normal.dot(polygon.normal) > 0.75:
                    break
            else:
                corner = len(corners)
                corners.append(v)
                turns[v].append((polygon.normal.copy(), corner))
            face.append(corner)
        faces.append(tuple(face))
    p = p[corners]
    bpy.data.objects.remove(ob)
    name = kit.material(f"sign{order}", sign.get("color", "#ffffff"), emit=sign.get("emit", 0))
    with kit.at(*sign["pos"], sign.get("rotY", 0)):
        # A curve lies in x, y with its thickness along z: already the viewer's frame.
        kit.mesh(name, p, faces)


def see_through(material, alpha):
    tree = material.node_tree
    output = next(n for n in tree.nodes if n.type == "OUTPUT_MATERIAL")
    clear = tree.nodes.new("ShaderNodeBsdfTransparent")
    mix = tree.nodes.new("ShaderNodeMixShader")
    mix.inputs[0].default_value = 1 - alpha
    tree.links.new(output.inputs[0].links[0].from_socket, mix.inputs[1])
    tree.links.new(clear.outputs[0], mix.inputs[2])
    tree.links.new(mix.outputs[0], output.inputs[0])


def start(args, spec):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    if args.gpu:
        preferences = bpy.context.preferences.addons["cycles"].preferences
        preferences.compute_device_type = args.gpu
        preferences.get_devices()
        for device in preferences.devices:
            device.use = device.type != "CPU"  # the CPU beside it gains nothing
        scene.cycles.device = "GPU"
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = spec.get("bounces", 5)  # white shells live on light passed around
    scene.cycles.transparent_max_bounces = 24
    scene.cycles.sample_clamp_indirect = 4
    scene.cycles.use_light_tree = True
    scene.render.threads_mode = "FIXED"
    scene.render.threads = args.threads
    world = bpy.data.worlds.new("sky")
    scene.world = world
    world.use_nodes = True
    world.node_tree.nodes["Background"].inputs[0].default_value = (*spec.get("sky", (0, 0, 0)), 1)
    return scene


def lid_round(rims):
    """A black sheet round the rims of rooms, on a black box under them: it keeps the sky off the
    outside of the walls and is met by the light only."""
    every = np.concatenate(rims)
    (x0, high, z0), (x1, _, z1) = every.min(0) - 6, every.max(0) + 6
    high += 6
    corners = np.array([(x0, z0), (x1, z0), (x1, z1), (x0, z1)])
    # Points along its sides, for long slivers let light through.
    square = np.concatenate([a + (b - a) * np.linspace(0, 1, 12, endpoint=False)[:, None]
                             for a, b in zip(corners, np.roll(corners, -1, axis=0))])
    outer = np.column_stack([square[:, 0], np.full(len(square), high), square[:, 1]])
    flat = [[Vector((x, z, 0)) for x, _, z in line] for line in (outer, *rims)]
    faces = [tuple(face) for face in mathutils.geometry.tessellate_polygon(flat)]
    n, first = len(outer), len(outer) + len(every)
    faces += [(i, (i + 1) % n, first + (i + 1) % n, first + i) for i in range(n)] + [tuple(range(first, first + n))]
    return np.concatenate([outer, every, outer * (1, 0, 1) - (0, 1, 0)]), faces


def add_lights(scene, kit, spec):
    def add(kind, facing=None, at=(0, 0, 0), **settings):
        data = bpy.data.lights.new("light", kind)
        for name, value in settings.items():
            setattr(data, name, value)
        ob = bpy.data.objects.new("light", data)
        ob.location = bake.turned(at)
        if facing is not None:
            ob.rotation_euler = mathutils.Vector(bake.turned(facing)).to_track_quat("-Z", "Y").to_euler()
        scene.collection.objects.link(ob)

    for i, (centre, facing, w, h, watts, colour) in enumerate(kit.lights):
        add("AREA", facing, centre, shape="RECTANGLE", size=w, size_y=h, energy=watts, color=colour,
            spread=math.radians(kit.spreads.get(i, 180)))
    for centre, radius, watts, colour in kit.points:
        add("POINT", None, centre, shadow_soft_size=radius, energy=watts, color=colour)
    if "sun" in spec:  # facing, watts per square metre, colour
        facing, strength, colour = spec["sun"]
        add("SUN", facing, energy=strength, color=colour, angle=math.radians(1.5))
    for i, (points, colour, strength) in enumerate(kit.glow):
        material = bake.surface_material(f"glow{i}", {"color": "#ffffff", "emit": strength, "tex": None})
        material.node_tree.nodes["Emission"].inputs["Color"].default_value = (*colour, 1)
        bake.make_object(f"glow{i}", points, [tuple(range(len(points)))], [material], [0])


def add_exact(path, frame, inside):
    """The far version of an exact model, there only to cast its shadow."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=str(path))
    to_blender = mathutils.Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))
    lifted = frame.copy()
    lifted[:3, 3] += frame[:3, 1] * DESK
    lifted = lifted @ inside
    # The importer has turned the model to z up already.
    turn = to_blender @ mathutils.Matrix(lifted.tolist()) @ to_blender.inverted()
    for ob in set(bpy.data.objects) - before:
        if ob.parent is None:
            ob.matrix_world = turn @ ob.matrix_world


def hidden_from_room(scene, ob, size, target):
    """For each point of the lightmap, how much of what it sees is the back of something:
    much of it means that it lies behind a wall or inside another piece. Its light would
    creep out along the line where the two meet."""
    back = bpy.data.materials.new("back")
    back.use_nodes = True
    back.cycles.emission_sampling = "NONE"
    nodes, links = back.node_tree.nodes, back.node_tree.links
    nodes.clear()
    glow, plain, mix = (nodes.new(f"ShaderNode{kind}") for kind in ("Emission", "BsdfDiffuse", "MixShader"))
    plain.inputs["Color"].default_value = (1, 1, 1, 1)
    links.new(nodes.new("ShaderNodeNewGeometry").outputs["Backfacing"], mix.inputs[0])
    links.new(plain.outputs[0], mix.inputs[1])
    links.new(glow.outputs[0], mix.inputs[2])
    links.new(mix.outputs[0], nodes.new("ShaderNodeOutputMaterial").inputs[0])
    node = nodes.new("ShaderNodeTexImage")
    node.image = target
    nodes.active = node
    clear = bpy.data.materials.new("clear")
    clear.use_nodes = True
    clear.node_tree.nodes.clear()
    clear.node_tree.links.new(clear.node_tree.nodes.new("ShaderNodeBsdfTransparent").outputs[0],
                              clear.node_tree.nodes.new("ShaderNodeOutputMaterial").inputs[0])
    kept = [slot.material for slot in ob.material_slots]
    shown = {o: o.hide_render for o in scene.objects}
    for o in scene.objects:
        o.hide_render = o is not ob
    for slot in ob.material_slots:
        slot.material = clear if slot.material.name in ("glass", "sky") else back
    strength = scene.world.node_tree.nodes["Background"].inputs[1]
    bounces, strength.default_value, scene.cycles.max_bounces, scene.cycles.samples = scene.cycles.max_bounces, 0, 0, 48
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="IMAGE_TEXTURES")
    pixels = np.empty(size * size * 4, np.float32)
    target.pixels.foreach_get(pixels)
    strength.default_value, scene.cycles.max_bounces = 1, bounces
    for slot, material in zip(ob.material_slots, kept):
        slot.material = material
    for o, hidden in shown.items():
        o.hide_render = hidden
    return pixels.reshape(size, size, 4)[..., 0]


def covered(light, wide=7):
    """Where a thin thing lies on the surface: a dark line or spot narrower than `wide`
    points, almost without light. Its darkness would show beside the thing itself."""
    def slide(values, pick):
        for axis in (0, 1):
            padded = np.pad(values, [(wide // 2,) * 2 if a == axis else (0, 0) for a in (0, 1)], mode="edge")
            values = pick(np.lib.stride_tricks.sliding_window_view(padded, wide, axis=axis), axis=-1)
        return values

    bright = light.mean(axis=2)
    around = slide(slide(bright, np.max), np.min)
    # In a deep shadow every other point is that much darker than its neighbours, by noise alone.
    return (bright < 0.2 * around) & (around > 0.12)


def nearest(known):
    """For each point of one piece, the row and column of a known point close to it."""
    at = np.stack(np.indices(known.shape), axis=-1)
    if known.all() or not known.any():
        return at
    known = known.copy()
    while not known.all():
        before = known.copy()
        for axis, step in ((0, 1), (0, -1), (1, 1), (1, -1)):
            to, source = [slice(None)] * 2, [slice(None)] * 2
            to[axis], source[axis] = (slice(1, None), slice(None, -1)) if step > 0 else (slice(None, -1), slice(1, None))
            to, source = tuple(to), tuple(source)
            new = before[source] & ~known[to]
            at[to][new] = at[source][new]
            known[to] |= new
    return at


def grain(light, known, at, rng):
    """Fill what is unknown with its mirror image over the edge, noise and all. A smooth
    fill would look like a pattern to the denoiser, which then keeps the noise beside it."""
    lost = ~known
    if known.all() or not known.any():
        return
    size = np.array(known.shape)
    edge = at[lost]
    source = 2 * edge - np.argwhere(lost)
    for spread in (3, 6, 12, 0):
        source = np.clip(source, 0, size - 1)
        bad = ~known[tuple(source.T)]
        if not bad.any():
            break
        source[bad] = edge[bad] + (rng.integers(-spread, spread + 1, (bad.sum(), 2)) if spread else 0)
    light[lost] = light[tuple(source.T)]


def frame_pieces(pixels, rects, mirror):
    """Carry each piece on into the gap round it: neither the denoiser nor the page
    then mixes in the light of the piece next to it on the picture."""
    def inside(at, count):
        if mirror and count > 1:
            at = np.abs(at)
            at = np.where(at >= count, 2 * (count - 1) - at, at)
        return np.clip(at, 0, count - 1)

    g = bake.GAP // 2
    for x, y, w, h in rects:
        part = pixels[y:y + h, x:x + w].copy()
        y0, x0 = max(0, y - g), max(0, x - g)
        rows = inside(np.arange(y0, min(len(pixels), y + h + g)) - y, h)
        columns = inside(np.arange(x0, min(len(pixels), x + w + g)) - x, w)
        pixels[y0:y0 + len(rows), x0:x0 + len(columns)] = part[rows][:, columns]


def slanted(piece, rect, swap):
    """Whether the first and the last row of points of a piece slide sideways against the
    points of light next to them, as at the top of an arch. Such an edge needs its own
    light: that of its neighbour belongs further along."""
    rows = rows_of(piece)
    grid = piece[1].reshape(rows, -1, 3)
    wide, high = (rect[3], rect[2]) if swap else (rect[2], rect[3])
    middle = grid.mean(1)
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(middle, axis=0), axis=1))])
    found = []
    for line, step in ((0, 1), (-1, -1)):
        way = (run if step > 0 else run[-1] - run[::-1]) / max(run[-1], 1e-9)
        towards = grid[::step]
        i = min(int(np.searchsorted(way, 1 / (high - 1))), rows - 1)
        t = (1 / (high - 1) - way[i - 1]) / max(way[i] - way[i - 1], 1e-9)
        away = towards[i - 1] + (towards[i] - towards[i - 1]) * t - grid[line]
        along = np.gradient(grid[line], axis=0)
        length = np.linalg.norm(np.diff(grid[line], axis=0), axis=1).sum()
        sideways = (away * along).sum(1) / np.maximum(np.linalg.norm(along, axis=1), 1e-9)
        found.append(np.abs(sideways).max() > 1.5 * length / wide)
    return found


def smooth(pixels, rects):
    """Without noise. The denoiser now and then leaves a piece as grainy as it was, which
    one depends on what lies round it: take each from the picture that came out best."""
    turns = (lambda a: a, lambda a: a.transpose(1, 0, 2), lambda a: a[::-1, ::-1])  # each its own inverse
    tries = [turn(bake.denoise(np.ascontiguousarray(turn(pixels)))) for turn in turns]
    result = tries[0].copy()
    for x, y, w, h in rects:
        if min(w, h) < 4:
            continue
        parts = [a[y:y + h, x:x + w] for a in tries]
        rough = [sum(np.abs(np.diff(part, 2, axis)).mean() for axis in (0, 1)) for part in parts]
        result[y:y + h, x:x + w] = parts[int(np.argmin(rough))]
    return result


def clean(pixels, hidden, rects, pieces, swap):
    """The baked light without its noise and without what no visitor sees."""
    rng = np.random.default_rng(1)
    pixels = np.minimum(pixels, 40)  # a single stray bright point becomes a blot
    hidden = hidden.copy()
    for x, y, w, h in rects:
        if min(w, h) > 6:
            hidden[y:y + h, x:x + w] |= covered(pixels[y:y + h, x:x + w])
    # A point half behind something has too little light as well.
    wide = hidden.copy()
    for axis in (0, 1):
        for step in (1, -1, 2, -2):
            wide |= np.roll(hidden, step, axis)
    ways = []
    for (x, y, w, h), piece, turned in zip(rects, pieces, swap):
        known = ~wide[y:y + h, x:x + w]
        # The outermost points lie on the very edge, where another surface may begin.
        ends = [i for i, kept in zip((0, -1), slanted(piece, (x, y, w, h), turned)) if not kept]
        if h > 6:
            known[[0, -1] if turned else ends] = False
        if w > 6:
            known[:, ends if turned else [0, -1]] = False
        ways.append(nearest(known))
        grain(pixels[y:y + h, x:x + w], known, ways[-1], rng)
    frame_pieces(pixels, rects, mirror=True)
    pixels = smooth(pixels, rects)
    for (x, y, w, h), at in zip(rects, ways):
        pixels[y:y + h, x:x + w] = pixels[y:y + h, x:x + w][at[..., 0], at[..., 1]]
    seams.blend(pixels, pieces, rects, swap, hidden)
    frame_pieces(pixels, rects, mirror=False)
    return pixels


def cook(args, kit, spec, names, big, small, exhibits, exact, helper, log):
    """Light for the big pieces' picture, the small ones' and the machines' vertices."""
    scene = start(args, spec)
    materials = [bake.surface_material(name, kit.materials[name]) for name in names]
    for material, name in zip(materials, names):
        alpha = kit.materials[name].get("alpha", 1)
        if alpha < 1:
            see_through(material, alpha)
    ob = bake.make_object("big", big["points"], big["faces"].tolist(), materials, big["which"], big["tile"])
    layer = ob.data.uv_layers.new(name="light")
    layer.data.foreach_set("uv", big["light"][big["faces"].ravel()].astype(np.float32).ravel())
    ob.data.polygons.foreach_set("use_smooth", np.ones(len(big["faces"]), bool))
    small_ob = bake.make_object("small", small["sample"], small["faces"], materials, small["which"], small["tile"])
    machines = None
    if exhibits:
        lit, screen = bake.exhibit_materials(args.out, spec.get("screens", 1.0))
        starts = np.cumsum([0] + [len(e["points"]) for e in exhibits])
        faces = np.concatenate([e["faces"] + s for e, s in zip(exhibits, starts)])
        colour = np.concatenate([e["colour"] for e in exhibits])
        # A card's foot touches the table, where it is pitch dark.
        points = [e["points"] + (e["points"].mean(0) - e["points"]) * (UNEVEN if e["part"] == "card" else 0)
                  for e in exhibits]
        machines = bake.make_object("machines", np.concatenate(points), faces.tolist(),
                                    [lit, screen], (colour[faces[:, 0], 3] > 0.5).astype(int),
                                    np.concatenate([e["uv"] for e in exhibits]))
        machines.data.polygons.foreach_set("use_smooth", np.ones(len(faces), bool))
        albedo = machines.data.color_attributes.new("albedo", "BYTE_COLOR", "POINT")
        albedo.data.foreach_set("color_srgb", colour.astype(np.float32).ravel())
    if "lid" in spec:
        sheet, sides = lid_round(spec["lid"])
        black = bpy.data.materials.new("lid")
        black.use_nodes = True
        black.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0, 0, 0, 1)
        bake.make_object("lid", sheet, sides, [black], np.zeros(len(sides), int))
    others = set(scene.objects)
    for station, frame in helper.machines:
        for path, inside in exact.get(station, ()):
            add_exact(path, frame, inside)
    models = set(scene.objects) - others | ({machines} if machines else set())
    add_lights(scene, kit, spec)

    target = bpy.data.images.new("target", args.size, args.size, float_buffer=True)
    target.colorspace_settings.name = "Non-Color"
    for material in materials:
        node = material.node_tree.nodes.new("ShaderNodeTexImage")
        node.image = target
        material.node_tree.nodes.active = node
    ob.data.uv_layers.active = ob.data.uv_layers["light"]
    scene.render.bake.margin = 2
    scene.render.bake.margin_type = "EXTEND"
    scene.cycles.samples = args.samples
    bake.select(ob)
    bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="IMAGE_TEXTURES")

    def taken():
        pixels = np.empty(args.size * args.size * 4, np.float32)
        target.pixels.foreach_get(pixels)
        return pixels.reshape(args.size, args.size, 4)[..., :3].copy()

    pixels = taken()
    log("lightmap baked")
    empty, found = None, stood_on(helper, exhibits, big, args.size)
    if found:
        uv, wanted = bare.uv_of(big, {"size": args.size, "found": found})
        layer.data.foreach_set("uv", uv.astype(np.float32).ravel())
        for model in models:
            model.hide_render = True
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"DIRECT", "INDIRECT"}, target="IMAGE_TEXTURES")
        empty = np.where(wanted[..., None], taken(), pixels)
        for model in models:
            model.hide_render = False
        layer.data.foreach_set("uv", big["light"][big["faces"].ravel()].astype(np.float32).ravel())
        log("lightmap without the machines baked")
    hidden = hidden_from_room(scene, ob, args.size, target) > HIDDEN
    if args.keep:
        np.savez(args.out / f"{args.part}-raw.npz", light=pixels.astype(np.float16), hidden=hidden, rects=big["rects"])
    pixels = clean(pixels, hidden, big["rects"], kit.big, big["swap"])
    patches = []
    if found:
        empty = clean(empty, hidden, big["rects"], kit.big, big["swap"])
        patches = bare.cut(found, pixels, empty, helper.placed)
    log("lightmap cleaned")
    bpy.context.window.scene = scene
    scene.cycles.samples = args.samples * 4  # nothing smooths these afterwards
    small_light = bake.bake_vertices(small_ob)
    log("furniture baked")
    # Several face corners meet in each vertex and are averaged, so few samples do.
    scene.cycles.samples = max(8, args.samples // 2)
    machine_light = bake.bake_vertices(machines) if machines else np.zeros((0, 3))
    if machines:
        machine_light = spread(machine_light, faces, np.concatenate([e["buried"] for e in exhibits]))
    log("machines baked")
    return pixels, small_light, machine_light, patches


def stood_on(helper, exhibits, big, size):
    """Where the exact models and their cards keep the light off what they stand on."""
    machines, cards = [], {e["order"]: e["points"] for e in exhibits if e["part"] == "card"}
    for order, (station, frame) in enumerate(helper.machines):
        if station in helper.boxes:
            feet = frame.copy()
            feet[:3, 3] += frame[:3, 1] * DESK
            box = np.array(helper.boxes[station])
            if order in cards:
                card = (cards[order] - feet[:3, 3]) @ feet[:3, :3]
                box = np.array([np.minimum(box[0], card.min(0)), np.maximum(box[1], card.max(0))])
            machines.append((order, feet, box))
    return bare.weights(big, machines, size)


def save_light(path, encoded):
    high, wide = encoded.shape[:2]
    image = bpy.data.images.new("light8", wide, high)
    image.colorspace_settings.name = "Non-Color"
    pixels = np.ones((high, wide, 4), np.float32)
    pixels[..., :3] = encoded / 255
    image.pixels.foreach_set(pixels.ravel())
    image.filepath_raw = str(path)
    image.file_format = "PNG"
    image.save()


def triangles(points, face):
    if len(face) < 5:
        return [(face[0], face[k], face[k + 1]) for k in range(1, len(face) - 1)]
    corners = [mathutils.Vector(points[i]) for i in face]
    return [tuple(face[i] for i in t) for t in mathutils.geometry.tessellate_polygon([corners])]


# -- the files ----------------------------------------------------------------
def write(args, kit, spec, names, big, small, exhibits, helper, lights, save=save_light):
    pixels, small_light, machine_light, patches = lights
    everything = np.concatenate([pixels.reshape(-1, 3)[::7], small_light])
    top = float(np.clip(np.percentile(everything, AIM), 1, BRIGHTEST))
    print("light", np.percentile(everything, (5, 25, 50, 75, 95, 99, AIM)).round(2), "range", round(top, 2))

    def pack(light):
        return np.round(np.sqrt(np.clip(light / top, 0, 1)) * 255).astype("u1")

    save(args.out / f"{args.part}-light.png", pack(pixels))
    for entry, light in patches:
        save(args.out / f"{args.part}-{entry['file']}.png", pack(light))
    blob, meshes, dark = bytearray(), [], {}

    def put(array):
        offset = len(blob)
        raw = array if isinstance(array, bytes) else array.tobytes()
        blob.extend(raw + b"\0" * (-len(raw) % 4))
        return offset

    def squeeze(values):
        """16 bits a number, between the least and the greatest of its column."""
        low, high = values.min(0), values.max(0)
        step = np.maximum(high - low, 1e-9) / 65535
        return {"offset": put(np.round((values - low) / step).astype("<u2")),
                "low": low.tolist(), "step": step.tolist()}

    def add(name, kind, points, tile, light, triangles):
        used, corner = np.unique(triangles, return_inverse=True)
        meshes.append({"material": name, "kind": kind, "vertices": len(used), "indices": int(triangles.size),
                       "position": squeeze(points[used]), "uv": squeeze(tile[used]),
                       "light": squeeze(light[used]) if kind == "big" else put(light[used]),
                       "index": put(corner.reshape(-1).astype("<u2" if len(used) < 65536 else "<u4"))})

    def with_alpha(light):
        return np.column_stack([light, np.zeros(len(light), "u1")])

    small_bytes = with_alpha(pack(small_light))
    # A band that faces the wrong way takes its light from inside, and shows as a black line.
    for i, name in enumerate(names):
        for f in (f for f, m in zip(small["faces"], small["which"]) if m == i):
            if small_light[list(f)].max() < 0.004:
                dark[name] = dark.get(name, 0) + 1
    if dark:
        print("black small faces:", dark)
    for i, name in enumerate(names):
        chosen = big["faces"][big["which"] == i]
        if len(chosen):
            add(name, "big", big["points"], big["tile"], big["light"], chosen[:, [0, 1, 2, 0, 2, 3]])
        fans = [t for f, m in zip(small["faces"], small["which"]) if m == i for t in triangles(small["points"], f)]
        if fans:
            add(name, "small", small["points"], small["tile"], small_bytes, np.array(fans))

    machines = []
    for key, (station, frame) in zip(helper.placed, helper.machines):
        about = helper.about[station]
        machines.append({"key": key, "id": station, "name": about["name"], "year": about["year"],
                         "floor": station in helper.floor,  # its feet are not at table height
                         "matrix": frame.T.ravel().round(5).tolist()}  # column by column, as three.js has it
                        | ({"station": False} if station in collection.show() else {}))
    start = 0
    for piece in exhibits:
        n = len(piece["points"])
        machines[piece["order"]][piece["part"]] = {
            "offset": put(piece["raw"]), "vertices": n, "triangles": len(piece["faces"]),
            "light": put(with_alpha(pack(machine_light[start:start + n])))}
        start += n
    materials = {}
    for name, material in kit.materials.items():
        tex = material["tex"]
        materials[name] = material | {"tex": bake.texture_file(tex).name if tex else None}
    # The page draws the lamps, which have no geometry, into the exact models' surroundings.
    lamps = [{"at": centre.round(3).tolist(), "facing": np.asarray(facing).round(4).tolist(), "size": [w, h],
              "watts": watts, "color": list(colour)} for centre, facing, w, h, watts, colour in kit.lights]
    lamps += [{"at": centre.round(3).tolist(), "radius": radius, "watts": watts, "color": list(colour)}
              for centre, radius, watts, colour in kit.points]
    (args.out / f"{args.part}.bin").write_bytes(bytes(blob))
    (args.out / f"{args.part}.json").write_text(json.dumps({
        "range": top, "scale": helper.scale, "materials": materials, "meshes": meshes, "machines": machines,
        "exposure": spec.get("exposure", 0), "sky": spec.get("sky", (0, 0, 0)), "screens": spec.get("screens", 1),
        "place": spec.get("place", {"pos": [0, 0, 0], "rotY": 0}), "walk": spec.get("walk"), "lamps": lamps,
        **({"sun": {"way": list(spec["sun"][0]), "color": list(spec["sun"][2])}} if "sun" in spec else {}),
        "bare": [entry | {"file": f"{args.part}-{entry['file']}.webp"} for entry, _ in patches]}))
    return len(blob)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("concept")
    parser.add_argument("part", help="aula, or room0 to room7")
    parser.add_argument("out", type=Path)
    parser.add_argument("--size", type=int, default=4096)
    parser.add_argument("--samples", type=int, default=96)
    parser.add_argument("--threads", type=int, default=8)
    parser.add_argument("--gpu", choices=("METAL", "OPTIX", "CUDA", "HIP"))
    parser.add_argument("--font", help="a .ttf for the signs")
    parser.add_argument("--hq", type=Path, help="directory of the exact models")
    parser.add_argument("--keep", action="store_true", help="also save the light as it was before the denoiser")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:])
    started = time.time()

    def log(*words):
        print(f"[{time.time() - started:5.0f}s]", *words, flush=True)

    bpy.ops.wm.read_factory_settings(use_empty=True)
    exact = collection.exact_pieces(args.hq, args.part == "aula") if args.hq else {}
    helper = (collection.Helper(args.out, exact, collection.boxes(args.hq, args.part == "aula"), collection.standing(args.hq),
                                collection.solid_parts(args.hq, args.part == "aula"), collection.loose_ends(args.hq)) if args.hq
              else collection.Helper(args.out))
    kit = Kit()
    concept = importlib.import_module(args.concept)
    spec = concept.aula(kit, helper) if args.part == "aula" else concept.room(kit, helper, int(args.part[4:]))
    font = bpy.data.fonts.load(args.font) if args.font else None
    for order, sign in enumerate(spec.get("signs", [])):
        sign_piece(kit, sign, font, order)

    names = list(kit.materials)
    foot = getattr(concept, "FOOT", None)
    number = {name: i for i, name in enumerate(names)}
    big, small = big_pieces(kit, number, args.size), small_pieces(kit, number)
    exhibits = exhibit_pieces(helper, args.out, exact, spec.get("cards", True))
    log(len(kit.big), "big,", len(small["faces"]), "small faces,", len(helper.machines), "machines")
    lights = cook(args, kit, spec, names, big, small, exhibits, exact, helper, log)
    if foot:  # no slit under the walls
        low = np.abs(big["points"][:, 1] - foot) < 1e-6
        big["points"][low, 1] = -0.02
    size = write(args, kit, spec, names, big, small, exhibits, helper, lights)
    log("written", round(size / 1e6, 1), "MB")


if __name__ == "__main__":
    main()
