"""Inside the monitor of the PET 2001: picture tube 9VATP4 with its yoke, and the monitor board on the floor of the cabinet.

READ OFF the open monitors of two other machines (pet2001.sources.md, "Inside"); of our own unit only the solder side of the
board is seen, through the hole of the cover. ESTIMATE: depths along the tube, places of the small parts to about 5 mm."""

import math

import bits
import geo
from machines import pet2001_case as case
from machines.pet2001_inboard import dye

try:
    from mathutils import Vector
except ImportError:
    Vector = None

CZ = case.GLASS["cz"]
BOARD = (-112.0, 112.0, 268.0, 444.0, 187.0)  # x0, x1, y0, y1, solder side
BT = BOARD[4] + 1.6
CONE = [
    (262, 190, 141, 13),
    (276, 186, 137, 22),
    (292, 168, 126, 34),
    (308, 138, 110, 44),
    (322, 106, 92, 42),
    (334, 80, 76, 37),
    (346, 58, 58, 28.9),
]
SOCKET = ("#7a4a2c", "#e8c83a", "#262628", "#2f62a8", "#c8323c", "#4f8a4a")
YOKE = ("#e8e4d6", "#c8323c", "#262628", "#e6d49a")
LUGS = [(sx * 103.0, CZ + sz * 65.0) for sx in (-1, 1) for sz in (-1, 1)]


def ring(w, h, r, y, grow=0.0):
    return geo.xz(geo.rrect(w + 2 * grow, h + 2 * grow, r + grow, 7, 0, CZ), y)


def tube(m, uv, rects):
    """Bulb with its rimband and label, deflection yoke, neck with the gun, socket."""
    g = case.GLASS
    skirt = [
        Vector((p.x, geo.tube_y(p.x, p.z, CZ, g["apex"], g["radius"]) + 0.3, p.z)) for p in ring(188.4, 139.4, 1.5, 0)
    ]
    loops = [skirt, ring(190, 141, 10, 250.5), *(ring(w, h, r, y) for y, w, h, r in CONE)]
    out = [dye(geo.loft("cone", loops, m["bits"], False), m, uv, "aqua")]
    out.append(
        dye(
            geo.loft(
                "band",
                [ring(190, 141, 12, y, d) for y, d in ((251, 0.2), (251, 1.6), (263, 1.6), (263, 0.2))],
                m["bits"],
                False,
                False,
            ),
            m,
            uv,
            "band",
        )
    )
    k = bits.Kit(uv, rects)
    # label glued on the side that is on the left from behind, following the bulb
    n = 7
    idx = list(range(3, n + 6))
    rows = []
    for t in (0.0, 0.5, 1.0, 1.5, 2.0, 2.5, 3.0):
        i = min(int(t), 2)
        a, b = (ring(w, h, r, y, 0.5) for y, w, h, r in CONE[1 + i : 3 + i])
        rows.append([a[j].lerp(b[j], t - i) + Vector((0, 0.3, 0)) for j in idx])
    u0, v0, u1, v1 = rects["tubelabel"][0]
    for r, (a, b) in enumerate(zip(rows, rows[1:], strict=False)):
        for c in range(len(idx) - 1):
            q = len(idx) - 1
            x0, x1 = u0 + (u1 - u0) * c / q, u0 + (u1 - u0) * (c + 1) / q
            y0, y1 = v1 - (v1 - v0) * r / 6, v1 - (v1 - v0) * (r + 1) / 6
            i = k._add([a[c], a[c + 1], b[c + 1], b[c]])
            k.poly([i + 3, i + 2, i + 1, i], [(x0, y1), (x1, y1), (x1, y0), (x0, y0)])  # faces outwards
    for x, z in LUGS:  # ears of the rimband, each with its screw into the cabinet
        s = math.copysign(1, x)
        k.at(x - s * 3, 263.5, z, 0, 0, -90).box(16, 12, 1.4, "plate", floor=True)
        k.at(x + s * 1, 264.9, z, 0, 0, -90).screw(4.2, 0, 2.4)
    # yoke: flared copper winding, blue housing, two magnet rings, clamp
    k.at(0, 0, CZ)
    k.tube([(31, 336), (39, 338), (41, 342), (39, 347), (32, 349)], "copper", "y", 28, "winding")
    k.tube([(33, 349), (33, 366)], "copper", "y", 20, "winding")
    for a in range(4):
        k.at(34 * math.cos(a * math.pi / 2 + 0.78), 358, CZ + 34 * math.sin(a * math.pi / 2 + 0.78)).box(
            9, 18, 6, "tan", z=-3, floor=True
        )
    pts = [(-37, -30), (-30, -36), (30, -36), (37, -30), (37, 20), (28, 33), (10, 37), (-10, 37), (-28, 33), (-37, 20)]
    house = geo.prism("housing", [(x, z + CZ) for x, z in pts], "y", 366, 375, m["bits"], 0.8, 1)
    out.append(dye(house, m, uv, "yoke"))
    k.at(0, 0, CZ).tube([(25, 376), (25, 378.4), (15, 378.4)], "black", "y", 28)
    k.tube([(24, 379.4), (24, 381.8), (15, 381.8)], "black", "y", 28)
    k.tube([(17.5, 375), (17.5, 392), (14.4, 392)], "yoke", "y", 20)
    k.tube([(18.6, 384), (18.6, 390)], "plate", "y", 20)
    k.at(20, 387, CZ + 8, 0, 25).tube([(1.7, -14), (1.7, 12), (3.4, 12), (3.4, 15)], "plate", "z", 8)
    for i in range(4):  # solder tags of the coils
        k.at(38.5, 369, CZ + 18 - i * 11).box(9, 3, 4, "pin", floor=True)
    # gun, seen through the glass of the neck
    k.at(0, 0, CZ)
    k.tube(
        [
            (5, 384),
            (8.6, 386),
            (8.6, 396),
            (6.4, 397),
            (6.4, 402),
            (9.2, 403),
            (9.2, 409),
            (5.6, 410),
            (5.6, 416),
            (9.4, 417),
            (9.4, 419),
        ],
        "pin",
        "y",
        16,
    )
    for i in range(3):
        a = i * 2.1 + 0.5
        k.at(10.2 * math.cos(a), 0, CZ + 10.2 * math.sin(a)).tube([(1.3, 386), (1.3, 419)], "white", "y", 6)
    k.at(0, 0, CZ).tube([(19, 426), (19.4, 427), (19.4, 433), (18.8, 433.4)], "white", "y", 28)
    k.tube([(19.6, 433.4), (19.6, 435)], "socket6", "y", 28)
    k.tube([(3.4, 435), (3.4, 435.6), (1.6, 438)], "glass", "y", 12)
    for a in (0.9, 3.7):
        k.at(17 * math.cos(a), 0, CZ + 17 * math.sin(a)).box(5, 3, 4, "white", 0, 435.4, -2, floor=True)
    # anode cup with the end of the high-tension lead
    k.at(-66, 304.5, CZ + 26, 40, 0, 10).tube([(15, -3), (14, 2), (7, 5), (6, 12), (3, 14)], "sleeve", "y", 20)
    out.append(k.make("bits_tube", m["bits"]))
    out.append(geo.cylinder("neck", 13.6, 346, 426, "y", m["clear"], (0, CZ), 24))
    return out


def fittings(m):
    """In the cabinet: posts that carry the tube, and the tabs of the three rear screws."""
    out = []
    for x, z in LUGS:
        s = math.copysign(1, x)
        wall = 154.5 - 0.2027 * (z - 183.5) - 5.0  # the cabinet narrows to the rear
        a, b = sorted((s * 97.0, s * wall))
        out.append(geo.box("post", (b - a, 30, 15), ((a + b) / 2, 247.5, z - 7.5), m["paint"], 0.6, 1))
    # the upper one is short under its screw, so that the band of the tube passes
    for x, z, w, h in ((0.6, 330.2, 20, 11.8), (127.2, 212.9, 22, 18), (-127.2, 213.2, 22, 18)):
        out.append(geo.box("tab", (w, 1.4, h), (x, 455.6, z - h / 2), m["paint"], 0.3, 1))
        if x > 10 or x < -10:
            s = math.copysign(1, x)
            out.append(geo.box("tab", (1.4, 14, h), (x + s * 11, 449, z - h / 2), m["paint"], 0.3, 1))
        else:
            out.append(geo.box("tab", (w, 14, 1.4), (x, 449, z + h / 2 - 1.4), m["paint"], 0.3, 1))
    return out


def board(m, uv, rects):
    x0, x1, y0, y1, z = BOARD
    k = bits.Kit(uv, rects)
    k.box(x1 - x0, y1 - y0, 1.6, "phenol", (x0 + x1) / 2, (y0 + y1) / 2, z, top="mon_top")
    k.quad([(x1, y0, z), (x0, y0, z), (x0, y1, z), (x1, y1, z)], "mon_back")
    b = BT
    for x, y in ((102, 438), (-105, 438), (104, 274), (-104, 274)):
        k.at(x, y, b).screw(3.2, 0, 2)
        k.at(x, y, z).tube([(3, -4.6), (3, 0)], "nylon", "z", 8)
    for i in range(4):  # rectifiers side by side
        k.at(88 - i * 5.2, 432, b, 90, 0, 0).axial(9, 2.6, 15, "chip", "diode", z=4, n=10)
    k.at(90, 404, b).can(25, 36, "bluecan", "stripecan")
    k.at(64, 408, b).box(9, 34, 20, "nylon", taper=0.4)
    for i in range(8):
        k.at(64, 394 + i * 4, b + 20).box(3, 1.6, 0.3, "tan")
    # brightness control with its long shaft to the hole in the rear sheet
    px, pz = 53.2, 176.9 + 35.3
    k.at(px, 0, pz).tube([(12.4, 414), (12.4, 421), (11.6, 421.6)], "led", "y", 24)
    k.tube([(12.8, 421.6), (12.8, 423.4), (4.6, 423.4), (4.6, 429)], "plate", "y", 24)
    k.tube([(3.1, 429), (3.1, 456.4), (2.6, 456.8)], "shaft", "y", 16)
    for s in (-1, 1):
        k.at(px + s * 9, 421, b).box(3, 1, pz - b - 5, "plate")
    k.at(28, 402, b + 7, 90).tube([(4, -13), (6.4, -9), (6.4, 9), (4, 13)], "film", "x", 14)
    k.at(12, 394, b).can(12.5, 20, "cap", "cansmall")
    k.at(-7, 432, b).can(13, 19, "maroon")
    k.at(-53, 424, b).can(18, 38, "plate", "np")
    for x, y, d, h, col in (
        (-40, 398, 8, 14, "cap"),
        (-52, 372, 10, 16, "capgrey"),
        (30, 366, 12, 18, "capgrey"),
        (-20, 350, 8, 13, "cap"),
        (62, 352, 10, 16, "cap"),
        (2, 330, 8, 12, "cap"),
    ):
        k.at(x, y, b).can(d, h, col)
    for x, y in ((18, 410), (9, 417), (0, 416), (-10, 372), (44, 380), (20, 344)):
        k.at(x, y, b, x * 9).tube([(2.4, 4), (2.4, 9)], "transistor", "z", 10)
        for q in (-1.3, 0, 1.3):
            k.wire([(q, 0, 4), (q, 0, -0.2)], 0.25)
    k.at(17, 426, b).tube([(5, 0.5), (5, 3.6), (3.6, 3.6), (3.4, 5.4)], "white", "z", 18)
    for x, y, d, turn, col in ((33, 427, 14, 90, "disc"), (4, 424, 9, 90, "disc"), (-3, 424, 9, 90, "disc"), (-60, 390, 11, 20, "disc"), (40, 340, 14, 40, "disc"),
                               (70, 326, 12, 70, "disc"), (10, 366, 10, 10, "amber"), (-34, 330, 12, 80, "disc"), (54, 300, 10, 0, "disc"), (-10, 300, 9, 50, "disc")):  # fmt: skip
        keep, k.uv = k.uv, k.uv | {"disc": k.uv[col]}
        k.at(x, y, b, turn).disc(d, 12, 2.6)
        k.uv = keep
    for x, y in ((-31, 418), (-15, 396)):  # power transistors under small grey coolers
        k.at(x, y, b).box(15, 1.4, 19, "clip", z=3)
        k.box(10, 4.4, 9, "transistor", 0, 3, 6)
        k.at(x, y - 0.7, b + 17, 0, 0, 90).screw(2.4, 0, 1.6)
        for q in (-2.5, 0, 2.5):
            k.at(x, y, b).wire([(q, 3, 6), (q, 3, -0.2)], 0.45, "brass")
    k.at(-73, 432, b).box(9, 5, 10, "gold", z=1.4, taper=0.6)
    for i in range(48):
        x, y = -70 + (i * 37) % 146, 278 + (i * 53) % 150
        if all(
            abs(x - u) > 13 or abs(y - v) > 13
            for u, v in ((28, 402), (53, 420), (64, 408), (-31, 418), (-53, 424), (12, 394), (-15, 396), (-7, 432))
        ):
            k.at(x, y, b, 90 * (i % 3 > 0)).axial(6.2, 1.15, 11, strip=f"res{i % 4}", n=6)
    for s in (-1, 1):  # black sheets that cool the two big transistors at the front corners
        k.at(s * 100, 318, b).box(1.6, 44, 74, "sheet", z=0.6)
        k.box(18, 44, 1.6, "sheet", -s * 9, 0, 0.6)
        k.at(s * 89, 318, b + 2.2).tube([(10, 0), (10, 1.4), (8.8, 1.8), (8.6, 7), (7.6, 7.8)], "plate", "z", 18)
    # flyback transformer: blue ring round one leg of its core, tower with the high-tension lead
    k.at(-88, 404, b).tube([(24, 6), (26, 8), (26, 26), (23, 29), (13, 30), (12, 38)], "flyback", "z", 28)
    k.box(18, 26, 7, "nylon")
    k.at(-66, 394, b).tube([(7.5, 4), (7.5, 40), (5, 46), (3.4, 60)], "flyback", "z", 14)
    k.at(-88, 404, b).tube([(6, 36), (6, 44)], "sheet", "z", 16)  # U core: over the top and down in front of the coil
    k.box(10, 44, 9, "sheet", 0, -16, 43, floor=True)
    k.box(10, 9, 42, "sheet", 0, -33.5, 2, floor=True)
    k.wire([(0, 8, 53), (0, -39, 53), (0, -39, 1)], 0.8, "pin", 6)
    # where the lead from below plugs in, over the corner of the hole
    k.at(84, 341, z, 0, 180).box(20, 5, 7, "nylon", floor=True)
    return k.make("bits_monitor", m["bits"])


def supply_plug(m, uv):
    k = bits.Kit(uv)
    k.at(84, 341, BOARD[4] - 7, 0, 180).box(21, 7, 12, "nylon", taper=0.3, floor=True)
    return k.make("bits_supply", m["bits"])


def nuts(m, uv):
    """Four studs of the cabinet with star washers and nuts beside the hole of the cover."""
    s, n = bits.Kit(uv), bits.Kit(uv)
    for x in (-108, 108):
        for y in (258, 340):
            z = 166 + (156 - 166) * (y - 205.2) / 270.3 - case.T  # under the sheet
            s.at(x, y, z).tube([(1.9, -13), (2.1, -12.4), (2.1, 0)], "pin", "z", 8)
            n.at(x, y, z).tube([(5.4, -1.1), (5.4, 0)], "plate", "z", 14)
            n.tube([(4.2, -4.4), (4.2, -1.1)], "pin", "z", 6)
    return s.make("bits_studs", m["bits"]), n.make("bits_nuts", m["bits"])
