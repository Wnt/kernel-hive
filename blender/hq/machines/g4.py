"""Apple Power Mac G4 (Gigabit Ethernet, M5183, 2000) in the graphite case, with the 17 inch graphite Studio Display,
the black Apple Pro Keyboard and Apple Pro Mouse, for the stations macos9 and macosx.
Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it opens (one step, no tools):
  1 panel_door   pull the ring latch at the top of the right-hand side; the side turns down about its lower edge by 90
                 degrees and lies flat on the desk. It carries the silver side panel, the port plate and the slot covers.
The handles, the blue ends and top, the left side, fan grille and power inlet stay. The bay behind is empty.
Display, keyboard and mouse are closed units.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import apple_pro_input as pro
from machines import g4_art as ga
from machines import g4_front as front
from machines import g4_live as live
from machines import g4_rear as rear
from machines import g4_shell as sh
from machines import paint, place
from machines import studio_display17 as sd

UNIT = (285, 70, 0)
MON = (-95, -120, 0)
KEYS = (-95, -262, 0)
MOUSE = (205, -285, 0)


def art(a):
    return ga.artwork(a)


def materials(a):
    m = {
        "blue": pl.material("blue", ga.SWATCH["blue"], 0.5, normal=0.12, grain=a),
        "blueb": pl.material("blueb", "#768397", 0.62, normal=0.12, grain=a),  # the rear: seen in its own shade, and dull in the wells
        "silver": pl.material("silver", "#cdd0d3", 0.3, 0.12),
        "steel": pl.material("steel", "#c3c6c8", 0.3, 0.9),
        "gloss": pl.material("gloss", "#101116", 0.1),
        "sheet": pl.material("sheet", "#ffffff", 0.38, tex=f"{a}/g4_sheet.png"),
        "decal": pl.material("decal", "#ffffff", 0.25, tex=f"{a}/g4_decals.png", blend=True),
        "clear": pro.clear_material(a),
        "hclear": pro.clear_material(a, far=(0.27, 0.32, 0.38), name="hclear"),  # handles
        "mclear": pro.clear_material(a, far=(0.03, 0.03, 0.035), name="mclear"),
        "prokey": pro.key_material(a),
        "screen": pl.material("screen", "#17191b", 0.1),
        "pit": pl.material("pit", "#0c0d0f", 0.95),  # inside the mains inlet: dull, so that no light glares in it
        "bright": pl.material("bright", "#c9cdcf", 0.3),
        "tube": pl.material("tube", "#1b1d1f", 0.12),
    }
    for n, c in (ga.SWATCH | pro.SWATCH | sd.SWATCH).items():  # all end up in `sheet`, see cbm.swatch
        if n not in m:
            m[n] = pl.material(n, c, 0.4)
    m["latchc"] = m["rim"]
    m["bright"]["noao"] = 1  # small silver screws in deep recesses would bake black
    m["print"] = m["sheet"]
    return m


def steelwork(m, arts):
    """Sheet-metal lining of the case: far wall, front bulkhead, top, underside."""
    wall = [(-172, 96), (-122, 64), (122, 64), (172, 96), (172, 336), (122, 366), (-122, 366), (-172, 336)]
    out = [geo.prism("c_wall", wall, "x", -89, -88, m["steel"])]
    bulkhead = geo.box("c_front", (176, 1.0, 252), (0, -180, 90), m["steel"], 0)
    geo.cut(bulkhead, [geo.box("c", (148, 9, 44), (0, -180, 270.6), None, 0)])  # the drives look through it
    out.append(bulkhead)
    out.append(geo.box("c_top", (160, 280, 1.0), (0, 0, 386), m["steel"], 0))
    ys = [-150, -120, -60, 0, 60, 120, 150]

    def half(y):
        return sh.side_x(sh.MID - 37, y) - 4.5

    out.append(geo.prism("c_floor", [(half(y), y) for y in ys] + [(-half(y), y) for y in reversed(ys)], "z", 38.0, 39.0, m["steel"]))
    out.append(geo.wrap_decal("c_under", lambda u, v: geo.Vector((2 * u * half(300 * v), -300 * v, 37.4)), m["sheet"], arts["under"][0], 1, 6))
    for z in (52, 372):
        out.append(geo.box("c_rail", (8, 270, 12), (84, 0, z), m["steel"], 0.8, 1))
    return out


def door_lining(m):
    q = [(-172, 92), (-122, 66), (122, 66), (150, 80), (150, 352), (122, 366), (-122, 366), (-172, 340)]
    out = [geo.prism("d_wall", q, "x", 90, 91, m["steel"])]
    big, small = ([(y * k, 216 + (z - 216) * k) for y, z in q] for k in (1.0, 0.985))
    out.append(geo.loft("d_flange", [geo.yz(big, 90.5), geo.yz(big, 81), geo.yz(small, 81), geo.yz(small, 90.5)], m["steel"], False, False))
    return out


def tower(m, arts):
    """(parts that stay, parts of the door)"""
    body = [sh.blue("front", "end", -1, m["blue"]), sh.blue("lid", "lid", 1, m["blue"])]
    body += [sh.blue("foot", "lid", -1, m["blue"], -1, -0.71), sh.blue("foot", "lid", -1, m["blue"], 0.71, 1)]
    fixed, door = rear.face(m)
    body += fixed
    sh.gut(body[0], lambda p: abs(p.x) < 85 and 113 < p.z < 316)  # behind the front insert
    live.window(body[0])
    sh.gut(body[1], lambda p: abs(p.x) < 79 and abs(p.y) < 138 and p.z < sh.MID + sh.face("lid", p.x, p.y) - 1.6)
    body += front.front(m, arts) + rear.fixed_face(m, arts) + steelwork(m, arts)
    body += sh.side_panel(m, arts, -1, False)
    for sy in (-1, 1):
        for sz in (-1, 1):
            body += sh.handle(m, sy, sz)
            for sx in (-1, 1):
                body += [fn(sx, sy, sz, m["blueb" if sy > 0 else "blue"]) for fn in (sh.cheek, sh.curtain)]
    door += sh.side_panel(m, arts, 1, True) + rear.port_plate(m, arts) + rear.slots(m, arts) + door_lining(m)
    return body, door


def off(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def cables(m):
    c, out = m["k_cord"], []
    # keyboard to the lower... first USB port of the computer
    y = rear.PLATE_Y + UNIT[1]
    ux, uz = UNIT[0] - rear.px(4.9), rear.pz(102.3)
    plug = pro.usb_plug(m)
    for o in plug:
        geo.move(o, (ux, y + 0.6, uz), (0, 90, 0))
    out += plug
    k = off(KEYS, pro.CORD)
    rx = UNIT[0] - 155
    out.append(geo.tube("kbdcord", [(k[0], k[1] - 2, k[2]), (k[0], k[1] + 14, 8), (k[0] + 40, k[1] + 44, 2.4), (k[0] + 150, k[1] + 62, 2.4), (rx - 20, k[1] + 130, 2.4),
                                    (rx, 60, 2.4), (rx, 330, 2.4), (rx + 40, 392, 2.4), (ux - 34, y + 156, 40), (ux - 6, y + 104, uz - 26), (ux, y + 60, uz - 2), (ux, y + 44, uz)], 2.0, c, 6, 4))  # fmt: skip
    # mouse to the keyboard's right-hand port
    px, py, pz = off(KEYS, pro.USB_R)
    plug = pro.usb_plug(m)
    for o in plug:
        geo.move(o, (px + 0.8, py, pz), (0, 0, -90))
    out += plug
    w = off(MOUSE, pro.MOUSE_CORD)
    out.append(geo.tube("mousecord", [(px + 44, py, pz), (px + 58, py + 1, pz - 3), (px + 84, py + 12, 2.0), (w[0] - 6, w[1] + 78, 2.0), (w[0] + 14, w[1] + 46, 2.0), (w[0] + 3, w[1] + 16, 6), (w[0], w[1], w[2])], 1.7, c, 8, 3))  # fmt: skip
    # captive video cable of the display to the graphics card
    vx, vy, vz = UNIT[0] - rear.VGA_U, UNIT[1] + rear.SLOT_Y + 0.6, rear.SLOTS[0] - 1.5
    out += vga_plug(m, vx, vy, vz)
    e = off(MON, sd.CABLE)
    out.append(geo.tube("videocord", [(e[0], e[1] - 6, e[2]), (e[0], e[1] + 14, e[2] - 1), (e[0] - 1, e[1] + 32, e[2] - 14), (e[0] - 2, e[1] + 44, e[2] - 50), (e[0], e[1] + 50, 70), (e[0] + 22, e[1] + 56, 6),
                                      (e[0] + 130, e[1] + 80, 4.2), (vx - 110, vy + 150, 4.2), (vx - 14, vy + 134, 50), (vx, vy + 96, vz - 24), (vx, vy + 62, vz - 1), (vx, vy + 48, vz)], 3.6, c, 7, 4))  # fmt: skip
    x, yy, zz = e[0] - 2, e[1] + 44, e[2] - 50
    core = geo.cylinder("ferrite", 9.5, -18, 18, "z", m["sd_ferrite"], (0, 0), 14, 1.2)
    out.append(geo.move(core, (x, yy, zz), (3, 0, 0)))
    return out


def vga_plug(m, x, y, z):
    """Fifteen-pin plug in a pale moulded hood with two thumbscrews."""
    s = [(31.6, 13.0, 2.2, y + 6.0), (33.0, 14.4, 3.0, y + 7.0), (33.0, 14.4, 3.0, y + 27), (24, 13, 4, y + 34), (12, 11, 5, y + 38), (9.6, 9.6, 4.7, y + 39), (8.4, 8.4, 4.1, y + 54)]
    out = [ports.grip("v_hood", s, m["k_cord"], x, z), geo.box("v_nose", (30, 5.4, 11.6), (x, y + 3.0, z - 5.8), m["steel"], 0.6, 1)]
    for q in (-1, 1):
        out.append(geo.cylinder("v_screw", 2.6, y + 25, y + 40, "y", m["k_cord"], (x + q * 12.5, z), 10))
    return out


def far_solids(m):
    k = m["blue"]
    ob = []
    q = [(-197, 82), (-178, 43), (-148, 30), (-90, 37), (90, 37), (148, 30), (178, 43), (197, 82), (191, 130), (191, 302), (197, 350), (178, 389), (148, 402), (90, 395), (-90, 395), (-148, 402), (-178, 389),
         (-197, 350), (-191, 302), (-191, 130)]  # fmt: skip
    st = [(1.0, 0.0), (1.0, 0.6)]
    loops = []
    for s, _k in ((-1, st), (1, st)):
        lp = [geo.Vector((s * (sh.CORNER + 1 if abs(y) == 178 else sh.side_x(z - sh.MID, y)), y, z)) for y, z in q]
        inner = [geo.Vector((s * sh.side_x((z - sh.MID) * 0.6, y * 0.6), y * 0.6, sh.MID + (z - sh.MID) * 0.6)) for y, z in q]
        loops += [inner, lp] if s < 0 else [lp, inner]
    ob.append(geo.loft("f", loops, k))
    for sy in (-1, 1):
        for sz in (-1, 1):
            rows = []
            for i in range(9):
                th = math.pi * i / 8
                a, b = sh._arch(0.0, th), sh._arch(1.0, th)
                n = geo.Vector((-5.0 * math.cos(th), 3.2, -3.2))  # the inner wall also stands clear of the outer at the feet
                rows.append([geo.Vector((p.x, -sy * p.y, sh.MID + sz * p.z)) for p in (a, b, b + n, a + n)])
            ob.append(geo.loft("f", rows, k, False, False))
    place(ob, UNIT)
    ob += place(sd.far(m, k), MON)
    kb = [geo.hull("f", [(-226, -61, 1), (226, -61, 1), (226, 61, 1), (-226, 61, 1)], [(-224, -59, 23), (224, -59, 23), (224, 59, 25), (-224, 59, 25)], k),
          geo.box("f", (362, 24, 13), (0, 71, 2), k, 0)]  # fmt: skip
    ob += place(kb, KEYS)
    lv = [(0.86, 1), (1.0, 8), (0.94, 20), (0.7, 29), (0.35, 33)]
    ob += place([geo.loft("f", [pro._oval(pro.MW * r, pro.ML * r, z, 12) for r, z in lv], k)], MOUSE)
    return ob


def build(a, arts):
    m = materials(a)
    body, door = tower(m, arts)
    parts, glass = sd.display(m, arts)
    keys, rat = pro.keyboard(m, arts, True), pro.mouse(m, arts)
    cords = cables(m)
    names = {n: uv for n, uv in arts["swatch"].items() if n != "blue"}
    for group in (body, door, parts, keys, rat, cords):
        cbm.swatch(group, names, m["sheet"])
    place([*body, *door], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(rat, MOUSE)
    # the clear tray unwraps into one huge strip that squeezes everything else out of the keyboard's shade map; it takes no
    # shade itself, so it goes with the caps, whose map is projected from above
    caps = [o for o in keys if o.name.startswith(("caps", "k_clear", "k_lamp"))]
    keys = [o for o in keys if o not in caps]
    ux, uy = UNIT[:2]
    return {
        "controls": live.controls(body, caps, parts, UNIT),
        "groups": {"system": body, "monitor": parts, "keyboard": keys, "caps": caps, "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["blue"]), "far": lambda: far_solids(m), "noao": ("cables",), "under": 40,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (1024, 1024), "caps": (2048, 1024), "mouse": (512, 512)},
        "planar": {"caps": ("prokey",)},
        "panels": {"panel_door": {"of": "system", "parts": door, "pivot": (ux + 88, uy, 36), "axis": (0, 1, 0), "deg": 90, "order": 1}},
        "bays": {"system": ((ux - 84, uy - 160, 58), (ux + 76, uy + 148, 358))},
    }  # fmt: skip


from machines.g4_open import open_art, open_kit  # noqa: E402, F401
