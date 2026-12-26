"""What works on the PS/ValuePoint set: its lamps, the lever of the 5.25 inch drive, the flap and the eject button of the
3.5 inch drive (docs/lab/HQ-LIVE-PARTS.md). Sources: valuepoint.sources.md, "Lamps and parts that open".

The lever is a flat tongue in a notch of its own width that runs down into the slot. In the photos no diskette is in and it
stands straight out over the free slot. Pushed down it hangs across the slot and holds the diskette: that is the shut state.
"""

import geo

from machines.ibm_live import gather, lock_lamps, tag

GREEN = "#7be03a"

LAMPS = {
    "lamp_power": {"on": GREEN},
    "lamp_hd": {"on": "#ffb02a"},
    "lamp_fd0": {"on": GREEN},
    "lamp_fd1": {"on": GREEN},
    "lamp_monitor": {"on": GREEN},
    "lamp_num": {"on": GREEN},
    "lamp_caps": {"on": GREEN},
    "lamp_scroll": {"on": GREEN},
}
PARTS = {
    "lever_fd1": {"name": "Diskette drive lever", "open": {"axis": (1, 0, 0), "deg": -90, "time": 0.3}},
    "flap_fd0": {"name": "Diskette flap", "open": {"axis": (1, 0, 0), "deg": 82, "time": 0.25}},
    "button_fd0": {"press": (0, 1.8, 0)},
}
LEVER = (159.9, -1.2, 123.0)  # x in the frame of the case, y from the drive's face, z of the point it turns about
FLAP = (-19.5, 2.55, 131.4)  # the same for the flap


def controls(groups, unit, face525, face35):
    """`unit` is where the case stands on the desk, `face*` the depth of the two drive fronts in it."""
    turn = {"lever_fd1": (LEVER, face525), "flap_fd0": (FLAP, face35)}
    hinges = {n: (unit[0] + p[0], unit[1] + y + p[1], unit[2] + p[2]) for n, (p, y) in turn.items()}
    return gather(groups, LAMPS | PARTS, hinges)


def lever(m, y):
    """Drawn as it stands open in the photos, then turned down."""
    x, dy, z = LEVER
    side = [
        (y + 1.2, 122.4),
        (y + 1.2, 127.3),
        (y - 13.6, 127.3),
        (y - 14.0, 126.8),
        (y - 14.0, 123.4),
        (y - 13.0, 122.2),
    ]
    out = [geo.prism("lever", side, "x", x - 11, x + 11, m["beige"], 0.5, 2),
           geo.cylinder("leverhub", 2.0, x - 9.8, x + 9.8, "x", m["beige"], (y + dy, z), 12)]  # fmt: skip
    for ob in out:
        geo.move(ob, rot=(90, 0, 0), about=(x, y + dy, z))
    return tag("lever_fd1", *out)


def notch(m, ob, y):
    """The lever's notch in the drive front, open to the slot below it, with what the lever hangs on."""
    x = LEVER[0]
    pts = [
        (x - 11.6, 118.6),
        (x + 11.6, 118.6),
        (x + 11.6, 127.6),
        (x + 10.8, 128.4),
        (x - 10.8, 128.4),
        (x - 11.6, 127.6),
    ]
    geo.cut(ob, [geo.prism("s", pts, "y", y - 1, y + 3.4, None)], m["void"])
    return [geo.box("leverrest", (18, 1.9, 3.0), (x, y + 2.6, 121.5), m["void"], 0)]


def mouth(m, r, y0, y1, name="mouth"):
    """Dark way in behind a slot: a sleeve from y0 to y1, closed at its end. `r` = (x0, x1, z0, z1) inside."""
    a, b, c, d = r
    ob = geo.box(name, (b - a + 0.8, y1 - y0, d - c + 0.8), ((a + b) / 2, (y0 + y1) / 2, c - 0.4), m["void"], 0)
    geo.cut(ob, [geo.box("s", (b - a, y1 - y0, d - c), ((a + b) / 2, (y0 + y1) / 2 - 0.4, c), None, 0)], m["void"])
    return ob


__all__ = ["controls", "lever", "lock_lamps", "mouth", "notch", "tag"]
