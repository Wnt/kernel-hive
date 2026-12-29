"""ICL TeamServer Hi, the "Intel H-series System Cabinet" of 1994-95, a floor-standing server for DRS/NX.

Desk frame: origin on the floor under the middle, front -Y, millimetres. The cabinet has no screen: display, keyboard and mouse stand on a
table beside it and are units of their own (icl_mon.py, icl_set.py), placed by "with" in icl.json.

Two brochure photos with solved cameras give the outside of front and left side; ICL's own system drawing gives the scale and what is
inside. The rear and the panel behind the door are ESTIMATE (icl.sources.md).

How it comes apart, in this order:
  1 panel_door    slides 300 mm down, then turns 105 degrees on its left edge (obServer's icons)
  2 panel_front   the lower front, by the grip on its right edge: 200 mm forward
  3 panel_top     the top cover, 160 mm up
  4 panel_right   the right side panel, 200 mm to the right; panel_left likewise to the left
"""

import commodore as cbm
import pipeline as pl

from machines import icl_art as print_art
from machines import icl_case as case
from machines import icl_front as front
from machines import icl_layout as lay
from machines import icl_live as live
from machines import paint, place


def art(a):
    return print_art.artwork(a)


def materials(a):
    g = {"grain": a}
    m = {
        "cream": pl.material("cream", "#d9d4bf", 0.52, normal=0.16, **g),
        "body": pl.material("body", "#a3a3a0", 0.55, normal=0.22, **g),
        "bright": pl.material("bright", "#c4c6ca", 0.26, 0.75),
        "print": pl.material("print", "#ffffff", 0.5, tex=f"{a}/icl_prints.png"),
        "decal": pl.material("decal", "#ffffff", 0.5, tex=f"{a}/icl_decals.png", blend=True),
    }
    return m | {n: pl.material(n, c, 0.5) for n, c in print_art.PAINT.items()}


def build(a, arts, fold=True):
    """`fold`: put the plain paints into the picture of the prints; the open version has a picture of its own."""
    m = materials(a)
    door = front.door(m, arts)
    low, top = case.lower_front(m), case.cover(m)
    left, right = case.side_panel(m, -1), case.side_panel(m, 1)
    system = front.drive_panel(m, arts) + [o for d in front.drives(m) for o in d]
    system += case.plinth(m) + case.floor_plate(m) + case.rear(m, arts) + case.inlet(m, arts)
    for parts in (door, low, top, left, right, system):
        place(parts, lay.AT)
        if fold:
            cbm.swatch(parts, arts["swatch"], m["print"])
    working = live.controls({"system": door + system})
    y = lay.AT[1]
    x = lay.W / 2
    return {
        "controls": working,
        "groups": {"system": system},
        "ground": paint(m["body"]), "far": lambda: place(case.far(m) + front.far(m), lay.AT), "noao": (),
        "far_size": 2048, "ao_size": {"system": (2048, 2048)},
        "panels": {
            "panel_door": {"of": "system", "parts": door, "pivot": (-lay.DOOR["x"], y - 3, 600), "axis": (0, 0, 1), "deg": -105, "move": (0, -6, lay.DROP), "order": 1},
            "panel_front": {"of": "system", "parts": low, "pivot": (0, y, 340), "move": (0, -200, 0), "order": 2},
            "panel_top": {"of": "system", "parts": top, "pivot": (0, y + 330, 730), "move": (0, 0, 160), "order": 3},
            "panel_right": {"of": "system", "parts": right, "pivot": (x, y + 340, 430), "move": (200, 0, 0), "order": 4},
            "panel_left": {"of": "system", "parts": left, "pivot": (-x, y + 340, 430), "move": (-200, 0, 0), "order": 4},
        },
        "bays": {"cabinet": ((-140, y + 80, 125), (140, y + 580, 700))},
    }  # fmt: skip


from machines.icl_open import open_art, open_kit  # noqa: E402, F401
