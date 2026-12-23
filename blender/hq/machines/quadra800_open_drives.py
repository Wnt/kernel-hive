"""Drives of the Quadra 800 on their plastic carriers, and the flat cables that lead to them.
Computer's own frame (quadra800_case.py). Sizes and grades: quadra800.sources.md, "Inside"."""

import geo
from machines import quadra800_case as case
from machines import quadra800_layout as lay
from machines.quadra800_open_units import kit

CX = case.BX - 1.0  # middle of the drives


def carrier(name, m, w, y0, y1, z, side, hole=None):
    """Plastic tray that slides on the shelf's rails: floor, two walls, a grip with its clip in front."""
    k = m["frame"]
    floor = geo.box(name, (w, y1 - y0, 2.4), (CX, (y0 + y1) / 2, z), k, 0)
    if hole:
        geo.cut(floor, [geo.cylinder("c", hole[0], z - 4, z + 6, "z", None, (CX, hole[1]), 36)], k)
    out = [floor]
    for s in (-1, 1):
        out.append(geo.box(name, (2.4, y1 - y0, side), (CX + s * (w / 2 - 1.2), (y0 + y1) / 2, z), k, 0.4, 1))
        out.append(geo.box(name, (8, y1 - y0 - 10, 2.0), (CX + s * (w / 2 - 14), (y0 + y1) / 2, z - 2.0), k, 0.3, 1))
    out += [
        geo.box(name, (42, 9, 5.0), (CX, y0 - 3, z), k, 0.8, 1),
        geo.box(name, (20, 26, 1.6), (CX, y0 + 6, z - 3.4), k, 0.4, 1),
    ]
    return out


def floppy(m, arts):
    """1.4 MB SuperDrive on its carrier; mouth behind the slot of the bezel."""
    z = case.FD[0] + 2.6
    w, y0, y1 = 101.6, 11.0, 160.0
    s = m["steel"]
    out = [*carrier("fdcarrier", m, 107.4, 14, 150, z - 3.0, 19, (40, 78))]
    body = geo.box("fdbody", (w, y1 - y0, 25.0), (CX, (y0 + y1) / 2, z), s, 0.5, 1)
    geo.cut(
        body, [geo.box("c", (96, 60, 21.6), (CX, y0, z + 1.4), None, 0)], m["void"]
    )  # thin bright edge of the lid stays
    out.append(body)
    k = kit(arts)
    # mouth, after the photo of the open bay: two rails of the diskette's lift across the dark, lugs with rollers at the
    # sides, a metal bar in the middle below, small capacitors beside it, the amber edge of the board
    k.at(CX, y0 + 9, z + 2.6).box(92, 14, 1.0, "pcbedge")
    k.at(CX, y0 + 1.7, z + 2.5).box(92, 0.6, 1.2, "tant")
    for zz, w, yy in ((12.6, 78, 2.5), (21.4, 82, 7)):
        k.at(CX, y0 + yy, z + zz).box(w, 1.2, 1.3, "alu")
    k.at(CX, y0 + 6, z + 3.6).box(34, 6, 6.2, "alu", taper=0.6)
    k.at(CX, y0 + 9.4, z + 3.6).box(74, 1.2, 5.2, "plate")
    for x, c in ((-33, "tantblack"), (-29, "blue"), (-24.6, "blue"), (22, "orange"), (27, "blue"), (33, "tantblack")):
        k.at(CX + x, y0 + 4, z + 3.6).can(3.4, 5.2, c)
    k.at(CX - 21, y0 + 4, z + 3.6).box(2.6, 1.8, 4.6, "orange")
    for sx in (-1, 1):
        k.at(CX + sx * 42.6, y0 + 4, z + 10.4).box(7, 7, 1.2, "alu")
        k.box(1.2, 7, 5, "alu", sx * 3.4, 0, -4.4)
        k.at(CX + sx * 43, y0 + 2, z + 7).tube([(1.7, 0), (1.7, 4)], "fluid", "y", 10)
    for sx in (-1, 1):
        k.at(CX + sx * 48.6, y0 - 2.6, z + 7.6).box(2.4, 9, 16, "alu")  # posts and catches beside the mouth
        k.at(CX + sx * 48, y0 - 5.6, z + 7.6).box(4.6, 1.2, 4, "wwhite")
        for y in (38, 128):  # screws of the carrier
            k.at(CX + sx * 53.7, y, z + 6, 0, 90 * sx).screw(3.2, 0, 1.4)
    k.at(CX, 86, z + 25.06).label("l_top", 22, 8)
    k.at(CX, 86, z - 0.05, 0, 180).label("l_floppypcb", 96, 140)
    k.at(CX + 4, y1 - 2, z + 5).box(30, 5, 7, "simmdark")
    for i in range(10):
        for t in (0, 1):
            k.at(CX + 4 + (i - 4.5) * 2.54, y1 + 0.4, z + 7.4 + t * 2.54, 0, 0, -90).box(0.6, 0.6, 3.6, "gold")
    out.append(k.make("bits_floppy", m["inside"]))
    return out


HDZ = 200.6


def hard_disk(m, arts):
    """3.5-inch SCSI disk: board below, cast body, pressed aluminium lid with a raised middle."""
    w, y0, y1, z = 101.6, 30.0, 176.0, HDZ
    a = m["alu"]
    out = [geo.box("hdcast", (w, y1 - y0, 13), (CX, (y0 + y1) / 2, z + 5), a, 0.8, 2)]
    ring = lambda i, r, zz: geo.xy(geo.rrect(w - 2 * i, y1 - y0 - 2 * i, r, 5, CX, (y0 + y1) / 2), zz)  # noqa: E731
    out.append(
        geo.loft(
            "hdlid",
            [
                ring(0.6, 5, z + 18),
                ring(0.6, 5, z + 19.6),
                ring(1.4, 5, z + 20.2),
                ring(5.5, 9, z + 20.2),
                ring(10, 15, z + 28.4),
                ring(12.4, 14, z + 29.6),
            ],
            a,
            False,
            True,
        )
    )
    k = kit(arts)
    k.at(CX, (y0 + y1) / 2, z + 2.6).box(98, y1 - y0 - 3, 1.6, "pcbblue")
    k.at(CX, (y0 + y1) / 2, z + 2.55, 0, 180).label("l_diskpcb", 100, 144)
    k.at(CX + 26, y0 - 0.3, z + 2.4).box(17, 1.0, 8.6, "orange")  # flat lead at the front
    for x in (-44, 44):
        for y in (y0 + 5, y1 - 5):
            k.at(CX + x, y, z + 20.2).screw(2.2, 0, 1.0)
    for sx in (-1, 1):
        for y in (46, 160):
            k.at(CX + sx * 53.8, y, z + 10, 0, 90 * sx).screw(3.0, 0, 1.4)
    k.at(CX, y1 - 3, z - 0.4).box(56, 6, 5.4, "simmdark")
    k.at(CX + 40, y1 - 4, z - 0.4).box(20, 8, 6.4, "molex")
    out.append(k.make("bits_disk", m["inside"]))
    return out


def disk_carrier(m):
    return carrier("hdcarrier", m, 107.6, 26, 168, 196.4, 16, (30, 96))


def cdrom(m, arts, door):
    """AppleCD 300i: caddy drive in a steel box; its dust door stands behind the slot of the bezel."""
    x = case.BX
    z0, z1, y0, y1 = case.CD[0] - 1.0, case.CD[0] + 40.6, 12.0, 211.0
    s = m["alu"]
    body = geo.box("cdbody", (146, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, z0), s, 0.7, 1)
    geo.cut(body, [geo.box("c", (141, 34, z1 - z0 - 4), (x, y0, z0 + 2), None, 0)], m["void"])
    # the dust door fills the upper half; under it a dark recess with upright fingers of spring metal
    nose = geo.box("cdnose", (140, 4.0, 17.4), (x, 9.6, case.CD[0] + 20.4), m["case"], 0.5, 1)
    geo.cut(nose, [geo.box("c", (134, 20, 12.0), (x, 9, case.CD[0] + 21.0), None, 0)], m["black"])
    out = [*door, body, nose]
    k = kit(arts)
    for q in (-52, -30, -12, 4, 20, 50):
        k.at(x + q, 14.5, z0 + 2).box(3.2, 1.0, 17, "alu")
        k.box(3.2, 5, 1.0, "alu", 0, 2, 9)
    k.at(x + 34, 15.5, z0 + 3).box(16, 2, 13, "wwhite")
    k.at(x - 40, 15, z0 + 9).box(9, 2, 7, "wwhite")
    # yellow labels near the rear right of the lid, side by side along the depth; a white one on the right side
    k.at(x + 50, 160, z1 + 0.05, 90).label("l_laser2", 62, 11)
    k.at(x + 36, 174, z1 + 0.05, 90).label("l_laser", 44, 11)
    k.at(x + 73.05, 178, z0 + 31, 90, 0, 90).label("l_white", 26, 7)
    for i in range(13):  # row of small dents along the front edge of the lid
        k.at(x - 60 + 10 * i, y0 + 9, z1).box(5, 1.6, 0.5, "alu", taper=0.3)
    for sx in (-1, 1):
        for y, z in ((40, 8), (40, 22), (128, 8), (128, 22)):
            k.at(x + sx * 73, y, z0 + z, 0, 90 * sx).box(7, 7, 0.1, "pin")
            k.tube([(1.6, 0.1), (1.6, 0.16)], "black", "z", 10)
        for y in (62, 188):
            k.at(x + sx * 73, y, z1 - 5, 0, 90 * sx).screw(2.4, 0, 1.0)
        k.at(x + sx * 73, 22, z1 - 12, 0, 90 * sx).box(9, 6, 0.4, "black")
        k.box(1.8, 4, 1.0, "white", 0, 0, 0.2)
        for y in (40, 128):
            k.at(x + sx * 55, y, z0 - 2.6).box(9, 14, 2.6, "clip", floor=True)
    k.at(x - 16, y1, z0 + 4, 0, 0).box(56, 7, 9, "simmdark", z=0, y=2)  # SCSI, power and sound at the rear
    k.at(x + 48, y1, z0 + 4).box(22, 8, 11, "molex", y=2)
    for i in range(4):
        k.box(3.4, 0.1, 3.4, "black", -7.6 + 5.08 * i, 6.1, 3.4)
    k.at(x - 60, y1, z0 + 4).box(12, 6, 7, "simmdark", y=2)
    out.append(k.make("bits_cd", m["inside"]))
    return out


def cables(m, arts):
    """Grey flat cables: 50 wires from the logic board to disk and CD-ROM drive, 20 wires to the floppy drive."""
    s = kit(arts)
    y, z = lay.at((lay.SCSI[0] + lay.SCSI[2]) / 2, (lay.SCSI[1] + lay.SCSI[3]) / 2)
    s.at(lay.X - 9.4, y, z, 0, -90).box(66, 7, 8.6, "flatplug", floor=True)  # plug on the board
    xb = lay.X - 21.5
    s.at().ribbon(
        [(xb + 2, y - 1, z), (xb - 0.4, y + 8, z), (xb - 0.6, y + 30, z), (xb - 0.6, y + 46.5, z)], 60, (0, 0, 1), 3
    )
    # it stands between the two plugs of the power cable, and passes behind the CD-ROM drive over that cable's wires
    ym = y + 18.2
    s.at().ribbon(
        [
            (xb - 1.6, ym, z - 30),
            (xb - 1.6, ym, z + 26),
            (xb - 1.8, ym + 4, 297),
            (xb - 2.4, ym + 11, 312),
            (xb - 9, ym + 12.5, 326.5),
            (36, ym + 12.5, 329.5),
            (25, ym + 12.5, 327),
        ],
        57.5,
        (0, 1, 0),
        4,
    )
    x = case.BX - 16
    s.at().ribbon([(26, 220, 326), (6, 220, 321), (x, 221, 320)], 14, (0, 1, 0.3), 3)
    s.at(x, 219.6, case.CD[0] + 3.4).box(66, 8, 8, "flatplug", floor=True)  # plug of the CD-ROM drive
    s.at().ribbon(
        [
            (x, 223, 319),
            (x, 228, 316),
            (x, 226, 309),
            (x, 214, 300),
            (x, 199, 285),
            (x, 192, 262),
            (x, 191, 235),
            (x + 4, 191.5, 212),
            (CX, 191, 204),
            (CX, 188, 202),
        ],
        60,
        (1, 0, 0),
        4,
    )
    s.at(CX, 181.6, HDZ - 1.4).box(66, 9, 7, "flatplug", floor=True)
    f = kit(arts)
    y, z = lay.at((lay.FLOPPY[0] + lay.FLOPPY[2]) / 2, (lay.FLOPPY[1] + lay.FLOPPY[3]) / 2)
    f.at(lay.X - 9.4, y, z, 0, -90).box(27, 7, 8.6, "flatplug", floor=True)
    f.at().ribbon([(xb + 2, y, z), (xb - 1, y - 9, z), (xb - 1, y - 26, z)], 26, (0, 0, 1), 3)
    f.at().ribbon(
        [
            (xb - 2, y - 18.5, z - 13),
            (xb - 2, y - 18.5, z + 30),
            (xb - 2.4, y - 18.5, 301),
            (xb - 10, y - 18.5, 306.6),
            (36, y - 18.5, 307),
            (14, y - 18.5, 307),
            (2, y - 18.5, 306.6),
        ],
        26,
        (0, 1, 0),
        4,
    )
    f.at().ribbon(
        [
            (CX + 4, y + 1, 307.2),
            (CX + 4, y - 8, 307.6),
            (CX + 4, y - 14, 302),
            (CX + 4, y - 12, 280),
            (CX + 4, 172, 270),
        ],
        26,
        (1, 0, 0),
        4,
    )
    f.at(CX + 4, 167.6, case.FD[0] + 6.6).box(30, 9, 8.6, "flatplug", floor=True)
    return [s.make("bits_scsi", m["inside"])], [f.make("bits_fdcable", m["inside"])]
