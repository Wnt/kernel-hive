"""Philips NMS 8250: the metal and plastic between its boards: drive bracket, disk drive, partition with the shelf of the
analog unit, cartridge holder, transformer, switches behind the front.

SCALED     outlines read off two straight-down video frames of an opened machine, squared up on the case, and
           photographs of the front lying on its face (nms8250.sources.md, "Inside"); all within about 3 mm.
ESTIMATED  heights inside, everything on the underside of the drive, the hidden faces of the transformer.
"""

import geo
from machines import nms8250_layout as lay
from machines import nms8250_rear as rear
from machines.nms8250_wires import Kit, shell, wire

FLOOR = 28.8  # top of the drive bracket
ZB = lay.ZB
EARS = (-81.0, 147.6)  # middle of the two ears that hang from the bar


def screwhead(k, x, y, z, r=2.8):
    k.at(x, y, z).screw(r, 0, 1.6)


# --- behind the front ------------------------------------------------------------------


def front_extra(m, uv, rects):
    k = Kit(uv, rects)
    k.at(-161.6, 8, 11.6).box(24, 0.8, 17, "phenol", y=0)
    k.at(-161.6, 18.6, 12.4).box(17, 20, 14.6, "black", floor=True, taper=0.3)
    for i in (-1, 1):
        for j in (0, 1):
            k.at(-161.6 + i * 5, 29.6, 15.6 + j * 7).box(1.0, 5.0, 3.6, "brass", floor=True)
    k.at(162.3, 8.2, 11).box(30, 1.6, 19, "phenol", floor=True)  # reset switch board
    k.at(162.3, 12, 15.4).box(9, 6, 9, "black", floor=True)
    k.at(150.6, 11, 15).box(5, 4.4, 9, "nylon", floor=True)
    k.at(-141, 8.2, 12).box(14, 1.6, 15, "phenol", floor=True)  # lamp board
    k.at(-138, 11, 15).box(5.4, 4.4, 8, "nylon", floor=True)
    for i, q in enumerate(shell(k, "MZ", ZB)):  # lead of the reset switch, under the drive bracket
        wire(
            k,
            [
                (149.6 + i * 2, 13, 19),
                (146, 17 + i * 1.6, 21),
                (100, 18 + i * 1.6, 22),
                (30, 19 + i * 1.6, 23),
                (0, 28 + i * 1.6, 24.4),
                (q[0], q[1] - 2, 25),
                q,
            ],
            0.7,
            ("pink", "white")[i],
            5,
            4,
        )
    out = []
    for s in (-1, 1):  # angle brackets that the two front screws of the bar's chassis hold
        out.append(geo.box("angle", (12, 20, 1.2), (s * 179, 13.6, 45), m["zinc"], 0))
        out.append(geo.box("angle", (1.2, 20, 14), (s * 184.6, 13.6, 45), m["zinc"], 0))
        k.at(s * 178, 17, 46.2).screw(2.6, 0, 1.5)
    return [*out, k.make("bits_front", m["bits"])]


# --- drive and bracket -------------------------------------------------------------------


def bar_extra(m, uv):
    """Screws of the bar: one at each end into the chassis, one into each ear of the drive bracket; tongue at the left."""
    k = Kit(uv)
    for x, y in ((-182, 76.4), (EARS[0], 71), (EARS[1], 71), (182, 76.4)):
        k.at(x, y, 68.6).tube([(4.6, 0), (4.6, 0.5), (4.2, 0.6)], "plate", "z", 14)
        screwhead(k, x, y, 69.2, 3.2)
    k.at(-146, 76, 68.6).box(23, 13, 0.12, "socket", taper=2.0)
    k.at(-149, 76, 68.7).box(14, 7.4, 0.8, "plate", taper=0.8)
    k.at(-146, 76, 69.5).tube([(1.6, 0), (1.6, 0.05)], "socket", "z", 10)
    return [k.make("bits_bar", m["bits"])]


def bracket(m, uv, rects):
    """Plated tray under both drive bays with its low sides, two ears that hang from the bar and two lugs at the rear."""
    plan = [(-73.4, 9), (140, 9), (140, 157), (76, 157), (71, 184), (54, 184), (50, 157), (40, 157), (33, 150), (-20, 150), (-30, 165), (-31, 184), (-49, 184), (-51, 161),
            (-73.4, 161)]  # fmt: skip
    ob = geo.prism("floor", plan, "z", FLOOR - 1.2, FLOOR, m["zinc"])
    tools = [geo.prism("t", geo.rrect(21, 11, 1.4, 2, -15, 139), "z", 20, 34, None)]
    for x, y, r in (
        (-55, 146, 2.2),
        (25, 143, 2.6),
        (24, 96, 2.0),
        (22, 33, 2.0),
        (-31, 28, 4.4),
        (25, 15, 4.0),
        (32, 13, 1.6),
        (-61, 14, 2.6),
        (-61, 97, 2.6),
        (-55, 30, 2.6),
    ):
        tools.append(geo.cylinder("t", r, 20, 34, "z", None, (x, y), 14))
    geo.cut(ob, tools, m["zinc"])
    out = [ob]
    for x, y0, y1, h in ((-72.8, 9, 161, 15), (139.4, 9, 157, 15)):
        out.append(geo.box("side", (1.2, y1 - y0, h), (x, (y0 + y1) / 2, FLOOR), m["zinc"], 0.3, 1))
    for x, s in ((-72.8, -1), (139.4, 1)):  # ears
        out.append(geo.box("post", (1.2, 26, 37.4), (x, 47, FLOOR), m["zinc"], 0.3, 1))
        ear = geo.prism("ear", geo.rrect(17.6, 53, 3, 3, x + s * 8.2, 60.5), "z", 65.4, 66.6, m["zinc"])
        geo.cut(ear, [geo.cylinder("t", 2.0, 60, 70, "z", None, (x + s * 8.2, 71), 14)], m["zinc"])
        out.append(ear)
    rail = geo.box("rail", (6.0, 128, 5.2), (29.6, 84, FLOOR), m["zinc"], 0.4, 1)  # step beside the drive
    out.append(rail)
    k = Kit(uv, rects)
    k.at(29.6, 82, FLOOR + 5.22, 90).label("d61015", 28, 5.0)
    for x, y in ((29.6, 104), (29.6, 34), (29.6, 60)):
        screwhead(k, x, y, FLOOR + 5.2, 2.2)
    for x in (-40, 62.5):
        screwhead(k, x, 175, FLOOR)
    for x, y in ((-60, 12), (20, 12), (110, 12)):  # tabs to the front moulding
        k.at(x, y, FLOOR - 3.6).box(9, 5, 2.4, "plate", floor=True)
    return [*out, k.make("bits_bracket", m["bits"])]


def drive_body(m, uv, rects):
    """Mechanism behind the drive front: tin cover over a black frame, board underneath, motor and connectors at the rear."""
    x0, x1, y0, y1 = 33.6, 136.0, 8.7, 142.0
    prof = [
        (x0, 33.5),
        (x0, 62.4),
        (x0 + 0.8, 63.2),
        (x1 - 0.8, 63.2),
        (x1, 62.4),
        (x1, 33.5),
        (x1 - 0.7, 33.5),
        (x1 - 0.7, 62.4),
        (x0 + 0.7, 62.4),
        (x0 + 0.7, 33.5),
    ]
    tin = geo.prism("drivetin", prof, "y", y0, y1, m["tin"])
    out = [
        tin,
        geo.prism("emboss", geo.rrect(19, 78, 3.4, 3, 88, 84), "z", 63.0, 63.8, m["tin"], 0.5, 2),
        geo.box("emboss", (76, 1.8, 0.4), (84, 22, 63.1), m["tin"], 0.2, 1),
    ]
    k = Kit(uv, rects)
    k.at((x0 + x1) / 2, (y0 + 150) / 2, 31.4).box(x1 - x0 - 2, 150 - y0 - 1, 9, "black", floor=True)
    k.at((x0 + x1) / 2, (y0 + 148) / 2, 29.8).box(x1 - x0 - 4, 148 - y0 - 6, 1.4, "green", floor=True)
    for i in range(46):  # solder joints and flat chips of the drive's own board
        k.at(40 + (i * 37) % 90, 18 + (i * 53) % 122, 29.8, 0, 180).tube([(0.9, 0), (0.5, 0.4)], "solder", "z", 6)
    for x, y in ((60, 60), (96, 100), (64, 112)):
        k.at(x, y, 29.8, 0, 180).box(14, 10, 0.5, "chip")
    k.at(85, 143, 40).box(100, 4, 21, "black", floor=True)
    k.at(110, 151, 49).tube([(7.0, -17), (8.0, -16), (8.0, 16), (7.0, 17)], "capgrey", "x", 20)  # stepping motor
    k.at(110, 151, 49).tube([(2.0, -22), (2.0, 22)], "pin", "x", 10)
    k.at(42.2, 147.5, 36.6).box(12, 9, 9, "nylon", floor=True)  # power, left of the header
    for i in range(4):
        k.at(42.2 + (i - 1.5) * 2.5, 154.6, 41).box(0.8, 4, 0.8, "pin", floor=True)
    k.at(72, 149, 31.6).box(45, 8, 8.6, "header", floor=True)  # 34 way ribbon
    k.at(72, 154.6, 32).box(44, 5, 6.4, "socket", floor=True)
    for x in (44, 126):
        screwhead(k, x, 136, 63.2, 2.2)
    return [*out, k.make("bits_drive", m["bits"])]


# --- partition ----------------------------------------------------------------------------


def partition(m, uv):
    """Steel wall beside the power supply with a shelf along it and a rail across: the analog unit lies on both."""
    wall = geo.box("wall", (1.2, 292, 64), (-92, 174, 2.0), m["zinc"], 0)
    geo.cut(
        wall,
        [
            geo.prism("t", geo.rrect(26, 12, 3, 2, 60, 10), "x", -99, -85, None),
            geo.prism("t", geo.rrect(30, 14, 3, 2, 214, 52), "x", -99, -85, None),
        ],
        m["zinc"],
    )
    shelf = geo.prism(
        "shelf", [(-91.4, 187), (-56, 187), (-56, 321), (-91.4, 321)], "z", 39.2, lay.ZV - lay.THICK, m["zinc"]
    )
    rail = geo.prism(
        "rail",
        [(-56.02, 188), (131, 188), (131, 198), (143, 198), (143, 222), (131, 222), (131, 204), (-56.02, 204)],
        "z",
        39.2,
        lay.ZV - lay.THICK,
        m["zinc"],
    )
    out = [wall, shelf, rail, geo.box("foot", (30, 292, 1.0), (-91.6 + 3.4 - 9.5, 174, 2.0), m["zinc"], 0)]
    out += [
        geo.box("lip", (6.4, 60, 1.0), (-88.2, 90, 60), m["zinc"], 0),
        geo.box("lip", (1.0, 134, 7), (-70, 254, lay.ZV - lay.THICK), m["zinc"], 0),
    ]
    for x in (-40, 62.5):
        out.append(geo.box("tab", (17, 1.2, 14), (x, 187.4, 26.4), m["zinc"], 0))
        out.append(geo.box("tab", (17, 21, 1.1), (x, 177.4, 26.4), m["zinc"], 0))
    k = Kit(uv)
    k.at(139, 216.4, ZB).tube([(3.0, 0), (3.0, 27.2)], "plate", "z", 6)
    k.at(-90.6, 258, 48, 0, 90).tube([(2.4, 0), (2.4, 5)], "nylon", "z", 10)  # wire clip through the wall
    k.at(-83, 258, 45).box(3, 16, 5, "nylon", floor=True)
    return [*out, k.make("bits_partition", m["bits"])]


# --- cartridge unit ---------------------------------------------------------------------------


def cartridge(m, uv, rects):
    """Black holder of the two slots and the upright board on its inner side."""
    k = Kit(uv, rects)
    for z0 in (3.2, 32.4):
        k.at(168.5, 154, z0).box(21.6, 118, 27.6, "socket", floor=True)
        for y in (110, 140, 170, 198):
            k.at(157.4, y, z0 + 2).box(1.2, 5, 23, "black", floor=True)
        k.at(157.2, 154, z0 + 9).box(1.6, 72, 9, "header", floor=True)
    k.at(168.5, 154, 60).box(23, 130, 2.2, "black", floor=True)
    k.at(170, 226, 3.2).box(20, 24, 36, "black", floor=True, taper=0.4)  # its tail, low enough for the analog unit
    k.at(170, 219.6, 39.2).box(19.2, 11.2, 14, "black", taper=0.4)
    k.at(164, 92.4, 3.2).box(14, 6, 44, "black", floor=True, taper=0.3)
    # the board: wide strip with two ears on top, W601 along it, the rows of both slots below
    for y, w, z, h in ((151, 78, 6, 42), (151, 98, 48, 13)):
        k.at(155.4, y, z).box(1.5, w, h, "olive", floor=True)
        k.at(155.4, y, z + 0.6).box(1.7, w - 1.2, h - 1.2, "darkgreen", floor=True)
    k.at(154.2, 151, 47.4).box(0.8, 76.8, 1.4, "darkgreen", floor=True)
    for i in range(25):
        for z in (14, 19, 38, 43):
            k.at(154.4, 151 + (i - 12) * 2.54, z).box(0.6, 1.1, 1.1, "solder", floor=True)
    k.at(153.0, 154.3, 53).box(3.4, 66, 8.4, "header", floor=True)
    for y in (105.5, 196.5):
        k.at(154.5, y, 54, 0, -90).screw(2.4, 0, 1.4)
    return [k.make("bits_cartridge", m["bits"])]


# --- transformer ---------------------------------------------------------------------------------


def transformer(m, uv, rects):
    k = Kit(uv, rects)
    k.at(-140, 288, 5).box(46, 58, 34, "black", floor=True, taper=0.4)  # laminated core lying flat
    for i in range(16):
        k.at(-140, 288, 6.2 + i * 2.05).box(46.4, 58.4, 0.5, "bead")
    k.at(-140, 262, 9).box(40, 15, 26, "winding", floor=True, taper=1.4)
    strap = [(-166, 4), (-164.6, 4), (-164.6, 39.4), (-115.4, 39.4), (-115.4, 4), (-114, 4), (-114, 40.8), (-166, 40.8)]
    out = [geo.prism("strap", strap, "y", 268, 308, m["zinc"], 0.4, 2)]
    out.append(
        geo.prism(
            "wrap",
            [(262, 41), (263, 52), (266, 54.4), (294, 54.4), (297, 52), (298, 41)],
            "x",
            -156,
            -124,
            m["tin"],
            0.8,
            2,
        )
    )
    out.append(
        geo.prism(
            "bracket",
            [(-184.6, 300), (-117, 300), (-114, 303), (-114, 319), (-117, 322), (-184.6, 322)],
            "z",
            56.0,
            57.4,
            m["zinc"],
            0.3,
            1,
        )
    )
    out.append(geo.box("leg", (1.4, 14, 16.6), (-130, 308, 39.6), m["zinc"], 0))
    out.append(geo.box("leg", (1.4, 22, 14), (-184.0, 311, 43), m["zinc"], 0))
    out.append(geo.box("base", (66, 66, 1.4), (-140, 288, 2.4), m["zinc"], 0))
    k.at(-140, 279, 54.45).label("pt", 28, 16)
    k.at(-178, 306, 57.4).screw(3.0, 0, 1.8)
    for i in range(4):  # lead-outs
        k.at(-128 + i * 3, 262, 38.4).wire(
            [(0, 6, 4), (0, 0, 6), (0, -8, 3)], 1.0, ("yellow", "yellow", "blue", "blue")[i], 6
        )
    # rubber boot over the joint of the mains leads, lying on the wires at the rear of the power supply
    k.at(-110, 215, 48, 24)
    k.tube(
        [
            (5, -20),
            (6.4, -18.4),
            (9.4, -15.6),
            (12.6, -11.6),
            (14.6, -7),
            (15.4, -2),
            (15.2, 3),
            (13.8, 7.6),
            (11.2, 11.4),
            (8, 14),
            (6, 17.4),
            (5.4, 21),
            (5.2, 24),
        ],
        "socket",
        "y",
        20,
    )
    return [*out, k.make("bits_transformer", m["bits"], 50)]


def cord(m, uv, at):
    """The mains cord that cannot be pulled out, as it lies behind the closed machine, in the frame of the case."""
    x, y, z = at[0] + rear.GLAND[0], at[1] + rear.FACE, at[2] + rear.GLAND[1]
    path = [
        (x, y - 1, z),
        (x, y + 12, z - 1),
        (x - 12, y + 30, z - 24),
        (x - 44, y + 44, 8),
        (x - 80, y + 66, 3),
        (x - 112, y + 130, 3),
        (x - 116, y + 190, 4.6),
        (x - 116, y + 205, 6.6),
    ]
    out = [rear.flat_cord("cordpc", path, m["cord"]), *rear.euro_plug(m, (x - 116, y + 237, 0), 180)]
    for o in out:
        geo.move(o, [-c for c in at])
    k = Kit(uv)  # inside the case, up to the joint under the rubber boot
    x, y, z = rear.GLAND[0], rear.FACE - 2, rear.GLAND[1]
    wire(
        k,
        [(x, y, z), (x, y - 14, z), (x - 4, y - 38, z - 2), (-111.4, 256, 52.4), (-119.4, 236, 48.6)],
        2.6,
        "black",
        7,
    )
    for i, col in enumerate(
        ("wblue", "brown")
    ):  # its two leads with crimped ends, in the boot until the cord is unplugged
        a, b = -120.0 + i * 3.0, 237 + i
        wire(k, [(a, b, 48.5), (a, b - 4, 48.5), (a, b - 7, 48.4)], 0.9, col, 5, 2)
        wire(k, [(a, b - 7, 48.4), (a, b - 10, 48.4), (a, b - 13, 48.4)], 1.3, "nylon", 6, 1)
    return [*out, k.make("bits_cord", m["bits"], 60)]


def posts(m, uv):
    """Stand-offs of the main board and the power supply board on the bottom sheet, with their screws."""
    k = Kit(uv)
    for p, x, y in lay.HOLES:
        k.at(*lay.PAGE[p](x, y), 2.0).tube([(4.4, 0), (3.2, 1.4), (3.2, ZB - lay.THICK - 2.0)], "plate", "z", 12)
    for x, y in lay.P_HOLES:
        k.at(*lay.E(x, y), 2.0).tube([(3.4, 0), (2.8, 1), (2.8, lay.ZP - lay.THICK - 2.0)], "nylon", "z", 10)
    return [k.make("bits_posts", m["bits"])]


def board_screws(m, uv, places, z):
    k = Kit(uv)
    for x, y in places:
        k.at(x, y, z).screw(2.9)
        k.at(x, y, z - 6).tube([(1.4, 0), (1.4, 6)], "pin", "z", 8)
    return [k.make("bits_screws", m["bits"])]
