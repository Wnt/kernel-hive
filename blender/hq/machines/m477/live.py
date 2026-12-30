"""What lights on the HP Color LaserJet Pro MFP M477fdw: the mark on its power button and the lamp of its network socket.
docs/lab/HQ-LIVE-PARTS.md; sources: sources.md, "Lamps". The doors, the lid and tray 2 are parts of the openable model,
which the hall's own printer code moves (spa/src/museum/hall/printerParts.ts), so the closed model has none that open.
"""

import math

import geo
import pipeline as pl

from machines.shared.apple_live import lamp

MARK = (171.4, 207.0)  # centre of the printed sign on the button (m477_case.power_button)


def power_mark(front):
    """The sign once more as a thin lens over the print: a ring with a gap at the top and a bar through it."""
    mat = pl.material("powerlens", "#585a60", 0.4)
    x, z = MARK[0], MARK[1] - 0.2
    arc = [math.radians(122 + 296 * i / 28) for i in range(29)]
    ring = [(x + r * math.cos(t), z + r * math.sin(t)) for r, way in ((2.68, arc), (2.02, arc[::-1])) for t in way]
    bar = geo.rrect(0.66, 2.94, 0.1, 2, x, z + 1.25)
    return [geo.prism("powerlens", q, "y", front - 0.66, front - 0.58, mat) for q in (ring, bar)]


def controls(body, mark):
    """`body` holds the placed parts of the case, `mark` the placed lens."""
    link = [o for o in body if o.name.split(".")[0] == "lamp"][1:]  # the second is the green one (m477_rear.io_plate)
    for o in link:
        o.data.materials.clear()
        o.data.materials.append(pl.material("linklens", "#4d7f5a", 0.4))
        o.data.polygons.foreach_set("material_index", [0] * len(o.data.polygons))
    return {"lamp_power": lamp("button_power", mark, "#ffffff"), "lamp_net": lamp("system", link, "#4dff6a")}
