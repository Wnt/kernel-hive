"""Inner parts of the Apple IIe that the photographs show in detail: cover clips, keyboard plates, flat cables.
Case frame of apple2e_case.py. Sources: apple2e.sources.md, "Inside".
"""

import math

import geo
from machines import apple2e_boards as pcb
from machines import apple2e_layout as lay
from machines import apple2e_rear as rear

SKIN = 441.5  # inner face of the rear panel
FRONT_FEET = ((-160.5, 82), (150, 82))
UPRIGHT = (60.0, 61.5)  # middle heights of the two drive cables on their way to opening 7


def outline(x, z0, z1, w, r, n=5):
    """Upright bar seen from the front, its lower end rounded with corners of radius r."""
    pts = [(x + w / 2, z1), (x - w / 2, z1)]
    for cx, a0 in ((x - w / 2 + r, 180), (x + w / 2 - r, 270)):
        pts += [
            (cx + r * math.cos(math.radians(a0 + 90 * i / n)), z0 + r + r * math.sin(math.radians(a0 + 90 * i / n)))
            for i in range(n + 1)
        ]
    return pts


def clips(m):
    """Black plastic behind the covers: a long trough behind a tall one, a block with a tongue behind a short one."""
    out = []
    for n, (x0, x1, z0, z1) in rear.COVERS.items():
        x, a, b = (x0 + x1) / 2, z0 + rear.DZ, min(z1 + rear.DZ, 81.6)
        if n == 12:  # the wide one above the power supply lies on its side
            trough = geo.prism("clip", geo.rrect(x1 - x0 - 8, 9.5, 3, 3, x, (a + b) / 2), "y", 435.6, SKIN, m["black"])
            out.append(trough)
        elif b - a > 34:
            ob = geo.prism("clip", outline(x, a + 1.5, b, 11.4, 3.2), "y", 434.8, SKIN, m["black"])
            geo.cut(ob, [geo.prism("s", outline(x, a + 4.0, b + 3, 8.2, 2.2), "y", 430, 438.4, None)], m["dark"])
            out.append(ob)
        else:
            lo, hi = a + 1.0, a + 1.0 + 0.62 * (b - a)
            block = [(x - 5.4, lo), (x + 5.4, lo), (x + 8.2, lo + 5), (x + 8.2, hi - 5), (x + 5.6, hi), (x - 5.6, hi),
                     (x - 8.2, hi - 5), (x - 8.2, lo + 5)]  # fmt: skip
            out.append(geo.prism("clip", block, "y", 438.0, SKIN, m["black"]))
            z = a + 8.6  # lower end of the tongue
            out.append(geo.prism("clip", outline(x, z, b, 9.0, 1.0, 2), "y", 436.4, 438.2, m["dark"]))
    return out


def foot_squares(m):
    """Square pressed up from the plate over each front foot, with the hole of the foot in it."""
    out = []
    for x, y in FRONT_FEET:
        for w, z0, z1 in ((25.0, 3.8, 4.9), (17.0, 4.8, 5.4)):
            low, high = geo.rrect(w, w, 1.6, 2, x, y), geo.rrect(w - 2, w - 2, 1.2, 2, x, y)
            out.append(geo.loft("pressed", [geo.xy(low, z0), geo.xy(high, z1)], m["alu"]))
        out.append(geo.prism("foothole", geo.rrect(8.4, 8.4, 0.4, 1, x, y), "z", 5.3, 5.46, m["black"]))
    return out


def ear(m, x_in, x_out, studs, z):
    """Steel plate at one end of the keyboard: two tabs with an open notch for a screw each, a step between them.
    Flat frame of the keys; studs: (x, y) of the two screws there."""
    s = 1 if x_out > x_in else -1
    (sx, ya), (_, yb) = sorted(studs, key=lambda p: p[1])
    y0, y1, r = -98.6, 0.5, 2.4

    def notch(y):
        arc = [(sx + s * r * math.cos(a), y + r * math.sin(a)) for a in (math.radians(270 - 30 * i) for i in range(7))]
        return [(x_out, y - r), *arc, (x_out, y + r)]

    pts = [(x_in, y0), (x_out, y0), *notch(ya), (x_out, ya + 11), (x_out - s * 11, ya + 11), (x_out - s * 11, yb - 11), (x_out, yb - 11), *notch(yb), (x_out, y1), (x_in, y1)]  # fmt: skip
    return geo.prism("ear", pts if s > 0 else pts[::-1], "z", z, z + 1.1, m["alu"])


# --- cables ------------------------------------------------------------------------------------


def drive_strip(xf, y, z, plane, middle, back, end):
    """One drive cable, full width everywhere: out of its plug, round a bend, one flat fold, along to the rear, round behind the
    card and into opening 7. Returns two lists of rows (plain edge, red edge, normal) that meet in the fold."""
    s, hw, r = (1 if middle > z else -1), 12.7, 3.4
    turn = [math.radians(15 * i) for i in range(7)]
    x = xf + plane
    first = [((xf - 1.5, y + hw, z), (xf - 1.5, y - hw, z), (0, 0, -s))]
    for a in turn:
        px, pz = x - r + r * math.sin(a), z + s * r * (1 - math.cos(a))
        first.append(((px, y + hw, pz), (px, y - hw, pz), (math.sin(a), 0, -s * math.cos(a))))
    far, near = middle + s * hw, middle - s * hw
    first.append(((x, y + hw, far), (x, y - hw, near), (1, 0, 0)))
    x += 0.95
    second = [
        ((x, y + hw, far), (x, y - hw, near), (1, 0, 0)),
        ((x, y + hw + 0.4, far), (x, y + hw + 0.4, near), (1, 0, 0)),
    ]
    R = 4.5
    for a in turn:
        px, py = x - R + R * math.cos(a), back - R + R * math.sin(a)
        second.append(((px, py, far), (px, py, near), (math.cos(a), math.sin(a), 0)))
    for a in turn:
        px, py = end + R - R * math.sin(a), back + R - R * math.cos(a)
        second.append(((px, py, far), (px, py, near), (math.sin(a), math.cos(a), 0)))
    second.append(((end, 438.2, far), (end, 438.2, near), (1, 0, 0)))
    return first, second


def drive_leads(m, arts):
    k = pcb.Kit(arts)
    for i, b in enumerate(q for q in lay.disk_card().bits if q[0] == "drive"):
        x, y, z = pcb.at_card("disk", b[1], b[2], 9.0)
        k.at(x + 4, y, z - 4.2).box(8.0, 27, 8.4, "conngrey", floor=True)
        k.at()
        for rows in drive_strip(x + 8, y, z, (4.6, 8.6)[i], UPRIGHT[i], (430.0, 433.0)[i], (14.4, 17.8)[i]):
            k.strip(rows, "ribbon")
    return [k.make("bits_drives", m["inside"])]


def mouse_lead(m, arts):
    k = pcb.Kit(arts)
    x, y, z = pcb.at_card("mouse", *next(b[1:3] for b in lay.mouse_card().bits if b[0] == "plug10"), 2.6)
    k.at(x + 4.2, y, z - 6.6).box(8.4, 5.4, 13.2, "chip", floor=True)
    cx, cz = 39.9, 29.7
    k.at(cx, 437.6, cz - 15).box(9.0, 6.0, 30, "ivory", floor=True)
    pts = [(cx + 2.2, 435.5, 33), (cx + 6, 432.4, 34), (cx + 12.5, 427.5, 34.5), (57.6, 414, 35), (58, 395, 35), (58, 350, 35), (58, 332, 37),
           (57.5, 318, 47), (56.5, 308, z - 1), (54, 301, z), (x + 8.4, y + 1, z)]  # fmt: skip
    k.at().cable(pts, 12.7, [(0, 0, 1)] * len(pts), "ribbon10")
    k.at(58, 372, 27.3).box(9.0, 30, 15.5, "sleeve", taper=0.8, floor=True)  # ferrite in black sleeving
    return [k.make("bits_mouselead", m["inside"])]
