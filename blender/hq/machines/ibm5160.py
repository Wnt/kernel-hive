"""IBM PC/XT 5160 desk set for the stations vision, msdoswin1 and bootos: system unit, 5153 colour
display, Model F keyboard, the PC Mouse of Mouse Systems on its pad, and their cables. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the unit opens, in this order:
  1 panel_display, panel_video      unplug the display, lift it off to the rear: 260 mm back, 200 mm up
  1 panel_keyboard, panel_lead      unplug the keyboard and put it aside with its lead: 600 mm to the left
  2 panel_screws   the five cover screws at the rear come out backwards, 40 mm
  3 panel_cover    front moulding and sheet cover, one assembly, slide forward 420 mm, clear of the drives
A panel makes one movement, so a plug leaves its socket in the same line as the part it belongs to.
"""

import math
import sys

import apple
import commodore as cbm
import geo
import panels
import pipeline as pl

from machines import ibm5160_art as print_art
from machines import ibm5160_kbd as kbd
from machines import ibm5160_live as live
from machines import ibm5160_monitor as mon
from machines import ibm5160_mouse as mouse
from machines import ibm5160_open as inside
from machines import ibm5160_open_art as inside_art
from machines import ibm5160_rear as rear
from machines import ibm5160_unit as unit
from machines import paint, place

UNIT = (0, -140, 0)
MON = (0, UNIT[1] + 27, unit.H)
KEYS = (6, -272, 0)
PAD, MOUSE, TURN = (394, -266, 0), (404, -268, mouse.PAD[2]), -4  # to the right of the keyboard


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#cdc9b8", 0.6, normal=0.35, **g),
        "grey": pl.material("grey", "#9f9c90", 0.62, normal=0.4, **g),
        "mon": pl.material("mon", "#cbc7b8", 0.58, normal=0.3, **g),
        "panel": pl.material("panel", "#30353c", 0.55, normal=0.25, **g),
        "black": pl.material("black", "#222429", 0.6),
        "drive": pl.material("drive", "#232529", 0.8, normal=0.8, **g),
        "pit": pl.material("pit", "#101113", 1.0),
        "bracket": pl.material("bracket", "#bdb9b1", 0.42, 0.55),
        "steel": pl.material("steel", "#c2c2be", 0.32, 0.9),
        "key": pl.material("key", "#cfcaba", 0.55, tex=f"{a}/ibm_keys.png"),
        "keydark": pl.material("keydark", "#918c80", 0.55, tex=f"{a}/ibm_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/ibm_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.6, tex=f"{a}/ibm_plates.png"),
        "screen": pl.material("screen", "#1c2422", 0.1),
        "tube": pl.material("tube", "#27302f", 0.12),
    }
    # the grain texture overrides the roughness value: the drive fronts are duller than it gives
    nt = m["drive"].node_tree
    socket = nt.nodes["Principled BSDF"].inputs["Roughness"]
    for link in list(socket.links):
        nt.links.remove(link)
    socket.default_value = 0.72
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def din_plug(m, x, y, z):
    """Keyboard plug pushed into the socket at the rear, its cord end pointing back."""
    n = 40

    def ring(r, d, rib=0.0):
        rs = [(r - rib * (i % 2), 2 * math.pi * i / n) for i in range(n)]
        return [geo.Vector((x + q * math.cos(t), y + d, z + q * math.sin(t))) for q, t in rs]

    prof = [
        (6.7, 0),
        (8.4, 0.4),
        (8.8, 1.2),
        (8.8, 13),
        (10.0, 13.4, 0.5),
        (10.0, 26, 0.5),
        (8.8, 27.4),
        (5.8, 28.4),
        (4.9, 30),
        (3.9, 42),
        (2.6, 42.4),
    ]
    body = geo.loft("dinbody", [ring(*p) for p in prof], m["cable"], False, True)
    geo.shade(body, math.radians(28))
    return [geo.cylinder("dinshell", 6.9, y - 7, y + 1, "y", m["steel"], (x, z), 20), body]


def video_plug(m, x, y, z):
    """DE-9 hood of the display cable on the adapter: tapering hood, two screws, strain relief."""

    def lp(w, h, r, d):
        return geo.xz(geo.rrect(w, h, r, 3, x, z), y + d)

    hood = geo.loft("hood", [lp(14.6, 31.6, 2, 0), lp(15.6, 32.6, 2.4, 0.6), lp(15.6, 32.6, 2.4, 9), lp(15.2, 30, 3, 13), lp(13.6, 19, 5, 29),
                             lp(12.6, 13.4, 5.6, 36), lp(11, 11.4, 5, 37)], m["hood"], True, True)  # fmt: skip
    geo.shade(hood, math.radians(32))
    out = [hood, geo.cylinder("relief", 4.7, y + 36, y + 49, "y", m["cable"], (x, z), 14, 0.8)]
    for s in (-1, 1):
        out.append(geo.cylinder("hoodscrew", 2.6, y + 9, y + 20, "y", m["steel"], (x, z + s * 12.4), 12, 0.4))
    return out


def cables(m):
    """Keyboard cord round the left of the unit; display cable down to the adapter."""
    ux, uy = UNIT[0], UNIT[1]
    bx, by, bz = kbd.boot_end()
    bx, by = bx + KEYS[0], by + KEYS[1]
    dx, dz, dy = ux + rear.X(274), rear.Z(21), uy + rear.FACE + 0.6
    side, c = ux - 272, m["cable"]
    a, b = (side + 1, by + 88, 9.2), (side - 2, uy + 352, 9.2)
    r = 6.6  # the coil starts and ends on its own right-hand side, where the straight cord meets it
    out = [
        geo.tube("cord", [(bx, by - 4, bz), (bx, by + 5, bz - 3), (bx - 22, by + 20, 9), (side + 40, by + 30, 5), (side + 13, by + 56, 5), (a[0] + r, a[1] - 9, 5), (a[0] + r, a[1], a[2])], 2.5, c, 10, 6),
        apple.coil("coil", [a, (side - 3, uy + 70, 8.2), (side - 5, uy + 220, 8.2), b], r, 2.45, 42, c, 6, 10),
        geo.tube("cord", [(b[0] + r, b[1], b[2]), (b[0] + r, b[1] + 8, b[2] + 4), (side + 4, uy + 392, 6), (side + 34, uy + 452, 4.6), (side + 120, uy + 484, 4.6), (dx - 60, uy + 482, 6),
                          (dx - 8, uy + 470, 20), (dx, dy + 50, dz - 1), (dx, dy + 38, dz)], 2.5, c, 10, 6),
        *din_plug(m, dx, dy, dz),
    ]  # fmt: skip
    ex, ey, ez = (p + q for p, q in zip(mon.EXIT, MON, strict=True))
    vx, vz, vy = ux + rear.slot_x(6), rear.Z(45.5), uy + rear.BACK + 5.2
    out.append(geo.tube("video", [(ex, ey - 3, ez), (ex, ey + 10, ez - 1), (ex - 4, ey + 48, ez - 20), (ex - 12, ey + 86, 96), (ex - 34, ey + 104, 26),
                                  (ex - 84, ey + 118, 5.2), (ex - 170, ey + 134, 5.2), (vx + 34, ey + 128, 5.2), (vx + 3, vy + 98, 16), (vx, vy + 62, vz - 8),
                                  (vx, vy + 46, vz), (vx, vy + 40, vz)], 3.6, c, 11, 6))  # fmt: skip
    return out + video_plug(m, vx, vy, vz)


def mouse_cord(m):
    """From the mouse round the right of the unit to the serial card in the first slot."""
    x, y, z = UNIT[0] + rear.slot_x(0), UNIT[1] + rear.BACK - 1.5, rear.Z(57.9)
    out, (px, py, pz) = mouse.serial_box(m, x, y, z)
    a, (cx, cy, cz) = math.radians(TURN), mouse.CORD
    sx, sy, sz = (
        MOUSE[0] + cx * math.cos(a) - cy * math.sin(a),
        MOUSE[1] + cx * math.sin(a) + cy * math.cos(a),
        MOUSE[2] + cz,
    )
    r = 2.1
    out.append(geo.tube("cord", [(sx, sy - 2, sz), (sx, sy + 9, sz - 0.4), (sx - 1, sy + 26, 7), (sx - 6, sy + 58, r + 0.8), (sx - 40, sy + 108, r + 0.6), (300, -40, r + 0.6), (278, 60, r + 0.6), (276, 240, r + 0.6),
                                 (246, 340, r + 0.6), (160, 382, r + 0.6), (40, 390, r + 0.6), (-14, 390, r + 0.8), (-44, 384, 14), (px, 374, 48), (px, py + 26, pz - 8), (px, py + 12, pz), (px, py - 2, pz)], r, m["mcord"], 8, 6))  # fmt: skip
    return out


def hide_seams(m):
    """The near file is written before the far version is made: from here on its groups are only what
    the far bake looks at, and joints narrower than its pixels would come out as dotted lines."""
    import bmesh
    import bpy

    half = pl.material("vent_half", "#928e82", 0.7)
    dark = pl.material("vent_dark", "#0c0c0d", 0.7)
    extra = {"monitor": place([mon.seam_cover(m["grey"]), *mon.tube_backing(m["tube"], m["mon"])], MON),
             "system": place([unit.seam_cover(m["grey"]), *unit.vent_cover(m["cream"], half, dark)], UNIT)}  # fmt: skip
    for name, obs in extra.items():
        me = bpy.data.objects[name].data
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
    # the far version has no cords: only their plugs at the rear may leave a mark on it
    me = bpy.data.objects["cables"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y < 240], context="VERTS")
    bm.to_mesh(me)
    bm.free()


def far_solids(m):
    hide_seams(m)
    k, h, u0 = m["cream"], unit.H, unit.U0

    def lp(w, z0, z1, r, y, lean=False):
        return [
            geo.Vector((x, y + (unit.lean(z) if lean else 0), z))
            for x, z in geo.rrect(w, z1 - z0, r, 2, 0, (z0 + z1) / 2)
        ]

    box = geo.loft("f", [lp(493, 12, h - 3, 8, 0, True), lp(500, 9, h, 10, 4, True), lp(500, 9, h, 10, unit.SEAM), lp(496, 9, h - 0.6, 10, unit.D)], k)  # fmt: skip
    hole = geo.hull("s", [(u0 + 158, -9, 24.6), (u0 + 478, -9, 24.6), (u0 + 478, 14, 127.4), (u0 + 158, 14, 127.4)],
                    [(u0 + 161, 31, 36), (u0 + 470, 31, 36), (u0 + 470, 31.01, 123), (u0 + 161, 31.01, 123)], None)  # fmt: skip
    geo.cut(box, [hole], k)
    out = place([box, geo.box("f", (432, 360, 8), (0, 226, 1.5), k, 0)], UNIT)
    return (
        out
        + place(mon.far(k), MON)
        + place(kbd.far(k), KEYS)
        + place(mouse.far(k), MOUSE, TURN)
        + place(mouse.far_pad(k), PAD)
    )


def build(a, arts):
    m = materials(a)
    cover = unit.bezel(m, arts) + unit.cover(m, arts)
    screws = rear.cover_screws(m)
    body = unit.base(m) + unit.drives(m, arts) + rear.panel(m, arts)
    body.append(live.recess(geo.box("fill_core", (470, 334, 126), (0, 222, 8), m["void"], 0), *unit.FD))
    parts, glass = mon.monitor(m, arts)
    keys = kbd.keyboard(m, arts)
    cords = cables(m)
    mice = place(mouse.mouse(m, arts), MOUSE, TURN) + place(mouse.pad(m, arts), PAD)
    mlead = mouse_cord(m)
    for group in (cover, screws, body, parts, keys, cords, mice, mlead):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*cover, *screws, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    uy = UNIT[1]
    n = next(i for i, o in enumerate(cords) if o.name.startswith("video"))  # the keyboard's lead comes first
    off = {"pivot": MON, "move": (0, 260, 200), "order": 1}
    aside = {"pivot": KEYS, "move": (-600, 25, 0), "order": 1}
    if "--case" in sys.argv:  # the picture goes with the display
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(off["move"], 0.001)
    rod = tuple(u + f + d for u, f, d in zip(UNIT, unit.FD, (live.XM, *live.ROD), strict=True))
    return {
        "controls": live.controls({"system": body, "monitor": parts}, {"lever_fd0": rod}),
        "groups": {"system": body, "monitor": [], "keyboard": [], "mouse": mice, "cables": mlead},
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_display": {"of": "monitor", "parts": parts, **off},
            "panel_keyboard": {"of": "keyboard", "parts": keys, **aside},
            "panel_lead": {"of": "cables", "parts": cords[:n], **aside},
            "panel_video": {"of": "cables", "parts": cords[n:], **off},
            "panel_screws": {"of": "system", "parts": screws, "pivot": (0, uy + rear.FACE, 75), "move": (0, 40, 0), "order": 2},
            "panel_cover": {"of": "system", "parts": cover, "pivot": (0, uy, 75), "move": (0, -420, 0), "order": 3},
        },
        "bays": {"system": ((-214, uy + 60, 17), (222, uy + 386, 136))},
    }  # fmt: skip


def open_art(a):
    return inside_art.artwork(a)


def open_kit(a, arts):
    return inside.open_kit(inside.materials(materials(a), a), arts, UNIT)
