"""Leads the cables of the exact models that stand on a table with a foot: down to its top, where they go
into a hole, and from the machine down behind it into an outlet in the floor. concepts/kaari.py draws the
holes and the outlet. The model whole stands on an ordinary desk, over whose rear edge its leads hang.

    uv run --with numpy python blender/halls/cut_leads.py <folder of the exact models>

Writes <model>_foot.near.glb and .far.glb, and prints where the leads were cut, in the frame of the machine.
"""

import json
import struct
import sys
from pathlib import Path

import numpy as np

TOP = 720.0
# Millimetres. Model -> where it stands beside its machine, what is kept of its leads there (from this x on), and the outlet.
SETS = {"tdz2000": ({"mon_interview21": (-1000, TOP, -170), "set_tdz2000": (-1000, TOP, 0), "jaz1gb": (-600, TOP, -60)}, -95.0, (-352.0, 14.0, -470.0))}
STEPS, SIDES, THICK = 26, 6, 3.6
TYPES = {5123: "<u2", 5125: "<u4", 5126: "<f4"}


def centres(points, near):
    """The middles of points that lie together."""
    left, found = points, []
    while len(left):
        group = left[:1]
        while True:
            more = left[(np.linalg.norm(left[:, None] - group[None], axis=2) < near).any(1)]
            if len(more) == len(group):
                break
            group = more
        found.append(group.mean(0).round(1).tolist())
        left = left[(np.linalg.norm(left[:, None] - group[None], axis=2) >= near).all(1)]
    return found


def tube(start, outlet, side):
    """A lead from where it was cut into the outlet: points, normals, and corners by the points' numbers."""
    a, floor = np.array(start), 6.0
    out = np.array(outlet)
    knots = np.array([a, a * (1, 0.55, 1) - (4, 0, 6), (a[0] - 22, 60, (a[2] - 440) / 2), (a[0] - 60, floor, -430 + side),
                      (a[0] - 150, floor, -448 + side * 0.8), out + (45, -4, side * 0.4), out])  # fmt: skip
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(knots, axis=0), axis=1) ** 0.5)])
    line = []
    for t in np.linspace(0, run[-1], STEPS):  # Catmull and Rom's curve through the knots
        i = int(np.clip(np.searchsorted(run, t, "right") - 1, 0, len(knots) - 2))
        p = [knots[np.clip(k, 0, len(knots) - 1)] for k in range(i - 1, i + 3)]
        u = (t - run[i]) / (run[i + 1] - run[i])
        line.append(0.5 * (2 * p[1] + (p[2] - p[0]) * u + (2 * p[0] - 5 * p[1] + 4 * p[2] - p[3]) * u**2 + (3 * p[1] - p[0] - 3 * p[2] + p[3]) * u**3))
    line = np.array(line)
    line[:, 1] = np.maximum(line[:, 1], THICK)
    ahead = np.gradient(line, axis=0)
    ahead /= np.linalg.norm(ahead, axis=1, keepdims=True)
    across = np.cross(ahead, (0.3, 0.1, 1.0))
    across /= np.linalg.norm(across, axis=1, keepdims=True)
    up = np.cross(across, ahead)
    turn = np.linspace(0, 2 * np.pi, SIDES, endpoint=False)[None, :, None]
    normals = across[:, None] * np.cos(turn) + up[:, None] * np.sin(turn)
    points = line[:, None] + normals * THICK
    corner = np.arange(STEPS * SIDES).reshape(STEPS, SIDES)
    p, q, r, s = corner[:-1], np.roll(corner, -1, 1)[:-1], np.roll(corner, -1, 1)[1:], corner[1:]
    faces = np.stack([p, q, r, p, r, s], -1).reshape(-1, 3)
    (a, b, c), out = points.reshape(-1, 3)[faces[0]], normals.reshape(-1, 3)[faces[0, 0]]
    return points.reshape(-1, 3), normals.reshape(-1, 3), faces if np.cross(b - a, c - a) @ out > 0 else faces[:, ::-1]


def cut(source, target, at, behind, outlet, first):
    data = source.read_bytes()
    size = struct.unpack_from("<I", data, 12)[0]
    gltf, blob = json.loads(data[20 : 20 + size]), bytearray(data[28 + size :])

    def array(index):
        a = gltf["accessors"][index]
        view = gltf["bufferViews"][a["bufferView"]]
        wide = {"SCALAR": 1, "VEC2": 2, "VEC3": 3}[a["type"]]
        start = view.get("byteOffset", 0) + a.get("byteOffset", 0)
        kind = np.dtype(TYPES[a["componentType"]])
        return a, np.ndarray((a["count"], wide), kind, blob, start, (view.get("byteStride", kind.itemsize * wide), kind.itemsize))

    node = next(node for node in gltf["nodes"] if node.get("name") == "cables")
    kept = []
    for part in gltf["meshes"][node["mesh"]]["primitives"]:
        about, index = array(part["indices"])
        where, points = array(part["attributes"]["POSITION"])
        faces, world = index.reshape(-1, 3).copy(), points + np.array(at)
        corners = world[faces]
        keep = (corners[:, :, 1].max(1) > TOP) | (corners[:, :, 0].max(1) > behind)
        ends = np.intersect1d(faces[keep], faces[~keep])
        rest = faces[keep]
        if len(ends):
            found = centres(world[ends], 9.0)
            print(source.name, "goes into the table at", [spot for spot in found if spot[0] < behind - 50])
            free = np.setdiff1d(np.arange(len(points)), rest)
            others = {name: array(place)[1] for name, place in part["attributes"].items() if name != "POSITION"}
            for i, start in enumerate(spot for spot in found if spot[0] >= behind - 50):
                like = ends[np.argmin(np.linalg.norm(world[ends] - start, axis=1))]
                spots, normals, faces = tube(start, outlet, side=8.0 * (first + i))
                mine, free = free[: len(spots)], free[len(spots) :]
                points[mine] = spots - at
                for name, values in others.items():
                    values[mine] = normals if name == "NORMAL" else values[like].copy()
                rest = np.concatenate([rest, mine[faces].astype(rest.dtype)])
            assert rest.size <= index.size
        index[: rest.size] = rest.reshape(-1, 1)
        about["count"] = int(rest.size)
        # Points that nothing uses any more must not make its box larger.
        unused = np.setdiff1d(np.arange(len(points)), rest)
        points[unused] = points[rest[0, 0]].copy()
        where["min"], where["max"] = points.min(0).tolist(), points.max(0).tolist()
        kept += [points.min(0), points.max(0)]
    text = json.dumps(gltf, separators=(",", ":"), ensure_ascii=False).encode()
    text += b" " * (-len(text) % 4)
    head = struct.pack("<4sII", b"glTF", 2, 28 + len(text) + len(blob)) + struct.pack("<I4s", len(text), b"JSON")
    target.write_bytes(head + text + struct.pack("<I4s", len(blob), b"BIN\0") + blob)
    return np.array(kept)


def main():
    folder = Path(sys.argv[1])
    manifest = json.loads((folder / "manifest.json").read_text())
    by_id = {model["id"]: model for model in manifest["machines"]}
    for machine, (models, behind, outlet) in SETS.items():
        for nth, (name, at) in enumerate(models.items()):
            new = f"{name}_foot"
            box = cut(folder / f"{name}.near.glb", folder / f"{new}.near.glb", at, behind, outlet, 2 * nth - 3)
            (folder / f"{new}.far.glb").unlink(missing_ok=True)
            (folder / f"{new}.far.glb").write_bytes((folder / f"{name}.far.glb").read_bytes())
            entry = json.loads(json.dumps(by_id[name]))
            entry |= {"id": new, "near": f"{new}.near.glb", "far": f"{new}.far.glb"}
            entry["groups_m"]["cables"] = (np.array([box.min(0), box.max(0)]) / 1000).round(4).tolist()
            manifest["machines"] = [model for model in manifest["machines"] if model["id"] != new] + [entry]
        beside = [other for other in by_id[machine]["with"] if not other.get("alone")]
        by_id[machine]["with"] = [{**other, "extra": True} for other in beside] + [
            {**{k: v for k, v in other.items() if k != "extra"}, "model": f"{other['model']}_foot", "alone": True}
            for other in beside
            if other["model"] in models
        ]
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=1))


main()
