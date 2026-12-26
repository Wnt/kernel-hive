"""Plain table for the VT-340 terminal beside the BESM-6: pale laminate top on a dark steel frame, as machine rooms of the 1970s had.
No photo shows the terminal's own stand, so every measure is an ESTIMATE (table_vt340.sources.md).
Frame: origin on the floor under the middle, front -Y, millimetres.
"""

import geo
import pipeline as pl

from machines import paint

W, D, H = 800.0, 780.0, 700.0
TOP = 25.0  # thickness of the top
LEG = 30.0  # square steel tube
INSET = 30.0  # from the edge of the top to the outer face of a leg
RAIL = 40.0  # height of the rails under the top


def art(a):
    return {}


def materials():
    return {"top": pl.material("top", "#c3bca6", 0.5), "frame": pl.material("frame", "#3a3d40", 0.5, 0.3)}


def table(m, r=True):
    """The parts; `r` False gives sharp ones for the far version."""
    out = [geo.box("ttop", (W, D, TOP), (0, 0, H - TOP), m["top"], 3.0 if r else 0, 3)]
    x, y = W / 2 - INSET - LEG / 2, D / 2 - INSET - LEG / 2
    under = H - TOP
    for sx in (-1, 1):
        for sy in (-1, 1):
            out.append(geo.box("tleg", (LEG, LEG, under - 4), (sx * x, sy * y, 4), m["frame"], 3.0 if r else 0, 2))
            out.append(geo.box("tfoot", (LEG - 4, LEG - 4, 4), (sx * x, sy * y, 0), m["frame"], 1.0 if r else 0, 1))
    for s in (-1, 1):
        out.append(geo.box("trail", (2 * x - LEG, 20, RAIL), (0, s * (y + 5), under - RAIL), m["frame"], 1.5 if r else 0, 1))
        out.append(geo.box("tside", (20, 2 * y - LEG, RAIL), (s * (x + 5), 0, under - RAIL), m["frame"], 1.5 if r else 0, 1))
    return out


def build(a, arts):
    m = materials()
    return {
        "groups": {"table": table(m)}, "ground": paint(m["top"]), "noao": (),
        "far": lambda: table(m, False),
    }  # fmt: skip
