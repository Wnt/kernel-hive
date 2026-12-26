"""Units of the Symbolics 3600 seen only when it is opened: tape drive, NanoFEP board, paddle cards, power supplies and power control box.
Which units there are, where they stand and what they feed is from the field maintenance manual of 1986; their shapes are ESTIMATES."""

import geo

from machines import symbolics3600_layout as lay
from machines.symbolics3600_shape import panhead, slab

SHELF_Z = 453.0


def shelf(m):
    """Carrier of the supplies over the drive, part of the frame."""
    out = [slab("supply_shelf", -240, 240, 72, 300, SHELF_Z - 3, SHELF_Z, m["zinc"])]
    return out + [slab("supply_shelf", -240, 240, 298, 300, SHELF_Z - 18, SHELF_Z - 3, m["zinc"])]


def panel_foot(m):
    """Two angles that carry the front panel on the roof of the inner cabinet."""
    y = lay.RECESS_Y
    out = []
    for x in (-235.0, 240.0):
        out += [
            slab("panel_foot", x - 14, x + 14, y + 5, y + 7, lay.DOOR + 0.2, 1530, m["zinc"]),
            slab("panel_foot", x - 14, x + 14, y + 5, y + 46, lay.DOOR + 0.2, lay.DOOR + 2.2, m["zinc"]),
        ]
    return out


def tape(m, arts):
    """Drive for quarter-inch cartridges behind the slot, on its bracket."""
    x0, x1, z0, z1 = -213.0, -17.0, 1540.0, 1632.0
    y0, y1 = lay.RECESS_Y + 18.0, -150.0
    out = [
        slab("tape", x0, x0 + 2, y0, y1, z0, z1, m["steel"]),
        slab("tape", x1 - 2, x1, y0, y1, z0, z1, m["steel"]),
        slab("tape", x0 + 2, x1 - 2, y0, y1, z0, z0 + 2, m["steel"]),
    ]
    out += [
        slab("tape_front", x0 + 2, x1 - 2, y0, y0 + 3, z0 + 2, 1570, m["black"]),
        slab("tape_front", x0 + 2, x1 - 2, y0, y0 + 3, 1600, z1, m["black"]),
    ]
    out += [
        slab("tape_board", x0 + 6, x1 - 6, y0 + 14, y1 - 6, z1 - 10, z1 - 8, m["pcb"]),
        slab("tape_bay", x0 + 10, x1 - 10, y0 + 4, y0 + 160, 1566, 1569, m["grey"]),
    ]
    chips = [(a, a + 8, b, b + 19, z1 - 8, z1 - 4.6, 0) for a in range(-198, -40, 19) for b in range(-370, -190, 34)]
    out.append(turned_up(m, chips))
    out += [
        geo.cylinder("tape_motor", 23, z0 + 3, z0 + 28, "z", m["black"], (-115, -205), 22, 1.5),
        geo.cylinder("tape_puck", 9, z0 + 28, z0 + 40, "z", m["rubber"], (-115, -205), 18, 1.0),
    ]
    out += [slab("tape_plug", -90, -36, y1 - 9, y1, z1 - 8, z1 + 1, m["blue"], 0.6, 1)]
    for x in (x0 + 12, x1 - 12):
        out.append(slab("tape_leg", x - 10, x + 10, y0 + 40, y1 - 30, lay.DOOR + 0.2, z0, m["zinc"]))
    return out


def turned_up(m, items):
    """Chips lying on a level board: boxes with their open side down."""
    bm = geo.bmesh.new()
    for x0, x1, y0, y1, z0, z1, _k in items:
        v = [bm.verts.new((x, y, z)) for z in (z0, z1) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for q in ((4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)):
            bm.faces.new([v[i] for i in q])
    return geo._link("bits_flat", bm, m["cap"])


def rearward(m, name, items, y):
    """Chips on a board that looks to the rear: (x0, x1, z0, z1, height, colour)."""
    bm = geo.bmesh.new()
    mats = [m[c] for c in ("cap", "white", "maroon", "yellow", "steel", "blue")]
    for x0, x1, z0, z1, t, k in items:
        v = [bm.verts.new((x, q, z)) for q in (y, y + t) for x, z in ((x0, z0), (x1, z0), (x1, z1), (x0, z1))]
        for q in ((7, 6, 5, 4), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3)):
            bm.faces.new([v[i] for i in q]).material_index = k
    ob = geo._link("bits_" + name, bm, mats[0])
    for c in mats[1:]:
        ob.data.materials.append(c)
    return ob


def nanofep(m):
    """The small computer behind the front panel, with its Intel 8749."""
    y = lay.RECESS_Y + 26.0
    x0, x1, z0, z1 = 20.0, 226.0, 1540.0, 1626.0
    items = [
        (120, 172, 1572, 1587, 4.5, 2),
        (138, 153, 1576, 1583, 4.7, 1),
        (30, 66, 1546, 1553, 9, 1),
        (178, 220, 1546, 1554, 10, 5),
    ]
    items += [(34 + 27 * i, 54 + 27 * i, 1594 + 14 * k, 1601 + 14 * k, 3.6, 0) for i in range(7) for k in range(2)]
    items += [(34 + 27 * i, 54 + 27 * i, 1562, 1569, 3.6, 0) for i in range(3)] + [
        (186, 196, 1562 + 9 * i, 1566 + 9 * i, 3, 3) for i in range(3)
    ]
    out = [slab("nano", x0, x1, y - 1.6, y, z0, z1, m["pcb"], 0.4, 1), rearward(m, "nano", items, y)]
    # legs forward to the panel, clear of the keys' housings
    return out + [
        geo.cylinder("nano_post", 2.6, y - 20.2, y - 1.6, "y", m["steel"], (x, z), 8)
        for x in (x0 + 6, x1 - 6)
        for z in (z0 + 5, z1 - 5)
    ]


def paddle(m, which):
    """Card on the rear pins of the backplane, whose flat cables run on to the I/O panel: 0 = I/O, 1 = front end."""
    x = (lay.CARDS["io"], lay.CARDS["fe"])[which]
    y = lay.BACKPLANE + 13.0
    a, b = ((1048, 1262), (944, 1140))[which]
    out = [slab("paddle", x - 16, x + 16, y - 1.6, y, a, b, m["pcb"], 0.4, 1)]
    for c, d in lay.DINS:
        if c >= a and d <= b + 1:
            out.append(slab("paddle_socket", x - 6, x + 6, y - 9, y - 1.6, c + 1, d - 1, m["cap"], 0.4, 1))
    n = 4 if which == 0 else 3
    step = (b - a) / n
    items = [(x - 5, x + 5, a + step * i + 6, a + step * i + step - 6, 9, 0) for i in range(n)]
    items += [(x - 3, x + 3, a + step * i + 9, a + step * i + step - 9, 15, 5 if which else 1) for i in range(n)]
    return [*out, rearward(m, "paddle", items, y)]


def grid(m, x0, x1, z0, z1, y, n):
    """Upright slots in the rear of a supply."""
    w = (x1 - x0) / n
    return [
        geo.face(
            "vent",
            [(x0 + w * i, y, z0), (x0 + w * i + w * 0.5, y, z0), (x0 + w * i + w * 0.5, y, z1), (x0 + w * i, y, z1)],
            (0, 1, 0),
            m["void"],
        )
        for i in range(n)
    ]


def supply_multi(m):
    """Supply with several outputs (+12, -12, -5.2 and -2 volts), at the left seen from the rear."""
    x0, x1, y0, y1, z0, z1 = 12.0, 196.0, 84.0, 292.0, SHELF_Z, 800.0
    out = [slab("multi", x0, x1, y0, y1, z0 + 0.2, z1, m["steel"], 1.6, 1)]
    out += grid(m, x0 + 14, x1 - 14, z1 - 120, z1 - 16, y1 + 0.15, 14)
    out.append(slab("multi_block", x0 + 14, x1 - 14, y1, y1 + 14, z0 + 40, z0 + 62, m["black"], 0.8, 1))
    out += panhead(m, [(x0 + 24 + 17 * i, z0 + 51) for i in range(9)], y1 + 14, 4.0, 2.2, 1, 8)
    for i, c in enumerate(
        ("wgrey", "wgrey", "wyellow", "wblue", "wviolet", "wviolet", "cable", "cable")
    ):  # the colours the manual gives
        x = x0 + 24 + 17 * i
        out.append(
            geo.tube(
                "w",
                [(x, y1 + 15, z0 + 47), (x, y1 + 22, z0 + 30), (x + (4 - i) * 4, y1 + 19, z0 + 12)],
                1.9,
                m[c],
                6,
                4,
            )
        )
    out += [slab("multi_plug", x0 + 60, x0 + 124, y1 + 8, y1 + 30, z0 + 1, z0 + 13, m["white"], 1.0, 1)]
    return out + panhead(m, [(x, z) for x in (x0 + 7, x1 - 7) for z in (z0 + 14, z1 - 8)], y1, 3.6, 2.0, 1, 8)


def supply_five(m):
    """The large +5 volt supply with its two copper bars."""
    x0, x1, y0, y1, z0, z1 = -196.0, 2.0, 84.0, 292.0, SHELF_Z, 822.0
    out = [slab("five", x0, x1, y0, y1, z0 + 0.2, z1, m["steel"], 1.6, 1)]
    out += grid(m, x0 + 14, x1 - 14, z0 + 30, z0 + 150, y1 + 0.15, 15)
    for x in (x0 + 52, x1 - 52):
        out.append(slab("busbar", x - 19, x + 19, y1, y1 + 28, z1 - 96, z1 - 90, m["copper"], 0.6, 1))
        out.append(slab("busbar", x - 19, x + 19, y1 + 22, y1 + 28, z1 - 92, z1 - 20, m["copper"], 0.6, 1))
        out += panhead(m, [(x + d, z1 - 34) for d in (-9, 9)], y1 + 28, 5.0, 3.6, 1, 6)
    out.append(slab("five_block", x0 + 60, x1 - 60, y1, y1 + 12, z0 + 168, z0 + 186, m["black"], 0.8, 1))
    out += panhead(m, [(x0 + 74 + 17 * i, z0 + 177) for i in range(4)], y1 + 12, 4.0, 2.2, 1, 8)
    return out + panhead(m, [(x, z) for x in (x0 + 7, x1 - 7) for z in (z0 + 14, z1 - 8)], y1, 3.6, 2.0, 1, 8)


def sequencer(m):
    """Power control box behind the I/O panel: switches the supplies on one after another at the word of the NanoFEP. Sockets on top."""
    x0, x1, y0, y1, z0, z1 = -60.0, 215.0, 306.0, 380.0, 186.0, 410.0
    out = [slab("sequencer", x0, x1, y0, y1, z0, z1, m["zinc"], 1.4, 1)]
    for i, (w, c) in enumerate(((22, "white"), (18, "white"), (34, "cap"), (34, "cap"), (34, "cap"), (34, "cap"))):
        x = x0 + 22 + i * 43
        out.append(slab("outlet", x - w / 2, x + w / 2, y0 + 24, y0 + 50, z1 - 1, z1 + 5, m[c], 0.8, 1))
        if c == "cap":
            out += [
                slab("outlet_slot", x + d - 1.2, x + d + 1.2, y0 + 33, y0 + 41, z1 + 5, z1 + 5.2, m["void"])
                for d in (-7, 7)
            ]
    out += [
        slab("relay", x0 + 20, x0 + 64, y0 - 5, y0, z0 + 40, z0 + 98, m["cap"], 1.0, 1),
        slab("speed_control", x0 + 90, x0 + 140, y0 - 5, y0, z0 + 40, z0 + 100, m["copper"], 0.8, 1),
    ]
    return out + panhead(m, [(x, z) for x in (x0 + 8, x1 - 8) for z in (z0 + 8, z1 - 8)], y1, 3.4, 2.0, 1, 8)


__all__ = ["nanofep", "paddle", "panel_foot", "sequencer", "shelf", "supply_five", "supply_multi", "tape"]
