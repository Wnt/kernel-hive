"""PalmPilot Professional (1997, the 3Com version) for the station palmos, standing in its HotSync cradle with the serial cable and
its DE-9 plug lying on the desk. All sizes and their sources, part by part: palm.sources.md.

The picture: the station streams 160 x 220 dots. The LCD is the upper 160 x 160; the 60 rows below are the pen's strip, which carries no
picture on the real machine either. The object `screen` therefore covers all 160 x 220 dots at the real pitch (0..1 UVs, so a pen position
is a UV), and the silkscreened Graffiti strip is an opaque print 0.05 mm in front of the lower rows.

How it comes apart (group "system"):
  panel_stylus   straight up out of its channel in the right rear corner, 108 mm along the lean of the cradle.
  panel_battery  the battery cover on the back: slides out to the left (as one faces the screen), 62 mm.
The compartment of the two AAA cells is bay "system". It faces the cradle's plate: hide the group "cables" (cradle and cable) to look into it.
"""

import math

import panels
import pipeline as pl
from commodore import swatch
from machines import paint, place
from machines import palm_art as prints
from commodore_live import named
from machines import palm_cradle as dock
from machines import palm_unit as unit

AT = (-22.0, -52.0, 0.0)
PRESS = 0.6  # millimetres that a key goes in


def art(a):
    return prints.artwork(a)


def finer(mat, scale):
    """The shared grain tile at a smaller scale: a case this small has a finer texture than a desktop's."""
    nt = mat.node_tree
    for t in [n for n in nt.nodes if n.type == "TEX_IMAGE"]:
        link = t.inputs[0].links[0]
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = (scale,) * 3
        nt.links.new(link.from_socket, mp.inputs["Vector"])
        nt.links.new(mp.outputs[0], t.inputs[0])
    return mat


def materials(a):
    g = {"grain": a}
    decals = f"{a}/palm_decals.png"
    return {n: pl.material(n, c, 0.5) for n, c in prints.SWATCH.items()} | {
        "case": finer(pl.material("case", "#54575d", 0.5, normal=0.28, **g), 2.8),
        "cradle": finer(pl.material("cradle", "#41464c", 0.55, normal=0.32, **g), 2.6),
        "button": pl.material("button", "#2c2d30", 0.42),
        "cable": pl.material("cable", "#4a4c52", 0.55, normal=0.2, **g),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=decals, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=decals),
        "glossy": pl.material("glossy", "#ffffff", 0.26, tex=decals),
        "steel": pl.material("steel", "#b9b9b4", 0.42, 1.0),
        "screen": pl.material("screen", "#30342a", 0.26),
        "tube": pl.material("tube", "#969a8a", 0.26),
    }


def far(m, arts):
    out = [dock.seat(o) for o in unit.far(m, arts)]
    return place([*out, *dock.far(m), *dock.far_cable(m)], AT)


def bay():
    """The largest upright box inside the leaning compartment."""
    (x0, y0, z0), (x1, y1, z1) = unit.ROOM
    c, s = math.cos(math.radians(dock.TILT)), math.sin(math.radians(dock.TILT))
    y, z = (y0 + y1) / 2 + unit.T, (z0 + z1) / 2 + dock.SEAT
    mid = (y * c + z * s + AT[1], -y * s + z * c + dock.SKIRT + AT[2])
    a = 2.0
    b = ((y1 - y0) / 2 - a * c) / s
    return (x0 + AT[0], mid[0] - a, mid[1] - b), (x1 + AT[0], mid[0] + a, mid[1] + b)


def controls(body):
    """The seven keys, each a node of its own under "keys": the parts that `unit.key` has marked, and which way they go down."""
    kit = {}
    for ob in body:
        if name := ob.pop("control", None):
            kit.setdefault(name, []).append(ob)
    t = math.radians(dock.TILT)
    out = {}
    for name, obs in kit.items():
        co = [v.co for o in obs for v in o.data.vertices]
        at = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": "system", "parts": obs, "at": at, "under": "keys", "press": (0, PRESS * math.cos(t), -PRESS * math.sin(t))}
    return out


def build(a, arts):
    m = materials(a)
    glass, face = unit.glass(m, arts)
    base, cover = unit.back(m, arts)
    body = [*unit.front(m, arts), *face, *base]
    pen = unit.stylus(m)
    # the whole compartment, checked before the handheld is tipped back: the bay below is only the upright box that fits in it
    panels.check_bays({"groups": {"system": [*body, *cover, *pen]}, "bays": {"compartment (untilted)": unit.ROOM}})
    for ob in [*body, *cover, *pen, glass]:
        dock.seat(ob)
    # one group for the cradle and its cable. The name matters: build.py leaves "cables" out when it bakes the shading of the
    # others, and the back of the handheld has to look right when the cradle is hidden
    stand = [*dock.cradle(m, arts), *dock.cables(m, arts)]
    for g in (body, cover, pen, stand, [glass]):
        place(g, AT)
    for g in (body, cover, pen, stand):
        swatch(g, arts["swatch"], m["plate"])
    keys = controls(body)
    t = math.radians(dock.TILT)
    sync = named(stand, "sync", "d_sync")
    co = [v.co for o in sync for v in o.data.vertices]
    at = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
    keys["button_hotsync"] = {"of": "cables", "parts": sync, "at": at, "press": (0, 0.8 * math.cos(t), -0.8 * math.sin(t)), "name": "HotSync button"}
    return {
        "controls": keys,
        "groups": {"system": body, "cables": stand},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": lambda: far(m, arts),
        "far_cables": True,
        "far_size": 2048,
        "under": 200,  # the whole back leans over the desk
        "ao_size": {"system": (2048, 2048), "cables": (2048, 2048)},
        "panels": {
            "panel_stylus": {
                "of": "system",
                "parts": pen,
                "pivot": AT,
                "move": (0, 108 * math.sin(t), 108 * math.cos(t)),
                "order": 1,
            },
            "panel_battery": {"of": "system", "parts": cover, "pivot": AT, "move": (-62, 0, 0), "order": 1},
        },
        "bays": {"system": bay()},
    }


from machines.palm_open import open_art, open_kit  # noqa: E402,F401
