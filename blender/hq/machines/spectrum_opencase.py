"""The two halves of the ZX Spectrum's case from the inside: posts, slots, clips and screws. Millimetres as in spectrum_case.py."""

import math

import bits
import geo
from machines import spectrum_case as case
from machines import spectrum_layout as lay

X, Y, ZB = lay.X, lay.Y, lay.ZB
FLOOR = 2.5
SLOTS = ((-94.0, -44.0), (52.0, 101.0))  # in the bed of the keyboard, for the two tails


def ring(at, r, z, n=18):
    return geo.xy(
        [(at[0] + r * math.cos(math.tau * i / n), at[1] + r * math.sin(math.tau * i / n)) for i in range(n)], z
    )


def base_extra(m, base):
    """Holes for the screws and the posts under the board. ESTIMATE: shape of the posts; their places are those of the screws."""
    low = next(o for o in base if o.name.startswith("lower"))
    geo.cut(low, [geo.cylinder("t", 1.75, 1.0, 6, "z", None, q, 16) for q in case.SCREWS], m["case"])
    geo.shade(low, math.radians(32))
    low.data.materials.append(m["inside"])
    for f in low.data.polygons:
        if f.normal.z > 0.5 and f.center.z < 5:
            f.material_index = len(low.data.materials) - 1
    for at in (*case.SCREWS, (X(lay.SCREW[0]), Y(lay.SCREW[1]))):
        base.append(
            geo.loft(
                "boss",
                [ring(at, r, z) for r, z in ((3.7, FLOOR - 0.2), (3.3, 5.0), (1.75, 5.0), (1.75, FLOOR - 0.2))],
                m["case"],
                False,
                False,
            )
        )
    return base


def lid_extra(m, top):
    """Five screw posts and the slots for the tails, as in photos of opened lids (407439101304/05, 960272239535/14)."""
    shell = next(o for o in top if o.name.startswith("upper"))
    geo.cut(
        shell,
        [geo.box("t", (b - a, 5.4, 8), ((a + b) / 2, 91.7, 14.5), None, 0) for a, b in SLOTS]
        + [geo.box("t", (7, 1.6, 8), (x, 14.4, 14.5), None, 0) for x, y, _ in lay.CLIPS if y < 50],
        m["case"],
    )
    geo.shade(shell, math.radians(32))
    for at in case.SCREWS:
        roof = case.top(at[1]) - case.WALL + 0.4
        top.append(
            geo.loft(
                "post",
                [
                    ring(at, r, z)
                    for r, z in ((1.2, 14), (1.2, ZB + 0.1), (2.7, ZB + 0.1), (2.9, ZB + 0.6), (3.1, roof))
                ],
                m["case"],
                True,
                False,
            )
        )
    for x, y, r in lay.PINMARKS:
        z = case.top(y) - case.WALL
        top.append(
            geo.loft(
                "pinmark",
                [ring((x, y), q, z + h, 24) for q, h in ((r, 0.1), (r, -0.14), (r - 0.35, -0.14), (r - 0.35, -0.02))],
                m["case"],
                False,
                True,
            )
        )
    for x, y in lay.BOSSES:
        z = case.top(y) - case.WALL
        top.append(
            geo.loft(
                "pip",
                [ring((x, y), q, z + h, 16) for q, h in ((2.0, 0.1), (1.9, -0.9), (0.9, -0.9), (0.9, 0.0))],
                m["case"],
                False,
                True,
            )
        )
    x, y = lay.DOME
    z = case.top(y) - case.WALL
    arc = [(math.cos(math.pi * i / 14), -math.sin(math.pi * i / 14)) for i in range(15)]
    top.append(
        geo.loft(
            "dome",
            [
                geo.xy([(x + r * c, y + 5.6 + r * s) for c, s in arc], z + h)
                for r, h in ((7.0, 0.1), (6.6, -1.0), (5.4, -2.0), (3.4, -2.7))
            ],
            m["case"],
            False,
            True,
        )
    )
    return top


def under_plate(m, plate):
    """The faceplate is printed on top only; below it is bare metal."""
    plate.data.materials.append(m["alu"])
    for f in plate.data.polygons:
        if f.normal.z < -0.3 or (abs(f.normal.z) <= 0.3 and f.normal.x * f.center.x < 0):
            f.material_index = len(plate.data.materials) - 1
    return plate


def clips(m, uv):
    """Four gold-coloured clips that reach through the bed and hold the faceplate."""
    k = bits.Kit(uv)
    for x, y, s in lay.CLIPS:
        z = case.top(y) - case.WALL - 0.75
        k.at(x, y, z).box(5.4, 0.5, 21.3 - z, "clip", floor=True)
        k.box(5.4, 4.2, 0.5, "clip", y=-s * 1.9, floor=True)
        k.box(5.4, 0.5, 1.2, "clip", y=-s * 3.8, z=-0.7, floor=True)
    return [k.make("bits_clips", m["bits"])]


def case_screws(m, uv, heads):
    k = bits.Kit(uv)
    for q in case.SCREWS:
        k.at(*q, 2.2).tube([(1.45, 0), (1.45, 9.4), (1.1, 10.4), (0.3, 11.6)], "plate", "z", 10)
        for i in range(8):
            k.tube([(1.45, 1.6 + i), (1.62, 1.9 + i), (1.45, 2.2 + i)], "plate", "z", 10)
    return [*heads, k.make("bits_screws", m["bits"])]
