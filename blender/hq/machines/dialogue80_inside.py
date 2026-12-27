"""What the housing of the Dialogue 80 hides. Only the logic board and the keyboard's parts are known from photos; the picture
tube's carriage, its electronics and the supply are a plain ESTIMATE of the common 12-inch kind (dialogue80.sources.md).
"""

import geo
import pipeline as pl
from machines import dialogue80_case as dc
from machines import dialogue80_keys as dk
from machines import dialogue80_layout as lay
from machines.dialogue80_inart import KPCB
from machines.dialogue80_layout import APEX, BU, BV, CW, CX, RADIUS
from machines.ibm5160_boards import Kit, chips, sheet, small

CUP = (CX + 40, 128, CW + 88.4)  # anode contact on the bulb, panel frame
BOX = ((1, 0, 0), (0, 1, 0), (0, 0, 1))
REAR = ((-1, 0, 0), (0, 0, 1), (0, 1, 0))  # board standing up, its parts to the rear


def metal(a):
    return {"bits": pl.material("bits", "#ffffff", 0.46, tex=f"{a}/d80_inside.png")}


def logic(m, arts):
    b = lay.board()
    k = Kit(arts, (lay.BW / 2, BU, BV), REAR)
    sheet(k, b, lay.OUTLINE)
    chips(k, b)
    small(k, b)
    for kind, a, h, turn, _ in b.bits:
        if kind == "bluecap":
            k.at(a, h, 0, turn).box(4.6, 2.2, 5.2, "bluecap", z=0.8, taper=0.4)
    for i, (a, h) in enumerate(lay.DIPSW):
        k.at(a, h).box(27, 11, 7.5, "chip")
        k.label(f"sw{i + 1}", 27, 11, z=7.55)
    for a in lay.SOCKETS.values():
        port(k, a)
    for run in lay.PATCH:
        k.at().wire([(*b.mm(x, y), z) for x, y, z in run], 0.32, "wblue", 4)
    for x, y in ((836, 405), (498, 2286)):  # two crystals lying down
        k.at(*b.mm(x, y)).box(13, 11.4, 4.6, "crystal", z=0.4, taper=0.5)
    for x, y in ((370, 185), (485, 195)):
        k.at(*b.mm(x, y)).can(9.6, 16, "yellowcan")
    for x, y in ((330, 285), (3278, 165)):
        k.at(*b.mm(x, y)).tube([(4.6, 0.5), (4.6, 1.2), (4.1, 1.3), (4.1, 6.4), (3.4, 6.8)], "steelgrey", "z", 18)
    k.at(*b.mm(990, 85)).axial(14, 3.0, 20, "worange", n=10)
    k.at(*b.mm(725, 205)).box(3.4, 13, 13, "redcap2", z=0.6, taper=0.6)
    k.at(*b.mm(605, 255)).tube([(1.6, 1.0), (3.6, 3), (3.6, 7), (1.4, 9)], "tantblue", "z", 12)
    k.at(*b.mm(3648, 345)).tube(
        [(9.4, 0), (9.4, 12), (8.6, 13), (2.0, 13), (1.6, 11, "black")], "kblack", "z", 24
    )  # buzzer
    k.at(*b.mm(1932, 343), 3.4).tube(
        [
            (0.5, 0, "bluecap"),
            (1.6, 1.6, "bluecap"),
            (2.6, 4.4, "worange"),
            (2.8, 6, "worange"),
            (2.7, 8.4, "bluecap"),
            (1.4, 10.6),
        ],
        "bluecap",
        "x",
        12,
    )  # tantalum capacitor lying beside U82
    for x in (3492, 3529):  # J6: two pads and a wire link
        k.at(*b.mm(x, 1816)).tube([(1.3, 0), (1.3, 0.5), (0.7, 0.9)], "solder", "z", 10)
    k.at(*b.mm(3510, 1816)).box(4.2, 0.7, 0.7, "solder", z=0.7)
    k.at(*b.mm(1208, 2406)).box(36, 2.6, 2.6, "socket")
    for i in range(14):
        k.box(0.64, 0.64, 7, "pin", x=-16.5 + 2.54 * i, z=2.6)
    for x, y, n in ((465, 145, 6), (3583, 210, 3)):
        k.at(*b.mm(x, y), 0, 0 if n == 6 else 90)
        for i in range(n):
            k.box(1.0, 1.0, 8, "pin", x=(i - (n - 1) / 2) * 3.96)
    return [dc.boxed(k.make("bits_logic", m["bits"]))]


def port(k, a):
    k.at(a, lay.JH)
    k.box(55.4, 12.6, 5.5, "black", taper=0.4)
    n, loops = 0, []
    for z, g in ((5.5, 0.6), (12.2, 0.6), (12.6, 0.2)):
        pts = dc.ports.dshape(38.9 + 2 * g, 8.3 + 2 * g, 1.6)
        if sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1], strict=True)) < 0:
            pts = pts[::-1]
        loops.append(k._add([(p, q, z) for p, q in pts]))
        n = len(pts)
    for p, q in zip(loops, loops[1:], strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([p + i, p + j, q + j, q + i], "black")
    k.poly([loops[-1] + i for i in range(n)], "black")
    k.label("db25", 39.3, 8.7, z=12.62)
    for s in (-1, 1):
        k.at(a + s * 23.52, lay.JH).tube([(2.9, 5), (2.9, 11), (2.3, 11.6), (1.4, 11.6), (1.4, 9)], "brass", "z", 6)


# --- picture tube, built in the panel frame ------------------------------------------------


def crt(m, arts):
    """Glass rim, bulb, deflection coil and neck of a 90-degree 12-inch tube."""
    n = (6, 6)

    def lp(w, h, r, d, face=False):
        return [
            geo.Vector((CX + x, geo.tube_y(x, z, 0, APEX, RADIUS) + d if face else d, CW + z))
            for x, z in geo.rrect_n(w, h, r, *n)
        ]

    k = Kit(arts, (0, 0, 0), BOX)

    def skin(rows, col):
        at = [k._add(r) for r in rows]
        c = len(rows[0])
        for p, q in zip(at, at[1:], strict=False):
            for i in range(c):
                j = (i + 1) % c
                k.poly([p + j, p + i, q + i, q + j], col)

    k.at()
    skin([lp(263, 206, 2, 0.1, True), lp(272, 215, 26, 1.0, True)], "coat")
    skin([lp(272, 215, 26, 1.0, True), lp(274, 217, 28, 74)], "coat")
    skin([lp(276, 219, 28, 70), lp(276, 219, 28, 88), lp(270, 213, 28, 88)], "steelgrey")
    skin(
        [
            lp(271, 214, 28, 88),
            lp(262, 205, 40, 103),
            lp(238, 187, 54, 120),
            lp(204, 165, 62, 136),
            lp(162, 138, 60, 152),
            lp(120, 112, 54, 166),
            lp(84, 84, 41, 178),
        ],
        "bulb",
    )
    k.at(CX, 0, CW)
    k.tube([(41, 168), (42, 170), (41, 178), (33, 192), (27, 202), (26, 206)], "yokewire", "y", 32, "copper")
    k.tube(
        [(27, 204), (29, 205), (29, 211), (20, 212), (20, 220), (17, 221), (17, 226), (14.4, 226.4)], "collar", "y", 24
    )
    k.tube([(14.2, 208), (14.2, 268)], "glass", "y", 20)
    for y, r in ((229, 21), (234, 20)):
        k.tube([(14.5, y), (r, y), (r, y + 2.2), (14.5, y + 2.2)], "natural", "y", 24)
    for sx in (-1, 1):
        for sz in (-1, 1):
            k.at(CX + sx * 128, 74, CW + sz * 100).box(30, 1.6, 22, "steelgrey", z=-11, floor=True)
            k.at(CX + sx * 136, 73, CW + sz * 104, 0, 0, 90).screw(3.6, 0, 2)
    k.at(*CUP, 0, 0, -35)
    k.tube([(9, -3), (9, 0), (3.5, 0.4)], "steelgrey", "z", 16)
    return [dc.faced(k.make("bits_crt", m["bits"], 50))]


def neck_socket(m, arts):
    k = Kit(arts, (0, 0, 0), BOX)
    k.at(CX, 268, CW).tube([(17, 0), (17, 9), (15, 10)], "natural", "y", 20)
    k.box(46, 1.6, 40, "phenolic", y=11, z=-20, floor=True)
    for x in (-15, 0, 15):
        k.box(3, 5, 9, "bluecap", x=x, y=14, z=6, floor=True)
    return [dc.faced(k.make("bits_neck", m["bits"]))]


MON = (170.0, 96.0, 6.0)  # x of the board, u of its front edge, v of its foot


def monitor(m, arts):
    """Deflection and video board with flyback transformer, on edge at the right of the tube."""
    x, u, v = MON
    k = Kit(arts, (x, u + 150, v), ((0, 0, -1), (-1, 0, 0), (0, 1, 0)))
    n = k._add(
        [
            (0, 0, 0),
            (150, 0, 0),
            (150, 170, 0),
            (0, 170, 0),
            (0, 0, -1.6),
            (150, 0, -1.6),
            (150, 170, -1.6),
            (0, 170, -1.6),
        ]
    )
    r = k.rects["monitor"][0]
    q = [(r[0], r[1]), (r[2], r[1]), (r[2], r[3]), (r[0], r[3])]
    k.poly([n, n + 1, n + 2, n + 3], q)
    k.poly([n + 7, n + 6, n + 5, n + 4], q[::-1])
    for i in range(4):
        j = (i + 1) % 4
        k.poly([n + 4 + i, n + 4 + j, n + j, n + i], "phenolic")
    # flyback: core, winding, high-voltage lead's boss
    k.at(38, 128)
    k.box(34, 12, 46, "lam", y=-18)
    k.box(34, 12, 10, "lam", y=18)
    k.at(38, 128, 4).tube([(20, 0), (21, 2), (21, 26), (20, 28)], "tape", "z", 28)
    k.tube([(9, 28), (9, 36), (5, 38)], "chip", "z", 16)
    k.at(104, 146).box(62, 6, 26, "steelgrey")
    k.at(104, 142.9, 13, 0, 0, 90).label("fins", 60, 24)
    for x_ in (88, 118):
        k.at(x_, 141, 4).box(16, 3.6, 18, "transistor")
    for a, h, dia, t in (
        (86, 104, 18, 30),
        (112, 100, 16, 26),
        (134, 92, 12, 20),
        (30, 74, 13, 22),
        (60, 66, 10, 16),
        (132, 60, 10, 14),
        (96, 30, 10, 16),
    ):
        k.at(a, h).can(dia, t, "tantblue" if dia < 14 else "cap")
    for i in range(13):
        k.at(16 + (i % 7) * 18, 44 - 24 * (i // 7), 0, 90 * (i % 2)).axial(
            8, 1.5, 14, "resistor" if i % 3 else "tan", n=7
        )
    for a, h in ((50, 98), (120, 76)):
        k.at(a, h).box(14, 10, 12, "yellowcan", taper=0.6)
    for i in range(3):
        k.at(24 + 20 * i, 98, 0).tube([(5, 0), (5, 9), (3, 9.2, "wred"), (3, 11)], "natural", "z", 12)
    # sheet bracket that carries it
    k.at(75, 0, -5).box(156, 1.6, 40, "steelgrey", y=-0.8, floor=True)
    return [dc.boxed(k.make("bits_monitor", m["bits"]))]


def anode(m, arts):
    """Rubber cup on the bulb and its lead to the flyback."""
    k = Kit(arts, (0, 0, 0), BOX)
    at = geo.Vector(dc.at_panel(*CUP))
    k.at(*CUP, 0, 0, -35).tube([(16, 0.6), (15, 2.2), (9, 4), (8, 8), (3, 9)], "coat", "z", 20)
    ob = dc.faced(k.make("bits_anode", m["bits"], 50))
    return [ob], tuple(at)


def supply(m, arts):
    """Mains transformer, reservoir capacitors and regulators on a sheet-metal tray, rear left."""
    k = Kit(arts, (-194, 188, -4), BOX)
    k.at(62, 68).box(122, 134, 1.6, "steelgrey", floor=True)
    k.at(1.8, 68).box(1.6, 134, 60, "steelgrey", floor=True)
    k.at(44, 34).box(64, 54, 52, "lam", z=1.6)
    for s in (-1, 1):
        k.at(44, 34 + s * 33, 9).box(44, 14, 38, "tape", taper=2)
        k.at(44 + s * 38, 34).box(12, 40, 1.6, "steelgrey", z=1.6)
    k.at(62, 104, 9).box(112, 56, 1.6, "pcbg", floor=True)
    for a, h, dia, t in ((24, 104, 25, 44), (54, 104, 25, 44), (78, 90, 12, 22), (78, 108, 10, 16)):
        k.at(a, h, 10.6).can(dia, t, "cap")
    k.at(103, 104, 10.6).box(8, 50, 34, "steelgrey")
    for i in range(3):
        k.at(97, 88 + 16 * i, 14).box(3.6, 11, 16, "transistor")
    for a, h in ((86, 124), (72, 124), (58, 124), (44, 124)):
        k.at(a, h, 10.6, 90).axial(8, 2.0, 13, "chip", n=8)
    for a, h in ((8, 78), (116, 78), (8, 130), (116, 130)):
        k.at(a, h, 1.6).tube([(3, 0), (3, 7.4)], "brass", "z", 6)
    return [dc.boxed(k.make("bits_supply", m["bits"]))]


# --- keyboard, in the frame of the plate -----------------------------------------------------

PCB_Z = -18.4


def key_centres():
    for c, r, w, h, _, s in lay.keys():
        yield lay.KX + (c + w / 2) * lay.U, lay.KY - (r + h / 2 - 0.5) * lay.U, w, s


def key_frame(m, arts):
    """Under every key a black socket, a violet spring round its core, a square slider and a cross-shaped stem; ears at the sides."""
    k = Kit(arts, (0, 0, 0), BOX)
    for x, y, w, _ in key_centres():
        k.at(x, y, -9.6).box(15.4, 15.4, 1.6, "kblack", taper=0.4)
        k.tube([(5.0, 1.6), (4.6, 7.2)], "coat", "z", 10)
        for z in (2.3, 4.9):  # two turns of the spring
            k.tube([(5.7, z), (6.4, z + 0.35), (5.7, z + 0.7), (5.7, z)], "violet", "z", 10)
        k.box(13.6, 13.6, 1.2, "slider", z=7.2)
        k.box(5.6, 1.7, 6.0, "slider", z=8.4)
        k.box(1.7, 5.6, 6.0, "slider", z=8.4)
        k.at(x, y, PCB_Z + 0.6).box(11, 11, 3.4, "coat", taper=2.2, floor=True)
        if w > 4:
            for s in (-1, 1):
                k.at(x + s * 57, y, -9.6).box(8, 8, 7, "kblack", taper=0.4)
    for sx in (-1, 1):
        for y in (68, -38):
            k.at(-3.75 + sx * 229.5, y, -11.2).box(9, 13, 1.6, "kblack", floor=True)
    return [dk.lay_on(k.make("bits_kframe", m["bits"]))]


def key_board(m, arts):
    k = Kit(arts, (0, 0, 0), BOX)
    x0, x1, y0, y1 = KPCB
    w, h = x1 - x0, y1 - y0
    k.at((x0 + x1) / 2, (y0 + y1) / 2, PCB_Z).label("kpcb", w, h)
    k.box(w, h, 1.5, "pcbg", z=-1.55)
    k.at((x0 + x1) / 2, (y0 + y1) / 2, PCB_Z - 1.6, 0, 180).label("kpcb_b", w, h)
    for x, y, n in ((-150, 80, 40), (-95, 80, 20), (-60, 80, 16), (-10, 82, 14), (110, 82, 14), (150, 82, 14)):
        wide = 7.62 if n < 24 else 15.24
        k.at(x, y - (4 if n == 40 else 0), PCB_Z, 90)
        k.dip(n, min(wide, 7.62), f"ic::{n}:chip" if n in (20, 40) else None)
    k.at(48, 84.5, PCB_Z).box(43, 2.6, 2.6, "socket")
    for i in range(16):
        k.box(0.64, 0.64, 6.4, "gold", x=-19 + 2.54 * i, z=2.4)
    return [dk.lay_on(k.make("bits_kboard", m["bits"]))]


J01 = (48.0, 84.5, PCB_Z + 6.0)


def key_plug(m, arts):
    k = Kit(arts, (0, 0, 0), BOX)
    k.at(48, 84.5, PCB_Z + 3).box(42, 3.4, 7, "natural", floor=True)
    return [dk.lay_on(k.make("bits_kplug", m["bits"]))]


SCREWS = [
    (-233, 60, -3.0, "brass"),
    (228, 60, -3.0, "brass"),
    (-233, -44, -3.0, "brass"),
    (228, -44, -3.0, "brass"),
    (-83, 88, -3.0, "solder"),
    (71, 88, -3.0, "solder"),
]


def key_screws(m, arts):
    k = Kit(arts, (0, 0, 0), BOX)
    for x, y, z, col in SCREWS:
        k.at(x, y, z).tube([(1.5, -8), (1.5, 0), (3.6, 0), (3.6, 1.2), (2.8, 1.9)], col, "z", 14)
        k.box(5.4, 0.8, 0.06, "black", z=1.9)
        if col == "solder":
            k.box(0.8, 5.4, 0.06, "black", z=1.9)
    return [dk.lay_on(k.make("bits_kscrews", m["bits"]))]


def key_bosses(m):
    """Three pillars at the front of the bottom shell and two at the rear, with ribs along the walls."""
    c, out = m["kshell"], []
    f = dk.FLOOR
    for x in (-172, 0, 172):
        out.append(
            geo.loft(
                "kboss",
                [
                    geo.xy(dc.ports.circle(r, 20, x, -74), z)
                    for r, z in ((7, f + 1.4), (6.4, f + 10), (3, f + 10), (3, f + 4))
                ],
                c,
                False,
            )
        )
    for x in (-80, 74):
        out.append(
            geo.loft(
                "kboss",
                [
                    geo.xy(dc.ports.circle(r, 20, x, 73), z)
                    for r, z in ((6, f + 1.4), (5, f + 30), (2, f + 30), (2, f + 20))
                ],
                c,
                False,
            )
        )
    for x in (-150, -90, 60, 130, 190):
        out.append(geo.box("krib", (1.6, 5, 17), (x, 90, f + 4), c, 0))
        out.append(geo.box("krib", (1.6, 5, 7), (x - 10, -88.5, f + 3), c, 0))
    return out


def tongues(m):
    """Six tabs along the rear edge of the black plate."""
    return [dk.lay_on(geo.box("ktab", (13, 4, 4.6), (x, 99, -7), m["kplate"], 0.3, 1)) for x in dk.TABS]


def cage(m):
    """Ribs and board guides in the lower half of the housing."""
    c, out = m["case"], []
    for sx in (-1, 1):
        for u in (BU - 6, BU + 2):
            out.append(geo.box("guide", (4, 2.4, 100), (sx * 200.2, u, 4), c, 0))
        out.append(geo.box("guide", (3, 60, 60), (sx * 201.4, 130, 10), c, 0))
        for u in (92, 250):
            out.append(geo.cylinder("guide", 5, -8, 8, "z", c, (sx * 170, u), 16))
    return [dc.boxed(o) for o in out]


def liner(m):
    """Four posts for the tube and the lugs that hold the front ring."""
    out = []
    for sx in (-1, 1):
        for w in (22, 233):
            out.append(dc.faced(geo.box("lug", (12, 30, 5), (sx * 184, 24, w), m["panel"], 0.6, 1)))
    return out
