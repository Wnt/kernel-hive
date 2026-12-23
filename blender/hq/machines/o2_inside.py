"""SGI O2, openable: what comes off, in which order, and what each part is.

The order follows the photos of a machine taken apart module by module: everything but the drive slides out of the rear.
Modules are built lying down (`o2_boards`, `o2_units`) and `stand` turns them into their bays.
"""

import geo
from machines import o2_boards as bd, o2_units as un

REAR = 246.0  # face of the modules, from the front of the machine
SYSTEM = (84.5, REAR, 16.0)  # corner of a lying module: x of its underside, y of its face, z of its foot
DISK = (1.6, REAR, 36.5)
SOUND = (-68.4, REAR, 36.5)


def stand(obs, at):
    """Lying module -> its bay: x of the module becomes height, its upper side looks to the left (seen from the front)."""
    for o in obs:
        geo.move(o, at, (0, -90, 0))
    return obs


def seat(p, at):
    """The same for a point."""
    return (at[0] - p[2], at[1] + p[1], at[2] + p[0])


def turn(v):
    """The same for a direction."""
    return (-v[2], v[1], v[0])


def units(m, arts):
    m["lid"] = m["bay"]
    return {
        "module_tray": stand(bd.tray(m, arts), SYSTEM),
        "module_lever": stand(bd.latch(m), SYSTEM),
        "main_board": stand(bd.board(m, arts), SYSTEM),
        "processor": stand(bd.cpu(m, arts), SYSTEM),
        "memory": stand([o for i in range(6) for o in bd.memory(m, arts, i)], SYSTEM),
        "card_tray": stand(bd.card_tray(m, arts), SYSTEM),
        "disk_sled": stand(un.sled(m, arts), DISK),
        "hard_disk": stand(un.disk(m, arts), DISK),
        "av_module": stand(un.av(m, arts), SOUND),
        "power_supply": un.supply(m, arts),
        "cd_drive": un.drive(m, arts),
        "chassis": un.chassis(m, arts),
    }


STEPS = (
    "Swing the lever out and pull the system module from the rear",
    "Lift the card tray off the module",
    "Take the processor module off its two connectors",
    "Pull the memory modules",
    "Pull the disk sled out",
    "Take the disk off its sled",
    "Pull the audio and video module out",
    "Take out the power supply with its grille",
    "Lift the top cover off and take out the CD-ROM drive",
)
UP = turn((0, 0, 1))  # away from the main board


def off(by):
    return tuple(by * c for c in UP)


# id: name, note, motions (step, by, span), side of its AO map, parent
INFO = {
    "module_tray": ("System module", "The whole computer on one tray: it comes out without a tool.", [(1, (0, 330, 0), (0, 0.7)), (1, (170, 0, 0), (0.7, 1))], 1024, None),
    "module_lever": ("Lever", "Swinging it out pushes the module off the socket at the front of the case.", [], 512, "module_tray"),
    "main_board": ("Main board", "Memory, graphics and video share one memory in the O2; its chips sit here.", [], 2048, "module_tray"),
    "card_tray": ("Card tray", "Holds one PCI card on a riser board.", [(2, (0, -4, 0), (0, 0.06)), (2, off(120), (0.06, 0.6)), (2, (0, 130, 0), (0.6, 1))], 1024, "module_tray"),
    "processor": ("Processor module", "", [(3, off(70), (0, 1))], 1024, "main_board"),
    "memory": ("Memory modules", "", [(4, off(55), (0, 1))], 1024, "main_board"),
    "disk_sled": ("Disk sled", "", [(5, (0, 280, 0), (0, 0.75)), (5, (45, 0, 0), (0.75, 1))], 512, None),
    "hard_disk": ("Hard disk", "IBM, 3.5-inch SCSI; one connector carries both data and power.", [(6, off(75), (0, 1))], 1024, "disk_sled"),
    "av_module": ("Audio and video module", "Its sockets look out through the side of the case.", [(7, (0, 260, 0), (0, 0.6)), (7, (-200, 60, 0), (0.6, 1))], 1024, None),
    "power_supply": ("Power supply", "", [(8, (0, 250, 0), (0, 0.6)), (8, (0, 0, 130), (0.6, 1))], 1024, None),
    "cd_drive": ("CD-ROM drive", "", [(9, (0, 0, 170), (0, 1))], 1024, None),
    "chassis": ("Steel case", "Sockets on its front wall take the modules as they slide in.", [], 2048, None),
}  # fmt: skip
