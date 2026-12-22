"""Commodore VIC-20 (1980-81) desk set for the station vic20: early West German unit with the two-pin 9 V AC inlet and
the coloured VIC=20 badge, C2N cassette recorder (c2n.py) and Commodore 1702 monitor (commodore.monitor1702).

MEASURED   computer 404 W x 216 D x 75 H mm with the shroud, recorder 195 x 150 x 50 mm. Item by item: vic20.sources.md.

How the case comes apart (the desk mates stay closed):
  panel_top   (group system) upper half with ribs, badges and power light. Three screws underneath, then the front edge
              lifts and the half swings back 75 degrees about its rear edge. Order 1.
  panel_keys  (group keys) the keyboard is screwed to the upper half and swings with it. Order 1.
What is left is the lower half with its lip, feet and connectors, and an empty bay.
"""

import math

import c64
import commodore as cbm
import geo
import pipeline as pl
from machines import c2n, paint, place, vic20_art, vic20_case, vic20_ports

AT_BOX, AT_MON, AT_REC = (-90, -190, 0), (-90, -4, 0), (246, -196, 0)


def art(a):
    return vic20_art.artwork(a, c64.key_list(), c64.top_size, c64.front_size)


def materials(a):
    g = {"grain": a}
    m = cbm.materials(a)
    m |= {n: pl.material(n, c, 0.6) for n, c in vic20_art.SWATCH.items() if n not in m}
    return m | {
        "case": pl.material("case", "#cfc7b2", 0.55, normal=0.2, **g),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/c64_keys.png", grain=a, normal=0.06),
        "led": pl.material("led", "#8e1410", 0.16),
        "alu": pl.material("alu", "#c3c3c6", 0.42, 0.55),
    }


def cables(m):
    """Recorder lead to the cassette port; sound and picture lead from the video socket to the front jacks of the monitor."""
    p = []
    bx, by = AT_BOX[:2]
    rx, ry = AT_REC[:2]
    z = 11.0
    # recorder: the plug sits on the contact tongue, its mouth 5 mm inside the ends of the contacts
    x, y = bx + vic20_ports.CASSETTE, by + vic20_ports.FINGERS - 7.0
    p += [geo.move(o, (x, y, z)) for o in c2n.plug(m)]
    e = y + c2n.NECK
    cx, cz = rx + c2n.CABLE[0], c2n.CABLE[1]
    cy = ry + c2n.D / 2
    p.append(geo.tube("reclead", [(x, e - 2, z), (x + 1, e + 8, 8.4), (x + 12, e + 21, 3.6), (x + 44, e + 28, 2.7), (x + 150, e + 28, 2.7), (x + 262, e + 22, 2.7), (cx - 75, cy + 78, 2.7),
                                  (cx - 18, cy + 62, 2.7), (cx + 3, cy + 34, 5.0), (cx, cy + 10, cz - 2), (cx, cy - 8, cz)], 2.6, m["lead"], 7, 5))  # fmt: skip
    # five-pin plug at the computer, two phono plugs in the composite jacks behind the monitor's front door
    x, y, z = bx + vic20_ports.VIDEO, by + c64.REAR - 3.0, vic20_ports.DINZ
    p += cbm.din_plug(m, x, y, z)
    jy, jz = AT_MON[1] + 1.9 - 5.0, 33.5
    fork = (18, y + 47, 5.0)
    p.append(geo.tube("av", [(x, y + 33, z), (x + 3, y + 41, 13), (x + 24, y + 49, 3.4), (x + 60, y + 49, 2.6), fork], 2.6, m["cable"], 7, 5))
    for jx, col in ((131.6, "yellow"), (150.4, "white")):
        ax = AT_MON[0] + jx
        for name, turn, mat in (("phono", ((4.9, 0.2), (5.3, 0.8), (5.3, 13), (4.2, 17), (3.0, 22), (2.4, 27)), "cable"), ("band", ((5.45, 3), (5.45, 5.5)), col)):
            rings = [geo.xz([(ax + q * math.cos(math.tau * i / 14), jz + q * math.sin(math.tau * i / 14)) for i in range(14)], jy - d) for q, d in turn]
            p.append(geo.loft(name, rings, m[mat], name == "phono", name == "phono"))
        p.append(geo.tube("lead", [fork, (ax - 9, y + 45, 8), (ax - 1, jy - 37, 22), (ax, jy - 29, jz - 2), (ax, jy - 24, jz)], 1.7, m["cable"], 6, 5))
    return p


def build(a, arts):
    m = materials(a)
    up, low, lip = vic20_case.case(m)
    side_up, side_low = vic20_ports.side(m, arts, up, low, lip)
    rear, fill = vic20_ports.rear(m, low, lip)
    under = vic20_case.underside(m, arts, low)
    lid = vic20_case.top(m, arts, up) + side_up
    for ob in (low, lip):
        geo.shade(ob, math.radians(28))
    base = [low, lip, *side_low, *rear, *fill, *under]
    caps = [vic20_case.tilted(c64.keycaps(m, arts)), vic20_case.tilted(c64.spacebar(m, arts["capblank"]))] + vic20_case.keyplate(m)
    for g in (lid, base, caps):
        place(g, AT_BOX)
    rec = place(c2n.recorder(m, arts), AT_REC)
    mon, glass = cbm.monitor1702(m, arts, signal="front")
    place([*mon, glass], AT_MON)
    wires = cables(m)
    for g in (lid, base, caps, rec, mon, wires):
        cbm.swatch(g, arts["swatch"], m["flat"])

    def far():
        return [*place(vic20_case.far(m), AT_BOX), *place(c2n.far(m), AT_REC), *place(cbm.far_monitor(m), AT_MON)]

    x, y, _ = AT_BOX
    hinge = {"pivot": (x, y + c64.REAR, c64.PART), "axis": (1, 0, 0), "deg": -75, "order": 1}
    return {
        "groups": {"system": base, "keys": [], "recorder": rec, "monitor": mon, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "under": 4.85,  # mm: only the flat floors count as underside, else the rounded lower edge turns from dark to light halfway
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "recorder": (1024, 1024), "monitor": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {"panel_top": {"of": "system", "parts": lid, **hinge}, "panel_keys": {"of": "keys", "parts": caps, **hinge}},
        "bays": {"system": ((x - 184, y - 80, 6.5), (x + 184, y + 52, 26))},
    }
