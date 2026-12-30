"""What works on the Sun Ultra 20 set: its lamps, the DVD tray and the eject bar (docs/lab/HQ-LIVE-PARTS.md).
Sources: sources.md, "Lamps and parts that open".

The drawing code names the objects of a control live_<control>; `gather` finds them by that name when everything stands in its
place. The SPARCstation 5 uses `gather` too, the HP B160L `gather` and `tray`.
"""

import geo
from machines.dim8100 import live as dim8100_live

GREEN = "#5fe03c"
LAMPS = {
    "lamp_power": {"on": GREEN},
    "lamp_monitor": {"on": GREEN, "amber": "#ffb21a"},
    "lamp_source_0": {"on": GREEN},
    "lamp_source_1": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
    "lamp_compose": {"on": GREEN},
    "lamp_mouse": {"on": "#ff2418"},
}
PARTS = {
    "tray_cd": {"name": "DVD tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "button_cd": {"press": (0, 0.8, 0), "works": "tray_cd"},
}


def gather(groups, table, hinges=None):
    """The kit's "controls" out of the objects called live_<control> in {group: objects}; `table` {control: its extras},
    `hinges` {control: point}: the others get the middle of their own objects."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if ob.name.startswith("live_"):
                found.setdefault(ob.name.split(".")[0][5:], (group, []))[1].append(ob)
    if found.keys() != table.keys():
        raise ValueError(f"controls that do not match: {sorted(found.keys() ^ table.keys())}")
    out = {}
    for name, about in table.items():
        group, obs = found[name]
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": (hinges or {}).get(name, middle), **about}
    return out


def tray(mats, x, y, z, front, name="live_tray_cd"):
    """The CD tray of the Dimension 8100 behind a door whose back is at y, in an opening round x that starts at height z.
    `mats` has tray, well and wheel (the slides); `front` is where the dark box behind the opening begins.
    Returns (what moves, what stays)."""
    moving, still = dim8100_live.tray(mats, y, z)
    keep = []
    for ob in still:
        if ob.name.startswith("fill_ledge"):  # was there for the shade, which is baked with the tray lifted away now
            geo.bpy.data.objects.remove(ob)
            continue
        keep.append(ob)
        if ob.name.startswith("fill_well"):
            geo.move(ob, (0, front - (y + 9.6), 0))
    for ob in moving:
        ob.name = name
    for ob in [*moving, *keep]:
        geo.move(ob, (x, 0, 0))
    return moving, keep
