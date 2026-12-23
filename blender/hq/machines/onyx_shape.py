"""Shapes shared by the parts of the SGI Onyx rack. x and z as in the desk frame; y here is the DEPTH from the front of the doors."""

import geo
import ports
from machines.es40_front import uv
from machines.es40_rear import holed

__all__ = ["arc", "belt", "captive", "dee", "hinge_door", "hinge_frame", "holed", "label", "pan", "plate", "print_on", "screws", "slab", "tray", "turn", "uv"]
W, R = 345.0, 24.0  # half the width of the rack, corner radius of the doors


def outline(off, back, seg=5):
    """The door's plan, `off` mm inside its surface, open at the back."""
    import math

    r, x, y = max(R - off, 1.0), W - off, off
    left = [(-x + r - r * math.cos(math.pi / 2 * i / seg), y + r - r * math.sin(math.pi / 2 * i / seg)) for i in range(seg + 1)]
    return [(-x, back), *left, *[(-a, b) for a, b in reversed(left)], (x, back)]


def belt(name, z0, z1, t, mat, back=140.0, r=1.6):
    """Part of a door that runs round the front and both sides, `t` thick, its outer edges rounded."""
    inner = outline(t, back)[::-1]
    loops = [geo.xy([*outline(d, back), *inner], z) for d, z in ((r, z0), (0, z0 + r), (0, z1 - r), (r, z1))]
    return geo.loft(name, loops, mat)


def dee(name, z0, z1, off, mat, back=140.0):
    """Floor or lid that closes a door."""
    return geo.prism(name, outline(off, back), "z", z0, z1, mat)


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=2):
    x0, x1 = sorted((x0, x1))
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)


def pan(name, a, b, c, d, at, deep, mat, axis="y", sign=-1, t=1.2, r=2.0, corner=2.0, seg=2):
    """Sheet or cover with its edges folded back: face a..b by c..d at `at`, looking along `sign` of `axis`; hollow behind."""
    def loop(inset, back):
        pts = geo.rrect(b - a - 2 * inset, d - c - 2 * inset, max(corner - inset, 0.3), seg, (a + b) / 2, (c + d) / 2)
        v = at - sign * back
        return geo.xz(pts, v) if axis == "y" else geo.yz(pts, v)

    st = [(t + r, t), (t, t + r), (t, deep), (0, deep), (0, r), (r * 0.3, r * 0.3), (r, 0)]
    return geo.loft(name, [loop(i, k) for i, k in st], mat)


def plate(name, a, b, c, d, y0, y1, r, mat, seg=3):
    """Flat plate with rounded corners."""
    return geo.prism(name, geo.rrect(b - a, d - c, r, seg, (a + b) / 2, (c + d) / 2), "y", y0, y1, mat)


def tray(name, x, y0, y1, z0, z1, deep, mat):
    """Pocket in the right side wall, open towards +x."""
    return geo.join([slab(name, x - deep - 2, x - deep, y0 - 2, y1 + 2, z0 - 2, z1 + 2, mat), slab(name, x - deep, x, y0 - 2, y0, z0 - 2, z1 + 2, mat),
                     slab(name, x - deep, x, y1, y1 + 2, z0 - 2, z1 + 2, mat), slab(name, x - deep, x, y0, y1, z0 - 2, z0, mat), slab(name, x - deep, x, y0, y1, z1, z1 + 2, mat)], name)  # fmt: skip


def label(m, arts, name, w, x, y, z, rear=False, turn=0, h=None):
    """Print of the decal sheet, `w` wide, facing the front or the rear; turn=1 reads downwards."""
    rect, aspect = arts[name]
    s = -1 if rear else 1
    right, up = ((s, 0, 0), (0, 0, 1)) if not turn else ((0, 0, -1), (s, 0, 0))
    return geo.decal("d_" + name.replace(" ", "_").lower(), w, h or w / aspect, (x, y, z), right, up, m["decal"], rect)


def print_on(ob, rect, box):
    return uv(ob, rect, box)


def screws(m, spots, y, r=3.0, h=1.6, rear=False, n=10, arts=None):
    """Pan-head screws; with `arts` they get a printed cross."""
    out = []
    s = 1 if rear else -1
    for x, z in spots:
        c = ports.circle
        out.append(ports.turned("screw", [(c(r, n), y - s * 0.2), (c(r, n), y + s * h * 0.5), (c(r * 0.6, n), y + s * h)], m["steel"], x, z, False, True))
        if arts:
            out.append(geo.decal("d_cross", r * 1.25, r * 1.25, (x, y + s * (h + 0.06), z), (-s, 0, 0), (0, 0, 1), m["decal"], arts["cross"][0]))
    return out


def turn(parts, x, y, z, deg=90):
    """Stand a connector on end."""
    for p in parts:
        geo.move(p, (0, 0, 0), (0, deg, 0), (x, y, z))
    return parts


def arc(x, z, r, a0, a1, n):
    import math

    return [(x + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)), z + r * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


def captive(m, arts, x, z, y, rear=False, r=8.5, n=12):
    """Captive screw in its dished washer."""
    c, s = ports.circle, 1 if rear else -1
    rings = [(r, 0.2), (r * 0.93, 1.3), (r * 0.62, 0.7), (r * 0.52, 2.4), (r * 0.4, 3.1)]
    return [ports.turned("captive", [(c(a, n), y + s * d) for a, d in rings], m["steel"], x, z, False, True),
            geo.decal("d_cross", r * 0.66, r * 0.66, (x, y + s * 3.2, z), (-s, 0, 0), (0, 0, 1), m["decal"], arts["cross"][0])]  # fmt: skip


# The cast hinges. Turning line: 3 mm inside the skin and just before the post, so that the door's edge rolls clear of the frame.
# `side` -1 is the left front post, 1 the rear post; t is the distance from the turning line into the door.
HINGE = {-1: (342.0, 144.5, -1, 3.6, 6.5, -5.1), 1: (343.0, 1182.0, 1, 1.6, 3.5, -3.8)}  # x, depth, way into the door, knuckle radius, first t of the leaf, t of the post


def _block(m, side, a, b, t0, t1, z0, z1, mat="alu", r=0.0):
    x, d, way, *_ = HINGE[side]
    q = sorted((d + way * t0, d + way * t1))
    return slab("hinge", side * a, side * b, *q, z0, z1, m[mat], r)


def hinge_door(m, side, z):
    """Door half: ribbed casting on the inside of the side wall, its long upper part reaching out to the knuckle."""
    x, d, way, r, t0, _ = HINGE[side]
    out = [_block(m, side, 334, 331, t0 - 1, t0 + 48 if side < 0 else t0 + 31, z - 33, z + 33, "black")]
    long, short = (t0 + 44, t0 + 30) if side < 0 else (t0 + 30, t0 + 22)
    out += [_block(m, side, 331, 323, t0, long, z + 4, z + 31), _block(m, side, 331, 323, t0, short, z - 31, z + 4), _block(m, side, 339, 323, -2.4 if side < 0 else -2.0, t0, z + 6, z + 29)]
    if side > 0:
        out.append(_block(m, side, 339.5, 339, -2.0, t0, z + 6, z + 29, "black"))
    for a, b, e, f in ((t0, long, z + 28.5, z + 31), (t0, long, z + 4, z + 6.5), (t0, t0 + 2.5, z + 6.5, z + 28.5), (long - 2.5, long, z + 6.5, z + 28.5), (t0, short, z - 31, z - 28.5), (t0, t0 + 2.5, z - 28.5, z + 4), (short - 2.5, short, z - 28.5, z + 4)):
        out.append(_block(m, side, 323, 320.5, a, b, e, f))
    out.append(_block(m, side, 323, 321.5, t0 + 9, short - 9, z - 14, z + 4))
    for q, h in ((long - 11, z + 17.5), (short - 11, z - 21)):  # sunk bolts
        out.append(geo.cylinder("hinge_bolt", 4.2, *sorted((side * 323.2, side * 322.4)), "x", m["black"], (d + way * q, h), 10))
    return [*out, geo.cylinder("hinge_knuckle", r, z + 5.5, z + 29.5, "z", m["alu" if side < 0 else "black"], (side * x, d), 12)]


def hinge_frame(m, side, z):
    """Frame half: plate with three ribs and two sunk bolts, and the arm with the lower knuckle."""
    x, d, way, r, _, back = HINGE[side]
    out = [_block(m, side, 311, 272, back, back + 3, z - 31, z + 31), _block(m, side, 340, 311, back, 2.4 if side < 0 else 1.6, z - 20, z + 3)]
    for a, b in ((9, 31), (-5, 5), (-31, -9)):
        out.append(_block(m, side, 301, 272.5, back + 2.5, back + 6.5, z + a, z + b))
    out += [_block(m, side, 301, 273, back + 2.9, back + 3.2, z + a, z + b, "edge") for a, b in ((5, 9), (-9, -5))]  # shadow between the ribs
    out += [_block(m, side, 311, 308.5, back + 2.5, back + 6.5, z - 31, z + 31)]
    s = 1 if side > 0 else -1
    y = d + way * (back + 6.5)
    for h in (z - 20, z + 20):
        out.append(geo.cylinder("hinge_bolt", 6.0, *sorted((y - s * 0.3, y + s * 0.2)), "y", m["black"], (side * 286, h), 10))
    out += screws(m, [(side * 286, z - 20), (side * 286, z + 20)], y + s * 0.2, 4, 1.2, side > 0, 10)
    if side > 0:  # rack-ronyx.jpg shows no bright metal in the gap before the rear door
        out.append(_block(m, side, 340.5, 340, back, 1.6, z - 20, z + 3, "black"))
    return [*out, geo.cylinder("hinge_knuckle", r, z - 20, z + 5, "z", m["alu" if side < 0 else "black"], (side * x, d), 12)]
