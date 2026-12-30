"""DEC GT40 graphic display terminal, 1972: PDP-11/05 with the VT11 display processor and "VT40" console,
VR14-LC monitor (12-inch tube), 375 light pen, LK40 keyboard.

Desk frame: origin at the desk-top centre, front -Y, millimetres. Sizes and sources: sources.md.
MEASURED (EK-GT40-OP-002, page 8): display 317.5 x 501.65 x 565.2, processor 133.4 x 501.65 x 590.6,
keyboard 76.2 x 422.3 x 168.3 mm (height x width x depth).

How the processor comes apart (the display stays where it is; the sides are off in the photo of the GT41's
card cage, the console screws to the front of the chassis on sheets 1 and 2 of the 11/05 assembly):
  1. panel_right: side panel with its rails and skirt, pulled out sideways 110 mm, then 210 back and 30 up,
                  clear of the keyboard and its cord.
  2. panel_left:  the same on the other side, straight out, 160 mm.
  3. panel_pen, panel_pencord: light pen with its coiled cord and plug, straight forward, 260 mm.
  4. panel_console: the KY11-JC console with its switches, straight forward, 180 mm.
Distances are ours. Bay: the whole chassis between floor, roof, front and rear plate.
"""

import openable
import pipeline as pl
from machines import paint, place
from machines.bbc import slim as bbc_slim
from machines.gt40 import (
    art as gt40_art, cpu as gt40_cpu, desk as gt40_desk, display as gt40_display, inside_art as gt40_inside_art,
    open as gt40_open
)
from machines.gt40 import live

AT = (-150.0, -190.0, 0.0)


def art(a):
    return gt40_art.artwork(a)


def open_art(a):
    return gt40_inside_art.open_art(a)


def open_kit(a, arts):
    """The terminal; the keyboard opens as a unit of its own (keyboard.py)."""
    kit = gt40_open.terminal(a, arts, openable.closed(build(a, arts), "display", "system", "cables"), AT, materials)
    bbc_slim.sheet(kit["parts"], "gt40_flat", a)  # only its plain colours are read
    return kit


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#e2dccb", 0.55, normal=0.35, **g),
        "mask": pl.material("mask", "#17181c", 0.52, normal=0.3, **g),
        "black": pl.material("black", "#232324", 0.55, normal=0.6, **g),
        "panel": pl.material("panel", "#08090b", 0.6),
        "window": pl.material("window", "#280d0a", 0.45),
        "kgrey": pl.material("kgrey", "#454645", 0.6, normal=0.7, **g),
        "alu": pl.material("alu", "#cbcac3", 0.45, 0.25),
        "steel": pl.material("steel", "#cfccc2", 0.3, 0.9),
        "key": pl.material("key", "#ffffff", 0.36, tex=f"{a}/gt40_keys.png"),
        "flat": pl.material("flat", "#ffffff", 0.45, tex=f"{a}/gt40_flat.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/gt40_decals.png", blend=True),
        "screen": pl.material("screen", "#2c3127", 0.12),
        "tube": pl.material("tube", "#2c3127", 0.13),
    }
    for n, level in (("panel", 0.2), ("decal", 0.15), ("window", 0.15), ("mask", 0.35)):  # matt inks and mouldings: no grey haze on black
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = level
    for n, c in gt40_art.SWATCH.items():
        m[n] = pl.material(n, "#{:02x}{:02x}{:02x}".format(*c), 0.45)
    return m


def shift(box):
    return tuple(tuple(p + q for p, q in zip(c, AT, strict=True)) for c in box)


def build(a, arts):
    import commodore

    m = materials(a)
    glass, edge = gt40_display.tube(m)
    display = [*gt40_display.cover(m), *gt40_display.plinth(m), *gt40_display.mask(m), edge, *gt40_display.controls(m, arts), *gt40_display.rear(m, arts)]
    system = [*gt40_cpu.cabinet(m), *gt40_cpu.chassis(m, arts)]
    console, left, right = gt40_cpu.console(m, arts), gt40_cpu.side(m, -1), gt40_cpu.side(m, 1)
    keys = place(gt40_desk.keyboard(m, arts), gt40_desk.KPOS, gt40_desk.KTURN)
    cords, pen, lead = gt40_desk.backs(m, arts), gt40_display.pen(m), gt40_desk.pen_cord(m)
    for g in (display, system, console, left, right, keys, cords, pen, lead):
        place(g, AT)
        commodore.swatch(g, arts["swatch"], m["flat"])
    place([glass], AT)

    def far():
        kbd = place(gt40_desk.far(m), gt40_desk.KPOS, gt40_desk.KTURN)
        return place([*gt40_display.far(m), *gt40_cpu.far(m), *kbd], AT)

    x, y, _ = AT
    return {
        "groups": {"display": display, "system": system, "keyboard": keys, "cables": cords},
        "panels": {
            "panel_right": {"of": "system", "parts": right, "pivot": (x + 250, y + 260, 84), "move": (110, 210, 30), "order": 1},
            "panel_left": {"of": "system", "parts": left, "pivot": (x - 250, y + 260, 84), "move": (-160, 0, 0), "order": 2},
            "panel_console": {"of": "system", "parts": console, "pivot": (x, y, 88), "move": (0, -180, 0), "order": 4},
            # the pen with its plug and cord leaves before the console
            "panel_pen": {"of": "display", "parts": pen, "pivot": (x + 152, y, 290), "move": (0, -260, 0), "order": 3},
            "panel_pencord": {"of": "cables", "parts": lead, "pivot": (x + 152, y, 100), "move": (0, -260, 0), "order": 3},
        },
        "controls": live.controls(display, console),
        "bays": {"system": shift(gt40_cpu.BAY)},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "far_size": 2048,
        "ao_size": {"display": (2048, 2048), "system": (2048, 2048), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
    }
