"""Covers of a CM-5 cabinet in the cabinet's own frame (cm5_layout.py). `m` holds the materials paint, dark and void."""

import geo
from machines import cm5_layout as lay

T = lay.SHEET


def mesh(name, quads, mat):
    """Separate flat faces as one mesh, each seen from the side where its corners run counterclockwise."""
    import bpy

    vs, fs = [], []
    for q in quads:
        fs.append(tuple(range(len(vs), len(vs) + len(q))))
        vs += q
    me = bpy.data.meshes.new(name)
    me.from_pydata(vs, [], fs)
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=1.5):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, 2)


def plate(name, plan, z0, z1, mat, r=2.0):
    return geo.prism(name, plan, "z", z0, z1, mat, r, 2)


def front_l(name, z0, z1, m):
    """The smooth L that goes round the right front corner."""
    x0, x1, y = lay.SPLIT, lay.W, lay.RETURN
    return plate(name, [(x0, 0), (x1, 0), (x1, y), (x1 - T, y), (x1 - T, T), (x0, T)], z0, z1, m["paint"])


def left_panel(m, end):
    """Narrow panel, one piece from skirt to top; on the first cabinet it goes round the corner."""
    x0, x1 = lay.LEFT, lay.SPLIT - 5
    plan = (
        [(x0, 0), (x1, 0), (x1, T), (x0 + T, T), (x0 + T, lay.LEFT_RETURN), (x0, lay.LEFT_RETURN)]
        if end
        else [(x0, 0), (x1, 0), (x1, T), (x0, T)]
    )
    return plate("left_panel", plan, lay.KICK[0], lay.H, m["paint"])


def window_parts(m):
    """Strips above and below the lamps, and the black well in which the boards stand."""
    y0, y1, z0, z1 = lay.WINDOW
    x, b = lay.WINDOW_X, lay.BOARD_X
    out = [
        slab("window_cap", x - 30, x, y0 + 1, y1, z1, lay.ROOF, m["paint"]),
        slab("window_kick", x - 30, x, y0 + 1, y1, lay.KICK[0], z0, m["paint"]),
    ]
    well = [
        [(b, y0, z0), (b, y1, z0), (b, y1, z1), (b, y0, z1)],
        [(b, y0, z0), (x, y0, z0), (x, y1, z0), (b, y1, z0)],
        [(b, y0, z1), (b, y1, z1), (x, y1, z1), (x, y0, z1)],
        [(b, y0, z0), (b, y0, z1), (x + 20, y0, z1), (x + 20, y0, z0)],
        [(b, y1, z0), (x, y1, z0), (x, y1, z1), (b, y1, z1)],
    ]
    return [*out, mesh("well", well, m["void"])]


def core(m, i):
    """Dark body behind the covers, with the bay of the power supplies cut out of its corner."""
    x0, x1, y0, y1 = lay.BAY
    r, end = lay.right(i), lay.BOARD_X - 2
    plan = [(x0, 30), (end, 30), (end, 512), (r - 2, 512), (r - 2, 774), (x1, 774), (x1, y1), (x0, y1)]
    foot = [(40, 24), (lay.WINDOW_X - 4, 24), (lay.WINDOW_X - 4, 512), (r - 4, 512), (r - 4, 700), (40, 700)]
    # the roof lies below the rims of the covers and keeps clear of the next cabinet
    top = [
        (lay.LEFT + 27, 27),
        (lay.W - 27, 27),
        (lay.W - 27, 256),
        (lay.WINDOW_X - 29, 256),
        (lay.WINDOW_X - 29, 514),
        (r, 514),
        (r, 779),
        (lay.CORNER[0] + 19, 779),
    ]
    return [
        plate("core", plan, 60, lay.ROOF - 8, m["dark"], 0),
        plate("plinth", foot, 0, 61, m["void"], 0),
        plate("roof", top, lay.ROOF - 6, lay.ROOF - 1, m["paint"], 0),
    ]


def fins(name, x0, x1, z0, z1, mat, back=lay.REAR_BACK, tip=lay.REAR):
    """Upright louvres: a sheet and thin slats that stand out of it."""
    q = [[(x1, back, z0), (x0, back, z0), (x0, back, z1), (x1, back, z1)]]
    n = round((x1 - x0) / lay.LOUVRE)
    p, f = (x1 - x0) / n, lay.FIN / 2
    for k in range(n):
        a, b = x0 + p * (k + 0.5) - f, x0 + p * (k + 0.5) + f
        q += [
            [(b, tip, z0), (a, tip, z0), (a, tip, z1), (b, tip, z1)],
            [(a, tip, z0), (a, back, z0), (a, back, z1), (a, tip, z1)],
            [(b, back, z0), (b, tip, z0), (b, tip, z1), (b, back, z1)],
            [(a, tip, z1), (a, back, z1), (b, back, z1), (b, tip, z1)],
        ]
    return mesh(name, q, mat)


def rear_louvres(m, i):
    """The two louvred panels behind the card cages and the short piece above the door."""
    x0, x1 = lay.DOOR[0] + 6, lay.right(i)
    mid = (x0 + x1) / 2
    c = lay.CORNER
    return {
        "louvre_a": [fins("louvre_a", x0, mid - 2, lay.REAR_KICK + 3, lay.H, m["louvre"])],
        "louvre_b": [fins("louvre_b", mid + 2, x1, lay.REAR_KICK + 3, lay.H, m["louvre"])],
        "louvre_top": [
            fins("louvre_top", c[1] + 12, x0, lay.DOOR[3] - 30, lay.H, m["louvre"]),
            slab("louvre_bar", c[1], c[1] + 12, 776, lay.REAR, lay.DOOR[3] - 30, lay.H, m["paint"]),
        ],
    }


def rear_plain(m, i):
    """Skirt below the louvres, plain corner above the door, backs that close the louvred panels."""
    x0, x1, y0, y1 = lay.CORNER
    xl, xr = lay.DOOR[0] + 6, lay.right(i)
    mid = (xl + xr) / 2
    t = 20
    corner = [(x0, y0), (x0 + t, y0), (x0 + t, y1 - t), (x1, y1 - t), (x1, y1), (x0, y1)]
    return [
        slab("rear_kick", xl, xr, 778, 802, lay.KICK[0], lay.REAR_KICK, m["paint"]),
        slab("rear_back", x1, xl - 1, 776, lay.REAR_BACK - 1, lay.DOOR[3] - 30, lay.H - 2, m["paint"], 0),
        *(
            slab("rear_back", a, b, 776, lay.REAR_BACK - 1, lay.REAR_KICK + 3, lay.H - 2, m["paint"], 0)
            for a, b in ((xl, mid - 2), (mid + 2, xr))
        ),
        plate("corner", corner, lay.DOOR[3] + 4, lay.H, m["paint"]),
        slab("corner_shelf", x0 + 2, x1 + 40, y0, y1 - 2, lay.DOOR[3] - 28, lay.DOOR[3] + 3, m["dark"], 0),
    ]


def tower(m):
    """End plate of the last cabinet, over the rear half of its end."""
    y0, y1, x = lay.TOWER
    plan = [(lay.W, y0), (lay.W, y1), (x, y1), (x, y1 - 26), (lay.W - T, y1 - 26), (lay.W - T, y0)]
    return [plate("tower", plan, lay.KICK[0], lay.H, m["paint"])]


def door(m):
    """Louvred door over the power supplies: an L that wraps the corner, slats all round it."""
    x1, y0, z0, z1 = lay.DOOR
    y1 = lay.PROUD
    b, t = 12, 24  # the slats stand 12 mm out of a body 12 mm thick
    body = [(b, y0), (t, y0), (t, y1 - t), (x1, y1 - t), (x1, y1 - b), (b, y1 - b)]
    rim = [(0, y0), (t, y0), (t, y1 - t), (x1, y1 - t), (x1, y1), (0, y1)]
    q, n = [], round((z1 - z0 - 36) / lay.LOUVRE)
    p, f = (z1 - z0 - 36) / n, lay.FIN / 2
    for k in range(n):
        c = z0 + 12 + p * (k + 0.5)
        a, h = c - f, c + f
        q += [
            [(x1, y1, a), (0, y1, a), (0, y1, h), (x1, y1, h)],
            [(0, y1, a), (0, y0, a), (0, y0, h), (0, y1, h)],
            [(x1, y1, h), (0, y1, h), (b, y1 - b, h + 2), (x1, y1 - b, h + 2)],
            [(0, y1, h), (0, y0, h), (b, y0, h + 2), (b, y1 - b, h + 2)],
            [(0, y1, a), (x1, y1, a), (x1, y1 - b, a), (b, y1 - b, a)],
            [(0, y0, a), (0, y1, a), (b, y1 - b, a), (b, y0, a)],
            [(x1, y1 - b, a), (x1, y1, a), (x1, y1, h), (x1, y1 - b, h + 2)],
            [(0, y0, a), (b, y0, a), (b, y0, h + 2), (0, y0, h)],
        ]
    return [
        plate("door_body", body, z0, z1 - 2, m["louvre"], 0),
        plate("door_rim", rim, z1 - 22, z1, m["louvre"], 1.5),
        plate("door_sill", rim, z0, z0 + 10, m["louvre"], 0),
        mesh("door_slats", q, m["louvre"]),
    ]


def covers(m, i):
    """Everything smooth on cabinet i."""
    last = i == lay.COUNT - 1
    return [
        front_l("cover", *lay.COVER, m), front_l("cap", *lay.CAP, m), front_l("kick", *lay.KICK, m), left_panel(m, i == 0),
        *window_parts(m), *core(m, i), *rear_plain(m, i), *(tower(m) if last else []),
    ]  # fmt: skip
