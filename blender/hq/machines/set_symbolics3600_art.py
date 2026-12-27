"""Art of the Symbolics console: the key legends in a single-stroke engraver's alphabet drawn after the photos of the keyboard, the word on
the display and the keyboard, the names of the sockets and the plain colours. Runs in the system Python."""

import math

import art
import ports

from machines import symbolics3600_marks as marks

LIGHT, DARK = (158, 161, 161), (75, 76, 80)
CREAM, GREY = (242, 235, 206), (78, 78, 78)
TOP = (7.0, 5.8)  # how much narrower the top of a cap is than the pitch
PPM = 13.0
SWATCH = {
    "black": "#19191b", "void": "#060607", "neck": "#232325", "rubber": "#141415", "cord": "#151516", "button": "#d3d5cd", "mousebox": "#1b1b1d", "tray": "#b1b1a6", "dark": "#1a1a1c",
    "socket": "#2a2a2d", "knob": "#2d2d30", "seam": "#35342f",
}  # fmt: skip

# Letters on a grid 6 high: width, then (rounding, points) for each stroke
S = {
    "A": (4.2, (0, (0, 0), (2.1, 6), (4.2, 0)), (0, (0.7, 2), (3.5, 2))),
    "B": (3.9, (0, (0, 0), (0, 6)), (1.5, (0, 6), (3.6, 6), (3.6, 3.2), (0, 3.2)), (1.6, (0, 3.2), (3.9, 3.2), (3.9, 0), (0, 0))),
    "C": (4.2, (9, (4.2, 4.6), (4.2, 6), (0, 6), (0, 0), (4.2, 0), (4.2, 1.4))),
    "D": (4, (0, (0, 0), (0, 6)), (2.6, (0, 6), (4, 6), (4, 0), (0, 0))),
    "E": (3.5, (0, (3.5, 6), (0, 6), (0, 0), (3.5, 0)), (0, (0, 3.1), (2.9, 3.1))),
    "F": (3.4, (0, (3.4, 6), (0, 6), (0, 0)), (0, (0, 3.1), (2.8, 3.1))),
    "G": (4.4, (9, (4.3, 4.7), (4.3, 6), (0, 6), (0, 0), (4.4, 0), (4.4, 2.7)), (0, (4.4, 2.7), (2.7, 2.7))),
    "H": (4, (0, (0, 0), (0, 6)), (0, (4, 0), (4, 6)), (0, (0, 3.1), (4, 3.1))),
    "I": (0.6, (0, (0.3, 0), (0.3, 6))),
    "J": (3, (1.5, (3, 6), (3, 0), (0, 0), (0, 1.7))),
    "K": (3.9, (0, (0, 0), (0, 6)), (0, (3.7, 6), (0, 2.2)), (0, (1.4, 3.7), (3.9, 0))),
    "L": (3.4, (0, (0, 6), (0, 0), (3.4, 0))),
    "M": (4.6, (0, (0, 0), (0, 6), (2.3, 1.6), (4.6, 6), (4.6, 0))),
    "N": (4, (0, (0, 0), (0, 6), (4, 0), (4, 6))),
    "O": (4.4, (9, (2.2, 0), (4.4, 0), (4.4, 6), (0, 6), (0, 0), (2.2, 0))),
    "P": (3.8, (1.6, (0, 0), (0, 6), (3.8, 6), (3.8, 2.8), (0, 2.8))),
    "Q": (4.4, (9, (2.2, 0), (4.4, 0), (4.4, 6), (0, 6), (0, 0), (2.2, 0)), (0, (2.6, 1.8), (4.4, -0.4))),
    "R": (3.9, (1.6, (0, 3), (3.8, 3), (3.8, 6), (0, 6)), (0, (0, 0), (0, 6)), (0, (2.1, 3), (3.9, 0))),
    "S": (3.8, (9, (3.5, 4.8), (3.5, 6), (0.1, 6), (0.1, 3.3), (3.8, 3.0), (3.8, 0), (0, 0), (0, 1.3))),
    "T": (4, (0, (0, 6), (4, 6)), (0, (2, 6), (2, 0))),
    "U": (4, (1.9, (0, 6), (0, 0), (4, 0), (4, 6))),
    "V": (4.2, (0, (0, 6), (2.1, 0), (4.2, 6))),
    "W": (5.4, (0, (0, 6), (1.35, 0), (2.7, 5.6), (4.05, 0), (5.4, 6))),
    "X": (4, (0, (0, 0), (4, 6)), (0, (0, 6), (4, 0))),
    "Y": (4.2, (0, (0, 6), (2.1, 3), (4.2, 6)), (0, (2.1, 3), (2.1, 0))),
    "Z": (3.9, (0, (0, 6), (3.9, 6), (0, 0), (3.9, 0))),
    "0": (3.6, (9, (1.8, 0), (3.6, 0), (3.6, 6), (0, 6), (0, 0), (1.8, 0))),
    "1": (1, (0, (0.8, 0), (0.8, 6), (0, 5.2))),
    "2": (3.6, (1.9, (0.1, 4.5), (0.1, 6), (3.5, 6), (3.5, 3.6), (0, 0)), (0, (0, 0), (3.6, 0))),
    "3": (3.6, (1.5, (0.1, 4.8), (0.1, 6), (3.4, 6), (3.4, 3.2), (1.4, 3.2)), (1.6, (1.4, 3.2), (3.6, 3.2), (3.6, 0), (0, 0), (0, 1.4))),
    "4": (4, (0, (3, 0), (3, 6), (0, 1.6), (4, 1.6))),
    "5": (3.7, (0, (3.3, 6), (0.4, 6), (0.1, 3.2)), (9, (0.1, 3.2), (1, 3.8), (3.7, 3.8), (3.7, 0), (0, 0), (0, 1.3))),
    "6": (3.7, (0, (2.9, 6), (0.4, 2.6)), (9, (1.85, 0), (3.7, 0), (3.7, 3.6), (0, 3.6), (0, 0), (1.85, 0))),
    "7": (3.6, (0, (0, 6), (3.6, 6), (1.2, 0))),
    "8": (3.7, (9, (1.85, 3.3), (3.5, 3.3), (3.5, 6), (0.2, 6), (0.2, 3.3), (1.85, 3.3)), (9, (1.85, 0), (3.7, 0), (3.7, 3.3), (0, 3.3), (0, 0), (1.85, 0))),
    "9": (3.7, (0, (0.8, 0), (3.3, 3.4)), (9, (1.85, 2.4), (3.7, 2.4), (3.7, 6), (0, 6), (0, 2.4), (1.85, 2.4))),
    "!": (0.6, (0, (0.3, 6), (0.3, 2)), (-0.4, (0.3, 0.2))),
    "@": (5, (2.2, (3.9, 0.2), (3, 0), (0, 0), (0, 6), (5, 6), (5, 1.8), (3.5, 1.8), (3.5, 3)), (1, (2.5, 1.8), (3.5, 1.8), (3.5, 4.2), (1.5, 4.2), (1.5, 1.8), (2.5, 1.8))),
    "#": (4.4, (0, (1, 0), (1.7, 6)), (0, (2.9, 0), (3.6, 6)), (0, (0, 2), (4.1, 2)), (0, (0.3, 4), (4.4, 4))),
    "$": (3.6, (1.3, (3.4, 4.4), (3.4, 5.2), (0.2, 5.2), (0.2, 3.1), (3.6, 3.1), (3.6, 0.8), (0, 0.8), (0, 1.7)), (0, (1.8, 6.2), (1.8, -0.2))),
    "%": (4.6, (0, (0.5, 0), (4.1, 6)), (9, (0.9, 3.9), (1.8, 3.9), (1.8, 6), (0, 6), (0, 3.9), (0.9, 3.9)), (9, (3.7, 0), (4.6, 0), (4.6, 2.1), (2.8, 2.1), (2.8, 0), (3.7, 0))),
    "^": (3.4, (0, (0, 2.6), (1.7, 6), (3.4, 2.6))),
    "&": (4.4, (1.3, (4.4, 0), (0.6, 4.2), (0.6, 6), (2.8, 6), (2.8, 4.1), (0, 2.8), (0, 0), (2.8, 0), (4.3, 2.6))),
    "*": (3.6, *((0, (1.8 - 1.9 * math.cos(q), 3 - 1.9 * math.sin(q)), (1.8 + 1.9 * math.cos(q), 3 + 1.9 * math.sin(q))) for q in (math.pi / 2, math.pi / 6, -math.pi / 6))),
    "(": (1.4, (3, (1.4, 6.4), (0, 4.6), (0, 1.4), (1.4, -0.4))),
    ")": (1.4, (3, (0, 6.4), (1.4, 4.6), (1.4, 1.4), (0, -0.4))),
    "[": (1.4, (0, (1.4, 6.4), (0, 6.4), (0, -0.4), (1.4, -0.4))),
    "]": (1.4, (0, (0, 6.4), (1.4, 6.4), (1.4, -0.4), (0, -0.4))),
    "{": (1.8, (0.7, (1.8, 6.6), (0.9, 6.6), (0.9, 3.1), (0, 3.1)), (0.7, (0, 3.1), (0.9, 3.1), (0.9, -0.5), (1.8, -0.5))),
    "}": (1.8, (0.7, (0, 6.6), (0.9, 6.6), (0.9, 3.1), (1.8, 3.1)), (0.7, (1.8, 3.1), (0.9, 3.1), (0.9, -0.5), (0, -0.5))),
    "\\": (2.6, (0, (0, 6), (2.6, 0))),
    "/": (3.4, (0, (0, 1), (3.4, 5))),
    "|": (0.6, (0, (0.3, 6.6), (0.3, -0.6))),
    "_": (4.4, (0, (0, 3), (4.4, 3))),
    "-": (2.6, (0, (0, 3), (2.6, 3))),
    "+": (3.6, (0, (0, 3), (3.6, 3)), (0, (1.8, 4.8), (1.8, 1.2))),
    "=": (3.8, (0, (0, 2), (3.8, 2)), (0, (0, 4), (3.8, 4))),
    "~": (4.8, (9, (0, 2.6), (0.3, 4.2), (1.6, 3.7), (3.2, 3.0), (4.6, 2.2), (4.8, 3.6))),
    "<": (4, (0, (4, 4.8), (0, 3), (4, 1.2))),
    ">": (4, (0, (0, 4.8), (4, 3), (0, 1.2))),
    "?": (3.4, (9, (0, 4.5), (0, 6), (3.4, 6), (3.4, 3), (1.7, 3), (1.7, 1.7)), (-0.4, (1.7, 0.2))),
    ".": (0.6, (-0.5, (0.3, 3))),
    ",": (1, (-0.55, (0.4, 3.6)), (0, (0.7, 3.4), (0.7, 2.6), (0.2, 1.7))),
    "`": (1, (-0.55, (0.6, 3.6)), (0, (0.25, 3.5), (0.2, 2.7), (0.7, 1.7))),
    ":": (1, (-0.5, (0.5, 4.4)), (-0.5, (0.5, 1.6))),
    ";": (1, (-0.5, (0.5, 5.6)), (-0.5, (0.5, 2.9)), (0, (0.7, 2.7), (0.6, 1.9), (0.2, 1.3))),
    '"': (1.8, (0, (0.2, 6), (0.4, 4)), (0, (1.6, 6), (1.4, 4))),
    "'": (1.6, (0, (1.5, 4.4), (0.1, 2.2))),
    " ": (2, ),
}  # fmt: skip
# a negative rounding is a dot of that radius
SOLID = {"SQUARE": ((0, 0), (1, 0), (1, 1), (0, 1)), "DISC": None, "TRIANGLE": ((0, 0), (1, 0), (0.5, 1))}


def oval(points, r, n=8):
    """The path with each corner turned into a quarter of an ellipse, `r` at most along either side."""
    out = [points[0]]
    last = len(points) - 2
    for i, (a, p, b) in enumerate(zip(points, points[1:], points[2:], strict=False), 1):
        la, lb = math.dist(a, p), math.dist(p, b)
        q, w = min(r, la if i == 1 else la / 2) / la, min(r, lb if i == last else lb / 2) / lb
        s, e = [(a[k] - p[k]) * q for k in (0, 1)], [(b[k] - p[k]) * w for k in (0, 1)]
        for j in range(n + 1):
            t = math.pi / 2 * j / n
            out.append(tuple(p[k] + s[k] * (1 - math.sin(t)) + e[k] * (1 - math.cos(t)) for k in (0, 1)))
    return [*out, points[-1]]


def write(d, k, s, x, y, cap, wide, ink, gap=2.0):
    """The line `s`, middle at (x, y) mm with y down, capitals `cap` high, strokes `wide`."""
    u = cap / 6
    total = sum(S[c][0] + gap for c in s) - gap
    left = x - total * u / 2
    r = wide * k / 2
    for c in s:
        w, *strokes = S[c]
        for rad, *pts in strokes:
            if rad < 0:  # a dot
                (a, b), z = pts[0], (r / k - rad * u * 0.8) * k
                a, b = (left + a * u) * k, (y + (3 - b) * u) * k
                d.ellipse((a - z, b - z, a + z, b + z), fill=ink)
                continue
            path = oval(pts, rad) if rad else pts
            q = [((left + a * u) * k, (y + (3 - b) * u) * k) for a, b in path]
            d.line(q, fill=ink, width=max(1, round(2 * r)))
            for a, b in q:
                d.ellipse((a - r, b - r, a + r, b + r), fill=ink)
        left += (w + gap) * u


def cap_top(key):
    """Picture of one key's top, its legend by the kind of the key."""
    ss = 3
    w, h = key.w - TOP[0], key.h - TOP[1]
    k = PPM * ss
    ground, ink, words = key.items
    im = art.Image.new("RGB", (round(w * k), round(h * k)), ground)
    d = art.ImageDraw.Draw(im)
    x, y = w / 2, h * 0.45
    if words in SOLID:
        s, pts = 3.9, SOLID[words]
        box = [(x - s / 2) * k, (y - s / 2) * k, (x + s / 2) * k, (y + s / 2) * k]
        if pts:
            d.polygon([(box[0] + a * s * k, box[3] - b * s * k) for a, b in pts], fill=ink)
        else:
            d.ellipse(box, fill=ink)
    elif isinstance(words, tuple):
        small = ground == LIGHT
        cap, step, wide = (2.15, 3.3, 0.36) if small else (4.3, 5.9, 0.52)
        for i, s in enumerate(words):
            write(d, k, s, x, y + (i - 0.5) * step + (0 if small else 0.55), cap, wide, ink)
    elif ground == LIGHT:
        write(d, k, words, x, y, 2.5 if key.w > 25 else 2.25, 0.38, ink, 2.0 if key.w > 25 else 1.5)
    else:
        write(d, k, words, x, y + 0.4, 5.2, 0.62, ink)
    return im.resize((round(w * PPM), round(h * PPM)), art.Image.LANCZOS)


def keycaps(groups, path):
    at = art.Atlas(2048, 2048, bg=(*DARK, 255), pad=3)
    out = {}
    for name, (keys, ground) in groups.items():
        blank = at.add(art.Image.new("RGB", (12, 12), ground))
        mid = ((blank[0] + blank[2]) / 2, (blank[1] + blank[3]) / 2) * 2
        out[name] = {"white": mid, "rects": [at.add(cap_top(q)) if q.items[2] else mid for q in keys]}
    at.im.convert("RGB").save(path)
    return out


def art_set(a):
    from machines import set_symbolics3600_kbd as kbd

    out = {"swatch": {}}
    dt = art.Atlas(1024, 1024, pad=6)
    pt = art.Atlas(2048, 512, bg=(25, 25, 27, 255), pad=4)

    def put(name, pic, atlas=dt):
        out[name] = (atlas.add(pic), pic.width / pic.height)

    put("setword", marks.word((66, 66, 62), 0.5))
    for s in ("IEEE", "488", "PARALLEL", "I/O", "RS-232", "KEYPAD", "MOUSE", "KEYBOARD", "HOST"):
        put("s_" + s, art.text(s, "Helvetica", 50, (60, 58, 54), 0))
    for s in "10":
        put("w_" + s, art.text(s, "Helvetica:style=Bold", 60, (226, 226, 222), 0))
    dt.im.save(f"{a}/syset_decals.png")
    put("d25", ports.face_art(39.3, 8.7, ports.rows(25)), pt)
    put("d37", ports.face_art(55.9, 8.7, ports.rows(37)), pt)
    put("d9", ports.face_art(17.3, 8.7, ports.rows(9)), pt)
    ring = [(x, z, 0.7) for r, n in ((4.6, 10), (2.0, 5)) for x, z in ports.circle(r, n)]
    put("lemo", ports.face_art(14.4, 14.4, ring, bg=(120, 84, 52)), pt)
    for n, c in SWATCH.items():
        r = pt.add(art.Image.new("RGB", (18, 18), c))
        out["swatch"][n] = ((r[0] + r[2]) / 2, (r[1] + r[3]) / 2)
    pt.im.convert("RGB").save(f"{a}/syset_plates.png")
    light, dark = kbd.keys()
    out["setkeys"] = keycaps({"light": (light, LIGHT), "dark": (dark, DARK)}, f"{a}/syset_keys.png")
    return out
