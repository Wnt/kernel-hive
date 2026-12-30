"""Apple Power Macintosh 9500/132 (June 1995) desk set: tower, Apple Extended Keyboard II and ADB Mouse II (shared/apple_ext2_input.py), their
leads. The display is a unit of its own beside it, `mon_ms20`, whose video lead ends in the card's DA-15 here (see `with` in the JSON).

MEASURED   computer 430 H x 196 W x 400 D mm, keyboard 474 x 195 x 41 mm. Item by item: sources.md.

How the case comes apart (group "system"):
  panel_cover   painted sheet cover with the front moulding, the bezels, the lamp and the buttons. Loosen the six captive thumbscrews
                at the back, slide the cover forward about 13 mm, then lift it off. Order 1.
The tray with its feet and the rear panel with the ports stay.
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
from machines.pm9500 import art as pm9500_art, case as pm9500_case, rear as pm9500_rear
from machines.quadra800 import case as q8
from machines.shared.apple_live import lamp
from machines.shared.apple_rgb_a2m6014 import nema
from machines.quadra800.marks import patches

AT_BOX, AT_KBD, AT_MOUSE = (-345, -194, 0), (45, -440, 0), (350, -436, 0)
MOUSE_RZ = -6


def art(a):
    at, pics = art2d.Atlas(2048, 2048), {}
    for part in (inp, pm9500_art):
        part.prints(pics.__setitem__)
    out = {n: (at.add(p), p.width / p.height) for n, p in sorted(pics.items(), key=lambda q: -q[1].height)}
    out["swatch"] = patches(at.add, pm9500_art.SWATCH)
    at.im.save(f"{a}/pm9500_decals.png")
    out["keys"] = inp.keytops(f"{a}/pm9500_keys.png")
    return out


def materials(a):
    g, prints = {"grain": a}, f"{a}/pm9500_decals.png"
    m = {n: pl.material(n, c, 0.55) for n, c in pm9500_art.SWATCH.items()} | {
        "case": pl.material("case", "#cfcbbf", 0.56, normal=0.24, **g),
        "cover": pl.material("cover", "#c1beb8", 0.5, normal=0.2, **g),
        "key": pl.material("key", "#dad8d1", 0.5, tex=f"{a}/pm9500_keys.png", grain=a, normal=0.07),
        "steel": pl.material("steel", "#bcbdbb", 0.38, 0.88),
        "chrome": pl.material("chrome", "#d2d2d0", 0.32, 0.6),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=prints, blend=True),
        "plate": pl.material("plate", "#ffffff", 0.52, tex=prints),
        "behind": pl.material("behind", "#ffffff", 0.52, tex=prints),
    }
    m["behind"]["noao"] = True  # sheet of the power supply behind the rear grille
    m["chrome"]["noao"] = True  # the small bright parts sit deep in the port column
    return m


def on(at, p):
    return tuple(a + b for a, b in zip(at, p, strict=True))


def cables(m, arts):
    p, ends = [], []
    bx, by, _ = AT_BOX
    # keyboard: coiled lead from its left end, between the tower and the display, to the one bus port
    for s, (x, y, z) in zip((-1, 1), inp.SOCKETS, strict=True):
        q, e = inp.plug(m, arts)
        for o in q:
            geo.move(o, (x + s * 1.4, y, z), (0, 0, -90 * s))
        p += place(q, AT_KBD)
        ends.append(on(AT_KBD, (x + s * e, y, z)))
    q, e = inp.plug(m, arts)
    x, z = pm9500_rear.at(*pm9500_rear.PORTS["adb"])
    seat = by + pm9500_rear.SEAT + 3.6
    for o in q:
        geo.move(o, (bx + x, seat, z), (0, -90, 0))
    p += q
    a = (bx + x, seat + e, z)
    x, y, z = ends[0]
    lx = -217.0
    p.append(
        geo.tube(
            "bus",
            [
                (x + 1, y, z),
                (x + 0, y + 1, z - 1),
                (x - 3, y + 8, z - 9),
                (x - 2, y + 26, 5),
                (lx + 6, y + 52, 3),
                (lx, -206, 5.0),
                (lx, -196, 8.4),
            ],
            2.4,
            m["cable"],
            7,
            5,
        )
    )
    p.append(coil("coil", [(lx, -196, 8.4), (lx + 1, -60, 8.4), (lx, 84, 8.4)], 5.9, 2.4, 41, m["cable"], 4, 7))
    p.append(geo.tube("bus", [(lx, 84, 8.4), (lx, 97, 4), (lx - 1, 170, 2.6), (lx - 10, 222, 2.6), (lx - 32, a[1] + 38, 5), (a[0] + 4, a[1] + 44, 40), (a[0] + 1, a[1] + 34, 110),
                              (a[0], a[1] + 16, a[2] - 14), (a[0], a[1] + 4, a[2] - 1), (a[0], a[1] - 1, a[2])], 2.4, m["cable"], 6, 5))  # fmt: skip
    # mouse, chained to the right end of the keyboard
    x, y, z = ends[1]
    th = math.radians(MOUSE_RZ)
    mx, my = AT_MOUSE[0] - math.sin(th) * 118, AT_MOUSE[1] + math.cos(th) * 118
    way = [(x - 1, y, z), (x + 8, y + 0.5, z - 3), (x + 20, y + 5, 7), (x + 30, y + 16, 2.4), (x + 38, y + 31, 2.0), (x + 50, y + 40, 2.0), (x + 60, y + 34, 2.0),
           (mx + 5, my + 38, 2.0), (mx + 2.4, my + 20, 4.4), (mx + 0.5, my + 8, 7.8), (mx, my - 1, 9)]  # fmt: skip
    p.append(geo.tube("mlead", way, 2.0, m["cable"], 8, 4))
    # mains: from the wall to the inlet; the switched outlet stays free
    x, z = pm9500_rear.at(*pm9500_rear.INLET)
    x += bx
    face = by + pm9500_rear.FACE - 5.5
    q = [ports.iec_plug(m, 0, 0, 0, False, "mains")]
    p += [geo.move(o, (x, face, z), (0, 90, 0)) for o in q]
    y = face + 56
    p.append(geo.tube("mains", [(x, y, z), (x - 1, y + 14, z - 3), (x - 24, y + 42, z - 52), (x - 58, y + 58, z - 150), (x - 78, y + 66, 70), (x - 84, y + 80, 14), (x - 86, y + 112, 4.4),
                                (x - 86, y + 150, 6), (x - 86, y + 170, 8.5)], 3.8, m["mains"], 7, 5))  # fmt: skip
    p += nema(m, "mains", (x - 86, y + 200, 8.6), 0)
    for o in p:
        geo.shade(o, math.radians(62 if o.name.split(".")[0] in ("bus", "coil", "mlead", "mains") else 38))
    return p


def far_box(m):
    """The case for a distance: bowed bezels, the strip beside them, the bulges, the rim and the block of the rear."""
    k, z1 = m["case"], pm9500_case.Z1
    xs = [q8.BX - 61 + 122 * i / 6 for i in range(7)]
    front = [(-98, 0), *((x, -q8.BOW * q8.wave(x)) for x in xs), (68, 0), (68, q8.STRIP)]
    out = [geo.prism("f", [*front, (98, q8.STRIP), (98, q8.YB), (-98, q8.YB)], "z", q8.Z0, z1, k)]
    x, z = pm9500_rear.at(154.2, 337.6)
    out.append(geo.box("f", (62.8, 8, 150), (x, q8.YB, z - 75), k, 0))
    for y in q8.BUMPS:
        for s in (-1, 1):
            pts = [(s * 97, y - 30), (s * 102.5, y - 20), (s * 104.8, y), (s * 102.5, y + 20), (s * 97, y + 30)]
            out.append(
                geo.loft(
                    "f",
                    [geo.xy(pts, z) for z in (0, 118)]
                    + [geo.xy([(s * 97 + (q - s * 97) * 0.4, y + (r - y) * 0.6) for q, r in pts], 137)],
                    k,
                )
            )
    return out


def build(a, arts):
    m = materials(a)
    base, rear, cover = pm9500_case.base(m, arts), pm9500_rear.panel(m, arts), pm9500_case.cover(m, arts)
    for g in (base, rear, cover):
        place(g, AT_BOX)
    q = inp.keyboard(m, arts)
    keys = place([*q["keys"], *q["case"]], AT_KBD) + place(inp.mouse(m, arts), AT_MOUSE, MOUSE_RZ)
    wires, system = cables(m, arts), [*base, *rear]
    for g in (system, cover, keys, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [
            *place(far_box(m), AT_BOX),
            *place(inp.far_keyboard(m), AT_KBD),
            *place(inp.far_mouse(m), AT_MOUSE, MOUSE_RZ),
        ]

    x, y, _ = AT_BOX
    controls = pm9500_case.controls(cover, AT_BOX)
    controls |= {f"lamp_{w}": lamp("keys", named(keys, "lamp" + w), "#7be33c") for w in ("num", "caps", "scroll")}
    return {
        "controls": controls,
        "groups": {"system": system, "keys": keys, "cables": wires},
        "ground": paint(m["case"]),
        "far": far,
        "far_size": 2048,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_cover": {
                "of": "system",
                "parts": cover,
                "pivot": (x, y + 195, 215),
                "move": (0, -13, 470),
                "order": 1,
            }
        },
        "bays": {"system": ((x - 85, y + 30, 21), (x + 85, y + 362, 416))},
    }


from machines.pm9500.open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
