"""What works on the PERQ 1A: the neon lamp on the mains plate, and on the 8-inch diskette drive the door, the push bar that
opens it and the In Use lamp in the middle of that bar (docs/lab/HQ-LIVE-PARTS.md). Sources: sources.md, "Lamps and parts
that open". The monitor and the keyboard have no lamps.

The door is the handle on the end of the cartridge guide, which hangs on an axle deep in the drive: pressed down it covers the
slot and latches, the push bar lets it spring up in front of the fixed face plate. Frame of perq_case.drive: x from the middle,
front -y, and `v` measured down from the upper edge of the bezel.
"""

import geo

from machines.shared.ibm_live import gather, tag

LAMPS = {
    "lamp_mains": {"on": "#ff6a26"},
    "lamp_fd0": {"on": "#ff2a18"},
}
PARTS = {
    "door_fd0": {"name": "Diskette door", "open": {"axis": (-1, 0, 0), "deg": 6.65, "time": 0.2}},
    "button_fd0": {"press": (0, 2.0, 0), "works": "door_fd0"},
}
TOP = 58.5  # upper edge of the bezel
AXLE = (0.0, 250.0, TOP - 37.0)  # of the cartridge guide; level with the middle of the door's way
RISE = 29.0  # how much lower than open the shut door stands
BAR = (50.0, 12.4, 87.8)  # push bar: width, height, v of its foot


def controls(groups, drive):
    """`drive` is where the drive's own frame stands on the desk."""
    return gather(groups, LAMPS | PARTS, {"door_fd0": tuple(a + b for a, b in zip(drive, AXLE, strict=True))})


def box(name, x0, x1, y0, y1, v0, v1, mat, r=0.0):
    return geo.box(name, (x1 - x0, y1 - y0, v1 - v0), ((x0 + x1) / 2, (y0 + y1) / 2, TOP - v1), mat, r, 1)


def door(m, w):
    """The handle, shut: a grooved plate with the ledge one presses down, two lugs behind it that run in the face plate."""
    k, d = m["drive"], RISE
    x0, x1 = -w / 2 + 3.0, w / 2 - 1.0
    skin = [
        (2.0, 8.2),
        (0.6, 9.0),
        (0.2, 26.0),
        (-1.4, 27.4),
        (-15.4, 28.2),
        (-16.6, 29.4),
        (-16.6, 34.8),
        (-15.4, 36.0),
        (2.2, 36.2),
    ]
    out = [geo.prism("ddoor", [(y, TOP - v - d) for y, v in skin], "x", x0, x1, k, 0.6, 1)]
    out.append(box("dgroove", x0 + 3.5, x1 - 2.5, 0.1, 0.6, 16.7 + d, 17.7 + d, m["void"]))
    for s in (-1, 1):
        out.append(box("dlug", *sorted((s * 97.9, s * 100.9)), 1.8, 14, 16.4 + d, 26.4 + d, k))
    return tag("door_fd0", *out)


def face(m, w):
    """Fixed plate above the slot with the two notches in which the lugs run; edges of the cartridge guide in the slot."""
    k = m["drive"]
    plate = box("dface", -w / 2 + 6.2, w / 2 - 6.2, 5.0, 9.0, 6.0, 39.0, k)
    geo.cut(plate, [box("s", *sorted((s * 97.2, s * 101.7)), 0, 20, 15.4, 41.0, None) for s in (-1, 1)], m["void"])
    out = [plate, box("dfaceback", -w / 2 + 6.2, w / 2 - 6.2, 20.0, 21.0, 6.0, 39.0, m["void"])]
    for s in (-1, 1):
        out.append(box("dguide", *sorted((s * 26.0, s * 96.0)), 16, 42, 51.4, 53.2, k))
    return out


def bar(m, low):
    """Push bar in its slot in the lower plate `low`, the red window of the lamp in its middle."""
    w, h, foot = BAR
    geo.cut(low, [box("s", -w / 2 - 5, w / 2 + 5, -5, 8.0, foot - h - 0.6, foot + 0.6, None)], m["void"])
    push = tag("button_fd0", box("dbutton", -w / 2, w / 2, -3.6, 7.0, foot - h, foot, m["socket"], 0.9))
    lens = tag("lamp_fd0", geo.cylinder("dlens", 2.4, -3.8, -1.4, "y", m["lensred"], (0, TOP - foot + h / 2), 14, 0.4))
    return push + lens
