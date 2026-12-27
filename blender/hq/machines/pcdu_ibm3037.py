"""IBM 3037 Power and Coolant Distribution Unit of the 3033 Processor Complex: frame 15 (power) at the left, frame 16 (coolant) at the right.

Origin on the floor under the middle, front -Y, millimetres. Groups pdu (frame 15) and cdu (frame 16). Eight covers swing as in IBM's plan;
the unit emergency switch behind the opening of the left end cover slides. Sources: pcdu_ibm3037.sources.md.
"""

import openable
import pipeline as pl
from machines import ibm7094_kit as kit
from machines import paint
from machines import pcdu_ibm3037_art as pic
from machines import pcdu_ibm3037_case as case
from machines import pcdu_ibm3037_power as power
from machines import pcdu_ibm3037_water as water
from machines.pcdu_ibm3037_kit import Works

NAME = "pcdu_ibm3037"


def art(a):
    return pic.sheet(a)


def open_art(a):
    from machines import pcdu_ibm3037_open_art

    return pcdu_ibm3037_open_art.sheet(a)


def about(name):
    if name == "lever_emergency":
        return {"name": "Unit emergency switch: down cuts the power", "open": {"move": (0, 0, -20), "time": 0.3}}
    _, along, high, deg, _, title = case.COVERS[name]
    return {"name": title, "at": case.pivot(name), "open": {"axis": (0, 0, 1), "deg": deg, "time": 1.6}}


def materials(a):
    m = kit.flats(pic.FLAT)
    m["print"] = kit.print_material(a, NAME)
    m["ground"] = pl.material(f"{NAME}_ground", pic.FLAT["charcoal"][0], 0.6)
    return m


def pieces(a, arts):
    m = materials(a)
    p = m["print"]
    pdu, cdu = power.near(arts, p), water.near(arts, p)
    for d, name, draw in ((pdu, "frame15", case.frame15), (cdu, "frame16", case.frame16)):
        k = Works(arts, p)
        draw(k)
        d[name] = [k.out(name)]
    top = case.tops(m, arts, p)
    pdu["top15"], cdu["top16"] = top["top15"], top["top16"]
    for n, (box, *_) in case.COVERS.items():
        (cdu if box[0] > case.XJ else pdu)[n] = case.cover(m, arts, p, n)
    for d in (pdu, cdu):
        for n, obs in d.items():
            kit.swatch(obs, arts, m)
            for o in obs:
                o["part"] = n
    return {"pdu": pdu, "cdu": cdu}, m


def build(a, arts):
    parts, m = pieces(a, arts)
    groups = {g: [o for obs in d.values() for o in obs] for g, d in parts.items()}
    return {
        "groups": groups, "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(m, arts), "far_size": 1024,
        "ao_size": {"pdu": (2048, 2048), "cdu": (2048, 2048)}, "under": 60,
    }  # fmt: skip


def far(m, arts):
    kit.dull(f"{NAME}_print")
    return case.far(m, arts)


def open_kit(a, arts):
    from machines import pcdu_ibm3037_open

    return pcdu_ibm3037_open.kit(a, arts, openable.closed(build(a, arts), "pdu", "cdu"))
