"""Apple Macintosh Quadra 800 (M1206, 1993) desk set for the stations macos753 and aux: minitower, Macintosh 16" Color Display
(shared/apple_16_display.py), Apple Extended Keyboard II and ADB Mouse II (shared/apple_ext2_input.py), all leads.

MEASURED   computer 196 W x 360 H x 396 D mm, display 406 x 419 x 447 mm, keyboard 474 x 195 x 41 mm. Item by item: sources.md.

How the case comes apart (group "system"):
  panel_cover   painted sheet cover with the front moulding, the drive bezels, the light and the buttons. Loosen the four captive
                thumbscrews at the back, slide the cover forward about 13 mm, then lift it off. Order 1.
The tray with its feet and the rear panel with the ports stay. Between them is one empty bay for the drive tower, power supply and board.
"""

import math

import art as art2d
import geo
import pipeline as pl
import ports
from apple import coil
from commodore import swatch
from commodore_live import named
from machines.shared import apple_16_display as dis
from machines.shared import apple_ext2_input as inp
from machines.shared.apple_live import lamp
from machines.shared.apple_rgb_a2m6014 import nema
from machines import paint, place
from machines.quadra800 import art as quadra800_art, case as quadra800_case, rear as quadra800_rear
from machines.quadra800.marks import patches

AT_BOX, AT_MON, AT_KBD, AT_MOUSE = (250, -160, 0), (-90, -130, 0), (-90, -400, 0), (232, -392, 0)
MOUSE_RZ = -6


def art(a):
    at, pics = art2d.Atlas(2048, 2560), {}
    for part in (quadra800_art, dis, inp):
        part.prints(pics.__setitem__)
    # tallest first: the atlas packs in shelves
    out = {n: (at.add(p), p.width / p.height) for n, p in sorted(pics.items(), key=lambda q: -q[1].height)}
    out["swatch"] = patches(at.add, quadra800_art.SWATCH)
    at.im.save(f"{a}/quadra_decals.png")
    out["keys"] = inp.keytops(f"{a}/quadra_keys.png")
    return out


def materials(a):
    g = {"grain": a}
    m = {n: pl.material(n, c, 0.55) for n, c in quadra800_art.SWATCH.items()} | {
        "case": pl.material("case", "#cfccc2", 0.56, normal=0.24, **g),
        "cover": pl.material("cover", "#c3c5c8", 0.5, normal=0.2, **g),
        "key": pl.material("key", "#dad8d1", 0.5, tex=f"{a}/quadra_keys.png", grain=a, normal=0.07),
        "steel": pl.material("steel", "#bcbdbb", 0.38, 0.88),
        "chrome": pl.material("chrome", "#e9e9e7", 0.26, 0.6),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/quadra_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.52, tex=f"{a}/quadra_decals.png"),
        "screen": pl.material("screen", "#1c2224", 0.1),
        "tube": pl.material("tube", "#1c2224", 0.12),
    }
    m["behind"] = pl.material("behind", "#ffffff", 0.52, tex=f"{a}/quadra_decals.png")
    m["behind"]["noao"] = True  # sheet of the power supply behind the rear grille: as bright as in the open machine
    m["chrome"]["noao"] = True  # the small bright parts sit deep in the port column
    return m


def round_grip(name, stations, mat, seg=4):
    """ports.grip with more sides, for reliefs that must look round."""
    ob = geo.loft(name, [geo.xz(geo.rrect(w, h, min(r, w * 0.49, h * 0.49), seg), y) for w, h, r, y in stations], mat)
    geo.shade(ob, math.radians(38))
    return ob


def on(at, p):
    return tuple(a + b for a, b in zip(at, p, strict=True))


def cables(m, arts):
    p = []
    bx, by, _ = AT_BOX
    px = bx + quadra800_rear.CX
    seat = by + quadra800_rear.SEAT

    def rear(parts, z):
        for o in parts:
            geo.move(o, (px, seat, quadra800_rear.Z0 + z), (0, -90, 0))
        return parts

    # video: fixed at the display, DA-15 at the computer
    q = [ports.grip("vplug", [(38, 15, 2, 6.4), (38, 15, 2, 16), (34, 14, 3, 30), (16, 13, 4, 41)], m["cable"])]
    q.append(round_grip("vrelief", ports.relief(12.5, 40.5, 62, 3, 10), m["cable"]))
    q.append(ports.turned("vnose", [(ports.dshape(39, 12.4, 1.6), 5.2), (ports.dshape(39, 12.4, 1.6), 6.6)], m["steel"], 0, 0, True, True))
    for s in (-1, 1):
        q.append(ports.turned("vthumb", [(ports.circle(3.2, 12), 7), (ports.circle(3.2, 12), 34), (ports.circle(2.4, 12), 35)], m["cable"], s * 16.6, 0, True, True))
    z = quadra800_rear.PORTS["video"]
    p += rear(q, z)
    a = (px, seat + 61, quadra800_rear.Z0 + z)
    c = on(AT_MON, dis.cord_exit())
    p.append(geo.tube("video", [c, (c[0], c[1] + 22, c[2] - 5), (c[0] + 6, c[1] + 62, 60), (c[0] + 40, c[1] + 92, 8), (c[0] + 150, c[1] + 96, 4.8), (a[0] - 130, a[1] + 62, 4.8), (a[0] - 34, a[1] + 74, 26),
                                (a[0] - 6, a[1] + 58, 130), (a[0], a[1] + 28, a[2] - 24), (a[0], a[1] + 6, a[2] - 1), (a[0], a[1] - 2, a[2])], 4.5, m["cable"], 7, 5))  # fmt: skip
    # keyboard: coiled lead from its left end to the upper bus port
    ends = []
    for s, (x, y, zz) in zip((-1, 1), inp.SOCKETS, strict=True):
        q, e = inp.plug(m, arts)
        for o in q:
            geo.move(o, (x + s * 1.4, y, zz), (0, 0, -90 * s))
        p += place(q, AT_KBD)
        ends.append(on(AT_KBD, (x + s * e, y, zz)))
    q, e = inp.plug(m, arts)
    for o in q:
        geo.move(o, (0, 3.6, 0))
    z = quadra800_rear.PORTS["adb"]
    p += rear(q, z)
    a = (px, seat + 3.6 + e, quadra800_rear.Z0 + z)
    x, y, zz = ends[0]
    lx = x - 30
    p.append(geo.tube("bus", [(x + 1, y, zz), (x - 12, y + 1, zz - 5), (x - 26, y + 16, 7), (lx, y + 40, 3), (lx, -170, 5.0), (lx, -160, 8.4)], 2.4, m["cable"], 7, 5))
    p.append(coil("coil", [(lx, -160, 8.4), (lx + 1, -40, 8.4), (lx + 4, 90, 8.4)], 5.9, 2.4, 39, m["cable"], 4, 7))
    p.append(geo.tube("bus", [(lx + 4, 90, 8.4), (lx + 5, 104, 4), (lx + 12, 200, 2.6), (lx + 70, 280, 2.6), (-60, 312, 2.6), (120, 306, 2.6), (a[0] - 50, a[1] + 40, 4), (a[0] - 4, a[1] + 40, 40),
                              (a[0], a[1] + 14, a[2] - 10), (a[0], a[1] + 3, a[2] - 1), (a[0], a[1] - 1, a[2])], 2.4, m["cable"], 6, 4))  # fmt: skip
    # mouse, chained to the right end of the keyboard
    x, y, zz = ends[1]
    th = math.radians(MOUSE_RZ)
    mx, my = AT_MOUSE[0] - math.sin(th) * 118, AT_MOUSE[1] + math.cos(th) * 118
    way = [(x - 1, y, zz), (x + 8, y + 0.5, zz - 3), (x + 20, y + 5, 7), (x + 30, y + 16, 2.4), (x + 38, y + 31, 2.0), (x + 52, y + 41, 2.0), (x + 67, y + 37, 2.0),
           (x + 76, y + 20, 2.0), (x + 75, y - 1, 2.4), (mx + 1.5, my + 20, 4.4), (mx + 0.4, my + 8, 7.8), (mx, my - 1, 9)]  # fmt: skip
    p.append(geo.tube("mlead", way, 2.0, m["cable"], 8, 4))
    # mains: the wall to the inlet, the switched outlet to the display
    ix, iz = quadra800_rear.INLET
    oz = quadra800_rear.OUTLET
    face = by + quadra800_rear.FACE - 5.5
    for (x, zz), male in (((ix, iz), False), (oz, True)):
        q = [ports.iec_plug(m, 0, 0, 0, male, "mains")]
        for o in q:
            geo.move(o, (bx + x, face, zz), (0, 90, 0))
        p += q
    y = face + 56
    p.append(geo.tube("mains", [(bx + ix, y, iz), (bx + ix, y + 14, iz - 3), (bx + ix + 2, y + 44, iz - 60), (bx + ix + 4, y + 62, 110), (bx + ix + 8, y + 78, 36), (bx + ix + 12, y + 108, 5), (bx + ix + 16, y + 150, 6), (bx + ix + 16, y + 172, 8.5)], 3.8, m["mains"], 7, 4))
    p += nema(m, "mains", (bx + ix + 16, y + 202, 8.6), 0)
    q = [ports.iec_plug(m, 0, 0, 0, False, "mains")]
    p += dis.on_rear([geo.move(o, (0, -4.0, 0), (0, 90, 0)) for o in q], *dis.INLET)
    for o in q:
        geo.move(o, on(AT_MON, (0, 0, dis.LIFT)))
    r = dis.INLET
    d = (AT_MON[0] + r[0] + 8, AT_MON[1] + dis.rear(r[0]) + 51, dis.LIFT + r[1])
    x, zz = oz
    p.append(geo.tube("mains", [(bx + x, y, zz), (bx + x, y + 14, zz - 3), (bx + x - 4, y + 44, zz - 60), (bx + x - 12, y + 66, 105), (bx + x - 26, y + 88, 32), (bx + x - 60, y + 128, 4), (d[0] + 60, d[1] + 104, 4), (d[0] + 20, d[1] + 90, 12),
                                (d[0] + 8, d[1] + 66, 70), (d[0] + 2, d[1] + 18, d[2] - 5), d], 3.8, m["mains"], 7, 4))  # fmt: skip
    for o in p:
        geo.shade(o, math.radians(62 if o.name.split(".")[0] in ("video", "bus", "coil", "mlead", "mains") else 38))
    return p


def far_box(m):
    k, c = m["case"], quadra800_case
    xs = [c.BX - 61 + 122 * i / 6 for i in range(7)]
    plan = [(-98, 0), *((x, -c.BOW * c.wave(x)) for x in xs), (68, 0), (68, c.STRIP), (98, c.STRIP), (98, c.YB), (-98, c.YB)]
    out = [geo.prism("f", plan, "z", c.Z0, c.Z1, k)]
    for y in c.BUMPS:
        for s in (-1, 1):
            pts = [(s * 97, y - 30), (s * 107, y - 17), (s * 112, y), (s * 107, y + 17), (s * 97, y + 30)]
            out.append(geo.loft("f", [geo.xy(pts, z) for z in (0, 118)] + [geo.xy([(s * 97 + (q - s * 97) * 0.4, y + (r - y) * 0.6) for q, r in pts], 137)], k))
    return out


def build(a, arts):
    m = materials(a)
    base = quadra800_case.base(m, arts)
    rear = quadra800_rear.panel(m, arts)
    cover = quadra800_case.cover(m, arts)
    for g in (base, rear, cover):
        place(g, AT_BOX)
    q = inp.keyboard(m, arts)
    keys = place([*q["keys"], *q["case"]], AT_KBD)
    mouse = place(inp.mouse(m, arts), AT_MOUSE, MOUSE_RZ)
    mon, glass = dis.display(m, arts)
    place([*mon, glass], AT_MON)
    wires = cables(m, arts)
    system = [*base, *rear]
    keys += mouse
    for g in (system, cover, keys, mon, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(far_box(m), AT_BOX), *place(dis.far(m), AT_MON), *place(inp.far_keyboard(m), AT_KBD), *place(inp.far_mouse(m), AT_MOUSE, MOUSE_RZ)]

    x, y, _ = AT_BOX
    controls = {**quadra800_case.controls(cover, AT_BOX), "lamp_monitor": lamp("monitor", named(mon, "lamp"), "#5fe02c")}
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
        "panels": {"panel_cover": {"of": "system", "parts": cover, "pivot": (x, y + 195, 180), "move": (0, -13, 400), "order": 1}},
        "bays": {"system": ((x - 85, y + 30, 21), (x + 85, y + 362, 346))},
    }


from machines.quadra800.open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
