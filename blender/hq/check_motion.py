"""Do parts of <unit>.open.glb pass through each other while the steps run? Run it through `check_open.py --motion`, or

    blender -b --python blender/hq/check_motion.py -- <unit>.open.glb [samples per step, 64]

Parts are posed as view/exploder.js poses them. Every pair that moves against each other is tested at each sample. Parts
that sit in one another (a chip in its socket, a screw in its post) may touch while they part: a contact is a fault only
when it lies more than NEAR mm from every contact the pair has when the step begins or ends, seen from either part, and
when no shift of SLACK mm in any direction clears it. A contact that is over within BRIEF of a
step is a graze that no eye catches when a shift of DEEP mm clears it, or while the parts have moved less than PART mm there
from where the step starts or ends: it is listed, but is no fault. Loose cables drawn by the player are not tested.

Where the parts lie once a step has ended is tested too: two parts may not cut each other there, unless they did so in the
closed machine or one names the other in `Part.rests`, and in the last view nothing may lie below the floor.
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

NEAR, SLACK, DEEP, PART, BRIEF, FLOOR = 3.0, 1.0, 3.0, 10.0, 0.1, 1.5
SHIFTS = [Vector(s if k == a else 0 for k in range(3)) for a in range(3) for s in (1, -1)]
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


def still(m, n):
    """The same place but for rounding: up to 0.01 mm, as for a child that only follows its parent."""
    d = np.abs(np.array(m) - np.array(n))
    return d[:3, :3].max() < 2e-5 and d[:3, 3].max() < 0.01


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


def real(a, b, rel, known, slack=SLACK):
    """Contacts of b with a that are far from the known ones and that no shift of slack mm clears."""
    new = fresh(crossing(a, b, rel), rel, known)
    if len(new) and all(
        len(fresh(crossing(a, b, m), m, known)) for m in (Matrix.Translation(d * slack) @ rel for d in SHIFTS)
    ):
        return new
    return []


def parted(boxes, rel, end):
    """How far b has moved, in mm, at these contacts between two of its places in a's frame."""
    m = end @ rel.inverted()
    return max((m @ Vector(q) - Vector(q)).length for q in boxes.mean(1))


def place(boxes, m):
    """Where the middles of the boxes are, as text, once placed by m."""
    p = np.array([m @ Vector(q) for q in boxes.mean(1)])
    return " ".join(f"{k} {lo:.0f}..{hi:.0f}" for k, lo, hi in zip("xyz", p.min(0), p.max(0))) + " mm (glTF axes)"


def at_rest(full, name, info, world, stand, steps):
    """Parts that lie in one another when a step has ended, and parts below the floor in the last view."""
    n, faults, ids = len(steps), [], sorted(full, key=lambda i: -len(full[i][1]))
    at = {i: [world(i, t) for t in range(n + 1)] for i in ids}
    for x, a in enumerate(ids):
        for b in ids[x + 1 :]:
            if name[a] in info[b].get("rests", ()) or name[b] in info[a].get("rests", ()):
                continue
            rel = [p.inverted() @ q for p, q in zip(at[a], at[b])]
            k = crossing(full[a], full[b], rel[0])
            known = [k, seen_from_b(k, rel[0])] if len(k) else None
            for s in range(1, n + 1):  # a pair is named at the step that brings it together, not at the later ones
                if still(rel[s], rel[s - 1]):
                    continue
                new = real(full[a], full[b], rel[s], known)
                if len(new):
                    faults.append(
                        f"after step {s}, {steps[s - 1]!r}: {name[b]} lies in {name[a]}, {place(new, at[a][s])}"
                    )

    def low(i, t):
        m = stand(t) @ at[i][t]
        return (full[i][0] @ np.array(m.to_3x3()).T + np.array(m.translation))[:, 1].min()

    floor = min(low(i, 0) for i in ids)
    deep = {name[i]: floor - low(i, n) for i in ids}
    return faults + [f"at the end {k} lies {d:.1f} mm below the floor" for k, d in deep.items() if d > FLOOR]


def run(path, samples=64):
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
                if all(still(m, rel[0]) for m in rel):
                    continue
                ends = [(crossing(full[a], full[b], m), m) for m in (rel[0], rel[-1])]
                known = [np.concatenate(x) for x in zip(*[(p, seen_from_b(p, m)) for p, m in ends])]
                known = known if len(known[0]) else None
                bad, deep = [], False
                for t, m in zip(times[1:-1], rel[1:-1]):
                    new = real(full[a], full[b], m, known)
                    if len(new):
                        bad.append((t, new))
                        if min(parted(new, m, rel[0]), parted(new, m, rel[-1])) > PART:
                            deep = deep or len(real(full[a], full[b], m, known, DEEP)) > 0
                if bad:
                    p = np.concatenate(
                        [np.array([at[a][times.index(t)] @ Vector(q) for q in n.mean(1)]) for t, n in bad]
                    )
                    lo, hi = p.min(0).round(), p.max(0).round()
                    graze = not deep and bad[-1][0] - bad[0][0] < BRIEF
                    faults.append(
                        f"{'graze, ' if graze else ''}step {s + 1}, {steps[s]!r}: {name[b]} passes through {name[a]} at t {bad[0][0]:.2f}..{bad[-1][0]:.2f},"
                        f" x {lo[0]:.0f}..{hi[0]:.0f} y {lo[1]:.0f}..{hi[1]:.0f} z {lo[2]:.0f}..{hi[2]:.0f} mm (glTF axes)"
                    )
    return faults + at_rest(full, name, info, world, lambda t: pose(j["nodes"][root], info[root], t), steps)


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1 :]
    for fault in run(args[0], int(args[1]) if len(args) > 1 else 64):
        print(*(("GRAZE", fault[7:]) if fault.startswith("graze, ") else ("MOTION", fault)))
    print("MOTION done")
