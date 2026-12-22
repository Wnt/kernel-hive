"""The inside of the 1983 PAL Commodore 64: main board ASSY 250407 and what sits on it.

SCALED     every place on the board from Commons "0430 - C64 Mainboard ASSY250407 RevB.jpg"
           (Sven Petersen, CC BY-SA 4.0), a straight view from above. `PX` numbers below are
           pixels of its 3840 px width; 9.45 px = 1 mm from the 48.26 mm pin row of a
           40-pin chip. The same scale gives 398 mm for the case, 404 by c64-wiki.
           Keyboard underside and wiring from "C64 open.jpg", "Commodore 64 -- keyboard wires.jpg".
ESTIMATED  heights of parts, the layout under the video shield (taken from the older board in
           "C64motherboard.jpg"), the outline of the foil-faced cardboard under the board (the
           photo of the opened machine shows only its left and front edges).

Opening (three screws in the base, then the lid turns up on its rear tabs) and the order of
the steps are in `STEPS`.
"""

import math

import bits
import c64
import commodore as cbm
import geo
import openable as op
import pipeline as pl

PXMM, CX, CY = 9.45, 1926.0, 1000.0
ZB = 15.0  # top of the board, where the finger strips of the closed model lie
BOARD = [(122, 182), (312, 182), (312, 78), (788, 78), (788, 188), (1110, 188), (1110, 78), (1360, 78), (1360, 190),
         (1475, 190), (1475, 95), (3700, 95), (3700, 1736), (122, 1740)]  # fmt: skip
BW, BH = (122, 3700), (78, 1740)

# id, refdes, x, y, pins, wide, socket, printed lines
CHIPS = [
    ("ic_cia1", "U1", 378, 597, 40, 1, 1, ("MOS", "6526", "2383")),
    ("ic_cia2", "U2", 588, 600, 40, 1, 1, ("MOS", "6526", "2383")),
    ("ic_basic", "U3", 808, 692, 24, 1, 0, ("901226-01", "BASIC")),
    ("ic_kernal", "U4", 998, 695, 24, 1, 0, ("901227-02", "KERNAL")),
    ("ic_chargen", "U5", 1183, 695, 24, 1, 0, ("901225-01", "CHAR ROM")),
    ("ic_cpu", "U7", 1400, 598, 40, 1, 1, ("MOS", "6510 CBM", "2983")),
    ("ic_pla", "U17", 1663, 532, 28, 1, 0, ("251064-01", "PLA")),
    ("ic_sid", "U18", 1655, 1022, 28, 1, 1, ("MOS", "6581", "0683")),
    ("ram_color", "U6", 1479, 1085, 18, 0, 0, ("MSM2114L", "3258")),
    ("ic_vic2", "U19", 2195, 1135, 40, 1, 1, ("MOS", "6569", "2483")),
    *(("ram", u, x, y, 16, 0, 0, ("M3764-15RS", "JAPAN"))
      for u, x, y in (("U9", 502, 1095), ("U10", 632, 1095), ("U11", 764, 1095), ("U12", 892, 1095),
                      ("U21", 505, 1445), ("U22", 635, 1445), ("U23", 765, 1445), ("U24", 892, 1445))),
    *(("ic_logic", u, x, y, n, 0, 0, (s,)) for u, x, y, n, s in (
        ("U8", 365, 1105, 14, "SN7406N"), ("U13", 1060, 1095, 16, "HD74LS257P"), ("U15", 1198, 1095, 16, "SN74LS139N"),
        ("U27", 1340, 1105, 14, "HD74LS08P"), ("U20", 365, 1455, 14, "NE556N"), ("U25", 1060, 1450, 16, "HD74LS257P"),
        ("U26", 1195, 1422, 20, "SN74LS373N"), ("U14", 1338, 1445, 16, "HD74LS258P"), ("U16", 1483, 1458, 14, "HD14066BP"),
        ("U28", 1622, 1458, 14, "HD14066BP"), ("U30", 2440, 935, 16, "SN74LS193N"), ("U29", 2600, 930, 14, "SN74LS74N"),
        ("U31", 2440, 1300, 16, "SN74LS629N"), ("U32", 2600, 1300, 14, "MC4044P"))),
]  # fmt: skip

VIC_BOX = (2060, 2908, 798, 1465)
DISCS = [(370, 300), (520, 285), (690, 285), (805, 505), (675, 885), (740, 950), (863, 940), (492, 975), (632, 975), (345, 1225),
         (485, 1262), (488, 1335), (735, 1285), (640, 1335), (870, 1305), (357, 1555), (1348, 300), (1027, 440), (1033, 470),
         (1187, 450), (1170, 515), (1605, 320), (1765, 640), (1642, 815), (1472, 870), (1480, 935), (1810, 1015), (1855, 1200),
         (1758, 1305), (1030, 1225), (1187, 1245), (1320, 1235), (1476, 1230), (1745, 1455), (1748, 1503), (1020, 1575),
         (1232, 1575), (1335, 1575), (1480, 1575), (1610, 1575), (2345, 740), (2720, 670), (2010, 1390), (2207, 1520),
         (2798, 1505), (2795, 1575), (3500, 220), (3495, 340), (3035, 690), (3290, 955), (3140, 1300), (3240, 1300), (3615, 1345)]  # fmt: skip
TURNED = {
    (1765, 640),
    (1855, 1200),
    (2720, 670),
    (2010, 1390),
    (2207, 1520),
    (3500, 220),
    (3495, 340),
    (3035, 690),
    (3290, 955),
}
CANS = [(415, 1340), (528, 1595), (1490, 262), (1820, 1190), (1800, 1090), (1915, 1030), (1925, 1475), (1945, 690), (2470, 1530),
        (2825, 660), (2895, 660), (2935, 1545), (3015, 1550), (3610, 1250)]  # fmt: skip
# kind, x, y, turned
_R, _B = "r", "b"
AXIAL = [
    *((k, 235, y, 0) for k, y in ((_B, 890), (_R, 938), (_B, 985), (_R, 1032), (_B, 1080), (_R, 1127), (_R, 1173), (_R, 1292),
                                  (_R, 1338), ("g", 1387), (_R, 1433), ("g", 1483), (_R, 1527))),
    (_R, 795, 293, 0), (_B, 868, 353, 0), (_R, 868, 400, 0), (_R, 868, 435, 0), ("d", 868, 468, 0), (_R, 865, 868, 0),
    (_R, 535, 915, 0), ("d", 870, 915, 0), (_R, 735, 1243, 0), (_R, 767, 1573, 0), (_R, 1030, 915, 0),
    *((k, 1832, y, 0) for k, y in ((_R, 718), (_R, 775), (_B, 825), (_B, 872), (_R, 915), (_B, 965))),
    (_B, 1805, 1338, 0), (_R, 1805, 1385, 0), (_B, 2505, 760, 0), (_B, 2340, 1500, 0), ("c", 2345, 1570, 0),
    (_B, 3520, 1428, 0), (_B, 3520, 1472, 0), (_R, 3525, 1520, 0), (_R, 735, 433, 1), (_R, 830, 990, 1), (_R, 1775, 435, 1),
    (_R, 1822, 435, 1), (_R, 1869, 435, 1), (_B, 1525, 585, 1), ("c", 3450, 245, 1), ("d", 3290, 1100, 1), ("d", 3290, 1250, 1),
    (_B, 3510, 1300, 1),
]  # fmt: skip
SCREWS = [
    (200, 255),
    (957, 257),
    (1800, 260),
    (195, 1660),
    (1980, 1660),
    (3570, 162),
    (3640, 165),
    (3665, 1180),
    (3638, 1655),
]
BOSSES = [(-183.7, -88.4), (1.7, -88.4), (183.5, -87.3)]

STEPS = [("Ruuvit irti", "Remove the screws"), ("Kansi auki", "Open the lid"), ("Kansi pois", "Lift the lid off"),
         ("Näppäimistö irti", "Take the keyboard out"), ("Emolevy ja suojapahvi ylös", "Lift the main board and shield"),
         ("Pellit auki", "Open the metal cans"),
         ("Piirit irti", "Pull the chips"), ("Liittimet irti", "Take the connectors off")]  # fmt: skip


def X(px):
    return (px - CX) / PXMM


def Y(py):
    return (CY - py) / PXMM


def c64_open_art(a):
    import c64_inside_art

    return c64_inside_art.artwork(a)


def materials(a):
    return {
        **c64.materials(a),
        "board": pl.material("board", "#ffffff", 0.42, tex=f"{a}/c64_board.png"),
        "bits": pl.material("bits", "#ffffff", 0.48, tex=f"{a}/c64_inside.png"),
        "tin": pl.material("tin", "#c9c8c4", 0.36, 0.85),
        "foil": pl.material("foil", "#b9b7b0", 0.5, 0.55),
    }


def hollow_well(x0, x1, y0, y1, z0, z1, mat, name, wall=0.8, r=1.2, bottom=False):
    """Tin box, open below, with a wall thickness."""
    w, d, cx, cy = x1 - x0, y1 - y0, (x0 + x1) / 2, (y0 + y1) / 2

    def ring(i, z):
        return geo.xy(geo.rrect(w - 2 * i, d - 2 * i, max(0.3, r - i), 3, cx, cy), z)

    loops = [ring(wall, z0), ring(0, z0), ring(0, z1 - 0.8), ring(0.8, z1)]
    top = geo.loft(name, loops, mat, False, True)
    inner = geo.loft(name, [ring(wall, z0), ring(wall, z1 - wall)], mat, False, True)
    return [top, inner]


def board(m, uv, rects):
    pts = [(X(x), Y(y)) for x, y in reversed(BOARD)]
    ob = geo.prism("bits_board", pts, "z", ZB - 1.6, ZB, m["board"])
    lay = pl.layer(ob.data, "art").data
    w, h = BW[1] - BW[0], BH[1] - BH[0]
    for f in ob.data.polygons:
        for li in f.loop_indices:
            c = ob.data.vertices[ob.data.loops[li].vertex_index].co
            px, py = c.x * PXMM + CX, CY - c.y * PXMM
            up = f.normal.z > 0.5
            lay[li].uv = ((px - BW[0]) / w, 1 - (py - BH[0]) / h) if up else (0.03, 1 - 400 / h)
    k = bits.Kit(uv, rects)
    fixed(k)
    for i, (x, y) in enumerate(DISCS):
        k.at(X(x), Y(y) + 1.5, ZB, 90 if (x, y) in TURNED else (0, 180)[i % 5 == 0]).disc(8.2, 38 + i * 37 % 34)
    for i, (x, y) in enumerate(CANS):
        k.at(X(x), Y(y), ZB, i * 77, 0, (i * 13 % 9) - 4).can(6.6 if y != 1250 else 8.6, 11.5, strip="can")
    for kind, x, y, turned in AXIAL:
        k.at(X(x), Y(y), ZB, 90 * turned)
        n = (x + y) % 4
        {"r": lambda: k.axial(6.6, 1.25, 13, strip=f"res{n}"), "b": lambda: k.axial(6.0, 1.5, 12.5, "bead"),  # noqa: B023
         "g": lambda: k.axial(6.6, 1.25, 13, strip="resg"), "d": lambda: k.axial(4.6, 1.0, 12, strip="diode"),
         "c": lambda: k.axial(7.0, 1.5, 12, "red")}[kind]()  # fmt: skip
    for x, y in SCREWS:
        k.at(X(x), Y(y), ZB).screw()
    return [ob, k.make("bits_fixed", m["bits"]), *heatsinks(m)]


def fixed(k):
    """Everything soldered to the board that has no node of its own."""
    k.at(X(238), Y(610), ZB).box(5, 50, 2.6, "socket")  # keyboard header
    for i in range(20):
        k.at(X(238), Y(610) + (i - 9.5) * 2.54, ZB + 2.6).box(0.7, 0.7, 6, "pin")
    for x, y, turned, ln in (
        (966, 1095, 1, 19.6),
        (966, 1447, 1, 19.6),
        (628, 215, 0, 20),
        (2905, 500, 0, 26),
    ):  # resistor packs
        k.at(X(x), Y(y), ZB, 90 * turned).box(ln, 2.3, 5.4, "black", z=0.5)
    # power supply corner
    for x, y, col, strip in (
        (3035, 1035, "capgrey", "cap50"),
        (3195, 1025, "capgrey", "cap50"),
        (3390, 1150, "cap", "cap16"),
    ):
        k.at(X(x), Y(y), ZB + 6.7, 90)
        k.tube(
            [(5.6, -15), (6.3, -14.2), (6.3, -13), (5.8, -12.4), (6.3, -11.8), (6.3, 14.4), (5.6, 15)],
            col,
            "x",
            18,
            strip,
        )
        k.wire([(15, 0, 0), (18.5, 0, 0), (20, 0, -6.8)], 0.4)
        k.wire([(-15, 0, 0), (-18.5, 0, 0), (-20, 0, -6.8)], 0.4)
    k.at(X(3265), Y(560), ZB).box(17, 13.5, 10, "white", taper=0.8)
    k.at(X(3265), Y(560), ZB).box(9.2, 18.6, 13, "white", taper=0.8)
    for x in (3137, 3407):
        k.at(X(x), Y(570), ZB).box(3.6, 10.4, 8.4, "red", z=1, taper=0.9)
    k.at(X(3260), Y(733), ZB + 5.6).tube([(3.0, -15), (3.0, 15)], "glass", "x", 14)
    for s in (-1, 1):
        k.at(X(3260) + s * 14, Y(733), ZB).box(8, 7.4, 8.6, "pin", taper=0.6)
    k.at(X(3365), Y(840), ZB).box(12.6, 12.6, 6.2, "black", taper=0.4)
    k.tube([(1.4, 6.25), (1.4, 6.3)], "plate", "z", 12)
    k.at(X(1190), Y(330), ZB).box(18.6, 12.4, 0.4, "white")
    regulator(k, X(1190) - 1, Y(330), ZB + 0.4, 90, "D880")
    k.at(X(3005), Y(1370), ZB).box(14, 20, 0.4, "white")
    regulator(k, X(3005), Y(1370), ZB + 0.4, 0, "7812")
    regulator(k, X(3300), Y(1475), ZB + 5.2, 90, "7805")
    for x, y in ((975, 345), (1020, 335), (1868, 625)):
        k.at(X(x), Y(y), ZB).tube([(2.3, 2.6), (2.3, 7.2)], "transistor", "z", 12)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 2.6), (q, 0, -0.2)], 0.25)
    k.at(X(3615), Y(1450), ZB).box(6, 8, 6.4, "white", taper=0.3)  # power lamp header
    # clock circuit under the video shield
    k.at(X(2770), Y(1000), ZB).box(11, 4.6, 12.5, "crystal", z=0.6, taper=0.5)
    k.at(X(2775), Y(1130), ZB).tube([(3.6, 0), (3.6, 4.2), (1.2, 4.2, "brass"), (1.2, 3.8, "brass")], "blue", "z", 16)
    for i, y in enumerate((880, 1200, 1260, 1320, 1380)):
        k.at(X(2770), Y(y), ZB).axial(6.6, 1.25, 13, strip=f"res{i % 4}")
    for x, y in ((2350, 850), (2520, 1090), (2620, 1090), (2350, 1400), (2700, 1420)):
        k.at(X(x), Y(y), ZB).disc(7.4, 55)


def regulator(k, x, y, z, rz, label):
    k.at(x, y, z, rz)
    k.box(10.2, 15.5, 1.3, "plate", y=1.5)
    k.at(x, y, z, rz).box(3.4, 3.4, 0.03, "black", y=6, z=1.3)
    k.box(10.2, 8.8, 4.4, "transistor", y=-2.8, taper=0.3, top=f"reg{label}")
    for q in (-2.54, 0, 2.54):
        k.wire([(q, -7, 2.4), (q, -10.4, 2.4), (q, -11, -z + ZB - 0.2)], 0.45)


def heatsinks(m):
    x0, x1, y0, y1 = X(3085), X(3375), Y(1690), Y(1350)
    prof = [(y0, 0), (y0, 1.6), (Y(1610), 1.6), (Y(1600), 5), (Y(1555), 5), (Y(1545), 3.4), (Y(1400), 3.4), (Y(1396), 12), (Y(1380), 12),
            (Y(1376), 3.4), (y1, 3.4), (y1, 0)]  # fmt: skip
    ob = geo.prism("sink", [(y, ZB + 0.3 + z) for y, z in prof], "x", x0, x1, m["tin"], 0.3, 2)
    strips = [geo.box("strip", (3.2, 138, 0.25), (X(150), Y(955), ZB), m["tin"], 0),
              geo.box("strip", (174, 4.6, 0.25), ((X(245) + X(1900)) / 2, Y(1705), ZB), m["tin"], 0),
              geo.box("strip", (133, 4.6, 0.25), ((X(2100) + X(3360)) / 2, Y(1700), ZB), m["tin"], 0)]  # fmt: skip
    return [ob, *strips]


def chips(m, uv, rects):
    out = {}
    for name, ref, x, y, pins, wide, socket, _ in CHIPS:
        k = out.setdefault(name, bits.Kit(uv, rects))
        k.at(X(x), Y(y), ZB).dip(pins, 15.24 if wide else 7.62, ref, False, 3.6 if socket else 0)
    return {n: [k.make("bits_" + n, m["bits"])] for n, k in out.items()}


def sockets(m, uv):
    """The sockets stay on the board when their chips come out."""
    k = bits.Kit(uv)
    for _, _, x, y, pins, wide, socket, _ in CHIPS:
        ln, w = pins / 2 * 2.54, 15.24 if wide else 7.62
        k.at(X(x), Y(y), ZB)
        for s in (-1, 1):
            if socket:
                k.box(3.4, ln + 0.6, 3.6, "socket", x=s * w / 2)
                k.box(w - 3.4, 2.4, 3.0, "socket", y=s * (ln / 2 - 0.9))
            for i in range(pins // 2):
                at = -ln / 2 + 1.27 + i * 2.54
                if socket:
                    k.box(1.1, 1.3, 0.05, "pin", x=s * w / 2, y=at, z=3.6)
    return k.make("bits_sockets", m["bits"])


def tilt(o):
    return c64.tilted(o)


def keyboard(m, uv, rects):
    """Plate, plungers and brown circuit board; z runs from the key panel's surface."""
    u = c64.U
    out = [
        geo.box("plate", (316, 5 * u + 3, 5), (-37.5, -2.5 * u, -13), m["dark"], 0.8, 1),
        geo.box("plate", (33, 4 * u + 3, 5), (139.8 + 0.75 * u, -2 * u, -13), m["dark"], 0.8, 1),
    ]
    k = bits.Kit(uv, rects)
    k.at().box(372, 5 * u + 6, 1.6, "phenol", x=-11, y=-2.5 * u, z=-17, floor=True)
    for x, w, y in ((-120, 130, 3.5), (55, 190, 3.5), (-100, 170, -5 * u - 3.5), (75, 160, -5 * u - 3.5)):
        k.at().box(w, 10, 8, "black", x=x, y=y, z=-25, floor=True)
        for s in (-1, 1):
            k.at(x + s * w * 0.42, y, -25, 0, 180).screw(2.8, 0, 1.4)
    for i in range(24):
        k.at(-180 + (i % 8) * 47 + (i // 8) * 9, -8 - (i // 8) * 38, -17, 0, 180).screw(2.0, 0, 1.2)
    for key in c64.key_list():
        x, y = key["x"] + key["w"] / 2, -(key["row"] + 0.5) * u
        k.at(x, y, -8).tube([(5.4, 0), (5.4, 1.2), (3.4, 1.2), (3.4, 6.5)], "black", "z", 10)
        k.tube([(2.0, 6.5), (2.0, 8.5)], "chip", "z", 8)
    for x in (-110, -52, 5):
        k.at(x, -4.5 * u, -8).tube([(3.4, 0), (3.4, 6)], "black", "z", 10)
    return [tilt(o) for o in [*out, k.make("bits_keyboard", m["bits"])]]


def shield(m):
    """Foil-faced cardboard under the board, with a lip up its left and front edges."""
    x0, x1, y0, y1, z = -190.5, 150.0, -78.0, 74.0, 10.4
    prof = [(y1, z), (y0, z), (y0 - 1.5, z + 8)]
    under = [(y0 - 2.0, z + 8), (y0 - 0.5, z - 0.6), (y1, z - 0.6)]
    loops = [[geo.Vector((x, y, q + dz)) for y, q in prof + under] for x, dz in ((x0 - 2.5, 13), (x0, 0), (x1, 0))]
    sheet = geo.loft("foil", loops, m["foil"])
    for px, py in SCREWS[:5]:  # clears the posts that carry the board
        if y0 < Y(py) < y1:
            geo.cut(sheet, [geo.cylinder("h", 4.6, 5, 16, "z", None, (X(px), Y(py)), 16)], m["foil"])
    return [sheet]


def vic_shield(m):
    x0, x1, y1, y0 = X(VIC_BOX[0]), X(VIC_BOX[1]), Y(VIC_BOX[2]), Y(VIC_BOX[3])
    z = ZB + 15.5
    out = hollow_well(x0, x1, y0, y1, ZB + 0.4, z, m["tin"], "vicbox")
    k = bits.Kit(PATCH)
    for i in range(14):
        for j in range(11):
            px, py = 2210 + i * 46.1, 898 + j * 46.2
            if 4 <= i <= 6 and 5 <= j <= 8:
                continue
            k.at(X(px), Y(py), z).tube([(0.72, 0.02), (0.72, 0.05)], "black", "z", 8)
    for py in (945, 1315):
        k.at(X(2098), Y(py), z).box(5.6, 5.8, 0.05, "black")
    return [*out, k.make("bits_vicholes", m["bits"])]


PATCH = {}


def modulator(m, rear):
    """RF modulator can; its phono jack is the one of the closed model."""
    x0, x1, y0, y1 = X(2100), X(2690), Y(680), Y(95)
    z = ZB + 20
    out = hollow_well(x0, x1, y0, y1, ZB + 0.4, z, m["tin"], "modulator")
    out.append(geo.box("ridge", (52, 52, 0.7), ((x0 + x1) / 2, (y0 + y1) / 2 + 1, z - 0.1), m["tin"], 0.3, 1))
    k = bits.Kit(PATCH)
    for px, py, r in ((2204, 370, 2), (2187, 483, 2.3), (2615, 448, 2.4), (2366, 347, 2.4)):
        k.at(X(px), Y(py), z + 0.6).tube([(r, 0.02), (r, 0.05)], "blue" if px == 2366 else "black", "z", 14)
    k.at(X(2320), Y(255), z + 0.6).box(8.6, 6.8, 0.05, "black")
    k.at(X(2507), Y(350), z + 0.6).box(5.6, 7.4, 0.05, "solder")
    return [*out, k.make("bits_mod", m["bits"]), *rear]


def cartridge(m):
    x0, x1, y1, y0 = X(2700), X(3405), Y(95), Y(415)
    z = ZB + 15
    prof = [(x0, ZB - 1), (x0, z - 1), (x0 + 1, z), (x1 - 1, z), (x1, z - 1), (x1, ZB - 1)]  # open to the rear
    under = [
        (x1 - 0.8, ZB - 1),
        (x1 - 0.8, z - 1.2),
        (x1 - 1.2, z - 0.8),
        (x0 + 1.2, z - 0.8),
        (x0 + 0.8, z - 1.2),
        (x0 + 0.8, ZB - 1),
    ]
    out = [geo.prism("cartcan", prof + under, "y", y0, y1, m["tin"], 0, 1),
           geo.box("cartback", (x1 - x0 - 1, 0.8, 13.6), ((x0 + x1) / 2, y0 + 0.4, ZB + 1), m["tin"], 0)]  # fmt: skip
    for px in (2835, 3295):
        out.append(geo.box("rib", (1.4, 19, 0.6), (X(px), Y(255), ZB + 14.9), m["tin"], 0.25, 1))
    k = bits.Kit(PATCH)
    cx = (x0 + x1) / 2
    k.at(cx, y1 - 14, ZB + 0.6).box(62, 9, 10, "socket")
    k.at(cx, y1 - 9.4, ZB + 4.6).box(58, 0.3, 2.6, "black")
    for i in range(22):
        k.at(cx + (i - 10.5) * 2.54, Y(425), ZB).wire([(0, 9, 5), (0, 2, 5), (0, 0, -0.2)], 0.35)
    return [*out, k.make("bits_cart", m["bits"])]


def base_extra(m, base):
    """Screw posts and the ventilation slots in front of the board."""
    low = next(o for o in base if o.name.startswith("lower"))
    slots = []
    for px0, px1 in ((385, 1035), (1152, 1795), (2085, 2725), (2840, 3470)):
        for py in (1750, 1805, 1860):
            x0, x1 = X(px0), X(px1)
            slots.append(geo.prism("slot", geo.rrect(x1 - x0, 2.0, 0.9, 2, (x0 + x1) / 2, Y(py)), "z", -3, 6.5, None))
    geo.cut(low, slots, m["case"])
    for x, y in BOSSES:
        geo.cut(low, [geo.cylinder("h", 3.4, -2, 5, "z", None, (x, y), 18)], m["case"])
        o = [geo.xy([(x + r * math.cos(math.tau * i / 20), y + r * math.sin(math.tau * i / 20)) for i in range(20)], z)
             for r, z in ((7.4, 2), (6.4, 25.5), (2.2, 25.5), (2.2, 5))]  # fmt: skip
        base.append(geo.loft("boss", o, m["case"], False, False))
    for px, py in SCREWS[:5] + SCREWS[8:]:
        base.append(geo.cylinder("post", 3.2, 2, ZB - 1.6, "z", m["case"], (X(px), Y(py)), 12))
    return base


def lid_extra(m, lid):
    for x, y in BOSSES:
        lid.append(geo.cylinder("post", 5.2, c64.PART + 0.6, 45.5, "z", m["case"], (x, y), 16))
    for x in (-150, -60, 40, 125):  # posts that carry the keyboard's bars
        lid.append(geo.prism("rib", [(38, 40), (38, 60), (66, 60), (45, 40)], "x", x - 1, x + 1, m["case"]))
    return lid


def c64_open(a, arts):
    m = materials(a)
    uv, rects = arts["in_uv"], arts["in"]
    PATCH.update(uv)
    c = c64.computer(m, arts, hollow=True)
    base, lid = base_extra(m, c["base"]), lid_extra(m, c["lid"])
    jack = [o for o in c["rear"] if o.name.split(".")[0] in ("rf", "rfi", "rfc")]
    dins = [o for o in c["rear"] if o not in jack]
    for g in (lid, base, c["side"], jack, dins):
        cbm.swatch(g, arts["swatch"], m["flat"])
    for x in (2, -27.5):  # bodies behind the two round sockets
        dins.append(geo.box("dinbody", (19.6, 14.4, 20.5), (x, c64.REAR - 13.4, ZB), m["socket"], 0.8, 1))
    side = c["side"]
    x = c64.W / 2
    for y, w in ((4, 15), (36, 15), (57.5, 10), (75.5, 15.5)):
        side.append(geo.box("body", (14, w, 11), (x - 13.4, y, ZB), m["socket"], 0.6, 1))
    for g in (dins, side):
        cbm.swatch(g, arts["swatch"], m["flat"])
    k = bits.Kit(uv)
    for q in BOSSES:
        k.at(*q, 5.6, 0, 180).screw(3.0, 0, 2.2)
        k.at(*q, 5.6).tube([(1.5, 0), (1.5, 17), (0.4, 19)], "pin", "z", 10)
    screws = k.make("bits_screws", m["bits"])
    k = bits.Kit(uv)
    k.at(X(238), Y(610), ZB + 3.6).box(5.6, 51.5, 7.5, "black", floor=True)
    plug = k.make("bits_plug", m["bits"])
    k = bits.Kit(uv)
    k.at(X(3615), Y(1450), ZB + 3).box(5, 7, 6.6, "white", floor=True)
    plug2 = k.make("bits_plug2", m["bits"])
    ic = chips(m, uv, rects)
    caps = c64.keys(m, arts)

    P, up = op.Part, op.move
    back = (0, c64.REAR - 1.5, c64.PART)
    parts = [
        P("base", "Pohja", "Base", base, ao=(1024, 1024), mates=(), note="Kolme ruuvitornia, tuuletusraot ja porttien aukot."),
        P("screws_base", "Kotelon ruuvit", "Case screws", [screws], [up(1, (0, 0, -38), (0.4, 1))], note="Kolme ruuvia pohjan etureunassa."),
        P("panel_lid", "Kansi", "Lid", lid, [op.hinge(2, back, (1, 0, 0), -92), op.hinge(3, back, (1, 0, 0), 92, (0, 0.9)), up(3, (0, 0, 330))],
          ao=(2048, 1024), mates=("keycaps", "keyboard"), note="Kääntyy auki takareunan kielekkeiden varassa."),
        P("keyboard", "Näppäimistön runko", "Keyboard frame", keyboard(m, uv, rects), [up(4, (0, 0, -92))], "panel_lid",
          note="Ruskea piirilevy pohjassa. 66 näppäintä luetaan 8 × 8 -matriisina, RESTORE erikseen."),
        P("keycaps", "Näppäinhatut", "Keycaps", caps, [up(4, (0, 0, 40), (0.45, 1))], "keyboard", ao=(2048, 1024), mates=("panel_lid", "keyboard"), planar=("key",),
          note="PETSCII-merkit on painettu hattujen etureunaan."),
        P("shield", "Suojapahvi", "RF shield", shield(m), [up(5, (0, 0, 48), (0.25, 1))], note="Foliopintainen pahvi emolevyn alla vaimentaa radiohäiriöitä."),
        P("mainboard", "Emolevy", "Main board", [*board(m, uv, rects), sockets(m, uv)], [up(5, (0, 0, 100), (0, 0.8))], ao=(2048, 1024),
          note="ASSY 250407, vuosi 1983."),
        P("vic_shield", "VIC-II:n suojapelti", "VIC-II shield can", vic_shield(m), [up(6, (0, 0, 72))], "mainboard",
          note="Peittää näyttöpiirin ja kellopiirit ja johtaa lämpöä."),
        P("rf_modulator", "RF-modulaattori", "RF modulator", modulator(m, jack), [up(6, (0, 0, 72), (0.15, 1))], "mainboard",
          note="Tekee kuvasta ja äänestä television antennisignaalin."),
        P("connector_cartridge", "Moduuliportti", "Cartridge port", cartridge(m), [up(8, (0, 0, 72))], "mainboard",
          note="44-napainen laajennusportti pelimoduuleille."),
        P("connector_side", "Peliohjainportit ja virta", "Joystick ports and power", side, [up(8, (52, 0, 0))], "mainboard",
          note="Kaksi ohjainporttia, virtakytkin ja virtaliitin."),
        P("connector_rear", "Sarja- ja AV-liitin", "Serial and A/V sockets", dins, [up(8, (0, 46, 0))], "mainboard",
          note="Levyasema kytketään sarjaväylään, näyttö AV-liittimeen."),
        P("cable_keyboard", "Näppäimistön johto", "Keyboard cable", [plug], [up(3, (0, 0, 222))]),
        P("cable_led", "Merkkivalon johto", "Power lamp cable", [plug2], [up(3, (0, 0, 318))]),
    ]  # fmt: skip
    names = {
        "ic_cpu": ("Suoritin 6510", "6510 CPU", 44, "Noin 1 MHz:n 8-bittinen suoritin, 6502:n sukua."),
        "ic_vic2": ("Näyttöpiiri VIC-II 6569", "6569 VIC-II", 34, "Piirtää kuvan: 16 väriä ja kahdeksan spriteä."),
        "ic_sid": ("Äänipiiri SID 6581", "6581 SID", 44, "Kolme ääntä ja säädettävä suodin."),
        "ic_cia1": ("CIA 1 6526", "6526 CIA 1", 30, "Lukee näppäimistön ja peliohjaimet."),
        "ic_cia2": ("CIA 2 6526", "6526 CIA 2", 42, "Hoitaa sarjaväylän ja käyttäjäportin."),
        "ic_basic": ("BASIC-ROM", "BASIC ROM", 30, "BASIC V2 -tulkki, 8 kt."),
        "ic_kernal": ("KERNAL-ROM", "KERNAL ROM", 38, "Käyttöjärjestelmä, 8 kt."),
        "ic_chargen": ("Merkistö-ROM", "Character ROM", 30, "Ruudun merkkien kuvat, 4 kt."),
        "ic_pla": ("PLA", "PLA", 34, "Valitsee, mikä muistipiiri vastaa mihinkin osoitteeseen."),
        "ram": ("Muisti 64 kt", "64 KB RAM", 24, "Kahdeksan 64 kilobitin piiriä."),
        "ram_color": ("Värimuisti", "Color RAM", 30, "1 024 neljän bitin paikkaa merkkien väreille."),
        "ic_logic": ("Apulogiikka", "Support logic", 14, "Osoitteiden, ohjainten ja kellon apupiirit."),
    }
    for n, (fi, en, dz, note) in names.items():
        parts.append(
            P(n, fi, en, ic[n], [up(7, (0, 0, dz), (0, 0.8) if dz > 30 else (0.2, 1))], "mainboard", note=note)
        )
    rainbow = [
        "#3a2a20",
        "#a8322a",
        "#c9702c",
        "#d2b63a",
        "#3d8a4a",
        "#2f5fa8",
        "#6b4a94",
        "#8a8a88",
        "#e4e2da",
        "#1c1c1e",
    ]
    yk = geo.Vector((-62, -2, -17.4))
    q = tilt(geo.box("tmp", (0.1, 0.1, 0.1), yk, None, 0))
    start = q.data.vertices[0].co[:]
    geo.bpy.data.objects.remove(q)
    cables = [
        {"wires": [w for w in rainbow for _ in (0, 1)], "r": 0.62,
         "a": op.end("keyboard", start, (-0.9, 0.1, -0.55), (0.0, 1.0, 0.0)),
         "b": op.end("cable_keyboard", (X(238), Y(610), ZB + 11), (0, 0.1, 1), (0, 2.45, 0))},
        {"wires": ["#b02a24", "#1c1c1e"], "r": 0.6, "a": op.end("panel_lid", (154.6, 76.9, 70), (0, -0.3, -1), (1.4, 0, 0)),
         "b": op.end("cable_led", (X(3615), Y(1450), ZB + 9.4), (0, 0, 1), (0, 1.8, 0))},
    ]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["computer", "keys"], "cables": cables, "at": c64.AT_C64,
            "motions": [up(1, (0, 0, 55), (0, 0.5))]}  # fmt: skip
