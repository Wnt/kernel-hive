"""Acorn Archimedes 310 desk set for the station riscos3: system unit, Archimedes keyboard, three-button
mouse, Acorn 14-inch RGB monitor and their cables. Desk frame: origin at the desk-top centre, front -Y, mm.

How the unit opens, in this order:
  1 panel_leads    picture lead and both mains leads are pulled off and drawn back 250 mm
  1 panel_monitor  the monitor lifts off the lid, straight up 420 mm
  2 panel_screws   three screws in the rear edge of the lid and one in each flank come out, shown 40 mm up and clear
  3 panel_lid      the steel lid, top and both sides in one sheet, slides back 60 mm out from behind the front
                   moulding and is then lifted off; shown as one move straight up, 260 mm
"""

import math
import sys

import apple
import commodore as cbm
import geo
import panels
import pipeline as pl
import ports

from commodore_live import named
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
LIFT = 420  # how far the monitor rises when the case is opened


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
        "psu": pl.material("psu", "#f6f7f4", 0.5),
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
    for n in ("plate", "decal"):  # less mirror light, so that near-black print stays near black
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.25
    m["lamp"] = pl.material("lamp", "#2f4a3a", 0.4)  # both power lamps, dark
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
    c = m["cord"]
    out = []
    # keyboard: coil behind the keyboard, moulded plug in the nose of the case
    kx, ky, kz = (p + q for p, q in zip(kbd.cord_end(), KEYS, strict=True))
    px, pz = ux + unit.KEY[0], uz + unit.KEY[1]
    py = uy + 48
    st = [(7.0, 4), (7.0, -7), (6.2, -9)]
    for i in range(4):  # ribs of the strain relief
        q, d = 5.4 - 0.5 * i, -9.4 - 4.4 * i
        st += [(q, d), (q, d - 2.7), (q * 0.86, d - 3.0), (q * 0.86, d - 4.3)]
    plug = ports.turned("kplug", [(ports.circle(r, 18), py + d) for r, d in st], c, px, pz, False, True)
    geo.shade(plug, math.radians(38))
    out.append(plug)
    a, e = (kx + 18, ky + 24, 9.6), (60, py - 58, 9.6)
    r = 6.6
    out += [
        geo.tube("kcord", [(kx, ky - 4, kz), (kx, ky + 5, kz - 1), (kx + 6, ky + 16, kz - 6), (a[0] - 9, a[1] - r + 2, a[2]), (a[0], a[1] - r, a[2])], 2.5, c, 8, 4),
        apple.coil("coil", [a, ((a[0] + e[0]) / 2, (a[1] + e[1]) / 2 + 3, 9.4), e], r, 2.45, 24, c, 7, 11),
        geo.tube("kcord", [(e[0], e[1] - r, e[2]), (e[0] + 10, e[1] - r + 2, e[2]), (e[0] + 40, e[1] + 4, 5), (px - 9, py - 52, pz - 8), (px, py - 34, pz - 1), (px, py - 25, pz)], 2.5, c, 8, 4),
    ]  # fmt: skip
    # mouse: plug at the rear of the keyboard, a loop round its right-hand end
    sx, sy, sz = (p + q for p, q in zip(kbd.socket_at(), KEYS, strict=True))
    out += ports.minidin_plug(m, sx, sz, sy + 1.4, "cord", 20)
    mx, my, mz = (p + q for p, q in zip(mou.CORD, MOUSE, strict=True))
    ex, ey = KEYS[0] + 243, sy + 32
    out.append(geo.tube("mcord", [(sx, sy + 28, sz), (sx, sy + 34, sz), (sx + 14, sy + 50, sz + 4), (sx + 44, sy + 48, 26), (sx + 62, sy + 32, 9), (ex - 30, ey - 24, 2.6), (ex + 20, ey - 22, 2.6),
                                  (mx - 26, my + 56, 2.6), (mx - 4, my + 40, 4), (mx, my + 24, mz), (mx, my + 15, mz)], 2.2, c, 8, 5))  # fmt: skip
    return out


def leads(m):
    """What comes off before the monitor is lifted: its picture lead and both mains leads."""
    ux, uy, uz = UNIT
    b = m["blackcord"]
    out = []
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


def smooth_far(plain):
    """The far bake takes 24 samples of shade, which leaves grey grain where the shade is deep, under the monitor:
    average it out before it is laid over the colours."""

    import numpy as np

    def bake(highs, far, art_dir, size=1024):
        fill, n = pl.fill_misses, [0]

        def wrapped(px, *k, **kw):
            n[0] += 1
            px = fill(px, *k, **kw)
            if n[0] != 2:  # colour first, then shade
                return px
            even = pl.even_out(pl.even_out(px, 4, 0.3), 3, 0.2)
            mean = sum(np.roll(px[..., :1], (i, j), (0, 1)) for i in range(-6, 7, 2) for j in range(-6, 7, 2)) / 49
            broad = sum(np.roll(np.abs(px[..., :1] - mean), (i, j), (0, 1)) for i in range(-6, 7, 2) for j in range(-6, 7, 2)) / 49
            grain = np.clip((0.62 - mean) / 0.1, 0, 1) * np.clip((0.2 - broad) / 0.05, 0, 1)  # deep, even shade only: slots and prints stay
            return px * (1 - grain) + even * grain

        pl.fill_misses = wrapped
        try:
            return plain(highs, far, art_dir, size)
        finally:
            pl.fill_misses = fill

    return bake


def light_ground(plain):
    """The empty part of a shade map is black, and a renderer that reads it through a coarse mip level leaves dark specks along
    the edges of large faces: paint white whatever no face uses."""
    import numpy as np

    def bake(ob, path, size=(1024, 1024), **kw):
        img = plain(ob, path, size, **kw)
        w, h = size
        me = ob.data
        me.calc_loop_triangles()
        uv = np.zeros(len(me.loops) * 2, "f4")
        me.uv_layers["ao"].data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2) * (w, h)
        used = np.zeros((h, w), bool)
        for t in me.loop_triangles:
            p = uv[list(t.loops)]
            lo, hi = np.floor(p.min(0) - 1).astype(int).clip(0, (w - 1, h - 1)), np.ceil(p.max(0) + 1).astype(int).clip(1, (w, h))
            x, y = np.meshgrid(np.arange(lo[0], hi[0]) + 0.5, np.arange(lo[1], hi[1]) + 0.5)
            ends = ((p[0], p[1]), (p[1], p[2]), (p[2], p[0]))
            away = [((x - q[0]) * (r[1] - q[1]) - (r[0] - q[0]) * (y - q[1])) / max(np.hypot(*(r - q)), 1e-6) for r, q in ends]
            used[lo[1] : hi[1], lo[0] : hi[0]] |= np.logical_and.reduce([a > -1.5 for a in away]) | np.logical_and.reduce([a < 1.5 for a in away])
        px = pl.pixels(img)
        px[~used] = 1
        img.pixels.foreach_set(px.astype("f4").ravel())
        img.save()
        return img

    return bake


BAKE, SHADE = pl.bake_far, pl.bake_ao


def controls(body, screen, keys):
    """Lamps, the flap over the monitor's knobs and the eject button; desk mm. The slot of the drive has no flap of its own."""

    def lamp(of, name, color):
        obs = named({"system": body, "monitor": screen, "keyboard": keys}[of], name)
        p = [v.co for o in obs for v in o.data.vertices]
        return {"of": of, "parts": obs, "at": tuple(round((min(q[i] for q in p) + max(q[i] for q in p)) / 2, 2) for i in range(3)), "on": color}

    eject = lamp("system", "eject", None)
    del eject["on"]
    y, z = mon.HINGE
    return {
        "lamp_power": lamp("system", "plamp", "#9cf01e"),
        "lamp_fd0": lamp("system", "dlamp", "#ffb024"),
        "lamp_monitor": lamp("monitor", "mled", "#9cf01e"),
        "lamp_caps": lamp("keyboard", "lamp0", "#ff3a2a"),
        "lamp_scroll": lamp("keyboard", "lamp1", "#ff3a2a"),
        "lamp_num": lamp("keyboard", "lamp2", "#ff3a2a"),
        "button_eject": {**eject, "press": (0, 2.5, 0), "name": "Eject button"},
        "flap_monitor": {"of": "monitor", "parts": named(screen, "mflap", "d_rgbmon"), "at": (MON[0] + 26.9, MON[1] + y, MON[2] + z), "name": "Flap over the monitor's knobs",
                         "open": {"axis": (1, 0, 0), "deg": 82, "time": 0.5}},
    }  # fmt: skip


def build(a, arts):
    m = materials(a)
    lid, screws = unit.lid(m), unit.screws(m, arts)
    body = unit.fascia(m, arts) + unit.front(m) + unit.base(m) + rear.rear(m, arts) + unit.fills(m, arts)
    parts, glass = mon.monitor(m, arts)
    keys, mouse, cords, rear_leads = kbd.keyboard(m, arts), mou.mouse(m), cables(m), leads(m)
    pl.bake_far, pl.bake_ao = smooth_far(BAKE), light_ground(SHADE)
    for group in (lid, screws, body, parts, keys, mouse, cords, rear_leads):
        cbm.swatch(group, arts["swatch"], m["plate"])
    place([*lid, *screws, *body], UNIT)
    place([*parts, glass], MON)
    place(keys, KEYS)
    place(mouse, MOUSE)
    ux, uy, uz = UNIT
    if "--case" in sys.argv:  # the picture rides with the monitor
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl((0, 0, LIFT), 0.001)
    return {
        "controls": controls(body, parts, keys),
        "groups": {"system": body, "monitor": [], "keyboard": keys, "mouse": mouse, "cables": cords},
        "glass": glass, "ground": paint(m["cream"]), "far": lambda: far_solids(m), "noao": (),
        "ao_size": {"system": (2048, 2048), "monitor": (2048, 2048), "keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark", "keyred")},
        "panels": {
            "panel_leads": {"of": "cables", "parts": rear_leads, "pivot": (0, uy + unit.D, uz + 40), "move": (0, 250, 0), "order": 1},
            "panel_monitor": {"of": "monitor", "parts": parts, "pivot": (0, 0, 0), "move": (0, 0, LIFT), "order": 1},
            "panel_screws": {"of": "system", "parts": screws, "pivot": (0, uy + unit.D, uz + 90), "move": (0, 40, 40), "order": 2},
            "panel_lid": {"of": "system", "parts": lid, "pivot": (0, uy + 240, uz + 60), "move": (0, 0, 260), "order": 3},
        },
        "bays": {"system": ((ux - 170, uy + 76, uz + 4), (ux + 170, uy + 384, uz + 92))},
    }  # fmt: skip

from machines.arc310_open import open_art, open_kit  # noqa: E402, F401
