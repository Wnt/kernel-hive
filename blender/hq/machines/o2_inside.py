"""SGI O2, openable: what comes off, in which order, and what each part is.

The order follows the photos of a machine taken apart module by module: everything but the drive slides out of the rear.
Modules are built lying down (`o2_boards`, `o2_units`) and `stand` turns them into their bays.
"""

import geo
from machines import o2_boards as bd, o2_units as un

REAR = 246.0  # face of the modules, from the front of the machine
SYSTEM = (
    84.5,
    REAR,
    20.0,
)  # where the lying modules' corners go: x of the tray's outside, y of the face, z of the foot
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
