"""IBM PS/ValuePoint 466DX2/D (machine type 6384, model 933) desk set for the stations win311, freedos,
pcgeos and minix2: system unit, IBM 8513 colour display, Model M keyboard, PS/2 mouse and their cords.
Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the unit opens, in this order:
  1 panel_cover   the sheet cover, top and both sides in one, rises 330 mm. It has no screws: the key lock in the
                  front holds it. The way it comes off is an estimate, no photo shows it half way; the real one
                  must first be pushed back until the folds of its sides are free.
    panel_display the display standing on it rises with it. Its unplugged cable is left out of the opened case.
  2 panel_bezel   the front moulding with its badge, lamps and power button comes 30 mm forward off its catches
                  and 75 mm up, clear of the keyboard and its cord.
The two diskette drives stay in the chassis.
"""

import os
import sys

import apple
import commodore as cbm
import geo
import panels
import pipeline as pl
import ports

from machines import paint, place
from machines import valuepoint_8513 as mon
from machines import valuepoint_art as print_art
from machines import valuepoint_case as case
from machines import valuepoint_live as live
from machines import valuepoint_modelm as kbd
from machines import valuepoint_mouse as mouse
from machines import valuepoint_rear as rear

UNIT = (0, -140, 0)
MON = (0, UNIT[1] + 22, case.H)
LIFT = (0, 0, 330)  # the cover, with what stands on it
KEYS = (-14, -282, 0)
MOUSE = (296, -292, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "pearl": pl.material("pearl", "#c5c0af", 0.6, normal=0.4, **g),
        "sheet": pl.material("sheet", "#bdb9ab", 0.62, normal=0.7, **g),
        "greige": pl.material("greige", "#868980", 0.62, normal=0.4, **g),
        "zinc": pl.material("zinc", "#8f9291", 0.5, 0.2),
        "bright": pl.material("bright", "#d3d4d1", 0.42, 0.25),
        "steel": pl.material("steel", "#c6c7c4", 0.3, 0.9),
        "ivory": pl.material("ivory", "#d0cab9", 0.55, normal=0.3, **g),
        "mbase": pl.material("mbase", "#b5aa99", 0.6, normal=0.4, **g),
        "key": pl.material("key", "#d0cec3", 0.55, tex=f"{a}/vp_keys.png"),
        "keydark": pl.material("keydark", "#989689", 0.55, tex=f"{a}/vp_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/vp_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.55, tex=f"{a}/vp_plates.png"),
        "screen": pl.material("screen", "#414746", 0.1),
        "tube": pl.material("tube", "#414746", 0.1),
    }
    m["blankm"], m["blankz"] = m["zinc"], m["zinc"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def desk(p, at):
    return tuple(a + b for a, b in zip(p, at, strict=True))


def port(name, d=0.0):
    return (UNIT[0] + rear.X(rear.PORTS[name]), UNIT[1] + rear.BACK + d, rear.PORTZ)


def plug6(m, name, mat):
    """Six-pin plug with its ribbed grip, seated in the round socket."""
    x, y, z = port(name, 2.4)
    s = [(9.6, 9.6, 4.8, y), (12.2, 12.2, 6.0, y + 0.8), (12.6, 12.6, 6.2, y + 9)]
    for i in range(3):
        s += [(12.6, 12.6, 6.2, y + 10 + 3 * i), (11.2, 11.2, 5.5, y + 10.4 + 3 * i), (11.2, 11.2, 5.5, y + 12 + 3 * i), (12.4, 12.4, 6.1, y + 12.4 + 3 * i)]
    s += [(8.6, 8.6, 4.3, y + 24), (6.4, 6.4, 3.2, y + 33)]
    return [ports.grip("plug6", s, m[mat], x, z)], (x, y + 32, z)


def vga_plug(m):
    """HD-15 plug of the display: moulded hood, two thumbscrews, ribbed relief."""
    x, y, z = port("vga", 1.6)
    s = [(31, 14.6, 3, y + 5), (31, 14.6, 3, y + 22), (27, 14, 5, y + 28), (15, 13, 6, y + 38)] + ports.relief(12.4, y + 38.2, y + 58, 5, 9.6)
    out = [ports.grip("vgaplug", s, m["vcable"], x, z), geo.box("vganose", (17.6, 6, 9), (x, y + 2.6, z - 4.5), m["steel"], 0.8, 1)]
    for q in (-1, 1):
        c = [(ports.circle(3.1, 12), y + 3), (ports.circle(3.1, 12), y + 6), (ports.circle(2.2, 12), y + 6.2), (ports.circle(2.2, 12), y + 21.5), (ports.circle(3.3, 12), y + 22), (ports.circle(3.3, 12), y + 33), (ports.circle(2.7, 12), y + 33.8)]
        out.append(ports.turned("thumb", c, m["thumb"], x + q * 12.5, z, True, True))
    return out, (x, y + 57, z)


def cables(m):
    """Coiled keyboard cord and mouse cord round the sides of the unit; display cable down behind it."""
    out, uy = [], UNIT[1] + case.D
    side = -case.W / 2 - 34
    parts, (px, py, pz) = plug6(m, "kbd", "kcable")
    ex, ey, ez = desk(kbd.cord_end(), KEYS)
    r = 6.4
    a, b = (side, ey + 70, 9.0), (side - 4, uy - 60, 9.0)
    c = m["kcable"]
    out += parts + [
        geo.tube("cord", [(ex, ey - 6, ez), (ex, ey + 6, ez - 2), (ex - 10, ey + 14, 6), (ex - 50, ey + 12, 3.4), (side + 30, ey + 14, 3.4), (a[0] + r, a[1] - 22, 4), (a[0] + r, a[1], a[2])], 2.5, c, 7, 5),
        apple.coil("coil", [a, (side - 5, ey + 170, 9), b], r, 2.45, 34, c, 7, 9),
        geo.tube("cord", [(b[0] + r, b[1], b[2]), (b[0] + r, b[1] + 14, 5), (side + 6, uy + 8, 3.4), (side + 40, uy + 58, 3.4), (px - 60, uy + 92, 3.4), (px - 8, uy + 78, 6), (px, py + 14, pz - 1), (px, py - 4, pz)], 2.5, c, 7, 5),
    ]  # fmt: skip
    parts, (px, py, pz) = plug6(m, "mouse", "mcable")
    mx, my, mz = desk(mouse.CORD, MOUSE)
    c, s2 = m["mcable"], case.W / 2 + 30
    out += parts + [geo.tube("mcord", [(mx, my - 2, mz), (mx, my + 10, mz - 2), (mx - 2, my + 34, 2.6), (mx - 26, my + 90, 2.2), (s2, my + 200, 2.2), (s2 - 4, uy - 20, 2.2), (s2 - 30, uy + 64, 2.2), (60, uy + 128, 2.2),
                                       (px + 34, uy + 112, 2.2), (px + 6, uy + 74, 5), (px, py + 12, pz - 1), (px, py - 4, pz)], 2.0, c, 7, 4)]  # fmt: skip
    parts, (px, py, pz) = vga_plug(m)
    p0, p1, p2 = (desk(mon.exit_point(d), MON) for d in (-2, 4, 14))
    video = parts + [geo.tube("video", [p0, p1, p2, (p0[0] - 4, uy + 66, 176), (p0[0] - 14, uy + 104, 90), (p0[0] - 40, uy + 124, 18), (p0[0] - 90, uy + 134, 4.8), (px + 60, uy + 138, 4.8), (px + 10, uy + 118, 7),
                                       (px, py + 22, pz - 2), (px, py - 3, pz)], 4.4, m["vcable"], 11, 5)]  # fmt: skip
    return out, video


def far_solids(m):
    k = m["pearl"]
    return place(case.far(k), UNIT) + place(mon.far(k), MON) + place(kbd.far(k), KEYS) + place(mouse.far(k), MOUSE)


def build(a, arts):
    m = materials(a)
    front = case.bezel(m, arts) + case.blank(m)
    cover = case.cover(m)
    body = case.chassis(m) + case.drive525(m) + case.drive35(m) + rear.rear(m, arts)
    parts, glass = mon.monitor(m, arts)
    keys = kbd.keyboard(m, arts) + live.lock_lamps(m, arts)
    pointer = mouse.mouse(m, arts)
    cords, video = cables(m)
    if os.environ.get("HQ_STATS"):
        n = {}
        for p in [*front, *cover, *body]:
            n[p.name.split(".")[0]] = n.get(p.name.split(".")[0], 0) + pl.tris(p)
        print("[hq] unit", sorted(n.items(), key=lambda q: -q[1]))
    for group in (front, cover, body, parts, keys, pointer, cords, video):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*front, *cover, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(pointer, MOUSE)
    uy = UNIT[1]
    # the border of the tube has to stay in `groups` for near and far; only the case that opens carries it on the panel
    opens = "--case" in sys.argv
    edge = [p for p in parts if p.name.startswith("tube_edge")]
    rest = [p for p in parts if not p.name.startswith("tube_edge")]
    if opens:  # the picture rides with the display
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl(LIFT, 0.001)
    up = {"pivot": (0, uy + case.D, 70), "move": LIFT, "order": 1}
    return {
        "groups": {"system": body, "monitor": [] if opens else edge, "keyboard": keys, "mouse": pointer, "cables": cords if opens else cords + video},
        "glass": glass, "ground": paint(m["pearl"]), "far": lambda: far_solids(m), "noao": (), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
        "panels": {
            "panel_cover": {"of": "system", "parts": cover, **up},
            "panel_display": {"of": "monitor", "parts": parts if opens else rest, **up},
            "panel_bezel": {"of": "system", "parts": front, "pivot": (0, uy, 70), "move": (0, -30, 75), "order": 2},
        },
        "controls": live.controls({"system": [*front, *body], "monitor": parts, "keyboard": keys}, UNIT, case.FACE525, case.FACE35),
        "bays": {"system": ((-196, uy + 170, 6), (196, uy + 392, 142))},
    }  # fmt: skip


from machines.valuepoint_open import open_art, open_kit  # noqa: E402, F401
