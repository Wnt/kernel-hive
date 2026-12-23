"""New leads for the old exhibits. Theirs were cut to a narrow desk: a straight
stick to its edge and down to the cabinet. In the hall they lie on the table and
leave through a round grommet behind the machine."""

import numpy as np

CORD = np.array([52, 52, 49])  # nothing but leads has this colour
TOP = 0.72  # of the desk they were modelled on
R = 0.0028
SIDES = 6


def groups(count, faces):
    """The faces that hang together, by shared corners."""
    parent = np.arange(count)

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    for a, b, c in faces:
        a, b, c = find(a), find(b), find(c)
        parent[b] = a
        parent[find(c)] = a
    owner = np.array([find(f[0]) for f in faces])
    return [np.flatnonzero(owner == o) for o in np.unique(owner)]


def bow(points, count):
    """A smooth line through the points (Catmull-Rom)."""
    p = np.asarray(points, float)
    p = np.concatenate([[2 * p[0] - p[1]], p, [2 * p[-1] - p[-2]]])
    t = np.linspace(0, len(p) - 3 - 1e-9, count)
    i = t.astype(int)
    f = (t - i)[:, None]
    a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
    return b + f * (c - a) / 2 + f**2 * (a - 2.5 * b + 2 * c - d / 2) + f**3 * (1.5 * b - 1.5 * c + (d - a) / 2)


def route(start, others, taken):
    """The shortest way over the table, in x and z, that keeps clear of what stands on it."""
    best = None
    for back in (-0.4, -0.34, -0.46, -0.28):
        for x in np.arange(-0.52, 0.53, 0.04):
            end = np.array([x, back])
            if any(np.linalg.norm(end - t) < 0.075 for t in taken):
                continue
            for bend in np.arange(-0.56, 0.57, 0.08):
                line = bow([start, (start[0] * 0.45 + bend * 0.55, start[1] - 0.09), (bend, back * 0.45 + start[1] * 0.3), end], 48)
                length = np.linalg.norm(np.diff(line, axis=0), axis=1).sum()
                if best is not None and length >= best[0]:
                    continue
                far = line[np.linalg.norm(line - start, axis=1) > 0.035]
                room = np.sqrt(((far[:, None] - others[None]) ** 2).sum(-1).min())
                if room > 0.016:
                    best = (length, line)
    return best and best[1]


def tube(line, r=R):
    along = np.gradient(line, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    side = np.cross(along, (0, 1, 0))
    side /= np.maximum(np.linalg.norm(side, axis=1, keepdims=True), 1e-9)
    up = np.cross(side, along)
    turn = np.linspace(0, 2 * np.pi, SIDES, endpoint=False)
    points = (line[:, None] + r * (np.cos(turn)[None, :, None] * side[:, None] + np.sin(turn)[None, :, None] * up[:, None])).reshape(-1, 3)
    k, i = np.divmod(np.arange((len(line) - 1) * SIDES), SIDES)
    a, b = k * SIDES + i, k * SIDES + (i + 1) % SIDES
    return points, np.concatenate([np.column_stack([a, a + SIDES, b]), np.column_stack([b, a + SIDES, b + SIDES])])


def grommet(at, r=0.03):
    turn = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    ring = np.column_stack([np.cos(turn), np.zeros(24), np.sin(turn)])
    centre = np.array([at[0], TOP, at[1]])
    points = np.concatenate([centre + ring * r, centre + ring * r * 0.93 + (0, 0.003, 0), [centre + (0, 0.003, 0)]])
    i = np.arange(24)
    j = (i + 1) % 24
    return points, np.concatenate([np.column_stack([i, 24 + i, j]), np.column_stack([j, 24 + i, 24 + j]),
                                   np.column_stack([24 + i, np.full(24, 48), 24 + j])])


def relay(station, p, uv, colour, faces):
    """The same exhibit (points, uv 0..1, colour 0..1, faces) with leads that lie down."""
    cord = (np.abs(colour[:, :3] * 255 - CORD).max(1) < 4)
    mine = np.flatnonzero(cord[faces].all(1))
    if not len(mine):
        return p, uv, colour, faces
    # Corners are doubled where the shading breaks; join them by place first.
    _, same = np.unique(np.round(p, 4), axis=0, return_inverse=True)
    same = same.ravel()
    old = [mine[g] for g in groups(same.max() + 1, same[faces[mine]])]
    old = [g for g in old if p[faces[g]][..., 1].min() < TOP - 0.02]
    if not old:
        return p, uv, colour, faces
    gone = np.zeros(len(faces), bool)
    gone[np.concatenate(old)] = True
    kept = np.unique(faces[~gone])
    # What stands on the table, thinned out: no lead goes through it.
    solid = p[faces[~gone]]
    solid = np.concatenate([solid.reshape(-1, 3), solid.mean(1), (solid[:, 0] + solid[:, 1]) / 2,
                            (solid[:, 1] + solid[:, 2]) / 2, (solid[:, 2] + solid[:, 0]) / 2])
    solid = solid[(solid[:, 1] > TOP - 0.005) & (solid[:, 1] < TOP + 0.05)][:, [0, 2]]
    others = np.unique(np.round(solid / 0.008) * 0.008, axis=0)
    more, taken = [], []
    for group in old:
        q = p[np.unique(faces[group])]
        q = q[q[:, 1] > TOP - 0.005]
        start = q[q[:, 0] < q[:, 0].min() + 0.008].mean(0)[[0, 2]]
        line = route(start, others, taken)
        if line is None:
            print("no way for a lead:", station)
            continue
        height = np.full(len(line), TOP + R + 0.0005)
        height[-3:] = TOP + 0.006, TOP + 0.004, TOP - 0.004
        more.append((tube(np.column_stack([line[:, 0], height, line[:, 1]])), CORD / 255))
        more.append((grommet(line[-1]), np.array([30, 28, 27]) / 255))
        taken.append(line[-1])
        others = np.concatenate([others, line[::3]])
    index = np.full(len(p), -1)
    index[kept] = np.arange(len(kept))
    spot = uv[np.flatnonzero(cord)[0]]
    p, uv, colour, faces = p[kept], uv[kept], colour[kept], index[faces[~gone]]
    for (points, triangles), shade in more:
        faces = np.concatenate([faces, triangles + len(p)])
        p = np.concatenate([p, points])
        uv = np.concatenate([uv, np.tile(spot, (len(points), 1))])
        colour = np.concatenate([colour, np.tile([*shade, 0], (len(points), 1))])
    return p, uv, colour, faces
