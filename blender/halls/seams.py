"""Two pieces of a wall that meet are baked and cleaned apart, so their light differs
a little along the line between them. Here both sides meet halfway and the change
fades out into each piece."""

import math

import numpy as np
from mathutils import kdtree

EVERY = 4  # pixels between two samples of an edge
REACH = 72  # pixels over which a change fades out


def shares(line):
    run = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    return run / max(run[-1], 1e-9)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)


def edges(points, rows, rect, swap):
    """For each side of a piece: which one, and where its samples are, how they face
    and which points of the lightmap they are."""
    grid = points.reshape(rows, -1, 3)
    x, y, w, h = rect
    turned = np.array([[x, y, h, w]])[0] if swap else rect  # w along the rows of points
    wide, high = turned[2], turned[3]
    for side, (line, inner) in enumerate(((grid[0], grid[1]), (grid[-1], grid[-2]),
                                          (grid[:, 0], grid[:, 1]), (grid[:, -1], grid[:, -2]))):
        along = side < 2
        run = shares(grid.mean(0) if along else grid.mean(1))
        pixels = wide if along else high
        t = np.linspace(0, 1, max(2, math.ceil(pixels / EVERY)))
        at = np.column_stack([np.interp(t, run, line[:, i]) for i in range(3)])
        into = np.column_stack([np.interp(t, run, (inner - line)[:, i]) for i in range(3)])
        face = unit(np.cross(np.gradient(at, axis=0), into)) * (1 if side in (0, 3) else -1)
        place = np.round(t * (pixels - 1)).astype(int)
        other = np.full(len(t), (0, high - 1, 0, wide - 1)[side])
        a, b = (place, other) if along else (other, place)
        if swap:
            a, b = b, a
        yield side, t, at, face, x + a, y + b


def blend(pixels, pieces, rects, swaps, hidden):
    samples, spans, n = [], [], 0
    for number, (piece, rect, swap) in enumerate(zip(pieces, rects, swaps)):
        if min(rect[2:]) < 8:
            continue
        rows = piece[5] if len(piece) > 5 else 2
        for side, t, at, face, px, py in edges(piece[1], rows, rect, swap):
            samples.append((at, face, px, py, np.full(len(t), number)))
            spans.append((number, side, t, n, n + len(t)))
            n += len(t)
    at, face, px, py, owner = (np.concatenate(part) for part in zip(*samples))
    light, seen = pixels[py, px], ~hidden[py, px]
    tree = kdtree.KDTree(n)
    for i in np.flatnonzero(seen):
        tree.insert(at[i], int(i))
    tree.balance()
    change = np.zeros((n, 3))
    # Samples along one line need not face each other: look as far as they lie apart.
    apart = np.concatenate([np.full(end - start, np.linalg.norm(np.diff(at[start:end], axis=0), axis=1).mean() * 0.6)
                            for _, _, _, start, end in spans]).clip(0.01, 0.15)
    met = 0
    for i in np.flatnonzero(seen):
        near = [j for _, j, _ in tree.find_range(at[i], 2.5 * apart[i])
                if owner[j] != owner[i] and face[j] @ face[i] > 0.94]
        if any(((at[j] - at[i]) ** 2).sum() <= apart[i] ** 2 for j in near):
            # At the edge of a patch of sun the light differs from one sample to the next:
            # only what lies outside all of those opposite is a fault.
            change[i] = (light[i].clip(light[near].min(0), light[near].max(0)) - light[i]) / 2
            met += 1
    print("seams:", met, "of", n, "edge samples meet another piece")
    for number, side, t, start, end in spans:
        part = change[start:end]
        if not part.any():
            continue
        # Where a shadow falls on one side only, the difference is no fault of the light.
        soft = np.pad(part, ((4, 4), (0, 0)), mode="edge")
        part = np.median([soft[k:k + len(part)] for k in range(9)], axis=0)
        soft = np.pad(part, ((3, 3), (0, 0)), mode="edge")
        part = np.mean([soft[k:k + len(part)] for k in range(7)], axis=0)
        x, y, w, h = rects[number]
        block = pixels[y:y + h, x:x + w]
        if swaps[number]:
            block = block.transpose(1, 0, 2)
        if side > 1:
            block = block.transpose(1, 0, 2)
        if side % 2:
            block = block[::-1]
        # Now the edge is the first row of the block.
        depth = min(REACH, len(block) // 2)
        fade = (0.5 + 0.5 * np.cos(np.pi * np.arange(depth) / depth))[:, None, None]
        line = np.linspace(0, 1, block.shape[1])
        block[:depth] += fade * np.column_stack([np.interp(line, t, part[:, i]) for i in range(3)])[None]
    np.maximum(pixels, 0, out=pixels)
