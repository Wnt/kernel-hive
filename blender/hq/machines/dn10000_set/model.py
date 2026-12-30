"""Keyboard, mouse and leads of the Apollo DN10000. The keyboard and the mouse are those of the DN3500 (set_dn3500_kbd, set_dn3500_mouse):
the photos of the two machines show the same ones.

Frame: that of the cabinet, dn10000: origin on the floor under its middle, front -Y, millimetres. The table and the monitor beside it
stand where dn10000/spec.json puts them."""

import json
import os

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines.dn10000_mon import case as mon
from machines.dn10000 import rear
from machines import paint, place
from machines.set_dn3500 import model as sister
from machines.set_dn3500 import kbd
from machines.set_dn3500 import mouse as mice
from machines.deskproen.kit import cord
from machines.dn10000.dim import SHEET
from machines.shared.ibm_live import gather

HERE = os.path.dirname(os.path.abspath(__file__))
V = geo.Vector or (lambda p: p)  # the art stage has no vectors
DESK = (20.0, 58.0, 0.0)  # frame of the DN3500's desk set, seen from the middle of the table's top
EDGE = 350.0  # rear edge of the table


def art(a):
    return sister.art(a)


def spot(model):
    """Where a companion stands, mm."""
    with open(f"{HERE}/../dn10000/spec.json") as f:
        x, y, z = next(w["pos"] for w in json.load(f)["with"] if w["model"] == model)
    return V((x * 1000, -z * 1000, y * 1000))


def keyboard_lead(m, desk):
    """Coiled at the left end of the keyboard, over the table's rear edge, to the round socket of the cabinet. Desk frame."""
    out, o = sister.d_plug(m, "cpu", "lead")
    z, at = 2.3, sister.KEYS_AT
    x = at.x - kbd.W / 2
    body, s, t = sister.coil(m, [V((x - 6, -168, 0)), V((x - 52, -140, 0)), V((x - 40, 40, 0))], 34, 5.0, 1.9)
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
    p = V((rear.DIN[0], SHEET + 1.6, rear.DIN[1])) - desk
    e = p + V((0, 44, 0))
    y = EDGE - desk.y
    path = [
        t, (t.x + 3, t.y + 14, z + 1), (t.x + 8, 160, z), (t.x + 4, y - 30, z), (t.x, y + 4, z - 1), (t.x - 6, y + 14, -40),
        (t.x + 60, y + 40, -190), (t.x + 420, y + 50, -300), (p.x - 130, e.y + 40, p.z - 50), (p.x - 22, e.y + 26, p.z - 12), e + V((0, 9, -2)), e,
    ]  # fmt: skip
    out.append(cord("cord", path, 1.9, m["lead"], 8, (3, 4, 5, 3, 3, 6, 7, 6, 5, 4, 2)))
    st = [(6.4, 0.0), (6.4, 5.5), (8.3, 5.8), (8.3, 30), (7.6, 32), (4.2, 32.4), (3.8, 45)]
    out.append(
        ports.turned("dinplug", [(ports.circle(r, 20), p.y + q) for r, q in st], m["lead"], p.x, p.z, True, True)
    )
    return out


def video_lead(m, at):
    """The shielded lead that is part of the monitor: it splits before the cabinet into three, each with its bayonet plug."""
    x, z = mon.CORD
    s, t = (V(mon.leaned(x, mon.REAR + q, z)) + at for q in (14.0, 40.0))
    split = V((60.0, SHEET + 92, 470.0))
    top = at.z
    path = [
        s,
        t,
        t + V((30, 24, -40)),
        (at.x + 180, EDGE + 60, top - 90),
        (at.x + 480, EDGE + 66, 540),
        split + V((-36, 6, -4)),
        split,
    ]
    out = [cord("video_lead", path, 4.4, m["black"], 10, (2, 5, 6, 6, 5, 3))]
    out.append(geo.cylinder("junction", 8.0, split.x - 4, split.x + 34, "x", m["black"], (split.y, split.z), 16, 1.5))
    for (u, w), tone in zip(rear.VIDEO[:3], ("red", "green", "blue"), strict=True):
        parts, e = sister.bnc(m, V((u, SHEET + 3.5, w)), tone)
        a = V((split.x + 32, split.y, split.z + (w - 515) * 0.12))
        out += [
            *parts,
            cord(
                "cord",
                [a, a + V((14, 1, 2)), e + V((-16, 22, -6)), e + V((1, 8, 0)), e],
                2.3,
                m["black"],
                8,
                (3, 6, 5, 2),
            ),
        ]
    return out


def wall_plug(m, p):
    """Mains plug lying on the floor, its blades to the rear."""
    spec = ((9, 9, 4.4, -2), (12, 11, 5, 8), (24, 21, 7, 18), (27, 25, 8, 36), (27, 25, 8, 42))
    body = geo.loft("mainsplug", [geo.xz(geo.rrect(w, h, r, 3, p.x, p.z), p.y + d) for w, h, r, d in spec], m["black"])
    geo.bevel(body, 0.8, 1, 40)
    out = [body, geo.cylinder("blade", 2.4, p.y + 41, p.y + 62, "y", m["steel"], (p.x, p.z - 6), 10, 0.8)]
    return out + [
        geo.box("blade", (1.6, 17, 6.4), (p.x + q * 6.35, p.y + 50, p.z), m["steel"], 0.3, 1) for q in (-1, 1)
    ]


def mains_leads(m, at):
    x, z = mon.INLET
    plug, _e = sister.turned_plug(m, V((x, mon.REAR - 4.6, z)))
    mon.lean([plug])
    place([plug], at)
    s, t = (V(mon.leaned(x, mon.REAR - 4.6 + q, z)) + at for q in (53.0, 72.0))
    p = V((at.x - 20, 640.0, 14.0))
    path = [
        s,
        t,
        t + V((-2, 20, -40)),
        (t.x - 6, t.y + 26, 480),
        (t.x - 20, t.y + 34, 60),
        (t.x - 40, t.y + 60, 6),
        (p.x + 4, p.y - 40, 7),
        p,
    ]
    out = [plug, cord("mains", path, 3.7, m["black"], 10, (2, 5, 6, 6, 5, 5, 4)), *wall_plug(m, p)]
    x, z = rear.INLET
    plug, s = sister.turned_plug(m, V((x, SHEET + 1.8, z)))
    p = V((x + 80, 680.0, 14.0))
    path = [
        s - V((0, 3, 0)),
        s + V((2, 16, -8)),
        (s.x + 8, s.y + 40, 7),
        (s.x + 40, s.y + 130, 6),
        (p.x - 4, p.y - 60, 7),
        p,
    ]
    return [*out, plug, cord("mains", path, 3.9, m["black"], 10, (3, 5, 6, 6, 5)), *wall_plug(m, p)]


def build(a, arts):
    m = sister.materials(a)
    table, at = spot("table_es40"), spot("dn10000_mon")
    desk = V((table.x, table.y, at.z)) + V(DESK)
    keys, about = kbd.keyboard(m, arts)
    mouse = mice.mouse(m)
    place(keys, sister.KEYS_AT)
    place(mouse, sister.MOUSE_AT, sister.MOUSE_TURN)
    near = keyboard_lead(m, desk) + sister.mouse_lead(m)
    for group in (keys, mouse, near):
        place(group, desk)
    cables = near + video_lead(m, at) + mains_leads(m, at)
    for group in (keys, mouse, cables):
        cbm.swatch(group, arts["swatch"], m["print"])
    # stands in for the table's top while the shade is baked; it is in no group, so it is not exported
    geo.box("shade_table", (900, 700, 25), (table.x, table.y, at.z - 25.7), m["print"], 0, 1)

    def far():
        dark = pl.material("far_dark", "#746e66", 0.6)
        parts = place(kbd.far(m["paint"], dark), sister.KEYS_AT)
        parts += place(
            mice.far(m["paint"], pl.material("far_grey", "#a5a2a0", 0.6)), sister.MOUSE_AT, sister.MOUSE_TURN
        )
        return place(parts, desk)

    return {
        "controls": gather({"keyboard": keys}, about, {}),
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cables},
        "ground": paint(m["paint"]), "far": far, "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (512, 512), "cables": (1024, 1024)}, "planar": {"keyboard": ("key", "caps")},
    }  # fmt: skip
