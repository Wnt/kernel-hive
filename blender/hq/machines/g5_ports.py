"""Connectors of the Power Mac G5 and the Cinema Display as Apple mounted them: bare sockets in close-cut openings of the sheet.

Every function builds round its own origin: panel face at y = 0, looking towards +Y, +X on the viewer's left, millimetres; it
returns (parts, outline of the opening as (x, z) points). `face_front` turns them round for the front. Shell sizes follow the
USB, IEEE 1394 and 1394b, ISO 8877 and IEC 60320 standards; see g5.sources.md for what the drawing shows."""

import geo
import ports

from machines.g5_shell import pit

RIM = 0.9


def _rect(w, h):
    return [(w / 2, h / 2), (-w / 2, h / 2), (-w / 2, -h / 2), (w / 2, -h / 2)]


def _shell(m, pts, ln, r=0.5):
    """Drawn shell round the corner points `pts`: pale rim nearly flush with the panel, light walls, black floor `ln` behind."""
    cx = (max(p[0] for p in pts) + min(p[0] for p in pts)) / 2
    w = max(p[0] for p in pts) - min(p[0] for p in pts)
    h = max(p[1] for p in pts) - min(p[1] for p in pts)

    def ring(g, r):
        return ports.rounded([(cx + (x - cx) * (1 + 2 * g / w), z * (1 + 2 * g / h)) for x, z in pts], r, 2)

    a, b = ring(0, r), ring(RIM, r + 0.8)
    ob = geo.loft("p_shell", [geo.xz(b, -2.2), geo.xz(b, 0.35), geo.xz(a, 0.35), geo.xz(a, -0.8)], m["bright"], False, False)
    well = pit(geo.loft("p_well", [geo.xz(a, -0.8), geo.xz(a, -ln)], m["pale"], False, False))
    return [ob, well, ports.plate("p_floor", a, 0, 0, -ln + 0.05, m["black"])], ring(RIM + 0.15, r + 0.9)


def usb_a(m, flip=False, tongue="tongue"):
    """12.5 x 5.1 mm shell, lying; the tongue in its upper half."""
    p, hole = _shell(m, _rect(12.5, 5.1), 9.0)
    z = -0.35 if flip else 0.35
    p.append(geo.box("p_tongue", (11.1, 8.4, 1.8), (0, -4.9, z - (1.8 if flip else 0)), m[tongue], 0))
    for i in (-1.5, -0.5, 0.5, 1.5):
        p.append(geo.box("p_pin", (1.1, 7.0, 0.12), (i * 2.4, -5.0, z - 0.1 if not flip else z), m["gold"], 0))
    return p, hole


def fw400(m):
    """Six pins: 11.0 x 5.2 mm, one narrow end cut to a point, here at the viewer's left."""
    q = [(5.6, 1.1), (3.6, 2.6), (-5.6, 2.6), (-5.6, -2.6), (3.6, -2.6), (5.6, -1.1)]
    p, hole = _shell(m, q, 9.0)
    p.append(geo.box("p_tongue", (6.6, 8.0, 2.0), (-0.6, -4.7, -1.0), m["tongue_d"], 0))
    for i in (-1, 0, 1):
        for s in (-1, 1):
            p.append(geo.box("p_pin", (1.0, 6.6, 0.12), (-0.6 + i * 2.0, -4.8, s * 1.02 - 0.06), m["gold"], 0))
    return p, hole


def fw800(m):
    """Nine pins: 8.6 x 9.4 mm, nearly square, with the key of the tongue."""
    p, hole = _shell(m, _rect(8.4, 9.4), 9.0, 0.8)
    p.append(geo.box("p_tongue", (3.0, 8.0, 6.6), (0.4, -4.7, -3.3), m["tongue_d"], 0))
    p.append(geo.box("p_key", (1.4, 8.0, 2.4), (-1.8, -4.7, -1.2), m["tongue_d"], 0))
    for i in range(5):
        p.append(geo.box("p_pin", (0.12, 6.6, 0.7), (1.94, -4.8, -2.7 + i * 1.18), m["gold"], 0))
    return p, hole


def modular(m, w, h, pins, key):
    """RJ45 or RJ11 in a pale metal frame: opening with its latch steps towards the viewer's left, gilt wires at the right."""
    a, b = w / 2, h / 2
    q = [(-a, b), (-a, -b), (a - key, -b), (a - key, -b + h * 0.16), (a - key * 0.45, -b + h * 0.16), (a - key * 0.45, -b + h * 0.3), (a, -b + h * 0.3),
         (a, b - h * 0.3), (a - key * 0.45, b - h * 0.3), (a - key * 0.45, b - h * 0.16), (a - key, b - h * 0.16), (a - key, b)]  # fmt: skip
    o = geo.rrect(w + 2.0, h + 2.0, 1.9, 2)
    ob = geo.prism("p_frame", o, "y", -2.2, 0.35, m["bright"])
    geo.cut(ob, [geo.prism("c", q, "y", -5, 5, None)])
    p = [ob, pit(geo.loft("p_well", [geo.xz(q, -0.4), geo.xz(q, -11)], m["pale"], False, False)), ports.plate("p_floor", q, 0, 0, -10.9, m["black"])]
    for i in range(pins):
        p.append(geo.box("p_pin", (0.4, 7.4, 0.45), (-a + 0.9, -4.6, (i - (pins - 1) / 2) * 1.02 - 0.22), m["gold"], 0))
    return p, geo.rrect(w + 2.4, h + 2.4, 2.0, 2)


def toslink(m):
    """Optical audio: square dark socket with a shutter door."""
    pts = geo.rrect(8.6, 8.6, 0.8, 1)
    o = geo.rrect(11.0, 11.0, 0.8, 1)
    p = [geo.loft("p_opt", [geo.xz(o, -2), geo.xz(o, 0.4), geo.xz(pts, 0.4), geo.xz(pts, -2.6)], m["bright"], False, False)]
    p.append(ports.plate("p_back", pts, 0, 0, -2.5, m["dark"]))
    door = ports.rounded([(3.4, 3.6), (-2.6, 3.6), (-3.8, 2.4), (-3.8, -2.4), (-2.6, -3.6), (3.4, -3.6)], 0.5, 1)
    p.append(geo.prism("p_door", door, "y", -2.4, -1.4, m["pale"]))
    p += [geo.box("p_mark", (3.2, 0.1, 0.35), (-0.6, -1.36, 0.8), m["sock"], 0), geo.box("p_nub", (1.4, 1.4, 0.8), (0, -1.4, 3.5), m["dark"], 0)]
    p.append(geo.box("p_nub", (1.4, 1.4, 0.8), (0, -1.4, -4.3), m["dark"], 0))
    return p, geo.rrect(11.4, 11.4, 1.0, 1)


def audio(m, r=3.1, collar="bright"):
    """3.5 mm jack with its collar."""
    s = [(ports.circle(r, 20), -1.5), (ports.circle(r, 20), 0.5), (ports.circle(r - 0.3, 20), 0.7), (ports.circle(2.2, 20), 0.7), (ports.circle(2.0, 20), 0.3), (ports.circle(2.0, 20), -0.4)]
    bore = pit(ports.turned("p_bore_wall", [(ports.circle(2.0, 20), -0.4), (ports.circle(2.0, 20), -5)], m["pale"]))
    return [ports.turned("p_jack", s, m[collar]), bore, ports.plate("p_bore", ports.circle(2.0, 20), 0, 0, -4.8, m["black"])], ports.circle(r + 0.2, 20)


def antenna(m):
    """Small coaxial socket behind a round opening."""
    s = [(ports.circle(3.7, 16), -1.5), (ports.circle(3.7, 16), 0.4), (ports.circle(2.7, 16), 0.4), (ports.circle(2.7, 16), -0.4)]
    wall = pit(ports.turned("p_antwall", [(ports.circle(2.7, 16), -0.4), (ports.circle(2.7, 16), -3)], m["pale"]))
    p = [ports.turned("p_ant", s, m["bright"]), wall, ports.plate("p_bore", ports.circle(2.7, 16), 0, 0, -2.9, m["black"])]
    p.append(geo.cylinder("p_antpin", 0.9, -3, -0.2, "y", m["gold"], (0, 0), 8))
    return p, ports.circle(3.9, 16)


def inlet(m):
    """C14 mains inlet: 30 x 23.4 mm frame, cavity with its two cut corners below, three pins."""
    n = ports.iec_outline(24.6, 17.0, 4.6, 1.4)
    o = ports.rounded([(15, 11.7), (-15, 11.7), (-15, -8.6), (-11.9, -11.7), (11.9, -11.7), (15, -8.6)], 1.8, 2)
    p = [geo.loft("p_inlet", [geo.xz(o, -2), geo.xz(o, 0.5), geo.xz(n, 0.5), geo.xz(n, -0.6)], m["bright"], False, False)]
    p.append(pit(geo.loft("p_well", [geo.xz(n, -0.6), geo.xz(n, -16)], m["pale"], False, False)))
    p.append(ports.plate("p_floor", n, 0, 0, -15.9, m["black"]))
    p += ports.blades(m, 0, 0, 0)
    return p, [(x * 1.012, z * 1.014) for x, z in o]


def set_in(plate, made, x, z, y, front=False, turn=0):
    """Cut the opening through `plate` (2 mm, face at y) and put the socket in it. turn: quarter turns of the socket."""
    parts, hole = made
    c = geo.prism("c", hole, "y", -4, 3, None)
    for o in [*parts, c]:
        if turn:
            geo.move(o, (0, 0, 0), (0, 90 * turn, 0))
        geo.move(o, (x, y, z), (0, 0, 180 if front else 0))
    geo.cut(plate, [c])
    return parts
