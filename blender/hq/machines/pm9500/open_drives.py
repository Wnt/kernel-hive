"""Drives of the Power Macintosh 9500 on their plastic carriers, and the flat cables that lead to them.
Computer's own frame (case.py). Sizes and grades: sources.md, "Inside"."""

import geo
from machines.pm9500 import layout as lay
from machines.quadra800 import case as q8case
from machines.quadra800 import open_drives as q8
from machines.pm9500.case import CLIP, EJECT, TRAY
from machines.pm9500.open_frame import swapped
from machines.pm9500.open_units import kit

CX, HDZ = q8.CX, q8.HDZ  # middle of the drives; the hard disk's height is that of the Quadra's lower bay
CD = (q8case.BX, 149.0, 16.6, 206.0, 374.2, 415.8)  # middle, width, y0, y1, z0, z1 of the box behind its front
FDX = CX + 34  # middle of the diskette drive's connector
CDPOWER, CDSCSI, CDAUDIO = (-65.0, 206.0, 384.0), (-17.0, 206.0, 382.4), (45.0, 206.0, 384.0)
HDPOWER = (CX - 40, 176.0, HDZ + 2.8)


def shift(ob, dx, *box):
    """Move those vertices of a joined part that lie in the box (x0, x1, y0, y1, z0, z1)."""
    for v in ob.data.vertices:
        if all(box[2 * i] < v.co[i] < box[2 * i + 1] for i in range(3)):
            v.co.x += dx
    ob.data.update()


def floppy(m, arts):
    with swapped(q8case, FD=(331.0, 381.1)):
        out = q8.floppy(m, arts)
    shift(out[-1], FDX - (CX + 4), CX - 12, CX + 20, 154, 170, 338, 347.5)
    return out


def hard_disk(m, arts):
    out = q8.hard_disk(m, arts)
    shift(out[-1], -80, CX + 29.9, CX + 30.1, 160, 180, HDZ - 1, HDZ + 7)
    shift(out[-1], -80, CX + 49.9, CX + 50.1, 160, 180, HDZ - 1, HDZ + 7)
    k = kit(arts)
    k.at(CX, 103, HDZ + 29.65).label("l_disk", 66, 49)
    return [*out, k.make("bits_disklabel", m["inside"])]


def disk_carrier(m):
    return q8.disk_carrier(m)


def cdrom(m, arts, tray):
    """AppleCD 600i: a steel box with a light front, its tray and its button; the bezel of the case shows only the tray."""
    x, w, y0, y1, z0, z1 = CD
    cx, tw, t0, t1, ty = TRAY
    s, c = m["cdsteel"], m["case"]
    body = geo.box("cdbody", (w - 3, y1 - y0, z1 - z0), (x, (y0 + y1) / 2, z0), s, 0.6, 1)
    geo.cut(body, [geo.box("c", (tw + 3, 60, t1 - t0 + 3), (cx, y0, t0 - 1.5), None, 0)], m["void"])
    front = geo.box("cdfront", (w, 10.6, 38.0), (x, 11.9, 377.6), c, 0.7, 1)
    geo.cut(front, [geo.box("c", (tw + 1.6, 30, t1 - t0 + 1.4), (cx, 12, t0 - 0.7), None, 0)], m["gap"])
    geo.cut(
        front,
        [
            geo.box("c", (14.6, 5, 5.4), (EJECT[0], 6.6, EJECT[1] - 2.7), None, 0),
            geo.cylinder("c", 1.0, 5, 12, "y", None, CLIP, 12),
        ],
        m["black"],
    )
    key = geo.box("cdkey", (13.4, 4.4, 4.2), (EJECT[0], 7.6, EJECT[1] - 2.1), c, 0.5, 1)
    slab = geo.box("cdtray", (tw - 3, 120, 9.0), (cx, ty + 64.4, t0 + 2.0), m["black"], 0.4, 1)
    out = [*tray, body, front, key, slab]
    k = kit(arts)
    k.at(x, 78, z1 + 0.05).label("l_laser", 108, 24)
    k.at(x, 112, z1 + 0.05).label("l_cd", 108, 42)
    k.at(x + (w - 3) / 2 + 0.05, 158, z1 - 7, 90, 0, 90).label("l_code", 44, 7)
    for sx in (-1, 1):
        side = x + sx * (w - 3) / 2
        for y in (47, 127):  # screw holes
            for z in (10, 22):
                k.at(side, y, z0 + z, 0, 90 * sx).tube([(1.6, 0.05), (1.6, 0.1)], "black", "z", 10)
        for y in (35, 72, 180):
            k.at(side, y, z0 + 4.4, 0, 90 * sx).box(1.6, 10, 0.08, "black")
        k.at(side, 18.4, z1 - 14, 0, 90 * sx).box(8, 7, 0.12, "cddark")
        for y in (45, 128):  # feet of the carrier, which slide under the clips of the cage
            k.at(x + sx * 58, y, z0 - 2.0).box(10, 16, 2.0, "latch", floor=True)
    xs, _y, zs = CDSCSI
    k.at(xs, y1, zs - 4.6).box(62, 7, 9.2, "simmdark", z=0, y=-2)  # SCSI, power and sound at the rear
    k.at(CDPOWER[0], y1, CDPOWER[2] - 5.4).box(21, 8, 10.8, "latch", y=-3.4)
    k.at(CDAUDIO[0], y1, CDAUDIO[2] - 3).box(12, 6, 6, "simmdark", y=-2)
    return [*out, k.make("bits_cd", m["inside"])]


def cables(m, arts):
    """Light grey flat cables: 50 wires from the logic board to the CD-ROM drive and the hard disk, 20 wires to the diskette drive, and the
    thin sound lead of the CD-ROM drive."""
    s = kit(arts)
    y, z = lay.at((lay.SCSI[0] + lay.SCSI[2]) / 2, 0)
    px = lay.X - 5.6
    s.at(px, y, z + 0.4, 90).box(68, 8, 8.4, "flatplug", floor=True)
    s.at().ribbon(
        [
            (px, y, z + 8),
            (px, y, z + 13),
            (px - 4, y, z + 17),
            (px - 12, y, z + 16),
            (px - 20, y, z + 6),
            (px - 27, y, z - 2.4),
            (px - 36, y, z - 4),
            (10, y, z - 4),
            (-17, y, z - 4),
        ],
        63.5,
        (0, 1, 0),
        4,
    )
    x, yc, zc = CDSCSI
    s.at().ribbon([(x, y + 31.5, z - 3.2), (x, 290, z - 3.2), (x, 246, z - 3.2), (x, 236, z - 1), (x, 231, z + 9), (x, 227, z + 19), (x, 221, z + 22), (x, yc + 9.6, z + 17), (x, yc + 9.2, z + 6), (x, yc + 4, z - 7),
                   (x, 199, 358), (x, 190, 338), (x, 187.4, 300), (x, 187, 240), (x, 186.8, 216), (x, 186.4, 208), (x, 186.2, 199)], 63.5, (1, 0, 0), 4)  # fmt: skip
    s.at(x, yc + 4.6, zc - 4.4).box(68, 8, 8.8, "flatplug", floor=True)
    s.at(CX, 181.6, HDZ - 1.4).box(68, 9, 8, "flatplug", floor=True)
    s.at(x, 190.4, 262).box(68, 5, 8, "flatplug", floor=True)  # two more plugs, for disks to come
    s.at(x, 191.4, 322).box(68, 5, 8, "flatplug", floor=True)
    f = kit(arts)
    y, z = lay.at((lay.FLOPPY[0] + lay.FLOPPY[2]) / 2, 0)
    f.at(px, y, z + 0.4, 90).box(31, 8, 8.4, "flatplug", floor=True)
    zz = z + 14
    f.at().ribbon(
        [
            (px - 0.6, y - 9, zz),
            (px - 1, y + 6, zz),
            (px - 5, y + 14, zz),
            (63, y + 19.6, zz),
            (57, 210.4, zz),
            (44, 211.4, zz),
            (30, 211.6, zz),
            (28, 211.6, zz),
        ],
        24,
        (0, 0, 1),
        4,
    )
    f.at().ribbon(
        [
            (28, 212.4, zz + 12),
            (28, 212.4, zz - 4),
            (28, 211, zz - 15),
            (28, 203, zz - 25),
            (27, 190, zz - 35),
            (23, 179, zz - 43),
            (FDX, 168, zz - 47.6),
            (FDX, 166, zz - 47.8),
        ],
        24,
        (1, 0, 0),
        4,
    )
    f.at(FDX, 164.6, 331.0 + 2.6 + 4.6).box(30, 8, 8.6, "flatplug", floor=True)
    a = kit(arts)
    y, z = lay.at((lay.AUDIO[0] + lay.AUDIO[2]) / 2, 0)
    xa, ya, za = CDAUDIO
    a.at(px + 1, y, z + 0.4).box(6, 9, 9, "plug", floor=True)
    a.at(xa, ya + 4.6, za - 2.6).box(11, 7, 5.2, "plug", floor=True)
    a.at().lead(
        [
            (px + 1, y, z + 8),
            (px + 1, y, z + 20),
            (66, y + 3, z + 32),
            (56, y + 4, z + 33),
            (xa + 2, ya + 10, z + 27),
            (xa, ya + 11.6, z + 14),
            (xa, ya + 7.6, za),
        ],
        1.7,
        "sheath",
        6,
        5,
    )
    return (
        [s.make("bits_scsi", m["inside"])],
        [f.make("bits_fdcable", m["inside"])],
        [a.make("bits_audio", m["inside"])],
    )
