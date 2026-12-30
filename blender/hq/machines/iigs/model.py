"""Apple IIGS (A2S6000, 1986) desk set for the station apple2gs: computer, AppleColor RGB monitor
(shared/apple_rgb_a2m6014.py), ADB keyboard and mouse (shared/apple_adb_input.py), Apple 3.5 Drive (shared/apple_drive35.py), all leads.

MEASURED   computer 284 W x 348 D x 117 H mm, drive 121 W x 210 D x 54 H mm. The rest, item by item: sources.md.

How it comes apart (groups "monitor", "desk", "cables" and "system"):
  panel_monitor     first the monitor, with its picture and its fixed mains lead (panel_mains): straight up 330 mm. Order 1.
  panel_leads       video lead and the computer's mains lead: pulled back 200 mm. Order 1.
  panel_drive       the 3.5 Drive with its own lead (panel_drive_lead), back 200 mm. Order 1.
  panel_bus         keyboard lead, out to the left and back. Order 1.
  panel_lid         grooved cover. Press the two latches at the rear corners, then straight up 190 mm. Order 2.
  panel_rear        port panel with its slot covers and latches: straight up 150 mm, out of the base. Order 3.
The base keeps the nose, the walls and the floor. Inside is one empty bay for power supply, board and cards.
"""

import math
import sys

import art as art2d
import geo
import panels
import pipeline as pl
from commodore import swatch
from commodore_live import named
from machines.iigs import rear as ports
from machines.shared import apple_adb_input as adb
from machines.shared import apple_drive35 as drv
from machines.shared import apple_rgb_a2m6014 as rgb
from machines import paint, place
from machines.iigs import art as iigs_art, case as iigs_case, rear as iigs_rear
from machines.shared.apple_live import lamp, middle

AT_BOX, AT_MON, AT_KBD, AT_MOUSE, AT_DRV = (0, -130, 0), (0, -86, 117.0), (-8, -312, 0), (244, -300, 0), (232, -112, 0)
MOUSE_RZ = -7
UP = 330  # the monitor is lifted this far in the open view


def art(a):
    at, pics = art2d.Atlas(2048, 2048), {}
    for part in (rgb, iigs_art, adb, drv):
        part.prints(pics.__setitem__)
    # tallest first: the atlas packs in shelves
    out = {n: (at.add(p), p.width / p.height) for n, p in sorted(pics.items(), key=lambda q: -q[1].height)}
    out["swatch"] = iigs_art.swatches(at.add)
    at.im.save(f"{a}/iigs_decals.png")
    out["keys"] = adb.keytops(f"{a}/iigs_keys.png")
    return out


def materials(a):
    g = {"grain": a}
    return {n: pl.material(n, c, 0.55) for n, c in iigs_art.SWATCH.items()} | {
        "case": pl.material("case", "#cfc9bb", 0.56, normal=0.22, **g),
        "key": pl.material("key", "#d6d1c4", 0.5, tex=f"{a}/iigs_keys.png", grain=a, normal=0.07),
        "steel": pl.material("steel", "#b9bab8", 0.42, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/iigs_decals.png", blend=True),
        "plate": pl.material("flat", "#ffffff", 0.5, tex=f"{a}/iigs_decals.png"),
        "screen": pl.material("screen", "#101a1a", 0.1),
        "rubber": pl.material("rubber", "#19191a", 0.88),
        "tin": pl.material("tin", "#b3aca2", 0.4, 0.7),
        "tube": pl.material("tube", "#121b1c", 0.12),
    }


def on(at, x, y, z):
    return (at[0] + x, at[1] + y, at[2] + z)


def cables(m, arts):
    """The leads as lists: those that are pulled back, the drive's, the keyboard's, the mouse's, the monitor's mains."""
    p, lead, video = [], m["lead"], m["video"]
    bx, by, _ = AT_BOX
    seat = by + iigs_rear.SEAT
    # video: DA-15 at both ends
    q, e = rgb.dsub_plug(m, arts, 15, "plug_apple", video, "videoline")
    x, z = iigs_rear.RGB[0] + bx, iigs_rear.PZ
    p += ports.move(q, (x, seat, z))
    a = (x, seat + e, z)
    q, e = rgb.dsub_plug(m, arts, 15, "plug_apple", video, "videoline")
    s2 = on(AT_MON, *rgb.leant(rgb.RGB[0], rgb.YB - 6.4, rgb.RGB[1]))
    p += [geo.move(o, s2, (-rgb.TILT, 0, 0)) for o in q]
    b = (s2[0], s2[1] + e, s2[2])
    p.append(geo.tube("video", [(a[0], a[1] - 2, a[2]), (a[0], a[1] + 16, a[2] - 3), (a[0] + 6, a[1] + 60, 8), (a[0] + 40, a[1] + 100, 5), (a[0] + 95, a[1] + 98, 12), (b[0] + 10, b[1] + 78, 60),
                                (b[0] + 4, b[1] + 46, 118), (b[0], b[1] + 18, b[2] - 6), (b[0], b[1] - 2, b[2])], 4.2, video, 7, 5))  # fmt: skip
    back, p = p, []
    # drive lead: DB-19 at the computer
    q, e = rgb.dsub_plug(m, arts, 19, "plug_disk")
    x = iigs_rear.DISK[0] + bx
    p += ports.move(q, (x, seat, z))
    d = on(AT_DRV, *drv.EXIT)
    p.append(geo.tube("disk", [(x, seat + e - 2, z), (x + 1, seat + e + 16, z - 3), (x + 16, seat + e + 48, 7), (x + 66, seat + e + 62, 5), (x + 128, seat + e + 30, 5), (d[0] - 12, d[1] + 70, 6),
                               (d[0] - 1, d[1] + 28, 18), (d[0], d[1] - 3, d[2])], 4.2, m["lead"], 7, 5))  # fmt: skip
    drive, p = p, []
    # keyboard: coiled lead from its left end to the bus port
    face = by + iigs_rear.FACE - 1.4
    ends, mouse = [], []
    for (px, py, pz), rz in zip(adb.PORT, (90, -90), strict=True):
        q, e = iigs_rear.din_plug(m, arts)
        ends_q = p if px < 0 else mouse
        for o in q:
            geo.move(o, (px - math.copysign(5.0, px), py, pz), (0, 0, rz))
            adb.lay(o)
        ends_q += place(q, AT_KBD)
        tip = adb.slope(px + math.copysign(e - 6.8, px), py, pz)
        ends.append(on(AT_KBD, *tip))
    q, e = iigs_rear.din_plug(m, arts)
    x, z = iigs_rear.ADB[0] + bx, iigs_rear.ADB[1]
    face -= 3.4  # the moulding goes into the opening
    p += ports.move(q, (x, face, z))
    kx, ky, kz = ends[0]
    ca, cb = (-214, -118, 9.0), (-206, 92, 9.0)
    p.append(adb.coiled("bus", [(kx, ky, kz), (kx - 12, ky + 1, kz - 5), (kx - 26, ky + 14, 5), (-228, -160, 2.6), (-232, -132, 2.6)], ca, cb,
                        [(-190, 100, 2.6), (-184, 122, 2.4), (-186, 180, 2.4), (-176, 262, 2.4), (-132, 300, 2.6), (x - 6, face + e + 26, 9), (x, face + e + 8, z - 4), (x, face + e - 3, z)],
                        5.8, 36, 2.3, lead))  # fmt: skip
    # mouse, chained to the right end of the keyboard
    kx, ky, kz = ends[1]
    th = math.radians(MOUSE_RZ)
    mx, my = AT_MOUSE[0] - math.sin(th) * (adb.ML + 10), AT_MOUSE[1] + math.cos(th) * (adb.ML + 10)
    mouse.append(geo.tube("mlead", [(kx, ky, kz), (kx + 10, ky + 1, kz - 4), (kx + 22, ky + 14, 5), (kx + 21, ky + 36, 2.4), (kx + 32, ky + 54, 2.4), (mx - 5, my + 32, 3), (mx + 2, my + 12, 8), (mx, my, 10.5)], 2.1, m["leadmouse"], 7, 5))
    # mains leads
    bus = p
    x, y, z = on(AT_MON, *rgb.leant(rgb.CORD[0], rgb.YB, rgb.CORD[1]))
    mains = rgb.nema(m, "cable", (190, 384, 8.6), -90)
    mains.append(geo.tube("mains", [(x, y + 6, z), (x + 1, y + 26, z - 6), (x + 6, y + 58, 104), (x + 10, y + 82, 40), (x + 14, y + 108, 6), (x + 22, 366, 4.5), (x + 40, 382, 7.4), (158, 384, 8.6)], 3.8, m["cable"], 7, 5))
    x, z = iigs_rear.IEC[0] + bx, iigs_rear.IEC[1]
    y = by + iigs_rear.FACE
    body = [geo.xz(geo.rrect(w, h, r, 3, x, z), y + d) for w, h, r, d in ((21.4, 14.2, 2, -8), (21.4, 14.2, 2, 2), (26, 18.6, 3, 2.6), (26, 18.6, 3, 19), (17, 14, 4, 29))]
    p = back
    p += rgb.nema(m, "rubber", (-164, 384, 8.6), 90)
    p.append(geo.loft("iecplug", body, m["rubber"]))
    p += ports.move(ports.relief(m["rubber"], 28, 20, 6.4, 4.6, 5), (x, y, z))
    p.append(geo.tube("mainsb", [(x, y + 46, z), (x - 1, y + 62, z - 5), (x - 8, y + 88, 34), (x - 14, y + 112, 6), (x - 22, 364, 4.5), (x - 40, 382, 7.4), (-132, 384, 8.6)], 3.6, m["rubber"], 7, 5))
    sets = back, drive, bus, mouse, mains
    for o in sum(sets, []):
        geo.shade(o, math.radians(62 if o.name.split(".")[0] in ("video", "disk", "bus", "mlead", "mains", "mainsb") else 24 if o.name.startswith(("iecplug", "nema")) else 38))
    return sets


def far_box(m):
    k = m["case"]
    lo = [geo.xy(geo.rrect(284, 340, 2, 1, 0, 170), 4), geo.xy(geo.rrect(284, 340, 2, 1, 0, 170), lambda x, y: 28 + 0.105 * y)]
    top = [geo.xy(geo.rrect(284, 301, 2, 1, 0, 190.8), z) for z in (30, 117)]
    rear = geo.box("f", (262, 4, 98), (0, 343, 6), k, 0)
    return [geo.loft("f", lo, k), geo.loft("f", top, k), rear]


def build(a, arts):
    m = materials(a)
    m["leadmouse"] = m["cable"]
    base = [iigs_case.base(m), *iigs_case.underside(m, arts), *iigs_case.lamp(m), *iigs_case.insides(m), *iigs_rear.fills(m)]
    lid = [iigs_case.lid(m), *iigs_case.lid_inside(m, arts), *iigs_case.badge(m, arts)]
    rear = iigs_rear.panel(m, arts)
    for g in (base, lid, rear):
        place(g, AT_BOX)
    q = adb.keyboard(m, arts)
    keys = place([*q["keys"], *q["case"]], AT_KBD)
    mon, glass = rgb.monitor(m, arts)
    place([*mon, glass], AT_MON)
    mouse, drive = place(adb.mouse(m, arts), AT_MOUSE, MOUSE_RZ), place(drv.drive(m, arts), AT_DRV)
    back, dlead, bus, wires, mains = cables(m, arts)
    for g in (base, lid, rear, keys, mon, mouse, drive, back, dlead, bus, wires, mains):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(far_box(m), AT_BOX), *place(rgb.far(m), AT_MON), *place(adb.far_keyboard(m), AT_KBD),
                *place(adb.far_mouse(m), AT_MOUSE, MOUSE_RZ), *place(drv.far(m), AT_DRV)]  # fmt: skip

    x, y, _ = AT_BOX

    def off(group, parts, order, *move):
        return {"of": group, "parts": parts, "pivot": (0, 0, 0), "move": move, "order": order}

    key = named(drive, "eject", "pinhole")
    kit = {
        "controls": {
            "lamp_power": lamp("system", named(base, "lamp"), "#5ae820"),
            "lamp_monitor": lamp("monitor", named(mon, "lamp"), "#62ee12"),
            "button_eject": {"of": "desk", "parts": key, "at": middle(key), "press": (0, 1.4, 0), "name": "Eject key of the 3.5 Drive"},
        },
        "groups": {"system": base, "keys": keys, "monitor": [], "desk": mouse, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (2048, 1024), "desk": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_monitor": off("monitor", mon, 1, 0, 0, UP),
            "panel_mains": off("cables", mains, 1, 0, 0, UP),
            "panel_leads": off("cables", back, 1, 0, 200, 0),
            "panel_drive": off("desk", drive, 1, 0, 200, 0),
            "panel_drive_lead": off("cables", dlead, 1, 0, 200, 0),
            "panel_bus": off("cables", bus, 1, -70, 200, 0),
            "panel_lid": off("system", lid, 2, 0, 0, 190),
            "panel_rear": off("system", rear, 3, 0, 0, 150),
        },
        "bays": {"system": ((x - 130, y + 50, 10), (x + 130, y + 322, 112))},
    }
    if "--case" in sys.argv:  # the picture rides with the monitor
        glass["group"], glass["order"], glass["deg"] = "monitor", 1, 0.0
        glass["axis"], glass["move"] = panels.gl((1, 0, 0)), panels.gl((0, 0, UP), 0.001)
    return kit


from machines.iigs.open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "geo", "open_art", "open_kit"]
