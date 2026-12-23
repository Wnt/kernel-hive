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
    """Bent steel sheet that carries the drive over the main board: open in the middle, three feet."""
    x0, x1, y0, y1, z0, _ = lay.DRIVE
    a, b, c = lay.FRAME_FEET
    top = z0 - 0.5
    pts = [
        (38.2, 85.6),
        (50, 85.6),
        (50, 95.6),
        (181, 95.6),
        (181, 74),
        (194, 74),
        (194, 95.6),
        (197.5, 95.6),
        (197.5, 193.4),
        (14.5, 193.4),
        (14.5, 182.6),
        (56, 182.6),
        (56, 106),
        (38.2, 95.0),
    ]
    plate = geo.prism("bits_sheet", pts, "z", top - 1.0, top, m["bits"])
    geo.cut(plate, [geo.prism("t", geo.rrect(100, 68, 5, 4, 131, 142), "z", 20, 40, None)], m["bits"])
    geo.cut(plate, [geo.cylinder("t", 1.8, 20, 40, "z", None, q[:2], 12) for q in (b, c)], m["bits"])
    k = Kit(uv)
    k.at(132, y1 + 1.0, top - 0.5).box(128, 1.0, 7.0, "zinc")  # upright rear edge
    k.at(56.5, 140, top - 5.0).box(1.0, 60, 4.6, "zinc")
    k.at(38.7, 90.3, a[2] + 0.1).box(
        1.0, 9.4, top - a[2] - 0.6, "zinc"
    )  # leg down to the star of bare copper on the board
    k.at(43.5, 90.0, a[2] + 0.05).box(9.6, 9.4, 0.9, "zinc")
    for x, y, z in ((a[0], a[1], a[2] + 0.95), (b[0], b[1], top), (c[0], c[1], top)):
        k.at(x, y, z).screw(2.6, 0, 1.6)
    k.at(b[0], b[1], 0).tube([(1.4, top - 7), (1.4, top - 0.4)], "steel", "z", 8)
    k.at(c[0], c[1], 0).tube([(1.4, top - 7), (1.4, top - 0.4)], "steel", "z", 8)
    return [flat(plate, "zinc"), k.make("bits_frame", m["bits"])]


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


def keyboard_base(m, uv, flat):
    """Thin plate on the slope of the deck, a switch under every key, two film tails that reach the sockets on the board."""
    c = math.cos(math.radians(TILT))
    lo = lambda y: deck_z(y) - 8.6 / c  # noqa: E731
    a, b = -52.4, 79.0
    plate = geo.prism(
        "bits_plate", [(a, lo(a) - 2.0), (b, lo(b) - 2.0), (b, lo(b)), (a, lo(a))], "x", -186, 186, m["bits"]
    )
    geo.cut(
        plate, [geo.box("t", (20, 20, 60), (190, 82, 0), None, 0)], m["bits"]
    )  # corner cut for the post of the drive's frame
    k = Kit(uv)
    for keys in (prints.keys(), prints.fkeys()):
        for _, _, x, y, w, h, _ in keys:
            px, py = x + w / 2, -(y + h / 2)
            k.at(0, 0, 27.0, 0, 0, TILT)
            k.box(13.4 if w > 14 else 9.6, 13.4 if h > 14 else 9.6, 3.2, "black", px, py, -8.55, taper=0.6)
            k.box(5.2, 5.2, 2.6, "white", px, py, -5.4)
    for x in (-141, 15, 54):  # steel tabs at the rear edge
        k.at(x, 81.4, lo(79) - 0.9).box(9.0, 6.6, 1.0, "zinc")
        k.tube([(1.5, 1.0), (1.5, 1.03)], "void", "z", 10)
    for u, v in lay.KEY_PLUGS:
        x, y = lay.X(u), lay.Y(v)
        for s in (-1.8, 1.8):  # films, 45 mm wide
            z = lay.ZB + 6.7
            n = k.at()._add(
                [
                    (x + s, y - 22.5, z),
                    (x + s, y + 22.5, z),
                    (x + s, y + 22.5, lo(y + 22.5) - 1.9),
                    (x + s, y - 22.5, lo(y - 22.5) - 1.9),
                ]
            )
            k.poly([n, n + 1, n + 2, n + 3], "flat")
            k.poly([n + 3, n + 2, n + 1, n], "flat")
    # stiffening ribs and rivets on the lower side, plain because no picture shows it
    for x in (-150, -90, -30, 30, 90):
        n = k._add(
            [
                (x - 2, -44, lo(-44) - 2.02),
                (x + 2, -44, lo(-44) - 2.02),
                (x + 2, 70, lo(70) - 2.02),
                (x - 2, 70, lo(70) - 2.02),
            ]
        )
        k.poly([n + 3, n + 2, n + 1, n], "grey")
    return [flat(plate, "keyplate"), k.make("bits_keybase", m["bits"])]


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
