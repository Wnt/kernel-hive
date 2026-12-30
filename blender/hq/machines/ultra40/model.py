"""Sun Ultra 40 (2006), the Opteron machine in the Ultra 45's case, with the X7203A display and the Type 7 keyboard and mouse.

What the two share is drawn by the Ultra 45's modules: chassis, bezel, mesh, badge, covers, stabilizer, rear panel, supply, fans,
disks. Its own are the front controls (ultra40_live, CTRL below), the rear with its ports (ultra40_rear), the print (ultra40_art)
and the inside with its system board (ultra40_layout, ultra40_board, ultra40_units, ultra40_open).

MEASURED  tower 445 x 205 x 569 mm (System Handbook, Ultra 40 specifications), the Ultra 45's size.
SCALED    front, rear and inside off Sun's straight-on photos in the System Handbook, 4.94, 5.12 and 4.75 px a mm.
"""

from machines.ultra20 import art as ultra_art
from machines.ultra20 import ports
from machines.mon_x7203a import model as display
from machines.ultra40 import art as drawn
from machines.ultra40 import live
from machines.ultra40 import rear
from machines.ultra45 import model as sister
from machines.ultra45 import case

LEAN, AT, tilt, spot = sister.LEAN, sister.AT, sister.tilt, sister.spot
CTRL = {k: v for k, v in case.CTRL.items() if k != "fault"} | {"fw": (-35.3, -15.5)}


def art(a):
    out = ultra_art.artwork(a)
    out["u45"] = drawn.artwork(a, rear.IO)
    return out


def cables(m, arts):
    return sister.cables(m, arts, rear.USB[1], rear.VIDEO, lambda q: ports.dvi_plug(q), display.dvi)


def build(a, arts):
    return sister.assemble(a, arts, arts["u45"], rear, None, rear.IO, CTRL, live.TABLE, cables)


def open_art(a):
    from machines.ultra40 import open as ultra40_open

    return ultra40_open.open_art(a)


def open_kit(a, arts):
    from machines.ultra40 import open as ultra40_open

    return ultra40_open.open_kit(a, arts)
