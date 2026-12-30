"""Logitech K380 Bluetooth keyboard, dark grey, US layout: its drawn top and its shape.

Keys, legends and wordmark follow Logitech's straight-down picture of the grey US keyboard (650 x 360). The key table is in that
picture's pixels times five, 11.40 a mm; the dished keys and the bevel follow a sharp photo of the Japanese version.
The whole top is one picture, worn projected from above. Wireless: no cord. Front -Y, z 0 the desk, middle at 0.
"""

import math

import art
import geo
import pipeline as pl
from machines.h500.live import tag

KW, KD = 279.0, 124.0  # Logitech; 16 mm high at the rear, keys included
PX, KX, KY = 11.40, 35.0, 8.0
CORNER = 13.0
CASE, KEY, INK, DIM, YELLOW, GAP = (
    (66, 73, 82),
    (62, 69, 78),
    (226, 229, 232),
    (138, 144, 152),
    (226, 203, 44),
    (9, 10, 12),
)
ROWS = ((163, 273), (302, 492), (508, 698), (715, 905), (921, 1111), (1141, 1334))
LIGHTS, LIGHT_Y = (413, 613, 815), 103  # the three channel lights
P = 206.9  # pitch of the round keys


def keys():
    """[(x0, y0, x1, y1, legend)], outlines of the wells."""
    out = []

    def add(x0, x1, r, s):
        out.append((x0, ROWS[r][0], x1, ROWS[r][1], s))

    for i, s in enumerate(
        (
            "esc",
            "1:F1",
            "2:F2",
            "3:F3",
            "home:F4",
            "apps:F5",
            "menu:F6",
            "back:F7",
            "rew:F8",
            "play:F9",
            "fwd:F10",
            "mute:F11",
            "vol1:F12",
            "vol3:ins",
            "del",
        )
    ):
        add(114 + 201.5 * i, 298 + 201.5 * i, 0, s)
    for r, x0, row in ((1, 113, ("~|`", "!|1", "@|2", "#|3", "$|4", "%|5", "^|6", "&|7", "*|8", "(|9", ")|0", "_|-", "+|=")), (2, 421, (*"QWERTYUIOP", "{|[", "}|]")),
                       (3, 463, (*"ASDFGHJKL", ":|;", "\"|'")), (4, 598, (*"ZXCVBNM", "<|,", ">|.", "?|/"))):  # fmt: skip
        for i, s in enumerate(row):
            add(x0 + P * i, x0 + 191 + P * i, r, s)
    add(2800, 3134, 1, "back>")
    add(111, 405, 2, "tab<")
    add(2904, 3135, 2, "||\\")
    add(110, 446, 3, "caps lock<")
    add(2740, 3138, 3, "enter>")
    add(110, 580, 4, "shift<")
    add(2670, 3140, 4, "shift>")
    for x0, x1, s in (
        (108, 300, "ctrl"),
        (316, 508, "fn"),
        (524, 716, "start/alt opt"),
        (732, 924, "alt/cmd #"),
        (940, 2095, ""),
        (2111, 2303, "alt/cmd #"),
        (2319, 2511, "ctrl/alt opt"),
    ):
        add(x0, x1, 5, s)
    for x0, y0, s in ((2540, 1231, "l"), (2742, 1137, "u"), (2742, 1233, "d"), (2943, 1231, "r")):
        out.append((x0, y0, x0 + 186, y0 + 102 - (6 if s == "u" else 0), "arrow" + s))
    return out


def mm(x, y):
    return (x - KX) / PX, (y - KY) / PX


# --- the picture ----------------------------------------------------------------------------------------------


class Sheet:
    """Drawing in mm from the upper left corner."""

    def __init__(self, k=10, ss=2):
        self.k = k * ss
        self.ss = ss
        self.im = art.Image.new("RGB", (round(KW * self.k), round(KD * self.k)), CASE)
        self.d = art.ImageDraw.Draw(self.im)

    def s(self, pts):
        return [(x * self.k, y * self.k) for x, y in pts]

    def pill(self, x0, y0, x1, y1, c):
        self.d.rounded_rectangle(
            (*self.s([(x0, y0)])[0], *self.s([(x1, y1)])[0]), min(x1 - x0, y1 - y0) / 2 * self.k, fill=c
        )

    def poly(self, pts, c):
        self.d.polygon(self.s(pts), fill=c)

    def line(self, pts, c, t):
        self.d.line(self.s(pts), fill=c, width=max(1, round(t * self.k)), joint="curve")
        for x, y in (pts[0], pts[-1]):
            self.dot(x, y, t / 2, c)

    def dot(self, x, y, r, c):
        self.d.ellipse((*self.s([(x - r, y - r)])[0], *self.s([(x + r, y + r)])[0]), fill=c)

    def arc(self, x, y, r, t, a0, a1, c):
        """Stroke of width t whose middle runs at radius r."""
        q = r + t / 2
        self.d.arc(
            (*self.s([(x - q, y - q)])[0], *self.s([(x + q, y + q)])[0]),
            a0,
            a1,
            fill=c,
            width=max(1, round(t * self.k)),
        )

    def text(self, s, x, y, cap, c, anchor="ms", fat=0.10):
        """Baseline at y, capitals `cap` mm high; `fat` mm thickens the light weight of the drawn letters."""
        f = art.font("URW Gothic:style=Book", cap * self.k / 0.74)
        gap = 0.2 * cap / 2.5 * self.k  # set wider than the font does
        w = f.getlength(s) + gap * (len(s) - 1)
        at = x * self.k - {"l": 0, "m": w / 2, "r": w}[anchor[0]]
        for i, q in enumerate(s):
            self.d.text(
                (at + f.getlength(s[:i]) + gap * i, y * self.k),
                q,
                font=f,
                fill=c,
                anchor="ls",
                stroke_width=round(fat * self.k),
                stroke_fill=c,
            )


def symbol(b, x, y, s, c):
    """Pictures on the top row, their middle at x, y."""
    t = 0.32
    if s in "123":  # Bluetooth rune, number
        b.line(
            [
                (x - 2.55, y - 0.72),
                (x - 1.15, y + 0.62),
                (x - 1.85, y + 1.3),
                (x - 1.85, y - 1.3),
                (x - 1.15, y - 0.62),
                (x - 2.55, y + 0.72),
            ],
            c,
            0.24,
        )
        b.text(s, x + 0.55, y + 1.35, 2.7, c)
    elif s == "home":
        b.line(
            [
                (x - 1.75, y + 1.4),
                (x - 1.75, y - 0.45),
                (x, y - 1.6),
                (x + 1.75, y - 0.45),
                (x + 1.75, y + 1.4),
                (x - 1.75, y + 1.4),
            ],
            c,
            t,
        )
    elif s == "apps":
        b.line(
            [(x - 1.2, y - 0.75), (x - 1.2, y - 1.5), (x + 2.0, y - 1.5), (x + 2.0, y + 0.55), (x + 1.3, y + 0.55)],
            c,
            t,
        )
        b.line(
            [(x - 2.0, y - 0.6), (x + 1.1, y - 0.6), (x + 1.1, y + 1.45), (x - 2.0, y + 1.45), (x - 2.0, y - 0.6)], c, t
        )
    elif s == "menu":
        b.line(
            [(x - 2.1, y - 1.5), (x + 2.1, y - 1.5), (x + 2.1, y + 1.5), (x - 2.1, y + 1.5), (x - 2.1, y - 1.5)],
            c,
            0.26,
        )
        for q in (-0.75, 0, 0.75):
            b.line([(x - 1.35, y + q), (x + 1.35, y + q)], c, 0.24)
    elif s == "back":
        b.line([(x - 1.6, y - 0.6), (x + 1.0, y - 0.6)], c, t)
        b.arc(x + 1.0, y + 0.35, 0.95, t, -90, 90, c)
        b.line([(x + 1.0, y + 1.3), (x - 0.5, y + 1.3)], c, t)
        b.poly([(x - 2.4, y - 0.6), (x - 1.0, y - 1.6), (x - 1.0, y + 0.4)], c)
    elif s in ("rew", "fwd"):
        q = -1 if s == "rew" else 1
        for o in (-1.9, 0.0):
            b.poly([(x + q * o, y - 1.1), (x + q * (o + 1.9), y), (x + q * o, y + 1.1)], c)
    elif s == "play":
        b.poly([(x - 2.0, y - 1.1), (x, y), (x - 2.0, y + 1.1)], c)
        for o in (0.7, 1.7):
            b.line([(x + o, y - 0.95), (x + o, y + 0.95)], c, 0.4)
    elif s in ("mute", "vol1", "vol3"):
        b.poly(
            [
                (x - 1.7, y - 0.55),
                (x - 0.9, y - 0.55),
                (x + 0.2, y - 1.35),
                (x + 0.2, y + 1.35),
                (x - 0.9, y + 0.55),
                (x - 1.7, y + 0.55),
            ],
            c,
        )
        if s == "mute":
            b.line([(x - 1.6, y + 1.5), (x + 1.5, y - 1.5)], CASE, 0.75)
            b.line([(x - 1.6, y + 1.5), (x + 1.5, y - 1.5)], c, 0.28)
        for i in range({"mute": 0, "vol1": 1, "vol3": 3}[s]):
            b.arc(x + 0.1, y, 0.95 + 0.65 * i, 0.27, -48, 48, c)


def legend(b, x0, y0, x1, y1, s):
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    if not s:
        return
    if s.startswith("arrow"):
        dx, dy = {"l": (-1, 0), "r": (1, 0), "u": (0, -1), "d": (0, 1)}[s[5]]
        b.poly(
            [
                (cx + 1.15 * dx, cy + 1.15 * dy),
                (cx - 1.0 * dx + 1.1 * dy, cy - 1.0 * dy + 1.1 * dx),
                (cx - 1.0 * dx - 1.1 * dy, cy - 1.0 * dy - 1.1 * dx),
            ],
            INK,
        )
    elif ":" in s and "|" not in s:
        a, f = s.split(":")
        c = (74, 74, 40) if a in "123" else INK
        symbol(b, cx + (0.1 if a in "123" else 0.0), cy - 0.35, a, c)
        if f == "ins":
            b.text("ins", x0 + 5.0, y1 - 1.9, 1.35, INK, fat=0.05)
            b.arc(x1 - 3.4, y1 - 3.0, 0.8, 0.22, 0, 360, DIM)
            b.line([(x1 - 4.2, y1 - 3.0), (x1 - 2.6, y1 - 3.0)], DIM, 0.16)
            b.line([(x1 - 3.4, y1 - 3.8), (x1 - 3.4, y1 - 2.2)], DIM, 0.16)
        else:
            b.text(f, x1 - 3.9, y1 - 2.2, 1.25, c, fat=0.03)
    elif s == "del":
        b.poly(
            [
                (cx - 3.7, cy - 0.95),
                (cx - 1.9, cy - 0.95),
                (cx - 1.0, cy),
                (cx - 1.9, cy + 0.95),
                (cx - 3.7, cy + 0.95),
            ],
            INK,
        )
        for q in (-1, 1):
            b.line([(cx - 3.1, cy - 0.45 * q), (cx - 2.2, cy + 0.45 * q)], KEY, 0.26)
        b.text("del", cx + 2.6, cy + 1.05, 2.35, INK)
    elif "/" in s and "|" not in s:
        a, z = s.split("/")
        b.text(a, cx, cy - 2.0, 2.45, INK)
        b.line([(cx - 5.3, cy), (cx + 5.3, cy)], DIM, 0.2)
        if z.endswith("#"):
            b.text("cmd", cx - 2.0, cy + 3.7, 2.15, DIM, fat=0.05)
            u = cx + 4.0
            for i in (-1, 1):
                for j in (-1, 1):
                    b.arc(u + 0.82 * i, cy + 2.75 + 0.82 * j, 0.42, 0.2, 0, 360, DIM)
                b.line([(u + 0.42 * i, cy + 1.95), (u + 0.42 * i, cy + 3.55)], DIM, 0.2)
                b.line([(u - 0.8, cy + 2.75 + 0.42 * i), (u + 0.8, cy + 2.75 + 0.42 * i)], DIM, 0.2)
        else:
            b.text(z, cx, cy + 3.75, 2.35, DIM, fat=0.05)
    elif "|" in s:
        a, z = ("|", "\\") if s == "||\\" else s.split("|")
        thin = {"_": 4.3, "-": 2.3}
        for q, y in ((a, cy - 1.35), (z, cy + 4.45)):
            if q in thin:
                b.line(
                    [
                        (cx - thin[q] / 2, y - (-0.3 if q == "_" else 1.35)),
                        (cx + thin[q] / 2, y - (-0.3 if q == "_" else 1.35)),
                    ],
                    INK,
                    0.38,
                )
            elif q in "[]|\\/":
                z0, z1 = (y - 3.0, y + 0.6) if q == a else (y - 3.4, y + 0.2)
                i = {"[": 1, "]": -1}.get(q, 0)
                k = {"/": 0.75, "\\": -0.75}.get(q, 0)
                b.line(
                    [(cx + 0.45 * i, z0), (cx - 0.35 * i + k, z0), (cx - 0.35 * i - k, z1), (cx + 0.45 * i, z1)]
                    if i
                    else [(cx + k, z0), (cx - k, z1)],
                    INK,
                    0.34,
                )
            elif q in "\"'":
                for o in (-0.45, 0.45) if q == '"' else (0,):
                    b.line([(cx + o + 0.2, y - 2.6), (cx + o - 0.2, y - 1.5)], INK, 0.36)
            elif q in "{}()":
                b.text(q, cx, y - (0.1 if q == a else 0.5), 3.1, INK, fat=0.09)
            elif q in "~^*`":
                b.text(q, cx, y + (0.9 if q in "^*`" else 0.1) - (0.4 if q == a else 0), 3.1, INK, fat=0.06)
            else:
                b.text(q, cx, y, 2.9, INK)
    elif len(s) == 1:
        b.text(s, cx, cy + 1.75, 3.55, INK, fat=0.12)
        if s in "FJ":
            b.line([(cx - 1.5, cy + 5.0), (cx + 1.5, cy + 5.0)], (20, 22, 25), 0.5)
    elif s[-1] in "<>":
        left = s[-1] == "<"
        b.text(s[:-1], x0 + 5.7 if left else x1 - 5.0, cy + 1.05, 2.5, INK, "ls" if left else "rs")
        if s == "tab<":  # camera over a window: the screenshot function
            x, y = x1 - 5.6, y1 - 5.3
            b.poly([(x - 1.0, y - 1.7), (x + 2.2, y - 1.7), (x + 2.2, y + 0.6), (x - 1.0, y + 0.6)], (176, 181, 187))
            b.poly([(x - 2.3, y - 0.7), (x + 1.5, y - 0.7), (x + 1.5, y + 1.8), (x - 2.3, y + 1.8)], KEY)
            b.poly([(x - 2.1, y - 0.5), (x + 1.3, y - 0.5), (x + 1.3, y + 1.6), (x - 2.1, y + 1.6)], (200, 204, 209))
            b.arc(x - 0.4, y + 0.55, 0.55, 0.28, 0, 360, KEY)
    else:
        b.text(s, cx, cy + 1.05, 2.4, INK)


def wordmark(b, x, y, w, c=INK):
    """`logitech` as the maker has written it since 2015, `w` wide, baseline y: round strokes, and the g's tail a smile of its own."""
    k = w / 612.0  # laid out in the pixels of the enlarged photos
    t, r = 22.0, 37.5  # stroke; radius of a bowl's middle line
    m = r + t / 2

    def box(x0, x1, top, low=0.0):
        b.poly(
            [
                (x + x0 * k, y - top * k),
                (x + x1 * k, y - top * k),
                (x + x1 * k, y - low * k),
                (x + x0 * k, y - low * k),
            ],
            c,
        )

    def bowl(px, a0=0, a1=360):
        b.arc(x + px * k, y - m * k, r * k, t * k, a0, a1, c)

    box(0, t, 130)
    bowl(88)
    bowl(189)
    box(189, 239, 100, 79)  # its ear
    b.arc(x + 189 * k, y + 6 * k, r * k, t * k, 10, 170, c)
    box(251, 273, 100)
    b.dot(x + 262 * k, y - 118 * k, 16 * k, c)
    box(292, 314, 128)
    box(278, 328, 100, 79)
    bowl(373, 38, 360)
    box(330, 373 + m, m + 9, m - 10)
    bowl(476, 45, 315)
    box(520, 542, 130)
    b.arc(x + 566 * k, y - 54 * k, 35 * k, t * k, 180, 360, c)
    box(590, 612, 55)


def picture(a):
    b = Sheet()
    for x0, y0, x1, y1, s in keys():
        (l, t), (r, d) = mm(x0, y0), mm(x1, y1)
        b.pill(l, t, r, d, GAP)
        b.pill(l + 0.7, t + 0.7, r - 0.7, d - 0.7, YELLOW if s[:2] in ("1:", "2:", "3:") else KEY)
    for x0, y0, x1, y1, s in keys():
        legend(b, *mm(x0, y0), *mm(x1, y1), s)
    for x in LIGHTS:
        cx, cy = mm(x, LIGHT_Y)
        b.pill(cx - 1.05, cy - 0.5, cx + 1.05, cy + 0.5, (146, 164, 178))
    x, y = mm(1503, 112)
    wordmark(b, x, y, 239 / PX)
    b.im.resize((b.im.width // b.ss, b.im.height // b.ss), art.Image.LANCZOS).save(f"{a}/c4_k380.png")


# --- the shape ------------------------------------------------------------------------------------------------

FRONT_Z, REAR_Z = 7.6, 13.8  # case top at the front and rear edge; ESTIMATED but for the 16 mm of the whole
LIFT = 2.2


def deck(y):
    return FRONT_Z + (REAR_Z - FRONT_Z) * (y + KD / 2) / KD


def material(a):
    return pl.material("k380", "#ffffff", 0.52, tex=f"{a}/c4_k380.png")


def worn(ob, spot=None):
    """Project the picture from above, or paint all of it from one spot (mm from the upper left corner)."""
    me = ob.data
    lay = pl.layer(me, "art").data
    for lp in me.loops:
        c = me.vertices[lp.vertex_index].co
        u, v = (spot[0] / KW, 1 - spot[1] / KD) if spot else (c.x / KW + 0.5, c.y / KD + 0.5)
        lay[lp.index].uv = min(max(u, 0.002), 0.998), min(max(v, 0.004), 0.996)
    return ob


def stadium(x0, y0, x1, y1, n):
    """Pill outline, n steps an end, counter-clockwise."""
    r = (y1 - y0) / 2
    out = []
    for cx, a0 in ((max(x1 - r, (x0 + x1) / 2), -90), (min(x0 + r, (x0 + x1) / 2), 90)):
        out += [
            (
                cx + r * math.cos(math.radians(a0 + 180 * i / n)),
                (y0 + y1) / 2 + r * math.sin(math.radians(a0 + 180 * i / n)),
            )
            for i in range(n + 1)
        ]
    return [q for i, q in enumerate(out) if math.dist(q, out[i - 1]) > 0.02]


def body(k, seg=6):
    def lp(inset, z):
        return geo.xy(geo.rrect(KW - 2 * inset, KD - 2 * inset, CORNER - inset, seg), z)

    return [
        lp(3.0, 1.6),
        lp(0.5, lambda x, y: 2.8 + 0.22 * (deck(y) - FRONT_Z)),
        lp(0, lambda x, y: deck(y) - 2.0),
        lp(0.35, lambda x, y: deck(y) - 0.7),
        lp(1.3, lambda x, y: deck(y)),
    ]


def keyboard(k):
    out = [worn(geo.loft("kcase", body(k), k))]
    geo.shade(out[0], math.radians(35))
    for x0, y0, x1, y1, s in keys():
        (l, t), (r, d) = mm(x0, y0), mm(x1, y1)
        a, b, c, e = l - KW / 2 + 0.6, KD / 2 - d + 0.6, r - KW / 2 - 0.6, KD / 2 - t - 0.6
        low = s[:5] == "arrow" or y1 < 280

        def lp(i, h, a=a, b=b, c=c, e=e, n=8 if low else 11):
            return geo.xy(stadium(a + i, b + i, c - i, e - i, n), lambda x, y: deck(y) + h)

        dip = 0.18 if low else 0.38
        rings = [(-0.05, -0.3), (0.08, LIFT - 0.55), (0.55, LIFT), ((e - b) * 0.27, LIFT - dip)]
        cap = geo.loft("caps", [lp(i, h) for i, h in rings], k, False, True)
        seen = [
            q for i, _h in rings for q in lp(max(i, 1.0), 0)
        ]  # the rim wears the key's own paint, not the dark of the well
        lay = pl.layer(cap.data, "art").data
        for v in cap.data.loops:
            q = seen[v.vertex_index]
            lay[v.index].uv = q.x / KW + 0.5, q.y / KD + 0.5
        out.append(cap)
        geo.shade(out[-1], math.radians(42))
    for i, x in enumerate(LIGHTS):
        cx, cy = mm(x, LIGHT_Y)
        cx, cy = cx - KW / 2, KD / 2 - cy
        lens = geo.face(
            "light",
            geo.xy(stadium(cx - 1.05, cy - 0.5, cx + 1.05, cy + 0.5, 6), lambda x, y: deck(y) + 0.05),
            (0, 0, 1),
            k,
        )
        out += tag(f"lamp_channel_{i}", worn(lens))
    # rear battery hump, feet, the switch on the left edge
    prof = [
        (KD / 2 - 24, 2.6),
        (KD / 2 - 20, 0.7),
        (KD / 2 - 7, 0.7),
        (KD / 2 - 3.2, 2.4),
        (KD / 2 - 3.2, 3.4),
        (KD / 2 - 24, 3.4),
    ]
    out.append(worn(geo.prism("hump", prof, "x", -KW / 2 + 12, KW / 2 - 12, k, 0.4, 1), (4, 40)))
    for x in (-KW / 2 + 24, KW / 2 - 24):
        out.append(worn(geo.box("kfoot", (18, 5, 1.8), (x, -KD / 2 + 11, 0), k, 0.4, 1), mm(1518, 1240)))
        out.append(worn(geo.box("kfoot", (18, 5, 0.9), (x, KD / 2 - 13, 0), k, 0.2, 1), mm(1518, 1240)))
    y = KD / 2 - mm(0, 245)[1]
    out.append(
        worn(
            geo.box("kslot", (0.5, 9.0, 2.6), (-KW / 2 + 0.2, y, deck(y) - 5.4), k, 0.2, 1),
            (mm(118, 397)[0], mm(118, 397)[1]),
        )
    )
    out.append(worn(geo.box("kswitch", (0.9, 3.6, 1.9), (-KW / 2 + 0.05, y + 2.1, deck(y) - 5.05), k, 0.3, 1), (4, 40)))
    return out


def far_keyboard(m):
    q = body(m, 2)
    return [
        geo.loft(
            "f",
            [q[0], q[2], geo.xy(geo.rrect(KW - 4, KD - 4, CORNER - 2, 2), lambda x, y: deck(y) + LIFT * 0.6)],
            m,
            False,
            True,
        )
    ]
