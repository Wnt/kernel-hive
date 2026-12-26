"""Cray T3E (1995), liquid cooled, of two cabinets joined by a cable way, as the front pair of "mcurie" at NERSC. Origin on the floor in the
middle of the outline, front -Y: there the first cabinet shows its red control end and the second one, turned round, its module end.
Sizes and sources: crayt3e.sources.md. There is no screen: the machine was run from a workstation over a network.

What opens on the closed model: `door_control_1`, `_2` over the power box with its switch plate, `door_module_1`, `_2` over the modules."""

import commodore as cbm
import geo
import pipeline as pl
from machines import crayt3e_art as prints
from machines import crayt3e_ends as ends
from machines import crayt3e_layout as lay
from machines import crayt3e_shape as shape
from machines import paint, place

WHICH = ("first", "second")


def art(a):
    return prints.artwork(a)


def materials(a):
    m = {
        "paint": pl.material("t3_paint", "#3a413e", 0.46, grain=a, normal=0.5),
        "red": pl.material("t3_red", "#c92a19", 0.44, grain=a, normal=0.5),
        "void": pl.material("t3_void", "#0b0c0c", 0.85),
        "lens": pl.material("t3_lens", "#2a1512", 0.3),
        "lcd": pl.material("t3_lcd", "#3c4a35", 0.2),
        "print": pl.material(
            "t3_print", "#ffffff", 0.5, tex=f"{a}/crayt3e_print.png", shine=f"{a}/crayt3e_print_shine.png"
        ),
        "ink": pl.material("t3_ink", "#ffffff", 0.95, tex=f"{a}/crayt3e_ink.png", blend=True),
    }
    for n, (c, rough, _) in prints.FLAT.items():  # stand-ins: swatch() turns them all into `print`
        m[n[3:]] = pl.material(n, c, rough)
    return m


def lettering(m, rects):
    y = lay.Y(lay.PLATE[4]) - 0.4
    out = []
    for n, (x0, x1, z, h) in lay.WORDS.items():
        a, b = lay.X(x0), lay.X(x1)
        out.append(
            geo.decal("ink", b - a + 8, h + 8, ((a + b) / 2, y, z + h / 2), (1, 0, 0), (0, 0, 1), m["ink"], rects[n])
        )
    return out


def cabinet(m, arts, i):
    """{part: [objects]} of one cabinet in its place in the set."""
    sides = [shape.side(m, w, k) for w in ("right", "left") for k in range(4)]
    box, keys = ends.control_end(m, arts["print"])
    mods, leds = ends.module_end(m, arts["print"])
    out = {
        "covers": [*sides, *shape.roof(m)], "core": shape.core(m), "insides": [*box, *mods],
        "front": shape.front_door(m) + lettering(m, arts["ink"]), "rear": shape.rear_door(m),
        **{"lamp_" + n: obs for n, obs in (keys | leds).items()},
    }  # fmt: skip
    at, turn = lay.world(i)
    for obs in out.values():
        place(obs, at, turn)
    return out


LAMPS = {"remote": ("lamp_remote", "#ff2a1c"), "memory": ("lamp_memory", "#ff2a1c"), "horn": ("lamp_horn", "#ff2a1c"), "display": ("lamp_display", "#7fc866"), "modules": ("lamp_power", "#4dff6a")}  # fmt: skip


def build(a, arts):
    m = materials(a)
    covers, insides, controls = shape.link(m), [], {}
    lamps = {}
    for i in range(lay.COUNT):
        c = cabinet(m, arts, i)
        covers += c["covers"] + c["core"] + c["front"] + c["rear"]
        insides += c["insides"]
        for n in LAMPS:
            lamps.setdefault(n, []).extend(c["lamp_" + n])
        for key, name, at in (
            ("front", "control", (lay.X(57), lay.FRONT_BACK, 1000)),
            ("rear", "module", (0, lay.REAR_BACK, 1000)),
        ):
            deg = -105 if key == "front" else 105
            what = "Door over the power box and switches" if key == "front" else "Door over the modules"
            controls[f"door_{name}_{i + 1}"] = {
                "of": "covers", "parts": c[key], "at": lay.to_world(i, at), "name": f"{what} of the {WHICH[i]} cabinet",
                "open": {"axis": (0, 0, 1), "deg": deg, "time": 1.4},
            }  # fmt: skip
    for n, (node, lit) in LAMPS.items():
        insides += lamps[n]
        controls[node] = {"of": "insides", "parts": lamps[n], "at": (0, 0, 1000), "on": lit}
    for obs in (covers, insides):
        cbm.swatch(obs, arts["print"]["flat"], m["print"])
    return {
        "groups": {"covers": covers, "insides": insides}, "noao": (), "controls": controls, "ground": paint(m["paint"]),
        "far": lambda: far(m), "far_size": 2048, "ao_size": {"covers": (2048, 2048), "insides": (2048, 2048)},
    }  # fmt: skip


def far(m):
    out = shape.link(m, False)
    for i in range(lay.COUNT):
        obs = [*shape.front_door(m, False), *shape.rear_door(m, False), *shape.roof(m, False)]
        obs += [shape.side(m, w, 0, False) for w in ("right", "left")]
        out += place(obs, *lay.world(i))
    return out


def open_art(a):
    from machines import crayt3e_inart

    return crayt3e_inart.artwork(a)


def open_kit(a, arts):
    """The version that comes apart: crayt3e_open.py."""
    from machines import crayt3e_open

    return crayt3e_open.build(a, arts, materials(a))
