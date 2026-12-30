"""Ampex Dialogue 80 display terminal in the version Cray Research sold with the X-MP: display unit, loose keyboard, leads.

Desk frame: origin on the desk under the middle of the display's foot, front -Y, millimetres. Measures: layout.py.
"""

import geo
import openable
from machines import paint, place
from machines.dialogue80 import art as dialogue80_art, case as dialogue80_case, keys as dialogue80_keys
from machines.dialogue80 import layout as lay
from machines.dialogue80 import live
from machines.dialogue80 import open as opened

KEYS = tuple(p + q for p, q in zip(lay.KEYS, lay.TERM, strict=True))
OUT = (0.0, 476.0)  # where the rear leads go down, display frame
IN = (-46.0, lay.FOOT[1] + 6, 11.0)  # where the keyboard's lead enters the foot


def art(a):
    return dialogue80_art.artwork(a)


def open_art(a):
    return opened.open_art(a)


def open_kit(a, arts):
    return opened.kit(a, arts, openable.closed(build(a, arts), "terminal", "keyboard", "cables"), KEYS)


def build(a, arts):
    dc, dk = dialogue80_case, dialogue80_keys
    m = dc.materials(a)
    low, high = dc.housing(m)
    glass, edge = dc.tube(m)
    term = [
        *low,
        *high,
        dc.ring(m),
        *dc.panel(m, arts),
        edge,
        *dc.base(m),
        *dc.knob(m),
        *dc.inlet(m),
        *dc.rear_stand_ins(m, arts),
        *dc.fills(m),
    ]
    rear = dc.leads(m, OUT)
    place([*term, glass, *rear], lay.TERM)
    keys = [dk.lower(m, arts), dk.upper(m), dk.plate(m, arts), dk.frame(m), dk.keys(m, arts)]
    keys = [o for q in keys for o in (q if isinstance(q, list) else [q])]
    to = tuple(p - q for p, q in zip(IN, lay.KEYS, strict=True))
    lead = dk.cord(m, to)
    place([*keys, *lead], KEYS)

    def far():
        c = m["case"]

        def lp(g, d):
            return dc.front(g, d, 2)

        body = geo.loft(
            "f",
            [
                dc.rear(-8, lay.REAR, 2),
                dc.rear(5, lay.REAR - 5, 2),
                dc.rear(lay.RIM, lay.REAR - 20, 2),
                lp(lay.RIM, 8),
                lp(6, 0),
                lp(0, 0.5),
                lp(0, 3),
            ],
            c,
        )
        body = dc.boxed(body)
        x0, x1, w0, w1 = lay.HOLE
        hole = [
            geo.xz(geo.rrect(x1 - x0 + 2 * g, w1 - w0 + 2 * g, 10, 1, (x0 + x1) / 2, (w0 + w1) / 2), d)
            for g, d in ((0, -4), (0, 3))
        ]
        hole += [geo.xz(geo.rrect(250, 193, 14, 1, lay.CX, lay.CW), d) for d in (64, 67)]
        geo.cut(body, [dc.faced(geo.loft("s", hole, None))], m["panel"])
        w, y0, y1 = lay.FOOT

        def foot(z):
            return [geo.Vector((x, y, z(y))) for x, y in ((-w / 2, y0), (w / 2, y0), (w / 2, y1), (-w / 2, y1))]

        stand = geo.loft("f", [foot(lambda y: 0.5), foot(lambda y: dc.under(y) + 2)], c)
        return [*place([body, stand], lay.TERM), *place(dk.far(m["kshell"], m["key"]), KEYS)]

    return {
        "groups": {"terminal": term, "keyboard": keys, "cables": [*rear, *lead]},
        "controls": live.controls(keys),
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (),
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
