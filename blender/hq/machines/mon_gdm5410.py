"""Display of the Sun Fire V120, a unit of its own so that another display can take its place: Sun's 21-inch FD Premium monitor, a
Sony GDM-5410, built by the functions of the Ultra 80 set (ultra80_desk.py), with its fixed 13W3 lead and Sun's adapter 530-2917 in
the HD15 socket of the server's graphics card. The mains lead is left out.

Frame: the desk of the V120 (v120_layout.py).
"""

import math

import geo
import ports as pt
import ultra_ports as up
from machines import paint, place
from machines import ultra80_art as ua
from machines import ultra80_case as uc
from machines import ultra80_desk as desk
from machines import ultra80_live as live
from machines import v120_layout as at
from machines.dl380g9_kit import cord

LAMPS = ("lamp_monitor", "lamp_source_0", "lamp_source_1")
LONG = 42.0  # the adapter: ESTIMATE, no picture of it was found


def art(a):
    decals, prints, _ = desk.artwork(a, usb=True)
    for n in ("kblogo", "lights"):
        del decals[n]
    decals["osd"] = desk.controls(lamps=True)
    return ua.sheets(a, decals, prints, {"dark": ua.SWATCH["dark"]}, ("fan2",))


def materials(a):
    m = desk.materials(uc.materials(a, "#a8a59e"), a)
    m["gold"] = m["steel"]
    return m


def adapter(m, x, z, y):
    """HD15 plug to 13W3 socket, moulded in one short body."""
    s = [(31, 15, 1.8, y + 1.0), (31, 15, 1.8, y + 15.5), (55, 16.5, 2.2, y + 25), (55, 16.5, 2.2, y + LONG - 2), (53.4, 15, 1.8, y + LONG - 0.8)]
    out = [pt.grip("adapter", s, m["lead"], x, z), geo.box("dnose", (16, 5.6, 7.2), (x, y + 0.4, z - 3.6), m["steel"], 0.6, 1)]
    out.append(geo.box("dflange", (52, 1.2, 13), (x, y + LONG - 0.5, z - 6.5), m["steel"], 0.3, 1))
    return out


def lead(m):
    """Monitor's fixed lead: down from the rear cover, through the clip at the neck, along the desk to the server's rear."""
    x, z, y = at.AT[0] + at.VGA[0], at.VGA[1], at.AT[1] + at.RI
    out = adapter(m, x, z, y)
    y += LONG + 0.4
    out += pt.dsub_plug(m, x, z, y, 54, 15.5, 38, "lead", 48.2, 8.6, 3.0, 12)
    y += 54
    mx, my, r = at.MON[0], at.MON[1] + desk.F0, 4.2
    way = [(mx, my + 476, 176), (mx, my + 474, 150), (mx + 2, my + 452, 108), (mx - 2, my + 388, 78), (mx - 22, my + 356, 56), (mx - 60, my + 372, 14), (mx - 130, my + 420, 4.6),
           (mx - 230, my + 478, r), (-120, 348, r), (-240, 366, r), (x + 60, 372, r), (x + 10, y + 44, 8), (x, y + 20, z - 5), (x, y - 2, z)]  # fmt: skip
    out.append(cord("vlead", way, r, m["lead"], 9, 8))
    c = geo.Vector((-240, 366, 8.6))  # ferrite core near the plug, drawn in the GDM-5410 manual, page 5
    e = geo.Vector((1, 0.0, 0)).normalized()
    n = geo.Vector((-e.y, e.x, 0))
    ring = [[c + e * d + n * (q * math.cos(t)) + geo.Vector((0, 0, q * math.sin(t))) for t in up.ring(12)] for d, q in ((-17, 5), (-16, 8.5), (16, 8.5), (17, 5))]
    out.append(geo.loft("core", ring, m["lead"]))
    clip = [[geo.Vector((mx - 22 + q * math.cos(t), my + 356 + d, 56 + q * math.sin(t))) for t in up.ring(12)] for q, d in ((5, -9), (8, -6), (8, 6), (5, 9))]
    out.append(geo.loft("vclip", clip, m["lead"]))
    return out


def build(a, arts):
    m = materials(a)
    parts, glass = desk.monitor(m, arts)
    parts += live.monitor_lamps(m, parts)
    place([*parts, glass], at.MON)
    groups = {"monitor": parts, "cables": lead(m)}
    return {
        "groups": groups,
        "glass": glass,
        "controls": live.gather({"monitor": parts}, {n: d for n, d in live.DESK.items() if n in LAMPS}, {}),
        "ground": paint(m["mcase"]),
        "far": lambda: place(desk.far_monitor(m), at.MON),
        "far_size": 2048,
        "noao": (),
        "ao_size": {"monitor": (2048, 2048), "cables": (1024, 512)},
    }
