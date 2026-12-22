"""VAX-11/780 cabinets from behind: rear doors, exhaust plenum, 869D power controller, I/O connector panels, power
cords. Parts are drawn as seen from behind: x to the right there, y = 0 the rear edge of the end panels and growing
into the cabinet, z up from the floor. `turned` puts them into the cabinet's frame. Sources: vax780_racks.sources.md."""

import geo
from machines import vax780_case as vc
from machines.vax780_case import pan, rod, slab
from parts import mark

FACE = 9.0  # doors and plenum lie this much inside the end panels' rear edges
PLENUM0, PLENUM1, DOOR0, DOOR1 = 234.0, 602.0, 607.0, 1500.0
PANEL_Y, PANEL_Z = 44.0, 164.5  # face and middle height of the 5.25 in row under the plenum


def turned(parts, w):
    for p in parts:
        geo.move(p, (w, vc.DEPTH, 0), (0, 0, 180))
    return parts


def door(m, arts, x0, x1, bands, hinge, lock_x=None, z0=DOOR0):
    """Charcoal rear door; bands = [(lowest slot edge, rows, columns)]; hinge = 'l' or 'r' as seen from behind."""
    mid = (x0 + x1) / 2
    rows, out = [], []
    for z, k, n in bands:
        xs = vc.columns(mid, n)
        rows += [(z + 59 * i, z + 59 * i + 51.5, xs) for i in range(k)]
        out += vc.window(m, arts, xs[0] - 9, xs[-1] + 9, z - 7, z + 59 * k - 0.5, FACE + 5)
    out += vc.geo_shift([pan("reardoor", x0, x1, z0, DOOR1, rows, m["char"], wall=0)], FACE)
    hx = x0 + 6 if hinge == "l" else x1 - 6
    for h in (DOOR1 - 170, z0 + 138):
        out.append(slab("hinge", hx - 5, hx + 5, FACE + 24, FACE + 34, h - 30, h + 30, m["zinc"], 0.6, 1))
    if lock_x:
        out += vc.lock(m, arts, lock_x, 930, FACE)
        out.append(slab("bolt", lock_x - 14, lock_x + 14, FACE + 2, FACE + 24, 880, 980, m["steel"], 1, 1))
    return out


def plenum(m, x0, x1, n, pitch, height, gap):
    """Exhaust plenum: a slotted box hung on two brackets."""
    xs = vc.columns((x0 + x1) / 2 - 2, n, pitch)
    rows, z = [], (PLENUM0 + PLENUM1 - 4 * height - 3 * gap) / 2
    for _ in range(4):
        rows.append((z, z + height, xs))
        z += height + gap
    out = vc.geo_shift([pan("plenum", x0, x1, PLENUM0, PLENUM1, rows, m["char"], depth=33, r=4, wall=0, arc=2)], FACE)
    c = (x0 + x1) / 2  # the hook over its upper edge
    out += [slab("hook", c - 55, c + 55, FACE - 1.5, FACE + 30, PLENUM1, PLENUM1 + 1.5, m["char"]),
            slab("hook", c - 55, c + 55, FACE - 1.5, FACE, PLENUM1 - 26, PLENUM1, m["char"])]  # fmt: skip
    for x in (x0 + 26, x1 - 26):
        out.append(slab("hanger", x - 20, x + 20, FACE + 4, FACE + 32, PLENUM1 - 1, PLENUM1 + 1.5, m["zinc"]))
    return out


def screws(m, xs, y):
    out = []
    for x in xs:
        for z in (PANEL_Z - 47, PANEL_Z + 47):
            out.append(rod("screw", 5, y - 3, y, x, z, m["steel"], 10))
    return out


def notched(m, x0, x1, mat):
    """19-inch panel with open screw notches at its ends."""
    z0, z1, y = PANEL_Z - 66.5, PANEL_Z + 66.5, PANEL_Y
    p = [(x0, z0), (x1, z0)]
    for z in (PANEL_Z - 47, PANEL_Z + 47):
        p += [(x1, z - 3.5), (x1 - 13, z - 3.5), (x1 - 13, z + 3.5), (x1, z + 3.5)]
    p += [(x1, z1), (x0, z1)]
    for z in (PANEL_Z + 47, PANEL_Z - 47):
        p += [(x0, z + 3.5), (x0 + 13, z + 3.5), (x0 + 13, z - 3.5), (x0, z - 3.5)]
    return geo.prism("panel19", p, "y", y, y + 2, m[mat])


def io_panel(m, x0, x1, holes, filled=()):
    """Connector panel with its tall openings; `filled` ones carry a ribbon-cable connector."""
    mat = "steel"
    plate = notched(m, x0, x1, mat)
    y = PANEL_Y
    cutters = [slab("c", x - w / 2, x + w / 2, y - 5, y + 8, PANEL_Z - 32 - d, PANEL_Z + 44, None) for x, w, d in holes]
    geo.cut(plate, cutters)
    out = [plate, *screws(m, (x0 + 8, x1 - 8), y)]
    out.append(slab("fill_io", x0 + 20, x1 - 20, y + 6.5, y + 7.5, PANEL_Z - 60, PANEL_Z + 60, m["void"]))
    for i in filled:
        x, w, d = holes[i]
        out.append(slab("conn", x - w / 2 + 2, x + w / 2 - 2, y - 16, y + 6, PANEL_Z - 30 - d, PANEL_Z + 42, m["ink"], 1, 1))
        for sx in (-1, 1):
            out.append(slab("connkey", x + sx * (w / 2 - 5) - 1.5, x + sx * (w / 2 - 5) + 1.5, y - 17.2, y - 15, PANEL_Z - 24, PANEL_Z + 36, m["steel"], 0.3, 1))
    return out


def power869(m, arts, cx):
    """869D: 482.6 x 133 mm. Knob, 3 fuses, 3 lamps, 9 branch breakers, main breaker, box over the input terminals."""
    s, k, y, z = m["steel"], m["ink"], PANEL_Y, PANEL_Z
    out = [notched(m, cx - 241.3, cx + 241.3, "steel"), *screws(m, (cx - 233, cx + 233), y)]
    out.append(mark(m, arts, "p869", 133, (cx, y - 0.15, z)))

    def at(px, pz):
        return cx + (px - 1439) * 0.776, z - (pz - 858) * 0.858

    x, h = at(1337, 838)
    out += [rod("knob", 9.5, y - 13, y, x, h, k, 24, 1.2), geo.move(slab("pointer", x - 2.4, x + 2.4, y - 16, y - 12, h - 9, h + 9, k, 0.6, 1), rot=(0, 0, 0))]
    for px in (1380, 1405, 1430):
        x, h = at(px, 808)
        out.append(rod("fuse", 9.3, y - 11, y, x, h, k, 16, 1.4))
    for px in (1455, 1480, 1505):
        x, h = at(px, 803)
        out += [rod("lampring", 7, y - 3, y, x, h, s, 14, 0.8), rod("neon", 4.8, y - 11, y - 2, x, h, m["amber"], 12, 1.8)]
    for i in range(9):
        x, h = at(1204 + 23.6 * i, 886)
        out += [rod("breaker", 8.2, y - 2, y, x, h, k, 14), slab("toggle", x - 3, x + 3, y - 9, y - 1, h, h + 7, m["white"], 0.8, 1)]
        for d in (-16.3, 26.6):
            out.append(rod("tinyscrew", 2.6, y - 1.4, y, x, h + d * -1, s, 8))
    x, h = at(1466, 868)
    out.append(slab("cb1", x - 36, x + 36, y - 6, y, h - 22, h + 22, k, 1, 1))
    for i in range(4):
        q = x - 25.5 + 17 * i
        out.append(slab("cb1lever", q - 5, q + 5, y - 19, y - 5, h - 1, h + 13, k, 1, 1))
    out.append(slab("cb1tie", x - 32, x + 32, y - 21, y - 17, h + 6, h + 11, m["white"], 0.6, 1))
    bx = cx + 126
    out.append(slab("inputbox", bx - 62, bx + 62, y - 34, y, z - 64, z + 57, s, 1.2, 1))
    for sx in (-52, 52):
        out.append(rod("screw", 4, y - 36, y - 34, bx + sx, z - 40, s, 10))
    out.append(geo.cylinder("gland", 17, z - 82, z - 64, "z", s, (bx + 12, y - 17), 8, 1))
    return out, (bx + 12, y - 17, z - 80)


def plug(m, at, d):
    """Twist-lock plug lying on the floor, its blades toward d (unit vector in plan)."""
    x, y, z = at
    prof = [(9, 0), (10, 10), (15, 22), (21, 30), (24, 34), (24, 62), (26, 64), (26, 76), (24, 78)]
    n, dx, dy = 24, *d
    loops = []
    import math

    for r, t in prof:
        ring = []
        for i in range(n):
            a = math.tau * i / n
            ring.append(geo.Vector((x + dx * t - dy * r * math.cos(a), y + dy * t + dx * r * math.cos(a), z + r * math.sin(a))))
        loops.append(ring)
    out = [geo.loft("plug", loops, m["cordblack"])]
    for i in range(5):  # four curved blades on a circle and the neutral in the middle
        a = math.tau * i / 4 + 0.6
        r = 0 if i == 4 else 14
        q, h = r * math.cos(a), r * math.sin(a)
        c = (x + dx * 86 - dy * q, y + dy * 86 + dx * q, z + h)
        b = geo.box("blade", (2.0 if abs(dy) > 0.5 else 18, 18 if abs(dy) > 0.5 else 2.0, 6.5), (c[0], c[1], c[2] - 3.2), m["yellow"], 0)
        out.append(b)
    return out


def cord(m, pts, rad, mat):
    return geo.tube("cord", pts, rad, m[mat], 14, 4)
