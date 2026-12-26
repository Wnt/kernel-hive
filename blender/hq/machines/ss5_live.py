"""What works on the Sun SPARCstation 5 set: its lamps, the CD tray and the diskette flap (docs/lab/HQ-LIVE-PARTS.md).
Sources: ss5.sources.md, "Lamps and parts that open". Both drives look out of the machine's right side, so the tray comes out in +x.
"""

import geo
import sun
from machines import dim8100_live

GREEN = "#5fe03c"
LAMPS = {
    "lamp_power": {"on": "#b4f02a"},
    "lamp_cd": {"on": GREEN},
    "lamp_monitor": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
    "lamp_compose": {"on": GREEN},
}
PARTS = {
    "tray_cd": {"name": "CD tray", "open": {"move": (122, 0, 0), "time": 1.6}},
    "button_cd": {"press": (-0.8, 0, 0), "works": "tray_cd"},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (0, 1, 0), "deg": 78, "time": 0.25}},
}
FACE = sun.W / 2 - 1.4  # of both drive bezels, in the unit's own frame
FLAP = (FACE - 6.4, -sun.D / 2 + 95, 19.8)  # hinge
KEYS = {"Caps Lock": "caps", "Num\nLock": "num", "Scroll\nLock": "scroll", "Com-\npose": "compose"}


def fakes(m, f):
    """What the shut machine has behind the two bezels: the tray itself and a dark box for each drive."""
    made, still = dim8100_live.tray({"tray": m["trayin"], "well": m["dark"], "wheel": m["steel"]}, 0, 0)
    parts = []
    for ob in still:
        if ob.name.startswith("fill_slide"):
            parts.append(ob)
        else:
            geo.bpy.data.objects.remove(ob)
    for ob in made:
        ob.name = "live_tray_cd"
    parts += made
    for ob in parts:
        geo.move(ob, (FACE - 2.5, f + 92.4, 42.9), (0, 0, 90))
    for y0, y1, z0, z1, deep in ((24.6, 160.2, 41.2, 61.9, 158), (47.0, 143.0, 8, 22, 100)):
        x, y, w = FACE - 7.9, f + (y0 + y1) / 2, y1 - y0
        box = geo.box("fill_well", (deep + 1.5, w + 3, z1 - z0 + 3), (x - (deep + 1.5) / 2, y, z0 - 1.5), m["dark"], 0)
        geo.cut(box, [geo.box("c", (deep + 10, w, z1 - z0), (x + 5 - deep / 2, y, z0), None, 0)], m["dark"])
        parts.append(box)
    return parts


def pocket(ob, f, mat):
    """Room for `fakes` in the solid body `ob`."""
    for y0, y1, z0, z1, deep in ((22, 163, 39.4, 62.4, 162), (45, 145, 6, 24, 104)):
        x = FACE - 7.9
        geo.cut(ob, [geo.box("c", (deep, y1 - y0, z1 - z0), (x - deep / 2, f + (y0 + y1) / 2, z0), None, 0)], mat)


def key_lamps(caps, keys, mat):
    """A lens on the printed lamp mark of each lock key. `caps` still lies flat."""
    out = []
    for k in keys:
        text = next((i[4] for i in k.items if i[4] in KEYS), None) if k.items else None
        if text is None:
            continue
        _, x, y, size, _ = next(i for i in k.items if i[0] == "dot")
        px = k.x + sun.TOPCUT[0] / 2 + x + size / 2
        py = -(k.y + sun.TOPCUT[1] / 2 + y + size / 2) + 0.8
        hit, at, _, _ = caps.ray_cast((px, py, 40), (0, 0, -1))
        if not hit:
            raise ValueError(f"no key under the lamp of {text!r}")
        out.append(
            geo.cylinder(f"live_lamp_{KEYS[text]}", size / 2 + 0.1, at.z - 0.3, at.z + 0.14, "z", mat, (px, py), 12)
        )
    return out
