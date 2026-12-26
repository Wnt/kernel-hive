"""Bottom cover of the ImageWriter with its connector panel, and the plugs of the two cables. Case frame; +y looks out of the rear."""

import geo
import ports
from machines import imagewriter_layout as lay
from machines.imagewriter_case import hole, slab
from parts import wide


def bottom_cover(m, arts):
    x0, x1, z1 = lay.ZONE
    y = lay.PANEL_Y
    out = [slab(m, "bot", 3.2, lay.W - 3.2, 3.2, 270, 0, 2.4, "case", 0.6, 1), slab(m, "bot", 3.2, lay.W - 3.2, 270, 281.8, 0, 1.9, "case", 0)]
    pan = slab(m, "bot_panel", x0 + 0.3, x1 - 0.3, y - 2.2, y, 1.9, z1 - 0.3, "grey", 0)
    geo.cut(pan, [hole(lay.DB25[0] - 23.6, lay.DB25[0] + 23.6, y - 5, y + 5, lay.DB25[1] - 6.6, lay.DB25[1] + 6.6)], m["dark"])
    outline = ports.iec_outline(28, 20.6, 5)
    geo.cut(pan, [geo.prism("c", ports.at(outline, *lay.INLET), "y", y - 5, y + 5, None)], m["dark"])
    geo.cut(pan, [geo.cylinder("c", 7.6, y - 5, y + 5, "y", None, lay.FUSE, 20)], m["dark"])
    out += [pan, slab(m, "fill_panel", x0 + 1, x1 - 1, y - 9, y - 8, 3, z1 - 1, "dark")]
    a, b, lo, hi = lay.PLATE
    out.append(slab(m, "bot_plate", a, b, y, y + 1.4, lo, hi, "grey", 0.4, 1))
    out.append(wide(m, arts, "rating", b - a - 2, ((a + b) / 2, y + 1.48, (lo + hi) / 2), (-1, 0, 0), (0, 0, 1)))
    # serial socket: DB-25 with pins, on a steel flange in its opening
    x, z = lay.DB25
    out.append(ports.plate("ser_flange", geo.rrect(53, 12.6, 0.6, 1), x, z, y - 0.6, m["steel"]))
    for o in ports.dsub(m, arts, 25, x, z, y - 0.6, male=True):
        o.name = "ser_" + o.name.split(".")[0]
        out.append(o)
    # fuse holder with its slotted cap
    x, z = lay.FUSE
    c = ports.circle
    out.append(ports.turned("fuse", [(c(7.4, 20), y - 3), (c(7.4, 20), y + 1.2), (c(6.6, 20), y + 1.8), (c(5.7, 20), y + 1.8), (c(5.7, 20), y + 5.2),
                                     (c(5.0, 20), y + 5.8)], m["black"], x, z, False, True))  # fmt: skip
    out.append(geo.box("fuse_slot", (8.4, 0.3, 1.2), (x, y + 5.85, z - 0.6), m["dark"], 0))
    # mains inlet with its two screws
    x, z = lay.INLET
    o, i = ports.iec_outline(27.4, 20, 5), ports.iec_outline(24.5, 17, 4.4)
    wing = ports.rounded([(24.5, 4.5), (24.5, -4.5), (14.5, -11.6), (-14.5, -11.6), (-24.5, -4.5), (-24.5, 4.5), (-14.5, 11.6), (14.5, 11.6)], 3.5, 1)
    flange = geo.prism("inlet_flange", ports.at(wing, x, z), "y", y, y + 2.4, m["black"])
    geo.cut(flange, [geo.prism("c", ports.at(i, x, z), "y", y - 5, y + 9, None)], m["black"])
    out += [flange, ports.turned("inlet", [(o, y - 6), (o, y - 0.1), (i, y - 0.1), (i, y - 13)], m["black"], x, z, False, True)]
    for b in ports.blades(m, x, z, y - 2):
        b.name = "inlet_blade"
        out.append(b)
    for s in (-1, 1):
        for q in ports.screw(m, arts, x + s * 20, z, y + 2.4, 2.9, 1.5):
            q.name = "inlet_" + q.name.split(".")[0]
            out.append(q)
    for fx, fy in ((30, 28), (368, 28), (30, 256), (368, 256)):
        out.append(geo.cylinder("foot", 9.5, -lay.FEET, 0.4, "z", m["black"], (fx, fy), 24, 0.9))
    return out


def cables(m):
    """The mains cord and the end of the cable to the Macintosh, both cut off behind the printer. They pass under
    the paper and turn to the left, where the Macintosh stands."""
    y, x, z = lay.PANEL_Y, *lay.INLET
    out = [ports.iec_plug(m, x, z, y + 2.2, mat="black")]
    desk = -lay.FEET + 3.6
    out.append(geo.tube("cord", [(x, y + 57, z), (x, y + 72, z - 3), (x - 2, y + 92, desk + 9), (x - 6, y + 112, desk + 0.6), (x - 13, y + 134, desk), (x - 22, y + 150, desk)], 3.5, m["black"], 10, 5))
    x, z = lay.DB25
    out += ports.dsub_plug(m, x, z, y - 0.6, 53.6, 15.6, 30, "cable", cord=7.4)
    out.append(geo.tube("cord", [(x, y + 43, z), (x - 1, y + 56, z - 3), (x - 9, y + 72, desk + 10), (x - 30, y + 86, desk + 1), (x - 80, y + 96, desk), (x - 150, y + 104, desk), (x - 200, y + 122, desk), (x - 230, y + 150, desk)], 3.4, m["cable"], 10, 5))
    return out
