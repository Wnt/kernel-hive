"""Units inside the Power Macintosh 9500: power supply with its fan and cables, loudspeaker, case fan.
Computer's own frame (case.py). Sizes and grades: sources.md, "Inside". The inside of the supply and its fan are the
Quadra 800's, whose supply has the same width and depth."""

import math

import geo
from machines.pm9500 import layout as lay
from machines.quadra800 import open_units as q8
from machines.ibm5160.boards import Kit
from machines.pm9500.open_frame import FAN, FANLEGS, PSU, swapped


def kit(arts):
    return Kit(arts["in"])


def supply(m, arts):
    """The Quadra's open box, 10 mm lower; the labels and the leads are this machine's."""
    a, b = q8.PSU[4], q8.PSU[5]
    f = (PSU[5] - PSU[4]) / (b - a)
    blank = {"l_supply": "l_none", "l_code": "l_none", "l_socket": "l_none"}
    arts = {"in": {"xt": {**arts["in"]["xt"], "rects": dict(arts["in"]["xt"]["rects"])}}}
    r = arts["in"]["xt"]["rects"]
    u, v = arts["in"]["xt"]["patch"]["lidgrey"]
    for n in blank:
        r[n] = [[u, v, u, v], 1]
    out = q8.supply(m, arts, [])
    clear(out[-1], lambda p: abs(p.x - PSU[0] + 0.06) < 0.01)  # its labels
    clear(out[-1], lambda p: p.z > b - 0.01 and p.x > 28 and p.y < 272)  # and its socket for a separate cable
    for o in out:
        for w in o.data.vertices:
            w.co.z = PSU[4] + (w.co.z - a) * f
        o.data.update()
    k = kit(arts)
    x0, _x1, y0, y1, _z0, z1 = PSU
    k.at(x0 - 0.12, 302, z1 - 38, -90, 0, 90).label("l_caution", 106, 64)
    k.at(x0 - 0.12, 296, z1 - 115, -90, 0, 90).label("l_ratings", 60, 78)
    for y in (y0 + 16, y1 - 20):  # sheet tongues along the upper edge
        k.at(x0 + 4, y, z1).box(8, 12, 0.9, "lidgrey", floor=True)
    return [*out, k.make("bits_psulabels", m["inside"])]


def clear(ob, hit):
    """Take away what lies where `hit` says."""
    import bmesh

    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if hit(v.co)], context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()


def supply_cover(m, arts):
    with swapped(q8, PSU=PSU, FAN=FAN):
        return q8.supply_cover(m, arts)


EXIT = (30.0, 217.0, 352.0)  # where the board's leads leave the bundle, upwards


def harness(m, arts):
    """Leads out of the front of the supply: a bundle up to the logic board, and four wires each to the CD-ROM drive and the hard disk."""
    y0, k = PSU[2], kit(arts)
    k.at(4, y0, 300, 0, 0, 90).tube([(11, 0), (11, 2.4), (8, 3)], "simmdark", "z", 16)
    cols = (
        "wred",
        "wblack",
        "worange",
        "wblack",
        "wpurple",
        "wred",
        "wblack",
        "wyellow",
        "wblack",
        "wpurple",
        "wred",
        "wblack",
        "wblack",
        "worange",
    )
    for i, c in enumerate(cols):
        a = 2.399 * i
        r = 5.2 * math.sqrt((i + 0.5) / len(cols))
        dx, dy = r * math.cos(a), r * math.sin(a)
        k.at().lead(
            [
                (4 + dx, y0 - 1, 300 + dy),
                (6 + dx, 217 + dy * 0.7, 303 + dy),
                (14 + dx, 216.6 + dy * 0.7, 326),
                (EXIT[0] + dx, EXIT[1] + dy * 0.7, 342),
                (EXIT[0] + dx, EXIT[1] + dy * 0.7, EXIT[2]),
            ],
            1.15,
            c,
            5,
            4,
        )
    k.at(EXIT[0], EXIT[1], EXIT[2] - 6).tube([(6.4, 0), (6.4, 2.4)], "wwhite", "z", 14)  # tie round the bundle
    four = ("wred", "wblack", "wblack", "worange")
    from machines.pm9500.open_drives import CDPOWER, HDPOWER

    for (x, y, z), mid in ((CDPOWER, 340), (HDPOWER, 262)):  # plugs with their round edges, wires backwards
        k.at(x, y + 0.6, z, 0, 0, 90).box(20.6, 8.6, 12, "molex", z=-13, floor=True)
        k.box(17, 6.4, 3, "molex", z=-1, floor=True)
        for i, c in enumerate(four):
            dx = -7.6 + 5.08 * i
            q = (i - 1.5) * 2.4
            pts = [
                (x + dx, y + 11, z),
                (x + dx * 0.9, y + 17, z),
                (-66 + q, 212 + (i % 2) * 2, (z + mid) / 2),
                (-60 + q, 214 + (i % 2) * 2, 306),
                (-34 + q, 217 + (i % 2) * 2, 298),
                (-8, y0 - 4, 298 + q * 0.6),
                (-5, y0 - 1, 299 + q * 0.6),
            ]
            k.at().lead(pts, 1.15, c, 5, 5)
    return [k.make("bits_harness", m["inside"])]


def plug(m, arts, box, n, name):
    """White plug of the supply on the upper edge of the logic board."""
    k = kit(arts)
    u0, v0, u1, v1 = box
    y, z = lay.at((u0 + u1) / 2, 0)
    k.at(lay.X - 6.6, y, z + 0.6, 90).box(u1 - u0, 11.4, 15, "molex", floor=True)
    k.label(f"molex{n}", u1 - u0 - 0.8, 10.8, z=15.03)
    k.box(5, 1.6, 12, "molex", 0, 6.2, 0)
    return [k.make("bits_" + name, m["inside"])]


def plug_ends(box):
    """Middle of the plug's upper side, where the wires go in."""
    y, z = lay.at((box[0] + box[2]) / 2, 0)
    return lay.X - 6.6, y, z + 15.4


# --- loudspeaker ----------------------------------------------------------------------------

SPK, SZ0, SZ1 = (-3.0, 301.0), 374.6, 420.0


def speaker_housing(m, arts):
    k = m["case"]
    plan = [(-86, 371.6), (-86, 304), (-52, 238), (8, 238), (22, 252), (44, 252), (44, 371.6)]
    ob = geo.prism("spkhousing", plan, "z", SZ0, SZ1, k)
    cx, cy = SPK
    inner = [(-83.6, 369.2), (-83.6, 304.7), (-50.8, 240.4), (7, 240.4), (21, 254.4), (41.6, 254.4), (41.6, 369.2)]
    geo.cut(ob, [geo.prism("c", inner, "z", SZ0 - 5, SZ1 - 14, None)], k)
    geo.cut(ob, [geo.box("c", (81, 81, 14), (cx, cy, SZ1 - 7), None, 0)], k)
    geo.cut(ob, [geo.cylinder("c", 35, SZ0 - 4, SZ1 - 3, "z", None, (cx, cy), 32)], k)
    geo.cut(
        ob,
        [
            geo.box("c", (46, 16, 22), (24, 246, SZ1 - 14), None, 0),
            geo.box("c", (12, 10, 16), (-64, 262, SZ1 - 12), None, 0),
        ],
        k,
    )
    geo.bevel(ob, 0.6, 1, 40)
    out = [
        ob,
        geo.box("spklatch", (12, 9, 5), (50, 306, SZ1 - 16), k, 0.6, 1),
        geo.box("spklatch", (6, 3, 8), (53, 306, SZ1 - 14), m["black"], 0.4, 1),
    ]
    out += [geo.box("spkhook", (8, 5, 4), (x, 373.4, SZ0 + 30), k, 0.4, 1) for x in (-80, 34)]
    q = kit(arts)
    y, z = lay.at((lay.SPEAKER[0] + lay.SPEAKER[2]) / 2, 0)
    for s, c in ((-1, "wblack"), (1, "wgrey")):  # its lead, with the small plug for the board
        q.at().lead(
            [
                (40, 260 + s, 396),
                (52, 254 + s, 398),
                (60, 240 + s, 398),
                (67, 228 + s, 398),
                (73, y + s * 1.3, 392),
                (73, y + s * 1.3, z + 9),
            ],
            0.8,
            c,
            5,
            5,
        )
    q.at(73, y, z + 0.8).box(4.4, 6.2, 9, "simmdark", floor=True)
    return [*out, q.make("bits_spklead", m["inside"])]


def speaker(m, arts):
    with swapped(q8, SPK=SPK, STOP=SZ1 - 2.0):
        return q8.speaker(m, arts)


# --- case fan --------------------------------------------------------------------------------

CASEFAN, HALF, FX = (267.0, 111.5), 43.0, (-74.0, -48.0)  # axis y, z; half its side; outer and inner face


def case_fan(m, arts):
    """Second fan in its bracket: spiral guard outside, two feet on the stays below, two latches above."""
    k = m["case"]
    (cy, cz), (xa, xb), h = CASEFAN, FX, HALF
    body = geo.box("cfbox", (xb - xa, 2 * h, 2 * h), ((xa + xb) / 2, cy, cz - h), k, 0)
    geo.cut(body, [geo.prism("c", frm_octag(cy, cz, 40, 15), "x", xa - 5, xb + 5, None)], k)
    geo.bevel(body, 0.7, 1, 40)
    out = [body]
    for s, y in ((-1, 241.0), (1, 293.0)):  # legs with open round feet
        out.append(
            geo.prism(
                "cfleg",
                [(y - 4, cz - h + 1), (y - 3, 22.4), (y + 3, 22.4), (y + 4, cz - h + 1)],
                "x",
                -66,
                -58,
                k,
                0.4,
                1,
            )
        )
        for x in (-65.4, -58.6):
            out.append(geo.box("cfleg", (2.4, 5.6, 8), (x, y, 15.4), k, 0.4, 1))
        out.append(
            geo.box(
                "cfarm",
                (xb - xa - 6, 2.4, 200.6 - cz - h + 2),
                ((xa + xb) / 2 + 1, (FANLEGS[0] if s < 0 else FANLEGS[1]), cz + h - 1),
                k,
                0.4,
                1,
            )
        )
        out.append(
            geo.box("cfarm", (10, 6, 2.2), (-60, (FANLEGS[0] - 1.6 if s < 0 else FANLEGS[1] + 1.6), 197.6), k, 0.4, 1)
        )
    out.append(geo.box("cfweb", (2.0, 46, 20), (-60, cy, cz - h - 19), k, 0.3, 1))
    # slanting hood above it with two ribs
    z0, z1 = cz + h - 0.6, 186.0
    out.append(
        geo.prism("cfhood", [(cy - 34, z0), (cy + 34, z0), (cy + 18, z1), (cy - 18, z1)], "x", -56, -54, k, 0.3, 1)
    )
    out += [
        geo.prism("cfhood", [(-70, z0), (-55, z0), (-55, z1), (-58, z1)], "y", y - 1, y + 1, k)
        for y in (cy - 10, cy + 10)
    ]
    q = kit(arts)
    # guard: a hub, three rings and three winding arms, light plastic
    face = xa - 0.6
    q.at(face, cy, cz, 0, -90).tube([(12, -2), (12, 0.8), (11, 1.4)], "fanbox", "z", 24)
    for r in (19.5, 27, 34.5):
        q.at().wire(
            [
                (face, cy + r * math.cos(2 * math.pi * i / 32), cz + r * math.sin(2 * math.pi * i / 32))
                for i in range(33)
            ],
            1.25,
            "fanbox",
            6,
        )
    for a in range(3):
        pts = []
        for i in range(12):
            f = i / 11
            t = math.radians(60 + 120 * a + 150 * f**0.9)
            r = 11 + 30 * f
            pts.append((face - 0.3, cy + r * math.cos(t), cz + r * math.sin(t)))
        q.at().wire(pts, 1.5, "fanbox", 6)
    for y in (-1, 1):
        for z in (-1, 1):
            q.at(xa, cy + y * 38.6, cz + z * 38.6, 0, -90).tube([(1.8, 0.05), (1.8, 0.08)], "black", "z", 10)
    q.at(xa + 14, cy, cz, 0, -90).tube([(17, -9), (17, 9), (15, 10)], "fan", "z", 22)
    for i in range(4):  # struts behind the blades
        t = math.radians(45 + 90 * i)
        q.at().poly_bar(
            (xb - 3, cy + 14 * math.cos(t), cz + 14 * math.sin(t)),
            (xb - 3, cy + 42 * math.cos(t), cz + 42 * math.sin(t)),
            3.6,
            2.4,
            "fan",
        )
    out += [q.make("bits_casefan", m["inside"]), fan_blades(m, xa + 14, cy, cz)]
    return out


def frm_octag(cy, cz, r, cut):
    from machines.quadra800.open_frame import octag

    return octag(cy, cz, r, cut)


def fan_blades(m, x, cy, cz):
    ob = q8.blades(m, x, cy, cz)
    for v in ob.data.vertices:  # the 120 mm fan's, made to this one's size
        v.co = (x + (v.co.x - x) * 0.62, cy + (v.co.y - cy) * 0.7, cz + (v.co.z - cz) * 0.7)
    ob.data.update()
    return ob


def fan_end():
    """Where the fan's own lead leaves it: inner face, lower front corner."""
    return FX[1] + 0.5, CASEFAN[0] - 34, CASEFAN[1] - 36


def fan_plug(m, arts):
    """Its red plug on the logic board's pins near the lower edge."""
    y, z = lay.at(*lay.FAN)
    k = kit(arts)
    k.at(lay.X - 5.2, y - 5, z, 0, 0, 90).box(6.4, 7.6, 12, "ledred", z=-6, floor=True)
    return [k.make("bits_fanplug", m["inside"])]
