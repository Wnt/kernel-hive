"""Deep Blue taken apart: doors, skirt, air filter, power module and switch of the left frame, then one thin node and what is in it.
The closed machine gives the covers; the sheets of the inside are made again, one for each part. Sources: deepblue.sources.md, "Inside"."""

import openable as op
import pipeline as pl

from machines import deepblue as closed
from machines import deepblue_inside as inn
from machines import deepblue_layout as lay
from machines import deepblue_live as live
from machines.deepblue_shape import Sheet

STEPS = ["Open the front doors", "Take off the front skirt", "Pull out the air filter and a power module", "Slide out the switch and lift its board",
         "Open the rear doors and unplug a node", "Slide the node out of the frame", "Lift off its cover and take out the supervisor card", "Take out the processor, a memory card, a fan and a disk",
         "Take out the switch adapter and the two chess cards"]  # fmt: skip
OUT = -900.0  # how far the node slides
OWN = {
    f"node_left_{inn.SLOT}": "node",
    f"cord_{inn.SLOT}_left": "node_cords",
    "switch_left": "switch",
    "band_left": "filter",
}


def sorted_covers(c):
    """The painted parts of the cabinet: {part: objects}."""
    out = {"skirt": [], "mains": [], "left": [], "right": []}
    for o in c["cabinet"] + [o for o in c["covers"] if o.name.startswith("cover")]:
        n = o.name
        if n.startswith("skirt_front") and "left" in n:
            out["skirt"].append(o)
        elif n.startswith("mains") and "left" in n:
            out["mains"].append(o)
        else:
            out["left" if sum(v.co.x for v in o.data.vertices) < 0 else "right"].append(o)
    return out


def build(a, arts):
    kit = closed.build(a, arts)
    held = {n: list(d["parts"]) for n, d in kit["controls"].items()}
    c = op.closed(kit, "covers", "cabinet", "inside")
    m = {x.name: x for x in op.bpy.data.materials}
    m["inside"] = pl.material(
        "db_inside", "#ffffff", 0.5, tex=f"{a}/deepblue_inside.png", shine=f"{a}/deepblue_inside_shine.png"
    )
    lens = {o for n, obs in held.items() if n.startswith("lamp_") for o in obs}
    for o in c["inside"]:
        if o not in lens:
            op.bpy.data.objects.remove(o)
    skin = sorted_covers(c)

    here = [slot for slot, *_ in lay.nodes("left")].index(inn.SLOT)
    lamps = {
        "node": [held[f"lamp_left_nodes_{k}"].pop(here) for k in ("power", "environment")],
        "switch": held.pop("lamp_left_switch_power") + held.pop("lamp_left_switch_environment"),
        "mains": held.pop("lamp_left_mains_power"),
    }
    for f in lay.FRAMES:
        lamps[f] = [o for n, obs in held.items() if n.startswith(f"lamp_{f}") for o in obs]

    # the printed sheets of the frames, one for each part; the cords of the right frame go with it
    made, frame = {}, [None]

    def sheet(key):
        if key.startswith("rails"):
            frame[0] = key.split("_")[1]
        name = OWN.get(key) if frame[0] == "left" else None
        if not name:
            name = ("cables_" if key.startswith(("cable", "cord")) else "rack_") + frame[0]
        return made.setdefault(name, Sheet(arts))

    closed.insides(sheet, inn.SLOT)
    made["module"] = Sheet(arts)
    new = {}

    def inner(name):
        return new.setdefault(name, inn.Inner(arts))

    inn.shell(inner("node"))
    inn.planar(inner("planar"))
    inn.cpu(inner("cpu"))
    inn.memory(inner("memory"), inn.MEMORY[1])
    inn.memory(inner("planar"), inn.MEMORY[0])
    inn.fan_part(inner("fan"))
    inn.disk(inner("disk"), 240)
    inn.disk(inner("node"), 480)
    inn.adapter(inner("adapter"))
    for k in (0, 1):
        inn.chess(inner(f"chess_{k + 1}"), k)
    inn.supervisor(inner("supervisor"))
    inn.lid(inner("lid"))
    inn.tray(inner("switch"))
    inn.tray_fan(inner("switch_fan"))
    inn.switchboard(inner("switch_board"))
    inn.module(inner("module"), made["module"])
    inn.bay(inner("rack_left"))
    inn.air_filter(inner("filter"))

    def obs(name):
        return [
            s[name].make(name, m[mat], 60 if "c" == name[0] else 40)
            for s, mat in ((made, "db_print"), (new, "inside"))
            if name in s
        ]

    parts = []

    def add(pid, name, objs, motions=(), note="", **kw):
        parts.append(op.Part(pid, name, objs, list(motions), note=note, **kw))

    go = lambda step, by, a=0, b=1: op.move(step, by, span=(a, b))  # noqa: E731
    up = lambda step, h, a, b: go(step, (0, 0, h), a, b)  # noqa: E731
    big, mid = (1024, 1024), (512, 512)

    def door(pid, step, note, a, b):
        add(
            pid,
            live.PARTS[pid]["name"],
            held[pid],
            [op.hinge(step, live.HINGES[pid], live.UP, live.PARTS[pid]["open"]["deg"], (a, b))],
            note,
            ao=big,
        )

    add(
        "rack_left",
        "Left frame",
        skin["left"] + obs("rack_left") + lamps["left"],
        note="Sixteen processor nodes in eight drawers, the switch and the power unit below them.",
        ao=(2048, 2048),
    )
    add(
        "rack_right",
        "Right frame",
        skin["right"] + obs("rack_right") + lamps["right"],
        note="The other fourteen nodes. Two of them are wide and fill a drawer each.",
        ao=(2048, 2048),
    )
    door("door_front_left", 1, "The whole door is perforated: the fans draw their air through it.", 0, 0.8)
    door("door_front_right", 1, "It turns on hinges at its right edge.", 0.2, 1)
    add(
        "mains",
        "Main power switch",
        skin["mains"] + lamps["mains"],
        [go(2, (-60, -170, 0), 0, 0.4), go(2, (0, 0, -345), 0.7, 1)],
        "It switches the whole frame.",
    )
    add(
        "skirt",
        "Front acoustic skirt",
        skin["skirt"],
        [go(2, (0, -1150, 0), 0.3, 1)],
        "It muffles the fans of the power unit behind it.",
        ao=mid,
    )
    add(
        "filter",
        "Air filter",
        obs("filter"),
        [go(3, (0, -720, 0), 0, 0.6)],
        "Its bracket carries the approval labels.",
        ao=mid,
    )
    add(
        "module",
        "Power module",
        obs("module"),
        [go(3, (0, -430, 0), 0.4, 1)],
        "One of three. They turn the mains into 48 volts for all nodes; two are enough.",
        ao=mid,
    )
    add(
        "switch",
        "SP Switch",
        obs("switch") + lamps["switch"],
        [go(4, (0, -760, 0), 0, 0.6)],
        "It joins the nodes, so that each one can talk to any other at full speed.",
        ao=big,
    )
    add(
        "switch_board",
        "Switch board",
        obs("switch_board"),
        [up(4, 190, 0.6, 1)],
        "Eight switch chips under heat sinks.",
        parent="switch",
        ao=mid,
    )
    add("switch_fan", "Switch fan", obs("switch_fan"), [up(4, 130, 0.6, 1)], "One of five.", parent="switch")
    door("door_rear_left", 5, "Behind it are the cables of the nodes.", 0, 0.55)
    door("door_rear_right", 5, "It comes to a shallow point down its middle.", 0.1, 0.65)
    add(
        "node_cords",
        "Cords of the node",
        obs("node_cords"),
        [go(5, (0, 330, 0), 0.6, 1)],
        "A 48 volt lead and a lead to the switch.",
    )
    add(
        "cables_left",
        "Cables, left frame",
        obs("cables_left"),
        note="Grey leads run to the switch, black ones to the power unit; the thin coaxial cable is the Ethernet.",
    )
    add(
        "cables_right",
        "Cables, right frame",
        obs("cables_right"),
        note="The same leads as in the other frame, for fourteen nodes.",
    )
    add(
        "node",
        "Thin processor node",
        obs("node") + lamps["node"],
        [go(6, (0, OUT, 0))],
        "A complete RS/6000 computer that runs its own copy of AIX. Deep Blue had thirty nodes.",
        ao=big,
    )
    kid = {"parent": "node"}
    add(
        "planar",
        "System board",
        obs("planar"),
        note="It holds the processor, four places for memory cards and the Micro Channel slots.",
        ao=big,
        **kid,
    )
    add("lid", "Cover of the node", obs("lid"), [up(7, 640, 0, 0.6)], "Six captive screws hold it.", ao=mid, **kid)
    add(
        "supervisor",
        "Node supervisor card",
        obs("supervisor"),
        [up(7, 250, 0.55, 1)],
        "It watches over temperature and voltage and makes the node's supplies from 48 volts.",
        ao=mid,
        **kid,
    )
    add(
        "cpu",
        "P2SC processor",
        obs("cpu"),
        [up(8, 150, 0, 0.6)],
        "A POWER2 Super Chip at 120 MHz, under its heat sink.",
        **kid,
    )
    add(
        "memory",
        "Memory card",
        obs("memory"),
        [up(8, 210, 0.1, 0.7)],
        "The node has four places for them. How many were filled in Deep Blue is not known.",
        **kid,
    )
    add(
        "fan",
        "Fan 3",
        obs("fan"),
        [up(8, 190, 0.25, 0.85)],
        "Three fans behind the front and one at the rear cool the node.",
        **kid,
    )
    add("disk", "Disk drive", obs("disk"), [up(8, 170, 0.4, 1)], "Two disks stand on edge along the right wall.", **kid)
    add("adapter", "Switch adapter", obs("adapter"), [up(9, 170, 0, 0.4)], "The node's link to the SP Switch.", **kid)
    for k, (h, x) in enumerate(((335, -330), (335, -560))):
        add(f"chess_{k + 1}", f"Chess accelerator card {k + 1}", obs(f"chess_{k + 1}"), [up(9, h, 0.55 - 0.35 * k, 0.8 - 0.35 * k), go(9, (x, 0, 0), 0.8 - 0.35 * k, 1 - 0.35 * k)],
            "Eight chess chips. The machine had 480 of them, sixteen to a node; in the long searches of the match they went through 126 million positions a second." if not k else "The look of the card is an estimate.", ao=mid, **kid)  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["covers", "cabinet", "inside"], "at": (0, 0, 0), "cables": []}
