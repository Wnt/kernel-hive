"""Commodore 128 (1985), the flat machine, for the station c128: computer, 1571 drive, 1902A colour
monitor, 1351 mouse and the leads between them. Sources and sizes: sources.md.

How it opens, in this order (all four case screws sit under the machine: three along the front edge,
one deep in the middle; two hooks hold the rear corners):
  1  panel_lid       upper shell with badge and lamp, turns up 70 degrees about its rear edge
  2  panel_keyboard  keys, switch plate and board; turns with the lid, then 60 mm out of its underside
The lower shell stays: room for the main board, with the middle screw post (the board has a hole for it),
three front bosses and two corner posts. Sockets and board edges belong to the board and are fill_ parts.
"""

import geo
import pipeline as pl
from commodore import swatch
from commodore_live import named
from machines import paint, place
from machines.c128 import (
    art as c128_art, case as c128_case, keys as c128_keys, mouse as c128_mouse, ports as c128_ports
)
from machines.shared import c1571
from machines.shared import commodore_1902 as c19

AT, AT_MON, AT_DRIVE, AT_MOUSE = (-70, -212, 0), (-70, 10, 0), (302, 74, 0), (272, -272, 0)
YAW = -6


def art(a):
    return c128_art.artwork(a, c128_keys.key_list(), c128_keys.top_size, c128_keys.front_size)


def materials(a):
    g = {"grain": a}
    tex = f"{a}/c128_decals.png"
    m = {
        "case": pl.material("case", c128_art.CASE, 0.56, normal=0.2, **g),
        "mon": pl.material("mon", "#c9c1ae", 0.55, normal=0.2, **g),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/c128_keys.png", grain=a, normal=0.08),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=tex, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=tex),
        "steel": pl.material("steel", "#c4c5c4", 0.34, 0.9),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#2c3533", 0.12),
    }
    for n, c in c128_art.SWATCH.items():
        m[n] = pl.material(n, c, 0.6)
    m["plug"] = m["cable"]
    m["plinth"] = m["plate"].copy()  # its even shade is printed: the bake is blotchy in the narrow gap
    m["plinth"].name = "plinth"
    m["plinth"]["noao"] = True
    return m


def computer(m, arts):
    up, low, lip = c128_case.shells(m)
    c128_case.grooves(up, m)
    c128_case.wells(up, m)
    lid = [up, *c128_case.skirts(m), *c128_case.fittings(up, m, arts)]
    base = [low, *lip, *c128_case.underside(low, m, arts)]
    for made in (c128_ports.rear(m, arts, low), c128_ports.side(m, arts, low)):
        base += [*made[0], *made[1]]
    geo.shade(up, 0.45)
    geo.shade(low, 0.45)
    return base, lid


def far_case(m):
    k = m["case"]
    r = c128_case
    pts = [(r.FRONT, 1), (r.FRONT, 8), (-158, 12), r.RIDGE, r.FOOT, (156, r.DECK), (162, r.PZ), (161, 4), (-139, 4)]
    out = [geo.prism("f", pts, "x", -r.W2, r.W2, k)]
    for v in out[0].data.vertices:
        if v.co.z < 5 and v.co.y > -150:
            v.co.x *= 0.95
    u, x, s = c128_keys.U, c128_keys.X, c128_keys.S1
    blocks = [(x[n], x[n] + 4 * u, c128_keys.S0, c128_keys.S0 + u) for n in ("esc", "help", "arrows", "f")]
    blocks += [(x["main"], x["main"] + 16 * u, s, s + 4 * u), (x["pad"], x["pad"] + 4 * u, s, s + 4 * u), (*c128_keys.SPACE, s + 4 * u, s + 5 * u)]
    for a, b, c, d in blocks:
        o = geo.box("f", (b - a - 1, d - c - 1, 11), ((a + b) / 2, -(c + d) / 2, -2), k, 0)
        for v in o.data.vertices:
            if v.co.z > 3:
                v.co.y += -1 if v.co.y > -(c + d) / 2 else 5
                v.co.x += -3 if v.co.x > (a + b) / 2 else 3
        out.append(r.tilted(o))
    return out


def build(a, arts):
    m = materials(a)
    base, lid = computer(m, arts)
    place(base, AT)
    place(lid, AT)
    keys = [c128_keys.caps(m, arts), c128_keys.spacebar(m, arts["capblank"]), *c128_keys.frame(m)]
    keys = place([c128_case.tilted(o) for o in keys], AT)
    mon, glass = c19.monitor(m, arts)
    place([*mon, glass], AT_MON)
    drive = place(c1571.drive(m, arts), AT_DRIVE)
    mouse = place(c128_mouse.mouse(m, arts), AT_MOUSE, YAW)
    leads = c128_mouse.cables(m, AT, AT_MON, AT_DRIVE, AT_MOUSE, YAW)
    for g in (base, lid, keys, mon, drive, mouse, leads):
        swatch(g, arts["swatch"], m["plate"])

    def far():  # called once the near version is saved
        c128_case.close_seam(geo.bpy.data.objects["computer"], AT[1])
        return [*place(far_case(m), AT), *place(c19.far(m), AT_MON), *place(c1571.far(m), AT_DRIVE), *place(c128_mouse.far(m), AT_MOUSE, YAW)]

    x, y, z = AT
    lamp = c128_case.on_slope(-191.7, 3.0, -0.5)
    controls = {
        "lamp_power": {"of": "computer", "parts": named(lid, "lens"), "at": (x + lamp[0], y + lamp[1], z + lamp[2]), "on": "#ff2b1c"},
        **c1571.controls(drive, AT_DRIVE),
        **c19.controls(mon, AT_MON),
    }
    hinge = {"pivot": (x, y + 162, 35), "axis": (1, 0, 0), "deg": -70}
    return {
        "controls": controls,
        "groups": {"computer": base, "keys": [], "monitor": mon, "drive": drive, "mouse": mouse, "cables": leads},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"computer": (2048, 2048), "keys": (2048, 1024), "monitor": (1024, 1024), "drive": (1024, 1024), "mouse": (512, 512)},
        "far_size": 1536,
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_lid": {"of": "computer", "parts": lid, **hinge, "order": 1},
            "panel_keyboard": {"of": "keys", "parts": keys, **hinge, "move": (0, -56, -20), "order": 2},
        },
        "bays": {"computer": ((x - 200, y - 30, 8), (x + 3, y + 138, 28)), "computer_right": ((x + 19, y - 30, 8), (x + 196, y + 138, 28))},
    }  # fmt: skip


from machines.c128.open import open_art, open_kit  # noqa: E402,F401
