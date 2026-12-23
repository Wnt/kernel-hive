"""Finds where the leads of the exact models end on the table, for a grommet there.

    blender -b --python loose_ends.py -- <folder of the models>

writes loose-ends.json: model -> [[x, z], ...] in metres from the middle of the machine.
It takes a <model>.near.glb without EXT_meshopt_compression, which Blender cannot read."""

from collections import defaultdict, deque
import json
from pathlib import Path
import sys

import bpy
import numpy as np

FREE = 0.07  # a lead that ends nearer to the machine goes into it


def meshes():
    for ob in bpy.context.scene.objects:
        if ob.type != "MESH":
            continue
        names, up = [], ob
        while up:
            names.append(up.name)
            up = up.parent
        p = np.array([ob.matrix_world @ v.co for v in ob.data.vertices])
        yield any(n.startswith("cables") for n in names), np.column_stack([p[:, 0], p[:, 2], -p[:, 1]]), ob.data


def furthest(near, start):
    """The last corner one comes to along the edges, and all that hang together with it."""
    seen, queue, last = {start}, deque([start]), start
    while queue:
        last = queue.popleft()
        for other in near[last] - seen:
            seen.add(other)
            queue.append(other)
    return last, seen


def loose_ends(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=str(path))
    leads, ends, rest = [], [], []
    for is_lead, p, mesh in meshes():
        if is_lead:
            first = sum(map(len, leads))
            ends += [(a + first, b + first) for a, b in (e.vertices for e in mesh.edges)]
            leads.append(p)
        else:
            rest.append(p)
    if not leads:
        return []
    # Corners are doubled where the shading breaks: join them by place.
    p, same = np.unique(np.round(np.concatenate(leads), 4), axis=0, return_inverse=True)
    same, rest = same.ravel(), np.concatenate(rest)
    near = defaultdict(set)
    for a, b in ends:
        near[same[a]].add(same[b])
        near[same[b]].add(same[a])
    done, found = set(), []
    for start in range(len(p)):
        if start in done:
            continue
        one, lead = furthest(near, start)
        done |= lead
        if len(lead) < 40 or np.ptp(p[list(lead)], axis=0).max() < 0.12:
            continue
        for end in (one, furthest(near, one)[0]):
            x, y, z = p[end]
            clear = np.linalg.norm(rest - p[end], axis=1).min() > FREE
            if clear and y < 0.02 and z < -0.2 and all(np.hypot(x - a, z - b) > 0.05 for a, b in found):
                found.append((round(float(x), 3), round(float(z), 3)))
    return found


if __name__ == "__main__":
    folder = Path(sys.argv[sys.argv.index("--") + 1])
    models = json.loads((folder / "manifest.json").read_text())["machines"]
    ends = {m["id"]: loose_ends(folder / f"{m['id']}.near.glb") for m in models if m["box_m"][1][1] < 0.7}
    ends = {name: found for name, found in ends.items() if found}
    lines = ",\n".join(f"  {json.dumps(name)}: {json.dumps(found)}" for name, found in sorted(ends.items()))
    (Path(__file__).parent / "loose-ends.json").write_text("{\n" + lines + "\n}\n")
