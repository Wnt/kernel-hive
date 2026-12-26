"""Loose cables inside the c3700: power, drives and display, disks."""

import math

from machines import c3700_inlayout as ly
from machines.c3700_board import Kit
from machines.dc5800_units import bx

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)


def bunch(k, pts, r, colours, gap=1.7):
    for i, c in enumerate(colours):
        t = 2 * math.pi * i / len(colours)
        o = (gap * math.cos(t), gap * math.sin(t), gap * math.sin(t + 1))
        k.at().lead([tuple(p[j] + o[j] for j in range(3)) for p in pts], r, c, 5, 5)


def cable_power(m, arts):
    """From the supply to the two white sockets of the board and to the disks."""
    k = Kit(arts)
    fx = ly.FACE_X
    for px, py, w, h, _, _ in ly.POWER:
        a, z = ly.spot(px, py)
        da, dh = ly.size(w, h)
        y = ly.REAR - a
        bx(k, fx - 27, fx - 11, y - da / 2, y + da / 2, z - dh / 2, z + dh / 2, "white")
        c = ("wred", "wyellow", "sblack", "worange", "sblack", "wred") if w > 100 else ("sblack", "wyellow", "worange")
        bunch(
            k,
            [
                (fx - 26, y, z),
                (fx - 44, y - 2, z - 4),
                (fx - 70, y - 8, z - 24),
                (-20, y - 24, z - 44),
                (-41, y - 40, z - 56),
            ],
            1.3,
            c,
            3.4,
        )
    bunch(
        k,
        [(-42, 230, 150), (-30, 210, 158), (-40, 176, 150), (-48, 164, 134), (-44, 160, 122)],
        1.1,
        ("wred", "wyellow", "sblack", "sblack", "wblue"),
        2.6,
    )
    bx(k, -54, -42, 156, 170, 108, 131, "sblack")
    return [k.make("bits_power", m["inside"])]


def cable_media(m, arts):
    """Grey ribbon from the board to the DVD drive, and the one of the display."""
    k = Kit(arts)
    fx = ly.FACE_X
    a, z = ly.spot(*ly.HEADERS[1][:2])
    y = ly.REAR - a
    bx(k, fx - 20, fx - 10, y - 28, y + 28, z - 4.4, z + 4.4, "sblack")
    k.at().twist(
        [
            (fx - 20, y, z),
            (fx - 34, y - 6, z - 4),
            (58, y - 60, z - 14),
            (50, y - 130, z - 30),
            (30, 262, 262),
            (0, 236, 286),
            (-10, 218, 314),
            (-10, 209, 318),
        ],
        [Y, Y, Z, Z, Z, (0.6, 0, 1), X, X],
        50,
        "ribbon",
    )
    bx(k, -42, 22, 207, 217, 312, 324, "sblack")
    a, z = ly.spot(*ly.HEADERS[2][:2])
    y = ly.REAR - a
    bx(k, fx - 19, fx - 10, y - 4.4, y + 4.4, z - 18, z + 18, "sblack")
    k.at().twist(
        [(fx - 19, y, z), (fx - 32, y - 2, z), (56, y - 18, z + 6), (40, 176, z - 2), (30, 171, 268)],
        [Z, Z, Z, (0, 0.5, 1), (0, 0.5, 1)],
        32,
        "ribbon",
    )
    return [k.make("bits_ribbon", m["inside"])]


def cable_disk(m, arts):
    """Pleated cable of the disks: from the socket beside the rear corner of the board along the floor to the cage."""
    k = Kit(arts)
    fx = ly.FACE_X
    a, z = ly.spot(*ly.HEADERS[4][:2])
    y = ly.REAR - a
    bx(k, fx - 20, fx - 10, y - 26, y + 26, z - 3.4, z + 3.4, "sblack")
    k.at().twist(
        [
            (fx - 20, y, z),
            (fx - 36, y, z - 1),
            (20, y - 20, 22),
            (-20, y - 90, 19.6),
            (-39, 270, 19.6),
            (-41.5, 190, 20),
            (-46, 150, 34),
            (-47, 146, 58),
            (-45, 150, 70),
        ],
        [Y, Y, (1, 1, 0), (1, 0.4, 0), X, (1, 0, 0.4), (0, 1, 0.5), Y, Y],
        34,
        "ribbon",
    )
    bx(k, -56, -42.2, 156, 171, 46, 100, "sblack")
    return [k.make("bits_scsi", m["inside"])]
