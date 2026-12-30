"""Amstrad CPC 6128 (1985) desk set for the station amstradcpc: British QWERTY computer with the built-in
3-inch drive, and the CTM644 colour monitor (shared/amstrad_ctm644.py) that powers it.

MEASURED   computer 510 W x 170 D x 48 H mm, monitor 375 W x 365 D x 340 H mm (service manual, p. 31).
Everything else, line by line: sources.md. The computer's rear follows a Schneider-badged unit of the
same mouldings for its openings and an Amstrad unit for the bare edge connectors.

Three leads join the two: 5 V and the picture come out below the monitor's front edge and go to the
computer's rear, 12 V comes out of the computer and goes to the socket in the monitor's front strip.

How the case comes apart (all in the group "system"):
  panel_top   the whole grey cover with the keyboard screwed into it. Seven screws underneath and two at the
              right side, then straight up 170 mm. The tray keeps the sockets, the lower part of the rear
              port panel, the disc drive's place and the 12 V lead. Order 1.
"""

import math

import geo
import pipeline as pl
from commodore import swatch
from keyboard import U, tilt_onto
from machines import paint, place
from machines.cpc import art as cpc_art, case as cpc_case, keys as cpc_keys, ports as cpc_ports
from machines.shared import amstrad_ctm644

AT_BOX, AT_MON = (0, -230, 3.5), (0, -42, 0)
def art(a):
    return cpc_art.artwork(a, cpc_keys.sizes())


def materials(a):
    deep = pl.material("deep", "#040405", 1.0)  # what lies behind the openings: no sheen at a low angle
    deep.node_tree.nodes["Principled BSDF"].inputs["Specular IOR Level"].default_value = 0.0
    g = {"grain": a}
    plain = {n: pl.material(n, c, 0.55) for n, c in cpc_art.SWATCH.items()}
    return plain | {
        "case": pl.material("case", "#3d4147", 0.5, normal=0.3, **g),
        "mcase": pl.material("mcase", "#3a3d43", 0.5, normal=0.25, **g),
        "tray": pl.material("tray", "#292b2f", 0.55, normal=0.2, **g),
        "face": pl.material("face", "#2b2d31", 0.6, normal=0.32, **g),
        "key": pl.material("key", "#ffffff", 0.48, tex=f"{a}/cpc_keys.png", grain=a, normal=0.12),
        "keylow": pl.material("keylow", "#ffffff", 0.48, tex=f"{a}/cpc_keys.png", grain=a, normal=0.12),
        "deep": deep,
        "pad": pl.material("pad", "#17181a", 0.7),
        "chrome": pl.material("chrome", "#b0b2b4", 0.35, 0.9),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/cpc_decals.png", blend=True),
        "plate": pl.material("flat", "#ffffff", 0.56, tex=f"{a}/cpc_decals.png"),
        "screen": pl.material("screen", "#1a2420", 0.1),
        "tube": pl.material("tube", "#2c3533", 0.12),
    }


def sockets(m):
    """What the circuit board carries behind the openings; it stays in the tray."""
    f, t = cpc_case.FACE, cpc_ports.turn
    p = t(cpc_ports.edge(m, 17, 47, -11.4), (-199.5, f - 1.0, 10.0)) + t(cpc_ports.edge(m, 25, 67.5, -3.8), (-115, f - 1.0, 10.0)) + t(cpc_ports.edge(m, 17, 47, 16.5), (21, f - 1.0, 10.0))
    p += t(cpc_ports.gland(m), (-62.8, f, 15.5)) + t(cpc_ports.dc_jack(m), (-45, f - 0.8, 16.8)) + t(cpc_ports.din(m, cpc_ports.SIX), (-24.8, f - 0.6, 18.2))
    p += t(cpc_ports.switch(m), (75.3, f, 17.8)) + t(cpc_ports.wheel(m), (111.2, f, 20.0))
    x = -cpc_case.W / 2 + cpc_case.PANEL
    # left side: turned so that they look along -x
    p += t(cpc_ports.din(m, cpc_ports.FIVE), (x + 2.6, 118 - 85, 17.5), 90) + t(cpc_ports.joystick(m), (x - 0.4, 90.5 - 85, 15.4), 90) + t(cpc_ports.stereo(m), (x, 68 - 85, 13.0), 90)
    return p


def computer(m, arts):
    base = cpc_case.tray(m) + cpc_case.rear_panel(m) + sockets(m) + cpc_case.fills(m)
    base += place(cpc_case.drive(m), cpc_case.DRIVE)
    base.append(cpc_case.plate(m, arts, "under", 50, 50, (*cpc_case.under(255.5, 83.7), -0.06), (1, 0, 0), (0, -1, 0)))
    low, high = [], []
    for q in cpc_case.rear_labels(m, arts):
        (low if min(v.co.z for v in q.data.vertices) < 0 else high).append(q)
    top = [cpc_case.cover(m), *cpc_case.labels(m, arts), *high, *cpc_keys.keyboard_unit(m, arts)]
    return base + low, top


# --- leads -----------------------------------------------------------------------


def cables(m):
    k, join = m["cable"], cpc_ports.lead
    bx, by, bz = AT_BOX
    my = AT_MON[1]
    f = by + cpc_case.FACE
    p = []
    # picture: from below the monitor's front edge to the 6-pin socket
    x, z = bx - 24.8, bz + 18.2
    mx = amstrad_ctm644.CORDS
    p += cpc_ports.turn(cpc_ports.din_plug(m), (x, f - 0.6, z))
    p.append(join([(x, f + 45, z), (x + 5, f + 55, z - 5), (x + 26, f + 58, 10)], ((22, f + 55, 9.2), (108, f + 58, 9.2), 12, 6.6),
                  [(124, f + 66, 3.6), (126, my - 28, 2.7), (106, my - 18, 2.6), (40, my - 20, 2.6), (mx[1] + 16, my - 21, 2.6), (mx[1] + 2, my - 13, 2.7), (mx[1], my + 2, 3.0), (mx[1], my + 14, 9)], 2.5, k))  # fmt: skip
    # 5 V: from below the monitor's front edge to the square block
    x, z = bx - 45, bz + 16.8
    p += cpc_ports.turn(cpc_ports.dc_plug(m), (x, f - 0.8, z))
    p.append(join([(x, f + 30, z), (x - 3, f + 42, z - 5), (x - 16, f + 60, 4.5), (x - 50, f + 66, 2.4), (x - 100, f + 62, 2.4)], ((-176, f + 48, 7.8), (-250, f + 44, 7.8), 13, 5.6),
                  [(-266, f + 54, 2.6), (-262, my - 24, 2.2), (-238, my - 15, 2.2), (-150, my - 17, 2.2), (mx[0] - 18, my - 19, 2.2), (mx[0] - 3, my - 12, 2.4), (mx[0], my + 2, 3.0), (mx[0], my + 14, 9)], 2.0, k))  # fmt: skip
    # 12 V: out of the computer into the front of the monitor
    x, z = bx - 62.8, bz + 15.5
    jx, jz = amstrad_ctm644.JACK
    p += cpc_ports.turn(cpc_ports.dc_plug(m), (jx, my + 0.6, jz), 180)
    p.append(join([(x, f + 11, z), (x - 4, f + 20, z - 5), (x - 40, f + 19, 3), (x - 86, f + 17, 2.4), (x - 98, f + 27, 3)], ((-148, f + 40, 8.0), (-86, f + 42, 8.0), 11, 5.6),
                  [(-70, f + 50, 9.5), (jx - 14, my - 50, 11), (jx - 3, my - 41, 15), (jx, my - 30, jz)], 2.2, k))  # fmt: skip
    # mains: out from under the rear edge, along the desk to its plug
    rx, ry = amstrad_ctm644.MAINS, my + amstrad_ctm644.REAR
    p.append(geo.tube("lead", cpc_ports.bend([(rx, ry - 26, 9), (rx, ry - 12, 3.4), (rx + 1, ry + 8, 3.0), (rx + 7, ry + 42, 3.0), (rx + 21, ry + 67, 3.4), (rx + 39, ry + 79, 7), (rx + 53, ry + 87, 9.0)]), 2.9, k, 8, 1))
    p += cpc_ports.turn(cpc_ports.mains_plug(m), (rx + 79, ry + 102, 0), -60)
    for o in p:
        geo.shade(o, math.radians(75 if o.name.split(".")[0] == "lead" else 40))
    return p


# --- far version ---------------------------------------------------------------------


def far_box(m):
    k = m["case"]
    d = cpc_case.deck
    pts = [(-83.5, 1), (-83.5, d(-83.5)), (58, d(58)), (58.4, 43), (85, 44.5), (85, 1)]
    out = [geo.prism("f", pts, "x", -255, 147, k), geo.box("f", (108, 170, 43.5), (201, 0, 1), k, 0)]
    for x0, x1, r0, r1 in ((0, 18, 0, 1), (0, 18, 1, 2), (0, 18, 2, 3), (0, 18, 3, 4), (0, 18, 4, 5)):
        a, b = cpc_keys.KX + x0 * U + 2, cpc_keys.KX + x1 * U - 2
        q = geo.box("f", (b - a, (r1 - r0) * U - 4, 10), ((a + b) / 2, -(r0 + r1) / 2 * U, 0), k, 0)
        y = cpc_keys.KD - 85
        out.append(tilt_onto(q, cpc_case.TILT, y, d(y) - 2.2))
    return out


def build(a, arts):
    m = materials(a)
    m["flat"] = m["plate"]
    base, top = computer(m, arts)
    place(base, AT_BOX)
    place(top, AT_BOX)
    mon, glass = amstrad_ctm644.monitor(m, arts)
    place([*mon, glass], AT_MON)
    wires = cables(m)
    uv = {n: q for n, q in arts["swatch"].items() if n != "chrome"}
    for g in (base, top, mon, wires):
        swatch(g, uv, m["plate"])

    def far():
        return [*place(far_box(m), AT_BOX), *place(amstrad_ctm644.far(m), AT_MON)]

    x, y, z = AT_BOX
    return {
        "groups": {"system": base, "monitor": mon, "cables": wires},
        "glass": glass,
        "controls": cpc_case.controls(base, top, AT_BOX),
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "ao_size": {"system": (2048, 2048), "monitor": (1024, 1024)},
        "planar": {"system": ("key",)},
        "panels": {"panel_top": {"of": "system", "parts": top, "pivot": (x, y, z + 20), "move": (0, 0, 170), "order": 1}},
        "bays": {"system": ((x - 225, y - 70, z + 12), (x + 145, y + 50, z + 20))},
    }


from machines.cpc.open import open_art, open_kit  # noqa: E402, F401
