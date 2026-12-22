"""Kaypro II portable computer (Non-Linear Systems, 1982) with its keyboard, for the station cpm22.

Shown in use as the user's guide of 1982 tells (page 9): the case is tipped back with its front on the
top rear edge of the keyboard, the rear feet on the desk. Sources and sizes: kaypro.sources.md.

How it comes apart (technical manual 1484-F, section 5.1):
  1. panel_hood: ten screws out (two flat heads on top, four round heads a side), then the hood, one
     folded sheet with its latches, lifts straight off the chassis: 300 mm along the case's own
     upright. The screws travel with the hood here.
  2. panel_keyplate: the aluminium top of the keyboard with all its keys, 90 mm up from the tray
     (ESTIMATE: screws in the sides of the tray are seen, the manual page is not).
Bays: the room between front panel and rear panel in three upright boxes, as the case stands
tipped (bay_front, bay_middle, bay_rear), and the keyboard tray.
"""

import math

import apple
import commodore
import geo
import mac_rear
import pipeline as pl

from machines import kaypro_art, kaypro_case, kaypro_keys, kaypro_rear, paint

DESK = 240.0  # y of the rear lower edge of the case
TILT = 10.2  # degrees
SIN, COS = math.sin(math.radians(TILT)), math.cos(math.radians(TILT))
SOLE = 13.0 * COS - 11.0 * SIN  # lifts the rear feet onto the desk
TRAY = DESK - 316.0 * COS  # rear edge of the keyboard


def art(a):
    return kaypro_art.artwork(a)


def tip(obs):
    for ob in obs:
        geo.move(ob, (0, DESK, SOLE), (-TILT, 0, 0))
    return obs


def spot(x, y, z):
    """A point of the case frame on the desk."""
    return (x, DESK + y * COS + z * SIN, SOLE - y * SIN + z * COS)


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#a2a6a6", 0.6, normal=0.55, **g),
        "blue": pl.material("blue", "#1e66a4", 0.5, normal=0.3, **g),
        "panel": pl.material("panel", "#1c1d1f", 0.62, normal=0.8, **g),
        "latch": pl.material("latch", "#1d1e20", 0.55, normal=0.5, **g),
        "alu": pl.material("alu", "#c9c7bf", 0.42, 0.55),
        "steel": pl.material("steel", "#c4c2ba", 0.3, 0.9),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/kay_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.55, tex=f"{a}/kay_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/kay_plates.png"),
        "screen": pl.material("screen", "#2b352d", 0.12),
        "tube": pl.material("tube", "#2b352d", 0.12),
    }
    m["void"] = pl.material("void", "#030303", 1.0)
    m["void"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0  # depth, not a surface
    # the grain texture overrides the roughness value: the drive fronts and the bezel are duller than it gives
    nt = m["panel"].node_tree
    socket = nt.nodes["Principled BSDF"].inputs["Roughness"]
    for link in list(socket.links):
        nt.links.remove(link)
    socket.default_value = 0.72
    for n, c in kaypro_art.SWATCH.items():
        m[n] = pl.material(n, c, 0.5)
    return m


def plug(m, arts, x, z, y):
    """Telephone plug with its latch up."""
    return [geo.move(p, (0, 0, 0), (0, 180, 0), (x, 0, z)) for p in mac_rear.phone_plug(m, arts, x, z, y)]


def cables(m, arts):
    """Keyboard cord round the left side of the case, as on 257618007105/08; the grey mains cord."""
    kx, c = kaypro_keys.JACK[0], kaypro_keys.JACK[1] + kaypro_keys.FOOT
    out = plug(m, arts, kx, c, TRAY + kaypro_keys.PROUD)
    jx, jz = kaypro_rear.X(kaypro_rear.J3[0]), kaypro_rear.Z(kaypro_rear.J3[1])
    out += tip(plug(m, arts, jx, jz, kaypro_rear.FACE + 0.6))
    e = kaypro_rear.FACE + 5.0
    side, r, c = -kaypro_case.W / 2 - 26.0, 6.6, c - 2.4
    a, b = (side, TRAY + 40, 8.8), (side + 4, DESK + 34, 8.8)
    out += mac_rear.flat_cord("cord", [(kx, TRAY + 10.0, c), (kx, TRAY + 14, c), (kx - 10, TRAY + 21, c - 10), (kx - 40, TRAY + 24, 10), (-190, TRAY + 26, 4),
                                       (side + 14, TRAY + 24, 4), (a[0] + r, a[1] - 8, 6), (a[0] + r, a[1], a[2])], m["cable"])  # fmt: skip
    out.append(apple.coil("coil", [a, (side - 5, TRAY + 120, 8.8), (side - 3, TRAY + 220, 8.8), b], r, 1.7, 46, m["cable"], 6, 10))
    way = [(jx, e, jz - 2.4), (jx - 1, e + 12, jz - 5), (jx - 26, e + 18, jz - 30), (jx - 90, e + 16, jz - 22), (-162, 10.5, 163.0), (-190, 11.0, 163.2),
           (-222, 14, 154), (-246, 14, 118), (-252, 16, 60)]  # fmt: skip  # hung over the leg of the upper peg, as on 257618007105/17
    out += mac_rear.flat_cord("cord", [(b[0] + r, b[1], b[2]), (b[0] + r, b[1] + 8, 10), *(spot(*q) for q in reversed(way))], m["cable"])  # fmt: skip
    grey, end = kaypro_rear.mains_plug(m)
    out += tip(grey)
    x, y, z = spot(*end)
    out.append(geo.tube("mains", [(x - 3, y, z), (x + 8, y, z - 1), (x + 34, y + 6, z - 12), (x + 62, y + 24, 8), (x + 70, y + 60, 4.4), (x + 40, y + 104, 4.4),
                                  (x - 20, y + 128, 4.4), (x - 60, y + 160, 4.4)], 4.1, m["cordgrey"], 10, 5))  # fmt: skip
    return out


def bay(y0, y1):
    """Upright box between two depths of the case, clear of its floor and top."""
    lo = SOLE - y0 * SIN / COS + 16.0
    hi = SOLE - y1 * SIN / COS + 190.0
    return ((-222, DESK + y0 * COS + 36, lo), (222, DESK + y1 * COS + 36, hi - 14.0))


def build(a, arts):
    m = materials(a)
    hood = kaypro_case.hood(m, arts)
    body = kaypro_case.floor(m) + kaypro_case.front(m, arts) + kaypro_case.drives(m) + kaypro_rear.rear(m, arts)
    glass, edge = kaypro_case.tube(m)
    body.append(edge)
    body.append(geo.box("fill_core", (438, 280, 186), (0, -154, 8), m["void"], 0))
    tip([*hood, *body, glass])
    tray, keys = kaypro_keys.keyboard(m, arts)
    for ob in tray + keys:
        geo.move(ob, (0, TRAY, 0))
    cords = cables(m, arts)
    for g in (hood, body, tray, keys, cords):
        commodore.swatch(g, arts["swatch"], m["plate"])

    def far():
        k = m["case"]
        return tip(kaypro_case.far(k) + kaypro_rear.far(k)) + [geo.move(o, (0, TRAY, 0)) for o in kaypro_keys.far(k)]

    f, t = kaypro_keys.FOOT, TRAY
    return {
        "groups": {"system": body, "keyboard": tray, "cables": cords},
        "panels": {
            "panel_hood": {"of": "system", "parts": hood, "pivot": spot(0, 0, 0), "move": (0, 300 * SIN, 300 * COS), "order": 1},
            "panel_keyplate": {"of": "keyboard", "parts": keys, "pivot": (0, t, f + 62), "move": (0, 0, 90), "order": 2},
        },
        "bays": {"front": bay(-284, -206), "middle": bay(-206, -130), "rear": bay(-130, -66),
                 "keyboard": ((-222, t - 90, f + 2), (222, t - 16, f + 28))},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
