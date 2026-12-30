"""Keyboard with speakers, two-button mouse and their leads for the Intergraph TDZ 2000. Companion model ("part").

Origin on the desk top at x -1000, y 0 of the station of tdz2000 (STATION), front -Y, mm. The leads run over the rear edge of the desk to the sockets
of the tower. Sources: sources.md."""

import math

import commodore as cbm
import geo
import pipeline as pl
import ports

from machines import paint, place
from machines.set_tdz2000 import art as set_tdz2000_art
from machines.set_tdz2000 import kbd
from machines.set_tdz2000 import mouse as mice
from machines.shared.ibm_live import gather

STATION = (-1000.0, 0.0, 720.0)
KEYS_AT = (0.0, -211.0, 0.0)
MOUSE_AT, MOUSE_TURN = (312.0, -225.0, 0.0), 4.0
EDGE = 350.0  # rear edge of the desk
PORTS = {
    "keyboard": (72.5, 253.0, 532.0),
    "mouse": (57.5, 253.0, 532.0),
    "audio": (0.5, 275.0, 224.0),
    "microphone": (-10.0, 275.0, 224.0),
}  # layout.json


def art(a):
    return set_tdz2000_art.artwork(a)


def materials(a):
    m = {
        "paint": pl.material("paint", "#ceccc2", 0.58, grain=a, normal=0.32),
        "key": pl.material("key", "#ffffff", 0.55, tex=f"{a}/tdzset_keys.png"),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/tdzset_print.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/tdzset_decals.png", blend=True),
        "steel": pl.material("steel", "#c2c4c4", 0.3, 0.85),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in set_tdz2000_art.SWATCH.items()}


def port(name):
    return geo.Vector(tuple(p - s for p, s in zip(PORTS[name], STATION, strict=True)))


def audio_plug(m, p):
    """Moulded 3.5 mm plug, 9 mm wide so that two go side by side: end of the lead."""
    s = [
        (5.6, 5.6, 2.8, p.y + 1),
        (9.2, 11, 2, p.y + 4),
        (9.2, 11, 2, p.y + 24),
        (6, 6, 3, p.y + 26),
        (5, 5, 2.5, p.y + 36),
    ]
    tip = ports.turned(
        "audiotip", [(ports.circle(1.75, 12), p.y - 2), (ports.circle(1.75, 12), p.y + 1.2)], m["steel"], p.x, p.z
    )
    return [ports.grip("audioplug", s, m["cable"], p.x, p.z), tip], p + geo.Vector((0, 34, 0))


def din_plug(m, p, tone):
    return ports.minidin_plug(m, p.x, p.z, p.y, tone, 22), p + geo.Vector((0, 31, 0))


def leads(m):
    """The keyboard's thick lead to the block behind the tower where it splits, its three plugs, and the mouse lead."""
    v = geo.Vector
    c = v(kbd.CORD) + v(KEYS_AT)
    r = 3.4
    split = port("audio") + v((-150, 100, 90))  # hangs behind the tower, clear of its mains lead
    way = [
        c - v((0, 5, 0)),
        c + v((0, 8, -4)),
        (c.x - 14, c.y + 34, r),
        (c.x - 26, c.y + 110, r),
        (c.x - 24, 230, r),
        (c.x + 6, 316, r),
        (c.x + 30, EDGE - 4, r + 1),
        (c.x + 40, EDGE + 11, -8),
    ]
    way += [
        (c.x + 60, EDGE + 16, -120),
        (c.x + 190, EDGE + 18, -400),
        (c.x + 480, EDGE + 20, -545),
        (split.x - 170, split.y, split.z - 150),
        (split.x - 50, split.y, split.z - 78),
        (split.x - 4, split.y, split.z - 34),
        (split.x, split.y, split.z - 14),
    ]
    out = [geo.tube("kblead", way, r, m["cable"], 9, 9)]
    st = [(5, 5, 2.5, -20), (9, 9, 4, -18), (15, 15, 4, -8), (15, 15, 4, 12), (11, 11, 4, 16), (9, 9, 4, 17)]
    body = geo.loft(
        "split",
        [[(split.x + x, split.y + y, split.z + z) for x, y in geo.rrect(w, h, q, 3)] for w, h, q, z in st],
        m["cable"],
    )
    geo.shade(body, math.radians(40))
    out.append(body)
    kp, k = din_plug(m, port("keyboard"), "cable")
    ap, a = audio_plug(m, port("audio"))
    mp, q = audio_plug(m, port("microphone"))
    out += kp + ap + mp
    top = split + v((0, 0, 15))
    out.append(
        geo.tube(
            "thin",
            [
                top,
                top + v((14, 6, 50)),
                top + v((92, 12, 128)),
                v((k.x - 50, k.y + 52, k.z - 40)),
                v((k.x - 8, k.y + 28, k.z - 5)),
                k + v((0, 12, 0)),
                k - v((0, 3, 0)),
            ],
            1.9,
            m["cable"],
            7,
            8,
        )
    )
    for e, dx, lift in ((a, 3, 62), (q, -3, 50)):
        out.append(
            geo.tube(
                "thin",
                [
                    top + v((dx, 0, 0)),
                    top + v((dx + 8, 3, lift * 0.6)),
                    top + v((40 + dx, 0, lift)),
                    v((e.x - 36 + dx * 2, e.y + 50, e.z + 62)),
                    v((e.x, e.y + 26, e.z + 8)),
                    e + v((0, 10, 0)),
                    e - v((0, 3, 0)),
                ],
                1.5,
                m["cable"],
                7,
                8,
            )
        )
    # mouse
    kp, k = din_plug(m, port("mouse"), "mouselead")
    out += kp
    t = math.radians(MOUSE_TURN)
    d = v((-math.sin(t), math.cos(t), 0))
    o = v(MOUSE_AT) + d * mice.CORD[1] + v((0, 0, mice.CORD[2]))
    z = 1.9
    way = [
        o,
        o + d * 12 + v((0, 0, -4)),
        (o.x - 8, o.y + 44, z),
        (o.x - 26, -40, z),
        (o.x - 40, 80, z),
        (o.x - 20, 230, z),
        (o.x + 6, EDGE - 4, z + 1),
        (o.x + 10, EDGE + 8, -6),
        (o.x + 22, EDGE + 12, -90),
    ]
    way += [
        (o.x + 160, EDGE + 6, -330),
        (k.x - 260, k.y + 60, k.z - 210),
        (k.x - 70, k.y + 52, k.z - 90),
        (k.x - 8, k.y + 30, k.z - 10),
        k + v((0, 12, 0)),
        k - v((0, 3, 0)),
    ]
    out.append(geo.tube("mouselead", way, 1.8, m["mouselead"], 7, 9))
    return out


def build(a, arts):
    m = materials(a)
    keys, about = kbd.keyboard(m, arts)
    mouse, cables = mice.mouse(m), leads(m)
    place(keys, geo.Vector(KEYS_AT))
    place(mouse, geo.Vector(MOUSE_AT), MOUSE_TURN)
    for g in (keys, mouse, cables):
        cbm.swatch(g, arts["swatch"], m["print"])
    geo.box(
        "shade_table", (900, 700, 25), (40, 0, -25.7), m["print"], 0, 1
    )  # the desk while the shade is baked; in no group, so not exported

    def far():
        return place(kbd.far(m), geo.Vector(KEYS_AT)) + place(mice.far(m), geo.Vector(MOUSE_AT), MOUSE_TURN)

    return {
        "controls": gather({"keyboard": keys}, about, {}),
        "groups": {"keyboard": keys, "mouse": mouse, "cables": cables},
        "ground": paint(m["paint"]), "far": far, "noao": (),
        "ao_size": {"keyboard": (2048, 1024), "mouse": (1024, 1024), "cables": (1024, 1024)}, "planar": {"keyboard": ("key", "caps")},
    }  # fmt: skip
