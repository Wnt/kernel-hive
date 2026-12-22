"""M477fdw, rear: socket column, telephone pair, mains inlet, cooling slots, and the seated leads.
Every position is measured in 137843638343/03; the insides of the sockets are the connectors' standard sizes."""

import math

import geo
import ports as pt
from machines.m477_case import YB, X, block, cuts, sign

NET = (-187.9, 218.0)
INLET = (159.0, 67.0)
IO = YB - 5.0  # floor of the socket recess: level with the case at its outer edge, where the corner curves away
TEL = YB - 7.6
VENTS = (  # z0, z1, open slots, blind grooves
    (270.5, 290.0, (174.0, 168.3, 162.6), (156.9, 151.9, 147.2)),
    (90.0, 105.0, (174.6, 169.0), (163.5, 158.4, 153.4, 148.6)),
    (19.0, 43.8, (175.0, 169.0, 163.0), (157.4, 152.6, 148.0)),
)


def cut_shell(shell, m):
    """Openings of the rear corners, cut through the wall; returns the parts that sit behind them."""
    out = []
    for z0, z1, holes, blind in VENTS:
        geo.cut(shell, [block(x - 1.0, x + 1.0, YB - 6, YB + 3, z0, z1) for x in holes])
        geo.cut(shell, [block(x - 0.5, x + 0.5, YB - 0.9, YB + 3, z0, z1) for x in blind])
        out.append(block(min(holes) - 4, max(holes) + 4, YB - 6.5, YB - 6, z0 - 3, z1 + 3, m["black"], 0, "fill_vent"))
    x, z = INLET
    cuts(shell, block(x - 10.2, x + 10.2, YB - 6, YB + 3, z - 14.2, z + 14.2))
    cuts(shell, block(-230, -176.2, YB - 26, YB + 3, 197, 276), block(-230, -156, YB - 26, YB + 3, 299, 327.4))
    return out


def pad(m, name, x1, z0, z1):
    """Piece of the rear corner, true to its 22 mm radius, for a recess to be cut into."""
    arc = [(-X + 22 - 22 * math.sin(t), YB - 22 + 22 * math.cos(t)) for t in (math.pi / 2 * i / 10 for i in range(11))]
    return geo.prism(name, [(x1, YB), *arc, (-X, YB - 26), (-X + 2.5, YB - 26), (-X + 2.5, YB - 16), (x1, YB - 16)], "z", z0, z1, m["white"])


def io_plate(m, arts):
    """Moulded insert with USB host, USB device and Ethernet."""
    ob = pad(m, "ioplate", -176.2, 197, 276)
    cuts(ob, geo.prism("c", [(px - 196.6, pz + 236.5) for px, pz in geo.rrect(38.6, 76, 2, 3)], "y", IO, YB + 9, None))
    cuts(ob, block(-189.3, -180.6, YB - 20, YB + 3, 248.4, 265.2), block(-192.3, -180.4, YB - 20, YB + 3, 230.8, 244.8), block(-195.7, -180.0, YB - 20, YB + 3, 210.0, 226.0))
    out = [ob]
    y = IO - 0.9
    out.append(block(-197, -179, YB - 16.6, YB - 16.1, 201, 272, m["black"], 0, "fill_io"))
    # USB type A, on end
    x, z = -184.95, 256.8
    out += _shell("usba", geo.rrect(6.0, 14.2, 0.5, 2), geo.rrect(5.1, 13.3, 0.4, 2), x, z, y, m["steel"])
    out.append(block(x - 1.7, x + 0.1, y - 9, y - 0.8, z - 5.6, z + 5.6, m["black"], 0.2, "usbat", 1))
    for i in range(4):
        out.append(block(x + 0.1, x + 0.32, y - 8, y - 1.6, z - 4.0 + i * 2.5, z - 3.0 + i * 2.5, m["gold"], 0, "pin"))
    # USB type B, its two cut corners to the viewer's right
    x, z = -186.35, 237.8
    o = [(-4.7, -3.0), (-3.0, -5.0), (5.0, -5.0), (5.0, 5.0), (-3.0, 5.0), (-4.7, 3.0)]
    big = [(px * 1.0, pz * 1.0) for px, pz in o]
    small = [(px * 0.91, pz * 0.91) for px, pz in o]
    out += _shell("usbb", big, small, x, z, y - 0.4, m["steel"])
    out.append(block(x - 1.4, x + 1.8, y - 9, y - 1.6, z - 2.7, z + 2.7, m["black"], 0.3, "usbbt", 1))
    for sx in (-1.55, 1.8):
        for sz in (-1.25, 1.25):
            out.append(block(x + sx, x + sx + 0.15, y - 8, y - 2.4, z + sz - 0.5, z + sz + 0.5, m["gold"], 0, "pin"))
    # Ethernet, lying on its side: catch and the two lamps to the viewer's right
    x, z = NET
    jack = pt.rj45(m, 0, 0, 0, 13.6, 13.6, "black")
    jack += [block(-7.3, 7.3, -10, 0.1, 6.5, 7.2, m["steel"], 0, "rjframe"), *(block(min(q * 6.6, q * 7.3), max(q * 6.6, q * 7.3), -10, 0.1, -2.6, 6.5, m["steel"], 0, "rjframe") for q in (-1, 1))]
    for lamp in (-6.3, 6.3):
        jack.append(block(lamp - 1.2, lamp + 1.2, -0.3, 0.15, -6.6, -5.0, m["led" if lamp < 0 else "green"], 0, "lamp"))
    for q in jack:
        geo.move(q, (x, y, z), (0, 90, 0))
    out += jack
    out.append(sign(m, arts, "usb", 4.2, (-188.6, IO + 0.06, 270.0), (-1, 0, 0)))
    out.append(sign(m, arts, "net", 6.6, (-188.6, IO + 0.06, 203.6), (-1, 0, 0)))
    return out


def _shell(name, a, b, x, z, y, mat, deep=9.0):
    lp = [(a, y - deep), (a, y), (b, y), (b, y - deep)]
    return [pt.turned(name, lp, mat, x, z)]


def telephone(m, arts):
    """Pair of RJ-11 sockets in a hollow with bevelled ends; the outer one keeps its white stopper."""
    y = TEL
    ob = pad(m, "telplate", -156, 299, 327.4)
    dish = [geo.xz(geo.rrect(x1 + 225, h, 1.2, 3, (x1 - 225) / 2, 312.6), q) for x1, h, q in ((-157.0, 26.4, YB + 3), (-157.6, 24.4, YB), (-158.6, 17.6, y))]
    cuts(ob, geo.loft("c", dish, None), block(-191.7, -159.4, YB - 20, YB + 6, 304.2, 319.4))
    out = [ob, block(-193, -158, YB - 16.6, YB - 16.1, 303, 321, m["black"], 0, "fill_tel")]
    f = y - 1.4
    for x in (-168.8, -181.4):
        jack = geo.box("rj11", (12.4, 9, 14.4), (x, f - 4.5, 304.6), m["black"], 0.4, 1)  # catch slot up, contacts down
        o = [(-4.9, -3.6), (4.9, -3.6), (4.9, 2.9), (1.8, 2.9), (1.8, 5.1), (-1.8, 5.1), (-1.8, 2.9), (-4.9, 2.9)][::-1]
        cuts(jack, geo.prism("c", [(x + px, 312.4 + pz) for px, pz in o], "y", f - 8, f + 3, None))
        out.append(jack)
        for i in range(4):
            c = x + (i - 1.5) * 1.02
            out.append(block(c - 0.22, c + 0.22, f - 7.5, f - 1.6, 309.1, 309.5, m["gold"], 0, "pin"))
    x = -181.4
    stop = block(x - 5.6, x + 5.6, f - 7, f + 1.6, 306.8, 318.0, m["foam"], 0.7, "stopper")
    out.append(stop)
    for q in (-1.5, 1.5):
        out.append(block(x + q - 0.6, x + q + 0.6, f + 1, f + 3.0, 308.4, 316.6, m["foam"], 0.4, "stopper", 1))
    for q in (-6.1, 6.1):
        out.append(block(x + q - 0.8, x + q + 0.8, f - 6, f + 0.8, 309.5, 312.5, m["foam"], 0.3, "stopper", 1))
    out.append(sign(m, arts, "tel", 7.0, (-197.6, y + 0.06, 312.8), (-1, 0, 0)))
    return out


def inlet(m):
    """C14 inlet standing on its side, cut corners to the viewer's right."""
    lip, hole = pt.iec_outline(28.2, 20.2, 5.4), pt.iec_outline(25.2, 17.4, 4.8)
    st = [(lip, -14), (lip, 0.5), (hole, 0.5), (hole, -14)]
    out = [pt.turned("inlet", st, m["black"]), pt.plate("inletback", hole, 0, 0, -13.8, m["black"])]
    out += pt.blades(m, 0, 0, 0)
    for q in out:
        geo.move(q, (INLET[0], YB, INLET[1]), (0, 90, 0))
    return out


# --- leads -----------------------------------------------------------------


def leads(m):
    x, z = INLET
    out = [geo.move(pt.iec_plug(m, 0, 0, YB + 0.5, mat="cord"), (x, 0, z), (0, 90, 0))]
    y = YB + 58
    out.append(geo.tube("mains", [(x, y - 1, z), (x, y + 14, z - 3), (x + 1, y + 34, 34), (x + 6, y + 46, 8), (x + 14, y + 66, 3.6), (x + 22, y + 120, 3.6)], 3.6, m["cord"], 8, 6))
    # network lead: clear plug with its catch to the viewer's right, short boot
    x, z = NET
    f = IO - 0.9
    plug = [block(-5.8, 5.8, f - 9, f + 9.5, -3.6, 4.3, m["lead"], 0.4, "rjplug", 1), block(-3.0, 3.0, f - 8, f + 7, -5.9, -4.8, m["lead"], 0.3, "rjcatch", 1)]
    plug.append(pt.grip("rjboot", [(11.8, 8.2, 1.2, f + 8), (11.8, 8.2, 1.2, f + 13), (9, 7.6, 2.6, f + 17), (7.4, 7.2, 3.4, f + 28)], m["cord"], 0, 0.3))
    for q in plug:
        geo.move(q, (x, 0, z), (0, 90, 0))
    out += plug
    y = f + 27
    out.append(geo.tube("network", [(x, y, z), (x, y + 12, z - 1), (x - 1, y + 38, z - 24), (x - 2, y + 52, 110), (x - 2, y + 56, 30), (x + 2, y + 66, 3.0), (x + 10, y + 100, 2.8), (x + 14, y + 150, 2.8)], 2.8, m["cord"], 8, 6))
    return out
