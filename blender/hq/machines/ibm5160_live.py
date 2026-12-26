"""What works on the IBM PC/XT set: the In-Use lights of both drives, the Power-On indicator of the 5153 and the load lever
of the diskette drive (docs/lab/HQ-LIVE-PARTS.md). Sources: ibm5160.sources.md, "Lamps and parts that open".

The load lever is the door in the middle of the slot. It hangs on a brass rod on the arm that clamps the diskette: one hooks
a finger under its lip and lifts, the lip swings out and up through a right angle while the arm rises, and the lever ends up
lying in the top of its opening. The keyboard (83 keys) has no lamps and the system unit no power lamp.

The drawing code marks the objects of a control with `mark`; `controls` gathers the marks when everything stands in its place.
What only shows behind the raised lever is named fill_<what>: near.glb keeps it, while the case and the opened machine, which
has the whole drive, leave it out.
"""

import math

import geo
from commodore import plate

X0, X1, XM = 54.4, 92.6, 73.5  # sides of the lever and the middle of its opening, in the frame of the drive front
ROD = (6.0, 60.0)  # y, z of the rod with the lever down
RISE = (0.0, 2.0, 4.0)  # the arm carries it this much back and up
TURN = 85.0
ROOM = (4.0, 145.0, 14.0, 66.0, 20.0, 84.0)  # hollow behind the front: x, y, z

LAMPS = {
    "lamp_fd0": {"on": "#ff2a18"},
    "lamp_hd": {"on": "#ff2a18"},
    "lamp_monitor": {"on": "#86ee05"},
}
PARTS = {
    "lever_fd0": {"name": "Diskette load lever", "open": {"axis": (-1, 0, 0), "deg": TURN, "move": RISE, "time": 0.3}},
}


def mark(name, *obs):
    """These objects are (part of) the control `name`."""
    for ob in obs:
        ob["control"] = name
    return list(obs)


def controls(groups, hinges):
    """The kit's "controls" from the marked objects of {group: objects}; `hinges` {name: point}, the others get the middle
    of their own objects."""
    found = {}
    for group, obs in groups.items():
        for ob in obs:
            if name := ob.pop("control", None):
                found.setdefault(name, (group, []))[1].append(ob)
    out = {}
    for name, about in (LAMPS | PARTS).items():
        group, obs = found[name]
        co = [v.co for o in obs for v in o.data.vertices]
        middle = tuple((min(c[i] for c in co) + max(c[i] for c in co)) / 2 for i in range(3))
        out[name] = {"of": group, "parts": obs, "at": hinges.get(name, middle), **about}
    return out


def dome(name, r, x, z, y, mat, deep=2.0, n=12):
    """Round lamp that looks to the front, its tip at y: 58 triangles."""
    rings = ((r * 0.7, y), (r, y + 0.3 * r), (r, y + deep))
    turn = [2 * math.pi * i / n for i in range(n)]
    loops = [geo.xz([(x + q * math.cos(t), z + q * math.sin(t)) for t in turn], d) for q, d in rings]
    ob = geo.loft(name, loops, mat, True, False)
    if ob.data.polygons[-1].normal.y > 0:  # an open skin may come out inside out
        ob.data.flip_normals()
    geo.shade(ob, math.radians(60))
    return ob


def lever(m, arts):
    """A hollow plate with a lip along its foot, cheeks at the sides, the rod between them and Tandon's label inside the lip."""
    k = m["drive"]
    skin = [
        (5.2, 76.3),
        (2.5, 76.3),
        (1.6, 75.6),
        (-3.6, 55.6),
        (-4.6, 54.2),
        (-4.6, 42.4),
        (-3.4, 42),
        (0.4, 42),
        (0.4, 47),
        (5.2, 58),
    ]
    ob = geo.prism("lever", skin, "x", X0, X1, k, 0.5, 2)
    hollow = [(-1.9, 44.8), (12, 44.8), (12, 80), (6.0, 80), (-1.0, 54.8), (-1.9, 53.4)]
    geo.cut(ob, [geo.prism("s", hollow, "x", X0 + 3, X1 - 3, None)], k)
    y, z = ROD
    ear = [(y + 3.2 * math.cos(math.pi * i / 6), z + 3.2 * math.sin(math.pi * i / 6)) for i in range(-4, 5)]
    ear += [(1.8, z + 4.6), (0.6, z - 5.6)]
    out = [ob]
    for a, b in ((X0 + 0.3, X0 + 2.9), (X1 - 2.9, X1 - 0.3)):
        out.append(geo.prism("levear", ear, "x", a, b, k))
    lug = [(y + 3.1 * math.cos(math.pi * (i + 0.5) / 4), z + 3.1 * math.sin(math.pi * (i + 0.5) / 4)) for i in range(8)]
    for a in (XM - 13, XM + 13):  # the arm's two lugs, which travel with the rod
        out.append(geo.prism("levlug", lug, "x", a - 3, a + 3, m["dark"]))
    out.append(geo.cylinder("levrod", 1.3, X0 + 1, X1 - 1, "x", m["gold"], ROD, 10))
    out.append(plate(m, arts, "tpi", 30, 7.6, (XM, -1.85, 49.1), (1, 0, 0), (0, 0, -1)))
    return mark("lever_fd0", *out)


def room(m):
    """Dark hollow behind the front, with what one sees under the raised lever: the end of the clamp arm with its two screws,
    the feet of its frame, and the ledges that a diskette slides on."""
    x0, x1, y0, y1, z0, z1 = ROOM
    xm, w, d = (x0 + x1) / 2, x1 - x0, y1 - y0
    box = geo.box("fill_room", (w + 3, d + 1.5, z1 - z0 + 3), (xm, (y0 + y1 + 1.5) / 2, z0 - 1.5), m["void"], 0)
    geo.cut(box, [geo.box("s", (w, d + 6, z1 - z0), (xm, (y0 + y1) / 2 - 3, z0), None, 0)], m["void"])
    y, z = ROD[0] + RISE[1], ROD[1] + RISE[2]
    arm = [(-10.5, 11.5), (10.5, 11.5), (10.5, 25), (22, 40), (22, y1), (-22, y1), (-22, 40), (-10.5, 25)]
    out = [box, geo.prism("fill_arm", [(XM + a, b) for a, b in arm], "z", z - 5.4, z - 3.4, m["cast"], 0.5, 1)]
    out.append(geo.box("fill_armbar", (32, 5, 3.0), (XM, y + 6.2, z - 3.4), m["dark"], 0.5, 1))
    for s in (-1, 1):
        out.append(geo.cylinder("fill_screw", 1.7, z - 6.2, z - 5.3, "z", m["steel"], (XM + s * 6.3, 16.5), 10))
        out.append(geo.box("fill_leg", (4.5, 6, 12), (XM + s * 17.6, 19, z - 14), m["dark"], 0))
        out.append(geo.box("fill_ledge", (9, d - 1, 1.4), (xm + s * (w / 2 - 4.5), (y0 + y1) / 2, 44.6), m["dark"], 0))
    return out


def recess(fill, x, y, z):
    """Make place for the room in a solid stand-in; x, y, z is where the drive front stands in its frame."""
    x0, x1, y0, y1, z0, z1 = ROOM
    size = (x1 - x0 + 4, y1 - y0 + 40, z1 - z0 + 4)
    geo.cut(
        fill,
        [geo.box("s", size, (x + (x0 + x1) / 2, y + (y0 + y1) / 2 - 18, z + z0 - 2), None, 0)],
        fill.data.materials[0],
    )
    return fill
