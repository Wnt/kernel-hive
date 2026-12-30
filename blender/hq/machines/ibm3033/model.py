"""IBM 3278 Display Station Model 2 with its 75-key typewriter keyboard: the terminal in front of the IBM 3033.

The mainframe's own cabinets are not modelled. Desk frame: origin at the desk-top centre, front -Y, millimetres.

How it comes apart (3278 Maintenance Information SY27-2510-7 section 6.1, Parts Catalog S126-0020-4 figure 1):
1. panel_front: push back the latch at the middle of the rim's underside; the front cover tips forward 25 degrees
   on two pins at its bottom and lifts off over the keyboard, 420 mm forward and 230 mm up. All connectors are behind it, at the left.
2. panel_left, panel_right: pull the pin at the front, swing the rear edge away and lift off, 160 mm sideways.
3. panel_top: only when both sides are off. Pull the two spring knobs at the lower rear, pivot up and draw back
   (220 mm to the rear, 60 mm up). One L-shaped moulding, top and rear in one.
panel_rear: plate at the lower rear, 90 mm to the rear.
panel_flap (keyboard): press the black latch; the flap over the Problem Determination Guide opens forward 75 degrees.
"""

import geo
from commodore import swatch
from machines import paint, place
from machines.ibm3033 import (
    art as ibm3033_art, case as ibm3033_case, keys as ibm3033_keys, live as ibm3033_live, ports as ibm3033_ports
)

TERM, KEYS = (0.0, -145.0, 0.0), (0.0, -388.0, 0.0)


def art(a):
    return ibm3033_art.artwork(a)


def open_art(a):
    from machines.ibm3033 import inside_art as ibm3033_inside_art

    return ibm3033_inside_art.open_art(a)


def open_kit(a, arts):
    """The terminal as separate parts; the keyboard is its own unit, keyboard.py."""
    import openable
    from machines.ibm3033 import open as ibm3033_open

    return ibm3033_open.terminal(a, arts, openable.closed(build(a, arts), "terminal"), TERM)


def build(a, arts):
    c = ibm3033_case
    m = c.materials(a)
    left, right, cap, front, plate = c.covers(m)
    plug = c.lock(m)
    face = c.panel(m)
    glass, edge = c.tube(m)
    system = [c.casting(m), *c.controls(m, arts, face), face, edge, *c.stand(m, arts), *c.carrier(m), *ibm3033_ports.field(m, arts)]
    void = m["void"]
    system += [geo.box("fill_tube", (340, 60, 250), (0, 72, 205), void, 0), geo.box("fill_slots", (344, 60, 1), (0, 92, 197), void, 0),
               geo.box("fill_core", (330, 250, 300), (0, 340, 90), void, 0), geo.box("fill_rear", (318, 44, 56), (0, 487, 338), void, 0), *c.shadows(m)]  # fmt: skip
    latch = [geo.box("latch", (20, 8, 10), (0, 14, 154), m["case"], 1.2, 2)]
    cap = [cap, *c.grille(m), *c.rear_plates(m, arts)]
    plate = [plate]
    front = [front, *latch]
    place([*system, left, right, *plug, *cap, *front, *plate, glass], TERM)
    keys, flap = ibm3033_keys.keyboard(m, arts)
    place([*keys, *flap], KEYS)
    start = tuple(p + q for p, q in zip(ibm3033_keys.EXIT, KEYS, strict=True))
    cables = ibm3033_ports.cord(m, arts, start, TERM)
    swatch([*system, *keys, *cables], arts["swatch"], m["print"])

    def far():
        """Silhouette solids; the bake paints the rest on them."""
        k = m["case"]

        def ring(d, y):
            return [geo.Vector((x, y, z)) for x, z in c.barrel(368 + 2 * d, 286 + 2 * d, 14, 0, c.PC, 9, 7.6, 2, 3)]

        joint = [geo.Vector((x, 38, z)) for x, z in c.barrel(405, 312, 4, 0, 319, 0, 6.5, 2, 3)]  # meets the body behind the rim
        head = geo.loft("f", [joint, ring(9.2, 11), ring(8.6, 7), ring(8.6, 0), ring(6, -2.5), ring(0.5, 0), c.opening(0, 0.5, 2, 3), c.lip(0, -1, 2, 3), c.lip(1, 12, 2, 3)], k)
        side = [(37, 163), (37, 477.5), (68, 477), (177, 465), (304, 448), (422, 430), (533, 409), (520, 304), (501, 166), (466, 13), (148, 13), (148, 112), (134, 126)]
        loops = [[geo.Vector((x, y, z + (up if z > 400 else 0))) for y, z in side] for x, up in ((-202.5, -3), (-190, 1.5), (-100, 5), (0, 6.5), (100, 5), (190, 1.5), (202.5, -3))]
        term = geo.loft("f", loops, k)
        feet = [geo.box("f", (26, 26, 14), (x, y, 0), k, 0) for x in (-184, 184) for y in (166, 420)]
        knobs = [geo.cylinder("f", 6.1, -18, 1, "y", k, (165, z), 8) for z in (243.6, 217)]
        q = ibm3033_keys
        z = q.ztop
        body = q.sweep("f", [(5, 6), (0.3, 24), (4, 29), (72, z(72)), (172, z(172)), (175.5, 46), (188, 39), (243.5, 48.5), (248, 6)], k)
        u, x0 = q.U, ibm3033_art.X0
        rows = []
        for r in range(4):
            for xa, xb in ((-192.9, -154.8), (x0, -x0), (150.4, 188.5)):
                rows.append(q.lay(geo.box("f", (xb - xa - 2, 15, 13), ((xa + xb) / 2, -r * u + 0.8, -4), k, 0)))
        rows.append(q.lay(geo.box("f", (278, 15, 6.4), (0, -4 * u, -4), k, 0)))
        fins = [q.lay(geo.box("f", (3.8, 82, 15), (x, -31, -3), k, 0)) for x in q.FINS]
        kfeet = [geo.box("f", (24, 24, 8), (x, y, 0), k, 0) for x, y in ((-170, 70), (-179, 198), (171, 71), (177, 200))]
        return [*place([term, head, *feet, *knobs], TERM), *place([body, *rows, *fins, *kfeet], KEYS)]

    y0, z0 = TERM[1], c.FOOT
    return {
        "groups": {"terminal": system, "keyboard": keys, "cables": cables},
        "panels": {
            "panel_front": {"of": "terminal", "parts": front, "pivot": (0, y0 + 150, z0), "axis": (1, 0, 0), "deg": 25, "move": (0, -420, 230), "order": 1},
            "panel_left": {"of": "terminal", "parts": [left], "pivot": (-200, y0 + 300, 240), "move": (-160, 0, 0), "order": 2},
            "panel_right": {"of": "terminal", "parts": [right, *plug], "pivot": (200, y0 + 300, 240), "move": (160, 0, 0), "order": 2},
            "panel_top": {"of": "terminal", "parts": cap, "pivot": (0, y0 + 480, 130), "move": (0, 220, 60), "order": 3},
            "panel_rear": {"of": "terminal", "parts": plate, "pivot": (0, y0 + 480, 70), "move": (0, 90, 0), "order": 1},
            "panel_flap": {"of": "keyboard", "parts": flap, "pivot": (0, KEYS[1] + 8.5, 12), "axis": (1, 0, 0), "deg": 75, "order": 1},
        },
        "controls": ibm3033_live.controls(system, flap, KEYS),
        "bays": {"terminal": ((-160, y0 + 240, 30), (160, y0 + 440, 400))},
        "glass": glass, "ground": paint(m["case"]), "far": far, "noao": (), "far_size": 2048,
        "ao_size": {"terminal": (2048, 2048), "keyboard": (2048, 1024), "cables": (512, 512)},
        "planar": {"keyboard": ("key", "keydark")},
    }  # fmt: skip
