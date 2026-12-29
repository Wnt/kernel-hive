"""What works on the RS/6000 S80 (docs/lab/HQ-LIVE-PARTS.md): the door of the operator panel, the front and rear doors of the I/O racks, the CD-ROM
drive and the lamps. Sources: rs6000s80.sources.md, "Lamps and parts that open"."""

import geo

from machines import rs6000s80_drawer as drw
from machines import rs6000s80_layout as lay
from machines.ibm_live import gather, tag

GREEN, AMBER = "#58f06a", "#ffae2a"
UP = (0, 0, 1)
_x = lay.UNITS
HINGES = {"door_panel": (_x["cec"] + lay.DOOR[1] - 2, lay.Y0 + 2, 1050)}
PARTS = {
    "door_panel": {"name": "Operator panel door", "open": {"axis": UP, "deg": 118, "time": 0.9}},
    "tray_cd": {"name": "CD-ROM drive", "open": {"move": (0, -122, 0), "time": 1.4}, "behind": "door_front_io1"},
    "lamp_power": {"on": GREEN},
    "lamp_attention": {"on": AMBER},
    "lamp_drawer_power": {"on": GREEN},
    "lamp_supply_power": {"on": GREEN},
    "lamp_cd": {"on": AMBER},
    "lamp_fd0": {"on": GREEN},
}
for _u, _n in (("io1", "right"), ("io2", "left")):
    HINGES[f"door_front_{_u}"] = (_x[_u] + 326, lay.Y0 + 79, 800)
    HINGES[f"door_rear_{_u}"] = (_x[_u] - 326, lay.Y0 + lay.DEEP[_u] - 13, 800)
    PARTS[f"door_front_{_u}"] = {"name": f"Front door, {_n} I/O rack", "open": {"axis": UP, "deg": 108, "time": 1.4}}
    PARTS[f"door_rear_{_u}"] = {"name": f"Rear door, {_n} I/O rack", "open": {"axis": UP, "deg": 108, "time": 1.4}}


def bead(unit, x, d, z, r, mat, rear=False, high=1.6, n=10):
    ring = [(r * geo.math.cos(2 * geo.math.pi * i / n), r * geo.math.sin(2 * geo.math.pi * i / n)) for i in range(n)]
    at = lambda e, k: [geo.Vector(lay.world(unit, x + a * k, d - e, z + b * k, rear)) for a, b in ring]  # noqa: E731
    return geo.loft("lens", [at(-0.6, 1), at(high * 0.6, 1), at(high, 0.6)], mat, cap0=False)


def flat(unit, x0, x1, z0, z1, d, mat, out=0.8):
    a, b = lay.world(unit, x0, 0, 0), lay.world(unit, x1, 0, 0)
    return geo.box(
        "lens", (b[0] - a[0], out + 0.6, z1 - z0), ((a[0] + b[0]) / 2, lay.Y0 + d - out / 2 + 0.3, z0), mat, 0.3, 1
    )


def panel_lamps(m, at):
    """Power and attention lamps of the operator panel; `at` turns the drawing's pixels into the place on the panel."""
    out = []
    for name, x0, x1 in (("power", 1501, 1512), ("attention", 1585, 1596)):
        (a, c), (b, d) = at(x0, 617.5), at(x1, 611.5)
        out += tag(f"lamp_{name}", flat("cec", a, b, c, d, 25, m["lens" if name == "power" else "lens2"]))
    return out


def drawer_lamps(m, unit, i, top):
    z = top - 10 * lay.U
    y = drw.F - 9
    out = tag("lamp_drawer_power", bead(unit, drw.px(264), y, z + lay.fz(636), 4.0, m["lens"]))
    for x in (1373, 1769):
        out += tag(
            "lamp_supply_power", bead(unit, drw.qx(x), drw.depth_back(unit), z + lay.rz(534), 2.6, m["lens"], True)
        )
    if (unit, i) == lay.PRIMARY:
        for name, x0, x1, y0, y1, k in (("cd", 398, 408, 807, 813, "lens2"), ("fd0", 281, 293, 726, 730, "lens")):
            out += tag(f"lamp_{name}", flat(unit, drw.px(x0), drw.px(x1), z + lay.fz(y1), z + lay.fz(y0), y, m[k], 0.6))
    return out


def controls(groups):
    return gather(groups, PARTS, HINGES)
