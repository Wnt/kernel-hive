"""Pack the exported exhibits into one compact file the viewer and Cycles share.

    blender -b --python blender/halls/pack_exhibits.py -- exhibits.json out-dir

Writes exhibits.bin / exhibits-index.json (one mesh per machine: position, atlas
uv, colour, "lit by itself" flag) and atlas.png. Placards are separate meshes, so
a hall may leave them out.
"""

import base64
import json
import sys
from pathlib import Path

import bpy
import numpy as np

ATLAS_W, ATLAS_H = 4096, 6144
MOST_TRIANGLES = 1900  # per part; a machine has one to three such parts
POSITION_SCALE = 8192.0  # int16 units per metre: +-4 m, 0.12 mm steps


def decode(entry, folder, index):
    path = folder / f"img-{index}.webp"
    path.write_bytes(base64.b64decode(entry["url"].split(",", 1)[1]))
    image = bpy.data.images.load(str(path))
    pixels = np.empty(image.size[0] * image.size[1] * 4, np.float32)
    image.pixels.foreach_get(pixels)
    pixels = pixels.reshape(image.size[1], image.size[0], 4)[::-1]  # top row first
    bpy.data.images.remove(image)
    return pixels


def shrink(pixels, width, height):
    """Box filter to the asked size (whole-pixel source spans)."""
    h, w = pixels.shape[:2]
    ys = np.linspace(0, h, height + 1).astype(int)
    xs = np.linspace(0, w, width + 1).astype(int)
    rows = np.add.reduceat(pixels, ys[:-1], axis=0) / np.diff(ys)[:, None, None]
    return np.add.reduceat(rows, xs[:-1], axis=1) / np.diff(xs)[None, :, None]


def pack_atlas(images, folder, wanted):
    """Shelf-pack every image; returns rects in uv space, v measured from the top."""
    sizes = {i: wanted(entry) for i, entry in enumerate(images)}
    order = sorted(sizes, key=lambda i: (-sizes[i][1], -sizes[i][0]))
    atlas = np.ones((ATLAS_H, ATLAS_W, 4), np.float32)
    x, y, shelf = 20, 2, 16  # the first 16 px corner stays white, for plain colours
    rects = {}
    for i in order:
        w, h = sizes[i]
        if x + w + 2 > ATLAS_W:
            x, y, shelf = 2, y + shelf + 4, 0
        if y + h + 2 > ATLAS_H:
            raise SystemExit(f"atlas full at image {i} of {len(order)}")
        pixels = shrink(decode(images[i], folder, i), w, h)
        atlas[y - 2:y + h + 2, x - 2:x + w + 2] = np.pad(pixels, ((2, 2), (2, 2), (0, 0)), "edge")
        rects[i] = (x / ATLAS_W, y / ATLAS_H, w / ATLAS_W, h / ATLAS_H)
        x += w + 4
        shelf = max(shelf, h)
    print("atlas used", round((y + shelf) / ATLAS_H, 2))
    out = bpy.data.images.new("atlas", ATLAS_W, ATLAS_H, alpha=False)
    atlas[..., 3] = 1
    out.pixels.foreach_set(atlas[::-1].ravel())
    out.filepath_raw = str(folder.parent / "atlas.png")
    out.file_format = "PNG"
    out.save()
    return rects


def simplify(position, uv, faces):
    """Dissolve what is flat, then collapse what is still dense."""
    # The export repeats a vertex per face corner; join them, keeping each corner's uv.
    corner_uv = uv[faces.ravel()]
    position, joined = np.unique(np.round(position, 5), axis=0, return_inverse=True)
    faces = joined.reshape(-1)[faces]
    whole = (faces[:, 0] != faces[:, 1]) & (faces[:, 1] != faces[:, 2]) & (faces[:, 0] != faces[:, 2])
    corner_uv = corner_uv.reshape(-1, 3, 2)[whole].reshape(-1, 2)
    faces = faces[whole]
    mesh = bpy.data.meshes.new("g")
    mesh.from_pydata(position.tolist(), [], faces.tolist())
    layer = mesh.uv_layers.new()
    layer.data.foreach_set("uv", corner_uv.astype(np.float32).ravel())
    ob = bpy.data.objects.new("g", mesh)
    bpy.context.collection.objects.link(ob)
    flat = ob.modifiers.new("flat", "DECIMATE")
    flat.decimate_type = "DISSOLVE"
    flat.angle_limit = np.radians(5.0)
    flat.delimit = {"UV"}
    ob.modifiers.new("tri", "TRIANGULATE")
    evaluated = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    left = len(evaluated.to_mesh().polygons)
    evaluated.to_mesh_clear()
    if left > MOST_TRIANGLES:
        ob.modifiers.new("dense", "DECIMATE").ratio = MOST_TRIANGLES / left
    done = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    count = len(done.polygons)
    verts = np.empty(len(done.vertices) * 3, np.float32)
    done.vertices.foreach_get("co", verts)
    corner = np.empty(len(done.loops), np.int32)
    done.loops.foreach_get("vertex_index", corner)
    uvs = np.empty(len(done.loops) * 2, np.float32)
    done.uv_layers[0].data.foreach_get("uv", uvs)
    # One vertex per distinct (vertex, uv) pair.
    key = np.column_stack([corner, np.round(uvs.reshape(-1, 2) * 8192).astype(np.int32)])
    _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(mesh)
    assert len(corner) == count * 3
    return (verts.reshape(-1, 3)[corner[first]], uvs.reshape(-1, 2)[first],
            inverse.reshape(-1, 3))


def srgb(linear):
    linear = np.clip(linear, 0, 1)
    return np.where(linear <= 0.0031308, linear * 12.92, 1.055 * linear ** (1 / 2.4) - 0.055)


def main():
    source, out = (Path(p) for p in sys.argv[sys.argv.index("--") + 1:])
    folder = out / "images"
    folder.mkdir(parents=True, exist_ok=True)
    data = json.loads(source.read_text())
    exhibits = [e for e in data["E"] if not e["key"].startswith("aula:")]

    screens = {m["map"]["i"] for m in data["M"] if m["map"] and m["screen"]}
    used = {data["M"][p["m"]]["map"]["i"] for e in exhibits for p in e["parts"]
            if data["M"][p["m"]]["map"]}
    images = [entry if i in used else None for i, entry in enumerate(data["I"])]
    remap = {}
    kept = []
    seen = {}
    for i, entry in enumerate(images):
        if entry is None:
            continue
        if entry["url"] not in seen:
            seen[entry["url"]] = len(kept)
            kept.append({**entry, "screen": i in screens})
        remap[i] = seen[entry["url"]]

    def wanted(entry):
        w, h = entry["w"], entry["h"]
        if entry["screen"]:
            target = 320
        elif (w, h) == (384, 544):
            target = 160  # placard
        elif w == h:
            target = 360  # a machine's own painted map
        else:
            target = 128  # nameplates and drive labels
        target = min(target, w)
        return target, max(1, round(h * target / w))

    rects = pack_atlas(kept, folder, wanted)
    simple = {}
    chunks, index = [], {}
    vertex_total = face_total = 0
    for exhibit in exhibits:
        parts = [p for p in exhibit["parts"]
                 if data["M"][p["m"]]["opacity"] > 0.5]
        body, card = parts[:-2], parts[-2:]
        entry = {}
        for name, group in (("body", body), ("card", card)):
            positions, uvs, colours, faces = [], [], [], []
            base = 0
            for part in group:
                geometry, material = data["G"][part["g"]], data["M"][part["m"]]
                if part["g"] not in simple:
                    p = np.array(geometry["p"], np.float32).reshape(-1, 3)
                    t = (np.array(geometry["uv"], np.float32).reshape(-1, 2)
                         if geometry["uv"] else np.zeros((len(p), 2), np.float32))
                    f = (np.array(geometry["i"], np.int32) if geometry["i"]
                         else np.arange(len(p), dtype=np.int32)).reshape(-1, 3)
                    simple[part["g"]] = simplify(p, t, f) if len(f) > 40 else (p, t, f)
                p, t, f = simple[part["g"]]
                matrix = np.array(part["x"]).reshape(4, 4).T
                p = p @ matrix[:3, :3].T + matrix[:3, 3]
                if np.linalg.det(matrix[:3, :3]) < 0:
                    f = f[:, ::-1]
                if material["map"]:
                    rx, ry, rw, rh = rects[remap[material["map"]["i"]]]
                    v = 1 - t[:, 1] if material["map"]["flipY"] else t[:, 1]
                    t = np.column_stack([rx + np.clip(t[:, 0], 0, 1) * rw,
                                         ry + np.clip(v, 0, 1) * rh])
                else:
                    t = np.tile((7 / ATLAS_W, 7 / ATLAS_H), (len(p), 1))
                colour = np.ones(4)
                colour[:3] = 1 if material["screen"] else srgb(np.array(material["color"]))
                colour[3] = 1 if material["screen"] else 0
                positions.append(p)
                uvs.append(t)
                colours.append(np.tile(colour, (len(p), 1)))
                faces.append(f + base)
                base += len(p)
            p, t, c, f = (np.concatenate(a) for a in (positions, uvs, colours, faces))
            assert np.abs(p).max() < 3.9, (exhibit["key"], np.abs(p).max(0))
            assert base < 65536
            blobs = (
                np.column_stack([np.round(p * POSITION_SCALE), np.zeros(base)]).astype("<i2"),
                np.round(t * 65535).astype("<u2"),
                np.round(c * 255).astype("u1"),
                f.astype("<u2"),
            )
            offset = sum(len(b) for b in chunks)
            for blob in blobs:
                raw = blob.tobytes()
                chunks.append(raw + b"\0" * (-len(raw) % 4))
            entry[name] = {"offset": offset, "vertices": base, "triangles": len(f)}
            vertex_total += base
            face_total += len(f)
        index[exhibit["key"]] = entry
    (out / "exhibits.bin").write_bytes(b"".join(chunks))
    (out / "exhibits-index.json").write_text(json.dumps(
        {"scale": POSITION_SCALE, "exhibits": index}))
    print(len(index), "exhibits", vertex_total, "vertices", face_total, "triangles",
          round((out / "exhibits.bin").stat().st_size / 1e6, 1), "MB")


main()
