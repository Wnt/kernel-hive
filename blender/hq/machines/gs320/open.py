"""AlphaServer GS320 taken apart: the closed model's parts, with the modules of modules.py behind the cover plates.

Order after Compaq's service manual, chapters 4 and 5: doors, cover plate of a system box, its modules, memory; the hierarchical switch
leaves at the rear; the units of the power cabinet come out at the front. What is SCALED and what is ESTIMATED: sources.md."""

import openable as op
import pipeline as pl

from machines.gs320 import inart as gs320_inart, live as gs320_live, model as gs320
from machines.gs320 import modules as mods
from machines.gs320 import power
from machines.gs320.logic import BOXES, put, SWITCH, YF
from machines.onyx.shape import slab

STEPS = ["Open the doors", "Take off the cover plates in front", "Pull modules out of a quad building block", "Take a memory module off its board", "Take out the hierarchical switch",
         "Take off the cover plates at the rear", "Pull out units of the power cabinet"]  # fmt: skip
UP = (0, 0, 1)
CABS = {"two": ("Front door of system cabinet 2", "Slats let the air in; the blowers at the bottom draw it down past the modules."),
        "one": ("Front door of system cabinet 1", "Four system boxes with up to 32 processors stand behind these two doors."),
        "power": ("Front door of the power cabinet", "The operator control panel sits in this door: a display, three lamps, a key switch and three push buttons behind a small flap.")}  # fmt: skip


def open_art(a):
    return {"gs320_inside": gs320_inart.artwork(a)}


def go(step, by, s=0, e=1):
    return op.move(step, by, span=(s, e))


def swing(step, name):
    return op.hinge(step, gs320_live.HINGES[name], UP, gs320_live.PARTS[name]["open"]["deg"], span=(0, 1))


def shelf_of(objs, x0, x1, names):
    """Split a list: what stands between x0 and x1 and has one of these names, and the rest."""
    take, rest = [], []
    for o in objs:
        xs = [v.co.x for v in o.data.vertices]
        (take if o.name.split(".")[0] in names and min(xs) >= x0 and max(xs) <= x1 else rest).append(o)
    return take, rest


def open_kit(a, arts):
    m = gs320.materials(a)
    art = arts["gs320_inside"]
    m["inside"] = pl.material("inside", "#ffffff", 0.5, tex=f"{a}/gs320_inside.png")
    p = gs320.groups(m, arts)
    for obs in p.values():
        for o in obs:
            if "control" in o:
                del o["control"]
    kit, parts = mods.Set(m, art), []

    def add(pid, name, obs, motions=(), note="", **kw):
        obs = list(obs)
        gs320.cbm.swatch(obs, art["patch"], m["inside"])
        parts.append(op.Part(pid, name, obs, list(motions), note=note, **kw))

    # the system boxes: every place filled, the green box deep enough to be emptied
    fixed, out = [], {}
    pulled = {("dir", 0): "dir", ("cpu", 0): "cpu", ("mem", 0): "mem", ("clock", 0): "clock", ("psm", 0): "psm"}
    for colour, (cx, cz, up) in BOXES.items():
        for face in ("front", "rear"):
            seen = {}
            fixed += put(kit.rails(face), cx, cz, face, up)
            for kind, x, z, u, side in mods.slots(face):
                n = seen[kind] = seen.get(kind, -1) + 1
                key = pulled.get((kind, n)) if (colour, face) == ("green", "front") else None
                obs = put(
                    kit.module(kind, x, z, u, side, 2 if key else 1 if (colour, face) == ("green", "front") else 0),
                    cx,
                    cz,
                    face,
                    up,
                )
                if key:
                    out[key] = (obs, cx + x, cz + z)
                else:
                    fixed += obs
    cx, cz, up = BOXES["green"]
    fixed += put(kit.cage(), cx, cz, "front", up)

    # power cabinet: what comes out leaves a real hole
    z0, z1 = power.SUB[0]
    solid, sub = shelf_of(p["subrack_1"], -9e3, 9e3, ("subrack",))
    for o in solid:
        op.bpy.data.objects.remove(o)
    y0, y1, zn = power.YF + 40, power.YF + 420, m["zinc"]
    sub += [slab("sub_wall", power.X0, power.X1, y0, y1, z, z + 1.5, zn) for z in (z0 + 22, z1 - 23.5)] + [
        slab("sub_wall", x - 0.7, x + 0.7, y0, y1, z0 + 23.5, z1 - 23.5, zn)
        for x in (power.X0 + 0.7, power.X0 + 141, power.X0 + 284.3, power.X1 - 0.7)
    ]
    sub.append(slab("sub_back", power.X0, power.X1, y1 - 2, y1, z0 + 23.5, z1 - 23.5, m["shade"]))
    for j in range(2):
        x = power.X0 + 143.3 * j
        p[f"supply_1{j + 1}"] += [
            slab("supply_body", x + 3, x + 135.5, y0, y1 - 30, z0 + 25, z1 - 25, m["zincr"]),
            slab("supply_vent", x + 20, x + 118, y1 - 30, y1 - 29, z0 + 34, z1 - 34, m["meshd"]),
        ]
    x = power.X0 + 54 + 45 * 2
    disk, p["shelf"] = shelf_of(p["shelf"], x - 22, x + 22, ("carrier", "grip", "groove", "led"))
    s0, s1 = power.SHELF
    disk += [slab("drive", x - 19, x + 19, power.YF + 20.5, power.YF + 150, s0 + 12, s1 - 12, m["black"])]
    solid, p["shelf"] = shelf_of(p["shelf"], -9e3, 9e3, ("shelf",))
    for o in solid:
        op.bpy.data.objects.remove(o)
    ya, yb, dark = power.YF + 14, power.YF + 330, m["shade"]
    p["shelf"] += [
        slab("shelf", power.X0 + 4, x - 21, ya, yb, s0 + 2, s1 - 2, dark),
        slab("shelf", x + 21, power.X1 - 4, ya, yb, s0 + 2, s1 - 2, dark),
        slab("shelf", x - 21, x + 21, yb - 150, yb, s0 + 2, s1 - 2, dark),
    ]
    p["shelf"] += [slab("shelf", x - 21, x + 21, ya, yb - 150, z, z + 4, dark) for z in (s0 + 2, s1 - 6)]
    p["subrack_1"] = sub

    duct = p["switch"]
    keep = (
        "hinges",
        "frame",
        "roof",
        "sides",
        "feet",
        "blower_one",
        "blower_two",
        "logic_cables",
        "power_rails",
        "shelf",
        "pci_2",
        "bracket",
        "power_cables",
        "mains",
        "ac_2",
        "subrack_1",
        "subrack_2",
        "subrack_3",
        "subrack_4",
    )
    rest = [k for k in p if k.startswith(("box_", "supply_")) and k not in ("supply_11", "supply_12")]
    big, mid = (1024, 1024), (512, 512)
    add(
        "chassis",
        "Cabinets",
        [*fixed, *(o for k in (*keep, *rest) for o in p[k])],
        ao=(2048, 2048),
        note="Two system cabinets and a power cabinet, bolted together in one row, two metres wide.",
    )
    for c, (name, note) in CABS.items():
        add(f"panel_door_{c}", name, p[f"door_{c}"], [swing(1, f"door_{c}")], note, ao=big)
        add(
            f"panel_rear_{c}",
            name.replace("Front", "Rear"),
            p[f"door_rear_{c}"],
            [swing(1, f"door_rear_{c}")],
            "Perforated steel: the warm air leaves through it.",
            ao=mid,
        )

    # cover plates: the upper ones end over the roof, the lower ones stand on the floor
    for face, step, s in (("front", 2, -1), ("rear", 6, 1)):
        for row, colours in (("upper", ("green", "brown")), ("lower", ("blue", "orange"))):
            obs = [o for c in colours for o in p[f"cover_{face}_{c}"]]
            dz = 1712 - 1086.5 if row == "upper" else 9 - 502.0
            way = [go(step, (0, s * 330, 0), 0, 0.4), go(step, (0, 0, dz), 0.4, 1)]
            if row == "lower":
                way.insert(1, go(step, (0, s * 130, 0), 0.1, 0.4))
            add(
                f"panel_{face}_{row}",
                f"{row.capitalize()} cover plates, {face}",
                obs,
                way,
                "Steel plates close the boxes, so that the air has to pass the modules."
                if face == "front"
                else "Behind them stand four more quad building blocks, back to back with those in front.",
                ao=mid,
            )

    # modules of the green box: straight out, then side by side with the parts to the visitor
    def pull(key, pid, name, tx, tz, deg, s, note, **kw):
        obs, x, z = out[key]
        e = s + 0.55
        q = e - s
        at = (x, YF + 120, 0)
        add(
            pid,
            name,
            obs,
            [
                go(3, (0, -330, 0), s, s + 0.4 * q),
                op.hinge(3, at, UP, deg, span=(s + 0.4 * q, e)),
                go(3, (tx - x, -260, tz - z), s + 0.4 * q, e),
            ],
            note,
            ao=mid,
            **kw,
        )

    pull(
        "dir",
        "card_dir",
        "Directory module",
        -830,
        1440,
        72,
        0.0,
        "It remembers which processor of the whole machine holds a copy of each piece of this block's memory.",
    )
    pull(
        "cpu",
        "card_cpu",
        "Processor module",
        -480,
        1440,
        -72,
        0.12,
        "One Alpha 21264 processor under the large heat sink. Four of these share a quad building block, 32 fill the machine.",
    )
    pull(
        "mem",
        "card_mem",
        "Memory module",
        -130,
        1440,
        72,
        0.24,
        "Eight sticks of memory. Every processor can reach the memory of all eight blocks, its own block's faster.",
    )
    pull(
        "clock",
        "card_clock",
        "Clock splitter",
        -650,
        1150,
        -72,
        0.36,
        "It hands the common clock to all modules of the block.",
    )
    pull(
        "psm",
        "card_psm",
        "Power system manager",
        -300,
        1150,
        -72,
        0.45,
        "It watches voltages and temperatures and switches the block on.",
    )
    _, x, z = out["mem"]
    # sticks 7 and 8 of the pulled memory module; its levers are at the right, so its parts point to -x
    t = 30.4 - 0.5 - 8 - 1.8
    for n, (k, lift) in enumerate(((6, 60), (7, 95))):
        obs = kit.stick(-t, kit.spots("mem")[k])
        for o in obs:
            op.geo.move(o, (0, 0, 0), (0, 180, 0))
            op.geo.move(o, (x, YF, z))
        add(
            f"ram_{n + 1}",
            f"Memory stick {k + 1}",
            obs,
            [go(4, (-lift, 0, 0), 0.1 * n, 0.8 + 0.1 * n)],
            "A board carries up to eight of them.",
            parent="card_mem",
        )

    add(
        "hswitch",
        "Hierarchical switch",
        duct,
        [go(5, (0, 620, 0), 0, 0.6), go(5, (0, 0, -408), 0.55, 1)],
        "It joins the eight quad building blocks into one computer. Smaller models did with a plain distribution board.",
        ao=mid,
    )
    # power cabinet
    add(
        "pci",
        "PCI box",
        p["pci_1"],
        [go(7, (0, -420, 0), 0, 0.7)],
        "Thirteen slots for network, disk and graphics boards. The CD-ROM drive and the plugs of the console are here too.",
        ao=mid,
    )
    add(
        "psu_1",
        "Power supply 1",
        p["supply_11"],
        [go(7, (0, -480, 0), 0.1, 0.8)],
        "Makes 48 volts for one system box. Two are enough, the third is there in case one fails.",
    )
    add(
        "psu_2",
        "Power supply 2",
        p["supply_12"],
        [go(7, (0, -260, 0), 0.2, 0.9)],
        "They can be changed while the machine runs.",
    )
    add("drive", "Disk", disk, [go(7, (0, -220, 0), 0, 0.6)], "One of the six disks of the storage shelf.")
    add(
        "acbox",
        "AC input box",
        p["ac_1"],
        [go(7, (0, -240, 0), 0.3, 1)],
        "The coloured strips tell which system box each row of outlets feeds: orange, brown, blue or green.",
        ao=mid,
    )
    return {"parts": parts, "steps": STEPS, "replaces": ["system", "doors"], "at": (0, 0, 0), "cables": []}


__all__ = ["SWITCH", "open_art", "open_kit"]
