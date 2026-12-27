"""Do two baked rooms cut into each other? Run after a room has changed its size:

    uv run --with numpy --with scipy python blender/halls/rooms_apart.py <out-dir>

Fills the outline of every room, hollows and all, as seen from above, and prints how many
square metres each two have in common. Fails if any have more than a sliver.
"""

import json
import math
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy import ndimage

CELL = 0.1
SLIVER = 0.3  # m2: tunnels meet the aula, and points are spread to close the gaps between them


def ground(out, name):
    """The cells a room covers, in the whole hall's own coordinates."""
    spec, data = json.loads((out / f"{name}.json").read_text()), (out / f"{name}.bin").read_bytes()
    points = []
    for mesh in spec["meshes"]:
        if mesh["kind"] != "big":
            continue
        at = mesh["position"]
        raw = np.frombuffer(data, "<u2", mesh["vertices"] * 3, at["offset"]).reshape(-1, 3)
        points.append(raw * np.array(at["step"]) + at["low"])
    points = np.concatenate(points)
    points = points[points[:, 1] < 2.5]
    turn, (x, _, z) = spec["place"]["rotY"], spec["place"]["pos"]
    c, s = math.cos(turn), math.sin(turn)
    return np.column_stack([c * points[:, 0] + s * points[:, 2] + x, c * points[:, 2] - s * points[:, 0] + z])


def main(out):
    grounds = {f"room{i}": ground(out, f"room{i}") for i in range(8) if (out / f"room{i}.json").exists()}
    low = np.min([g.min(0) for g in grounds.values()], 0) - 1
    size = ((np.max([g.max(0) for g in grounds.values()], 0) + 1 - low) / CELL).astype(int) + 1
    filled = {}
    for name, points in grounds.items():
        cells = np.zeros(size, bool)
        cells[tuple(((points - low) / CELL).astype(int).T)] = True
        filled[name] = ndimage.binary_erosion(ndimage.binary_fill_holes(ndimage.binary_dilation(cells, iterations=3)), iterations=3)
    bad = False
    for a, b in combinations(filled, 2):
        common = (filled[a] & filled[b]).sum() * CELL**2
        if common > SLIVER:
            bad = True
            print(f"{a} and {b} have {common:.1f} m2 in common")
    print("rooms cut into each other" if bad else f"{len(filled)} rooms, all apart")
    return bad


if __name__ == "__main__":
    sys.exit(main(Path(sys.argv[1])))
