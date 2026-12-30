"""Radio Shack TRS-80 Model III (Tandy, 1980), the 48K version with two built-in 5.25-inch drives, catalogue number 26-1066.

One case holds everything: the picture tube, two Tandon TM100-1 drives, the keyboard, and all sockets on the underside.
Sources and the state of every dimension: sources.md. Origin: middle of the footprint, on the desk.

How the case opens (service manual, "Disassembly"; the inside is in open.py):
  order 1  panel_shell   ten screws from below and one at the rear, then the upper case with tube, frame and name plate lifts
           panel_tube    straight up, 330 mm; the tube and its board travel in it
  order 2  panel_keys    the keyboard with its black moulding, 90 mm up from the pan
"""

import commodore
import geo
import pipeline as pl
from machines import paint
from machines.trs80m3 import art as trs80m3_art, base as trs80m3_base, keys as trs80m3_keys, live as trs80m3_live
from machines.trs80m3 import case as tc

SHIFT = -37.5  # from the case frame onto the middle of the footprint


def art(a):
    return trs80m3_art.artwork(a)


def desk(p):
    """A point, or a list of objects, of the case frame on the desk."""
    if isinstance(p, tuple):
        return (p[0], p[1] + SHIFT, p[2])
    for o in p:
        geo.move(o, (0, SHIFT, 0))
    return p


def materials(a):
    g = {"grain": a}
    m = {
        "case": pl.material("case", "#8b8d8c", 0.42, 0.25, normal=0.08, **g),
        "inner": pl.material("inner", "#777976", 0.6),
        "bezel": pl.material("bezel", "#202123", 0.6, normal=0.9, **g),
        "keybezel": pl.material("keybezel", "#303032", 0.62, normal=0.9, **g),
        "panel": pl.material("panel", "#1b1c1e", 0.62, normal=1.2, **g),
        "ramp": pl.material("ramp", "#232427", 0.62, normal=1.2, **g),
        "sheet": pl.material("sheet", "#292a2c", 0.8),
        "dull": pl.material("dull", "#111113", 0.9),
        "void": pl.material("void", "#030303", 1.0),
        "steel": pl.material("steel", "#c4c2ba", 0.3, 0.9),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/trs_keys.png"),
        "plate": pl.material("plate", "#ffffff", 0.45, tex=f"{a}/trs_plates.png"),
        "decal": pl.material("decal", "#ffffff", 0.55, tex=f"{a}/trs_decals.png", blend=True),
        "screen": pl.material("screen", "#3b4641", 0.1),
        "tube": pl.material("tube", "#3b4641", 0.1),
    }
    for n, v in (("void", 0.0), ("dull", 0.05), ("sheet", 0.1)):
        m[n].node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = v
    for n in ("bezel", "keybezel", "panel", "ramp"):  # the grain map would make the textured black mouldings shine
        nt = m[n].node_tree
        socket = nt.nodes["Principled BSDF"].inputs["Roughness"]
        for link in list(socket.links):
            nt.links.remove(link)
        socket.default_value = 0.7
    for n, c in trs80m3_art.SWATCH.items():
        m[n] = pl.material(n, c, 0.5)
    return m


def core(m):
    """Stand-in for the insides: it keeps daylight out of the vents."""
    v = [(-30, 25, 0), (284, 25, 0), (268, 247, 0), (80, 284, 0), (24, 60, 0)]
    ob = geo.prism("fill_core", tc.outline(v), "x", -212, 212, m["void"])
    geo.cut(ob, [geo.box("s", (110, 60, 80), (-183, 282, 0), None, 0)], m["void"])  # room for the plate of the leads
    return ob


def build(a, arts):
    m = materials(a)
    shell = [*tc.shell(m), *tc.badge(m, arts)]
    front = [*tc.frame(m), tc.tubeback(m)]
    glass, edge = tc.glass(m)
    front.append(edge)
    fronts = trs80m3_live.drives(m)
    base = [
        *trs80m3_base.pan(m),
        *trs80m3_base.fittings(m, arts),
        *trs80m3_base.controls(m),
        *trs80m3_base.sockets(m, arts),
        *trs80m3_base.leads(m, arts),
        core(m),
    ]
    black, caps, extras = trs80m3_keys.keyboard_set(m, arts)
    keys = [tc.ondeck(o) for o in [*black, *caps, *extras]]
    cords = trs80m3_base.cord(m)
    for g in (shell, front, *fronts, base, keys, cords, [glass]):
        desk(g)
        if g[0] is not glass:
            commodore.swatch([o for o in g if not o.name.startswith("tube_edge")], arts["swatch"], m["plate"])
    from machines.trs80m3 import far as trs80m3_far

    f = SHIFT
    return {
        "groups": {"system": [*base, *fronts[0], *fronts[1]], "keyboard": [], "cables": cords},
        "panels": {
            "panel_shell": {"of": "system", "parts": shell, "pivot": (0, 0, 0), "move": (0, 0, 330), "order": 1},
            "panel_tube": {"of": "system", "parts": front, "pivot": (0, 0, 0), "move": (0, 0, 330), "order": 1},
            "panel_keys": {"of": "keyboard", "parts": keys, "pivot": (0, 0, 0), "move": (0, 0, 90), "order": 2},
        },
        "controls": trs80m3_live.controls(fronts, desk),
        "bays": {"rear": ((-200, 90 + f, 22), (200, 252 + f, 235)), "front": ((-203, -150 + f, 22), (203, 90 + f, 36))},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": lambda: trs80m3_far.far(m, desk),
        "far_size": 2048,
        "far_cables": True,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keyboard": (2048, 1024)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip


from machines.trs80m3.open import open_art, open_kit  # noqa: E402, F401
