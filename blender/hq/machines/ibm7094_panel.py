"""The operator's side of the 7151 console: lamp panels with every lamp a part of its own, lit caps, keys, rocker switches."""

from machines import ibm7094_layout as lay
from machines import ibm7094_live as live
from machines.ibm7094_case import desk, face
from machines.ibm7094_kit import K, mark

C, PL = lay.C, lay.PLATE


class Desk:
    """Collects the objects of the panels: plates, legends on their clear ground, and lamps."""

    def __init__(self, arts, m):
        self.arts, self.m, self.out = arts, m, []

    def kit(self):
        return K(self.arts, self.m["print"])

    def add(self, k, name, angle=40):
        self.out.append(k.out(name, angle))
        return self.out[-1]

    def lamp(self, place, name, r=4.1, z=0.0):
        """A small clear bulb cap in a grey bezel ring."""
        k = self.kit()
        place(k)
        k.lens(0, 0, r, 3.4, "lens", 8, z)
        mark(self.add(k, "lamp", 60), f"lamp_{name}")

    def words(self, items, name):
        """Legends: (matrix frame, x, y, z, key) in one object."""
        k = K({"flat": {}, "rects": self.arts["legend"]}, self.m["legend"])
        for fr, x, y, z, key, w, h in items:
            fr(k)
            u0, v0, u1, v1 = k.rects[key][0]
            a, b = min(1, w / 25) / 2, min(1, h / 20) / 2
            um, vm, du, dv = (u0 + u1) / 2, (v0 + v1) / 2, u1 - u0, v1 - v0
            r = (um - du * a, vm - dv * b, um + du * a, vm + dv * b)
            k.quad([(x + i * a * 25, y + j * b * 20, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))], r)
        self.out.append(k.out(name))


def board(d, key, r):
    x0, x1, y0, y1 = r
    k = d.kit()
    face(k, (x0 + x1) / 2 - C, (lay.vy(y0) + lay.vy(y1)) / 2)
    w, h = x1 - x0, y1 - y0
    k.slab(-w / 2, w / 2, -h / 2, h / 2, 0, PL, "dark", 0.7, floor=False)
    k.label(key, w - 1.6, h - 1.6, 0, 0, PL + 0.45)
    d.add(k, f"board_{key}")


def cell(k, x0, x1, y0, y1, z, h=9, t=3.2, col="white"):
    """White frame round one or more caps; the caps lie in it."""
    k.slab(x0, x1, y0, y0 + t, z, z + h, col, 1.0, floor=False)
    k.slab(x0, x1, y1 - t, y1, z, z + h, col, 1.0, floor=False)
    k.slab(x0, x0 + t, y0 + t, y1 - t, z, z + h, col, 1.0, floor=False)
    k.slab(x1 - t, x1, y0 + t, y1 - t, z, z + h, col, 1.0, floor=False)


def cap(d, frame, x0, x1, y0, y1, z, name, tone):
    k = d.kit()
    frame(k)
    k.slab(
        x0, x1, y0, y1, z, z + 5, {live.RED: "capred", live.YELLOW: "capyellow"}.get(tone, "capwhite"), 0.8, floor=False
    )
    mark(d.add(k, "cap"), f"lamp_{name}")


def upright(d):
    """The three plates of the upright face and their lamps."""
    for key, r in (("upper", lay.UPPER), ("lower", lay.LOWER), ("right", lay.RIGHT)):
        board(d, key, r)
    rows = [
        (x, y, n)
        for y, names in zip((-150.5, -114.5, -78.5), live.UPPER, strict=True)
        for x, n in zip(lay.INDEX, names, strict=True)
    ]
    rows += [(x, -149.3, n) for x, n in zip((*lay.STATUS, *lay.FLAGS), (*live.STATUS, *live.FLAGS), strict=True)]
    rows += [(x, -114, n) for x, n in zip(lay.cols(20, 18), live.INSTRUCTION, strict=True)]
    rows += [(x, -77.7, n) for x, n in zip(lay.cols(23, 15), live.COUNTER, strict=True)]
    gap = [lay.WORD[0], *lay.WORD[3:]]
    rows += [(x, 0, n) for x, n in zip(gap, live.STORAGE, strict=True)]
    rows += [(x, 36, n) for x, n in zip(lay.WORD, live.ACCUMULATOR, strict=True)]
    rows += [(x, 72, n) for x, n in zip(gap, live.MQ, strict=True)]
    rows += [
        (x, y, n)
        for y, names in zip(lay.CHANNEL_ROWS, live.CHANNEL, strict=True)
        for x, n in zip(lay.CHANNEL, names, strict=True)
    ]
    rows += [(791, -77, "unmarked"), (888, -77, "trap_control")]
    for x, y, n in rows:
        d.lamp(lambda k, x=x, y=y: face(k, x - C, lay.vy(y), PL), n)
    words, k = [], d.kit()
    x0, x1, y0, y1 = lay.CAPS
    xm, mid = (x0 + x1) / 2, lambda y: lay.vy(y)
    fr = lambda kk: face(kk, -C, 0, PL)  # noqa: E731
    fr(k)
    for a, b in ((y0, -123.6), (-121.4, y1)):
        cell(k, x0, x1, mid(b), mid(a), 0)
        k.slab(xm - 1.4, xm + 1.4, mid(b), mid(a), 0, 9, "white", 1.0, floor=False)
    for i, n in enumerate(live.CAPS):
        a, b = ((y0, -123.6), (-121.4, y1))[i // 2]
        l, r = ((x0 + 3.4, xm - 1.6), (xm + 1.6, x1 - 3.4))[i % 2]
        cap(d, fr, l, r, mid(b) + 3.4, mid(a) - 3.4, 0, n, live.CAPS[n])
        words.append((fr, (l + r) / 2, (mid(a) + mid(b)) / 2, 5.2, n, 25, 20))
    d.add(k, "keyframes_upper")
    d.words(words, "legends_upper")
    words, k = [], d.kit()
    fr(k)
    x0, x1, y0, y1 = lay.STRIP
    h = (y1 - y0) / 6
    cells = (
        ["power"],
        ["mod_check_plus_6", "mod_check_minus_12"],
        ["cpr_power_check", "io_power_check"],
        ["console_power"],
        ["normal_off"],
        ["power_on"],
    )
    for i, names in enumerate(cells):
        a, b = mid(y0 + h * (i + 1)) + 0.5, mid(y0 + h * i) - 0.5
        cell(k, x0, x1, a, b, 0, 9, 3)
        q = (b - a - 6) / len(names)
        for j, n in enumerate(names):
            top = b - 3 - q * j
            if n in live.STRIP:
                cap(d, fr, x0 + 3.2, x1 - 3.2, top - q + 0.3, top - 0.3, 0, n, live.STRIP[n])
            else:
                k.slab(x0 + 3.2, x1 - 3.2, top - q + 0.3, top - 0.3, 0, 5, "capblack", 0.8, floor=False)
            words.append((fr, (x0 + x1) / 2, top - q / 2, 5.2, n, 25, min(20, q)))
    # emergency handle: a flat red blade on a post
    k.slab(788, 796, mid(-119), mid(-131), 0, 14, "black")
    k.slab(793, 807, mid(-109), mid(-141), 14, 20, "red", 1.6)
    words.append((fr, 800, mid(-125), 20.2, "pull", 13, 20))
    d.add(k, "keyframes_right")
    d.words(words, "legends_right")


def topbox(d):
    """Display of the index registers D to G, set on the roof."""
    b = lay.BOX
    x0, x1 = (x - C for x in b["x"])
    k = d.kit()
    y, z, h, dp = b["y"], b["z"], b["h"], b["d"]
    t = 5
    k.slab(x0, x1, y + 3, y + dp, z, z + h, "cream", 1.2)
    for a, bb, c, e in (
        (x0, x1, z, z + t),
        (x0, x1, z + h - t, z + h),
        (x0, x0 + t, z + t, z + h - t),
        (x1 - t, x1, z + t, z + h - t),
    ):
        k.slab(a, bb, y - 5, y + 3, c, e, "cream", 0.6)
    k.slab(x0 + 40, x1 - 60, y + 14, y + dp - 10, lay.TOP, z, "black")
    k.on(((x0 + x1) / 2, y + 2.6, z + h / 2))
    u0, v0, u1, v1 = k.rects["box"][0]
    f, g = t / (x1 - x0), t / h
    r = (u0 + (u1 - u0) * f, v0 + (v1 - v0) * g, u1 - (u1 - u0) * f, v1 - (v1 - v0) * g)
    w, q = (x1 - x0) / 2 - t, h / 2 - t
    k.quad([(-w, -q, 0), (w, -q, 0), (w, q, 0), (-w, q, 0)], r)
    d.add(k, "topbox")
    for names, dy in zip(live.BOX, b["rows"], strict=True):
        for x, n in zip(lay.INDEX, names, strict=True):
            d.lamp(lambda kk, x=x, dy=dy: kk.on((x0 + 28.5 + x, y + 2.6, z + h - dy)), n)
    d.lamp(lambda kk: kk.on((x0 + 367, y + 2.6, z + h - 62)), "multiple_tag_mode")


def sign(d):
    """The name plate on its two posts."""
    k = d.kit()
    x0, w, h, z = 772 - C, 488, 33, lay.TOP + 13
    for x in (x0 + 60, x0 + w - 60):
        k.slab(x - 3, x + 3, 262, 268, lay.TOP - 1, z + 2, "steel")
    k.slab(x0, x0 + w, 256, 262, z, z + h, "alu", 0.8)
    k.on((x0 + w / 2, 255.85, z + h / 2))
    k.label("sign", w - 1, h - 1)
    d.add(k, "sign")


ROCKER = [
    (0, -2),
    (64, -2),
    (64, 5),
    (60, 7.4),
    (43, 5.2),
    (38, 6.4),
    (32, 9.6),
    (26, 8.8),
    (21, 6.6),
    (4, 8.6),
    (0, 7),
]


def rocker(k, x0, x1, s0, s1, col, up=False):
    """A two-step rocker lying along the slope; `up` turns it to its other rest."""
    f = (s1 - s0) / 64
    prof = [((64 - s if up else s) * f, h) for s, h in ROCKER]
    if up:
        prof = prof[::-1]
    desk(k, 0, s1)
    k.ex(prof, x0, x1, col)


def desktop(d):
    """Keys and rockers of the left desk panel."""
    k = d.kit()
    a, b, s0, s1 = lay.ROCK
    w = (b - a) / 36
    groups = [1, 2, *[3] * 11]
    i = 0
    for g, n in enumerate(groups):
        for j in range(n):
            lead = 0.7 if j == 0 else 0.15
            tail = 0.7 if j == n - 1 else 0.15
            rocker(k, a + w * i + lead - C, a + w * (i + 1) - tail - C, s0, s1, "rocker" if g % 2 else "rocker2")
            i += 1
    a, b, s0, s1 = lay.SENSE
    w = (b - a) / 6
    for i in range(6):
        rocker(k, a + w * i + 0.3 - C, a + w * (i + 1) - 0.3 - C, s0, s1, "rocker", i < 3)
    rocker(k, lay.RESET[0] - C, lay.RESET[1] - C, *lay.RESET[2:], "rocker")
    rocker(k, lay.AUTO[0] - C, lay.AUTO[1] - C, *lay.AUTO[2:], "rocker", True)
    desk(k)
    for key, x, s in (("titles", 320, 140), ("numbers", 326, 222), ("sense", 643, 34), ("sense_n", 635 + 9.2, 118),
                      ("reset", 748, 225), ("automatic", 24, 40), ("manual", -6, 114)):  # fmt: skip
        k.label(key, *[q / 3.4 for q in k.rects[key][1]], x - C, -s, 0.2)
    d.add(k, "rockers")
    k, words = d.kit(), []
    desk(k)
    x0, x1, s0, s1 = lay.CLEAR
    cell(k, x0 - C, x1 - C, -s1, -s0, 0, 8, 3.6)
    k.slab(x0 + 4 - C, x1 - 4 - C, 4 - s1, -s0 - 4, 0, 4.6, "red", 0.8, floor=False)
    words.append((desk, (x0 + x1) / 2 - C, -(s0 + s1) / 2, 4.8, "clear", 25, 20))
    x0, x1, s0, s1 = lay.KEYS
    w, h = (x1 - x0) / 7, (s1 - s0) / 2
    top = ("reset", None, "red", "display_indicators", "display_effective", "load_tape", "load_cards")
    low = ("start", "start", "multiple_step", "single_step", "enter_mq", "enter_instruction", "display_storage")
    for r, names in enumerate((top, low)):
        a, b = -s0 - h * (r + 1) + 0.4, -s0 - h * r - 0.4
        cell(k, x0 - C, x1 - C, a, b, 0, 8, 3.4)
        i = 0
        while i < 7:
            n = names[i]
            e = 2 if n == "start" else 1
            l, q = x0 + w * i - C, x0 + w * (i + e) - C
            if i + e < 7:
                k.slab(q - 1.3, q + 1.3, a + 3, b - 3, 0, 8, "white", 0.8, floor=False)
            col = "red" if n in (None, "red") else "capblack"
            k.slab(
                l + 1.6 + (1.8 if i == 0 else 0),
                q - 1.6 - (1.8 if i + e == 7 else 0),
                a + 3.6,
                b - 3.6,
                0,
                4.6,
                col,
                0.8,
                floor=False,
            )
            if col == "capblack":
                words.append((desk, (l + q) / 2, (a + b) / 2, 4.8, n, 25, 20))
            i += e
    d.add(k, "deskkeys")
    d.words(words, "legends_desk")
