"""SAM Coupé: the sockets, buttons and labels of the black port panel, and the label underneath.
Seen from behind the panel runs from +x (BREAK) to -x (POWER). Sizes and sources: sam.sources.md."""

import math

import geo
from commodore import plate
from machines import sam_case as case
from machines.sam_art import PORTS
from parts import wide

try:
    import bpy
    from mathutils import Vector
except ImportError:
    bpy = Vector = None

Y = case.BACK
LEFT = (-1, 0, 0)
DIN_Z, R_DIN = 25.4, 8.1
# DIN sockets: (x, pins as angles seen from outside with the key way up; None is a pin in the middle)
SEVEN = (45, 0, -45, -90, -135, 180, 135)
DINS = {"midi_out": (180.0, SEVEN), "midi_in": (160.0, SEVEN), "mouse": (106.3, (*SEVEN, None)), "light": (-57.0, (0, -45, -90, -135, 180)), "power": (-185.4, (25, 155, -21, -159, -90, None))}
POWER = (DINS["power"][0], Y, DIN_Z - 0.6)
JOY, EXP, JACK, SWITCH, SCART = (133.0, 20.6), (26.0, 21.2), (-37.0, 19.4), (-87.0, 19.9), (-135.0, 22.3)
BREAK, RESET = (195.0, 19.8), (92.3, 20.0)


def circle(r, y, at=(0, 0), n=24, z=0.0):
    return geo.xz([(at[0] + r * math.cos(math.tau * i / n), at[1] + z + r * math.sin(math.tau * i / n)) for i in range(n)], y)


def dee(w, h, lean, r, at, up=1, seg=3):
    """D-shaped outline: the long side at the top (`up` 1), both ends leaning in by `lean`."""
    v = [(-w / 2 + lean, -h / 2 * up), (w / 2 - lean, -h / 2 * up), (w / 2, h / 2 * up), (-w / 2, h / 2 * up)]
    return soften(v, r, at, seg)


def soften(v, r, at, seg=3):
    out = []
    for k, b in enumerate(v):
        a, b, c = Vector(v[k - 1]), Vector(b), Vector(v[(k + 1) % len(v)])
        p, q = b + (a - b).normalized() * r, b + (c - b).normalized() * r
        for i in range(seg + 1):
            t = i / seg
            s = (1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q
            out.append((at[0] + s.x, at[1] + s.y))
    return out


def scart_outline(grow=0.0, r=1.6):
    """Seen from outside the leaning corner is at the upper left, which is +x: x is mirrored here."""
    w, h = 47.6 + 2 * grow, 16.4 + 2 * grow
    v = [(-w / 2, -h / 2), (w / 2 - 4.6, -h / 2), (w / 2, h / 2 - 4.4), (w / 2, h / 2), (-w / 2, h / 2)]
    return soften(v, r, SCART)


def openings():
    """Cutters for the port panel."""
    def pr(pts):
        return geo.prism("t", pts, "y", Y - 4, Y + 4, None)

    out = [geo.cylinder("t", R_DIN, Y - 4, Y + 4, "y", None, (x, DIN_Z if n != "power" else POWER[2]), 24) for n, (x, _) in DINS.items()]
    out += [pr(dee(19.6, 9.9, 1.9, 1.5, JOY)), pr(geo.rrect(90.4, 10.8, 0.3, 1, *EXP)), pr(scart_outline(0.15, 1.5)), pr(geo.rrect(12.2, 6.8, 0.3, 1, *SWITCH))]
    out += [geo.cylinder("t", 3.2, Y - 4, Y + 4, "y", None, JACK, 20), geo.cylinder("t", 4.6, Y - 4, Y + 4, "y", None, BREAK, 20), geo.cylinder("t", 4.6, Y - 4, Y + 4, "y", None, RESET, 20)]
    return out


def polygons(name, polys, y, mat):
    """Flat outlines facing the rear at depth y."""
    v, f = [], []
    for p in polys:
        f.append(list(range(len(v), len(v) + len(p))))
        v += [(x, y, z) for x, z in p]
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    for q in me.polygons:
        if q.normal.y < 0:
            q.flip()
    me.materials.append(mat)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def din(m, at, pins):
    """Socket set back behind the round hole of the panel: collar, ring groove, face with key way and pin slots."""
    p = [geo.loft("dincollar", [circle(R_DIN + 0.05, Y - 0.6, at, 24), circle(R_DIN + 0.05, Y - 2.9, at, 24), circle(7.35, Y - 2.9, at, 24), circle(7.35, Y - 6, at, 24), circle(6.3, Y - 6, at, 24)], m["socket"], False, False), geo.loft("dinface", [circle(6.35, Y - 6, at, 20), circle(6.35, Y - 3.0, at, 20), circle(6.15, Y - 2.85, at, 20)], m["face"], False, True)]
    y = Y - 2.8
    dark = [[(at[0] + u, at[1] + v) for u, v in ((-1.6, 4.4), (1.6, 4.4), (1.6, 6.2), (-1.6, 6.2))]]
    p.append(geo.box("fill_way", (3.2, 2.6, 1.6), (at[0], Y - 1.75, at[1] + 6.3), m["void"], 0))
    for a in pins:
        t = math.radians(a if a is not None else 90)
        r = 3.75 if a is not None else 0.0
        c, s = math.cos(t), math.sin(t)
        x, z = r * c, r * s
        dark.append([(at[0] - (x + 0.95 * math.cos(math.tau * i / 10)), at[1] + z + 0.95 * math.sin(math.tau * i / 10)) for i in range(10)])
        w = [(1.75, 0.42), (-1.75, 0.42), (-1.75, -0.42), (1.75, -0.42)]
        dark.append([(at[0] - (x + c * u - s * v), at[1] + z + s * u + c * v) for u, v in w])
    return [*p, polygons("dinpins", dark, y, m["void"])]


def joystick(m):
    """9-pin D plug: black shroud, five pins over four."""
    x, z = JOY
    rings = [geo.xz(dee(w, h, 1.9, r, JOY), y) for w, h, r, y in ((19.4, 9.7, 1.4, Y - 3), (19.4, 9.7, 1.4, Y + 1.0), (19.0, 9.3, 1.3, Y + 1.3), (17.0, 7.6, 1.2, Y + 1.3), (16.7, 7.3, 1.2, Y + 0.9), (16.5, 7.2, 1.1, Y - 5.2))]
    p = [geo.loft("joystick", rings, m["socket"], False, True)]
    for i in range(9):
        a, b = ((i - 2) * 2.77, 1.42) if i < 5 else ((i - 6.5) * 2.77, -1.42)
        p.append(geo.loft("pin", [circle(q, d, (x + a, z + b), 8) for q, d in ((0.5, Y - 5.4), (0.5, Y - 0.1), (0.25, Y + 0.3))], m["nickel"], False, True))
    return p


def pockets(name, xs, zs, pitch, hole, y, face, inside):
    """Face at y with a grid of square contacts, each a sloping mouth with a black bottom."""
    v, f, k = [], [], []

    def quad(a, b, c, d, mat):
        f.append((a, b, c, d))
        k.append(mat)

    for x in xs:
        for z in zs:
            n = len(v)
            for s, d in ((pitch / 2, 0), (hole / 2 + 0.36, 0), (hole / 2, 0.7)):
                v += [(x + u * s, y - d, z + w * s) for u, w in ((1, -1), (-1, -1), (-1, 1), (1, 1))]
            for ring in range(2):
                for i in range(4):
                    j = (i + 1) % 4
                    quad(n + ring * 4 + i, n + ring * 4 + j, n + ring * 4 + 4 + j, n + ring * 4 + 4 + i, 0)
            quad(n + 8, n + 9, n + 10, n + 11, 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(v, [], f)
    me.materials.append(face)
    me.materials.append(inside)
    me.polygons.foreach_set("material_index", k)
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob


def expansion(m):
    """DIN 41612 socket, three rows of 32; its flange stands behind the panel, the body comes out through it."""
    x, z = EXP
    w, h, out = 82.5, 8.6, Y + 3.4
    p = [geo.box("flange", (94.6, 3.0, 10.2), (x, Y - 4.6, z - 5.1), m["cream"], 0.2, 1)]
    def lp(i, y):
        return geo.xz(geo.rrect(w - 2 * i, h - 2 * i, 0.5, 2, x, z), y)

    p.append(geo.loft("body", [lp(0, Y - 4), lp(0, out - 0.5), lp(0.45, out), lp(0.46, out - 0.12)], m["cream"], False, False))
    n, q = 32, 2.54
    p.append(pockets("contacts", [x + (i - 15.5) * q for i in range(n)], [z + i * q for i in (-1, 0, 1)], q, 1.1, out - 0.1, m["cream"], m["void"]))
    a, b = 16 * q, 1.5 * q  # the margin of the face round the grid
    v = [(a, b), (w / 2 - 0.45, h / 2 - 0.45)]
    for s in (-1, 1):
        p.append(polygons("margin", [[(x + s * v[0][0], z - v[1][1]), (x + s * v[1][0], z - v[1][1]), (x + s * v[1][0], z + v[1][1]), (x + s * v[0][0], z + v[1][1])]], out - 0.1, m["cream"]))
        p.append(polygons("margin", [[(x - a, z + s * v[0][1]), (x + a, z + s * v[0][1]), (x + a, z + s * v[1][1]), (x - a, z + s * v[1][1])]], out - 0.1, m["cream"]))
        p.append(geo.box("latch", (2.0, 5.0, 2.2), (x + s * (w / 2 + 0.9), Y - 0.6, z - 0.6), m["cream"], 0))
    return p


def scart(m):
    """21-way socket: ten contacts over eleven, notch in the middle of the upper wall."""
    x, z = SCART
    p = []
    rings = [geo.xz(scart_outline(g, r), y) for g, r, y in ((0, 1.6, Y - 3), (0, 1.6, Y + 1.1), (-0.3, 1.5, Y + 1.4), (-1.3, 1.2, Y + 1.4), (-1.5, 1.1, Y + 1.1), (-1.5, 1.1, Y - 6.2))]
    p.append(geo.loft("scart", rings, m["socket"], False, False))
    p.append(geo.loft("scartfloor", [geo.xz(scart_outline(-1.4, 1.1), y) for y in (Y - 6.2, Y - 6.0)], m["void"]))
    core = [geo.xz(soften([(-w / 2, -h / 2), (w / 2 - 3.2, -h / 2), (w / 2, h / 2 - 3.4), (w / 2, h / 2), (-w / 2, h / 2)], 0.6, (x, z), 2), y) for w, h, y in ((42.4, 11.2, Y - 6), (42.4, 11.2, Y - 0.7), (42.0, 10.8, Y - 0.4))]
    p.append(geo.loft("scartcore", core, m["face"], False, True))
    p.append(geo.box("fill_notch", (4.2, 2.4, 1.5), (x, Y + 0.3, z + 6.75), m["void"], 0))
    dark, metal = [], []
    for i in range(21):
        a, b = ((i - 4.5) * 3.81, 2.5) if i < 10 else ((i - 15) * 3.81, -2.7)
        cx, cz, t, u = x - a, z + b, 0.6, 1.4
        dark.append([(min(cx + c, x + 19.5), cz + d * 1.25) for c, d in ((t, -u), (t, -t), (u, -t), (u, t), (t, t), (t, u), (-t, u), (-t, t), (-u, t), (-u, -t), (-t, -t), (-t, -u))])
        metal.append([(cx + c, cz + d) for c, d in ((0.45, -0.12), (0.45, 0.12), (-0.45, 0.12), (-0.45, -0.12))])
    y = Y - 0.36
    return [*p, polygons("scartholes", dark, y, m["void"]), polygons("scartblades", metal, y + 0.03, m["slotgrey"])]


def button(mat, at, r, tall, dome=0.5):
    rings = [circle(q, y, at, 20) for q, y in ((r, Y - 2.5), (r, Y + tall - dome), (r - 0.24 * dome, Y + tall - dome * 0.55), (r - 0.9 * dome, Y + tall - dome * 0.15), (r * 0.45, Y + tall))]
    return geo.loft("button", rings, mat, False, True)


def rear(m, arts):
    p = []
    for n, (x, pins) in DINS.items():
        p += din(m, (x, DIN_Z if n != "power" else POWER[2]), pins)
    p += joystick(m) + expansion(m) + scart(m)
    p.append(button(m["socket"], BREAK, 4.3, 7.6, 1.7))
    p.append(button(m["reset"], RESET, 4.35, 7.6))
    # cassette: a jack with a bright ring
    ring = [circle(3.05, Y - 2, JACK, 20), circle(3.05, Y + 0.7, JACK, 20), circle(2.8, Y + 1.0, JACK, 20), circle(2.15, Y + 1.0, JACK, 20), circle(1.9, Y + 0.6, JACK, 20)]
    p.append(geo.loft("jackring", ring, m["nickel"], False, False))
    p.append(geo.loft("jackbore", [circle(1.92, Y + 0.65, JACK, 20), circle(1.8, Y - 7, JACK, 20)], m["void"], False, True))
    p.append(geo.box("switch", (9.8, 9.0, 5.4), (SWITCH[0], Y + 0.2, SWITCH[1] - 2.7), m["soft"], 0.4, 1))
    p.append(geo.box("fill_dark", (421, 0.4, 24.5), (0, Y - 9.4, 8.4), m["void"], 0))
    p.append(geo.box("fill_lid", (421, 7.6, 0.4), (0, Y - 5.2, 32.6), m["void"], 0))  # else light falls through the grooves on to the panel's top edge
    # labels
    centre = {"BREAK": (195.6, 12.7), "MIDI OUT": (180.4, 13.6), "MIDI IN": (160.3, 13.6), "NETWORK": (170.3, 9.6), "JOYSTICK": (133.4, 12.2), "MOUSE": (106.8, 12.5), "RESET": (92.0, 11.6),
              "EXPANSION CONNECTOR": (26.0, 11.3), "CASSETTE": (-35.6, 12.0), "LIGHT PEN/GUN": (-58.6, 12.6), "AUDIO OUT": (-58.0, 9.3), "ON/OFF": (-88.0, 11.9), "SCART": (-135.6, 10.4), "POWER": (-185.4, 12.0)}  # fmt: skip
    for s, (x, z) in centre.items():
        p.append(wide(m, arts, s, PORTS[s], (x, Y + 0.05, z), LEFT))
    return p


def under(m, arts):
    """Label under the tray: it reads from the rear to the front."""
    x, y, z = -17.2, 85.2, case.FLOOR
    p = [plate(m, arts, "plate", 89, 67.6, (x, y, z - 0.35), (0, -1, 0), LEFT)]
    p.append(geo.box("platebody", (67.6, 89, 0.3), (x, y, z - 0.3), m["black"], 0))
    for a in (-1, 1):
        for b in (-1, 1):
            q = (x + a * 29.6, y + b * 40.6)
            p.append(geo.cylinder("platescrew", 2.5, z - 1.5, z - 0.3, "z", m["soft"], q, 12))
            p.append(geo.decal("cross", 2.4, 0.6, (*q, z - 1.53), LEFT, (0, 1, 0), m["void"], (0, 0, 0, 0)))
            p.append(geo.decal("cross", 0.6, 2.4, (*q, z - 1.53), LEFT, (0, 1, 0), m["void"], (0, 0, 0, 0)))
    return p
