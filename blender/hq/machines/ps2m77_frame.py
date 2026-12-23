"""Steel, drives, power supply and cables inside the IBM PS/2 Model 77. Millimetres of the unit's own frame, moved to
the desk by `seat`. Sources and estimates: ps2m77.sources.md, "Inside".
"""

import geo

from machines import ps2m77_layout as lay
from machines import ps2m77_rear as rear
from machines.ps2m77_boards import BX, BY, BZ, DY, Kit
from machines.ps2m77_unit import LEFT, RIGHT, D, at

FLOOR = 6.0
TOP = 153.0  # underside of the cage's top plate
REAR = 147.0  # rear edge of the drive cage
MID = 88.5  # partition between the two bays
CAGE = (-77.5, 211.0)


def seat(obs):
    return [geo.move(o, (0, DY, 0)) for o in obs]


def rect(x0, x1, y0, y1, r=1.0):
    return geo.rrect(x1 - x0, y1 - y0, r, 2, (x0 + x1) / 2, (y0 + y1) / 2)


def holed(m, name, outline, axis, a, b, holes, mat="steelgrey"):
    """Sheet with openings: outline and holes are 2D outlines in the plane across `axis`."""
    ob = geo.prism(name, outline, axis, a, b, m[mat])
    if holes:
        geo.cut(ob, [geo.prism("s", h, axis, a - 5, b + 5, None) for h in holes], m[mat])
    return ob


def notch(m, frame):
    """Openings that the closed model has no need of: for the ports and for the voltage switch."""
    for ob in frame:
        if ob.name.startswith("rearframe"):
            x0, x1 = rear.X(rear.NOTCH[1] + 7), rear.X(rear.NOTCH[0] - 7)
            y = rear.STEEL + DY
            for r in (rect(x0, x1, 12, 44, 0.5), rect(rear.X(115), rear.X(95), rear.Z(141.5), rear.Z(125.5), 0.5)):
                geo.cut(ob, [geo.prism("s", r, "y", y - 9, y + 9, None)], m["steelgrey"])


def chassis(m, arts):
    g, k, out = m["steelgrey"], Kit(arts), []
    # low side walls with the raised lips that guide the cover
    for s in (-1, 1):
        x = s * 212.6
        pts = [(19, FLOOR)]
        for i in range(4):
            y0 = 34 + 88 * i
            pts += (
                [(y0 + 48, 27), (y0 + 50, 35), (y0 + 76, 35), (y0 + 78, 27)]
                if i
                else [(19, 27), (y0 + 48, 27), (y0 + 50, 35), (y0 + 76, 35), (y0 + 78, 27)]
            )
        pts += [(D - 11, 27), (D - 11, FLOOR)]
        out.append(geo.prism("panside", pts, "x", x - 0.5, x + 0.5, g))
        out.append(
            geo.box("frontside", (1.0, 20 if s < 0 else 132, 148), (s * 211.8, 19 + (10 if s < 0 else 66), FLOOR), g, 0)
        )
        out.append(geo.box("rearside", (1.0, 16, 142), (s * 213, D - 18.5, 18), g, 0))
    # drive cage: top, side towards the cards, partition, shelves
    top = holed(
        m,
        "cagetop",
        rect(CAGE[0], CAGE[1], 19, REAR, 1.5),
        "z",
        TOP,
        TOP + 1,
        [rect(80, 98, 70, 124), rect(80, 98, 18, 58)],
    )
    x0 = CAGE[0]
    win = [rect(60 + 26 * i, 76 + 26 * i, z, z + 12) for z in (30, 70, 104) for i in range(3)]
    side = holed(m, "cageside", rect(19, REAR, FLOOR, TOP), "x", x0, x0 + 1, win)
    part = holed(
        m,
        "partition",
        rect(19, REAR - 6, FLOOR, TOP),
        "x",
        MID - 0.5,
        MID + 0.5,
        [rect(40, 78, 30, 66), rect(92, 130, 30, 66), rect(40, 130, 84, 108)],
    )
    out += [top, side, part]
    out.append(
        holed(
            m,
            "shelf",
            rect(MID, CAGE[1], 24, REAR - 4),
            "z",
            113,
            114,
            [rect(110, 140, 50, 84), rect(160, 190, 50, 84)],
        )
    )
    out += [
        geo.box("runner", (9, REAR - 26, 1), (x + 4.5 * s, 24 + (REAR - 26) / 2, z), g, 0)
        for x, s in ((x0 + 1, 1), (MID - 0.5, -1))
        for z in (72, 117.6)
    ]
    out += [
        geo.box("column", (1, 24, TOP - FLOOR), (-91.4, 134, FLOOR), g, 0),
        geo.box("column", (13.5, 1, TOP - FLOOR), (-84.4, 122.5, FLOOR), g, 0),
    ]  # the riser's plate lies against it
    out.append(geo.box("reartop", (424, 12, 1), (0, rear.STEEL - 7, 160), g, 0))
    out.append(
        geo.box("post", (1, 12, 117.5), (rear.X(WINDOW - 6), rear.STEEL - 7.2, 43.5), g, 0)
    )  # above the port plate
    for x, y in ((150, 92), (44, 96), (-42, 96)):  # shallow dimples of the top plate
        k.at(x, y, TOP + 1).tube([(8.0, 0.02), (6.6, -0.02 + 0.5), (5.0, 0.55, "tin"), (4.6, 0.2)], "zincdark", "z", 20)
    for x, y, r in ((-62, 118, 2.4), (196, 60, 2.4), (62, 128, 2.0)):
        k.at(x, y, TOP + 1).spot(r, "hole")
    for z in (44, 84, 124):  # black clips in the cage's side
        for y in (48, 92):
            k.at(x0 - 0.8, y, z).box(3.6, 7.0, 5.0, "wblack")
            k.box(2.0, 13.0, 1.4, "wblack", z=1.8)
    for x, y, a, b in (
        (-150, 90, 26, 9),
        (-120, 130, 9, 9),
        (-40, 130, 40, 12),
        (30, 90, 16, 16),
        (140, 60, 36, 12),
        (150, 230, 24, 10),
        (120, 340, 12, 12),
        (190, 300, 10, 22),
    ):
        k.at(x, y, FLOOR).box(a, b, 0.04, "hole", z=0.02)
        k.at(x, y, 4.96, rx=180).box(a, b, 0.04, "hole", z=0.02)  # the same holes from below
    for x, y in ((-190, 60), (-60, 60), (60, 60), (190, 60), (-190, 340), (0, 340), (150, 380), (-60, 200), (60, 200)):
        k.at(x, y, FLOOR).tube([(4.4, 0.02), (4.0, 0.9), (2.0, 1.0)], "zincdark", "z", 12)
        k.at(x, y, 4.96, rx=180).tube([(4.4, 0.02), (4.0, 0.7), (2.0, 0.8)], "zincdark", "z", 12)
    y = rear.STEEL - 1.05  # rear wall from inside: a raised field and the holes beside it
    k.at(20, y, 104, rx=90).box(56, 38, 0.9, "zinc", taper=1.2)
    k.box(42, 24, 0.5, "zinc", z=0.9, taper=0.8)
    for x, z in ((70, 128), (70, 88), (-30, 140), (-30, 70), (64, 60), (-16, 56)):
        k.at(x, y, z, rx=90).tube([(3.4, 0), (3.4, 2.0), (2.0, 2.6)], "tin", "z", 8)
    for x in (rear.X(142), rear.X(260)):  # nuts of the cover screws
        k.at(x, y, rear.Z(14), rx=90).tube([(6.0, 0), (6.0, 7.0), (3.0, 7.1)], "tin", "z", 6)
    return [*seat(out), k.make("bits_chassis", m["inside"])]


WINDOW = rear.WIN[0]


def retainer(m, arts):
    """Strip across the front of the cage that locks the drives, with the blue touch point of its handle."""
    g, k = m["steelgrey"], Kit(arts)
    z = TOP + 2.2
    strip = holed(m, "strip", rect(CAGE[0] - 1, CAGE[1], 19.6, 41, 1.0), "z", z, z + 1.2, [rect(-34, 22, 24, 36, 4)])
    out = [strip, geo.box("retlip", (CAGE[1] - CAGE[0], 1.0, 4), ((CAGE[0] + CAGE[1]) / 2, 41, z - 1), g, 0),
           geo.box("retpost", (1.2, 14, 118), (CAGE[0] - 4.6, 34, 38), g, 0), geo.box("retfoot", (5, 14, 1.2), (CAGE[0] - 2.4, 34, z), g, 0)]  # fmt: skip
    k.at(-6, 29.5, z + 1.2, rx=-24).box(56, 13, 1.6, "zinc", floor=True)
    k.box(54, 5.6, 0.5, "handle", y=-2.6, z=1.6)
    k.at(170, 30, z + 1.2).box(30, 9, 0.1, "white")
    return [*seat(out), k.make("bits_retainer", m["inside"])]


def guide(m, arts):
    """Cream card guide behind the front wall: five shelves with windows between them."""
    k = Kit(arts)
    x0, x1, y0, y1 = -205.0, -98.0, 35.0, 52.0
    zs = [rear.Z(v) for v in rear.SLOTS]
    mid, w = (x0 + x1) / 2, x1 - x0
    for z in [q - 10.2 for q in zs] + [zs[-1] + 10.2 - 1.5]:
        k.at(mid, (y0 + y1) / 2, z).box(w, y1 - y0, 1.8, "cream", floor=True)
        for s in (-1, 1):  # sloping mouths
            k.at(x0 + 7 if s < 0 else x1 - 7, y1 + 3, z).box(12, 6.4, 1.6, "cream", floor=True)
    for z in zs:
        for i in range(6):
            k.at(x0 + 1.4 + (w - 2.8) / 5 * i, y0 + 1.2, z - 8.4).box(3.2, 2.4, 18.6, "cream")
        k.at(mid, y0 + 1.2, z + 3.4).box(w, 2.2, 6.6, "cream", floor=True)
    base = zs[0] - 10.2
    for x in (x0 + 2, mid - 14, mid + 14, x1 - 2):
        k.at(x, 38, 7).box(3.0, 28, base - 7, "cream")
    k.at(mid, 38, 7).box(w, 28, 2.2, "cream", floor=True)
    k.at(mid, 40, 9.2).screw(3.6)
    return [k.make("bits_guide", m["inside"])]


# --- drives ---------------------------------------------------------------------------------


def diskette(m, arts):
    """3.5-inch drive behind its front, in the sheet tray with the two rails."""
    k, x, z = Kit(arts), at(224.5, 0)[0], 121.0
    k.at(x, 85, z).box(101.6, 148, 24.6, "fdblack", floor=True)
    k.at(x, 87, z + 24.6).box(101.0, 140, 0.9, "fdgrey")
    k.at(x + 6, 52, z + 25.54, 90).label("fdfru", 44, 9)
    k.at(x - 14, 100, z + 25.54, 90).label("fdlabel", 62, 20)
    k.at(x, 10.4, z + 2).box(96, 1.6, 20, "chip")
    for s in (-1, 1):  # rails with their clips
        q = x + s * 58.5
        k.at(q, 88, z + 1).box(1.2, 128, 13, "zinc", floor=True)
        k.at(q - s * 3.6, 88, z + 1).box(7.6, 128, 1.0, "zinc", floor=True)
        for y in (48, 104):
            k.at(q + s * 0.7, y, z + 4).box(0.5, 9, 7, "white")
            k.at(q + s * 0.6, y + 15, z + 7.4, 0, s * 90).tube([(2.4, 0), (1.8, 0.9)], "tin", "z", 10)
    k.at(x, 88, z - 1.2).box(116, 128, 1.0, "zinc", floor=True)
    k.at(x + 18, 160.6, z + 6).box(52, 4.4, 8, "socket")
    for i in range(20):
        for q in (0, 2.54):
            k.at(x + 18 + (i - 9.5) * 2.54, 164, z + 8.8 + q).box(0.6, 3.0, 0.6, "gold", floor=True)
    k.at(x - 34, 160.6, z + 6).box(12, 4.4, 8, "nylon")
    k.at(x + 6, 80, z - 1.22, rx=180).box(60, 80, 0.04, "hole")  # opening in the tray, the drive's board above it
    k.box(56, 76, 0.03, "pcbmain", z=0.04)
    return [k.make("bits_diskette", m["inside"])]


def hard_disk(m, arts):
    """3.5-inch SCSI disk in its sheet frame, behind the upper right blank."""
    k, x, z = Kit(arts), 150.0, 116.0
    k.at(x, 86, z + 5).box(100.6, 145, 24, "hddblack", floor=True, taper=0.8)
    k.at(x, 86, z + 29).box(92, 132, 2.0, "cast", taper=2.0)
    k.at(x - 8, 70, z + 31.05, 90).label("hddlabel", 70, 44)
    for sx in (-1, 1):
        for y in (26, 86, 146):
            k.at(x + sx * 42, y, z + 31).screw(2.2, 0, 0.8)
        k.at(x + sx * 51.6, 86, z).box(1.0, 134, 18, "zinc", floor=True)
        for y in (44, 122):
            k.at(x + sx * 52.1, y, z + 11, 0, sx * 90).tube([(2.6, 0), (2.0, 0.8)], "tin", "z", 10)
    k.at(x, 86, z).box(103, 134, 1.0, "zinc", floor=True)
    k.at(x, 84, z + 3.0).box(98, 140, 1.6, "darkgreen", floor=True)
    k.at(x - 10, 160, z + 6).box(68, 5, 9, "socket")
    for i in range(25):
        for q in (0, 2.54):
            k.at(x - 10 + (i - 12) * 2.54, 163.4, z + 9.2 + q).box(0.6, 3.4, 0.6, "gold", floor=True)
    k.at(x + 38, 160, z + 6).box(21, 5, 10, "nylon")
    return [k.make("bits_disk", m["inside"])]


def control_back(m, arts):
    """Behind the control panel: carrier, power switch and loudspeaker."""
    k = Kit(arts)
    x0, x1 = at(RIGHT[0] + 2, 0)[0], at(RIGHT[1] - 2, 0)[0]
    mid = (x0 + x1) / 2
    k.at(mid, 9.4, 22).box(x1 - x0, 1.4, 93, "creamdark", floor=True)
    for x in (x0 + 0.8, x1 - 0.8):
        k.at(x, 20, 22).box(1.6, 22, 93, "creamdark", floor=True)
    x, _ = at(410.6, 0)
    k.at(x - 1, 26, 76).box(16, 28, 20, "wblack", floor=True)
    for i in range(2):
        k.at(x - 5 + 8 * i, 42, 84).box(1.0, 6, 5, "tin")
    k.at(mid - 6, 10.2, 46, rx=-90)
    k.tube([(27, 0), (27, 2.0), (23, 3.4), (14, 11.0), (14, 11.2, "zincdark"), (14, 19), (12.4, 20)], "cone", "z", 28)
    k.at(mid - 20, 13, 84).box(22, 5, 12, "pcbmain")
    for s, c in ((-1, "wred"), (1, "wblack")):  # its own short lead, up to the plug behind the cage
        k.at().lead(
            [(x - 1 + 4 * s, 44, 86), (x - 12, 60, 88 + s), (134, 110, 90 + s), (130 + s, 164, 90 + s)], 0.8, c, 5
        )
    k.at(130, 162, 86.4).box(10, 8, 7.2, "wwhite", floor=True)
    return [k.make("bits_control", m["inside"])]


# --- power supply ---------------------------------------------------------------------------

PSU = dict(x0=99.0, x1=210.0, y0=166.0, y1=262.0, y2=382.0, low=78.0, high=151.0)


def supply(m, arts):
    """L-shaped zinc box: the tall part with the fan at the rear, the low part running forward."""
    p, g, k = PSU, m["steelgrey"], Kit(arts)
    mid = (p["x0"] + p["x1"]) / 2
    prof = [
        (p["y0"], 7.5),
        (p["y2"], 7.5),
        (p["y2"], p["high"]),
        (p["y1"], p["high"]),
        (p["y1"], p["low"]),
        (p["y0"], p["low"]),
    ]
    box = geo.prism("psubox", prof, "x", p["x0"], p["x1"], g, 1.0, 1)
    x, z = rear.X(rear.FAN[0]), rear.Z(rear.FAN[1])  # room for the fan and the mains inlet of the closed model
    geo.cut(box, [geo.cylinder("s", 45.8, p["y2"] - 24, p["y2"] + 9, "y", None, (x, z), 36)], g)
    x, z = rear.X(rear.MAINS[0]), rear.Z(rear.MAINS[1])
    geo.cut(box, [geo.box("s", (33, 40, 29), (x, p["y2"] + 2, z - 15.5), None, 0)], g)
    k.at(mid - 6, 306, p["high"] + 0.06, 180).label("danger", 78, 66)
    for i in range(3):  # air slots towards the board, on both parts
        for j in range(8):
            k.at().slot(284 + 19 * i, 34 + 7.4 * j, p["x0"] - 0.04, 15, 3.4, -1)
            if j < 6:
                k.slot(184 + 19 * i, 20 + 7.4 * j, p["x0"] - 0.04, 15, 3.4, -1)
    for i in range(9):  # upright slots over the low part
        k.at(p["x0"] + 26 + 7.4 * i, p["y1"] - 0.06, 112).box(3.4, 0.05, 28, "hole")
    k.at(p["x0"] - 0.06, 276, 136).box(0.05, 12, 5, "hole")
    k.at(p["x0"], 266, 134, 0, -90).tube([(3.0, 0), (2.4, 1.6)], "tin", "z", 10)
    k.at(p["x1"] + 0.06, 318, 84, 90, 0, 90).label("rating", 84, 52)
    k.at(*BUSH, p["low"]).tube([(11, 0), (11, 3.2), (8, 5.4), (6.4, 5.4)], "wblack", "z", 20)
    for y in (186, 236):
        k.at(p["x1"] - 12, y, p["low"]).screw(2.8)
    return [*seat([box]), k.make("bits_psu", m["inside"])]


BUSH = (118.0, 246.0)


def shanks(m):
    """Threads of the two cover screws, which show once these are loose."""
    y = rear.STEEL
    return seat(
        [
            geo.cylinder("shank", 3.0, y - 9, y + 2, "y", m["screwblack"], (rear.X(u), rear.Z(14)), 12)
            for u in (142, 260)
        ]
    )


def supply_screws(m):
    out = []
    for u, v in ((22.5, 20.5), (125.5, 20.5), (22.5, 116.5), (125.5, 116.5)):
        x, z = rear.X(u), rear.Z(v)
        ob = geo.cylinder("psuscrew", 3.6, rear.STEEL, rear.STEEL + 2.6, "y", m["steel"], (x, z), 12, 0.4)
        out += [
            rear.slotted(m, ob, x, z, rear.STEEL + 2.6, 30 + u, 1.0, 1.0),
            geo.cylinder("psushank", 1.9, rear.STEEL - 7, rear.STEEL, "y", m["steel"], (x, z), 8),
        ]
    return seat(out)


# --- cables ---------------------------------------------------------------------------------


def plug_at(name):
    a, h = lay.mm(*lay.POWER[name])
    return BX + a, BY + h, BZ


def power_leads(m, arts):
    k = Kit(arts)
    bx, by, bz = *BUSH, PSU["low"] + 4
    x, y, z = plug_at("P1")
    k.at(x, y, z + 7).box(10.6, 31.6, 13, "wblack")
    for i in range(4):  # thick pairs to the system board
        for s in (-1, 1):
            c = "wred" if i in (0, 1) else "wblack"
            q = y + (i - 1.5) * 8 + s * 1.6
            k.at().lead([(x + s * 2.4, q, z + 19), (x + s * 2.4, q - 1, z + 34), (x + 18 + 2 * i, (q + by) / 2, z + 62 + 2 * s), (bx - 6 + 1.6 * i, by + s * 3, bz + 9), (bx - 5 + 2.6 * i, by + s * 2.4, bz - 2), (bx - 5 + 2.6 * i, by + s * 2.4, bz - 50)], 1.7, c, 6)  # fmt: skip
    x, y, z = plug_at("P2")
    k.at(x, y, z + 3).box(16.4, 4.6, 11, "nylon")
    for i, c in enumerate(("wwhite", "worange", "wblack", "wblue", "wyellow", "wred")):
        q = x + (i - 2.5) * 2.2
        k.at().lead(
            [
                (q, y, z + 13),
                (q, y - 1, z + 26),
                (x + 16 + i, y - 22, z + 52),
                (bx - 8 + i, by + 9, bz + 7),
                (bx - 4 + i, by + 5, bz - 2),
                (bx - 4 + i, by + 5, bz - 50),
            ],
            0.8,
            c,
            5,
        )
    # to the two drives, each with a white four-pin plug
    cols = ("wred", "wblack", "wblack", "wblue")
    for (px, py, pz), turn in (((188, 168, 126.5), 0), ((-29.5, 168, 131), 1)):
        k.at(px, py + 3, pz - 5).box(21, 14, 10, "nylon", floor=True)
        for i, c in enumerate(cols):
            q = px + (i - 1.5) * 5.1
            sway = (
                [(px * 0.6 + bx * 0.4 + 2 * i, 198, 122 + i), (bx - 14 + 2 * i, 222, 108)]
                if turn
                else [(px - 20 + 2 * i, 206, 112 + i)]
            )
            k.at().lead(
                [
                    (q, py + 9, pz),
                    (q, py + 18, pz + 1),
                    *sway,
                    (bx + (i - 1.5) * 2, by - 6, bz + 8),
                    (bx + (i - 1.5) * 1.8, by - 4, bz - 2),
                    (bx + (i - 1.5) * 1.8, by - 4, bz - 50),
                ],
                1.15,
                c,
                5,
            )
    k.at(bx - 8, by - 6, bz + 8).box(9, 3, 9, "nylon")  # cable tie
    return [k.make("bits_leads", m["inside"])]


def panel_lead(m, arts):
    """Sleeved lead from the header on the planar to the plug of the control panel, behind the drive cage."""
    k = Kit(arts)
    x, y, z = plug_at("J19")
    k.at(x, y, z + 4).box(6.0, 13, 11, "wblack")
    way = [
        (x, y, z + 14),
        (x + 3, y - 4, z + 24),
        (x + 16, y - 26, z + 22),
        (91, 262, 30),
        (91, 205, 34),
        (93, 182, 70),
        (106, 178, 88),
        (126, 180, 90),
    ]
    k.at().lead(way, 2.3, "sleeve", 7, 6)
    for s, c in ((-1, "wred"), (1, "wblack")):
        k.lead([(x + s, y + s * 3, z + 14), (x + 1 + s, y - 2, z + 20), (x + 6, y - 8, z + 25)], 0.8, c, 5)
        k.lead([(124, 180, 90), (129, 179.5, 90 + s), (130, 176, 90 + s)], 0.8, c, 5)
    k.at(130, 171.4, 86).box(11, 9, 8, "wblack", floor=True)
    return [k.make("bits_panellead", m["inside"])]


def ribbons(m, arts):
    scsi, fd = Kit(arts), Kit(arts)
    # 50 wires: up from the planar, folded twice, to the rear of the hard disk
    a, h = lay.mm(*lay.SCSI)
    x, y, z = BX + a, BY + h, BZ
    w, top, cy, hx = 58.0, 130.0, 221.0, 140.0
    scsi.at(x, y, z + 3).box(66, 6.0, 12, "conblue")
    scsi.box(60, 3.0, 2.4, "ribbon", z=12)
    scsi.at().flat(
        "ribbon50",
        [
            (x, y - 2, z + 14),
            (x, y - 5, z + 26),
            (x, y - 16, z + 60),
            (x, y - 36, top - 12),
            (x, y - 62, top - 1),
            (x, cy + w / 2, top),
        ],
        w,
        (1, 0, 0),
        4,
    )
    fold(scsi, "ribbon50", x, cy, top, w, 1)
    scsi.at().flat(
        "ribbon50", [(x + w / 2, cy, top + 1), ((x + hx) / 2, cy, top + 3), (hx - w / 2, cy, top + 1)], w, (0, 1, 0), 4
    )
    fold(scsi, "ribbon50", hx, cy, top + 1.6, w, -1)
    scsi.at().flat(
        "ribbon50",
        [(hx, cy - w / 2, top + 2.4), (hx, cy - w / 2 - 6, top + 2), (hx, 177, 128), (hx, 171, 126.6)],
        w,
        (1, 0, 0),
        4,
    )
    scsi.at(hx, 168, 121).box(66, 10, 11, "conblue", floor=True)
    # 34 wires to the diskette drive
    a, h = lay.mm(*lay.FLOPPY)
    x, y = BX + a, BY + h
    fd.at(x, y, z + 3).box(56, 5.4, 12, "nylon")
    fd.box(50, 3.0, 2.4, "ribbon", z=12)
    dx = at(224.5, 0)[0] + 18
    fd.at().flat(
        "ribbon34",
        [
            (x, y - 2, z + 14),
            (x, y - 5, z + 28),
            (x - 2, y - 16, z + 58),
            (dx + 5, y - 38, 106),
            (dx + 1, 192, 117),
            (dx, 178, 129),
            (dx, 171, 131.4),
        ],
        44,
        (1, 0, 0),
        5,
    )
    fd.at(dx, 167.6, 126).box(54, 9, 10, "nylon", floor=True)
    fd.at(dx + 4, 178, 131.4).box(30, 12, 0.5, "tape")
    return [scsi.make("bits_scsi", m["inside"])], [fd.make("bits_fd", m["inside"])]


def fold(k, name, x, y, z, w, s):
    """The square where a ribbon is folded over at 45 degrees: two triangles, one on the other."""
    u0, v0, u1, v1 = k.rects[name][0]
    u, h = (u0 + u1) / 2, w / 2
    a = (
        [(x - h, y + h, z), (x + h, y + h, z), (x + h, y - h, z)]
        if s > 0
        else [(x - h, y + h, z), (x - h, y - h, z), (x + h, y - h, z)]
    )
    b = [(p, q, r + 1.0) for p, q, r in a]
    uva = [(u, v0), (u, v1), (u, v1)] if s > 0 else [(u, v1), (u, v0), (u, v0)]
    for pts in (a, b):
        n = k.at()._add(pts)
        k.poly([n, n + 2, n + 1], [uva[0], uva[2], uva[1]])
        n = k._add(pts)
        k.poly([n, n + 1, n + 2], uva)


def blank_spring(m):
    """Clips behind the blank cover and the grille of the left bay."""
    (x0, _), (x1, _) = at(LEFT[0] + 3, 0), at(LEFT[1] - 3, 0)
    return seat(
        [geo.box("clipbar", (5, 9, 14), (x, 12, z), m["steelgrey"], 0.4, 1) for x in (x0 + 3, x1 - 3) for z in (40, 90)]
    )
