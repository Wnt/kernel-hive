"""Commodore VIC-20 (1980-81) desk set for the station vic20: early West German unit with the two-pin 9 V AC inlet and
the coloured VIC=20 badge, C2N cassette recorder (shared/c2n.py) and Commodore 1702 monitor (commodore.monitor1702).

MEASURED   computer 404 W x 216 D x 75 H mm with the shroud, recorder 195 x 150 x 50 mm. Item by item: sources.md.

How the case comes apart (the desk mates stay closed):
  panel_top   (group system) upper half with ribs, badges and power light. Three screws underneath, then the front edge
              lifts and the half swings back 75 degrees about its rear edge. Order 1.
  panel_keys  (group keys) the keyboard is screwed to the upper half and swings with it. Order 1.
What is left is the lower half with its lip, feet and connectors, and an empty bay.
"""

import math

from machines.c64 import desk as c64
import commodore as cbm
import commodore_live as live
import geo
import pipeline as pl
from machines import paint, place
from machines.shared import c2n
from machines.vic20 import art as vic20_art, case as vic20_case, ports as vic20_ports

AT_BOX, AT_MON, AT_REC = (-90, -190, 0), (-90, -4, 0), (246, -196, 0)


def art(a):
    return vic20_art.artwork(a, c64.key_list(), c64.top_size, c64.front_size)


def materials(a):
    g = {"grain": a}
    m = cbm.materials(a)
    m |= {n: pl.material(n, c, 0.6) for n, c in vic20_art.SWATCH.items() if n not in m}
    screw = pl.material("screw", "#c4c5c4", 0.34, 0.9)
    screw["noao"] = 1  # at the bottom of its well, else black
    belly = pl.material("belly", "#cfc7b2", 0.55, normal=0.2, **g)
    belly["noao"] = 1  # the recorder's rounded underside, too high for "under"
    return m | {
        "case": pl.material("case", "#cfc7b2", 0.55, normal=0.2, **g),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/c64_keys.png", grain=a, normal=0.06),
        "screw": screw,
        "belly": belly,
        "led": pl.material("led", "#5c0a0f", 0.16),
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
                                  (cx - 18, cy + 66, 2.7), (cx + 3, cy + 42, 4.6), (cx + 1, cy + 20, 17), (cx, cy + 5, cz - 0.6), (cx, cy - 2, cz)], 2.6, m["lead"], 7, 5))  # fmt: skip
    # five-pin plug at the computer, two phono plugs in the composite jacks behind the monitor's front door
    x, y, z = bx + vic20_ports.VIDEO, by + c64.REAR - 3.0, vic20_ports.DINZ
    p += din_plug(m, x, y, z)
    jy, jz = AT_MON[1] + 1.9 - 5.0, 33.5
    fork = (18, y + 47, 5.0)
    p.append(geo.tube("av", [(x, y + 33, z), (x + 3, y + 41, 13), (x + 24, y + 49, 3.4), (x + 60, y + 49, 2.6), fork], 2.6, m["cable"], 7, 5))
    for jx, col in ((131.6, "yellow"), (150.4, "white")):
        ax = AT_MON[0] + jx
        turn = [(4.8, 0.2), (5.2, 0.8), (5.3, 13), (3.9, 17.5), *ribbed(3.6, 2.8, 18, 27, 3)]
        p.append(turned("phono", [(q, -d) for q, d in turn], (ax, jy, jz), "y", m[col], 14))
        p.append(geo.tube("lead", [fork, (ax - 9, y + 45, 8), (ax - 1, jy - 37, 22), (ax, jy - 29, jz - 2), (ax, jy - 24, jz)], 1.7, m["cable"], 6, 5))
    return p + supply_lead(m)


def turned(name, turn, at, axis, mat, n):
    """Body of revolution along y or x from (radius, distance) pairs."""
    lay = {"x": geo.yz, "y": geo.xz}[axis]
    a, b, c = {"x": (at[1], at[2], at[0]), "y": (at[0], at[2], at[1])}[axis]
    return geo.loft(name, [lay([(a + q * math.cos(math.tau * i / n), b + q * math.sin(math.tau * i / n)) for i in range(n)], c + d) for q, d in turn], mat)


def ribbed(r0, r1, a, b, n):
    """Strain relief: `n` ribs that taper from r0 to r1 between a and b."""
    out = []
    for i in range(n):
        q, d = r0 + (r1 - r0) * i / (n - 1), a + (b - a) * i / n
        out += [(q, d), (q - 0.1, d + (b - a) / n * 0.6), (q - 0.9, d + (b - a) / n * 0.68)]
    return out


def din_plug(m, x, y, z):
    """Five-pin plug pushed home: smooth body, then a long ribbed taper down to the lead."""
    turn = [(8.0, 3.0), (8.6, 3.6), (8.6, 17.5), (7.6, 19.0), *ribbed(7.2, 3.8, 19.4, 34, 5)]
    return [geo.cylinder("sleeve", 7.0, y - 1, y + 3.4, "y", m["steel"], (x, z), 16), turned("plug", turn, (x, y, z), "y", m["cable"], 16)]


def supply_lead(m):
    """9 V plug in its inlet, flat with rounded ends, and its lead to behind the desk. The transformer is not shown."""
    x, y, z = AT_BOX[0] + vic20_ports.XF, AT_BOX[1] + 65.8, 22.3
    body = [geo.yz(geo.rrect(w, h, h / 2 - 0.05, 4, y, z), x + d) for w, h, d in ((18.6, 9.4, -7), (18.6, 9.4, 8.5), (17.6, 8.4, 9.6), (10.6, 7.2, 12.6))]
    p = [geo.loft("plug9v", body, m["cable"])]
    p.append(turned("relief9v", ribbed(3.6, 2.4, 12.4, 24, 4), (x, y, z), "x", m["cable"], 10))
    p.append(geo.tube("lead9v", [(x + 22, y, z), (x + 31, y + 4, z - 1.5), (x + 37, y + 20, 15), (x + 37, y + 48, 10.0), (x + 35, y + 78, 8.6), (x + 33, y + 104, 7.8),
                                 (x + 32, y + 134, 4.4), (x + 32, y + 172, 1.8), (x + 36, 240, 1.8), (x + 30, 440, 1.8)], 1.7, m["cable"], 6, 6))  # fmt: skip
    return p


def lighter(mon, rec, m):
    """Triangles and a draw saved on the desk mates where nobody can look: the backs of sockets, knobs and screws that sit in
    a wall of the monitor, and the recorder's few prints, which join the mesh of its other prints (the same picture, nearly the same gloss)."""
    for o in live.named(mon, "rs", "ri", "rh", "rw", "scr", "well", "knob", "screw"):
        co = [v.co for v in o.data.vertices]
        if o.name.split(".")[0] == "scr" and min(c.z for c in co) < 80:
            continue  # stands clear of its wall
        vic20_case.unbacked(o, (0, 1 if co[0].y > 200 else -1, 0))
    for o in rec:
        if o.name.startswith("p_"):
            o.data.materials[0] = m["decal"]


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
    caps = vic20_case.caps(m, arts) + vic20_case.keyplate(m)
    for g in (lid, base, caps):
        place(g, AT_BOX)
    rec = place(c2n.recorder(m, arts), AT_REC)
    mon, glass = cbm.monitor1702(m, arts, signal="front")
    lighter(mon, rec, m)
    place([*mon, glass], AT_MON)
    wires = cables(m)
    for g in (lid, base, caps, rec, mon, wires):
        cbm.swatch(g, arts["swatch"], m["flat"])
    c64.lit_underside(mon, 3.01)

    def far():
        return [*place(vic20_case.far(m), AT_BOX), *place(c2n.far(m), AT_REC), *place(cbm.far_monitor(m), AT_MON)]

    x, y, z = AT_BOX
    controls = {
        "lamp_power": {"of": "system", "parts": live.named(lid, "led"), "at": (x + 154.4, y + vic20_case.BADGE, z + vic20_case.ztop(vic20_case.BADGE) + 2), "on": "#ff2b1c"},
        **c2n.controls(rec, AT_REC),
        **live.controls_1702(mon, AT_MON, 40),
    }
    hinge = {"pivot": (x, y + c64.REAR, c64.PART), "axis": (1, 0, 0), "deg": -75, "order": 1}
    return {
        "controls": controls,
        "groups": {"system": base, "keys": [], "recorder": rec, "monitor": mon, "cables": wires},
        "glass": glass,
        "ground": paint(m["case"]),
        "far": far,
        "noao": ("cables",),
        "under": 3.01,  # mm: only the flat floors count as underside, else the rounded lower edge turns from dark to light halfway
        "ao_size": {"system": (2048, 2048), "keys": (2048, 1024), "recorder": (1024, 1024), "monitor": (1024, 1024)},
        "planar": {"keys": ("key",)},
        "panels": {"panel_top": {"of": "system", "parts": lid, **hinge}, "panel_keys": {"of": "keys", "parts": caps, **hinge}},
        "bays": {"system": ((x - 184, y - 80, 6.5), (x + 184, y + 52, 26))},
    }


from machines.vic20.open import open_art, open_kit  # noqa: E402, F401
