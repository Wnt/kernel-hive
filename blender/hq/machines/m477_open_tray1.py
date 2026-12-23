"""Tray 1 of the M477fdw, behind its front door: a paper table with two guides and a leaf that folds out.

Drawn as the closed door holds it: upright, its paper side to the rear. With the door down that side looks up.
For tray 1 only the door turns down, and `front_door_inner` stays upright in the opening. For the cartridges both turn.
From one frame of the open tray (V/case/ohisyottolokero-auki); sizes and hidden joints: m477.sources.md, "Inside".
"""

import geo
from machines.m477_case import block

CX = -14.0  # middle of the paper path, as the feed roller
INNER = {"liner", "rib", "labelfield", "d_label"}
FLOOR, TOP = -230.5, -223.0  # underside and paper side of the table
LEAF = (0.0, -222.0, 236.0)  # hinge line of the leaf, along x; it turns 180 degrees
GUIDE = 108.6  # guides at letter width, from the middle


def split(door):
    """The door's objects as (door, inner panel): the panel is hollow to the front, without ribs in the hollow."""
    inner = [o for o in door if o.name.split(".")[0] in INNER]
    for o in inner:
        if o.name.split(".")[0] == "rib":
            geo.cut(o, [block(-300, 300, -240, -211.4, 60, 250)])
    return [o for o in door if o not in inner], inner


def roller(m):
    """What shows of the feed roller under the inner panel, and the cover below the power button."""
    arc = [(-214.7, 76.5), (-217.0, 78), (-218.2, 81), (-218.6, 85), (-218.2, 89), (-217.0, 92), (-214.7, 93.5)]
    out = [geo.prism("feedroller", arc, "x", CX - 11, CX + 11, m["black"])]
    for s in (-1, 1):
        out.append(geo.prism("feedroller", arc, "x", CX + s * 12.5 - 1.5, CX + s * 12.5 + 1.5, m["blue"]))
        out.append(block(CX + s * 18 - 3, CX + s * 18 + 3, -217.5, -214.6, 75.6, 95, m["white"], 0.6, "feedmount", 1))
    out.append(block(138.4, 172.6, -221.4, -213, 74, 188.4, m["white"], 1.0, "sidecover", 2))
    return out


def table(m):
    """Table with its skirt, side arms and the recesses the guides run in."""
    x0, x1 = CX - 138, CX + 138
    ob = block(x0, x1, FLOOR, TOP, 72, 154, m["white"], 0.8, "table", 2)
    slots = [block(min(CX + s * 17, CX + s * 128), max(CX + s * 17, CX + s * 128), TOP - 1.0, TOP + 2, 96, 122) for s in (-1, 1)]
    holes = [block(CX + x - 1.6, CX + x + 1.6, TOP - 2.5, TOP + 2, z - 2.4, z + 2.4) for x in (-3.4, 3.4) for z in (105, 113)]
    geo.cut(ob, slots + holes)
    out = [ob]
    for s in (-1, 1):  # slot the foot of a guide runs in
        a, b = sorted((CX + s * 30, CX + s * 126))
        out.append(block(a, b, TOP - 1.05, TOP - 0.9, 119.0, 120.2, m["grey"], 0, "slot"))
    for x in (CX - 143, CX + 143):  # arms along both sides, thicker at the outer joint
        out.append(block(x - 4, x + 4, FLOOR, TOP + 1.5, 77, 212, m["white"], 1.2, "tablearm", 2))
        out.append(block(x - 4, x + 4, FLOOR, TOP + 4, 212, 230, m["white"], 1.6, "tablearm", 2))
    out.append(block(x0, x1, FLOOR, TOP - 0.6, 237.0, 239.4, m["white"], 0.5, "skirt", 1))
    return out


def guide(m, s):
    """One paper guide, with the foot that slides in the recess."""
    x = CX + s * GUIDE
    foot = sorted((x, x - s * 25))
    return [
        block(foot[0], foot[1], TOP - 0.9, TOP - 0.1, 98, 118, m["plate"], 0, "guidefoot"),
        block(min(x, x + s * 1.8), max(x, x + s * 1.8), TOP - 0.9, TOP + 7.4, 82, 130, m["plate"], 0.5, "guide", 1),
    ]


def leaf(m):
    """The leaf: wavy front edge and four grip lines."""
    x0, x1 = CX - 137, CX + 137
    wave = [(x0, 233), (x0 + 26, 235.4), (x0 + 60, 234), (x0 + 100, 231.6), (x1 - 100, 231.6), (x1 - 60, 234), (x1 - 26, 235.4), (x1, 233)]
    ob = geo.prism("leaf", [*wave[::-1], (x0, 156), (x1, 156)], "y", TOP - 2.6, TOP + 0.4, m["white"], 0.5, 1)
    lines = [block(CX - 29, CX + 29, TOP + 0.3, TOP + 0.8, z - 0.5, z + 0.5, m["white"], 0, "gripline") for z in (217, 220.4, 223.8, 227.2)]
    return [ob, *lines]


def parts(m):
    return {"tray1": table(m), "tray1_guide_left": guide(m, -1), "tray1_guide_right": guide(m, 1), "tray1_leaf": leaf(m), "front_door_inner": roller(m)}
