"""What works on the IBM z14 (docs/lab/HQ-LIVE-PARTS.md): its four doors, and the lamps that the photographs show lit behind them.
Sources: sources.md, "Lamps and parts that open"."""

from machines.ibmz14 import layout as lay
from machines.shared.ibm_live import gather, tag
from machines.ibmz14.shape import slab, wall

GREEN = "#6dff5a"
F, B = lay.Y0, lay.Y1
UP = (0, 0, 1)
ZL, AL = lay.FRAMES["z"], lay.FRAMES["a"]
HINGES = {  # IBM's plan of the service clearances: the front doors part in the middle, the rear doors both turn on the viewer's right
    "door_front_z": (ZL + 3, F - 12, 1000), "door_front_a": (AL + lay.W - 3, F - 12, 1000), "door_rear_z": (ZL + 3, B + 12, 1000), "door_rear_a": (AL + 3, B + 12, 1000),
}  # fmt: skip
PARTS = {
    "door_front_z": {"name": "Front door, frame Z", "open": {"axis": UP, "deg": -115, "time": 1.3}},
    "door_front_a": {"name": "Front door, frame A", "open": {"axis": UP, "deg": 115, "time": 1.3}},
    "door_rear_z": {"name": "Rear door, frame Z", "open": {"axis": UP, "deg": 115, "time": 1.3}},
    "door_rear_a": {"name": "Rear door, frame A", "open": {"axis": UP, "deg": 112, "time": 1.3}, "behind": "door_rear_z"},
    "lamp_se1_power": {"on": GREEN}, "lamp_se2_power": {"on": GREEN}, "lamp_supply": {"on": GREEN}, "lamp_blower_normal": {"on": GREEN},
}  # fmt: skip


def lamps(m):
    """Lenses over the printed ones: the power lamps of the two servers; behind, the rows of the processor drawers' supplies."""
    x, z = lay.SE_AT
    out = []
    for n, dz in ((1, 45), (2, 1)):
        ob = slab(
            "se_led",
            "a",
            x + 501.5,
            x + 506.5,
            lay.RECESS - 3.2,
            lay.RECESS - 1,
            z + dz + 21.5,
            z + dz + 26.5,
            m["zx_lens"],
            0,
        )
        out += tag(f"lamp_se{n}_power", ob)
    from machines.ibmz14.rearart import LAMPS

    for name, pick in (("lamp_supply", LAMPS[:2]), ("lamp_blower_normal", LAMPS[2:])):
        for z in lay.CPCR_Z:
            for q in (4, 267):
                for a, b in pick:
                    x = lay.CPCR_X + q + a - 30 + 5.5
                    h, d = z + 72 - b, 26.8 - lay.RECESS
                    ob = wall(
                        "dca_led",
                        "a",
                        [
                            (
                                [
                                    (x - 2.4, d, h - 2.2),
                                    (x + 2.4, d, h - 2.2),
                                    (x + 2.4, d, h + 2.2),
                                    (x - 2.4, d, h + 2.2),
                                ],
                                (0, 1, 0),
                            )
                        ],
                        m["zx_lens"],
                        True,
                    )
                    out += tag(name, ob)
    return out


def controls(groups):
    return gather(groups, PARTS, HINGES)
