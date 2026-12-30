"""CBM 720: connector panel with everything on it, and the leads. Seen from behind +x is on the left. The connectors are those of the
CBM 610 (cbm610_rear), set on this machine's own places; the IEEE-488 plug is the one of the CBM 8032's lead."""

import commodore
import geo
from machines.cbm610 import rear as low
from machines.cbm710 import art as prints
from machines.cbm710 import case
from machines.cbm8032 import rear as cbm8032_rear
from machines.shared import cbm8050

try:
    from mathutils import Vector
except ImportError:
    Vector = None

Y = case.PANEL
UP = Y - low.Y
LEFT = (-1, 0, 0)
IEC, SWITCH, SERIAL = (-70.2, 50.9), (-119.0, 51.7), (-124.6, 17.9)
CASS, CART, IEEE = (-10.8, 36.9, 5.0, 17.7), (63.6, 134.0, 7.0, 25.9), (-93.0, -18.4, 5.0, 18.3)  # x0, x1, z0, z1
BOARD = 11.4  # underside of the main board
EDGE = {"cassette": (13.0, 6, (2,)), "ieee": (-55.7, 12, (3, 9))}


def back(parts):
    for o in parts:
        geo.move(o, (0, UP, 0))
    return parts


def panel(m, arts):
    sheet = geo.box("panel", (338, 1.2, 76.4), (0, Y - 0.6, -0.8), m["panel"], 0.0)
    lip = geo.box("panellip", (338, 14.4, 1.1), (0, Y - 7.3, -1.0), m["panel"], 0.0)
    holes = [
        geo.box("t", (x1 - x0, 6, z1 - z0), ((x0 + x1) / 2, Y - 0.6, z0), None, 0)
        for x0, x1, z0, z1 in (CASS, CART, IEEE)
    ]
    holes += [
        geo.box("t", (50, 6, 10.4), (SERIAL[0], Y - 0.6, SERIAL[1] - 5.2), None, 0),
        geo.prism("t", geo.rrect(28.4, 23.4, 1.0, 2, *IEC), "y", Y - 4, Y + 4, None),
    ]
    geo.cut(sheet, holes)
    o = [sheet, lip]
    # the power supply's own plate shows as a raised field round inlet and switch
    frame = geo.box("panel_plate", (90.0, 0.9, 38.2), (-85.0, Y + 0.45, 36.2), m["panel"], 0.25, 1)
    geo.cut(frame, [geo.prism("t", geo.rrect(28.4, 23.4, 1.0, 2, *IEC), "y", Y - 4, Y + 4, None)])
    o.append(frame)
    for x in (-46.0, -93.5):  # screws of the supply's plate
        o += case.low.screw(m, (x, Y + 0.9, IEC[1] - 0.5), "+y", 1.9)
    for x, z in ((162.5, 19.6), (-162.5, 19.6)):
        o += case.low.screw(m, (x, Y, z), "+y", 3.4)
    o += case.low.screw(m, (-31.0, Y, 25.6), "+y", 2.8)  # GND
    for t, size, w, x, z in prints.REAR:
        rect, asp = arts["t" + t]
        lift = 1.02 if t in "IO" else 0.12
        if t in "IO":
            continue  # on the rocker, see switch()
        o.append(geo.decal("d_t", w, w / asp, (x, Y + lift, z), LEFT, (0, 0, 1), m["decal"], rect))
    o.append(commodore.rounded(m, arts, "label720", 57.8, 28.5, 2.3, (8.1, Y + 0.16, 38.4), LEFT, (0, 0, 1)))
    o += back([*low.reset(m, 137.4, 55.6), *low.rs232(m, *SERIAL)])
    o += moved(low.audio(m), low.RCA_AT, (48.4, 16.4))
    o += moved([q for q in low.mains(m) if not q.name.startswith(("screw", "cross", "iecears"))], low.IEC_AT, IEC, 0.9)
    return [*o, *switch(m, arts)]


def moved(parts, was, now, lift=0.0):
    for o in parts:
        geo.move(o, (now[0] - was[0], UP + lift, now[1] - was[1]))
    return parts


def switch(m, arts):
    """Upright black rocker in a flat frame: I below, O above, as on the panels of a 710 and a 256-80."""
    x, z = SWITCH
    y = Y + 0.9
    lp = lambda w, h, d: geo.xz(geo.rrect(w, h, 0.8, 2, x, z), y + d)  # noqa: E731
    o = [
        geo.loft(
            "swbezel",
            [lp(14.4, 28.4, 0), lp(14.4, 28.4, 1.6), lp(13.6, 27.6, 2.1), lp(11.0, 21.6, 2.1), lp(11.0, 21.6, -2)],
            m["black"],
            False,
            True,
        )
    ]
    pts = [
        (y - 1.5, z - 10.5),
        (y + 5.6, z - 10.5),
        (y + 6.0, z - 9.4),
        (y + 2.9, z),
        (y + 1.6, z + 9.0),
        (y + 1.2, z + 10.5),
        (y - 1.5, z + 10.5),
    ]
    o.append(geo.prism("rocker", pts, "x", x - 5.2, x + 5.2, m["black"], 0.4, 2))
    for t, h, dz, d in (("I", 2.5, -6.2, 5.2), ("O", 2.4, 6.0, 2.24)):
        rect, asp = arts["t" + t]
        n = Vector((0, 1, 0.31 if t == "I" else 0.14)).normalized()
        o.append(geo.decal("d_t", h * asp, h, (x, y + d, z + dz), LEFT, Vector((0, -n.z, n.y)), m["decal"], rect))
    return o


def behind(m):
    """What is seen through the openings of the closed machine: stand-ins, left out when the case opens."""
    y = Y - 2.0
    o = [
        geo.box("fill_dark", (340, 1, 66), (0, Y - 46, 4), m["void"], 0),
        geo.box("fill_board", (300, 26, 1.6), (0, Y - 27, BOARD), m["pcb"], 0),
    ]
    for x, n, gaps in EDGE.values():
        o += low.contacts(m, x, BOARD, n, y, 0, 1, gaps)
    x, z, y = 101, 18.6, Y - 9
    o.append(geo.box("fill_cartsocket", (56, 14, 8.6), (x, y - 7, z - 4.3), m["black"], 0.4, 1))
    o.append(geo.box("fill_cartslot", (52, 0.4, 1.9), (x, y + 0.1, z - 0.95), m["void"], 0))
    for i in range(20):
        for s in (-1, 1):
            o.append(
                geo.box(
                    "fill_spring", (1.1, 0.5, 1.7), (x + (i - 9.5) * 2.54, y + 0.15, z + s * 2.2 - 0.85), m["gold"], 0
                )
            )
    return o


# --- leads, in the desk's frame ------------------------------------------------


def ieee_plug(m, at):
    """The CBM 8032's edge plug with its flat hood; returns the parts and where the cable leaves."""
    parts, end = cbm8032_rear.edge_hood(m)
    d = Vector(at) - Vector((cbm8032_rear.IEEE, cbm8032_rear.REAR - 1.0, cbm8032_rear.BOARD + 0.8))
    for o in parts:
        geo.move(o, d)
    return parts, tuple(Vector(end) + d)


def ieee_path(a, sock):
    z = 4.6
    x, y, h = sock
    return [a, (a[0], a[1] + 18, a[2] - 3), (a[0] + 8, a[1] + 46, z + 3), (a[0] + 44, a[1] + 74, z), (a[0] + 150, a[1] + 84, z), (a[0] + 280, a[1] + 76, z), (x - 110, y + 142, z),
            (x - 30, y + 128, z), (x + 14, y + 100, z + 3), (x + 34, y + 68, z + 26), (x + 40, y + 38, h - 42), (x + 34, y + 14, h - 12), (x + 16, y + 1, h - 1), (x, y, h)]  # fmt: skip


def mains_paths(c, d):
    """c, d: middles of the two inlets. Both cords end in a plug that lies on the desk behind the machines."""
    q = 3.8
    one = [(c[0], c[1] + 52, c[2]), (c[0] - 2, c[1] + 64, c[2] - 7), (c[0] - 14, c[1] + 84, 22), (c[0] - 44, c[1] + 94, q + 0.8), (c[0] - 84, c[1] + 98, q), (c[0] - 120, c[1] + 110, 5),
           (c[0] - 148, c[1] + 116, 15), (c[0] - 162, c[1] + 116, 18.9)]  # fmt: skip
    two = [(d[0], d[1] + 52, d[2]), (d[0] - 2, d[1] + 64, d[2] - 6), (d[0] + 12, d[1] + 84, 9), (d[0] + 44, d[1] + 98, q + 0.2), (d[0] + 110, d[1] + 104, q), (d[0] + 160, d[1] + 104, 6),
           (d[0] + 184, d[1] + 104, 15), (d[0] + 198, d[1] + 104, 18.9)]  # fmt: skip
    return one, two


def leads(m, pc, dx):
    """pc: where the computer's origin stands on the desk; dx: x of the drive's middle."""
    plug, a = ieee_plug(m, (pc[0] + EDGE["ieee"][0], pc[1] + Y - 1.0, pc[2] + BOARD + 0.8))
    hood, sock = cbm8050.plug(m)
    cbm8050.place(hood, dx)
    s = (sock[0] + dx, sock[1] + cbm8050.Y0, sock[2] + cbm8050.FEET)
    o = [*plug, *hood, geo.tube("ieeelead", ieee_path(a, s), 4.5, m["lead"], 8, 4)]
    c = (pc[0] + IEC[0], pc[1] + Y + 1.4, pc[2] + IEC[1])
    d = (cbm8050.INLET[0] + dx, cbm8050.INLET[1] + cbm8050.Y0 + 0.5, cbm8050.INLET[2] + cbm8050.FEET)
    o += [*low.c13(m, c), *low.c13(m, d)]
    one, two = mains_paths(c, d)
    o += [geo.tube("mainslead", p, 3.6, m["cable"], 8, 5) for p in (one, two)]
    o += low.schuko(m, (one[-1][0] - 36, one[-1][1], 18.9), 180)
    o += low.schuko(m, (two[-1][0] + 36, two[-1][1], 18.9), 0)
    return o


def far(m, pc, dx):
    k = m["case"]
    a = (pc[0] + EDGE["ieee"][0], pc[1] + Y + 39, pc[2] + BOARD + 0.8)
    _, y, z = cbm8050.SOCKET
    s = (cbm8050.SOCKET[0] + 49 + dx, cbm8050.ry(z) + 20.4 + cbm8050.Y0, z + cbm8050.FEET)
    c = (pc[0] + IEC[0], pc[1] + Y + 1.4, pc[2] + IEC[1])
    d = (cbm8050.INLET[0] + dx, cbm8050.INLET[1] + cbm8050.Y0 + 0.5, cbm8050.INLET[2] + cbm8050.FEET)
    one, two = mains_paths(c, d)
    o = [
        geo.tube("f", ieee_path(a, s), 4.6, k, 3, 2),
        geo.tube("f", one, 3.8, k, 3, 2),
        geo.tube("f", two, 3.8, k, 3, 2),
    ]
    o.append(geo.box("f", (74, 34, 14), (a[0], a[1] - 21, a[2] - 7), k, 0))
    o.append(geo.box("f", (62, 22, 20), (s[0] - 49, s[1], s[2] - 10), k, 0))
    for p in (c, d):
        o.append(geo.box("f", (25, 40, 18), (p[0], p[1] + 20, p[2] - 9), k, 0))
    for p, q in ((one, -1), (two, 1)):
        o.append(geo.box("f", (46, 34, 34), (p[-1][0] + q * 26, p[-1][1], 2), k, 0))
    return o
