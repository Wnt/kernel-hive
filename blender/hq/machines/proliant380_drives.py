"""One 18.2 GB Wide Ultra2 hot-plug drive of the ProLiant DL380, in the frame of the lowest bay: x and z from Compaq's front drawing
(figure 1-2), colours, print and the parts behind the front from photos of the drive 104663-001. Four stand PITCH apart.
"""

import math

import geo

from machines import dl380g9_kit as kit
from machines.dim8100_live import tag

PITCH = 27.1
FACE = 1.2  # depth of the label field behind the front plate's face: ESTIMATE, the drawings disagree by a few mm
MIDDLE = (-163.6, -133.7)  # block with the lamp window
WINDOW = (-161.9, -135.2, 20.1, 32.0)


def bow(x, a=-183.0, b=-131.3, deep=1.3):
    """The lever's front is slightly curved."""
    t = (x - a) / (b - a)
    return FACE + 1.6 - deep * 4 * t * (1 - t)


def symbols(m, arts, i, y):
    """Arrow (access), drive (online) and crossed drive (failure), in the order of the DL580 guide, figure 4-15."""

    def flat(name, polys):
        obs = [geo.face("sym", [(x, y, z) for x, z in p], (0, -1, 0), m["print"]) for p in polys]
        return kit.paint(geo.join(obs, name), m, arts, "diskoff")

    def bar(a, b, w):
        dx, dz = b[0] - a[0], b[1] - a[1]
        n = math.hypot(dx, dz) * 2 / w
        u = (-dz / n, dx / n)
        return [
            (a[0] + u[0], a[1] + u[1]),
            (b[0] + u[0], b[1] + u[1]),
            (b[0] - u[0], b[1] - u[1]),
            (a[0] - u[0], a[1] - u[1]),
        ]

    z = 25.6
    arrow = [
        [(-157.6, z - 0.7), (-154.4, z - 0.7), (-154.4, z + 0.7), (-157.6, z + 0.7)],
        [(-154.4, z - 1.9), (-151.9, z), (-154.4, z + 1.9)],
    ]

    def can(x):
        return [bar((x + s * 1.7, z - 2.8), (x + s * 1.7, z + 2.8), 0.6) for s in (-1, 1)] + [
            bar((x - 2, z + s * 2.8), (x + 2, z + s * 2.8), 0.7) for s in (-1, 1)
        ]

    out = tag(f"lamp_hd_{i}", flat("lamp", arrow))
    out += tag(f"lamp_disk_{i}_power", flat("lamp", can(-147.8)))
    return out + tag(
        f"lamp_fault_{i}",
        flat(
            "lamp",
            can(-140.6)
            + [bar((-142.6, z - 2.6), (-138.6, z + 2.6), 0.5), bar((-142.6, z + 2.6), (-138.6, z - 2.6), 0.5)],
        ),
    )


def front(m, arts, i):
    """Everything seen from the front, back to about 45 mm."""
    k, s = m["black"], m["silver"]
    out = []
    xs = [-183.0 + 51.7 * j / 8 for j in range(9)]
    plan = [(x, bow(x)) for x in xs] + [(-131.3, 13), (-183.0, 13)]
    out.append(geo.prism("lever", plan, "z", 8.3, 17.9, k, 0.5, 1))
    tab = [
        (-207.8, 2.0),
        (-206.4, -0.9),
        (-204.6, -1.0),
        (-201.5, 1.5),
        (-197.0, 2.6),
        (-186.2, 1.9),
        (-186.2, 11),
        (-207.8, 11),
    ]
    out.append(kit.paint(geo.prism("tab", tab, "z", 8.4, 17.9, m["print"], 0.5, 1), m, arts, "tab"))
    out.append(kit.block("joint", -186.0, -183.2, 2.6, 12, 9.4, 16.8, k, 0.3))
    out.append(kit.block("label", -131.2, -100.0, FACE, 13, 8.3, 30.3, k, 0.5))
    out.append(kit.pic(m, arts, "drivelabel", -131.0, -100.2, 8.5, 30.1, FACE - 0.05))
    w = 26.6
    out.append(
        geo.decal(
            "d_emboss",
            w,
            w / arts["emboss"][1],
            (-148.6, FACE + 0.15, 12.9),
            (1, 0, 0),
            (0, 0, 1),
            m["decal"],
            arts["emboss"][0],
        )
    )
    # row of air slots in the lever's top edge, under the window
    for j in range(9):
        x = -162.0 + j * 3.4
        out.append(kit.block("d_vent", x, x + 1.7, 2.6, 6.0, 17.4, 18.0, m["dark"], 0))
    # block with the lamp window, bowed like the lever, the yellow label on its back
    a, b = MIDDLE
    top = [(a + (b - a) * j / 6, 3.4 - 5.2 * (j / 6) * (1 - j / 6)) for j in range(7)] + [(b, 41), (a, 41)]
    out.append(geo.prism("middle", top, "z", 18.4, 32.7, k, 0.6, 1))
    x0, x1, z0, z1 = WINDOW
    out.append(
        kit.paint(kit.block("window", x0 + 0.8, x1 - 0.8, 1.7, 5, z0, z1 - 0.4, m["print"], 0.4), m, arts, "well")
    )
    out += symbols(m, arts, i, 1.62)
    out.append(geo.decal("warning", 21, 9.5, (-148.6, 24, 32.76), (1, 0, 0), (0, 1, 0), m["print"], arts["warning"][0]))
    # two cast plates with rounded corners on each side
    for p, q in ((-207.6, a - 0.5), (b + 0.5, -88.2)):
        for z in (19.2, 26.4):
            c = geo.rrect(q - p, 36, 4, 3, (p + q) / 2, 24)
            out.append(geo.prism("plate", c, "z", z, z + 1.8, s, 0.35, 1))
        out.append(kit.block("fill_web", p + 4, q - 4, 30, 42, 18.6, 27, k))
    # hook of the lever at the right
    hook = [
        (-97.0, 3.0),
        (-92.0, 3.0),
        (-91.6, 5.6),
        (-89.4, 5.6),
        (-89.0, 1.6),
        (-85.6, 1.6),
        (-85.6, 6.8),
        (-88.0, 9.6),
        (-97.0, 9.6),
    ]
    out.append(geo.prism("hook", hook, "z", 11.0, 15.2, k, 0.4, 1))
    out.append(kit.block("hookseat", -100.0, -91.8, 5.2, 14, 8.3, 18.0, k, 0.3))
    out.append(kit.block("hookseat", -91.8, -88.4, 9.8, 14, 8.3, 18.0, k, 0))
    # contact springs across the drive, and what stands behind it
    out.append(kit.block("strip", -195, -104, 43, 47, 18, 36.6, k))
    out.append(kit.pic(m, arts, "spring", -193, -106, 30.6, 35.8, 42.95))
    return out


def lift(obs, i):
    for ob in obs:
        geo.move(ob, (0, 0, PITCH * i))
    return obs


def drives(m, arts):
    out = []
    for i in range(4):
        out += lift(front(m, arts, i), i)
    # dark behind the row
    out.append(kit.block("fill_bay", -209.5, -80.6, 48, 50, 5.5, 122, m["dark"]))
    # wall of the drive cage beside the row; the open version has the whole cage instead
    out.append(kit.block("fill_wall", -80.4, -79.6, 8, 48, 5.5, 122, m["galv"]))
    return out
