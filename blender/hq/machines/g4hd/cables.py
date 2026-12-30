"""Leads of the desk: the display's own ADC lead to the graphics card, keyboard to the display, mouse to the keyboard, mains to the tower."""

import geo
import ports

from machines.shared import apple_pro_input as pro
from machines.shared import cinema23_display as cd
from machines.g4hd import rear


def off(p, q):
    return tuple(a + b for a, b in zip(p, q, strict=True))


def cables(m, unit, mon, keys, mouse):
    c, out = m["k_cord"], []
    # the display's lead: picture, USB and mains in one
    e, f = off(mon, cd.cord_at()), off(mon, cd.cord_at(34))
    s = off(unit, (-rear.ADC_U, rear.SLOT_Y + 5.0, rear.CARD_Z))
    for o in cd.adc_plug(m):
        out.append(geo.move(o, s, (0, 0, 180)))
    out.append(geo.tube("adccord", [e, f, (f[0] + 6, f[1] + 14, f[2] - 40), (f[0] + 24, f[1] + 34, 16), (f[0] + 70, f[1] + 76, 5), (f[0] + 160, f[1] + 150, 4.8), (s[0] - 160, s[1] + 118, 4.8),
                                    (s[0] - 40, s[1] + 128, 12), (s[0] - 6, s[1] + 122, 90), (s[0], s[1] + 104, s[2] - 60), (s[0], s[1] + 74, s[2] - 8), (s[0], s[1] + 43, s[2])], 4.6, m["c_cord"], 6, 3))  # fmt: skip
    # keyboard to the inner USB port of the display
    k = off(keys, pro.CORD)
    u = off(mon, cd.point(*cd.usb_at(1)))
    plug = pro.usb_plug(m)
    for o in plug:
        geo.move(cd.lean(o), u)
    out += plug
    x, y, z = off(mon, cd.point(cd.usb_at(1)[0], cd.usb_at(1)[1] + 44, cd.usb_at(1)[2]))
    out.append(geo.tube("kbdcord", [(k[0], k[1] - 2, k[2]), (k[0], k[1] + 14, 8), (k[0] + 30, k[1] + 34, 2.4), (k[0] + 110, k[1] + 70, 2.4), (x - 20, mon[1] - 30, 2.4), (x - 4, mon[1] + 60, 2.4),
                                    (x, y + 40, 6), (x + 2, y + 44, 60), (x, y + 22, z - 18), (x, y, z)], 2.0, c, 6, 3))  # fmt: skip
    # mouse to the keyboard's right-hand port
    px, py, pz = off(keys, pro.USB_R)
    plug = pro.usb_plug(m)
    for o in plug:
        geo.move(o, (px + 0.8, py, pz), (0, 0, -90))
    out += plug
    w = off(mouse, pro.MOUSE_CORD)
    out.append(geo.tube("mousecord", [(px + 44, py, pz), (px + 58, py + 1, pz - 3), (px + 84, py + 12, 2.0), (w[0] - 6, w[1] + 78, 2.0), (w[0] + 14, w[1] + 46, 2.0), (w[0] + 3, w[1] + 16, 6), w], 1.7, c, 6, 3))  # fmt: skip
    # mains lead of the tower, off to the wall
    p = off(unit, (-rear.POWER[0], rear.surf(*rear.POWER) - rear.INLET_Y + 1.6, rear.POWER[1]))
    st = [
        (23.5, 16.5, 3, p[1] - 6),
        (23.5, 16.5, 3, p[1] + 3),
        (25, 19.5, 4, p[1] + 3.2),
        (25, 19.5, 4, p[1] + 17),
        (21.5, 17.5, 5, p[1] + 22),
        (14, 14, 6, p[1] + 35),
        (10, 10, 4.8, p[1] + 38),
        (8.4, 8.4, 4, p[1] + 58),
    ]
    out.append(ports.grip("iecplug", st, m["c_white"], p[0], p[2]))
    x, y, z = p
    out.append(
        geo.tube(
            "mains",
            [
                (x, y + 57, z),
                (x, y + 72, z - 8),
                (x - 4, y + 88, z - 70),
                (x - 6, y + 86, 60),
                (x - 8, y + 92, 12),
                (x - 20, y + 110, 3.8),
                (x - 50, y + 128, 3.7),
            ],
            3.6,
            m["c_white"],
            6,
            3,
        )
    )
    return out
