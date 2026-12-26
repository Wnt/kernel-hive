"""PDP-7, what the operator sees: console, tape reader, punch, name strip, DECtape transports, indicator panel. Parts are built upright, front
-Y, and moved into place; `m` maps the plain colours, `arts` the pictures on the printed sheet."""

import math

import geo
from machines import pdp7_layout as lay
from machines import pdp7_live as live


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def printed(ob, mat, rect, x0, x1, z0, z1):
    """Print the picture `rect`, which spans x0..x1 and z0..z1, on the faces of `ob` that look to the front."""
    me = ob.data
    me.materials.append(mat)
    k = len(me.materials) - 1
    uv = (me.uv_layers.get("art") or me.uv_layers.new(name="art")).data
    u0, v0, u1, v1 = rect
    for p in me.polygons:
        if p.normal.y < -0.999:
            p.material_index = k
            for i in p.loop_indices:
                c = me.vertices[me.loops[i].vertex_index].co
                uv[i].uv = (u0 + (u1 - u0) * (c.x - x0) / (x1 - x0), v0 + (v1 - v0) * (c.z - z0) / (z1 - z0))
    return ob


def turned(name, rings, mat, x, z, n=12, cap=True, turn=0.0):
    """Turned part along -Y: rings of (radius, y)."""
    a = [2 * math.pi * i / n + turn for i in range(n)]
    loops = [[geo.Vector((x + r * math.cos(t), y, z + r * math.sin(t))) for t in a] for r, y in rings]
    return geo.loft(name, loops, mat, False, cap)


def stick(name, a, b, ra, rb, mat, n=6, tip=0.6):
    """Round bar from a to b, tapered, with a rounded end at b."""
    a, b = geo.Vector(a), geo.Vector(b)
    d = (b - a).normalized()
    s = d.cross(geo.Vector((1, 0, 0) if abs(d.x) < 0.9 else (0, 0, 1))).normalized()
    u = s.cross(d)
    rings = [(a, ra), (b - d * rb * tip, rb), (b, rb * 0.55)]
    loops = [
        [c + (s * math.cos(t) + u * math.sin(t)) * r for t in (2 * math.pi * i / n for i in range(n))] for c, r in rings
    ]
    return geo.loft(name, loops, mat, False, True)


def lamp(m, x, z, y, name, r=4.1):
    """Lens, unlit: the hall lights it by its name."""
    ob = turned("lamp", [(r, y), (r * 0.74, y - 1.3)], m["p7_unlit"], x, z, 10)
    return live.mark(f"lamp_{name}", ob)[0]


def toggle(m, x, z, y, up, side=0.0, k=1.0, name=None):
    """Bat-handle switch with its ring nut; one with a name can be thrown."""
    out = [
        turned("nut", [(4.3 * k, y), (4.3 * k, y - 1.2), (3.0 * k, y - 1.5), (2.6 * k, y - 4)], m["p7_chrome"], x, z, 8)
    ]
    dz = (0.42 if up else -0.42) if up is not None else 0
    out.append(
        stick(
            "bat", (x, y - 3.4, z), (x + side * 9 * k, y - 14.5 * k, z + dz * 12 * k), 1.15 * k, 1.9 * k, m["p7_chrome"]
        )
    )
    if name:
        live.mark(f"lever_{name}", out[1])
    return out


def screw(m, x, z, y, r=3.6):
    return turned("screw", [(r, y), (r, y - 0.8), (r * 0.6, y - 1.9)], m["p7_chrome"], x, z, 10)


def knob(m, x, z, y, r=9.0):
    """SPEED knob: bright turned body with a black cap."""
    return [turned("skirt", [(r * 1.15, y), (r * 1.1, y - 13), (r * 1.0, y - 14)], m["p7_steel"], x, z, 20),
            turned("knob", [(r * 0.93, y - 13.6), (r * 0.93, y - 15.4), (r * 0.8, y - 16)], m["p7_black"], x, z, 20)]  # fmt: skip


def console(m, arts):
    """Sloping operator console, built upright with the middle of its top edge at the origin."""
    w, h = lay.CON
    out = [slab("console", -w / 2, w / 2, 0, 3, -h, 0, m["p7_alu"], 0.8)]
    printed(out[0], m["print"], arts["console"], -w / 2, w / 2, -h, 0)
    y = -0.15

    def at(p):
        u, v = lay.con(*p)
        return u, -v

    for row, names in zip(lay.LAMPS, live.CONSOLE, strict=True):
        out += [lamp(m, *at(p), y, n) for (p, _), n in zip(lay.spots(row), names, strict=True)]
    for row in lay.SWITCHES:
        for p, bit in lay.spots(row):
            out += toggle(m, *at(p), y, bit == "1")
    for x, z, _, up, name in lay.PAIRS:
        out += toggle(m, *at((x + 19, z)), y, bool(up), name=None if up else name)
        if name == "punch":  # the FEED button
            u, v = at((x + 58, z))
            out.append(
                turned(
                    "feed",
                    [(4.3, y), (4.3, y - 1.2), (2.8, y - 1.5), (2.8, y - 5), (2.2, y - 5.6)],
                    m["p7_chrome"],
                    u,
                    v,
                    10,
                )
            )
        else:
            out.append(lamp(m, *at((x + 58, z)), y, name))
    for x, _ in lay.KEYS:
        u, v = at((x, lay.KEY_Y))
        out.append(
            turned("ring", [(7.6, y), (7.6, y - 1.6), (5.6, y - 1.9), (5.2, y - 0.4)], m["p7_chrome"], u, v, 16, False)
        )
        out.append(stick("key", (u, y, v), (u, y - 27, v - 6.5), 4.3, 1.9, m["p7_white"], 10, 0.8))
    for p in lay.KNOBS:
        out += knob(m, *at(p), y)
    u, v = at(lay.LOCK)
    out.append(turned("lock", [(8.4, y), (8.4, y - 1.8), (7.0, y - 2.4), (6.4, y - 1.4)], m["p7_chrome"], u, v, 16))
    out.append(slab("slot", u - 0.7, u + 0.7, y - 1.7, y - 1.2, v - 4, v + 4, m["p7_void"]))
    return out


def inset(rect, w, h, d):
    u0, v0, u1, v1 = rect
    a, b = (u1 - u0) * d / w, (v1 - v0) * d / h
    return (u0 + a, v0 + b, u1 - a, v1 - b)


def mouth(xo, z0, z1):
    """Outline of the six-sided opening of a tape box whose outer side is at xo."""
    lo, hi = lay.NOTCH
    return [
        (xo - 72, z1 - 13),
        (xo - 34, z1 - 13),
        (xo - 5, hi),
        (xo + 5, hi),
        (xo + 5, lo),
        (xo - 5, lo),
        (xo - 34, z0 + 13),
        (xo - 72, z0 + 13),
        (xo - 97, lo + 14),
        (xo - 97, hi - 16),
    ]


def niche_side(m, s):
    """Bright box at one side of the tape reader (s = -1 left): six-sided mouth, open to the outside at the notch and to the reader within."""
    w, d = 104.0, 92.0
    z0, z1 = lay.READ0 + 1, lay.TAPE0 - 7
    xo = lay.IN / 2 - 0.5  # outer side
    ob = slab("tape_box", xo - w, xo, 0, d, z0, z1, m["p7_plate"], 0.6, 1)
    lo, hi = lay.NOTCH
    geo.cut(ob, [geo.prism("mouth", mouth(xo, z0, z1), "y", -5, 78, None)], m["p7_plate"])
    geo.cut(ob, [slab("inner", xo - w - 5, xo - 60, 14, 78, lo + 6, hi - 12, None)], m["p7_plate"])
    if s < 0:
        ob.data.transform(geo.Matrix.Scale(-1, 4, (1, 0, 0)))
        ob.data.flip_normals()
    return geo.move(ob, (0, lay.FACE - 3, 0))


def reader(m, arts):
    """Photoelectric paper tape reader in its niche."""
    x, y = lay.IN / 2, lay.FACE
    z0, z1 = lay.READ0, lay.TAPE0
    out = [niche_side(m, -1), niche_side(m, 1)]
    out.append(slab("shelf_top", -x, x, y - 7, y + 95, z1 - 6, z1 - 1, m["p7_edge"], 0.8))
    out.append(slab("shelf_floor", -x, x, y - 7, y + 95, z0 - 5, z0, m["p7_edge"], 0.8))
    out.append(slab("fill_niche", -x, x, y + 95, y + 97, z0 - 5, z1, m["p7_void"]))
    low, mid = z0 + 78, z0 + 78
    out.append(slab("reader_base", -131, 124, y - 5, y + 90, z0 + 1, low, m["p7_cream"], 3))
    plate = slab("reader_plate", -119, -54, y + 22, y + 26, mid + 1.5, mid + 96, m["p7_alu"], 0.8)
    out.append(printed(plate, m["print"], arts["power_on"], -119, -54, mid + 1.5, mid + 96))
    out.append(slab("reader_body", -118, 122, y + 27, y + 92, mid + 1.5, mid + 95, m["p7_cream"], 2))
    out.append(slab("reader_cover", -52, 124, y - 1, y + 90, mid + 2, mid + 90, m["p7_cream"], 4, 3))
    out += toggle(m, -84, mid + 60, y + 22, False, name="reader_power")
    out.append(
        turned(
            "window", [(18, y - 0.8), (18, y - 1.8), (16.8, y - 2.2), (16.4, y - 1.5)], m["p7_black"], 12, mid + 50, 28
        )
    )
    # READY/LOAD lever: a bright shaft out of the slit and a pointed handle that leans to the right
    shaft = stick("shaft", (16, y + 4, mid + 6), (16, y - 12, mid + 6), 3.2, 3.2, m["p7_chrome"], live.FOOT)
    out += live.mark("lever_reader_load", shaft, geo.loft("lever", _lever(16, y - 10, mid + 6), m["p7_edge"]))
    return out


def _lever(x, y, z):
    loops = []
    for t, w, d in ((-0.12, 3.2, 1.6), (0, 4.4, 2.4), (0.35, 3.6, 2.1), (0.9, 1.7, 1.3), (1, 0.8, 0.7)):
        cx, cz = x + 15 * t, z + 30 * t
        loops.append(
            [
                geo.Vector((cx + w * math.cos(a) * 0.9, y - 2 + d * math.sin(a) - 4 * t, cz - w * math.cos(a) * 0.44))
                for a in (2 * math.pi * i / 10 for i in range(10))
            ]
        )
    return loops


def punch(m, arts):
    """Ribbed cover of the tape punch with the chute where the tape comes out, and the name strip under it: (panel, strip)."""
    x, y, z0, z1 = lay.IN / 2, lay.FACE, lay.STRIP1, lay.H - 8
    c, w = 159.0, 29.0  # chute, from the middle
    top = z0 + 135
    ob = slab("punch_cover", -x, x, y, y + 14, z0 + 0.8, z1 - 1, m["p7_rib"], 0.6, 1)
    geo.cut(ob, [slab("s", c - w / 2, c + w / 2, y - 5, y + 30, z0 - 5, top, None)], m["p7_black"])
    printed(ob, m["print"], arts["ribs"], -x, x, z0, z1)
    out = [ob]
    for s in (-1, 1):
        out.append(
            slab(
                "rail",
                c + s * (w / 2 - 1.2) - 1.3,
                c + s * (w / 2 - 1.2) + 1.3,
                y - 2,
                y + 26,
                z0 + 1,
                z0 + 92,
                m["p7_chrome"],
                0.5,
                1,
            )
        )
        out.append(
            slab(
                "chute",
                c + s * (w / 2 + 0.5) - 0.6,
                c + s * (w / 2 + 0.5) + 0.6,
                y + 14,
                y + 60,
                z0 + 1,
                top,
                m["p7_black"],
            )
        )
    out.append(slab("chute_back", c - w / 2, c + w / 2, y + 58, y + 60, z0 + 1, top, m["p7_void"]))
    out.append(slab("chute_floor", c - w / 2, c + w / 2, y + 1, y + 58, z0 + 1, z0 + 2.5, m["p7_steel"]))
    out.append(slab("chute_lip", c - w / 2, c + w / 2, y + 2, y + 40, z0 + 92, z0 + 96, m["p7_black"], 0.8, 1))
    out.append(slab("chute_cap", c - 20, c + 20, y - 6, y + 2, top - 1, top + 13, m["p7_cream"], 1.5))
    return out, strip(m, arts)


def strip(m, arts):
    x, y, z0, z1 = lay.IN / 2, lay.FACE - 4, lay.STRIP0, lay.STRIP1
    ob = slab("strip", -x, x, y, y + 10, z0 + 0.6, z1, m["p7_white"], 0.7, 1)
    return [printed(ob, m["print"], arts["strip"], -x, x, z0 + 0.6, z1)]


def reel(m, x, z, y, tape=1.0):
    """DECtape reel on its hub; `tape` is how full it is."""
    out = []
    for a in (0, 1):
        q = y - 4 - 16 * a
        out.append(ring("reel", 48.5, 31.0, q, q - 1.8, m["p7_white"], x, z))
    out.append(turned("tape", [(33 + 12 * tape, y - 5), (33 + 12 * tape, y - 19)], m["p7_tape"], x, z, 28, False))
    return out


def ring(name, ro, ri, y0, y1, mat, x, z, n=32):
    """Flat ring with small rounds; y0 behind y1."""
    prof = [(ri, y0), (ri, y1), (ro - 0.6, y1), (ro, y1 + 0.6), (ro, y0)]
    a = [2 * math.pi * i / n for i in range(n)]
    loops = [[geo.Vector((x + r * math.cos(t), y, z + r * math.sin(t))) for t in a] for r, y in prof]
    return geo.loft(name, loops, mat, closed=True)


def hub(m, arts, x, z, y):
    out = [turned("hub", [(30.6, y), (30.6, y - 19)], m["p7_black"], x, z, 28)]
    u0, v0, u1, v1 = arts["hub"]
    r = 30.2
    pts = [(x + r * math.cos(t), z + r * math.sin(t)) for t in (2 * math.pi * i / 28 for i in range(28))]
    ob = geo.face("petals", [(a, y - 19.2, b) for a, b in pts], (0, -1, 0), m["print"])
    lv = ob.data.uv_layers.new(name="art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        lv[lp.index].uv = (u0 + (u1 - u0) * ((c.x - x) / 63 + 0.5), v0 + (v1 - v0) * ((c.z - z) / 63 + 0.5))
    out.append(ob)
    out.append(turned("boss", [(5, y - 19), (5, y - 22), (3.6, y - 23)], m["p7_black"], x, z, 10))
    return out


def head(m, x, z, y):
    """Tape head between its two guides."""
    h = [(-15, -26), (13, -26), (13, 24), (-1, 27), (-15, 23)]
    out = [geo.prism("head", [(x + a, z + b) for a, b in h], "y", y - 24, y, m["p7_head"], 1.2, 1)]
    out.append(slab("head", x - 24, x - 14, y - 15, y, z - 15, z + 13, m["p7_head"], 1, 1))
    out.append(slab("head", x + 24, x + 30, y - 15, y, z - 15, z + 13, m["p7_head"], 1, 1))
    out.append(slab("head_gap", x + 13, x + 24, y - 10, y, z - 15, z + 13, m["p7_steel"], 0.5, 1))
    return out


def dectape(m, arts, reels, top, y):
    """Dual DECtape Transport Type 555, 482.6 wide; `reels` says which hubs carry one. Its top edge at z = top, middle at x = 0."""
    x0, hc = -lay.IN / 2, lay.STRIP0 - lay.CTRL0
    h = lay.STRIP0 - lay.TAPE0
    out = [slab("control", x0 + 0.5, -x0 - 0.5, y - 9, y + 12, top - hc + 0.8, top - 0.8, m["p7_alu"], 0.8, 1)]
    printed(out[0], m["print"], arts["dectape"], x0 + 0.5, -x0 - 0.5, top - hc, top)
    out.append(slab("transport", x0 + 0.5, -x0 - 0.5, y, y + 5, top - h + 1, top - hc, m["p7_dark"], 0.6, 1))
    yc, zc = y - 9.15, top - 0.52 * hc
    for i, t in enumerate(lay.TOGGLES):
        out += toggle(m, x0 + t, zc, yc, None, 0.0, 1.05)
    for d, turn in zip(lay.DIALS, (162, 84), strict=True):
        a = math.radians(turn)
        out.append(turned("dial", [(9, yc), (9, yc - 3)], m["p7_black"], x0 + d, zc, 18))
        k = slab("pointer", -7, 17, yc - 17, yc - 1, -6.2, 6.2, m["p7_black"], 2.2, 2)
        out.append(geo.move(k, (x0 + d, 0, zc), (0, -math.degrees(a), 0)))
        out.append(
            turned(
                "dot",
                [(1.7, yc - 17.1), (1.4, yc - 17.4)],
                m["p7_white"],
                x0 + d + 12.5 * math.cos(a),
                zc + 12.5 * math.sin(a),
                8,
            )
        )
    out.append(
        slab(
            "lamp_red", x0 + lay.LAMP - 7.5, x0 + lay.LAMP + 7.5, yc - 4, yc + 1, zc - 7.5, zc + 7.5, m["p7_red"], 1, 1
        )
    )
    zh = top - lay.HUB_Z
    for hx in lay.HEADS:
        c, n = x0 + hx, 18
        arch = [(c + 76 * math.cos(math.pi * i / n), zh + 50 + 62 * math.sin(math.pi * i / n)) for i in range(n + 1)]
        out.append(geo.prism("guide", arch, "y", y - 5, y + 1, m["p7_black"], 0.8, 1))
        out += head(m, c, zh + 82, y - 4)
    for hx, full in zip(lay.HUBS, reels, strict=True):
        out += hub(m, arts, x0 + hx, zh, y)
        if full is not None:
            out += reel(m, x0 + hx, zh, y, full)
    for sx, r in ((42, 3.4), (74, 2.6), (240, 2.6), (412, 2.6), (440, 5.5)):
        out.append(screw(m, x0 + sx, top - h + 15, y, r))
    # threaded tape: from the reels over the arch to the head
    for i, hx in enumerate(lay.HEADS):
        for s, j in ((-1, 2 * i), (1, 2 * i + 1)):
            if reels[j] is None or reels[2 * i + 1 - j % 2] is None:
                continue
            c = x0 + hx
            path = [
                (x0 + lay.HUBS[j] + s * 44, zh + 8),
                (c + s * 76, zh + 56),
                (c + s * 56, zh + 90),
                (c + s * 26, zh + 101),
            ]
            loops = [
                [geo.Vector((a, q, b)) for q in (y - 19, y - 6)]
                + [geo.Vector((a + 0.5, q, b + 0.5)) for q in (y - 6, y - 19)]
                for a, b in path
            ]
            out.append(geo.loft("tape_run", loops, m["p7_tape"]))
    return out


def indicator(m, arts):
    """Indicator panel, its middle at x = 0 and its lower edge at z = 0."""
    w, h = lay.IND
    out = [slab("indicator", -w / 2, w / 2, 0, 12, 0, h, m["p7_alu"], 1.0, 2)]
    printed(out[0], m["print"], arts["indicator"], -w / 2, w / 2, 0, h)
    for row, names in zip(lay.ILAMPS, live.INDICATOR, strict=True):
        for (p, _), n in zip(lay.spots(row), names, strict=True):
            u, v = lay.ind(*p)
            out.append(lamp(m, u, h - v, -0.15, n))
    out += [screw(m, s * (w / 2 - 14), 20, -0.15) for s in (-1, 1)]
    return out
