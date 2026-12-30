"""One main frame of the IBM 7094, 29 1/2 x 56 x 69 in: welded frame with light trim, side covers, and four upright logic gates behind the
narrow front. The two covers in front of each gate are fixed to its end and come out with it. Two gates make a tower on casters.

IBM's plans call the front the narrow side: GC22-6706-2, page 49; CE installation instructions, figures 5-2 to 5-9.
"""

import geo
from machines.ibm7094.kit import box, K, mark

W, D, H = 374.6, 711.2, 1752.6  # half width, half depth, height
TRIM = 19
LINE = 1060  # joint between the upper and the lower covers
KICK = 204
SLIDE = 863.6  # 34 in
GATE_L = 800
INNER = W - TRIM - 3
PITCH = 2 * INNER / 4
GATES = "abcd"
ROW = 1365.6  # height of the row of cards that comes out


def gate_x(i):
    return -INNER + PITCH * (i + 0.5)


def shell(m, arts, mat, cx, right=True, left=True):
    """Posts, rails, roof, floor, rear, kick plates and side covers: {name: [objects]}."""
    k = K(arts, mat)
    x0, x1 = cx - W, cx + W
    for x in (x0, x1 - TRIM):
        for y in (-D, D - TRIM):
            k.slab(x, x + TRIM, y, y + TRIM, 60, H, "trim")
        k.slab(x, x + TRIM, -D + TRIM, D - TRIM, H - TRIM, H, "trim")
        k.slab(x, x + TRIM, -D + TRIM, D - TRIM, KICK - 9, KICK, "trim")
        k.slab(x, x + TRIM, -D + TRIM, D - TRIM, 60, 72, "trim")
    for y in (-D, D - TRIM):
        k.slab(x0 + TRIM, x1 - TRIM, y, y + TRIM, H - TRIM, H, "trim")
    k.slab(x0 + TRIM, x1 - TRIM, D - 8, D, 60, 72, "trim")
    k.slab(x0 + TRIM, x1 - TRIM, D - 8, D, KICK - 9, KICK, "trim")
    k.slab(x0 + 4, x1 - 4, -D + 112, D - 4, 72, 76, "void")
    for s in (-1, 1):
        for y in (-D + 175, D - 175):
            k.slab(cx + s * 295 - 9, cx + s * 295 + 9, y - 40, y + 40, 40, 60, "frame")
            k.at(cx + s * 295, y, 38).tube([(38, -16), (38, 16)], "rubber", "x", 14)
            k.at()
            k.at(cx + s * 270, y - (70 if y < 0 else -70), 0).tube(
                [(38, 0), (38, 12), (10, 16), (10, 60)], "black", "z", 14
            )
            k.at()
    out = {"frame": [k.out("frame_metal")]}
    out["roof"] = [box("roof", x0 + TRIM, x1 - TRIM, -D + TRIM, D - TRIM, H - 9, H - 3, m["side"], 1.0)]
    for s, on in ((-1, left), (1, right)):
        xs = sorted((cx + s * (W - 5), cx + s * (W - 1)))
        third = (2 * D - 2 * TRIM) / 3
        for i in range(3):
            y = -D + TRIM + third * i
            n = f"side_{'left' if s < 0 else 'right'}_{i + 1}"
            obs = [box("sidecover", *xs, y + 1.6, y + third - 1.6, KICK + 2, H - TRIM - 2, m["side"], 0.8)]
            kk = K(arts, mat)
            if on:
                a, b = (y + 1.6, y + third - 1.6) if s > 0 else (y + third - 1.6, y + 1.6)
                grid(kk, (cx + s * (W - 3), a, 74), (0, s, 0), abs(b - a), KICK - 11 - 74)
                obs.append(kk.out("sidekick"))
            out[n] = obs
    kk = K(arts, mat)
    grid(kk, (cx + W - TRIM, D - 3, 74), (-1, 0, 0), 2 * (W - TRIM), KICK - 11 - 74, 2)
    out["kick_rear"] = [kk.out("kick_rear")]
    return out


def grid(k, org, right, w, h, fields=1):
    """Kick plate of expanded metal in a dark sheet frame."""
    k.on(org, right)
    t = 7
    k.slab(0, w, 0, h, -6, -4, "void")
    for a, b, c, d in ((0, w, 0, t), (0, w, h - t, h), (0, t, t, h - t), (w - t, w, t, h - t)):
        k.slab(a, b, c, d, -4, 0, "black")
    if fields == 2:
        k.slab(w / 2 - 4, w / 2 + 4, t, h - t, -4, 0, "black")
    u0, v0, u1, v1 = k.rects["mesh"][0]
    n = max(1, round((w - 2 * t) / 180))
    q = (w - 2 * t) / n
    for i in range(n):
        a = t + q * i
        k.quad([(a, t, -3.4), (a + q, t, -3.4), (a + q, h - t, -3.4), (a, h - t, -3.4)], (u0, v0, u1, v1))


def tail(m, arts, mat, cx):
    """Rear tower with the cable connectors (the tail gates) behind two rear covers."""
    k = K(arts, mat)
    for y0, y1 in ((D - 292, D - 20),):
        k.slab(cx - 346, cx + 346, y0, y0 + 20, KICK, KICK + 20, "gate")
        for x in (cx - 346, cx + 326):
            k.slab(x, x + 20, y0, y0 + 20, KICK, H - 40, "gate")
        k.slab(cx - 346, cx + 346, y0, y0 + 20, H - 60, H - 40, "gate")
    k.slab(cx - 340, cx + 340, D - 286, D - 280, KICK + 20, H - 60, "gate")
    for z in (KICK + 60, KICK + 760):
        for s in (-1, 1):
            k.on((cx + s * 166, D - 279.4, z + 320), (-1, 0, 0), (0, 0, 1))
            for v in (-160, 160):
                k.label("tailgate", 320, 320, 0, v)
    k.at()
    return [k.out("tailgate")]


def rear_covers(m, cx):
    w = (2 * W - 2 * TRIM) / 2
    return [
        box(
            "rearcover",
            cx - W + TRIM + w * i + 1.6,
            cx - W + TRIM + w * (i + 1) - 1.6,
            D - 9,
            D - 3,
            KICK + 2,
            H - TRIM - 2,
            m["dark"],
            0.9,
        )
        for i in range(2)
    ]


def gate(m, arts, mat, cx, i, number):
    """One gate: its two covers, frame, four panels with the wires outside and the cards inside, caster. y is that of the shut frame."""
    x = cx + gate_x(i)
    wire = -1 if i % 2 == 0 else 1  # the pin side looks out of the pair
    y0, y1 = -D + 16, -D + 16 + GATE_L
    k = K(arts, mat)
    a, b = x - PITCH / 2 + 1.6, x + PITCH / 2 - 1.6
    out = []
    upper = "blue2" if i == 0 else "blue"
    out.append(box("cover_up", a, b, -D + 1, -D + 9, LINE + 24, H - TRIM - 4, m[upper], 1.4, 2))
    out.append(box("cover_low", a, b, -D + 1, -D + 9, KICK + 3, LINE - 8, m["dark"], 1.4, 2))
    k.slab(a, b, -D + 3, -D + 9, LINE - 5, LINE + 3, "trim")
    fa, fb = x - 74, x + 74
    k.slab(x - PITCH / 2, x + PITCH / 2, -D + 9, -D + 16, KICK + 3, H - TRIM - 4, "black")
    zs = (KICK + 14, KICK + 34, 939, 959, H - 60, H - 40)
    for z in (0, 2, 4):
        k.slab(fa, fb, y0, y1, zs[z], zs[z + 1], "gate")
    for y in (y0, y0 + 390, y1 - 20):
        for z0, z1 in ((zs[1], zs[2]), (zs[3], zs[4])):
            k.slab(fa, fb, y, y + 20, z0, z1, "gate")
    for y in (y0 + 20, y0 + 410):
        for z0, z1 in ((zs[1], zs[2]), (zs[3], zs[4])):
            w, h = 370 if y < y0 + 100 else 370, z1 - z0
            for s, key, dx in ((wire, "wiring", 62), (-wire, "cards", 58)):
                if (i, key) == (0, "cards") and y < y0 + 100 and z0 > 900:
                    empty_row(k, x, y, w, z0, z1)
                    continue
                k.on((x + s * dx, y + w / 2, (z0 + z1) / 2), (0, s, 0))
                k.label(key, w, h)
            k.at()
    k.at(x, y0 + 62, 34).tube([(26, -12), (26, 12)], "rubber", "x", 12)
    k.at()
    k.slab(x - 16, x + 16, y0 + 40, y0 + 84, 60, KICK + 14, "black")
    k.slab(a, b, -D + 6, -D + 12, KICK - 13, KICK + 5, "black")
    if i in (1, 2):  # the kick plate comes out with the inner gate of each pair
        e = K(arts, mat)
        grid(e, (x - PITCH * (1.5 if i == 1 else 0.5) + 0.5, -D + 5, 64), (1, 0, 0), 2 * PITCH - 1, KICK - 11 - 64)
        out.append(e.out("kick_front"))
    out.append(k.out("gate"))
    if i == 0:
        out += strip(m, arts, mat, a, b, number)
    if i == 3:
        kk = K(arts, mat)
        kk.on((b - 47, -D + 0.6, H - TRIM - 26))
        kk.slab(-39, 39, -10.5, 10.5, 0, 1.6, "trim")
        kk.label(f"badge_{number}", 78, 21, 0, 0, 1.75)
        out.append(kk.out("badge"))
    return out


def empty_row(k, x, y, w, z0, z1):
    """Card panel with an open row of sockets; the open version draws its cards out of it."""
    u0, v0, u1, v1 = k.rects["cards"][0]
    a, b = ROW - 32, ROW + 32
    k.at()
    for p, q in ((z0, a), (b, z1)):
        vp, vq = (v0 + (v1 - v0) * (t - z0) / (z1 - z0) for t in (p, q))
        k.quad([(x + 58, y, p), (x + 58, y + w, p), (x + 58, y + w, q), (x + 58, y, q)], (u0, vp, u1, vq))
    k.slab(x - 61, x - 60, y, y + w, a, b, "black")
    k.slab(x - 60, x + 58, y, y + w, a - 1, a, "gate")
    k.slab(x - 60, x + 58, y, y + w, b, b + 1, "gate")


def strip(m, arts, mat, a, b, number):
    """Grey control strip that stands in front of the first cover: frame label and three pairs of caps."""
    z0, z1 = LINE + 36, H - TRIM - 18
    out = [box("strip", a + 14, b - 6, -D - 24, -D + 1, z0, z1, m["strip"], 2.4, 2)]
    k = K(arts, mat)
    x, top = (a + b) / 2 + 4, z1 - 112
    k.on((x, -D - 24, top)).grow(1.12)
    k.slab(-20, 20, 5, 12, 0, 1.2, "black")
    k.label("frame_01" if number == "7110" else "frame_03", 40, 6, 0, 8.5, 1.3)
    rows = (
        ("capblack", "capcream"),
        ("capgreen", "capcream"),
        ("capred", "capred") if number == "7110" else ("capcream", "capred"),
    )
    words = []
    for r, pair in enumerate(rows):
        z = -4 - 45 * r
        for u0, u1, v0, v1 in (
            (-37, 37, z - 41, z - 37),
            (-37, 37, z - 4, z),
            (-37, -33.5, z - 37, z - 4),
            (33.5, 37, z - 37, z - 4),
            (-1.6, 1.6, z - 37, z - 4),
        ):
            k.slab(u0, u1, v0, v1, 0, 9, "capframe", 0.9, floor=False)
        for s, col in zip((-1, 1), pair, strict=True):
            c = s * 17.5
            if r == 0 and s == 1:
                kk = K(arts, mat)
                kk.on((x, -D - 24, top)).grow(1.12)
                kk.slab(c - 15.6, c + 15.6, z - 36.6, z - 4.4, 0, 5.5, col, 0.8, floor=False)
                out.append(mark(kk.out("lampcap"), f"lamp_{'processor' if number == '7110' else 'multiplexor'}_power"))
            else:
                k.slab(c - 15.6, c + 15.6, z - 36.6, z - 4.4, 0, 5.5, col, 0.8, floor=False)
            if r == 0 and s == -1:
                words.append((c, z - 20.5))
    out.append(k.out("caps_strip"))
    kk = K({"flat": {}, "rects": arts["legend"]}, m["legend"])
    kk.on((x, -D - 24, top)).grow(1.12)
    for c, v in words:
        kk.label("power", 25, 20, c, v, 5.7)
    out.append(kk.out("legends_strip"))
    return out


def far(m, c):
    """Both frames as plain boxes with their front set in light trim."""
    out = []
    for cx in (-W - 1, W + 1):
        out.append(box("f", cx - W, cx + W, -D, D, 60, H, c))
        out.append(box("f", cx - INNER + 11, cx - INNER + PITCH - 4, -D - 24, -D, LINE + 36, H - TRIM - 18, c))
        for s in (-1, 1):
            for y in (-D + 175, D - 175):
                out.append(geo.cylinder("f", 38, cx + s * 295 - 16, cx + s * 295 + 16, "x", c, (y, 38), 8))
    return out
