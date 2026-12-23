"""Clear acrylic of the Power Mac G4 Cube set, drawn as one picture with colour and alpha.

A real-time renderer shows neither refraction nor the light that runs inside a thick block, so the picture carries what one
sees of them in the photos: panes that are almost nothing, and narrow bright and dark strips along the corners, the top
band and the foot. Each area has its own field in the picture:

  wall   one side of the sleeve from the middle of one corner to the middle of the next, unrolled; 187.7 x 248 mm
  top    upper face, 195 x 195 mm           foot   inner side of the open foot, 187.7 x 58 mm
  slot   walls of the slots, 150 x 9 mm     frame  the display's clear front, 410 x 418 mm
  leg    its rear foot, 96 x 195 mm         ball   loudspeaker: once round x along its section
  tones  single tones for cut edges
"""

import math
import random

import art

W, H, R = 195.0, 248.0, 17.0
FLAT = W / 2 - R
SIDE = 2 * FLAT + math.pi / 2 * R  # unrolled width
CORE = 88.3  # half width of the silver box
LIGHT, DARK = (250, 252, 252), (44, 49, 54)
CAST = (112, 98, 118)  # the loudspeakers' acrylic is faintly violet where it is thick
FOOT = (187.7, 58.0)
SLOT = (150.0, 9.0)
FRAME = (410.0, 418.0, -6.0)  # width, height, lowest v
LEG = (96.0, 195.2)
TONES = {"edge": (LIGHT, 0.62), "soft": (LIGHT, 0.22), "thin": (LIGHT, 0.05), "arch": (LIGHT, 0.2), "sole": (LIGHT, 0.3), "dim": (DARK, 0.22), "lip": (LIGHT, 0.8)}  # fmt: skip


class Sheet:
    """Premultiplied float layers in millimetres; later strokes lie over earlier ones."""

    def __init__(self, w, h, k, ground=(LIGHT, 0.03)):
        import numpy as np

        self.w, self.h, self.k = w, h, k
        nx, ny = round(w * k), round(h * k)
        self.x, self.y = np.meshgrid((np.arange(nx) + 0.5) / k, h - (np.arange(ny) + 0.5) / k)  # y upwards
        c, a = ground
        self.a = np.full((ny, nx), a)
        self.c = np.array(c, "f8")[None, None, :] * self.a[..., None]

    def lay(self, colour, alpha):
        import numpy as np

        alpha = np.clip(alpha, 0, 1)
        self.c = np.array(colour, "f8")[None, None, :] * alpha[..., None] + self.c * (1 - alpha[..., None])
        self.a = alpha + self.a * (1 - alpha)

    def picture(self):
        import numpy as np

        rgb = self.c / np.maximum(self.a, 1e-4)[..., None]
        return art.Image.fromarray(np.dstack([rgb, self.a * 255]).round().clip(0, 255).astype("u1"), "RGBA")


def line(t, at, width, soft=0.35):
    """1 inside a stripe round `at`, falling off over `soft` mm."""
    import numpy as np

    return np.clip((width / 2 + soft - abs(t - at)) / soft, 0, 1)


def shards(s, along, across, n, seed, lo, hi, depth, strength):
    """Broken mirror images inside an edge: slanted wedges of light and dark, `along` 0..n and `across` 0..depth."""
    import numpy as np

    rng = random.Random(seed)
    for a, b, up in flash(n, seed, lo, hi):
        lean, taper = rng.uniform(-0.7, 0.7), rng.uniform(0.25, 1.0)
        c0, c1 = sorted((rng.uniform(-0.1, 1.05) * depth, rng.uniform(-0.1, 1.05) * depth))
        c1 = max(c1, c0 + 0.3 * depth)
        t = np.clip((across - c0) / (c1 - c0), 0, 1)
        half = (b - a) / 2 * (1 - taper * t)
        q = abs(along - (a + b) / 2 - lean * across)
        cover = np.clip((half - q) / (0.4 + 0.28 * (b - a)), 0, 1) * np.clip((across - c0) / 1.1, 0, 1) * np.clip((c1 - across) / 1.6, 0, 1)
        s.lay(LIGHT if up else DARK, rng.uniform(0.45, 1.0) * (1.0 if up else 0.55) * strength * cover)


def flash(n, seed, lo, hi, gap=0.5):
    """Random run of bright and dark dashes along n millimetres: [(from, to, bright)]."""
    rng = random.Random(seed)
    out, x = [], 0.0
    while x < n:
        w = rng.uniform(lo, hi)
        out.append((x, min(n, x + w), rng.random() < 0.58))
        x += w + rng.uniform(0, gap * hi)
    return out


def wall():
    import numpy as np

    s = Sheet(SIDE, H, 5.0)
    m, z = abs(s.x - SIDE / 2), s.y
    s.lay(LIGHT, 0.035 * np.clip(1 - abs((s.x - SIDE / 2) * 0.9 - (z - 150) * 0.35 + 30) / 26, 0, 1))  # a faint mirror of the room
    # corner: dark strip beside the core that runs out two thirds down, light lines on both sides of it
    t = np.clip((z - 84) / 120, 0, 1)
    wide = 0.4 + 2.6 * t**0.8
    s.lay(DARK, 0.62 * np.clip(t * 3, 0, 1) * line(m, 88.9 + wide / 2, wide, 0.4) * (z < 239))
    s.lay(LIGHT, 0.55 * line(m, 88.2, 0.35, 0.35) * np.clip((z - 40) / 40, 0.3, 1))
    s.lay(LIGHT, 0.75 * line(m, 92.7, 0.5, 0.4) * np.clip((z + 40) / 120, 0.4, 1))
    s.lay(DARK, 0.3 * line(m, SIDE / 2, 0.5, 0.5) * t)
    s.lay(LIGHT, 0.32 * line(m, 80.6, 0.4, 0.5) * np.clip((z - 20) / 80, 0.35, 1))
    s.lay(LIGHT, 0.10 * line(m, 85.0, 3.0, 2.5))
    # top band: the slab seen from its edge
    band = np.clip((z - 238.4) / 0.4, 0, 1)
    s.lay(LIGHT, 0.10 * band)
    ends = 0.26 + 0.5 * np.clip(m / 82, 0, 1) ** 3
    shards(s, s.x, z - 239.2, SIDE, 7, 7, 40, 7.6, ends)
    shards(s, s.x, z - 239.2, SIDE, 12, 2, 9, 7.6, 0.75 * ends * (m > 62))
    s.lay(DARK, 0.34 * line(z, 239.0, 0.5, 0.4))
    s.lay(LIGHT, 0.5 * line(z, 240.1, 0.3, 0.4))
    s.lay(LIGHT, 0.85 * line(z, 247.6, 0.7, 0.3))
    # foot: one bright cut edge
    s.lay(DARK, 0.16 * line(z, 1.9, 0.6, 0.6))
    s.lay(LIGHT, 0.75 * line(z, 0.5, 0.8, 0.35))
    return s.picture()


def top():
    import numpy as np

    s = Sheet(W, W, 5.0, (LIGHT, 0.045))
    x, y = s.x - W / 2, s.y - W / 2
    q = abs(np.dstack([x, y])) - FLAT
    d = R - np.hypot(np.maximum(q[..., 0], 0), np.maximum(q[..., 1], 0)) - np.minimum(np.maximum(q[..., 0], q[..., 1]), 0)  # from the rim inwards
    # soft mirror of a window across the slab
    g = (x * 0.55 + y) / 60
    s.lay(LIGHT, 0.17 * np.exp(-((g - 0.75) ** 2) * 5) + 0.06 * np.exp(-((g + 0.95) ** 2) * 14))
    rim = np.clip((10.0 - d) / 0.5, 0, 1)
    s.lay(DARK, 0.10 * rim)
    for k, (along, face, power) in enumerate(((s.y, x < -abs(y), 0.62), (s.y, x > abs(y), 0.62), (s.x, y < -abs(x), 0.26), (s.x, y >= abs(x), 0.26))):
        shards(s, along, d - 1.2, W, 21 + k, 3, 22, 8.0, power * face)
        shards(s, along, d - 1.2, W, 51 + k, 1.5, 6, 8.0, 0.8 * power * face * (abs(along - W / 2) > 55))
    s.lay(LIGHT, 0.42 * line(d, 10.6, 0.35, 0.4))
    s.lay(DARK, 0.28 * line(d, 9.7, 0.6, 0.5))
    s.lay(LIGHT, 0.8 * line(d, 1.0, 0.7, 0.5))
    return s.picture()


def foot():
    import numpy as np

    w, h = FOOT
    s = Sheet(w, h, 4.0)
    m, z = abs(s.x - w / 2), s.y
    s.lay(LIGHT, 0.4 * line(m, w / 2 - 12, 0.4, 0.6))
    s.lay(DARK, 0.14 * line(m, w / 2 - 9.5, 1.4, 1.2) * np.clip(z / 40, 0, 1))
    s.lay(LIGHT, 0.10 * line(m, w / 2 - 5, 4, 3))
    s.lay(LIGHT, 0.5 * line(z, 0.6, 0.5, 0.5))
    s.lay(DARK, 0.2 * line(z, h - 1.5, 1.5, 1.2))
    return s.picture()


def slot():
    import numpy as np

    w, h = SLOT
    s = Sheet(w, h, 6.0, (LIGHT, 0.12))
    x, z = s.x, s.y
    t = z / h
    s.lay(DARK, 0.5 * np.clip(1 - t / 0.35, 0, 1))  # smooth, chrome-like: dark at the floor, one broad light, bright rim
    s.lay(LIGHT, 0.55 * np.exp(-(((t - 0.52) / 0.16) ** 2)) * (0.65 + 0.35 * np.sin(x / 17)))
    s.lay(DARK, 0.22 * np.exp(-(((t - 0.8) / 0.07) ** 2)))
    s.lay(LIGHT, 0.8 * line(z, h - 0.35, 0.7, 0.3))
    return s.picture()


def outlined(w, h, k, pts, ground=0.035):
    """Clear plate with this outline (mm, y up): bright cut edge, a dark line inside it and a second light one."""
    im = art.Image.new("L", (round(w * k), round(h * k)), 0)
    q = [(x * k, (h - y) * k) for x, y in pts]
    s = Sheet(w, h, k, (LIGHT, ground))
    import numpy as np

    def ring(width, blur):
        from PIL import ImageFilter

        r = im.copy()
        art.ImageDraw.Draw(r).line([*q, *q[:2]], fill=255, width=max(1, round(width * k)), joint="curve")
        return np.asarray(r.filter(ImageFilter.GaussianBlur(blur * k)), "f8") / 255

    s.lay(LIGHT, 0.34 * np.clip(ring(11.0, 0.35) - ring(9.8, 0.35), 0, 1))
    s.lay(DARK, 0.34 * np.clip(ring(7.8, 0.5) - ring(4.4, 0.5), 0, 1))
    s.lay(LIGHT, 0.85 * ring(1.9, 0.2))
    return s


def ball():
    """Loudspeaker: x runs once round, y from the open rim (top) to the back."""
    import numpy as np

    s = Sheet(360.0, 100.0, 2.0, (LIGHT, 0.05))
    x, v = s.x, 100 - s.y
    s.lay(LIGHT, 0.85 * line(v, 0.8, 1.2, 0.6))
    for at, wd, c, a in ((4.5, 3.0, CAST, 0.34), (9.0, 1.4, LIGHT, 0.5), (14.0, 4.0, CAST, 0.24), (19.0, 1.4, LIGHT, 0.36), (25.0, 6.0, CAST, 0.14)):
        s.lay(c, a * line(v, at, wd, 0.9) * (0.7 + 0.3 * np.cos(np.radians(x * 2 + at * 9))))
    for cx, cv, rx, rv, a in ((118, 26, 17, 7, 0.75), (92, 31, 7, 5, 0.45), (292, 40, 26, 5, 0.3)):  # windows mirrored in the ball
        s.lay(LIGHT, a * np.clip(2.2 * (1 - ((x - cx) / rx) ** 2 - ((v - cv) / rv) ** 2), 0, 1))
    s.lay(CAST, 0.2 * np.clip((v - 60) / 40, 0, 1))
    s.lay(LIGHT, 0.4 * line(v, 97, 2, 2))
    return s.picture()


def cup():
    """Funnel from the rim (top) down to the driver: stepped rings."""
    import numpy as np

    s = Sheet(360.0, 60.0, 2.0, (LIGHT, 0.10))
    x, v = s.x, 60 - s.y
    s.lay(LIGHT, 0.7 * line(v, 1.5, 3.0, 0.8))
    for i, at in enumerate((12, 28, 45)):
        s.lay(CAST, 0.3 * line(v, at, 3.0, 4.0) * (0.75 + 0.25 * np.cos(np.radians(x + 60 * i))))
        s.lay(LIGHT, 0.42 * line(v, at + 6.0, 1.6, 2.4) * (0.65 + 0.35 * np.sin(np.radians(x * 2 + 40 * i))))
    return s.picture()


def artwork(a, outline):
    """Write g4cube_glass.png and return the fields and tones in it. `outline`: of the display's frame, (x, v)."""
    at = art.Atlas(2620, 2740, bg=(*LIGHT, 0), pad=6)
    out = {}
    out["wall"] = at.add(wall())
    out["top"] = at.add(top())
    w, h, low = FRAME
    s = outlined(w, h, 3.0, [(x + w / 2, v - low) for x, v in outline])
    out["frame"] = at.add(s.picture())
    leg = art_leg()
    out["leg"] = at.add(leg)
    out["foot"] = at.add(foot())
    out["slot"] = at.add(slot())
    out["ball"] = at.add(ball())
    out["cup"] = at.add(cup())
    for n, (c, alpha) in TONES.items():
        r = at.add(art.Image.new("RGBA", (24, 24), (*c, round(alpha * 255))))
        out[n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    print("[art] glass filled to", at.y + at.shelf, "of", at.im.height)
    at.im.save(f"{a}/g4cube_glass.png")
    return out


def art_leg():
    """Rear foot of the display with its stadium opening."""
    w, h = LEG
    pts = [(1, 0), (w - 1, 0), (w - 1, h), (1, h)]
    s = outlined(w, h, 4.0, pts)
    import numpy as np

    q = np.hypot(s.x - w / 2, s.y - np.clip(s.y, 82 - 41, 82 + 41)) - 15  # distance from its edge
    s.lay(DARK, 0.3 * line(q, 3.4, 2.4, 1.0))
    s.lay(LIGHT, 0.8 * line(q, 0.8, 1.2, 0.5))
    return s.picture()


# --- Blender stage -------------------------------------------------------------


def put(rect, u, v):
    """Point of a field, u and v from 0 to 1."""
    u, v = min(1.0, max(0.0, u)), min(1.0, max(0.0, v))
    return rect[0] + (rect[2] - rect[0]) * u, rect[1] + (rect[3] - rect[1]) * v


def unroll(x, y, side):
    """Place along one side of a rounded square, from the middle of one corner to the middle of the next, in 0..1.
    `side`: 0 front, 1 right, 2 rear, 3 left."""
    along, out = ((x, -y), (y, x), (-x, y), (-y, -x))[side]
    s = along
    if abs(along) > FLAT:
        s = math.copysign(FLAT + R * math.atan2(abs(along) - FLAT, max(out - FLAT, 0.01)), along)
    return 0.5 + s / SIDE


def side_of(n):
    if abs(n.x) > abs(n.y):
        return 1 if n.x > 0 else 3
    return 2 if n.y > 0 else 0


def toned(ob, uv, area):
    """Small clear part: large faces nearly nothing, the narrow ones of its edges bright."""
    import pipeline as pl

    lay = pl.layer(ob.data, "art").data
    for p in ob.data.polygons:
        t = uv["thin" if p.area > area else "soft" if p.area > area / 4 else "edge"]
        for li in p.loop_indices:
            lay[li].uv = t
    return ob
