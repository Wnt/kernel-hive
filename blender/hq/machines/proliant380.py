"""Compaq ProLiant DL380, the first generation (1999-2000, 3U), for the station win2ksrv: the server lying flat on the desk, a
Compaq keyboard and mouse of its time (built by the Deskpro EN functions) and their leads. The tube beside it is the companion
mon_mv540, listed under "with" in proliant380.json. Mains cords are left out.

Desk frame: origin at the desk-top centre, front -Y, millimetres. The server's own frame: proliant380_front.
How it opens without tools: three thumbscrews, then the lid slides back an inch and lifts off (Compaq's guide, p. 3-3).
"""

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import deskproen as dp
from machines import deskproen_desk as desk
from machines import deskproen_mv540 as mon
from machines import merge, paint, place
from machines import proliant380_art as artwork
from machines import proliant380_case as case
from machines import proliant380_drives as drives
from machines import proliant380_front as front
from machines import proliant380_live as live
from machines import proliant380_rear as rear
from machines.dl380g9_kit import block, cord
from machines.mon_mv540 import FOOT

AT = (282.0, -300.0, 0.0)  # the server
MON = (-262.0, 40.0, 0.0)  # middle of the monitor's foot, as in proliant380.json
KEYS = (-286.0, -330.0, 0.0)
MOUSE = (-12.0, -318.0, 0.0)


def art(a):
    return artwork.art_set(a)


def materials(a):
    g = {"grain": a}
    m = {
        "opal": pl.material("opal", "#dad7ce", 0.55, normal=0.2, **g),
        "lid": pl.material("lid", "#b4bab9", 0.5, 0.15, normal=0.12, **g),
        "galv": pl.material("galv", "#b9bcb8", 0.45, 0.3, normal=0.05, **g),
        # the plates of the rear wall: pale in the photos of the supply, though they face away from the light
        "zincrear": pl.material("zincrear", "#c3c7c5", 0.45, 0.2, normal=0.05, **g),
        "zinc": pl.material("zinc", "#b3b5b1", 0.45, 0.35, normal=0.05, **g),
        "silver": pl.material("silver", "#8f8c86", 0.42, 0.5, normal=0.1, **g),
        "steel": pl.material("steel", "#c9c9c6", 0.28, 0.9),
        "chrome": pl.material("chrome", "#d2d2d0", 0.27, 0.95),
        "black": pl.material("black", "#1c1e27", 0.5, normal=0.08, **g),
        "matt": pl.material("matt", "#26272b", 0.6),
        "dark": pl.material("dark", "#0e0e10", 0.9),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/pl_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=f"{a}/pl_print.png"),
    }
    m["gold"] = m["steel"]
    m["dark"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    return m


def server(m, arts):
    """(chassis with everything in it, lid) in the server's own frame."""
    moving, still = live.drawer(m, arts)
    body = case.chassis(m) + front.front(m, arts) + drives.drives(m, arts) + rear.rear(m | {"galv": m["zincrear"], "zinc": m["zincrear"]}, arts) + moving + still
    return body, case.lid(m, arts)


def at(p):
    return geo.Vector(p) + geo.Vector(AT)


def leads(m, arts):
    """Keyboard, mouse and video leads, with the materials of the desk set."""
    out = []
    y = rear.SHIELD + 1.6
    c, v = m["cable"], m["vcable"]
    kb, ms = (at((rear.SOCKETS[n][0], y, rear.SOCKETS[n][1])) for n in ("kb", "ms"))
    out += ports.minidin_plug(m, *(kb.x, kb.z, kb.y), "purple", 18)
    out += ports.minidin_plug(m, *(ms.x, ms.z, ms.y), "mint", 18)
    # the gap between the monitor and the server is the way to the rear
    lane = (MON[0] + 184 + AT[0] - case.XL) / 2
    k = geo.Vector(desk.CORD) + geo.Vector(KEYS)
    r, tail, back = 2.3, kb.y + 28, kb.y + 92
    out.append(
        cord(
            "cord",
            [
                (k.x, k.y + 12, k.z),
                (k.x + 3, k.y + 27, 7),
                (k.x + 26, k.y + 44, r),
                (k.x + 120, k.y + 52, r),
                (lane - 70, k.y + 48, r),
                (lane - 22, k.y + 74, r),
                (lane - 8, k.y + 150, r),
                (lane - 10, 60, r),
                (lane - 4, 200, r),
                (lane + 24, back - 14, r),
                (lane + 90, back + 6, r),
                (kb.x - 40, back - 2, r),
                (kb.x - 3, back - 26, 6),
                (kb.x, tail + 14, kb.z - 1),
                (kb.x, tail - 1, kb.z),
            ],
            r,
            c,
            9,
        )
    )
    o = geo.Vector(desk.MCORD) + geo.Vector(MOUSE)
    r, tail = 1.9, ms.y + 28
    out.append(
        cord(
            "cord",
            [
                (o.x, o.y - 2, o.z),
                (o.x, o.y + 22, 6),
                (o.x + 1, o.y + 60, r),
                (lane + 14, o.y + 130, r),
                (lane + 10, 0, r),
                (lane + 6, 140, r),
                (lane + 30, back - 34, r),
                (lane + 86, back - 14, r),
                (ms.x - 44, back - 22, r),
                (ms.x - 4, tail + 34, 14),
                (ms.x, tail + 14, ms.z - 2),
                (ms.x, tail - 1, ms.z),
            ],
            r,
            c,
            8,
        )
    )
    parts, end, way = mon.relief(m)
    for ob in parts:  # the boot itself belongs to the monitor
        geo.bpy.data.objects.remove(ob)
    e, d = geo.Vector(end) + geo.Vector(FOOT) + geo.Vector(MON), geo.Vector(way)
    x, _, z = at((rear.SOCKETS["vga"][0], 0, rear.SOCKETS["vga"][1]))
    face = at((0, rear.SHIELD, 0)).y
    out += ports.dsub_plug(m, x, z, face, 31.4, 15.6, 32, "plugblue", ports.DSUB[9][2], 8.0, 2.4, 12)
    r, nose = 3.9, face + 48
    a, b = geo.Vector((lane - 60, 330, r)), geo.Vector((lane + 60, 366, r))
    out.append(
        cord(
            "video",
            [
                e - d * 3,
                e + d * 16,
                (e.x + 2, e.y + 34, 90),
                (e.x + 26, 296, 24),
                (e.x + 70, 316, r + 1),
                a,
                b,
                (140, 382, r),
                (280, 390, r),
                (x - 30, nose + 82, r),
                (x - 2, nose + 48, 8),
                (x, nose + 16, z - 0.5),
                (x, nose - 1.5, z),
            ],
            r,
            v,
            10,
        )
    )
    return out


def far_server(m):
    x, y, z = AT
    lid = block("f", -case.XL, case.XL, 2, case.BACK, case.ZL, case.ZT, m["lid"])
    low = block("f", -case.XC - 3, case.XC + 3, 2, rear.R, 0.8, case.ZL, m["galv"])
    cut = block("c", -205, 211, rear.R, 600, 21, 120, None)
    geo.cut(lid, [cut], m["galv"])
    out = [lid, low, geo.prism("f", front.outline(), "y", 0, 2.6, m["opal"])]
    out += [
        geo.prism("f", [(0, 129), (-20, 121), (-29.5, 100), (-20, 79), (0, 73.4)], "x", a, b, m["chrome"])
        for a, b in front.HANDLES
    ]
    for s in (-206.6, -141.9):
        out.append(block("f", s - 6.8, s + 6.8, rear.FACE + 18, rear.FACE + 57, 43, 103.5, m["zinc"]))
        out.append(block("f", s + 2, s + 42, rear.R - 2, rear.FACE + 24, 27, 52.7, m["zinc"]))
    return place(out, (x, y, z))


def build(a, arts):
    m = materials(a)
    dm = dp.materials(a)
    body, lid = server(m, arts)
    place([*body, *lid], AT)
    merge(body, [(m["zinc"], m["galv"])])
    keys, mouse = desk.keyboard(dm, arts["desk"]), desk.mouse(dm, arts["desk"])
    cords = leads(dm, arts)
    for group in (keys, mouse, cords):
        cbm.swatch(group, arts["desk"]["swatch"], dm["plate"])
    place(keys, KEYS)
    place(mouse, MOUSE)
    groups = {"system": body, "keyboard": keys, "mouse": mouse, "cables": cords}
    x, y, z = AT

    def far():
        k = dm["shell"]
        return far_server(m) + place(desk.far(k), KEYS) + place(desk.far_mouse(k), MOUSE)

    return {
        "groups": groups,
        "controls": live.controls(groups),
        "ground": paint(m["opal"]),
        "far": far,
        "noao": (),
        "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_lid": {"of": "system", "parts": lid, "pivot": (x, y + 280, 129), "move": (0, 25, 180), "order": 1}
        },
        "bays": {"system": ((x - 205, y + 250, 4), (x + 205, y + 500, 118))},
    }


from machines.proliant380_open import open_art, open_kit  # noqa: E402, F401
