"""Leads of the Xserve G4's desk: Fibre Channel to both controllers of the Xserve RAID below, the display through its adapter, keyboard,
mouse, and mains to the server, both supplies of the RAID and the adapter."""

import geo
import ports

from machines.shared import cinema23_display as cd
from machines.g5 import input as gi
from machines.xserve_raid import rear as raid
from machines.xserveg4 import rear
from machines.shared.apple_pro_input import MOUSE_CORD


def off(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def fibre_plug(m, at, sfp):
    """Copper Fibre Channel plug, contacts to -Y: a tin SFP body with its pull ring, or the smaller HSSDC2 latch plug. ESTIMATE."""
    x, y, z = at
    w, h, ln = (13.4, 8.6, 34) if sfp else (12.6, 6.4, 24)
    out = [geo.box("fc_nose", (w, 12, h), (x, y - 5, z - h / 2), m["bright"], 0.4, 1)]
    s = [
        (w + 0.8, h + 1.6, 1.2, y + 0.8),
        (w + 1.2, h + 2.0, 1.4, y + 2),
        (w + 1.2, h + 2.0, 1.4, y + ln - 6),
        (10, 8.6, 3, y + ln),
        (8.4, 8.0, 3.4, y + ln + 9),
    ]
    out.append(ports.grip("fc_hood", s, m["fcage" if sfp else "fccable"], x, z))
    if sfp:
        out.append(geo.box("fc_ring", (11, 13, 1.4), (x, y + 9, z + h / 2 + 1.0), m["fccable"], 0.6, 1))
    else:
        out.append(geo.box("fc_latch", (5.2, 15, 1.2), (x, y + 8, z + h / 2 + 1.2), m["fccable"], 0.5, 1))
    return out, (x, y + ln + 8, z)


def fibre(m, unit, rack, ends=None):
    """The data sheet of the pair: port by port, the left one to the upper controller. `ends`: SFP sockets of another server's card."""
    out, sock = [], raid.sockets()
    for i, k in enumerate("ab"):
        p, a = fibre_plug(m, off(unit, ends[i] if ends else rear.socket(f"fc{i}")), bool(ends))
        q, b = fibre_plug(m, off(rack, off(sock[f"sfp_{k}"], (0, 0, 46))), True)
        out += p + q
        dy, sx = 40 + 16 * i, 14 * i
        low = b[2] - (6 if i else 2)
        out.append(geo.tube("fccord", [a, (a[0], a[1] + dy * 0.7, a[2] - 3), (a[0] - sx * 0.4, a[1] + dy, a[2] - 34), (a[0] + 4 - sx, a[1] + dy * 0.8, (a[2] + low) / 2), (a[0] + 14 - sx, a[1] - 14, low + 10),
                                       ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 + 30, low), (b[0] + 2, b[1] + 46, low), (b[0], b[1] + 18, b[2]), b], 3.3, m["fccable"], 6, 6))  # fmt: skip
    return out


def black_mains(m, at, lying, path):
    """Black C13 plug at a socket and its lead over `path`."""
    plug = ports.iec_plug(m, 0, 0, 0, mat="cord")
    if lying:
        geo.move(plug, (0, 0, 0), (0, 90, 0))
    geo.move(plug, at)
    x, y, z = at
    return [plug, geo.tube("mains", [(x, y + 57, z), (x, y + 70, z - 10), *path], 3.6, m["cord"], 6, 6)]


def raid_mains(m, rack):
    """Leads of the two power supplies of the Xserve RAID."""
    out = []
    for i, name in enumerate(("mains_left", "mains_right")):
        x, y, z = off(rack, off(raid.sockets()[name], (0, 0, 46)))
        s = 1 if i == 0 else -1
        out += black_mains(
            m,
            (x, y, z),
            True,
            [
                (x + s * 10, y + 100, 52),
                (x + s * 14, y + 150, 50),
                (x + s * 14, y + 206, 24),
                (x + s * 12, y + 240, 3.8),
                (x + s * 16, y + 330, 3.7),
                (x + s * 16, y + 400, 3.7),
            ],
        )
    return out


def cables(m, unit, rack, mon, keys, mouse, box):
    c, out = m["cable"], []

    def seat(parts, at, turn=0.0):
        out.extend(geo.move(o, at, (0, 0, turn)) for o in parts)

    def upright(parts, at):
        for o in parts:
            geo.move(o, (0, 0, 0), (0, 90, 0))
            out.append(geo.move(o, at))

    out += fibre(m, unit, rack)
    left = rack[0] - 257.0
    # keyboard to the right-hand USB port of the server
    k = off(keys, gi.CORD)
    x, y, z = off(unit, rear.socket("usb1"))
    upright(gi.usb_plug(m), (x, y, z))
    out.append(geo.tube("kbdcord", [(k[0], k[1] + 6, k[2]), (k[0], k[1] + 20, 6), (k[0] + 40, k[1] + 34, 2.1), (-150, k[1] + 46, 2.1), (left - 24, -110, 2.1), (left - 16, 60, 2.1), (left - 14, 330, 2.1),
                                    (left + 20, 396, 2.1), (left + 110, 436, 2.1), (x - 34, y + 74, 2.4), (x - 6, y + 70, 40), (x, y + 64, z - 40), (x, y + 41, z)], 2.0, c, 6, 7))  # fmt: skip
    # mouse to the right-hand port of the keyboard
    px, py, pz = off(keys, gi.USB_R)
    seat(gi.usb_plug(m), (px, py + 0.5, pz))
    w = off(mouse, MOUSE_CORD)
    out.append(geo.tube("mousecord", [(px, py + 41, pz), (px + 6, py + 52, 4), (px + 60, py + 58, 1.9), (px + 190, py + 50, 1.9), (w[0] - 26, w[1] + 62, 1.9), (w[0] - 4, w[1] + 36, 1.9), (w[0], w[1] + 14, 6), w], 1.7, c, 6, 7))  # fmt: skip
    # the display's own lead to the adapter, whose front looks to the left
    e = off(mon, cd.cord_at())
    f = off(mon, cd.cord_at(34))
    s = (box[0] - cd.BOX[1] / 2 - 0.5, box[1] - cd.SOCKET_X, cd.SEAM)
    for o in cd.adc_plug(m):
        out.append(geo.move(o, s, (0, 0, -90)))
    out.append(geo.tube("adccord", [e, f, (f[0] + 8, f[1] + 12, f[2] - 40), (f[0] + 34, f[1] + 6, 16), (f[0] + 78, f[1] + 10, 5), (f[0] + 98, f[1] + 60, 4.8), (f[0] + 80, s[1] - 24, 4.8), (s[0] - 96, s[1] - 14, 5),
                                    (s[0] - 88, s[1] - 1, 9), (s[0] - 60, s[1], 17), (s[0] - 43, s[1], s[2])], 4.6, m["c_cord"], 7, 7))  # fmt: skip
    # the adapter's captive lead parts into DVI and USB
    a = (box[0] - cd.BOX[1] / 2 + 6, box[1] - cd.LEAD_X, cd.SEAM)
    dx, dy, dz = off(unit, rear.socket("dvi"))
    j = (left + 150, 452, 5.0)
    out.append(
        geo.tube(
            "dvilead",
            [
                a,
                (a[0] - 20, a[1], a[2] - 1),
                (a[0] - 44, a[1] + 8, 7),
                (a[0] - 50, a[1] + 40, 4.4),
                (a[0] + 10, a[1] + 108, 4.4),
                (left - 20, 470, 4.4),
                (j[0] - 22, j[1], 4.6),
                (j[0], j[1], j[2]),
            ],
            4.2,
            c,
            7,
            7,
        )
    )
    out.append(geo.move(geo.box("breakout", (32, 15, 10), (0, 0, -5), c, 3.5, 2), (j[0] + 10, j[1], j[2])))
    seat(gi.dvi_plug(m), (dx, dy, dz))
    out.append(
        geo.tube(
            "dvicord",
            [
                (j[0] + 24, j[1] + 3, 5),
                (j[0] + 90, j[1] + 16, 4),
                (dx - 40, dy + 96, 5),
                (dx - 8, dy + 96, 40),
                (dx, dy + 88, dz - 40),
                (dx, dy + 72, dz - 5),
                (dx, dy + 57, dz),
            ],
            3.6,
            c,
            7,
            7,
        )
    )
    ux, uy, uz = off(unit, rear.socket("usb0"))
    upright(gi.usb_plug(m), (ux, uy, uz))
    out.append(
        geo.tube(
            "usbcord",
            [
                (j[0] + 24, j[1] - 3, 5),
                (j[0] + 50, j[1] - 6, 3),
                (ux - 16, uy + 84, 3),
                (ux + 2, uy + 80, 40),
                (ux, uy + 64, uz - 36),
                (ux, uy + 41, uz),
            ],
            2.4,
            c,
            6,
            7,
        )
    )
    # mains
    x, y, z = off(unit, rear.socket("mains"))
    out += black_mains(
        m,
        (x, y, z),
        True,
        [
            (x + 6, y + 70, 110),
            (x + 8, y + 62, 24),
            (x + 2, y + 74, 4.6),
            (x - 10, y + 104, 3.7),
            (x - 13, y + 122, 3.7),
        ],
    )
    out += raid_mains(m, rack)
    p = (box[0] - cd.INLET, box[1] + cd.BOX[0] / 2 - 6, cd.SEAM + 1)
    hood = [
        (15.5, 15.5, 4, p[1]),
        (16, 16, 4.4, p[1] + 6.4),
        (16, 16, 4.4, p[1] + 20),
        (12, 12, 5, p[1] + 26),
        (7.4, 7.4, 3.6, p[1] + 36),
    ]
    out.append(ports.grip("adapter_plug", hood, c, p[0], p[2]))
    out.append(
        geo.tube(
            "mains",
            [
                (p[0], p[1] + 35, p[2]),
                (p[0], p[1] + 50, 14),
                (p[0] - 4, p[1] + 74, 4),
                (p[0] - 10, p[1] + 120, 3.6),
                (p[0] - 12, p[1] + 150, 3.6),
            ],
            3.2,
            c,
            7,
            6,
        )
    )
    return out
