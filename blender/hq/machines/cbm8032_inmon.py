"""Inside the monitor of the CBM 8032: 12 inch picture tube with its yoke, the monitor board and the plate that carries them.

DRAWING   the board: Commodore 321449 (cbm8032_layout.py). Its solder side is seen in photographs A/12 and A/15.
ESTIMATE  the tube behind its glass, the yoke, the plate and its posts: no photograph of an open 8032 monitor was found.
The tube runs along the depth axis of the monitor's front plane, whose far end meets the hump of the rear shell."""

import math

import bits
import geo
from machines import cbm8032_case as case
from machines import cbm8032_layout as lay
from machines import cbm8032_monitor as mon

try:
    from mathutils import Vector
except ImportError:
    Vector = None

S0 = mon.TUBE[1]  # middle of the tube up the front plane
B, BT = lay.MZ, lay.MZ + 1.6
CONE = [(58, 274, 226, 22), (76, 262, 208, 36), (94, 226, 174, 46), (112, 178, 140, 50), (130, 128, 112, 48), (146, 90, 88, 43), (160, 62, 62, 30.9), (170, 46, 46, 22.9)]  # fmt: skip
SOCKET = ("#262628", "#7a4a2c", "#e8c83a", "#4f8a4a", "#2f62a8", "#c8323c")
YOKE = ("#c8323c", "#262628", "#e8e4d6")
EARS = [(sx * 141.0, S0 + sz * 92.0) for sx in (-1, 1) for sz in (-1, 1)]
NUTS = [(sx * 112.0, y) for sx in (-1, 1) for y in (300.0, 365.0)]


def dye(ob, m, uv, col):
    """Give a plain shape one flat colour of the atlas."""
    import pipeline as pl

    ob.data.materials.clear()
    ob.data.materials.append(m["bits"])
    for q in pl.layer(ob.data, "art").data:
        q.uv = uv[col]
    return ob


def ring(w, h, r, y, grow=0.0):
    return geo.xz(geo.rrect(w + 2 * grow, h + 2 * grow, r + grow, 7, 0, S0), y)


def tube(m, uv, rects):
    """Bulb with its rimband, deflection yoke, neck with the gun, socket. In the front plane's frame, then set upright."""
    _, _, apex, rad = mon.TUBE
    skirt = [Vector((p.x, geo.tube_y(p.x, p.z, S0, apex, rad) + 0.3, p.z)) for p in ring(272.4, 224.4, 19, 0)]
    out = [
        dye(
            geo.loft(
                "cone", [skirt, ring(274, 226, 20, 43), *(ring(w, h, r, y) for y, w, h, r in CONE)], m["bits"], False
            ),
            m,
            uv,
            "aqua",
        )
    ]
    band = [ring(274, 226, 21, y, d) for y, d in ((44, 0.2), (44, 1.4), (57, 1.4), (57, 0.2))]
    out.append(dye(geo.loft("band", band, m["bits"], False, False), m, uv, "band"))
    k = bits.Kit(uv, rects)
    for x, z in EARS:
        s = math.copysign(1, x)
        k.at(x - s * 3, 50, z, 0, 0, -90).box(18, 13, 1.4, "plate", floor=True)
        k.at(x + s * 2, 51.4, z, 0, 0, -90).screw(4.4, 0, 2.6)
    k.at(0, 0, S0)  # yoke: flared winding, dark housing with its ferrite ring, clamp and magnet rings
    k.tube([(38, 149), (47, 151), (49, 156), (46, 162), (38, 164)], "copper", "y", 32, "winding")
    k.tube([(38, 164), (39, 166), (39, 186), (36, 188)], "ferrite", "y", 32)
    k.tube([(36, 188), (38, 190), (38, 194), (24, 196)], "yoke", "y", 32)
    k.tube([(27, 197), (27, 199.4), (15, 199.4)], "steel2", "y", 28)
    k.tube([(27, 200.4), (27, 202.8), (15, 202.8)], "steel2", "y", 28)
    k.tube([(18, 194), (18, 216), (14.6, 216)], "yoke", "y", 20)
    k.tube([(19, 206), (19, 212)], "plate", "y", 20)
    for a in (0.6, 2.7):  # tabs that turn the magnet rings
        k.at(30 * math.cos(a), 198, S0 + 30 * math.sin(a), 0, -math.degrees(a)).box(
            8, 1.6, 4, "steel2", z=-2, floor=True
        )
    for i in range(4):
        k.at(41, 176, S0 + 15 - i * 9).box(6, 4, 3, "pin", floor=True)
    k.at(0, 0, S0)  # gun, seen through the glass of the neck
    k.tube(
        [
            (5, 222),
            (8.6, 224),
            (8.6, 238),
            (6.4, 239),
            (6.4, 246),
            (9.2, 247),
            (9.2, 254),
            (5.6, 255),
            (5.6, 263),
            (9.4, 264),
            (9.4, 268),
        ],
        "pin",
        "y",
        16,
    )
    for i in range(3):
        a = i * 2.1 + 0.5
        k.at(10.6 * math.cos(a), 0, S0 + 10.6 * math.sin(a)).tube([(1.3, 226), (1.3, 268)], "white", "y", 6)
    k.at(0, 0, S0).tube([(17, 277), (17.4, 278), (17.4, 289), (12, 290.6)], "socket6", "y", 24)
    k.at(74, 100, S0 + 66, -40, 0, 26).tube(
        [(15, -3), (14, 2), (7, 5), (6, 11), (3, 13)], "sleeve", "y", 20
    )  # anode cup
    out.append(k.make("bits_tube", m["bits"]))
    out.append(geo.cylinder("neck", 14.3, 168, 277, "y", m["clear"], (0, S0), 24))
    return [mon.on(o, mon.FRONT) for o in out]


def floor(y):
    """Height of the pedestal's top."""
    return 160.1 - 0.0604 * (y - 215.3)


def plate(m, uv):
    """ESTIMATE: sheet on the pedestal, open over the hole of the cover, with posts for the board and four studs below."""
    a, b, w = 262.0, 440.0, 145.0
    out = []
    hw, hd, hy = case.HOLE[0] / 2 + 1, case.HOLE[1] / 2 + 1, case.HOLE[2]
    for x0, x1, y0, y1 in (
        (-w, w, a, hy - hd),
        (-w, w, hy + hd, b),
        (-w, -hw, hy - hd, hy + hd),
        (hw, w, hy - hd, hy + hd),
    ):
        c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        out.append(
            geo.hull(
                "sheet", [(x, y, floor(y) + 0.1) for x, y in c], [(x, y, floor(y) + 1.4) for x, y in c], m["black"]
            )
        )
    for s in (-1, 1):  # arms forward to the frame
        for y0, h in ((240, 2.2), (262, 1.3)):
            out.append(
                geo.hull(
                    "arm",
                    *(
                        [(s * 136 + x, y, floor(y) + q) for x, y in ((-8, y0), (8, y0), (8, 268), (-8, 268))]
                        for q in (h, 3.6)
                    ),
                    m["black"],
                )
            )
    k = bits.Kit(uv)
    for u, v in lay.MONSCREW:
        x, y = lay.mon(u, v)
        k.at(x, y, floor(y) + 1).tube([(3.4, 0), (3.4, B - floor(y) - 1.05)], "plate", "z", 6)
    for x, y in NUTS:
        k.at(x, y, floor(y)).tube(
            [(1.9, -floor(y) + under(y) - 8), (2.1, -floor(y) + under(y) - 7), (2.1, 0)], "pin", "z", 8
        )
    out.append(k.make("bits_studs", m["bits"]))
    for x, z in EARS:  # posts of the moulded frame that carry the tube
        s, wall = math.copysign(1, x), mon.FRONT[0] - z * (mon.FRONT[0] - mon.FRONT[1]) / 255.6
        for x1, d0, d1 in ((wall - 2.5, 8, 21), (152, 20, 49.4)):
            out.append(
                mon.on(
                    geo.box(
                        "post", (x1 - 138, d1 - d0, 16), (s * (138 + x1) / 2, (d0 + d1) / 2, z - 8), m["paint"], 0.6, 1
                    ),
                    mon.FRONT,
                )
            )
    return out


def under(y):
    """Underside of the cover's top."""
    return case.TOP[1] + (y - case.TOP[0]) * (case.R[1] - case.TOP[1]) / (case.R[0] - case.TOP[0]) - case.WALL


def nuts(m, uv):
    k = bits.Kit(uv)
    for x, y in NUTS:
        k.at(x, y, under(y)).tube([(6.0, -1.0), (6.0, 0)], "plate", "z", 16)
        k.tube([(4.4, -4.6), (4.4, -1.0)], "pin", "z", 6)
    return k.make("bits_nuts", m["bits"])


def small(k):
    """The small parts of the drawing."""
    s = lay.MPX
    for i, (n, u, v, sp, t, look) in enumerate(lay.MONLIE):
        k.at(*lay.mon(u, v), BT, 90 * t)
        if look == "res":
            k.axial(min(6.3, sp * s - 2), 1.15, sp * s, strip=f"res{i % 4}", n=6)
        elif look == "big":
            k.axial(sp * s * 0.72, 2.6, sp * s, "clay", z=4, n=10)
        else:
            k.axial(4.6, 1.3 if n != "D260" else 2.2, sp * s, strip="diode", n=6)
    for n, u, v, dia, h in lay.MONCAN:
        k.at(*lay.mon(u, v), BT).can(dia * s, h, "film" if n[0] == "L" else "cap" if dia < 60 else "blackcan")
    for _, u, v, ln, th, t in lay.MONFILM:
        k.at(*lay.mon(u, v), BT, 90 * t).box(
            ln * s, th * s, 6 + ln * s * 0.45, "film" if th > 20 else "orange2", z=0.6, taper=0.5
        )
    for _, u, v in lay.MONQ:
        k.at(*lay.mon(u, v), BT).tube([(2.4, 4), (2.4, 9)], "transistor", "z", 10)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 4), (q, 0, -0.2)], 0.25)


def board(m, uv, rects):
    at = lay.mon
    x0, x1, y0, y1 = lay.MCX - lay.MW / 2, lay.MCX + lay.MW / 2, lay.MY0, lay.MY0 + lay.MH
    k = bits.Kit(uv, rects)
    k.box(x1 - x0, y1 - y0, 1.6, "pcbedge", (x0 + x1) / 2, (y0 + y1) / 2, B, top="mon_top")
    k.quad([(x1, y0, B), (x0, y0, B), (x0, y1, B), (x1, y1, B)], "mon_back")
    small(k)
    for u, v in lay.MONSCREW:
        k.at(*at(u, v), BT).screw(3.4, 0, 2)
    for u, v, w in ((564, 269, 40), (550, 343, 45)):  # square ceramic resistors
        k.at(*at(u, v), BT).box(w, 8, 8, "cement", z=1, taper=0.4, floor=True)
    x, y = at(437, 515)  # regulator on its cooler, a plate folded at the rear and the front
    k.at(x, y, BT).box(31, 36, 1.4, "steel2", z=5, floor=True)
    for q in (-18, 18):
        k.box(31, 1.4, 12, "steel2", 0, q, 5)
    for a, b in ((-10, -12), (10, 12)):
        k.at(x + a, y + b, BT).tube([(2.6, 0), (2.6, 5)], "plate", "z", 6)
    k.at(x, y - 4, BT + 6.4, 0).box(10.2, 15.4, 1.3, "steel2", 0, -2.4)
    k.box(10.2, 8.8, 4.5, "transistor", 0, 2.4, taper=0.3)
    for u, v in ((580, 516), (732, 434), (1106, 594)):  # three transistors with small coolers
        k.at(*at(u, v), BT).box(11, 1.4, 15, "steel2", z=2)
        k.box(8, 3.4, 10, "transistor", 0, 2.4, 4)
        for q in (-2.3, 0, 2.3):
            k.wire([(q, 2.4, 4), (q, 2.4, -0.2)], 0.4)
    for u, v in ((704, 620), (704, 697)):  # preset controls lying flat
        k.at(*at(u, v), BT).box(15, 11, 2, "tan", z=2)
        k.tube([(5, 4), (5, 6), (2.6, 6.2, "black")], "nylon", "z", 16)
    for u, v in ((1141, 872), (1250, 872)):
        k.at(*at(u, v), BT).box(13.5, 8, 9.5, "trim", taper=0.3)
        k.tube([(2.2, 9.5), (2.2, 10.4)], "nylon", "z", 12)
    k.at(*at(1290, 304), BT).box(17, 14, 13, "copper", z=1, taper=0.6)  # driver transformer
    for q in (-1, 1):
        k.box(8, 3.4, 15, "ferrite", 0, q * 9)
    k.box(8, 21, 3, "ferrite", 0, 0, 14)
    k.at(*at(996, 401), BT).box(19, 4.4, 9, "ferrite", z=0.6)
    k.at(*at(1018, 233), BT).box(26, 6, 1, "steel2", z=0.4)  # spring that touches the coating of the tube
    k.wire([(-10, -2, 1), (-6, -4, 3), (0, -5, 4.4), (6, -4, 3), (10, -2, 1)], 0.8, "steel2", 6)
    k.at(*at(1435, 465), BT).tube(
        [(9, 1), (9, 2.4), (6.6, 2.6), (6.6, 14), (9, 14.2), (9, 15.4), (3, 15.6)], "ferrite", "z", 22
    )
    k.at(*at(1388, 640), BT).tube(
        [(8.6, 1), (8.6, 12), (4.2, 12.2, "black"), (4.2, 10, "black")], "copper", "z", 22, "winding"
    )
    k.at(*at(449, 833), BT).box(17.6, 6, 15, "chip", z=2, taper=0.4)
    # line output transistor on its upright plate at the left edge
    x, y = at(1655, 446)
    k.at(x, y, BT).box(1.6, 32, 34, "steel2", z=0.6)
    k.at(x - 0.8, y, BT + 19, 0, -90).tube([(10.5, 0), (10.5, 1.6), (9.4, 2), (9.2, 7), (8.2, 7.8)], "plate", "z", 22)
    # line output transformer with the lead to the tube
    x, y = at(1580, 730)
    k.at(x, y, BT).tube([(16, 1), (16.6, 2.4), (16.6, 24), (15.4, 27), (9, 28), (8.6, 34), (6, 35)], "flyback", "z", 30)
    nx, ny = at(1470, 850)
    k.at((x + nx) / 2, (y + ny) / 2, BT, math.degrees(math.atan2(ny - y, nx - x))).box(
        22, 11, 18, "flyback", z=2, taper=1
    )
    k.at(x - 4, y - 17, BT).box(9, 7, 40, "ferrite", z=1)
    k.box(9, 22, 7, "ferrite", 0, 10, 35, floor=True)
    # brightness control on its bracket, shaft through the rear shell
    px, pz = mon.KNOB[0], mon.BACK[2][1] + mon.KNOB[1]
    ye = y1 - 3
    k.at(px, 0, pz).tube([(11.6, ye - 9), (11.6, ye - 1), (10.6, ye)], "green2", "y", 24)
    k.tube([(12, ye), (12, ye + 1.4), (4.6, ye + 1.4), (4.6, ye + 6)], "plate", "y", 24)
    k.tube([(3.1, ye + 6), (3.1, 463)], "nylon", "y", 16)
    for q in (-1, 1):
        k.at(px + q * 7, ye - 4, BT).box(1.4, 5, pz - BT - 6, "plate")
    for u, v in lay.MONPLUG:
        k.at(*at(u, v), BT).box(12.6, 6, 7, "nylon", taper=0.3)
    x, y = at(536, 942)
    k.at(x, y, BT).box(34, 6, 3.2, "nylon")
    for u in lay.MONPINS:
        k.at(*at(u, 942), BT).box(1.1, 1.1, 10, "pin")
    return k.make("bits_monitor", m["bits"])


LEAD = (92.0, 293.0, 138.0)  # where the lead comes up in front of the board, seen in A/15
LEADS = ("yellow", "green2", "orange2", "white", "blackcan", "copper")


def supply_plug(m, uv):
    """Plug of supply and video at the rear edge of the board, and its lead: over the board and down through the gap in front of it."""
    k = bits.Kit(uv)
    x, y = lay.mon(536, 942)
    k.at(x, y, BT + 3.3).box(34.6, 8, 11, "whiteconn", taper=0.3, floor=True)
    k.at()
    way = [
        (81, 412, BT + 27),
        (80, 392, BT + 26),
        (92, 362, BT + 24),
        (105, 336, BT + 21),
        (107, 317, BT + 13),
        (101, 301, BT + 4),
        (95, 295, 153),
        LEAD,
    ]
    for i, col in enumerate(LEADS):
        a = i * math.pi / 3
        k.wire(
            [
                (x + (i - 2.5) * 5, y, BT + 14),
                (x + (i - 2.5) * 4, y - 3, BT + 21),
                *((u + 1.5 * math.cos(a), v + 0.9 * math.sin(a), w + 1.4 * math.sin(a)) for u, v, w in way),
            ],
            0.75,
            col,
            5,
        )
    k.at(80, 392, BT + 26, -30).box(5, 2.4, 5, "nylon", z=-2.5, floor=True)
    return k.make("bits_supply", m["bits"])
