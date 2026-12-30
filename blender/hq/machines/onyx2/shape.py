"""Shapes shared by the parts of the SGI Onyx2 rack. x and z as in the desk frame; y here is the DEPTH from the foremost point of the
rack. Front and rear of the rack are bowed, so most covers are cut from the same plan."""

import math

import geo

from machines.onyx.shape import pan, plate, screws, slab

__all__ = ["bow", "bent_label", "handle", "label", "pan", "plate", "plan", "quarter", "rear_quarter", "ring_of", "screws", "slab", "wall", "xs"]
HALF, DEEP = 370.0, 990.0  # half the width of the rack, its depth
BOW, BACK = 40.0, 25.0  # how far front and rear fall back towards the sides
R = 60.0  # corner radius


def bow(x, k=BOW):
    return k * (x / HALF) ** 2


def xs(a, b, step=40.0):
    n = max(1, round(abs(b - a) / step))
    return [a + (b - a) * i / n for i in range(n + 1)]


def _start(k):
    """Where the bowed front goes over into the corner, and the slope there."""
    px = -HALF + R
    for _ in range(8):
        a = math.atan(2 * k * abs(px) / HALF**2)
        px = -HALF + R - R * math.sin(a)
    return px, a


def quarter(ins, xe, de, k=BOW, step=40.0, seg=6):
    """Open line in plan, `ins` mm inside the rack's outline: from x = -xe along the bowed front, round the left corner, to depth de."""
    px, a0 = _start(k)
    cx, cy = px + R * math.sin(a0), bow(px, k) + R * math.cos(a0)
    r = R - ins
    out = []
    first = cx - r * math.sin(a0)
    if -xe > first:
        out = [(x, bow(x, k) + ins) for x in xs(-xe, first, step)[:-1]]
        angles = [a0 + (math.pi / 2 - a0) * i / seg for i in range(seg + 1)]
    else:
        a0 = math.asin(min(1.0, (cx + xe) / r))
        angles = [a0 + (math.pi / 2 - a0) * i / seg for i in range(seg + 1)]
    out += [(cx - r * math.sin(a), cy - r * math.cos(a)) for a in angles]
    if de > cy + 0.5:
        out.append((cx - r, de))
    return out


def ring_of(ins, thick, xe, de, front=0.0, side=-1, k=BOW, step=40.0):
    """Closed plan of a skin that follows the outline. side 1 is the right-hand corner."""
    outer = quarter(ins, xe, de, k, step)
    inner = quarter(ins + thick, xe, de, k, step)
    return [(-side * x, y + front) for x, y in outer + inner[::-1]]


def rear_quarter(ins, thick, xe, de, side=-1):
    """The same at the rear: de is measured from the rear end."""
    return [(x, DEEP - y) for x, y in ring_of(ins, thick, xe, de, 0.0, side, BACK)]


def plan(ins, front=0.0, step=40.0):
    """The whole outline of the rack, closed."""
    f = quarter(ins, 0, 200, BOW, step)[:-1]
    b = quarter(ins, 0, 200, BACK, step)[:-1]
    f = [(x, y + front) for x, y in f]
    b = [(x, DEEP - y) for x, y in b]
    left = f + b[::-1]
    return left + [(-x, y) for x, y in left[::-1][1:-1]]


def wall(name, x0, x1, z0, z1, d0, d1, mat, r=1.5, step=40.0, k=BOW):
    """Bowed cover from x0 to x1, its face at depth d0 (at x = 0) and its back at d1. z0, z1 may be functions of x."""
    def at(v, x):
        return v(x) if callable(v) else v

    loops = []
    pts = xs(x0, x1, step)
    st = [(pts[0], r), (pts[0] + (r if x1 > x0 else -r), 0.0), *[(p, 0.0) for p in pts[1:-1]], (pts[-1] - (r if x1 > x0 else -r), 0.0), (pts[-1], r)] if r else [(p, 0.0) for p in pts]
    for x, i in st:
        a, b, y0, y1 = at(z0, x) + i, at(z1, x) - i, d0 + bow(x, k) + i, d1 + bow(x, k)
        q = r
        loops.append([(x, y0, a + q), (x, y0, b - q), (x, y0 + q, b), (x, y1, b), (x, y1, a), (x, y0 + q, a)])
    return geo.loft(name, loops, mat)


def label(m, arts, name, w, x, y, z, rear=False, turn=0, h=None):
    from machines.onyx.shape import label as flat

    return flat(m, arts, name, w, x, y, z, rear, turn, h)


def bent_label(m, arts, name, w, x, d, z, off=0.35, nu=6):
    """Print on a bowed front."""
    rect, aspect = arts[name]
    h = w / aspect

    def at(u, v):
        q = x + u * w
        return (q, d + bow(q) - off, z + v * h)

    return geo.wrap_decal("d_" + name, at, m["decal"], rect, nu, 1)


def handle(m, x, y, z, r=11.0, w=7.0, side=1):
    """Black C-shaped pull of a board: a half ring standing out of the panel at the rear, bending round the edge."""
    pts = []
    n = 9
    for i in range(n + 1):
        a = math.radians(-120 + 240 * i / n)
        pts.append((x - side * (r * math.cos(a) * 0.55 - 3), z + r * 1.25 * math.sin(a)))
    t = 4.2
    inner = [(x - side * ((r - t) * math.cos(math.radians(-120 + 240 * i / n)) * 0.55 - 3), z + (r * 1.25 - t) * math.sin(math.radians(-120 + 240 * i / n))) for i in range(n + 1)]
    return geo.prism("board_handle", pts + inner[::-1], "y", y, y + w * 2, m["black"], 0.6, 1)
