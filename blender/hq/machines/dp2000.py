"""Compaq Deskpro 2000 (desktop case, Pentium MMX, 1997) for the station nt351, with the Compaq 151FS display,
an RT101-type keyboard and the wheel-less M-S34 mouse. Desk frame: origin at the desk-top centre, front -Y, mm.

How the unit opens, in this order. No travel passes through the keyboard, a cord or another part:
  1 panel_display  the display with its glass, up and back, clear of the cover's own travel
    panel_video    its captive cable, along with it: the plug leaves the socket before it rises to the recess's edge
  2 panel_screws   two thumbscrews at the rear come out backwards, 45 mm
  3 panel_cover    sheet cover, up and a little back (the real one slides back first; the cords lie there)
  4 panel_bezel    front moulding with its button, blanks and badge, forward and up over the keyboard
Lamps, diskette flap and the display's button flap work on the closed machine: dp2000_live.py.
"""

import sys

import commodore as cbm
import geo
import panels
import pipeline as pl
import ports

from machines import dp2000_art as print_art
from machines import dp2000_kbd as kbd
from machines import dp2000_live as live
from machines import dp2000_monitor as mon
from machines import dp2000_mouse as rodent
from machines import dp2000_rear as rear
from machines import dp2000_unit as unit
from machines import paint, place

UNIT = (0, -150, 0)
MON = (0, UNIT[1] + 40, unit.H)
KEYS = (-28, -292, 0)
LIFT = (0, 330, 220)  # the display's way off the cover
MOUSE, MTURN = (286, -276, 0), -8.0


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "bezel": pl.material("bezel", "#ccc5b2", 0.6, normal=0.4, **g),
        "cover": pl.material("cover", "#bfbaac", 0.55, normal=0.35, **g),
        "mon": pl.material("mon", "#cbc3ae", 0.6, normal=0.35, **g),
        "kcase": pl.material("kcase", "#cfcabb", 0.58, normal=0.3, **g),
        "mcase": pl.material("mcase", "#cfcabb", 0.4, normal=0.07, **g),  # smooth, slightly glossy
        "galv": pl.material("galv", "#b6bab8", 0.5, 0.1, normal=0.15, **g),
        "steel": pl.material("steel", "#c2c2be", 0.32, 0.9),
        "tin": pl.material("tin", "#c6c6c2", 0.36, 0.55),
        "key": pl.material("key", "#d6d2c5", 0.55, tex=f"{a}/dp_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/dp_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/dp_plates.png"),
        "screen": pl.material("screen", "#1b2022", 0.1),
        "tube": pl.material("tube", "#1b2022", 0.1),
    }
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def cables(m):
    """[video cable], [the other cords]: video cable down to the blue socket, keyboard and mouse cords round the right side to the rear."""
    ux, uy = UNIT[0], UNIT[1]
    y = uy + rear.PORT
    out = []
    ex, ey, ez = (p + q for p, q in zip(mon.EXIT, MON, strict=True))
    v = m["vcord"]
    n = 14
    boot = []
    for i in range(5):
        r = 7.4 - 0.45 * i
        for d, q in ((0, r), (3.4, r), (3.7, r * 0.84), (5.0, r * 0.84)):
            boot.append([geo.Vector((ex + p[0], ey + 0.4 + 5 * i + d, ez + p[1])) for p in ports.circle(q, n)])
    b = geo.loft("vboot", boot, v, False, True)
    out.append(b)
    vx, vz, vy = ux + rear.X(413.5), rear.Z(24.4), y
    h, ln = 5.8, 40
    out.append(geo.tube("video", [(ex, ey + 22, ez), (ex, ey + 40, ez - 2), (ex - 6, ey + 84, ez - 34), (ex - 22, ey + 104, 120), (ex - 60, ey + 104, 34), (ex - 104, ey + 122, 6.2), (vx + 6, ey + 134, 6.4),
                                  (vx - 30, vy + 152, 6.6), (vx - 26, vy + 112, 12), (vx - 5, vy + 84, vz - 3), (vx, vy + ln + 24, vz), (vx, vy + ln + 14, vz)], 4.1, v, 8, 4))  # fmt: skip
    out += ports.dsub_plug(m, vx, vz, vy + h - 5.0, 31, 14.4, ln, "vcord", 24.99, 8.2, 3.0, 6)
    video, out = out, []
    side = ux - unit.W / 2
    kx, ky, kz = (p + q for p, q in zip(kbd.EXIT, KEYS, strict=True))
    px, pz = ux + rear.X(315.5), rear.Z(25)
    # the keyboard's cord goes round the machine's left side as seen from the front, the mouse's round its right
    out.append(geo.tube("kcord", [(kx, ky + 12, kz), (kx, ky + 19, kz - 2), (kx - 26, ky + 28, 6), (kx - 120, ky + 30, 2.8), (side - 8, ky + 52, 2.8), (side - 26, uy + 90, 2.8), (side - 24, uy + 330, 2.8),
                                  (side - 6, uy + 470, 2.8), (side + 90, y + 126, 2.8), (px - 14, y + 104, 4), (px, y + 62, pz - 3), (px, y + 40, pz), (px, y + 32, pz)], 2.5, m["cord"], 8, 4))  # fmt: skip
    out += ports.minidin_plug(m, px, pz, y + 1.3, "orange", 23)
    c, s = 0.990268, -0.139173  # MTURN
    mx, my, mz = rodent.MEXIT
    sx, sy = MOUSE[0] + mx * c - (my - 1) * s, MOUSE[1] + mx * s + (my - 1) * c
    qx = ux + rear.X(333)
    right = ux + unit.W / 2
    out.append(geo.tube("mcord", [(sx, sy - 1, mz), (sx + 1.4, sy + 11, mz - 0.7), (sx + 2.2, sy + 32, 7.2), (sx - 0.6, sy + 58, 2.7), (right + 46, uy + 90, 2.4), (right + 30, uy + 300, 2.4), (right + 8, uy + 462, 2.4), (right - 90, y + 118, 2.4), (20, y + 122, 2.4),
                                  (qx + 22, y + 112, 3), (qx + 1, y + 78, pz - 4), (qx, y + 54, pz), (qx, y + 42, pz)], 2.1, m["cord"], 8, 4))  # fmt: skip
    out += rodent.plug(m, qx, pz, y + 1.3)
    return video, out


def hide_seams(m, arts):
    """The near file is already written: joints narrower than a pixel of the far texture are closed, and
    only the plugs of the cords stay, as the far version has no cords."""
    import bmesh
    import bpy

    extra = {"monitor": place([mon.seam_cover(m["mon"])], MON), "system": place([unit.seam_cover(m["cover"])], UNIT)}
    extra["mouse"] = place(rodent.far_covers(m), MOUSE, MTURN)
    cbm.swatch(extra["mouse"], arts["swatch"], m["plate"])
    for name, obs in extra.items():
        me = bpy.data.objects[name].data
        bm = bmesh.new()
        bm.from_mesh(me)
        for ob in obs:
            at = me.materials.find(ob.data.materials[0].name)
            for p in ob.data.polygons:
                p.material_index = max(at, 0)
            bm.from_mesh(ob.data)
            bpy.data.objects.remove(ob)
        bm.to_mesh(me)
        bm.free()
    # the mark on the power button is a print on a print: the far bake would give it a white ground
    me = bpy.data.objects["system"].data
    ink = me.materials.find(m["decal"].name)
    x, z = UNIT[0] + unit.X(434.5), unit.Z(96.5)
    bm = bmesh.new()
    bm.from_mesh(me)
    mark = [f for f in bm.faces if f.material_index == ink and f.calc_center_median().y < UNIT[1] + 30 and abs(f.calc_center_median().x - x) < 5 and abs(f.calc_center_median().z - z) < 5]
    bmesh.ops.delete(bm, geom=mark, context="FACES")
    # the box behind the diskette flap is too deep for the far bake: the dark plate below it grows up behind the flap
    at = UNIT[0] + unit.X(202), UNIT[1] + 22.4, unit.Z(96)
    for v in bm.verts:
        if abs(abs(v.co.x - at[0]) - 50) < 0.1 and abs(v.co.y - at[1]) < 0.6 and abs(v.co.z - at[2]) < 0.1:
            v.co.z += 12
    bm.to_mesh(me)
    bm.free()
    me = bpy.data.objects["cables"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < UNIT[1] + rear.PORT - 2 or v.co.y > UNIT[1] + unit.D + 40], context="VERTS")
    bm.to_mesh(me)
    bm.free()


def far_solids(m, arts):
    hide_seams(m, arts)
    k = m["bezel"]
    us = (0, 4, 90, 170, 240, 300, 345, 400, unit.W - 4, unit.W)
    pts = [unit.profile(u, 2.0 if u in (0, unit.W) else 0.0) for u in us]
    pick = (0, 1, 3, 6, 9, 11, 13, 16, 19, 21, 23, 25)
    front = geo.loft("f", [[p[i] for i in pick] for p in pts], k)
    body = geo.box("f", (unit.W - 0.4, unit.D - unit.SEAM, unit.CASE - 0.3), (0, (unit.D + unit.SEAM) / 2, unit.FEET), k, 0)
    geo.cut(body, [geo.prism("s", [(rear.X(u), rear.Z(v)) for u, v in ((202, 8), (440, 8), (440, 42), (415, 42), (415, 112), (202, 112))], "y", rear.FLOOR, unit.D + 9, None)], k)
    feet = [geo.box("f", (20, 20, 5), (x, y, 0), k, 0) for x in (-203, 203) for y in (50, 404)]
    out = place([front, body, *feet], UNIT)
    return out + place(mon.far(k), MON) + place(kbd.kbd_far(k), KEYS) + place(rodent.mouse_far(k), MOUSE, MTURN)


def build(a, arts):
    m = materials(a)
    front = unit.bezel(m, arts) + unit.fittings(m, arts)
    cover = unit.cover(m, arts)
    screws = rear.thumbscrews(m)
    body = unit.pan(m, arts) + unit.innards(m) + rear.panel(m, arts)
    parts, glass = mon.monitor(m, arts)
    keys = kbd.keyboard(m, arts)
    rat = rodent.mouse(m, arts)
    video, cords = cables(m)
    for group in (front, cover, screws, body, parts, keys, rat, video, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*front, *cover, *screws, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(rat, MOUSE, MTURN)
    on_desk = lambda p, at: tuple(a + b for a, b in zip(p, at, strict=True))  # noqa: E731
    hinges = {"flap_fd0": on_desk(unit.FLAP, UNIT), "flap_monitor": on_desk(mon.FLAP, MON)}
    works = live.works({"system": [*front, *body], "monitor": parts, "keyboard": keys}, hinges)
    uy = UNIT[1]
    off = {"pivot": (0, MON[1] + 114, MON[2]), "move": LIFT, "order": 1}
    if "--case" in sys.argv:  # the picture belongs to a panel too: it rides with the display
        glass.data.transform(panels.Matrix.Translation(-panels.Vector(off["pivot"])))
        glass.location = off["pivot"]
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(LIFT, 0.001)
    return {
        "groups": {"system": body, "monitor": [], "keyboard": keys, "mouse": rat, "cables": cords},
        "controls": works, "glass": glass, "ground": paint(m["bezel"]), "far": lambda: far_solids(m, arts), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_display": {"of": "monitor", "parts": parts, **off},
            "panel_video": {"of": "cables", "parts": video, **off},
            "panel_screws": {"of": "system", "parts": screws, "pivot": (0, uy + unit.D, 49), "move": (0, 45, 0), "order": 2},
            "panel_cover": {"of": "system", "parts": cover, "pivot": (0, uy + unit.D / 2, 65), "move": (0, 50, 185), "order": 3},
            "panel_bezel": {"of": "system", "parts": front, "pivot": (0, uy, 65), "move": (0, -120, 95), "order": 4},
        },
        "bays": {"system": ((-215, uy + 40, 7), (215, uy + 390, 120))},
    }  # fmt: skip


from machines.dp2000_open import open_art, open_kit  # noqa: E402, F401
