"""Xerox 6085 Professional Computer System, sold as the 1186 for Lisp; stations daybreak and medley.

Processor, 19-inch display on its pedestal, keyboard, two-button mouse on its dotted pad, and their cables, set out
as in the main photo. The optional disk and tape units that can stand on the processor are left out, as there.
Desk frame: origin at the desk-top centre, front -Y, millimetres. Sources: sources.md.

How the processor opens, in the order of the service manual (REP 4.1 to 4.6):
  1 panel_rear   squeeze the two tabs, swing the power supply's cover back and down on its lower edge, 94 degrees
  2 panel_front  two screws at the foot; slides forward 220 mm (the first 12 mm of it upwards on the real one)
  3 panel_left, panel_right  side covers, outwards after a short lift off their hooks: the right one 160 mm, the left one
                 46 mm and then to the rear, as the display stands beside it
  4 panel_top    top cover, straight up 160 mm; the switch module stays on the chassis
"""

import math

import commodore as cbm
import geo
import pipeline as pl

from machines import paint, place
from machines.xdr6085 import art as print_art
from machines.xdr6085 import kbd
from machines.xdr6085 import live
from machines.xdr6085 import monitor as mon
from machines.xdr6085 import rear
from machines.xdr6085 import unit

# places and turns from the solved camera of the main photo, about the middle of the set
OX, OY = 190.0, 300.0
UNIT, UNIT_RZ = (504.0 - OX, 353.0 - OY, 0.0), 6.3
MON, MON_RZ = (80.0 - OX, 266.0 - OY, 0.0), 7.3
KEYS = (0.0 - OX, 0.0 - OY, 0.0)
MOUSE, MOUSE_RZ = (328.0 - OX, 78.0 - OY, 1.0), 7.0
PADS, PAD_RZ = (378.0 - OX, 112.0 - OY, 0.0), -10.0


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "brown": pl.material("brown", "#382d29", 0.62, normal=0.28, **g),
        "plum": pl.material("plum", "#645a5f", 0.5, normal=0.15, **g),
        "ivory": pl.material("ivory", "#cbc4ae", 0.58, normal=0.22, **g),
        "mauve": pl.material("mauve", "#6f6765", 0.58, normal=0.25, **g),
        "cover": pl.material("cover", "#483b36", 0.6, normal=0.28, **g),
        "pit": pl.material("pit", "#0d0b0c", 1.0),
        "steel": pl.material("steel", "#b9bbbc", 0.36, 0.85),
        "key": pl.material("key", "#d8d3c6", 0.55, tex=f"{a}/xdr_keys.png"),
        "keydark": pl.material("keydark", "#82807f", 0.55, tex=f"{a}/xdr_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/xdr_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.58, tex=f"{a}/xdr_plates.png"),
        "screen": pl.material("screen", "#1c2422", 0.1),
        "tube": pl.material("tube", "#2b322f", 0.12),
        "seam": pl.material("seam", "#1a1516", 0.9),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def spot(p, loc, rz):
    """A point of a machine's own frame, on the desk."""
    a = math.radians(rz)
    return (loc[0] + p[0] * math.cos(a) - p[1] * math.sin(a), loc[1] + p[0] * math.sin(a) + p[1] * math.cos(a), loc[2] + p[2])


def kb_(x, y, z):
    """A point of the flat keyboard frame, on the desk."""
    return spot(kbd.lifted(x, y, z), KEYS, 0)


def keyboard_cord(m):
    """Coiled cord with both plugs."""
    out = []
    # leaves the rear under the function strip, coiled behind it, round to the socket at the right
    ends, p = mon.plug(m)
    out += place(ends, MON, MON_RZ)
    px, py, pz = spot(p, MON, MON_RZ)
    a = kb_(kbd.HOOD_X, kbd.CD + 18, kbd.HOOD_Z)
    out += place(kbd.cord_plug(m), KEYS)
    r, w, k = 6.0, 2.6, m["coil"]
    # its line on the table, read off the main photo with the solved camera
    line = [(-112, 259), (-55, 257), (8, 254), (86, 253), (131, 256), (176, 275), (218, 300)]
    turns, (c0, c1) = kbd.coil("coil", [(KEYS[0] + x, KEYS[1] + y, r + w) for x, y in line], r, w, k, m["void"])
    out += [*turns,
            geo.tube("cord", [a, (a[0] - 1, a[1] + 14, a[2] - 1), (a[0] + 5, a[1] + 34, 15), (c0[0] - 7, c0[1] + 2, c0[2] + 1), c0], w, k, 8, 8),
            geo.tube("cord", [c1, (c1[0] + 7, c1[1] + 4, c1[2] + 1), (px + 1, py - 40, 14), (px + 14, py - 16, pz - 3), (px + 8, py - 1, pz), (px - 4, py, pz)], w, k, 8, 8)]  # fmt: skip
    return out


def wall_plug(m, at, turn):
    """Moulded three-pin plug of a 115 V cord, the cord entering at `at`. No photo shows it."""
    body = [geo.xz(geo.rrect(w, h, c, 3), y) for y, w, h, c in ((0, 8.4, 8.4, 4), (9, 10, 10, 4.5), (16, 21, 17, 6), (36, 26, 21, 5), (38, 24, 19, 4))]
    out = [geo.loft("wplug", body, m["cord"])]
    out += [geo.box("wblade", (1.5, 17, 6.4), (s * 6.35, 46, 0.4), m["steel"], 0) for s in (-1, 1)]
    out.append(geo.cylinder("wpin", 2.4, 37, 57, "y", m["steel"], (0, -5.6), 10, 0.8))
    return [geo.move(ob, at, (0, 0, turn)) for ob in out]


def cables(m):
    """Coiled keyboard cord to the pedestal, mouse cord, three cords from the display to the processor, mains cord."""
    c, k, out = m["cable"], m["coil"], keyboard_cord(m)
    # mouse: out of the channel at the keyboard's right side
    q0 = kb_(kbd.CW / 2 - 1, 128, 3)
    q1, q2 = spot((0, 55, 9), MOUSE, MOUSE_RZ), spot((-3, 78, 6), MOUSE, MOUSE_RZ)
    out.append(geo.tube("mcord", [q0, (q0[0] + 14, q0[1] - 6, 4), (q0[0] + 18, q0[1] + 26, 2.4), (q0[0] + 10, q0[1] + 72, 2.4), (q0[0] + 26, q0[1] + 88, 2.8), (q2[0] - 12, q2[1] + 26, 3.6), q2, q1], 1.7, k, 7, 10))
    # behind the display
    d, k, w = (spot(p, MON, MON_RZ) for p in mon.cord_ends())
    sag = 9.0

    def unit_(x, y, z):
        return spot((x, y, z), UNIT, UNIT_RZ)

    def run(name, start, x, n, z, rad, drop, floor):
        """From the display across the desk, under the clamp and up to its connector; `floor` is the lane on the desk."""
        hood, (hx, hy, hz) = rear.angled_hood(m, x, z, n)
        s = start
        fx = hx + (6 if n == 9 else 2)
        pts = [s, (s[0] + 1, s[1] + 18, s[2] - 1), (s[0] + 4, s[1] + 40, s[2] - 24), (s[0] + 10, s[1] + 50, 62), (s[0] + 34, s[1] + 62 + floor, 13), (s[0] + 90, s[1] + 70 + floor, rad + 0.4), unit_(90 - 0, rear.COVER + 96 + floor, rad + 0.4), unit_(fx + 4, rear.COVER + 58, rad + 0.6),
               unit_(fx, rear.COVER + 20, 14), unit_(fx, rear.COVER + 5.5 + rad, 46), unit_(fx, rear.COVER + 7 + rad, 80), unit_(hx + (6 if n == 9 else 0), hy + drop, (hz + 80) / 2), unit_(hx, hy + 1, hz - 26), unit_(hx, hy, hz)]  # fmt: skip
        return [geo.tube(name, pts, rad, c, 6, 6), *place(hood, UNIT, UNIT_RZ)]

    out += run("video", d, rear.card_x(1), 15, rear.SPOT["display"], 3.9, sag, 0)
    out += run("kbcord", k, rear.card_x(4), 9, rear.SPOT["keybd"], 3.0, sag, 16)
    # display's mains cord: over the floor lane, in by the notch, up to the outlet inside the cover
    for start, (x, z), dx, floor in ((w, (rear.OUTLET[0] + 4, rear.OUTLET[1]), 0.0, 32), (None, (rear.INLET[0] + 6, rear.INLET[1]), 9.0, 0)):
        body, (hx, hy, hz) = rear.mains_plug(m, x, z)
        out += place(body, UNIT, UNIT_RZ)
        nx, ny = rear.XC - 14 - dx * 0.9, rear.COVER
        up = [unit_(nx, ny + 12, rear.NOTCH - 14), unit_(nx - 1, ny - 7, rear.NOTCH - 2 + dx * 0.4), unit_(nx - 8, ny - 22, rear.NOTCH + 30), unit_(hx + 2, hy + 6, (hz + rear.NOTCH) / 2 + 26), unit_(hx, hy, hz - 14), unit_(hx, hy, hz)]
        low = [unit_(nx + 1, ny + 17, 92), unit_(nx + 1, ny + 12, 46), unit_(nx + 1, ny + 24, 12)]
        if start:
            s = start
            pts = [s, (s[0] + 1, s[1] + 18, s[2] - 1), (s[0] + 4, s[1] + 40, s[2] - 24), (s[0] + 10, s[1] + 50, 62), (s[0] + 34, s[1] + 62 + floor, 13), (s[0] + 90, s[1] + 70 + floor, 3.9), unit_(60, ny + 96 + floor, 3.9), unit_(nx + 14, ny + 70, 4.2), *low[::-1], *up]
        else:  # the processor's own cord ends in its plug, lying behind it
            out += wall_plug(m, unit_(nx - 54, ny + 150, 11), UNIT_RZ + 14)
            pts = [unit_(nx - 54, ny + 151, 11), unit_(nx - 46, ny + 120, 12), unit_(nx - 31, ny + 92, 11.5), unit_(nx - 10, ny + 62, 5), *low[::-1], *up]
        out.append(geo.tube("mains", pts, 3.6, m["cord"], 6, 6))
    return out


def hide_cords(m):
    """The near file is written before the far version is made. The far version has no cords, so none may
    leave a mark or a shadow on it."""
    import bmesh
    import bpy

    me = bpy.data.objects["cables"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=bm.faces[1:], context="FACES")
    bm.to_mesh(me)
    bm.free()
    back = place(mon.tube_backing(m["tube"]), MON, MON_RZ)[0]
    me = bpy.data.objects["monitor"].data
    bm = bmesh.new()
    bm.from_mesh(me)
    slot = me.materials.find(m["screen"].name)
    if slot < 0:
        me.materials.append(m["screen"])
        slot = len(me.materials) - 1
    for p in back.data.polygons:
        p.material_index = slot
    bm.from_mesh(back.data)
    bm.to_mesh(me)
    bm.free()
    bpy.data.objects.remove(back)


def for_the_bake(m, art_dir):
    """What the far bake sees besides the machine: one ray is cast for each point of a map with 1.5 mm between
    them, so fine lines get wider stand-ins and prints get pictures that are already softened to that size."""
    import bmesh
    import bpy

    line, pale = pl.material("farline", "#211917", 0.8), pl.material("farpale", "#a19b8c", 0.6)
    ivory = pl.material("farivory", "#c4bdab", 0.6)
    extra = {"system": place([*unit.far_lines(line), *unit.far_filling(m["brown"]), *rear.far_filling(line)], UNIT, UNIT_RZ),
             "keyboard": place(kbd.far_lines(pale), KEYS),
             "desk": place([geo.box("l", (53, 91, 6.4), (0, 0, 0.5), ivory, 0)], MOUSE, MOUSE_RZ)}  # fmt: skip
    for group, obs in extra.items():
        me = bpy.data.objects[group].data
        bm = bmesh.new()
        bm.from_mesh(me)
        for ob in obs:
            mat = ob.data.materials[0]
            if me.materials.find(mat.name) < 0:
                me.materials.append(mat)
            for p in ob.data.polygons:
                p.material_index = me.materials.find(mat.name)
            bm.from_mesh(ob.data)
            bpy.data.objects.remove(ob)
        bm.to_mesh(me)
        bm.free()
    for img in bpy.data.images:
        for n in ("keys", "decals", "plates"):
            if img.filepath.endswith(f"xdr_{n}.png"):
                img.filepath = f"{art_dir}/xdr_{n}_far.png"
                img.reload()


def far_solids(m, art_dir):
    hide_cords(m)
    for_the_bake(m, art_dir)
    k = m["brown"]
    out = place([*unit.far(k), *rear.far(k)], UNIT, UNIT_RZ) + place(mon.far(k), MON, MON_RZ) + place(kbd.far(k), KEYS)
    return out + place(kbd.far_mouse(k), MOUSE, MOUSE_RZ) + place(kbd.far_pad(k), PADS, PAD_RZ)


def build(a, arts):
    m = materials(a)
    panels = {"front": unit.front_cover(m), "left": unit.side_cover(m, -1), "right": unit.side_cover(m, 1), "top": unit.top_cover(m), "rear": rear.rear_cover(m, arts)}
    body = unit.base(m) + unit.chassis(m) + unit.switch_module(m, arts) + rear.frame(m) + rear.cards(m, arts) + rear.supply(m, arts) + rear.clamp(m, arts)
    parts, glass = mon.monitor(m)
    keys = place(kbd.keyboard(m, arts), KEYS)
    desk = place(kbd.mouse(m, arts), MOUSE, MOUSE_RZ) + place(kbd.pad(m, arts), PADS, PAD_RZ)
    cords = cables(m)
    for group in (body, parts, keys, desk, cords, *panels.values()):
        cbm.swatch(group, arts["swatch"], m["plate"])
    for group in (body, *panels.values()):
        place(group, UNIT, UNIT_RZ)
    place([*parts, glass], MON, MON_RZ)
    t = math.radians(UNIT_RZ)
    ax, ay = (math.cos(t), math.sin(t), 0), (-math.sin(t), math.cos(t), 0)  # the processor's own right and rear

    def way(x=0.0, y=0.0, z=0.0):
        return tuple(x * p + y * q + (z if i == 2 else 0) for i, (p, q) in enumerate(zip(ax, ay, strict=True)))

    def at(x, y, z):
        return spot((x, y, z), UNIT, UNIT_RZ)

    return {
        "groups": {"system": body, "monitor": parts, "keyboard": keys, "desk": desk, "cables": cords},
        "controls": live.controls(body),
        "glass": glass, "ground": paint(m["ivory"]), "far": lambda: far_solids(m, a), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 2048), "desk": (1024, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_rear": {"of": "system", "parts": panels["rear"], "pivot": at((rear.XC + rear.XE) / 2, rear.COVER - 4, 62), "axis": ax, "deg": -94, "order": 1},
            "panel_front": {"of": "system", "parts": panels["front"], "pivot": at(0, 0, 250), "move": way(y=-220), "order": 2},
            "panel_left": {"of": "system", "parts": panels["left"], "pivot": at(-120, 150, 250), "move": way(x=-46, y=120), "order": 3},
            "panel_right": {"of": "system", "parts": panels["right"], "pivot": at(120, 150, 250), "move": way(x=160), "order": 3},
            "panel_top": {"of": "system", "parts": panels["top"], "pivot": at(0, 150, 500), "move": (0, 0, 160), "order": 4},
        },
        "bays": {"system": bay_box()},
    }  # fmt: skip


def bay_box():
    """The empty card cage, as an upright box that fits inside the turned processor."""
    p = [spot((x, y, 0), UNIT, UNIT_RZ) for x, y in ((-78, 40), (78, 40), (78, 226), (-78, 226))]
    return ((max(p[0][0], p[3][0]), max(p[0][1], p[1][1]), 64), (min(p[1][0], p[2][0]), min(p[2][1], p[3][1]), 464))


def open_art(a):
    from machines.xdr6085 import inside_art as xdr6085_inside_art

    return print_art.artwork(a) | xdr6085_inside_art.artwork(a)


def open_kit(a, arts):
    from machines.xdr6085 import inside as xdr6085_inside

    return xdr6085_inside.open_kit(materials(a), a, arts, UNIT, UNIT_RZ)
