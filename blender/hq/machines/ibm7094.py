"""IBM 7094 Data Processing System (1962): the 7151 Console Control Unit, Model 2. Stands on the floor in front of the frames and the tape units,
which are the companions cpu_ibm7094 (7606 Multiplexor and 7110 Instruction Processing Unit) and tape_ibm7094 (three 729 tape units).

Origin on the floor under the middle of the console, front -Y, millimetres. Measures: ibm7094_layout.py and ibm7094.sources.md. The lamps and
the door that work: ibm7094_live.py. Without panels to click: what comes off is in the openable version, ibm7094_open.py.
"""

import openable
import pipeline as pl
from machines import ibm7094_art as pic
from machines import ibm7094_case as case
from machines import ibm7094_ce as ce
from machines import ibm7094_inside_art as inside_art
from machines import ibm7094_kit as kit
from machines import ibm7094_layout as lay
from machines import ibm7094_live as live
from machines import ibm7094_panel as panel
from machines import paint


def art(a):
    return pic.artwork(a)


def open_art(a):
    return inside_art.inside(a)


def materials(a):
    m = kit.flats(pic.FLAT)
    m["cream"] = pl.material("cream_paint", pic.FLAT["cream"][0], 0.5, normal=0.3, grain=a)
    m["print"] = kit.print_material(a, "ibm7094")
    m["legend"] = pl.material("ibm7094_legend", "#ffffff", 0.6, tex=f"{a}/ibm7094_legend.png", blend=True)
    m["ground"] = pl.material("ibm7094_ground", pic.FLAT["dark"][0], 0.6)
    return m


def pieces(a, arts):
    m = materials(a)
    p = m["print"]
    obs = case.ends(m) + case.hood(m, arts, p) + case.plate(m, arts, p) + case.desks(m, arts, p)
    obs += case.table(m, arts, p) + case.covers(m, arts, p) + case.frame(m, arts, p)
    d = panel.Desk(arts, m)
    panel.upright(d)
    panel.topbox(d)
    panel.sign(d)
    panel.desktop(d)
    ce.engineer(d)
    ce.door(d)
    return kit.swatch(obs + d.out, arts, m), m


def build(a, arts):
    obs, m = pieces(a, arts)
    groups = {"console": obs}
    return {
        "groups": groups, "controls": kit.gather(groups, live.about), "ground": paint(m["ground"]), "far": lambda: far(m), "far_size": 2048,
        "ao_size": {"console": (2048, 2048)}, "under": 60,
    }  # fmt: skip


def far(m):
    """Table, desk, hood, index display, sign, end panels, covers."""
    import geo

    kit.dull("ibm7094_print")
    W, c = lay.W, m["ground"]
    b = lambda *q: kit.box("f", *q, c)  # noqa: E731
    y, z = lay.JOINT
    fy, fz = lay.FOOT
    out = [b(-W, W, lay.FRONT, y, z - 25, z)]
    up = lay.UP
    top = (fy + up[1] * (lay.RISE - 12), fz + up[2] * (lay.RISE - 12))
    out.append(
        geo.prism(
            "f",
            [
                (y, z),
                (y, z - 118),
                (lay.REAR - 6, z - 118),
                (lay.REAR - 6, lay.TOP),
                (fy + 65, lay.TOP),
                (fy + 65, lay.TOP - 14),
                top,
                (fy, fz),
            ],
            "x",
            -W,
            W,
            c,
        )
    )
    out.append(geo.prism("f", [(lay.FRONT + 14, z - 26), (y, z - 26), (y, z - 118)], "x", -W, W, c))
    prof = [(y, 0), (lay.REAR, 0), (lay.REAR, 796), (fy, 796), (y, 754)]
    for s in (-1, 1):
        l, r = sorted((s * W, s * (W + lay.SLAB)))
        out.append(geo.prism("f", prof, "x", l, r, c))
    out.append(b(-W, W, -62, lay.REAR, lay.BOTTOM, z - 118))
    x0, x1 = (x - lay.C for x in lay.BOX["x"])
    q = lay.BOX
    out.append(b(x0, x1, q["y"] - 2, q["y"] + q["d"], lay.TOP, q["z"] + q["h"]))
    out.append(b(772 - lay.C, 1260 - lay.C, 256, 262, lay.TOP, lay.TOP + 46))
    out.append(b(520, 712, -470, -345, z, z + 58))
    for x0, x1, s0, s1 in (lay.ROCK, lay.KEYS, lay.SENSE):
        k = lay.BACK
        p = [
            (y + k[1] * (lay.DESK - s) - k[2] * h, z + k[2] * (lay.DESK - s) + k[1] * h)
            for s, h in ((s1, -2), (s1, 7), (s0, 7), (s0, -2))
        ]
        out.append(geo.prism("f", p, "x", x0 - lay.C, x1 - lay.C, c))
    return out


def open_kit(a, arts):
    from machines import ibm7094_open

    return ibm7094_open.kit(a, arts, openable.closed(build(a, arts), "console"))
