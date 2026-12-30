"""Silicon Graphics 540 visual workstation (1999, CMNB022): SGI's tower for Windows with up to four Pentium III Xeon processors,
with its slate USB keyboard and mouse. The flat panel display beside it is mon_1600sw.

Desk frame: origin at the desk-top centre, front -Y, millimetres; the tower stands on the right, its blue side towards the display.
Case: sgi540_case (covers, feet), sgi540_front (drives behind the sliding panel), sgi540_rear; keyboard and mouse: sgi540_keys.
Sources and measures: sources.md.

How the tower opens (SGI 007-3882-001, chapter 2):
  1 panel_side   the blue latch at the rear is pressed, the blue side cover tilts out and lifts off: here 150 mm to the left, short of the display
  2 panel_front  the latch inside the opening is pressed, the front cover tilts forward and lifts off: here 190 mm forward
"""

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import paint, place
from machines.sgi540 import art as print_art
from machines.sgi540 import case
from machines.sgi540 import far as distant
from machines.sgi540 import front as inner
from machines.sgi540 import keys as desk
from machines.sgi540 import kit as k
from machines.sgi540 import rear as back
from machines.fuel.model import fine
from machines.shared.ibm_live import tag

TOWER = (330.0, -270.0, 0.0)
KEYS = (-190.0, -330.0, 0.0)
MOUSE = ((112.0, -322.0, 0.0), -5)
MONITOR = (-190.0, 20.0)  # as in spec.json
JACK = (MONITOR[0] + 38, MONITOR[1] + 34, 224)  # its socket in mon_1600sw/model.py


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    sheet = f"{a}/sgi540_plates.png"
    m = {
        "slate": pl.material("slate", "#565963", 0.52, normal=0.2, **g),
        "blue": pl.material("blue", "#1d4c93", 0.44, normal=0.16, **g),
        "kbd": pl.material("kbd", "#5a5d66", 0.55, normal=0.2, **g),
        "zinc": pl.material("zinc", "#c2c8c6", 0.44, 0.25, speck=f"{a}/sgi540_zinc.png", grain=a, normal=0.1),
        "steel": pl.material("steel", "#cfcdc6", 0.26, 0.9),
        "mesh": pl.material("mesh", "#ffffff", 0.46, 0.2, tex=f"{a}/sgi540_mesh.png"),
        "key": pl.material("key", "#ffffff", 0.52, tex=f"{a}/sgi540_keys.png", grain=a, normal=0.2),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/sgi540_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.45, tex=sheet),
    }
    for n, c in print_art.SWATCH.items():  # all end up in `print`, see cbm.swatch
        m[n] = pl.material(n, "#{:02x}{:02x}{:02x}".format(*c), 0.5)
    for n in ("slate", "blue", "kbd"):
        fine(m[n], 3.5)
    m["zincwarm"] = pl.material("zincwarm", "#a39a8c", 0.5, 0.2, speck=f"{a}/sgi540_zinc.png", grain=a, normal=0.1)
    return m


def marks(m, arts):
    """Badge and processor sticker on the front cover, sgi on the blue blade."""

    def on(name, x, z, w, h, surface, mat, nu=4, nv=6):
        return geo.wrap_decal(
            "d_" + name,
            lambda u, v: (x + u * w, surface(x + u * w, z + v * h) - 0.5, z + v * h),
            m[mat],
            arts[name][0],
            nu,
            nv,
        )

    bx, bz = k.F(822, 864)
    sx, sz = k.F(1042, 2160)
    gx, gz = k.F(561, 2087)
    return [
        on("badge", bx, bz, 71.6, 20.4, k.front, "decal", 8, 3),
        on("sticker", sx, sz, 17.1, 25.0, k.front, "print"),
    ], [on("sgi", gx, gz, 31.4, 26.3, k.blade, "decal")]


def leads(m):
    """Mains lead, keyboard and display leads; the mouse plugs into the keyboard, as in SGI's photo. Their course is ours."""
    out = []
    tx, ty, _ = TOWER

    def at(px, pz, y):
        x, z = k.R(px, pz)
        return x + tx, y + ty, z

    x, y, z = at(277, 444, k.STEEL + 3.4)
    plug = ports.iec_plug(m, 0, 0, y + 0.6, mat="cord")
    out.append(geo.move(plug, (x, 0, z), (0, -90, 0)))
    out.append(
        geo.tube(
            "lead",
            [
                (x, y + 58, z),
                (x, y + 80, z - 12),
                (x + 6, y + 92, z - 140),
                (x + 6, y + 88, 120),
                (x - 6, y + 96, 14),
                (x - 40, y + 128, 4.2),
                (x - 130, y + 146, 4.2),
            ],
            3.9,
            m["cord"],
            7,
            5,
        )
    )
    # keyboard: flat USB plug, lead along the tower's inner side
    x, y, z = at(143, 925, back.IO)
    out.append(
        ports.grip(
            "usbplug",
            [
                (7.8, 15.6, 1.6, y + 1.2),
                (7.8, 15.6, 1.6, y + 22),
                (6.6, 10, 2, y + 26),
                *ports.relief(6.4, y + 26.2, y + 36, 3, 4.6),
            ],
            m["cable"],
            x,
            z,
        )
    )
    kx, ky, _ = KEYS
    path = [(x, y + 35, z), (x + 2, y + 50, z - 14), (x, y + 62, 160), (x - 14, y + 62, 14), (x - 80, y + 56, 3), (190, y + 20, 3), (172, 120, 3), (176, -60, 3), (150, -170, 3), (40, -205, 3),
            (kx + 60, ky + 118, 3), (kx + 34, ky + 100, 9), (kx + 32, ky + 82, 14)]  # fmt: skip
    out.append(geo.tube("lead", path, 2.3, m["cable"], 6, 6))
    # mouse, into the keyboard's right side
    sx, sy, sz = desk.SOCKET
    px, py = kx + sx + 2, ky + sy
    body = [
        (9, 9, 4.4, 0.4),
        (9, 9, 4.4, 3),
        (11.4, 10.6, 3, 3.6),
        (11.4, 10.6, 3, 16),
        (7, 7, 3, 18),
        *ports.relief(6, 18.2, 25, 2, 4.6),
    ]
    out.append(geo.move(ports.grip("mouseplug", body, m["cable"]), (px, py, sz), (0, 0, -90)))
    (mx, my, _), _turn = MOUSE
    out.append(
        geo.tube(
            "lead",
            [
                (px + 24, py, sz),
                (px + 40, py + 3, 7),
                (px + 66, py + 22, 3),
                (mx + 6, my + 104, 3),
                (mx + 12, my + 84, 5),
                (mx + 6, my + 62, 11),
            ],
            2.1,
            m["cable"],
            6,
            6,
        )
    )
    # flat panel display: black plug in the option card, as on the O2
    x, y, z = at(197, 824, back.IO + 1)
    p = ports.grip(
        "lcdplug",
        [(33, 9.5, 2, y + 3.6), (33, 9.5, 2, y + 20), (28, 9, 3, y + 26), (12, 9, 4, y + 31)]
        + ports.relief(9, y + 31, y + 46, 3, 7.4),
        m["cord"],
    )
    out.append(geo.move(p, (x, 0, z), (0, 90, 0)))
    jx, jy, jz = JACK
    path = [(x, y + 45, z), (x - 2, y + 62, z - 16), (x - 10, y + 72, 190), (x - 34, y + 66, 16), (x - 120, y + 40, 4.4), (120, 230, 4.4), (jx + 120, jy + 90, 4.4), (jx + 84, jy + 30, 20), (jx + 32, jy - 4, 100),
            (jx + 4, jy + 2, 165), (jx, jy + 6, jz - 14), (jx, jy + 3, jz)]  # fmt: skip
    out.append(geo.tube("lead", path, 3.6, m["cord"], 7, 5))
    return out


def build(a, arts):
    m = materials(a)
    cover, lamp = case.front_cover(m)
    tag("lamp_power", *lamp)
    door = tag(inner.DOOR, *case.door(m))
    badges, sgi = marks(m, arts)
    front = [*cover, *lamp, *door, *badges]
    side = [*case.blue_cover(m), *sgi]
    body = case.grey_case(m) + case.feet(m) + case.floor(m) + back.rear(m, arts)
    body += (
        inner.frame(m, arts)
        + inner.floppy(m)
        + inner.option(m)
        + inner.cdrom(m, arts)
        + inner.tray(m)
        + inner.well(m)
        + inner.wall(m)
    )
    place([*front, *side, *body], TOWER)
    keyboard = place(desk.keyboard(m, arts), KEYS)
    mouse = place(desk.mouse(m, arts), *MOUSE)
    cables = leads(m)
    for group in (front, side, body, keyboard, mouse, cables):
        cbm.swatch(group, arts["swatch"], m["print"])
    tx, ty, _ = TOWER
    return {
        "groups": {"system": body, "keyboard": keyboard, "mouse": mouse, "cables": cables}, "ground": paint(m["slate"]), "far": lambda: distant.solids(m, TOWER, KEYS, MOUSE),
        "noao": ("cables",), "ao_size": {"system": (4096, 4096), "keyboard": (2048, 2048), "mouse": (512, 512)},
        "controls": inner.controls(TOWER, [*body, *front], keyboard),
        "panels": {
            "panel_side": {"of": "system", "parts": side, "pivot": (tx - 105, ty + 330, 340), "move": (-150, 0, 0), "order": 1},
            "panel_front": {"of": "system", "parts": front, "pivot": (tx, ty + 60, 340), "move": (0, -190, 0), "order": 2},
        },
        "bays": {"system": ((tx - 90, ty + 125, 40), (tx + 108, ty + 540, 640))},
    }  # fmt: skip


def open_art(a):
    from machines.sgi540 import open as sgi540_open

    return sgi540_open.open_art(a)


def open_kit(a, arts):
    from machines.sgi540 import open as sgi540_open

    return sgi540_open.open_kit(a, arts)
