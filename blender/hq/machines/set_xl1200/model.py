"""Keyboard, mouse and leads of the Symbolics XL1200's console, a unit beside the tower and the display. Keyboard and mouse go into the
sockets behind the flap in the foot of the display; the display goes to the I/O board at the rear of the tower and to the mains.

Frame: that of the tower (origin on the floor under its middle, front -Y, millimetres). The places of the table and the display are read
from xl1200/spec.json, the sockets from mon_xl1200_case, mon_xl1200_rear and xl1200_rear.
"""

import json
import math
import os

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines.mon_xl1200 import model as mon
from machines.mon_xl1200 import case
from machines.mon_xl1200 import rear as back
from machines import paint, place
from machines.set_xl1200 import art as print_art
from machines.set_xl1200 import kbd
from machines.set_xl1200 import mouse as mice
from machines.table_es40 import model as table
from machines.xl1200 import dim
from machines.xl1200 import rear
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather

HERE = os.path.dirname(os.path.abspath(__file__))
KEYS_AT = (-52.0, 26.0 + kbd.D / 2)  # x from the table's middle, y from its front edge
MOUSE_AT = (226.0, 118.0)
V = geo.Vector


def art(a):
    return print_art.art_set(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#98948b", 0.6, grain=a, normal=0.5),
        "shell": pl.material("mouseshell", "#d8d2c0", 0.5),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/xlset_keys.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/xlset_decals.png", blend=True),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/xlset_prints.png"),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.85),
    }
    return m | {n: pl.material(n, c, 0.55) for n, c in print_art.SWATCH.items()}


def seats():
    """Places (mm) of the table and of the display's own origin."""
    with open(f"{HERE}/../xl1200/spec.json") as f:
        units = {w["model"]: w for w in json.load(f)["with"]}
    out = {}
    for n in ("table_es40", "mon_xl1200"):
        x, y, z = units[n]["pos"]
        assert not units[n].get("rotY", 0), "the leads are laid for units that face straight forward"
        out[n] = V((x * 1000, -z * 1000, y * 1000))
    return out


def jack(m, side, port, at):
    """Modular plug in one of the two sockets of a pair behind the flap: (parts, end of its lead, the way out). `port` -1 or +1."""
    a, b = case.JACKS[side]
    d, n, mid = case.outside(a, b)
    if d.x < 0:
        d = -d
    p = mid + d * (6.6 * port) + n * 0.9 + at
    turn = V((0, -1, 0)).rotation_difference(n).to_matrix().to_4x4()
    out = [
        geo.box("jackplug", (9.7, 9.0, 6.6), (0, -4.6, -2.6), m["clear"], 0.5, 1),
        geo.box("jackplug_latch", (4.0, 9.0, 1.0), (0, -5.0, -4.2), m["clear"], 0.2, 1),
        geo.box("jackplug_pins", (7.4, 0.5, 2.0), (0, -9.0, 1.4), m["gilt"], 0),
    ]
    for ob in out:
        ob.data.transform(turn)
        geo.move(ob, tuple(p))
    return out, p + n * 8.0, n


def coil(m, a, b, turns, r, rad):
    """The wound part of the keyboard's lead, lying on the table from a to b."""
    pts, d, n = [], b - a, turns * 10
    side = V((d.y, -d.x, 0)).normalized()
    for i in range(n + 1):
        t = math.tau * i / 10
        pts.append(a + d * (i / n) + side * r * math.sin(t) + V((0, 0, r + rad - r * math.cos(t))))
    loops = []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, n)] - pts[max(i - 1, 0)]).normalized()
        u = t.cross(V((0, 0, 1))).normalized() if abs(t.z) < 0.98 else side
        w = u.cross(t)
        loops.append(
            [p + u * rad * math.cos(math.tau * k / 5) + w * rad * math.sin(math.tau * k / 5) for k in range(5)]
        )
    ob = geo.loft("coil", loops, m["lead"])
    geo.shade(ob, math.radians(80))
    return ob, pts[0], pts[-1]


def desk_leads(m, kb_at, mouse_at, at, h):
    out = []
    # keyboard: wound behind it, to the socket KYBD of the left pair, in under the flap
    parts, e, n = jack(m, "l", 1, at)
    out += parts
    o = V(kbd.CORD) + kb_at + V((0, 6, 0))
    y = kb_at.y + kbd.D / 2 + 16
    body, s, t = coil(m, V((o.x - 20, y, h)), V((o.x - 176, y + 5, h)), 33, 4.0, 2.1)
    out.append(body)
    z = h + 1.9
    out.append(cord("cord", [o, o + V((0, 8, -6)), (o.x - 4, y + 4, h + 7), s], 1.7, m["lead"], 7, (3, 3, 4)))
    front = at.y
    path = [
        t,
        (t.x - 12, t.y + 3, z + 1),
        (t.x - 30, t.y + 22, z),
        (e.x - 26, front - 40, z),
        (e.x - 16, front - 14, z),
        (e.x - 11, front + 4, z + 0.3),
        (e.x - 5, e.y - 6, e.z - 12),
        e + n * 2,
        e,
    ]
    out.append(cord("cord", path, 1.7, m["lead"], 8, (3, 4, 5, 4, 4, 4, 3, 2)))
    # mouse: to the socket MOUSE of the right pair
    parts, e, n = jack(m, "r", 1, at)
    out += parts
    o = V(mice.CORD) + mouse_at
    path = [
        o,
        o + V((0, 10, -2)),
        (o.x + 5, o.y + 34, z),
        (o.x + 12, o.y + 66, z),
        (o.x - 6, front - 34, z),
        (e.x + 22, front - 12, z),
        (e.x + 12, front + 4, z + 0.3),
        (e.x + 5, e.y - 6, e.z - 12),
        e + n * 2,
        e,
    ]
    out.append(cord("cord", path, 1.8, m["tan"], 8, (3, 4, 4, 5, 4, 4, 4, 3, 2)))
    return out


def round_plug(m, tip):
    """Hirose plug with its rubber tail, seated in a socket that looks to the rear: (parts, end of the lead)."""
    x, y, z = tip
    st = [(5.0, y - 3), (5.0, y + 1), (8.2, y + 1.2), (8.2, y + 12), (7.6, y + 12.6), (7.6, y + 27), (6.6, y + 29)]
    a = ports.turned("plug", [(ports.circle(r, 20), q) for r, q in st], m["steel"], x, z)
    b = ports.turned(
        "plug_tail",
        [(ports.circle(r, 14), q) for r, q in ((6.4, y + 28.6), (6.2, y + 40), (4.8, y + 50))],
        m["black"],
        x,
        z,
    )
    return [a, b], V((x, y + 48, z))


def mains(m, at):
    """Mains lead of the display, down behind the table; its plug lies on the floor."""
    x, z = back.INLET
    plug = ports.iec_plug(m, 0, 0, back.MAINS_Y + 0.4)
    turn = geo.Matrix.Translation(at + V((x, 0, z))) @ geo.Matrix.Rotation(math.radians(90), 4, "Y")
    for ob in plug if isinstance(plug, list) else [plug]:
        ob.data.transform(turn)
    out = list(plug) if isinstance(plug, list) else [plug]
    s = at + V((x, back.MAINS_Y + 57, z))
    p = V((s.x + 150, s.y + 330, 13.0))  # the plug on the floor, its blades to the rear
    body = geo.loft(
        "mainsplug",
        [
            geo.xz(geo.rrect(w, h, r, 3, p.x, p.z), p.y + d)
            for w, h, r, d in ((9, 9, 4.4, 0), (12, 11, 5, 10), (24, 21, 7, 20), (27, 25, 8, 38), (27, 25, 8, 44))
        ],
        m["black"],
    )
    geo.bevel(body, 0.8, 1, 40)
    out.append(body)
    out += [geo.box("blade", (1.6, 17, 6.4), (p.x + q * 6.35, p.y + 52, p.z), m["steel"], 0.3, 1) for q in (-1, 1)]
    out.append(geo.cylinder("blade", 2.4, p.y + 43, p.y + 64, "y", m["steel"], (p.x, p.z - 6), 10, 0.8))
    path = [
        s - V((0, 2, 0)),
        s + V((0, 14, -3)),
        s + V((6, 34, -50)),
        s + V((14, 40, -190)),
        s + V((24, 44, -430)),
        s + V((36, 58, -680)),
        (s.x + 56, s.y + 100, 34),
        (s.x + 92, s.y + 170, 5.5),
        (p.x - 18, p.y - 80, 5.0),
        (p.x - 3, p.y - 26, 7.0),
        p + V((0, 2, 0)),
    ]
    out.append(cord("mains", path, 3.7, m["black"], 10, (3, 4, 6, 6, 6, 6, 6, 6, 5, 4)))
    return out


def host(m, at):
    """The one lead between the display and the tower, with a round 12-way plug at each end."""
    x, z = back.SOCKETS["hirose"]
    out, s = round_plug(m, at + V((x, back.SOCKET_Y + 3.6, z)))
    parts, e = round_plug(m, V((dim.slot(1), dim.CARDS + 6.6, rear.IO["hirose"])))
    out += parts
    rim = dim.BACK
    path = [
        s,
        s + V((-2, 16, -3)),
        s + V((-8, 38, -46)),
        s + V((-30, 52, -200)),
        s + V((-120, 80, -430)),
        (420, rim + 120, 150),
        (300, rim + 150, 40),
        (200, rim + 138, 18),
        (120, rim + 114, 48),
        (e.x + 12, rim + 76, 136),
        (e.x + 4, max(e.y + 40, rim + 34), e.z - 16),
        e + V((0, 14, -1)),
        e,
    ]
    out.append(cord("host_lead", path, 3.9, m["black"], 10, (3, 4, 6, 6, 7, 6, 6, 6, 6, 5, 4, 3)))
    return out


def build(a, arts):
    m = materials(a)
    seat = seats()
    t, own = seat["table_es40"], seat["mon_xl1200"] + V(mon.AT)
    h, front = table.H, t.y - table.D / 2
    assert abs(seat["mon_xl1200"].z - h) < 0.5
    kb_at = V((t.x + KEYS_AT[0], front + KEYS_AT[1], h))
    mouse_at = V((t.x + MOUSE_AT[0], front + MOUSE_AT[1], h))
    keys, about = kbd.keyboard(m, arts)
    mouse = mice.mouse(m)
    cables = desk_leads(m, kb_at, mouse_at, own, h) + host(m, own) + mains(m, own)
    place(keys, kb_at)
    place(mouse, mouse_at)
    for group in (keys, mouse, cables):
        cbm.swatch(group, arts["swatch"], m["print"])
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (table.W, table.D, table.TOP), (t.x, t.y, h - table.TOP - 0.7), m["print"], 0, 1)
    return {
        "controls": gather({"keyboard": keys}, about, {}),
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cables},
        "ground": paint(m["paint"]), "far": lambda: place(kbd.far(m["paint"]), kb_at) + place(mice.far(m["paint"]), mouse_at), "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)}, "planar": {"keyboard": ("key", "caps")},
    }  # fmt: skip
