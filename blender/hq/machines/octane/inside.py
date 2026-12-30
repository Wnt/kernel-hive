"""SGI Octane, openable: what comes off, in which order, and what each part is.

The order follows the owner's guide and films of a machine taken apart: modules and power supply out of the rear, bezel and
cover, disks out of the front, then the frontplane, which carries the drive bay.
"""

import json

import geo
from machines import place as put
from machines.octane import boards as bd, inside_art as octane_inside_art, layout as lay, units as un
from openable import Part, closed, hinge, move

REAR = 331.0  # y of the rear plates: the insides are laid out from the front, the closed machine from its rear
SYSTEM = (128.2, REAR, 360.6)  # outer face of the module, rear plate, upper end
XIO = (-103.2, REAR, 33.0)  # middle of the carrier, rear plate, lower end


def stand_system(obs):
    """Lying module -> its bay: x runs down, the parts look towards the middle of the machine."""
    for o in obs:
        geo.move(o, SYSTEM, (180, -90, 0))
    return obs


def stand_xio(obs, x=0.0):
    """x runs up, the side of slots A and D looks towards the middle."""
    for o in obs:
        geo.move(o, (XIO[0], XIO[1], XIO[2] + x), (180, 90, 0))
    return obs


def units(m, arts):
    return {
        "system_module": stand_system(bd.carrier(m, arts)),
        "main_board": stand_system(bd.system_board(m, arts)),
        "processor": stand_system(bd.processor(m, arts)),
        "memory_strap": stand_system(bd.strap(m)),
        "memory": stand_system([o for i in lay.FILLED for o in bd.memory(m, arts, i)]),
        "xio_carrier": stand_xio(bd.xio(m, arts)),
        "xio_lever": stand_xio(bd.lever(m, arts)),
        "graphics": stand_xio(bd.graphics(m, arts), lay.HALF + 8.6),
        "power_supply": un.supply(m, arts),
        "disk_1": un.sled(m, arts, 0),
        "disk_2": un.sled(m, arts, 1),
        "frontplane": un.frontplane(m, arts),
        "bay_fan": un.bay_fan(m, arts),
        "chassis": un.chassis(m, arts),
    }


STEPS = (
    "Unplug the cords, open the two latches and pull the system module from the rear",
    "Unhook the strap over the memory",
    "Pull the memory modules",
    "Undo the four corner screws and lift the processor module",
    "Slide the bar out and pull the XIO module from the rear",
    "Take the graphics board off the carrier",
    "Undo two thumbscrews and pull the power supply out, then the blank panel over it",
    "Open the door, press the two release buttons and lift the bezel off",
    "Lift off the cover",
    "Slide the disks out of the front",
    "Undo the screws of the front sheet and take the frontplane out with the drive bay",
    "Take the fan off the end of the drive bay",
)


def _s(z):
    """Away from the main board."""
    return (-z, 0, 0)


# id: name, note, motions (step, by, span), side of its AO map, parent
INFO = {
    "keyboard": ("Keyboard", "101 keys in granite, made for SGI.", [], 1024, None),
    "mouse": ("Mouse", "Three buttons, as IRIX expects.", [], 512, None),
    "cable_rear": ("Cords", "Power, monitor, keyboard and mouse all plug into the rear.", [(1, (0, 82, 0), (0, 0.12)), (1, (-12, 0, 440), (0.12, 0.24)), (1, (0, 758, 0), (0.24, 0.38)), (1, (12, 0, -440), (0.38, 0.48))], None, None),
    "system_module": ("System module", "Everything but the graphics sits on this one tray. It plugs straight into the frontplane.", [(1, (0, 330, 0), (0.5, 0.82)), (1, (210, 0, 0), (0.82, 1))], 2048, None),
    "main_board": ("Main board", "IP30. No bus joins the parts: HEART and BRIDGE each have their own line to the crossbar on the frontplane.", [], 2048, "system_module"),
    "memory_strap": ("Strap", "A metal plate that holds the memory modules in their sockets.", [(2, _s(90), (0, 1))], 512, "main_board"),
    "memory": ("Memory modules", "SGI's own kind of module. They go in as pairs.", [(3, _s(60), (0, 1))], 1024, "main_board"),
    "processor": ("Processor module", "A MIPS R10000 with its cache, under the sink.", [(4, _s(12), (0, 0.15)), (4, (0, -16, 0), (0.15, 0.35)), (4, _s(98), (0.35, 1))], 1024, "main_board"),
    "xio_carrier": ("XIO module", "Four slots, A to D, two on each side of one sheet.", [(5, (0, 330, 0), (0, 0.65)), (5, (-210, 0, 0), (0.65, 1))], 1024, None),
    "xio_lever": ("Bar of the module", "Sliding it out pushes the module off the frontplane.", [(5, (0, 34, 0), (0, 0.2))], 512, "xio_carrier"),
    "graphics": ("Graphics board", "In slot A. Its picture goes straight to the monitor, not through the main board.", [(6, (0, -18, 0), (0, 0.35)), (6, (94, 0, 0), (0.35, 1))], 1024, "xio_carrier"),
    "power_supply": ("Power supply", "It slides in from the rear and plugs straight into the frontplane.", [(7, (0, 340, 0), (0, 0.7))], 1024, None),
    "pci_blank": ("Blank panel", "A cage for three PCI cards goes in here.", [(7, (0, 150, 0), (0.7, 1))], None, None),
    "bezel": ("Bezel", "The plastic front, curved in every direction. Two buttons release it.", [(8, (0, -110, 0), (0.4, 0.6)), (8, (0, 0, 430), (0.6, 1))], 2048, None),
    "cover": ("Cover", "Top and both sides are one moulding.", [(9, (0, 0, 410), (0, 1))], 1024, None),
    "disk_1": ("Disk, SCSI ID 1", "9.1 GB, made by IBM. It slides in on a black sled and plugs itself in.", [(10, (0, -300, 0), (0, 0.6)), (10, (-250, 0, 0), (0.6, 1))], 1024, None),
    "disk_2": ("Disk, SCSI ID 2", "A second disk of the same kind on a sled of its own.", [(10, (0, -300, 0), (0, 0.6)), (10, (-250, 0, 0), (0.6, 1))], 1024, None),
    "frontplane": ("Frontplane", "The crossbar chip on this board switches the lines from every module.", [(11, (0, 0, 1.5), (0, 0.05)), (11, (0, -300, 0), (0.05, 0.7)), (11, (300, 0, 0), (0.7, 1))], 2048, None),
    "bay_fan": ("Fan", "It sits behind the drive bay and draws air past the disks.", [(12, (0, 90, 0), (0, 1))], 1024, "frontplane"),
    "chassis": ("Steel case", "The modules slide into it from the rear and the disks from the front.", [], 2048, None),
}  # fmt: skip
SPARE = (
    "bezel_lock_pocket",
    "latch_rod",
    "chassis_side",
    "chassis_top",
    "chassis_front",
    "chassis_floor",
    "fan_hub",
    "fan_blade",
)
FOOT = (-90.0, 77.0, 6.0, 36.4)  # the supply's own strip in the rear frame, with the mains inlet: x, x, z, z


def open_art(a):
    return octane_inside_art.artwork(a)


def split_strip(body):
    """The strip under the fan belongs to the supply (straight film frame): cut it out of the frame's casting."""
    strip = []
    x0, x1, z0, z1 = FOOT
    for o in [o for o in body if o.name.split(".")[0] == "frame"]:
        part = o.copy()
        part.data = o.data.copy()
        part.name = "psu_strip"
        o.users_collection[0].objects.link(part)
        geo.cut(o, [geo.box("s", (x1 - x0, 60, z1 - z0 + 1.4), ((x0 + x1) / 2, 0, z0), None, 0)], o.data.materials[0])
        for size, at in (
            ((200, 60, 420), (x0 - 100 + 0.2, 0, 0)),
            ((200, 60, 420), (x1 + 100 - 0.2, 0, 0)),
            ((300, 60, 420), (0, 0, z1 + 0.2)),
            ((300, 60, 20), (0, 0, z0 - 19.8)),
        ):
            geo.cut(part, [geo.box("s", size, at, None, 0)], o.data.materials[0])
        strip.append(part)
    return strip


def open_kit(a, arts):
    import bpy

    from machines.octane import model as desk

    kit = desk.build(a, arts)
    for o in kit["groups"]["cables"]:
        o.name = o.name.replace("fill_", "", 1)
    groups = tuple(kit["groups"])
    old = closed(kit, *groups)
    at = desk.AT
    ink = arts["inside"]
    m = bd.materials(a, {})
    put([o for g, obs in old.items() if g == "octane" or g.startswith("panel_") for o in obs], tuple(-c for c in at))
    for g, obs in old.items():
        spare = [o for o in obs if o.name.split(".")[0] in SPARE and g != "panel_supply"]
        old[g] = [o for o in obs if o not in spare]
        for o in spare:
            bpy.data.objects.remove(o)
    out = units(m, ink)
    put([o for obs in out.values() for o in obs], (0, -REAR, 0))
    bar = [
        o
        for o in old["panel_xio"]
        if o.name.startswith(("latch", "xio_rod", "xio_strap"))
        or (o.name.startswith("d_cross") and not 30 < o.location.z < 360)
    ]
    out["xio_lever"] += bar
    out["xio_carrier"] += [o for o in old["panel_xio"] if o not in bar]
    out["system_module"] += [*old["panel_system"], geo.box("latch_stub", (8, 8, 17), (125, 5, 356), m["zinc"], 0, 1)]
    out["power_supply"] += [*split_strip(old["octane"]), *old["panel_supply"]]
    out["pci_blank"], out["bezel"], out["cover"] = (
        old["panel_pci"],
        [*old["panel_bezel"], *old["panel_blanks"]],
        old["panel_cover"],
    )
    out["door"], out["door_arm"] = old["panel_door"], old["panel_arm"]
    out["chassis"] += old["octane"]
    put([o for obs in out.values() for o in obs], at)
    out |= {"keyboard": old["keyboard"], "mouse": old["mouse"], "cable_rear": old["cables"]}
    made = []
    for name, (label, note, moves, size, parent) in INFO.items():
        made.append(
            Part(
                name, label, out.pop(name), [move(*q) for q in moves], parent, (size, size) if size else None, note=note
            )
        )
    for name, label, note, p, deg in (
        ("door", "Door", "It hides the drive bays, the power button and the reset button.", (137, -250), 90),
        ("door_arm", "Arm of the door", "It joins the door to the front and swings out with it.", desk.octane_front.ARM_PIVOT, 155),
    ):
        made.append(
            Part(
                name,
                label,
                out.pop(name),
                [hinge(8, (p[0] + at[0], p[1] + at[1], 200), (0, 0, 1), deg, (0, 0.36))],
                "bezel",
                note=note,
            )
        )
    if out:
        raise ValueError(f"parts without a row in INFO: {json.dumps(list(out))}")
    return {"parts": made, "steps": STEPS, "at": (0, 0, 0), "replaces": list(groups)}
