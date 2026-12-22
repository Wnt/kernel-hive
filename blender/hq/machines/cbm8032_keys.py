"""Business keyboard of the CBM 8032: 73 sculpted caps, the long space bar, the plate that carries them.
Built flat (x, y = -distance down the slope, z = height over the deck); cbm8032_case.deck lays it on the slope."""

import geo
import keyboard
from machines import cbm8032_art as art8032
from machines import cbm8032_kit as kit

U = 19.05
X0, V0 = -185.4, 77.2  # left edge of the arrow key, upper edge of the first row
SPACE = (X0 + 2.5 * U, X0 + 11.5 * U, V0 + 4 * U + 0.4, V0 + 4 * U + 20.6)
FOOT = -1.5


def wells(g=1.9):
    """Outlines of the two cut-outs in the cover, stepped like the rows."""

    def x(u, s):
        return X0 + u * U + s * g

    def v(r):
        return -(V0 + r * U)

    s0, s1 = SPACE[0] - g, SPACE[1] + g
    main = [(x(0, -1), v(0) + g), (x(16, 1), v(0) + g), (x(16, 1), v(1) - 0.6), (x(15.5, 1), v(1) - 0.6), (x(15.5, 1), v(2) + 0.6), (x(15.75, 1), v(2) + 0.6),
            (x(15.75, 1), v(4) - g), (s1, v(4) - g), (s1, -SPACE[3] - g), (s0, -SPACE[3] - g), (s0, v(4) - g), (x(-0.25, -1), v(4) - g),
            (x(-0.25, -1), v(2) + 0.6), (x(0, -1), v(2) + 0.6)]  # fmt: skip
    a = art8032.PADX
    pad = [(x(a, -1), v(0) + g), (x(a + 3, 1), v(0) + g), (x(a + 3, 1), v(4) - g), (x(a, -1), v(4) - g)]
    return [kit.round_poly(main[::-1], 0.8, 1), kit.round_poly(pad[::-1], 0.8, 1)]


def keys(m, arts):
    ks = []
    for (x, row, w, _), rect in zip(art8032.layout(), arts["keys"], strict=True):
        k = keyboard.Key(X0 + x * U, V0 + row * U, w * U, U, (), "a", row, 0.7)
        k.rect = rect
        ks.append(k)
    sculpt = {0: (1.2, 5), 1: (0.4, 2), 2: (0.0, -2), 3: (0.6, -6)}
    caps = keyboard.caps("caps", ks, {"a": m["key"]}, (*arts["blank"], *arts["blank"]), art8032.TOP, 14.0, 1.0, sculpt, 1.4, True, 2, False)
    return [geo.move(caps, (0, 0, FOOT)), space(m, arts["blank"])]


def space(m, blank):
    """Long bar: flat, faintly hollow top, steep front skirt."""
    x0, x1, v0, v1 = SPACE
    prof = [(-v1, FOOT), (-v1 + 0.4, 2.0), (-v1 + 5.0, 12.4), (-v1 + 5.8, 13.0), (-v1 + 11.5, 12.6), (-v0 - 2.2, 13.4), (-v0 - 1.6, 12.8), (-v0, FOOT)]
    ins = [0, 0.3, 2.2, 2.8, 2.8, 2.8, 2.4, 0]
    loops = [[(x + s * i, y, z) for (y, z), i in zip(prof, ins, strict=True)] for x, s in ((x0 + 0.4, 1), (x1 - 0.4, -1))]
    ob = geo.loft("spacebar", loops, m["key"])
    geo.bevel(ob, 0.5, 2, 25)
    uv = (ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")).data
    for q in uv:
        q.uv = blank
    return ob


def plate(m):
    """Bare plate under the keys with its black screws; from above only its dark side shows between the caps."""
    y0, y1 = -(V0 - 8), -(SPACE[3] + 6)
    xm, w = 2.5, 396.0
    o = [geo.box("keyfloor", (w - 4, y0 - y1 - 4, 0.6), (xm, (y0 + y1) / 2, -11.0), m["void"], 0),
         geo.box("keyplate", (w, y0 - y1, 1.6), (xm, (y0 + y1) / 2, -13.0), m["alu"], 0)]  # fmt: skip
    for i in range(6):
        for y in (y0 - 4.5, y1 + 4.5):
            o.append(geo.cylinder("kscrew", 3.4, -14.6, -12.9, "z", m["dark"], (xm + (i - 2.5) * 74, y), 8))
    o.append(geo.box("kplug", (66, 9, 8), (xm + 14, y0 + 3, -21), m["white"], 0.6, 1))
    return o
