"""Keyboard of the Consul 254, placed after the drawing in its manual: 53 round-shouldered grey keys on a grey plate, no link to the types."""

import geo
from keyboard import Key, assign, caps, tilt_onto
from machines import consul254_layout as lay

CAP = 16.4


def keys():
    out = []

    def add(px, py, up, low="", w=CAP, h=CAP, row=2):
        out.append(Key(lay.kx(px) - w / 2, lay.kw(py) - h / 2, w, h, (up, low), row=row, dish=0.7))

    for n, (y, x, signs) in enumerate(lay.ROWS):
        for i, (up, low) in enumerate(signs):
            wide = 2.2 if up in ("ВР", "НР") else 0
            add(x + 54.2 * i + (3 if up == "НР" else 0), y, up, low, CAP + wide, row=n)
    for x, up in lay.UPPER:
        add(x, 176, up, w=17.4, h=16.4, row=0)
    return out


def bar(name, px0, px1, py0, py1, m, cut=None, z=9.5):
    """One of the long plain keys: a rounded block in the frame of the plate; `cut` bevels its outer lower corner."""
    x0, x1, y0, y1 = lay.kx(px0), lay.kx(px1), -lay.kw(py1), -lay.kw(py0)
    pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    if cut == "l":
        pts = [(x0 + 17, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0 + 9)]
    if cut == "r":
        pts = [(x0, y0), (x1 - 17, y0), (x1, y0 + 9), (x1, y1), (x0, y1)]
    return geo.prism(name, pts, "z", 0.4, z, m, 1.6, 2)


def onto(obs):
    y, z = lay.KEY_HI
    for o in obs:
        tilt_onto(o, lay.TILT, y, z)
    return obs


def plate(m):
    """The grey plate with a hole for every key, sunk a little in the case."""
    w, h = lay.PLATE
    ob = geo.box("kbd_plate", (w - 1, h - 1, 2), (0, -h / 2 - 4, -3), m["plate"], 0.5, 1)
    geo.cut(ob, [geo.box("c", (k.w + 0.4, k.h + 0.4, 9), (k.x + k.w / 2, -k.y - k.h / 2, -7), None, 0) for k in keys()], m["dark"])
    return onto([ob])


def board(m, arts):
    ks = keys()
    assign(ks, arts["keys"])
    white = arts["keys"]["white"]
    cap = caps("caps", ks, {"a": m["keys"]}, white, top=(3.2, 3.0), height=9.0, back=0.3, r_top=2.4, seg=2, skirt=False,
               sculpt={0: (1.2, 4), 1: (0.8, 3), 2: (0.2, 0), 3: (0, -3)})  # fmt: skip
    geo.move(cap, (0, 0, -1.5))
    long = [bar("key_space", 320, 655, 429, 474, m["key"]), bar("key_low_l", 221, 311, 432, 474, m["key"], "l"), bar("key_low_r", 667, 756, 432, 474, m["key"], "r"),
            bar("key_tall_l", 87, 124, 322, 417, m["key"]), bar("key_tall_r", 841, 879, 309, 401, m["key"])]  # fmt: skip
    return onto([cap, *long])


def power(m):
    """The tall rocker at the upper left, 1 above and 0 below."""
    x0, x1 = lay.kx(68), lay.kx(109)
    y1, y0 = -lay.kw(157), -lay.kw(281)
    c = (y0 + y1) / 2
    ob = geo.prism("key_mains", [(y0, 1), (y1, 1), (y1, 12), (c, 6.5), (y0, 8.5)], "x", x0, x1, m["key"], 1.2, 2)
    return onto([ob])


def front_buttons(m):
    """Six buttons in a black holder below the front edge."""
    y = lay.FRONT
    out = [geo.box("btn_holder", (122, 34, 20), (0, y + 9, 6), m["black"], 1.5, 2)]
    tops = [geo.box(f"btn_{i}", (16.6, 13, 13), ((i - 2.5) * 19, y - 12, 9.5), m["key"], 1.6, 2) for i in range(6)]
    return out, tops
