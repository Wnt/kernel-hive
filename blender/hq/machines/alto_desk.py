"""Alto desk mates: Microswitch keyboard, five-key keyset, Hawley mouse, and the cables."""

import math

import geo
import keyboard as kb
from machines import alto_art
from machines.alto_cabinet import tint, turned

U = kb.U
# --- keyboard: x from the middle, y from the front edge, z from the table -------------
KW, KD = 431.8, 177.0
X0 = -155.0  # left edge of ESC
SLOPE = math.degrees(math.atan2(22.0, 116.0))
ROW0 = 114.3  # y of the top edge of the first row
PROF = [(6.5, 9.5), (4.6, 51), (121, 73), (133, 71.6), (136, 53.5), (170, 48), (177, 40), (177, 13), (172, 9.5)]


def deck(y):
    return 51 + (y - 4.6) * 22 / 116.4


def flank(y):
    """Half the width: the sides draw in towards the rear."""
    return 216.0 - max(0, y - 5) * 0.158


def swept(name, prof, mat, less=0.0):
    return geo.loft(name, [[geo.Vector((s * (flank(y) - less), y, z)) for y, z in prof] for s in (-1, 1)], mat)


def lay(ob):
    return geo.move(ob, (0, ROW0, deck(ROW0)), (SLOPE, 0, 0))


def grow(pts, d):
    """Outline moved out by d; its corners are all square."""
    out, n = [], len(pts)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, pts[1:] + pts[:1], strict=True))
    s = 1 if area > 0 else -1
    for i, p in enumerate(pts):
        a, b = geo.Vector(p) - geo.Vector(pts[i - 1]), geo.Vector(pts[(i + 1) % n]) - geo.Vector(p)
        a, b = a.normalized(), b.normalized()
        if abs(a.x * b.y - a.y * b.x) < 1e-6:
            na = geo.Vector((a.y, -a.x)) * s
            out.append((p[0] + na.x * d, p[1] + na.y * d))
            continue
        na, nb = geo.Vector((a.y, -a.x)) * s, geo.Vector((b.y, -b.x)) * s
        out.append((p[0] + (na.x + nb.x) * d, p[1] + (na.y + nb.y) * d))
    return out


def keyboard(m, arts):
    c = m["case"]
    ob = swept("kcase", PROF, c)
    geo.bevel(ob, 2.6, 3, 25)
    geo.cut(ob, [swept("s", [(9.5, 0), (7.6, 48.5), (121, 70), (130, 68.8), (133, 50.6), (169, 45), (174, 38.5), (174, 0)], None, 3.0)], c)
    hole = grow([((x * U + X0), y * U) for x, y in alto_art.outline()], 0.9)
    geo.cut(ob, [lay(geo.prism("s", hole, "z", -9, 12, None))], m["black"])
    plate = lay(geo.box("kplate", (372, 118, 1.5), (0, -47, -11.5), m["black"], 0))
    foot = geo.loft("kbase", [[geo.Vector((x, y, z)) for x, y in ((-209, 12), (209, 12), (184, 172), (-184, 172))] for z in (0.8, 10.5)], m["black"])
    parts = [ob, plate, foot]
    parts += tint(m, arts, "rubber", *(geo.cylinder("kfoot", 7, 0, 2, "z", None, (x, y), 14) for x in (-180, 180) for y in (28, 158)))
    ks = [k for k, _ in alto_art.keys()]
    kb.assign(ks, arts["keys"])
    for k in ks:
        k.x += X0
    shape = {0: (0.2, 0), 1: (0, 0), 2: (0, 0), 3: (0, 0), 4: (-2.0, 0)}
    for tone in "ab":
        some = [k for k in ks if k.tone == tone]
        cap = kb.caps("caps_" + tone, some, {tone: m["key"]}, arts["keys"]["white"][tone], alto_art.TOPCUT, 18.0, 0.5, shape, 2.0, False, 2, False)
        geo.move(cap, (0, 0, -8.0))
        parts.append(lay(cap))
    return parts


# --- keyset: x from the middle, y from the front edge ---------------------------------


def keyset(m, arts):
    c = m["case"]
    w, d = 149.4, 147.6
    prof = [(0, 1.8), (0, 12.5), (86, 13.5), (90, 15.5), (96, 38.1), (d, 38.1), (d, 1.8)]
    ob = geo.prism("ktray", prof, "x", -w / 2, w / 2, c)
    for s in (-1, 1):  # the sides draw in a little towards the front
        geo.cut(ob, [geo.prism("s", [(s * (w / 2 - 2.2), -5), (s * (w / 2 + 9), -5), (s * (w / 2 + 9), 88), (s * w / 2, 88)], "z", -5, 60, None)], c)
    geo.bevel(ob, 1.1, 2, 35)
    geo.cut(ob, [geo.box("s", (138, 91, 60), (0, 50.5, 6.5), None, 1.2, 2)], c)
    geo.cut(ob, [geo.box("s", (140.2, 90, 60), (0, 134.2, 6.5), None, 0)], c)
    lid = geo.prism("kslid", [(88.5, 20.5), (88.5, 35.5), (91, 38.0), (d - 0.3, 38.0), (d - 0.3, 6.5), (d - 2.5, 6.5), (d - 2.5, 35), (92, 35), (90.6, 20.5)], "x", -69.4, 69.4, c)
    geo.bevel(lid, 0.6, 2, 35)
    parts = [ob, lid]
    # black foam lies between the bars only: the painted pan shows at the sides, in front and as four tabs at the hinge
    parts += tint(m, arts, "foam", *(geo.box("foam", (11, 71.5, 2.4), ((i - 1.5) * 26.4, 49.7, 6.4), None, 0) for i in range(4)))
    for i in range(-2, 3):
        key = geo.prism("kskey", [(10, 11.5), (10, 16.6), (11.6, 17.4), (112, 25.5), (112, 18)], "x", i * 26.4 - 9.65, i * 26.4 + 9.65, None)
        geo.bevel(key, 0.7, 2, 35)
        parts += tint(m, arts, "key", key)
    feet = [geo.cylinder("ksfoot", 6.4, 0, 2.2, "z", None, (x, y), 16) for x in (-62, 62) for y in (12, 136)]
    return [*parts, *tint(m, arts, "rubber", *feet)]


# --- mouse: palm end at y = 0, cable end at y = 82.6 ----------------------------------


def mouse(m, arts):
    def ring_at(z, side, front, rear):
        """Plan outline: barrel sides, gently bowed palm end, narrower cable end."""
        out, n = [], 10
        for i in range(n + 1):
            t = i / n
            y = front + (rear - front) * t
            out.append((side * (0.87 + 0.13 * math.sin(math.pi * min(1, 0.12 + t * 0.86)) ** 0.8 - 0.05 * t), y))
        right = out
        left = [(-x, y) for x, y in reversed(out)]
        bow = [(x * right[0][0] / 3, front - 2.0 * (1 - (x / 3) ** 2)) for x in (-2, -1, 0, 1, 2)]
        far = [(-x * right[-1][0] / 3, rear + 1.0 * (1 - (x / 3) ** 2)) for x in (-2, -1, 0, 1, 2)]
        return [geo.Vector((x, y, z(y) if callable(z) else z)) for x, y in [*bow, *right, *far, *left]]

    def crown(y):
        return 31.8 - max(0, y - 8) ** 1.15 * 0.056

    ob = geo.loft("mouse", [ring_at(0.8, 26.9, 2, 81.6), ring_at(3, 26.9, 2.0, 81.6), ring_at(crown, 23.6, 9.5, 78.5)], None)
    geo.bevel(ob, 1.7, 3, 28)
    parts = tint(m, arts, "mouse", ob)
    sl = math.degrees(math.atan2(crown(74) - crown(50), 24))
    for i in (-1, 0, 1):
        loops = [geo.xy(geo.rrect(12.6 - 2 * a, 29.5 - 2 * a, 5.9 - a, 5), h) for a, h in ((0, -2), (0, 0.7), (0.6, 1.4), (1.9, 2.0), (3.6, 2.3))]
        b = geo.loft("mbutton", loops, None)
        geo.move(b, (i * 12.65, 60.3, crown(60.3) - 0.2), (sl, 0, 0))
        parts += tint(m, arts, "key", b)
    return parts


# --- cables --------------------------------------------------------------------------


def hood(m, arts, x, z, y, w, h, name="plug"):
    """Grey junction shell over a D plug: stepped body, cable leaving downward at the end."""
    body = geo.loft(name, [geo.xz(geo.rrect(a, b, 1.6, 3, x, z), y + d) for a, b, d in
                           ((w, h, 6.2), (w, h, 20), (w * 0.72, h, 33), (w * 0.42, h * 0.95, 40), (w * 0.42, h * 0.95, 48))], None)  # fmt: skip
    geo.bevel(body, 0.8, 2, 35)
    lock = geo.box("lock", (w + 11, 1.6, h - 1), (x, y + 6.6, z - h / 2 + 0.5), m["steel"], 0.4, 1)
    return [*tint(m, arts, "plug", body), lock]


def run(pts, soft=9.0, bend=6.5, far=70.0):
    """Smooth path of a cord through pts: rounded corners, points close in the bends (`bend` degrees each) and far apart on the straights."""
    p = [geo.Vector(q) for q in pts]
    p = [p[0] * 2 - p[1], *p, p[-1] * 2 - p[-2]]
    path = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:], strict=False):  # centripetal Catmull-Rom, a point a millimetre
        t1 = (b - a).length ** 0.5
        t2 = t1 + (c - b).length ** 0.5
        t3 = t2 + (d - c).length ** 0.5
        n = max(2, int((c - b).length))
        for i in range(n):
            t = t1 + (t2 - t1) * i / n
            u = a.lerp(b, t / t1), b.lerp(c, (t - t1) / (t2 - t1)), c.lerp(d, (t - t2) / (t3 - t2))
            v = u[0].lerp(u[1], t / t2), u[1].lerp(u[2], (t - t1) / (t3 - t1))
            path.append(v[0].lerp(v[1], (t - t1) / (t2 - t1)))
    path.append(p[-2])
    k = int(2.5 * soft)
    ws = [math.exp(-0.5 * (i / soft) ** 2) for i in range(-k, k + 1)]
    ends = [path[0] * 2 - path[i] for i in range(k, 0, -1)], [path[-1] * 2 - path[-1 - i] for i in range(1, k + 1)]
    q = [*ends[0], *path, *ends[1]]
    path = [sum((q[i + j] * w for j, w in enumerate(ws)), geo.Vector((0, 0, 0))) / sum(ws) for i in range(len(path))]
    out, last, turn = [path[0]], 0, 0.0
    for i in range(1, len(path) - 1):
        turn += math.degrees((path[i] - path[i - 1]).angle(path[i + 1] - path[i], 0))
        if turn > bend or (path[i] - out[-1]).length > far:
            out.append(path[i])
            last, turn = i, 0.0
    if len(path) - 1 - last < 4 and len(out) > 1:
        out.pop()
    return [*out, path[-1]]


PATHS = []  # (points, radius) of every cord made, for the far version


def round_wire(name, pts, r, mat, n=8, bend=5.5, soft=9.0):
    PATHS.append((pts, r))
    ob = geo.tube(name, run(pts, soft, bend), r, mat, n, 1)
    geo.shade(ob, math.radians(75))
    return ob


def nema(m, arts, x, y, z):
    """Grounded mains plug lying on the floor, blades to the rear."""
    body = geo.loft("mains", [geo.xz(geo.rrect(a, b, r, 4, x, z), y + d) for a, b, r, d in
                              ((9, 9, 4.4, 0), (12, 11, 5, 10), (24, 21, 7, 20), (27, 25, 8, 38), (27, 25, 8, 44))], None)  # fmt: skip
    geo.bevel(body, 0.8, 1, 40)
    blades = [geo.box("blade", (1.6, 17, 6.4), (x + s * 6.35, y + 52, z), m["steel"], 0.3, 1) for s in (-1, 1)]
    blades.append(geo.cylinder("pin", 2.4, y + 43, y + 64, "y", m["steel"], (x, z - 6), 10, 0.8))
    return [*tint(m, arts, "grey", body), *blades]


__all__ = ["hood", "keyboard", "keyset", "mouse", "nema", "round_wire", "run", "turned"]
