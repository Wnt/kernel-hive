"""Everything but the boards inside the Archimedes 310: inner sheet, power supply, fan, drive, battery, speaker, plugs.

Case frame of arc310_unit.py. Sizes were solved from an oblique photo of the closed model's own machine (+-4 mm) and from
sister machines; what is estimated is listed in arc310.sources.md, "Inside".
"""

import math

import geo
from machines import arc310_layout as lay
from machines.arc310_board import Kit


def slab(name, pts, axis, a, b, mat, holes=()):
    ob = geo.prism(name, pts, axis, a, b, mat)
    if holes:
        geo.cut(ob, [geo.prism("h", h, axis, a - 3, b + 3, None) for h in holes])
    return ob


def lining(m, arts):
    """Bright steel tray in the pan: floor, two side walls with their steps, pillars for the board."""
    k = m["sheet"]
    out = [geo.box("floor", (346.0, 339.6, 0.5), (0, 222.2, 1.22), k, 0)]
    right = [
        (52.4, 1.3),
        (392, 1.3),
        (392, 32),
        (275, 32),
        (275, 60),
        (172, 60),
        (172, 86),
        (164, 92),
        (98, 92),
        (98, 62),
        (75.5, 62),
        (75.5, 22),
        (52.4, 22),
    ]
    out.append(slab("wall", right, "x", 173.0, 174.2, m["wall"], [geo.rrect(56, 34, 2, 3, 133, 66)]))
    x0, _, fy, fz, side = lay.FAN
    left = [
        (52.4, 1.3),
        (392, 1.3),
        (392, 32),
        (159, 32),
        (159, 82),
        (152, 92),
        (80, 92),
        (75.5, 86),
        (75.5, 22),
        (52.4, 22),
    ]
    out.append(slab("wall", left, "x", -174.2, x0, m["wall"], [geo.rrect(74, 74, 36.9, 10, fy, fz)]))
    out.append(geo.box("shelf", (13.0, 15.0, 1.2), (166.6, 219.5, 60.7), m["wall"], 0))
    q = Kit(arts)
    for p in lay.HOLES:
        x, y = lay.mm(*p)
        q.at(x, y).tube([(3.4, 1.7), (3.4, 10.9), (1.6, 11.0)], "nylon", "z", 10)
    for x, y, r in (
        (8, 79.8, 1.7),
        (170, 79.4, 1.7),
        (-162, 177.6, 1.7),
        (-90, 177.6, 1.7),
        (170, 231.8, 1.7),
        (-74, 251.6, 1.7),
        (-163.5, 377, 1.7),
    ):
        q.at().spot(r, x, y, -0.06, "hole", 10, "z", -1)
        q.spot(r, x, y, 1.78, "hole", 10)
    for y, z in ((82.4, 55.4),):
        for s in (-1, 1):
            q.spot(1.7, s * 174.3, y, z, "hole", 10, "x", s)
            q.spot(1.7, s * 172.9, y, z, "hole", 10, "x", -s)
    return [*out, q.make("bits_lining", m["inside"])]


def base_screws(m, arts):
    q = Kit(arts)
    for x, y in (
        (8, 79.8),
        (170, 79.4),
        (-162, 177.6),
        (-90, 177.6),
        (170, 231.8),
        (-74, 251.6),
        (-163.5, 377),
        (20.7, 397.5),
    ):
        q.at(x, y).tube([(1.4, 0.31), (1.4, 6.4), (0.6, 7.2)], "solder", "z", 8)
    return [q.make("bits_bscrews", m["inside"])]


def brackets(m):
    """Two steel angles inside the rear moulding that take the screws of the plates."""
    out = []
    for x0, x1, leg in ((-85.0, -76.0, -85.0), (163.4, 170.4, 169.2)):
        out.append(geo.box("angle", (x1 - x0, 1.3, 78.0), ((x0 + x1) / 2, 402.4, 9.4), m["sheet"], 0))
        out.append(geo.box("angle", (1.2, 22.0, 78.0), (leg + 0.6, 390.9, 9.4), m["sheet"], 0))
    return out


# --- power supply ----------------------------------------------------------------------------------------------------------------


def supply(m, arts):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    s, xm, ym = m["sheet"], (x0 + x1) / 2, (y0 + y1) / 2
    out = [geo.box("psubox", (x1 - x0 - 1.6, y1 - y0, z1 - z0 - 0.8), (xm, ym, z0), s, 0.6, 1)]
    # the cover is a sheet folded over the top, 26 mm down both sides
    prof = [
        (x0, 34),
        (x0 + 0.8, 34),
        (x0 + 0.8, z1 - 0.8),
        (x1 - 0.8, z1 - 0.8),
        (x1 - 0.8, 34),
        (x1, 34),
        (x1, z1 - 0.8),
        (x1 - 0.8, z1),
        (x0 + 0.8, z1),
        (x0, z1 - 0.8),
    ]
    out.append(geo.prism("psulid", prof, "y", y0 - 0.3, y1 + 0.1, s))
    out.append(geo.box("psuneck", (69.0, 7.4, 63.0), (-130.8, 396.3, 18.0), s, 0))
    lug = geo.prism(
        "psulug", [(x1 - 1, 210), (-79, 210), (-73, 215), (-73, 224), (-79, 229), (x1 - 1, 229)], "z", 60.6, 61.8, s
    )
    geo.cut(lug, [geo.prism("h", geo.rrect(4, 4, 1.99, 3, -78.4, 219.5), "z", 59, 64, None)])
    out.append(lug)
    k = Kit(arts)
    for a, b, p, r in lay.PSU_LID:
        rows = round((b - a) / (p * 0.866))
        cols = int((x1 - x0 - 9) / p)
        for i in range(rows + 1):
            for j in range(cols + (0 if i % 2 else 1)):
                x = xm + (j - cols / 2 + (0.5 if i % 2 else 0)) * p
                k.at().spot(r, x, a + (b - a) * i / rows, z1 + 0.05, "hole", 10 if r > 2 else 6)
    for i in range(5):  # slots in the front and in the inner side, near the fan
        for j in range(12):
            k.box(12.0, 0.1, 1.6, "hole", x0 + 9.5 + 15.0 * i, y0 - 0.3, 18 + 4.6 * j)
    k.at(xm - 3.0, 316.0).label("caution", 66.0, 44.0, z=z1 + 0.09)
    for x in (-151.0, -120.0):
        k.at(x, 221.0).screw(2.8, z1, 1.4)
    gx, gy, gz = lay.GROMMET
    k.at(0, gy, gz).tube([(8.6, x1 - 0.2), (8.6, x1 + 2.0), (7.0, x1 + 2.6)], "grommet", "x", 16)
    return [*out, k.make("bits_psu", m["inside"])]


# --- fan, battery, speaker -------------------------------------------------------------------------------------------------------


def fan(m, arts):
    """80 mm fan on the left wall, blowing across the supply; a steel cross holds it."""
    x0, x1, y, z, side = lay.FAN
    h = side / 2
    ring = geo.rrect(side, side, 4, 3, y, z)
    body = geo.prism("fanbody", ring, "x", x0 + 0.05, x1 - 1.4, m["black"])
    geo.cut(body, [geo.cylinder("h", 37.4, x0 - 3, x1 + 3, "x", None, (y, z), 32)])
    k = Kit(arts)
    k.at(0, y, z).tube([(15.0, x0 + 3), (15.0, x1 - 5), (13.6, x1 - 4)], "fan", "x", 20)
    for i in range(4):  # struts on the wall side
        k.at(0, y, z, rx=45 + 90 * i).box(2.6, 24.0, 2.4, "fan", x=x0 + 4, y=26, z=-1.2, floor=True)
    for i in range(7):
        a = 360 / 7 * i
        k.at(0, y, z, rx=a)
        n = k._add([(x0 + 9, -6, 13.0), (x1 - 6, 6, 13.0), (x1 - 6.5, 15, 34.5), (x0 + 9, -9, 35.6)])
        k.poly([n, n + 1, n + 2, n + 3], "blade")
        n = k._add([(x0 + 8, -6, 13.0), (x1 - 7, 6, 13.0), (x1 - 7.5, 15, 34.5), (x0 + 8, -9, 35.6)])
        k.poly([n + 3, n + 2, n + 1, n], "blade")
    e = h - 4.4
    for a in (-1, 1):  # clamp: square frame, a cross, four nuts
        k.at().box(1.2, side - 2, 3.0, "zinc", x1 - 0.7, y, z + a * (h - 2.6) - 1.5, floor=True)
        k.box(1.2, 3.0, side - 2, "zinc", x1 - 0.7, y + a * (h - 2.6), z - h + 1, floor=True)
        for b in (-1, 1):
            k.at(x1 - 0.1, y + a * e, z + b * e, ry=90).tube(
                [(3.6, 0), (3.6, 2.4), (1.6, 2.5), (1.6, 4.2)], "solder", "z", 6
            )
    k.at().box(1.2, 2.2, side - 6, "zinc", x1 - 0.7, y, z - h + 3, floor=True)
    k.box(1.2, side - 6, 2.2, "zinc", x1 - 0.7, y, z - 1.1, floor=True)
    k.box(1.3, 22, 22, "zinc", x1 - 0.7, y, z - 11, floor=True)
    return [body, k.make("bits_fan", m["inside"])]


def battery(m, arts):
    """Black holder with two AA cells, riveted to the floor."""
    x0, x1, y0, y1 = lay.BATTERY
    w, xm, ym = x1 - x0, (x0 + x1) / 2, (y0 + y1) / 2
    k = Kit(arts)
    k.at(xm, ym, 1.8).box(w, y1 - y0, 2.0, "black", floor=True)
    for s in (-1, 1):
        k.box(w, 2.2, 12.6, "black", y=s * (y1 - y0 - 2.2) / 2)
        k.box(1.8, y1 - y0, 7.0, "black", x=s * (w - 1.8) / 2)
        c = s * 7.6
        k.at(xm + c, ym, 9.6, rz=90 * s)
        k.tube([(6.4, -25.2), (7.1, -24.8), (7.1, 24.4), (6.2, 24.9), (2.6, 25.0), (2.6, 26.4)], "tin", "x", 16)
        k.tube([(7.15, -24.6), (7.15, 24.2)], "cell", "x", 16, "cell")
        k.at(xm, ym, 1.8)
    k.box(1.6, 40.0, 5.0, "black")
    return [k.make("bits_battery", m["inside"])]


SPOT = (-100.0, 38.2, 62.0)  # middle of the loudspeaker's rim, right over the seven slots in the foot of the moulding


def speaker(m, arts):
    """50 mm loudspeaker upright against the front wall, as the service manual draws it from behind; two clips hold it."""
    x, y, z = SPOT
    k = Kit(arts).at(x, y, z)
    k.tube([(25.0, 0.0), (25.0, 1.2), (22.6, 1.6), (11.5, 8.6), (11.5, 8.8)], "zinc", "y", 28)
    k.tube([(12.4, 8.4), (12.4, 14.6), (11.6, 15.2)], "magnet", "y", 20)
    k.spot(22.0, 0, -0.05, 0, "cone", 24, "y", -1)
    for a in range(4):  # openings of the basket
        q = math.radians(45 + 90 * a)
        k.at(x + 17.2 * math.cos(q), y + 5.2, z + 17.2 * math.sin(q), ry=-math.degrees(q)).box(
            5.0, 0.8, 9.0, "hole", floor=True, z=-4.5
        )
    for s in (-1, 1):
        k.at(x + s * 25.6, y, z).box(6.0, 3.4, 8.0, "nylon", y=0.6, z=-4.0, floor=True)
        k.at(x + s * 3.0, y + 5.6, z + 18.0).box(2.4, 3.6, 0.6, "tin", floor=True)
    k.at(*LAMP).spot(2.2, 0, 0.06, 0, "hole", 12, "y", 1)  # the lamp's wires come through here
    return [k.make("bits_speaker", m["inside"])]


LAMP = (-70.9, 37.0, 80.0)

# --- disk drive ------------------------------------------------------------------------------------------------------------------


def saddle(m, arts):
    """Painted bridge over the memory chips that carries the drive."""
    x0, x1, y0, y1, z = lay.SADDLE
    p = m["paint"]
    prof = [
        (x0, 1.8),
        (x0 + 1.2, 1.8),
        (x0 + 1.2, z - 1.2),
        (x1 - 1.2, z - 1.2),
        (x1 - 1.2, 1.8),
        (x1, 1.8),
        (x1, z - 0.8),
        (x1 - 0.8, z),
        (x0 + 0.8, z),
        (x0, z - 0.8),
    ]
    ob = geo.prism("saddle", prof, "y", y0, y1, p)
    lip = geo.box("saddle", (x1 - x0 - 3, 1.2, 7.0), ((x0 + x1) / 2, y1 - 0.6, z - 8.0), p, 0)
    k = Kit(arts)
    k.at(-34, 104, z, rz=14).label("pass", 34, 7.6, z=0.08)
    for x, y in ((-72, 84), (30, 104)):
        k.at().spot(1.8, x, y, z + 0.06, "hole", 10)
    return [ob, lip, k.make("bits_saddle", m["inside"])]


def drive(m, arts, eject):
    """3.5 inch drive, 1 MB: frame, circuit board under it, sheet lid, two side plates that stand on the saddle."""
    x0, x1, y0, y1, z0, z1 = lay.DRIVE
    s, xm = m["sheet"], (x0 + x1) / 2
    w = x1 - x0
    out = [
        geo.box(
            "dframe", (w, 32.0, 23.8), (xm, y0 + 16.6, z0 + 0.4), m["shade"], 0.6, 1
        ),  # nose, goes through the moulding
        geo.box("dframe", (w - 1.0, y1 - 47.6, 24.0), (xm, (47.6 + y1) / 2, z0 + 3.4), s, 0),
        geo.box("dlid", (w + 0.6, y1 - 47.0, 1.0), (xm, (47.2 + y1) / 2, z1 - 1.0), s, 0),
    ]
    a, b = 74.5, 168.0  # side plates: low in front, a step up to the rear, a sloping end
    for sx in (-1, 1):
        x = xm + sx * (w / 2 + 1.6)
        prof = [(a, 57.2), (b - 3, 57.2), (b, 62), (b, 90), (b - 8, 93), (112, 93), (108, 86), (a, 84)]
        out.append(slab("dside", prof, "x", x - 0.6, x + 0.6, s))
        out.append(geo.box("dside", (9.0, 14.0, 1.2), (x + sx * 4.8, 84, 57.2), s, 0))
    k = Kit(arts)
    k.at(xm, (50 + y1) / 2, z1 + 0.05).label("drive_top", w - 1.0, y1 - 51.0)
    k.at(xm, 105, z0 + 1.0).box(w - 3, y1 - 58.0, 1.6, "drivepcb", floor=True)
    for i, (x, y, a, b) in enumerate(
        ((-26, 14, 13, 13), (6, 20, 16, 7), (24, -14, 9, 15), (-20, -20, 7, 16), (4, -26, 12, 6), (32, 28, 8, 8))
    ):
        k.box(a, b, 2.2, "chip" if i < 4 else "resistor", x, y, -2.2, floor=True)
    # face: disk slot, its flap and the rod of the button
    out.append(geo.box("dframe", (92.0, 1.0, 6.0), (xm - 4, y0 + 0.4, 73.2), m["shade"], 0))
    for z in (74.2, 77.8):
        k.at(xm - 4, y0 - 0.1, 0).box(88.0, 0.3, 0.4, "fan", z=z)
    k.at().box(12.0, 8.0, 4.0, "nylon", x=132.8, y=13.2, z=59.6, floor=True)
    for x, y in ((xm - w / 2 - 6.4, 84), (xm + w / 2 + 6.4, 84)):
        k.at(x, y).screw(2.6, 58.4, 1.6)
    # rear end: data and power connectors
    k.at(68.2, y1 + 1.0, 62.0).box(46.0, 5.0, 8.4, "black")
    k.at(128.0, y1 + 1.0, 62.0).box(14.0, 6.0, 7.0, "nylon")
    return [*out, *eject, k.make("bits_drive", m["inside"])]


HANG = (166.0, 66.2)  # y, z where the ribbon leaves the drive


def ribbon(m, arts):
    """Flat cable of 34 wires with its two pressed-on plugs."""
    k = Kit(arts)
    x, y = lay.mm(*lay.SK11)
    k.at(x, y).box(45.0, 5.8, 13.0, "black", z=15.0, floor=True)
    k.box(45.6, 6.4, 3.0, "black", z=28.2, floor=True)
    k.at(x, HANG[0] + 1.6).box(43.0, 7.0, 6.6, "black", z=HANG[1] - 3.4, floor=True)
    r = 34 * 1.27 / 2
    path = [
        (y, 31.0),
        (y + 1.0, 44.0),
        (y + 1.6, 55.0),
        (y + 0.6, 63.0),
        (y - 3.4, 69.4),
        (y - 9.4, 72.2),
        (y - 15.4, 71.2),
        (y - 19.6, 68.0),
        (HANG[0] + 4.8, HANG[1]),
    ]
    for off, sign in ((0.0, 1), (0.9, -1)):
        side = []
        for i, (a, b) in enumerate(path):
            p, q = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
            dy, dz = q[0] - p[0], q[1] - p[1]
            ln = math.hypot(dy, dz)
            side.append((a - dz / ln * off, b + dy / ln * off))
        for (a, b), (c, d) in zip(side, side[1:], strict=False):
            f = [(x - r, a, b), (x + r, a, b), (x + r, c, d), (x - r, c, d)]
            k.at().quad(f if sign > 0 else [f[1], f[0], f[3], f[2]], "ribbon")
    return [k.make("bits_ribbon", m["inside"])]


# --- plugs at the ends of the loose leads ----------------------------------------------------------------------------------------


def tag(k, x, y, z, rz=0, col="faston"):
    k.at(x, y, z, rz).box(8.0, 3.8, 12.0, col, taper=0.8, floor=True)
    k.box(3.6, 3.4, 5.0, col, z=12.0, taper=0.4)


def tags_board(m, arts):
    k = Kit(arts)
    for px, py, *_, n in lay.TAGS:
        tag(k, *lay.mm(px, py), lay.BZ + 1.6, 90 if n == "PL8" else 0)
    return [k.make("bits_tags", m["inside"])]


def tags_backplane(m, arts):
    """Three sleeves pushed on the blades from the front."""
    k = Kit(arts)
    y = lay.BP[2]
    for x, z, *_ in lay.BP_TAGS:
        k.at(x, y - 2.0, z).box(9.0, 11.0, 4.4, "faston", y=-6.4, z=-2.2, floor=True)
        k.box(3.6, 4.0, 3.4, "faston", y=-13.6, z=-1.7, floor=True)
    return [k.make("bits_tags2", m["inside"])]


DRIVE_LEAD = (("wyellow", "#d8a81c"), ("wblack", "#1c1c1e"), ("wblack", "#1c1c1e"), ("wred", "#b8241c"))
BEND = (112.0, 200.6, 57.0, 1.9)  # where the bent ends of the drive's lead pass into the loose wires, and their spacing


def plug_drive(m, arts):
    """Plug with the first bend of its wires: they turn to the left between the ribbon and the steel bar."""
    k = Kit(arts)
    k.at(128.0, 171.0, 62.0).box(17.0, 13.0, 7.4, "nylon", taper=0.4, floor=True)
    for i, (c, _) in enumerate(DRIVE_LEAD):
        x, y = 128.0 + 2.54 * (i - 1.5), BEND[1] + BEND[3] * (i - 1.5)
        way = [(x, 177.0, 65.7), (x, y - 8, 65.4), (x - 1.6, y - 3.4, 64.6), (x - 5, y - 0.6, 62.6), (x - 9, y, 60.2)]
        k.at().wire([*way, (BEND[0], y, BEND[2])], 0.9, c, 6)
    return [k.make("bits_plugd", m["inside"])]


def small_plug(m, arts, at, n, col):
    k = Kit(arts)
    k.on(at).box(4.6, n * 2.5 + 0.4, 9.0, col, x=-0.4, z=3.6, taper=0.3, floor=True)
    return [k.make("bits_plug", m["inside"])]
