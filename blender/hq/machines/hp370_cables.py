"""Cords of the HP 9000 Model 370 set, by HP's installation reference: video and HP-HIL as drawn there, the disc on the interface
board's own cable. Desk millimetres. How they lie on the desk is an estimate."""

import math

import geo
import ports as pt
from machines import hp370_desk as hd
from machines import hp370_disk as disk
from machines import hp370_layout as L
from machines import hp370_monitor as mon
from machines import hp370_rear as rear
from machines.hp370_case import bx

FLOOR = 3.0


def moved(parts, at):
    return [geo.move(o, at) or o for o in parts]


def hil_plug(m, x, z, y, dots, way=1):
    """HP-HIL plug: a steel jacket on a clear 4-way modular plug; one or two black dots on the cord behind it."""
    a, b = sorted((y - 5, y + 17))
    out = [
        bx(x - 5.9, x + 5.9, a, b, z - 4.2, z + 4.2, m["steel"], 0.5, 1, "hilplug"),
        bx(x - 3.4, x + 3.4, y + 4, y + 15, z + 4.0, z + 5.4, m["clear"], 0.4, 1, "latch"),
    ]
    out.append(pt.grip("hilneck", [(6.4, 4.6, 2, y + 16), (6.0, 4.4, 2, y + 22)], m["cable"], x, z))
    for i in range(dots):
        out.append(geo.cylinder("dots", 1.5, z + 2.0, z + 2.5, "z", m["black"], (x, y + 26 + 5 * i), 8))
    return out


def bnc_plug(m, x, z, y):
    c = pt.circle
    s = [(c(7.2, 14), y + 4.0), (c(7.2, 14), y + 16), (c(6.2, 14), y + 17), (c(5.0, 14), y + 18), (c(5.0, 14), y + 25)]
    return [
        pt.turned("bncplug", s, m["steel"], x, z, True, True),
        pt.grip("bncboot", [(8.4, 8.4, 4.1, y + 24), (7.6, 7.6, 3.7, y + 38)], m["dark"], x, z),
    ]


def mains_plug(m, x, y, z, turn):
    """Moulded three-pin plug at the free end of a mains cord, lying on the desk."""
    out = [pt.grip("mplug", [(24, 24, 6, 0), (24, 24, 6, 14), (18, 18, 6, 26), (10, 10, 4.5, 34)], m["dark"])]
    out += [bx(a - 0.8, a + 0.8, -16, 0, 1.0, 7.0, m["plate"], 0, 1, "pin") for a in (-6.3, 6.3)]
    out.append(geo.cylinder("pin", 2.3, -18, 0, "y", m["steel"], (0, -5.5), 10))
    return [geo.move(o, (x, y, z), (0, 0, turn)) or o for o in out]


def coil(m, a, b, z, r=6.2, turns=24, wire=2.1):
    """The coiled part of the keyboard cord from a to b (x, y), lying on the desk."""
    n = 6
    d = (b[0] - a[0], b[1] - a[1])
    ln = math.hypot(*d)
    u = (d[0] / ln, d[1] / ln)
    pts = []
    for i in range(turns * n + 1):
        t = i / (turns * n)
        q = 2 * math.pi * i / n
        sag = 5.0 * math.sin(math.pi * t)
        s = r * math.cos(q)
        pts.append(
            (a[0] + d[0] * t - u[1] * s + u[1] * sag, a[1] + d[1] * t + u[0] * s - u[0] * sag, z + r * math.sin(q))
        )
    return geo.tube("coil", pts, wire, m["cable"], 4, 1)


def build(m, leads=True):
    """`leads`: with those that end in the computer; the openable version goes without them, only the disc's plug stays."""
    c, k = m["cable"], m["dark"]
    sx, sy, sz = L.SPU_AT
    dx, dy, dz = L.DISK_AT
    mx, my, _ = L.MON_AT
    Y = sy + L.YP
    out = moved(rear.terminator(m), L.SPU_AT) if leads else []
    b = my + mon.BACK - 11.0 + 1.2
    # high-speed HP-IB cable from the interface board to the drive below
    ax, az = sx + rear.CLAMP[0], sz + rear.CLAMP[1]
    px, pz, py = dx + disk.x_(566), dz + disk.z_(68), dy + disk.Y
    out.append(
        pt.grip(
            "ibplug",
            [(56, 17, 3, py + 9.4), (56, 17, 3, py + 22), (44, 17, 3, py + 34), (17, 16, 4, py + 52)],
            k,
            px,
            pz,
        )
    )
    for s in (-1, 1):
        out.append(geo.cylinder("ibscrew", 3.6, py + 8, py + 28, "y", m["steel"], (px + s * 23.5, pz), 10))
    if leads:
        out.append(geo.tube("ibcable", [(px, py + 50, pz), (px, py + 78, pz), (px + 14, py + 118, pz - 8), (px + 58, py + 150, pz + 14), (ax + 16, Y + 62, az - 50), (ax + 12, Y + 46, az - 12), (ax + 3, Y + 24, az),
                                        (ax, Y + 9, az)], 5.0, m["hpib"], 10, 4))  # fmt: skip
        # video: three coaxial cords in one bundle
        zs = sz + L.pz(587)
        for i, (p, q) in enumerate(zip((893, 992, 1091), (0.322, 0.3855, 0.449), strict=True)):
            x0, x1, z1 = sx + L.px(p), mx + mon.fx(q), mon.fz(0.803) + 2
            o = (i - 1) * 6.6
            out += bnc_plug(m, x0, zs, Y) + bnc_plug(m, x1, z1, b)
            out.append(geo.tube("rgb", [(x0, Y + 36, zs), (x0, Y + 58, zs - 3), (x0 - 12 + o * 0.4, Y + 92, zs - 50), (x0 - 40 + o, Y + 116 + o * 0.6, 34), (120 + o, Y + 122 + o, 3.4), (20, Y + 124 + o, 3.4),
                                        (-60 + o, Y + 126 + o, 6), (x1 + 34, Y + 140 + o * 0.6, 40), (x1 + 6, b + 72, z1 - 26), (x1, b + 52, z1 - 3), (x1, b + 36, z1)], 3.2, k, 6, 3))  # fmt: skip
    # HP-HIL and sound: from the rear, through the gap beside the monitor, to the extension module
    bxs = [L.BOX_AT[0] + w for w in hd.ways()]
    by, bz = L.BOX_AT[1] + L.BOX[1] / 2, 11.4
    if leads:
        x0, z0 = sx + L.px(790), sz + L.pz(153)
        out += hil_plug(m, x0, z0, Y, 2) + hil_plug(m, bxs[1], bz, by, 1)
        out.append(geo.tube("hilcord", [(x0, Y + 20, z0), (x0, Y + 40, z0 - 1), (x0 - 10, Y + 66, z0 - 40), (x0 - 60, Y + 84, 90), (x0 - 130, Y + 78, 8), (100, Y + 58, FLOOR), (72, Y + 10, FLOOR), (69, 60, FLOOR), (69, -100, FLOOR),
                                        (74, -168, FLOOR), (100, -183, FLOOR + 1), (bxs[1], by + 30, bz - 2), (bxs[1], by + 20, bz)], 2.3, c, 6, 3))  # fmt: skip
        x0, z0 = sx + L.px(687), sz + L.pz(157)
        out.append(
            pt.grip(
                "rcaplug",
                [(9.4, 9.4, 4.6, Y + 1.5), (9.4, 9.4, 4.6, Y + 16), (8, 8, 3.9, Y + 17), (7, 7, 3.4, Y + 34)],
                k,
                x0,
                z0,
            )
        )
        out.append(
            pt.grip("jackplug", [(8, 8, 3.9, by + 1.2), (8, 8, 3.9, by + 16), (5, 5, 2.4, by + 24)], k, bxs[2], bz)
        )
        out.append(geo.tube("sound", [(x0, Y + 32, z0), (x0, Y + 52, z0 - 2), (x0 - 16, Y + 78, z0 - 46), (x0 - 74, Y + 96, 84), (x0 - 150, Y + 88, 8), (96, Y + 66, FLOOR), (64, Y + 14, FLOOR), (62, 60, FLOOR), (62, -100, FLOOR),
                                      (66, -172, FLOOR), (84, -190, FLOOR + 1), (bxs[2] - 1, by + 32, bz - 3), (bxs[2], by + 22, bz)], 1.9, k, 5, 3))  # fmt: skip
    # keyboard cord with its coil, and the mouse on the keyboard's other socket
    kx, ky, _ = L.KBD_AT
    ky += L.KD / 2 - 7.4
    x0 = kx + hd.SOCK[1]
    out += hil_plug(m, x0, hd.SOCKZ, ky, 1) + hil_plug(m, bxs[0], bz, by, 2)
    out.append(
        geo.tube(
            "kcord",
            [(x0, ky + 20, hd.SOCKZ), (x0 + 2, ky + 34, hd.SOCKZ - 3), (x0 + 18, ky + 44, 9), (x0 + 38, -164, 8.6)],
            2.3,
            c,
            6,
            3,
        )
    )
    out.append(coil(m, (x0 + 38, -166), (36, -166), 8.6))
    out.append(
        geo.tube(
            "kcord",
            [
                (36, -160, 8.6),
                (52, -164, 4),
                (90, -178, FLOOR),
                (130, -184, FLOOR),
                (bxs[0] - 2, by + 34, bz - 4),
                (bxs[0], by + 20, bz),
            ],
            2.3,
            c,
            6,
            3,
        )
    )
    x0 = kx + hd.SOCK[0]
    out += hil_plug(m, x0, hd.SOCKZ, ky, 2)
    ux, uy, _ = L.MOUSE_AT
    a = math.radians(L.MOUSE_TURN)
    fx, fy = ux - math.sin(a) * L.MUL / 2, uy + math.cos(a) * L.MUL / 2
    out.append(geo.tube("mcord", [(fx, fy - 2, 5.0), (fx + 1, fy + 8, 4.6), (fx - 8, fy + 20, FLOOR), (62, -262, FLOOR), (52, -226, FLOOR), (30, -196, FLOOR), (-40, -187, FLOOR), (-110, -184, FLOOR), (x0 + 12, ky + 37, 6),
                                  (x0 + 1, ky + 30, hd.SOCKZ - 3), (x0, ky + 20, hd.SOCKZ)], 2.3, c, 6, 3))  # fmt: skip
    # mains
    if leads:
        x0, z0 = sx + L.px(1544), sz + L.pz(527)
        out += moved(rear.cord(m), L.SPU_AT)
        out.append(
            geo.tube(
                "accord",
                [
                    (x0, Y + 56, z0),
                    (x0, Y + 72, z0 - 6),
                    (x0 - 4, Y + 92, z0 - 70),
                    (x0 - 10, Y + 98, 30),
                    (x0 - 2, Y + 108, 4.4),
                    (x0 + 60, Y + 138, 4.4),
                    (x0 + 118, Y + 140, 7),
                    (x0 + 142, Y + 139, 12),
                ],
                4.2,
                k,
                7,
                3,
            )
        )
        out += mains_plug(m, x0 + 172, Y + 138, 12, 90)
    x0, z0, yy = dx + disk.x_(1449), dz + disk.z_(472), dy + disk.Y
    out.append(pt.iec_plug(m, x0, z0, yy, mat="dark"))
    out.append(
        geo.tube(
            "accord",
            [
                (x0, yy + 56, z0),
                (x0, yy + 74, z0 - 4),
                (x0 + 8, yy + 98, 12),
                (x0 + 30, yy + 124, 4.4),
                (x0 + 90, yy + 148, 4.4),
                (x0 + 142, yy + 158, 7),
                (x0 + 162, yy + 158, 12),
            ],
            4.2,
            k,
            7,
            3,
        )
    )
    out += mains_plug(m, x0 + 192, yy + 158, 12, 90)
    x0, z0 = mx + mon.fx(0.165), mon.fz(0.803)
    out.append(pt.iec_plug(m, x0, z0, b, mat="dark"))
    out.append(
        geo.tube(
            "accord",
            [
                (x0, b + 56, z0),
                (x0, b + 66, z0 - 8),
                (x0 - 2, b + 72, 70),
                (x0 - 14, b + 60, 12),
                (x0 - 30, b + 40, 4.4),
                (x0 - 90, b + 30, 4.4),
                (x0 - 150, b + 32, 7),
                (x0 - 168, b + 32, 12),
            ],
            4.2,
            k,
            7,
            3,
        )
    )
    out += mains_plug(m, x0 - 198, b + 32, 12, -90)
    return out
