"""Do the parts of <unit>.open.glb stay on the table of a museum niche? Run it through `check_open.py --table`, or

    blender -b --python blender/hq/check_table.py -- <unit>.open.glb

For machines that stand on a table in the halls, not for those on the floor or on the round island. Machine frame in
metres: x right, y up from the table top, z to the viewer. The niche is that of `Bay` and `niche` in
blender/halls/concepts/kaari.py: change the numbers here when it changes.

"over": once taken apart, the part lies low with its middle, or more than OUT m of it, beyond the front edge.
"wall": the part goes more than IN m into the side or back wall, at the end or on the way.
"""

import json
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_motion as cm  # noqa: E402

HALF, HIGH, TOP, SQUARE = 0.92, 2.12, 0.72, 3.2  # the hollow, and how high in it the table top lies
BACK, FRONT, RIM = -0.54, 0.54, 0.88
OUT, IN, LOW = 0.02, 0.005, 0.05


def wall(y):
    """Half the width of the hollow, y m above the table."""
    return HALF * (1 - np.clip((y + TOP) / HIGH, 0, 1) ** SQUARE) ** (1 / SQUARE)


def edge(x):
    """Where the table ends towards the viewer; it is rounded off at the sides."""
    return (FRONT + 0.02) * np.clip(1 - np.minimum(np.abs(x) / RIM, 1) ** 3.226, 0, 1) ** 0.31 - 0.02


def forward(unit, front):
    """How far the hall draws the machine to the viewer, to make room for the leads behind it."""
    path = f"{HERE}/../halls/loose-ends.json"
    if not os.path.exists(path):
        return 0.0
    with open(path, encoding="utf-8") as f:
        ends = json.load(f).get(unit, [])
    back = min((z for _, z in ends), default=9)
    return max(0.0, min(-0.47 - back, 0.5 - front))


def run(path, samples=8):
    j, parent, parts, info = cm.load(cm.plain(path))
    nodes = j["nodes"]
    root = next(i for i in info if nodes[i]["name"] == "machine")
    foot = np.array(nodes[root].get("translation", (0, 0, 0)))
    steps = len(info[root]["steps"])

    def points(i, t):
        m, k = cm.pose(nodes[i], info[i], t), i
        while parent.get(k, root) != root:
            k = parent[k]
            m = cm.pose(nodes[k], info[k], t) @ m
        m = cm.pose({}, info[root], t) @ m
        return (parts[i][0] @ np.array(m.to_3x3()).T + np.array(m.translation)) * 0.001 + foot

    unit = os.path.basename(path).split(".")[0]
    shift = np.array((0, 0, forward(unit, max(points(i, 0)[:, 2].max() for i in parts))))
    faults = []
    for i in parts:
        name, p = nodes[i]["name"], points(i, steps) + shift
        mid, out = (p.min(0) + p.max(0)) / 2, (p[:, 2] - edge(p[:, 0])).max()
        if p[:, 1].min() < LOW and (mid[2] > edge(mid[0]) or out > OUT):
            faults.append(f"over: {name} ends {out * 1000:.0f} mm beyond the front edge of the table")
        worst = {}
        for k in range(steps * samples + 1):
            p = points(i, k / samples) + shift
            for side, d in (("side", (np.abs(p[:, 0]) - wall(p[:, 1])).max()), ("back", BACK - p[:, 2].min())):
                if d > IN and d > worst.get(side, (0,))[0]:
                    worst[side] = (d, k / samples)
        for side, (d, t) in worst.items():
            faults.append(f"wall: {name} goes {d * 1000:.0f} mm into the {side} wall, deepest at t {t:.2f}")
    return faults


if __name__ == "__main__":
    for file in sys.argv[sys.argv.index("--") + 1 :]:
        for line in run(file):
            print("TABLE", line)
    print("TABLE done")
