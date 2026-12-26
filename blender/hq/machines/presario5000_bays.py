"""Drive fronts of the Presario 5000 tower: DVD-ROM, CD-RW, floppy, blank and the USB door behind the blue window.
Own frame as in presario5000_case.py; read from photo 05 of listing 407218902937.
"""

import math

import geo

from machines import presario5000_live as live

from machines.presario5000_case import FACE
from machines.xpst_live import slot

FLAP = (0.0, FACE + 4.1, 223.4 + 20.1)  # hinge lines of the diskette flap and of the USB door
DOOR = (74.2, FACE + 0.3, 223.0)

# --- drives, each round its own origin: middle of the fascia, bottom edge --------------------


def optical(m, arts, kind):
    """5.25 inch drive: fascia 146.4 x 41.2, tray door, lamp, pinhole, eject button."""
    w, h = 146.4, 41.2
    out = [geo.box("fascia", (w, 7, h), (0, 3.5, 0), m["cream"], 0.7, 2)]
    no = "" if kind == "dvd" else "2"  # which of the two CD drives this is
    dz, dh = (16.6, 21.4) if kind == "dvd" else (15.6, 22.0)
    c = (0, dz + dh / 2)
    if kind == "dvd":  # flat tray door in a narrow soft groove
        gap = geo.prism("door_gap", geo.rrect(131.6, dh + 1.2, 2.0, 3, *c), "y", -0.08, 1, m["shade"])
        hole = geo.rrect(130.8, dh + 0.4, 1.7, 3, *c)
        door = geo.prism("door", geo.rrect(130.4, dh, 1.6, 3, *c), "y", -1.0, 4.4, m["cream"], 0.5, 1)
    else:  # door with a broad bevel in a sunk frame
        gap = geo.prism("door_gap", geo.rrect(132.4, dh + 2.0, 2.2, 3, *c), "y", -0.08, 1, m["recess"])
        hole = geo.rrect(131.6, dh + 1.2, 2.1, 3, *c)
        rings = [(131.2, dh + 0.8, 2.0, 4.4), (131.2, dh + 0.8, 2.0, -0.1), (131.0, dh + 0.6, 2.0, -0.5), (127.6, dh - 2.6, 1.6, -1.7), (127.0, dh - 3.2, 1.4, -1.8)]
        door = geo.loft("door", [geo.xz(geo.rrect(w1, h1, r1, 3, *c), y) for w1, h1, r1, y in rings], m["cream"])
    geo.cut(out[0], [geo.prism("s", hole, "y", -3, 9, None)], m["shade"])
    geo.cut(gap, [geo.prism("s", hole, "y", -3, 9, None)], m["shade"])
    moving, still = live.drive_tray(m, 4.4, c[1] - 10.85, 7.0)
    out += [gap, *still, *live.tag("tray_cd" + no, door, *moving)]
    x, lx, px = 53.0, (-24.0, 21.0)[kind != "dvd"], (-37.6, 25.2)[kind != "dvd"]
    out.append(geo.prism("ej_gap", geo.rrect(15.0, 6.0, 2.4, 3, x, 7.4), "y", -0.15, 1, m["shade"]))
    out.append(geo.prism("eject", geo.rrect(14.4, 5.4, 2.2, 3, x, 7.4), "y", -1.5, 1, m["cream"], 0.4, 1))
    live.tag("button_cd" + no, out[-1])
    out.append(geo.prism("lens_gap", geo.rrect(7.2, 3.4, 1.4, 2, lx, 7.6 if kind == "dvd" else 7.2), "y", -0.12, 1, m["recess"]))
    out.append(geo.prism("lens", geo.rrect(5.8, 2.1, 0.9, 2, lx, 7.6 if kind == "dvd" else 7.2), "y", -0.2, 1, m["smoke"]))
    live.tag("lamp_cd" + no, out[-1])
    out.append(geo.cylinder("pinhole", 0.8, -0.1, 1, "y", m["void"], (px, 14.2 if kind == "dvd" else 12.4), 10))

    def d(name, w, x, z, y=-0.12):
        rect, asp = arts[name]
        out.append(geo.decal("d_" + name, w, w / asp, (x, y, z), (1, 0, 0), (0, 0, 1), m["decal"], rect))

    d("ej_sm", 4.6, x, 13.0)
    if kind == "dvd":
        d("dvd", 18.0, -1.0, dz + dh / 2, -1.12)
        live.tag("tray_cd", out[-1])
        d("cd", 11.6, 23.4, 8.0)
    else:
        d("cdrw", 13.4, -1.0, dz + dh / 2, -1.9)
        live.tag("tray_cd2", out[-1])
        d("cd", 11.6, -38.2, 8.0)
    return out


def floppy(m):
    """3.5 inch drive: fascia 101.2 x 26, slot with its two flaps, finger recess, lamp, button."""
    face = geo.box("fascia", (101.2, 9, 26.0), (0, 4.5, 0), m["bright2"], 0.6, 2)
    k = m["recess"]
    geo.cut(face, [geo.box("s", (92, 14, 4.6), (0, 4.0, 15.6), None, 0)], k)
    geo.cut(face, [geo.hull("s", [(-19, -3, 2.6), (15, -3, 2.6), (15, -3, 22.6), (-19, -3, 22.6)], [(-16.5, 4.4, 9.0), (13, 4.4, 9.0), (13, 4.4, 20), (-16.5, 4.4, 20)], None)], m["bright2"])
    out = [face, *slot(m, -46, 46, 15.6, 20.2, 9, 62)]
    out.append(geo.box("flap", (91.6, 1.0, 4.4), (0, 3.6, 15.7), m["flap"], 0.2, 1))
    out.append(geo.box("bar", (33.4, 1.2, 3.2), (-1.8, 2.8, 16.3), m["bright2"], 0.3, 1))
    live.tag("flap_fd0", *out[-2:])
    out.append(geo.box("btn_gap", (13.1, 0.3, 6.3), (26.6, -0.1, 2.85), m["shade"], 0))
    out += live.tag("button_fd0", geo.box("btn", (12.6, 3.6, 5.8), (26.6, -0.6, 3.1), m["bright2"], 0.6, 2))
    out += live.tag("lamp_fd0", geo.box("led", (5.2, 0.4, 2.2), (-29.6, -0.05, 5.0), m["smoke"], 0))
    return out


def bays(m, arts):
    """The stack of fronts behind the window, in the chassis: two 5.25 in drives, ledge, floppy, blank and the USB door."""
    out = []

    def put(obs, x, z, y=FACE):
        out.extend(geo.move(o, (x, y, z)) for o in obs)

    put(optical(m, arts, "dvd"), 0, 304.2)
    put(optical(m, arts, "cdrw"), 0, 261.6)
    out.append(geo.box("ledge", (148.4, 6, 10.6), (0, FACE + 3.2, 249.8), m["cream"], 0.5, 1))
    put(floppy(m), -23.8, 223.4)
    out.append(geo.box("blank", (101.2, 5, 25.4), (-23.8, FACE + 3.0, 197.6), m["blank"], 0.5, 1))
    door = geo.box("usb_door", (43.6, 4, 50.4), (52.6, FACE + 2.2, 197.8), m["cream"], 0.6, 2)
    geo.cut(door, [_dish(9.6, 30.8, FACE + 0.2, 223.0)], m["cream"])
    out += live.tag("door_usb", door)
    out += live.usb(m, 74.4, FACE + 4.2, 197.8)
    sheet = geo.box("cage_front", (152, 1.0, 160), (0, FACE + 7.4, 190), m["dark"], 0)
    # openings for the trays' boxes, the diskette drive and the box behind the USB door
    holes = [((137, 24.6), (0, 319.9)), ((137, 24.6), (0, 276.6)), ((94, 6.4), (-23.8, 239.6)), ((43.6, 50.6), (52.7, 197.9))]
    geo.cut(sheet, [geo.box("s", (w, 9, h), (x, FACE + 7.4, z), None, 0) for (w, h), (x, z) in holes], m["dark"])
    out.append(sheet)
    return out


def _dish(r, x, y, z):
    """Finger dimple cutter: a flat dome, its middle on the door's left edge."""
    n = 24
    loops = []
    for q, d in ((1.0, -4.0), (1.0, 0.0), (0.92, 0.7), (0.7, 1.4), (0.35, 1.8)):
        loops.append([geo.Vector((x + r * q * math.cos(2 * math.pi * i / n), y + d, z + r * q * math.sin(2 * math.pi * i / n))) for i in range(n)])
    return geo.loft("s", loops, None)
