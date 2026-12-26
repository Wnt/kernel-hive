"""Fostex 6301 Personal Monitor: die-cast box, black front with its controls, bowed perforated grille over a 10 cm cone.

Own coordinates: x 0 in the middle, y 0 at the foremost point of the grille, z 0 on the desk."""

import math

import bits
import geo
import ports
from machines import mt32_layout as lay
from machines.mt32_case import mark

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

FRONT = lay.SD - lay.CASE_D  # y of the box's front
CONE_Z = 128.0


def body(m):
    w, h, d = lay.SW, lay.SH, lay.SD
    ring = lambda i, y, r=10.0: geo.xz(geo.rrect(w - 2 * i, h - 2 * i, max(1, r - i), 6, 0, h / 2), y)  # noqa: E731
    loops = [
        ring(3.6, FRONT + 0.9),
        ring(3.2, FRONT + 0.2),
        ring(2.6, FRONT),
        ring(1.2, FRONT + 0.2),
        ring(0.35, FRONT + 0.8),
        ring(0, FRONT + 2),
        ring(0, d - 1.2),
        ring(0.4, d - 0.3),
        ring(1.2, d),
    ]
    ob = geo.loft("speaker_box", loops, m["shell"])
    geo.cut(ob, [geo.cylinder("c", 47, 0, 45, "y", None, (0, CONE_Z), 40)], m["black"])
    return ob


def panel(m):
    """Black front plate, a little proud of the box, open behind the grille."""
    w, h = 112.6, 180.6
    z = lay.SH / 2
    loops = [
        geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 7 - i, 5, 0, z), y)
        for i, y in ((0, FRONT + 2), (0, FRONT - 0.7), (0.4, FRONT - 1.1))
    ]
    ob = geo.loft("speaker_panel", loops, m["black"])
    geo.cut(ob, [geo.cylinder("c", 47, 0, 45, "y", None, (0, CONE_Z), 40)])
    return ob


def driver(m, arts):
    """Cone, surround and dust cap, seen through the grille."""
    k = bits.Kit(arts["flat"])
    rings = [
        (50.5, 8.3, "basket"),
        (50, 6.6, "basket"),
        (46.6, 6.6, "surround"),
        (44.8, 5.0, "surround"),
        (42.2, 5.0, "surround"),
        (40.6, 7.4, "cone"),
        (28, 17, "cone"),
        (15, 27, "cap"),
        (13, 23.5, "cap"),
        (8, 21.4, "cap"),
        (3, 20.6, "cap"),
    ]
    n = 36
    at = [
        k._add([(r * math.cos(math.tau * i / n), y, CONE_Z + r * math.sin(math.tau * i / n)) for i in range(n)])
        for r, y, _ in rings
    ]
    for a, b, (_, _, c) in zip(at, at[1:], rings, strict=False):
        for i in range(n):
            j = (i + 1) % n
            k.poly([a + i, a + j, b + j, b + i], c)
    k.poly([at[-1] + i for i in range(n)], "cap")
    return k.make("bits_driver", m["print"], 50)


def grille(m):
    """Perforated steel, bowed from side to side, rolled back round its edge. The holes are see-through print."""
    w, z0, z1 = lay.GRILLE
    h, zc = z1 - z0, (z0 + z1) / 2
    loops = []
    bow = lambda x: 4.6 * (x / (w / 2)) ** 2  # noqa: E731
    for i, drop in ((0, 1.0), (0.25, 0.55), (0.9, 0.2), (2.4, 0.0)):
        pts = geo.rrect_n(w - 2 * i, h - 2 * i, max(0.4, 6.5 - i), 4, 10, 0, zc)
        loops.append([Vector((x, bow(x) + (FRONT - 1.0 - bow(x)) * drop, z)) for x, z in pts])
    turns = [math.atan2(z - CONE_Z, x) for x, z in pts]
    for r in (
        50.4,
        46.4,
        41.2,
        28,
        15.4,
        2,
    ):  # round, over the edges of the driver: the far version takes one tone from behind each face
        loops.append([Vector((r * math.cos(t), bow(r * math.cos(t)), CONE_Z + r * math.sin(t))) for t in turns])
    ob = geo.loft("grille", loops, m["grille"], False, True)
    if max(ob.data.polygons, key=lambda p: p.area).normal.y > 0:
        ob.data.flip_normals()
    uv = ob.data.uv_layers.new(name="art").data
    for lp in ob.data.loops:
        c = ob.data.vertices[lp.vertex_index].co
        uv[lp.index].uv = ((c.x + w / 2) / w, (c.z - z0) / h)
    return ob


def lamp(m):
    ring = ports.circle(2.0, 18, -18.3, 54.4)
    small = [ports.circle(r, 18, -18.3, 54.4) for r in (1.7, 1.0, 0.4)]
    y = FRONT - 1.1
    return geo.loft(
        "speaker_led",
        [
            geo.xz(ring, y + 0.4),
            geo.xz(ring, y - 0.5),
            geo.xz(small[0], y - 1.1),
            geo.xz(small[1], y - 1.5),
            geo.xz(small[2], y - 1.65),
        ],
        m["redled"],
        False,
        True,
    )


def speaker(m, arts):
    y = FRONT - 1.1
    z0, z1 = lay.STRIPE
    k = bits.Kit(arts["flat"])
    n = k._add(
        [
            (-56, y - 0.1, z0),
            (56, y - 0.1, z0),
            (56, 4.4, z0 + 0.5),
            (-56, 4.4, z0 + 0.5),
            (56, 4.0, z1),
            (-56, 4.0, z1),
            (56, y, z1),
            (-56, y, z1),
        ]
    )
    for q in ((0, 1, 2, 3), (3, 2, 4, 5), (5, 4, 6, 7), (1, 6, 4, 2), (0, 3, 5, 7)):
        k.poly([n + i for i in q], "orange")
    out = [body(m), panel(m), driver(m, arts), grille(m), k.make("bits_stripe", m["print"])]
    out.append(geo.box("speaker_well", (18.2, 0.5, 6.4), (-29.7, y, 37.4), m["dark"], 0.1, 1))
    out.append(geo.box("speaker_key", (17.0, 5, 5.2), (-29.7, y - 1.6, 38.0), m["black"], 0.5, 2))
    s = [
        (ports.circle(7.4, 32), y + 1),
        (ports.circle(7.4, 32), y - 1.2),
        (ports.circle(6.3, 32), y - 1.6),
        (ports.circle(6.0, 32), y - 11.2),
        (ports.circle(5.4, 32), y - 11.9),
    ]
    knob = ports.turned("speaker_knob", s, m["black"], 30.6, 41, False, True)
    out.append(knob)
    t = math.radians(18)
    d = (math.sin(t), math.cos(t))
    line = [
        (30.6 + d[0] * a + d[1] * b, y - 11.98, 41 + d[1] * a - d[0] * b)
        for a, b in ((1.8, -0.3), (5.2, -0.3), (5.2, 0.3), (1.8, 0.3))
    ]
    out.append(geo.face("speaker_line", line, (0, -1, 0), m["steel"]))
    for n, x, z in (
        ("s_POWER", -30.2, 54.8),
        ("s_onoff", -29.7, 48.6),
        ("s_VOLUME", 31.2, 55.4),
        ("s_scale", 30.6, 40.5),
        ("fostex", -27.6, 20.3),
        ("s_MODEL 6301", -25.0, 14.0),
        ("s_PERSONAL MONITOR", 18.7, 14.0),
    ):
        out.append(mark(m, arts, n, (x, y - 0.08, z), (1, 0, 0), (0, 0, 1)))
    # rear: two jacks and the captive mains lead, placed as in the maker's drawing of the later 6301B
    y = lay.SD
    for x in lay.SJACKS.values():
        z = lay.SJACK_Z
        s = [(ports.circle(6.9, 6), y - 0.5), (ports.circle(6.9, 6), y + 2.2), (ports.circle(6.4, 6), y + 2.6)]
        out.append(ports.turned("nut", s, m["steel"], x, z, False, True))
        s = [
            (ports.circle(4.6, 24), y + 2.4),
            (ports.circle(4.6, 24), y + 4.6),
            (ports.circle(3.4, 24), y + 4.6),
            (ports.circle(3.4, 24), y + 2.65),
        ]
        out.append(ports.turned("nut", s, m["steel"], x, z))
        out.append(ports.plate("bore", ports.circle(3.4, 24), x, z, y + 2.66, m["dark"]))
    out.append(geo.box("bushing", (11, 5, 12), (0, y + 2.2, lay.SCORD_Z - 6), m["black"], 2, 2))
    return out


def far(m):
    out = [geo.prism("f", geo.rrect(lay.SW, lay.SH, 10, 2, 0, lay.SH / 2), "y", FRONT, lay.SD, m["shell"])]
    w, z0, z1 = lay.GRILLE
    pts = [(-56, FRONT), (-56, 5), (-28, 1.2), (0, 0), (28, 1.2), (56, 5), (56, FRONT)]
    out.append(geo.loft("f", [geo.xy(pts, z0 - 6), geo.xy(pts, z1)], m["black"]))
    out.append(geo.box("f", (112, 2, 62), (0, FRONT - 0.1, 4), m["black"], 0))
    out.append(geo.cylinder("f", 6.2, FRONT - 13, FRONT, "y", m["black"], (30.6, 41), 10))
    return out
