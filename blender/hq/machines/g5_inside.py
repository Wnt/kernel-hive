"""Power Mac G5 (June 2004), openable: what comes off, in which order, and what each part is. The order is that of Apple's
take-apart guide."""

import geo
from machines import g5_boards as bd, g5_units as un
from openable import hinge

TURN = geo.Matrix(((0, 0, 1, 0), (1, 0, 0, 0), (0, 1, 0, 0), (0, 0, 0, 1)))  # x, y, z here are y, z, x of the machine


def stand(obs):
    for o in obs:
        o.data.transform(TURN)
    return obs


def units(m, arts):
    raw = {
        "air_deflector": un.deflector(m, arts),
        "cable_disks": un.disk_cables(m, arts),
        "lever_a": un.lever(m, arts, 1),
        "lever_b": un.lever(m, arts, 0),
        "hard_disk_b": un.hard_disk(m, arts, 0),
        "hard_disk_a": un.hard_disk(m, arts, 1),
        "optical_drive": un.optical(m, arts),
        "graphics_card": bd.graphics_card(m, arts),
        "processor_fans": un.processor_fans(m, arts),
        "memory": [o for b in (0, 1) for i in (1, 2) for o in bd.memory(m, arts, b, i)],
        "card_fan": un.inlet_fan(m, arts),
        "heat_sink_cover": bd.cap(m, arts),
        "processor_a": bd.processor(m, arts, 1),
        "processor_b": bd.processor(m, arts, 0),
        "divider": un.divider(m, arts),
        "rear_fans": un.rear_fans(m, arts),
        "modem": bd.modem(m, arts),
        "logic_board": bd.logic_board(m, arts),
        "power_supply": un.supply(m, arts),
        "chassis": un.shelves(m, arts),
    }
    return {q: stand(o) for q, o in raw.items()}


STEPS = (
    "Lift the latch at the rear, tip the side panel out and take it off",
    "Take the clear air deflector out",
    "Unplug the hard disks, turn their levers up and pull them out",
    "Slide the optical drive out",
    "Take the graphics card out",
    "Pull the processor fans out by their handle",
    "Take the memory out",
    "Take out the fan of the card bay, with the loudspeaker",
    "Lift the cover off the heat sinks",
    "Undo four screws each and pull the two processors",
    "Take out the rear fans and the divider",
    "Undo the logic board and lift it out",
    "Undo four screws under the machine and tilt the power supply out",
)

# id: name, note, motions, side of its AO map, parent
INFO = {
    "air_deflector": ("Air deflector", "It closes the four air zones. Without it the computer runs every fan at full speed.", [(2, (62, 0, 0), (0, 0.5)), (2, (0, -560, 0), (0.5, 1))], None, None),
    "cable_disks": ("Disk cables", "Serial ATA: one narrow cable for each disk.", [(3, (40, 0, 0), (0, 0.1)), (3, (60, 150, 130), (0.1, 0.3))], None, None),
    "lever_a": ("Locking lever", "", [hinge(3, (88, un.PIVOT, un.DISK[1][0] + 21), (1, 0, 0), -90, (0.1, 0.3))], None, None),
    "lever_b": ("Locking lever", "", [hinge(3, (88, un.PIVOT, un.DISK[0][0] + 21), (1, 0, 0), -90, (0.1, 0.3))], None, None),
    "hard_disk_b": ("Hard disk, bay B", "", [(3, (190, 0, 0), (0.3, 0.6)), (3, (0, 150, 0), (0.6, 0.75))], 1024, None),
    "hard_disk_a": ("Hard disk, bay A", "", [(3, (190, 0, 0), (0.5, 0.8)), (3, (0, 150, 60), (0.8, 1))], 1024, None),
    "optical_drive": ("SuperDrive", "", [(4, (0, 0, 2), (0, 0.1)), (4, (230, 0, 0), (0.1, 0.6)), (4, (0, -270, 0), (0.6, 1))], 1024, None),
    "graphics_card": ("Graphics card", "It sits in an AGP slot. The three slots above it are PCI-X.", [(5, (150, 0, 0), (0, 0.6)), (5, (0, 230, 0), (0.6, 1))], 1024, None),
    "processor_fans": ("Processor fans", "Two of the nine fans. The computer sets the speed of each air zone on its own.", [(6, (180, 0, 0), (0, 0.6)), (6, (0, -200, 0), (0.6, 1))], 1024, None),
    "memory": ("Memory modules", "PC3200 DDR. Modules go in as pairs, one in the upper bank and one in the lower.", [(7, (170, 0, 0), (0, 0.7)), (7, (0, -170, 0), (0.7, 1))], 1024, None),
    "card_fan": ("Card fan and loudspeaker", "", [(8, (240, 0, 0), (0, 0.6)), (8, (0, -260, 0), (0.6, 1))], 1024, None),
    "heat_sink_cover": ("Heat sink cover", "", [(9, (200, 0, 0), (0, 0.5)), (9, (0, -330, 0), (0.5, 1))], 1024, None),
    "processor_a": ("Processor", "PowerPC 970FX, a 64-bit chip made by IBM.", [(10, (185, 0, 0), (0, 0.3)), (10, (0, 260, 0), (0.3, 0.5))], 1024, None),
    "processor_b": ("Processor", "PowerPC 970FX, a 64-bit chip made by IBM.", [(10, (185, 0, 0), (0.5, 0.8)), (10, (0, 260, 0), (0.8, 1))], 1024, None),
    "divider": ("Divider", "It parts the air of the cards from the air of the processors.", [(11, (0, 0, 2), (0, 0.05)), (11, (190, 0, 0), (0.05, 0.3)), (11, (0, 0, 290), (0.3, 0.5)), (11, (-190, 0, 0), (0.5, 0.6))], 1024, None),
    "rear_fans": ("Rear fans", "", [(11, (0, -26, 0), (0.6, 0.7)), (11, (325, 0, 0), (0.7, 0.85)), (11, (0, 326, 0), (0.85, 1))], 1024, None),
    "modem": ("Modem and wireless card", "", [(12, (60, 0, 0), (0.85, 1))], 512, "logic_board"),
    "logic_board": ("Logic board", "One bus runs to each processor at half its clock rate.", [(12, (12, 0, 0), (0, 0.1)), (12, (0, 8, 0), (0.1, 0.2)), (12, (190, 0, 0), (0.2, 0.65)), (12, (0, 0, 70), (0.65, 0.85))], 2048, None),
    "power_supply": ("Power supply", "600 watts. It lies flat along the whole floor.", [(13, (0, 0, 68), (0, 0.3)), (13, (235, 0, 0), (0.3, 0.8)), (13, (0, 0, -110), (0.8, 1))], 1024, None),
    "chassis": ("Enclosure", "", [], 2048, None),
}  # fmt: skip
