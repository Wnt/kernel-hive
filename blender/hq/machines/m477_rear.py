"""M477fdw, rear: socket column, telephone pair, mains inlet, cooling slots, and the seated leads.
Every position is measured in 137843638343/03; the insides of the sockets are the connectors' standard sizes."""

import math

import geo
import ports as pt
from geo import Vector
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
        geo.cut(shell, [block(x - 1.0, x + 1.0, YB - 6, YB + 3, z0, z1) for x in holes], m["black"])
        geo.cut(shell, [block(x - 0.5, x + 0.5, YB - 0.9, YB + 3, z0, z1) for x in blind])
        out.append(block(min(holes) - 4, max(holes) + 4, YB - 3.1, YB - 2.6, z0 - 3, z1 + 3, m["black"], 0, "fill_vent"))
    x, z = INLET
    edge = pt.iec_outline(28.9, 20.9, 5.6)
    cuts(shell, geo.move(geo.loft("c", [geo.xz(edge, -6), geo.xz(edge, 3)], None), (x, YB, z), (0, 90, 0)))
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


def lead(name, pts, rad, mat, n=10, turn=5.5, longest=45.0):
    """As in sam_psu.py. Cable through pts without pinches: a centripetal Catmull-Rom curve, cut anew where it has turned `turn` degrees or
    run `longest` mm, and a ring of n carried along it without twist."""
    p = [Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    fine = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):
        t = [0.0]
        for u, v in ((a, b), (b, c), (c, d)):
            t.append(t[-1] + math.sqrt((v - u).length))
        for i in range(40):
            s = t[1] + (t[2] - t[1]) * i / 40
            k = [q + (r - q) * ((s - t[j]) / (t[j + 1] - t[j])) for j, (q, r) in enumerate(((a, b), (b, c), (c, d)))]
            k = [k[j] + (k[j + 1] - k[j]) * ((s - t[j]) / (t[j + 2] - t[j])) for j in (0, 1)]
            fine.append(k[0] + (k[1] - k[0]) * ((s - t[1]) / (t[2] - t[1])))
    fine.append(p[-2])
    way = [(fine[min(i + 1, len(fine) - 1)] - fine[max(i - 1, 0)]).normalized() for i in range(len(fine))]
    keep, run, bent = [0], 0.0, 0.0
    for i in range(1, len(fine)):
        run += (fine[i] - fine[i - 1]).length
        bent += math.degrees(way[i].angle(way[i - 1], 0.0))
        if bent >= turn or run >= longest or i == len(fine) - 1:
            keep.append(i)
            run = bent = 0.0
    side = way[0].orthogonal().normalized()
    loops = []
    for i in keep:
        side = (side - way[i] * side.dot(way[i])).normalized()
        up = way[i].cross(side)
        loops.append([fine[i] + (side * math.cos(math.tau * j / n) + up * math.sin(math.tau * j / n)) * rad for j in range(n)])
    ob = geo.loft(name, loops, mat)
    geo.shade(ob, math.radians(60))
    return ob


def moulded(name, stations, mat, seg=6):
    """Plug body as ports.grip, with finer corners: (width, height, radius, y) stations."""
    ob = geo.loft(name, [geo.xz(geo.rrect(w, h, min(r, w * 0.495, h * 0.495), seg), y) for w, h, r, y in stations], mat)
    geo.shade(ob, math.radians(50))
    return ob


def ribbed(d0, d1, y0, y1, n):
    """Stations of a round strain relief: soft shallow grooves between n ribs, tapering from d0 to d1."""
    out, step = [], (y1 - y0) / n
    for i in range(n):
        for t, k in ((0.0, 0.92), (0.12, 0.98), (0.24, 1.0), (0.7, 1.0), (0.82, 0.98), (0.94, 0.92)):
            d = (d0 + (d1 - d0) * (i + t) / n) * k
            out.append((d, d, d, y0 + (i + t) * step))
    return out


def eased(a, b, n=7):
    """Stations from a to b on a smooth S."""
    return [tuple(p + (q - p) * (t * t * (3 - 2 * t) if i < 3 else t) for i, (p, q) in enumerate(zip(a, b, strict=True))) for t in (k / n for k in range(1, n + 1))]


def leads(m):
    x, z = INLET
    y = YB + 0.5
    s = [(23.5, 16.5, 3, y - 6), (23.5, 16.5, 3, y + 2.6), (24.2, 18.7, 4, y + 3), (25, 19.5, 4.4, y + 3.8), (25, 19.5, 4.6, y + 15)]
    s += eased(s[-1], (12.6, 12.6, 6.3, y + 38)) + ribbed(11.6, 8.8, y + 38.4, y + 58, 6)
    out = [geo.move(moulded("iecplug", s, m["cord"]), (x, 0, z), (0, 90, 0))]
    e = YB + 56
    r, t = 36.0, math.acos(1 - (z - 3.6) / 72)  # two equal arcs from the inlet's height down to the table
    way = [(r * math.sin(t * i / 6), z - r * (1 - math.cos(t * i / 6))) for i in range(7)]
    way += [(2 * r * math.sin(t) - a, z + 3.6 - c) for a, c in way[-2::-1]]
    way = [(-1.5, z), *way, (way[-1][0] + 40, 3.6), (way[-1][0] + 85, 3.6)]
    out.append(lead("mains", [(x + a * 0.13, e + a, c) for a, c in way], 3.6, m["cord"], 14))
    # network lead: clear plug with its catch to the viewer's right, short boot
    x, z = NET
    f = IO - 0.9
    plug = [block(-5.8, 5.8, f - 9, f + 9.5, -3.6, 4.3, m["lead"], 0.4, "rjplug", 2), block(-3.0, 3.0, f - 8, f + 7, -5.9, -4.8, m["lead"], 0.4, "rjcatch", 2)]
    s = [(11.0, 7.6, 1.6, f + 7.8), (11.8, 8.4, 2.0, f + 8.4), (11.8, 8.4, 2.2, f + 13)]
    plug.append(moulded("rjboot", s + eased(s[-1], (7.6, 7.6, 3.8, f + 24)) + ribbed(7.6, 6.8, f + 24.3, f + 31, 3), m["cord"]))
    for q in plug:
        geo.move(q, (x, 0, z), (0, 90, 0))
    out += plug
    e = f + 29
    r, q = 46.0, [math.pi / 2 * i / 6 for i in range(7)]
    way = [(-1.5, z), *((r * math.sin(a), z - r + r * math.cos(a)) for a in q), (r + 1, 130), (r + 1, 90)]
    way += [(2 * r + 1 - r * math.cos(a), 2.8 + r - r * math.sin(a)) for a in q] + [(2 * r + 40, 2.8), (2 * r + 80, 2.8)]
    out.append(lead("network", [(x + max(0.0, a - 40) * 0.12, e + a, c) for a, c in way], 2.8, m["cord"], 14))
    return out
