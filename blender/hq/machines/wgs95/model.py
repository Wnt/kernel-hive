"""Apple Workgroup Server 95 (1993) desk set for the station aux: tower in the Quadra 900/950 case in its dearest configuration (DDS-DC tape
drive, two disks, the PDS card with its own SCSI sockets), Macintosh 21" Color Display (display.py), Apple Extended Keyboard II and
Apple Desktop Bus Mouse II (shared/apple_ext2_input.py), all leads.

MEASURED   tower 224 W (over the feet) x 473 H x 523 D mm, display 498 x 470 x 530 mm, picture 371 x 280 mm. Item by item: sources.md.

The tower stands on the table to the left of the display, as in Apple's own pictures.

How the case comes apart (group "system"):
  panel_cover   side cover with its feet: press the two latches at the back, draw it off to the side. Order 1.
"""

import math

import art as art2d
import geo
import pipeline as pl
import ports
from apple import coil
from commodore import swatch
from commodore_live import named
from machines.shared import apple_ext2_input as inp
from machines import paint, place
from machines.wgs95 import art as wgs95_art, case as wgs95_case, rear as wgs95_rear
from machines.wgs95 import display as dis
from machines.shared.apple_live import lamp
from machines.shared.apple_rgb_a2m6014 import nema
from machines.quadra800.marks import patches

AT_BOX, AT_MON, AT_KBD, AT_MOUSE = (-375, -140, 0), (49, -143, 0), (49, -400, 0), (352, -396, 0)
MOUSE_RZ = -6


def art(a):
    at, pics = art2d.Atlas(2048, 2560), {}
    for part in (wgs95_art, dis, inp):
        part.prints(pics.__setitem__)
    out = {n: (at.add(p), p.width / p.height) for n, p in sorted(pics.items(), key=lambda q: -q[1].height)}
    out["swatch"] = patches(at.add, wgs95_art.SWATCH)
    at.im.save(f"{a}/wgs95_decals.png")
    out["keys"] = inp.keytops(f"{a}/wgs95_keys.png")
    return out


def materials(a):
    g = {"grain": a}
    m = {n: pl.material(n, c, 0.55) for n, c in wgs95_art.SWATCH.items()} | {
        "case": pl.material("case", "#cfccc2", 0.56, normal=0.24, **g),
        "inner": pl.material("inner", "#b9b3a6", 0.42, 0.35),
        "key": pl.material("key", "#dad8d1", 0.5, tex=f"{a}/wgs95_keys.png", grain=a, normal=0.07),
        "steel": pl.material("steel", "#bcbdbb", 0.38, 0.88),
        "chrome": pl.material("chrome", "#e9e9e7", 0.26, 0.6),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/wgs95_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.52, tex=f"{a}/wgs95_decals.png"),
        "screen": pl.material("screen", "#1c2224", 0.1),
        "tube": pl.material("tube", "#1c2224", 0.12),
    }
    m["chrome"]["noao"] = True  # small bright parts deep in the port column
    return m


def on(at, p):
    return tuple(a + b for a, b in zip(at, p, strict=True))


def video_plug(m):
    """DA-15 plug, facing +y, seated at y = 0; the lead leaves at y = 60."""
    q = [ports.grip("vplug", [(38, 15, 2, 6.4), (38, 15, 2, 16), (34, 14, 3, 30), (16, 13, 4, 41)], m["cable"])]
    q.append(ports.grip("vrelief", ports.relief(12.5, 40.5, 62, 3, 10), m["cable"]))
    q.append(
        ports.turned(
            "vnose",
            [(ports.dshape(39, 12.4, 1.6), 5.2), (ports.dshape(39, 12.4, 1.6), 6.6)],
            m["steel"],
            0,
            0,
            True,
            True,
        )
    )
    for s in (-1, 1):
        q.append(
            ports.turned(
                "vthumb",
                [(ports.circle(3.2, 12), 7), (ports.circle(3.2, 12), 34), (ports.circle(2.4, 12), 35)],
                m["cable"],
                s * 16.6,
                0,
                True,
                True,
            )
        )
    return q


def cables(m, arts):
    p = []
    bx, by, _ = AT_BOX
    px, seat = bx + wgs95_rear.CX, by + wgs95_rear.DEEP - 2.8

    def rear(parts, z):
        for o in parts:
            geo.move(o, (px, seat, z), (0, 90, 0))
        return parts

    # video: a DA-15 plug at each end
    z = wgs95_rear.PORTS["video"]
    p += rear(video_plug(m), z)
    q = video_plug(m)
    for o in q:
        geo.move(o, (0, -9.8, 0), (0, 90, 0))
    p += place(dis.on_rear(q, *dis.VIDEO), on(AT_MON, (0, 0, dis.LIFT)))
    vx, vz = dis.VIDEO
    c = (AT_MON[0] + vx + 6, AT_MON[1] + dis.rear(vx) + 50, dis.LIFT + vz)
    a = (px, seat + 61, z)
    p.append(geo.tube("video", [(c[0], c[1] - 1, c[2]), (c[0] + 1, c[1] + 8, c[2] - 3), (c[0] + 1, c[1] + 24, c[2] - 34), (c[0] - 6, c[1] + 26, 60), (c[0] - 40, c[1] + 14, 8), (c[0] - 150, c[1] - 8, 4.8), (a[0] + 190, a[1] + 120, 4.8), (a[0] + 60, a[1] + 92, 5),
                                (a[0] + 12, a[1] + 60, 60), (a[0], a[1] + 40, 190), (a[0], a[1] + 24, a[2] - 26), (a[0], a[1] + 5, a[2] - 1), (a[0], a[1] - 2, a[2])], 4.5, m["cable"], 7, 5))  # fmt: skip
    # keyboard: coiled lead from its left end, between the tower and the display, to the one bus port
    ends = []
    for s, (x, y, zz) in zip((-1, 1), inp.SOCKETS, strict=True):
        q, e = inp.plug(m, arts)
        for o in q:
            geo.move(o, (x + s * 1.4, y, zz), (0, 0, -90 * s))
        p += place(q, AT_KBD)
        ends.append(on(AT_KBD, (x + s * e, y, zz)))
    q, e = inp.plug(m, arts)
    for o in q:
        geo.move(o, (0, 2.6, 0))
    z = wgs95_rear.PORTS["adb"]
    p += rear(q, z)
    a = (px, seat + 2.6 + e, z)
    x, y, zz = ends[0]
    lx = -230.0
    p.append(
        geo.tube(
            "bus",
            [
                (x + 1, y, zz),
                (x - 8, y + 1, zz - 5),
                (x - 17, y + 14, 7),
                (lx + 1, y + 34, 3),
                (lx, -176, 5.0),
                (lx, -166, 8.4),
            ],
            2.4,
            m["cable"],
            7,
            5,
        )
    )
    p.append(coil("coil", [(lx, -166, 8.4), (lx + 2, -30, 8.4), (lx, 110, 8.4)], 5.9, 2.4, 41, m["cable"], 4, 7))
    p.append(geo.tube("bus", [(lx, 110, 8.4), (lx, 122, 4), (lx - 8, 176, 2.6), (lx - 60, 212, 2.6), (a[0] + 80, 206, 2.6), (a[0] + 18, a[1] + 44, 8), (a[0] + 2, a[1] + 32, 62),
                              (a[0], a[1] + 14, a[2] - 10), (a[0], a[1] + 3, a[2] - 1), (a[0], a[1] - 1, a[2])], 2.4, m["cable"], 6, 4))  # fmt: skip
    # mouse, chained to the right end of the keyboard
    x, y, zz = ends[1]
    th = math.radians(MOUSE_RZ)
    mx, my = AT_MOUSE[0] - math.sin(th) * 118, AT_MOUSE[1] + math.cos(th) * 118
    way = [(x - 1, y, zz), (x + 8, y + 0.5, zz - 3), (x + 20, y + 5, 7), (x + 30, y + 16, 2.4), (x + 38, y + 31, 2.0), (x + 50, y + 40, 2.0), (x + 60, y + 34, 2.0),
           (mx + 5, my + 38, 2.0), (mx + 2.4, my + 20, 4.4), (mx + 0.5, my + 8, 7.8), (mx, my - 1, 9)]  # fmt: skip
    p.append(geo.tube("mlead", way, 2.0, m["cable"], 8, 4))
    p += mains(m, bx, by)
    for o in p:
        geo.shade(o, math.radians(62 if o.name.split(".")[0] in ("video", "bus", "coil", "mlead", "mains") else 38))
    return p


def mains(m, bx, by):
    """The wall to the inlet, the switched outlet to the display."""
    p = []
    (ix, iz), (ox, oz) = wgs95_rear.INLET, wgs95_rear.OUTLET
    face = by + wgs95_rear.DEEP - 1.4
    for x, zz, male in ((ix, iz, False), (ox, oz, True)):
        q = [ports.iec_plug(m, 0, 0, 0, male, "mains")]
        for o in q:
            geo.move(o, (bx + x, face, zz))
        p += q
    y = face + 57
    x = bx + ix
    p.append(
        geo.tube(
            "mains",
            [
                (x, y, iz),
                (x, y + 13, iz - 3),
                (x + 2, y + 34, iz - 44),
                (x + 6, y + 42, 90),
                (x + 12, y + 54, 28),
                (x + 16, y + 84, 5),
                (x + 18, y + 130, 5),
                (x + 18, y + 152, 8.5),
            ],
            3.8,
            m["mains"],
            7,
            4,
        )
    )
    p += nema(m, "mains", (x + 18, y + 182, 8.6), 0)
    q = [ports.iec_plug(m, 0, 0, 0, False, "mains")]
    for o in q:
        geo.move(o, (0, -7.0, -14.4), (0, 90, 0))
        geo.move(o, (0, 0, 0))
    r = dis.MAINS
    p += place(dis.on_rear(q, *r), on(AT_MON, (0, 0, dis.LIFT)))
    d = (AT_MON[0] + r[0] - 7, AT_MON[1] + dis.rear(r[0]) + 49, dis.LIFT + r[1] - 14.4)
    x = bx + ox
    p.append(geo.tube("mains", [(x, y, oz), (x, y + 13, oz - 3), (x + 4, y + 34, oz - 48), (x + 16, y + 46, 84), (x + 40, y + 60, 24), (x + 90, y + 84, 4), (d[0] - 60, d[1] - 10, 4), (d[0] - 14, d[1] + 20, 10),
                                (d[0] - 3, d[1] + 24, 52), (d[0] - 1, d[1] + 12, d[2] - 8), (d[0], d[1] + 1, d[2])], 3.8, m["mains"], 7, 4))  # fmt: skip
    return p


def build(a, arts):
    m = materials(a)
    house = wgs95_case.housing(m)
    wgs95_rear.openings(house, m)
    system = [
        house,
        *wgs95_case.feet(m, -1),
        *wgs95_case.front(m, arts),
        *wgs95_rear.panel(m, arts),
        *wgs95_case.inside_fill(m),
    ]
    cover = wgs95_case.cover(m)
    for g in (system, cover):
        place(g, AT_BOX)
    q = inp.keyboard(m, arts)
    keys = place([*q["keys"], *q["case"]], AT_KBD)
    keys += place(inp.mouse(m, arts), AT_MOUSE, MOUSE_RZ)
    mon, glass = dis.display(m, arts)
    place([*mon, glass], AT_MON)
    wires = cables(m, arts)
    for g in (system, cover, keys, mon, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [
            *place(wgs95_case.far_box(m), AT_BOX),
            *place(dis.far(m), AT_MON),
            *place(inp.far_keyboard(m), AT_KBD),
            *place(inp.far_mouse(m), AT_MOUSE, MOUSE_RZ),
        ]

    x, y, _ = AT_BOX
    controls = {
        **wgs95_case.controls(system, AT_BOX),
        "lamp_monitor": lamp("monitor", named(mon, "lampmon"), "#7be33c"),
    }
    controls |= {f"lamp_{w}": lamp("keys", named(keys, "lamp" + w), "#7be33c") for w in ("num", "caps", "scroll")}
    return {
        "controls": controls,
        "groups": {"system": system, "keys": keys, "monitor": mon, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "monitor": (2048, 2048)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_cover": {"of": "system", "parts": cover, "pivot": (x + 92, y, 229), "move": (0, 0, 490), "order": 1}
        },
        "bays": {"system": ((x - 98, y - 224, 14), (x + 72, y + 210, 448))},
    }


from machines.wgs95.open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
