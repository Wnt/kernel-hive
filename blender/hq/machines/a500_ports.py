"""D-sub sockets and plugs, phono sockets and plugs, and the Amiga's square power connector.
Each is built round its own origin, facing +Y, and moved by the caller."""

import math

import geo
from commodore import rca

PITCH, ROWS = 2.77, 2.84
#        shell width, jackscrew spacing, flange width, contacts in the long row
DSUB = {9: (16.9, 25.0, 30.8, 5), 23: (36.2, 44.3, 50.3, 12), 25: (39.0, 47.0, 53.0, 13)}


def dee(w, h, r=2.2, n=3):
    """D outline, wide side up, corners rounded."""
    lean = h * math.tan(math.radians(10))
    return [(x * (1 - 2 * lean / w * (0.5 - z / h)), z) for x, z in geo.rrect(w, h, r, n)]


def socket(m, pins, male):
    """Panel D-sub, face plane at y = 0."""
    w, screws, flange, n = DSUB[pins]
    w = w if male else w - 0.6
    h = 8.4 if male else 7.9
    p = [geo.box("flange", (flange, 1.0, 12.5), (0, -0.5, -6.25), m["alu"], 0.4, 1)]
    ring = [(w + 0.9, h + 0.9, 0), (w + 0.9, h + 0.9, 5.4), (w + 0.4, h + 0.4, 5.9), (w - 0.4, h - 0.4, 5.9)]
    ring += [(w - 0.4, h - 0.4, 1.0)] if male else []
    p.append(geo.loft("shell", [geo.xz(dee(a, b), y) for a, b, y in ring], m["steel"], False, False))
    p.append(geo.loft("face", [geo.xz(dee(w - 0.5, h - 0.5), y) for y in (0.4, 1.2 if male else 5.7)], m["black" if male else "insul"], False, True))
    for k, z in ((n, ROWS / 2), (pins - n, -ROWS / 2)):
        for i in range(k):
            x = (i - (k - 1) / 2) * PITCH
            if male:
                p.append(geo.loft("pin", [geo.xz([(x + 0.5 * math.cos(-t * math.pi / 3), z + 0.5 * math.sin(-t * math.pi / 3)) for t in range(6)], y) for y in (1.0, 5.2)], m["gold"], False, True))
            else:
                p.append(geo.loft("hole", [geo.xz([(x + 0.82 * math.cos(-t * math.pi / 3), z + 0.82 * math.sin(-t * math.pi / 3)) for t in range(6)], 5.76)], m["void"], False, True))
    for s in (-1, 1):
        p.append(geo.cylinder("nut", 2.75, 0, 5.0, "y", m["steel"], (s * screws / 2, 0), 6))
        p.append(geo.cylinder("bore", 1.35, 4.9, 5.06, "y", m["void"], (s * screws / 2, 0), 8))
    return p


def mouse_hood(m, mat, length=45.0, wide=24.6, tall=14.6):
    """Slim plug of the tank mouse on a DE-9 socket whose face plane is y = 0: straight sides, square front end,
    rounded rear corners; on top a rounded field of close fine ribs and a small square mark. Returns (parts, rear end)."""
    p = [geo.loft("skirt", [geo.xz(dee(18.4, 10.0), y) for y in (2.4, 10.4)], m["steel"])]
    y0, y1, r = 8.6, 8.6 + length, 3.6

    def lp(i, z):
        w, c, e = wide / 2 - i, r - i, y1 - i
        back = [(w - c + c * math.sin(math.pi / 2 * k / 5), e - c + c * math.cos(math.pi / 2 * k / 5)) for k in range(6)]
        return geo.xy([*back, (w, y0), (-w, y0), *((-x, y) for x, y in reversed(back))], z)

    arc = geo.edge_arc(1.1, 2)
    h = tall / 2
    body = geo.loft("hood", [lp(i, -h + a) for i, a in arc] + [lp(i, h - a) for i, a in reversed(arc)], mat)
    f0, f1, w, c = y0 + 20.4, y1 - 3.0, 9.6, 3.6  # the ribs' field: square in front, rounded towards the lead
    back = [(w - c + c * math.sin(math.pi / 2 * k / 3), f1 - c + c * math.cos(math.pi / 2 * k / 3)) for k in range(4)]
    field = [*back, (w, f0), (-w, f0), *((-x, y) for x, y in reversed(back))]
    geo.cut(body, [geo.prism("f", field, "z", h - 0.7, h + 2, None)], mat)
    geo.cut(body, [geo.box("e", (14.6, 8.2, 3), (0, y0 + 15.0, h - 0.5), None, 0)], mat)
    geo.cut(body, [geo.box("s", (2.4, 2.4, 3), (0, y0 + 6.6, h - 0.9), None, 0)], m["groove"])
    p.append(body)
    for i in range(17):
        y = f0 + 0.7 + i * (f1 - f0 - 1.4) / 16
        w = 19.0 if i < 15 else (17.6, 14.6)[i - 15]
        p.append(geo.prism("rib", [(y - 0.42, h - 0.8), (y - 0.24, h), (y + 0.24, h), (y + 0.42, h - 0.8)], "x", -w / 2, w / 2, mat))
    return p, y1


def relief(mat, at, length, r0, r1, rings=4):
    """Ribbed strain relief from y = at onwards."""
    p = [geo.cylinder("relc", r1 * 0.86, at, at + length, "y", mat, (0, 0), 8)]
    for i in range(rings):
        r = r0 + (r1 - r0) * i / max(1, rings - 1)
        y = at + i * length / rings
        p.append(geo.cylinder("rel", r, y, y + length / rings * 0.62, "y", mat, (0, 0), 10))
    return p


def phono_base(m, core):
    """What shows of a phono socket that has its plug in: the rest is inside the plug."""
    return [geo.cylinder("base", 5.2, -0.4, 1.7, "y", m[core], (0, 0), 16), geo.cylinder("barrel", 4.1, 1.6, 3, "y", m["steel"], (0, 0), 10)]


def phono(m, core="red", used=False):
    if used:
        return [geo.cylinder("seat", 6.6, -1, 0.4, "y", m["steel"], (0, 0), 20), *phono_base(m, core)]
    return [geo.cylinder("seat", 6.6, -1, 0.4, "y", m["steel"], (0, 0), 20), *rca(m, 0, 0, 0, 1, core, 5.4)]


def phono_plug(m, band):
    """Moulded phono plug on a socket at y = 0."""
    grip = [geo.xz([(r * math.cos(a * math.pi / 7), r * math.sin(a * math.pi / 7)) for a in range(14)], y) for r, y in ((5.0, 11.0), (5.0, 25.2), (4.2, 26.0))]
    return [geo.cylinder("cup", 4.8, 1.6, 8.0, "y", m["steel"], (0, 0), 14), geo.cylinder("ring", 5.4, 8.0, 11.0, "y", m[band], (0, 0), 14),
            geo.loft("grip", grip, m[band]), geo.cylinder("tail", 2.6, 25.5, 34.0, "y", m["lead"], (0, 0), 10)]  # fmt: skip


def ribbed(m, pins, mat, length, tall=15.0):
    """Moulded cable plug with ribs all round and two cream thumbscrews (Commodore cable 390681).
    Seated on a socket whose face plane is y = 0. Returns (parts, y where its collar ends)."""
    w, _s, flange, _n = DSUB[pins]
    wide = flange + 1.0
    p = [geo.loft("skirt", [geo.xz(dee(w + 1.7, 10.1), y) for y in (3.4, 8.4)], m["steel"])]
    p.append(geo.box("lip", (wide + 4, 3, tall + 1), (0, 9.5, -(tall + 1) / 2), mat, 0))
    e = 11 + length
    n = round((length - 4) / 3.4)
    ys = [(10.5, 0.0)]
    for i in range(n):
        y = 13.4 + i * (length - 4) / n
        ys += [(y, 0.0), (y + 0.05, 0.9), (y + 1.05, 0.9), (y + 1.1, 0.0)]
    ys += [(e - 0.6, 0.0), (e, 0.8)]
    p.append(geo.loft("ribs", [geo.xz(geo.rrect(wide - 2 - 2 * q, tall - 2 * q, 1.4, 1), y) for y, q in ys], mat))
    p.append(geo.cylinder("collar", 7.4, e - 0.5, e + 12, "y", mat, (0, 0), 16, 0.6))
    for s in (-1, 1):
        x = s * (wide / 2 - 5.4)
        p.append(geo.cylinder("neck", 2.6, e - 0.5, e + 2.2, "y", m["steel"], (x, 0), 10))
        ring = [[(x + r * math.cos(t * math.pi / 5), r * math.sin(t * math.pi / 5)) for t in range(10)] for r in (4.2, 3.5)]
        p.append(geo.loft("thumb", [geo.xz(ring[0], e + 2), geo.xz(ring[1], e + 14)], m["cream"]))
    return p, e + 12


def square_power(m):
    """Amiga 500 power socket, centre of the case opening at the origin, tin plate at y = 0: a black
    square with small notches on all four sides, in it a dark block with five slots."""
    ox, oz = 0.8, 1.4  # it sits up and to one side in its opening
    p = [geo.box("tin", (19.4, 1, 19.4), (0, -0.5, -9.7), m["steel"], 0), geo.box("mouth", (13.6, 0.3, 13.6), (ox, 0, oz - 6.8), m["void"], 0),
         geo.box("block", (11.6, 1.4, 11.6), (ox, 0, oz - 5.8), m["dim"], 1.0, 1), geo.box("key", (2.2, 0.2, 2.6), (ox, 0.68, oz + 3.4), m["void"], 0)]  # fmt: skip
    for i in range(4):
        for s in (-1, 1):
            q = -5.1 + i * 3.4
            p.append(geo.box("notch", (1.1, 0.3, 1.1), (ox + q, 0, oz + s * 7.1 - 0.55), m["void"], 0))
            p.append(geo.box("notch", (1.1, 0.3, 1.1), (ox + s * 7.1, 0, oz + q - 0.55), m["void"], 0))
    for x, z, a in ((0, 0, 90), (-3.1, 3.0, -45), (3.1, 3.0, 45), (-3.1, -3.2, 45), (3.1, -3.2, -45)):
        o = geo.move(geo.box("slot", (3.0, 0.2, 1.1), (0, 0, -0.55), m["void"], 0), (0, 0, 0), (0, a, 0))
        p.append(geo.move(o, (ox + x, 0.68, oz + z)))
    return p


def power_plug(m, mat):
    """Its plug: metal square shell, grey body with fine grooves across the top, ribbed strain
    relief. The cable leaves at y = 50."""
    ox, oz = 0.8, 1.4
    p = [geo.box("shell", (12.6, 7, 12.6), (0, 2.6, -6.3), m["steel"], 0.6, 1)]

    def lp(a, b, y):
        return geo.xz(geo.rrect(a, b, 1.6, 2), y)

    body = geo.loft("body", [lp(15.4, 16.2, 4.2), lp(16.4, 17.2, 5.0), lp(16.4, 17.2, 29), lp(14.8, 15.6, 30.6)], mat)
    geo.cut(body, [geo.box("g", (20, 0.8, 2), (0, 8 + i * 1.7, 8.0), None, 0) for i in range(12)], mat)
    return move([*p, body, *relief(mat, 30.2, 20, 6.8, 5.0, 4)], (ox, 0, oz))


def move(parts, loc, rz=0.0):
    for o in parts:
        geo.move(o, loc, (0, 0, rz))
    return parts
