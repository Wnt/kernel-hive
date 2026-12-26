"""Compaq Deskpro EN SFF desk set for the stations win2000, reactos and chokanji: system unit, MV540 15-inch monitor,
Compaq keyboard, Compaq/Logitech wheel mouse and their signal cables. The two mains cords are left out.
Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the unit opens, in this order (the monitor stands on the lid, so it rises with it, with its video cable):
  1 panel_lid     both release buttons on the sides are pressed, the sheet lid slides 12 mm back and lifts straight up:
                  modelled as one straight lift of 200 mm
  2 panel_front   the upper front moulding with its lining comes away forward: 110 mm, and 50 mm up to clear the keyboard
  3 panel_strip   the lower control strip is pulled straight forward, 50 mm
The CD-ROM front stays with the chassis.
Lamps, CD tray and diskette flap work on the closed machine: deskproen_live.py.
"""

import math
import sys

import commodore as cbm
import geo
import panels
import pipeline as pl
import ports

from machines import deskproen_art as print_art
from machines import deskproen_case as case
from machines import deskproen_desk as desk
from machines import deskproen_live as live
from machines import deskproen_mv540 as mon
from machines import deskproen_rear as rear
from machines import paint, place
from machines.deskproen_kit import cord

UNIT = (0, -170, case.FOOT)
MON = (0, UNIT[1] + 26, case.H + case.FOOT)
KEYS = (-18, -392, 0)
MOUSE = (268, -352, 0)
MTURN = -4.0
LIFT = (0, 0, 200)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "shell": pl.material("shell", "#d5d3c8", 0.6, normal=0.4, **g),
        "base": pl.material("base", "#c5c5bf", 0.6, normal=0.35, **g),
        "strip": pl.material("strip", "#b5b4b2", 0.6, normal=0.35, **g),
        "dull": pl.material("dull", "#a9a8a3", 0.5, 0.3),
        "lid": pl.material("lid", "#cfd0cd", 0.62, normal=0.5, **g),
        "drive": pl.material("drive", "#cbc9bd", 0.55, normal=0.25, **g),
        "mon": pl.material("mon", "#dcdad1", 0.55, normal=0.3, **g),
        "zinc": pl.material("zinc", "#d3d4d0", 0.45, 0.15, normal=0.12, **g),
        "psu": pl.material("psu", "#c6cccb", 0.6, normal=0.3, **g),
        "steel": pl.material("steel", "#c4c2ba", 0.3, 0.9),
        "key": pl.material("key", "#d6d4c9", 0.55, tex=f"{a}/dp_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/dp_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/dp_plates.png"),
        "screen": pl.material("screen", "#15191a", 0.1),
        "tube": pl.material("tube", "#1b2021", 0.12),
    }
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def cables(m, end, way):
    """Signal cables to the rear of the unit; positions of the sockets come from the rear panel."""
    ux, uy, uz = UNIT
    io = print_art.IO
    face = uy + rear.IOY
    out, video = [], []
    kx, mx, vx = (ux + rear.X(io[k]) for k in ("kb", "ms", "vga"))
    pz, vz = uz + 13.6, uz + rear.IOZ
    out += ports.minidin_plug(m, kx, pz, face + 1.0, "purple")
    out += ports.minidin_plug(m, mx, pz, face + 1.0, "mint")
    video += ports.dsub_plug(m, vx, vz, face, 31.4, 15.6, 38, "plugblue", 24.99, 8.0, 3.3, 9)
    left = ux - case.W / 2 - 14
    x, y, z = (p + q for p, q in zip(desk.CORD, KEYS, strict=True))
    c = m["cable"]
    out.append(cord("cord", [(x, y + 12, z), (x, y + 24, z - 4), (x - 4, y + 40, 4), (left + 2, y + 70, 2.4), (left - 4, y + 150, 2.4), (left - 2, uy + 300, 2.4),
                                 (left + 10, uy + 400, 2.4), (kx - 30, uy + 446, 2.4), (kx - 6, uy + 440, 5), (kx, face + 62, pz - 3), (kx, face + 32, pz)], 2.3, c, 12, (3, 5, 7, 6, 4, 4, 4, 4, 3, 3)))  # fmt: skip
    turn = math.radians(MTURN)

    def nose(r):  # point r mm in front of the cord's exit from the mouse, along the mouse
        a, b = desk.MCORD[0], desk.MCORD[1] + r
        return MOUSE[0] + a * math.cos(turn) - b * math.sin(turn), MOUSE[1] + a * math.sin(turn) + b * math.cos(turn)

    z = desk.MCORD[2]
    x, y = nose(58)
    right = ux + case.W / 2 + 26
    out.append(cord("cord", [(*nose(-2), z), (*nose(22), z - 2.6), (x - 2, y, 2.4), (x - 16, y + 44, 1.9), (right + 4, y + 100, 1.9), (right, uy + 180, 1.9), (right - 2, uy + 330, 1.9), (right - 40, uy + 430, 1.9),
                                 (60, uy + 476, 1.9), (mx + 60, uy + 470, 1.9), (mx + 10, uy + 452, 3), (mx, face + 66, pz - 4), (mx, face + 32, pz)], 1.9, c, 12, (4, 6, 7, 7, 6, 4, 5, 3, 3, 3, 3, 3)))  # fmt: skip
    e = geo.Vector(end) + geo.Vector(MON)
    d = geo.Vector(way)
    v = m["vcable"]
    video.append(cord("video", [e, e + d * 16, (e.x - 6, e.y + 34, e.z - 46), (e.x - 30, uy + 455, 34), (vx + 6, uy + 478, 9), (vx - 34, uy + 490, 4.2), (vx - 30, uy + 520, 4.2),
                                  (vx - 4, uy + 505, 6), (vx, face + 74, vz - 1), (vx, face + 50, vz)], 3.9, v, 12, (3, 6, 4, 6, 5, 4, 4, 3, 3)))  # fmt: skip
    core = ports.turned("core", [(ports.circle(r, 16), y) for r, y in ((4, -24), (5.2, -23), (5.2, -16.5), (7.4, -16), (8.5, -15), (8.5, 15), (7.4, 16), (5.2, 16.5), (5.2, 23), (4, 24))], v, 0, 0)
    p, q = geo.Vector((e.x - 6, e.y + 34, e.z - 46)), geo.Vector((e.x - 30, uy + 455, 34))
    turn = geo.Vector((0, 1, 0)).rotation_difference(q - p)
    core.data.transform(turn.to_matrix().to_4x4())
    video.append(geo.move(core, (p + q) / 2))
    return out, video


def far_solids(m):
    k = m["shell"]
    w, h, f = case.W, case.H, case.FRONT
    rows = [(f(z), z) for z in (0.3, 8, 14, 22, 30, 42, 54, 66, 75, case.EDGE)] + [(9, 89), (14, h), (case.D, h), (case.D, 0.3)]
    unit = geo.prism("f", rows, "x", -w / 2, w / 2, k)
    geo.cut(unit, [geo.box("c", (150, 40, 38), (61, -6, 46), None, 0)], k)
    geo.cut(unit, [geo.box("c", (242, 40, 24), (-18, rear.IOY + 20, 2.5), None, 0)], k)
    out = place([unit], UNIT) + place(mon.far(k), MON) + place(desk.far(k), KEYS)
    return out + place(desk.far_mouse(k), MOUSE, MTURN)


def build(a, arts):
    m = materials(a)
    lid, front, strip = case.lid(m, arts), case.upper(m, arts), case.strip(m, arts)
    body = case.pan(m, arts) + case.cdrom(m, arts) + rear.rear(m, arts)
    core = geo.box("fill_core", (296, 300, 78), (0, 180, 4), m["void"], 0)
    geo.cut(core, [geo.box("c", (164, 190, 90), (62, 104, 12), None, 0)], m["void"])  # room for the drives that open
    body.append(core)
    screen, glass, end, way = mon.monitor(m, arts)
    keys, mouse, (cords, video) = desk.keyboard(m, arts), desk.mouse(m, arts), cables(m, end, way)
    for group in (lid, front, strip, body, screen, keys, mouse, cords, video):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*lid, *front, *strip, *body], UNIT)
    place([*screen, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE, MTURN)
    ux, uy, uz = UNIT
    works = live.works({"system": [*lid, *front, *strip, *body], "monitor": screen, "keyboard": keys}, UNIT)
    # near and far need the border of the tube in `groups`; the case that opens carries it on the panel
    opens, edge = "--case" in sys.argv, screen[0]
    if opens:
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(LIFT, 0.001)
    up = {"pivot": (ux, uy + 200, uz + 60), "move": LIFT, "order": 1}
    return {
        "groups": {"system": body, "monitor": [] if opens else [edge], "keyboard": keys, "mouse": mouse, "cables": cords},
        "controls": works, "glass": glass, "ground": paint(m["shell"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_lid": {"of": "system", "parts": lid, **up},
            "panel_monitor": {"of": "monitor", "parts": screen if opens else screen[1:], **up},
            "panel_video": {"of": "cables", "parts": video, **up},
            "panel_front": {"of": "system", "parts": front, "pivot": (ux, uy, uz + 50), "move": (0, -110, 50), "order": 2},
            "panel_strip": {"of": "system", "parts": strip, "pivot": (ux, uy, uz + 7), "move": (0, -50, 0), "order": 3},
        },
        "bays": {"system": ((ux - 148, uy + 32, uz + 3), (ux + 148, uy + 328, uz + 84))},
    }  # fmt: skip


from machines.deskproen_open import open_art, open_kit  # noqa: E402, F401
