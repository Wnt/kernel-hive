"""What stands before the HP 9000 Model 370: ITF keyboard 46021A, HP-HIL mouse 46060A, HP-HIL/audio extension 46081A."""

import math

import geo
import keyboard as kb
import ports as pt
from machines import hp370_art as ha
from machines import hp370_layout as L
from machines.hp370_case import RIGHT, bx, hil, mark

SINK, H = -2.6, 9.2
SOCK = (29.0, -2.0)  # the keyboard's sockets: two dots (black), one dot (white)
SOCKZ = 17.0


def keyboard(m, arts):
    keys, made = L.keys(), arts["keys"]
    kb.assign(keys, made)
    w, d, c = L.KW / 2, L.KD / 2, m["cream"]
    r, deck = L.RIDGE, L.deck
    seam = 6.0
    low = geo.prism(
        "kbase", [(-d + 1.0, 1.2), (-d + 0.6, seam - 0.4), (d - 8, seam - 0.4), (d - 8, 1.2)], "x", -w + 0.8, w - 0.8, c
    )
    geo.bevel(low, 0.7, 1)
    prof = [(-d, seam), (-d, 10.6), (-d + 0.8, 12.2), (-d + 2.8, deck(-d + 2.8)), (r - 0.4, deck(r)), (r - 0.4, seam)]
    top = geo.prism("kdeck", prof, "x", -w, w, c)
    geo.bevel(top, 0.9, 2, 40)
    z = deck(r)
    back = geo.prism(
        "kridge",
        [
            (r, seam),
            (r, z + 2.0),
            (r + 1.6, z + 4.0),
            (r + 6.0, z + 5.6),
            (d - 8.6, z + 8.2),
            (d - 7.4, z + 7.0),
            (d - 7.4, seam),
        ],
        "x",
        -w - 0.8,
        w + 0.8,
        c,
    )
    geo.bevel(back, 0.7, 2, 40)
    out = [low, top, back]
    # the flap along the rear edge, and the two sockets in its gap
    out.append(bx(-207, 207, d - 7.4, d - 0.4, z - 1.5, z + 2.6, c, 0.8, 1, "kflap"))
    for a, b in ((-207, -27), (58, 207)):
        out.append(bx(a, b, d - 7.4, d - 0.4, 4, z - 1.9, c, 0.8, 1, "kflap"))
    geo.cut(back, [bx(x - 8.7, x + 8.7, d - 17, d + 4, SOCKZ - 6.6, SOCKZ + 6.6) for x in SOCK], m["shade"])
    for x, dark, dots in ((SOCK[0], True, (13.6, 17.6)), (SOCK[1], False, (-13.4,))):
        out += hil(m, x, SOCKZ, d - 7.4, dark, "plate")
        for q in dots:
            out.append(geo.cylinder("dot", 1.2, d - 7.5, d - 6.8, "y", c, (x + q, SOCKZ), 8))
    groups = {}
    for k in keys:
        x, y = (k.x) / L.U, k.y / L.U
        g = ("pad" if x > 17.5 else "l" if x < 2.2 and y < 1 else "r" if x > 14.8 and y < 1 else "m", y < 1)
        groups.setdefault(g, []).append(k)

    def on(ob):
        geo.move(ob, (L.KX, 0, 0))
        return kb.tilt_onto(ob, L.ANG, L.KY, deck(L.KY))

    for g in groups.values():
        geo.cut(top, [on(kb.well(g, -11.0, 20, 1.1))], m["shade"])
    # the ribbed strips between the function keys and the figures
    for a, b in ((-1.1, 17 * L.U + 1.1), (17.75 * L.U - 1.1, 21.75 * L.U + 1.1)):
        n, y0, y1 = 8, -L.U - 2.0, -2 * L.U + 2.0
        pts = [(y1, -0.4)]
        for i in range(n):
            q, s = y1 + (y0 - y1) * i / n, (y0 - y1) / n
            pts += [(q + s * 0.08, 0.05), (q + s * 0.2, 0.75), (q + s * 0.8, 0.75), (q + s * 0.92, 0.05)]
        pts.append((y0, -0.4))
        out.append(on(geo.prism("kribs", pts, "x", a, b, c)))
    caps = kb.caps(
        "caps", keys, {"a": m["keya"], "f": m["keyf"], "w": m["keyw"]}, made["white"], ha.TOPCUT, height=H, seg=1
    )
    geo.move(caps, (0, 0, SINK))
    out.append(on(caps))
    out.append(mark({"decal": m["print"]}, arts, "hpsunk", 6.8, (-w + 21.6, 77.0, 0.0), (1, 0, 0), (0, 1, 0.069)))
    q = out[-1]
    slope = (8.2 - 5.6) / (d - 8.6 - r - 6.0)
    geo.move(q, (0, 0, z + 5.6 + (77.0 - r - 6.0) * slope + 0.12))
    for x in (-w + 22, w - 22):
        for y in (-d + 14, d - 26):
            out.append(bx(x - 9, x + 9, y - 5, y + 5, 0, 1.6, m["dark"], 0.4, 1, "kfoot"))
    return out


def outline(q, n=14, y1=None):
    """The mouse in plan, q mm inside its edge: square to the front, half a circle behind."""
    w, ln, r = L.MUW / 2 - q, L.MUL / 2 - q, 3.0
    cy = -L.MUL / 2 + L.MUW / 2
    pts = [
        (w * math.cos(math.pi + math.pi * i / n), cy + w * math.sin(math.pi + math.pi * i / n)) for i in range(n + 1)
    ]
    y = ln if y1 is None else y1
    return pts + [
        (w, y - r),
        (w - r * 0.3, y - r * 0.3),
        (w - r, y),
        (-w + r, y),
        (-w + r * 0.3, y - r * 0.3),
        (-w, y - r),
    ]


def mouse(m, arts):
    c, ln = m["cream"], L.MUL / 2
    split = ln - 22.0
    low = geo.loft(
        "mlow", [geo.xy(outline(q), z) for q, z in ((2.2, 0.8), (0.5, 1.8), (0.0, 3.0), (0.0, 7.0), (0.5, 7.4))], c
    )
    top = geo.loft(
        "mtop",
        [
            geo.xy(outline(q, y1=split + d), z)
            for q, d, z in ((0.5, -0.5, 7.4), (0.0, 0, 8.0), (0.2, 0, 17.6), (0.9, -0.5, 18.7), (2.2, -1.6, 19.2))
        ],
        c,
    )
    cy = -ln + L.MUW / 2 + 1.0
    dome = [
        geo.xy(pt.circle(r, 32, 0, cy), z)
        for r, z in (
            (30.6, 18.9),
            (30.3, 19.5),
            (29.3, 20.6),
            (27.0, 22.3),
            (23.0, 24.2),
            (18.0, 25.8),
            (12.0, 27.0),
            (6.0, 27.6),
        )
    ]
    out = [low, top, geo.loft("mdome", dome, c, False, True)]
    geo.shade(out[-1], math.radians(60))
    w = L.MUW / 2
    for s, n in ((-1, "left"), (1, "right")):
        a, b = sorted((s * 0.4, s * w))
        ob = geo.prism(
            f"live_button_mouse_{n}",
            [(split + 0.6, 8.4), (ln, 8.4), (ln, 16.6), (split + 0.6, 19.2)],
            "x",
            a,
            b,
            m["button"],
        )
        geo.bevel(ob, 0.9, 2, 30)
        out.append(ob)
    dot = geo.cylinder("live_button_mouse_left", 0.9, 17.4, 18.35, "z", m["button"], (-w * 0.52, split + 10.5), 8)
    out += [
        dot,
        mark({"decal": m["print"]}, arts, "hpsunk", 5.6, (-w + 9.0, split - 5.6, 19.28), (1, 0, 0), (0, 1, 0)),
        bx(-w + 1.5, w - 1.5, split - 1, ln - 1.5, 6.5, 7.6, m["shade"], 0, 1, "mgap"),
    ]
    return out


def ways():
    """x of the module's sockets: two dots, one dot, audio."""
    w = L.BOX[0]
    return [w / 2 - q * w for q in (0.22, 0.574, 0.816)]


def module(m, arts):
    """Its sockets look to the rear and its loudspeaker to the front; the lid is read from behind, as on the real one."""
    (w, d, h), c = L.BOX, m["cream"]
    low, top = (
        bx(-w / 2, w / 2, -d / 2, d / 2, 1.5, 9.0, c, 1.6, 2, "blow"),
        bx(-w / 2, w / 2, -d / 2, d / 2, 9.3, h, c, 3.0, 3, "btop"),
    )
    for ob in (low, top):
        geo.cut(
            ob,
            [
                bx(-w / 2 + 5, w / 2 - 5, d / 2 - 2.6, d / 2 + 5, 4.5, 18.5),
                bx(-w / 2 + 5, w / 2 - 5, -d / 2 - 5, -d / 2 + 4.0, 4.5, 18.5),
            ],
            m["shade"],
        )
    a, b, j = ways()
    out = [low, top, bx(-w / 2 + 4, w / 2 - 4, d / 2 - 2.6, d / 2 - 1.8, 4, 19, m["plate"], 0, 1, "bface")]
    out += hil(m, a, 11.4, d / 2 - 1.5, True, "plate") + hil(m, b, 11.4, d / 2 - 1.5, False, "plate")
    out += pt.jack(m, j, 11.4, d / 2 - 1.8, 3.8, 1.8, 3.0, "plate")
    grille = bx(-w / 2 + 4, w / 2 - 4, -d / 2 + 1.8, -d / 2 + 2.6, 4, 19, m["plate"], 0, 1, "bgrille")
    spots = [
        (x, z)
        for i, z in enumerate((7.0, 11.5, 16.0))
        for x in [(k - 3) * 5.4 + (2.7 if i % 2 else 0) for k in range(7)]
    ]
    geo.cut(grille, [geo.cylinder("c", 1.9, -d / 2 - 5, -d / 2 + 9, "y", None, q, 8) for q in spots], m["black"])
    out += [grille, bx(-w / 2 + 5, w / 2 - 5, -d / 2 + 3, -d / 2 + 3.4, 5, 18, m["black"], 0, 1, "bdark")]
    out.append(
        geo.decal("b_lid", 76.0, 76.0 * 50 / 82, (0, 1.5, h + 0.06), RIGHT, (0, -1, 0), m["print"], arts["b_lid"][0])
    )
    out += [geo.cylinder("bfoot", 4, 0, 1.6, "z", m["dark"], (x, y), 10) for x in (-34, 34) for y in (-22, 22)]
    return out
