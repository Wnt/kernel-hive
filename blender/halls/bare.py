"""The light on a table without the machine that stands there.

A machine that is taken apart uncovers what it stood on, which is pitch dark in
the baked light. For each exact model this makes a patch of the same light with
the model gone. It fades into the ordinary light a little way round the machine,
so the page can lay it over the lightmap as it is and take it off again.
"""

import numpy as np

SURE, FADE = 0.1, 0.45  # metres from the machine: all of the patch up to here, none beyond


def outside(box, points):
    """How far points on the floor plan are from a machine's box, in its own frame."""
    (x0, _, z0), (x1, _, z1) = box
    return np.hypot(np.maximum(np.maximum(x0 - points[..., 0], points[..., 0] - x1), 0),
                    np.maximum(np.maximum(z0 - points[..., 1], points[..., 1] - z1), 0))


def weights(big, machines, size, reach=0.03):
    """Per machine, how much of the bare light each point of the lightmap gets:
    {order: [(x, y, weight array)]}, one for each piece it stands on.
    machines: (order, frame with its feet at height 0, box)."""
    corners = big["points"][big["faces"]]
    spots = big["light"][big["faces"]] * size
    found = {}
    for order, frame, box in machines:
        others = [m for m in machines if m[0] != order]
        flat = (np.abs(corners[..., 1] - frame[1, 3]) < reach).all(axis=1)
        centre = frame[:3, :3] @ np.mean(box, axis=0) + frame[:3, 3]
        size_of = np.linalg.norm(np.ptp(box, axis=0)[[0, 2]]) / 2 + FADE
        low, high = corners[..., [0, 2]].min(1), corners[..., [0, 2]].max(1)
        flat &= ((low < centre[[0, 2]] + size_of) & (high > centre[[0, 2]] - size_of)).all(axis=1)
        for rect in big["rects"]:
            x, y, w, h = rect
            own = np.flatnonzero(flat & ((spots >= (x, y)) & (spots <= (x + w, y + h))).all(axis=(1, 2)))
            if not len(own):
                continue
            weight = np.zeros((h, w))
            for face in own:
                spot, corner = spots[face], corners[face][:, [0, 2]]
                a, b = np.floor(spot.min(0)).astype(int), np.ceil(spot.max(0)).astype(int)
                gx, gy = np.meshgrid(np.arange(a[0], b[0]) + 0.5, np.arange(a[1], b[1]) + 0.5)
                along, across = spot[1] - spot[0], spot[3] - spot[0]
                det = along[0] * across[1] - along[1] * across[0]
                if abs(det) < 1e-9:
                    continue
                dx, dy = gx - spot[0, 0], gy - spot[0, 1]
                u = np.clip((dx * across[1] - dy * across[0]) / det, 0, 1)[..., None]
                v = np.clip((dy * along[0] - dx * along[1]) / det, 0, 1)[..., None]
                at = (corner[0] * (1 - u) + corner[1] * u) * (1 - v) + (corner[3] * (1 - u) + corner[2] * u) * v

                def away(to, its):
                    local = np.stack([at[..., 0] - to[0, 3], 0 * at[..., 0], at[..., 1] - to[2, 3]], -1) @ to[:3, :3]
                    return outside(its, local[..., [0, 2]])

                mine = away(frame, box)
                share = np.clip((FADE - mine) / (FADE - SURE), 0, 1)
                for _, to, its in others:  # nobody else's shadow may go
                    theirs = away(to, its)
                    share = np.minimum(share, np.clip(theirs / (mine + theirs + 1e-6) * 2, 0, 1))
                row, column = slice(a[1] - y, b[1] - y), slice(a[0] - x, b[0] - x)
                inside = weight[row, column]
                np.maximum(inside, (share * share * (3 - 2 * share))[:inside.shape[0], :inside.shape[1]], out=inside)
            rows, columns = np.flatnonzero(weight.any(1)), np.flatnonzero(weight.any(0))
            if len(rows):
                r, c = slice(rows[0], rows[-1] + 1), slice(columns[0], columns[-1] + 1)
                found.setdefault(order, []).append((x + c.start, y + r.start, weight[r, c]))
    return found


def uv_of(big, spots):
    """The lightmap places of the faces' corners, with every face no patch needs put away."""
    size = spots["size"]
    wanted = np.zeros((size, size), bool)
    for patches in spots["found"].values():
        for x, y, weight in patches:
            wanted[y:y + weight.shape[0], x:x + weight.shape[1]] = True
    ends = big["light"][big["faces"]] * size
    keep = []
    for low, high in zip(np.floor(ends.min(1)).astype(int), np.ceil(ends.max(1)).astype(int)):
        keep.append(wanted[low[1]:high[1] + 1, low[0]:high[0] + 1].any())
    return np.where(np.array(keep)[:, None, None], big["light"][big["faces"]], -1.0), wanted


def cut(found, full, empty, keys):
    """The patches as (entry for the page, light). Places are in pixels from the top
    left corner of the lightmap's file."""
    cuts, count = [], {}
    for order, patches in found.items():
        for x, y, weight in patches:
            h, w = weight.shape
            if min(h, w) < 6:  # the rounded edge of a table, hardly touched by the shadow
                continue
            a, b = full[y:y + h, x:x + w], empty[y:y + h, x:x + w]
            key = keys[order]
            count[key] = count.get(key, 0) + 1
            name = f"bare-{key}" + (f"-{count[key]}" if count[key] > 1 else "")
            cuts.append(({"key": key, "file": name, "at": [int(x), int(len(full) - y - h)], "size": [int(w), int(h)]},
                         a + (b - a) * weight[..., None]))
    return cuts
