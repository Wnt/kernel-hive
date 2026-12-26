"""Sun Fire V120 (Sun Microsystems, 2001), a 1U server lying flat on the desk, with the USB Type 6 keyboard and the mouse of the Blade
1000 set and their leads. A PGX64 card in its PCI slot gives the picture. The display beside it is the companion mon_gdm5410, listed
under "with" in v120.json. The mains lead is left out.

Places on the desk and the server's own frame: v120_layout.py.
"""

import geo
import pipeline as pl

from machines import merge, paint, place
from machines import ultra80_desk as desk
from machines import v120_art as artwork
from machines import v120_bezel as front
from machines import v120_case as case
from machines import v120_live as live
from machines import v120_rear as rear
from machines.blade1000 import usb_plug
from machines.dl380g9_kit import block, cord
from machines.v120_layout import AT, KEYS, MOUSE, RI, RUN, STEP, USB, F, H, R, W


def art(a):
    return artwork.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "bezel": pl.material("bezel", "#5a5e74", 0.46, normal=0.15, **g),
        "lid": pl.material("lid", "#65646a", 0.52, normal=0.2, **g),
        "black": pl.material("black", "#403d49", 0.55, normal=0.2, **g),
        "galv": pl.material("galv", "#8d99a6", 0.45, 0.2, normal=0.06, **g),
        "zinc": pl.material("zinc", "#b4b9bb", 0.42, 0.3, normal=0.05, **g),
        "matt": pl.material("matt", "#1f2025", 0.5),
        "steel": pl.material("steel", "#c3c5c4", 0.34, 0.8),
        "dark": pl.material("dark", "#0e0e10", 0.9),
        "decal": pl.material("decal", "#ffffff", 0.6, tex=f"{a}/decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/print.png"),
    }
    m["gold"] = m["steel"]
    m["dark"].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    return m


def server(m, arts):
    """The server in its own frame, by the unit that each object belongs to; "lid" is the only one that opens in the closed model.
    The drive belongs to the chassis, not to the bezel."""
    moving, still = live.drawer(m, arts)
    out = {"cd": moving + still, "case": case.chassis(m, arts)}
    out["back"], out["board"], out["psu"], out["card"] = rear.rear(m, arts)
    for s in (-1, 1):
        out["case"] += case.runner(m, arts, s) + case.bracket(m, arts, s)
    return out | {"bezel": front.bezel(m, arts), "lid": case.lid(m, arts)}


def leads(m, arts):
    """Keyboard into the server's first USB socket, mouse into the keyboard's right rear."""
    x, z = AT[0] + USB[0][0], USB[0][1]
    y = AT[1] + RI + 1.4
    out = place(usb_plug(m, arts, "lead"), (x, y, z))
    kx, ky = KEYS[0], KEYS[1]
    r = ky + desk.krear(-120)
    q = 2.5
    lane = (AT[0] + 237 + KEYS[0] - 250) / 2 - 2
    way = [(kx - 120, r - 6, 15), (kx - 120, r + 12, 13), (kx - 134, r + 34, 3.4), (kx - 180, r + 62, q), (lane + 24, r + 96, q), (lane, r + 170, q), (lane + 3, 60, q), (lane - 4, 190, q),
           (lane - 40, 272, q), (lane - 130, 304, q), (x + 90, 316, q), (x + 24, 308, q), (x + 3, y + 78, 5), (x, y + 58, z - 1.5), (x, y + 45, z)]  # fmt: skip
    out.append(cord("klead", way, q, m["lead"], 8))
    x, y = kx + 196, ky + desk.krear(196)
    out += place(usb_plug(m, arts, "cord"), (x, y - 5, 15))
    a, b, _ = MOUSE
    a, e = a + 9.2, b + desk.ML / 2 + 7.4
    way = [(a, e - 3, 9.2), (a, e + 14, 6), (a - 6, e + 44, 2.2), (a - 34, e + 74, 2.2), (a - 70, e + 80, 2.2), (x + 14, y + 84, 3), (x + 1, y + 64, 10), (x, y + 38, 15)]
    out.append(cord("mlead", way, 2.0, m["cord"], 8))
    return out


def far_server(m, arts):
    out = [block("f", -W, W, F, R, 28, H, m["lid"]), block("f", -RUN, RUN, 24, 468, 4, 38, m["black"]), block("f", STEP, W - 1.5, 400, R, 0.5, 28.2, m["galv"])]
    out.append(block("f", -W + 1.5, STEP, 380, RI, 0.5, 28.2, m["galv"]))
    out += [geo.loft("f", [geo.yz(front.section(x)[::2], x) for x in (-RUN, -214.6, -100, 0, 100, 214.6, RUN)], m["bezel"])]
    for eye in (front.LEFT, front.RIGHT):
        out.append(geo.face("f", geo.xz(eye[::1], -0.12), (0, -1, 0), m["dark"]))
    out.append(block("f", -199, -69, -0.3, 2, 5, 18.6, m["black"]))
    for s in (-1, 1):
        out.append(block("f", s * RUN, s * 236.3, 16, 18, 3.4, 42, m["black"]))
    x, y, w = case.LOGO
    out.append(geo.decal("flogo", w, w / arts["lidlogo"][1], (x, y, H + 0.4), (1, 0, 0), (0, 1, 0), m["decal"], arts["lidlogo"][0]))
    return place(out, AT)


def build(a, arts):
    m = desk.materials(materials(a), a)
    units = server(m, arts)
    for objs in units.values():
        place(objs, AT)
    lid = units["lid"]
    body = [o for n, objs in units.items() if n != "lid" for o in objs]
    keys = place([*desk.keyboard(m, arts, True), *live.key_lamps(m, arts)], KEYS)
    mouse = place(desk.mouse(m, arts), MOUSE, -8)
    merge(mouse, [(m["cord"], m["dark"])])
    cords = leads(m, arts)
    groups = {"system": body, "keyboard": keys, "mouse": mouse, "cables": cords}
    x, y, z = AT

    def far():
        return far_server(m, arts) + place(desk.far_keyboard(m), KEYS) + place(desk.far_mouse(m), MOUSE, -8)

    return {
        "units": {o.name: n for n, objs in units.items() for o in objs},  # for the version that opens
        "groups": groups,
        "controls": live.controls(groups),
        "ground": paint(m["lid"]),
        "far": far,
        "noao": (),
        "far_size": 2048,
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 512)},
        "planar": {"keyboard": ("key", "keymod")},
        "panels": {
            "panel_lid": {"of": "system", "parts": lid, "pivot": (x, y + 250, H), "move": (0, 25, 180), "order": 1}
        },
        "bays": {"system": ((x - 200, y + 170, 4), (x + 200, y + 440, 38))},
    }


from machines.v120_open import open_art, open_kit  # noqa: E402, F401
