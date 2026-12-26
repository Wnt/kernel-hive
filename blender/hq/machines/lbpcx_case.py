"""Covers and lower case of the Canon LBP-CX, each moulding an object of its own, hollow, with its real openings (parts catalogue, figures 100 and 110).

How they come off (service manual, chapter 4): right door swings down on its lower edge; rear panel to the rear, 4 screws; top cover up, 4 screws;
right and left panels sideways; front panel forward, 4 screws.
"""

import math

import bits
import geo
import ports
from machines import lbpcx_layout as lay

T = 2.5  # wall


def ring(z, hx, y0, y1, r, seg=4):
    return geo.xy(geo.rrect(2 * hx, y1 - y0, r, seg, 0, (y0 + y1) / 2), z)


def slope(u, out=0.0):
    """Point of the band with the lamps: `u` up along it, `out` towards the visitor: (y, z)."""
    a = math.radians(lay.SLOPE)
    return lay.BAND[0] + u * math.sin(a) - out * math.cos(a), lay.BAND[1] + u * math.cos(a) + out * math.sin(a)


def on_slope(ob, x, u, out=0.0):
    """Move an object built round the origin, front -Y, onto the band."""
    y, z = slope(u, out)
    return geo.move(ob, (x, y, z), (-lay.SLOPE, 0, 0))


def top(m, arts):
    """Top cover: raised lid, step, sloping band with the lamp strip and the plate, skirt down to the seam."""
    b1 = lay.B - 2.8
    outer = [
        (lay.SEAM + 0.4, 236.9, lay.F + 0.4, 6), (lay.SEAM + 1, 237.4, lay.F, 6.5), (251.8, 236.2, -200.4, 6.5), (254.0, 235.5, -199.2, 6), (lay.LEDGE, 233.6, -196.8, 5),
        (lay.LEDGE, 230.6, -142.6, 5), (256.4, 229.9, -141.0, 5), (285.0, 226.8, -129.6, 5), (288.2, 225.6, -127.4, 5), (289.6, 223.6, -125.2, 5), (lay.TOP, 220.8, -122.4, 5),
    ]  # fmt: skip
    inner = [
        (287.4, 221, -123, 4),
        (283, 224, -127, 4),
        (252.6, 228, -139, 4),
        (252.4, 232, -194, 4),
        (249, 233.4, -196.6, 4),
        (lay.SEAM + 0.4, 234.6, lay.F + 2.9, 4),
    ]
    loops = [ring(z, hx, y0, b1 - T, r) for z, hx, y0, r in inner]
    loops += [ring(z, hx, y0, b1 - max(0.0, z - 286) * 0.9, r) for z, hx, y0, r in outer]
    ob = geo.loft("top", loops, m["case"])
    x0, w, h, u = lay.STRIP
    cuts = [on_slope(geo.box("c", (w + 0.8, 24, h + 0.8), (0, 0, -(h + 0.8) / 2), None, 1.0, 2), x0 + w / 2, u)]
    bx, bw, bh, bu = lay.BADGE
    cuts.append(on_slope(geo.box("c", (bw + 0.6, 24, bh + 0.6), (0, 0, -(bh + 0.6) / 2), None, 1.2, 2), bx, bu))
    xs, vw, y, p, n = lay.VENTS
    geo.cut(ob, cuts)
    geo.cut(
        ob,
        [geo.box("c", (vw, 2.0, 12), (x + vw / 2, y + i * p, 248), None, 0) for x in xs for i in range(n)],
        m["dark"],
    )
    k = bits.Kit(arts["flat"])
    for sy, sz in lay.LIDSCREWS:
        x = -237.0  # just above the seam, where the skirt starts to lean
        k.at(x + 0.1, sy, sz, 0, -90).tube([(4.2, 0.3), (3.6, 0.5)], "louvre", "z", 16)
        k.tube([(2.7, 0.3), (2.7, 0.9), (1.9, 1.3)], "zinc", "z", 14)
    out = [ob, k.make("top_screws", m["sheet"])]
    plate = on_slope(geo.box("badge", (bw, 2, bh), (0, 1, -bh / 2), m["case"], 0.6, 2), bx, bu, -1.2)
    y, z = slope(u, -1.8)
    a = math.radians(lay.SLOPE)
    rect = arts["strip"][0]
    face = geo.decal("strip", w, h, (x0 + w / 2, y, z), (1, 0, 0), (0, math.sin(a), math.cos(a)), m["sheet"], rect)
    back = on_slope(
        geo.box("strip_back", (w + 6, 1.5, h + 6), (0, 0.85, -(h + 6) / 2), m["dark"], 0), x0 + w / 2, u, -1.8
    )
    return [*out, plate, face, back]


def lamps(m):
    """{name: (lens, place, lit colour)}: three windows over their symbols, two round ones at the servicemen's heads."""
    x0, _, _, u = lay.STRIP
    out = {}
    for name, x, up, kind, lit in lay.LAMPS:
        if kind == "bar":
            ob = geo.box(name, (6.6, 0.9, 2.9), (0, 0, -1.45), m["lens"], 0.35, 1)
        else:
            ob = geo.cylinder(name, 1.15, -0.45, 0.45, "y", m["lens2"], (0, 0), 14, 0.3)
        out[name] = (on_slope(ob, x0 + x, u + up, -1.65), (x0 + x, *slope(u + up, -1.65)), lit)
    return out


def front(m):
    """Front panel, round both corners, drawn in at its lower lip."""

    def loop(z, s, r=7.0):
        o = geo.rrect(2 * lay.HX, 120, r, 4, 0, lay.F + 60)
        arc = [p for p in o if p[1] < lay.F + r + 0.01]
        left, right = (
            sorted((p for p in arc if p[0] < 0), key=lambda p: -p[1]),
            sorted((p for p in arc if p[0] > 0), key=lambda p: p[1]),
        )
        run = [(-lay.HX, lay.WRAP - 0.3), *left, *right, (lay.HX, lay.WRAP - 0.3)]
        inn = [(x * (lay.HX - T) / lay.HX, y + (T if y < lay.WRAP - 1 else 0)) for x, y in run]
        return geo.xy([(x, max(y + s, y if y > lay.WRAP - 1 else -999)) for x, y in [*run, *inn[::-1]]], z)

    rows = [
        (lay.LIP, 11),
        (lay.LIP + 0.9, 7.4),
        (124.5, 3.6),
        (128.5, 1.2),
        (133, 0),
        (lay.SEAM - 1.2, 0),
        (lay.SEAM - 0.5, 0.6),
    ]
    return [geo.loft("front", [loop(z, s) for z, s in rows], m["case"])]


def outline(y0, y1):
    """Side panel (y, z) between two depths; the rear one slopes in below."""
    if y1 < lay.B - 1:
        return [(y0, lay.SIDE), (y1, lay.SIDE), (y1, lay.SEAM - 0.5), (y0, lay.SEAM - 0.5)]
    return [
        (y0, lay.SIDE),
        (lay.REARLOW, lay.SIDE),
        (lay.REARLOW, lay.REAR),
        (y1, lay.CUT),
        (y1, lay.SEAM - 0.5),
        (y0, lay.SEAM - 0.5),
    ]


def left(m, arts):
    x = -lay.HX
    ob = geo.prism("left", outline(lay.WRAP + 0.3, lay.B - 0.2), "x", x, x + T, m["case"], 0.7, 2)
    a, b, z0, z1, cols, rows = lay.GRILLE
    w, p = (b - a) / cols, (z1 - z0) / (rows - 0.5)
    cuts = [
        geo.box("c", (12, w - 2.4, p * 0.52), (x, a + w * (i + 0.5), z0 + p * j), None, 0)
        for i in range(cols)
        for j in range(rows)
    ]
    geo.cut(ob, cuts, m["dark"])
    geo.cut(
        ob,
        [geo.cylinder("c", r + 0.6, x - 6, x + 8, "x", None, (y, z), 24) for y, z, r in (lay.DIAL, lay.TEST)],
        m["dark"],
    )
    out = [ob]
    y, z, r = lay.DIAL
    knob = geo.cylinder("dial", r, x + 0.3, x + 7, "x", m["case"], (y, z), 28, 0.5)
    geo.cut(knob, [geo.box("c", (3, 3.2, 1.6 * r), (x + 0.3, y, z - 0.8 * r), None, 0)], m["dark"])
    out += [knob, geo.cylinder("test", lay.TEST[2], x + 1.6, x + 7, "x", m["case"], lay.TEST[:2], 24, 0.5)]
    # four faces: the far bake takes the paint behind the middle of each, and behind the middle of the whole is the dark slot
    out.append(
        geo.wrap_decal("dial_scale", lambda u, v: (x - 0.08, y - 40 * u, z + 40 * v), m["decal"], arts["dial"][0], 2, 2)
    )
    k = bits.Kit(arts["flat"])
    for sy, sz in lay.SCREWS:
        k.at(x - 0.02, sy, sz, 0, -90).tube([(4.2, 0), (3.6, 0.1)], "louvre", "z", 16)
        k.at(x - 0.1, sy, sz, 0, -90).tube([(2.7, 0), (2.7, 0.5), (1.9, 0.9)], "zinc", "z", 14)
    out.append(k.make("left_screws", m["sheet"]))
    return out


def cup(name, x, yc, zc, w, h, deep, m, r=1.5):
    """Recess in the right side: lined, open to +X."""
    ob = geo.box(name, (deep, w + 5, h + 5), (x - deep / 2, yc, zc - h / 2 - 2.5), m, 1, 2)
    geo.cut(ob, [geo.box("c", (2 * deep - 4, w, h), (x, yc, zc - h / 2), None, r, 2)])
    return ob


def right(m):
    x = lay.HX
    y, z, w, h = lay.RELEASE
    a = geo.prism("right_front", outline(lay.WRAP + 0.3, lay.DOOR[0] - 0.4), "x", x - T, x, m["case"], 0.7, 2)
    geo.cut(a, [geo.box("c", (20, w, h), (x, y, z - h / 2), None, 2, 2)])
    b = geo.prism("right_rear", outline(lay.DOOR[1] + 0.4, lay.B - 0.2), "x", x - T, x, m["case"], 0.7, 2)
    rail = geo.box(
        "right_rail",
        (3, lay.DOOR[1] - lay.DOOR[0] + 20, 4),
        (x - 5, sum(lay.DOOR[:2]) / 2, lay.SEAM - 5),
        m["case"],
        0.4,
        1,
    )
    lever = geo.box("release", (8, 30, 24), (x - 12, y - 3, z - 25), m["dark"], 2, 2)
    return [a, b, rail, cup("release_cup", x - 1.2, y, z, w, h, 18, m["dark"]), lever]


def door(m):
    """Right door with its latch; its back is seen when it hangs open."""
    x = lay.HX
    y0, y1, z0, z1 = lay.DOOR
    y, z, w, h = lay.LATCH
    ob = geo.box("door", (T, y1 - y0, z1 - z0), (x - T / 2, (y0 + y1) / 2, z0), m["case"], 0.8, 2)
    geo.cut(ob, [geo.box("c", (20, w, h), (x, y, z - h / 2), None, 1.5, 2)])
    out = [ob, cup("door_latch", x - 0.8, y, z, w, h, 5, m["dark"])]
    for a, b, c, d in (
        (y0 + 3, y1 - 3, z0 + 3, z0 + 5),
        (y0 + 3, y1 - 3, z1 - 8, z1 - 6),
        (y0 + 3, y0 + 5, z0 + 5, z1 - 8),
        (y1 - 5, y1 - 3, z0 + 5, z1 - 8),
    ):
        out.append(geo.box("door_rim", (3, b - a, d - c), (x - T - 1.4, (a + b) / 2, c), m["case"], 0.4, 1))
    return out


def rear(m, arts):
    """Rear panel: slats right across, the lower part drawn in."""
    y = lay.B - 2.4
    pts = [
        (-234, lay.CUT),
        (234, lay.CUT),
        (234, lay.LEDGE - 2),
        (225, lay.LEDGE),
        (225, 284.6),
        (-225, 284.6),
        (-225, lay.LEDGE),
        (-234, lay.LEDGE - 2),
    ]
    up = geo.prism("rear", pts, "y", y, y + 2.2, m["case"], 0.5, 1)
    c = [
        (-234, lay.REARLOW - 0.4, lay.REAR),
        (234, lay.REARLOW - 0.4, lay.REAR),
        (234, y + 2.2, lay.CUT - 0.2),
        (-234, y + 2.2, lay.CUT - 0.2),
    ]
    low = geo.hull("rear_low", [(a, b - 1.8, z + 1.4) for a, b, z in c], c, m["case"], 0.4, 1)
    k = bits.Kit(arts["flat"])
    k.at(0, y + 2.25, 0)
    for z0, n, hw in ((lay.CUT + 5, 17, 226), (lay.LEDGE + 3.5, 5, 218)):
        k.box(2 * hw, 0.2, 5 * n - 2.5, "groove", z=z0)  # shallow grooves in the moulding, not slots
        for i in range(n):
            k.box(2 * hw, 2.4, 2.4, "case", z=z0 + 5 * i, y=0.1)
    for x in (-150, 0, 150):
        k.box(3, 2.4, 82, "case", x=x, y=0.1, z=lay.CUT + 5)
    for x, z in lay.REARSCREWS:
        k.at(x, y + 2.3, z, rx=-90).tube([(7.0, 0), (7.0, 2.6), (6.6, 2.9), (4.2, 2.9)], "case", "z", 18)
        k.tube([(4.2, 2.92), (3.6, 2.94)], "louvre", "z", 16)
        k.tube([(2.9, 2.9), (2.9, 3.3), (2.0, 3.6)], "zinc", "z", 14)
    x0, x1 = lay.MANUAL[0] - 4, lay.MANUAL[1] + 4
    foot = [
        geo.box(
            "rear_foot",
            (b - a, 2.2, lay.REAR - lay.SIDE + 0.3),
            ((a + b) / 2, lay.REARLOW - 1.7, lay.SIDE + 2),
            m["case"],
            0.4,
            1,
        )
        for a, b in ((-234, x0), (x1, 234))
    ]
    return [up, low, *foot, k.make("rear_slats", m["sheet"], 20)]


def pedestal(m, arts):
    """Lower case: hollow, mouth of the cassette, switch, recess of the connector, slots on the right, feet."""

    def loop(z, g, r):
        return ring(z, lay.PX - g, lay.PF + g, lay.PB - g, r, 3)

    ob = geo.loft("pedestal", [loop(8, 5, 4), loop(20, 2.6, 4.5), loop(lay.PT - 0.5, 2.5, 4.5), loop(lay.PT - 0.5, 0, 7), loop(20, 1.6, 7), loop(17, 2.6, 7), loop(4.6, 15, 7), loop(3.6, 16.5, 6)],
                  m["case"])  # fmt: skip
    x0, x1, z0 = lay.MOUTH
    s, zs = lay.STEP
    geo.cut(ob, [geo.prism("c", [(x0, z0), (x1, z0), (x1, zs), (s, zs), (s, 130), (x0, 130)], "y", -200, -172, None)])
    sx, sz, sw, sh = lay.SWITCH
    a, b, c, d = lay.IO
    cuts = [
        geo.box("c", (sw, 20, sh), (sx, lay.PF, sz - sh / 2), None, 1, 2),
        geo.box("c", (20, b - a, d - c), (-lay.PX, (a + b) / 2, c), None, 0),
    ]
    y0, y1, zz, t = lay.SLATS
    cuts += [geo.box("c", (20, y1 - y0, t), (-lay.PX, (y0 + y1) / 2, z - t / 2), None, 0) for z in zz]
    cuts.append(geo.box("c", (lay.MANUAL[1] - lay.MANUAL[0] + 4, 20, 40), (lay.MID, lay.PB, 100), None, 0))
    geo.cut(ob, cuts)
    y0, n, w, pitch, k, q, z0, z1 = lay.RIBS
    geo.cut(
        ob,
        [
            geo.box("c", (12, 2.0, z1 - z0), (lay.PX, y0 + i * pitch + j * q + 2, z0), None, 0)
            for i in range(n)
            for j in range(k)
        ],
        m["dark"],
    )
    out = [ob]
    for x in (-150, 150):
        out += [geo.cylinder("foot", 11, 0, 5, "z", m["dark"], (x, y), 20, 0.8) for y in (-140, 118)]
    # rocker switch in its bezel
    out.append(
        geo.box("switch_bezel", (sw - 0.6, 8, sh - 0.6), (sx, lay.PF + 5.5, sz - sh / 2 + 0.3), m["dark"], 0.8, 2)
    )
    rock = geo.prism(
        "switch",
        [
            (lay.PF - 1.6, sz + 8.5),
            (lay.PF + 1.0, sz),
            (lay.PF - 0.2, sz - 8.5),
            (lay.PF + 6, sz - 8.5),
            (lay.PF + 6, sz + 8.5),
        ],
        "x",
        sx - 8,
        sx + 8,
        m["dark"],
        0.5,
        2,
    )
    g = bits.Kit(arts["flat"])
    g.at(sx, lay.PF - 0.55, sz + 4.6, 0, 0, 0).box(0.9, 0.2, 5, "mark", z=-2.0, y=-0.5)
    return [*out, rock, g.make("switch_mark", m["sheet"])]


def turn_left(obs, y, z):
    """Objects made facing +Y round x = 0, z = 0 now face -X at depth y."""
    return [geo.move(o, (0, y, z), (0, 0, 90)) for o in obs]


def interface(m, arts):
    """Recess on the left side with the 37-way socket on its steel plate, and the hole for the ground screw."""
    a, b, c, d = lay.IO
    y, z = lay.DSUB
    x = -lay.PX + 20  # face of the plate
    size = (55.3, 8.3, 63.5)
    plate = geo.box("io_plate", (1.2, b - a + 4, d - c - 2), (x + 0.6, (a + b) / 2, c + 0.5), m["steel"], 0.3, 1)
    flange = geo.box("io_flange", (69.3, 1.0, 12.5), (0, 0.2, -6.25), m["steel"], 0.4, 1)
    parts = turn_left([flange, *ports.dsub(m, arts, 37, 0, 0, 0.7, "db37", size=size)], y, z)
    parts = [geo.move(o, (x, 0, 0)) for o in parts]
    k = bits.Kit(arts["flat"])
    k.at(x - 0.1, 100, 97, 0, -90).tube([(6.5, 0), (6.4, 0.1)], "black", "z", 20)
    k.at(x - 0.1, 100, 83, 0, -90).screw(2.6)
    w = 1.6
    for yy, zz, dy, dz in (((a + b) / 2, c - w, b - a + 2 * w, w), (a - w / 2, c, w, d - c), (b + w / 2, c, w, d - c)):
        k.at(-lay.PX + 11.6, yy, zz).box(17.6, dy, dz, "case", floor=True)
    return [plate, *parts, k.make("io_walls", m["sheet"])]
