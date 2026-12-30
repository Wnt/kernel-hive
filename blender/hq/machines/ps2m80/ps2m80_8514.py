"""IBM 8514 colour display (16 inch, 1024 x 768 with the 8514/A card, 1987) on its tilt and swivel stand.

Local frame: x 0 in the middle, y 0 the front face, z 0 the desk. The housing is built level in its own frame (z 0 at the
lower edge of the front) and then tipped back by TILT on the stand. Overall size, picture size and curve of the glass are
IBM's own figures; front, hood and side view are SCALED from three printed photographs with solved cameras; the rear face,
the controls and the stand were seen in no picture and are ESTIMATES after the smaller sisters: mon_ps2m80/sources.md.
Needs the material keys of valuepoint/model.py. Used by mon_ps2m80/model.py.
"""

import math

import commodore as cbm
import geo
import ports
from commodore import plate

from machines.shared.ibm_live import tag
from machines.valuepoint.valuepoint_8513 import bowed, inlet_pins, outline

# --- the picture tube, millimetres ----------------------------------------------------------
GLASS = (308.0, 228.5)  # visible outline of the glass, SCALED
GLASS_R = 11.0
GLASS_BOW = (1.4, 3.2)
TUBE_RADIUS = 635.0  # IBM
APEX = 9.0  # middle of the glass behind the front face, ESTIMATE
RASTER = (283.0, 212.0)  # IBM
# --------------------------------------------------------------------------------------------

W, H = 400.0, 324.0  # front face: width IBM, height SCALED (with LIFT it makes IBM's 360)
D = 412.0  # front to rear face; 415 over all, IBM
LIFT, TILT, PIVOT = 36.0, 5.0, 200.0
SEAM, HOOD = 78.0, 136.0  # joint of the front frame; end of the high part
SHELF, LOW, REAR0, REAR1 = 270.0, 17.0, 75.0, 277.0  # step behind the hood, bend of the underside, rear face from-to
BEND, HALF = 167.0, 172.0  # depth of that bend; half width at the rear
CZ, OPEN = 165.5, 163.7  # middle of the glass and of the opening round it
LEAN = math.degrees(math.atan2(W / 2 - HALF, D - HOOD))  # the flanks draw in towards the rear
EXIT = (64.0, D + 1.8, REAR0 + 40)  # where the video lead leaves, on the level display
CONTROLS = 236.0  # height of the row of controls


def pose(ob):
    return geo.move(ob, (0, 0, LIFT), (-TILT, 0, 0), (0, PIVOT, 0))


def exit_point(d=0.0):
    """End of the lead's boot on the tipped display, `d` mm out."""
    a = math.radians(-TILT)
    y, z = EXIT[1] + d - PIVOT, EXIT[2]
    return (EXIT[0], PIVOT + y * math.cos(a) - z * math.sin(a), LIFT + y * math.sin(a) + z * math.cos(a))


def flank(y):
    return W / 2 - (y - HOOD) * (W / 2 - HALF) / (D - HOOD)


def lip(d):
    """Depth just in front of the glass at (x, z from its middle)."""
    return lambda x, z: geo.tube_y(x, z, 0, APEX, TUBE_RADIUS) + d


def front(m, arts):
    """Pearl frame with its rim, grey surround with the opening, tube face, badge and lamp."""
    k = []
    shell = [outline(W - 7.6, 3.8, H - 3.8, 7, 9), outline(W - 7.6, 3.8, H - 3.8, 7, 2.2), outline(W - 6.4, 3.2, H - 3.2, 8, 0.5), outline(W - 5, 2.5, H - 2.5, 8.6, 0),
             outline(W - 2.2, 1.1, H - 1.1, 10, 0), outline(W - 0.6, 0.3, H - 0.3, 11, 0.6), outline(W, 0, H, 11.5, 2.2),
             outline(W + 1.6, -0.8, H + 0.8, 11.5, SEAM - 1.4), outline(W + 0.4, -0.2, H + 0.2, 11, SEAM - 0.8), outline(W - 6, 3, H - 3, 9, SEAM - 0.8)]  # fmt: skip
    ob = geo.loft("front", shell, m["pearl"], False, False)
    geo.shade(ob, math.radians(28))
    k.append(ob)
    # the grey surround: groove at its edge, flat face, rounded brow, walls that slope down to the glass
    n, flat = 8, (0, 0)
    g = [bowed(W - 7.4, H - 7.4, 7, flat, H / 2, 6, n), bowed(W - 8.6, H - 8.6, 6.6, flat, H / 2, 2.6, n), bowed(W - 10, H - 10, 6, flat, H / 2, 1.7, n),
         bowed(314.5, 244.5, 13, flat, OPEN, 1.7, n), bowed(312, 242, 12.2, flat, OPEN, 2.4, n), bowed(310.6, 240, 11.6, flat, OPEN, 4.2, n),
         bowed(GLASS[0] + 1.2, GLASS[1] + 1.2, GLASS_R + 0.4, GLASS_BOW, CZ, lip(-1.4), n), bowed(*GLASS, GLASS_R, GLASS_BOW, CZ, lip(-0.7), n),
         bowed(GLASS[0] + 1, GLASS[1] + 1, GLASS_R, GLASS_BOW, CZ, lip(2.5), n)]  # fmt: skip
    ob = geo.loft("surround", g, m["greige"], False, False)
    geo.shade(ob, math.radians(26))
    k.append(ob)
    screen, rim = geo.crt_face(
        GLASS[0] + 10, GLASS[1] + 12, TUBE_RADIUS, APEX, CZ, RASTER, m["screen"], m["tube"], 16, corner=0
    )
    k.append(rim)
    x, z = -171.0, 300.0
    seat = [
        geo.xz(geo.rrect(28.9 - 2 * i, 21.4 - 2 * i, 10.7 - i, 7, x, z), y)
        for i, y in ((0, 1.62), (0.35, 1.62), (0.45, 1.78), (0.46, 1.78))
    ]
    k.append(geo.loft("mseat", seat, m["mseat"], False, False))
    k.append(cbm.rounded(m, arts, "vp_mbadge", 28, 20.5, 10.2, (x, 1.45, z), (1, 0, 0), (0, 0, 1)))
    x, z = 153.8, 22.6
    k += [
        geo.box("lampwell", (7, 1, 3.8), (x, 2.06, z - 1.9), m["dark"], 0.2, 1),
        *tag("lamp_monitor", geo.box("lamp", (5.8, 1, 2.7), (x, 1.95, z - 1.35), m["ledoff"], 0.2, 1)),
    ]
    return k, screen


def section(half, z0, z1, r, y, seg=5):
    return outline(2 * half, z0, z1, r, y, seg)


def on_flank(ob, y0):
    """Turns an object made on the plane x = 0, outside +x, on to the right flank at depth y0 (its own y counts from there)."""
    return geo.move(ob, (flank(y0), y0, 0), (0, 0, LEAN))


def housing(m, arts):
    """Rear cover: the rest of the hood, the step, the long lower part that draws in, grooves on top, controls on the right."""
    k = [
        geo.loft(
            "joint", [outline(W - 2.4, 1.2, H - 1.2, 10, y) for y in (SEAM - 4, SEAM + 4)], m["dark"], False, False
        )
    ]
    s = [section(W / 2 - 3, 3, H - 3, 9, SEAM + 0.6), section(W / 2 + 0.2, -0.2, H + 0.2, 11, SEAM + 0.6), section(W / 2 + 0.8, -0.8, H + 0.8, 11.5, SEAM + 1.2),
         section(W / 2 + 0.8, -0.8, H + 0.8, 11.5, HOOD - 5), section(W / 2 - 0.6, 0.6, H - 1, 10, HOOD - 1.4), section(W / 2 - 4, 3, H - 5, 8, HOOD),
         section(W / 2 - 4, 3, H - 12, 8, HOOD + 0.2)]  # fmt: skip
    hood = geo.loft("collar", s, m["pearl"], True, True)
    geo.shade(hood, math.radians(26))
    s = [section(flank(HOOD - 4), 0, SHELF, 10, HOOD - 4), section(flank(HOOD), 0, SHELF, 10, HOOD), section(flank(BEND), LOW, SHELF + 0.8, 10, BEND),
         section(flank(D - 3), REAR0 - 0.7, REAR1, 10, D - 3), section(HALF - 1, REAR0 + 1, REAR1 - 1, 9.4, D - 0.7), section(HALF - 3, REAR0 + 3, REAR1 - 3, 8, D)]  # fmt: skip
    body = geo.loft("housing", s, m["pearl"], True, True)
    cuts = []
    for i in range(38):  # grooves across the top
        y = 162.0 + 6.0 * i
        top = SHELF + 0.8 + (y - BEND) * (REAR1 - SHELF - 0.8) / (D - 3 - BEND)
        cuts.append(geo.box("s", (2 * flank(y) - 34, 2.9, 14), (0, y, top - 5.5), None, 0))
    geo.cut(body, cuts, m["floor"])
    # the sunk field of the controls, just behind the hood on the right flank
    y0, ln, z = 150.0, 98.0, CONTROLS
    geo.cut(
        body, [on_flank(geo.prism("s", geo.rrect(ln, 18.6, 4.5, 4, ln / 2, z), "x", -6.5, 30, None), y0)], m["pearl"]
    )
    geo.shade(body, math.radians(26))
    x, c = -6.5, []
    c.append(geo.box("swframe", (2.4, 28.4, 14.6), (x + 0.9, 17.5, z - 7.3), m["black"], 0.5, 1))
    rock = [(x, 5.9), (x + 6.4, 5.9), (x + 3.5, 17.3), (x + 4.4, 28.9), (x, 28.9)]
    c.append(geo.prism("rocker", rock, "z", z - 5.3, z + 5.3, m["red"], 0.5, 2))
    for y in (50.5, 80.0):  # contrast and brightness wheels
        w = 13.4
        arc = [(x + 5.6 * (1 - (q / 14.4) ** 2) + 0.6, y + q) for q in (-w, -10, -5, 0, 5, 10, w)]
        c.append(geo.prism("wheel", [(x - 2, y - w), *arc, (x - 2, y + w)], "z", z - 5.3, z + 5.3, m["teal"], 0.4, 1))
        c.append(geo.box("wheelgap", (0.5, 28.6, 13), (x + 0.1, y, z - 6.5), m["void"], 0))
    for y, name in ((10.0, "off"), (25.0, "on"), (50.5, "contrast"), (80.0, "sun")):
        c.append(
            plate({"plate": m["decal"]}, arts, "vp_s_" + name, 9.5, 9.5, (0.12, y, z - 16.0), (0, 1, 0), (0, 0, 1))
        )
    return [*k, hood, body, *(on_flank(ob, y0) for ob in c)], body


def rear(m, body):
    """Rear face: sunk strip with the mains inlet and the clamp of the video lead, an empty label field above it."""

    def field(x0, x1, z0, z1, d, r):
        return geo.prism("s", geo.rrect(x1 - x0, z1 - z0, r, 3, (x0 + x1) / 2, (z0 + z1) / 2), "y", D - d, D + 20, None)

    z = REAR0 + 34
    geo.cut(
        body,
        [field(-HALF + 12, HALF - 12, REAR0 + 9, REAR0 + 60, 3, 2), field(-34, 34, REAR0 + 78, REAR0 + 156, 0.9, 1.2)],
        m["pearl"],
    )
    k, x, y = [], HALF - 52.0, D - 3
    flange = geo.box("minlet", (33.4, 23.4, 25.6), (x, y - 10.2, z - 12.8), m["black"], 2.6, 3)
    geo.cut(
        flange,
        [
            geo.prism(
                "s",
                [(x + a, z + b) for a, b in ports.iec_outline(24.4, 16.6, 4.4, 1.2, False)],
                "y",
                y - 15,
                y + 9,
                None,
            )
        ],
        m["black"],
    )
    geo.cut(body, [geo.prism("s", geo.rrect(29, 22, 2, 2, x, z), "y", y - 16, y + 9, None)], m["void"])
    k += [flange, *inlet_pins(m, x, z, y)]
    x = EXIT[0]
    k += [geo.box("clamp", (27, 9, 46), (x, y - 2.2, EXIT[2] - 25), m["black"], 3.4, 3), geo.box("clampslit", (25, 0.3, 0.7), (x, y + 2.25, EXIT[2] - 2.3), m["void"], 0),
          geo.cylinder("boot", 5.6, y + 1, y + 5, "y", m["black"], (x, EXIT[2]), 16, 0.8)]  # fmt: skip
    return k


def stand(m):
    """Square foot with its swivel ring (fixed); the bowl and its front plate tip with the display."""
    fx, fy = 236.0, 236.0

    def lp(i, z, r=6.0):
        return geo.xy(geo.rrect(fx - 2 * i, fy - 2 * i, max(r - i, 1), 4, 0, PIVOT), z)

    def ring(r, z):
        return [
            geo.Vector((r * math.cos(2 * math.pi * i / 36), PIVOT + r * math.sin(2 * math.pi * i / 36), z))
            for i in range(36)
        ]

    foot = geo.loft(
        "foot", [lp(2, 0), lp(1.2, 0.6), lp(2.2, 12.4), lp(2.8, 13.4), lp(4.2, 14), lp(50, 16.5, 52)], m["pearl"]
    )
    geo.shade(foot, math.radians(26))
    collar = geo.loft(
        "swivel", [ring(64, 14), ring(62.6, 24.6), ring(62, 25.4), ring(58, 25.4)], m["pearl"], False, True
    )
    bowl = geo.loft(
        "bowl",
        [ring(50, 24.6 - LIFT), ring(61, 25.8 - LIFT), ring(76, 28.6 - LIFT), ring(92, 33.6 - LIFT), ring(92, 34)],
        m["pearl"],
    )
    for ob in (collar, bowl):
        geo.shade(ob, math.radians(40))
    chin = geo.box("chin", (212, 150, 10), (0, 116, -8.4), m["pearl"], 1.2, 2)
    return [foot, collar], [bowl, chin]


def monitor(m, arts):
    """(parts, screen) standing on z 0."""
    parts, screen = front(m, arts)
    more, body = housing(m, arts)
    fixed, tipped = stand(m)
    parts += more + rear(m, body) + tipped
    for ob in (*parts, screen):
        pose(ob)
    return parts + fixed, screen


def far(mat):
    """Silhouette solids for the far version."""
    hood = geo.loft("f", [bowed(*GLASS, GLASS_R, GLASS_BOW, CZ, lip(3), 3, 1), bowed(*GLASS, GLASS_R, GLASS_BOW, CZ, lip(-0.7), 3, 1), bowed(311, 240, 12, (0, 0), OPEN, 3, 3, 1),
                          bowed(W, H, 9, (0, 0), H / 2, 0.5, 3, 1), bowed(W + 1.6, H + 1.6, 10, (0, 0), H / 2, HOOD, 3, 1)],
                    mat, False, True)  # fmt: skip
    body = geo.loft(
        "f",
        [
            section(flank(HOOD), 0, SHELF, 10, HOOD - 8, 1),
            section(flank(BEND), LOW, SHELF, 10, BEND, 1),
            section(HALF, REAR0, REAR1, 10, D, 1),
        ],
        mat,
    )
    foot = geo.loft(
        "f",
        [
            geo.xy(geo.rrect(236 - 2 * i, 236 - 2 * i, r, 1, 0, PIVOT), z)
            for i, r, z in ((1, 6, 0.5), (2, 5, 14), (50, 46, 16))
        ],
        mat,
    )
    ring = geo.cylinder("f", 70, 14, 40, "z", mat, (0, PIVOT), 8)
    return [pose(ob) for ob in (hood, body)] + [foot, ring]
