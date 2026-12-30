"""Keyboard of the Symbolics console (Symbolics 364000, Micro Switch keys), 88 keys. Every legend, colour and width is read from the
square photo commons-keyboard.jpg; the size 470 x 241 mm follows from the pitch of its keys. Heights and the underside are estimates.

Own frame: middle of the case on the table, front -Y."""

import math

import geo
import keyboard as kb

from machines.onyx.shape import slab
from machines.set_symbolics3600.art import CREAM, DARK, GREY, LIGHT, TOP

U = kb.U
W, D, SLOPE = 470.0, 241.0, 9.0
Z0 = 24.0  # height of the top's plane over the front edge
KEYS_Y = D / 2 - 44.7  # rear edge of the key block
CORD = (-168.0, D / 2, 26.0)


def _rows():
    """(row, width in units, legend, ground, ink)."""
    c, g = (LIGHT, CREAM), (LIGHT, GREY)
    k = (DARK, CREAM)
    yield [
        (2, s, *c)
        for s in (
            "FUNCTION",
            "ESCAPE",
            "REFRESH",
            "SQUARE",
            "DISC",
            "TRIANGLE",
            "CLEAR INPUT",
            "SUSPEND",
            "RESUME",
            "ABORT",
        )
    ]
    pairs = [*zip("!@#$%^&*()_+~{}", "1234567890-=`\\|", strict=True)]
    yield [(2, "NETWORK", *c), (1, ":", *k), *((1, p, *k) for p in pairs), (2, "HELP", *c)]
    yield [
        (2, "LOCAL", *c),
        (1.5, "TAB", *c),
        *((1, s, *k) for s in "QWERTYUIOP"),
        (1, ("[", "("), *k),
        (1, ("]", ")"), *k),
        (1, ("BACK", "SPACE"), *c),
        (1.5, "PAGE", *c),
        (2, "COMPLETE", *c),
    ]
    yield [
        (2, "SELECT", *c),
        (1.75, "RUB OUT", *c),
        *((1, s, *k) for s in "ASDFGHJKL"),
        (1, (":", ";"), *k),
        (1, ('"', "'"), *k),
        (2, "RETURN", *c),
        (1.25, "LINE", *c),
        (2, "END", *c),
    ]
    yield [(1, ("CAPS", "LOCK"), *g), (1.25, "SYMBOL", *g), (2, "SHIFT", *g), *((1, s, *k) for s in "ZXCVBNM"), (1, ("<", ","), *k), (1, (">", "."), *k), (1, ("?", "/"), *k), (2, "SHIFT", *g),
           (1.25, "SYMBOL", *g), (1.25, "REPEAT", *g), (1.25, ("MODE", "LOCK"), *g)]  # fmt: skip
    yield [
        (1, "HYPER", *g),
        (1, "SUPER", *g),
        (1, "META", *g),
        (1.75, "CONTROL", *g),
        (9, "", *g),
        (1.75, "CONTROL", *g),
        (1, "META", *g),
        (1, "SUPER", *g),
        (1, "HYPER", *g),
        (1.5, "SCROLL", *c),
    ]


def keys():
    """(light keys, dark keys), their `items` = (ground, ink, legend)."""
    out = {LIGHT: [], DARK: []}
    for r, spec in enumerate(_rows()):
        x = -10 * U
        for w, words, ground, ink in spec:
            q = kb.Key(x, r * U, w * U, U, (ground, ink, words), row=min(r, 4), dish=-0.5 if w == 9 else 0.75)
            out[ground].append(q)
            x += w * U
        assert abs(x - 10 * U) < 0.01, (r, x / U)
    return out[LIGHT], out[DARK]


def top_z(y):
    return Z0 + (y + D / 2) * math.tan(math.radians(SLOPE))


def case(m):
    """Upper shell: a slab with a sloping top and a level lower edge, its rear a little narrower than its front."""

    def loop(q, drop=None, level=None):
        pts = geo.rrect(W - 2 * q, D - 2 * q, max(17.0 - q, 1.0), 6)
        out = []
        for x, y in pts:
            x *= 1.0 - 0.016 * (y / D + 0.5)
            out.append(geo.Vector((x, y, level if level is not None else top_z(y) - drop)))
        return out

    arc = geo.edge_arc(5.0, 4)
    loops = [
        loop(9.0, level=11.0),
        loop(3.2, level=8.6),
        loop(1.4, level=8.4),
        loop(0.3, level=10.0),
        *(loop(q, k) for q, k in reversed(arc)),
        loop(12.0, 0.0),
    ]
    return geo.loft("kbd_case", loops, m["paint"])


def keyboard(m, arts):
    light, dark = keys()
    body = case(m)
    cutter = kb.well(light, -9.0, 30.0, 1.0, 1.5)
    kb.tilt_onto(cutter, SLOPE, KEYS_Y, top_z(KEYS_Y))
    geo.cut(body, [cutter], m["black"])
    out = [body]
    for name, group in (("light", light), ("dark", dark)):
        made = arts["setkeys"][name]
        kb.assign(group, made)
        caps = kb.caps(
            "caps_" + name,
            group,
            {"a": m["key"]},
            made["white"],
            TOP,
            11.6,
            1.5,
            {0: (1.2, 7), 1: (0.9, 5), 2: (0.2, 1), 3: (0.0, -3), 4: (0.4, -7)},
            2.3,
            True,
            3,
        )
        out.append(kb.tilt_onto(caps, SLOPE, KEYS_Y, top_z(KEYS_Y) - 1.4))
    # the lower tray stands on four rubber feet; its rear end is deeper
    y0, y1 = -D / 2 + 12, D / 2 - 14
    out.append(
        geo.prism(
            "kbd_tray", [(y0, 2.0), (y1, 2.0), (y1, 40.0), (y0, 11.5)], "x", -W / 2 + 14, W / 2 - 14, m["tray"], 1.5
        )
    )
    out += [
        geo.cylinder("kbd_foot", 6.5, 0.0, 2.4, "z", m["rubber"], (sx * 200, y), 12)
        for sx in (-1, 1)
        for y in (-92, 88)
    ]
    # the word: 71 mm wide, its end 187 mm right of the middle, 25 mm from the rear edge
    c, s = math.cos(math.radians(SLOPE)), math.sin(math.radians(SLOPE))
    rect, asp = arts["setword"]
    wide = 71.0 * 1866 / 1840
    y = D / 2 - 26.0
    out.append(
        geo.decal(
            "d_word",
            wide,
            wide / asp,
            (187 - 35.5, y - 0.12 * s, top_z(y) + 0.14),
            (1, 0, 0),
            (0, c, s),
            m["decal"],
            rect,
        )
    )
    out.append(slab("kbd_exit", CORD[0] - 5, CORD[0] + 5, D / 2 - 6, D / 2 + 2, 20.0, 32.0, m["rubber"], 1.5, 2))
    return out


def far(mat):
    prof = [(-D / 2, 6), (D / 2, 6), (D / 2, top_z(D / 2)), (-D / 2, top_z(-D / 2))]
    k = geo.prism(
        "f",
        [
            (-114, 36),
            (KEYS_Y, top_z(KEYS_Y) - 4),
            (KEYS_Y, top_z(KEYS_Y) + 9),
            (KEYS_Y - 6 * U, top_z(KEYS_Y - 6 * U) + 8),
        ],
        "x",
        -10 * U,
        10 * U,
        mat,
    )
    return [geo.prism("f", prof, "x", -W / 2, W / 2, mat), k]
