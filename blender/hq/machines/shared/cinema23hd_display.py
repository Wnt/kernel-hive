"""Apple Cinema HD Display 23 inch in aluminium (2004, M9178LL/A): the larger sister of the 20 inch display in g5/display.py.

Same family, same sheet, caps, stand and sockets, so the module of the 20 inch one is loaded a second time with the sizes of this one:
536 x 450 x 187 mm and 1920 x 1200 dots after Apple's specification of the three displays. Own frame as there.
ESTIMATE: thickness of the panel, the stand (as the small one, longer at the back), height of the hinge."""

import importlib.util
import math

from machines.g5 import display as g5_display


def _load():
    spec = importlib.util.spec_from_file_location("machines.g5_display_23", g5_display.__file__)
    d = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(d)
    d.W, d.H = 536.0, 353.0
    d.PIC = (495.4, 309.6)  # 1920 x 1200 of 0.258 mm
    d.LOW = 23.0
    d.BASE = 450.0 - d.H - 1.5
    d.HINGE = (66.0, 266.0)
    d.FACE = d.HINGE[0] - 11.0 - d.D
    d.PZ = d.BASE + d.LOW + d.PIC[1] / 2
    d.CABLE = (0.0, d.FACE + d.D + 20.0, d.BASE + 72.0)
    d.LEAN = math.radians(17.5)
    return d


_d = _load()
W, H, PIC, HINGE, CABLE = _d.W, _d.H, _d.PIC, _d.HINGE, _d.CABLE
display, spot, far = _d.display, _d.spot, _d.far
