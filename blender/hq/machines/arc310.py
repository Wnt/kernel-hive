"""Acorn Archimedes 310 desk set for the station riscos3: system unit, Archimedes keyboard, three-button
mouse, Acorn 14-inch RGB monitor and their cables. Desk frame: origin at the desk-top centre, front -Y, mm.

How the unit opens, in this order (the monitor is lifted off first, it is its own group):
  1 panel_screws   three screws in the rear edge of the lid and one in each flank come out, shown 40 mm up and clear
  2 panel_lid      the steel lid, top and both sides in one sheet, slides back 60 mm out from behind the front
                   moulding and is then lifted off; shown as one move straight up, 260 mm
"""

import apple
import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import arc310_art as print_art
from machines import arc310_kbd as kbd
from machines import arc310_monitor as mon
from machines import arc310_mouse as mou
from machines import arc310_rear as rear
from machines import arc310_unit as unit
from machines import paint, place

UNIT = (0, -110, unit.FOOT)
MON = (0, UNIT[1] + 84, unit.FOOT + unit.H)
KEYS = (-20, -390, 0)
MOUSE = (292, -385, 0)


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#d6d2c1", 0.58, normal=0.3, **g),
        "lid": pl.material("lid", "#d5d1c2", 0.6, normal=0.5, **g),
        "grey": pl.material("grey", "#c0bab1", 0.6, normal=0.45, **g),
        "kcase": pl.material("kcase", "#dbd7c8", 0.56, normal=0.3, **g),
        "mon": pl.material("mon", "#cfccbf", 0.56, normal=0.3, **g),
        "insert": pl.material("insert", "#b4aeb4", 0.56, normal=0.25, **g),
        "mousec": pl.material("mousec", "#d9d6c8", 0.5, normal=0.2, **g),
        "psu": pl.material("psu", "#cfd0cc", 0.45),
        "button": pl.material("button", "#d8d5cd", 0.5),
        "steel": pl.material("steel", "#a5a5a2", 0.45, 0.85),
        "key": pl.material("key", "#d3cdbc", 0.55, tex=f"{a}/arc_keys.png"),
        "keydark": pl.material("keydark", "#9c968f", 0.55, tex=f"{a}/arc_keys.png"),
        "keyred": pl.material("keyred", "#bd3a2c", 0.5, tex=f"{a}/arc_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/arc_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/arc_plates.png"),
        "screen": pl.material("screen", "#1c2422", 0.1),
        "tubemat": pl.material("tubemat", "#2a3433", 0.12),
    }
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see cbm.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def scart_plug(m, x, y, z):
    """Flat SCART plug on the monitor, its cord leaving downwards."""
    s = [(48, 14, 2, y + 0.4), (52, 17, 3, y + 1.4), (52, 17, 3, y + 22), (48, 14, 4, y + 26)]
    body = ports.grip("scartplug", s, m["blackcord"], x, z)
    rel = [geo.xy(ports.circle(r, 12, x + 15, y + 14), zz) for r, zz in ((5.6, z - 6), (5.4, z - 14), (4.6, z - 14.2), (4.6, z - 16), (5.0, z - 16.2), (4.8, z - 20), (4.0, z - 20.2), (4.0, z - 24))]
    return [body, geo.loft("scartrel", rel, m["blackcord"], False, True)], (x + 15, y + 14, z - 24)


def cables(m):
    ux, uy, uz = UNIT
    c, b = m["cord"], m["blackcord"]
    out = []
    # keyboard: coil behind the keyboard, moulded plug in the nose of the case
    kx, ky, kz = (p + q for p, q in zip(kbd.cord_end(), KEYS, strict=True))
    px, pz = ux + unit.KEY[0], uz + unit.KEY[1]
    py = uy + 48
    st = [(14.0, 14.0, 7, -(py + 4)), (14.0, 14.0, 7, -(py - 7)), (12.4, 12.4, 6, -(py - 9))] + ports.relief(10.6, -(py - 9.2), -(py - 27), 5, 6.4)
    plug = ports.grip("kplug", st, c, -px, pz)
    geo.move(plug, (0, 0, 0), (0, 0, 180))
    out.append(plug)
    a, e = (kx + 26, ky + 24, 9.6), (px - 34, py - 44, 9.6)
    r = 6.6
    out += [
        geo.tube("kcord", [(kx, ky - 4, kz), (kx, ky + 5, kz - 1), (kx + 6, ky + 16, kz - 6), (a[0] - 9, a[1] - r + 2, a[2]), (a[0], a[1] - r, a[2])], 2.5, c, 8, 4),
        apple.coil("coil", [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2 + 3, 9.4), e], r, 2.45, 13, c, 6, 10),
        geo.tube("kcord", [(e[0], e[1] - r, e[2]), (e[0] + 10, e[1] - r + 2, e[2]), (px - 6, py - 48, pz - 6), (px, py - 34, pz - 1), (px, py - 25, pz)], 2.5, c, 8, 4),
    ]  # fmt: skip
    # mouse: plug at the rear of the keyboard, a loop round its right-hand end
    sx, sy, sz = (p + q for p, q in zip(kbd.socket_at(), KEYS, strict=True))
    out += ports.minidin_plug(m, sx, sz, sy + 1.4, "cord", 20)
    mx, my, mz = (p + q for p, q in zip(mou.CORD, MOUSE, strict=True))
    ex, ey = KEYS[0] + 243, sy + 32
    out.append(geo.tube("mcord", [(sx, sy + 28, sz), (sx, sy + 34, sz), (sx + 14, sy + 50, sz + 4), (sx + 44, sy + 48, 26), (sx + 62, sy + 32, 9), (ex - 30, ey - 24, 2.6), (ex + 20, ey - 22, 2.6),
                                  (mx - 26, my + 56, 2.6), (mx - 4, my + 40, 4), (mx, my + 24, mz), (mx, my + 15, mz)], 2.2, c, 8, 5))  # fmt: skip
    # picture: nine-way plug on ANALOGUE RGB, SCART on the monitor
    gx, gz, gy = ux + rear.RGB[0], uz + rear.RGB[1], uy + rear.PF
    out += ports.dsub_plug(m, gx, gz, gy, 31.0, 13.4, 34, "blackcord", 24.99, 6.6, 2.6, 6)
    tx, ty, tz = MON[0] + mon.SCART[0], MON[1] + mon.BACK - 4.0, MON[2] + mon.SCART[1]
    body, (qx, qy, qz) = scart_plug(m, tx, ty, tz)
    out += body
    out.append(geo.tube("vcord", [(gx, gy + 48, gz), (gx, gy + 60, gz - 1), (gx - 6, gy + 88, gz - 10), (gx - 28, gy + 118, 4), (gx - 58, gy + 124, 3.4), (qx + 14, gy + 108, 12),
                                  (qx + 2, gy + 76, 60), (qx, qy + 8, qz - 34), (qx, qy, qz - 12), (qx, qy, qz + 2)], 3.2, b, 8, 6))  # fmt: skip
    # mains lead of the case, and the monitor's own lead into the outlet beside it
    for (cx, cz), male, end in ((rear.INLET, False, 0), (rear.OUTLET, True, 1)):
        x, z, y = ux + cx, uz + cz, uy + rear.SF
        out.append(ports.iec_plug(m, x, z, y, male, "blackcord"))
        y += 57
        if end:
            wx, wz, wy = MON[0] + mon.MAINS[0], MON[2] + mon.MAINS[1], MON[1] + mon.BACK
            pts = [(x, y, z), (x, y + 6, z), (x + 8, y + 28, z + 2), (x + 40, y + 52, z + 6), (x + 110, y + 60, z + 10), (wx - 50, y + 56, z + 16), (wx - 8, wy + 70, wz - 44), (wx, wy + 34, wz - 8), (wx, wy + 13, wz), (wx, wy - 3, wz)]
            out.append(ports.grip("mainsrel", ports.relief(10, wy - 1, wy + 13, 4, 7.4), m["blackcord"], wx, wz))
        else:
            pts = [(x, y, z), (x, y + 6, z), (x - 3, y + 30, z - 16), (x - 14, y + 62, 6), (x - 34, y + 110, 3.6), (x - 40, y + 170, 3.6)]
        out.append(geo.tube("mains", pts, 3.4, b, 8, 5))
    return out


def far_solids(m):
    k = m["cream"]
    return place(unit.far(k), UNIT) + place(mon.far(k), MON) + place(kbd.far(k), KEYS) + place(mou.far(k), MOUSE)


def build(a, arts):
    m = materials(a)
    lid, screws = unit.lid(m), unit.screws(m, arts)
    body = unit.fascia(m, arts) + unit.front(m) + unit.base(m) + rear.rear(m, arts) + unit.fills(m, arts)
    parts, glass = mon.monitor(m, arts)
    keys, mouse, cords = kbd.keyboard(m, arts), mou.mouse(m), cables(m)
    for group in (lid, screws, body, parts, keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*lid, *screws, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE)
    ux, uy, uz = UNIT
    return {
        "groups": {"system": body, "monitor": parts, "keyboard": keys, "mouse": mouse, "cables": cords},
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark", "keyred")},
        "panels": {
            "panel_screws": {"of": "system", "parts": screws, "pivot": (0, uy + unit.D, uz + 90), "move": (0, 40, 40), "order": 1},
            "panel_lid": {"of": "system", "parts": lid, "pivot": (0, uy + 240, uz + 60), "move": (0, 0, 260), "order": 2},
        },
        "bays": {"system": ((ux - 170, uy + 76, uz + 4), (ux + 170, uy + 384, uz + 92))},
    }  # fmt: skip
