"""Units inside the Panasonic FS-A1GT that come out whole: disk drive and its frame, transformer, keyboard base, batteries.
Places from fsa1gt_layout.py; what is only an ESTIMATE is listed in fsa1gt.sources.md, "Inside"."""

import math

import geo
import inside
from bits import Kit
from machines import fsa1gt_art as prints
from machines import fsa1gt_layout as lay
from machines.fsa1gt_case import TILT, deck_z

FFC = (60.0, 121.0, 33.4)  # where the drive's flat lead starts


# --- disk drive -----------------------------------------------------------------------------------------


def belt(k, a, b, z, r=0.55):
    """Loop round two wheels (x, y, radius)."""
    dx, dy = b[0] - a[0], b[1] - a[1]
    d, w = math.hypot(dx, dy), math.atan2(dy, dx)
    t = math.acos((a[2] - b[2]) / d)
    pts = [
        (
            a[0] + a[2] * math.cos(w + t + i * (math.tau - 2 * t) / 14),
            a[1] + a[2] * math.sin(w + t + i * (math.tau - 2 * t) / 14),
            z,
        )
        for i in range(15)
    ]
    pts += [
        (b[0] + b[2] * math.cos(w - t + i * 2 * t / 8), b[1] + b[2] * math.sin(w - t + i * 2 * t / 8), z)
        for i in range(9)
    ]
    k.wire([*pts, pts[0]], r, "belt", 6)


def drive(m, uv, rects):
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    k = Kit(uv, rects)
    zu = z0 + 1.6  # level of the underside; wheel and chips stand out below it
    k.at(cx, cy, 0).box(x1 - x0, y1 - y0, 9.0, "cast", z=zu)
    k.box(x1 - x0 - 1.0, y1 - y0 - 1.0, z1 - zu - 9.0, "drivetop", z=zu + 9.0, top="drivetop", taper=0.3)
    k.box(x1 - x0 + 0.2, 0.3, 5.0, "steel", 0, -(y1 - y0) / 2, zu + 8.6)
    for x, y in ((-60, -44), (60, -44), (-60, 44), (60, 44)):
        k.at(cx + x, cy + y, z1 - 0.05).tube([(2.0, 0), (2.0, 0.4), (1.5, 0.7)], "steel", "z", 10)
        k.box(2.4, 0.5, 0.04, "black", z=0.7)
    for x, y, w, d in ((-34, 6, 34, 1.0), (-34, -14, 34, 1.0), (18, 30, 46, 1.0)):  # pressed ribs
        k.at(cx + x, cy + y, z1 - 0.05).box(w, d, 0.35, "steel", taper=0.2)
    k.at(182.5, 161.5, z1 + 0.06, -90).label("drivelabel", 34.0, 13.0)
    # opening for the disk, with its grey flap (from the closed machine) in front
    k.at(x1 + 0.03, 141.5, 44.2, 90, 0, 90).box(93.6, 7.6, 0.02, "void")
    k.at(x1 + 1.2, 172.0, 34.6).box(2.4, 8.0, 3.6, "black", z=-1.8)
    # head motor sticks out at the inner end; the flat lead's socket sits under it
    k.at(46, 158, 42.6).tube([(8.6, 0), (9.8, 0.8), (9.8, 16.4)], "steel", "x", 24)
    k.tube([(2.2, -1.4), (2.2, 0.2)], "brass", "x", 10)
    k.at(FFC[0] + 0.4, FFC[1], FFC[2] - 1.8).box(4.6, 33, 4.4, "cream", taper=0.2)
    k.at(FFC[0] - 1.6, FFC[1], FFC[2]).box(1.2, 30, 0.8, "black")
    # underside, seen from below with the rear edge up
    n = k.at()._add([(x1, y0, zu - 0.02), (x0, y0, zu - 0.02), (x0, y1, zu - 0.02), (x1, y1, zu - 0.02)])
    a, b, c, d = rects["driveunder"][0]
    k.poly([n, n + 1, n + 2, n + 3], [(a, b), (c, b), (c, d), (a, d)])
    low = lambda px, py, turn=0: k.at(lay.DX(px), lay.DY(py), zu, turn, 180)  # noqa: E731  # z now runs down
    fx, fy, fr = lay.DX(lay.FLYWHEEL[0]), lay.DY(lay.FLYWHEEL[1]), lay.FLYWHEEL[2] / 6.75
    px, py, pr = lay.DX(lay.PULLEY[0]), lay.DY(lay.PULLEY[1]), lay.PULLEY[2] / 6.75
    low(*lay.FLYWHEEL[:2]).tube(
        [(fr - 0.5, 0.1), (fr, 0.4), (fr, 1.5), (fr - 0.8, 1.7), (fr - 3.4, 1.7, "belt"), (fr - 3.8, 1.35)],
        "wheel",
        "z",
        40,
    )
    k.tube([(3.4, 1.3), (3.4, 2.0), (1.6, 2.2)], "brass", "z", 16)
    low(*lay.PULLEY[:2]).tube(
        [(pr + 1.2, 0.1), (pr + 1.2, 0.5), (pr, 0.6), (pr, 1.5), (pr + 0.9, 1.6), (1.0, 1.9)], "brass", "z", 18
    )
    k.at()
    belt(k, (fx, fy, fr + 0.3), (px, py, pr + 0.3), zu - 1.05)
    for u, v, turn, w, d, n, sides, name in (
        (725, 278, 0, 11.6, 11.6, 16, (0, 1, 2, 3), "drivecpu"),
        (948, 172, 0, 11.8, 6.4, 9, (1, 3), "ta7774"),
    ):
        low(u, v, turn)
        inside.legs(k, n, (d * 0.9, w * 0.9), (w / 2, d / 2), 0.8, 0.5, 0.7, 0.5, sides)
        k.box(w, d, 1.5, "chip", z=0.1, taper=0.2, top=name)
    for u, v, w, d, h, col in (
        (560, 160, 4, 7, 1.6, "black"),
        (565, 210, 6, 3.4, 1.8, "crystalpink"),
        (640, 116, 9, 1.4, 1.2, "smddark"),
        (875, 105, 9, 4.0, 1.7, "cream"),
        (820, 108, 5, 4.0, 1.7, "cream"),
        (985, 560, 3, 6, 1.5, "smd"),
    ):
        low(u, v).box(w, d, h, col, taper=0.1)
    for u, v in ((300, 60), (90, 60), (90, 480), (1000, 60), (640, 640), (300, 616)):
        low(u, v).screw(2.0, 0, 1.0)
    low(170, 575).box(9, 6, 1.6, "black")
    return [k.make("bits_drive", m["bits"])]


def drive_frame(m, uv, flat):
    """Bent steel tray that carries the drive over the main board: two rails, a closed plate a little lower between them, four
    screws, and the spring that earths the keyboard's rear plate."""
    x0, x1, y0, y1, z0, _ = lay.DRIVE
    a, b, c, d = lay.FRAME_FEET
    top, low = z0 - 0.5, z0 - 4.2
    front = [(38.2, 85.6), (50, 85.6), (50, 95.6), (181, 95.6), (181, 74), (194, 74), (194, 95.6), (197.5, 95.6), (197.5, 105.4), (38.2, 105.4)]  # fmt: skip
    rear = [(14.5, 182.6), (197.5, 182.6), (197.5, 193.4), (184, 193.4), (184, 200.4), (173, 200.4), (173, 193.4), (14.5, 193.4)]  # fmt: skip
    plate = geo.prism(
        "bits_sheet", [(52, 104.6), (197.5, 104.6), (197.5, 183.4), (62, 183.4)], "z", low, low + 0.8, m["bits"]
    )
    slots = [
        (187.0, 157, 2.2, 15),
        (173.4, 157, 2.2, 15),
        (180.2, 150, 11.2, 2.2),
        (86, 144.6, 2.2, 2.2),
    ]  # spring tongue, hole
    geo.cut(plate, [geo.box("t", (w, h, 4), (x, y, low - 2), None, 0) for x, y, w, h in slots], m["bits"])
    out = [flat(plate, "sheet")]
    for pts, holes in ((front, (c,)), (rear, (b, d))):
        rail = geo.prism("bits_rail", pts, "z", top - 1.0, top, m["bits"])
        geo.cut(rail, [geo.cylinder("t", 1.8, 20, 40, "z", None, q[:2], 12) for q in holes], m["bits"])
        out.append(flat(rail, "sheet"))
    k = Kit(uv)
    for y, x in ((105.0, 52.4), (183.0, 62.4)):  # walls between the rails and the plate
        k.at((x + 197.5) / 2, y, low).box(197.5 - x, 0.8, top - low - 0.2, "sheet")
    k.at(116, y1 + 1.0, top - 0.5).box(108, 1.0, 5.0, "sheet")  # upright rear edge
    k.at(181, 100.4, top - 1.0, 0, 180).screw(2.4, 0, 1.4)  # two screws hold the drive, from below
    k.at(193.4, 138.5, low - 0.5).box(8.0, 55, 0.45, "black")  # black strip at the slot end
    k.at(193.4, 148, low - 0.5, 0, 180).screw(2.4, 0, 1.4)
    for x, y in ((72, 97.5), (111, 97.5), (63, 98), (170, 188), (105, 187.5), (72, 187.5), (63, 187.5)):
        k.at(x, y, top - 1.0, 0, 180).tube([(1.2, 0), (1.2, 0.02)], "void", "z", 8)  # spare holes
    k.at(38.7, 90.3, a[2] + 0.1).box(
        1.0, 9.4, top - a[2] - 0.6, "sheet"
    )  # leg down to the star of bare copper on the board
    k.at(46.5, 90.0, a[2] + 0.05).box(15.6, 9.4, 0.9, "sheet")
    k.at(53.8, 85.7, a[2] + 0.1).box(
        5.6, 0.8, 15.2, "sheet"
    )  # spring: up from the same screw, bent over towards the keyboard
    k.at(53.8, 81.4, a[2] + 14.7).box(5.6, 9.2, 0.6, "sheet")
    k.at(43.5, 90.0, a[2] + 0.95).screw(2.6, 0, 1.6)
    for x, y, _ in (b, c, d):
        k.at(x, y, top).screw(2.6, 0, 1.6)
        k.at(x, y, 0).tube([(1.4, top - 7), (1.4, top - 0.4)], "steel", "z", 8)
    return [*out, k.make("bits_frame", m["bits"])]


# --- shield under the main board -------------------------------------------------------------------------


def shield(m, uv, flat):
    """Steel sheet under the main board, open over the vents: a strip across the front with three raised tabs on the posts of the case screws, small
    tabs that take the board's screws, two uprights at the right."""
    z, t = 5.3, 0.6
    pts = [(-184, -54), (186, -54), (186, 172), (192.2, 172), (192.2, 186), (177.2, 186), (177.2, 183.5), (24, 183.5), (24, 160), (-100, 160), (-100, 131), (-125, 131), (-125, 8), (-184, 8)]  # fmt: skip
    ob = geo.prism("bits_shield", pts, "z", z, z + t, m["bits"])
    spots = [(lay.X(u), lay.Y(v)) for u, v in lay.SCREWS]
    cuts = [geo.cylinder("t", 4.2, 0, 12, "z", None, q, 14) for q in [*spots, (-178, 20), lay.KEY_POST[:2]]]
    cuts += [geo.cylinder("t", 6.0, 0, 12, "z", None, q, 14) for q in lay.CASE_HOLES]
    cuts += [geo.box("t", (57, 50, 12), (x, 163.5, 0), None, 0) for x in (74, 148.5)]
    geo.cut(ob, cuts, m["bits"])
    k = Kit(uv)
    k.at(1, -53.7, z).box(369, 0.6, 2.6, "sheet")  # turned-up front edge
    for x, y in lay.CASE_FRONT:
        k.at(x, y, 10.5).box(17, 9.4, 0.8, "sheet")
        k.tube([(2.6, 0.8), (2.6, 0.83)], "void", "z", 12)
        k.at(x, -53.4, z).box(17, 0.6, 6.0, "sheet")
    for (u, v), (x, y) in zip(lay.SCREWS, spots, strict=True):
        if (u, v) in lay.STARS[:-1]:
            k.at(x, y, lay.Z0 - 1.2).box(9.0, 8.4, 0.7, "sheet")
            k.at(x - 4.8, y, z + t).box(0.6, 8.4, lay.Z0 - 0.5 - z - t, "sheet")
    k.at(181.0, 71.5, z).box(0.8, 9.0, 18.0, "sheet")
    k.at(191.4, 180.0, z).box(0.8, 11.0, 19.0, "sheet")
    for x, y, h in ((181.0, 71.5, 13.0), (191.4, 180.0, 14.0)):
        k.at(x - 0.42, y, z + h, 0, -90).tube([(1.5, 0), (1.5, 0.02)], "void", "z", 10)
    return [flat(ob, "sheet"), k.make("bits_shieldtabs", m["bits"])]


# --- transformer -------------------------------------------------------------------------------------------


def transformer(m, uv, rects):
    x0, x1, y0, y1 = lay.TRAFO
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    k = Kit(uv, rects)
    z0, z1 = 9.0, 46.0
    k.at(cx, cy, z0).box(x1 - x0, y1 - y0, z1 - z0, "lamedge")
    for s in (-1, 1):  # the plates' edges show on both long sides
        k.quad(
            [
                (s * (x1 - x0 + 0.1) / 2, s * -(y1 - y0) / 2, 0),
                (s * (x1 - x0 + 0.1) / 2, s * (y1 - y0) / 2, 0),
                (s * (x1 - x0 + 0.1) / 2, s * (y1 - y0) / 2, z1 - z0),
                (s * (x1 - x0 + 0.1) / 2, s * -(y1 - y0) / 2, z1 - z0),
            ],
            "laminations",
        )
    k.box(x1 - x0 + 1.6, y1 - y0 - 16, 1.2, "lamination", z=z1 - z0)  # steel strap over the core
    for s in (-1, 1):
        k.box(x1 - x0 + 1.4, 1.2, z1 - z0 - 8, "lamination", y=s * ((y1 - y0) / 2 + 0.4), z=6)
        for q in (-1, 1):
            k.box(5.6, 5.0, 0.7, "brass", q * 6.4, s * ((y1 - y0) / 2 - 5.0), z1 - z0 + 1.2)
    # winding form: one flange on each side, terminals on the right one
    for a, b in ((x0 - 6.8, x0 + 0.1), (x1 - 0.1, x1 + 6.0)):
        k.at((a + b) / 2, cy, 15).box(b - a, 38, 27, "tape")
        k.box(b - a, 41, 1.6, "bobbin", z=-1.6)
        k.box(b - a, 41, 1.6, "bobbin", z=27)
    k.at(x1 + 12.4, cy, 40.4).box(17.4, 41, 1.8, "bobbin", z=1.6)
    k.box(1.6, 41, 7, "bobbin", 8.0, 0, -5.4)
    for i in range(6):
        k.at(x1 + 16.6, cy + (i - 2.5) * 6.6, 43.8).tube([(1.4, 0), (1.4, 0.9), (0.6, 2.4)], "tin", "z", 8)
    for i in range(11):
        k.at(x1 + 6.6, cy + (i - 5) * 3.2, 43.8).box(3.4, 1.2, 0.7, "bobbindark")
    # feet with star washers
    for i, (x, y) in enumerate(lay.EARS):
        s = 1 if i == 0 else -1
        e = y1 if s > 0 else y0
        k.at(x, (y + s * 6.5 + e) / 2, 19.4).box(15, abs(y + s * 6.5 - e), 1.4, "lamination")
        k.at(x, y, 20.8).tube([(3.0, 0), (3.0, 0.7)], "brass", "z", 16)
        for j in range(12):
            a = math.tau * j / 12
            k.at(x + 4.0 * math.cos(a), y + 4.0 * math.sin(a), 20.8, math.degrees(a)).box(2.6, 1.2, 0.6, "brass")
        k.at(x, y, 21.5).tube([(2.6, 0), (2.6, 1.2), (1.6, 1.9)], "brass", "z", 12)
        k.box(3.0, 0.5, 0.05, "black", z=1.9)
        k.at(x, y, 0).tube([(1.5, 11), (1.5, 19.4)], "steel", "z", 8)
    return [k.make("bits_trafo", m["bits"])]


# --- keyboard -------------------------------------------------------------------------------------------------


def ribbon(k, a, b):
    """Printed film between two edges (lists of points), with its dark tracks, seen from both sides."""

    def quad(p, col, d, back=False):
        n = k.at()._add([tuple(c + e for c, e in zip(q, d, strict=True)) for q in p])
        k.poly([n + 3, n + 2, n + 1, n] if back else [n, n + 1, n + 2, n + 3], col)

    mix = lambda p, q, t: tuple(c + (d - c) * t for c, d in zip(p, q, strict=True))  # noqa: E731
    for i in range(len(a) - 1):
        off = (0.1, 0, 0) if i == len(a) - 2 else (0, 0, -0.1)  # the outer side, away from the plate
        face = [a[i], a[i + 1], b[i + 1], b[i]]
        quad(face, "keyfilm", off, True)
        quad(face, "keyfilm", (0, 0, 0), False)
        for j in range(14):
            t = 0.07 + j * 0.066
            u = t + 0.03
            line = [mix(a[i], b[i], t), mix(a[i + 1], b[i + 1], t), mix(a[i + 1], b[i + 1], u), mix(a[i], b[i], u)]
            quad(line, "keyplate", tuple(1.5 * c for c in off), True)


def keyboard_base(m, uv, flat):
    """Black frame on the slope of the deck with a switch under every key, closed from below by a steel plate on 18 screws and three
    rubber pegs; the switch film between them ends in two tails that reach the sockets on the board."""
    c = math.cos(math.radians(TILT))
    lo = lambda y: deck_z(y) - 8.6 / c  # noqa: E731
    a, b = -52.4, 79.0
    plate = geo.prism(
        "bits_plate", [(a, lo(a) - 1.4), (b, lo(b) - 1.4), (b, lo(b)), (a, lo(a))], "x", -186, 186, m["bits"]
    )
    steel = geo.prism(
        "bits_rearplate",
        [
            (a, lo(a) - 2.0),
            (b + 0.6, lo(b) - 2.0),
            (b + 0.6, lo(b) + 1.2),
            (b, lo(b) + 1.2),
            (b, lo(b) - 1.45),
            (a, lo(a) - 1.45),
        ],
        "x",
        -185.6,
        185.6,
        m["bits"],
    )
    for o in (plate, steel):  # corner cut for the post of the drive's frame
        geo.cut(o, [geo.box("t", (20, 20, 60), (190, 82, 0), None, 0)], m["bits"])
    k = Kit(uv)
    for keys in (prints.keys(), prints.fkeys()):
        for _, _, x, y, w, h, _ in keys:
            px, py = x + w / 2, -(y + h / 2)
            k.at(0, 0, 27.0, 0, 0, TILT)
            k.box(13.4 if w > 14 else 9.6, 13.4 if h > 14 else 9.6, 3.2, "black", px, py, -8.55, taper=0.6)
            k.box(5.2, 5.2, 2.6, "white", px, py, -5.4)
    for x in (-141, 15, 172):  # tabs of the rear plate, for the three screws that hold the keyboard
        k.at(x, 81.4, lo(79) - 0.9).box(9.0, 6.6, 1.0, "zinc")
        k.at(x, 82.4, lo(79) + 0.1).screw(2.2, 0, 1.4)
    for i, (u, v) in enumerate(lay.KEY_PLUGS):
        # films: over the plate's right edge, folded back under it, slanting to the rear and down into their sockets
        x, y, gap = lay.X(u), lay.Y(v), 2.5 + 0.45 * i
        rear = [(186.3, 1.0), (178.0, 26.0), (x, y + 22.5)]
        front = [(186.3, -44.0), (170.0, -22.0), (x, y - 22.5)]
        rows = [[(p, q, lo(q) - gap) for p, q in e] + [(*e[-1], lay.ZB + 6.7)] for e in (rear, front)]
        ribbon(k, *rows)
    k.at(186.35, -21.5, lo(-21.5) - 1.0, 0, 0, TILT).box(0.4, 45, 2.0, "keyfilm", z=-1.6)
    for x, y in ((-164, -7), (-8, -9), (109, -12)):  # rubber pegs that rest on the board
        k.at(x, y, lo(y) - 2.0, 0, 180).tube([(2.6, 0), (2.6, 3.4), (1.9, 4.2)], "black", "z", 12)
    k.at(-142, 13, lo(13) - 2.05, 0, 180, -TILT).box(24, 20, 0.6, "yellowfoam")
    for x, y in lay.KEY_SCREWS:
        k.at(x, y, lo(y) - 2.0, 0, 180, -TILT).screw(2.3, 0, 0.4 if x == 164 else 1.1)  # the film lies over one of them
    return [flat(plate, "keyplate"), flat(steel, "sheet"), k.make("bits_keybase", m["bits"])]


# --- batteries ---------------------------------------------------------------------------------------------------


def batteries(m, uv, rects):
    """Two cells of size AAA in line; plain sleeves without a maker's name (the maker is not known)."""
    x, z, a, b = lay.CELLS
    k = Kit(uv, rects)
    ln = (b - a) / 2
    for i in (0, 1):
        k.at(x, a + i * ln, z, 90)
        k.tube(
            [
                (4.6, 0.1, "cellend"),
                (5.1, 0.5),
                (5.1, ln - 1.8),
                (4.4, ln - 1.3, "cellend"),
                (1.9, ln - 1.2, "cellend"),
                (1.8, ln - 0.1, "cellend"),
            ],
            "cell",
            "x",
            20,
            "cellwrap",
        )
    return [k.make("bits_cells", m["bits"])]
