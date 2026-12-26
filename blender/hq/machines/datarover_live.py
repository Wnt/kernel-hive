"""What opens on the DataRover 840: the Magic Bus door in the right end and the telephone door in the rear wall, with their sockets.
docs/lab/HQ-LIVE-PARTS.md; sources: datarover.sources.md, "Lamps and parts that open". Frame of datarover_layout.py.

The sockets here are stand-ins (names fill_...): in the open version those of the main board take their place.
The machine has no lamp. The two slots for PC Cards are shut by dummy cards, which come out only to make room for a card.
"""

import geo
from commodore_live import named
from machines import datarover_layout as lay
from machines.palm_unit import block

try:
    from mathutils import Vector
except ImportError:
    Vector = None

BUS = (-92.8, -15.4)  # middle of the Magic Bus port along the wall, and its height
BUS_PIN = (lay.W - 3.4, -26.7)  # x and z of the door's lower edge
TEL = (142.0, 162.4, -22.7, -8.8)  # the seat of the telephone door: x and z
TEL_PIN = (TEL[0] + 2.7, -0.85)  # x and y


def bus_bay(m, front, back, door):
    """Thins the door to a shell with a lip round the front corner, and puts the port behind it."""
    w = lay.W

    def within(d, y0):  # everything more than d behind the leaning outside of the door
        lean = [(w - (0.244 * (lay.SEAM - z) if z < lay.SEAM else 0.036 * (z - lay.SEAM)) - 0.25 - d, z) for z in (-30, lay.SEAM, -5)]
        return geo.prism("c", [(w - 12, -30), *lean, (w - 12, -5)], "y", y0, -80, None)

    for ob in door:
        geo.cut(ob, [within(1.4, -102.1)])
        geo.cut(ob, [within(3.0, -110)])
    for ob in (front, back):
        geo.cut(ob, [block("c", (w - 13, -98.6, -26.6), (w - 5, -86.4, -9.3), None)], m["jack"])
    y, z = BUS
    a, h, c = 5.4, 3.5, 1.9  # half width, half height, cut corners on the upper side

    def shell(d):
        return [(y - a + d, z - h + d), (y + a - d, z - h + d), (y + a - d, z + h - c), (y + a - c, z + h - d), (y - a + c, z + h - d), (y - a + d, z + h - c)]

    rings = [[Vector((x, p, q)) for p, q in shell(d)] for x, d in ((w - 12.9, 0), (w - 3.8, 0), (w - 3.8, 0.35), (w - 10.5, 0.35))]
    out = [geo.loft("fill_bus", rings, m["steel"], False, False)]
    out.append(geo.loft("fill_bus", [[Vector((x, p, q)) for p, q in shell(0.3)] for x in (w - 12.8, w - 10.2)], m["void"]))
    out.append(geo.prism("fill_bus", geo.rrect(7.8, 2.9, 0.9, 2, y, z + 0.3), "x", w - 10.4, w - 5.0, m["jack"]))
    for i in range(7):  # contacts above and below the tongue
        p = y - 2.91 + 0.97 * i
        out += [block("fill_bus", (w - 9.5, p - 0.24, z + 0.3 + s * 1.55 - 0.16), (w - 4.85, p + 0.24, z + 0.3 + s * 1.55 + 0.16), m["gold"]) for s in (-1, 1)]
    return out


def tel_bay(m, front, back):
    """The socket behind the telephone door, its four contacts on the side of the back light switch."""
    x0, x1, z0, z1 = TEL
    for ob in (front, back):
        geo.cut(ob, [block("c", (x0 + 5.6, -15, z0 + 1.2), (x1 - 1.2, -1.2, z1 - 1.4), None)], m["jack"])
        geo.cut(ob, [block("c", (x0 + 0.7, -3.0, z0), (x0 + 5.8, -1.2, z1), None)], m["jack"])  # room for the comb of the hinge
    out = [block("fill_tel", (x1 - 6.4, -7.0 - 0.3, q - 0.24), (x1 - 1.3, -7.0, q + 0.24), m["gold"]) for q in (-17.4, -16.3, -15.2, -14.1)]
    for lo, hi in ((z0 + 1.1, z0 + 3.4), (z1 - 3.6, z1 - 1.3)):  # the socket narrows towards the catch of the plug
        out.append(block("fill_tel", (x0 + 5.5, -14.9, lo), (x0 + 9.4, -2.0, hi), m["jack"]))
    return out


def controls(body, lean):
    """The parts stand on the desk already; `lean` took them there."""
    turn = lean.to_3x3()

    def door(names, at, axis, deg, name):
        return {"of": "system", "parts": named(body, *names), "at": tuple(lean @ Vector(at)), "name": name,
                "open": {"axis": tuple(turn @ Vector(axis)), "deg": deg, "time": 0.35}}  # fmt: skip

    return {
        "door_bus": door(("bus_door",), (BUS_PIN[0], BUS[0], BUS_PIN[1]), (0, 1, 0), 100, "Door of the Magic Bus port"),
        "door_tel": door(("tel_door", "d_handset"), (*TEL_PIN, -15.7), (0, 0, 1), 105, "Door of the telephone socket"),
    }
