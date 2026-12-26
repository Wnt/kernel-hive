"""HP Compaq dc5800 Microtower (2008) for the stations toaruos, templeos, redstar2, pcbsd, alpine and redstar3: the tower,
HP's L1950g monitor, KU-0316 USB keyboard and PS/2 optical mouse, and their cords. Desk frame: origin at the desk-top centre, front -Y, mm.

How the tower opens:
  1 panel_side    access panel, on the right seen from the front: loosen the captive thumbscrew at the rear, slide it back
                  13 mm, then lift it away sideways (shown 260 mm to the right).
  2 panel_bezel   the black front bezel: cap, frame, grille, centre panel and blanks: three latches free, it turns 28 degrees out at
                  the foot about its upper hooks, then comes away 90 mm forward. DVD writer, card reader and front sockets stay.
The silver rails are the front edges of the side skins and stay with them. The other side skin, the lid and the rear wall are riveted to the chassis and do not come off.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import dc5800_art as print_art
from machines import dc5800_case as case
from machines import dc5800_front as front
from machines import dc5800_kbd as kbd
from machines import dc5800_lcd as lcd
from machines import dc5800_live as live
from machines import dc5800_mouse as mice
from machines import dc5800_rear as rear
from machines import paint, place

UNIT = (312, -190, 0)
MON = (-130, -40, 0)
KEYS = (-130, -232, 0)
MOUSE = (152, -232, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "silver": pl.material("silver", "#abaeb1", 0.42, 0.3, normal=0.04, speck=f"{a}/d5_flake.png", **g),
        "black": pl.material("black", "#1e1f23", 0.5, normal=0.2, **g),
        "rib": pl.material("rib", "#202125", 0.5, normal=0.04, **g),
        "gloss": pl.material("gloss", "#1a1a1c", 0.16),
        "lid": pl.material("lid", "#1f1f21", 0.62, normal=1.0, **g),
        "zinc": pl.material("zinc", "#c9cdd0", 0.4, 0.45, normal=0.08, speck=f"{a}/d5_zinc.png", **g),
        "slot": pl.material("slot", "#d3d4d8", 0.36, 0.45, normal=0.04, **g),
        "steel": pl.material("steel", "#c6c6c2", 0.32, 0.8),
        "alu": pl.material("alu", "#94979a", 0.42, 0.25, normal=0.04, **g),
        "bezel": pl.material("bezel", "#85888d", 0.42, 0.25, normal=0.04, **g),
        "mon": pl.material("mon", "#232427", 0.5, normal=0.2, **g),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/d5_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/d5_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=f"{a}/d5_plates.png"),
        "screen": pl.material("screen", "#0c0d0f", 0.25),
        "tube": pl.material("tube", "#0c0d0f", 0.25),
    }
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see commodore.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def cables(m, arts):
    ux, uy = UNIT[0], UNIT[1]
    face, c = uy + rear.Y, m["cord"]
    out = []
    # keyboard: behind the keyboard, between monitor and tower, round to the outermost upper USB socket
    u, z = rear.USB[3]
    px = ux - u
    p = kbd.plug(m, arts)
    out += front.turn(p, px, z, face + 0.2, 90)
    kx, ky, kz = (a + b for a, b in zip(kbd.CORD, KEYS, strict=True))
    e = face + 47
    path = [(kx, ky + 7, kz), (kx + 0.5, ky + 14, kz - 0.4), (kx + 5, ky + 27, kz - 4), (kx + 22, ky + 39, 3.4), (kx + 66, ky + 46, 2.4), (kx + 190, ky + 40, 2.4), (kx + 280, ky + 62, 2.4), (kx + 304, ky + 120, 2.4), (kx + 306, ky + 300, 2.4),
            (kx + 308, face + 40, 2.4), (kx + 330, face + 110, 2.4), (px - 14, face + 128, 14), (px - 2, face + 104, 70), (px, e + 10, z - 4), (px, e - 2, z)]  # fmt: skip
    out.append(lead("cord", path, 2.0, c))
    # mains cord of the tower, ending in a straight plug on the desk
    u, z = rear.IEC
    ix = ux - u
    out.append(ports.iec_plug(m, ix, z, face + 2.4, mat="cord"))
    path = [(ix, face + 58, z), (ix, face + 74, z - 3), (ix + 3, face + 96, z - 40), (ix + 5, face + 96, 180), (ix + 5, face + 86, 70), (ix, face + 92, 14), (ix - 14, face + 120, 4), (ix - 50, face + 150, 4), (ix - 96, face + 160, 5), (ix - 118, face + 162, 12), (ix - 134, face + 162, 16.6)]
    out.append(lead("mains", path, 3.8, c))
    out += schuko(m, (ix - 130, face + 162, 16.6))
    # monitor: picture cord to the computer, screwed on at both ends
    mx, my = MON[0], MON[1] + lcd.SOCKET_Y
    nose = lcd.CEIL + MON[2]
    for q in ports.dsub_plug(m, 0, 0, 1.2, 31, 14.6, 28, "vgablue", 25.0, 6.6, 2.2, 10):
        out.append(geo.move(q, (mx + lcd.VGA, my, nose), (-90, 0, 0)))
    u, z = rear.VGA
    vx = ux - u
    for q in ports.dsub_plug(m, 0, 0, 1.2, 31, 14.6, 28, "vgablue", 25.0, 6.6, 2.2, 10):
        out.append(geo.move(q, (vx, face, z), (0, 90, 0)))
    x0 = mx + lcd.VGA
    path = [(x0, my, nose - 45), (x0, my + 2, nose - 60), (x0 + 6, my + 20, nose - 92), (x0 + 24, my + 62, 40), (x0 + 60, my + 130, 5), (x0 + 130, my + 246, 3.6), (x0 + 260, my + 274, 3.6), (x0 + 380, my + 268, 3.6),
            (vx - 130, face + 128, 3.6), (vx - 60, face + 150, 5), (vx - 14, face + 134, 60), (vx - 2, face + 86, z - 18), (vx, face + 60, z - 2), (vx, face + 44, z)]  # fmt: skip
    out.append(lead("vgacord", path, 3.3, c))
    # its mains cord
    x0 = mx + lcd.POWER
    out.append(geo.move(ports.iec_plug(m, 0, 0, 2.4, mat="cord"), (x0, my, nose), (-90, 0, 0)))
    end = (mx - 214, my + 268, 16.6)
    path = [(x0, my, nose - 58), (x0, my + 3, nose - 72), (x0 - 4, my + 26, nose - 112), (x0 - 10, my + 80, 22), (x0 - 24, my + 150, 4), (x0 - 60, my + 236, 4), (x0 - 160, my + 262, 4), (x0 - 270, my + 268, 5), (end[0] + 14, end[1], 14), (end[0] + 1, end[1], 16.6)]
    out.append(lead("mains", path, 3.4, c))
    out += schuko(m, end)
    # mouse: green PS/2 plug in the green round socket
    u, z = rear.MOUSE
    px = ux - u
    s = [(12.4, 12.4, 5.6, 1.2), (13.0, 13.0, 5.6, 4), (13.0, 11.6, 4.6, 14), (11.0, 9.6, 4.2, 26), (7.4, 7.0, 3.4, 38), (5.6, 5.6, 2.8, 41)]
    plug = ports.grip("mplug", [(w, h, r, face + y) for w, h, r, y in s], m["mint"], px, z)
    geo.shade(plug, math.radians(75))
    out += [plug, ports.turned("mtip", [(ports.circle(4.6, 14), face), (ports.circle(4.6, 14), face + 1.8)], m["steel"], px, z)]
    x, y, w = MOUSE[0] - mice.CORD[0], MOUSE[1] - mice.CORD[1], mice.CORD[2]
    path = [(x, y, w), (x, y + 14, w - 4), (x + 8, y + 40, 1.8), (x + 36, y + 90, 1.8), (x + 42, y + 180, 1.8), (x + 40, y + 380, 1.8), (x + 60, face + 90, 1.8), (px - 40, face + 118, 3), (px - 8, face + 104, 60), (px, face + 72, z - 12), (px, face + 52, z - 1), (px, face + 40, z)]
    out.append(lead("mcord", path, 1.6, c))
    return out


def lead(name, pts, rad, mat, n=8, step=8.5):
    """Cord as a round tube through pts, with a ring wherever it has turned by `step` degrees and none on the straight."""
    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        for t in (i / 16 for i in range(16)):
            path.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3))
    path.append(p[-2])
    keep, way = [path[0]], (path[1] - path[0]).normalized()
    for q, r in zip(path[1:], path[2:], strict=False):
        d = (r - q).normalized()
        if d.angle(way) > math.radians(step):
            keep.append(q)
            way = d
    return geo.tube(name, [*keep, path[-1]], rad, mat, n, 1)


def schuko(m, at):
    """Straight Schuko plug lying on the desk, pins to the left."""
    s = [(4.8, 4.8, 0), (6.5, 6.5, -3), (6.5, 6.5, -20), (12, 10.4, -26), (17.6, 15.8, -33), (18.5, 16.5, -36), (18.5, 16.5, -51), (17.9, 15.9, -52)]
    out = [geo.loft("schuko", [geo.xz([(w * x, h * y) for x, y in ports.circle(1, 24)], -d) for w, h, d in s], m["cord"])]
    geo.shade(out[0], math.radians(38))
    out += [geo.cylinder("spin", 2.4, 51, 71, "y", m["steel"], (q * 9.5, 0), 12) for q in (-1, 1)]
    for p in out:
        geo.move(p, at, (0, 0, 90))
    return out


def far_solids(m):
    k = m["black"]
    w, d, h = front.W, front.D, front.H
    prof = [(1.6, 3), (1.6, h - 14), (5, h - 4), (14, h), (d, h), (d, 3)]
    out = [geo.prism("f", prof, "x", -w / 2, w / 2, k)]
    out.append(geo.box("f", (11.4, 15, 86.6), (38.7, rear.Y + 7.5, 4.8), k, 0))
    place(out, UNIT)
    return out + place(lcd.far(k), MON) + place(kbd.far_keys(k), KEYS) + place(mice.far(k), MOUSE, 180)


def build(a, arts):
    m = materials(a)
    side = case.skin(m, 1) + rear.lock(m, arts)
    bezel = front.bezel(m, arts)
    body = case.skin(m, -1) + case.lid(m) + case.chassis(m) + front.drives(m, arts) + rear.rear(m, arts) + case.fills(m)
    parts, glass = lcd.monitor(m, arts)
    mouse = mice.mouse(m, arts)
    keys, cords = kbd.keyboard(m, arts), cables(m, arts)
    for group in (side, bezel, body, parts, keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*side, *bezel, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE, 180)
    x, y, _z = UNIT
    working = live.controls({"system": [*body, *bezel], "monitor": parts, "keyboard": keys})
    return {
        "groups": {"system": body, "monitor": parts, "keyboard": keys, "mouse": mouse, "cables": cords},
        "glass": glass, "ground": paint(m["black"]), "far": lambda: far_solids(m), "far_size": 2048, "noao": (),
        "ao_size": {"system": (4096, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "controls": working,
        "panels": {
            "panel_side": {"of": "system", "parts": side, "pivot": (x + 88, y + 214, 188), "move": (260, 13, 0), "order": 1},
            "panel_bezel": {"of": "system", "parts": bezel, "pivot": (x, y + front.BACK, 368), "axis": (1, 0, 0), "deg": -28, "move": (0, -90, 0), "order": 2},
        },
        "bays": {"system": ((x - 78, y + 32, 15), (x + 86, y + 414, 360))},
    }  # fmt: skip


from machines.dc5800_open import open_art, open_kit  # noqa: E402, F401
