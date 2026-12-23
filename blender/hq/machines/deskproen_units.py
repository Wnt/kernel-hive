"""Sheet metal, drives, power supply and cables inside the Deskpro EN SFF, in the unit frame of deskproen_case.py (x 0 in the
middle, y 0 at the front, z 0 under the pan). Measured in frames of three opened machines: deskproen.sources.md, "Inside".
"""

import math

import geo

from machines import deskproen_layout as lay
from machines.deskproen_boards import Kit, spot
from machines.deskproen_case import H
from machines.gateway_units import slot_hole

HDD = (-76.9, 24.5, 61.0)  # middle x, front, lower face
CD = (61.1, 19.6, 45.8)
FD = (81.5, 26.0, 17.8)
HINGE = (0, 24, 21.5)  # front lower edge, on which the drive cage turns
TOP = 87.0  # upper edge of the drive cage
PSU = [(-12.6, 291.6), (67.4, 255), (67.4, 227), (154, 227), (154, 367.4), (-12.6, 367.4)]
FAN = (
    (22.0, 0.9093, -0.4161),
    (275.8, -0.4161, -0.9093),
)  # middle of the slanting face: x and y of place, direction, normal


def window(axis, a0, a1, b0, b1, lo, hi, r=0.8):
    return geo.prism("s", geo.rrect(a1 - a0, b1 - b0, r, 2, (a0 + a1) / 2, (b0 + b1) / 2), axis, lo, hi, None)


def chassis(m, arts):
    """Walls that the hood covers: bare zinc sheet, a front wall with rows of air windows, two side walls."""
    z = m["bare"]
    left = geo.box("wall", (1.0, 326, 85), (-152.4, 187, 1.2), z, 0)
    cuts = [window("x", 38, 58, 40, 72, -160, -145), window("x", 158, 186, 74, 90, -160, -145)]
    cuts += [slot_hole("x", y, q, 2.0, -160, -145) for y, q in ((30, 78), (80, 78), (140, 78), (210, 78))]
    geo.cut(left, cuts, z)
    out = [left]
    for y in (245, 300):  # pressed pyramids, hollow from the other side
        lp = [
            [geo.Vector((x, y + a * r, 48 + b * r)) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            for r, x in ((15, -151.9), (6, -149.4))
        ]
        out.append(geo.loft("press", lp, z, False, True))
    pts = [(22, 1.2), (226.5, 1.2), (226.5, 80), (217, 84.6), (22, 84.6)]
    right = geo.prism("wall", pts, "x", 151.6, 152.6, z)
    ring = [
        slot_hole("x", 124 + 21 * math.cos(math.pi * i / 6), 47 + 21 * math.sin(math.pi * i / 6), 2.9, 145, 160)
        for i in range(12)
    ]
    geo.cut(right, [window("x", 45, 66, 26, 74, 145, 160), slot_hole("x", 124, 47, 12.0, 145, 160), *ring], z)
    geo.cut(
        right,
        [window("x", 26, 31, q, q + 4, 145, 160, 0.4) for q in (44, 54, 64)]
        + [slot_hole("x", y, q, 1.6, 145, 160) for y, q in ((74, 72), (210, 62))],
        z,
    )
    out.append(right)
    front = geo.prism(
        "front",
        [(-151.9, 1.2), (151.6, 1.2), (151.6, 16.4), (-12, 16.4), (-12, 40), (-20, 57.6), (-151.9, 57.6)],
        "y",
        22.6,
        23.4,
        z,
    )
    cuts = []
    for i in range(5):
        x = -128 + 22.4 * i
        for q, h in ((45.4, 7.4), (30, 12), (14.4, 12)):
            cuts.append(window("y", x, x + 17.4, q, q + h, 15, 30, 2.4))
    cuts += [slot_hole("y", x, 7.1, 4.2, 15, 30) for x in (15.7, 33.2)]
    cuts += [window("y", -84, -63, 2.4, 11.6, 15, 30), *(slot_hole("y", x, 6.6, 2.2, 15, 30) for x in (-101.4, -46.8))]
    cuts += [window("y", x, x + 22, 4, 12.6, 15, 30, 1.2) for x in (52, 84, 116)]
    cuts += [
        geo.box("s", (6, 20, 60), (q * 152, 23, 12), None, 0) for q in (-1, 1)
    ]  # room for the arms of the drive cage
    geo.cut(front, cuts, z)
    out.append(front)
    k = Kit(arts)
    # solenoid that locks the hood, under the power supply
    k.at(123, 335, 1.2).box(17, 24, 15, "zinc", taper=0.3)
    k.at(119, 321, 5).box(9, 5, 8, "brown", floor=True)
    k.at(129, 322.4, 8, 0, 90).tube([(2.6, -4), (2.6, 9)], "steel", "z", 10)
    for x, y in ((-138, 60), (-138, 130), (110, 60), (110, 130), (120, 200), (118, 250)):  # rivets in the bare floor
        k.at(x, y, 1.02).tube([(2.6, 0), (2.2, 0.6)], "steel", "z", 10)
    return [*out, k.make("bits_chassis", m["inside"])]


def hood(m, arts):
    """What the hood carries inside: label, hooks along both edges, dark foam strips."""
    k = Kit(arts)
    k.at(0, 0, 0)
    x, y, z = -15, 165, H - 1.12
    k.quad([(x - 50, y + 62, z), (x + 50, y + 62, z), (x + 50, y - 62, z), (x - 50, y - 62, z)], "hoodlabel")
    out = []
    for s in (-1, 1):
        for y in (96, 206, 318):
            k.at(s * 156.4, y, 13).box(1.0, 17, 14, "zinc", floor=True)
            k.box(1.0, 8, 4.6, "zinc", y=9, z=-3, floor=True)
        for y in (110, 300):
            k.at(s * 156.8, y, 30).box(1.6, 52, 6.0, "foam", floor=True)
    return [*out, k.make("bits_hood", m["inside"])]


def cage(m, arts):
    """Sheet frame that carries all three drives and swings on its front edge."""
    z = m["bare"]
    x0, x1 = -130.4, -24.6
    tray = geo.box("cage", (x1 - x0, 146, 1.0), ((x0 + x1) / 2, 98, 59.4), z, 0)
    geo.cut(
        tray,
        [slot_hole("z", x, y, 3.4, 50, 70) for x in (-118, -36) for y in (46, 128)]
        + [slot_hole("z", -77, 90, 16, 50, 70)],
        z,
    )
    out = [tray]
    wall = geo.box("cage", (1.0, 146, TOP - 59.4), (x0 - 0.6, 98, 59.4), z, 0)
    geo.cut(wall, [slot_hole("x", y, 68, 3.6, -140, -120, 3, False) for y in (52, 92, 134)], z)
    top = geo.box("cage", (21, 130, 1.0), (-141.2, 84, TOP - 1), z, 0)
    geo.cut(top, [window("z", -134, -130.2, y, y + 9, 80, 95, 0.4) for y in (34, 130)], z)
    out += [wall, top, geo.box("cage", (1.0, 130, 12), (-151.2, 84, TOP - 12.4), z, 0)]
    rail = geo.box("cage", (13.6, 162, 1.0), (-18.6, 106, TOP - 1), z, 0)
    geo.cut(
        rail,
        [window("z", -26, -21, y, y + 13, 80, 95, 0.4) for y in (44, 96)]
        + [window("z", -15.6, -10, y, y + 16, 80, 95, 0.4) for y in (30, 72, 118)],
        z,
    )
    out.append(rail)
    for x, low in ((x1 + 0.4, 58.6), (-12.9, 44.6)):
        side = geo.box("cage", (1.0, 148, TOP - 0.6 - low), (x, 99, low), z, 0)
        geo.cut(side, [slot_hole("x", y, q, 3.2, x - 4, x + 4, 3, False) for y in (52, 92, 134) for q in (65, 76)], z)
        out.append(side)
    shelf = geo.box("cage", (148.6, 146, 0.8), (61.6, 99, 44.6), z, 0)
    geo.cut(shelf, [slot_hole("z", x, y, 4, 40, 50, 5) for x in (8, 112) for y in (50, 150)], z)
    out.append(shelf)
    for x in (FD[0] - 52.0, FD[0] + 51.4):  # bay of the diskette drive below the shelf
        side = geo.box("cage", (0.8, 140, 27), (x, 99, 17.6), z, 0)
        geo.cut(side, [slot_hole("x", y, 28, 3.2, x - 4, x + 4, 3, False) for y in (52, 92, 134)], z)
        out.append(side)
    out.append(geo.box("cage", (1.0, 126, 42), (136.0, 89, 44.4), z, 0))
    rail = geo.box("cage", (13.4, 126, 1.0), (142.6, 89, TOP - 1), z, 0)
    geo.cut(rail, [window("z", 146, 150, y, y + 12, 80, 95, 0.4) for y in (38, 92, 128)], z)
    out += [rail, geo.box("cage", (1.0, 126, 7), (149.0, 89, TOP - 7.4), z, 0)]
    k = Kit(arts)
    k.at(-18.2, 172, TOP + 0.05, 90).label("arrow", 21, 11)
    for x, q in ((-150.6, -1), (149.4, 1)):  # arms down to the hinge at the front, with their pins
        out.append(
            geo.prism(
                "cage", [(19, 30), (21, 17), (27, 17), (40, 44), (40, TOP - 1), (19, TOP - 1)], "x", x - 0.4, x + 0.4, z
            )
        )
        k.at(x, HINGE[1], HINGE[2], 0, 90 * q).tube([(2.6, -1.4), (2.6, 0.9)], "steel", "z", 12)
    return [*out, k.make("bits_cage", m["inside"])]


def plug4(k, x, y, z):
    """White four-way power plug whose leads go to the rear."""
    k.at(x, y, z).box(20.6, 15, 9.6, "white", z=-4.8, floor=True)
    k.box(16, 4, 7.6, "white", y=8.4, z=-3.8, floor=True)
    for i in range(4):
        k.box(2.6, 0.06, 2.6, "shadow", x=(i - 1.5) * 5.08, y=10.44, z=-1.3, floor=True)


def disk(m, arts):
    """Seagate Barracuda ATA III: cast case, label, connectors at the rear with the plug of the flat cable."""
    x, y, z = HDD
    out = [geo.box("disk", (101.6, 146, 24.6), (x, y + 73, z + 0.6), m["dull"], 0.7, 1)]
    k = Kit(arts)
    k.at(x, y + 73, 0).label("disk", 101.0, 145.4, z=z + 25.24)
    k.quad(
        [(50.5, -72.7, z + 0.55), (-50.5, -72.7, z + 0.55), (-50.5, 72.7, z + 0.55), (50.5, 72.7, z + 0.55)], "diskpcb"
    )
    e = y + 146
    k.at(x + 21.9, e + 0.6, z + 2.4).box(56.6, 1.6, 9.0, "wblack", floor=True)
    k.at(x - 40.1, e + 0.6, z + 2.4).box(20.8, 1.6, 9.6, "wblack", floor=True)
    for i in range(4):
        k.at(x - 18.6 + 2.54 * i, e + 1.6, z + 5).box(0.64, 3, 0.64, "gilt", floor=True)
        k.box(0.64, 3, 0.64, "gilt", z=2.54, floor=True)
    k.at(x + 21.9, e + 6.4, z + 2.8).box(55, 10.4, 6.2, "wblack", floor=True)
    for s in (-1, 1):
        for q in (30, 72, 114):
            k.at(x + s * 50.8, y + q, z + 7, 0, s * 90).tube(
                [(1.8, 0), (1.8, 0.08, "hole"), (1.7, 0.09)], "shadow", "z", 10
            )
    return [*out, k.make("bits_disk", m["inside"])]


def cdrom(m, arts):
    """CD-ROM drive behind its front: painted lid with its pressed marks, black plastic end with the sockets."""
    x, y, z = CD
    out = [geo.box("cdbody", (146, 181, 41.0), (x, y + 90.5, z), m["grey"], 0.6, 1)]
    k = Kit(arts)
    t = z + 41.02
    # pressed into the lid, measured in the frame: groove, split groove, two long pits with a rib, the fine round line
    marks = [
        (0, 22.4, 3.2, 60, 0.8),
        (-33.7, 7.5, 3.2, 25, 0.8),
        (37, 7.5, 3.2, 24.4, 0.8),
        (-48.5, 69, 8.6, 6.7, 2.4),
        (48.5, 69, 8.6, 6.7, 2.4),
    ]
    geo.cut(
        out[0],
        [slot_hole("z", x + a, y + b, r, t - deep, t + 5, half, False) for a, b, r, half, deep in marks],
        m["grey"],
    )
    for s in (-1, 1):
        k.at(x + s * 48.5, y + 69, t - 2.44).box(16, 1.8, 1.4, "lid", taper=0.5)
    k.at(x, y + 69, t).tube([(28.2, -0.1), (28.0, 0.12), (27.6, 0.12), (27.4, -0.1)], "lidline", "z", 48)
    k.at(x + 8.4, y + 126, t).label("cdlabel", 97.6, 76.6, z=0.16)
    k.at(x + 45, y + 42, t).label("spare", 26, 17, z=0.08)
    k.at(x, y + 188, z + 0.6).box(144.6, 14, 39.4, "wblack", floor=True)
    e = y + 195.1
    k.at(43, e, z + 3.6).box(56.6, 1.0, 9.4, "shadow", floor=True)
    k.at(0, e, z + 3.6).box(23, 1.0, 10.4, "white", floor=True)
    k.at(84, e, z + 4).box(9, 1.0, 6, "shadow", floor=True)
    k.at(112, e, z + 4).box(12, 1.0, 6, "wwhite", floor=True)
    k.at(43, e + 1.4, z + 5.2).box(55, 2.6, 6.2, "wblack", floor=True)
    for a in (-60, 60):
        for b in (60, 140):
            k.at(x + a, y + b, z - 0.05).box(7, 7, 0.1, "shadow", z=-0.1, floor=True)
    return [*out, k.make("bits_cd", m["inside"])]


def diskette(m, arts):
    """3.5-inch drive: folded sheet cover, front frame with the slot. The cover ends early at the rear, where the head motor
    stands over the circuit board between the plugs of the flat cable and of the power lead."""
    x, y, z = FD
    out = [geo.box("fdbody", (101.4, 143, 24.6), (x, y + 74.5, z), m["bare"], 0.5, 1)]
    geo.cut(out[0], [geo.box("s", (34.2, 40, 40), (47.7, y + 143.4, z + 4.4), None, 0)], m["bare"])
    k = Kit(arts)
    k.at(47.4, y + 134.6, z + 4.5).box(33.4, 22.4, 1.5, "wgreen", floor=True)
    k.at(54, y + 123.4, z + 14.6).tube([(9.6, 0), (9.6, 6.5), (8.6, 7.2), (8.6, 14.4), (8.0, 15.2)], "slug", "y", 20)
    for i in range(5):
        c, q = math.cos(2 * math.pi * i / 5), math.sin(2 * math.pi * i / 5)
        k.at(54 + 5.4 * c, y + 138.6, z + 14.6 + 5.4 * q).tube([(0.9, 0), (0.9, 0.08)], "shadow", "y", 8)
    for q in (42.6, 65.0):
        k.at(q, y + 123.4, z + 14.6).tube([(2.0, 0), (2.0, 1.2), (1.4, 1.8)], "gilt", "y", 10)
    k.at(x, y + 1.5, z).box(101.0, 3.0, 25, "beige", floor=True)
    k.at(x, y - 0.1, z + 13).box(92, 0.3, 4.6, "shadow", floor=True)
    k.at(x + 35, y - 1.2, z + 3).box(10, 2.6, 5, "beige", floor=True)
    k.at(x, y + 104, z + 24.62).label("fdlabel", 44, 16, z=0.05)
    k.at(x, y + 40, z + 24.6).box(70, 1.2, 0.3, "zinc", taper=0.3)
    e = y + 146
    k.at(90, e + 0.2, z + 4).box(46, 1.4, 8.6, "wblack", floor=True)
    k.at(39.6, e - 5.4, z + 6).box(12, 9.4, 5.6, "white", floor=True)
    k.at(90, e + 4.8, z + 5).box(48, 9.0, 6.2, "wblack", floor=True)
    return [*out, k.make("bits_fd", m["inside"])]


# --- power supply -----------------------------------------------------------------------------


def supply(m, arts):
    p = m["grey"]
    body = geo.prism("psubody", PSU, "z", 24.6, H - 1.8, p, 0.5, 1)
    cuts = [
        geo.box("s", (31, 40, 24), (126, 365, 35.6), None, 0),
        geo.box("s", (15, 12, 9), (127.7, 366, 61.6), None, 0),
    ]
    geo.cut(body, cuts, m["void"])
    k = Kit(arts)
    top = H - 1.74
    k.at(103.6, 302, top, 0).label("sup_top", 68, 116)
    k.at(51, 303, top, 90).label("barcode", 48, 7)
    k.at(154.06, 297, 58, 0, 90, 0)
    k.at().quad([(154.06, 247, 38), (154.06, 347, 38), (154.06, 347, 78), (154.06, 247, 78)], "sup_side")
    k.at(110, 226.8, 34).box(30, 1.2, 13, "wblack", z=-6.5, floor=True)  # grommets of the leads
    k.at(76, 226.8, 72).box(12, 1.2, 10, "wblack", z=-5, floor=True)
    for x, y in ((146, 233), (146, 350), (-4, 350), (60, 351)):
        k.at(x, y, top).tube([(3.0, 0), (3.0, 0.15), (2.4, 0.28)], "steel", "z", 12)
    (cx, ex, nx), (cy, ey, ny) = FAN
    f = Kit(arts, ((cx, cy, 56.6), ((ex, 0, nx), (ey, 0, ny), (0, 1, 0))))
    f.at(0, 0, 0.25).tube([(31, 0), (31, 0.05)], "hole", "z", 28)
    return [body, k.make("bits_psu", m["inside"]), f.make("bits_psuhole", m["inside"])]


def fan(m, arts):
    """80 mm fan on the slanting face: two square flanges with the round barrel between them, screws whose points show in
    the open corners, and a domed guard of chromed wire towards the processor."""
    (cx, ex, nx), (cy, ey, ny) = FAN
    k = Kit(arts, ((cx, cy, 50.2), ((ex, 0, nx), (ey, 0, ny), (0, 1, 0))))
    n, half, r, z0, deep, plate = 32, 39.0, 37.5, 0.6, 24.6, 3.6
    dirs = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
    square = [(half * c / max(abs(c), abs(q)), half * q / max(abs(c), abs(q))) for c, q in dirs]
    k.at()
    skin = [(r, z0), (None, z0), (None, z0 + plate), (38.8, z0 + plate), (38.8, z0 + deep - plate), (None, z0 + deep - plate), (None, z0 + deep), (r, z0 + deep), (r, z0)]  # fmt: skip
    rings = [k._add([(*(square[i] if q is None else (q * dirs[i][0], q * dirs[i][1])), z) for i in range(n)]) for q, z in skin]
    for j, (a, b) in enumerate(zip(rings, rings[1:], strict=False)):
        for i in range(n):
            i2 = (i + 1) % n
            k.poly([a + i, a + i2, b + i2, b + i], "blade" if j == 7 else "fan")
    k.tube([(16, z0 + 1.2), (16, z0 + deep - 1.2)], "blade", "z", 20)
    for i in range(7):
        rows = []
        for f in (0.0, 0.5, 1.0):
            q, a, w = 15.7 + (r - 17) * f, 2 * math.pi * i / 7 + 0.35 * f, math.pi / 7 * 0.86
            rows += [(q * math.cos(a - w), q * math.sin(a - w), z0 + deep * 0.8), (q * math.cos(a + w), q * math.sin(a + w), z0 + deep * 0.22)]
        v = k._add(rows)
        for f in (0, 2):
            idx = [v + f, v + f + 1, v + f + 3, v + f + 2]
            k.poly(idx, "blade")
            k.poly(idx[::-1], "blade")
    dome = {10: 32.4, 17: 32.0, 24: 31.0, 31: 29.2, 38: 26.8}
    for q, z in dome.items():
        k.wire([(q * dirs[i % n][0], q * dirs[i % n][1], z) for i in range(n + 1)], 0.8, "floppy", 5)
    c = math.sqrt(0.5)
    for sx in (-1, 1):
        for sy in (-1, 1):
            leg = [(8, 33.6), *((q, z + 1.3) for q, z in dome.items() if q > 10), (44, 27.0), (50.4, 26.4)]
            k.wire([(sx * c * q, sy * c * q, z) for q, z in leg], 0.9, "floppy", 5)
            k.at(sx * 35.6, sy * 35.6).tube([(3.4, 25.6), (3.4, 27.0), (2.6, 27.8)], "slug", "z", 12)
            k.tube([(0.5, 14.5), (1.8, 17), (1.8, 21.7)], "slug", "z", 8)
            k.tube([(1.8, 4.1), (1.8, 8), (0.5, 10.5)], "slug", "z", 8)
            k.at()
    return [k.make("bits_fan", m["inside"])]


# --- card cage --------------------------------------------------------------------------------


def frame(m, arts):
    """Frame that carries the riser board: top plate with its slanting edge, side wall, spring latch."""
    z = m["bare"]
    pts = [
        (-149.7, 200.8),
        (-129, 200.8),
        (-120.5, 207),
        (-40, 319),
        (-34, 326),
        (-26, 329),
        (-15.1, 329),
        (-15.1, 349.6),
        (-149.7, 349.6),
    ]
    top = geo.prism("cagetop", pts, "z", 87.0, 88.0, z)
    cuts = [slot_hole("z", x, y, 4.7, 80, 95) for x, y in ((-127.4, 232), (-127.4, 342), (-24.6, 339))] + [
        slot_hole("z", -47, 344, 1.9, 80, 95)
    ]
    cuts += [window("z", -147, -143, y, y + 9, 80, 95, 0.4) for y in (249, 330)]
    geo.cut(top, cuts, z)
    side = geo.box("cageside", (1.0, 128, 70), (-147.6, 285, 17), z, 0)
    geo.cut(side, [window("x", y, y + 26, q, q + 5, -155, -140, 2.2) for y in (232, 268, 304) for q in (30, 50, 70)], z)
    out = [top, side, geo.box("cagelip", (21, 1.0, 12), (-139.2, 201.4, 75.4), z, 0)]
    out.append(geo.box("cagearm", (7.0, 9, 1.0), (-144, 226, 20.4), z, 0))
    k = Kit(arts)
    k.at(-137, 224, 88.0).box(8, 33, 0.7, "steel", floor=True)  # spring latch with its brass pin
    k.at(-137, 212, 88.0).tube([(2.6, 0), (2.6, 1.0), (2.0, 1.2)], "brassy", "z", 12)
    k.at(-137, 236, 88.7).tube([(1.8, 0), (1.4, 0.5)], "crystal", "z", 10)
    for y in (249, 330):
        for q in (0, 5):
            k.at(-141, y + 2 + q, 88.0).box(9, 3, 0.8, "zinc", taper=0.5)
    for i, c in enumerate((79.0, 58.7, 38.4)):  # screws of the slot covers, seen from inside
        k.at(-34.6, 348.8, c - 9, 0, 0, 90).tube([(4.2, 0), (4.2, 1.6), (3.4, 2.4)], "crystal", "z", 14)
        k.box(4.6, 0.8, 0.05, "shadow", z=2.42)
    return [*out, k.make("bits_frame", m["inside"])]


def lock_lead(m, arts):
    """The two white leads of the solenoid that locks the hood."""
    k = Kit(arts)
    x, y, z = spot(*lay.LOCK, 2.2)
    k.at(x, y, z).box(6.0, 10.6, 5.4, "white", floor=True)
    x, y, _ = spot(269, 26)
    for s in (-1, 1):  # white leads from the lock, looped once
        k.at().lead(
            [
                (119 + s, 318.6, 9),
                (112 + s, 311, 9),
                (99, 306 + s, 12),
                (92, 298 + s, 15),
                (99 + s, 290, 16),
                (106, 297 + s, 15.4),
                (98, 305 + s, 17.6),
                (84, 304 + s, 17),
                (x + 9, y + s * 2, 14),
                (x + 5.4, y + s * 2, 12),
            ],
            0.75,
            "white",
            5,
            4,
        )
    return [k.make("bits_lock", m["inside"])]


def loudspeaker(m, arts):
    """Moulded sound box behind the right wall with its lead to the board."""
    k = Kit(arts)
    k.at(142.6, 134, 2.0).box(15.4, 182, 39.4, "speaker", taper=0.5, floor=True)
    k.at(142.6, 124, 30).box(15.4, 52, 13.8, "speaker", floor=True)
    for y in (60, 100, 176, 216):
        k.at(142.6, y, 41.4).tube([(3.0, 0), (3.0, 0.8), (1.2, 0.9)], "wblack", "z", 12)
    for y in (76, 150, 204):
        k.at(134.6, y, 10).box(0.8, 3, 26, "wblack")
    k.at(149.6, 124, 47, 0, 90).tube(
        [(16, 0), (16, 1.2), (11.6, 1.6), (5.6, 0.2, "slug"), (4.4, 0.9, "slug"), (2, 1.3, "slug")], "wblack", "z", 24
    )
    x, y, z = spot(214.6, 5)
    for s, c in ((-1, "wred"), (1, "wblack")):
        k.at().lead(
            [
                (142 + s, 224.6, 12),
                (140 + s, 246, 8),
                (126, 262 + s, 4),
                (104, 262 + s, 4),
                (90, 250 + s, 8),
                (x + 9, y + s, 10),
            ],
            0.7,
            c,
            5,
            5,
        )
    k.at(x + 6.6, y, 5.7).box(8.4, 8.0, 5.6, "white", floor=True)
    return [k.make("bits_speaker", m["inside"])]


# --- cables -----------------------------------------------------------------------------------


def tape(k, pts, w, col="tape"):
    """Green pull tab glued to a flat cable: thin sheet through points, w wide along x."""
    rows = []
    for lift in (0.0, 0.5):
        rows.append([k._add([(x - w / 2, y, z + lift), (x + w / 2, y, z + lift)]) for x, y, z in pts])
    for r, flip in ((rows[0], True), (rows[1], False)):
        for a, b in zip(r, r[1:], strict=False):
            q = [a, a + 1, b + 1, b]
            k.poly(q[::-1] if flip else q, col)


def disk_cable(m, arts):
    k = Kit(arts)
    x0, y0, z0 = HDD[0] + 21.9, HDD[1] + 157.4, HDD[2] + 6.4
    y = spot(91.6, 0)[1]
    side, slant, across = (0, 1, 0), (0.75, 0.66, 0), (1, 0, 0)
    path = [((x0, y0, z0), across), ((x0, y0 + 7, z0), across), ((x0, y0 + 13, z0 - 7), across), ((x0, y0 + 11, z0 - 21), across), ((x0 + 8, y0 - 2, 37), (0.92, 0.3, 0)), ((-22, 164, 35), slant), ((-7, 142, 33), (0.5, 0.87, 0)),
            ((5, 129, 29.4), (0.15, 1, 0)), ((11.4, 126, 22.6), side), ((17.6, y, 15.6), side), ((34, y, 14.9), side), ((60, y, 14.9), side), ((88, y, 14.9), side), ((93.6, y, 14.2), side), ((95.2, y, 12.2), side), ((93.4, y, 10.2), side), ((90, y, 10), side)]  # fmt: skip
    k.at().twist([p for p, _ in path], [s for _, s in path], 48, "ribbon80", 4)
    k.at(85.2, y, 6.2).box(10.6, 57, 8.2, "plugblue", floor=True)
    k.box(1.2, 5.6, 2.2, "blue", x=5.4, z=6.0, floor=True)
    k.at()
    tape(
        k,
        [
            (x0, y0 - 1, z0 + 1.2),
            (x0, y0 + 7, z0 + 1.4),
            (x0, y0 + 14, z0 + 2),
            (x0, y0 + 20, z0 + 3),
            (x0, y0 + 27, z0 + 3),
            (x0, y0 + 38, z0 + 1),
        ],
        41,
    )
    return [k.make("bits_idecable", m["inside"])]


def cd_cable(m, arts):
    k = Kit(arts)
    y, z0, e = spot(149.0, 0)[1], CD[2] + 8.4, CD[1] + 197.6
    side, across = (0, 1, 0), (1, 0, 0)
    path = [((43, e, z0), across), ((43, e + 4.6, z0 - 0.6), across), ((43, e + 6.6, z0 - 5), across), ((43, e + 4, z0 - 13), across), ((44, 206, 31), (0.96, 0.27, 0)), ((47, 195, 20.6), (0.6, 0.8, 0)), ((58, 185, 15.2), (0.15, 1, 0)),
            ((72, y, 14.9), side), ((88, y, 14.9), side), ((93.6, y, 14.2), side), ((95.2, y, 12.2), side), ((93.4, y, 10.2), side), ((90, y, 10), side)]  # fmt: skip
    k.at().twist([p for p, _ in path], [s for _, s in path], 48, "ribbon80", 4)
    k.at(85.2, y, 6.2).box(10.6, 57, 8.2, "plugblue", floor=True)
    k.box(1.2, 5.6, 2.2, "blue", x=5.4, z=6.0, floor=True)
    k.at()
    tape(k, [(43, e, z0 + 1.2), (43, e + 3, z0 + 2), (43, e + 5, z0 + 6), (43, e + 5, z0 + 26)], 38)
    return [k.make("bits_cdcable", m["inside"])]


def diskette_cable(m, arts):
    k = Kit(arts)
    x, y, _ = spot(42.4, 23.5)
    e, z0 = FD[1] + 155.3, FD[2] + 8
    across = (1, 0, 0)
    path = [((90, e, z0), across), ((90, e + 5, z0 - 0.6), across), ((90, e + 7, z0 - 4), across), ((89, e + 3, 17.2), across), ((86, e - 6, 16.4), (0.97, -0.2, 0)), ((72, 140, 16.4), (0.96, -0.27, 0)), ((60, 104, 16.4), (0.97, -0.2, 0)), ((x, 82, 16.2), across),
            ((x, 60, 16.0), across), ((x, 56, 15.0), across), ((x, 54.4, 12.8), across), ((x, 56, 11.0), across), ((x, 60, 10.6), across)]  # fmt: skip
    k.at().twist([p for p, _ in path], [s for _, s in path], 43, "ribbon34", 4)
    k.at(x, y - 6.6, 6.2).box(50, 10.6, 8.2, "wblack", floor=True)
    return [k.make("bits_fdcable", m["inside"])]


P4 = (0, CD[1] + 199, CD[2] + 9)
P3 = (HDD[0] - 40.1, HDD[1] + 153, HDD[2] + 7)


def drive_leads(m, arts):
    """The two power plugs of the drives and the leads between them; the rest of the bundle is loose (see deskproen_open)."""
    k = Kit(arts)
    for x, y, z in (P3, P4):
        plug4(k, x, y, z)
    for i, c in enumerate(("worange", "wblack", "wblack", "wred")):
        o = (i - 1.5) * 5.08
        q = (i - 1.5) * 1.8
        k.at().lead(
            [
                (P4[0] + o, P4[1] + 9, P4[2]),
                (P4[0] + o * 0.7 - 2, P4[1] + 12, P4[2] + 7),
                (-22, 224 + q, 78),
                (-52, 214 + q, 84),
                (-88, 206 + q, 84),
                (P3[0] + o * 0.8, 200, 76),
                (P3[0] + o, P3[1] + 9, P3[2]),
            ],
            0.95,
            c,
            5,
            5,
        )
    return [k.make("bits_leads", m["inside"])]


MAIN_PLUG = (193.6, -8.4)


def main_plug(m, arts):
    k = Kit(arts)
    x, y, _ = spot(*MAIN_PLUG)
    k.at(x, y, 6.4).box(15.6, 29.4, 9.6, "white", floor=True)
    k.box(9, 6, 1.6, "white", z=9.6)
    for i in range(7):
        for z in (2.8, 7.0):
            k.box(0.06, 2.6, 2.6, "shadow", x=7.84, y=(i - 3) * 4.2, z=z - 1.3, floor=True)
    return [k.make("bits_mainplug", m["inside"])]


def serial_lead(m, arts):
    """Flat lead of the first serial port: its socket hangs in the rear panel, not on the board."""
    k = Kit(arts)
    x, y, _ = spot(276.4, 102.0)
    k.at(x, y, 11.4).box(8.6, 19, 6.8, "wblack", floor=True)
    side = (0, 1, 0)
    path = [
        (x + 1, y, 18.6),
        (x + 9, y + 1, 21.2),
        (10, y + 12, 22.0),
        (34, 332, 22.0),
        (70, 333, 22.0),
        (96, 333, 22.0),
        (111, 333, 22.0),
    ]
    k.at().twist(path, [side, side, (-0.35, 0.94, 0), (-0.1, 1, 0), side, side, side], 12.7, "ribbon10", 4)
    k.at(97.6, 343.4, 7.0).box(31, 12.6, 12.8, "wblack", floor=True)
    k.at(97.6, 333.4, 19.4).box(30, 14, 2.4, "wblack", floor=True)
    k.box(30, 3, 11, "wblack", y=6.6, z=-10, floor=True)
    return [k.make("bits_serial", m["inside"])]
