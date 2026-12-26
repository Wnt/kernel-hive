"""What works on the HP Visualize B160L set: its lamps and the CD tray (docs/lab/HQ-LIVE-PARTS.md).
Sources: b160l.sources.md, "Lamps and parts that open".
"""

import geo
from hp import F, face
from hp_art import TOPCUT
from machines import ultra20_live

AMBER, GREEN = "#ff6a1c", "#4fe04a"
LAMPS = {
    "lamp_power": {"on": "#c8f01e"},
    "lamp_heartbeat": {"on": AMBER},
    "lamp_hd": {"on": AMBER},
    "lamp_net_0": {"on": AMBER},
    "lamp_net_1": {"on": AMBER},
    "lamp_cd": {"on": "#ffb21a"},
    "lamp_monitor": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "CD tray", "open": {"move": (0, -122, 0), "time": 1.6}},
    "button_cd": {"press": (0, 0.8, 0), "works": "tray_cd"},
}
STATUS = {"heartbeat": 92, "hd": 96.2, "net_0": 100.4, "net_1": 104.6}  # LED 4, 3, 2, 1: x of their windows
KEYS = {"Caps Lock": ("caps", 2.7, 6.3), "Num\nLock": ("num", 2.0, 2.3), "Scroll\nLock": ("scroll", 2.0, 2.3)}


def status(m):
    """Lenses in the four upright windows beside the power lamp."""
    return [
        geo.box(f"live_lamp_{n}", (1.5, 3, 4.6), (x, face(x) + 2.2, 19.7), m["statlens"], 0.2, 1)
        for n, x in STATUS.items()
    ]


def cd_box(m):
    """The tray and the dark box behind it, for the shut machine only."""
    mats = {"tray": m["trayin"], "well": m["dark"], "wheel": m["steel"]}
    moving, still = ultra20_live.tray(mats, 124.3, F + 16.4, 49.3, F + 17)
    return [*moving, *still]


def key_lamps(caps, keys, mat):
    """A lens in the upper right of the lock keys (Caps Lock: at the right end). `caps` still lies flat."""
    out = []
    for k in keys:
        text = next((i[4] for i in k.items if i[4] in KEYS), None) if k.items else None
        if text is None:
            continue
        name, right, down = KEYS[text]
        px = k.x + k.w - TOPCUT[0] / 2 - right
        py = -(k.y + TOPCUT[1] / 2 + down) + 0.8
        hit, at, _, _ = caps.ray_cast((px, py, 40), (0, 0, -1))
        if not hit:
            raise ValueError(f"no key under the lamp of {text!r}")
        out.append(geo.cylinder(f"live_lamp_{name}", 1.1, at.z - 0.3, at.z + 0.2, "z", mat, (px, py), 12))
    return out
