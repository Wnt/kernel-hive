"""Commodore Amiga 3000 desk set for the stations a3000 and amix: system unit with two disk drives, 1950 display,
94-key keyboard, their cords. Desk frame: origin at the desk-top centre, front -Y, millimetres.

The mouse is the Amiga 500 set's own, imported from there; it lies right of the keyboard, its lead in the first DE-9 of the flank.

How the unit opens, in this order (the display is lifted off first):
  1 panel_keyboard, panel_lead   the keyboard is pulled off its socket and brought forward with its cord
  1 panel_screws_l, panel_screws_r   two painted screws in each skirt, drawn out sideways
  2 panel_cover    sheet cover with the front moulding, the grille and the power button on its rod, slides forward 430 mm
The lamps of the badge field, the drives and the rear panel stay with the tray; the lenses of the drives' lamps go with the cover.
"""

import math

import apple
import commodore as cbm
import geo
import pipeline as pl
import ports

from machines.a3000 import art as print_art
from machines.a3000 import kbd
from machines.a3000 import live
from machines.a3000 import monitor as mon
from machines.a3000 import rear
from machines.a3000 import trim
from machines.a3000 import unit
from machines import paint, place
from machines.a500 import model as a500

UNIT = (0, -130, 0)
MON = (0, UNIT[1] + 18, unit.H)
KEYS = (-6, -285, 0)
MOUSE, MOUSE_TURN = (300, -290, 0), -8
MOUSE_PORT = (257.0, 17.0)  # y, z in the flank: the socket beside the keyboard's
TURNS = 30  # of the keyboard's coiled cord


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#cfcabd", 0.56, normal=0.3, **g),
        "cover": pl.material("cover", "#d2cdc1", 0.52, normal=0.45, **g),
        "mon": pl.material("mon", "#cdc8ba", 0.56, normal=0.35, **g),
        "surround": pl.material("surround", "#9f9d9f", 0.55, normal=0.25, **g),
        "kbd": pl.material("kbd", "#c6c0b1", 0.56, normal=0.3, **g),
        "galv": pl.material("galv", "#d3d8d2", 0.42, 0.05, normal=0.25, **g),
        "steel": pl.material("steel", "#c6c7c6", 0.28, 0.9),
        "keywhite": pl.material("keywhite", "#dedbd1", 0.5, tex=f"{a}/a3000_keys.png"),
        "keygrey": pl.material("keygrey", "#908e8a", 0.5, tex=f"{a}/a3000_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/a3000_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/a3000_plates.png"),
        "screen": pl.material("screen", "#20282a", 0.1),
        "tube": pl.material("tube", "#262d30", 0.12),
    }
    m["print"] = m["plate"]
    for n, c in (
        print_art.SWATCH | {"bed": "#3d4249", "fan": "#2a2a2c", "kgroove": "#978f7e", "ink": "#242428"}
    ).items():
        m[n] = pl.material(n, c, 0.5)
    m["mouse"] = pl.material("mouse", "#cbc2ae", 0.56, normal=0.2, **g)
    return m


def of_mouse(m, metal):
    """The material names a500/model.py uses for its mouse, looked up in this machine's."""
    return m | {"case": m["mouse"], "groove": m["mgroove"], "button": m["mbutton"], "steel": m[metal]}


def din_plug(m, y, z, x):
    """Keyboard plug, turned to enter the socket from +x: sleeve, smooth barrel, ribbed collar, relief."""
    n = 14

    def ring(r, d, rib=0.0):
        return [
            geo.Vector(
                (
                    x + d,
                    y + (r - rib * (i % 2)) * math.cos(math.tau * i / n),
                    z + (r - rib * (i % 2)) * math.sin(math.tau * i / n),
                )
            )
            for i in range(n)
        ]

    prof = [(6.6, 0.6), (7.6, 1.2), (7.9, 2), (7.9, 16), (8.9, 17.4), (9.3, 18)]
    for i in range(5):
        prof += [(9.3, 18.4 + 1.6 * i), (8.8, 19.0 + 1.6 * i), (9.3, 19.6 + 1.6 * i)]
    prof += [(8.8, 27.4), (5.2, 30)]
    for i in range(4):
        prof += [
            (4.6 - 0.3 * i, 30.4 + 2.8 * i),
            (4.6 - 0.3 * i, 32 + 2.8 * i),
            (3.6 - 0.2 * i, 32.2 + 2.8 * i),
            (3.6 - 0.2 * i, 33 + 2.8 * i),
        ]
    body = geo.loft("dinbody", [ring(*p) for p in prof], m["cable"], True, True)
    geo.shade(body, math.radians(32))
    return [geo.loft("dinsleeve", [ring(6.6, -2.6), ring(6.6, 1.0)], m["steel"], False, False), body]


def cables(m, arts):
    """Keyboard cord into the right flank; mouse lead beside it; display cord down to the 31 kHz video port. Returns the keyboard's apart."""
    c = m["cable"]
    ex, ey, ez = (p + q for p, q in zip(kbd.EXIT, KEYS, strict=True))
    py, pz = UNIT[1] + rear.KBD[0], rear.KBD[1]
    px = unit.BW / 2 - 6.0
    r = 6.8
    x = 222.0
    a, b = (x, UNIT[1] + 8, 9.4), (x, py - 46, 9.4)
    path = [a, (x + 2, (a[1] * 2 + b[1]) / 3, 9.4), (x + 2, (a[1] + b[1] * 2) / 3, 9.4), b]
    h = [geo.Vector(p) for p in apple.helix(path, r, TURNS, 7)]
    # the straight ends run into the coil along its own direction, so that no kink shows
    p0, p1 = h[0] - (h[1] - h[0]).normalized() * 9, h[-1] + (h[-1] - h[-2]).normalized() * 9
    p0.z, p1.z = max(p0.z, 2.6), max(p1.z, 2.6)
    out = [geo.tube("caps_cord", [(ex, ey - 2, ez), (ex, ey + 6, ez - 1), (ex + 5, ey + 19, 14), (ex + 20, ey + 34, 4.0), (p0.x - 9, p0.y - 15, 2.8), p0, h[0]], 2.35, c, 7, 4),
           apple.coil("coil", path, r, 2.35, TURNS, c, 5, 7),
           geo.tube("caps_cord", [h[-1], p1, (p1.x + 3, p1.y + 12, 3.4), (x + r + 9, py - 14, 5), (x + r + 8, py - 3, 13), (x + r - 5, py, pz), (px + 40, py, pz)], 2.35, c, 7, 4),
           *din_plug(m, py, pz, px)]  # fmt: skip
    geo.shade(out[1], math.radians(80))
    # the mouse: its plug is built facing +y and turned to leave the flank; the lead passes outside the keyboard's coil
    plug, end = a500.mouse_plug(of_mouse(m, "steel"), arts)
    my, mz = UNIT[1] + MOUSE_PORT[0], MOUSE_PORT[1]
    place(plug, (unit.BW / 2 - 6.0, my, mz), -90)
    mx, th = unit.BW / 2 - 6.0 + end, math.radians(MOUSE_TURN)
    tx, ty = MOUSE[0] - math.sin(th) * 57, MOUSE[1] + math.cos(th) * 57
    way = [(mx - 1, my, mz), (mx + 12, my - 1, 13), (mx + 30, my - 12, 5), (mx + 41, my - 42, 2.7), (mx + 37, my - 110, 2.5), (mx + 30, my - 190, 2.5),
           (mx + 38, my - 268, 2.5), (tx - 3, ty + 34, 3.4), (tx - 1, ty + 14, 8), (tx, ty - 2, 11.5)]  # fmt: skip
    mouse = [*plug, geo.tube("caps_mouse", way, 2.3, m["mouse"], 6, 3)]
    vx, vz, vy = rear.X(rear.VGA[0]), rear.VGA[1], UNIT[1] + rear.F + 0.3
    video = ports.dsub_plug(m, vx, vz, vy, 31.5, 15.5, 32, "cable", 24.99, 7.6, 2.5, 9)
    # "caps" in a name: build.py leaves its normals round; weighted by area, a bent cord's snap to one face and show as smears
    # the display cord leaves its rear on the right, falls behind the computer and crosses to the port along the desk
    sx, sy, sz = (p + q for p, q in zip(mon.EXIT, MON, strict=True))
    p = [(sx, sy, sz), (sx, sy + 16, sz), (sx - 3, sy + 42, sz - 26), (sx - 10, sy + 58, 140), (sx - 20, sy + 66, 56), (sx - 46, sy + 74, 9), (sx - 84, sy + 78, 3.8), (0, sy + 78, 3.8),
         (vx + 44, vy + 88, 3.8), (vx + 10, vy + 82, 5), (vx, vy + 64, vz - 2), (vx, vy + 47, vz)]  # fmt: skip
    return out, [*mouse, *video, geo.tube("caps_video", p, 3.8, c, 8, 4)]


def far_solids(m):
    k = m["cream"]
    # the far version has no cords, only the marks of their plugs
    box = geo.loft(
        "f",
        [
            geo.xz(geo.rrect(unit.W, 78, 4, 1, 0, 79), 0),
            geo.xz(geo.rrect(unit.W, 85, 4, 1, 0, 78.5), 21),
            geo.xz(geo.rrect(unit.W, 85, 4, 1, 0, 78.5), unit.D),
        ],
        k,
    )
    x0, x1 = unit.u(14), unit.u(360)
    geo.cut(
        box, [geo.prism("s", [(-3, 90.3), (0, 88), (10, 80.4), (10, 74.1), (0, 56.4), (-3, 51)], "x", x0, x1, None)], k
    )
    geo.cut(box, [geo.box("s", (unit.W - 3, 40, 107), (0, unit.D + 10, 30), None, 0)], k)
    low = geo.box("f", (unit.BW, unit.REAR - 22, 35), (0, (unit.REAR + 24) / 2, 2), k, 0)
    return (
        place([box, low], UNIT)
        + place(mon.far(k), MON)
        + place(kbd.far(k), KEYS)
        + place(a500.far_mouse({"case": k}), MOUSE, MOUSE_TURN)
    )


def build(a, arts):
    m = materials(a)
    cover = unit.bezel(m, arts) + unit.grille(m) + unit.cover(m) + unit.button(m, arts)
    left, right = unit.side_screws(m, arts, -1), unit.side_screws(m, arts, 1)
    body = unit.chassis(m, arts) + unit.drives(m, arts) + [rear_part for rear_part in rear.panel(m)]
    body += (
        rear.supply(m, arts)
        + rear.slots(m, arts)
        + rear.connectors(m, arts)
        + rear.prints(m, arts)
        + rear.screws(m, arts)
        + rear.side(m, arts)
    )
    parts, glass = mon.monitor(m, arts)
    keys = kbd.keyboard(m, arts)
    lead, cords = cables(m, arts)
    mouse = a500.mouse(of_mouse(m, "zinc"), arts)
    door = live.named(parts, "cdoor")
    parts = [p for p in parts if p not in door]  # what the door hides stays: it opens
    trim.unseen(parts, [glass])
    parts += door
    for group in (keys, mouse, cords, lead):
        trim.unseen(group)
    swatch = arts["swatch"]
    for n, near in (("bed", "slate"), ("fan", "rubber"), ("kgroove", "groove"), ("ink", "dark")):
        swatch.setdefault(n, swatch[near])
    for group in (cover, left, right, body, parts, keys, lead, mouse, cords):
        cbm.swatch(group, swatch, m["plate"])
    place([*cover, *left, *right, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE, MOUSE_TURN)
    uy = UNIT[1]
    return {
        "groups": {"system": body, "monitor": parts, "keyboard": [], "mouse": mouse, "cables": cords},
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m), "noao": ("cables",), "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keyboard": ("keywhite", "keygrey")},
        "panels": {
            "panel_keyboard": {"of": "keyboard", "parts": keys, "pivot": KEYS, "move": (60, -390, 0), "order": 1},
            "panel_lead": {"of": "cables", "parts": lead, "pivot": KEYS, "move": (60, -390, 0), "order": 1},
            "panel_screws_l": {"of": "system", "parts": left, "pivot": (-174, uy + 200, 18), "move": (-60, 0, 0), "order": 1},
            "panel_screws_r": {"of": "system", "parts": right, "pivot": (174, uy + 200, 18), "move": (60, 0, 0), "order": 1},
            "panel_cover": {"of": "system", "parts": cover, "pivot": (0, uy, 60), "move": (0, -430, 0), "order": 2},
        },
        "controls": live.controls(cover, body, parts, keys, MON),
        "bays": {"system": ((-160, uy + 58, 6), (160, uy + 350, 104))},
    }  # fmt: skip


from machines.a3000.open import open_art, open_kit  # noqa: E402,F401
