"""SGI Octane, openable: what comes off, in which order, and what each part is.

The order follows the photos of a machine taken apart: modules and power supply out of the rear, disks out of the front,
then the frontplane, which carries the drive bay, tips out of the front.
"""

import geo
from machines import octane_boards as bd, octane_layout as lay, octane_units as un

REAR = 331.0  # y of the rear plates
SYSTEM = (136.6, REAR, 334.0)  # outer face of the module, rear plate, upper end
XIO = (-88.6, REAR, 14.0)  # middle of the carrier, rear plate, lower end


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
        "graphics": stand_xio(bd.graphics(m, arts), lay.HALF + 6),
        "power_supply": un.supply(m, arts),
        "disk_1": un.sled(m, arts, 0),
        "disk_2": un.sled(m, arts, 1),
        "frontplane": un.frontplane(m, arts),
        "bay_fan": un.bay_fan(m, arts),
        "chassis": un.chassis(m, arts),
    }


STEPS = (
    "Fold the two levers out and pull the system module from the rear",
    "Unhook the strap over the memory",
    "Pull the memory modules",
    "Undo the four corner screws and lift the processor module",
    "Slide the bar out and pull the XIO carrier from the rear",
    "Take the graphics board off the carrier",
    "Pull the power supply out by its handle",
    "Slide the disks out of the front",
    "Undo the screws of the front sheet and take the frontplane out with the drive bay",
    "Take the fan off the end of the drive bay",
)


def _s(z):
    """Away from the main board."""
    return (-z, 0, 0)


# id: name, note, motions (step, by, span), side of its AO map, parent
INFO = {
    "system_module": ("System module", "Everything but the graphics sits on this one tray. It plugs straight into the frontplane.", [(1, (0, 330, 0), (0, 0.65)), (1, (210, 0, 0), (0.65, 1))], 1024, None),
    "main_board": ("Main board", "IP30. No bus joins the parts: HEART and BRIDGE each have their own line to the crossbar on the frontplane.", [], 2048, "system_module"),
    "memory_strap": ("Strap", "", [(2, _s(90), (0, 1))], 512, "main_board"),
    "memory": ("Memory modules", "", [(3, _s(60), (0, 1))], 1024, "main_board"),
    "processor": ("Processor module", "A MIPS R10000 with its cache, under the sink.", [(4, _s(12), (0, 0.15)), (4, (0, -16, 0), (0.15, 0.35)), (4, _s(98), (0.35, 1))], 1024, "main_board"),
    "xio_carrier": ("XIO carrier", "Four slots, A to D, two on each side of one sheet.", [(5, (0, 330, 0), (0, 0.65)), (5, (-210, 0, 0), (0.65, 1))], 1024, None),
    "xio_lever": ("Bar of the carrier", "", [(5, (0, 34, 0), (0, 0.2))], 512, "xio_carrier"),
    "graphics": ("Graphics board", "In slot A.", [(6, (9, 0, 0), (0, 0.12)), (6, (0, -18, 0), (0.12, 0.35)), (6, (81, 0, 0), (0.35, 1))], 1024, "xio_carrier"),
    "power_supply": ("Power supply", "", [(7, (0, 480, 0), (0, 1))], 1024, None),
    "disk_1": ("Disk, SCSI ID 1", "", [(8, (0, -300, 0), (0, 0.6)), (8, (-250, 0, 0), (0.6, 1))], 1024, None),
    "disk_2": ("Disk, SCSI ID 2", "", [(8, (0, -300, 0), (0, 0.6)), (8, (-250, 0, 0), (0.6, 1))], 1024, None),
    "frontplane": ("Frontplane", "The crossbar chip on this board switches the lines from every module.", [(9, (0, -300, 0), (0, 0.7)), (9, (260, 0, 0), (0.7, 1))], 2048, None),
    "bay_fan": ("Fan", "", [(10, (0, 90, 0), (0, 1))], 1024, "frontplane"),
    "chassis": ("Steel case", "", [], 2048, None),
}  # fmt: skip
