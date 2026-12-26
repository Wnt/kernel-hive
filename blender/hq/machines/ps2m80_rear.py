"""Rear of the IBM PS/2 Model 80: supply recess with the mains inlet, connector strip, label fields and the eight card slots.
Machine frame of ps2m80_layout.py; from behind, x runs to the left. All of it looks towards +y."""

import math

import geo
import ports

from machines.ps2m80_layout import D, block

BACK, UP = (-1, 0, 0), (0, 0, 1)
PSU = (50.5, 160.0, 447.0, 544.0, 13.0)  # recess of the supply: left, right, bottom, top, depth
PSU_IN = (53.0, 154.7, 449.0, 541.5)
INLET = (125.4, 152.4, 481.0, 512.6)
FAN = [56.2 + 6.27 * i for i in range(10)]
FAN_ROWS = ((519.2, 542.6 - 1.4), (485.2, 509.0), (450.6, 474.8))
STRIP = (125.0, 160.0, 225.5, 428.0, 14.0)  # recess of the connectors
STRIP_IN = (129.0, 152.5, 229.5, 426.0)
PORT_X = 144.4
KEYBOARD, MOUSE = (142.6, 413.4), (142.6, 393.6)
PARALLEL, SERIAL, VGA = 350.2, 290.2, 241.8
PORT_Y = D - STRIP[4]
FRAME = (49.5, 124.4, 225.5, 428.5)  # raised field of the labels
FIELDS = ((361.5, 424.6), (298.0, 357.6), (230.0, 291.8))
WINDOW = (50.0, 150.0, 23.0, 195.0)  # of the card slots
PITCH = 21.25
SLOT_TOP = 195.0
COVER_Y = D - 12.0  # face of the metal slot covers
CARD_SLOT = 6  # the 8514/A display adapter: the slot with the video extension


def slot_z(n):
    """Upper edge of slot n; 8 is the top one."""
    return SLOT_TOP - PITCH * (8 - n)


CARD_PORT = (87.0, COVER_Y, slot_z(CARD_SLOT) - 7.2)  # its display socket, lying flat


def turned_on_side(parts, x, z):
    """D connectors are drawn lying: stand them up round their own middle."""
    for p in parts:
        geo.move(p, (0, 0, 0), (0, 90, 0), (x, 0, z))
    return parts


def well(outer, inner, y):
    """Cutter of a recess whose walls lean in."""
    a = geo.xz([(outer[0], outer[2]), (outer[1], outer[2]), (outer[1], outer[3]), (outer[0], outer[3])], D + 0.01)
    b = geo.xz([(inner[0], inner[2]), (inner[1], inner[2]), (inner[1], inner[3]), (inner[0], inner[3])], D - y)
    c = [p + (p - q) * 0.5 for p, q in zip(a, b, strict=True)]
    return geo.loft("s", [c, b], None)


def openings(m, case):
    """Cuts the rear wall of the case and adds the bodies behind it that hold the recesses."""
    k = m["pearl"]
    boxes = [
        block("rearbox", (48, 163), (D - 17, D - 2.6), (444, 548), k),
        block("rearbox", (122.6, 163), (D - 18, D - 2.6), (223, 431), k),
    ]
    for box, o, i, dep in ((boxes[0], PSU[:4], PSU_IN, PSU[4]), (boxes[1], STRIP[:4], STRIP_IN, STRIP[4])):
        geo.cut(box, [well(o, i, dep)], k)
        geo.cut(case, [well(o, i, dep)], k)
    x0, x1, z0, z1 = INLET
    geo.cut(boxes[0], [block("s", (x0, x1), (D - 40, D), (z0, z1), None)], m["black"])
    geo.cut(boxes[0], [s for r in FAN_ROWS for s in slots(r)], k)
    geo.cut(boxes[1], [block("s", (131.0, 151.6), (D - 40, D), (231.5, 424.5), None)], k)
    # the metal plate of the connectors stands in a pocket from behind, so that the board can leave forwards
    geo.cut(boxes[1], [block("s", (126.6, 156.4), (D - 40, D - 14.97), (227.6, 427.4), None)], k)
    x0, x1, z0, z1 = WINDOW
    pts = [(x0 + 1, z0), (x1, z0), (x1, z1), (x0, z1), (x0, z0 + 1)]
    geo.cut(case, [geo.prism("s", pts, "y", D - 9, D + 9, None)], k)
    return boxes


def slots(row):
    return [
        geo.prism("s", geo.rrect(3.4, row[1] - row[0], 1.5, 2, x, sum(row) / 2), "y", D - 40, D + 9, None) for x in FAN
    ]


def inlet(m):
    """Mains inlet, standing on its side: the earth pin to the right as seen from behind."""
    x, z = (INLET[0] + INLET[1]) / 2, (INLET[2] + INLET[3]) / 2
    y = D - PSU[4]
    body = geo.prism(
        "inlet",
        [(x - 13.4, z - 15.7), (x + 13.4, z - 15.7), (x + 13.4, z + 15.7), (x - 13.4, z + 15.7)],
        "y",
        y - 21,
        y - 1.2,
        m["black"],
    )
    hole = ports.iec_outline(24.5, 17.5, 4.5)
    tool = geo.prism("s", ports.at(hole, x, z), "y", y - 18, y + 9, None)
    geo.cut(body, turned_on_side([tool], x, z), m["dark"])
    return [body, *turned_on_side(ports.blades(m, x, z, y - 1.0), x, z)]


def connectors(m, arts):
    """The strip of the system board: keyboard, mouse, parallel, serial and display."""
    y = PORT_Y - 1.0
    out = [block("portplate", (127, 156), (y - 1.2, y), (228, 427), m["plated"])]
    for x, z in (KEYBOARD, MOUSE):
        ring = [
            (ports.circle(7.0, 20), y - 0.2),
            (ports.circle(7.0, 20), y + 1.6),
            (ports.circle(6.5, 20), y + 2.2),
            (ports.circle(5.0, 20), y + 2.2),
            (ports.circle(4.9, 20), y - 0.1),
        ]
        out.append(ports.turned("mdring", ring, m["black"], x, z))
        out.append(ports.plate("mdface", ports.circle(5.0, 20), x, z, y + 0.6, m["print"], arts["m8_md6"][0], (10, 10)))
    x = PORT_X
    out += turned_on_side(ports.dsub(m, arts, 25, x, PARALLEL, y, "m8_db25"), x, PARALLEL)
    out += turned_on_side(ports.dsub(m, arts, 25, x, SERIAL, y, male=True), x, SERIAL)
    out += turned_on_side(ports.dsub(m, arts, 9, x, VGA, y, "m8_hd15"), x, VGA)
    # spring fingers of the metal plate along the right edge
    for i in range(12):
        z = 236 + 16.4 * i
        out.append(block("finger", (130.8, 132.0), (y, y + 2.6), (z, z + 7), m["tindark"]))
    return out


def labels(m, arts):
    """The raised field with its three sunken panels, the slot for a key in the middle one."""
    x0, x1, z0, z1 = FRAME
    ob = geo.prism(
        "labelfield",
        geo.rrect(x1 - x0, z1 - z0, (1, 4, 4, 1), 3, (x0 + x1) / 2, (z0 + z1) / 2),
        "y",
        D - 0.5,
        D + 0.9,
        m["pearl"],
        0.35,
        1,
    )
    geo.cut(ob, [block("s", (54.4, 119.6), (D + 0.3, D + 9), f, None) for f in FIELDS], m["pearl"])
    slot = geo.rrect(8.4, 25, 4.0, 4, 81.8, 315.8)
    out = [ob]
    out.append(
        geo.decal("p_type", 64.4, 62.3, (87, D + 0.36, sum(FIELDS[0]) / 2), BACK, UP, m["plate"], arts["m8_type"][0])
    )
    out.append(
        geo.decal("p_post", 64.4, 61.0, (87, D + 0.36, sum(FIELDS[2]) / 2), BACK, UP, m["plate"], arts["m8_post"][0])
    )
    out.append(geo.prism("keyslot", slot, "y", D + 0.1, D + 0.42, m["void"]))
    out.append(block("keybar", (80.6, 82.4), (D + 0.3, D + 0.5), (305, 326), m["tin"]))
    return out


def moulded(m, arts):
    """Plug of the foot storage above, its screw, the keyboard sign and the numbers of the slots."""
    k = m["pearl"]
    out = []
    boss = geo.rrect(31, 21, 10, 6, 135.4, 568)
    out.append(
        geo.loft(
            "boss",
            [geo.xz(boss, D - 0.4), geo.xz(boss, D + 0.7), geo.xz(geo.rrect(29.8, 19.8, 9.4, 6, 135.4, 568), D + 1.2)],
            k,
        )
    )
    hexa = ports.circle(2.5, 6, 134.6, 566.2)
    out.append(geo.prism("hexhole", hexa, "y", D + 0.6, D + 1.26, m["void"]))
    head = geo.prism("rearscrew", ports.circle(5.0, 22, 97, 573), "y", D - 0.5, D + 1.4, m["chrome"], 0.6, 1)
    geo.cut(
        head, [geo.move(block("s", (-9, 9), (D + 0.6, D + 9), (-0.8, 0.8), None), (97, 0, 573), (0, 32, 0))], m["dark"]
    )
    out.append(head)

    def mark(name, h, x, z):
        rect, asp = arts[name]
        return geo.decal("d_" + name, h * asp, h, (x, D + 0.07, z), BACK, UP, m["decal"], rect)

    out.append(mark("m8_keys", 8.4, 142.8, 434.6))
    out += [mark(f"m8_n{n}", 8.0, 43.4, slot_z(n) - 11.0) for n in range(1, 9)]
    return out


def ribs(m):
    """Plastic shelves between the card slots, with the bevelled corner at their right end."""
    x0, x1 = WINDOW[:2]
    out = []
    for n in range(1, 9):
        z = slot_z(n) - 18.4
        low = z - (PITCH - 18.4) if n > 1 else WINDOW[2] - 0.5
        pts = [(x0 - 0.5, z + 3.2), (x0 - 0.5, low), (x1 + 0.5, low), (x1 + 0.5, z), (x0 + 2.8, z)]
        out.append(geo.prism("rib", pts, "y", D - 13.0, D - 0.05, m["pearl"]))
    return out


def slot_cover(m, n):
    """Metal cover of an empty slot with its bent foot, and the black thumbscrew that holds it."""
    z = slot_z(n)
    y = COVER_Y
    out = [block("slotcover", (52, 149), (y - 1.0, y), (z - 18.6, z + 0.4), m["plated"])]
    out.append(block("slotcover", (56, 136), (y, y + 1.2), (z - 17.9, z - 16.6), m["plated"], 0.3))
    out += [block("slotcover", (52, 55.6), (y, y + 0.1), (z - q - 2.4, z - q), m["void"]) for q in (3.4, 10.6)]
    return out + thumbscrew(m, n)


def card_bracket(m, arts):
    """Bracket of the 8514/A adapter with the socket of the display."""
    x, y, z = CARD_PORT
    out = slot_cover(m, CARD_SLOT)
    for o in out[:2]:
        o.name = "cardplate"
    out += [block("cardplate", (x - 17.5, x + 17.5), (y, y + 0.8), (z - 6.9, z + 6.9), m["steel"], 0.3)]
    port = ports.dsub(m, arts, 9, x, z, y + 0.6, "m8_hd15")
    for o in port:
        o.name = "cardport"
    return out + port


def thumbscrew(m, n):
    x, z, y = 142.6, slot_z(n) - 9.0, COVER_Y
    n_, prof = 20, [(3.2, 0), (3.2, 2.0), (5.0, 2.2), (5.0, 9.6), (4.2, 10.4)]
    loops = []
    for r, dy in prof:
        ring = []
        for i in range(n_):
            t, q = 2 * math.pi * i / n_, r - (0.45 if i % 2 and r > 4.9 else 0)
            ring.append(geo.Vector((x + q * math.cos(t), y + dy, z + q * math.sin(t))))
        loops.append(ring)
    ob = geo.loft("thumb", loops, m["knob"])
    geo.shade(ob, math.radians(30))
    return [ob]


def darkness(m):
    """Closed machine only: blinds behind the slots of the fan and round the connectors."""
    return [block("fill_dark", (50, 158), (D - 41, D - 40), (445, 547), m["void"]), block("fill_dark", (124, 160), (D - 19, D - 18.4), (226, 430), m["void"]),
            block("fill_dark", (46, 156), (D - 16, D - 15.4), (18, 200), m["void"])]  # fmt: skip
