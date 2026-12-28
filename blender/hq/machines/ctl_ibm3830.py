"""IBM 3830 Storage Control Model 2, the control unit between the channels of the 3033 and its 3350 disks. A companion of cpu_ibm3033.

Origin on the floor under the middle, front -Y, millimetres. One group, ctl. By hand: two front and two rear doors, the cover of the right end,
the covers of the two power boxes behind it, the logic gate with the CE panel, and the window cover of the diskette drive.
Lamps: 32 on the CE panel, 3 on the power sequence box, and the Power On key. Sources: ctl_ibm3830.sources.md.
"""

import openable
import pipeline as pl
from machines import ctl_ibm3830_art as pic
from machines import ctl_ibm3830_case as case
from machines import ctl_ibm3830_front as front
from machines import ctl_ibm3830_gate as gate
from machines import ctl_ibm3830_side as side
from machines import ibm7094_kit as kit
from machines import paint
from machines.ctl_ibm3830_layout import BOX, CE_LAMPS, MPL, MPL_Y, Kit

NAME = "ctl_ibm3830"
WARM = "#ffd79a"  # incandescent lamp behind a clear lens
LID_AT = ((MPL[0] + MPL[1]) / 2, MPL_Y + 4, MPL[2] + 1)
BOX_AT = (BOX[1] + 4, BOX[3] - 2, 0)
PARTS = {
    "door_end_right": {"name": "Cover of the right end", "at": case.pivot("door_end_right"), "open": {"axis": (0, 0, 1), "deg": 90, "time": 1.6}},
    "door_sequence": {"name": "Cover of the power sequence box", "at": BOX_AT, "open": {"axis": (0, 0, 1), "deg": 88, "time": 1.2}, "behind": "door_end_right"},
    "door_control": {"name": "Cover of the power control box", "at": BOX_AT, "open": {"axis": (0, 0, 1), "deg": 88, "time": 1.2}, "behind": "door_end_right"},
    "door_gate": {"name": "Logic gate with the CE panel", "at": gate.PIVOT, "open": {"axis": (0, 0, 1), "deg": -90, "time": 2.0}, "behind": "door_rear_right"},
    "lid_mpl": {"name": "Cover of the diskette drive", "at": LID_AT, "open": {"axis": (1, 0, 0), "deg": -30, "time": 0.8}, "behind": "door_rear_left"},
}  # fmt: skip


def art(a):
    pic.clear(a)
    return pic.sheet(a)


def open_art(a):
    from machines import ctl_ibm3830_open_art

    return ctl_ibm3830_open_art.sheet(a)


def about(name):
    if name.startswith("lamp_"):
        return {"on": WARM, **({"rides": "door_gate"} if name[5:] in CE_LAMPS else {})}
    if name in PARTS:
        return dict(PARTS[name])
    _, _, deg, title = case.DOORS[name]
    d = {"name": title, "at": case.pivot(name), "open": {"axis": (0, 0, 1), "deg": deg, "time": 1.6}}
    if name == "door_rear_right":  # the gate swings past the edge of the other door
        d["behind"] = "door_rear_left"
    return d


def materials(a):
    m = kit.flats(pic.FLAT)
    m["print"] = kit.print_material(a, NAME)
    m["clear"] = pl.material(f"{NAME}_clear", "#ffffff", 0.08, tex=f"{a}/{NAME}_clear.png", blend=True)
    m["ground"] = pl.material(f"{NAME}_ground", pic.FLAT["charcoal"][0], 0.6)
    return m


def pieces(a, arts):
    """{part: [objects]} of the shut machine."""
    m = materials(a)
    p = m["print"]

    def make(name, *draws, where="front", mat=p):
        k = Kit(arts, mat)
        for d in draws:
            d(k)
        return [k.out_as(name, where)]

    out = {
        "frame": make("frame", case.frame),
        "end_left": case.fixed(m, arts, p),
        "top": case.top(m, arts, p),
        "front": make("front", front.fixed, front.ends),
        "bay_cover": make("bay_cover", front.bay_cover),
        "fan_cover": make("fan_cover", front.fan_cover),
        "kick": make("kick", front.kick),
        "wall": make("wall", gate.wall),
        "blowers": make("blowers", gate.blowers),
        "sequence_box": make("sequence_box", side.sequence_box, where="end") + make("lamp_side", side.lamp_side, where="rear"),
        "control_box": make("control_box", side.control_box, where="end"),
        "operator": make("operator", side.operator, where="end") + side.power_lamp(arts, p),
        "low": make("low", side.low, where="end"),
        "file": make("file", side.file, where="rear"),
        "cartridge": make("cartridge", side.cartridge, where="rear"),
        "tailgate": make("tailgate", side.tailgate, where="rear"),
        "gate_b": make("gate_b", side.gate_b, where="rear"),
        "door_end_right": case.end(m, arts, p),
        "door_sequence": [kit.mark(o, "door_sequence") for o in make("cover", side.sequence_cover, where="end")],
        "door_control": [kit.mark(o, "door_control") for o in make("cover", side.control_cover, where="end")],
    }  # fmt: skip
    out["sequence_box"] += side.failure_lamps(arts, p)
    glass = {"flat": arts["flat"], "rects": {"clear": [[0, 0, 1, 1], [8, 8]]}}
    k = Kit(glass, m["clear"])
    side.panes(k)
    out["lid_mpl"] = [kit.mark(o, "lid_mpl") for o in (*make("lid", side.lid, where="rear"), k.out_as("panes", "rear"))]
    body, lamps = gate.gate(arts, p)
    out["door_gate"] = body + lamps
    for n in case.DOORS:
        out[n] = case.door(m, arts, p, n)
    for n, obs in out.items():
        kit.swatch(obs, arts, m)
        for o in obs:
            o["part"] = n
    return out, m


def build(a, arts):
    parts, m = pieces(a, arts)
    groups = {"ctl": [o for obs in parts.values() for o in obs]}
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(m, arts), "far_size": 1024,
        "ao_size": {"ctl": (4096, 2048)}, "under": 60,
    }  # fmt: skip


def far(m, arts):
    kit.dull(f"{NAME}_print")
    return case.far(m, arts)


def open_kit(a, arts):
    from machines import ctl_ibm3830_open

    return ctl_ibm3830_open.kit(a, arts, openable.closed(build(a, arts), "ctl"))
