"""What works on the Dell Dimension 8100 set: its lamps, the trays of both CD drives and three eject buttons
(docs/lab/HQ-LIVE-PARTS.md). Sources: dim8100.sources.md, "Lamps and parts that open".

The front has no door: the silver parts are fixed, and the whole panel comes off only when the cover is open. The diskette
slot is an open funnel without a flap.

The drawing code marks the objects of a control with `tag`; `controls` gathers them when everything stands in its place.
What only shows when a tray is out is named fill_<what>: near.glb keeps it, while the case and the opened machine, which have
drives of their own, leave it out. Those faces use the material "bare", which has no baked shade.
"""

import math

import geo

GREEN = "#7be04c"
YELLOW = "#ffc21a"
BARE = ("tray", "well", "doorback", "dooredge")  # swatches that end up in the material "bare"

LAMPS = {
    "lamp_power": {"on": GREEN, "amber": YELLOW},
    "lamp_hd": {"on": GREEN},
    "lamp_cd": {"on": GREEN},
    "lamp_cd2": {"on": GREEN},
    "lamp_fd0": {"on": GREEN},
    "lamp_net": {"on": YELLOW},
    "lamp_link": {"on": GREEN, "amber": "#ff8a1a"},
    **{f"lamp_diag_{i}": {"on": GREEN, "amber": YELLOW} for i in range(4)},
    "lamp_monitor": {"on": "#ccfa0a"},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
OUT = {"move": (0, -122, 0), "time": 1.6}
PARTS = {
    "tray_cd": {"name": "Upper CD tray", "open": OUT},
    "tray_cd2": {"name": "Lower CD tray", "open": OUT},
    "button_cd": {"press": (0, 1.2, 0), "works": "tray_cd"},
    "button_cd2": {"press": (0, 1.2, 0), "works": "tray_cd2"},
    "button_fd0": {"press": (0, 2.0, 0)},
}


def tag(name, *obs):
    """These objects are (part of) the control `name`."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def controls(groups):
    """The kit's "controls" from the tagged objects of {group: objects}; `at` is the middle of each."""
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
        out[name] = {"of": group, "parts": obs, "at": middle, **about}
    return out


def ring_of(r, n, x, z):
    return [(x + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def lens(name, r, x, z, y, mat, n=18):
    """Flat round lens that looks to the front with its face at y, open at the back: 3 n triangles."""
    ob = geo.loft(name, [geo.xz(ring_of(r, n, x, z), d) for d in (y, y + 1.1)], mat, True, False)
    if ob.data.polygons[-1].normal.y > 0:  # an open skin may come out inside out
        ob.data.flip_normals()
    return ob


WELL = (135.6, 22.6, 156.0)  # inside of the closed box behind a tray's opening: width, height, depth
DECK_Z = 11.2  # upper face of the tray above the lower edge of its opening


def tray(m, y, z):
    """The tray behind a door whose back is at y, in an opening that starts at height z: (what moves, what stays)."""
    top, length, n = z + DECK_Z, 144.0, 14
    deck = geo.box("fill_tray", (126.0, length, 4.6), (0, y + length / 2 - 0.2, top - 4.6), m["tray"], 0.5, 1)
    cy = y + 64.0
    geo.cut(deck, [geo.cylinder("s", 60.5, top - 1.8, top + 3, "z", None, (0, cy), 48)], m["tray"])
    geo.cut(deck, [geo.cylinder("s", 41.0, top - 2.8, top + 3, "z", None, (0, cy), 36)], m["tray"])
    turn = [math.pi * i / n for i in range(n + 1)]
    slot = [(17.5 * math.cos(a), cy - 17.5 * math.sin(a)) for a in turn]  # spindle hole and the laser's slot behind it
    slot += [(-17.5, y + length + 5), (17.5, y + length + 5)]
    geo.cut(deck, [geo.prism("s", slot, "z", top - 9, top + 3, None)], m["tray"])
    skirt = (1.8, length - 1, 6.4)
    moving = [geo.box("fill_tray", skirt, (s * 62.0, y + length / 2, top - 10.6), m["tray"], 0) for s in (-1, 1)]
    w, h, d = WELL
    zm = z + 10.85  # middle of the opening
    box = geo.box("fill_well", (w + 3, d + 3, h + 3), (0, y + 9.6 + (d + 3) / 2, zm - h / 2 - 1.5), m["well"], 0)
    geo.cut(box, [geo.box("s", (w, d + 10, h), (0, y + 9.6 + (d + 10) / 2 - 10, zm - h / 2), None, 0)], m["well"])
    still = [box, geo.box("fill_ledge", (w - 2, 2, 0.7), (0, y + 2.0, z - 0.3), m["well"], 0)]
    for s in (-1, 1):
        still.append(geo.box("fill_slide", (1.5, 60, 3), (s * 65.4, y + 42, top - 7), m["wheel"], 0))
    return [deck, *moving], still
