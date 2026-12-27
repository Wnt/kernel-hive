"""Consul 254 (Zbrojovka Brno, about 1970): electric typewriter of a computer console, keyboard and printing part without a link between them.

Origin on the table under the middle of the footprint, front -Y, millimetres. Sizes: consul254_layout.py, sources: consul254.sources.md.

How it opens: the hood over the types tips forward about the seam above the keys (lid_hood) and comes off upwards; the bail swings up
about its arms (lever_bail); the carriage slides out to the left; the keyboard lifts out of the case.
The node `paper` is one sheet, 210 mm wide; consul254.json gives the typed line as `paper_out`.
"""

import openable
import pipeline as pl
from machines import consul254_art, paint
from machines import consul254_case as case
from machines import consul254_keys as kbd
from machines import consul254_layout as lay
from machines import consul254_mech as mech


def art(a):
    return consul254_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "blue": pl.material("blue", "#3f6b85", 0.38, normal=0.4, **g),  # stronger grain draws waves on the hood when seen from a metre
        "key": pl.material("key", "#74736e", 0.42, normal=0.3, **g),
        "plate": pl.material("plate", "#9c9a94", 0.45, 0.25, normal=0.1, **g),
        "black": pl.material("black", "#19191a", 0.45),
        "dark": pl.material("dark", "#0d0d0e", 0.8),
        "bright": pl.material("bright", "#c9cac6", 0.22, 0.95),
        "flat": pl.material("flat", "#ffffff", 0.42, 0.35, tex=f"{a}/c254_flat.png"),
        "keys": pl.material("keys", "#ffffff", 0.42, tex=f"{a}/c254_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/c254_decals.png", blend=True),
        "paper": pl.material("paper", "#f4f2ea", 0.85),
        "clear": pl.material("clear", "#cfd6d2", 0.12),
    }
    m |= {"inner": m["dark"], "felt": m["dark"], "metal": m["dark"], "grey": m["key"], "steel": m["bright"], "rubber": m["black"], "lead": m["black"]}
    c = m["clear"]
    c.node_tree.nodes["Principled BSDF"].inputs["Alpha"].default_value = 0.22
    c.blend_method = "BLEND"
    c["print"] = 1
    return m


def far(m):
    import geo

    def go():
        out = [case.taper(geo.prism("f", lay.SIDE, "x", -170, 170, m["blue"])), case._block("f", 0, m["blue"])]
        a, b = lay.COVER
        out += [geo.prism("f", lay.COVER_SIDE, "x", s * a, s * b, m["blue"]) for s in (-1, 1)]
        out.append(geo.prism("f", lay.TABLE_SIDE, "x", -a, a, m["blue"]))
        y, z, r = lay.PLATEN
        out.append(geo.cylinder("f", r, -a, a, "x", m["rubber"], (y, z), 14))
        out += [geo.cylinder("f", lay.KNOB[1], s * b, s * lay.KNOB[0], "x", m["key"], (y, z), 12) for s in (-1, 1)]
        out.append(geo.box("f", (322, 2, 8), (0, 42, 167), m["bright"], 0))
        out.append(geo.box("f", (112, 24, 13), (0, lay.FRONT - 6, 9), m["key"], 0))
        rows = [geo.box("f", (276 - 10 * abs(i - 1.5), 13, 8), (0, -lay.kw(p), 0), m["key"], 0) for i, p in enumerate((231, 286, 343, 397, 452))]
        return out + kbd.onto(rows)

    return go


def build(a, arts):
    m = materials(a)
    hood, bail = case.hood(m, arts), mech.bail(m, arts)
    small, release = mech.levers(m, arts)
    holder, buttons = kbd.front_buttons(m)
    mains = kbd.power(m)
    keyboard = [*kbd.plate(m), *kbd.board(m, arts), *mains]
    frame = [*case.body(m), *case.front_levers(m, arts), *holder, *buttons, *case.rear(m, arts)]
    carriage = [*mech.platen(m, arts), *case.covers(m, arts), *case.wire(m), *small]
    (y0, z0), py, pz = lay.HOOD_FRONT[0], *mech.PIVOT
    controls = {
        "lid_hood": {"of": "machine_body", "parts": hood, "at": (0, y0, z0), "name": "Hood over the types", "open": {"axis": (1, 0, 0), "deg": 88, "time": 0.9}},
        "lever_bail": {"of": "carriage", "parts": bail, "at": (0, py, pz), "name": "Paper bail", "open": {"axis": (1, 0, 0), "deg": -42, "time": 0.4}},
        "lever_release": {"of": "carriage", "parts": release, "at": (200, 106, 199), "name": "Paper release", "open": {"axis": (1, 0, 0), "deg": -16, "time": 0.3}},
        "button_power": {"of": "keyboard", "parts": mains, "at": (lay.kx(88), -90, 95), "press": (0, 0.4, -1.8)},
    }
    return {
        "groups": {"machine_body": [*frame, *hood, *mech.bars(m, arts), *mech.ribbon(m, arts)], "keyboard": keyboard, "carriage": [*carriage, *bail, *release], "cables": case.cables(m, arts)},
        "controls": controls, "glass": mech.paper(m), "ground": paint(m["blue"]), "far": far(m),
        "ao_size": {"machine_body": (2048, 2048), "keyboard": (1024, 1024), "carriage": (1024, 1024), "cables": (512, 512)}, "far_size": 2048,
    }  # fmt: skip


def closed(a, arts):
    kit = build(a, arts)
    page = kit.pop("glass")
    kit["groups"]["paper"] = [page]
    return openable.closed(kit, "machine_body", "keyboard", "carriage", "paper", "cables")


from machines.consul254_open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "closed", "open_art", "open_kit"]
