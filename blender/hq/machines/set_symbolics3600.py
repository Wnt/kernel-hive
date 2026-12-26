"""Console of the Symbolics 3600, a unit of its own beside the cabinet: display on its foot, keyboard, three-button mouse, and the leads
between them and to the socket CONSOLE at the rear of the cabinet. The mains cord of the display is left out, as in the other sets.

Frame: that of the cabinet (origin on the floor under its middle, front -Y, millimetres). The table's place is read from
symbolics3600.json, the socket from symbolics3600_rear.py. Sources: set_symbolics3600.sources.md.
"""

import json
import math
import os

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import paint, place
from machines import set_symbolics3600_art as print_art
from machines import set_symbolics3600_display as mon
from machines import set_symbolics3600_kbd as kbd
from machines import symbolics3600_rear as rear
from machines import table_symbolics3600 as table
from machines.deskproen_kit import cord
from machines.onyx_shape import slab

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS_AT = 20.0 + kbd.D / 2  # middle of the keyboard from the front edge of the table
MON_AT = 280.0  # front of the display's foot from the same edge
MOUSE_AT = (322.0, 112.0)
V = geo.Vector


def art(a):
    return print_art.art_set(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#c8c7b7", 0.55, grain=a, normal=0.6),
        "key": pl.material("key", "#ffffff", 0.5, tex=f"{a}/syset_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=f"{a}/syset_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/syset_plates.png"),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.85),
        "screen": pl.material("screen", "#262b2b", 0.1),
        "tube": pl.material("tube", "#262b2b", 0.1),
    }
    m |= {n: pl.material(n, c, 0.5) for n, c in print_art.SWATCH.items()}
    m["gold"] = m["steel"]
    return m


def seat():
    """Middle of the table on the floor, mm."""
    with open(f"{HERE}/symbolics3600.json") as f:
        x, y, z = next(w["pos"] for w in json.load(f)["with"] if w["model"] == "table_symbolics3600")
    return V((x * 1000, -z * 1000, y * 1000))


def mouse(m):
    """Black box 51 x 83 x 33 mm with leaning sides and three pale keys at the end of the lead."""
    st = [(0.0, 0.0, 0.8), (0.0, 0.0, 3.0), (3.4, 5.0, 30.0), (4.4, 6.2, 32.0), (6.4, 8.4, 33.0)]
    loops = [geo.xy(geo.rrect(51 - 2 * q, 83 - k, 2.4, 3, 0, k / 2 - k * 0.15), z) for q, k, z in st]
    out = [geo.loft("mouse", loops, m["mousebox"])]
    for x in (-13.0, 0.0, 13.0):
        out += [
            slab("mouse_gap", x - 4.9, x + 4.9, 7.2, 33.6, 32.8, 33.12, m["void"]),
            slab("mouse_key", x - 4.0, x + 4.0, 8.4, 32.4, 32.6, 35.6, m["button"], 0.9, 2),
        ]
    out.append(geo.cylinder("mouse_relief", 3.2, 38, 46, "y", m["rubber"], (0, 14), 10))
    return out


def plug(m, tip, way, r=7.4, ln=34.0):
    """Round metal plug with its rubber tail: `tip` in the socket, `way` out of it. (parts, end)"""
    st = [(r * 0.86, 0), (r, 1), (r, ln * 0.55), (r * 0.9, ln * 0.58), (r * 0.9, ln * 0.9), (r * 0.6, ln)]
    a = ports.turned("plug", [(ports.circle(q, 16), y) for q, y in st], m["steel"])
    b = ports.turned(
        "plug_tail",
        [(ports.circle(q, 12), y) for q, y in ((r * 0.6, ln - 1), (r * 0.56, ln + 14), (r * 0.42, ln + 18))],
        m["rubber"],
    )
    turn = V((0, 1, 0)).rotation_difference(V(way)).to_matrix().to_4x4()
    for ob in (a, b):
        ob.data.transform(turn)
        geo.move(ob, tuple(tip))
    return [a, b], V(tip) + V(way) * (ln + 16)


def coil(m, a, b, turns, r=5.6, rad=1.7):
    """The coiled middle of the keyboard's lead, lying on the table from a to b."""
    pts, d = [], (b - a)
    side = V((d.y, -d.x, 0)).normalized()
    n = turns * 9
    for i in range(n + 1):
        t = math.tau * i / 9
        pts.append(a + d * (i / n) + side * r * math.sin(t) + V((0, 0, r + rad - r * math.cos(t))))
    loops = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized()
        u = t.cross(V((0, 0, 1))).normalized() if abs(t.z) < 0.98 else side
        w = u.cross(t)
        loops.append(
            [p + u * rad * math.cos(math.tau * k / 5) + w * rad * math.sin(math.tau * k / 5) for k in range(5)]
        )
    ob = geo.loft("coil", loops, m["cord"])
    geo.shade(ob, math.radians(80))
    return ob, pts[0], pts[-1]


def leads(m, kb_at, mon_at, mouse_at, h, edge):
    z = h + 2.0
    # keyboard: out of its rear at the left, coiled beside the foot, up to the socket KEYBOARD
    tip, turn = mon.leaned(mon.KEYS)
    out, e = plug(m, tip + mon_at, turn @ V((0, 1, 0)), 5.6, 24)
    o = V(kbd.CORD) + kb_at
    x = mon_at.x - mon.FOOT[0] / 2 - 26
    body, s, t = coil(m, V((x, mon_at.y + 40, h)), V((x - 6, mon_at.y + 250, h)), 24)
    out.append(body)
    out.append(
        cord(
            "cord",
            [o, o + V((0, 12, -8)), (o.x - 14, o.y + 22, z + 4), (x + 6, s.y - 12, z + 1), s],
            1.7,
            m["cord"],
            6,
            (3, 4, 4, 4),
        )
    )
    out.append(
        cord(
            "cord",
            [
                t,
                (t.x - 6, t.y + 24, z + 2),
                (e.x - 14, edge - 34, h + 26),
                (e.x - 6, e.y + 14, e.z - 26),
                (e.x, e.y + 12, e.z - 4),
                e,
            ],
            1.7,
            m["cord"],
            6,
            (4, 4, 5, 4, 3),
        )
    )
    # mouse: to the D socket in the right side of the foot
    o = mouse_at + V((0, 45, 14))
    s = mon_at + V(mon.MOUSE)
    hood = geo.box("hood", (24, 31, 15), (s.x + 15, s.y, s.z - 7.5), m["black"], 2.0)
    out.append(hood)
    out.append(
        cord(
            "cord",
            [
                o,
                o + V((0, 16, -4)),
                (o.x + 8, o.y + 60, z),
                (o.x + 16, o.y + 130, z),
                (o.x + 2, s.y - 60, z),
                (s.x + 70, s.y - 14, z + 3),
                (s.x + 40, s.y, s.z),
                (s.x + 25, s.y, s.z),
            ],
            1.8,
            m["cord"],
            7,
            (3, 5, 6, 6, 5, 4, 3),
        )
    )
    # the thick lead to the cabinet
    tip, turn = mon.leaned(mon.HOST)
    p, e = plug(m, tip + mon_at, turn @ V((0, 1, 0)), 8.0, 32)
    out += p
    sock = V((rear.X(1917), rear.Y + 3.0, rear.Z(342)))
    p, q = plug(m, sock, V((0, 1, 0)), 6.7, 36)
    out += p
    path = [
        e,
        (e.x + 2, e.y + 16, e.z - 5),
        (e.x + 2, max(e.y + 24, edge + 14), e.z - 40),
        (e.x - 6, edge + 26, h - 40),
        (e.x - 60, edge + 90, h - 230),
        (e.x - 200, edge + 190, h - 400),
        (380, 505, 250),
        (240, 530, 214),
        (60, 540, 236),
        (-80, 530, 320),
        (q.x + 8, q.y + 34, q.z - 14),
        q,
    ]
    out.append(cord("host_lead", path, 4.6, m["cord"], 10, (3, 4, 5, 6, 7, 7, 6, 6, 6, 6, 5)))
    return out


def build(a, arts):
    m = materials(a)
    at = seat()
    h, front, edge = table.H, at.y - table.D / 2, at.y + table.D / 2
    kb_at, mon_at = V((at.x, front + KEYS_AT, h)), V((at.x, front + MON_AT, h))
    mouse_at = V((at.x + MOUSE_AT[0], front + MOUSE_AT[1], h))
    keys, mice = kbd.keyboard(m, arts), mouse(m)
    head, glass = mon.display(m, arts)
    cables = leads(m, kb_at, mon_at, mouse_at, h, edge)
    keys += mice
    place([ob for ob in keys if ob in mice], mouse_at)
    place([ob for ob in keys if ob not in mice], kb_at)
    place([*head, glass], mon_at)
    for group in (keys, head, cables):
        cbm.swatch(group, arts["swatch"], m["print"])
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table.W, table.D, table.TOP), (at.x, at.y, h - table.TOP - 0.7), m["print"], 0, 1)

    def far():
        k = m["paint"]
        box = [geo.box("f", (47, 76, 32), (0, 0, 0.5), m["mousebox"], 0)]
        return place(mon.far(k), mon_at) + place(kbd.far(k), kb_at) + place(box, mouse_at)

    return {
        "groups": {"display": head, "keyboard": keys, "cables": cables}, "glass": glass, "ground": paint(m["paint"]), "far": far, "noao": (), "far_size": 2048,
        "ao_size": {"display": (2048, 2048), "keyboard": (2048, 1024), "cables": (1024, 1024)}, "planar": {"keyboard": ("key",)},
    }  # fmt: skip
