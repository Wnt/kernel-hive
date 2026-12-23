"""SGI Fuel, openable: what comes off, in which order, and what each part is. The order is that of the maker's own user's
guide (chapter 4); the graphics module after the photos on sgidepot.co.uk."""

import geo
from machines import fuel_boards as bd, fuel_layout as lay, fuel_units as un
from openable import hinge

WALL, REAR = 101.0, 487.0  # x of the wall with the boards, y of the rear of the case
TURN = geo.Matrix(((0, 0, -1, WALL), (-1, 0, 0, REAR), (0, 1, 0, 0), (0, 0, 0, 1)))


def place(x, y, z):
    return tuple(TURN @ geo.Vector((x, y, z)))


def stand(obs):
    for o in obs:
        o.data.transform(TURN)
    return obs


def units(m, arts):
    raw = {
        "main_board": bd.system_board(m, arts),
        "processor": bd.processor_board(m, arts),
        "memory": [o for i in (0, 2) for o in bd.memory(m, arts, i)],
        "graphics": bd.graphics(m, arts),
        "graphics_cover": bd.graphics_cover(m, arts),
        "air_duct": un.duct(m, arts),
        "rear_fan": un.rear_fan(m, arts),
        "front_fans": un.shroud(m, arts),
        "drive_cage": un.drive_cage(m, arts),
        "hard_disk": un.hard_disk(m, arts),
        "cd_drive": un.optical(m, arts),
        "drive_rail": un.rails(m, arts),
        "bar": un.bar(m, arts),
        "power_supply": un.supply(m, arts),
        "cable_disk": un.disk_lead(m, arts),
        "cable_scsi": un.scsi_cable(m, arts),
        "chassis": [*un.chassis(m, arts), *un.bays(m, arts)],
    }
    return {q: stand(o) for q, o in raw.items()}


STEPS = (
    "Unplug the disk, undo two screws and fold the lower drive cage up",
    "Take the disk out of its cage",
    "Undo the screw of the stiffening bar and lift it off",
    "Lift the air duct out",
    "Press the tabs and take the rear fan out",
    "Pull the memory modules",
    "Undo the screws of the graphics module and take it out",
    "Take the cover off the graphics module",
    "Take the front fans out in their housing",
    "Unclip the rail and slide the CD-ROM drive out of the front",
    "Undo the power supply and lift it out",
    "Undo the processor board and slide it off the system board",
    "Undo the system board and lift it out",
)

_P = place(*lay.on(415, 183), un.FACE + 82)
_L = place(*un.LEAD)
# id: name, note, motions, side of its AO map, parent
INFO = {
    "cable_disk": ("Power lead of the disk", "", [hinge(1, _L, (0, 1, 0), 98, (0, 0.4))], None, "power_supply"),
    "drive_cage": ("Lower drive cage", "It swings out on its upper edge, so a disk can be changed without taking anything else apart.", [(1, (-82, 0, 0), (0.4, 0.6)), hinge(1, _P, (0, 1, 0), 72, (0.6, 1)), (3, (-200, -330, 0), (0, 0.4))], 1024, None),
    "hard_disk": ("Hard disk", "", [(2, (0, 190, 0), (0, 1))], 1024, "drive_cage"),
    "bar": ("Stiffening bar", "", [(3, (-60, 0, 0), (0.4, 0.55)), (3, (0, 0, -140), (0.55, 0.7))], 1024, None),
    "cable_scsi": ("SCSI cable", "", [(1, (0, 9, 0), (0.25, 0.4)), (3, (-130, 0, 0), (0.7, 0.85)), (3, (0, -460, -40), (0.85, 1))], None, None),
    "air_duct": ("Air duct", "One fan at the rear draws air over the processor, the two bridge chips and the memory through this duct.", [(4, (-330, 0, 0), (0, 1))], 1024, None),
    "rear_fan": ("Rear fan", "", [(5, (0, -22, 0), (0, 0.2)), (5, (-150, 0, 0), (0.2, 0.6)), (5, (0, 220, 0), (0.6, 1))], 1024, None),
    "memory": ("Memory modules", "They go in as pairs.", [(6, (-210, 0, 0), (0, 0.7)), (6, (0, 70, 0), (0.7, 1))], 1024, None),
    "graphics": ("Graphics module", "A VPro board in a case of its own. It plugs straight into the system board, not into a PCI slot.", [(7, (-300, 0, 0), (0, 1))], 1024, None),
    "graphics_cover": ("Cover", "", [(8, (0, 0, 80), (0, 1))], 1024, "graphics"),
    "front_fans": ("Front fans", "Three fans: one for the PCI cards, two for the graphics module.", [(9, (-190, 0, 0), (0, 0.6)), (9, (0, -120, 0), (0.6, 1))], 1024, None),
    "drive_rail": ("Drive rail", "", [(10, (-60, 0, 0), (0, 0.25))], 512, None),
    "cd_drive": ("CD-ROM drive", "", [(10, (0, -330, 0), (0.25, 1))], 1024, None),
    "power_supply": ("Power supply", "", [(11, (-260, 0, 0), (0, 0.7)), (11, (0, 0, 120), (0.7, 1))], 1024, None),
    "processor": ("Processor board", "One MIPS R14000 with its cache. SGI calls this board a PIMM.", [(12, (-42, 0, 0), (0, 0.3)), (12, (0, 100, 0), (0.3, 0.6)), (12, (-150, 0, 0), (0.6, 1))], 1024, None),
    "main_board": ("System board", "", [(13, (-100, 60, 0), (0, 1))], 2048, None),
    "chassis": ("Steel case", "", [], 2048, None),
}  # fmt: skip
