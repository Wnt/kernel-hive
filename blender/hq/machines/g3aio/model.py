"""Apple Power Macintosh G3 All-in-One (M4787, 1998), the computer in one case sold to schools and called the "Molar Mac": 15-inch
tube, floppy, Zip and CD-ROM drives, stereo speakers, AppleDesign Keyboard and ADB Mouse II, all leads.

MEASURED   402 W x 498 H x 450 D mm (Apple's service manual). The shape comes from six photographs solved together. Item by item:
           sources.md.

How the case comes apart (service manual, "Take Apart"), group "system":
  panel_carrier  loosen the four screws at the rear and pull the chassis carrier with its door, the ports and the logic board straight
                 back. 330 mm. Order 1.
  panel_door     unhook the front door at its lower edge and pull it forward. 120 mm. Order 2.
The housing (sides, top and rear in one) goes back and up, the tube bezel stays with the tube until the housing is off.
The bay is the room of the chassis carrier.
"""

import math

import art as art2d
import geo
import pipeline as pl
import ports
from commodore import swatch
from commodore_live import named
from machines.shared import apple_ext2_input as inp
from machines import paint, place
from machines.g3aio import (
    art as g3aio_art, case as g3aio_case, front as g3aio_front, keys as g3aio_keys, milk as g3aio_milk,
    rear as g3aio_rear, screen as g3aio_screen
)
from machines.g3aio import form as f
from machines.shared.apple_live import lamp
from machines.shared.apple_rgb_a2m6014 import nema
from machines.quadra800.marks import patches

AT, AT_KBD, AT_MOUSE = (0, -110, 0), (-20, -350, 0), (300, -350, 0)
MOUSE_RZ = -8


def art(a):
    at, pics = art2d.Atlas(3072, 1792), {}
    for part in (g3aio_art, inp, g3aio_keys):
        part.prints(pics.__setitem__)
    for n in ("k_label", "k_apple", "k_undo", "k_cut", "k_copy", "k_paste", "k_num", "k_caps", "k_scroll"):
        del pics[n]  # of the Extended Keyboard II only
    out = {n: (at.add(p), p.width / p.height) for n, p in sorted(pics.items(), key=lambda q: -q[1].height)}
    out["swatch"] = patches(at.add, g3aio_art.SWATCH)
    at.im.save(f"{a}/g3aio_decals.png")
    out["keys"] = inp.keytops(f"{a}/g3aio_keys.png")
    g3aio_milk.sheets(a)
    g3aio_screen.save()
    return out


def materials(a):
    g = {"grain": a}
    m = {n: pl.material(n, c, 0.55) for n, c in g3aio_art.SWATCH.items()} | {
        "case": pl.material("case", "#cfcbbf", 0.52, normal=0.22, **g),
        "base": pl.material("base", "#b9b8ab", 0.58, normal=0.22, **g),
        "key": pl.material("key", "#dedcd6", 0.5, tex=f"{a}/g3aio_keys.png", grain=a, normal=0.07),
        "steel": pl.material("steel", "#c3c4c2", 0.36, 0.85),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/g3aio_decals.png", blend=True),
        "plate": pl.material("plate", "#ffffff", 0.5, tex=f"{a}/g3aio_decals.png"),
        "milk": g3aio_milk.material(pl, a),
        "glow": pl.material("glow", "#d3d0c8", 0.5),  # shallow hollows, free of the baked shade
        "screen": pl.material("screen", "#23282a", 0.1),
        "tube": pl.material("tube", "#23282a", 0.12),
    }
    m["glow"]["noao"] = True
    return m


def on(at, p):
    return tuple(a + b for a, b in zip(at, p, strict=True))


def cables(m, arts):
    p = []
    seat = AT[1] + g3aio_rear.SEAT + 1.0
    # keyboard: a straight lead from its left end round the computer to the bus port
    ends = []
    for s, (x, y, z) in zip((-1, 1), g3aio_keys.SOCKETS, strict=True):
        q, e = inp.plug(m, arts)
        for o in q:
            geo.move(o, (x + s * 1.4, y, z), (0, 0, -90 * s))
        p += place(q, AT_KBD)
        ends.append(on(AT_KBD, (x + s * e, y, z)))
    q, e = inp.plug(m, arts)
    bx, bz = g3aio_rear.PORTS["adb"]
    for o in q:
        geo.move(o, (AT[0] + bx, seat, bz))
    p += q
    b = (AT[0] + bx, seat + e, bz)
    x, y, z = ends[0]
    way = [
        (x + 1, y, z),
        (x - 10, y + 1, z - 4),
        (x - 20, y + 10, 5),
        (x + 6, y + 60, 2.4),
        (x + 32, y + 150, 2.4),
        (x + 28, 60, 2.4),
        (x + 30, 230, 2.4),
        (x + 60, 360, 2.4),
        (-110, 410, 2.4),
        (b[0] - 60, b[1] + 62, 2.4),
        (b[0] - 12, b[1] + 50, 3),
    ]
    p.append(geo.tube("bus", way, 2.3, m["cable"], 7, 5))
    rise = [
        (b[0] - 12, b[1] + 50, 3),
        (b[0] - 7, b[1] + 46, 12),
        (b[0] - 2, b[1] + 34, 60),
        (b[0], b[1] + 14, b[2] - 10),
        (b[0], b[1] + 2, b[2] - 1),
        (b[0], b[1] - 2, b[2]),
    ]
    p.append(geo.tube("busrise", rise, 2.3, m["cable"], 7, 5))
    # mouse, chained to the right end of the keyboard
    x, y, z = ends[1]
    th = math.radians(MOUSE_RZ)
    mx, my = AT_MOUSE[0] - math.sin(th) * 118, AT_MOUSE[1] + math.cos(th) * 118
    way = [
        (x - 1, y, z),
        (x + 8, y + 1, z - 3),
        (x + 18, y + 8, 5),
        (x + 24, y + 24, 2.2),
        (x + 34, y + 44, 2.0),
        (x + 56, y + 50, 2.0),
        (x + 78, y + 34, 2.0),
        (mx + 10, my + 44, 2.0),
        (mx + 4, my + 18, 4.6),
        (mx + 0.8, my + 7, 7.8),
        (mx, my - 1, 9),
    ]
    p.append(geo.tube("mlead", way, 2.0, m["cable"], 8, 4))
    # mains
    ix, iz = g3aio_rear.INLET
    face = AT[1] + g3aio_rear.WELL + 9.0
    plug = ports.iec_plug(m, 0, 0, 0, False, "mains")
    geo.move(plug, (AT[0] + ix, face, iz), (0, 90, 0))
    p.append(plug)
    y = face + 56
    p.append(
        geo.tube(
            "mains",
            [
                (ix, y, iz),
                (ix, y + 12, iz - 3),
                (ix + 2, y + 34, iz - 70),
                (ix + 4, y + 42, 120),
                (ix + 6, y + 50, 34),
                (ix + 16, y + 66, 5),
                (ix + 50, y + 74, 4.4),
                (ix + 86, y + 76, 5),
                (ix + 104, y + 78, 8.5),
            ],
            3.8,
            m["mains"],
            8,
            5,
        )
    )
    w = nema(m, "mains", (0, 0, 8.6), 0)
    for o in w:
        geo.move(o, (ix + 134, y + 78, 0), (0, 0, -90))
    p += w
    for o in p:
        geo.shade(o, math.radians(62 if o.name.split(".")[0] in ("bus", "busrise", "mlead", "mains") else 38))
    return p


def far_box(m):
    k, out = m["case"], []

    def ring(z):
        half = [
            *f.plan(z, 74, 3, 4),
            *((f.side(y, z), y) for y in (150, 220, 300, 370, 425)),
            (f.side(425, z) - 6, 445),
            (120, 447.4),
        ]
        return [*half, *((-x, y) for x, y in reversed(half[1:]))]

    loops = [
        geo.xy(
            ring(z),
            lambda x, y, z=z: (
                (z if z > 58 or abs(x) < 160 else 72.0) if z > 95 or y < 80 else 96.0 - (96 - z) * max(0, 1 - y / 200)
            ),
        )
        for z in (57, 74, 110, 196, 260, 330)
    ]

    def rim(x, y):
        if y < 74:
            return f.lid(min(abs(x), 190), max(y, 24)) - 3
        return max(f.wave(y), f.RIM) if y < 426 else f.RIM

    top = ring(430)
    loops.append(geo.xy(top, rim))
    for s in (0.97, 0.86, 0.62, 0.3):
        pts = [(x * s, 235 + (y - 235) * (s if y > 235 else min(1, s + 0.08 * (s > 0.8)))) for x, y in top]
        loops.append(geo.xy(pts, lambda x, y: f.lid(x, max(20, min(y, 446.9))) + 0.6))
    out.append(geo.loft("f", loops, k, True, True))
    foot = [(x * 1.012, 230 + (y - 230) * 1.012) for x, y in g3aio_case.FOOTPRINT]
    foot = [*foot, *((-x, y) for x, y in reversed(foot[1:]))]
    out.append(
        geo.loft(
            "f",
            [geo.xy(foot, 1), geo.xy(foot, lambda x, y: 57.5 if y < 205 else 57.5 - min(1, (y - 205) / 160) * 35.0)],
            k,
            True,
            True,
        )
    )
    return out


def build(a, arts):
    m = materials(a)
    front = g3aio_front.door(m, arts)
    carrier = g3aio_rear.carrier(m, arts)
    body = [
        *g3aio_case.bezel(m, arts),
        *g3aio_case.flanks(m, arts),
        *g3aio_case.top(m),
        *g3aio_rear.panel(m, arts),
        *g3aio_rear.tub_screws(m, arts),
        *g3aio_case.chassis_bottom(m),
        *g3aio_case.base(m),
        *g3aio_case.shield(m),
    ]
    glass, edge = g3aio_case.tube(m)
    body.append(edge)
    for g in (front, carrier, body, [glass]):
        place(g, AT)
    q = g3aio_keys.keyboard(m, arts)
    keys = place([*q["keys"], *q["case"]], AT_KBD)
    keys += place(inp.mouse(m, arts), AT_MOUSE, MOUSE_RZ)
    wires = cables(m, arts)
    for g in (front, carrier, body, keys, wires):
        swatch(g, arts["swatch"], m["plate"])

    def far():
        return [*place(far_box(m), AT), *place(g3aio_keys.far(m), AT_KBD), *place(inp.far_mouse(m), AT_MOUSE, MOUSE_RZ)]

    y = AT[1]
    controls = g3aio_front.controls(front, AT)
    controls |= {f"lamp_{w}": lamp("keys", named(keys, "lamp" + w), "#7be33c") for w in ("num", "caps", "scroll")}
    return {
        "controls": controls,
        "groups": {"system": body, "keys": keys, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {
            "panel_carrier": {
                "of": "system",
                "parts": carrier,
                "pivot": (0, y + 440, 180),
                "move": (0, 330, 0),
                "order": 1,
            },
            "panel_door": {"of": "system", "parts": front, "pivot": (0, y + 10, 60), "move": (0, -120, 0), "order": 2},
        },
        "bays": {"system": ((-120, y + 200, 104), (120, y + 425, 225))},
    }


from machines.g3aio.open import open_art, open_kit  # noqa: E402

__all__ = ["art", "build", "open_art", "open_kit"]
