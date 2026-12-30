"""Silicon Graphics 540, openable: what comes off, in which order, and what each part is. The order follows the maker's own owner's
guide (007-3882-001, chapters 2 to 7); the horizontal fan comes out first, because it stands before the plug of the flat cable
and in the way of the lower regulators and the video option."""

import json

import geo

from machines import merge
from machines import place as put
from machines.sgi540 import boards as bd
from machines.sgi540 import inart as sgi540_inart
from machines.sgi540 import layout as lay
from machines.sgi540 import rest
from machines.sgi540 import units as un
from machines.sgi540.kit import STEEL
from openable import Part, closed

STEPS = (
    "Press the blue latch at the rear, tilt the side cover out and lift it off",
    "Press the latch inside the front cover, tilt the cover forward and lift it off",
    "Pull the pins of the fan on the shelf and lift it out",
    "Unplug the flat cables and the power leads and lift them out",
    "Slide the CD-ROM drive and the diskette drive out of the front",
    "Undo two screws at each disk and pull the disks out with their brackets",
    "Undo two screws at each processor and pull the four processors out",
    "Pull out the seven voltage regulators",
    "Undo its screw and take the digital video option out",
    "Undo four screws at the rear, slide the power supply towards the drives and lift it out",
    "Press the latches and pull the 24 memory modules",
    "Undo two screws and take the card of the flat panel out",
    "Take the two front fans out",
)
CPU = "500 or 550 MHz, with up to 2 MB of cache of its own. The silver fins stand in the stream of the front fans."
DISK = "18 GB, 10,000 turns a minute. Data and power go through a single connector."
# id: name, note, side of its AO map; the ways of the parts are in sgi540_rest
INFO = {
    "side_cover": ("Side cover", "No screws hold it. Spare drive rails and screws are kept on its inside.", 1024),
    "front_cover": ("Front cover", "The blue blade and the panel that slides down over the drives.", 1024),
    "cable_inside": ("Inside cables", "Two flat cables serve the drives. Two bundles of the power supply feed the system board, a third the drives.", None),
    "cd_drive": ("CD-ROM drive", "It reads at 32 times the speed of a music CD. Windows is installed from here.", 512),
    "floppy_drive": ("Diskette drive", "3.5 inch, 1.44 MB.", 512),
    "disk_1": ("Hard disk 1", DISK, 512),
    "disk_2": ("Hard disk 2", DISK, 512),
    "disk_3": ("Hard disk 3", DISK, 512),
    **{f"cpu_{i}": (f"Processor {i}" if i else "Primary processor", CPU, 512) for i in (3, 2, 1, 0)},
    "regulators": ("Voltage regulators", "They turn the voltage of the supply into the low voltages of the processors and their caches.", 512),
    "shelf_fan": ("Horizontal fan", "It draws the warm air up from the cards and disks below.", 512),
    "video_option": ("SD1100 digital video", "Two boards with eight sockets for studio video. It plugs into the system board, not into a PCI slot.", 512),
    "power_supply": ("Power supply", "587 watts at most.", 512),
    "memory": ("Memory modules", "24 modules in four groups of six, 2 GB in all. The graphics chips use the same memory.", 512),
    "panel_card": ("Flat panel card", "It drives the Silicon Graphics 1600SW display digitally.", 512),
    "front_fans": ("Front fans", "Two fans push cool air over the processors.", 512),
    "main_board": ("System board", "Two large chips under the heat sinks join processors, memory and graphics. The six PCI slots are at the bottom.", 1024),
    "chassis": ("Steel case", "A shelf parts the cards and disks from the hot processors.", 2048),
    "keyboard": ("Keyboard", "104 keys, USB. The mouse plugs into its side.", 1024),
    "mouse": ("Mouse", "Three buttons.", 512),
    "cable_desk": ("Cables", "Power, display and keyboard plug into the rear.", None),
}  # fmt: skip

# old object names -> part
OWN = {"video_option": ("sdiplate", "bnc", "d_sdi"), "panel_card": ("lcdcard", "lcdport"), "power_supply": ("inlet",), "cd_drive": ("cdrom", "tray", "lamp_cd", "button_cd", "d_disc", "d_eject"),
       "floppy_drive": ("floppy", "lamp_fd0")}  # fmt: skip


def open_art(a):
    return sgi540_inart.artwork(a)


def stand(obs):
    turn = geo.Matrix(((0, 0, -1, lay.WALL), (-1, 0, 0, STEEL), (0, 1, 0, 0), (0, 0, 0, 1)))
    for o in obs:
        o.data.transform(turn)
    return obs


def units(m, arts):
    raw = {
        "main_board": bd.system_board(m, arts), "regulators": bd.regulators(m, arts), "memory": bd.memory(m, arts), "video_option": bd.video_card(m, arts), "panel_card": bd.panel_card(m, arts),
        "power_supply": un.supply(m, arts), "cable_inside": un.cables(m, arts), "cd_drive": un.cd_drive(m, arts), "floppy_drive": un.floppy_drive(m, arts),
        "front_fans": un.front_fans(m, arts), "shelf_fan": un.shelf_fan(m, arts), "chassis": un.chassis(m, arts),
        **{f"cpu_{i}": bd.processor(m, arts, i) for i in range(4)}, **{f"disk_{i + 1}": un.hard_disk(m, arts, i) for i in range(3)},
    }  # fmt: skip
    return {q: stand(o) for q, o in raw.items()}


def bezel_holes(obs):
    """The black frame behind the sliding panel is one plate in the closed model: here the drives pass through it."""
    plate = max((o for o in obs if o.name.startswith("bezel")), key=lambda o: o.dimensions[0] * o.dimensions[2])
    mat = plate.data.materials[0]
    geo.cut(
        plate,
        [
            geo.box("s", (149, 20, 42.2), (16.7, 120, 517.2), None, 0),
            geo.box("s", (102.6, 20, 26.2), (4.4, 120, 597.9), None, 0),
        ],
        mat,
    )


def open_kit(a, arts):
    import bpy

    from machines.sgi540 import model as desk

    kit = desk.build(a, arts)
    groups = tuple(kit["groups"])
    old = closed(kit, *groups)
    at = desk.TOWER
    m = bd.materials(a)
    tower = [o for g in ("system", "panel_side", "panel_front") for o in old[g]]
    put(tower, tuple(-c for c in at))
    out = units(m, arts["inside"])
    bezel_holes(old["system"])
    for o in old["system"]:
        q = o.name.split(".")[0]
        out[next((p for p, names in OWN.items() if q.startswith(names)), "chassis")].append(o)
    out["side_cover"], out["front_cover"] = old["panel_side"], old["panel_front"]
    put([o for obs in out.values() for o in obs], at)
    out |= {g: old[g] for g in ("keyboard", "mouse")}
    out["cable_desk"] = rest.display_lead(old["cables"])
    seen = {q.name: q for q in bpy.data.materials}
    merge(out["chassis"], [(seen["zinc"], m["galv"])])
    made = []
    for name, (label, note, size) in INFO.items():
        obs = out.pop(name)
        part = Part(name, label, obs, rest.way(name, obs) if name in rest.PLACES else [], None, note=note)
        part.ao = (size, size) if size else None
        made.append(part)
    if out:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(out))}")
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}
