"""АЦПУ-128 (ACPU-128), Soviet drum line printer with 128 characters a line, as the АЦПУ-128-3М in the store of the Polytechnic Museum in Moscow.

Origin on the floor under the middle of the cabinet, front -Y, millimetres. Sizes: layout.py, sources: sources.md.

How it opens: lid_print goes straight up on two rods; flap_tractor_l and _r fold outwards off the edges of the paper. The lower door comes off
forwards with the basket. The node `paper` hangs from the slot under the lid into the basket. **Its top edge (glTF v = 0) is at the slot**, as the
listing in the photo hangs: a page drawn upright on it reads from the front.
"""

import pipeline as pl
from machines import paint
from machines.acpu128 import art as acpu128_art
from machines.acpu128 import case
from machines.acpu128 import layout as lay
from machines.acpu128 import mech


def art(a):
    return acpu128_art.artwork(a)


def materials(a):
    g = {"grain": a}
    sheet = f"{a}/ac_flat.png"
    return {
        "grey": pl.material("grey", "#818d8a", 0.5, normal=0.5, **g),
        "coarse": pl.material("coarse", "#8b9795", 0.5, normal=2.0, **g),
        "black": pl.material("black", "#17181a", 0.42),
        "dark": pl.material("dark", "#0e0f10", 0.8),
        "red": pl.material("red", "#b8231d", 0.4),
        "steel": pl.material("steel", "#b4b5b1", 0.33, 0.9),
        "goldrod": pl.material("goldrod", "#a99d62", 0.4, 0.5),
        "badge": pl.material("badge", "#dcb45a", 0.35, 0.3),
        "flat": pl.material("flat", "#ffffff", 0.45, 0.3, tex=sheet),
        "sheet": pl.material("sheet", "#ffffff", 0.85, tex=sheet),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/ac_decals.png", blend=True),
        "paper": pl.material("paper", "#f4f1e6", 0.85),
        "lens_red": pl.material("lens_red", "#5e0f10", 0.2),
        "lens_green": pl.material("lens_green", "#143a26", 0.2),
    }


def far(m):
    import geo

    def go():
        out = [geo.box("f", (lay.W - 4, lay.D - 16, lay.DECK - 62), (0, 7, 62), m["grey"], 0), geo.box("f", (lay.W - 40, lay.D - 70, 62), (0, 10, 0), m["dark"], 0)]
        out += [geo.prism("f", case.profile(), "x", a, b, m["grey"]) for a, b in (lay.LEFT, lay.RIGHT)]
        out.append(geo.prism("f", case.profile(1), "x", lay.LEFT[1], lay.RIGHT[0], m["grey"]))
        (y0, z0), (y1, z1) = lay.STACK
        a, b = mech.P0, mech.P1
        out.append(geo.prism("f", [(y0, z0), (y1, z1), (y1, z1 - 34), (y0, z0 - 34)], "x", a, b, m["sheet"]))
        for x in (a - 22, b + 22):
            out.append(geo.box("f", (11, 11, 390), (x, lay.FRONT - 9, 320), m["goldrod"], 0))
            out.append(geo.prism("f", [(y0, z0 - 32), (y0, z0 - 42), (y1 - 14, z1 - 48), (y1 - 14, z1 - 36)], "x", x - 5, x + 5, m["goldrod"]))
        out.append(geo.pipe("f", [(a - 22, z1 - 40), (a - 22, z1 + 38), (a + 128, z1 + 78), (b - 128, z1 + 78), (b + 22, z1 + 38), (b + 22, z1 - 40)], 6, y1 - 14, m["goldrod"], 4))
        x, w, h = lay.PLATE
        y, z = lay.face(lay.PLATE_UP - 9, 0)
        out.append(geo.move(geo.box("f", (150, 10, 38), (0, 0, -19), m["black"], 0), (x, y - 3, z), (-lay.lean(), 0, 0)))
        return out

    return go


def build(a, arts):
    m = materials(a)
    cover, (left, right) = case.lid(m), mech.flaps(m)
    lamps, keys, rims = case.panel(m, arts)
    cabinet = [*case.lower(m), *case.left_box(m), *case.right_box(m, arts), *case.rear(m), *rims, *cover, *lamps, *keys]
    unit = [*mech.side_plates(m), *mech.cover(m), *mech.rolls(m, arts), *mech.drum(m, arts), *mech.hammers(m, arts), *mech.bar(m, arts), *mech.feed(m, arts), *mech.inner_paper(m, arts), *mech.left_drive(m, arts), *mech.right_wiring(m, arts), left, right]
    front = [*case.door(m, arts), *mech.basket(m, arts)]

    def on_plate(x, v):
        cx, w, h = lay.PLATE
        return (cx - w / 2 + x, *lay.face(lay.PLATE_UP + h / 2 - v, 1.0))

    y, z = lay.face(0, -3.4)
    push = (0, y - lay.face(0)[0], z - lay.face(0)[1])
    controls = {
        "lid_print": {"of": "cabinet", "parts": cover, "at": (0, lay.LID_REAR, lay.TOP), "name": "Lid over the print unit", "open": {"move": (0, 0, 400), "time": 1.4}},
        "flap_tractor_l": {"of": "print_unit", "parts": [left], "at": (mech.P0 - 16, -286, 786), "name": "Left paper flap", "open": {"axis": (0, 0.856, 0.517), "deg": -105, "time": 0.3}, "behind": "lid_print"},
        "flap_tractor_r": {"of": "print_unit", "parts": [right], "at": (mech.P1 + 16, -286, 786), "name": "Right paper flap", "open": {"axis": (0, 0.856, 0.517), "deg": 105, "time": 0.3}, "behind": "lid_print"},
    }
    for n, ob, x, c in zip(("power", "ready", "paper"), lamps, (26, 78, 131), ("#ff3a26", "#38ff7a", "#ff3a26"), strict=True):
        controls["lamp_" + n] = {"of": "cabinet", "parts": [ob], "at": on_plate(x, 20), "on": c}
    for i, (n, ob) in enumerate(zip(("power_on", "power_off", "motor_on", "motor_off", "feed", "mode"), keys, strict=True)):
        controls["button_" + n] = {"of": "cabinet", "parts": [ob], "at": on_plate(20 + 25 * i, 57.5), "press": push}
    return {
        "groups": {"cabinet": cabinet, "print_unit": unit, "front_door": front, "cables": case.cables(m)},
        "controls": controls, "glass": mech.paper(m), "ground": paint(m["grey"]), "far": far(m), "under": 100, "far_size": 2048,
        "ao_size": {"cabinet": (2048, 2048), "print_unit": (1024, 1024), "front_door": (1024, 1024), "cables": (256, 256)},
    }  # fmt: skip


def closed(a, arts):
    """The closed machine's parts for the opened version, and the hinges of its paper flaps."""
    import openable

    kit = build(a, arts)
    hinges = {n: kit["controls"]["flap_tractor_" + n] for n in "lr"}
    kit["groups"]["paper"] = [kit.pop("glass")]
    return openable.closed(kit, *kit["groups"]), hinges


def open_art(a):
    return {}


def open_kit(a, arts):
    from machines.acpu128 import open as acpu128_open

    return acpu128_open.open_kit(a, arts)
