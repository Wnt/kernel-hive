"""Front of the IBM PS/2 Model 80: the front panel with its recess and slots, the switch unit, the fronts of the two diskette
drives and the plain fronts. Machine frame of ps2m80_layout.py."""

import commodore as cbm
import geo

from machines import ps2m80_layout as lay
from machines.ibm_live import tag
from machines.ps2m80_layout import (
    BEZEL,
    FLOOR,
    HOOD,
    INNER,
    LEFT,
    RECESS,
    RIGHT,
    SPLIT,
    SWITCH,
    H,
    W,
    block,
    lean,
    slope,
)

GAP = 0.45  # dark joint round every clip-in front


def unit(name, x0, x1, tops, mat, back=15.5):
    """A front that slopes outwards to a hood, falls back under it and goes on upright."""
    top, hood, foot = tops
    top, foot = top - GAP, foot + GAP
    pts = [
        (FLOOR, top),
        (HOOD, hood + 0.8),
        (HOOD + 0.6, hood),
        (FLOOR + 0.3, hood - 0.6),
        (FLOOR + 0.3, foot),
        (back, foot),
        (back, top),
    ]
    return geo.prism(name, pts, "x", x0, x1, mat, 0.5, 1)


def on_slope(tops, x, t, off=0.07):
    """A point on the sloping face, t below its top edge, and the way up along it."""
    top, hood, _ = tops
    y, up = slope(t, top, hood), geo.Vector((0, FLOOR - HOOD, top - hood)).normalized()
    out = geo.Vector((0, -up.z, up.y))
    return geo.Vector((x, y, top - t)) + out * off, up


def sign(m, arts, name, h, tops, x, t):
    at, up = on_slope(tops, x, t)
    rect, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, at, (1, 0, 0), up, m["decal"], rect)


def lens(name, tops, x, t, w, h, mat, sink=0.5):
    """Lamp lens a little below the slope, and the cutter of its window."""
    at, _ = on_slope(tops, x, t, -sink)
    a = lean(tops[0], tops[1])
    ob = geo.move(geo.box("lens", (w, 2.0, h), (0, 1.0, -h / 2), mat, 0.15, 1), at, (-a, 0, 0))
    hole = geo.move(geo.box("s", (w + 0.7, 8, h + 0.7), (0, 0, -(h + 0.7) / 2), None, 0), at, (-a, 0, 0))
    return tag(name, ob), hole


def panel(m, arts):
    """The front panel: 22 mm deep moulding, hollow, with the recess that holds the fronts and two rows of slots."""
    k = m["pearl"]
    ob = geo.box("panel", (W, BEZEL + 6, H), (W / 2, (BEZEL + 6) / 2, 0), k, 2.6, 3)
    geo.cut(ob, [block("s", (-9, W + 9), (BEZEL, 60), (-9, H + 9), None)], k)
    geo.cut(ob, [block("s", (3, W - 3), (2.6, 40), (3, 158), None)], m["shell"])
    geo.cut(ob, [block("s", (3, W - 3), (FLOOR + 2.4, 40), (157.9, H - 3), None)], m["shell"])
    (a, b, z0, z1), (c, d, z2, z3) = RECESS, INNER
    k0 = 6 / FLOOR
    f = [
        (a - (c - a) * k0, z0 - (z2 - z0) * k0),
        (b + (b - d) * k0, z0 - (z2 - z0) * k0),
        (b + (b - d) * k0, z1 + (z1 - z3) * k0),
        (a - (c - a) * k0, z1 + (z1 - z3) * k0),
    ]
    pocket = geo.loft("s", [geo.xz(f, -6), geo.xz([(c, z2), (d, z2), (d, z3), (c, z3)], FLOOR)], None)
    geo.cut(ob, [pocket], k)
    holes = [(LEFT, SPLIT[0], SWITCH[2], SWITCH[0]), (SPLIT[1], RIGHT, SWITCH[2], SWITCH[0])]
    holes += [(LEFT, RIGHT, u[2], u[0]) for u in lay.DRIVES]
    for x0, x1, zb, zt in holes:
        geo.cut(ob, [block("s", (x0 - GAP, x1 + GAP), (5, 40), (zb + 0.12, zt - 0.12), None)], m["seam"])
    for x0, x1 in ((22.4, 125.6), (127.0, 141.4)):
        geo.cut(ob, [block("s", (x0 - 0.4, x1 + 0.4), (5, 40), (202.9, 362.8), None)], m["seam"])
    rows = [s for r in lay.FRONT_ROWS for s in lay.slotted(r, 21.3, 21, "y", -9, 9, 6.07, 3.3)]
    geo.cut(ob, rows, k)
    out = [ob]
    # the two plain fronts of the large bay
    out.append(block("blank", (22.4, 125.6), (FLOOR - 0.2, FLOOR + 3), (203.3, 362.4), k, 0.5))
    out.append(block("blank", (127.0, 141.4), (FLOOR - 0.2, FLOOR + 3), (203.3, 362.4), k, 0.5))
    # the oval badge on the sill
    q = (184.0 - z0) / (z2 - z0)
    up = geo.Vector((0, FLOOR, z2 - z0)).normalized()
    n = geo.Vector((0, -up.z, up.y))
    at = geo.Vector((50.5, FLOOR * q, 184.0))
    for r, w, h, off, mat in ((0, 35.3, 25.9, 0.35, "tindark"), (1, 34, 24.6, 0.9, None)):
        if mat:
            loops = [
                [at + n * o + geo.Vector((1, 0, 0)) * x + up * y for x, y in geo.rrect(w, h, 12.0, 6)]
                for o in (-0.3, 0.85)
            ]
            out.append(geo.loft("badge", loops, m[mat], False, False))
        else:
            out.append(cbm.rounded(m, arts, "m8_badge", w + 0.5, h + 0.5, 12.0, at + n * off, (1, 0, 0), up))
    return out


def drive_front(m, arts, i):
    """Sloping front of one diskette drive with its slot, notch and lamp window: (parts of the panel, lens)."""
    u, k = lay.DRIVES[i], m["pearl"]
    top = u[0]
    ob = unit("fdfront", LEFT, RIGHT, u, k)
    lamp, hole = lens(f"lamp_fd{i}", u, 37.6, 14.2, 5.0, 2.7, m["ledfd"], 0.9)
    geo.cut(ob, [hole], k)
    a, b = 64.2, 100.8
    # hollow for the fingers: straight back above, a chute below
    notch = [(-3, top - 12.4), (12.6, top - 12.4), (12.6, top - 25.6), (HOOD + 1.2, top - 33.8), (-3, top - 34.8)]
    geo.cut(ob, [geo.prism("s", notch, "x", a, b, None)], k)
    geo.cut(ob, [block("s", (33.8, 130.0), (-3, 30), (top - 24.2, top - 20.4), None)], k)
    geo.cut(ob, [block("s", (a + 0.8, b), (9, 30), (top - 25.4, top - 17.0), None)], k)
    geo.cut(ob, [block("s", (33.8, 130.0), (9.6, 30), (top - 28.3, top - 17.2), None)], m["void"])
    geo.cut(ob, [geo.prism("s", geo.rrect(28.2, 30, 1.4, 2, 116.1, top - 29.0 - 15), "y", -3, FLOOR + 0.3, None)], k)
    geo.cut(ob, [block("s", (107.6, 124.4), (5, 30), (top - 42.6, top - 30.2), None)], m["void"])
    return [ob], lamp


def eject(m, arts, i):
    """The blue button, a part of the drive that stands through its front."""
    top = lay.DRIVES[i][0]
    z = top - 41.6
    ob = geo.prism(
        "eject",
        [(3.4, z + 0.6), (2.4, z + 9.2), (3.2, z + 9.9), (36, z + 9.9), (36, z)],
        "x",
        109.3,
        122.7,
        m["blue"],
        0.6,
        1,
    )
    up = geo.Vector((0, -1.0, 8.6)).normalized()
    rect, asp = arts["m8_144"]
    print_ = geo.decal(
        "d_144",
        3.2 * asp,
        3.2,
        geo.Vector((114.8, 2.82, z + 5.2)) + geo.Vector((0, -0.06, 0)),
        (1, 0, 0),
        up,
        m["decal"],
        rect,
    )
    return tag(f"button_fd{i}", ob, print_)


def slot_room(m, i):
    """What the slot shows of the drive, for the closed machine: a dark room with the metal of the diskette carrier in it."""
    top = lay.DRIVES[i][0]
    y0, y1, z0, z1 = 15.6, 62.0, top - 44.0, top - 11.0
    out = [
        block("fill_slot", (31, 133), (y0 + 0.2, y1), (z1, z1 + 1), m["void"]), block("fill_slot", (31, 133), (y0 + 0.2, y1), (z0 - 1, z0), m["void"]),
        block("fill_slot", (30, 31), (y0 + 0.2, y1), (z0 - 1, z1 + 1), m["void"]), block("fill_slot", (133, 134), (y0 + 0.2, y1), (z0 - 1, z1 + 1), m["void"]),
        block("fill_slot", (30, 134), (y1, y1 + 1), (z0 - 1, z1 + 1), m["void"]),
    ]  # fmt: skip
    out.append(block("fill_guide", (36, 105), (27, 60), (top - 20.2, top - 19.4), m["tindark"]))
    out.append(block("fill_guide", (31, 133), (y0 + 0.2, 60), (top - 29.4, top - 28.4), m["dark"]))
    return out


def plain_front(m, arts):
    """Front beside the switch, with the window for the type label in its lower part."""
    u, k = SWITCH, m["pearl"]
    ob = unit("plain", SPLIT[1], RIGHT, u, k)
    z0, z1 = 502.0, 514.6
    geo.cut(ob, [block("s", (96.4, 131.0), (5, 13.6), (z0, z1), None)], k)
    geo.cut(ob, [block("s", (98.2, 129.6), (5, 30), (z0 + 1.0, z1 - 1.0), None)], k)
    return [ob]


def type_window(m, arts):
    """The label itself sits on the case behind the front."""
    label = cbm.plate(m, arts, "m8_front", 33, 11, (113.9, 14.9, 508.3))
    return [label, block("labelseat", (97.2, 130.6), (15.0, 16.0), (502.6, 514.0), m["shell"])]


def switch_unit(m, arts):
    """The square block with both lamps and the red switch: (parts that stay, lamps, the switch). It belongs to the power supply."""
    u, k = SWITCH, m["pearl"]
    top = u[0]
    ob = unit("switchunit", LEFT + 0.6, SPLIT[0], u, k)
    green, h1 = lens("lamp_power", u, 38.6, 8.4, 4.6, 1.7, m["ledgreen"], 0.6)
    amber, h2 = lens("lamp_hd", u, 38.4, 23.9, 4.6, 1.7, m["ledamber"], 0.6)
    geo.cut(ob, [h1, h2], k)
    # the way of the paddle: a shaft that is open below, its back wall upright
    geo.cut(
        ob,
        [
            geo.prism(
                "s",
                [(-3, top - 3.8), (9.6, top - 3.8), (15.0, top - 13.2), (15.0, top - 34.7), (-3, top - 34.7)],
                "x",
                52.0,
                69.2,
                None,
            )
        ],
        k,
    )
    out = [ob, block("shaft", (51.0, 70.2), (15.0, 17.0), (top - 41, top - 3), m["shell"])]
    for name, h, x, t in (
        ("m8_bulb", 10.4, 46.6, 11.6),
        ("m8_disk", 7.8, 46.2, 25.4),
        ("m8_on", 6.4, 75.4, 10.2),
        ("m8_off", 6.6, 75.2, 25.0),
    ):
        out.append(sign(m, arts, name, h, u, x, t))
    return out, green + amber, paddle(m)


PIVOT = (60.9, 14.0, 528.0)  # axis of the red switch
SWING = 17.0  # from on to off


def paddle(m):
    """The red switch in the position ON, as on the running machine: its plate slopes out and down past the lower edge of the block."""
    top = SWITCH[0]
    pts = [
        (14.5, top - 21.0),
        (12.6, top - 21.2),
        (0.6, top - 32.6),
        (-0.4, top - 34.9),
        (1.4, top - 36.0),
        (14.2, top - 25.6),
    ]
    ob = geo.prism("paddle", pts, "x", 53.2, 68.4, m["red"], 0.5, 1)
    neck = geo.prism(
        "paddle",
        [(14.6, top - 13.4), (13.6, top - 14.2), (12.8, top - 21.3), (14.6, top - 21.3)],
        "x",
        53.2,
        68.4,
        m["reddeep"],
    )
    return tag("lever_power", ob, neck)
