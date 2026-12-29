"""Silicon Graphics 540, taken apart: where each part lies on the desk, and the way there. Places are ours, not from a source.

The covers stand upright along the back edge, the small parts lie where the display stands while the machine is whole.
"""

import math

import geo
import pipeline as pl
import ports
from openable import move, turn

FACE_UP = ((0, 1, 0), 90)  # what faced the open side looks up
FRONT_UP = ((1, 0, 0), -90)
OUT = 195.0  # a part whose right side is here has left the tower
AHEAD = -245.0  # the same for what leaves through the front

# id: step, span, way out, middle (x, y), underside, lift on the way, turn
PLACES = {
    "side_cover": (1, (0, 1), (-140, 0, 0), (-280, 472), 0, 30, ((0, 0, 1), 90)),
    "front_cover": (2, (0, 1), (0, -250, 0), (-703, 472), 0, 60, None),
    "shelf_fan": (3, (0, 1), (0, 0, 11), (-580, 98), 0, 20, None),
    "cable_inside": (4, (0, 1), (-190, 0, 0), (-618, 310), 0, 60, FACE_UP),
    "cd_drive": (5, (0, 0.6), None, (-756, -44), 0, 0, None),
    "floppy_drive": (5, (0.4, 1), None, (-756, -44), 42, 0, None),
    "disk_1": (6, (0, 0.6), None, (-746, 128), 0, 160, None),
    "disk_2": (6, (0.2, 0.8), None, (-746, 128), 40, 220, None),
    "disk_3": (6, (0.4, 1), None, (-746, 128), 80, 280, None),
    "cpu_3": (7, (0, 0.4), None, (-433, -39), 0, 0, None),
    "cpu_2": (7, (0.15, 0.55), None, (-283, -39), 0, 0, None),
    "cpu_1": (7, (0.5, 0.9), None, (-433, -39), 43, 0, None),
    "cpu_0": (7, (0.6, 1), None, (-283, -39), 43, 60, None),
    "regulators": (8, (0, 1), None, (-126, 275), 0, 60, FACE_UP),
    "video_option": (9, (0, 1), (0, -71, 0), (-418, 130), 0, 40, None),
    "power_supply": (10, (0, 1), (0, -58, 0), (-338, 308), 0, 0, None),
    "memory": (11, (0, 1), None, (-602, -102), 0, 0, FACE_UP),
    "panel_card": (12, (0, 1), (0, -62, 0), (-160, 60), 0, 0, FACE_UP),
    "front_fans": (13, (0, 1), None, (78, 227), 0, 0, FRONT_UP),
}


def turned(v, axis, deg):
    k, t = geo.Vector(axis).normalized(), math.radians(deg)
    return v * math.cos(t) + k.cross(v) * math.sin(t) + k * k.dot(v) * (1 - math.cos(t))


def box(v):
    return ([f(c[i] for c in v) for i in range(3)] for f in (min, max))


def way(name, obs):
    """Out of the tower, up, sideways while it turns, and down to its place."""
    step, (p0, p1), first, (x, y), under, lift, spin = PLACES[name]
    v = [geo.Vector(q.co) for o in obs for q in o.data.vertices]
    lo, hi = box(v)
    mid = geo.Vector([(p + q) / 2 for p, q in zip(lo, hi, strict=True)])
    went = geo.Vector(first or (0, 0, 0))
    moves = [went] if first else []
    if name.endswith("_drive"):
        moves.append(geo.Vector((0, AHEAD - hi[1], 0)))
    elif name != "front_cover" and hi[0] + went[0] > OUT:
        moves.append(geo.Vector((OUT - hi[0] - went[0], 0, 0)))
    if lift:
        moves.append(geo.Vector((0, 0, lift)))
    went = sum(moves, geo.Vector((0, 0, 0)))
    low = min(turned(c - mid, *spin)[2] for c in v) + mid[2] if spin else lo[2]
    # sideways first, then back or forward, so that nothing sweeps into the tower
    side = geo.Vector((x - mid[0] - went[0], 0, 0))
    back = geo.Vector((0, y - mid[1] - went[1], 0))
    moves += [side, back, geo.Vector((0, 0, under - low - went[2]))]
    size = [max(q.length, 60) for q in moves]
    at, out = 0.0, []
    for q, s in zip(moves, size, strict=True):
        span = [p0 + (p1 - p0) * t / sum(size) for t in (at, at + s)]
        out.append(move(step, tuple(q), span))
        if q is side and spin:
            out.append(turn(step, tuple(mid), spin, span=span))
        at += s
    return out


def display_lead(obs):
    """The display is put away while the machine is open: its lead lies on the desk with a plug like the one in the tower."""
    lead = max(
        (o for o in obs if o.name.startswith("lead")),
        key=lambda o: max(q.co[2] for q in o.data.vertices) - 900 * (min(q.co[0] for q in o.data.vertices) > -100),
    )
    mat = lead.data.materials[0]
    plug = next(o for o in obs if o.name.startswith("lcdplug"))
    (x0, y0, z0), (x1, y1, z1) = box([q.co for q in plug.data.vertices])
    x, z = (x0 + x1) / 2, (z0 + z1) / 2
    path = [(x, y1 - 1, z), (x - 2, y1 + 16, z - 16), (x - 10, y1 + 26, 190), (x - 34, y1 + 24, 16), (x - 90, y1 + 10, 4.4), (212, 352, 4.4), (180, 372, 5), (150, 376, 5)]  # fmt: skip
    body = [(33, 9.5, 2, 0), (33, 9.5, 2, 16), (28, 9, 3, 22), (12, 9, 4, 27), *ports.relief(9, 27, 42, 3, 7.4)]
    end = geo.move(ports.grip("lcdplug", body, mat), (108, 376, 5), (0, 0, -90))
    new = [geo.tube("lead", path, 3.6, mat, 7, 5), end]
    colour = tuple(lead.data.uv_layers["art"].data[0].uv)  # its place on the sheet of plain colours
    for o in new:
        for q in pl.layer(o.data, "art").data:
            q.uv = colour
    return [o for o in obs if o is not lead] + new
