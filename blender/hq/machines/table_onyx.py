"""Plain table for the monitor, keyboard and mouse of the Onyx. Our own choice, no maker, nothing but a table, so that it
can be left out when the museum hall brings its own. Every measure is ESTIMATE (table_onyx.sources.md).
Frame: origin on the floor under the middle, front -Y, millimetres.
"""

import geo
import pipeline as pl

from machines import paint

W, D, H = 1200.0, 800.0, 720.0
TOP = 25.0  # thickness of the top
LEG = 30.0  # square steel tube
INSET = 30.0  # from the edge of the top to the outer face of a leg
RAIL = 40.0  # height of the rails under the top


def art(a):
    return {}


def table(m, fine=True):
    """The parts; `fine` False gives sharp edges for the far version."""
    top, steel = m
    x, y, under = W / 2 - INSET - LEG / 2, D / 2 - INSET - LEG / 2, H - TOP

    def bar(name, size, at, r, seg=1):
        return geo.box(name, size, at, steel, r if fine else 0, seg)

    out = [geo.box("table_top", (W, D, TOP), (0, 0, under), top, 3.0 if fine else 0, 3)]
    for sx in (-1, 1):
        out.append(bar("table_side", (20, 2 * y - LEG, RAIL), (sx * (x + 5), 0, under - RAIL), 1.5))
        for sy in (-1, 1):
            out.append(bar("table_leg", (LEG, LEG, under - 4), (sx * x, sy * y, 4), 3.0, 2))
            if fine:
                out.append(bar("table_glide", (LEG - 4, LEG - 4, 4), (sx * x, sy * y, 0), 1.0))
    return out + [bar("table_rail", (2 * x - LEG, 20, RAIL), (0, s * (y + 5), under - RAIL), 1.5) for s in (-1, 1)]


def build(a, arts):
    m = (pl.material("top", "#c9cac8", 0.55), pl.material("frame", "#34363a", 0.45, 0.35))
    return {"groups": {"table": table(m)}, "ground": paint(m[0]), "noao": (), "far": lambda: table(m, False)}
