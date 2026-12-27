"""Atari 1040STF with the SM124 monochrome monitor and the STM1 mouse, for the station atarist.
Every size and its source is in atarist.sources.md. The case is in atarist_case.py, the keys in
atarist_keys.py, connectors and drive front in atarist_ports.py, the monitor in atarist_monitor.py,
mouse, plugs and cables in atarist_desk.py, the printed and moulded marks in atarist_art.py.

How the case opens:
  1. seven screws in the square holes underneath come out (they stay in the model with the tray).
  2. panel_top, the top moulding in one piece (rear block with grille, strip with badge and
     drive lamp, deck with power lamp), lifts straight up, 160 mm.
Keyboard, function keys, drive and all connectors stay with the tray. The room for the main
board is bay "computer"; the drive at the right rear and the mouse bay at the right front are
outside it.
"""

import math

import geo
import pipeline as pl
from commodore import swatch
from machines import atarist_art as prints
from machines import atarist_case as case
from machines import atarist_desk as desk
from machines import atarist_keys as keys
from machines import atarist_monitor as sm124
from machines import atarist_ports as ports
from machines import paint, place
from ultra_ports import grow

try:
    import bpy
except ImportError:
    bpy = None

AT_PC, AT_MON, AT_MOUSE = (0, -330, 0), (0, 45, 0), (322, -215, 0)
MOUSE_TURN = -8.0


def art(a):
    return prints.artwork(a, keys.key_list(), keys.top_size)


def materials(a):
    g = {"grain": a}
    atlas = f"{a}/atarist_prints.png"
    m = {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()}
    m |= {
        "case": pl.material("case", "#b9b4a3", 0.6, normal=0.28, **g),
        "base": pl.material("base", "#bfbbae", 0.62, normal=0.26, **g),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/atarist_keys.png", grain=a, normal=0.1),
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "galv": pl.material("galv", "#a9b0b4", 0.45, 0.7),
        "cab": pl.material("cab", "#bab6ab", 0.58, normal=0.22, **g),
        "mouse": pl.material("mouse", "#bbb6a7", 0.56, normal=0.22, **g),
        "screen": pl.material("screen", "#23261f", 0.12),
        "tube": pl.material("tube", "#23261f", 0.12),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=atlas, blend=True),
        "prints": pl.material("prints", "#ffffff", 0.5, tex=atlas),
        "badge": pl.material("badge", "#ffffff", 0.32, 0.35, tex=atlas),
    }
    m["badge"]["flat"] = pl.srgb("#b2b7bd")[:3]
    # the desk would shade the underside to black: these copies take no baked shadow
    for n in ("base", "prints", "galv", "mouse"):
        m["under_" + n] = m[n].copy()
        m["under_" + n].name = "under_" + n
        m["under_" + n]["noao"] = True
    m["underprint"] = m["under_prints"]
    return m


def cables(m, arts):
    px, py = AT_PC[:2]
    mx, my = AT_MON[:2]
    # mouse: port 0 of the bay underneath, out by the channel in the front edge
    out = place(desk.mouse_plug(m, arts), (px + case.SOCKETS[1], py + 111.0, 22))
    a = math.radians(MOUSE_TURN)
    end = lambda d, z: (AT_MOUSE[0] - d * math.sin(a), AT_MOUSE[1] + d * math.cos(a), z)  # noqa: E731
    out.append(geo.tube("mcable", [(px + 160.5, py + 57, 22), (px + 161, py + 51, 19.6), (px + 163, py + 43, 13.8), (px + 171, py + 26, 4), (px + 190, py + 4, 2.3), (px + 222, py - 14, 2.3), (px + 256, py + 4, 2.3),
                                   (px + 268, py + 70, 2.3), (px + 270, py + 190, 2.3), (px + 288, py + 258, 2.3), (px + 312, py + 278, 2.3), (px + 334, py + 258, 2.3), end(102, 4), end(83, 10), end(66, 13.4)], 2.2, m["mcord"], 6, 5))  # fmt: skip
    # video: captive at the monitor, 13-pin DIN at the computer
    vx, vz = px - 53, 20.8
    y0 = py + case.REAR
    out += place(desk.video_plug(m), (vx, y0 - 7.5, vz))
    out.append(geo.tube("video", [(mx + sm124.VIDEO[0], my + 274, 50.5), (mx + 10, my + 292, 48), (mx - 20, my + 318, 20), (mx - 90, my + 326, 4.2), (mx - 168, my + 300, 4), (mx - 196, my + 230, 4), (mx - 198, my + 110, 4),
                                  (mx - 188, my + 20, 4), (mx - 140, y0 + 74, 6), (vx - 28, y0 + 82, 14), (vx, y0 + 66, vz), (vx, y0 + 56, vz)], 3.4, m["cord"], 8, 5))  # fmt: skip
    # mains cords, off the rear edge of the desk
    out += place(desk.c13(m), (px - 158, y0 - 1.5, 33))
    out.append(geo.tube("mains", [(px - 158, y0 + 40, 33), (px - 159, y0 + 54, 28), (px - 176, y0 + 70, 7), (px - 226, y0 + 90, 3.8), (px - 246, y0 + 200, 3.8), (px - 250, y0 + 340, 3.8), (px - 252, y0 + 440, 3.8)], 3.6, m["power"], 7, 5))
    x, y, z = sm124.MAINS
    out += place(desk.c13(m), (mx + x, my + y - 1.0, z))
    out.append(geo.tube("mains", [(mx + x, my + y + 42, z), (mx + x + 1, my + y + 56, z - 5), (mx + x + 20, my + y + 72, 8), (mx + x + 60, my + y + 74, 3.8), (mx + x + 110, my + y + 90, 3.8)], 3.6, m["power"], 7, 5))
    return out


def build(a, arts):
    m = materials(a)
    top = [*case.lid(m), *ports.front_marks(m, arts)]
    tray = case.tray(m)
    case_recess, side = case.recess(m), ports.side_ports(m)
    below = [tray[0], *ports.under(m, arts)]
    ports_left = case.port_wall(m)
    pc = [*tray[1:], *below, *ports_left, *ports.rear(m, arts), *ports.left(m, arts), *ports.right(m, arts), *case_recess, *side, *ports.fills(m)]
    caps = [keys.caps(m, arts), *keys.plate(m), *keys.fkeys(m, arts, ports.mark)]
    mon, glass = sm124.monitor(m, arts)
    mouse = desk.mouse(m, arts)
    for parts, at, turn in ((top, AT_PC, 0), (pc, AT_PC, 0), (caps, AT_PC, 0), (mon, AT_MON, 0), ([glass], AT_MON, 0), (mouse, AT_MOUSE, MOUSE_TURN)):
        place(parts, at, turn)
    leads = cables(m, arts)
    for parts in (top, pc, caps, mon, mouse, leads):
        swatch(parts, arts["swatch"], m["prints"])
    sunk = case_recess + side
    for ob in [*sunk, *below, *tray[1:], *ports_left, *mouse]:
        me = ob.data
        for i in range(len(me.materials)):
            low = m.get("under_" + me.materials[i].name)
            if low is None:
                continue
            if ob.name.split(".")[0] == "db9":  # the dark wells keep their baked shadow
                continue
            if ob in sunk:
                me.materials[i] = low
                continue
            me.materials.append(low)
            for p in me.polygons:
                if p.material_index == i and p.center.z < 30 and p.normal.z < -0.25:
                    p.material_index = len(me.materials) - 1

    def far():
        for name, lines, at, turn in (("computer", case.far_lines, AT_PC, 0), ("monitor", sm124.far_lines, AT_MON, 0), ("mouse", desk.far_lines, AT_MOUSE, MOUSE_TURN)):
            swatch(parts := place(lines(m), at, turn), arts["swatch"], m["prints"])
            whole = bpy.data.objects[name]
            whole.parent = None  # back to millimetres; the near version is written already
            bpy.context.view_layer.update()
            geo.join([whole, *parts], name)
        c, k = m["case"], m["key"]
        prof = [(36, 1), (291, 1), (291.5, 69), (159, 69.8), (119, 60.5), (115, 57), (1, 31.5), (0, 19)]
        out = [geo.prism("f", prof, "x", -237, 237, c)]
        block = [(-222, 111), (-222, 35.4), (-198.4, 35.4), (-198.4, 15.4), (31.6, 15.4), (31.6, 35.4), (40.6, 35.4), (40.6, 54.4), (73.6, 54.4), (73.6, 111)]
        out.append(geo.loft("f", [[case.deck(x, s, n) for x, s in (grow(block, -d) if d else block)] for n, d in ((-1, 0), (7.6, 2))], k))
        for x0, x1, s0, s1 in ((81.6, 138, 53.5, 111), (145.6, 222, 15.4, 111)):
            out.append(geo.loft("f", [[case.deck(x, s, n) for x, s in ((x0 + d, s0 + d), (x1 - d, s0 + d), (x1 - d, s1 - d), (x0 + d, s1 - d))] for n, d in ((-1, 0), (7.6, 2))], k))
        return [*place(out, AT_PC), *place(sm124.far(m), AT_MON), *place(desk.far_mouse(m), AT_MOUSE, MOUSE_TURN)]

    x, y = AT_PC[:2]
    return {
        "controls": ports.controls(top, pc, mon),
        "groups": {"computer": pc, "keys": caps, "monitor": mon, "mouse": mouse, "cables": leads},
        "glass": glass, "ground": paint(m["case"]), "far": far, "far_size": 2048, "noao": ("cables",),
        "ao_size": {"keys": (2048, 1024), "computer": (2048, 2048), "monitor": (2048, 1024), "mouse": (512, 512)},
        "planar": {"keys": ("key",)},
        "panels": {"panel_top": {"of": "computer", "parts": top, "pivot": (x, y + 292, 70), "move": (0, 0, 160), "order": 1}},
        "bays": {"computer": ((x - 200, y + 64, 6.5), (x + 140, y + 276, 32))},
    }  # fmt: skip


from machines.atarist_open import open_art, open_kit  # noqa: E402,F401
