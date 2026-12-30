"""Keyboard of the TRS-80 Model III: 65 tall caps, the long bar, the black moulding they stand in, reset button and RAM plate.
Built flat: x as in the case, y up the slope, z off the plane of the silver deck; trs80m3_case.ondeck lays it down."""

import geo
import keyboard
from machines.trs80m3 import art as art3

BASE = -3.2  # the flat border of the black moulding lies this deep in the opening
PAD = 0.4  # and its raised field here
FOOT = -4.0  # lower edge of the caps
SPACE = (-146.6, 6.8, 14.4, 32.6)
U = art3.U


def wells(g=1.4):
    """Outlines of the two openings for the keys, stepped with the rows; counter-clockwise."""
    v = [112.0, 92.9, 73.85, 54.8, 35.75]
    a, b = SPACE[0] - 1.6, SPACE[1] + 1.8
    r = [(-188.5, 59.15), (-198.1, 68.6), (-193.4, 73.3), (-193.4, 54.25)]
    lo, hi = [x[0] - g for x in r], [x[1] + g for x in r]
    main = [(a, SPACE[2] - 1.0), (b, SPACE[2] - 1.0), (b, v[4] - g), (hi[3], v[4] - g), (hi[3], v[3] - g), (hi[2], v[3] - g), (hi[2], v[2] + g), (hi[1], v[2] + g),
            (hi[1], v[1] + g), (hi[0], v[1] + g), (hi[0], v[0] + g), (lo[0], v[0] + g), (lo[0], v[1] + g), (lo[1], v[1] + g), (lo[1], v[2] - g + 0.01),
            (lo[2], v[2] - g), (lo[2], v[4] - g), (a, v[4] - g)]  # fmt: skip
    x0, x1 = 93.6 - g, 93.6 + 3 * U + g
    return [main, [(x0, v[4] - g), (x1, v[4] - g), (x1, v[0] + g), (x0, v[0] + g)]]


def moulding(m):
    """Black bezel: a flat border, a step up to the field, wells, the sunk seat of the reset button, a thin line round the
    right-hand end."""
    b = m["keybezel"]
    v0, v1 = 0.3, 123.4
    plate = geo.prism("keybezel", geo.rrect(437, v1 - v0, 5, 3, 0, (v0 + v1) / 2), "z", BASE - 2.5, BASE, b)
    x0, x1, y0, y1 = -205.5, 205.5, 5.0, 119.5

    def ring(g, z):
        return geo.xy(geo.rrect(x1 - x0 - 2 * g, y1 - y0 - 2 * g, 9 - g, 4, 0, (y0 + y1) / 2), z)

    field = geo.loft(
        "keybezel",
        [ring(0, BASE - 1.5), ring(0, BASE + 0.6), ring(0.5, PAD - 0.9), ring(1.4, PAD - 0.2), ring(2.6, PAD)],
        b,
    )
    ways = [geo.prism("s", w, "z", -20, 20, None) for w in wells()]
    geo.cut(plate, [geo.box("s", (2 * x1 - 6, y1 - y0 - 6, 20), (0, (y0 + y1) / 2, -14), None, 0)], b)
    hollow = geo.box("s", (2 * x1 - 7, y1 - y0 - 7, 20), (0, (y0 + y1) / 2, PAD - 22.4), None, 0)
    geo.cut(field, [hollow], b)
    geo.cut(field, ways, m["dull"])
    rx, ry = 183.0, 95.5
    seat = [
        geo.xy(geo.rrect(w, h, 0.4, 1, rx, ry + dy), z)
        for w, h, dy, z in (
            (20.5, 17.5, 0, 6),
            (20.5, 17.5, 0, PAD),
            (12.4, 12.6, -2.2, PAD - 4.6),
            (12.4, 12.6, -2.2, -20),
        )
    ]
    geo.cut(field, [geo.loft("s", seat, None)], b)
    out = [plate, field]
    # collars of the wells: the walls a visitor sees between the caps and the edge
    for w in wells():
        n = len(w)
        for i in range(n):
            (px, py), (qx, qy) = w[i], w[(i + 1) % n]
            if abs(px - qx) + abs(py - qy) > 2:
                out.append(
                    geo.face(
                        "collar",
                        [(px, py, PAD - 2), (qx, qy, PAD - 2), (qx, qy, -11), (px, py, -11)],
                        (py - qy, qx - px, 0),
                        m["void"],
                    )
                )
    # raised hairline round reset button and plate
    x, y, w, h = 187.0, 72.0, 26.0, 78.0
    line = [
        geo.xy(geo.rrect(w - 2 * g, h - 2 * g, 0.3, 1, x, y), z)
        for g, z in ((0, PAD - 0.2), (0, PAD + 0.25), (0.5, PAD + 0.25), (0.5, PAD - 0.2))
    ]
    out.append(geo.loft("hairline", line, b, False, False))
    out.append(geo.box("keyfloor", (404, 108, 0.6), (0, 63, -12.0), m["void"], 0))
    return out


def caps(m, arts):
    made, ks = arts["keys"], []
    for (x, v, w, name), rect in zip(art3.layout(), made["rects"], strict=True):
        r = next(i for i, e in enumerate((92, 73, 54, 35)) if v > e)
        k = keyboard.Key(x, -(v + U), w, U, (), art3.tone(name), r, 0.75)
        k.rect = rect
        ks.append(k)
    sculpt = {0: (-0.6, 7), 1: (-3.0, 3), 2: (-4.0, -1), 3: (-3.9, -5)}
    out = []
    for t in ("black", "cream"):  # the sides take the colour of `white`
        some = [k for k in ks if k.tone == t]
        ob = keyboard.caps(
            "caps", some, {t: m["key"]}, (*made[t], *made[t]), art3.TOP, 16.2, 0.9, sculpt, 1.5, True, 2, False
        )
        out.append(geo.move(ob, (0, 0, FOOT)))
    x0, x1, v0, v1 = SPACE
    prof = [
        (v0, FOOT),
        (v0 + 0.8, 0.0),
        (v0 + 2.2, 4.4),
        (v0 + 3.2, 5.3),
        (v0 + 10.6, 4.8),
        (v1 - 2.6, 5.8),
        (v1 - 1.8, 5.2),
        (v1, FOOT),
    ]
    ins = [0, 0.4, 2.0, 2.6, 2.6, 2.6, 2.2, 0]
    ob = geo.loft(
        "spacebar",
        [[(x + s * i, y, z) for (y, z), i in zip(prof, ins, strict=True)] for x, s in ((x0, 1), (x1, -1))],
        m["key"],
    )
    geo.bevel(ob, 0.6, 2, 25)
    uv = (ob.data.uv_layers.get("art") or ob.data.uv_layers.new(name="art")).data
    for q in uv:
        q.uv = made["black"]
    return [*out, ob]


def extras(m, arts):
    """Orange reset button deep in its seat, and the chrome plate that tells the size of the memory."""
    x, y = 183.0, 93.3
    out = [
        geo.box("resetrim", (11.6, 11.6, 6), (x, y, -8.6), m["steel"], 0.8, 1),
        geo.box("reset", (9.8, 9.8, 6), (x, y, -7.8), m["orange"], 0.7, 2),
    ]
    out += [geo.box("ram", (17, 20.7, 2.2), (185.0, 49.0, PAD - 0.4), m["steel"], 0.7, 2),
            geo.decal("ramart", 15.4, 19.0, (185.0, 49.0, PAD + 1.84), (1, 0, 0), (0, 1, 0), m["plate"], arts["ram"][0])]  # fmt: skip
    return out


def keyboard_set(m, arts):
    return moulding(m), caps(m, arts), extras(m, arts)
