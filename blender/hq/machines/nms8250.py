"""Philips NMS 8250 (MSX2) with its keyboard, a Philips CM8833 monitor and the Philips MSX mouse,
for the stations msx2 and symbos. Desk set: computer, monitor on top of it, keyboard, mouse,
RGB lead, keyboard lead, mouse lead, two mains cords. Every size and its source is in
nms8250.sources.md; the case is in nms8250_case.py, connectors and leads in nms8250_rear.py,
keyboard and mouse in nms8250_keys.py, the monitor in philips_cm8833.py, prints in *_art.py.

How the case opens:
  1. five screws come out of the rear flange (they stay in the model with the cover).
  2. panel_cover, one bent sheet of top, sides and rear flange with the cartridge slot frame,
     goes straight up, 200 mm. (Its lower edges are turned in under the case, so the real sheet
     may have to be sprung or slid back first: request 157.)
The plastic front with drive, buttons and strip, the bottom tray and the black connector panel
stay. The room for the boards is bay "computer".
"""

import geo
import pipeline as pl
from commodore import swatch
from machines import nms8250_art as prints
from machines import nms8250_case as case
from machines import nms8250_keys as kb
from machines import nms8250_rear as rear
from machines import paint, place
from machines import philips_cm8833 as cm

AT_PC, AT_KB, AT_MOUSE = (0, -165, 10), (-14, -392, 1.2), (252, -372, 0.4)
AT_MON = (0, -156, AT_PC[2] + case.H + 1.6)


def art(a):
    return prints.artwork(a, kb.key_list(), kb.top)


def materials(a):
    atlas = f"{a}/nms8250_prints.png"
    m = {n: pl.material(n, c, 0.5) for n, c in {**prints.SWATCH, **prints.GLOSS}.items()}
    m |= {
        "front": pl.material("front", "#67676b", 0.42, 0.35, grain=a, normal=0.06),
        "cover": pl.material("cover", "#55565b", 0.5, 0.25, grain=a, normal=0.08),
        "cab": pl.material("cab", "#d9d6cc", 0.52, grain=a, normal=0.14),
        "steel": pl.material("steel", "#bfbfbb", 0.36, 0.85),
        "key": pl.material("key", "#ffffff", 0.42, tex=f"{a}/nms8250_keys.png", grain=a, normal=0.08),
        "screen": pl.material("screen", "#3a3d40", 0.12),
        "tube": pl.material("tube", "#3a3d40", 0.12),
        "decal": pl.material("decal", "#ffffff", 0.45, tex=atlas, blend=True),
        "prints": pl.material("prints", "#ffffff", 0.5, tex=atlas),
        "gloss": pl.material("gloss", "#ffffff", 0.12, tex=atlas),
    }
    m["prints"]["flat"], m["gloss"]["flat"] = m["plate"]["flat"], m["stripblack"]["flat"]
    m["key"]["flat"] = pl.srgb("#8f8d84")[:3]
    return m


def build(a, arts):
    m = materials(a)
    p = arts["p"]
    top = case.cover(m, p)
    rest = [*case.front(m, p), *case.tray(m, p), *rear.panel(m, p), *case.fills(m)]
    keys = [*kb.case(m, p), kb.keycaps(m, arts), kb.filler(m, arts["blank"]["d"])]
    mouse = kb.mouse(m, p)
    mon, glass = cm.monitor(m, p)
    for parts, at in ((top, AT_PC), (rest, AT_PC), (keys, AT_KB), (mouse, AT_MOUSE), (mon, AT_MON), ([glass], AT_MON)):
        place(parts, at)
    leads = rear.leads(m, AT_PC, AT_MON, AT_KB, AT_MOUSE)
    uv = p["swatch"]
    for parts in (top, rest, keys, mouse, mon, leads):
        swatch(parts, {n: uv[n] for n in prints.GLOSS}, m["gloss"])
        swatch(parts, {n: uv[n] for n in prints.SWATCH}, m["prints"])

    def far():
        return [*place(case.far(m), AT_PC), *place(kb.far(m), AT_KB), *place(kb.far_mouse(m), AT_MOUSE), *place(cm.far(m), AT_MON)]

    x, y, z = AT_PC
    return {
        "groups": {"computer": rest, "keyboard": keys, "monitor": mon, "mouse": mouse, "cables": leads},
        "glass": glass, "ground": paint(m["cover"]), "far": far, "noao": ("cables",),
        "ao_size": {"keyboard": (2048, 1024), "computer": (2048, 2048), "monitor": (2048, 2048), "mouse": (512, 512)},
        "planar": {"keyboard": ("key",)},
        "panels": {"panel_cover": {"of": "computer", "parts": top, "pivot": (x, y + case.D, z + 60), "move": (0, 0, 200), "order": 1}},
        "bays": {"computer": ((x - 180, y + 36, z + 6), (x + 172, y + 316, z + 72))},
    }  # fmt: skip


__all__ = ["art", "build", "geo"]
