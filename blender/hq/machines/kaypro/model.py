"""Kaypro II portable computer (Non-Linear Systems, 1982) with its keyboard, for the station cpm22.

Shown in use as the user's guide of 1982 tells (page 9): the case is tipped back with its front on the
top rear edge of the keyboard, the rear feet on the desk. Sources and sizes: sources.md.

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
from machines.mac128k import rear as mac_rear
import pipeline as pl

from machines import paint
from machines.kaypro import (
    art as kaypro_art, case as kaypro_case, keys as kaypro_keys, live as kaypro_live, rear as kaypro_rear
)
from machines.kaypro.open import open_art, open_kit  # noqa: F401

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
        "smooth": pl.material("smooth", "#1d1e20", 0.4),
        "case": pl.material("case", "#a2a6a6", 0.6, normal=0.55, **g),
        "blue": pl.material("blue", "#1e66a4", 0.5, normal=0.3, **g),
        "panel": pl.material("panel", "#202124", 0.62, normal=0.8, **g),
        "sheet": pl.material("sheet", "#292a2c", 0.8),
        "ramp": pl.material("ramp", "#2d2e31", 0.62, normal=0.8, **g),
        "tubeback": pl.material("tubeback", "#141517", 0.8),
        "latch": pl.material("latch", "#1d1e20", 0.55, normal=0.5, **g),
        "alu": pl.material("alu", "#dddbd4", 0.38, 0.7, grain=f"{a}/brush", normal=0.25, speck=f"{a}/kay_brush.png"),
        "edge": pl.material("edge", "#d2d0c9", 0.4, 0.7),
        "steel": pl.material("steel", "#c4c2ba", 0.3, 0.9),
        "key": pl.material("key", "#ffffff", 0.45, tex=f"{a}/kay_keys.png", normal=0.7, **g),
        "decal": pl.material("decal", "#ffffff", 0.55, tex=f"{a}/kay_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/kay_plates.png"),
        "screen": pl.material("screen", "#2b352d", 0.12),
        "tube": pl.material("tube", "#2b352d", 0.12),
    }
    m["void"] = pl.material("void", "#030303", 1.0)
    for n, v in (("void", 0.0), ("panel", 0.14), ("ramp", 0.14), ("sheet", 0.1), ("tubeback", 0.1)):  # black depth and dull black paint: hardly a reflection
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = v
    # the grain texture overrides the roughness value: the drive fronts and the bezel are duller than it gives
    for n in ("panel", "ramp"):
        nt = m[n].node_tree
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
    jx, jz = kaypro_rear.J3
    out += tip(plug(m, arts, jx, jz, kaypro_rear.FACE + 0.6))
    e = kaypro_rear.FACE + 5.0
    side, r, c = -kaypro_case.W / 2 - 26.0, 6.6, c - 2.4
    a, b = (side, TRAY + 40, 8.8), (side + 4, DESK + 34, 8.8)
    out += mac_rear.flat_cord("cord", [(kx, TRAY + 10.0, c), (kx, TRAY + 14, c), (kx - 10, TRAY + 21, c - 10), (kx - 40, TRAY + 24, 10), (-190, TRAY + 26, 4),
                                       (side + 14, TRAY + 24, 4), (a[0] + r, a[1] - 8, 6), (a[0] + r, a[1], a[2])], m["cable"])  # fmt: skip
    out.append(apple.coil("coil", [a, (side - 5, TRAY + 120, 8.8), (side - 3, TRAY + 220, 8.8), b], r, 1.7, 46, m["cable"], 5, 10))
    way = [(jx, e, jz - 2.4), (jx - 1, e + 12, jz - 5), (jx - 26, e + 18, jz - 30), (jx - 90, e + 16, jz - 22), (-148, 11.5, 178.0), (-178, 10.5, 187.4),
           (-212, 11.0, 187.2), (-234, 13, 168), (-248, 14, 122), (-252, 16, 60)]  # fmt: skip  # hung over the leg of the upper peg, as on 257618007105/17
    out += mac_rear.flat_cord("cord", [(b[0] + r, b[1], b[2]), (b[0] + r, b[1] + 8, 10), *(spot(*q) for q in reversed(way))], m["cable"])  # fmt: skip
    grey, end = kaypro_rear.mains_plug(m)
    out += tip(grey)
    x, y, z = spot(*end)
    out.append(geo.tube("mains", [(x - 3, y, z), (x + 8, y, z - 1), (x + 34, y + 6, z - 12), (x + 62, y + 24, 8), (x + 70, y + 60, 4.4), (x + 40, y + 104, 4.4),
                                  (x - 20, y + 128, 4.4), (x - 60, y + 160, 4.4)], 4.1, m["cordgrey"], 10, 5))  # fmt: skip
    return out


def far_cords(m, mat):
    """The cords of the far version, coarse, and what is baked onto them. They run 14 mm or more clear of the panels:
    nearer than that the bake would draw them on the panel as well."""
    kx, c = kaypro_keys.JACK[0], kaypro_keys.JACK[1] + kaypro_keys.FOOT
    jx, jz = kaypro_rear.J3
    side, e = -kaypro_case.W / 2 - 26.0, kaypro_rear.FACE
    a, b = (side, TRAY + 40, 8.8), (side + 4, DESK + 34, 8.8)
    mid = ((side - 5, TRAY + 120, 8.8), (side - 3, TRAY + 220, 8.8))
    way = [(jx, e, jz), (jx - 2, e + 19, jz - 6), (jx - 30, e + 20, jz - 30), (jx - 90, e + 19, jz - 22), (-176, e + 19, 187), (-232, e + 19, 172), (-252, e + 18, 60)]
    grey, end = kaypro_rear.mains_plug(m)
    x, y, z = spot(*end)
    runs = [([(kx, TRAY + 3, c), (kx - 4, TRAY + 20, c - 8), (kx - 40, TRAY + 24, 8), (side + 14, TRAY + 26, 6), a], 2.6, "p_cable", 4, 2),
            ([*(spot(*q) for q in way), b], 2.6, "p_cable", 4, 2),
            ([(x - 24, y + 9, z), (x + 8, y + 9, z - 1), (x + 34, y + 11, z - 12), (x + 62, y + 24, 8), (x + 70, y + 60, 4.4), (x + 40, y + 104, 4.4), (x - 60, y + 160, 4.4)], 4.3, "p_grey", 5, 2)]  # fmt: skip
    low = [geo.tube("f", p, r, mat, n, per) for p, r, _, n, per in runs] + [geo.tube("f", [a, *mid, b], 7.4, mat, 6, 2)]
    high = [geo.tube("f", p, r, m[k], n, per) for p, r, k, n, per in runs]
    high += [*tip(grey[:1]), apple.coil("coil", [a, *mid, b], 6.6, 1.9, 46, m["p_cable"], 6, 10), *tip(kaypro_case.far_paint(m))]
    return low, high


def dim_metal(k):
    """The far bake makes plain paint of the brushed plate; k times its colour looks as light as the metal does."""
    import bpy

    for m in bpy.data.materials:
        if m.name.split(".")[-1] not in ("alu", "edge") or not m.use_nodes:
            continue
        nt = m.node_tree
        base = nt.nodes["Principled BSDF"].inputs["Base Color"]
        if not base.links:
            base.default_value = (*(q * k for q in base.default_value[:3]), 1)
            continue
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type, mix.blend_type = "RGBA", "MULTIPLY"
        mix.inputs["Factor"].default_value = 1
        src = base.links[0].from_socket
        nt.links.new(src, mix.inputs["A"])
        mix.inputs["B"].default_value = (k, k, k, 1)
        nt.links.new(mix.outputs["Result"], base)


def plain_mouth(far):
    """Floor and walls of the hood's mouth: the bake looks at them from inside the bezel and finds black, so they take the
    paint of the middle of the hood's top."""
    me = far.data
    lay = me.uv_layers["ao"].data

    def case(v):
        y, z = v.co.y - DESK, v.co.z - SOLE
        return abs(v.co.x), y * COS - z * SIN, y * SIN + z * COS

    top = max((p for p in me.polygons if p.normal.z > 0.9), key=lambda p: p.area)
    tone = [sum(lay[i].uv[k] for i in top.loop_indices) / len(top.loop_indices) for k in (0, 1)]
    wall = kaypro_case.W / 2 - 1.5
    for p in me.polygons:
        at = [case(me.vertices[i]) for i in p.vertices]
        if all(y < kaypro_case.PANEL + 1 for _, y, _ in at) and (all(abs(x - wall) < 0.1 for x, _, _ in at) or all(abs(z - kaypro_case.SILL) < 0.1 for _, _, z in at)):
            for i in p.loop_indices:
                lay[i].uv = tone


def far_bake(high):
    """Swap the real cords for the ones the far version has, and let its material be as dull as the machine's paint."""
    import bpy
    import numpy as np

    ob = bpy.data.objects["cables"]
    ob.data = geo.join(high, "far_high").data
    plain = pl.bake_far

    def bake(highs, far, art_dir, size=1024):
        far = plain(highs, far, art_dir, size)
        plain_mouth(far)
        nt = far.data.materials[0].node_tree
        nt.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.07
        # the same colour x shade again, with the sampling grain taken out of the shade
        paint, shade = (pl.fill_misses(pl.pixels(bpy.data.images[n])) for n in ("far_DIFFUSE", "far_AO"))
        soft = sum(np.roll(shade, (i, j), (0, 1)) for i in range(-2, 3) for j in range(-2, 3)) / 25
        paint[..., :3] *= 0.35 + 0.65 * pl.even_out(soft)[..., :3]
        img = bpy.data.images["far_color"]
        img.pixels.foreach_set(paint.astype("f4").ravel())
        img.save()
        return far

    pl.bake_far = bake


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
    body.append(kaypro_live.core(m))
    tip([*hood, *body, glass])
    tray, keys = kaypro_keys.keyboard(m, arts)
    for ob in tray + keys:
        geo.move(ob, (0, TRAY, 0))
    cords = cables(m, arts)
    for g in (hood, body, tray, keys, cords):
        commodore.swatch(g, arts["swatch"], m["plate"])

    def far():
        k = m["case"]
        for n, c in (("dark", "#020202"), ("ramp", "#38393b"), ("front", "#28292b"), ("sheet", "#292a2c"), ("print", "#5c5c59"), ("cable", "#1d1e20"), ("grey", "#9a9d9f")):
            m["p_" + n] = pl.material("p_" + n, c)
        low, high = far_cords(m, k)
        far_bake(high)
        dim_metal(0.78)
        return low + tip(kaypro_case.far(k) + kaypro_rear.far(k)) + [geo.move(o, (0, TRAY, 0)) for o in kaypro_keys.far(k)]

    f, t = kaypro_keys.FOOT, TRAY
    return {
        "groups": {"system": body, "keyboard": tray, "cables": cords},
        "panels": {
            "panel_hood": {"of": "system", "parts": hood, "pivot": spot(0, 0, 0), "move": (0, 300 * SIN, 300 * COS), "order": 1},
            "panel_keyplate": {"of": "keyboard", "parts": keys, "pivot": (0, t, f + 62), "move": (0, 0, 90), "order": 2},
        },
        "controls": kaypro_live.controls(body, keys, spot, kaypro_case.PANEL - 2.5),
        "bays": {"front": bay(-284, -206), "middle": bay(-206, -130), "rear": bay(-130, -66),
                 "keyboard": ((-222, t - 90, f + 2), (222, t - 16, f + 28))},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "far_size": 2048,
        "far_cables": True,
        "under": 75,  # the tipped case has its underside from 11 to 70 mm above the desk
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
