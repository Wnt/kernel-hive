"""Sheet metal of the rx2660: tray, stepped side walls, the fixed front strip, and the top cover with its label and latch. Places on the
top were read from the front photo squared up over a millimetre grid.

How it comes apart: the top cover (`panel_cover`) slides about 14 mm to the rear when its latch is lifted and comes off upwards.
"""

import math

import geo

from machines.dl380g9_case import folded
from machines.rx2660_kit import BACK, B, F, H, HALF, LOW, SEAM, STEP, block, disc, ink, paint, rect, sheet

UPPER = 219.6  # half width of the upper side walls, under the cover's skirt
SKIRT = 70.0
LABEL = (-181.0, 175.0, 99.0, 311.0)  # x0, x1 and depth from the bezel
LATCH = (54.0, 320.0, 408.0, 29.0)  # middle, front end, rear end, width
FIELD = (-36.0, 80.0, 524.0, 650.0)


def tray(m, arts, p, fill):
    g = m["galv"]
    y0 = F + 12.0
    p.append(sheet("floor", [(-LOW, y0), (LOW, y0), (LOW, B), (-LOW, B)], [], 0.0, 1.0, g, "z", back=True))
    for s in (-1, 1):
        p.append(sheet("side", rect(y0, B - 1.25, 0, STEP), [], s * LOW, s * (LOW - 1), g, "x", walls=False))
        p.append(
            sheet("sidem", rect(y0, B - 1.25, STEP - 1, H - 1.2), [], s * UPPER, s * (UPPER - 1), g, "x", walls=False)
        )
        p.append(block("ledge", s * (LOW - 1), s * UPPER, y0, B - 1.25, STEP - 1, STEP, g))
        for d in (60, 250, 470, 620):  # studs of the slide rails
            st = [(4.4, 0), (4.4, 0.9), (3.2, 1.0), (3.2, 2.4), (4.2, 2.5), (4.2, 3.6)]
            p.append(
                geo.loft(
                    "stud",
                    [[geo.Vector((s * (LOW + q), F + d + u, 18 + v)) for u, v in disc(0, 0, r, 10)] for r, q in st],
                    m["steel"],
                    False,
                    True,
                )
            )
        for d in range(90, 640, 55):
            p.append(ink(m, arts, "dimple", 4.6, (s * (UPPER + 0.1), F + d, 64), (0, s, 0)))
    # air slots of the I/O cage, on the right side only
    p.append(ink(m, arts, "vent", 24, (UPPER + 0.1, F + 556, 50.5), (0, 1, 0)))
    for d in (170, 380):  # joints of the floor
        p.append(block("seam", -LOW, LOW, F + d, F + d + 0.6, -0.08, 0.02, m["dark"]))


def front_strip(m, arts, p):
    """Fixed strip between the bezel and the cover."""
    g = m["galv"]
    holes = [rect(a, b, F + 13.4, F + 14.8) for a, b in ((63, 78.5), (86, 115.5), (122, 152), (157, 187))]
    p.append(sheet("ftop", rect(-HALF + 2.7, HALF - 2.7, F + 11.5, SEAM - 0.5), holes, H, H - 1, g, "z", back=True))
    p.append(block("ftopb", 60, 190, F + 12, F + 16, H - 3.4, H - 2.6, m["dark"]))
    for s in (-1, 1):
        p.append(folded("fside", s, F + 11.5, SEAM - 0.5, SKIRT, g))
        p.append(block("notch", s * (HALF - 17), s * (HALF - 14.5), SEAM - 3, SEAM + 1.4, H - 0.6, H + 0.1, m["dark"]))
    p.append(block("tongue", -HALF + 8, HALF - 8, SEAM - 6, SEAM + 9, H - 3.4, H - 2.4, g))
    for x in (-173, -111, -47, 18):
        p.append(ink(m, arts, "dimple", 3.4, (x, F + 18, H + 0.08), (1, 0, 0), (0, 1, 0)))


def cover(m, arts):
    """The top cover: one folded sheet, the latch in its pressed tub, the Component Locator label, the air holes at the rear."""
    g, p = m["galv"], []
    cx, d0, d1, w = LATCH
    mid = F + (d0 + d1) / 2
    tub = geo.rrect(w, d1 - d0, 6.0, 5, cx, mid)
    p.append(sheet("ctop", rect(-HALF + 2.7, HALF - 2.7, SEAM + 0.5, B), [tub], H, H - 1, g, "z", back=True))
    for s in (-1, 1):
        p.append(folded("cside", s, SEAM + 0.5, B, SKIRT, g))
    p.append(block("clip", -HALF + 0.3, HALF - 0.3, B - 0.8, B + 0.4, 79.4, H - 0.6, g))
    rim = [
        geo.xy(geo.rrect(w + 2 * q, d1 - d0 + 2 * q, 6 + q, 5, cx, mid), H + z)
        for q, z in ((1.8, 0), (0.9, 0.6), (0, 0.3), (-0.8, -2.0), (-1.2, -9.0))
    ]
    p.append(geo.loft("tub", rim, g, False, True))
    if p[-1].data.polygons[-1].normal.z < 0:
        p[-1].data.flip_normals()
    y0, y1 = F + d0 + 5, F + d1 - 16
    lever = geo.box("lever", (w - 6.4, y1 - y0, 5.4), (cx, (y0 + y1) / 2, H - 6.0), m["galv"], 1.2, 2)
    p.append(lever)
    p.append(ink(m, arts, "chevrons", 26, (cx, (y0 + y1) / 2 + 8, H - 0.5), (1, 0, 0), (0, 1, 0)))
    p.append(
        geo.loft(
            "lock",
            [geo.xy(disc(cx, y0 + 11, r, 16), H + z) for r, z in ((4.0, -0.7), (4.0, 0.0), (3.5, 0.3))],
            m["steel"],
            False,
            True,
        )
    )
    p.append(geo.decal("d_torx", 4.6, 4.6, (cx, y0 + 11, H + 0.36), (1, 0, 0), (0, 1, 0), m["decal"], arts["torx"][0]))
    x0, x1, a, b = LABEL
    p.append(
        geo.decal(
            "label",
            x1 - x0,
            b - a,
            ((x0 + x1) / 2, F + (a + b) / 2, H + 0.12),
            (1, 0, 0),
            (0, 1, 0),
            m["print"],
            arts["label"][0],
        )
    )
    x0, x1, a, b = FIELD
    p.append(
        geo.decal(
            "d_perf",
            x1 - x0,
            b - a,
            ((x0 + x1) / 2, F + (a + b) / 2, H + 0.1),
            (1, 0, 0),
            (0, 1, 0),
            m["decal"],
            arts["perf"][0],
        )
    )
    return p


__all__ = ["BACK", "UPPER", "cover", "front_strip", "math", "paint", "tray"]
