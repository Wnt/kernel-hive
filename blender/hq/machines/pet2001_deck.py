"""What sits in the sloping deck of the PET 2001: chiclet keyboard and cassette unit.
Both are built flat (x, y = -distance down the slope, z = height over the deck) and laid on the deck."""

import math

import commodore
import geo

try:
    import bmesh
    import bpy
    from mathutils import Vector
except ImportError:
    bmesh = bpy = Vector = None

PITCH = 13.9
MAIN, PAD = (-36.5, 120.0, 62.5, 136.3), (135.5, 194.5, 62.8, 136.3)  # frames: x0, x1, v0, v1
CASS = (-187.0, -57.0, 19.0, 167.3)
CX = -122.0


def frame(m, f, cols):
    """Black moulded surround that clamps the keys."""
    x0, x1, v0, v1 = f
    w, h, cx, cy = x1 - x0, v1 - v0, (x0 + x1) / 2, -(v0 + v1) / 2
    iw, ih = cols * PITCH + 0.5, 5 * PITCH + 0.5

    def lp(a, b, r, z):
        return geo.xy(geo.rrect(a, b, r, 2, cx, cy), z)

    ob = geo.loft("keyframe", [lp(w, h, 1.0, -1.0), lp(w, h, 1.0, 1.9), lp(w - .7, h - .7, 0.8, 2.3), lp(iw + .5, ih + .5, 0.6, 2.3),
                               lp(iw, ih, 0.5, 1.9), lp(iw, ih, 0.5, -1.0)], m["black"], False, False)  # fmt: skip
    return [ob, geo.box("keyfloor", (iw + 1, ih + 1, 1), (cx, cy, -2.0), m["void"], 0)]


def caps(m, arts):
    """All 73 caps in one mesh: square foot, ledge, raised top with a recessed printed plate."""
    bm = bmesh.new()
    lay = bm.loops.layers.uv.new("art")
    for col, row, kw, kh, (u0, v0, u1, v1) in arts["keys"]:
        f, cols, c = (PAD, 4, col - 20) if col >= 20 else (MAIN, 11, col)
        px = (f[0] + f[1]) / 2 + (c - cols / 2 + kw / 2) * PITCH
        py = -((f[2] + f[3]) / 2 + (row - 2.5 + kh / 2) * PITCH)
        ew, eh = (kw - 1) * PITCH, (kh - 1) * PITCH
        prof = [(13.35, 0.7, -0.5), (13.35, 0.7, 1.7), (12.9, 0.7, 2.0), (11.6, 1.5, 2.5), (11.0, 1.7, 5.2), (10.4, 1.7, 5.75),
                (9.75, 1.6, 5.75), (9.35, 1.5, 5.3)]  # fmt: skip
        rings = [[bm.verts.new((*p, z)) for p in geo.rrect(s + ew, s + eh, r, 2, px, py)] for s, r, z in prof]
        n = len(rings[0])
        faces = []
        for a, b in zip(rings, rings[1:], strict=False):
            faces += [bm.faces.new((a[j], a[(j + 1) % n], b[(j + 1) % n], b[j])) for j in range(n)]
        for q in faces:
            q.smooth = True
            for lp in q.loops:
                lp[lay].uv = arts["cream"]
        top = bm.faces.new(rings[-1])
        w, h = 9.35 + ew, 9.35 + eh
        for lp in top.loops:
            a, b = (lp.vert.co.x - px) / w + 0.5, (lp.vert.co.y - py) / h + 0.5
            lp[lay].uv = (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b)
    bm.normal_update()
    me = bpy.data.meshes.new("caps")
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new("caps", me)
    bpy.context.collection.objects.link(ob)
    me.materials.append(m["key"])
    geo.shade(ob, math.radians(40))
    return ob


def keyboard(m, arts):
    return [*frame(m, MAIN, 11), *frame(m, PAD, 4), caps(m, arts),
            geo.box("keypcb", (228, 76, 1.6), (79, -99.4, -13), m["pcbin"], 0),
            geo.box("keyback", (226, 74, 8), (79, -99.4, -11.3), m["black"], 0)]  # fmt: skip


def rise(v):
    """Height of the cassette unit's rear slope over the deck."""
    return 1.2 + (v - 19.0) * 12.9 / 87.0


SLOPE = math.atan2(12.9, 87.0)
LID_V, LID_T = 57.6, 2.6  # middle of the lid down the deck, and its thickness under the surface
FLOOR = -26.0  # floor of the well under the plane of the lid


def plane(v, h=0.0, x=0.0):
    """Point on the slope of the cassette unit, `h` over it."""
    return Vector((x, -v, rise(v))) + Vector((0, math.sin(SLOPE), math.cos(SLOPE))) * h


def slab(name, w, d, h0, h1, mat, cy=0.0, r=0.6, cx=0.0):
    """Plate parallel to the lid, placed from the middle of the lid; `cy` up the slope."""
    c, up, nor = plane(LID_V), Vector((0, math.cos(SLOPE), -math.sin(SLOPE))), Vector((0, math.sin(SLOPE), math.cos(SLOPE)))
    return geo.loft(name, [[c + Vector((x, 0, 0)) + up * y + nor * h for x, y in geo.rrect(w, d, r, 3, cx, cy)] for h in (h0, h1)], mat)


def well():
    """Cutter for the room the lid closes; the open machine cuts its deeper body with the same one."""
    return slab("c", 110.5, 64.6, FLOOR, 6, None, 1.0, 1.5)


def turned(name, x, y, rings, mat, n=16):
    """Turned part that stands square to the lid: rings of (radius, height over the plane of the lid)."""
    c, up, nor = plane(LID_V), Vector((0, math.cos(SLOPE), -math.sin(SLOPE))), Vector((0, math.sin(SLOPE), math.cos(SLOPE)))
    ang = [2 * math.pi * q / n for q in range(n)]
    return geo.loft(name, [[c + Vector((x + r * math.cos(t), 0, 0)) + up * (y + r * math.sin(t)) + nor * h for t in ang] for r, h in rings], mat)


def deck_plate(m):
    """What lies in the well: the two hubs, the paper sticker, and at the front the heads, the pinch roller and the capstan."""
    o = []
    for x in (-21, 21):
        o.append(turned("hubfoot", x, 1.8, [(9, FLOOR - 0.5), (9, FLOOR + 3), (7.6, FLOOR + 4)], m["black"], 20))
        o.append(turned("spindle", x, 1.8, [(3.6, FLOOR + 3), (3.6, FLOOR + 13), (2.4, FLOOR + 14.5)], m["black"], 12))
        o.append(turned("spindle", x, 1.8, [(1.2, FLOOR + 14), (1.2, FLOOR + 16)], m["steel"], 8))
        for q in range(3):
            t = 2 * math.pi * q / 3 + 0.5
            o.append(slab("spindle", 1.5, 1.5, FLOOR + 3.5, FLOOR + 12, m["black"], 1.8 + 4 * math.sin(t), 0.3, x + 4 * math.cos(t)))
    o.append(slab("sticker", 22, 10.5, FLOOR - 0.2, FLOOR + 0.15, m["sticker"], 17.0, 0.3, 2))
    o.append(slab("headplate", 78, 8.5, FLOOR - 0.5, FLOOR + 5, m["steel"], -26.2, 0.6))
    o.append(slab("head", 13, 8, FLOOR + 4, FLOOR + 15, m["steel"], -25.5, 1.2))
    o.append(slab("head", 8, 7, FLOOR + 4, FLOOR + 14, m["black"], -25.8, 0.8, -21))
    o.append(turned("roller", 24, -25.2, [(5.4, FLOOR + 5.5), (5.4, FLOOR + 14)], m["rubber"], 16))
    o.append(turned("roller", 24, -25.2, [(1.4, FLOOR + 4), (1.4, FLOOR + 16)], m["steel"], 8))
    o.append(turned("driveshaft", 24, -18.2, [(1.1, FLOOR - 0.5), (1.1, FLOOR + 17)], m["steel"], 8))
    for x in (-43, 43):
        o.append(turned("locator", x, -20, [(1.9, FLOOR - 0.5), (1.9, FLOOR + 10), (1.0, FLOOR + 12)], m["black"], 10))
    return o


def cassette(m, arts):
    """Built round its own centre line (x = 0) and moved to CX at the end."""
    v0, v1 = CASS[2] + 0.3, CASS[3] - 0.3
    sect = [(v0, 1.2, 0.8), (108, rise(108), 2.6), (110.2, 14.6, 2.7), (113.5, 14.0, 2.7), (157, 7.2, 2.2), (v1, 5.6, 1.8)]
    loops = []
    for v, h, d in sect:
        loops.append([Vector(p) for p in ((-64.7, -v, -6.0), (64.7, -v, -6.0), (64.7, -v, 0.2), (64.7 - d, -v, h), (-64.7 + d, -v, h), (-64.7, -v, 0.2))])
    body = geo.loft("cassbody", loops, m["black"])
    geo.bevel(body, 0.9, 2, 25)
    # raised key bank: solid shoulders left and right of the keys run to the front edge at full height
    pts = [(-114.5, 1), (-114.5, 12.9), (-116, 13.9), (-164.6, 12.6), (-165.6, 11.6), (-165.6, 1)]
    bank = geo.prism("bank", pts, "x", -60.6, 62.0, m["black"], 0.8, 2)
    for ob in (body, bank):
        geo.cut(ob, [geo.box("c", (95.6, 50, 24), (-7.6, -147.6, -2.4), None, 0)], m["dark"])  # room for a pressed key
    o = [body, bank]
    for i in range(5):
        x = -55.0 + 18.8 * (i + 0.5) + 0.2
        pts = [(-123.6, 3), (-123.6, 13.6), (-125.0, 14.4), (-154.6, 16.4), (-156.4, 15.0), (-157.2, 5.2), (-153, 3)]
        k = geo.prism(f"casskey{i}", pts, "x", x - 9.1, x + 9.1, m["key_black"], 0.55, 2)
        o.append(k)
        for a in range(4):
            for b in range(4):
                v = 141.6 + b * 3.05
                h = 14.4 + (v - 125.0) * 2.0 / 29.6
                dx = x + (a - 1.5) * 3.1 - 0.6
                ring = lambda r, z, dx=dx, v=v: [Vector((dx + r * math.cos(t), -v + r * math.sin(t), z)) for t in [math.pi / 3 * q for q in range(6)]]  # noqa: E731
                o.append(geo.loft(f"cassdot{i}", [ring(1.05, h - 0.1), ring(0.75, h + 0.5), ring(0.3, h + 0.7)], m["key_black"], False))
    o.append(geo.box("cassbar", (95.4, 5.4, 3.6), (-7.6, -164.0, 1.2), m["black"], 0.6, 1))
    # lid: printed plate on the slope with the window through it, over the well for the cassette
    s = math.atan2(12.9, 87.0)
    up, nor = Vector((0, math.cos(s), -math.sin(s))), Vector((0, math.sin(s), math.cos(s)))
    c = plane(LID_V)
    lid = slab("lid", 117, 70, -LID_T, 0.45, m["gloss"], 1.0, 2.4)
    wy = 3.2 + 0.6
    geo.cut(body, [slab("c", 117.7, 70.7, -LID_T - 0.2, 6, None, 1.0, 2.7)], m["black"])
    geo.cut(body, [well()], m["black"])
    geo.cut(lid, [slab("c", 75.6, 34.8, -9, 4, None, wy, 2.4)])
    lay = lid.data.uv_layers.new(name="art").data
    u0, v0_, u1, v1_ = arts["lid"][0]
    for p in lid.data.polygons:
        for li in p.loop_indices:
            q = lid.data.vertices[lid.data.loops[li].vertex_index].co - c
            a, b = q.x / 117 + 0.5, q.dot(up) / 72 + 0.5
            flat = p.normal.dot(nor) > 0.9
            lay[li].uv = (u0 + (u1 - u0) * a, v0_ + (v1_ - v0_) * b) if flat else (u0 + 0.0008, v0_ + 0.0008)
    o.append(lid)
    # two rails under the lid press on the cassette
    o += [slab("lidrail", 5, 46, -LID_T - 3, -LID_T + 0.2, m["gloss"], 0, 0.8, x) for x in (-46, 46)]
    for r in o[-2:]:
        for li in r.data.uv_layers.new(name="art").data:
            li.uv = (u0 + 0.0008, v0_ + 0.0008)
    o += deck_plate(m)
    w = c + up * wy
    pane = commodore.rounded({"plate": m["smoke"]}, {"x": ((0, 0, 1, 1), 1)}, "x", 75.8, 35, 2.4, w + nor * -2.2, (1, 0, 0), up)
    pane.name = "lidpane"
    o.append(pane)
    o.append(commodore.rounded(m, arts, "controls", 120.2, 15.3, 1.2, plane(100.4, 0.12, -0.6), (1, 0, 0), up))
    under = geo.box("under", (124, 140, 23), (0, -93.5, -28.5), m["black"], 3, 2)
    geo.cut(under, [well()], m["black"])
    o.append(under)
    for ob in o:
        geo.move(ob, (CX, 0, 0))
    return o


KEYS = ("record", "rewind", "forward", "play", "stop")


def controls(parts):
    """The lid and the five keys of the recorder, on the desk. The last key, STOP and EJECT, lets the lid spring up."""
    from machines.pet2001_open import slope

    def named(*names):
        return [o for o in parts if o.name.split(".")[0] in names]

    edge = plane(LID_V - 36.4 * math.cos(SLOPE), 0.45)
    out = {"lid_tape": {"of": "deck", "parts": named("lid", "lidrail", "lidpane"), "at": slope((CX, edge.y, edge.z)), "name": "Cassette lid",
                        "open": {"axis": (-1, 0, 0), "deg": 62, "time": 0.35}}}  # fmt: skip
    for i, word in enumerate(KEYS):
        out[f"button_{word}"] = {"of": "deck", "parts": named(f"casskey{i}", f"cassdot{i}"), "press": slope((0, 0, -3.5), True),
                                 "at": slope((CX - 55.0 + 18.8 * (i + 0.5) + 0.2, -140, 14))}  # fmt: skip
    out["button_stop"]["works"] = "lid_tape"
    return out
