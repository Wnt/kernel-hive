"""Far version of the BESM-6: cabinets with a sunken window, desks, boards, the few things that stand out of the last desk."""

import math

import geo
from machines import besm6_desk as desk
from machines import besm6_layout as lay
from machines import place


def one(i, mat):
    HW, H, D, b = lay.HW, lay.H, lay.D, lay.OPEN
    z0, z1, y = lay.SILL_TOP, H - lay.TOP, lay.STRIP_Y
    out = [geo.box("base", (lay.W - 30, D - 24, lay.PLINTH), (0, D / 2 + 2, 0), mat, 0)]
    quad = lambda p, n: out.append(geo.face("q", p, n, mat))  # noqa: E731
    quad([(-HW, 0, lay.PLINTH), (HW, 0, lay.PLINTH), (HW, 0, z0), (-HW, 0, z0)], (0, -1, 0))
    quad([(-HW, 0, z1), (HW, 0, z1), (HW, 0, H), (-HW, 0, H)], (0, -1, 0))
    for s in (-1, 1):
        quad([(s * HW, 0, z0), (s * b, 0, z0), (s * b, 0, z1), (s * HW, 0, z1)], (0, -1, 0))
        quad([(s * b, 0, z0), (s * b, y, z0), (s * b, y, z1), (s * b, 0, z1)], (-s, 0, 0))
        quad([(s * HW, 0, lay.PLINTH), (s * HW, D, lay.PLINTH), (s * HW, D, H), (s * HW, 0, H)], (s, 0, 0))
    quad([(-b, 0, z0), (b, 0, z0), (b, y, z0), (-b, y, z0)], (0, 0, 1))
    quad([(-b, 0, z1), (b, 0, z1), (b, y, z1), (-b, y, z1)], (0, 0, -1))
    quad([(-b, y, z0), (b, y, z0), (b, y, z1), (-b, y, z1)], (0, -1, 0))
    quad([(-HW, D, lay.PLINTH), (HW, D, lay.PLINTH), (HW, D, H), (-HW, D, H)], (0, 1, 0))
    quad([(-HW, 0, H), (HW, 0, H), (HW, D, H), (-HW, D, H)], (0, 0, 1))
    prof = [lay.PROFILE[k] for k in (0, 1, 3, 5, 7, 8)]
    out.append(geo.loft("desk", [[(lay.half(i, s, q), q, z) for q, z in prof] for s in (0, 1)], mat))
    out.append(geo.prism("board", lay.BOARDS[i][::1], "z", *lay.BOARD_Z, mat, 0))
    for x in lay.BRACKETS[i]:
        out.append(geo.face("leaf", [(x, -341, 640), (x, -341, 741), (x, -600, 741), (x, -354, 640)], (1, 0, 0), mat))
    if i == 3:
        out.append(desk.raised("volt", [(-125, 206), (50, 206), (50, 40), (-125, 40)], 0, 9, mat, 2))
        for x, w, r, h in ((161, 143, 31, 15), (433, 152, 38, 12)):
            s = geo.cylinder("d", r, 0, h, "z", mat, (0, 0), 10)
            geo.move(s, desk.on(x, w), (desk.math.degrees(lay.A), 0, 0))
            out.append(s)
    x, y0, a = lay.PLACES[i]
    return place(out, (x, y0, 0), a)


def close_gaps(room, dark):
    """The bake looks only 40 mm deep: dark sheets just behind the card ends close the empty places in the window mesh."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(room.data)
    art = bm.loops.layers.uv["art"]
    half = lay.SLOTS * lay.PITCH / 2
    for i, (x, y, turn) in enumerate(lay.PLACES):
        a = math.radians(turn)
        for foot, text in zip(lay.CARD_FOOT, lay.CARDS[i], strict=True):
            row = lay.runs(text)
            for j in (k for k in range(lay.SLOTS) if row[k] == "."):
                u0 = -half + j * lay.PITCH
                q = [(u, 82, z) for u, z in ((u0, foot - 6), (u0 + lay.PITCH, foot - 6), (u0 + lay.PITCH, foot + lay.CARD_H + 6), (u0, foot + lay.CARD_H + 6))]
                f = bm.faces.new([bm.verts.new((x + p[0] * math.cos(a) - p[1] * math.sin(a), y + p[0] * math.sin(a) + p[1] * math.cos(a), p[2])) for p in q])
                for lp in f.loops:
                    lp[art].uv = dark
    bm.to_mesh(room.data)
    bm.free()


def solids(mat):
    return [o for i in range(4) for o in one(i, mat)]
