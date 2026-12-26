"""Three Rivers PERQ 1A (1980-81): cabinet with 8-inch floppy, portrait monitor, keyboard, graphics tablet with pen.

All pieces stand on one level, as in Three Rivers' own advertisement; a hall may move the cabinet to the floor, as each piece has its group.
Desk frame: origin at the middle of the set, front -Y, millimetres. Sources and estimates: perq.sources.md.

How the cabinet opens (the order follows the frames of a machine taken apart; the way the panels are held is an estimate):
  1 panel_front  pulls straight forward, 160 mm, in one piece with its black strip; the switch comes with it
  2 panel_rear   pulls straight back, 190 mm; the cables stay in the backplane and pass its openings after their plugs are out
  3 panel_top    top and upper sides, one folded sheet, straight up, 170 mm
  4 panel_left, panel_right  lower side sheets, outwards, 150 mm and 40 mm (keyboard and monitor stand on that side)
"""

import math

import commodore as cbm
import geo
import openable as op
import pipeline as pl

from machines import paint, place
from machines import perq_art as print_art
from machines import perq_case as case
from machines import perq_desk as desk
from machines import perq_inside as inside
from machines import perq_inside_art as inside_art
from machines import perq_live as live
from machines import perq_monitor as mon
from machines import perq_open as opened
from machines import perq_rear as rear

UNIT = (-370.0, -330.0, 0.0)
MON = (45.0, -80.0, 0.0)
KEYS = (45.0, -330.0, 0.0)
TAB = (455.0, -128.0, 0.0)
PRINTER = (747.0, 596.3, 7.8)  # where the plug of the printer beside it lies (`with` in perq.json, `video_cable` in lbpcx_feed.py)


def art(a):
    return print_art.artwork(a)


def open_art(a):
    return inside_art.artwork(a)


def open_kit(a, arts):
    """The cabinet alone; the pieces on the desk stay as they are."""
    shell = op.closed(build(a, arts), "system")
    return opened.open_kit(arts, inside.materials(a), shell, UNIT)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#d9d0bd", 0.55, normal=0.3, **g),
        "white": pl.material("white", "#cfc7b8", 0.5, normal=0.16, **g),
        "brown": pl.material("brown", "#675143", 0.58, normal=0.42, **g),
        "taupe": pl.material("taupe", "#8a7e71", 0.55, normal=0.3, **g),
        "black": pl.material("black", "#1b1d20", 0.5, normal=0.2, **g),
        "drive": pl.material("drive", "#0d1216", 0.58, normal=0.2, **g),
        "pit": pl.material("pit", "#060505", 1.0),
        "steel": pl.material("steel", "#b9bbbc", 0.34, 0.85),
        "keylow": pl.material("keylow", "#4b5252", 0.48),
        "key": pl.material("key", "#ffffff", 0.48, tex=f"{a}/perq_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/perq_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/perq_plates.png"),
        "screen": pl.material("screen", "#2c3331", 0.12),
        "tube": pl.material("tube", "#2c3331", 0.12),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def at(loc, p):
    return tuple(a + b for a, b in zip(loc, p, strict=True))


def bend(pts, r=55.0, step=12.0):
    """Points of a cord through `pts`: straight runs joined by round bends of radius r, tighter only where a run is short."""
    p = [geo.Vector(q) for q in pts]
    out = [p[0]]
    for i in range(1, len(p) - 1):
        a, b = p[i - 1] - p[i], p[i + 1] - p[i]
        room = min(a.length * (1 if i == 1 else 0.5), b.length * (1 if i == len(p) - 2 else 0.5)) * 0.98
        a, b = a.normalized(), b.normalized()
        half = a.angle(b) / 2
        turn = math.pi - 2 * half
        if turn < 0.02:
            out.append(p[i])
            continue
        t = min(r / math.tan(half), room)
        rad = t * math.tan(half)
        c = p[i] + (a + b).normalized() * (rad / math.sin(half))
        u, v = p[i] + a * t - c, p[i] + b * t - c
        n = max(2, math.ceil(math.degrees(turn) / step))
        for k in range(n + 1):
            f = k / n
            out.append(c + (u * math.sin((1 - f) * turn) + v * math.sin(f * turn)) / math.sin(turn))
    return [*out, p[-1]]


def cables(m):
    """Display, keyboard, tablet and printer cords to the backplane, mains cord behind the cabinet."""
    out = []
    back = UNIT[1] + case.D

    def data(name, n, rad, start, lane):
        """From its plug along the desk and in lane `lane` behind the cabinet, up through the cable opening to its connector."""
        parts, (x, y, z) = rear.hood(m, name, n)
        out.extend(place(parts, UNIT))
        x, y = x + UNIT[0], y + UNIT[1]
        low = rad + 0.4
        sill = rear.CABLES[2] + rad + 2
        lift = (back + lane - 34, low + 7) if lane < 150 else (back + 150, low + 11)  # the outermost cord passes over the lanes of the others
        end = [(x, back + lane, low), (x, *lift), (x, back + 6, sill), (x, y + 12, sill + 1), (x, y, z)]
        out.append(geo.tube("cord", bend([*start, (start[-1][0], back + lane, low), *end]), rad, m["cable"], 8, 1))

    plug, p = mon.cable_plug(m)
    out += place(plug, MON)
    x, y, z = at(MON, p)
    data("J5", 37, 4.2, [(x, y, z), (x, y + 20, z), (x, y + 44, 4.6)], 78)
    x, y, z = at(KEYS, desk.KCORD)
    side = MON[0] + 178
    data("J3", 15, 3.0, [(x, y, z), (x, y + 16, z), (x + 14, y + 40, 3.4), (side, y + 72, 3.4)], 106)
    x, y, z = at(TAB, desk.TCORD)
    data("J2", 9, 2.6, [(x, y, z), (x, y + 24, z), (x, y + 56, 3.0)], 134)
    x, y, z = PRINTER
    out += [geo.move(o, PRINTER) for o in rear.printer_joint(m)]
    data("J1", 50, 4.2, [(x, y + 49, z), (x, y + 76, 5.0), (x - 90, y + 70, 4.6)], 200)
    parts, (x, y, z) = rear.mains_plug(m)
    out += place(parts, UNIT)
    x, y = x + UNIT[0], y + UNIT[1]
    e = (x - 122, back + 292, 11.0)
    pts = [(x, y - 2, z + 1.5), (x, y + 10, z - 11), (x, back + 34, 4.4), (x, back + 170, 4.4), (x - 100, back + 270, 4.4), e]
    out.append(geo.tube("mains", bend(pts, 110, 10), 3.9, m["cord"], 8, 1))
    out += rear.wall_plug(m, *e, 45)
    return out


def far_solids(m, glass):
    far_view(glass)
    k = m["brown"]
    return place(case.far(k), UNIT) + place(mon.far(k), MON) + place(desk.far_keyboard(k), KEYS) + place(desk.far_tablet(k), TAB)


def far_view(glass):
    """The near file is written before the far version is made, so its parts may now be changed for the bake of the far one:
    cords outside the cabinet go; what lies deep behind the openings of the rear comes up close behind them, as the bake looks
    only 26 mm deep; glass, gasket and the dark room behind the hood go, as they come between its slopes and the bake; and the
    prints lie down on their ground, which else gets a thin shadow round them."""
    import bmesh
    import bpy

    glass.hide_render = True
    edge = UNIT[1] + 655

    def in_cabinet(c):
        return abs(c.x - UNIT[0]) < case.W / 2 and c.y < edge

    def on_glass(c):
        x, y, z = mon.unlean([a - b for a, b in zip(c, MON, strict=True)])
        return abs(x) < mon.OPEN[0] / 2 + 0.8 and abs(z - mon.OPEN_Z) < mon.OPEN[1] / 2 + 0.8 and 20 < y < 115

    for name in ("cables", "system", "monitor"):
        me = bpy.data.objects[name].data
        bm = bmesh.new()
        bm.from_mesh(me)
        kinds = [set(mat.name.split(".")) for mat in me.materials]
        for f in bm.faces:
            if "decal" in kinds[f.material_index]:
                f.normal_update()
                for v in f.verts:
                    v.co -= f.normal * 0.07

        def unwanted(f, name=name, kinds=kinds):
            c = f.calc_center_median()
            return not in_cabinet(c) if name == "cables" else name == "monitor" and (kinds[f.material_index] & {"tube", "pit"} or on_glass(c))

        drop = [f for f in bm.faces if unwanted(f)]
        print(f"[hq] far: {name} loses {len(drop)} of {len(bm.faces)} faces", flush=True)
        bmesh.ops.delete(bm, geom=drop, context="FACES")
        if name != "monitor":
            for v in bm.verts:
                y = v.co.y - UNIT[1]
                if 575 < y < 650:  # the panel itself begins at 651
                    v.co.y = UNIT[1] + 645.5 + (y - 575) * 0.09
        bm.to_mesh(me)
        bm.free()


def build(a, arts):
    m = materials(a)
    panels = {"front": case.front_panel(m, arts), "rear": rear.rear_panel(m, arts), "top": case.top_cover(m), "left": case.side_cover(m, -1), "right": case.side_cover(m, 1)}
    body = case.frame(m) + rear.rear(m, arts)
    display, glass = mon.monitor(m, arts)
    table = place(desk.keyboard(m, arts), KEYS) + place(desk.tablet(m), TAB)
    cords = cables(m)
    for group in (body, display, table, cords, *panels.values()):
        cbm.swatch(group, arts["swatch"], m["plate"])
    for group in (body, *panels.values()):
        place(group, UNIT)
    place([*display, glass], MON)

    groups = {"system": body, "monitor": display, "desk": table, "cables": cords}

    def door(name, pivot, move, order):
        return {"of": "system", "parts": panels[name], "pivot": at(UNIT, pivot), "move": move, "order": order}

    return {
        "groups": groups, "controls": live.controls(groups, at(UNIT, case.SEAT)),
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m, glass), "noao": (), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "desk": (2048, 2048), "cables": (512, 512)},
        "planar": {"desk": ("key",)},
        "panels": {
            "panel_front": door("front", (0, 0, 335), (0, -160, 0), 1),
            "panel_rear": door("rear", (0, case.D, 335), (0, 190, 0), 2),
            "panel_top": door("top", (0, 335, case.H), (0, 0, 170), 3),
            "panel_left": door("left", (-case.W / 2, 335, 270), (-150, 0, 0), 4),
            "panel_right": door("right", (case.W / 2, 335, 270), (40, 0, 0), 4),
        },
        "bays": {"system": tuple(at(UNIT, p) for p in case.BAY)},
    }  # fmt: skip
