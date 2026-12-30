"""Main frames of the IBM 7094: the 7606 Multiplexor at the left and the 7110 Instruction Processing Unit at its right, bolted together as they
stand behind the console in the photo that the set follows. A companion of ibm7094.

Origin on the floor under the middle of the pair, front -Y, millimetres. Groups frame_1 (7606) and frame_2 (7110). The logic gates slide out by
hand in pairs, 34 in, on their own casters: tray_multiplexor_left, _right, tray_processor_left, _right. Sources: sources.md.
"""

import openable
import pipeline as pl
from machines.cpu_ibm7094 import art as pic
from machines.cpu_ibm7094 import case
from machines.ibm7094 import kit
from machines import paint

UNITS = (("frame_1", "7606", "multiplexor", -case.W - 1), ("frame_2", "7110", "processor", case.W + 1))
TITLE = {"multiplexor": "7606", "processor": "7110"}


def art(a):
    return pic.artwork(a)


def open_art(a):
    from machines.cpu_ibm7094 import rear as cpu_ibm7094_rear

    return cpu_ibm7094_rear.sheet(a)


def about(name):
    if name.startswith("lamp_"):
        return {"on": kit.LIT, "rides": f"tray_{name[5:].split('_')[0]}_left"}
    _, unit, side = name.split("_")
    return {
        "name": f"{side.capitalize()} pair of logic gates, {TITLE[unit]}",
        "open": {"move": (0, -case.SLIDE, 0), "time": 2.4},
    }


def materials(a):
    m = kit.flats(pic.FLAT)
    m["print"] = kit.print_material(a, "cpu_ibm7094")
    m["legend"] = pl.material("cpu_ibm7094_legend", "#ffffff", 0.6, tex=f"{a}/cpu_ibm7094_legend.png", blend=True)
    m["ground"] = pl.material("cpu_ibm7094_ground", pic.FLAT["dark"][0], 0.6)
    return m


def pieces(a, arts):
    m = materials(a)
    p = m["print"]
    out = {}
    for group, number, word, cx in UNITS:
        parts = case.shell(m, arts, p, cx, right=group == "frame_2", left=group == "frame_1")
        parts["tail"] = case.tail(m, arts, p, cx)
        parts["rear"] = case.rear_covers(m, cx)
        for i, g in enumerate(case.GATES):
            obs = case.gate(m, arts, p, cx, i, number)
            for o in obs:
                if "control" not in o:
                    kit.mark(o, f"tray_{word}_{'left' if i < 2 else 'right'}")
            parts[f"gate_{g}"] = obs
        for n, obs in parts.items():
            kit.swatch(obs, arts, m)
            for o in obs:
                o["part"] = n
        out[group] = parts
    return out, m


def build(a, arts):
    parts, m = pieces(a, arts)
    groups = {g: [o for obs in d.values() for o in obs] for g, d in parts.items()}
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(m), "far_size": 1024,
        "ao_size": {"frame_1": (2048, 2048), "frame_2": (2048, 2048)}, "under": 80,
    }  # fmt: skip


def far(m):
    kit.dull("cpu_ibm7094_print")
    return case.far(m, m["ground"])


def open_kit(a, arts):
    from machines.cpu_ibm7094 import open as cpu_ibm7094_open

    return cpu_ibm7094_open.kit(a, arts, openable.closed(build(a, arts), "frame_2"))
