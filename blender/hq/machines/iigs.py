"""Apple IIGS (A2S6000, 1986) desk set for the station apple2gs: computer, AppleColor RGB monitor
(apple_rgb_a2m6014.py), ADB keyboard and mouse (apple_adb_input.py), Apple 3.5 Drive (apple_drive35.py), all leads.

MEASURED   computer 284 W x 348 D x 117 H mm, drive 121 W x 210 D x 54 H mm. The rest, item by item: iigs.sources.md.

How the case comes apart (group "system"; take the monitor away first):
  panel_lid     grooved cover. Press the two latches at the rear corners, then straight up 190 mm. Order 1.
  panel_rear    port panel with its slot covers and latches: straight up 150 mm, out of the base. Order 2.
The base keeps the nose, the walls and the floor. Inside is one empty bay for power supply, board and cards.
"""

import math

import art as art2d
import geo
import pipeline as pl
from commodore import swatch
from machines import iigs_rear as ports
from machines import apple_adb_input as adb
from machines import apple_drive35 as drv
from machines import apple_rgb_a2m6014 as rgb
from machines import iigs_art, iigs_case, iigs_rear, paint, place

AT_BOX, AT_MON, AT_KBD, AT_MOUSE, AT_DRV = (0, -130, 0), (0, -86, 117.0), (-8, -312, 0), (244, -300, 0), (232, -112, 0)
MOUSE_RZ = -7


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
        "tube": pl.material("tube", "#121b1c", 0.12),
    }


def on(at, x, y, z):
    return (at[0] + x, at[1] + y, at[2] + z)


def cables(m, arts):
    p, lead = [], m["lead"]
    bx, by, _ = AT_BOX
    seat = by + iigs_rear.SEAT
    # video: DA-15 at both ends
    q, e = rgb.dsub_plug(m, arts, 15, "plug_apple")
    x, z = iigs_rear.RGB[0] + bx, iigs_rear.PZ
    p += ports.move(q, (x, seat, z))
    a = (x, seat + e, z)
    q, e = rgb.dsub_plug(m, arts, 15, "plug_apple")
    s2 = on(AT_MON, rgb.RGB[0], rgb.YB - 6.4, rgb.RGB[1])
    p += ports.move(q, s2)
    b = (s2[0], s2[1] + e, s2[2])
    p.append(geo.tube("video", [(a[0], a[1] - 2, a[2]), (a[0], a[1] + 16, a[2] - 3), (a[0] + 6, a[1] + 60, 8), (a[0] + 40, a[1] + 100, 5), (a[0] + 95, a[1] + 98, 12), (b[0] + 10, b[1] + 78, 60),
                                (b[0] + 4, b[1] + 46, 118), (b[0], b[1] + 18, b[2] - 6), (b[0], b[1] - 2, b[2])], 4.2, lead, 7, 5))  # fmt: skip
    # drive lead: DB-19 at the computer
    q, e = rgb.dsub_plug(m, arts, 19, "plug_disk")
    x = iigs_rear.DISK[0] + bx
    p += ports.move(q, (x, seat, z))
    d = on(AT_DRV, *drv.EXIT)
    p.append(geo.tube("disk", [(x, seat + e - 2, z), (x + 1, seat + e + 16, z - 3), (x + 16, seat + e + 48, 7), (x + 66, seat + e + 62, 5), (x + 128, seat + e + 30, 5), (d[0] - 12, d[1] + 70, 6),
                               (d[0] - 1, d[1] + 28, 18), (d[0], d[1] - 3, d[2])], 4.2, m["lead"], 7, 5))  # fmt: skip
    # keyboard: coiled lead from its left end to the bus port
    face = by + iigs_rear.FACE - 1.4
    ends = []
    for (px, py, pz), rz in zip(adb.PORT, (90, -90), strict=True):
        q, e = iigs_rear.din_plug(m, arts)
        for o in q:
            geo.move(o, (px - math.copysign(1.2, px), py, pz), (0, 0, rz))
            adb.lay(o)
        p += place(q, AT_KBD)
        tip = adb.slope(px + math.copysign(e - 3, px), py, pz)
        ends.append(on(AT_KBD, *tip))
    q, e = iigs_rear.din_plug(m, arts)
    x, z = iigs_rear.ADB[0] + bx, iigs_rear.ADB[1]
    p += ports.move(q, (x, face, z))
    kx, ky, kz = ends[0]
    ca, cb = (-214, -118, 9.0), (-206, 92, 9.0)
    p.append(geo.tube("bus", [(kx, ky, kz), (kx - 12, ky + 1, kz - 5), (kx - 24, ky + 22, 8), (-222, ky + 58, 3.4), (-214, ca[1] - 6, 2.6), (ca[0], ca[1], 3.2)], 2.3, lead, 7, 5))
    p.append(adb.coil("bus", ca, cb, 5.8, 36, 2.3, lead))
    p.append(geo.tube("bus", [(cb[0], cb[1], 3.2), (-204, 104, 2.4), (-200, 170, 2.4), (-184, 262, 2.4), (-132, 300, 2.6), (x - 6, face + e + 26, 9), (x, face + e + 8, z - 4), (x, face + e - 3, z)], 2.3, lead, 7, 5))
    # mouse, chained to the right end of the keyboard
    kx, ky, kz = ends[1]
    th = math.radians(MOUSE_RZ)
    mx, my = AT_MOUSE[0] - math.sin(th) * (adb.ML + 10), AT_MOUSE[1] + math.cos(th) * (adb.ML + 10)
    p.append(geo.tube("mlead", [(kx, ky, kz), (kx + 10, ky + 1, kz - 4), (kx + 22, ky + 14, 5), (kx + 21, ky + 36, 2.4), (kx + 32, ky + 54, 2.4), (mx - 5, my + 32, 3), (mx + 2, my + 12, 8), (mx, my, 10.5)], 2.1, m["leadmouse"], 7, 5))
    # mains leads
    x, z = AT_MON[0] + rgb.CORD[0], AT_MON[2] + rgb.CORD[1]
    y = AT_MON[1] + rgb.YB
    p.append(geo.tube("mains", [(x, y + 6, z), (x + 1, y + 26, z - 6), (x + 6, y + 58, 104), (x + 10, y + 82, 40), (x + 12, y + 104, 6), (x + 14, 400, 4), (x + 14, 450, 4)], 3.8, m["cable"], 7, 5))
    x, z = iigs_rear.IEC[0] + bx, iigs_rear.IEC[1]
    y = by + iigs_rear.FACE
    body = [geo.xz(geo.rrect(w, h, r, 3, x, z), y + d) for w, h, r, d in ((21.4, 14.2, 2, -8), (21.4, 14.2, 2, 2), (26, 18.6, 3, 2.6), (26, 18.6, 3, 19), (17, 14, 4, 29))]
    p.append(geo.loft("iecplug", body, m["black"]))
    p += ports.move(ports.relief(m["black"], 28, 20, 6.4, 4.6, 5), (x, y, z))
    p.append(geo.tube("mainsb", [(x, y + 46, z), (x - 1, y + 62, z - 5), (x - 8, y + 88, 34), (x - 14, y + 112, 6), (x - 18, 400, 3.8), (x - 20, 450, 3.8)], 3.6, m["black"], 7, 5))
    for o in p:
        geo.shade(o, math.radians(62 if o.name.split(".")[0] in ("video", "disk", "bus", "mlead", "mains", "mainsb") else 38))
    return p


def far_box(m):
    k = m["case"]
    lo = [geo.xy(geo.rrect(284, 340, 2, 1, 0, 170), 4), geo.xy(geo.rrect(284, 340, 2, 1, 0, 170), lambda x, y: 28 + 0.105 * y)]
    top = [geo.xy(geo.rrect(284, 301, 2, 1, 0, 190.8), z) for z in (30, 117)]
    rear = geo.box("f", (262, 4, 98), (0, 343, 6), k, 0)
    return [geo.loft("f", lo, k), geo.loft("f", top, k), rear]


def build(a, arts):
    m = materials(a)
    m["lampon"] = m["lampoff"]
    m["leadmouse"] = m["cable"]
    base = [iigs_case.base(m), *iigs_case.underside(m, arts), *iigs_case.lamp(m), *iigs_case.insides(m), *iigs_rear.fills(m)]
    lid = [iigs_case.lid(m), *iigs_case.badge(m, arts)]
    rear = iigs_rear.panel(m, arts)
    for g in (base, lid, rear):
        place(g, AT_BOX)
    q = adb.keyboard(m, arts)
    keys = place([*q["keys"], *q["case"]], AT_KBD)
    mon, glass = rgb.monitor(m, arts)
    place([*mon, glass], AT_MON)
    desk = [*place(adb.mouse(m, arts), AT_MOUSE, MOUSE_RZ), *place(drv.drive(m, arts), AT_DRV)]
    wires = cables(m, arts)
    for g in (base, lid, rear, keys, mon, desk, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(far_box(m), AT_BOX), *place(rgb.far(m), AT_MON), *place(adb.far_keyboard(m), AT_KBD),
                *place(adb.far_mouse(m), AT_MOUSE, MOUSE_RZ), *place(drv.far(m), AT_DRV)]  # fmt: skip

    x, y, _ = AT_BOX
    return {
        "groups": {"system": base, "keys": keys, "monitor": mon, "desk": desk, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (2048, 1024), "desk": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_lid": {"of": "system", "parts": lid, "pivot": (x, y + 190, 66), "move": (0, 0, 190), "order": 1},
            "panel_rear": {"of": "system", "parts": rear, "pivot": (x, y + 338, 8), "move": (0, 0, 150), "order": 2},
        },
        "bays": {"system": ((x - 130, y + 50, 10), (x + 130, y + 322, 112))},
    }
