"""Dell Dimension 8100 (2000-2001) desk set for the stations winxp, kolibrios, helenos, aros, ubuntu and freebsd411:
tower, black Dell E770s display, black Dell Enhanced QuietKey SK-8100 keyboard, Microsoft IntelliMouse Optical and their cables.
No speakers: no photograph of the right ones was found (dim8100.sources.md).
Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the tower opens, in this order (Dell's User's Guide, "Removing the Cover" and "Front Panel"):
  1 panel_cover   left half of the covers: press the round button at the lower left of the front, swing the lower
                  edge out (58 degrees about the joint of the top), then lift it away, 200 mm up and 160 mm out
  2 panel_front   front panel with its silver parts: release tab at the top, tilt the top forward 35 degrees about
                  the two hooks at the bottom and lift it off, 120 mm forward and 60 mm up
The right half of the covers stays on the chassis. The drives stay in the chassis when the front comes off.
"""

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import dim8100_art as print_art
from machines import dim8100_case as case
from machines import dim8100_e770 as mon
from machines import dim8100_front as front
from machines import dim8100_kbd as kbd
from machines import dim8100_live as live
from machines import dim8100_mouse as mouse
from machines import dim8100_rear as rear
from machines import paint, place

TOWER = (228.0, -170.0, case.FOOT)
MON = (-122.0, -120.0, 0.0)
KEYS = (-122.0, -345.0, 0.0)
MOUSE = (190.0, -308.0, 0.0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#34363e", 0.52, normal=0.4, **g),
        "silver": pl.material("silver", "#a9abaf", 0.42, 0.35, speck=f"{a}/dim_flake.png", **g, normal=0.06),  # paint with metal flakes
        "mousesilver": pl.material("mousesilver", "#b3b5b9", 0.4, 0.35),
        "button": pl.material("button", "#6a6d73", 0.36, 0.4),
        "mbutton": pl.material("mbutton", "#a3a5aa", 0.42, 0.1),
        "drive": pl.material("drive", "#2b2d33", 0.62, normal=0.15, **g),
        "sheet": pl.material("sheet", "#c6cecb", 0.45, 0.15),
        "zinc": pl.material("zinc", "#a3afac", 0.4, 0.3),
        "bracket": pl.material("bracket", "#bdb8ac", 0.4, 0.35),
        "steel": pl.material("steel", "#c6c7c6", 0.3, 0.9),
        "rubber": pl.material("rubber", "#141519", 0.6),
        "mousecase": pl.material("mousecase", "#17181c", 0.48, normal=0.12, **g),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/dim_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/dim_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/dim_plates.png"),
        "screen": pl.material("screen", "#1b1d1e", 0.1),
        "tube": pl.material("tube", "#1b1d1e", 0.1),
    }
    m["bare"] = pl.material("bare", "#ffffff", 0.5, tex=f"{a}/dim_plates.png")  # `plate` without the baked shade
    m["bare"]["noao"] = 1
    m["print"], m["chrome"] = m["plate"], m["decal"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def at(p, off):
    return tuple(a + b for a, b in zip(p, off, strict=True))


def cables(m, arts):
    """Keyboard and mouse cords round the tower's left side to the PS/2 sockets, signal cable to the graphics card."""
    c = m["cable"]
    tx, ty, tz = TOWER
    py = ty + rear.IO_Y + 1.6
    out = []
    kx, ky, kz = at(kbd.CORD, KEYS)
    gx = tx - 128  # the lane between monitor and tower
    kp, mp = (tx + 79.0, tz + 230.5), (tx + 63.7, tz + 230.5)
    r = 2.3
    out.append(geo.tube("cord", [(kx, ky + 10, kz), (kx + 6, ky + 26, 8), (kx + 60, ky + 34, r + 0.3), (gx - 40, ky + 26, r + 0.3), (gx, ky + 70, r + 0.3), (gx - 2, 0, r + 0.3), (gx + 2, 200, r + 0.3), (gx + 20, py + 60, r + 0.3),
                                 (gx + 90, py + 104, r + 1), (kp[0] - 40, py + 98, 44), (kp[0] - 6, py + 78, kp[1] - 60), (kp[0], py + 60, kp[1] - 6), (kp[0], py + 31, kp[1])], r, c, 7, 5))  # fmt: skip
    sx, sy, sz = at(mouse.CORD, MOUSE)
    grey = m["mousegrey"]
    out.append(geo.tube("cord", [(sx, sy, sz), (sx - 2, sy + 13, 3), (sx - 16, sy + 23, r), (sx - 40, sy + 26, r), (sx - 64, sy + 34, r), (gx + 12, sy + 74, r), (gx + 10, 0, r), (gx + 12, 200, r), (gx + 34, py + 44, r), (gx + 96, py + 82, r + 1),
                                 (mp[0] - 34, py + 82, 50), (mp[0] - 6, py + 72, mp[1] - 60), (mp[0], py + 58, mp[1] - 8), (mp[0], py + 31, mp[1])], 1.9, grey, 7, 5))  # fmt: skip
    out += ports.minidin_plug(m, *kp, py, "violet", 20) + ports.minidin_plug(m, *mp, py, "green", 20)
    vx, vz, vy = tx + 57.7, tz + case.SLOT_Z[0], ty + case.SLOT
    mx, my, mz = at(mon.CABLE, MON)
    out.append(geo.tube("video", [(mx, my - 2, mz), (mx, my + 14, mz - 3), (mx + 10, my + 40, 30), (mx + 30, my + 74, 4.2), (mx + 90, my + 118, 4.2), (gx + 40, vy + 116, 4.2), (vx - 46, vy + 128, 22), (vx - 6, vy + 112, vz - 40),
                                  (vx, vy + 84, vz - 6), (vx, vy + 56, vz)], 3.7, c, 9, 5))  # fmt: skip
    out += ports.dsub_plug(m, vx, vz, vy, 31, 15, 41, "blue", 24.99, 8.4)
    fx = geo.Vector((mx + 60, my + 98, 9.2))  # ferrite core on the signal cable
    core = geo.cylinder("ferrite", 8.6, -19, 19, "x", c, (0, 0), 16, 2)
    out.append(geo.move(geo.move(core, (0, 0, 0), (0, 0, 36)), fx))
    return out


def far_tower(m):
    k, W, H, D = m["case"], case.W, case.H, case.D
    lp = [(-W / 2, 0), (W / 2, 0), (W / 2, 408), (W / 2 - 6, H), (-W / 2 + 6, H), (-W / 2, 408)]
    body = geo.prism("f", lp, "y", -8, D, k)
    geo.cut(body, [geo.box("s", (184, 12, 436), (0, D, 2), None, 0)], k)
    xs = [-97, -64, -32, 0, 32, 64, 97]
    face = [(x, front.bow(x) - 0.4) for x in xs] + [(97, 14), (-97, 14)]
    skin = geo.prism("f", face, "z", 0, H - 0.5, k)
    for v in skin.data.vertices:
        if v.co.y < 13:
            v.co.y += front.C(v.co.z)
    foot = geo.box("f", (212, 381, 9.4), (0, 200.5, -case.FOOT), k, 0)
    return [body, skin, foot]


def hide_seams():
    """The near file is already written: from here on `system` is only what the far bake looks at. The joint round the badge is
    narrower than its pixels, so a flat strip in its tone covers it."""
    import math

    import bmesh
    import bpy

    joint = pl.material("far_joint", "#7d8086", 0.5)
    bx, bz, br = front.LOGO
    ring = [[geo.Vector((bx + r * math.cos(a), front.F(bx, bz + r * math.sin(a)) - 0.6, bz + r * math.sin(a))) for a in (2 * math.pi * i / 40 for i in range(41))] for r in (br - 0.5, br + 0.7)]
    obs = [front.surface("f", ring, joint)]
    place(obs, TOWER)
    me = bpy.data.objects["system"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    for ob in obs:
        mat = ob.data.materials[0]
        if mat.name not in me.materials:
            me.materials.append(mat)
        for p in ob.data.polygons:
            p.material_index = me.materials.find(mat.name)
        bm.from_mesh(ob.data)
        bpy.data.objects.remove(ob)
    bm.to_mesh(me)
    bm.free()


def far_solids(m):
    hide_seams()
    k = m["case"]
    return place(far_tower(m), TOWER) + place(mon.far(k), MON) + place(kbd.far(k), KEYS) + place(mouse.far(k), MOUSE, 180)


def build(a, arts):
    m = materials(a)
    left, right = case.cover(m, -1), case.cover(m, 1)
    face = front.front(m, arts)
    body = right + case.chassis(m) + case.foot(m) + front.drives(m, arts) + rear.rear(m, arts)
    screen_parts, glass = mon.monitor(m, arts)
    keys = kbd.keyboard(m, arts)
    rat = mouse.mouse(m | {"silver": m["mousesilver"]}, arts)
    place([*left, *face, *body], TOWER)
    place([*screen_parts, glass], MON)
    place(keys, KEYS)
    place(rat, MOUSE, 180)
    cords = cables(m, arts)
    cbm.swatch(body, {n: arts["swatch"][n] for n in live.BARE}, m["bare"])
    for group in (left, face, body, screen_parts, keys, rat, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    x, y, z = TOWER
    works = live.controls({"system": [*body, *face], "monitor": screen_parts, "keyboard": keys})
    return {
        "controls": works,
        "groups": {"system": body, "monitor": screen_parts, "keyboard": keys, "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["case"]), "far": lambda: far_solids(m), "far_size": 2048, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_cover": {"of": "system", "parts": left, "pivot": (x, y + 214, z + case.H), "axis": (0, 1, 0), "deg": 58, "move": (-160, 0, 200), "order": 1},
            "panel_front": {"of": "system", "parts": face, "pivot": (x, y, z), "axis": (1, 0, 0), "deg": 35, "move": (0, -120, 60), "order": 2},
        },
        "bays": {"system": ((x - 87, y + 30, z + 6), (x + 94, y + 376, z + 430))},
    }  # fmt: skip


from machines.dim8100_open import open_art, open_kit  # noqa: E402, F401
