"""Dell Dimension XPS T500 desk set (1999) for the station redhat62: minitower, Dell M770 monitor, Dell
QuietKey keyboard, Microsoft wheel mouse and their cables. Desk frame: origin at the desk-top centre,
front -Y, millimetres. Mains cords and the loudspeakers of the photos are left out (xpst.sources.md).

How the tower opens, in this order (Dell's service drawing):
  1 panel_cover   loosen the thumbscrew at the rear, press both latches, slide the left cover (side, strip of
                  the top and rear lip in one piece) 25 mm back, then lift it off sideways. Animated as
                  one move, back and aside, so that the opened side is not hidden behind it
  2 panel_bezel   the front bezel with its blanks and buttons pulls straight forward; the drives stay
The base stays on: Dell takes the cover off with it in place, the tower lying on its right side.
The bay is the bare steel box between the front wall and the rear panel.
"""

import geo
import pipeline as pl
import ports

from machines import paint, place
from machines import xpst_art as print_art
from machines import xpst_base as base
from machines import xpst_case as case
from machines import xpst_keys as keys
from machines import xpst_live as live
from machines import xpst_monitor as mon
from machines import xpst_mouse as mouse
from machines import xpst_rear as rear

TOWER = (-272, -150, 0)  # left of the monitor: the side that opens stays free
MON = (88, -150, 0)
KEYS = (88, -262, 0)
MOUSE = (372, -262, 0)


def art(a):
    print_art.zinc(a)
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "beige": pl.material("beige", "#d3cec0", 0.58, normal=0.5, **g),
        "mon": pl.material("mon", "#d0cbbc", 0.6, normal=0.3, **g),
        "board": pl.material("board", "#d6d2c5", 0.55, normal=0.3, **g),
        "mwhite": pl.material("mwhite", "#dddad0", 0.42),
        "steel": pl.material("steel", "#c9c8c4", 0.42, 0.3, normal=0.12, speck=f"{a}/xpst_zinc.png", **g),
        "shiny": pl.material("shiny", "#c9c7bf", 0.3, 0.45),
        "cable": pl.material("cable", "#d2cdbe", 0.5),
        "key": pl.material("key", "#e2dfd6", 0.5, tex=f"{a}/xpst_keys.png"),
        "keydark": pl.material("keydark", "#9d9b97", 0.5, tex=f"{a}/xpst_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/xpst_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/xpst_plates.png"),
        "screen": pl.material("screen", "#1c2224", 0.12),
        "tube": pl.material("tube", "#272c2f", 0.14),
    }
    # walls inside the foot and under the keyboard: the shade map takes the desk for their only neighbour and blackens them
    m["inner"] = pl.material("inner", "#beb9ac", 0.6)
    m["inner"]["noao"] = 1
    m["bare"] = pl.material("bare", "#ffffff", 0.5, tex=f"{a}/xpst_plates.png")  # `plate` without the baked shade
    m["bare"]["noao"] = 1
    m["drive"] = m["beige"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def cables(m, arts):
    """Keyboard and mouse cords through the gap between monitor and tower; the signal cord behind them."""
    c, out = m["cable"], []
    tx, ty = TOWER[0], TOWER[1]
    kb, ks = rear.ps2_plug(m, arts, *rear.PS2[0], "purple")
    mp, ms = rear.ps2_plug(m, arts, *rear.PS2[1], "teal")
    vp, vs = rear.vga_plug(m)
    out += place([*kb, *mp, *vp], TOWER)
    (kx, ky, kz), (mx, my, mz), (vx, vy, vz) = ((x + tx, y + ty, z) for x, y, z in (ks, ms, vs))
    x, y, z = (p + q for p, q in zip(keys.CORD, KEYS, strict=True))
    r = 2.3
    out.append(geo.tube("cordk", [(x, y + 2, z), (x, y + 12, z - 3), (x - 22, y + 24, 4), (40, -150, r), (-60, -146, r), (-120, -118, r), (-138, -60, r), (-138, 200, r), (-134, 306, r), (-146, 372, r),
                                  (-184, 394, 16), (kx + 8, ky + 60, 130), (kx + 2, ky + 40, 262), (kx, ky + 24, kz - 12), (kx, ky + 8, kz), (kx, ky - 1, kz)], 2.2, c, 7, 4))  # fmt: skip
    x, y, z = (p + q for p, q in zip(mouse.cord_end(), MOUSE, strict=True))
    out.append(geo.tube("cordm", [(x, y - 2, z), (x, y + 10, z - 2), (x - 6, y + 24, 2), (330, -166, 2), (250, -156, 2), (100, -161, 2), (-60, -159, 2), (-132, -128, 2), (-150, -60, 2), (-150, 200, 2),
                                  (-148, 300, 2), (-166, 356, 3), (-206, 372, 22), (mx - 9, my + 44, 130), (mx - 3, my + 30, 262), (mx, my + 18, mz - 10), (mx, my + 6, mz), (mx, my - 1, mz)], 1.95, c, 7, 3))  # fmt: skip
    x, y, z = (p + q for p, q in zip(mon.EXIT, MON, strict=True))
    R = 4.1
    out.append(geo.tube("cordv", [(x, y + 20, z), (x, y + 30, z - 1), (x - 4, y + 52, z - 26), (x - 14, y + 66, 34), (x - 50, y + 84, R), (-110, 402, R), (-180, 420, R), (-236, 418, R),
                                  (vx + 14, vy + 82, 20), (vx, vy + 64, 74), (vx, vy + 44, 122), (vx, vy + 16, vz - 2), (vx, vy - 2, vz)], R, c, 9, 4))  # fmt: skip
    # ferrite bead on the signal cord, a little way before the plug
    a, b = geo.Vector((-222, 419.2, 9.6)), geo.Vector((-188, 420.4, 9.6))
    out += ferrite(m, a, b)
    return out


def ferrite(m, a, b):
    """White cylinder, 19 mm across and 34 long, lying on the desk with the cord through it."""
    import math

    ax = (b - a).normalized()
    u = geo.Vector((0, 0, 1))
    v = ax.cross(u)
    n = 18

    def ring(p, r):
        return [p + (u * math.cos(2 * math.pi * i / n) + v * math.sin(2 * math.pi * i / n)) * r for i in range(n)]

    ob = geo.loft(
        "ferrite",
        [ring(a, 5.0), ring(a, 8.6), ring(a + ax * 1.0, 9.6), ring(b - ax * 1.0, 9.6), ring(b, 8.6), ring(b, 5.0)],
        m["ferrite"],
        False,
        False,
    )
    geo.shade(ob, math.radians(40))
    return [ob]


def plain_far(dark):
    """What is finer than a texel of the far picture bakes to loose ticks there: the fans' red and blue wires are blackened,
    the mouse's joints taken away. The near version is written by then."""
    import bmesh

    def marked(ob, name):
        g = ob.vertex_groups[name].index
        return {v.index for v in ob.data.vertices if any(q.group == g for q in v.groups)}

    ob = geo.bpy.data.objects["system"]
    mine, lay = marked(ob, "wires"), ob.data.uv_layers["art"].data
    for lp in ob.data.loops:
        if lp.vertex_index in mine:
            lay[lp.index].uv = dark
    # dark discs close behind both fan guards: the bake's rays end before the depth of the case and returned the sheet's own tone
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    uv = bm.loops.layers.uv["art"]
    slot = next(p.material_index for p in ob.data.polygons if p.vertices[0] in mine)  # the wires lie on the plate atlas
    for (u, z), r in ((rear.FAN, 45.0), (rear.HUB, 45.0)):
        ring = ports.circle(r, 32, rear.X(u) + TOWER[0], rear.Z(z))
        f = bm.faces.new([bm.verts.new((x, rear.F - 2.2 + TOWER[1], zz)) for x, zz in ring])
        f.normal_update()
        if f.normal.y < 0:
            f.normal_flip()
        f.material_index = slot
        for lp in f.loops:
            lp[uv].uv = dark
    bm.to_mesh(ob.data)
    bm.free()
    ob = geo.bpy.data.objects["mouse"]
    mine = marked(ob, "near_only")
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.index in mine], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


def far_solids(m, arts):
    b = m["beige"]
    plain_far(arts["swatch"]["void"])
    return place(case.far(b, b), TOWER) + place(mon.far(b), MON) + place(keys.far(b), KEYS) + place(mouse.far(b), MOUSE)


def build(a, arts):
    import commodore as cbm

    m = materials(a)
    bezel = case.bezel(m, arts)
    cover, fixed = case.shell(m)
    cover += rear.latch(m)
    body = [
        *fixed,
        *base.foot(m, arts),
        *base.under(m, arts),
        *case.frame(m),
        *case.drives(m, arts),
        *rear.panel(m, arts),
    ]
    parts, glass = mon.monitor(m, arts)
    board = keys.keyboard(m, arts)
    mice = mouse.mouse(m, arts)
    cords = cables(m, arts)
    cbm.swatch(body, {n: arts["swatch"][n] for n in live.BARE}, m["bare"])
    for group in (bezel, cover, body, parts, board, mice, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*bezel, *cover, *body], TOWER)
    place([*parts, glass], MON)
    place(board, KEYS)
    place(mice, MOUSE)
    tx, ty = TOWER[0], TOWER[1]
    hinges = {"flap_fd0": tuple(p + q for p, q in zip(case.FLAP_HINGE, TOWER, strict=True))}
    works = live.controls({"system": [*body, *bezel], "monitor": parts, "keyboard": board}, hinges)
    return {
        "controls": works,
        "groups": {"system": body, "monitor": parts, "keyboard": board, "mouse": mice, "cables": cords},
        "glass": glass, "ground": paint(m["beige"]), "far": lambda: far_solids(m, arts), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (1024, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_cover": {"of": "system", "parts": cover, "pivot": (tx - 82, ty + 230, 220), "move": (-130, 480, 0), "order": 1},
            "panel_bezel": {"of": "system", "parts": bezel, "pivot": (tx, ty, 220), "move": (0, -170, 0), "order": 2},
        },
        "bays": {"system": ((tx - 76, ty + 40, 31), (tx + 78, ty + 424, 427))} if case.HOLLOW else {},
    }  # fmt: skip


from machines.xpst_open import open_art, open_kit  # noqa: E402, F401
