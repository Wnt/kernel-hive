"""Compaq Presario 5000 series desk set (2000-2001) for the station win98se: tower, MV540 15-inch monitor, Compaq
Internet Keyboard, Compaq wheel mouse and their cables, laid out as on Compaq's set-up poster 237469-372 with the
tower on the right. The JBL speakers of the poster are not part of this set. Desk frame: origin at the desk-top centre, front -Y, millimetres.

The tower stands on the chin of its front moulding and on the rear edge of the chassis, leaning back 2.6 degrees.
How it opens, in this order:
  1 panel_side    the thumb latch at the rear is pulled down, the left sheet panel slides 25 mm back and comes off to
                  the left: modelled as one straight move, 100 mm out, 25 mm back
                  and 18 mm up, which keeps it clear of the monitor and above the cords
  2 panel_front   the whole front moulding with its blue window, hood and lid is pulled straight forward, 190 mm;
                  the drives stay in the chassis
The lid of the CD store below the power button is an object of its own (`lid`, hinged at its lower edge) but its store
is not modelled, so it is not declared as a panel. Top and right side are one fixed sheet.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import deskproen_mv540 as mon
from machines import paint, place
from machines import presario5000_art as print_art
from machines import presario5000_bays as drives
from machines import presario5000_case as case
from machines import presario5000_kbd as kbd
from machines import presario5000_mouse as mouse
from machines import presario5000_rear as rear

UNIT = (232, 195, 0.6)  # rear lower edge of the chassis
LEAN = -2.62
MON = (-160, -150, 0)
KEYS = (-190, -318, 0)
MOUSE = (84, -330, 0)
MTURN = 8.0


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#c8c2b3", 0.52, normal=0.28, **g),
        "paint": pl.material("paint", "#c9c2bb", 0.6, normal=0.5, **g),
        "steel": pl.material("steel", "#bdbcb7", 0.42, 0.5, normal=0.12, **g),
        "window": pl.material("window", "#ffffff", 0.09, tex=f"{a}/pre_window.png"),
        "zinc": pl.material("zinc", "#ffffff", 0.38, 0.3, tex=f"{a}/pre_zinc.png", normal=0.1, **g),
        "key": pl.material("key", "#d9d5ca", 0.55, tex=f"{a}/pre_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/pre_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=f"{a}/pre_plates.png"),
        "screen": pl.material("screen", "#15191a", 0.1),
        "tube": pl.material("tube", "#1b2021", 0.12),
    }
    m["mon"], m["print"] = m["cream"], m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        if n != "steel":
            m[n] = pl.material(n, c, 0.5)
    m["cable"] = m["cord"]
    return m


def lean(obs):
    """From the case's own frame to the desk."""
    return [geo.move(o, UNIT, (LEAN, 0, 0)) for o in obs]


def on_desk(x, y, z):
    v = geo.Matrix.Rotation(geo.math.radians(LEAN), 4, "X") @ geo.Vector((x, y, z))
    return v + geo.Vector(UNIT)


def turned(obs):
    """A plug whose top points to the right seen from behind, like the sockets of the shield."""
    return [geo.move(o, (0, 0, 0), (0, -90, 0)) for o in obs]


def cables(m, end, way):
    """Keyboard, mouse and video cables, every plug seated in its socket."""
    out, y0 = [], rear.SHIELD + 1.6
    for n, tone in (("keyboard", "purple"), ("mouse", "green")):
        x, z = rear.PS2[n]
        out += lean(geo.move(o, (x, y0, z)) for o in turned(ports.minidin_plug(m, 0, 0, 0, tone)))
    vx, vz = rear.VGA
    vy = -7.1
    out += lean(ports.dsub_plug(m, vx, vz, vy, 31.4, 15.6, 38, "plugblue", 24.99, 8.0, 3.3, 9))
    c, v = m["cord"], m["vcable"]
    kx, ky, kz = (p + q for p, q in zip(kbd.CORD, KEYS, strict=True))
    e, f = on_desk(rear.PS2["keyboard"][0], y0 + 31, rear.PS2["keyboard"][1]), on_desk(rear.PS2["keyboard"][0], y0 + 62, rear.PS2["keyboard"][1] - 8)
    gap = 88.0  # the cords pass between the monitor's foot and the tower
    out.append(geo.tube("cord", [(kx, ky + 7, kz), (kx, ky + 18, kz - 2), (kx + 12, ky + 36, 5), (kx + 62, ky + 54, 2.3), (gap - 8, -170, 2.3), (gap, -60, 2.3), (gap + 2, 90, 2.3), (gap + 16, 220, 2.3),
                                 (gap + 90, 292, 2.3), (e.x - 40, 306, 20), (e.x - 6, 292, 130), (f.x, f.y + 6, f.z - 30), (f.x, f.y - 8, f.z + 2), e, (e.x, e.y - 4, e.z)], 2.3, c, 8, 3))  # fmt: skip
    a = geo.math.radians(MTURN)
    ux, uy = -geo.math.sin(a), geo.math.cos(a)
    mx, my = MOUSE[0] + ux * 62, MOUSE[1] + uy * 62
    e, f = on_desk(rear.PS2["mouse"][0], y0 + 31, rear.PS2["mouse"][1]), on_desk(rear.PS2["mouse"][0], y0 + 66, rear.PS2["mouse"][1] - 10)
    out.append(geo.tube("cord", [(mx - ux * 4, my - uy * 4, 9), (mx + ux * 10, my + uy * 10, 7.6), (mx + ux * 32, my + uy * 32, 2), (gap + 1, -205, 2), (gap + 9, -120, 2), (gap + 12, 0, 2), (gap + 18, 130, 2),
                                 (gap + 36, 230, 2), (gap + 100, 272, 2), (e.x - 30, 276, 24), (e.x - 4, 272, 120), (f.x, f.y + 4, f.z - 30), (f.x, f.y - 8, f.z + 3), e, (e.x, e.y - 4, e.z)], 1.9, c, 8, 3))  # fmt: skip
    e = geo.Vector(end) + geo.Vector(MON)
    d = geo.Vector(way)
    p, q = on_desk(vx, vy + 52, vz), on_desk(vx, vy + 74, vz - 6)
    out.append(geo.tube("video", [e, e + d * 16, (e.x + 2, e.y + 26, e.z - 46), (e.x + 26, e.y + 52, 12), (e.x + 70, e.y + 74, 4), (60, 322, 4), (150, 342, 4), (q.x - 30, 336, 7), (q.x - 4, q.y + 28, q.z - 34), q, p,
                                  (p.x, p.y - 4, p.z)], 3.9, v, 8, 3))  # fmt: skip
    return out


def far_bezel(k):
    """Front of the far monitor, the shared one with points along its edges too: the face bulges 29 mm, and the bake
    misses the real front where the silhouette runs straight from corner to corner."""

    def few(p):
        """Of 14 points to a side, the two of its corner; five more where the edge is bowed, top and bottom."""
        return [p[i * 14 + j] for i in range(4) for j in ((0, 5) if i % 2 == 0 else (0, 5, 7, 9, 11, 13))]

    def lp(q, *inset):
        return [geo.Vector((x, mon.SEAM + (mon.bow(x, z) - mon.SEAM) * q, z)) for x, z in few(mon.outline(*inset, 9))]

    back = [[geo.Vector((x, y, z)) for x, z in few(mon.outline(s, a, 1, 9))] for s, a, y in ((34, 48, 84), (1.5, 18, 84), (0, 1, 50))]
    glass = [geo.Vector((x, geo.tube_y(x, z, mon.CZ, mon.APEX, mon.RADIUS, mon.VERT) + 0.6, z)) for x, z in few(geo.rrect_n(mon.GLASS_W, mon.GLASS_H - mon.LIP, 9, 5, 9, 0, mon.CZ - mon.LIP / 2))]
    return geo.loft("f", [*back, lp(0.52, 0, 7, 4), lp(0.92, 2, 24.5, 17.5), lp(1, 9, 33.5, 31), glass], k, False, False)


def far_solids(m):
    k = m["cream"]
    shared = mon.far(k)
    geo.bpy.data.objects.remove(shared.pop(0))  # its front is replaced; left in the scene it would shade the bake
    geo.bpy.data.objects.remove(shared.pop())  # so is its foot: a nine-sided cone, wider to the eye than the real one
    ring = [(math.cos(math.pi * i / 8), math.sin(math.pi * i / 8)) for i in range(16)]
    shared.append(geo.loft("f", [[geo.Vector((r * x, 125 + r * y, z)) for x, y in ring] for r, z in ((103, 1), (105, 5), (74, 21), (53, 40), (52, 64))], k, True, False))
    obs = lean(case.far(k)) + place([far_bezel(k), *shared], MON) + place(kbd.far(k), KEYS) + place(mouse.far(k), MOUSE, MTURN)
    return obs


def build(a, arts):
    m = materials(a)
    front = case.front(m, arts)
    side = case.panel(m) + rear.panel_edge(m)
    body = case.body(m, arts) + drives.bays(m, arts) + rear.rear(m, arts)
    parts, glass, end, way = mon.monitor(m, arts | {n[2:]: v for n, v in arts.items() if n.startswith("m_")})
    for ob in parts:  # the print of the side holes looks inwards on one side, and the far version's bake shades it black there
        if ob.name.startswith("d_sideholes"):
            for f in ob.data.polygons:
                if f.normal.x * f.center.x < 0:
                    f.flip()
    for ob in parts:  # small repeated parts of the shared monitor, thinned to stay within this set's triangle budget
        keep = {"rib": 0.4, "mfoot": 0.8, "mdome": 0.85, "mside": 0.75, "d_bigq": 0.5, "mbox": 0.7, "mfront": 0.72, "mrelief": 0.6, "mbadge": 0.6, "mbtn": 0.6,
                "mleg": 0.5}.get(ob.name.split(".")[0])
        if keep:
            ob.modifiers.new("d", "DECIMATE").ratio = keep
            geo.apply_mods(ob)
    keys, rat, cords = kbd.keyboard(m, arts), mouse.mouse(m, arts), cables(m, end, way)
    for group in (front, side, body, parts, keys, rat, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    lean([*front, *side, *body])
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(rat, MOUSE, MTURN)
    ux, uy, _uz = UNIT
    return {
        "groups": {"system": body, "monitor": parts, "keyboard": keys, "mouse": rat, "cables": cords},
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m), "far_size": 2048, "under": 0, "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "panel_front": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {
            "panel_side": {"of": "system", "parts": side, "pivot": (ux - case.W2, uy, 165), "move": (-100, 25, 18), "order": 1},
            "panel_front": {"of": "system", "parts": front, "pivot": (ux, uy - 340, 0), "move": (0, -190, 0), "order": 2},
        },
        "bays": {"system": ((ux - 82, uy - 175, 20), (ux + 82, uy - 20, 255))},
    }  # fmt: skip
