"""IBM PS/2 Model 77 486DX2 (type 9577) desk set for the station os2warp: system unit, IBM G40 display,
Model M keyboard, PS/2 mouse and their cords. Desk frame: origin at the desk-top centre, front -Y, mm.

How the unit opens, in this order:
  1 panel_front    the front moulding comes forward, FORWARD mm: clear of the drive fronts, short of the keyboard
  2 panel_cover    the sheet cover goes straight up, with panel_display and panel_lead riding on it
  3 panel_rear     the plastic rear cover snaps off the steel frame backwards, 70 mm
On the real unit the moulding and the sheet cover are one assembly that goes forward and then up (IBM's drawing). A
panel has one move only, so the first half is shown by the moulding and the second by the sheet cover.
The two black thumbscrews at the rear are only loosened: they stay in the frame, as the video frames show.
The drive front, blanks, grilles and control panel stay on the frame, as in IBM's exploded view.
The keyboard is the one of `valuepoint`; the mouse is the same type with its own shell (ps2m77_mouse.py).
"""

import math
import sys

import commodore as cbm
import geo
import keyboard as kb
import panels
import pipeline as pl
import ports

from machines import paint, place
from machines import ps2m77_art as print_art
from machines import ps2m77_live as live
from machines import ps2m77_monitor as mon
from machines import ps2m77_mouse as mouse
from machines import ps2m77_rear as rear
from machines import ps2m77_unit as unit
from machines import valuepoint_art as vpa
from machines import valuepoint_modelm as kbd
from machines.ps2m77_open import open_art, open_kit  # noqa: F401

UNIT = (0, -140, 0)
MON = (0, UNIT[1] + 87, unit.H)
KEYS = (-14, -290, 0)
MOUSE = (318, -286, 0)
FORWARD, LIFT = (0, -30, 0), (0, 0, 260)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#cfcbbd", 0.6, normal=0.55, **g),
        "sheet": pl.material("sheet", "#cbc7b9", 0.6, normal=0.45, **g),
        "pearl": pl.material("pearl", "#cbc8bc", 0.6, normal=0.4, **g),
        "ivory": pl.material("ivory", "#d0cab9", 0.55, normal=0.3, **g),
        "steel": pl.material("steel", "#c6c7c4", 0.3, 0.9),
        "stainless": pl.material("stainless", "#cdc9bf", 0.32, 0.5),
        "bright": pl.material("bright", "#e2e0d9", 0.3, 0.3),
        "steelgrey": pl.material("steelgrey", "#8d9294", 0.42, 0.45),
        "key": pl.material("key", "#d3d1c8", 0.55, tex=f"{a}/ps2_keys.png"),
        "keydark": pl.material("keydark", "#959388", 0.55, tex=f"{a}/ps2_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.55, tex=f"{a}/ps2_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/ps2_plates.png"),
        "screen": pl.material("screen", "#171b1a", 0.1),
        "tube": pl.material("tube", "#171b1a", 0.1),
    }
    m["print"] = m["plate"]
    for n, c in {**vpa.SWATCH, **print_art.SWATCH}.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def keyboard(m, arts):
    """The ValuePoint's Model M with simpler caps (two points at every corner in place of three, and `plain`), with the
    prints on the front faces of two keys, without the ring round its badge and the slits under it."""
    caps = kb.caps
    kb.caps = lambda *a: caps(*a[:10], 1, *a[11:12], plain=True)
    try:
        parts = kbd.keyboard(m, arts)
    finally:
        kb.caps = caps
    away = ("kseat", "kslit", "kpad")
    return [p for p in parts if not p.name.startswith(away)] + [front_print(m, arts, 15.5, "sysrq"), front_print(m, arts, 17.5, "break")]


def front_print(m, arts, col, name):
    """Lettering on the sloping front face of a key in the function row, `col` keys from the left."""
    u, top = kbd.U, 14.2 + 1.4 - 0.9  # height of the face's upper edge, see kbd.keyboard and kb.caps
    foot, head = -u / 2 - (u - 0.9) / 2, -u / 2 + 0.9 - (u - kbd.TOP[1] + 1) / 2
    t = (top - 2.6) / top
    ob = geo.decal("d_" + name, 10, 3.4, (kbd.FX + (col + 0.5) * u, foot + (head - foot) * t - 0.09, top * t), (1, 0, 0), (0, head - foot, top), m["decal"], arts[name][0])
    return kbd.rise(kbd.seat(ob, 0))


def desk(p, at):
    return tuple(a + b for a, b in zip(p, at, strict=True))


def turned(name, prof, mat, x, z, n):
    """Round plug body from (diameter, y) stations."""
    ob = ports.turned(name, [(ports.circle(d / 2, n), y) for d, y in prof], mat, x, z, True, True)
    geo.shade(ob, math.radians(35))
    return ob


def plug6(m, name, mat):
    """Six-pin plug with its ribbed grip, seated in the round socket."""
    x, y, z = desk(rear.port_at(name), UNIT)
    y += 2.4
    s = [(9.6, y), (12.2, y + 0.8), (12.6, y + 9)]
    for i in range(3):
        s += [(12.6, y + 10 + 3 * i), (11.2, y + 10.4 + 3 * i), (11.2, y + 12 + 3 * i), (12.4, y + 12.4 + 3 * i)]
    s += [(8.6, y + 24), (6.4, y + 33)]
    return [turned("plug6", s, m[mat], x, z, 14)], (x, y + 32, z)


def video_plug(m):
    """Moulded 15-pin plug with its two thumbscrews, seated on the adapter's connector."""
    x, y, z = desk(rear.video_at(), UNIT)
    body = [(31, 14.6, 3.5, y + 6), (31, 14.6, 3.5, y + 24), (27, 14, 6, y + 31), (15, 13, 6.4, y + 41), (10.6, 10.6, 5.2, y + 43)]
    ob = geo.loft("vgaplug", [geo.xz(geo.rrect(w, h, min(r, h * 0.49), 4, x, z), q) for w, h, r, q in body], m["cable"], True, False)
    geo.shade(ob, math.radians(38))
    relief = [(10.4, y + 42)]
    for i in range(4):
        d, q = 10.4 - 0.75 * i, y + 43 + 4.5 * i
        relief += [(d, q + 2.8), (d * 0.86, q + 3.1), (d * 0.86, q + 4.2), (d - 0.75, q + 4.5)]
    out = [ob, turned("vgarelief", [*relief, (6.6, y + 63)], m["cable"], x, z, 14), geo.box("vganose", (17.6, 6, 9), (x, y + 3.6, z - 4.5), m["steel"], 0.8, 1)]
    for q in (-1, 1):
        out.append(turned("thumb", [(4.8, y + 23), (6.4, y + 24.5), (6.4, y + 36), (5.2, y + 37)], m["cable"], x + q * 12.5, z, 12))
    return out, (x, y + 62, z)


def laid(pts, r, step=24.0):
    """Course of a cord: straight runs between pts, every corner rounded to the radius r (one number, or one a
    corner), a point every `step` degrees of a bend and none on the straights. Refuses a corner without room."""
    p = [geo.Vector(q) for q in pts]
    rs = r if isinstance(r, (list, tuple)) else [r] * (len(p) - 2)
    out, used = [p[0]], 0.0
    for i, rad in enumerate(rs, 1):
        a, b = p[i] - p[i - 1], p[i + 1] - p[i]
        room = a.length - used
        a, b = a.normalized(), b.normalized()
        turn = a.angle(b)
        used = rad * math.tan(turn / 2)
        if used > room + 1e-6 or used > (p[i + 1] - p[i]).length:
            raise ValueError(f"cord: no room for a bend of {rad} mm at point {i} {tuple(round(v) for v in pts[i])}: {used:.0f} of {room:.0f} mm")
        side = (b - a * a.dot(b)).normalized() if turn > 1e-4 else a
        n = max(1, math.ceil(math.degrees(turn) / step))
        for q in range(n + 1):
            t = turn * q / n
            out.append(p[i] - a * used + a * rad * math.sin(t) + side * rad * (1 - math.cos(t)))
    return [*out, p[-1]]


def coiled(x, y0, y1, z, big, turns, per=10):
    """The coil along y; it grows out of the straight cord in its first turn and closes into it in its last."""
    out, n = [], turns * per
    for i in range(1, n):
        e = min(1.0, i / per, (n - i) / per)
        a = 2 * math.pi * i / per
        out.append(geo.Vector((x + big * e * math.sin(a), y0 + (y1 - y0) * i / n, z + big * e * math.cos(a))))
    return out


def cables(m):
    """Coiled keyboard cord round the left of the unit, mouse cord round its right, display cable in a loop behind.
    No bend is tighter than 15 mm, the turns of the coil apart."""
    out, uy = [], UNIT[1] + unit.D
    side = -unit.W / 2 - 36
    parts, (px, py, pz) = plug6(m, "keyboard", "kcable")
    ex, ey, ez = desk(kbd.cord_end(), KEYS)
    c, z, low = m["kcable"], 9.2, 2.6
    y0, y1 = -40.0, 152.0
    start = laid([(ex, ey - 6, ez), (ex, ey + 21, low + 1), (side, ey + 21, low), (side, y0 - 60, low), (side, y0 - 25, z), (side, y0, z)], [18, 18, 40, 40])
    end = laid([(side, y1, z), (side, y1 + 25, z), (side, y1 + 60, low), (side, uy + 92, low), (px, uy + 92, low), (px, py + 14, pz), (px, py - 4, pz)], [40, 40, 34, 26, 26])
    out += [*parts, geo.tube("cord", [*start, *coiled(side, y0, y1, z, 6.5, 24, 12), *end], 2.45, c, 7, 1)]
    parts, (px, py, pz) = plug6(m, "mouse", "cable")
    mx, my, mz = desk(mouse.CORD, MOUSE)
    s2, low = unit.W / 2 + 36, 2.2
    way = [(mx, my - 2, mz), (mx, my + 24, low), (mx - 14, my + 90, low), (s2 + 8, my + 200, low), (s2, uy - 10, low), (s2 - 14, uy + 122, low), (60, uy + 138, low), (px, uy + 126, low), (px, py + 18, pz), (px, py - 4, pz)]
    out += [*parts, geo.tube("mcord", laid(way, [30, 90, 120, 200, 50, 300, 32, 30], 20), 2.0, m["cable"], 6, 1)]
    lead, (px, py, pz) = video_plug(m)
    p0, p1 = (desk(mon.exit_point(d), MON) for d in (-2, 12))
    way = [p0, p1, (p1[0] - 2, p1[1] + 8, 13), (px + 2, py + 36, 13), (px, py + 26, pz), (px, py - 3, pz)]
    lead += [geo.tube("video", laid(way, [60, 24, 20, 17], 18), 3.2, m["cable"], 8, 1)]
    return out, lead


def far_marks():
    """The near file is written by now: from here on its groups are only what the far bake looks at. The
    louvres are painted dark and the smallest print goes."""
    import bmesh
    import bpy

    mat = pl.material("vent_far", "#5d5a51", 0.7)
    me = bpy.data.objects["system"].data
    me.materials.append(mat)
    bm = bmesh.new()
    bm.from_mesh(me)
    ring = pl.material("ring_far", "#b9b9b4", 0.5)
    me.materials.append(ring)
    for ob in place(unit.vent_cover(mat) + rear.guard_far(ring), UNIT):
        slot = me.materials.find(ob.data.materials[0].name)
        for p in ob.data.polygons:
            p.material_index = slot
        bm.from_mesh(ob.data)
        bpy.data.objects.remove(ob)
    seam = place(mon.seam_far(mat), MON)
    head = bpy.data.objects["monitor"].data
    head.materials.append(mat)
    hm = bmesh.new()
    hm.from_mesh(head)
    for ob in seam:
        for p in ob.data.polygons:
            p.material_index = len(head.materials) - 1
        hm.from_mesh(ob.data)
        bpy.data.objects.remove(ob)
    hm.to_mesh(head)
    hm.free()
    # white print a pixel high would come out as a white patch: the badge's small letters and the 2.88
    ink = {i for i, q in enumerate(me.materials) if q and q.name.endswith("decal")}
    small = [(-173.6, 134.2, 11)]
    away = [f for f in bm.faces if f.material_index in ink and f.calc_center_median().y < UNIT[1] - 1.5
            and any(abs(f.calc_center_median().x - x) < r and abs(f.calc_center_median().z - z) < r for x, z, r in small)]  # fmt: skip
    key = bpy.data.objects["button_fd0"].data  # the 2.88 rides on the eject button
    print288 = [i for i, q in enumerate(key.materials) if q and q.name.endswith("decal")]
    if not away or not print288:
        raise ValueError(f"far: small print not found, materials {[q.name for q in me.materials]}")
    bmesh.ops.delete(bm, geom=away, context="FACES")
    bm.to_mesh(me)
    bm.free()
    bm = bmesh.new()
    bm.from_mesh(key)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index in print288], context="FACES")
    bm.to_mesh(key)
    bm.free()


def far_solids(m):
    far_marks()
    k = m["cream"]
    return place(unit.far(k), UNIT) + place(mon.far(k), MON) + place(kbd.far(k), KEYS) + place(mouse.far(k), MOUSE)


def build(a, arts):
    m = materials(a)
    moulding, cover = unit.bezel(m, arts), unit.cover(m)
    back = rear.cover(m, arts)
    body = unit.base(m) + unit.inserts(m, arts) + unit.framefront(m) + rear.frame(m, arts) + rear.thumbscrews(m)
    parts, glass = mon.monitor(m, arts)
    keys = keyboard(m, arts) + live.lock_lamps(m, arts)
    pointer = mouse.mouse(m, arts)
    cords, video = cables(m)
    for group in (moulding, cover, back, body, parts, keys, pointer, cords, video):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*moulding, *cover, *back, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(pointer, MOUSE)
    uy = UNIT[1]
    # the border of the tube has to stay in `groups` for near and far; only the case that opens carries it on the panel
    opens, edge = "--case" in sys.argv, next(p for p in parts if p.name.startswith("tube_edge"))
    head = [p for p in parts if p is not edge]
    if opens:
        head.append(edge)
    up = {"pivot": (0, uy, 80), "move": LIFT, "order": 2}
    kit = {
        "groups": {"system": body, "monitor": [] if opens else [edge], "keyboard": keys, "mouse": pointer, "cables": cords},
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_front": {"of": "system", "parts": moulding, "pivot": (0, uy, 80), "move": FORWARD, "order": 1},
            "panel_cover": {"of": "system", "parts": cover, **up},
            "panel_display": {"of": "monitor", "parts": head, **up},
            "panel_lead": {"of": "cables", "parts": video, **up},
            "panel_rear": {"of": "system", "parts": back, "pivot": (0, uy + unit.D, 80), "move": (0, 70, 0), "order": 3},
        },
        "controls": live.controls({"system": body, "monitor": parts, "keyboard": keys}, UNIT, unit.at),
        "bays": {"system": ((-212, uy + 31, 7), (212, uy + 345, 158))},
    }  # fmt: skip
    if opens:  # the picture rides with the display
        glass["group"], glass["order"], glass["deg"] = "monitor", 2, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(LIFT, 0.001)
    return kit
