"""Main frame of the PDP-1: the hollow row of four bays with its double doors, roof, posts, far end and casters."""

import geo
from machines import pdp1_layout as lay

POST = 26.0


def doors(m):
    """Sixteen leaves of folded sheet steel, two to a bay on each long side: {name: panel}."""
    out = {}
    z0, z1 = lay.DOORZ
    t = 20.0
    for s, side in ((-1, "left"), (1, "right")):
        for i in range(lay.DOORS):
            y0 = lay.DOOR0 + lay.DOORW * i
            x = s * (lay.W - 3 - t / 2)
            leaf = geo.box("leaf", (t, lay.DOORW - 6, z1 - z0), (x, y0 + lay.DOORW / 2, z0), m["blue"], 0.8, 2)
            far = i % 2  # a pair opens from its middle: hinges at the bay posts
            hinge = y0 + (lay.DOORW if far else 0)
            out[f"panel_door_{side}_{i + 1}"] = {
                "of": "frame",
                "parts": [leaf],
                "pivot": (s * lay.W, hinge, 0),
                "axis": (0, 0, 1),
                "deg": 88 * s * (1 if far else -1),
                "order": 1,
            }
    return out


def shell(m):
    """Everything of the frame that stays: end strips, roof, sills, posts, partitions, casters."""
    W, H, L, B = lay.W, lay.H, lay.L, lay.BOT
    out = []
    for y0, y1 in ((0, 36), (L - 36, L)):
        for s in (-1, 1):  # end strip: a bent sheet, seen as a thin edge from the front and a band from the side
            out.append(
                geo.box(
                    "strip", (lay.LIP, y1 - y0, H - B), (s * (W - lay.LIP / 2), (y0 + y1) / 2, B), m["pd_frame"], 1.2, 2
                )
            )
        out.append(
            geo.box(
                "striptop",
                (2 * W - 2 * lay.LIP + 1, y1 - y0, lay.LIP),
                (0, (y0 + y1) / 2, H - lay.LIP),
                m["pd_frame"],
                1.0,
                2,
            )
        )
        out.append(
            geo.box("stripfoot", (2 * W - 2 * lay.LIP + 1, y1 - y0, 4), (0, (y0 + y1) / 2, B - 3), m["pd_kick"], 0.8, 1)
        )
    out.append(geo.box("roof", (2 * W - 6, L - 66, 3), (0, L / 2, H - 4), m["pd_top"], 0.8, 1))
    for s in (-1, 1):
        out.append(
            geo.box("eave", (4, L - 70, H - lay.TOPSTRIP), (s * (W - 3), L / 2, lay.TOPSTRIP), m["pd_top"], 0.8, 1)
        )
        out.append(geo.box("sill", (16, L - 70, 18), (s * (W - 12), L / 2, B), m["pd_kick"], 1, 1))
        for i in range(lay.DOORS):  # holes with a bright rim over each leaf
            y = lay.DOOR0 + lay.DOORW * (i + 0.5)
            out.append(
                geo.cylinder(
                    "eavehole",
                    4,
                    min(s * (W - 1), s * (W - 0.6)),
                    max(s * (W - 1), s * (W - 0.6)),
                    "x",
                    m["pd_light"],
                    (y, lay.TOPSTRIP + 13),
                    8,
                )
            )
        for i in range(5):
            y = min(max(lay.DOOR0 + 2 * lay.DOORW * i, 50), L - 50)
            out.append(geo.box("post", (POST, POST, H - B - 26), (s * (W - 42), y, B + 14), m["pd_post"], 1.5, 1))
    for y in (50, L - 50):
        out.append(geo.box("cross", (2 * W - 90, POST, 20), (0, y, B + 2), m["pd_post"], 1, 1))
        out.append(geo.box("cross", (2 * W - 90, POST, 20), (0, y, H - 40), m["pd_post"], 1, 1))
    out.append(geo.box("floor", (2 * W - 30, L - 80, 2), (0, L / 2, B + 1), m["pd_top"], 0))
    # dark cheeks behind the gaps between the leaves
    for y in (130, 700, 1330, L - 130):
        for s in (-1, 1):
            out.append(geo.cylinder("wheel", 25, s * 270 - 11, s * 270 + 11, "x", m["pd_rubber"], (y, 25), 20, 2))
            out.append(geo.box("fork", (32, 34, 20), (s * 270, y, 33), m["pd_kick"], 1.5, 1))
    return out


def dark(m):
    """Stand-ins behind the joints of the doors: without them one would see daylight through the empty bays."""
    out = []
    z0, z1 = lay.DOORZ
    for s in (-1, 1):
        for i in range(lay.DOORS + 1):
            y = lay.DOOR0 + lay.DOORW * i
            out.append(geo.box("fill_dark", (2, 26, z1 - z0), (s * (lay.W - 25), y, z0), m["pd_void"], 0))
        out.append(geo.box("fill_dark", (2, lay.L - 80, 60), (s * (lay.W - 27), lay.L / 2, z1 - 40), m["pd_void"], 0))
        out.append(geo.box("fill_dark", (2, lay.L - 80, 30), (s * (lay.W - 27), lay.L / 2, z0 - 12), m["pd_void"], 0))
    return out


def far_end(m):
    """No photo shows the end away from the console: a plain blue sheet in the same strip, over a grey foot plate. ESTIMATE."""
    w = lay.W - lay.LIP - 0.8
    y = lay.L - 10
    sheet = geo.box("endsheet", (2 * w, 14, lay.H - lay.LIP - lay.KICK - 8), (0, y, lay.KICK + 6), m["blue"], 1.4, 2)
    kick = geo.box("endkick", (2 * w, 12, lay.KICK - lay.BOT - 1), (0, y - 1, lay.BOT), m["pd_kick"], 1.2, 2)
    strip = geo.box("endstrip", (2 * w, 6, 4.5), (0, lay.L - 4, lay.KICK + 0.6), m["pd_light"], 1, 1)
    return [sheet], [kick, strip]
