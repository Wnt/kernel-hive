"""DEC VT100 desk set. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it comes apart (VT100 Mini Maintenance Hardware Guide 5.2, 5.10, 5.13; VT100 keyboard: two screws below):
0. pull the keyboard plug and the mains cord.
1. panel_door: loosen the four captive screws, pull the access door straight back, 160 mm.
2. panel_top:  release two pop fasteners under the front lip and two at the lower rear edge, lift the
   upper cover straight up, 330 mm. The black front moulding goes with it; tube and ports stay.
panel_keytop: undo the two screws under the keyboard, lift its upper shell and black panel 90 mm.
"""

import geo
import openable
from machines import paint, place
from machines.vt100 import (
    art as vt100_art, case as vt100_case, keys as vt100_keys, open as vt100_open, rear as vt100_rear
)

TERM, KEYS = (0, -90, 0), (0, -345, 0)


def art(a):
    return vt100_art.artwork(a)


def open_art(a):
    return vt100_open.open_art(a)


def open_kit(a, arts):
    """The terminal; the keyboard opens as a unit of its own (keyboard.py)."""
    return vt100_open.terminal(a, arts, openable.closed(build(a, arts), "terminal"), TERM)


def shift(box):
    return tuple(tuple(p + q for p, q in zip(c, TERM, strict=True)) for c in box)


def build(a, arts):
    m = vt100_case.materials(a)
    top = vt100_case.top_cover(m, arts, vt100_rear.holes_top())
    system = vt100_case.bottom_cover(m, arts, vt100_rear.holes_bottom())
    glass, edge = vt100_case.tube(m)
    low, high = vt100_rear.prints(m, arts)
    top += high
    room = ((-205, 100, 30), (205, 330, 300))
    dark = m["void"]
    core = [geo.box("fill_core", (426, 234, 282), (0, 217, 17), dark, 0),
            geo.box("fill_front", (404, 26, 173), (0, 86, 17), dark, 0)]
    prof = [(62, 300), (62, 359.5), (330, 324), (344, 311), (349, 300)]  # up under the slots
    core.append(geo.prism("fill_roof", prof, "x", 95, 213, dark))
    core.append(geo.prism("fill_roof", [(236, 300), (236, 328), (330, 320), (344, 311), (349, 300)], "x", -213, 95, dark))
    # close behind the rear slots and the door gap, so that the far bake reaches them
    core.append(geo.box("fill_slots", (308, 14, 72), (-59, 341, 230), dark, 0))
    core.append(geo.box("fill_gap", (112, 9, 272), (148, 336, 22), dark, 0))
    system += [edge, *low, *vt100_rear.ports(m), *vt100_rear.supply(m, arts), *core]
    door = vt100_rear.door(m, arts)
    place([*system, *top, *door, glass], TERM)
    keys, lid = vt100_keys.keyboard(m, arts)
    place([*keys, *lid], KEYS)
    start = [p + q for p, q in zip(vt100_keys.EXIT, KEYS, strict=True)]
    jack = (vt100_rear.KBD[0], vt100_rear.BRACKET + TERM[1], vt100_rear.KBD[1])
    cables = vt100_keys.cord(m, start, jack)

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        c = m["case"]

        def body(prof):
            return vt100_case.across("f", prof, c)

        term = body([(0, 116.5), (36, 348), (41, 361), (66, 366), (331, 330.5), (350, 320), (355.6, 301), (360, 116.5)])
        rec = [[geo.Vector((x, y, z)) for x, z in geo.rrect(w, h, 10, 1, vt100_case.CX, cv)]
               for w, h, y, cv in ((279, 188, -4, 130.5), (267, 178, 0, 129.2), (247, 153, 36, 114.5), (247, 153, 52, 114.5))]  # fmt: skip
        geo.cut(term, [vt100_case.lean(geo.loft("s", rec, None))], c)
        base = body([(0, 116.5), (0, 104), (8, 96.5), (39, 91.5), (49.5, 80), (54, 20), (66, 12), (337, 12), (353, 24), (360, 116.5)])
        kbd = vt100_keys.flank("f", [(0, 32), (3, 43), (12, 50), (184, 88), (198, 82), (203, 70), (203, 28), (190, 12), (18, 12), (4, 20)], c)
        u, mid = vt100_keys.U, vt100_keys.MID
        rows = [vt100_keys.lay(geo.box("f", ((x1 - x0) * u, (r1 - r0) * u, h + 3), (((x0 + x1) / 2 - mid) * u, -(r0 + r1) / 2 * u, -3), c, 0))
                for x0, x1, r0, r1, h in ((-0.5, 15, 0.5, 2.5, 8), (-1.2, 14.8, 2.5, 4.5, 7), (2.3, 11, 4.5, 5.5, 7),
                                          (16.5, 20.5, -0.5, 1.5, 10), (16.5, 20.5, 1.5, 4.5, 7.5), (10.5, 14.5, -0.5, 0.5, 10))]  # fmt: skip
        feet = [geo.box("f", (22, 22, 14), (x, y, 0), c, 0) for x, y in vt100_case.FEET]
        kfeet = [geo.box("f", (20, 20, 14), (x, y, 0), c, 0) for x in (-163, 165) for y in (40, 157)]
        return [*place([term, base, *feet], TERM), *place([kbd, *rows, *kfeet], KEYS)]

    return {
        "controls": vt100_keys.controls(lid),
        "groups": {"terminal": system, "keyboard": keys, "cables": cables},
        "panels": {
            "panel_door": {"of": "terminal", "parts": door, "pivot": (147, 250, 160), "move": (0, 160, 0), "order": 1},
            "panel_top": {"of": "terminal", "parts": top, "pivot": (0, 90, 116.5), "move": (0, 0, 330), "order": 2},
            "panel_keytop": {"of": "keyboard", "parts": lid, "pivot": (0, -243, 31), "move": (0, 0, 90), "order": 1},
        },
        "bays": {"terminal": shift(room)},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (),
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key",)},
    }  # fmt: skip
