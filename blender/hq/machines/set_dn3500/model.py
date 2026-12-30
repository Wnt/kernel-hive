"""Keyboard, mouse and leads of the Apollo DN3500, a unit beside the system unit and the monitor that stands on it.

Frame: that of dn3500 (origin on the desk top, front -Y, millimetres; the unit from y = -150 to 287). The sockets of the unit are agreed
with dn3500, those of the monitor come from mon_dn3500_dim, its place from dn3500/spec.json."""

import json
import math
import os

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines.mon_dn3500 import dim as mon
from machines import paint, place
from machines.set_dn3500 import art as print_art
from machines.set_dn3500 import kbd
from machines.set_dn3500 import mouse as mice
from machines.deskproen.kit import cord
from machines.shared.ibm_live import gather

HERE = os.path.dirname(os.path.abspath(__file__))
V = geo.Vector or (lambda p: p)  # the art stage has no vectors
KEYS_AT = V((-60.0, -302.0, 0.0))
MOUSE_AT, MOUSE_TURN = V((285.0, -298.0, 0.0)), 6.0
# sockets of the system unit: middle, y of the outer face
P1 = V((-57.0, 264.0, 34.2))
COLOUR = V((-185.8, 268.0, 83.9))
OUTLET, INLET = V((205.0, 284.0, 30.0)), V((149.7, 284.0, 30.3))
FLOOR, TABLE_REAR = -720.0, 357.0


def art(a):
    return print_art.art_set(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#d6caae", 0.6, grain=a, normal=0.45),
        "key": pl.material("key", "#ffffff", 0.58, tex=f"{a}/dnset_keys.png"),
        "print": pl.material("print", "#ffffff", 0.55, tex=f"{a}/dnset_prints.png"),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.85),
    }
    m |= {n: pl.material(n, c, 0.55) for n, c in print_art.SWATCH.items()}
    return m | {"dark": m["void"], "gold": m["gilt"], "cable": m["lead"]}


def monitor_at():
    """Where the monitor's own origin stands (mm)."""
    path = f"{HERE}/../dn3500/spec.json"
    if os.path.exists(path):
        with open(path) as f:
            for w in json.load(f).get("with", []):
                if w["model"] == "mon_dn3500":
                    x, y, z = w["pos"]
                    return V((x * 1000, -z * 1000, y * 1000))
    return V((0.0, 60.0, 169.0))


def coil(m, pts, turns, r, rad):
    """Wound lead that lies on the desk along a gentle curve through `pts`: (object, its first and last point)."""
    a, b, c = pts
    n = turns * 9
    path = []
    for i in range(n + 1):
        t = i / n
        p = a * (1 - t) ** 2 + b * 2 * t * (1 - t) + c * t * t
        d = ((b - a) * (1 - t) + (c - b) * t).normalized()
        side = V((d.y, -d.x, 0))
        w = math.tau * i / 9
        path.append(p + side * r * math.sin(w) + V((0, 0, r + rad - r * math.cos(w))))
    loops = []
    for i, p in enumerate(path):
        t = (path[min(i + 1, n)] - path[max(i - 1, 0)]).normalized()
        u = t.cross(V((0, 0, 1))).normalized()
        w = u.cross(t)
        loops.append(
            [p + u * rad * math.cos(math.tau * k / 5) + w * rad * math.sin(math.tau * k / 5) for k in range(5)]
        )
    ob = geo.loft("coil", loops, m["lead"])
    geo.shade(ob, math.radians(80))
    return ob, path[0], path[-1]


def d_plug(m, name, tone):
    """The 9-contact plug of a lead in one of the two sockets of the keyboard: (parts, end of the lead)."""
    s = V(kbd.SOCKETS[name]) + KEYS_AT
    out = ports.dsub_plug(m, s.x, s.z, s.y, 30.5, 12.4, 15.0, tone, 24.99, 5.0, 1.9, 6)
    return out, V((s.x, s.y + 29.5, s.z))


def keyboard_lead(m):
    out, o = d_plug(m, "cpu", "lead")
    z = 2.3
    x = KEYS_AT.x - kbd.W / 2
    body, s, t = coil(m, [V((x - 6, -168, 0)), V((x - 52, -140, 0)), V((x - 40, 40, 0))], 34, 5.0, 1.9)
    path = [
        o - V((0, 3, 0)),
        o + V((-6, 7, -3)),
        (o.x - 26, o.y + 11, z + 2),
        (o.x - 90, -172, z),
        (x + 40, -176, z),
        (x + 10, -172, z + 1),
        s,
    ]
    out += [body, cord("cord", path, 1.9, m["lead"], 8, (3, 4, 5, 4, 3, 3))]
    e = P1 + V((0, 44, 0))
    path = [
        t,
        (t.x + 4, t.y + 12, z + 1),
        (t.x + 12, t.y + 60, z),
        (-300, 220, z),
        (-272, 306, z),
        (-200, 336, z),
        (-116, 336, z + 4),
        (-68, 330, 18),
        e + V((-3, 8, -4)),
        e,
    ]
    out.append(cord("cord", path, 1.9, m["lead"], 8, (3, 4, 5, 5, 5, 5, 4, 3, 2)))
    n = 20
    st = [(6.4, 0.0), (6.4, 5.5), (8.3, 5.8), (8.3, 30), (7.6, 32), (4.2, 32.4), (3.8, 45)]
    out.append(
        ports.turned("dinplug", [(ports.circle(r, n), P1.y + y) for r, y in st], m["lead"], P1.x, P1.z, True, True)
    )
    out += [
        ports.turned(
            "dingrip",
            [(ports.circle(8.6, n), P1.y + y), (ports.circle(8.6, n), P1.y + y + 1.2)],
            m["lead"],
            P1.x,
            P1.z,
            True,
            True,
        )
        for y in (17, 20, 23, 26)
    ]
    return out


def mouse_lead(m):
    out, e = d_plug(m, "mouse", "white")
    a = math.radians(MOUSE_TURN)
    d = V((-math.sin(a), math.cos(a), 0))
    o = V((d.x * mice.CORD[1], d.y * mice.CORD[1], mice.CORD[2])) + MOUSE_AT
    z = 2.0
    path = [o, o + d * 10 + V((0, 0, -3)), (o.x - 14, o.y + 34, z), (o.x - 50, o.y + 62, z), (o.x - 120, -176, z), (50, -166, z), (-52, -166, z),
            (e.x + 14, e.y + 17, z + 5), e - V((0, 3, 0))]  # fmt: skip
    out.append(cord("cord", path, 1.8, m["white"], 8, (3, 4, 5, 5, 5, 4, 5, 5)))
    return out


def bnc(m, p, tone):
    """Bayonet plug on the monitor's socket p, its band in the colour of the lead: end of the lead."""
    n = 16
    st = [
        (6.0, 1.0),
        (7.2, 1.2),
        (7.2, 9.0),
        (6.9, 9.3),
        (6.9, 10.2),
        (7.2, 10.5),
        (7.2, 14.0),
        (5.4, 14.6),
        (4.6, 16.0),
        (4.6, 22.0),
    ]
    out = [ports.turned("bnc", [(ports.circle(r, n), p.y + y) for r, y in st], m["steel"], p.x, p.z, True, True)]
    st = [(5.0, 20.0), (5.0, 27.0), (3.4, 27.6), (3.2, 40.0)]
    out.append(ports.turned("bnc_boot", [(ports.circle(r, 12), p.y + y) for r, y in st], m[tone], p.x, p.z, True, True))
    return out, p + V((0, 38, 0))


def video_lead(m, at):
    """Three thin leads from the monitor's sockets into a small box, one round lead on to the standing D connector of the colour board."""
    out = []
    box = at + V((26.0, 292.0, 34.0))  # hangs behind the unit, a hand below the monitor's panel
    for i, (name, tone) in enumerate((("R", "red"), ("G", "green"), ("B", "blue"))):
        p = at + V((mon.BNC[name], mon.PANEL[1] + 9.5, mon.BNC_Z))
        parts, e = bnc(m, p, tone)
        out += parts
        q = box + V(((1 - i) * 8.0, 0, 13.0))
        path = [
            e,
            e + V((-2, 14, -6)),
            ((e.x + q.x) / 2 + 6, e.y + 18, (e.z + q.z) / 2 - 14),
            q + V((4, 4, 34)),
            q + V((0, 0, 8)),
            q,
        ]
        out.append(cord("cord", path, 2.3, m["black"], 8, (3, 6, 7, 5, 2)))
    out.append(geo.box("junction", (32, 17, 30), (box.x, box.y, box.z - 15), m["black"], 2.0, 2))
    out.append(geo.cylinder("junction_screw", 2.4, box.y + 8.2, box.y + 9.2, "y", m["steel"], (box.x, box.z), 12, 0.3))
    # hood of the standing connector: the lead leaves it backwards
    s = COLOUR
    hood = [
        (9.4, 25.2, 0.2),
        (9.4, 25.2, 1.0),
        (15.0, 41.0, 1.4),
        (15.0, 41.0, 13.0),
        (13.0, 26.0, 27.0),
        (12.0, 13.0, 34.0),
    ]
    out.append(
        geo.loft(
            "hood", [geo.xz(geo.rrect(w, h, min(w, h) * 0.24, 3, s.x, s.z), s.y + y) for w, h, y in hood], m["black"]
        )
    )
    out += [
        ports.turned(
            "hoodscrew",
            [(ports.circle(2.2, 10), s.y + 1.4), (ports.circle(2.2, 10), s.y + 19.0)],
            m["steel"],
            s.x,
            s.z + q * 17.0,
            False,
            True,
        )
        for q in (-1, 1)
    ]
    e = s + V((0, 33, 0))
    b = box - V((0, 0, 14))
    path = [
        b,
        b + V((0, 0, -12)),
        (b.x - 8, b.y, 130),
        (-28, 346, 72),
        (-100, 350, 50),
        (-164, 342, 66),
        e + V((3, 14, -4)),
        e,
    ]
    out.append(cord("video_lead", path, 4.2, m["black"], 10, (2, 5, 6, 5, 5, 4, 3)))
    return out


def turned_plug(m, p):
    """Mains connector in a socket whose earth contact is up: (part, end of the lead)."""
    ob = ports.iec_plug(m, 0, 0, 0)
    ob.data.transform(geo.Matrix.Translation(p) @ geo.Matrix.Rotation(math.pi, 4, "Y"))
    return ob, p + V((0, 56, 0))


def mains_leads(m, at):
    """The monitor's lead to the unit's own outlet, and the unit's lead over the table's rear edge to the floor."""
    out = []
    a, s = turned_plug(m, at + V((mon.INLET[0], mon.PANEL[1] + 0.6, mon.INLET[1])))
    b = ports.iec_plug(m, 0, 0, 0, True)
    b.data.transform(geo.Matrix.Translation(OUTLET + V((0, 1.0, 0))) @ geo.Matrix.Rotation(math.pi, 4, "Y"))
    e = OUTLET + V((0, 57, 0))
    path = [
        s - V((0, 3, 0)),
        s + V((0, 12, -4)),
        s + V((10, 20, -50)),
        (s.x + 40, 372, 150),
        (60, 374, 62),
        (150, 376, 24),
        (e.x - 6, e.y + 26, 20),
        e + V((0, 10, -2)),
        e,
    ]
    out += [a, b, cord("mains", path, 3.6, m["black"], 10, (3, 5, 6, 6, 6, 5, 4, 3))]
    c, s = turned_plug(m, INLET + V((0, 0.6, 0)))
    y = TABLE_REAR + 24
    p = V((s.x - 90, y + 260, FLOOR + 14))
    path = [s - V((0, 3, 0)), s + V((0, 14, -4)), (s.x - 4, y, -20), (s.x - 6, y + 6, -200), (s.x - 14, y + 8, -460), (s.x - 24, y + 22, FLOOR + 60),
            (s.x - 40, y + 70, FLOOR + 6), (s.x - 76, y + 150, FLOOR + 5), (p.x - 2, p.y - 30, FLOOR + 7), p]  # fmt: skip
    out += [c, cord("mains", path, 3.7, m["black"], 10, (3, 5, 6, 6, 6, 6, 6, 5, 4))]
    spec = ((9, 9, 4.4, -2), (12, 11, 5, 8), (24, 21, 7, 18), (27, 25, 8, 36), (27, 25, 8, 42))
    body = geo.loft("mainsplug", [geo.xz(geo.rrect(w, h, r, 3, p.x, p.z), p.y + d) for w, h, r, d in spec], m["black"])
    geo.bevel(body, 0.8, 1, 40)
    out.append(body)
    out += [geo.box("blade", (1.6, 17, 6.4), (p.x + q * 6.35, p.y + 50, p.z), m["steel"], 0.3, 1) for q in (-1, 1)]
    out.append(geo.cylinder("blade", 2.4, p.y + 41, p.y + 62, "y", m["steel"], (p.x, p.z - 6), 10, 0.8))
    return out


def build(a, arts):
    m = materials(a)
    at = monitor_at()
    keys, about = kbd.keyboard(m, arts)
    mouse = mice.mouse(m)
    cables = keyboard_lead(m) + mouse_lead(m) + video_lead(m, at) + mains_leads(m, at)
    place(keys, KEYS_AT)
    place(mouse, MOUSE_AT, MOUSE_TURN)
    for group in (keys, mouse, cables):
        cbm.swatch(group, arts["swatch"], m["print"])
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (1200, 800, 25), (0, -43, -25.7), m["print"], 0, 1)

    def far():
        dark = pl.material("far_dark", "#746e66", 0.6)
        parts = place(kbd.far(m["paint"], dark), KEYS_AT)
        return parts + place(mice.far(m["paint"], pl.material("far_grey", "#a5a2a0", 0.6)), MOUSE_AT, MOUSE_TURN)

    return {
        "controls": gather({"keyboard": keys}, about, {}),
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cables},
        "ground": paint(m["paint"]), "far": far, "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)}, "planar": {"keyboard": ("key", "caps")},
    }  # fmt: skip
