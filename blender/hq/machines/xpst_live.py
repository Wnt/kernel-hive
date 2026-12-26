"""What works on the Dell Dimension XPS T500 set: its lamps, the DVD tray, the diskette flap and two eject buttons
(docs/lab/HQ-LIVE-PARTS.md). Sources: xpst.sources.md, "Lamps and parts that open".

The front has no door. The drawing code marks the objects of a control with `tag`; `controls` gathers them when everything
stands in its place. What only shows when a part is open is named fill_<what>: near.glb keeps it, while the case and the
opened machine, which have drives of their own, leave it out. Those faces use the material "bare", without baked shade.
"""

import geo

from machines.dim8100_live import tag, tray

GREEN = "#d3f032"  # yellow-green, off the power bar and the display's lamp in the photos of a running T500
DIAG = "#7be04c"
BARE = ("tray", "well", "doorback")  # swatches that end up in the material "bare"

LAMPS = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": GREEN},
    "lamp_cd": {"on": DIAG},
    "lamp_fd0": {"on": GREEN},
    **{f"lamp_diag_{i}": {"on": DIAG, "amber": "#ffc21a"} for i in range(4)},
    "lamp_monitor": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "DVD tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 84, "time": 0.25}},
    "button_cd": {"press": (0, 1.2, 0), "works": "tray_cd"},
    "button_fd0": {"press": (0, 2.0, 0)},
}


def controls(groups, hinges):
    """The kit's "controls" from the tagged objects of {group: objects}; `hinges` {name: point}, the others get the middle
    of their own objects."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    out = {}
    for name, about in (LAMPS | PARTS).items():
        group, obs = found[name]
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": hinges.get(name, middle), **about}
    return out


def slot(m, x0, x1, z0, z1, y0, y1):
    """Closed dark box behind the diskette flap, open to the front, with the two rails that a diskette slides between."""
    w, h, xm = x1 - x0, z1 - z0, (x0 + x1) / 2
    box = geo.box("fill_slot", (w + 3, y1 - y0, h + 3), (xm, (y0 + y1) / 2, z0 - 1.5), m["well"], 0)
    geo.cut(box, [geo.box("s", (w, y1 - y0, h), (xm, (y0 + y1) / 2 - 1.5, z0), None, 0)], m["well"])
    out = [box]
    for x in (x0 + 1.2, x1 - 1.2):
        out.append(geo.box("fill_guide", (2.4, 34, 0.7), (x, y0 + 21, z0), m["wheel"], 0))
    return out


__all__ = ["BARE", "controls", "slot", "tag", "tray"]
