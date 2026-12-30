"""Desk set of the SIMATIC IPC427C: HP's KU-0316 USB keyboard, HP's optical mouse on USB and the leads. The box is sold
without them, so the make is a free choice; HP goes with the stand-in L1950g monitor beside it. Keyboard and mouse are the
models of the dc5800 set, imported, not copied. Sources and estimates: sources.md.

Desk frame and origin are those of the SIMATIC box (`simatic/model.py`), front -Y, millimetres. The places of the sockets come from
`simatic/ports.py` and, for the monitor, from `dc5800/lcd.py`, turned as `simatic/spec.json` stands the monitor.
"""

import math

import commodore as cbm
import geo
import pipeline as pl
from machines.ultra20 import ports as up

from machines.dc5800 import art as print_art
from machines.dc5800 import kbd
from machines.dc5800 import lcd
from machines.dc5800 import mouse as mice
from machines import paint
from machines.set_simatic import art as own_art
from machines.simatic import case
from machines.simatic import ports as box
from machines.dc5800.model import lead
from machines.simatic.model import UNIT

# keyboard and mouse: place on the table and turn in degrees (positive as the monitor is turned)
KEYS, KEYS_TURN = (-400.0, -262.0, 0.0), math.degrees(0.12)
MOUSE, MOUSE_TURN = (-95.0, -268.0, 0.0), 184.0
MON_AT, MON_TURN = (-432.0, 60.0, 0.0), math.degrees(0.2)  # "with" in simatic/spec.json
MON_FOOT = (0.0, -90.0, 0.0)  # mon_l1950g/model.py

FRONT = UNIT[1]  # front face of the box
USB_KEYS, USB_MOUSE = box.USB[1], box.USB[3]  # the two lower sockets
USB_LIP = 0.25  # the socket's shell stands this far out of the front
DVI_X, DVI_Z = UNIT[0] + box.DVI[0], UNIT[2] + box.DVI[1]
# DVI plug: how far its mating face stands out from the face the socket is built on. The hood then clears the
# box's jack posts (7.5 out) and the monitor's socket shell (5.4 out) by a few tenths.
SEAT_BOX, SEAT_MON = 2.0, 0.0
DVI_LEN = 48.0  # mating face to where the cord leaves
MON_DVI = (-64.0, 45.0, lcd.CEIL)  # socket in the monitor's own frame, facing down


def art(a):
    return own_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "black": pl.material("black", "#1e1f23", 0.5, normal=0.2, **g),
        "silver": pl.material("silver", "#abaeb1", 0.42, 0.3, normal=0.04, speck=f"{a}/d5_flake.png", **g),
        "steel": pl.material("steel", "#c6c6c2", 0.32, 0.8),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/sset_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/sset_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.42, tex=f"{a}/sset_plates.png"),
    }
    m["print"] = m["plate"]
    for n, c in print_art.SWATCH.items():  # all end up in `plate`, see commodore.swatch
        m[n] = pl.material(n, c, 0.5)
    return m


def spin(x, y, deg):
    a = math.radians(deg)
    return x * math.cos(a) - y * math.sin(a), x * math.sin(a) + y * math.cos(a)


def stand(parts, at, deg):
    for p in parts:
        geo.move(p, at, (0, 0, deg))
    return parts


def on_table(at, deg, pts):
    """Points of a device's own frame, on the desk."""
    return [(spin(x, y, deg)[0] + at[0], spin(x, y, deg)[1] + at[1], z + at[2]) for x, y, z in pts]


def on_monitor(pts):
    """Points of the monitor's frame (before mon_l1950g moves the foot to the origin), on the desk."""
    return on_table(MON_AT, MON_TURN, [(x, y + MON_FOOT[1], z) for x, y, z in pts])


def knob(m, x):
    """Knurled thumbscrew behind the hood, its screw running through into the jack post."""
    def star(r):
        return [((r - 0.22 * (i % 2)) * math.cos(math.tau * i / 28), (r - 0.22 * (i % 2)) * math.sin(math.tau * i / 28)) for i in range(28)]

    st = [(star(2.4), 23.6), (star(3.2), 24.4), (star(3.2), 34.4), (star(2.6), 35.4)]
    ob = geo.loft("dknob", [geo.xz([(a + x, b) for a, b in p], y) for p, y in st], m["black"])
    geo.shade(ob, math.radians(30))
    return [ob, geo.cylinder("dshaft", 1.5, 4.6, 23.8, "y", m["steel"], (x, 0), 10)]


def dvi_plug(m, arts, screws):
    """DVI-D cable plug: mating face at the origin, body towards +Y, thickness along z. Pins and blade are drawn on the
    insert. The nose fits inside both sockets (24.4 x 7.2 mm openings); hood and relief ESTIMATE."""
    nose = up.chamfer(0, 0, 23.8, 6.7, 0.7, 1.6)
    inner = up.chamfer(0, 0, 23.0, 5.9, 0.6, 1.4)
    loops = [geo.xz(inner, 1.6), geo.xz(inner, 0.0), geo.xz(nose, 0.0), geo.xz(nose, 6.2)]
    out = [geo.loft("dnose", loops, m["steel"], False, False)]
    out.append(geo.decal("dpins", 23.0, 6.4, (0, 1.6, 0), (1, 0, 0), (0, 0, 1), m["plate"], arts["dvipins"][0]))

    def ring(w, h, r, y):
        return geo.xz(geo.rrect(w, h, r, 3), y)

    hood = [ring(37.6, 13.4, 3.0, 5.8), ring(39.0, 14.6, 3.6, 6.6), ring(39.0, 14.6, 3.6, 21.6), ring(36.4, 14.0, 4.0, 23.2),
            ring(24.6, 13.2, 4.0, 23.6), ring(21.0, 12.4, 5.0, 31.0), ring(12.6, 11.0, 5.0, 36.0)]  # fmt: skip
    ob = geo.loft("dhood", hood, m["black"])
    geo.shade(ob, math.radians(38))
    out.append(ob)
    ribs = []
    for i, y in enumerate((36.0, 39.2, 42.4, 45.6)):  # ribbed strain relief
        r = 5.4 - 0.35 * i
        ribs += [(r, y - 0.1), (r, y + 1.9), (r - 0.9, y + 2.1), (r - 0.9, y + 3.0)]
    ribs[-1] = (ribs[-1][0], DVI_LEN)
    loops = [geo.xz([(r * math.cos(math.tau * i / 14), r * math.sin(math.tau * i / 14)) for i in range(14)], y) for r, y in ribs]
    ob = geo.loft("drelief", loops, m["black"])
    geo.shade(ob, math.radians(38))
    out.append(ob)
    for s in (-1, 1):
        out += knob(m, s * screws)
    return out


def usb_front(m, arts, at, cord):
    """USB plug seated in a front socket of the box."""
    x, z = at
    return stand(up.usb_plug(m, arts, cord, "cord"), (UNIT[0] + x, FRONT - USB_LIP, UNIT[2] + z), 180)


def routes():
    """Centre lines of the three leads, from the device to the box."""
    # keyboard: out of its rear boot, along behind it, over the video lead, round in front of the box
    kx, ky, kz = kbd.CORD
    x, z = UNIT[0] + USB_KEYS[0], UNIT[2] + USB_KEYS[1]
    keys = on_table(KEYS, KEYS_TURN, [(kx, ky + 7, kz), (kx + 0.5, ky + 14, kz - 0.5), (kx + 5, ky + 25, 7), (kx + 20, ky + 35, 2.2), (kx + 66, ky + 40, 2.1)])
    keys += [(-290, -117, 2.1), (-228, -110, 2.1), (-202, -110, 2.6), (-182, -111, 6.5), (-163, -111, 9.6), (-144, -112, 8), (-124, -116, 2.8), (-96, -121, 2.1),
             (-55, -126, 2.1), (-24, -138, 2.3), (-7, -145, 6), (x - 0.3, -142, 21), (x, -130, 35), (x, -121, z), (x, FRONT - USB_LIP - 46.5, z)]  # fmt: skip
    # mouse
    mx, my, mz = mice.CORD
    x = UNIT[0] + USB_MOUSE[0]
    mouse = on_table(MOUSE, MOUSE_TURN, [(mx, my + 1, mz), (mx, my - 9, mz - 1.8), (mx - 0.5, my - 21, 3.6)])
    mouse += [(-94, -172, 1.7), (-82, -169, 1.7), (-64, -175, 1.7), (-44, -181, 1.7), (-22, -180, 1.7), (-1, -176, 1.7), (14, -168, 4), (x - 1.2, -153, 18), (x, -137, 33),
              (x, -123, z), (x, FRONT - USB_LIP - 46.5, z)]  # fmt: skip
    # video: down from the monitor, over its foot tray, along the table and up into the box from the front
    sx, sy, sz = MON_DVI
    top = sz - SEAT_MON - DVI_LEN
    video = on_monitor([(sx, sy, top + 0.5), (sx, sy + 0.5, top - 14), (sx + 3, sy + 4, 76), (sx + 14, sy + 9, 42), (sx + 34, sy + 13, 22),
                        (-2, 59, 13), (60, 57, 13), (100, 55, 15.5), (121, 53, 19), (137, 51, 17.6), (152, 49, 10), (170, 46, 4.2), (192, 40, 3.6)])  # fmt: skip
    end = FRONT - SEAT_BOX - DVI_LEN
    video += [(-204, 24, 3.6), (-183, -24, 3.6), (-171, -76, 3.6), (-159, -122, 3.6), (-134, -148, 3.6), (-99, -156, 3.6),
              (-72, -155, 4), (-52, -150, 9), (-40, -141, 22), (-34.6, -131, 34), (DVI_X, -123, 38.2), (DVI_X, end + 0.5, DVI_Z)]  # fmt: skip
    return keys, mouse, video


def cables(m, arts):
    keys, mouse, video = routes()
    out = usb_front(m, arts, USB_KEYS, 2.1) + usb_front(m, arts, USB_MOUSE, 1.7)
    out += stand(dvi_plug(m, arts, 16.2), (DVI_X, FRONT - SEAT_BOX, DVI_Z), 180)
    plug = dvi_plug(m, arts, 16.4)  # the monitor's jack nuts stand 16.4 mm off the middle
    sx, sy, sz = MON_DVI
    for p in plug:
        geo.move(p, (sx, sy + MON_FOOT[1], sz - SEAT_MON), (-90, 0, 0))  # looks down, as the socket
    out += stand(plug, MON_AT, MON_TURN)
    out.append(lead("kcord", keys, 2.0, m["cord"], 8, 4.5))
    out.append(lead("mcord", mouse, 1.6, m["cord"], 8, 4.5))
    out.append(lead("vcord", video, 3.6, m["cord"], 10, 4.5))
    return out


def far_solids(m):
    k = m["black"]
    out = stand(kbd.far_keys(k), KEYS, KEYS_TURN) + stand(mice.far(k), MOUSE, MOUSE_TURN)
    keys, mouse, video = routes()
    for pts, r in ((keys, 2.3), (mouse, 1.9), (video, 3.8)):  # on the same centre lines, so that the bake finds them
        out.append(lead("f", pts, r, k, 3, 16))
    out.append(geo.box("f", (39, 40, 14), (DVI_X, FRONT - 30, DVI_Z - 7), k, 0))
    for x, z in (USB_KEYS, USB_MOUSE):
        out.append(geo.box("f", (15, 34, 8), (UNIT[0] + x, FRONT - 20, UNIT[2] + z - 4), k, 0))
    mon = geo.box("f", (39, 14, 40), (0, 0, -40), k, 0)
    sx, sy, sz = MON_DVI
    geo.move(mon, (sx, sy + MON_FOOT[1], sz - 6))
    return out + stand([mon], MON_AT, MON_TURN)


def build(a, arts):
    m = materials(a)
    keys, mouse, cords = kbd.keyboard(m, arts), mice.mouse(m, arts), cables(m, arts)
    case.outward([p for p in cords if p.name.startswith(("dnose", "dhood", "drelief", "dknob"))])
    for group in (keys, mouse, cords):
        cbm.swatch(group, arts["swatch"], m["plate"])
    stand(keys, KEYS, KEYS_TURN)
    stand(mouse, MOUSE, MOUSE_TURN)
    return {
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cords},
        "ground": paint(m["black"]), "far": lambda: far_solids(m), "far_cables": True, "far_size": 1024, "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
