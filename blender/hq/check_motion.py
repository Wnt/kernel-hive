"""Do parts of <unit>.open.glb pass through each other while the steps run? Run it through `check_open.py --motion`, or

    blender -b --python blender/hq/check_motion.py -- <unit>.open.glb [samples per step, 16]

Parts are posed as view/exploder.js poses them. Every pair that moves against each other is tested at each sample. Parts
that sit in one another (a chip in its socket, a screw in its post) may touch while they part: a contact is a fault only
when it lies more than NEAR mm from every contact the pair has when the step begins or ends, seen from either part, and
when no shift of SLACK mm in any direction clears it. Loose cables drawn by the player are not tested.
"""

import json
import math
import os
import struct
import subprocess
import sys
import tempfile

import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

NEAR, SLACK = 3.0, 1.0
SHIFTS = [Vector(s * SLACK if k == a else 0 for k in range(3)) for a in range(3) for s in (1, -1)]
KIND = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


def plain(path):
    """The file itself, or an uncompressed copy of a packed one."""
    with open(path, "rb") as f:
        if b'"EXT_meshopt_compression"' not in f.read(4_000_000):
            return path
    out = os.path.join(tempfile.mkdtemp(), os.path.basename(path))
    pack = os.path.join(os.path.dirname(os.path.abspath(__file__)), "view", "pack.mjs")
    subprocess.run(["node", os.environ.get("HQ_PACK", pack), path, out, "--plain"], check=True)
    return out


def load(path):
    with open(path, "rb") as f:
        raw = f.read()
    n = struct.unpack_from("<I", raw, 12)[0]
    j, data = json.loads(raw[20 : 20 + n]), raw[28 + n :]

    def read(i):
        a = j["accessors"][i]
        v, wide = j["bufferViews"][a["bufferView"]], {"SCALAR": 1, "VEC3": 3}[a["type"]]
        kind = np.dtype(KIND[a["componentType"]])
        at, row = v.get("byteOffset", 0) + a.get("byteOffset", 0), kind.itemsize * wide
        step = v.get("byteStride", row)
        rows = np.frombuffer(data, np.uint8, (a["count"] - 1) * step + row, at)
        rows = np.lib.stride_tricks.as_strided(rows, (a["count"], row), (step, 1))
        return np.frombuffer(rows.tobytes(), kind).reshape(-1, wide)

    parent = {c: i for i, q in enumerate(j["nodes"]) for c in q.get("children", [])}
    parts, info = {}, {}
    for i, q in enumerate(j["nodes"]):
        if "hq" not in q.get("extras", {}):
            continue
        info[i] = json.loads(q["extras"]["hq"])
        if "mesh" not in q:
            continue
        verts, tris, at = [], [], 0
        for p in j["meshes"][q["mesh"]]["primitives"]:
            verts.append(read(p["attributes"]["POSITION"]).astype(float))
            tris.append(read(p["indices"]).astype(int).reshape(-1, 3) + at)
            at += len(verts[-1])
        parts[i] = (np.concatenate(verts), np.concatenate(tris))
    return j, parent, parts, info


def pose(q, data, t):
    """Where a part stands at time t in its parent: turned about points of its rest place, then moved."""
    shift, turns = Vector(q.get("translation", (0, 0, 0))), {}
    for m in data["motions"]:
        a, b = m.get("span", (0, 1))
        x = min(1, max(0, (min(1, max(0, t - m["step"] + 1)) - a) / (b - a)))
        k = x * x * (3 - 2 * x)
        if "move" in m:
            shift += Vector(m["move"]) * k
        else:
            key = (tuple(m["at"]), tuple(m["axis"]))
            turns[key] = turns.get(key, 0) + m["deg"] * k
    rot = Matrix.Identity(3)
    for (at, axis), deg in turns.items():
        r = Matrix.Rotation(math.radians(deg), 3, Vector(axis))
        rot = r @ rot
        shift += Vector(at) - r @ Vector(at)
    return Matrix.Translation(shift) @ rot.to_4x4()


def crossing(a, b, rel):
    """Boxes (n, 2, 3) shared by the triangle pairs of `a` and `b` that cut each other, b placed by rel in a's frame."""
    v = b[0] @ np.array(rel.to_3x3()).T + np.array(rel.translation)
    if (v.min(0) > a[3]).any() or (v.max(0) < a[2]).any():
        return np.empty((0, 2, 3))
    c = v[b[1]]  # only triangles that reach the other part's box
    use = np.flatnonzero(((c.min(1) <= a[3]) & (c.max(1) >= a[2])).all(1))
    hits = a[4].overlap(BVHTree.FromPolygons(v.tolist(), b[1][use].tolist())) if len(use) else []
    if not hits:
        return np.empty((0, 2, 3))
    ta, tb = np.array(hits).T
    ca, cb = a[0][a[1][ta]], c[use[tb]]
    return np.stack([np.maximum(ca.min(1), cb.min(1)), np.minimum(ca.max(1), cb.max(1))], 1)


def seen_from_b(boxes, rel):
    m = rel.inverted()
    pick = np.array([[(k >> e) & 1 for e in range(3)] for k in range(8)])
    c = boxes[:, pick, np.arange(3)] @ np.array(m.to_3x3()).T + np.array(m.translation)
    return np.stack([c.min(1), c.max(1)], 1)


def away(boxes, known):
    """Which boxes have their middle more than NEAR mm outside every known box."""
    mid = boxes.mean(1)[:, None]
    out = np.zeros(len(boxes), bool)
    for i in range(0, len(boxes), 500):
        gap = np.maximum(np.maximum(known[None, :, 0] - mid[i : i + 500], mid[i : i + 500] - known[None, :, 1]), 0)
        out[i : i + 500] = np.sqrt((gap**2).sum(2)).min(1) > NEAR
    return out


def fresh(boxes, rel, known):
    """Those contacts that are far from the known ones in the frame of either part."""
    if not len(boxes) or known is None:
        return boxes
    return boxes[away(boxes, known[0]) & away(seen_from_b(boxes, rel), known[1])]


def run(path, samples=16):
    j, parent, parts, info = load(plain(path))
    name = {i: j["nodes"][i]["name"] for i in info}
    root = next(i for i in info if name[i] == "machine")
    steps = info[root]["steps"]
    full = {}
    for i, (v, t) in parts.items():
        full[i] = (v, t, v.min(0), v.max(0), BVHTree.FromPolygons(v.tolist(), t.tolist()))

    def world(i, t):
        m = pose(j["nodes"][i], info[i], t)
        while parent.get(i, root) != root:
            i = parent[i]
            m = pose(j["nodes"][i], info[i], t) @ m
        return m

    faults, ids = [], sorted(parts, key=lambda i: -len(parts[i][1]))
    for s in range(len(steps)):
        times = [s + k / samples for k in range(samples + 1)]
        at = {i: [world(i, t) for t in times] for i in ids}
        for x, a in enumerate(ids):
            for b in ids[x + 1 :]:
                rel = [ma.inverted() @ mb for ma, mb in zip(at[a], at[b])]
                if all(np.allclose(np.array(m), np.array(rel[0]), atol=1e-4) for m in rel):
                    continue
                ends = [(crossing(full[a], full[b], m), m) for m in (rel[0], rel[-1])]
                known = [np.concatenate(x) for x in zip(*[(p, seen_from_b(p, m)) for p, m in ends])]
                known = known if len(known[0]) else None
                bad = []
                for t, m in zip(times[1:-1], rel[1:-1]):
                    new = fresh(crossing(full[a], full[b], m), m, known)
                    if len(new) and all(
                        len(fresh(crossing(full[a], full[b], n), n, known))
                        for n in (Matrix.Translation(d) @ m for d in SHIFTS)
                    ):
                        bad.append((t, new))
                if bad:
                    p = np.concatenate(
                        [np.array([at[a][times.index(t)] @ Vector(q) for q in n.mean(1)]) for t, n in bad]
                    )
                    lo, hi = p.min(0).round(), p.max(0).round()
                    faults.append(
                        f"step {s + 1}, {steps[s]!r}: {name[b]} passes through {name[a]} at t {bad[0][0]:.2f}..{bad[-1][0]:.2f},"
                        f" x {lo[0]:.0f}..{hi[0]:.0f} y {lo[1]:.0f}..{hi[1]:.0f} z {lo[2]:.0f}..{hi[2]:.0f} mm (glTF axes)"
                    )
    return faults


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    for fault in run(args[0], int(args[1]) if len(args) > 1 else 16):
        print("MOTION", fault)
    print("MOTION done")
