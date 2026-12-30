"""Front panel in the top: slot of the cartridge tape drive, 12-character read-out, three rocker keys, RUN and FAULT lamps, key switch, RESET
and the POWER lamp. Places and words from the photo of the panel (commons-3600-on.jpg)."""

import math

import geo

from machines.symbolics3600 import layout as lay
from machines.dim8100.live import tag
from machines.es40.rear import holed
from machines.onyx.shape import label
from machines.symbolics3600.shape import slab

Y = lay.RECESS_Y


def ring(name, x, z, stations, mat, n=24, cap=True):
    loops = [
        [(x + r * math.cos(math.tau * i / n), y, z + r * math.sin(math.tau * i / n)) for i in range(n)]
        for r, y in stations
    ]
    return geo.loft(name, [[geo.Vector(p) for p in lp] for lp in loops], mat, False, cap)


def rocker(m, x, down):
    """White key tipped in its frame: `down` 1 = pressed at the foot, -1 = at the head."""
    z, h, w = lay.KEYS_Z, 8.1, 9.5
    near, far = Y - 5.6, Y - 1.6
    a, b = (near, far) if down > 0 else (far, near)
    # the face leans, and the pressed end shows the dark gap behind it
    z0, z1 = (z - h, z + h - 1.8) if down > 0 else (z - h + 1.8, z + h)
    prof = [(Y + 6, z0), (b, z0), (b - 0.6, z0 + 0.8), (a - 0.6, z1 - 0.8), (a, z1), (Y + 6, z1)]
    return geo.prism("rocker", prof, "x", x - w, x + w, m["white"])


def panel(m, arts):
    """The plate behind the window of the top, with everything on it."""
    x0, x1, z0, z1 = lay.RECESS
    t, r = lay.TAPE, lay.READOUT
    out = [
        holed(
            "panel",
            x0 - 6,
            x1 + 6,
            z0 - 6,
            z1 + 6,
            Y,
            [
                (t[0], t[1], t[2], t[3]),
                (r[0], r[1], r[2], r[3]),
                *((x - 10.6, x + 10.6, lay.KEYS_Z - 9.6, lay.KEYS_Z + 9.6) for x in lay.KEYS),
            ],
            m["paint"],
            5.0,
            None,
            -1,
        )
    ]
    a, b, c, d = lay.PANEL_FIELD
    out.append(label(m, arts, "panel", b - a, (a + b) / 2, Y - 0.12, (c + d) / 2))
    out.append(slab("readout", r[0], r[1], Y + 1.4, Y + 4, r[2], r[3], m["readout"]))
    # the drive's mouth: a black frame and the flap line of the cartridge bay
    out += [
        slab("slot", t[0], t[1], Y + 16, Y + 17, t[2], t[3], m["void"]),
        slab("slot", t[0], t[1], Y + 0.6, Y + 17, t[2], t[2] + 3.4, m["black"], 0.6, 1),
        slab("slot", t[0], t[1], Y + 0.6, Y + 17, t[3] - 2.4, t[3], m["black"], 0.6, 1),
    ]
    out += [
        slab(
            "slot",
            t[0] if s < 0 else t[1] - 5,
            t[0] + 5 if s < 0 else t[1],
            Y + 0.6,
            Y + 17,
            t[2],
            t[3],
            m["black"],
            0.6,
            1,
        )
        for s in (-1, 1)
    ]
    for i, x in enumerate(lay.KEYS):
        out += frame(m, x)
        if i < 3:
            out.append(rocker(m, x, 1 if i == 0 else -1))
        else:
            name = ("lamp_run", "lamp_fault")[i - 3]
            out += tag(
                name,
                slab(
                    "lens",
                    x - 9.6,
                    x + 9.6,
                    Y - 5.8,
                    Y + 2,
                    lay.KEYS_Z - 8.3,
                    lay.KEYS_Z + 8.3,
                    m["green" if i == 3 else "red"],
                    1.1,
                    2,
                ),
            )
    x, z = lay.LOCK
    out.append(ring("lock", x, z, [(10.9, Y), (10.9, Y - 4.6), (9.4, Y - 5.6)], m["paint"], cap=False))
    out.append(
        ring("lock", x, z, [(9.2, Y - 5.0), (9.2, Y - 8.4), (8.2, Y - 9.4), (5.7, Y - 9.4), (5.2, Y - 6.6)], m["steel"])
    )
    out.append(ring("lock", x, z, [(3.5, Y - 6.0), (3.5, Y - 9.0), (3.1, Y - 9.3)], m["steel"], 14))
    out.append(slab("lock", x - 0.5, x + 0.5, Y - 9.5, Y - 9, z + 5.8, z + 8.0, m["black"]))
    x, z = lay.RESET
    out += [
        ring("reset", x, z, [(4.6, Y), (4.6, Y - 1.4), (4.0, Y - 1.8)], m["black"], 18),
        ring("reset", x, z, [(3.6, Y - 1.0), (3.6, Y - 9.4), (3.1, Y - 10)], m["resetred"], 18),
    ]
    x, z = lay.POWER
    out.append(
        ring(
            "power_ring",
            x,
            z,
            [(4.3, Y), (4.3, Y - 3.4), (3.9, Y - 3.8), (3.2, Y - 3.8), (3.2, Y - 1)],
            m["black"],
            18,
            False,
        )
    )
    out += tag("lamp_power", ring("power", x, z, [(3.15, Y - 1), (3.15, Y - 4.0), (2.3, Y - 4.9)], m["greenoff"], 18))
    return out


def frame(m, x):
    """Black frame of one key, 24 x 26 mm."""
    st = [((24.0, 26.0), Y), ((24.0, 26.0), Y - 2.6), ((23.0, 25.0), Y - 3.2), ((20.2, 17.8), Y - 3.2), ((19.8, 17.4), Y + 3), ]  # fmt: skip
    loops = [geo.xz(geo.rrect(w, h, 0.8, 1, x, lay.KEYS_Z), y) for (w, h), y in st]
    return [
        geo.loft("keyframe", loops, m["bezel"], False, False),
        geo.face("keywell", loops[-1], (0, -1, 0), m["void"]),
    ]


def name(m, arts):
    """The word and the outlined number on the top itself, under the window."""
    x0, x1, z0, _z1 = lay.LOGO
    y = lay.FRONT - 0.15
    # the letters are 1840 units long and end where the number begins
    k = 96.5 / 1840
    from machines.symbolics3600.marks import WORD_BOX

    a, b, c, d = WORD_BOX
    s = k * (b - a)
    out = [label(m, arts, "word", s, x0 + (a + b) / 2 * k - 75 * k, y, z0 + 3.4 + (c + d) / 2 * k)]
    w = 71.5 * 1370 / 1322
    out.append(label(m, arts, "figures", w, x1 - 71.5 / 2, y, z0 + 3.4 + 106.5 * k))
    return out
