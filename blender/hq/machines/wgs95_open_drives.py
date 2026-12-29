"""Drives of the Workgroup Server 95: the front shelf with tape and floppy drive, the five-drive carrier with two disks in slots A and B,
and their cables. Tower's own frame (wgs95_case.py). Sizes and grades: wgs95.sources.md, "Inside"."""

import geo
from machines import quadra800_open_drives as q8
from machines import wgs95_case as case
from machines import wgs95_layout as lay
from machines.wgs95_open_units import PSU, SIDE, SOCKETS, Kit, kit, side

TX = case.TAPE_AT["door"][0]  # middle of the tape drive
FX = 18.8  # middle of the floppy drive
CAR = (-88.0, 80.0, -78.0, 230.0, 352.4, 400.0)  # five-drive carrier: x0, x1, y0, y1, z0, z1
SLOT_A, SLOT_B = 166.0, -8.0  # middles of the lower drives; the upper row C, D, E stays empty
FACE = 64.0  # plane of the disks' connectors


def shelf(m, arts):
    s = m["zinc"]
    p = [geo.box("shelf", (143, 140, 1.2), (8.5, -158, 352.2), s, 0), geo.box("shelf", (1.2, 83, 27.8), (79.4, -186.5, 325.6), s, 0),
         geo.box("shelf", (1.2, 140, 8), (-62.4, -158, 352.2), s, 0)]  # fmt: skip
    q = side(arts, 80.0)
    for y in (-216, -160):
        q.at(y, 336).screw(3.4, 0, 1.6)
    for y in (-190, -178):
        q.at(y, 336).box(5, 9, 0.1, "black")
    return [*p, q.make("bits_shelf", m["inside"])]


def tape(m, arts, door):
    """DDS-DC drive in the sheet carrier of the photographed drives; its door, lights and button show in the bezel."""
    s, y0, y1 = m["zinc"], -227.0, -88.0
    p = [*door, geo.box("tapebody", (101.6, 134, 37), (TX, -167.4, 355.6), m["alu"], 0.6, 1)]
    p.append(geo.box("tapenose", (92, 17.6, 33.4), (TX, -243.2, 356.6), m["fan"], 0.5, 1))
    bx, bz = case.TAPE_AT["button"]
    p.append(geo.cylinder("tapestem", 2.1, case.YF + 6.6, -235, "y", m["fan"], (bx, bz), 12))
    p += [geo.box("tapestem", (3.6, 24, 1.8), (q[0], -246, q[1] - 0.9), m["fan"], 0) for q in case.TAPE_AT["leds"]]
    lid = geo.box("tapelid", (145, y1 - y0, 1.0), (8.5, (y0 + y1) / 2, 396.6), s, 0)
    holes = [
        (-30, -204, 26, 12),
        (22, -204, 20, 16),
        (52, -170, 12, 26),
        (-34, -150, 14, 30),
        (6, -128, 30, 12),
        (48, -118, 18, 10),
    ]
    geo.cut(lid, [geo.box("c", (a, b, 9), (x, y, 392), None, 0) for x, y, a, b in holes], s)
    p.append(lid)
    for x in (-63.5, 80.5):
        w = geo.box("tapewall", (1.0, y1 - y0, 43.0), (x, (y0 + y1) / 2, 353.6), s, 0)
        geo.cut(w, [geo.box("c", (9, 20, 14), (x, y1, 358), None, 0)], s)
        p.append(w)
    q = side(arts, 81.0)
    for y in (-218, -178):
        q.at(y, 365).tube([(6.4, 0, "alu"), (6.0, 0.5, "black"), (4.2, 0.55, "alu"), (3.4, 1.0)], "alu", "z", 14)
    q.at(-196, 387).box(22, 13, 0.6, "white", z=0)
    q.label("l_bars", 18, 7, z=0.64)
    q.at(-140, 377).box(42, 7, 0.1, "black")
    q.at(-99, 377).box(15, 15, 5, "simmdark")
    q.box(8, 8, 0.3, "capgrey", z=5)
    k = kit(arts)
    k.at(TX, -167.4, 392.66).label("l_tape", 98, 130)
    k.at(TX - 8, -100.2, 357).box(56, 4, 8, "simmdark")
    k.at(TX + 36, -100.2, 357).box(21, 4, 9, "molex")
    return [*p, q.make("bits_tape", m["inside"]), k.make("bits_tape2", m["inside"])]


def floppy(m, arts):
    """1.4 MB SuperDrive, the same drive as in the Quadra 800, in the grey painted cage of the Quadra 950 photo."""
    import bpy

    out = []
    for o in q8.floppy(m, arts):
        if o.name.startswith("fdcarrier"):
            bpy.data.objects.remove(o)
        else:
            out.append(geo.move(o, (FX - q8.CX, -260, 139.4)))
    g, y0, y1 = m["cage"], -234.0, -104.0
    lid = geo.box("cage", (113, y1 - y0, 1.0), (FX, (y0 + y1) / 2, 440.0), g, 0)
    geo.cut(lid, [geo.box("c", (12, 9, 9), (FX + sx * 45, y, 436), None, 0) for sx in (-1, 1) for y in (-212, -120)], g)
    out.append(lid)
    for s in (-1, 1):
        w = geo.box("cage", (1.0, y1 - y0, 41), (FX + s * 56, (y0 + y1) / 2, 399.2), g, 0)
        geo.cut(w, [geo.box("c", (9, 24, 8), (FX + s * 56, -188, 410), None, 0)], g)
        out.append(w)
        out.append(geo.box("cage", (7, y1 - y0, 1.0), (FX + s * 53, (y0 + y1) / 2, 399.0), g, 0))
    q = side(arts, FX + 56.5)
    for y in (-224, -144):
        q.at(y, 413).tube([(5, 0, "gilt"), (4.4, 0.8, "gilt"), (2.6, 0.9, "simmdark")], "gilt", "z", 12)
    out.append(q.make("bits_cage", m["inside"]))
    return out


def carrier(m, arts):
    """Bottom piece of the five-drive carrier with the openings of the ID switches, and the lid that would hold three more drives."""
    s = m["zinc"]
    x0, x1, y0, y1, z0, z1 = CAR
    ym = (y0 + y1) / 2
    p = [geo.box("carrier", (x1 - x0, y1 - y0, 1.2), ((x0 + x1) / 2, ym, z0), s, 0)]
    front = geo.box("carrier", (1.2, y1 - y0, z1 - z0), (x1 - 0.6, ym, z0), s, 0)
    cuts = [geo.box("c", (9, 104, 31), (x1, y, z0 + 1.3), None, 0) for y in (SLOT_A, SLOT_B)]
    geo.cut(
        front,
        [
            *cuts,
            geo.box("c", (9, 44, 24), (x1, 79, z0 + 1.3), None, 0),
            *(geo.box("c", (9, 15, 9), (x1, y, z1 - 12.4), None, 0) for y in SWITCH.values()),
        ],
        s,
    )
    p.append(front)
    p.append(geo.box("carrier", (1.2, y1 - y0, 22), (x0 + 0.6, ym, z0), s, 0))
    for y in (y0 + 0.6, y1 - 0.6):
        p.append(
            geo.prism("carrier", [(x0, z0), (x1, z0), (x1, z1), (x1 - 50, z1), (x0, z0 + 22)], "y", y - 0.6, y + 0.6, s)
        )
    for y in (10, 116):  # tabs with the two screws that hold the carrier
        p.append(geo.box("carrier", (1.2, 16, 18), (x1 - 0.6, y, z0 - 17), s, 0))
    q = side(arts, x1)
    for y in (10, 116):
        q.at(y, z0 - 10).screw(3.6, 0, 1.8)
    for y in (-68, 220):
        q.at(y, z1 - 7).screw(2.8, 0, 1.4)
    for i in "AB":  # the switches of the two drives that are there
        q.at(SWITCH[i], z1 - 7.9, -5).box(14.4, 8.4, 6, "simmdark")
        q.box(5, 6, 0.3, "capgrey", z=6)
    return [*p, q.make("bits_carrier", m["inside"])]


def carrier_lid(m, arts):
    """Top piece: three more drives would stand on it."""
    s, p = m["zinc"], []
    x0, x1, y0, y1, _z0, z1 = CAR
    ym = (y0 + y1) / 2
    lid = geo.box("carlid", (x1 - x0 + 2, y1 - y0, 1.2), ((x0 + x1) / 2, ym, z1), s, 0)
    geo.cut(lid, [geo.box("c", (16, 18, 9), (x, y, z1 - 4), None, 0) for y in (-36, 76, 190) for x in (-44, 34)], s)
    p.append(lid)
    for y in (-36, 76, 190):
        for x in (-44, 34):
            p.append(geo.box("cartongue", (9, 14, 1.2), (x, y, z1 + 1.6), s, 0))
    return p


SWITCH = {"E": -50.0, "B": 0.0, "D": 66.0, "A": 138.0, "C": 184.0}


def disk(m, arts, y, tall, label):
    """A 3.5-inch SCSI disk that lies across the carrier, connectors at the open side. The bigger one has the full 41 mm of height."""
    import bpy

    lift = 12.0 if tall else 0.0
    out = q8.hard_disk(m, arts)
    cx, cy, dz = q8.CX, 103.0, CAR[4] + 2.0 - q8.HDZ
    if tall:
        out.append(geo.box("hdcast", (101.6, 146, 13), (cx, cy, q8.HDZ + 5 - lift), m["alu"], 0.8, 2))
        for o in list(out):  # the board stays below the added part of the casting
            if o.name.startswith("hdlid"):
                continue
            if o.name.startswith("bits_disk"):
                for v in o.data.vertices:
                    if v.co.z < q8.HDZ + 11 and abs(v.co.x - cx) < 52:
                        v.co.z -= lift
    k = kit(arts)
    k.at(cx, cy, q8.HDZ + 29.66, 90).label(label, 58, 33)
    out.append(k.make("bits_disklabel", m["inside"]))
    for o in out:
        geo.move(o, (-cx, -cy, 0))
        geo.move(o, (FACE - 73, y, dz + lift), (0, 0, -90))
    bpy.context.view_layer.update()
    return out


def plug(k, x, y, z, along="y", ln=66):
    """Crimped 50-pin plug of the flat cable, facing the drives."""
    a, b = (ln, 8) if along == "y" else (8, ln)
    k.at(x, y, z - b / 2).box(9, a, b, "flatplug", floor=True)
    k.box(3, a - 8, b + 0.8, "ribbonedge", 4, 0, -0.4)


def scsi_cable(m, arts):
    """One flat cable from channel B of the PDS card past every drive to the terminator. Its folds are an estimate."""
    k = kit(arts)
    b = lay.CARD_SCSI[0]
    yc = lay.CY + (b[0] + b[2]) / 2
    x = lay.CX + b[3] + 4.6
    plug(k, x, yc, lay.CZ - 5)
    k.at().ribbon(
        [
            (x + 4, yc, lay.CZ - 5),
            (x + 11, yc, lay.CZ - 3),
            (x + 13, yc, lay.CZ + 8),
            (84, yc - 1, 175),
            (84, yc - 2, 230),
            (84, yc - 2, 300),
            (84.6, yc - 3, 343),
        ],
        58,
        (0, 1, 0),
        3,
    )
    k.at().ribbon(
        [(85.6, -72, 339), (85.8, -20, 338), (85.8, 60, 337), (85.6, 130, 338), (85.4, 190, 339)], 32, (0, 0, 1), 2
    )
    zc = CAR[4] + 4.4
    for y in (SLOT_B, SLOT_A):
        plug(k, FACE + 5.4, y, zc)
        k.at().ribbon(
            [(85.0, y + 1, 326), (85.2, y, 340), (84.4, y, 350), (80, y, zc + 1), (FACE + 9.4, y, zc)], 58, (0, 1, 0), 3
        )
    yt = -91.6  # up to the tape drive, between the shelf and the carrier
    k.at().ribbon([(85.4, -68, 341), (84.8, -80, 352), (78, -82.6, 364), (56, -82.6, 370)], 30, (0, 0, 1), 3)
    k.at(TX - 8, yt, 357).box(58, 8, 8, "flatplug", floor=True)
    k.at().ribbon([(TX - 8, -86.6, 361), (TX + 14, -84.6, 361), (56, -82.8, 363)], 14, (0, 0, 1), 2)
    for y, n in ((52, 1), (74, 1), (96, 1)):  # plugs of the empty places C, D and E
        k.at(88.6, y, 338, 0, 90).box(66, 8, 7, "flatplug", z=-3.5, floor=True)
    k.at(88.2, -63, 329, 0, 90).box(44, 12, 7, "simmdark", z=-3.5, floor=True)  # terminator at the end of the cable
    return [k.make("bits_scsi", m["inside"])]


def floppy_cable(m, arts):
    k = kit(arts)
    y, z = lay.at((lay.FLOPPY[0] + lay.FLOPPY[2]) / 2, (lay.FLOPPY[1] + lay.FLOPPY[3]) / 2)
    k.at(lay.X + 9.4, y, z, 0, 90).box(8.6, 30, 9, "flatplug", floor=True)
    x = lay.X + 19
    k.at().ribbon(
        [
            (x, y, z),
            (x + 40, y + 3, z),
            (40, y + 16, z - 1),
            (76, y + 30, z),
            (90, y + 34, 178),
            (90, y + 36, 230),
            (90, y + 36, 300),
            (90.4, y + 34, 380),
            (90, y + 32, 411),
        ],
        24,
        (0, 1, 0),
        3,
    )
    k.at().ribbon(
        [(90.6, y + 46, 414), (90, y + 24, 414), (86, y + 4, 415), (70, -88, 417), (FX + 22, -88.6, 418)],
        24,
        (0, 0, 1),
        3,
    )
    k.at().ribbon([(FX + 20, -88.6, 420), (FX + 4, -88.6, 416), (FX + 4, -90, 412)], 24, (1, 0, 0), 2)
    k.at(FX + 4, -92.6, 406.4).box(30, 7.6, 8.6, "flatplug", floor=True)
    return [k.make("bits_fdcable", m["inside"])]


def power_cables(m, arts):
    """Leads from the sockets under the supply to the two disks and the tape drive."""
    k = kit(arts)
    ends = [(FACE, SLOT_A - 40, CAR[4] + 6.6), (FACE, SLOT_B - 40, CAR[4] + 6.6), None]
    cols = ("wred", "wblack", "wblack", "worange")
    for j, (end, ys) in enumerate(zip(ends, (SOCKETS[0], SOCKETS[2], SOCKETS[3]), strict=True)):
        k.at(48, ys, PSU[4] - 13).box(9, 17, 10, "molex", floor=True)
        for i, c in enumerate(cols):
            o = (i - 1.5) * 4.2
            w = (i - 1.5) * 2.4
            down = [
                (48, ys + o, PSU[4] - 11),
                (48, ys + o, PSU[4] - 17),
                (62, ys + o * 0.7, PSU[4] - 20),
                (82, ys + w, PSU[4] - 12),
                (94.4, ys + w, PSU[4] + 10),
            ]
            if end:
                x, y, z = end
                k.at().lead(
                    [
                        *down,
                        (94.6, ys + (y - ys) * 0.5 + w, 270),
                        (94.4, y + w, 336),
                        (88, y + w, z + 2),
                        (x + 16, y + o, z),
                        (x + 7, y + o, z),
                    ],
                    1.2,
                    c,
                    5,
                    3,
                )
            else:  # along the lower edge of the drives to the front
                k.at().lead(
                    [
                        *down,
                        (94.6, ys - 46 + w, 262),
                        (94.8, -30 + w, 316),
                        (95, -74, 338 + w),
                        (82, -88, 344 + w),
                        (TX + 50, -88.4, 359 + w * 0.6),
                        (TX + 36 + o, -88.4, 361.4),
                        (TX + 36 + o, -92, 361.4),
                    ],
                    1.2,
                    c,
                    5,
                    3,
                )
        if end:
            x, y, z = end
            k.at(x + 5, y, z - 4).box(9, 20, 8, "pcup", floor=True)
    k.at(TX + 36, -92.4, 357.4).box(20, 7, 8, "pcup", floor=True)
    return [k.make("bits_power", m["inside"])]


__all__ = [
    "SIDE",
    "Kit",
    "carrier",
    "carrier_lid",
    "disk",
    "floppy",
    "floppy_cable",
    "power_cables",
    "scsi_cable",
    "shelf",
    "tape",
]
