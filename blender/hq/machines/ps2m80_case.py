"""Case of the IBM PS/2 Model 80: the frame's outer shell, the removable left cover, the carrying handle and the feet.
Machine frame of ps2m80_layout.py."""

import geo
import ports

from machines import ps2m80_layout as lay
from machines.ibm_live import tag
from machines.ps2m80_layout import BEZEL, SEAM, D, H, W, block

WALL = 3.0
ROOF = 566.0  # underside of the double top that takes the handle
BAR = 146.0  # inner edge of the grip when it lies folded
ARMS = ((26.6, 34.4), (461.6, 469.4))  # depth of its two arms
HINGE = 88.0  # x of its axis
THICK = 14.0
GRIP = (229.5, 330.0)  # finger recesses at the front of both sides


def shell(m):
    """Top, right side, bottom and rear in one, open to the left and the front; painted rust red inside."""
    k = m["pearl"]
    ob = geo.box("case", (W - SEAM + 6, D - BEZEL + 6, H), ((W + SEAM - 6) / 2, (D + BEZEL - 6) / 2, 0), k, 2.2, 3)
    geo.cut(ob, [block("s", (-30, 300), (-30, BEZEL + 0.35), (-9, H + 9), None)], k)
    geo.cut(ob, [block("s", (-30, SEAM + 0.35), (-30, 600), (-9, H + 9), None)], k)
    geo.cut(ob, [block("s", (0, W - WALL), (0, D - WALL), (WALL, ROOF), None)], m["rust"])
    rows = [s for r in lay.SIDE_ROWS for s in lay.slotted(r, lay.SIDE_FROM, 64, "x", W - 9, W + 9)]
    geo.cut(ob, rows, k)
    out = [ob]
    # finger recess: a cup behind an opening in the side
    cup = block("cup", (W - 13.5, W - WALL + 0.4), (41, 66), (GRIP[0] - 2, GRIP[1] + 2), k)
    tool = [(W + 4, 43.0), (W + 4, 64.0), (W - 0.5, 64.0), (W - 11.0, 62.0), (W - 11.0, 57.0), (W - 0.5, 43.0)]
    for part in (cup, ob):
        geo.cut(part, [geo.prism("s", tool, "z", *GRIP, None)], k)
    out.append(cup)
    channel(m, ob)
    # dark lining, so that the slots of the closed machine do not show an empty case
    out.append(block("fill_dark", (W - 9, W - 8), (58, 455), (470, 556), m["void"]))
    return out


def channel(m, ob):
    """The bed of the handle in the top: a rebate along the right edge and a groove for each arm."""
    k = m["pearl"]
    z = H - THICK - 1.2
    geo.cut(ob, [block("s", (BAR - 1.4, W + 9), (ARMS[0][0] - 1.0, ARMS[1][1] + 1.0), (z, H + 9), None)], k)
    for a, b in ARMS:
        geo.cut(ob, [block("s", (HINGE - 9, BAR + 3), (a - 0.7, b + 0.7), (z + 0.03, H + 9), None)], k)


def handle(m):
    """Grip and two arms, folded flat; it turns up on the pins at the inner ends of the arms."""
    k = m["pearl"]
    z0 = H - THICK
    y0, y1 = ARMS[0][0], ARMS[1][1]
    bar = geo.prism(
        "handle",
        ports.rounded([(BAR, z0 + 0.6), (W, z0 + 0.6), (W, H - 2.2), (W - 2.2, H), (BAR, H)], 0.6, 1),
        "y",
        y0,
        y1,
        k,
    )
    out = [bar]
    for a, b in ARMS:
        arm = geo.prism(
            "handle",
            [
                (HINGE - 6.8, z0 + 4),
                (HINGE - 3, z0),
                (BAR + 1, z0 + 0.6),
                (BAR + 1, H),
                (HINGE - 4.2, H),
                (HINGE - 6.8, H - 2.6),
            ],
            "y",
            a,
            b,
            k,
            0.7,
            1,
        )
        out.append(arm)
    return tag("lever_handle", *out)


def cover(m, arts):
    """The left side: a moulded lid with four rows of slots, the lock, two coin screws and a finger recess."""
    k = m["pearl"]
    ob = geo.box("cover", (SEAM + 6, D - BEZEL + 6, H), ((SEAM + 6) / 2, (D + BEZEL - 6) / 2, 0), k, 2.2, 3)
    geo.cut(ob, [block("s", (-30, 300), (-30, BEZEL + 0.35), (-9, H + 9), None)], k)
    geo.cut(ob, [block("s", (SEAM - 0.35, 60), (-30, 600), (-9, H + 9), None)], k)
    geo.cut(ob, [block("s", (WALL, 60), (BEZEL + 3, D - WALL), (WALL, H - WALL), None)], m["shell"])
    # notch in the rear edge, for the fingers
    geo.cut(
        ob,
        [
            geo.prism(
                "s",
                [(SEAM - 7, 570.0), (SEAM + 5, 563.0), (SEAM + 5, 581.5), (SEAM - 7, 581.5)],
                "y",
                D - 9,
                D + 9,
                None,
            )
        ],
        k,
    )
    rows = [s for r in lay.SIDE_ROWS + lay.LOW_ROWS for s in lay.slotted(r, lay.SIDE_FROM, 64, "x", -9, 9)]
    geo.cut(ob, rows, k)
    cup = block("cup", (WALL - 0.4, 13.5), (41, 67), (GRIP[0] - 0.5, GRIP[1] + 6), k)
    tool = [(-4, 44.5), (-4, 65.5), (0.5, 65.5), (11.0, 63.0), (11.0, 57.0), (0.5, 44.5)]
    for part in (cup, ob):
        geo.cut(part, [geo.prism("s", tool, "z", GRIP[0] + 1.5, GRIP[1] + 4, None)], k)
    out = [ob, cup]
    for y in (93.0, 413.0):
        out += coin_screw(m, ob, y, 283.0)
    out += lock(m, arts, ob)
    for z0, z1 in ((470, 556), (24, 111)):
        out.append(block("fill_dark", (8, 9), (58, 455), (z0, z1), m["void"]))
    return out


def disc(name, r, x0, x1, y, z, mat, n=28, bev=0.0):
    return geo.prism(name, ports.circle(r, n, y, z), "x", x0, x1, mat, bev, 1)


def coin_screw(m, ob, y, z):
    """Broad plated screw with a slot for a coin, sunk in a round hole."""
    geo.cut(ob, [disc("s", 9.4, -5, 9, y, z, None)], m["seam"])
    head = disc("coinscrew", 8.8, 0.5, 5.0, y, z, m["chrome"], 28, 0.7)
    geo.cut(head, [geo.move(block("s", (-2, 2.8), (-12, 12), (-1.3, 1.3), None), (0, y, z), (28, 0, 0))], m["dark"])
    return [head]


def lock(m, arts, ob):
    """Round key lock near the top edge with the signs of an open and a shut padlock."""
    y, z = 256.0, 568.0
    geo.cut(ob, [disc("s", 9.7, -5, 1.6, y, z, None)], m["seam"])
    ring = disc("lockring", 9.3, 0.2, 3.2, y, z, m["ringlock"], 28, 0.5)
    geo.cut(ring, [disc("s", 6.2, -2, 1.4, y, z, None)], m["ringlock"])
    core = disc("lockcore", 4.6, 0.6, 3.4, y, z, m["chrome"], 20, 0.3)
    out = [ring, core, block("keyhole", (0.45, 0.62), (y - 0.8, y + 0.8), (z - 3.2, z + 3.2), m["keyhole"])]
    for name, zz in (("m8_open", 576.6), ("m8_locked", 562.4)):
        rect, asp = arts[name]
        out.append(
            geo.decal("d_" + name, 7.4 * asp, 7.4, (-0.06, y - 15.5, zz), (0, -1, 0), (0, 0, 1), m["decal"], rect)
        )
    return out


def foot(m, front, simple=False):
    """T-shaped foot turned out for use. The arm is 318 mm long and thins towards its ends; its tongue runs to the pivot."""
    k = m["pearl"]
    f = lay.FEET
    y0, y1 = (20.0, 76.5) if front else (406.0, 462.5)
    x0, x1 = W / 2 - 159, W / 2 + 159
    pts = [(x0, -f + 0.6), (x1, -f + 0.6), (x1, -f + 6.5), (W - 2, -0.2), (2, -0.2), (x0, -f + 6.5)]
    if simple:
        return [geo.prism("foot", pts, "y", y0, y1, k)]
    arm = geo.prism("foot", pts, "y", y0, y1, k, 1.4, 2)
    # the tongue points to the middle of the machine: on the front foot at the left, on the rear one at the right
    c, r = (48.0, 23.8) if front else (118.0, 23.8)
    yy = (y1 - 2, y1 + 75) if front else (y0 - 75, y0 + 2)
    s = geo.rrect(
        2 * r, yy[1] - yy[0], (1, r - 0.5, r - 0.5, 1) if front else (r - 0.5, 1, 1, r - 0.5), 6, c, sum(yy) / 2
    )
    out = [arm, geo.prism("tongue", s, "z", -f + 5, -0.2, k)]
    for x in (x0 + 22, x1 - 22, W / 2):
        out.append(geo.cylinder("pad", 7, -f, -f + 1.0, "z", m["dark"], (x, (y0 + y1) / 2), 12))
    return out
