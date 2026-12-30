"""IBM 3350 Direct Access Storage: a Model A2 (drives 0 and 1, with the controller) and a Model B2 (drives 2 and 3). A companion of cpu_ibm3033.

Origin on the floor under the middle of the string, front -Y, millimetres. Groups a2 and b2. By hand: lid_0..3 on their rear hinges and
door_front_0..3 on the outer edges of their module. Lamps: lamp_ready_0..3 and lamp_power. Sources: sources.md.
"""

import openable
import pipeline as pl
from machines.dasd_ibm3350 import art as pic
from machines.dasd_ibm3350 import case
from machines.dasd_ibm3350 import rear as back
from machines.dasd_ibm3350 import hda
from machines.dasd_ibm3350 import layout as lay
from machines.dasd_ibm3350 import low
from machines.ibm7094 import kit
from machines import paint


def art(a):
    return pic.artwork(a)


def open_art(a):
    from machines.dasd_ibm3350 import inart as dasd_ibm3350_inart

    return dasd_ibm3350_inart.sheet(a)


def about(name):
    if name == "lamp_power":
        return {"on": "#fff0c4"}
    n = int(name[-1])
    if name.startswith("lamp"):
        return {"on": "#3df0b4", "rides": f"lid_{n}"}
    if name.startswith("lid"):
        return {
            "name": f"Cover of drive {lay.ADDRESS[n]}",
            "at": (lay.middle(n), *lay.HINGE),
            "open": {"axis": (-1, 0, 0), "deg": 94, "time": 1.8},
        }
    right = n % 2
    x = lay.LEFT[n] + (lay.PITCH - 3 if right else 4)
    return {
        "name": f"Front door, {('left', 'right')[right]}, Model {'AB'[n // 2]}2",
        "at": (x, lay.DOOR, 485),
        "open": {"axis": (0, 0, 1), "deg": 88 if right else -88, "time": 1.6},
    }


def materials(a):
    m = kit.flats(pic.FLAT)
    m["print"] = kit.print_material(a, "dasd_ibm3350")
    m["glass"] = pl.material("dasd_ibm3350_glass", "#ffffff", 0.08, tex=f"{a}/dasd_ibm3350_clear.png", blend=True)
    m["pane"] = pl.material("dasd_ibm3350_pane", "#ffffff", 0.08, tex=f"{a}/dasd_ibm3350_clear.png", blend=True)
    m["pane"].use_backface_culling = True
    m["pane"]["far"] = m["glass"]["far"] = (0.004, 0.004, 0.005)  # black from afar
    m["ground"] = pl.material("dasd_ibm3350_ground", pic.FLAT["blue"][0], 0.55)
    return m


def module(m, arts, g):
    """{part: [objects]} of module g, 0 for the A2 and 1 for the B2."""
    p, x0 = m["print"], lay.LEFT[2 * g]
    left, right = 2 * g, 2 * g + 1
    parts = {"frame": case.frame(m, arts, p, x0, f"frame_{g}")}
    name, obs = case.ends(m)[g]
    parts["end"] = obs
    for n in (left, right):
        parts[f"door_{n}"] = case.door(m, arts, p, n, n == 1)
        parts[f"lid_{n}"] = case.lid(m, arts, p, m["pane"], n)
        parts[f"trim_{n}"] = case.trims(arts, p, n)
        parts[f"rear_{n}"] = back.rear(m, arts, p, n)
        parts[f"rear_door_{n}"] = back.rear_door(m, arts, p, n)
        y, z = lay.HDA
        parts[f"hda_{n}"] = hda.build(arts, p, m["glass"], lay.middle(n), y, z, f"hda_{n}")
    if g == 0:
        parts["power"] = case.power_panel(arts, p, 1)
    parts["prefilter"] = low.prefilter(arts, p, left, f"prefilter_{g}")
    parts["dc"] = low.compartment(arts, p, right, f"dc_{g}")
    parts["ac"] = low.ledge(arts, p, right, f"fill_ac_{g}")
    for k, obs in parts.items():
        kit.swatch(obs, arts, m)
        for o in obs:
            o["part"] = k
    return parts


def build(a, arts):
    m = materials(a)
    groups = {}
    for g, name in enumerate(("a2", "b2")):
        groups[name] = [o for obs in module(m, arts, g).values() for o in obs]
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(m), "far_size": 1024,
        "ao_size": {g: (2048, 2048) for g in groups}, "under": 70,
    }  # fmt: skip


def far(m):
    for name in ("a2", "b2"):
        kit.dull(f"{name}.dasd_ibm3350_print")
    return back.far(m, m["ground"])


def open_kit(a, arts):
    from machines.dasd_ibm3350 import open as dasd_ibm3350_open

    return dasd_ibm3350_open.kit(a, arts, openable.closed(build(a, arts), "a2", "b2"))
