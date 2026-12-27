"""What lights and opens on the Amiga 3000 desk set: the lamps, the eject buttons, and the control door in the
right flank of the 1950 display with what it hides. docs/lab/HQ-LIVE-PARTS.md; sources: a3000.sources.md.

The disk slots are open, without a flap: a photo with no disk in shows the mechanism behind the slot.
"""

import math

import geo
from commodore_live import named
from parts import mark

try:
    from mathutils import Vector
except ImportError:
    Vector = None

HALF, BEND, TURN = 185.0, 113.5, 24.1  # flank of the collar: half width, where it draws in, by how many degrees
DOOR = (84.9, 131.0, 205.5, 287.7)  # y and z of the control door
FLOOR = 160.0  # x of the panel behind it
PIN = 131.3
GREEN = "#46f07a"


def flank(y):
    return HALF - max(0.0, y - BEND) * 15 / 33.5


def leaf(name, field, r, d0, d1, mat):
    """Plate that follows the flank and its bend, from d0 to d1 inside it, with round corners."""
    y0, y1, z0, z1 = field
    pts = [(flank(y) - d0, y) for y in (y0, BEND, y1)] + [(flank(y) - d1, y) for y in (y1, BEND, y0)]
    ob = geo.prism(name, pts, "z", z0, z1, mat)
    cy, cz, w, h = (y0 + y1) / 2, (z0 + z1) / 2, y1 - y0, z1 - z0

    def lp(more, x):
        return [Vector((x, y, z)) for y, z in geo.rrect(w + more, h + more, r, 3, cy, cz)]

    geo.cut(ob, [geo.loft("s", [lp(30, 150), lp(30, 200), lp(0, 200), lp(0, 150)], None, closed=True)], mat)
    return ob


def opening(ob, k):
    """The seat of the door in the flank and the bay behind it."""
    y0, y1, z0, z1 = DOOR
    geo.cut(ob, [leaf("s", (y0 - 0.9, y1 + 0.8, z0 - 0.9, z1 + 0.9), 3.9, -6.0, 2.7, None)], k)
    geo.cut(ob, [geo.prism("s", geo.rrect(39.6, 76.6, 2.0, 2, 109.3, 247.2), "x", FLOOR, 200, None)], k)


def display_door(m, arts):
    """The door, shut, with its catch, two hinge clips and the words on its inner side."""
    k = m["mon"]
    door = leaf("cdoor", DOOR, 3.5, 0.0, 2.2, k)
    geo.cut(door, [geo.box("s", (2.6, 9.2, 11.8), (HALF, 88.9, 241), None, 0)], m["groove"])
    inner = leaf("cdoor", (DOOR[0] + 6.0, DOOR[1] - 4.4, DOOR[2] + 4.6, DOOR[3] - 4.0), 1.5, 2.0, 3.0, k)
    out = [door, inner, geo.box("cdoor", (2.4, 4.4, 10.8), (183.7, 89.0, 241.5), k, 0.6, 1)]
    for z in (266.0, 229.5):
        clip = geo.box("cdoor", (2.6, 6.4, 13.0), (0, 0, z - 6.5), m["white"], 0.5, 1)
        out.append(geo.move(clip, (flank(125.0) - 4.0, 125.0, 0), (0, 0, TURN)))
    words = mark(m, arts, "mdoor", 70.0, (HALF - 3.08, 102.6, 247.0), (0, -1, 0))
    words.name = "cdoor"
    return [*out, words]


def bay(m):
    """Behind the door: two slide switches and six black knobs."""
    out = []
    for z in (278.0, 268.2):
        out += [geo.box("bswitch", (0.3, 10.2, 5.2), (FLOOR + 0.1, 109.5, z - 2.6), m["void"], 0), geo.box("bswitch", (2.4, 3.4, 4.0), (FLOOR + 1.0, 107.2, z - 2.0), m["dark"], 0.3, 1)]
    for y in (102.8, 118.4):
        for z in (254.4, 237.9, 221.4):
            out.append(geo.prism("bhole", geo.rrect(10.4, 10.4, 5.19, 5, y, z), "x", FLOOR - 1, FLOOR + 0.08, m["void"]))
            ring = [(y + r * math.cos(math.tau * i / 28), z + r * math.sin(math.tau * i / 28)) for i in range(28) for r in (4.1 - 0.3 * (i % 2),)]
            out.append(geo.prism("bknob", ring, "x", FLOOR, FLOOR + 11.0, m["black"], 0.5, 1))
    return out


def flank_lamps(m):
    """The windows of the TEXT and TTL lamps."""
    return [geo.box(n, (0.36, 5.1, 2.3), (HALF, 92.15, z), m["lens"], 0) for n, z in (("cledtext", 306.0), ("cledttl", 295.1))]


def drive_lens(m, x, y):
    """Lens of a disk drive's lamp, in its slit in the front."""
    return geo.box("ledfd0" if x < 30 else "ledfd1", (5.5, 1.2, 1.24), (x, y, 61.42), m["lens"], 0)


CAP = (6.9 + 1.35, 1.0 + 1.35)  # middle of the lamp in the CAPS LOCK key, from the upper left corner of its top


def caps_lens(m, x0, y0, u, top, high, seat):
    """Lamp in the CAPS LOCK key, second in the row of A: `x0`, `y0` the corner of that row, `u` the key pitch."""
    tw, th = u - top[0], u - top[1]
    x, y = x0 + 1.25 * u + u / 2 - tw / 2 + CAP[0], -(y0 + u / 2) + 0.9 + th / 2 - CAP[1]
    return seat(geo.move(geo.cylinder("capslamp", 1.35, high - 1.4, high - 0.08, "z", m["caplens"], (x, y), 16), (0, 0, -2.2)))


def middle(ob):
    v = [p.co for p in ob.data.vertices]
    return sum(v, Vector()) / len(v)


def controls(cover, body, parts, keys, mon):
    """The placed parts of the set by name; `mon` is the origin of the display."""

    def lamp(of, obs, n, on):
        p = named(obs, n)
        return {"of": of, "parts": p, "at": tuple(middle(p[0])), "on": on}

    out = {
        "lamp_power": lamp("system", body, "ledpower", GREEN),
        "lamp_hd": lamp("system", body, "ledhd", "#ffb21a"),
        "lamp_fd0": lamp("system", cover, "ledfd0", GREEN),
        "lamp_fd1": lamp("system", cover, "ledfd1", GREEN),
        "lamp_monitor": lamp("monitor", parts, "mled", GREEN),
        "lamp_text": lamp("monitor", parts, "cledtext", GREEN),
        "lamp_ttl": lamp("monitor", parts, "cledttl", GREEN),
        "lamp_caps": lamp("keyboard", keys, "capslamp", GREEN),
        "door_monitor": {"of": "monitor", "parts": named(parts, "cdoor"), "at": (mon[0] + flank(PIN) + 0.4, mon[1] + PIN, mon[2] + 246.6),
                         "name": "Door over the picture controls", "open": {"axis": (0, 0, 1), "deg": 105, "time": 0.5}},
    }  # fmt: skip
    for i in (0, 1):
        p = named(body, f"eject{i}")
        out[f"button_eject_{i}"] = {"of": "system", "parts": p, "at": tuple(middle(p[0])), "name": "Eject button", "press": (0, 3.5, 0)}
    return out

