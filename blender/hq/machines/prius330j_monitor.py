"""The 14.1-inch Super TFT panel of the FLORA Prius 330J set: the digital one, with the speakers in its lower corners and no
buttons. Own frame: x 0 the middle, y 0 the front of the bezel, z 0 the desk, rear +Y. It does not come apart here.

Width from the maker's figures (453 mm with the 78 mm computer beside it), the rest SCALED against the 285.7 x 214.3 mm picture
and from the maker's views from above. Sources: prius330j.sources.md.
"""

import math

import geo
import ports
from parts import mark

from machines.dim8100_live import tag

W, H, LOW = 375.0, 295.0, 42.0
TOP = LOW + H
PIC = (285.7, 214.3)
OPEN = (289.6, 218.0)
CZ = 201.0
RIM = 25.0  # depth of the bezel
BACK, SIDE = 69.0, 46.0  # depth of the bowed rear housing in the middle and at its sides
HW = 165.0  # half its width
CORD = (-HW, 38.0, 92.0)
LAMP = 61.0


def rr(w, h, r, z, seg=4):
    return geo.rrect(w, h, r, seg, 0, z)


def bow(n=10, w=HW):
    """Rear outline of the housing from above, right to left."""
    return [(w * (1 - 2 * i / n), SIDE + (BACK - SIDE) * (1 - (1 - 2 * i / n) ** 2)) for i in range(n + 1)]


def head(m, arts):
    k, mid = m["pale"], LOW + H / 2

    def lp(i, y):
        return geo.xz(rr(W - 2 * i, H - 2 * i, max(4.5 - i, 1), mid), y)

    ob = geo.loft("bezel", [lp(4.0, 0), lp(2.0, 0.5), lp(0.6, 1.9), lp(0, 4.2), lp(0, RIM - 1), lp(1.0, RIM)], k)
    geo.shade(ob, math.radians(32))
    w, h = OPEN[0] / 2, OPEN[1] / 2
    # the field of the picture lies a little deeper: the bezel slopes down to it from both sides and ends in a step above and below
    dip = geo.prism(
        "c",
        [(-w - 21, 0), (-w + 2, 2.4), (w - 2, 2.4), (w + 21, 0), (w + 21, -4), (-w - 21, -4)],
        "z",
        CZ - h - 1.2,
        CZ + h + 1.8,
        None,
    )
    geo.cut(ob, [dip], k)
    geo.cut(ob, [geo.prism("c", rr(*OPEN, 0.8, CZ, 2), "y", -3, 12, None)], m["dark"])
    geo.cut(
        ob,
        [
            geo.loft(
                "c",
                [geo.xz(ports.circle(r, 24, 0, LAMP), y) for r, y in ((4.4, -0.7), (3.5, 0), (1.2, 1.9), (1.2, 5))],
                None,
            )
        ],
        k,
    )
    out = [ob]
    out += tag("lamp_monitor", geo.cylinder("lens", 1.15, 1.5, 4.5, "y", m["lamp"], (0, LAMP), 14, 0))
    out.append(mark(m, arts, "hitachi", 3.9, (0, -0.06, 81.5)))
    out += [mark(m, arts, "speaker", 30.0, (s * 154.0, -0.06, 61.5)) for s in (-1, 1)]
    # rear housing, bowed from side to side
    back = [(HW, RIM - 1.0), *bow(), (-HW, RIM - 1.0)]
    house = geo.prism("housing", back, "z", LOW + 11, TOP - 13, k, 2.2, 2)
    geo.shade(house, math.radians(30))
    bars = [geo.box("c", (3.2, 16, 8), (6.4 * i, 44, TOP - 17), None, 0) for i in range(-17, 18)]
    geo.cut(house, bars, m["void"])
    out.append(house)
    x, y, z = CORD
    st = ((5.6, 2.0), (5.6, -3), (4.6, -4), (4.4, -16), (3.6, -17))
    ring = [
        [
            geo.Vector((x + d, y + r * math.cos(math.tau * i / 12), z + r * math.sin(math.tau * i / 12)))
            for i in range(12)
        ]
        for r, d in st
    ]
    out.append(geo.loft("boot", ring, m["cable"], False, True))
    return out


def outline(i, z, seg=8):
    """The foot from above: straight sides drawn in to the rear, front and rear edges bowed."""
    f, r, y0, y1 = 114.5 - i, 101.5 - i, -26.0 + i, 122.0 - i
    front = [(f * (2 * k / seg - 1), y0 - 6 * (1 - (2 * k / seg - 1) ** 2)) for k in range(seg + 1)]
    rear = [(r * (1 - 2 * k / seg), y1 + 20 * (1 - (1 - 2 * k / seg) ** 2)) for k in range(seg + 1)]
    return geo.xy([*front, *rear], z)


def stand(m):
    s = m["slate"]
    foot = geo.loft(
        "foot", [outline(2, 0.8), outline(0, 2.4), outline(0, 8.6), outline(1.4, 10.6), outline(4, 11.4)], s
    )
    geo.shade(foot, math.radians(35))
    # upright: 156 mm wide under the bezel, leaning back into the housing
    side = [
        (18, 10),
        (24, 26),
        (28, LOW + 2),
        (30, LOW + 60),
        (BACK + 6, LOW + 60),
        (BACK + 10, LOW + 10),
        (BACK + 2, 10),
    ]
    post = geo.prism("post", side, "x", -78, 78, s, 2.4, 2)
    hinge = geo.cylinder("hinge", 8.5, -70, 70, "x", m["dark"], (48, LOW + 3), 18, 0.8)
    return [foot, post, hinge]


def monitor(m, arts):
    glass, border = geo.crt_glass(*OPEN, 0, 3.6, CZ, PIC, m["screen"], m["tube"])
    board = geo.box("backing", (OPEN[0] + 6, 3, OPEN[1] + 6), (0, 8, CZ - OPEN[1] / 2 - 3), m["void"], 0)
    return [border, *head(m, arts), *stand(m), board], glass


def far(k, dark):
    mid = LOW + H / 2
    lp = lambda i, y: geo.xz(rr(W - 2 * i, H - 2 * i, max(6 - i, 1), mid, 2), y)  # noqa: E731
    ob = geo.loft("f", [lp(3.4, 0), lp(0, 4), lp(0, RIM)], k)
    geo.cut(ob, [geo.prism("c", rr(*OPEN, 0.8, CZ, 1), "y", -3, 4.2, None)], dark)
    house = geo.prism("f", [(HW, RIM - 1.0), *bow(6), (-HW, RIM - 1.0)], "z", LOW + 11, TOP - 13, k)
    foot = geo.loft("f", [outline(0, 0.8, 4), outline(0, 9, 4), outline(4, 11.4, 4)], k, False, True)
    post = geo.prism(
        "f", [(18, 10), (28, LOW + 2), (BACK, LOW + 30), (BACK + 10, LOW + 10), (BACK + 2, 10)], "x", -78, 78, k
    )
    return [ob, house, foot, post]


__all__ = ["CORD", "W", "far", "monitor"]
