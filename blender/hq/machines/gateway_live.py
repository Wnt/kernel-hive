"""What works on the Gateway 2000 P5-133 set: lamps, the CD tray, the diskette flap, the display's control door and the two
eject buttons (docs/lab/HQ-LIVE-PARTS.md). Sources: gateway.sources.md, "Lamps and parts that open".

The drawing code marks the objects of a control with `mark`; `controls` gathers the marks when everything stands in its place.
What only shows when a part is open is named fill_<what>: near.glb keeps it, while the case and the opened machine, which have
drives of their own, leave it out. Its faces, and the backs of doors, use the material "bare": the shade map is baked with
everything shut, and there they would come out black.
"""

import math

import geo

GREEN = "#8be03a"

LAMPS = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": GREEN},
    "lamp_cd": {"on": "#ffb21a"},
    "lamp_fd0": {"on": "#5fdc3a"},
    "lamp_monitor": {"on": "#2fc81e"},
    "lamp_saving": {"on": "#ff8a1a"},
    "lamp_num": {"on": "#6fdc3a"},
    "lamp_caps": {"on": "#6fdc3a"},
    "lamp_scroll": {"on": "#6fdc3a"},
    "lamp_program": {"on": "#ff3a24"},
}
PARTS = {
    "tray_cd": {"name": "CD-ROM tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 78, "time": 0.25}},
    "flap_monitor": {"name": "Picture controls", "open": {"axis": (1, 0, 0), "deg": 115, "time": 0.5}},
    "button_cd": {"press": (0, 1.2, 0), "works": "tray_cd"},
    "button_fd0": {"press": (0, 2.0, 0)},
}


def mark(name, *obs):
    """These objects are (part of) the control `name`."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def controls(groups, hinges):
    """The kit's "controls" from the marked objects of {group: objects}; `hinges` {name: point}, the others turn about nothing
    and get the middle of their own objects."""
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


def lens(name, r, x, z, y, mat, deep=3.0, n=12):
    """Round lens that looks to the front, its edge broken: 58 triangles."""
    rings = ((r - 0.35, y), (r, y + 0.3), (r, y + deep))
    pts = [
        [(x + q * math.cos(2 * math.pi * i / n), z + q * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for q, _ in rings
    ]
    ob = geo.loft(name, [geo.xz(p, d) for p, (_, d) in zip(pts, rings, strict=True)], mat, True, False)
    if ob.data.polygons[-1].normal.y > 0:  # an open skin may come out inside out
        ob.data.flip_normals()
    return ob
