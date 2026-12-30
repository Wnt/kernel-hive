"""System board of the DL380 Gen9 with what is plugged into it: connectors, memory slots, processor sockets, coolers, processors,
memory, storage controller. Places come from layout.py; heights without a source are estimates (sources.md, "Inside").
"""

import math

from machines.dl380g9 import layout as lay
from machines.gateway import boards as gateway_boards
from machines.dc5800.units import bx, pic

ZB = lay.ZB
FLAT = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
FACING_RIGHT = ((0, 0, 1), (1, 0, 0), (0, 1, 0))  # a to the rear, h up, parts to the right
FACING_FRONT = ((1, 0, 0), (0, 0, -1), (0, 1, 0))  # a to the right, h up, parts to the front
FACING_REAR = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))  # a to the left, h up, parts to the rear
SEAT = ZB + 8.2  # underside of a cooler: top of the processor's lid


def Kit(arts, at=(0, 0, 0), rows=FLAT):
    return gateway_boards.Kit({"gwin": arts["xt"]}, (at, rows))


def discretes(k):
    for x, y, a, b, c in lay.small():
        if a * b > 2:
            k.at(x, y, 0).box(a, b, 0.9 if c == "tan" else 0.7 if a * b < 6 else 1.4, c)
    for x, y in lay.COILS:
        k.at(x, y, 0).box(7.4, 8.6, 6.4, "coil", z=0.1, taper=0.3)
    for x, y in lay.TANTS:
        k.at(x, y, 0).box(6.6, 4.2, 2.6, "gold", z=0.1, taper=0.2)
    for x, y, a in lay.SQUARES:
        k.at(x, y, 0).box(a, a, 4.6, "coil", z=0.1, taper=0.4)
    for x, y, d, h in lay.CANS:
        k.at(x, y, 0).box(d + 0.4, d + 0.4, 1.0, "ink")
        k.tube([(d / 2, 1.0), (d / 2, h - 0.3), (d / 2 - 0.5, h)], "alu", "z", 12)
        k.box(d * 0.9, d * 0.32, 0.05, "ink", y=d * 0.28, z=h)
    for x, y, w, h, t, name in lay.CHIPS:
        k.at(x, y, 0).box(w, h, t, "chip", z=0.1, top=name)
        if name in ("nic", "mag"):
            for s in (-1, 1):
                k.box(w - 1, 1.6, 0.5, "pin", y=s * (h / 2 + 0.6))
        elif name in ("ilo", "fpga"):
            k.box(w + 1.6, h + 1.6, 0.6, "pcbg")
    for x, y, w, h in lay.WHITE:
        k.at(x, y, 0).box(w, h, 4.0, "white", taper=0.3)
        k.box(w * 0.5, h * 0.5, 0.05, "ink", z=4.0)
    for x, y in lay.HOLDERS:  # nickel clips with a round hole
        k.at(x, y, 0).box(5, 5, 1.2, "steel")
        k.tube([(1.7, 1.2), (1.7, 1.24)], "dark", "z", 10)


def posts(k):
    for x, y in lay.POSTS:
        k.at(x, y, 0).tube(
            [(3.6, 0), (3.6, 1), (2.6, 1.2), (2.6, 8.0), (1.6, 8.0), (1.6, 6.4, "dark"), (0.3, 6.4)], "steel", "z", 12
        )
    for x, y in lay.SCREWS:
        k.at(x, y, 0).screw(3.6, 0, 2.2)
    for x, y in lay.CAPTIVE:
        k.at(x, y, 0).box(11, 11, 0.8, "steel")
        k.tube([(3.4, 0.8), (3.4, 7), (2.4, 8.4), (0.5, 8.6)], "alu", "z", 12)
    for x, y in lay.SQUARE_POSTS:
        k.at(x, y, 0).box(9.5, 9.5, 7.0, "steel")
        k.tube([(3.2, 7.0), (3.0, 7.6, "dark"), (1.2, 7.6)], "ink", "z", 12)
    # blue butterfly screw that holds the board
    x, y = lay.THUMB
    k.at(x, y, 0).tube([(6.6, 0), (6.6, 6), (5.6, 7.4), (3.4, 7.6, "steel"), (3.2, 8.4), (0.4, 8.4)], "hpblue", "z", 16)
    k.at(x, y, 0, 62).box(21, 2.4, 5.4, "hpblue", z=2)


def connectors(k):
    for x, y, w, h, t in lay.HEADERS:
        k.at(x, y, 0, 0 if h > w else 90).box(min(w, h), max(w, h), t, "sblack", top="h2")
    for x in (*lay.FAN_PLUGS, *lay.FAN_SPARE):
        # open towards the front and the top, as on the photo
        k.at(x, -146, 0)
        for q in (-3.3, 3.3):
            k.box(1.0, 14.4, 11, "sblack", x=q)
        k.box(7.6, 1.2, 11, "sblack", y=6.8)
        k.box(7.6, 14.4, 2.0, "sblack")
        for i in range(6):
            k.box(0.6, 0.6, 7, "pin", y=4.6 - 2 * i, z=2)
    for x, y in ((-169, -147), (18, -147)):
        k.at(x, y, 0).box(18.6, 10, 9.4, "grey", z=0.2)
        gateway_boards.Kit.at(k, x, y - 5.02, 4.9, rx=90).label("p10", 17, 8.0)
    k.at(-34, -147, 0).box(12, 10, 9, "white", z=0.2)
    k.box(7, 7, 0.05, "tag", z=9.2)
    # riser slots, mezzanine connector of the storage controller, storage battery's plug
    for x, y0, y1, name in ((-60, 75, 294, "s:riser2"), (95.5, 135, 285, "s:riser1")):
        k.at(x, (y0 + y1) / 2, 0, 90).box(y1 - y0, 7.6, 11, "sblack", z=0.1, top=name)
    k.at(20.5, 124, 0).box(57, 5, 5.0, "cream", z=0.1, top="mezz")
    k.at(127, 272, 0).box(14, 64, 9, "sblack", z=0.1)  # FlexibleLOM connector, empty
    k.at(120.6, 272, 0).box(1.0, 58, 6, "tin", z=0.1)
    # power block: plain black hood, two sockets to the rear
    k.at(-146.5, 108, 0).box(126, 51, 1.0, "sblack", z=0.1)
    k.at(-152, 116, 0).box(114, 37, 13, "pushb", z=0.1, taper=0.6)
    k.at(-143.5, 90, 0).box(83, 15, 11, "pushb", z=0.1, taper=0.6)
    for x0, x1 in ((-209, -153), (-138, -83)):
        # the supply's contact edge slides in from the rear
        for z0, z1 in ((0.1, 2.0), (4.8, 11.0)):
            bx(k, x0, x1, 134, 142, z0, z1, "sblack")
        for q in (x0, x1 - 2):
            bx(k, q, q + 2, 134, 142, 2.0, 4.8, "sblack")
    # slanted plug, double USB socket, micro SD socket
    k.at(-198, 97, 0, -48).box(8, 18, 9, "sblack", z=0.1)
    k.at(-160, 75, 0).box(23, 15, 15.6, "tin", z=0.1)
    k.box(3, 11.6, 5.4, "sblue", x=11.0, z=1.6)
    k.box(3, 11.6, 5.4, "sblue", x=11.0, z=8.8)
    k.at(-177, 54, 0).box(16.6, 14, 1.9, "tin", z=0.1)
    k.box(9, 8, 0.05, "dark", x=1, y=-2, z=2.0)
    # chipset cooler with its white push pins
    x, y, w, h = lay.SINK
    k.at(x, y, 0).box(w, h, 3.2, "find", z=1.8)
    k.label("fins", w, h, z=5.01)
    for i in range(14):
        k.box(1.0, h - 16, 9, "fin", x=(i - 6.5) * 2.5, z=5.0)
    for s in (-1, 1):
        k.box(w, 8, 8.4, "ink", y=s * (h / 2 - 4), z=5.0)
    for q in ((159, 184), (130, 140)):
        k.at(*q, 0).tube([(1.6, 0), (1.6, 7), (3.4, 7.2), (3.4, 9), (1.4, 10)], "white", "z", 12)
    for x, y, _ in lay.SAS:  # two mini-SAS sockets, mouth to the front
        k.at(x, y, 0).box(16.4, 21, 7.6, "tin", z=0.1)
        k.box(12, 9, 0.6, "ink", y=5, z=7.7)
        k.box(4, 10, 0.5, "alu", y=-5, z=7.7)
        k.at(x, y - 10.55, 4.0, rx=90).label("sasport", 13, 4.4)
    x, y = lay.BATTERY
    k.at(x, y, 0).tube([(11.4, 0), (11.4, 3.4), (10.6, 4.4)], "sblack", "z", 24)
    k.tube([(10, 4.4), (10, 5.6), (9.4, 6.0)], "tin", "z", 24)
    k.coin(9.4, 6.04, "coin", 24)
    k.box(3, 7, 7, "sblack", x=0, y=-11)


def slots(k):
    y0, y1 = lay.DIMM_Y
    mid = (y0 + y1) / 2
    for x, c in lay.DIMMS:
        body = {"w": "cream", "k": "sblack", "b": "sblue"}[c]
        k.at(x, mid, 0, 90).box(y1 - y0 - 7, 5.6, 7.0, body, z=0.1, top="s:" + c)
        for y, s in ((y0, 1), (y1, -1)):
            k.at(x, y + s * 2.2, 0)
            k.box(6.2, 4.4, 8.6, body, z=0.1)
            k.box(4.4, 3.2, 12.0, body, y=s * 0.2, z=8.6)
            k.box(5.4, 5.0, 2.4, body, y=-s * 0.6, z=20.4, taper=0.4)


def walls(k):
    """Black air guides at both ends of the memory, on feet with a post."""
    for s, y1 in ((-1, 42), (1, 48)):
        x = s * 209.6
        bx(k, x - 0.8, x + 0.8, -158, y1, ZB * 0 + 0.2, 58, "sblack")
        bx(k, x - 0.8 if s < 0 else x - 5, x + 5 if s < 0 else x + 0.8, -158, y1, 0.1, 1.6, "sblack")
        k.at(s * 203.5, y1 + 7, 0).tube(
            [(6.6, 0), (6.6, 2), (5, 2.4), (5, 12), (3, 12.4, "dark"), (0.5, 12.4)], "sblack", "z", 16
        )
        bx(k, *sorted((x, s * 203.5)), y1 - 2, y1 + 3, 0.1, 6, "sblack")


def stiffener(k):
    """Upright steel rail with windows between processors and rear half."""
    y, col = 55.4, "steel"
    for z0, z1 in ((1.0, 7.0), (24.0, 30.0)):
        bx(k, -150, 150, y - 0.6, y + 0.6, z0, z1, col)
    for x in (-150, -92, -33, 27, 87, 142):
        bx(k, x, x + 8, y - 0.6, y + 0.6, 7.0, 24.0, col)
    bx(k, -150, 150, y - 4, y + 0.6, 30.0, 31.0, col)
    bx(k, 33, 70, y - 4.6, y + 1.4, 25, 32, "ink")
    for x in (-110, 116):
        bx(k, x - 6, x + 6, y, y + 8, 0.2, 1.4, col)


def sockets(k):
    """Narrow socket mounts for LGA2011-3: frame with four threaded posts, load plate with its window, two levers.
    The window is as large as the processor, so that the processor can be lifted without swinging the plate up."""
    for i, (x, y) in enumerate(lay.CPUS):
        k.at(x, y, 0).box(56, 50, 3.4, "sblack", z=0.1)
        hx, hy = lay.HOLES
        for s in (-1, 1):
            k.at(x, y + s * 38.5, 0).box(72, 17, 1.6, "ilmd", z=0.1)
            k.at(x + s * 33.4, y, 0).box(7, 62, 4.6, "ilm", z=0.1, taper=0.4)
            for t in (-1, 1):
                k.at(x + s * hx, y + t * hy, 0).tube(
                    [(6.4, 0.1), (6.4, 1.8), (3.6, 2.0), (3.6, 6.4), (2.0, 6.4, "dark"), (0.3, 6.4)], "ilm", "z", 14
                )
            # load plate, its print and the lever along the side
            k.at(x, y + s * 32.2, 0).box(60, 16.6, 1.2, "ilm", z=5.0, top="ilmt" if s > 0 else "ilmb")
            k.at(x + s * 28.7, y, 0).box(3.2, 48, 1.2, "ilm", z=5.0)
            k.at(x, y, 0).lead(
                [(s * 35.6, -36, 6.6), (s * 36.2, 0, 7.4), (s * 35.6, 33, 6.6), (s * 30, 41, 5.6), (s * 16, 43, 5.4)],
                1.1,
                "alu",
                6,
                3,
            )
        k.at(x, y, 0).box(52.6, 45.2, 0.1, "dark", z=3.5)
        k.label("contacts", 50, 43, z=3.62)


def board(m, arts):
    k = Kit(arts, (0, 0, ZB))
    gateway_boards.sheet(k, "board", lay.OUTLINE, lay.BOX, "edge")
    for f in (discretes, posts, connectors, slots, walls, stiffener, sockets):
        f(k)
    # rear sockets' bodies, over the parts that the closed model shows
    k.at(50, 309, 0).box(18, 9.4, 12.4, "tin", z=0.1)
    k.at(5.4, 313.4, 0).box(58, 1.0, 12.4, "tin", z=0.1)
    k.at(109, 307, 0).box(13.4, 14, 14.4, "tin", z=0.1)
    k.at(-43.6, 315, 0).box(31, 10, 12, "tin", z=0.1)
    k.at(-43.6, 321.4, 0).box(29, 3, 11, "vgablue", z=0.6)
    return [k.make("bits_board", m["inside"])]


def processor(m, arts, i):
    x, y = lay.CPUS[i]
    k = Kit(arts, (x, y, ZB))
    k.at().box(52.5, 45, 2.0, "pcbg", z=3.8)
    k.box(44, 38, 2.4, "alu", z=5.8, taper=0.6, top="ihs")
    pic(k, "lands", (0, 0, 3.78), (-1, 0, 0), (0, 1, 0), 52.5, 45)
    return [k.make("bits_cpu", m["inside"])]


def cooler(m, arts, i):
    """Standard cooler: fins along the air stream, broad in the middle, narrow over the four spring screws."""
    x, y = lay.CPUS[i]
    k, z = Kit(arts, (x, y, SEAT)), 5.0
    k.at().box(72, 118, z, "fin", floor=True)
    top = 46.0
    n = 33
    for j in range(n):
        q = (j - (n - 1) / 2) * 2.46
        ln = 118 if abs(q) < 20 else 76
        k.at(q, 0, z).box(0.55, ln, top, "fin")
    k.at(0, 0, z).box(80, 76, 0.5, "find")
    for s in (-1, 1):
        k.at(s * 40.2, 0, 0).box(0.8, 76, z + top, "fin", floor=True)
        pic(k, "sinklabel", (s * 40.64, 2, 32), (0, s, 0), (0, 0, 1), 60, 23)
        for t in (-1, 1):
            hx, hy = lay.HOLES
            k.at(s * hx, t * hy, z).tube([(5.4, 0), (5.4, 0.7), (3.2, 0.8)], "steel", "z", 14)
            k.at(s * hx, t * hy, 0)
            k.wire(
                [(4.0 * math.cos(a * 1.05), 4.0 * math.sin(a * 1.05), z + 0.9 + a * 0.36) for a in range(30)],
                0.45,
                "alu",
                3,
            )
            k.tube(
                [
                    (2.4, -4.6),
                    (2.4, z + 11),
                    (5.0, z + 11.2),
                    (5.0, z + 13.4),
                    (3.0, z + 14.2, "steeld"),
                    (0.4, z + 14.2),
                ],
                "steel",
                "z",
                14,
            )
            k.at(s * 34, t * 60.4, -4).box(5, 5, 14, "grey", taper=0.6, floor=True)
        # grey frame under the plate
        k.at(s * 35.4, 0, -4.4).box(3, 118, 4.4, "grey", floor=True)
        k.at(0, s * 60.4, -4.4).box(66, 2.6, 6.4, "grey", floor=True)
    k.at().quad(
        [(20, -17, -0.05), (-20, -17, -0.05), (-20, 17, -0.05), (20, 17, -0.05)], [*(arts["xt"]["patch"]["pin"] * 2)]
    )
    return [k.make("bits_sink", m["inmetal"])]


def memory(m, arts):
    out = Kit(arts)
    y0 = sum(lay.DIMM_Y) / 2
    for x in lay.FITTED:
        k = Kit(arts, (x, y0, ZB + 3.6), FACING_RIGHT)
        w, h = 133.35 / 2, 31.25
        # the slot's body hides the lowest millimetres
        for a, name, s in ((0.6, "dimm1", 1), (-0.6, "dimm0", -1)):
            q = [(-w * s, 0, a), (w * s, 0, a), (w * s, h, a), (-w * s, h, a)]
            k.at().quad(q, name)
            for i in range(9):
                k.at((i - 4) * 13.6 + (3 if i > 4 else -3 if i < 4 else 0), 17, 0.6 if s > 0 else -1.75).box(
                    9.4, 11, 1.15, "chip", floor=True
                )
        for p, q, a, b in ((-w, 0, 0.05, h), (w, 0, 0.05, h)):
            k.at(p, h / 2, -0.6).box(a, b, 1.2, "edge")
        k.at(0, h, -0.6).box(2 * w, 0.05, 1.2, "edge")
        n = len(out.v)
        out.v += k.v
        out.f += [[n + i for i in f] for f in k.f]
        out.t += k.t
    return [out.make("bits_ram", m["inside"])]


def controller(m, arts):
    """Smart Array P440ar on its posts: cooler in two halves, two mini-SAS HD ports, four blue thumbscrews."""
    k = Kit(arts, (0, 0, lay.CARD_Z))
    gateway_boards.sheet(k, "card", lay.CARD, lay.CARD_BOX, "edgeo")
    for x, y, a, b, c in lay.card_small():
        k.at(x, y, 0).box(a, b, 0.9 if a * b < 6 else 1.5, c)
    for x, y in ((62, 143), (44, 146), (-30, 131), (10, 146), (-42, 148)):
        k.at(x, y, 0).box(7, 7, 3.4, "ink", taper=0.3)
    x, y, w, d = lay.CARD_SINK
    k.at(x, y, 1.8).box(w, d, 2.4, "fin", floor=True)
    k.at(x, y, 0).box(30, 30, 1.8, "chip")
    n = 24
    for i in range(n):
        q = (i - (n - 1) / 2) * 3.5
        for s in (-1, 1):
            low = q > w / 2 - 14
            k.at(x + q, y + s * (d / 4 + 0.3), 4.2).box(0.8, d / 2 - 3 - (7 if low else 0), 8 if low else 15.5, "fin")
    for s in (-1, 1):
        k.at(x + w / 2 - 4, y + s * (d / 2 - 4), 4.2).tube(
            [(2, 0), (2, 5), (3.6, 5.2), (3.6, 7), (2, 7.6)], "ink", "z", 12
        )
    for i, (px, py) in enumerate(lay.CARD_PORTS):
        k.at(px, py, 0).box(22, 17, 9, "tin", z=0.1)
        k.label(f"port{i + 1}", 6, 15, 7, 0, 9.13)
        pic(k, "sasport", (px + 11.03, py, 4.6), (0, 1, 0), (0, 0, 1), 14, 5)
    for x, y in lay.CARD_SCREWS:
        k.at(x, y, 0).tube(
            [(4.0, 0), (4.0, 3), (5.4, 3.2, "hpblue"), (5.4, 8, "hpblue"), (4.6, 8.8, "steel"), (0.4, 8.8)],
            "steel",
            "z",
            16,
        )
    k.at(20.5, 124, -4.6).box(56, 4.4, 3.0, "cream", floor=True)
    return [k.make("bits_card", m["inside"])]
