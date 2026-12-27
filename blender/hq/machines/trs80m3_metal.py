"""Metalwork, keyboard insides and leads of the TRS-80 Model III; case frame. Sources: service manual figures 3 to 5,
adam-1106, -1107, -1109, -1116, -1117 (chassis, brackets, base), gonk-keyboard-*.jpg (keyboard).
ESTIMATE: heights of the chassis and the slots of the shield, which only the drawings show."""

import bits
import geo
from machines import kaypro_leads as kl
from machines import trs80m3_art as closed_art
from machines import trs80m3_base as tb
from machines import trs80m3_boards as bd
from machines import trs80m3_case as tc
from machines import trs80m3_layout as lay
from machines.trs80m3_units import kl_wire

C = lay.CHASSIS
RIBBON = ((213.0, C - 54, 27.0), (189.0, C - 54, 27.0))  # end of the keyboard cable on the chassis: its two edges


def chassis(m, uv, rects):
    """Upright plate at the rear: main field, left field set back over the box of the leads, side flanges, rails for the boards."""
    z = m["zincsheet"]

    def box(w, d, h, x, y, z0):
        return geo.box("sheetmetal", (w, d, h), (x, y, z0), z, 0)

    main = box(343, 1.2, 224, 41.5, C + 0.6, 21)
    hole = [geo.box("s", (14, 8, 14), (x, C, zz), None, 0) for x, zz in ((-100, 34), (-62, 186), (30, 190))]
    hole += [
        geo.cylinder("s", 2.4, C - 4, C + 6, "y", None, q, 8)
        for q in ((-40, 214), (-38, 205), (10, 220), (-90, 160), (50, 214))
    ]
    hole.append(geo.box("s", (56, 8, 14), (173, C, 16), None, 0))  # way of the drive cable
    geo.cut(main, hole, z)
    out = [
        main,
        box(1.2, 38, 224, -130.0, C + 19, 21),
        box(1.2, 33, 224, 213.0, C + 16.5, 21),
        box(76, 1.2, 180, -168, C + 37.4, 66),
        box(1.2, 14, 180, -206, C + 31, 66),
    ]
    out += [
        box(343, 1.2, 12, 41.5, C + 32.0, 238),
        box(330, 1.2, 9, 41.5, C + 32.0, 27),
        box(76, 12, 1.2, -168, C + 31.4, 245),
    ]
    out += [box(343, 14, 1.2, 41.5, C - 7, 20.4)]
    geo.cut(out[-1], [geo.box("s", (56, 40, 9), (173, C, 16), None, 0)], z)
    k = bits.Kit(uv, rects)
    k.at(-168, C + 36.7, 118).box(70, 0.3, 46, "yellowsheet", floor=True)
    for x, zz in ((-196, 80), (-196, 232), (-140, 80), (-140, 232), (56, 212), (56, 224), (-84, 28), (200, 28)):
        k.at(x, C + (36.6 if x < -130 else -0.1), zz, rx=90).screw(2.8, 0, 1.6)
    for zz in (90, 150, 206):  # clips of the loom along the edge of the main field
        k.at(-117, C - 8.0, zz).box(17, 1.2, 9, "galvdark", floor=True)
        for s in (-1, 1):
            k.at(-117 + s * 8.0, C - 4.0, zz).box(1.2, 8, 9, "galvdark", floor=True)
    for i, c in enumerate(("worange", "wyellow", "wblack", "worange", "wblack", "wred")):
        a, b = (i % 3 - 1) * 3.0, (i // 3) * 3.0
        kl_wire(k, [(-100, C - 5 - b, 74 + a), (-112 + a, C - 5 - b, 82), (-117 + a, C - 3.6 - b, 100), (-117 - a * 0.6, C - 3.6 - b, 152), (-117 + a, C - 3.6 - b, 200), (-117 + a, C - 3.6 - b, 232),
                    (-114 + a, C + 4, 249 + b), (-108 + a, C + 24, 251 + b), (-106 + a, C + 30, 242)], c, 1.3)  # fmt: skip
    k.at(-96, C - 6.6, 74).box(9, 9, 11, "molex", z=-5.5, taper=0.3, floor=True)
    k.at(-106, C + 29.6, 226).box(12, 5, 16, "molex", taper=0.3, floor=True)
    # end of the keyboard cable: folded up behind the plate to the edge of the CPU board
    strip(
        k,
        [
            ((214.8, C + 24, 158), (214.8, C + 6, 158)),
            ((214.8, C + 24, 61), (214.8, C + 6, 43)),
            ((214.8, C + 6, 26), (214.8, C + 6, 44)),
            ((214.8, C - 36, 26), (214.8, C - 36, 44)),
            ((214.4, C - 45, 26), (206.0, C - 45, 38)),
            (RIBBON[0], RIBBON[1]),
        ],
        "p_ribbon",
    )
    return [*out, k.make("bits_loom", m["bits"])]


def strip(k, rows, rect):
    """A flat cable seen from both sides; rows of (red edge, other edge)."""
    k.at()
    u0, v0, u1, v1 = k.rects[rect][0]
    tex = [(u0, v1), (u0, v0), (u1, v0), (u1, v1)]
    for (a, b), (c, d) in zip(rows, rows[1:], strict=False):
        n = (bits.Vector(b) - bits.Vector(a)).cross(bits.Vector(c) - bits.Vector(a)).normalized() * 0.4
        for s, idx in ((1, (0, 1, 2, 3)), (-1, (3, 2, 1, 0))):
            q = [bits.Vector(p) + n * s for p in (a, b, d, c)]
            i = k._add([q[j] for j in idx])
            k.poly([i, i + 1, i + 2, i + 3], [tex[j] for j in idx])


def brackets(m, uv, rects):
    """The two plates that carry the drives, with their bent edges, ribs and the foot on the base."""
    z, out = m["zincsheet"], []
    f0, f1 = tc.facept(0, 13.0, -56.0), tc.facept(0, 13.0, 204.0)
    prof = [(f0[1], 22.0), (208.0, 22.0), (208.0, 246.0), (196.0, 254.0), (f1[1], f1[2]), (f0[1], f0[2])]
    for i, x in enumerate(lay.BRACKETS):
        a, b = (x, x + 1.2) if i == 0 else (x - 0.2, x + 1.0)
        ob = geo.prism("sheetmetal", prof, "x", a, b, z)
        s = -1 if i == 0 else 1
        cut = (
            [geo.cylinder("s", r, x - 5, x + 5, "x", None, q, 12) for r, q in ((8, (120, 214)), (8, (96, 120)))]
            if i == 0
            else []
        )
        if cut:
            geo.cut(ob, cut, z)
        out.append(ob)
        if i == 0:
            out.append(geo.box("sheetmetal", (9.0, 170.0, 1.2), (x - 4.5, 110, 22), z, 0))  # foot
            rib = [tc.facept(0, 50.0, u) for u in (-40.0, 196.0)]
            pts = [(x - 0.1, rib[0][1]), (x - 3.0, rib[0][1] + 4), (x - 3.0, rib[0][1] + 9), (x - 0.1, rib[0][1] + 13)]
            lo = [geo.Vector((px, py, rib[0][2])) for px, py in pts]
            hi = [geo.Vector((px, py + rib[1][1] - rib[0][1], rib[1][2])) for px, py in pts]
            out.append(geo.loft("sheetmetal", [lo, hi], z))
        for d in (47.5, 126.75):
            for j in (0, 1):  # screws into the walls of the drives
                p = bd.seat_matrix(j) @ bits.Vector((0, -317.5 + d, 99.75 + 21.8))
                e = (x - 1.7, x) if s < 0 else (x + 1.0, x + 2.4)
                out.append(geo.cylinder("screw", 3.2, *e, "x", m["steel"], (p.y, p.z), 10))
    # the two are one frame: a bar below and one behind, seen in figure 5 of the manual
    w = lay.BRACKETS[1] - lay.BRACKETS[0]
    out += [
        geo.box("sheetmetal", (w, 14, 1.2), (lay.BRACKETS[0] + w / 2, 168, 47.0), z, 0),
        geo.box("sheetmetal", (w, 14, 1.2), (lay.BRACKETS[0] + w / 2, f0[1] + 22, 64.0), z, 0),
    ]
    return out


def shield(m):
    """Sheet over the CPU board: flat field with two steps in its outline, folded forwards at the top with a row of slots."""
    z, y, x0, x1 = m["zincsheet"], 273.0, -122.0, 204.0
    ob = geo.box("sheetmetal", (x1 - x0, 1.0, 218.4), ((x0 + x1) / 2, y, 36), z, 0)
    holes = [
        geo.cylinder("s", 2.2, y - 5, y + 5, "y", None, q, 8)
        for q in ((-110, 60), (60, 60), (200, 60), (-110, 200), (200, 200), (20, 120), (60, 100))
    ]
    geo.cut(ob, holes, z)
    fold = geo.box("sheetmetal", (x1 - x0, 7.0, 1.0), ((x0 + x1) / 2, y - 3.4, 254.0), z, 0)
    geo.cut(fold, [geo.box("s", (3.0, 4.2, 6), (x0 + 12 + i * 8.0, y - 3.8, 252), None, 0) for i in range(38)], z)
    return [ob, fold]


def base(m, uv, rects):
    """What stands on the pan inside: controls with their wires, the box of the leads, screw bosses, adhesive clip."""
    k = bits.Kit(uv, rects)
    # brightness and contrast on a bent bracket at the left front
    k.at(-206.0, (tb.WHEELS[0] + tb.WHEELS[1]) / 2, 21).box(1.4, 72, 34, "galv", floor=True)
    for y in tb.WHEELS:
        k.at(0, y, 38).tube(
            [(3.0, -219), (3.0, -196), (11.0, -195.6), (11.4, -194), (11.4, -187), (8, -186)], "brass", "x", 20
        )
        for j in range(3):
            k.at(-190.4, y + (j - 1) * 6, 50).box(1.0, 3.0, 7.0, "pin", floor=True)
            kl_wire(k, [(-190.4, y + (j - 1) * 6, 57), (-186, y + 4 + j * 2, 62), (-180 + j * 2, 30 + j, 44), (-176 + j * 3, 60, 26), (-170 + j * 3, 150, 24), (-176 + j * 3, 206, 27)],
                    ("wwhite", "wblack", "wviolet")[j], 1.1)  # fmt: skip
    # the lead of the power switch runs under the keyboard to the middle, through the white clip and on to the box
    x, y = tb.SWITCH
    for i, c in enumerate(("wwhite", "wblack")):
        k.at(x - 3 + i * 6, y, 38).box(6.0, 9.0, 9.0, "belt", taper=0.6)
        kl_wire(k, [(x - 3 + i * 6, y, 47), (x - 8 + i * 4, y - 4 + i * 3, 50), (x - 40, y + 18 + i * 3, 30), (120, -96 + i * 3, 23), (10, -60 + i * 3, 23), (-40, 20 + i * 3, 23), (-110, 120 + i * 3, 23), (-160, 214 + i * 3, 27), (-172 + i * 6, 254, 44)], c, 1.2)  # fmt: skip
    k.at(-22, -8, 19.6).box(22, 22, 1.4, "nylon")
    k.at(-22, -8, 21).box(9, 22, 5, "nylon", taper=0.8)
    # box of the leads, from inside: sheet towards the machine, strain relief, socket of the recorder
    a, b = tc.NOTCH
    k.at((a + b) / 2, tb.PLATE - 14, 20.5).box(b - a, 1.2, 44, "galv", floor=True)
    k.at((a + b) / 2, tb.PLATE - 7, 64).box(b - a, 14, 1.2, "galv", floor=True)
    k.at(tb.MAINS[0], tb.PLATE - 27, tb.MAINS[1]).tube([(8, 0), (8, 11), (11, 11.6), (11, 13)], "belt", "y", 14)
    k.at(tb.DIN[0], tb.PLATE - 24, tb.DIN[1]).tube([(9.6, 0), (9.6, 10)], "chip", "y", 14)
    for i, c in enumerate(("wgreen", "wblack", "wwhite")):
        kl_wire(
            k,
            [
                (tb.MAINS[0] + (i - 1) * 4, tb.PLATE - 26, tb.MAINS[1]),
                (tb.MAINS[0] + (i - 1) * 6, tb.PLATE - 38, 44),
                (-168 + i * 8, 222, 34),
                (-140 + i * 5, 210, 27),
            ],
            c,
            1.3,
        )
    kl.tie(k, (-152, 214, 28), 16, 9, ry=60, rz=20)
    for i in range(5):  # leads of the video board stand up at the rear left, where the case top hinges off
        kl_wire(
            k,
            [(-158 + i * 3, 206, 27), (-178 + i * 2.6, 196, 30), (-192 + i * 2.6, 186, 44), (-194 + i * 2.6, 184, 58)],
            ("wblack", "wblack", "worange", "wwhite", "wviolet")[i],
            1.1,
        )
    kl.tie(k, (-189, 184.6, 54), 15, 6)
    for x, y in (*tb.SCREWS, *DEEP):  # bosses round the screws of the case
        low = 26.0 if (x, y) in DEEP else 20.8
        k.at(x, y, low).tube([(5.4, 0), (5.0, 32.0 - low), (2.2, 32.0 - low)], "greycase", "z", 12)
    for x in (-150, -76, 0, 76, 150):  # posts under the front edge of the keyboard
        k.at(x, -190.5, 19).tube([(4.6, 0), (4.4, 11.5), (2, 11.5)], "greycase", "z", 10)
    return [k.make("bits_base", m["bits"])]


DEEP = [(-215.8, -74.3), (215.8, -74.3)]  # the two screws in the deep holes beside the floor


def shanks(m, screws):
    """Thread behind the head of every case screw."""
    out = []
    for x, y in screws:
        low = 27.0 if (x, y) in DEEP else 23.0 if abs(y - 114.1) < 1 else tb.LEDGE
        out.append(geo.cylinder("shank", 1.9, low - 0.1, 41.0, "z", m["steel"], (x, y), 8))
        if (x, y) in DEEP:
            out.append(
                geo.loft(
                    "screw",
                    [
                        [geo.Vector((x + r * a, y + r * b, z)) for a, b in RING]
                        for r, z in ((1.6, 24.8), (3.4, 25.2), (3.8, 26.2), (3.8, 27.0))
                    ],
                    m["steel"],
                )
            )
    return out


RING = [(1, 0), (0.707, 0.707), (0, 1), (-0.707, 0.707), (-1, 0), (-0.707, -0.707), (0, -1), (0.707, -0.707)]


def posts(m):
    """Bosses inside the case top that the screws from below reach."""
    out = []
    for x, y in (*tb.SCREWS, *DEEP):
        h = 6.0 if y < -200 else 26.0
        out.append(
            geo.cylinder(
                "boss", 3.4 if (x, y) in DEEP else 4.6, tc.SEAM + 0.2, tc.SEAM + 0.2 + h, "z", m["inner"], (x, y), 12
            )
        )
    return out


# --- keyboard, in the flat frame of trs80m3_keys.py; `ondeck` lays it down -----------------

STEEL, BOARD = -12.0, -21.0


def keyboard(m, uv, rects):
    """Black steel plate, a switch under every cap, the board with its joints below and the header of the cable."""
    k = bits.Kit(uv, rects)
    x0, x1, y0, y1 = lay.KEY_PLATE
    w, d = x1 - x0, y1 - y0
    k.at((x0 + x1) / 2, (y0 + y1) / 2, STEEL - 1.4).box(w, d, 1.4, "blackpaint", floor=True)
    for x, v, wide, name in closed_art.layout():
        k.at(x + wide / 2, v + 9.5, STEEL)
        k.box(14.0, 14.0, 5.0, "chip", taper=1.0)
        k.box(4.4, 4.4, 3.4, "chip", z=5.0)
    k.at(-70, 23.4, STEEL).box(14, 14, 5, "chip", taper=1.0)
    k.at(183.0, 93.3, STEEL).box(13, 13, 4.0, "chip")
    kx0, kx1, ky0, ky1 = lay.KEY_BOARD
    w, d = kx1 - kx0, ky1 - ky0
    k.at((kx0 + kx1) / 2, (ky0 + ky1) / 2, BOARD + 1.6).box(
        w - 6, d - 12, STEEL - 1.4 - BOARD - 1.6, "chip"
    )  # bodies of the switches, close side by side
    # board: brown towards the keys, green with the joints below
    k.at((kx0 + kx1) / 2, (ky0 + ky1) / 2, BOARD).box(w, d, 1.6, "phenol")
    b = bits.Kit(uv, rects)
    b.at(kx0, ky0, BOARD).quad([(w, 0, 0), (0, 0, 0), (0, d, 0), (w, d, 0)], "b_keys")
    for i in range(10):  # header of the ribbon at the rear edge
        k.at(118 + i * 2.54, ky1 + 2.0, BOARD - 0.5).box(0.8, 9.0, 0.6, "gold", floor=True)
    k.at(129.4, ky1 + 6.4, BOARD - 3.2).box(29.0, 9.0, 6.0, "belt", taper=0.3, floor=True)
    for x, y in ((-188, 116), (188, 116), (-188, 8), (188, 8)):
        k.at(x, y, BOARD, rx=180).screw(2.6, 0, 1.6)
    return [tc.ondeck(o) for o in (k.make("bits_switch", m["bits"]), b.make("bits_keyboard", m["board"]))]


CABLE = (129.4, 132.5, BOARD - 0.2)  # where the ribbon leaves the keyboard, in that flat frame


def drive_power(m, uv, rects):
    """Leads from the plugs of the second supply round the rear edge of the bracket to the white plugs of both drives."""
    k = bits.Kit(uv, rects)
    x0, y0, z0 = lay.PSU_DRIVE
    top = z0 + lay.PSU[1]
    knot = (62.0, 216.5, 226.0)
    for u in (66, 77, 88):
        k.at(x0 - 9.0, y0 - u, top - 6.0).box(10.0, 9.4, 13.0, "molex", taper=0.3)
    for i in range(8):
        y, j = y0 - 63.5 - (i % 3) * 3.0 - (i // 3) * 11.0, (i % 4 - 1.5) * 2.0
        w = (i // 4) * 2.6
        kl_wire(
            k,
            [
                (x0 - 9, y, top + 6),
                (x0 - 9, y + 3, top + 15),
                (x0 - 8 + w, y0 + 10 + j, top + 24 + w),
                (knot[0] + w, knot[1] - 4, knot[2] + j),
            ],
            ("wred", "worange", "wblack", "wred")[i % 4],
            1.1,
        )
        d = i // 4
        p = bd.seat_matrix(d) @ bits.Vector((151.0 + (i % 4 - 1.5) * 4.6, -317.5 + 216.0, 99.75 + 11.0))
        kl_wire(
            k,
            [
                (knot[0] + w, knot[1] - 4, knot[2] + j),
                (84 + w, 212.5 - w, knot[2] - 8 + j),
                (112, 213 - w, (p.z + knot[2]) / 2 + j),
                (p.x - 6, p.y + 14, p.z + 6),
                tuple(p),
            ],
            ("wred", "wblack", "wblack", "worange")[i % 4],
            1.1,
        )
    kl.tie(k, (x0 - 6, y0 + 10, top + 25), 12, 8, ry=0, rx=70)
    for d in (0, 1):
        p = bd.seat_matrix(d) @ bits.Vector((151.0, -317.5 + 209.6, 99.75 + 11.0))
        k.at(p.x, p.y, p.z, rx=-tc.LEAN).box(19.0, 12.0, 11.0, "white", z=-5.5, taper=0.4, floor=True)
    return [k.make("bits_power", m["bits"])]


def drive_cable(m, uv, rects):
    """Grey ribbon with a red edge: from the edge of the disk controller under the chassis and up to the plugs on both drives."""
    k = bits.Kit(uv, rects)
    w = 43.2
    lo, hi = (bd.rear_edge(i) for i in (0, 1))
    x0, x1 = lo.x - w / 2, lo.x + w / 2
    pts = [(0, C - 1.6, 19.6), (0, C - 5.0, 21.8), (0, C - 13, 23.6), (0, C - 26, 28), (0, C - 32, 50), (0, lo.y + 24, lo.z - 16), (0, lo.y + 21, lo.z - 4), (0, lo.y + 26, lo.z + 16), (0, lo.y + 38, lo.z + 60), (0, hi.y + 24, hi.z - 30),
           (0, hi.y + 21, hi.z - 4), (0, hi.y + 20, hi.z + 6)]  # fmt: skip
    pts = [(0, min(q.y, C - 3.0) if q.z > 22 else q.y, q.z) for q in kl.smooth(pts, 2)]
    strip(k, [((x1, y, z), (x0, y, z)) for _, y, z in pts], "p_ribbon")
    for p in (lo, hi):
        k.at(p.x, p.y + 10.5, p.z - 1.0, rx=-tc.LEAN).box(46.0, 19.0, 9.4, "black", z=-4.7, taper=0.4, floor=True)
    return [k.make("bits_ribbon", m["bits"], 25)]
