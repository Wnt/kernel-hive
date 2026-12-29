"""Hitachi FLORA Prius 330J, the model sold with BeOS already installed (November 1998), for the station beos: slim unit on its
stand, the digital 14.1-inch Super TFT panel with speakers, the 109-key Japanese keyboard, the wheel mouse and their leads.
The mains lead is left out. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How the unit opens: panel_cover, the left side with its folds over top and bottom, comes off to the left.
Lamps, CD-ROM drawer and diskette flap work on the closed machine: prius330j_live.py.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import paint, place
from machines import prius330j_art as print_art
from machines import prius330j_case as case
from machines import prius330j_kbd as kbd
from machines import prius330j_live as live
from machines import prius330j_monitor as mon
from machines import prius330j_mouse as mice
from machines import prius330j_rear as rear
from machines.deskproen_kit import cord as smooth_cord

UNIT = (192, -108, case.FOOT)
MON = (-50, -92, 0)
KEYS = (-42, -262, 0)
MOUSE = (252, -262, 0)
MTURN = 12.0


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "shell": pl.material("shell", "#d9d8d2", 0.58, normal=0.35, **g),
        "pale": pl.material("pale", "#dfdfda", 0.56, normal=0.3, **g),
        "slate": pl.material("slate", "#666c79", 0.55, normal=0.35, **g),
        "zinc": pl.material("zinc", "#93a1a6", 0.5, 0.1, normal=0.12, **g),
        "steel": pl.material("steel", "#c2c2bd", 0.3, 0.9),
        "cable": pl.material("cable", "#cfcec6", 0.55),
        "key": pl.material("key", "#e1e1dc", 0.55, tex=f"{a}/pj_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/pj_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/pj_plates.png"),
        "screen": pl.material("screen", "#101213", 0.2),
        "tube": pl.material("tube", "#0c0d0e", 0.3),
    }
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def cord(name, pts, r, mat, n, per):
    """A lead whose smoothed path is lifted where it would dip into the desk: ring by ring, `n` corners each."""
    ob = smooth_cord(name, pts, r, mat, n, per)
    v = ob.data.vertices
    for i in range(0, len(v) - n + 1, n):
        low = min(q.co.z for q in v[i : i + n])
        for q in v[i : i + n] if low < 0 else ():
            q.co.z -= low
    return ob


def socket(name, y):
    x, _, z = rear.point(name, 0)
    return (UNIT[0] + x, UNIT[1] + y, UNIT[2] + z)


def turned(parts, name):
    """Plugs are drawn at the origin looking to the rear, then stood up and moved to their socket."""
    x, y, z = socket(name, rear.Y)
    return [geo.move(p, (x, y, z), (0, -90, 0)) for p in parts]


def cables(m):
    """Keyboard and mouse leads, and the panel's one lead, which parts into picture, power and sound at the computer."""
    out, c, back = [], m["cable"], UNIT[1] + case.D
    for name, mat in (("kb", "purple"), ("ms", "mint")):
        out += turned(ports.minidin_plug(m, 0, 0, 0.8, mat), name)
    kx, ky, kz = socket("kb", rear.Y + 32)
    x, y, z = (p + q for p, q in zip(kbd.CORD, KEYS, strict=True))
    gap = UNIT[0] - 39 - 14  # between the panel's foot and the unit
    out.append(cord("cord", [(x, y + 8, z), (x, y + 22, z - 7), (x + 4, y + 40, 2.3), (gap - 24, y + 90, 2.3), (gap - 22, UNIT[1] + 180, 2.3), (gap - 14, back - 10, 2.3), (gap + 20, back + 52, 2.3),
                                 (kx - 14, back + 66, 60), (kx - 4, ky + 26, kz - 22), (kx, ky + 12, kz - 2), (kx, ky, kz)], 2.3, c, 10, (4, 5, 5, 5, 4, 4, 4, 4, 4, 3)))  # fmt: skip
    a = math.radians(MTURN)

    def nose(r):
        y = mice.NOSE[1] + r
        return MOUSE[0] - y * math.sin(a), MOUSE[1] + y * math.cos(a)

    mx, my, mz = socket("ms", rear.Y + 32)
    right = UNIT[0] + 61 + 12
    out.append(cord("cord", [(*nose(-2), 9), (*nose(14), 6), (*nose(34), 1.9), (right - 6, MOUSE[1] + 150, 1.9), (right + 2, UNIT[1] + 90, 1.9), (right - 3, back - 40, 1.9), (right - 14, back + 36, 1.9),
                                 (mx - 6, back + 66, 26), (mx + 3, my + 26, mz - 22), (mx, my + 11, mz - 2), (mx, my, mz)], 1.9, c, 10, (4, 6, 6, 5, 4, 4, 4, 4, 4, 3)))  # fmt: skip
    # the panel's lead: a moulded 36 mm plug on the digital port, a round one for the power, a 3.5 mm one for the speakers
    body = [(37, 11, 2, 4.6), (37, 11, 2, 24), (33, 10, 2, 27), (20, 9.6, 3, 34), *ports.relief(8.6, 34, 48, 3, 7.6)]
    dfp = [ports.grip("dfpplug", body, c), geo.box("dfpnose", (18, 4.4, 4.8), (0, 2.8, -2.4), m["steel"], 0.4, 1)]
    out += turned(dfp, "dfp")
    for name, r, ln in (("dc", 4.8, 24), ("a2", 3.9, 22)):
        st = [
            (ports.circle(r, 14), 1.8),
            (ports.circle(r, 14), ln - 2),
            (ports.circle(r * 0.7, 14), ln),
            (ports.circle(2.4, 14), ln + 9),
        ]
        out += turned([ports.turned("plug", st, m["dark"], 0, 0, True, True)], name)
    dx, dy, dz = socket("dfp", rear.Y + 48)
    px, py, pz = (p + q for p, q in zip(mon.CORD, MON, strict=True))
    fork = (dx - 40, back + 92, 34)
    out.append(
        cord(
            "cord",
            [
                (px - 15, py, pz),
                (px - 40, py + 6, pz - 8),
                (px - 52, py + 50, 34),
                (px - 10, py + 150, 5),
                (px + 90, back - 40, 4),
                (gap - 60, back + 40, 4),
                fork,
            ],
            3.6,
            c,
            14,
            (6, 9, 8, 7, 6, 5),
        )
    )
    out.append(geo.cylinder("fork", 5.4, -13, 13, "x", c, (0, 0), 14, 1.2))
    geo.move(out[-1], fork, (0, 0, 8))
    out.append(
        cord("cord", [fork, (dx - 14, back + 94, dz - 16), (dx, dy + 14, dz - 2), (dx, dy, dz)], 3.4, c, 10, (4, 4, 3))
    )
    for name, ln in (("dc", 33), ("a2", 31)):
        x, y, z = socket(name, rear.Y + ln)
        out.append(
            cord("cord", [fork, (x - 16, back + 84, z - 24), (x - 1, y + 14, z - 3), (x, y, z)], 1.7, c, 8, (4, 4, 3))
        )
    return out


def build(a, arts):
    m = materials(a)
    cover = [case.shell(m, -1)]
    body = [case.shell(m, 1), *case.bezel(m, arts), *case.stand(m), case.core(m), *rear.rear(m, arts)]
    screen, glass = mon.monitor(m, arts)
    keys, mouse, cords = kbd.keyboard(m, arts), mice.mouse(m, arts), cables(m)
    for group in (cover, body, screen, keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*cover, *body], UNIT)
    place([*screen, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE, MTURN)
    ux, uy, uz = UNIT
    k, dark = m["shell"], m["dark"]

    def far():
        out = place(case.far(k, dark), UNIT) + place(mon.far(k, dark), MON) + place(kbd.far(k), KEYS)
        return out + place(mice.far(k), MOUSE, MTURN)

    return {
        "groups": {"system": body, "monitor": screen, "keyboard": keys, "mouse": mouse, "cables": cords},
        "controls": live.controls({"system": [*cover, *body], "monitor": screen, "keyboard": keys}, UNIT),
        "glass": glass, "ground": paint(k), "far": far, "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (1024, 1024), "cables": (1024, 1024)},
        "planar": {"keyboard": ("key",)},
        "panels": {"panel_cover": {"of": "system", "parts": cover, "pivot": (ux - 39, uy + 160, uz + 150), "move": (-130, 0, 0), "order": 1}},
        "bays": {"system": ((ux - 36, uy + 32, uz + 4), (ux + 34, uy + 284, uz + 296))},
    }  # fmt: skip


from machines.prius330j_open import open_art, open_kit  # noqa: E402, F401
