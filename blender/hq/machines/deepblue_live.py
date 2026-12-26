"""What works on Deep Blue (docs/lab/HQ-LIVE-PARTS.md): the four doors, and the lamps of nodes, switches and power units.
Sources: deepblue.sources.md, "Lamps and parts that open"."""

import geo

from machines import deepblue_layout as lay
from machines.ibm_live import gather, tag

GREEN, YELLOW = "#5dff62", "#ffc828"
UP = (0, 0, 1)
HINGES, PARTS = {}, {}
for _f, _n in (("left", "left"), ("right", "right")):
    HINGES[f"door_front_{_f}"] = (lay.FRAMES[_f] + 368, lay.Y0 - 37, 1200)
    HINGES[f"door_rear_{_f}"] = (lay.FRAMES[_f] - 368, lay.Y1 + 31, 1000)
    PARTS |= {
        f"door_front_{_f}": {"name": f"Front door, {_n} frame", "open": {"axis": UP, "deg": 112, "time": 1.4}},
        f"door_rear_{_f}": {"name": f"Rear door, {_n} frame", "open": {"axis": UP, "deg": 112, "time": 1.4}},
    }
    PARTS |= {f"lamp_{_f}_{k}": {"on": c} for k, c in (("nodes_power", GREEN), ("switch_power", GREEN), ("mains_power", GREEN), ("frame_supply", GREEN),
                                                      ("nodes_environment", YELLOW), ("switch_environment", YELLOW), ("frame_fault", YELLOW))}  # fmt: skip


def lens(frame, x, d, z, mat, rear=False, r=2.7):
    n = 8
    ring = [(r * geo.math.cos(2 * geo.math.pi * i / n), r * geo.math.sin(2 * geo.math.pi * i / n)) for i in range(n)]
    at = lambda e, k: [geo.Vector(lay.world(frame, x + a * k, d - e, z + b * k, rear)) for a, b in ring]  # noqa: E731
    return geo.loft("lens", [at(-1, 1), at(1.4, 1), at(2.4, 0.6)], mat, cap0=False)


def lamps(m):
    out = []
    F = lay.FACE
    for f in lay.FRAMES:
        for _, kind, x, z in lay.nodes(f):
            g, y = (lay.GREEN, lay.YELLOW) if kind == "thin" else (lay.WIDE_GREEN, lay.WIDE_YELLOW)
            out += tag(f"lamp_{f}_nodes_power", lens(f, x + g[0], -F, z + g[1], m["lens"]))
            out += tag(f"lamp_{f}_nodes_environment", lens(f, x + y[0], -F, z + y[1], m["lens2"]))
        z = lay.SWITCH_Z
        out += tag(f"lamp_{f}_switch_power", lens(f, lay.SWITCH_GREEN[0], -F, z + lay.SWITCH_GREEN[1], m["lens"]))
        out += tag(
            f"lamp_{f}_switch_environment", lens(f, lay.SWITCH_YELLOW[0], -F, z + lay.SWITCH_YELLOW[1], m["lens2"])
        )
        for i, (x, dz) in enumerate(lay.SUPPLY_LAMPS):
            name = "fault" if i < 7 else "supply"
            out += tag(
                f"lamp_{f}_frame_{name}", lens(f, x, 60, lay.POWER_Z + dz, m["lens2" if i < 7 else "lens"], True, 2)
            )
        x, d = lay.MAINS_LAMP
        out += tag(
            f"lamp_{f}_mains_power",
            geo.box("lens", (13, 7, 2), (*lay.world(f, x, d, 0)[:2], lay.MAINS[3] + 0.6), m["lens"], 0.6, 1),
        )
    return out


def controls(groups):
    return gather(groups, PARTS, HINGES)
