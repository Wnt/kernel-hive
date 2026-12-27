"""Deep Blue taken apart: doors, skirt, air filter, power module and switch of the left frame, then one thin node and what is in it.
The closed machine gives the covers; the sheets of the inside are made again, one for each part. Sources: deepblue.sources.md, "Inside"."""

import openable as op
import pipeline as pl

from machines import deepblue as closed
from machines import deepblue_case as case
from machines import deepblue_inside as inn
from machines import deepblue_inrear as rear
from machines import deepblue_insw as sw
from machines import deepblue_layout as lay
from machines import deepblue_live as live
from machines.deepblue_shape import Sheet

STEPS = ["Open the front doors", "Take off the front skirt", "Pull out the air filter and a power module", "Slide out the switch and lift its board",
         "Open the rear doors and unplug a node", "Slide the node out of the frame", "Lift off its cover, the cables and the fans", "Take out the supervisor cards, the processor, a memory card and a disk",
         "Take out the switch adapter and the two chess cards"]  # fmt: skip
OUT = -900.0  # how far the node slides
OWN = {
    f"node_left_{inn.SLOT}": "node",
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
    lighter = pl.material(
        "db_print_open", "#ffffff", 0.5, tex=f"{a}/deepblue_print_open.png", shine=f"{a}/deepblue_shine_open.png"
    )

    here = [slot for slot, *_ in lay.nodes("left")].index(inn.SLOT)
    lamps = {
        "node": [held[f"lamp_left_nodes_{k}"].pop(here) for k in ("power", "environment")],
        "switch": held.pop("lamp_left_switch_power") + held.pop("lamp_left_switch_environment"),
        "mains": held.pop("lamp_left_mains_power"),
    }
    for f in lay.FRAMES:
        lamps[f] = [o for n, obs in held.items() if n.startswith(f"lamp_{f}") for o in obs]

    # the printed sheets of the frames, one for each part
    made, frame = {}, [None]

    def sheet(key):
        if key.startswith("rails"):
            frame[0] = key.split("_")[1]
        name = OWN.get(key) if frame[0] == "left" else None
        if not name:
            name = f"rack_{frame[0]}"
        return made.setdefault(name, Sheet(arts))

    for f in lay.FRAMES:
        case.rails(sheet(f"rails_{f}").face(f))
        case.band(sheet(f"band_{f}").face(f))
        apart = inn.SLOT if f == "left" else None
        rear.stock(lambda key, f=f: sheet(key if key.startswith("node") else f"{key}_{f}").face(f), f, apart)
    made["module"] = Sheet(arts)
    new = {}

    def inner(name):
        return new.setdefault(name, inn.Inner(arts))

    for f in lay.FRAMES:
        rear.backs(inner(f"rack_{f}"), f, inn.SLOT if f == "left" else None, inner("node"))
        rear.screws(inner(f"rack_{f}"), f, inner("node") if f == "left" else None)
        rear.cables(
            lambda key, f=f: inner("node_cords" if key == "cord" else f"cables_{f}"),
            f,
            inn.SLOT if f == "left" else None,
        )
    rear.bay(inner("rack_left"), lay.ROWS[4])
    inn.shell(inner("node"))
    inn.planar(inner("planar"))
    inn.cpu(inner("cpu"))
    inn.memory(inner("memory"), inn.MEMORY[1])
    inn.memory(inner("planar"), inn.MEMORY[0])
    inn.guides(inner("card_guide"))
    inn.fan_part(inner("fan"))
    inn.disk(inner("disk"), inn.DISKS[0])
    inn.disk(inner("node"), inn.DISKS[1])
    inn.scsi(inner("scsi_cable"))
    inn.adapter(inner("adapter"))
    for k in (0, 1):
        inn.chess(inner(f"chess_{k + 1}"), k)
    inn.supervisor(inner("supervisor"))
    inn.daughter(inner("power_daughter"))
    inn.harness(inner("harness"))
    inn.power_lead(inner("power_lead"))
    inn.lid(inner("lid"))
    sw.tray(inner("switch"))
    sw.tray_fan(inner("switch_fan"))
    sw.switchboard(inner("switch_board"))
    sw.baffle(inner("switch_baffle"))
    sw.module(inner("module"), made["module"])
    sw.bay(inner("rack_left"))
    sw.air_filter(inner("filter"))

    def obs(name):
        return [
            s[name].make(
                name, lighter if mat == "lighter" else m[mat], 60 if name.startswith(("cable", "node_c")) else 40
            )
            for s, mat in ((made, "lighter"), (new, "inside"))
            if name in s
        ]

    for o in op.bpy.data.objects:  # the same print from a smaller file
        for q in o.material_slots:
            if q.material and q.material.name == "db_print":
                q.material = lighter

    parts = []

    def add(pid, name, objs, motions=(), note="", **kw):
        parts.append(op.Part(pid, name, objs, list(motions), note=note, **kw))

    go = lambda step, by, a=0, b=1: op.move(step, by, span=(a, b))  # noqa: E731
    up = lambda step, h, a, b: go(step, (0, 0, h), a, b)  # noqa: E731
    big, good, mid = (1024, 1024), (640, 640), (448, 448)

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
        ao=(1280, 1280),
    )
    add(
        "rack_right",
        "Right frame",
        skin["right"] + obs("rack_right") + lamps["right"],
        note="The other fourteen nodes. Two of them are wide and fill a drawer each.",
        ao=(1280, 1280),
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
        ao=good,
    )
    add(
        "switch_baffle",
        "Air baffle",
        obs("switch_baffle"),
        [
            up(4, 200, 0.5, 0.75),
            op.hinge(4, (lay.FRAMES["left"], lay.Y0 - lay.FACE + 608, lay.SWITCH_Z + 62), (1, 0, 0), -86, (0.75, 1)),
        ],
        "It leads the air of the five fans across the switch chips.",
        parent="switch",
        ao=mid,
    )
    add(
        "switch_board",
        "Switch board",
        obs("switch_board"),
        [up(4, 130, 0.75, 1)],
        "Eight switch chips under heat sinks; the cables of the nodes plug in along its rear edge.",
        parent="switch",
        ao=good,
    )
    add("switch_fan", "Switch fan", obs("switch_fan"), [up(4, 130, 0.6, 1)], "One of five.", parent="switch")
    door("door_rear_left", 5, "Behind it are the cables of the nodes.", 0, 0.55)
    door("door_rear_right", 5, "It comes to a shallow point down its middle.", 0.1, 0.65)
    add(
        "node_cords",
        "Cords of the node",
        obs("node_cords"),
        [go(5, (0, 330, 0), 0.6, 1)],
        "A 48 volt lead with its switch box and a data cable to the SP Switch.",
    )
    add(
        "cables_left",
        "Cables, left frame",
        obs("cables_left"),
        note="Thick data cables run to the switch, the others bring 48 volts from the power unit; the thin coaxial cable is the Ethernet.",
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

    def here_at(x, y, z):
        return (lay.FRAMES["left"] + inn.X0 + x, lay.Y0 - lay.FACE + y, inn.Z0 + z)

    add(
        "planar",
        "System board",
        obs("planar"),
        note="It holds the processor, four places for memory cards and the Micro Channel slots.",
        ao=good,
        **kid,
    )
    add(
        "lid",
        "Cover of the node",
        obs("lid"),
        [go(7, (0, 40, 70), 0, 0.2), op.hinge(7, here_at(0, inn.L, inn.H), (1, 0, 0), -94, (0.2, 0.55))],
        "Six captive screws hold it.",
        ao=mid,
        **kid,
    )
    add("harness", "Cables of the node", obs("harness"), [up(7, 330, 0.3, 0.7)],
        "The 48 volt lead with the breaker, the lamps and the flat supervisory cable.", **kid)  # fmt: skip
    add("power_lead", "Supply of the system board", obs("power_lead"), [up(8, 20, 0.2, 0.23), go(8, (0, -25, 0), 0.23, 0.27), up(8, 270, 0.27, 0.38), go(8, (0, -237, 0), 0.38, 0.45)], "Seven leads from the supervisor card.", **kid)  # fmt: skip
    add("power_daughter", "Power card of the supervisor", obs("power_daughter"), [up(8, 190, 0, 0.12), go(8, (0, -262, 0), 0.12, 0.2)],
        "It makes the voltages of the node from 48 volts.", ao=mid, **kid)  # fmt: skip
    add("supervisor", "Node supervisor card", obs("supervisor"), [up(8, 170, 0.47, 0.62), go(8, (0, -262, 0), 0.62, 0.85), up(8, -80, 0.85, 1)], "It watches over temperature, voltage and fans.", ao=mid, **kid)  # fmt: skip
    add("cpu", "P2SC processor", obs("cpu"), [up(8, 60, 0.1, 0.5)], "A POWER2 Super Chip at 120 MHz, under its heat sink.", **kid)  # fmt: skip

    def show(step, box, by, deg, a, b):
        """Up out of the node, then across to its place while it turns its parts to the viewer."""
        c, d, e, top = a + (b - a) * 0.35, a + (b - a) * 0.6, a + (b - a) * 0.85, max(by[2], 170)
        way = [up(step, top, a, c), go(step, (by[0], 0, 0), c, d), go(step, (0, by[1], 0), d, e), op.hinge(step, here_at(*box), (0, 0, 1), deg, (d, e))]  # fmt: skip
        return way + ([up(step, by[2] - top, e, b)] if by[2] != top else [])

    c, m_ = inn.CARD, inn.MEMCARD
    add("memory", "Memory card", obs("memory"), show(8, (inn.MEMORY[1], m_[2] + m_[0] / 2, 70), (-225, -230, -20), -108, 0, 0.7),
        "Eight memory modules lean in their sockets. The node has four places for such cards; how many were filled in Deep Blue is not known.", ao=mid, **kid)  # fmt: skip
    add("card_guide", "Card guide with fans 2 and 4", obs("card_guide"), [up(7, 210, 0.6, 0.95), go(7, (0, 14, 0), 0.9, 1), go(8, (0, -14, 0), 0.36, 0.44)], "Its slotted fingers hold the front ends of the Micro Channel cards.", **kid)  # fmt: skip
    add("fan", "Fan 3", obs("fan"), [up(7, 210, 0.6, 1)], "It blows across the disks.", **kid)
    add("scsi_cable", "Disk cables", obs("scsi_cable"), [up(8, 330, 0.2, 0.7)], "One flat cable for both disks, and their supply.", **kid)  # fmt: skip
    add("disk", "Disk drive", obs("disk"), [up(8, 190, 0.5, 1)], "Two disks stand on edge along the right wall.", **kid)
    add("adapter", "Switch adapter", obs("adapter"), show(9, (inn.SLOTS[3], c[2] + c[0] / 2, 80), (-309, -271, 460), -108, 0, 0.5), "The node's link to the SP Switch.", ao=mid, **kid)  # fmt: skip
    for k, by in enumerate(((-330, -271, 300), (-352, -271, 140))):
        add(f"chess_{k + 1}", f"Chess accelerator card {k + 1}", obs(f"chess_{k + 1}"), show(9, (inn.SLOTS[2 - k], c[2] + c[0] / 2, 80), by, -108, 0.2 + 0.3 * k, 0.7 + 0.3 * k),
            "Eight chess chips. The machine had 480 of them, sixteen to a node; in the long searches of the match they went through 126 million positions a second." if not k else "Modelled on the first cards of 1995, seen in a film by IBM. The cards of the 1997 match had later chips.", ao=mid, **kid)  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["covers", "cabinet", "inside"], "at": (0, 0, 0), "cables": []}
