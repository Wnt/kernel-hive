"""IBM 716 Printer (1950s), the on-line printer of the IBM 704, 709, 7090 and 7094.

Origin on the floor in the middle of the body, front -Y, millimetres. 1489 x 752 mm (58 5/8 x 29 5/8 in) and 1194 mm (47 in) high, MEASURED: IBM 7094
installation manual GC22-6706-2, page 46. The rest is in printer_ibm716.sources.md.

By hand: door_panel, the door of the control panel at the right end. For the hall: roller_platen turns by a line at a time, and the mesh `paper` is the
web above the platen, 377.8 mm (14 7/8 in) wide and 330 mm long, its foot at the platen: u to the right, v from the top of the web to the foot.
"""

import openable
from machines import ibm71x_parts as parts
from machines import ibm7094_kit as kit
from machines import paint
from machines import printer_ibm716_art as pic
from machines import printer_ibm716_case as case

NAME = "printer_ibm716"
LIT = {"lamp_selected": "#fff0c4", "lamp_ready": "#fff0c4"}


def art(a):
    return pic.artwork(a)


def about(name):
    if name == "door_panel":
        y0, y1, z0, _ = case.DOOR
        return {
            "name": "Door of the control panel",
            "at": (case.W - 3, (y0 + y1) / 2, z0),
            "open": {"axis": (0, 1, 0), "deg": 44, "time": 1.1},
        }
    if name == "roller_platen":
        return {"at": (sum(case.PX) / 2, *case.AXIS[:2]), "spins": (-1, 0, 0)}
    return {"on": LIT.get(name, "#ff5236")}


def materials(a):
    import pipeline as pl

    m = kit.flats(parts.FLAT)
    m["print"] = kit.print_material(a, NAME)
    m["ground"] = m["paint"]
    m["paper_sheet"] = pl.material("paper_sheet", "#ffffff", 0.8, tex=f"{a}/p716_paper.png")
    return m


def pieces(m, arts):
    """{part: [objects]} of the closed printer."""
    p = m["print"]
    strip, lamps = case.keys(arts, p)
    out = {
        "base": case.base(arts, p), "top": case.top_cover(arts, p), "keys": [*strip, *case.lamps(lamps)], "front": case.front_cover(arts, p),
        "side_left": case.side_left(arts, p, m), "side_right": case.side_right(arts, p, m), "rear": case.rear_covers(arts, p),
        "door": case.door(arts, p), "plugboard": case.plugboard(arts, p), "well": case.well(arts, p), "fill": case.fill(arts, p),
        "hood": case.hood(arts, p), "carriage": case.carriage(arts, p), "platen": case.platen(arts, p), "supply": case.supply(arts, p), "cables": case.cables(arts, p),
    }  # fmt: skip
    for k, n in (("door", "door_panel"), ("platen", "roller_platen")):
        for o in out[k]:
            kit.mark(o, n)
    for obs in out.values():
        kit.swatch(obs, arts, m)
    out["paper"] = case.paper(m)
    for k, obs in out.items():
        for o in obs:
            o["part"] = k
    return out


def build(a, arts):
    m = materials(a)
    got = pieces(m, arts)
    sheet = got.pop("paper")
    groups = {"printer": [o for obs in got.values() for o in obs]}
    return {  # the hall prints on the sheet, so it is made like a screen: its picture lies in the first set of coordinates
        "groups": groups, "glass": sheet[0], "controls": kit.gather(groups, about), "ground": paint(m["ground"]), "far": lambda: far(m), "far_size": 1024,
        "ao_size": {"printer": (2048, 2048)}, "under": 84,
    }  # fmt: skip


def far(m):
    kit.dull(f"{NAME}_print")
    return case.far(m, m["ground"])


def open_kit(a, arts):
    from machines import printer_ibm716_open

    made = build(a, arts)
    made["groups"]["paper"] = [made.pop("glass")]  # a part like any other here
    return printer_ibm716_open.kit(a, arts, openable.closed(made, "printer", "paper"))
