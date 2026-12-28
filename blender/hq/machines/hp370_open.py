"""The HP 9000 Model 370 taken apart in the order of chapter 2 of HP's service manual for the 330, 350 and 370. The closed model gives the
outside parts; hp370_boards.py and hp370_units.py add the inside. Sources, sizes and estimates: hp370.sources.md, "Inside".
"""

import openable as op
import pipeline as pl

from machines import hp370_boards as board
from machines import hp370_inart as inart
from machines import hp370_inlayout as lay
from machines import hp370_layout as L
from machines import hp370_units as unit
from machines import merge
from machines.voyager_open import away, sort

BIG, MID, LOW = (1536, 1536), (768, 768), (256, 256)
WIDE = (1024, 1024)
EAST = ((0, 0, 1), -90)  # the rear edge to the right


def open_art(a):
    return {"inside": inart.artwork(a)}


def rearward(step, objs, goal, turns=(), t=(0.0, 1.0), back=310):
    """Out at the rear, aside past the case, then turned over its place and set down, all within the part `t` of the step."""

    def s(a, b):
        return (t[0] + (t[1] - t[0]) * a, t[0] + (t[1] - t[0]) * b)

    path = [(s(0, 0.32), (0, back, 0)), (s(0.32, 0.56), (330, 0, 0))]
    return away(step, objs, path, goal, turns, when=s(0.5, 0.78), flat=s(0.54, 0.86), down=s(0.86, 1))


def forward(step, objs, goal, out, t=(0.0, 1.0)):
    """Out at the front, aside, then back to its place beside the case."""

    def s(a, b):
        return (t[0] + (t[1] - t[0]) * a, t[0] + (t[1] - t[0]) * b)

    path = [(s(0, 0.3), (0, -out, 0)), (s(0.3, 0.6), (420, 0, 0))]
    return away(step, objs, path, goal, (), flat=s(0.58, 0.88), down=s(0.88, 1))


def open_kit(a, arts):
    from machines import hp370 as closed

    desk = closed.build(a, arts, whole=True)
    units = desk["units"]
    old = op.closed(desk, "system", "cables")
    m = {q.name.split(".")[0]: q for q in pl.bpy.data.materials}
    m["inside"] = pl.material("hp370inside", "#ffffff", 0.5, tex=f"{a}/hp370_inside.png")
    m["zinc"] = pl.material("zinc", "#9ea4a4", 0.42, 0.55)  # bare sheet inside the case
    units = {n: [o for o in obs if o in old["system"]] for n, obs in units.items()}
    front = sort(old["panel_front"], {"lamp": ("live_lamp",), "key": ("live_button",)})
    parts = []

    def add(pid, name, objs, motions, note="", **kw):
        parts.append(op.Part(pid, name, objs, motions, note=note, **kw))

    q = unit.chassis(m, arts, units["chassis"])
    merge(q, [(m["steel"], m["zinc"])])
    add(
        "chassis",
        "Chassis",
        q,
        [],
        "Four slots for boards at the right, the power supply at the left, seen from the front.",
        ao=BIG,
    )
    add(
        "cable_cords",
        "Cords",
        old["cables"],
        [],
        "Those of the other units. What was plugged into the computer has been taken off.",
    )
    q = old["panel_psu_cover"]
    add(
        "panel_psu_cover",
        "Power supply cover",
        q,
        rearward(1, q, (470, 345, 0), back=60),
        "Its two screws stay in their holes, so that they cannot get lost.",
        ao=LOW,
    )
    q = unit.supply(m, arts, units["psu"], front["key"])
    lying = (((0, 1, 0), -90), EAST)
    add(
        "psu",
        "Power supply",
        q,
        rearward(2, q, (826, 72, 0), lying, back=440),
        "The LINE key at the front is only the end of a long rod: the switch itself sits near the rear of the supply.",
        ao=MID,
    )
    q = old["panel_cover"]
    add(
        "panel_cover",
        "Top cover",
        q,
        [op.move(3, (0, 70, 0), span=(0, 0.4)), op.move(3, (0, 0, 205), span=(0.35, 1))],
        "One folded sheet of painted steel.",
        ao=BIG,
    )
    q = front[None]
    x, y, z = L.SPU_AT
    tip = (x, y + L.F + L.BZ, z + L.Z0)
    go = [
        op.hinge(4, tip, (1, 0, 0), 45, span=(0, 0.2)),
        op.hinge(4, tip, (1, 0, 0), -45, span=(0.3, 0.5)),
        *forward(4, q, (855, 352, 0), 100),
    ]
    add("panel_front", "Front panel", q, go, "Two catches at its sides hold it.", ao=BIG)
    q = board.interface(m, arts, units["interface"])
    add(
        "board_interface",
        "Interface board",
        q,
        rearward(5, q, (861, -103, 0), (EAST,)),
        "Sockets for network, RS-232, sound, keyboard and HP-IB. The cable of the disc drive, left out here, is fixed to it.",
        ao=BIG,
    )
    add(
        "battery",
        "Clock battery",
        board.battery(m, arts),
        [],
        "It keeps the clock running while the computer is off.",
        parent="board_interface",
    )
    q = board.bus(m, arts, units["bus"])
    add(
        "panel_bus",
        "System bus cover",
        q,
        rearward(6, q, (522, 300, 0), back=60),
        "It is a cover and a cable at once: the board on its inside joins the processor and the memory.",
        ao=MID,
    )
    q = board.cpu(m, arts)
    chips = board.processor(m, arts, "mpu"), board.processor(m, arts, "fpu")
    add(
        "board_cpu",
        "Processor board",
        q,
        rearward(7, q, (553, -322, 0), (EAST,)),
        "More than a hundred chips serve the processor; the eight large Toshiba chips in the corner are fast memory.",
        ao=BIG,
    )
    add("ic_mpu", "68030 processor", chips[0], [], "Motorola MC68030 at 33 MHz.", parent="board_cpu")
    add("ic_fpu", "68882 coprocessor", chips[1], [], "It does the arithmetic with decimals.", parent="board_cpu")
    q, up = board.ram(m, arts), board.upper(m, arts)
    add(
        "board_ram",
        "Memory board",
        q,
        rearward(8, q, (557, -112, 0), (EAST,), (0, 0.72)),
        "Memory with error correction. It drives the upper board as well.",
        ao=BIG,
    )
    # the upper board comes out on the lower one and leaves it over its place
    first = rearward(8, q, (557, -112, 0), (EAST,), (0, 0.72))
    over = [(tuple(p["span"]), tuple([p["move"][0], -p["move"][2], p["move"][1]])) for p in first if "move" in p]
    turns = (((1, 0, 0), 180),)
    path = [*over[:2], ((0.34, 0.46), (0, 0, 150))]
    add(
        "board_upper",
        "Upper memory board",
        up,
        away(8, up, path, (519, 131, 0), turns, when=(0.42, 0.62), flat=(0.62, 0.88), down=(0.88, 1)),
        "It hangs upside down on the memory board, on four posts and one long connector.",
        ao=MID,
    )
    q = board.video(m, arts, units["video"])
    add(
        "board_video",
        "98550A video board",
        q,
        rearward(9, q, (857, -322, 0), (EAST,)),
        "1280 x 1024 dots in 256 colours out of 16.7 million. The chips on edge are its picture memory.",
        ao=BIG,
    )
    q = unit.lamp(m, arts, front["lamp"])
    go = forward(10, q, (705, 206, 0), 130, (0, 0.36))
    add(
        "lamp",
        "Power lamp",
        q,
        go,
        "A green lamp behind the front panel, with its own plug on the sheet between the fans.",
    )
    big, small = unit.fan(m, arts, lay.FAN_L), unit.fan(m, arts, lay.FAN_S)
    add(
        "fan_large", "Large fan", big, forward(10, big, (692, 252, 0), 80, (0.12, 0.56)), "It cools the boards.", ao=LOW
    )
    add(
        "fan_small",
        "Small fan",
        small,
        forward(10, small, (686, 160, 0), 110, (0.24, 0.62)),
        "It cools the power supply.",
        ao=LOW,
    )
    q = unit.housing(m, arts)
    add(
        "fan_housing",
        "Fan housing",
        q,
        forward(10, q, (861, 292, 0), 90, (0.42, 0.84)),
        "It carries the fans in front and the motherboard behind.",
        ao=MID,
    )
    q = unit.mother(m, arts)
    add(
        "mainboard",
        "Motherboard",
        q,
        forward(10, q, (879, 172, 0), 130, (0.64, 1)),
        "Hardly a part on it: it only joins the slots, the power supply and the fans.",
        ao=MID,
    )

    return {"parts": parts, "steps": lay.STEPS, "replaces": ["system", "cables"], "at": (0, 0, 0), "cables": []}


__all__ = ["open_art", "open_kit"]
