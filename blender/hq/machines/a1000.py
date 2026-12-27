"""Commodore Amiga 1000 (1985) desk set for the station a1000: computer, 1080 colour monitor, German keyboard, mouse
and their cables. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the computer opens:
  1 panel_display  the monitor and its leads come off: backwards and up
  1 panel_keyboard the keyboard comes forwards off the plug at its rear edge. Its lead stays in KYBD: it runs through the
                   gap at the end of the cross rail, so no straight move takes it out past the rails
  1 panel_mouse    the mouse and its lead go aside to the right
  1 panel_mains    the computer's mains lead is pulled out
  2 panel_door     expansion door on the right side slides out sideways, 40 mm
  2 panel_front    clip-on cover in the middle of the front pulls forwards, 220 mm
  3 panel_cover    top cover, after its screws (reached from below): straight up, 220 mm
  4 panel_bezel    front moulding with the disk opening, held by two screws from below: forwards, 160 mm
The rear panel, the rails and the case round the power supply belong to the base.
"""

import math
import sys

import apple
import commodore as cbm
import geo
import panels
import pipeline as pl

from machines import a1000_art as print_art
from machines import a1000_case as case
from machines import a1000_keys as keys
from machines import a1000_mouse as mouse
from machines import a1000_rear as rear
from machines import commodore_1080 as mon
from machines import paint, place

UNIT = (0, -125, 0)
MON = (0, UNIT[1] + 14, case.H)
KEYS = (4, UNIT[1] - 134, 0)
MOUSE, TURN = (300, UNIT[1] - 90, 0), 8


def art(a):
    return print_art.artwork(a, keys.key_list(), keys.size)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#c9c3b4", 0.6, normal=0.3, **g),
        "ribs": pl.material("ribs", "#c9c3b4", 0.6, normal=0.45, grain=f"{a}/ribs"),
        "bezel": pl.material("bezel", "#87807a", 0.62, normal=0.3, **g),
        "mouse": pl.material("mouse", "#cfc9ba", 0.55, normal=0.2, **g),
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/a1000_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/a1000_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/a1000_decals.png"),
        "screen": pl.material("screen", "#20272b", 0.1),
        "tube": pl.material("tube", "#20272b", 0.1),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    m["fanlabel"] = pl.material("fanlabel", "#d8d6ce", 0.6)  # behind the grille the shade map would turn it dark grey
    m["tin"] = pl.material("tin", "#bdbbb2", 0.48, 0.5)  # flanges of the rear connectors: bright in their recesses
    m["fanlabel"]["noao"] = m["tin"]["noao"] = 1
    return m


def switch(m, arts):
    """White rocker in the mouth of the power switch, seen from the left side: O to the rear, I to the front."""
    y, z, x = 36.0, case.Z(36.5), -case.W / 2 + 4.6
    p = [geo.box("fill_switch", (3, 17.6, 12.4), (x + 5, y, z - 6.2), m["void"], 0), geo.box("cradle", (2, 17.4, 12.2), (x + 2.6, y, z - 6.1), m["black"], 0.3, 1)]
    a = geo.prism("rocker", [(x + 3, y + 7.4), (x - 1.0, y + 7.2), (x - 1.6, y), (x + 1.4, y - 7.2), (x + 3, y - 7.4)], "z", z - 4.8, z + 4.8, m["white"])
    u0, v0, u1, v1 = arts["rocker"][0]
    um = (u0 + u1) / 2
    ink = [geo.decal("p_rocker", 7.0, 8.8, (x + dx - 0.05, y + dy, z), (lean, -7.2, 0), (0, 0, 1), m["plate"], r)
           for dx, dy, lean, r in ((-1.3, 3.6, -0.6, (u0, v0, um, v1)), (-0.1, -3.6, 3.0, (um, v0, u1, v1)))]  # fmt: skip
    return [*p, a, *ink]


def cables(m):
    ux, uy = UNIT[0], UNIT[1]
    """The leads by name, each with its plugs, so that they can move aside with what they belong to."""
    out = lead = []

    def world(p, at, turn=0):
        return rear.put(p, at, turn)

    # keyboard: under the case, through the gap at the end of the cross rail, up to KYBD
    kx, ky, kz = KEYS[0] + keys.CORD[0], KEYS[1] + keys.CORD[1], keys.CORD[2]
    jx, jy, jz = ux + rear.X(rear.KEYJACK[0]), uy + rear.FACE, case.Z(rear.KEYJACK[1])
    out += world(modular(m), (jx, jy - 1, jz))
    out += world(modular(m), (kx, ky, kz))
    a, b, r = (-70, uy + 112, 9.4), (150, uy + 120, 9.4), 6.6
    out += [
        geo.tube("cord", [(kx, ky + 8, kz - 0.6), (kx, ky + 24, kz - 1.6), (kx + 14, ky + 52, 7), (a[0] - 14, a[1] - 5, 6), (a[0], a[1] - r, a[2])], 2.0, m["coil"], 7, 4),
        apple.coil("coil", [a, (0, uy + 109, 9.4), (80, uy + 119, 9.4), b], r, 2.0, 27, m["coil"], 5, 7),
        geo.tube("cord", [(b[0], b[1] - r, b[2]), (b[0] + 14, b[1] - 4, 8), (190, uy + 146, 6), (199, uy + 196, 6), (199, uy + 260, 4), (202, uy + 330, 4), (208, uy + 372, 12),
                          (jx, jy + 36, jz - 14), (jx, jy + 18, jz - 1), (jx, jy + 8, jz - 0.6)], 2.0, m["coil"], 7, 4),
    ]  # fmt: skip
    # mouse on port 1
    out = tail = []
    px, py, pz = ux + case.W / 2 - 1.2, uy + case.JOY[0], case.Z(52.5)
    out += world(rear.mouse_plug(m, m["cord"]), (px, py, pz))
    ex, ey, ez = (p + q for p, q in zip(rear.MOUSE_END, (px, py, pz), strict=True))
    end = geo.Matrix.Rotation(math.radians(TURN), 4, "Z") @ geo.Vector(mouse.CORD)
    mx, my, mz = end.x + MOUSE[0], end.y + MOUSE[1], end.z
    out.append(geo.tube("mousecord", [(ex, ey + 2, ez + 2.6), (ex, ey - 8, ez - 9), (ex + 6, ey - 30, 3), (ex + 42, ey - 40, 2.6), (ex + 96, ey + 10, 2.6), (ex + 130, ey + 90, 2.6), (ex + 96, ey + 132, 2.6),
                                      (ex + 62, ey + 90, 2.6), (mx + 2, my + 46, 3.4), (mx - 1.6, my + 12, 10), (mx, my - 3, mz)], 2.3, m["cord"], 8, 5))  # fmt: skip
    out = video = []
    # picture: DB-23 to the monitor's DE-9
    bx, by, bz = ux + rear.X(rear.PORTS["RGB"]), uy + rear.FACE - 1.6, case.Z(rear.DEPTH)
    p, e = rear.hood(m, 23, m["hood"], 34)
    out += world(p, (bx, by, bz))
    cx, cy, cz = mon.X(149.5) + MON[0], MON[1] + mon.PANEL - 3.6, MON[2] + mon.Z(49)
    q, f = rear.hood(m, 9, m["hood"], 34)
    out += world(q, (cx, cy, cz))
    out.append(geo.tube("rgb", [(bx, by + e - 3, bz), (bx, by + e + 14, bz - 2), (bx - 12, by + e + 50, 22), (bx - 60, by + e + 78, 4.4), (bx - 96, by + e + 104, 4.4), (bx - 60, by + e + 132, 10),
                                (cx - 26, cy + f + 62, 62), (cx - 4, cy + f + 32, cz - 22), (cx, cy + f + 10, cz - 2), (cx, cy + f - 3, cz)], 4.0, m["hood"], 8, 5))  # fmt: skip
    # sound: one phono at the monitor, two at the computer
    sx, sy, sz = mon.X(68) + MON[0], MON[1] + mon.PANEL - 3.4 + 8, MON[2] + mon.Z(16)
    out += world(rear.phono_plug(m, "white"), (sx, sy, sz))
    fork = (34, uy + rear.FACE + 118, 40)
    out.append(geo.tube("sound", [(sx, sy + 28, sz), (sx, sy + 44, sz - 4), (sx + 4, sy + 66, sz - 50), (62, sy + 78, 74), fork], 2.2, m["black"], 7, 5))
    for s, band in (("RIGHT", "red"), ("LEFT", "white")):
        x, y, z = ux + rear.X(rear.PORTS[s]), uy + rear.FACE + 6.2, case.Z(50)
        out += world(rear.phono_plug(m, band), (x, y, z))
        out.append(geo.tube("sound", [fork, (x + 6, y + 78, 34), (x, y + 50, z - 7), (x, y + 36, z - 0.6), (x, y + 28, z)], 1.8, m["black"], 7, 4))
    # mains
    out = mains = []
    ix, iy, iz = -99.0, uy + 286.5 - 1.2, 18.0
    out += world(rear.mains_plug(m, m["cord"]), (ix, iy, iz))
    out.append(geo.tube("mains", [(ix, iy + 49, iz), (ix, iy + 64, iz - 2), (ix - 8, iy + 110, 4.2), (ix - 40, iy + 180, 4.2), (ix - 60, iy + 250, 4.2)], 3.6, m["cord"], 7, 5))
    out = video
    vx, vy, vz = mon.X(29.5) + MON[0], MON[1] + mon.PANEL + 2.5, MON[2] + mon.Z(30)
    out += world(rear.mains_plug(m, m["black"], True), (vx, vy, vz))
    out.append(geo.tube("mains", [(vx, vy + 49, vz), (vx, vy + 64, vz - 5), (vx + 8, vy + 88, vz - 90), (vx + 22, vy + 100, 30), (vx + 44, vy + 128, 4.2), (vx + 60, vy + 180, 4.2)], 3.6, m["black"], 7, 5))
    return {"lead": lead, "tail": tail, "video": video, "mains": mains}


def modular(m):
    return rear.modular_plug(m, m["coil"])


def far(m):
    k = m["case"]
    turned = place(mouse.far(m["mouse"]), MOUSE, TURN)
    return place(case.far(k), UNIT) + place(mon.far(k), MON) + place(keys.far(k), KEYS) + turned


def build(a, arts):
    m = materials(a)
    bezel, clip = case.front(m, arts)
    cover = case.cover(m)
    door = rear.door(m)
    body = case.base(m, arts) + rear.panel(m, arts) + rear.side(m, arts) + switch(m, arts)
    parts, glass = mon.monitor(m, arts)
    board = keys.keyboard(m, arts)
    mice = mouse.mouse(m, arts)
    cords = cables(m)
    for group in (bezel, clip, cover, door, body, parts, board, mice, *cords.values()):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*bezel, *clip, *cover, *door, *body], UNIT)
    place([*parts, glass], MON)
    place(board, KEYS)
    place(mice, MOUSE, TURN)
    uy, h = UNIT[1], case.H

    def slide(obs, move, order):
        return {"of": "system", "parts": obs, "pivot": (0, uy, h / 2), "move": move, "order": order}

    off = {"pivot": MON, "move": (0, 400, 220), "order": 1}
    aside = {"pivot": KEYS, "move": (0, -330, 0), "order": 1}
    away = {"pivot": MOUSE, "move": (120, 0, 0), "order": 1}
    if "--case" in sys.argv:  # the picture goes with the monitor
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(off["move"], 0.001)
    return {
        "groups": {"system": body, "monitor": [], "keyboard": [], "mouse": [], "cables": cords["lead"]},
        "glass": glass, "ground": paint(m["case"]), "far": lambda: far(m), "noao": (), "under": 40,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_display": {"of": "monitor", "parts": parts, **off},
            "panel_video": {"of": "cables", "parts": cords["video"], **off},
            "panel_keyboard": {"of": "keyboard", "parts": board, **aside},
            "panel_mouse": {"of": "mouse", "parts": mice, **away},
            "panel_tail": {"of": "cables", "parts": cords["tail"], **away},
            "panel_mains": {"of": "cables", "parts": cords["mains"], "pivot": UNIT, "move": (0, 140, 0), "order": 1},
            "panel_door": slide(door, (40, 0, 0), 2),
            "panel_front": slide(clip, (0, -220, 0), 2),
            "panel_cover": slide(cover, (0, 0, 220), 3),
            "panel_bezel": slide(bezel, (0, -160, 0), 4),
        },
        "controls": {**case.controls(UNIT, bezel), **mon.controls(parts, MON), **keys.controls(board, KEYS)},
        "bays": {"system": ((-212, uy + 34, 41), (202, uy + 306, 103))},
    }  # fmt: skip


from machines.a1000_open import open_art, open_kit  # noqa: E402, F401
