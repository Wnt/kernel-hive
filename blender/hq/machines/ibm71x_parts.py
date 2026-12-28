"""Works that the IBM 711 card reader and the IBM 716 printer share: sheets, casters, relays, cams, fuses and plugboards.

Both are built like IBM's accounting machines of the 1950s: a frame of angle iron with covers hung on it, wire contact relays on
gates, cam contacts on shafts, and a control panel that the user wires. Units and axes as in geo.py.
"""

import math
import random

import geo
from machines import ibm7094_ink as ink
from machines.ibm7094_kit import K

FLAT = {
    "paint": ("#4c4a47", 0.55, 0.05), "paint2": ("#42403e", 0.55, 0.05), "steel": ("#858683", 0.45, 0.7), "chrome": ("#c9cac8", 0.16, 0.9), "void": ("#0b0b0c", 0.9, 0.0),
    "black": ("#18181a", 0.42, 0.0), "crackle": ("#202022", 0.7, 0.0), "frame": ("#3a3a3a", 0.6, 0.1), "rubber": ("#1b1b1c", 0.75, 0.0), "zinc": ("#a9aaa5", 0.45, 0.4),
    "bakelite": ("#2a211c", 0.45, 0.0), "white": ("#dcd8ca", 0.45, 0.0), "cream": ("#cfc6a8", 0.5, 0.0), "card": ("#d9c9a0", 0.7, 0.0), "loom": ("#2b2723", 0.85, 0.0),
    "wire": ("#8d8676", 0.7, 0.0), "wire_w": ("#c9c3b2", 0.65, 0.0), "copper": ("#9a5f3a", 0.45, 0.5), "brass": ("#a98f55", 0.35, 0.7), "alu": ("#c3c4c1", 0.38, 0.6),
    "motor": ("#26272a", 0.5, 0.15), "key": ("#1a1a1c", 0.3, 0.0), "lamp_w": ("#c9c4b2", 0.35, 0.0), "lamp_r": ("#8c2f2c", 0.35, 0.0), "grey": ("#77766f", 0.5, 0.1),
    "glass": ("#9aa19d", 0.12, 0.1), "paper": ("#e6e3d6", 0.8, 0.0), "belt": ("#19191a", 0.75, 0.0), "gear": ("#8f918e", 0.35, 0.65), "cable": ("#6b6c69", 0.7, 0.0),
}  # fmt: skip


# --- artwork ----------------------------------------------------------------


def key(words, w, h, k, ground, figure):
    p = ink.Pic(w, h, k, ground)
    lines = words.split("/")
    for i, t in enumerate(lines):
        p.text(w / 2, h / 2 + (i - (len(lines) - 1) / 2) * 4.4, t, 2.5, figure)
    return p.done()


def keywords(s, keys, lamps, white=("selected", "ready")):
    """The words on the keys and on the lamps of one machine."""
    for n, w in keys.items():
        s.add(f"key_{n}", key(w, 35, 40, 6, "#1b1b1d", "#d8d6cc"), 0.3)
    for n, w in lamps.items():
        pale = n in white
        s.add(f"lamp_{n}", key(w, 31, 36, 6, "#c9c4b2" if pale else "#8c2f2c", "#3a3833" if pale else "#2a1513"), 0.35)


def plugboard(k, w, h, cols, rows, seed, frames=()):
    """A control panel with its jumper wires: hubs in white rings on black."""
    rnd = random.Random(seed)
    p = ink.Pic(w, h, k, "#191817")
    q = p.k
    dx, dy = (w - 12) / (cols - 1), (h - 14) / (rows - 1)
    at = lambda c, r: (6 + dx * c, 7 + dy * r)  # noqa: E731
    for x0, y0, x1, y1 in frames:
        p.d.rectangle(
            [v * q for v in (x0 * w, y0 * h, x1 * w, y1 * h)], outline=ink.rgb("#9b968a"), width=max(1, round(0.35 * q))
        )
    for r in range(rows):
        for c in range(cols):
            x, y = at(c, r)
            for s, f in ((1.75, "#cfcabd"), (1.25, "#0a0a0a")):
                p.d.ellipse([(x - s) * q, (y - s) * q, (x + s) * q, (y + s) * q], fill=ink.rgb(f))
    for _ in range(round(cols * rows * 0.16)):
        a, b = at(rnd.randrange(cols), rnd.randrange(rows)), at(rnd.randrange(cols), rnd.randrange(rows))
        sag = rnd.uniform(4, 16)
        pts = []
        for i in range(17):
            t = i / 16
            pts.append(((a[0] + (b[0] - a[0]) * t) * q, (a[1] + (b[1] - a[1]) * t + sag * 4 * t * (1 - t)) * q))
        c = rnd.choice(("#b7352c", "#c9a233", "#3d6b9e", "#4c8250", "#cfcabd", "#6d4a36"))
        p.d.line(pts, fill=ink.rgb(c), width=round(1.5 * q), joint="curve")
    return p.done()


def relay(k, n, w=22, h=30):
    """Front of a wire contact relay with its number, as they were written on them by hand."""
    p = ink.Pic(w, h, k, "#c8c2ad")
    p.rect(0, 0, w, 2.6, "#1d1b19")
    p.rect(0, h - 4, w, h, "#1d1b19")
    p.text(w / 2, h * 0.46, n, 5.2, "#2c2a28", face="Barlow-Medium.ttf")
    return p.done()


def contacts(k, n, w=10, h=40):
    """One strip of contact terminals with screws."""
    p = ink.Pic(w * n, h, k, "#2b2622")
    q = p.k
    for i in range(n):
        p.rect(i * w + 1.2, 2, i * w + w - 1.2, h - 2, "#b9b19a")
        for y in (0.2, 0.5, 0.8):
            c, s = (i + 0.5) * w, 2.3
            p.d.ellipse([(c - s) * q, (y * h - s) * q, (c + s) * q, (y * h + s) * q], fill=ink.rgb("#77756c"))
            p.rect(c - 1.8, y * h - 0.3, c + 1.8, y * h + 0.3, "#2b2a28")
    return p.done()


def pins(k, w, h, cols, rows):
    p = ink.Pic(w, h, k, "#33312e")
    q = p.k
    for r in range(rows):
        for c in range(cols):
            x, y, s = (c + 0.5) * w / cols, (r + 0.5) * h / rows, 0.9
            p.d.ellipse([(x - s) * q, (y - s) * q, (x + s) * q, (y + s) * q], fill=ink.rgb("#a9a28c"))
    return p.done()


def shared(s):
    """The pictures that both machines use, on the sheet of either."""
    for i in range(8):
        s.add(f"relay_{i}", relay(3, 18 + 31 * i), 0.5)
    s.add("contacts", contacts(3, 12), 0.5)
    s.add("pins", pins(3, 74, 200, 8, 24), 0.5)


# --- mesh -------------------------------------------------------------------


def arc(cy, cz, r, a0, a1, n):
    """Points (y, z) round (cy, cz); degrees from straight up towards the front."""
    return [
        (
            cy - r * math.sin(math.radians(a0 + (a1 - a0) * i / n)),
            cz + r * math.cos(math.radians(a0 + (a1 - a0) * i / n)),
        )
        for i in range(n + 1)
    ]


def band(k, path, x0, x1, col, rect=None, back=True):
    """Sheet along the path (y, z) from x0 to x1, its face to the left hand of one who walks the path as seen from +x."""
    a = k._add([(x0, y, z) for y, z in path])
    b = k._add([(x1, y, z) for y, z in path])
    run = [0.0]
    for p, q in zip(path, path[1:], strict=False):
        run.append(run[-1] + math.dist(p, q))
    for i in range(len(path) - 1):
        uv = col
        if rect:
            u0, v0, u1, v1 = k.rects[rect][0]
            t0, t1 = (v1 + (v0 - v1) * run[j] / run[-1] for j in (i, i + 1))
            uv = [(u0, t0), (u0, t1), (u1, t1), (u1, t0)]
        k.poly([a + i, a + i + 1, b + i + 1, b + i], uv)
        if back:
            k.poly([b + i, b + i + 1, a + i + 1, a + i], col)


def sheet(k, path, x0, x1, t, col):
    """Bent sheet metal `t` thick: the outer path (y, z), going from the top rear forwards and down, and one inside it."""
    inner = []
    for i, p in enumerate(path):
        a, b = path[max(i - 1, 0)], path[min(i + 1, len(path) - 1)]
        d = math.dist(a, b) or 1
        inner.append((p[0] - (b[1] - a[1]) / d * t, p[1] + (b[0] - a[0]) / d * t))
    k.ex([*path, *inner[::-1]], x0, x1, col)


def caster(k, x, y, r=38, turn=0.0):
    """Double-wheeled swivel caster under a base plate at z = 2 r + 6."""
    k.at(x, y, 0, rz=turn)
    for s in (-1, 1):
        k.tube([(r - 3, s * 13 - 9), (r, s * 13 - 6), (r, s * 13 + 6), (r - 3, s * 13 + 9)], "rubber", "x", 20)
    k.at(x, y, r, rz=turn)
    keep = k.m
    for s in (-1, 1):
        k.m = keep
        k.slab(s * 25 - 1.5, s * 25 + 1.5, -14, 14, -10, r + 4, "zinc")
    k.at(x, y, r, rz=turn)
    k.tube([(7, -28), (7, 28)], "steel", "x", 10)
    k.at()


def wheel(k, x, y, z, r, w, col="gear", holes=5, n=36):
    """Gear or pulley on an x shaft, its spokes drawn as dark round holes on both faces."""
    k.at(x, y, z)
    k.tube([(r - 1, 0), (r, 0.6), (r, w - 0.6), (r - 1, w)], col, "x", n)
    k.tube([(r * 0.2, -3), (r * 0.2, w + 3)], "steel", "x", 14)
    for i in range(holes):
        a = 2 * math.pi * i / holes
        k.at(x, y + r * 0.58 * math.cos(a), z + r * 0.58 * math.sin(a)).tube(
            [(r * 0.24, -0.4), (r * 0.24, w + 0.4)], "void", "x", 16
        )
    k.at()


def cams(k, x0, x1, y, z, n, r=26, seed=1):
    """A shaft with cams, each with its follower and contact strip above it."""
    rnd = random.Random(seed)
    k.at(0, y, z).tube([(6, x0 - 14), (6, x1 + 14)], "steel", "x", 10)
    d = (x1 - x0) / n
    for i in range(n):
        x = x0 + d * (i + 0.5)
        k.at(x, y, z, rx=rnd.uniform(0, 360))
        k.tube([(r * rnd.uniform(0.86, 1), -d * 0.2), (r, d * 0.2)], "bakelite", "x", 14)
        k.at(x, y, z)
        k.slab(-d * 0.3, d * 0.3, r + 1, r + 7, -8, 34, "white")
        k.slab(-d * 0.18, d * 0.18, r + 7, r + 9, 4, 32, "copper")
    k.at()


def relays(k, x0, x1, z0, z1, n, seed=0, depth=34, first=0):
    """A row of wire contact relays on the face y = 0 of the frame `k` stands in, looking to -y."""
    d = (x1 - x0) / n
    for i in range(first, n):
        a, b = x0 + d * i + 0.8, x0 + d * (i + 1) - 0.8
        k.slab(a, b, -depth, 0, z0, z1, "bakelite")
        n0 = k._add([(a, -depth - 0.4, z0), (b, -depth - 0.4, z0), (b, -depth - 0.4, z1), (a, -depth - 0.4, z1)])
        u0, v0, u1, v1 = k.rects[f"relay_{(seed + i) % 8}"][0]
        k.poly([n0, n0 + 1, n0 + 2, n0 + 3], [(u0, v0), (u1, v0), (u1, v1), (u0, v1)])


def front(k, name, x0, x1, z0, z1, y=0.0):
    """A picture on the plane y of the frame `k` stands in, looking to -y."""
    k.quad([(x0, y, z0), (x1, y, z0), (x1, y, z1), (x0, y, z1)], name)


def loom(k, pts, r=9, n=8, col="loom", per=5):
    """Laced cable loom: a smooth line through pts."""
    out = []
    q = [pts[0], *pts, pts[-1]]
    for i in range(1, len(q) - 2):
        a, b, c, d = q[i - 1 : i + 3]
        for s in range(per):
            t = s / per
            out.append(
                tuple(
                    0.5
                    * (
                        2 * b[j]
                        + (c[j] - a[j]) * t
                        + (2 * a[j] - 5 * b[j] + 4 * c[j] - d[j]) * t * t
                        + (3 * b[j] - a[j] - 3 * c[j] + d[j]) * t**3
                    )
                    for j in range(3)
                )
            )
    k.wire([*out, pts[-1]], r, col, n)


def wires(k, x0, x1, y, z0, z1, n, seed, col="wire", hang=26):
    """Loose wires that hang in bows from a row of terminals at z1 down to z0."""
    rnd = random.Random(seed)
    for i in range(n):
        x = x0 + (x1 - x0) * (i + 0.5) / n
        k.wire(
            [
                (x, y, z1),
                (x + rnd.uniform(-4, 4), y - rnd.uniform(0.4, 1) * hang, (z0 + z1) / 2),
                (x + rnd.uniform(-12, 12), y, z0),
            ],
            1.3,
            rnd.choice((col, "wire_w", col, "loom")),
            3,
        )


def connector(k, x, y, z0, z1, w=74):
    """Shoe connector seen from its cable side, looking to -y in the frame of `k`: pins, bail and hinge."""
    k.slab(x - w / 2 - 5, x + w / 2 + 5, y, y + 26, z0, z1, "zinc", 1.5)
    k.quad(
        [
            (x - w / 2, y - 0.4, z0 + 22),
            (x + w / 2, y - 0.4, z0 + 22),
            (x + w / 2, y - 0.4, z1 - 26),
            (x - w / 2, y - 0.4, z1 - 26),
        ],
        "pins",
    )
    for z in (z0 + 10, z1 - 13):
        k.slab(x - w / 2 + 6, x + w / 2 - 6, y - 7, y, z - 5, z + 5, "steel", 1.0, floor=False)


def lean(org, e, up):
    """Frame at `org` whose y runs along `e` (y, z) and whose z along `up`; x may be mirrored to keep it right-handed."""
    from mathutils import Matrix

    s = 1 if e[0] * up[1] - e[1] * up[0] > 0 else -1
    return Matrix(((s, 0, 0, org[0]), (0, e[0], up[0], org[1]), (0, e[1], up[1], org[2]), (0, 0, 0, 1)))


def side(name, m, s, half, deep, thick, top, foot=78):
    """Double-walled cover of the right (s = 1) or left end, with rounded corners and the bright strip under its top."""
    cx, w = s * (half - thick / 2), thick
    ob = []
    for z0, z1, e, col in (
        (foot, top - 22, 0, "paint"),
        (top - 22, top - 14, 0.6, "chrome"),
        (top - 14, top, 0, "paint"),
    ):
        out, inn = 33, 1.5
        r = (out, out, inn, inn) if s > 0 else (inn, inn, out, out)  # BR TR TL BL: the outer corners
        lp = geo.rrect(w + 2 * e, 2 * deep + 2 * e, r, 6, cx, 0)
        lo, hi = ([(x, y, z) for x, y in lp] for z in (z0, z1))
        if z1 == top:
            rim = [(x, y, z1) for x, y in geo.rrect(w - 5, 2 * deep - 5, tuple(q * 0.9 for q in r), 6, cx, 0)]
            ob.append(geo.loft(name, [lo, [(x, y, z1 - 2.5) for x, y, _ in hi], rim], m[col]))
        else:
            ob.append(geo.loft(name, [lo, hi], m[col]))
    return ob


def keystrip(arts, mat, edge, x0, w, keys, lamps, white=("selected", "ready")):
    """Keys and lamps on a rounded edge (y, z, radius) from x0, each w wide: ([strip with keys], {lamp node: object})."""
    y, z, r = edge
    k = K(arts, mat)
    a0, a1 = 14, 78

    def cap(q, rect, p0, p1, b0, b1, lift, col):
        path, foot = (arc(y, z, r + up, b0, b1, 5) for up in (lift, 0))
        band(q, path, p0, p1, col, rect, back=False)
        for x, flip in ((p0, False), (p1, True)):
            n = q._add([(x, *p) for p in path] + [(x, *p) for p in foot])
            for i in range(5):
                f = [n + i, n + 6 + i, n + 7 + i, n + 1 + i]
                q.poly(f[::-1] if flip else f, col)
        for i, flip in ((0, True), (5, False)):
            n = q._add([(p0, *path[i]), (p1, *path[i]), (p1, *foot[i]), (p0, *foot[i])])
            q.poly([n + 3, n + 2, n + 1, n] if flip else [n, n + 1, n + 2, n + 3], col)

    names = [*(f"key_{n}" for n in keys), *(f"lamp_{n}" for n in lamps)]
    cap(k, None, x0 - 5, x0 + len(names) * w + 5, a0 - 5, a1 + 5, 1.2, "chrome")
    lit = {}
    for i, n in enumerate(names):
        a, b = x0 + w * i + 1, x0 + w * (i + 1) - 1
        if n.startswith("key_"):
            cap(k, n, a, b, a0, a1, 5.5, "key")
            continue
        cap(k, None, a, b, a0, a1, 2.4, "steel")
        q = K(arts, mat)
        cap(q, n, a + 2, b - 2, a0 + 3, a1 - 3, 3.6, "lamp_w" if n[5:] in white else "lamp_r")
        lit[n] = q.out("caps_lamp")
    return [k.out("caps_strip")], lit
