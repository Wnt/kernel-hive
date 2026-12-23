"""Cables and chassis inside the IBM PS/ValuePoint 6384 /D. Unit frame of valuepoint_case; see valuepoint_inparts.py."""

import geo
import openable as op
from inside import smooth

from machines import valuepoint_case as case
from machines import valuepoint_frame as fr
from machines import valuepoint_layout as lay
from machines.valuepoint_inparts import HDD, ZB, Kit

# --- cables -----------------------------------------------------------------------------------

RIB = -22.0  # middle of both flat cables where they run to the front


def plug(k, x, y, z, ln):
    """Cable plug on a header of the system board."""
    k.at(x, y, z, 90).box(ln, 5.6, 10, "conn", z=0.0)
    k.box(ln - 2, 6.4, 3.4, "conn", z=10.4)


def cable_disk(m, arts):
    k = Kit(arts)
    x, y, _, ln = lay.IDE
    plug(k, x, y, ZB + 2.6, 54)
    z = 56.0
    k.at().flat(
        smooth([(x, y, ZB + 15), (x, y, 40), (x - 6, y, z - 3), (x - 16, y, z), (RIB, y, z), (RIB - 25.4, y, z)], 4),
        50.8,
        (0, 1, 0),
        "rib40",
    )
    k.at().flat(
        smooth([(RIB, y + 25.4, z + 1), (RIB, y, z + 1), (RIB, 236, z + 4), (RIB, 214, 76), (RIB, 200, 86)], 4),
        50.8,
        (-1, 0, 0),
        "rib40",
    )
    k.bar(-48, 6, HDD[3] + 0.6, HDD[3] + 11, HDD[4] + 4, HDD[4] + 11, "conn")
    return [k.make("bits_ribdisk", m["bits"])]


def cable_diskette(m, arts):
    k = Kit(arts)
    x, y, _, ln = lay.FLOPPY
    plug(k, x, y, ZB + 2.6, 46)
    z, r, e = 72.0, RIB, 21.6
    k.at().flat(
        smooth([(x, y, ZB + 15), (x, y, 50), (x - 6, y, z - 3), (x - 18, y, z), (r, y, z), (r - e, y, z)], 4),
        43.2,
        (0, 1, 0),
        "rib34",
    )
    k.at().flat(
        smooth([(r, y + e, z + 1), (r, y, z + 1), (r, 242, z + 14), (r, 224, 119), (r, 196, 122), (r, 169, 118)], 4),
        43.2,
        (-1, 0, 0),
        "rib34",
    )
    u = case.UPPER
    px = case.X(u[0]) + 3 + 31
    k.at().flat(
        smooth([(r - e, 222, 124), (r + 20, 222, 129), (px - 24, 222, 129), (px + e, 222, 126)], 4),
        43.2,
        (0, 1, 0),
        "rib34",
    )
    k.at().flat(
        smooth([(px, 222 + e, 127), (px, 214, 127), (px, 194, 116), (px, 180, u[2] + 8)], 4), 43.2, (-1, 0, 0), "rib34"
    )
    k.bar(r - 24, r + 24, 157.4, 169, 114, 121.6, "conn")
    k.bar(px - 26, px + 26, 168.6, 181, u[2] + 2.4, u[2] + 11.4, "conn")
    return [k.make("bits_ribdiskette", m["bits"])]


def plugs_board(m, arts):
    k = Kit(arts)
    x, y, _, _ln = lay.POWER
    for s in (-1, 1):
        k.at(x, y + s * 11.95, ZB + 4.2, 90).box(23.4, 7.0, 12.6, "natural")
    return [k.make("bits_plug12", m["bits"])]


PLUGS = {"disk": (21.0, 187.0, 86.6), "d525": (case.X(case.UPPER[1]) - 25, 164.0, 105.5), "d35": (13.5, 157.4, 117.5)}


def plugs_drives(m, arts):
    k = Kit(arts)
    for n, (x, y, z) in PLUGS.items():
        w, h = (12, 6) if n == "d35" else (21.4, 9.6)
        k.bar(x - w / 2, x + w / 2, y, y + (9 if n == "d35" else 15), z - h / 2, z + h / 2, "natural")
    return [k.make("bits_plugs", m["bits"])]


LED = {"power": (case.X(346.3), "ledgreen"), "disk": (case.X(330.4), "ledamber")}


def lamp_plugs(m, arts):
    k = Kit(arts)
    for n in ("J24", "J25"):
        x, y = lay.at(*lay.LAMPS[n])
        k.at(x, y, ZB + 2.6).box(5.4, 2.7, 9.0, "natural" if n == "J24" else "black")
    return [k.make("bits_lampplugs", m["bits"])]


# --- chassis ----------------------------------------------------------------------------------


def chassis(m, arts):
    """The closed model's tray with what the cover used to hide; frame, clips and rear box: valuepoint_frame.py."""
    z = m["zinc"]
    out = [o for o in case.chassis(m) if not o.name.startswith(("traywall", "fill_", "frontframe"))]
    out += fr.frame(m, arts) + fr.rearbox(m, arts)
    y0, y1 = 21.0, 416.6
    for s in (-1, 1):  # stepped side of the tray: the folds of the cover slide in the step
        p = [
            (187.4, 3.2),
            (188.3, 3.2),
            (188.3, 4.9),
            (199.1, 4.9),
            (199.1, 17),
            (198.2, 17),
            (198.2, 5.8),
            (187.4, 5.8),
        ]
        out.append(geo.prism("trayside", [(s * a, b) for a, b in p][::s], "y", y0 + 1, y1, z))
    out.append(geo.box("siderail", (5.0, 357, 12), (194.2, 232.5, 66), z, 0.6, 1))
    k = Kit(arts)
    f = fr.F1 + 0.3
    for i, q in enumerate(lay.SLOT_Z):  # stepped guide for the front ends of long cards
        d = 12 + 7 * i
        k.bar(-158, -124, f, f + d, q - 8.6, q + 9.2, "cream")
        k.bar(-157.6, -124.4, f + d - 5, f + d + 0.1, q - 1.6, q + 1.4, "conn")
    k.bar(-154, -128, f, f + 18, 28, 40, "cream")
    for x, col in LED.values():
        k.bar(x - 4.4, x + 4.4, fr.F0 - 6, f + 4, 5.2, 14, "natural")
        k.at(x, fr.F0 - 6, 9.6, 0, 0, 90).tube([(2.4, -1), (2.4, 4.0), (1.6, 5.0)], col, "z", 10)
    for x, y in ((58, 250), (150, 250)):  # tabs that hold the supply
        k.bar(x - 9, x + 9, y, y + 5, 3.2, 11, "plate")
    out.append(k.make("bits_chassis", m["bits"]))
    return out


def leads(at):
    """Loose wires, drawn by the player: they stretch as the parts move. `at` moves a point to the desk frame."""
    red, black, yellow, blue, white, orange, green = (
        "#c03a3a",
        "#1c1c1e",
        "#d8b838",
        "#4080c4",
        "#d8d4c8",
        "#d0703a",
        "#3f9c50",
    )
    x0, _, y0, *_ = lay.PSU
    px, py, *_ = lay.POWER
    out = [
        {
            "wires": [black],
            "r": 4.6,
            "a": op.end("psu", at((93, y0 - 5, 62)), (0.7, -0.3, -0.65), (0, 0, 0)),
            "b": op.end("power_switch", at((172, 71, 16)), (0, 1, 0), (0, 0, 0)),
        }
    ]
    # rear end first: orange, red, yellow, blue, two black; two black, white, three red at the front end
    for s, wires in ((1, [black, black, blue, yellow, red, orange]), (-1, [red, red, red, white, black, black])):
        out.append({"wires": wires, "r": 1.0, "a": op.end("psu", at((x0 - 2, y0 + 11 + s, 77.5 + s * 2.2)), (-0.35, 0.5, 1), (0, 0.9, 0.5)),
                    "b": op.end("plugs_board", at((px, py + s * 11.95, ZB + 16.6)), (0, 0, 1), (0, 3.7, 0))})  # fmt: skip
    for n, z in (("disk", 75), ("d525", 72), ("d35", 77)):
        x, y, h = PLUGS[n]
        small_ = n == "d35"
        out.append({"wires": [yellow, black, black, red], "r": 0.7 if small_ else 1.0, "a": op.end("psu", at((x0 - 2, y0 + 6, z)), (-0.1, -1, 0.1) if n == "d525" else (-0.3, -1, 0.5), (0, 0.5, 0.9)),
                    "b": op.end("plugs_drives", at((x, y + (9 if small_ else 15), h)), (0, 1, 0), (2.5 if small_ else 5.0, 0, 0))})  # fmt: skip
    for n, j, c in (("power", "J24", green), ("disk", "J25", yellow)):
        x, y = lay.at(*lay.LAMPS[j])
        out.append({"wires": [c, c], "r": 0.7, "a": op.end("chassis", at((LED[n][0], fr.F1 + 4.3, 8)), (0, 1, 0), (1.6, 0, 0)),
                    "b": op.end("cable_lamps", at((x, y, ZB + 11.8)), (0, -0.4, 1), (1.6, 0, 0))})  # fmt: skip
    return out
