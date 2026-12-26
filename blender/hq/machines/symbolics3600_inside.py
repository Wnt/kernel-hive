"""What stands behind the front door: zinc frame, card cage, cards, blower and disk drive, off the photo of a 3600 with its door open
(cca-symbolics-3600.jpg) and of its card edges. The closed model shows these too when the door opens; the opened one adds the parts of
symbolics3600_units.py. Depths are estimates."""

import math

import geo

from machines import symbolics3600_layout as lay
from machines.es40_rear import holed
from machines.onyx_shape import label
from machines.symbolics3600_shape import panhead, slab

Y0, Y1, W = lay.Y0, lay.Y1, lay.BODY


def frame(m, rear=True):
    """The inner cabinet: front frame with its three openings, walls, rear frame."""
    z, g = m["zinc"], lay.CAGE
    zf = lay.FAN
    holes = [(-228.0, 228.0, 176.0, 1438.0)]
    out = [holed("frame", -W, W, 156.0, lay.DOOR, Y0, holes, z, 24.0, None, -1)]
    for s in (-1, 1):  # flanges of the card cage, screwed to the frame
        a, b = sorted((s * 211.0, s * 240.0))
        out.append(slab("cage_flange", a, b, Y0 - 2.2, Y0, 888, 1437, z, 0.5, 1))
        out += panhead(m, [(s * 231.0, h) for h in (938, 1063, 1236, 1383)], Y0 - 2.2, 4.4, 2.4, -1, 10)
        a, b = sorted((s * (W - 1.6), s * W))
        out.append(slab("wall", a, b, Y0 + 1, Y1 - 1, 156, lay.DOOR, z))
    out.append(slab("head", -W, W, Y0 + 1, Y1 - 1, lay.DOOR - 1.5, lay.DOOR, m["black"]))
    if rear:
        out.append(holed("frame", -W, W, 156.0, lay.DOOR, Y1, [(-240.0, 240.0, 180.0, 1438.0)], z, 24.0))
    return out + cage(m, g) + [slab("shelf", -240, 240, Y0 + 2, 250, zf[3] + 2, zf[3] + 5, m["black"])]


def cage(m, g):
    """Black side plates, zinc rails, guides; the backplane with its two rows of sockets and the maroon bar between them."""
    k = m["black"]
    out = [slab("cage_side", *sorted((x, x + s * 2)), Y0 + 1, 180, g[2], 1452, k) for x, s in ((g[0], -1), (g[1], 1))]
    for z in (lay.CARD_Z[1] + 3, lay.CARD_Z[0] - 10):
        out.append(slab("rail", g[0], g[1], Y0 + 14, Y0 + 20, z, z + 8, m["zinc"], 0.5, 1))
    for z in (lay.CARD_Z[1] + 12, lay.CARD_Z[0] - 14):  # the open grating the air goes through
        for i in range(9):
            y = Y0 + 34 + i * 48
            out.append(slab("grate", g[0], g[1], y, y + 7, z, z + 3, k))
    for x in lay.CARDS.values():
        out += [slab("guide", x - 4, x + 4, Y0 + 24, 40, z, z + 4, k) for z in (lay.CARD_Z[1] + 5, lay.CARD_Z[0] - 9)]
    b = lay.BACKPLANE
    out.append(slab("backplane", g[0] + 1, g[1] - 1, b, b + 3, 905, 1395, m["edgegreen"]))
    out.append(slab("backbar", g[0] + 1, g[1] - 1, b - 8, b, 1149, 1168, m["maroon"], 0.6, 1))
    xs = sorted({*lay.CARDS.values(), *(-124.0 + 17.0 * i for i in range(8))})
    for x in xs:
        for a, c in lay.DINS:
            out.append(slab("bussocket", x - 5, x + 5, b - 9, b, a, c, m["cap"]))
            out.append(slab("bussocket_pins", x - 4, x + 4, b + 3, b + 5.5, a + 3, c - 3, m["grey"]))
    return out


def card_front(m, arts, name):
    """Edge of a card: cream stiffener with its labels and rivets, two ejectors."""
    x = lay.CARDS[name] + 4.0
    y = lay.CARD_Y[0]
    a, b = lay.STIFF_Z
    out = [slab("stiffener", x - 5.6, x + 5.6, y, y + 11, a, b, m["cream"], 1.0, 1)]
    out += [
        slab("ejector", x - 8.4, x - 0.6, y - 1.5, y + 26, z0, z1, m["steel"], 0.8, 1)
        for z0, z1 in ((b + 3, b + 53), (a - 47, a - 3))
    ]
    for z in range(int(a) + 26, int(b) - 10, 48):
        out.append(geo.cylinder("rivet", 1.6, x - 7.0, x - 5.6, "x", m["steel"], (y + 5, z), 8))
    out.append(label(m, arts, "card_" + name, 10.6, x, y - 0.12, b - 30))
    z = {"io": b - 92, "sq": b - 92, "dp": b - 92}.get(name, a + 88)
    out.append(label(m, arts, "patent", 7.6, x, y - 0.12, z))
    return out


def board(m, name):
    """The bare card, for the closed model; the opened one has its chips (symbolics3600_boards.py)."""
    x = lay.CARDS[name]
    return slab("board", x - 0.9, x + 0.9, lay.CARD_Y[0] + 6, lay.CARD_Y[1], *lay.CARD_Z, m["edgegreen"])


def scroll(m, x0, x1):
    """One wheel's housing: round below, straight up at the back to its outlet."""
    r, y, z = 116.0, Y0 + 134.0, 606.0
    pts = [(y - r * math.cos(math.radians(a)), z + r * math.sin(math.radians(a))) for a in range(80, -181, -10)]
    pts += [(y + r, lay.FAN[3] - 2), (y - r * 0.2, lay.FAN[3] - 2)]
    ob = geo.prism("scroll", pts, "x", x0, x1, m["cap"])
    geo.shade(ob, math.radians(34))
    out = [ob]
    for x in (x0, x1):
        rim = [(y + (p[0] - y) * 1.018, z + (p[1] - z) * 1.018) for p in pts[:27]]
        out.append(geo.prism("scroll_rim", rim, "x", x - 1.0, x + 1.0, m["black"]))
    return out


def blower(m):
    """Two wheels on one motor in a black box with a flanged front."""
    x0, x1, z0, z1 = lay.FAN
    k, y = m["black"], Y0
    out = [holed("fan_front", x0, x1, z0, z1, y - 3.0, [(x0 + 24, x1 - 24, z0 + 30, z1 - 14)], k, 14.0, None, -1)]
    out += [
        slab("fan_box", x0 + 22, x0 + 24, y - 1, 60, z0 + 12, z1 - 3, k),
        slab("fan_box", x1 - 24, x1 - 22, y - 1, 60, z0 + 12, z1 - 3, k),
        slab("fan_box", x0 + 22, x1 - 22, y - 1, 60, z0 + 12, z0 + 14, k),
        slab("fan_box", x0 + 22, x1 - 22, 58, 60, z0 + 12, z1 - 3, k),
    ]
    out += scroll(m, -149.0, -49.0) + scroll(m, 53.0, 153.0)
    yc, zc = y + 134.0, 606.0
    out += [
        geo.cylinder("motor", 58, -44, 48, "x", k, (yc, zc), 28, 3.0),
        geo.cylinder("shaft", 9, -49, 53, "x", m["steel"], (yc, zc), 12),
    ]
    out += [
        slab("motor_plate", -38, 2, y + 68, y + 72, 650, 682, m["labelgrey"], 0.6, 1),
        slab("motor_plate", -36, 0, y + 66, y + 78, 628, 650, k, 1, 1),
        slab("motor_plate", -38, 2, y + 68, y + 72, 604, 627, m["labelgrey"], 0.6, 1),
    ]
    out.append(slab("motor_foot", -46, 50, y + 100, y + 170, z0 + 14, 552, k))
    out.append(slab("splice", -128, -106, y + 60, y + 74, 735, 768, m["white"], 1.2, 1))
    pts = [(-188, y + 70, 836), (-165, y + 62, 806), (-128, y + 66, 772)]
    out += [
        geo.tube("w", [(a + d, b, c) for a, b, c in pts], 1.4, m[n], 6, 4)
        for d, n in ((0, "wwhite"), (5, "wgreen"), (9, "wyellow"))
    ]
    out += [
        geo.tube(
            "w",
            [(-108, y + 64, 740 - d), (-60, y + 58, 724 + d), (-10, y + 62, 736 + d), (30, y + 74, 728)],
            1.3,
            m[n],
            6,
            4,
        )
        for d, n in ((0, "wred"), (4, "cable"))
    ]
    spots = [(x, z) for x in (x0 + 9, x1 - 6) for z in (z0 + 24, 575, 692, 795)]
    return out + panhead(m, spots, y - 3.0, 5.4, 3.0, -1, 12, mat="steel")


def drive(m, arts, chips=True):
    """Fujitsu disk drive on its slides: control board, operator panel, air inlet with expanded metal."""
    x0, x1, z0, z1 = lay.DISK
    y, yb = lay.DISK_Y
    out = [
        slab("drive_box", x0 + 2, x1 - 2, y + 26, yb, z0 + 4, z1 - 6, m["grey"], 3.0, 2),
        slab("drive_foot", x0, x1, y, y + 28, z0, 196, m["tan"], 1.0, 1),
        slab("drive_shelf", x0, x1, y + 2, y + 26, 268, 273, m["tan"], 0.6, 1),
    ]
    out.append(slab("drive_board", x0 + 6, 88, y + 16, y + 18, 276, 412, m["pcb"], 0.4, 1))
    out += logic(m, y + 16) if chips else []
    # the operator panel between two yellow-passivated brackets
    out += [
        slab("operator", 96, 214, y + 2, y + 28, 349, 409, m["grey"], 1.6, 2),
        slab("bracket", 86, 97, y, y + 30, 348, 411, m["yellow"], 0.6, 1),
        slab("bracket", 205, 215, y, y + 30, 348, 411, m["yellow"], 0.6, 1),
    ]
    out += [slab("operator_key", x, x + 16, y - 2.4, y + 3, 367, 394, m["white"], 1.0, 1) for x in (158, 180)]
    out += [
        slab("supply_board", 92, 206, y + 20, y + 22, 276, 346, m["copper"], 0.4, 1),
        geo.cylinder("choke", 17, y + 4, y + 18, "y", m["yellow"], (176, 299), 18, 2.0),
        slab("choke_plug", 142, 162, y + 10, y + 20, 312, 326, m["white"], 0.8, 1),
        geo.cylinder("choke", 7, y + 2, y + 5, "y", m["cap"], (176, 299), 12),
    ]
    # the air inlet
    a, b, c, d = -186.0, 143.0, 196.0, 266.0
    rect = arts["mesh"][0]
    q = geo.decal(
        "mesh", b - a - 8, d - c - 8, ((a + b) / 2, y + 6, (c + d) / 2), (1, 0, 0), (0, 0, 1), m["print"], rect
    )
    out += [
        q,
        slab("inlet_frame", a, b, y, y + 8, c, c + 5, m["steel"], 0.6, 1),
        slab("inlet_frame", a, b, y, y + 8, d - 5, d, m["steel"], 0.6, 1),
        slab("inlet_frame", a, a + 5, y, y + 8, c, d, m["steel"], 0.6, 1),
        slab("inlet_frame", b - 5, b, y, y + 8, c, d, m["steel"], 0.6, 1),
    ]
    out.append(slab("inlet_blank", 145, 206, y + 2, y + 24, 197, 268, m["black"], 1.0, 1))
    pts = [
        (-170, y + 6, 408),
        (-168, y + 2, 340),
        (-150, y, 300),
        (-90, y, 279),
        (0, y, 276),
        (70, y + 1, 281),
        (118, y + 6, 291),
        (158, y + 6, 290),
    ]
    out.append(geo.tube("flat", pts, 3.6, m["wgrey"], 8, 5))
    out.append(
        geo.tube(
            "w",
            [(-184, y + 6, 398), (-190, y + 4, 360), (-176, y + 5, 324), (-150, y + 12, 312)],
            1.8,
            m["wgreen"],
            6,
            5,
        )
    )
    return out


def logic(m, y):
    """Parts of the drive's control board, as far as the small photo tells: rows of chips, two grey blocks, resistor packs."""
    out = []
    for r, (z, n) in enumerate(((392, 9), (371, 10), (350, 10), (322, 8), (304, 7))):
        for i in range(n):
            out.append(
                slab("chip", -62 + i * 14 + (r % 2) * 3, -55 + i * 14 + (r % 2) * 3, y - 3.4, y, z - 9, z + 7, m["cap"])
            )
    for i in range(3):
        for k in range(3):
            out.append(slab("pack", -142 + i * 9, -135 + i * 9, y - 5, y, 316 + k * 24, 336 + k * 24, m["labelgrey"]))
    out += [
        slab("chip", -106 + i * 11, -99 + i * 11, y - 4, y, z, z + 30, m[c])
        for i in range(2)
        for z, c in ((320, "tan"), (362, "cap"))
    ]
    out += [slab("conn", x, x + 34, y - 7, y, 284, 296, m["tan"], 0.6, 1) for x in (-60, -14)]
    return out


def slides(m):
    """Telescopic slides of the drive and their yellow blocks, on the frame."""
    out = []
    for s, x in ((-1, lay.DISK[0] - 5), (1, lay.DISK[1] + 5)):
        out.append(slab("slide", x - 4, x + 4, Y0 + 4, 330, 288, 346, m["steel"], 0.6, 1))
        a, b = sorted((s * 215.5 + (2 if s > 0 else 0), s * 236.0))
        out.append(slab("slide_block", a, b, Y0 - 9, Y0 - 0.2, 184, 256, m["yellow"], 0.8, 1))
        out += panhead(m, [((a + b) / 2, z) for z in (196, 212, 228, 244)], Y0 - 9, 3.2, 1.8, -1, 8, mat="steel")
    return out


def front_view(m, arts):
    """Everything seen through the open front door of the closed model; its names begin with fill_ and so stay out of the opened one."""
    out = blower(m) + drive(m, arts)
    for name in lay.CARDS:
        out += [*card_front(m, arts, name), board(m, name)]
    for ob in out:
        ob.name = "fill_" + ob.name
    return out
