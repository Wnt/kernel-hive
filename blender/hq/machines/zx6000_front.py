"""Front of the HP Workstation zx6000: black panel with fins, the strip with DVD drive, power button and lamps, the three disk carriers
and, behind the fins, the faces of the two power supplies. Frame and sources as in zx6000_case.py.
"""

import math

import geo

from machines import zx6000_live as live
from machines.dl380g9_kit import X, block, disc, ink, paint, pic, rect, sheet, turned
from machines.zx6000_case import F

FACE = F + 2.0
HOLE = (-42.0, 42.6, 184.0, 466.6)  # opening with the fins
BAY = (-41.6, 42.0, 48.0, 160.0)  # opening of the disks
FINS = (-7.0, 2.9, 13.1, 23.2, 33.3)
STRIP = (-42.0, -16.4, 184.0, 461.4)
DVD = (-37.4, -21.6, 320.6, 452.4)
CARRIERS = (-27.2, -0.3, 27.4)  # SCSI 2, 1, 0


def bow(obs):
    """The panel is slightly convex across its width: its middle stands 2.2 mm before its edges (photos 18 and 21)."""
    for ob in obs:
        bm = geo.bmesh.new()
        bm.from_mesh(ob.data)
        lo, hi = min(v.co.x for v in bm.verts), max(v.co.x for v in bm.verts)
        for i in range(-5, 6):
            x = 9.0 * i + 0.137
            if lo + 2 < x < hi - 2 and hi - lo > 30:
                geo.bmesh.ops.bisect_plane(
                    bm, geom=[*bm.verts, *bm.edges, *bm.faces], dist=1e-4, plane_co=(x, 0, 0), plane_no=(1, 0, 0)
                )
        for v in bm.verts:
            v.co.y -= 2.2 * (1 - (v.co.x / 48) ** 2) - 1.0
        bm.to_mesh(ob.data)
        bm.free()
    return obs


def panel(m, arts):
    k = m["black"]
    outline = [(-47.6, 34), (-45.6, 32), (45.6, 32), (47.6, 34), (47.6, 466.6), (-47.6, 466.6)]
    a = [(HOLE[0], HOLE[2]), (HOLE[1], HOLE[2]), (HOLE[1], 465.4), (HOLE[0], 465.4)]
    tab = [(-21.4, 160.0), (-21.4, 161.6), (21.6, 161.6), (21.6, 160.0)]
    b = [(BAY[0], BAY[2]), (BAY[1], BAY[2]), (BAY[1], BAY[3]), *tab[::-1], (BAY[0], BAY[3])]
    face = sheet("panel", outline, [a, b], FACE, FACE + 16, k)
    dip = [
        geo.xz(
            [(9.4 * q * math.cos(t), 161.6 + 9.2 * q * math.sin(t)) for t in (math.pi * i / 14 for i in range(15))],
            FACE + y,
        )
        for q, y in ((1.0, -0.06), (0.93, 0.9), (0.6, 2.2))
    ]
    out = [face]
    # name plate in its shallow frame
    out.append(
        geo.loft(
            "nplate",
            [
                geo.xz(geo.rrect(60.4 - 2 * i, 9.8 - 2 * i, 0.9 - i, 3, 0, 176.8), FACE + q)
                for i, q in ((0, -0.02), (0.35, -0.3), (0.7, -0.3))
            ],
            k,
            False,
            True,
        )
    )
    out.append(ink(m, arts, "name", 3.9, (0.4, FACE - 0.42, 176.7), X))
    out.append(ink(m, arts, "info", 5.0, (14.6, FACE - 0.12, 166.2), X))
    scoop = geo.loft("scoop", dip, m["dark"], False, True)
    for p in scoop.data.polygons:
        if p.normal.y > 0:
            p.flip()
    out.append(scoop)
    # the information card: a pull tab of bare metal under the scoop
    lip = [
        (-20, FACE - 0.5),
        (-12, FACE - 0.9),
        (-8, FACE - 3.2),
        (0, FACE - 4.4),
        (8, FACE - 3.2),
        (12, FACE - 0.9),
        (20, FACE - 0.5),
        (20, FACE + 12),
        (-20, FACE + 12),
    ]
    out.append(geo.prism("tab", lip, "z", 160.5, 161.3, m["silver"]))
    out.append(ink(m, arts, "legend", 4.4, (0.4, FACE - 0.12, 42.6), X))
    return out


def fins(m):
    out = []
    for x in FINS:
        prof = [(FACE + 0.8, 183.6), (FACE + 0.8, 456), (FACE + 5, 465.6), (FACE + 15, 465.6), (FACE + 15, 183.6)]
        out.append(geo.prism("fin", prof, "x", x - 0.55, x + 0.55, m["black"]))
    return out


def strip(m, arts):
    """The left-hand strip: a separate moulding whose head slopes back."""
    k = m["black"]
    x0, x1, z0, z1 = STRIP
    y = FACE + 0.7
    out = [sheet("strip", rect(x0 + 0.1, x1, z0, 455), [rect(*DVD, 1.0, 2), disc(-30.4, 291.6, 9.0, 32)], y, y + 14, k)]
    out.append(geo.prism("head", [(y, 455), (y + 4, z1), (y + 14, z1), (y + 14, 455)], "x", x0 + 0.1, x1, k))
    # power button in its dished ring
    x, z = -30.4, 291.6
    out.append(turned("well", [(9.0, y), (8.5, y + 0.9), (8.0, y + 1.4), (8.0, y + 6)], k, x, z, 32, False, False))
    out.append(
        turned(
            "powkey",
            [(7.8, y + 5), (7.8, y + 0.2), (7.3, y - 0.5), (6.5, y - 0.3), (3.2, y + 0.5), (0.4, y + 0.6)],
            k,
            x,
            z,
            32,
        )
    )
    out.append(ink(m, arts, "power", 5.4, (x, y + 0.1, z), X))
    out.append(ink(m, arts, "strip", 84.0, (-29.2, y - 0.1, 228.0), X))
    for name, zz, r in (
        ("lamp_power", 307.2, 1.5),
        ("lamp_system_power", 265.6, 2.2),
        ("lamp_net", 250.2, 1.5),
        *((f"lamp_diag_{4 - i}", q, 1.6) for i, q in enumerate((235.2, 225.0, 214.9, 204.9))),
    ):
        out += live.lens(m, arts, name, -30.4, zz, y - 0.1, r)
    return out


def supply(m, arts, z0, z1, lever):
    """Face of one supply: perforated black sheet, bright edges, and the lavender-grey lever that draws it out."""
    y = FACE + 30
    k = m["dark"]
    out = [block("psu", -15.6, 33.4, y, y + 6, z0, z1, k), pic(m, arts, "psu", -15.2, 33.0, z0 + 3, z1 - 3, y - 0.1, X)]
    for z in (z0 + 0.8, z1 - 0.8):
        out.append(paint(block("psuedge", -15.8, 33.4, y - 2, y + 1, z - 0.8, z + 0.8, None), m, arts, "psuedge"))
    a, b = lever
    mid, half = (a + b) / 2, (b - a) / 2
    pts = [
        (y - 2, a),
        (y - 11, a + 3),
        (y - 14.5, mid - half * 0.4),
        (y - 14.5, mid + half * 0.4),
        (y - 11, b - 3),
        (y - 2, b),
        (y - 0.5, b - 2.4),
        (y - 8, b - 5),
        (y - 11.5, mid + half * 0.35),
        (y - 11.5, mid - half * 0.35),
        (y - 8, a + 5),
        (y - 0.5, a + 2.4),
    ]
    grip = geo.prism("lever", pts, "x", -15.9, 1.4, m["silver"])
    geo.bevel(grip, 0.6, 1, 40)
    out.append(paint(grip, m, arts, "lever"))
    return out


def behind(m, arts):
    y = FACE + 30
    out = supply(m, arts, 319, 450.4, (357.6, 403.4)) + supply(m, arts, 185, 311.6, (215.6, 264.4))
    out.append(block("back", -46, 46, y + 6, y + 7, 180, 470, m["dark"]))
    out.append(block("sill", -46, 46, FACE + 5, y + 6, 181, 182.4, m["dark"]))
    out.append(block("rail", 36.5, 41.6, y - 12, y + 6, 186, 451, m["dark"]))
    for z in (315.6, 313.0):
        out.append(paint(block("psurod", -15.8, 33.4, y - 1, y + 1, z - 0.35, z + 0.35, None), m, arts, "psuedge"))
    out.append(block("inside", -47, -43, FACE + 14, y + 6, 180, 470, m["dark"]))
    out.append(block("inside", 43.4, 47, FACE + 14, y + 6, 180, 470, m["dark"]))
    return out


# --- disks ---------------------------------------------------------------------------------------------------


def carrier(m, arts, i):
    """One hot-plug carrier: the ejector with its ring, its bar and its scoop stands before the frame with the two lenses."""
    k, x = m["black"], CARRIERS[2 - i]
    y = FACE + 3.0
    label = ("disk0", "disk0", "disk1")[i]
    out = []
    # frame: top strip, then a face that sinks to the ring; a tall opening shows the honeycomb of the disk's shield
    prof = [(y + 0.6, 158.4), (y, 157.6), (y, 151.6), (y + 3.0, 148.2), (y + 8.0, 141), (y + 9.5, 132), (y + 9.5, 52)]
    frame = geo.prism("frame", [*prof, (y + 22, 52), (y + 22, 158.4)], "x", x - 12.4, x + 12.4, k)
    slot = [(x + 9.7 * math.cos(t), 138.0 + 9.7 * math.sin(t)) for t in (math.pi * j / 14 for j in range(15))]
    geo.cut(frame, [geo.prism("c", [*slot, (x - 9.7, 57), (x + 9.7, 57)], "y", y - 5, y + 19, None)], k)
    geo.shade(frame, math.radians(35))
    out.append(frame)
    out.append(pic(m, arts, "shield", x - 9.7, x + 9.7, 57, 147.7, y + 18.9, X))
    for n, dx, c in ((f"lamp_hd_{i}", -3.7, "led"), (f"lamp_disk_{i}_fault", 3.3, "led")):
        out.append(
            turned("lring", [(1.75, y - 0.05), (1.5, y - 0.45), (1.2, y - 0.1)], k, x + dx, 154.2, 14, False, False)
        )
        out += live.lens(m, arts, n, x + dx, 154.2, y - 0.1, 1.15, c, 12)
    # ejector
    r, zc, w = 11.9, 117.5, 11.9
    dome = [(x + r * math.cos(t), zc + r * math.sin(t)) for t in (math.pi * j / 22 for j in range(23))]
    body = [(x - w, 51.8), (x + w, 51.8), *dome]
    ring = disc(x, zc + 0.2, 10.1, 28)
    lo = [(x + 10.0 * math.cos(t), 89.0 + 10.4 * math.sin(t)) for t in (math.pi * (1 + j / 16) for j in range(17))]
    window = [*lo, (x + 10.0, 101.6), (x + 8.2, 103.4), (x - 8.2, 103.4), (x - 10.0, 101.6)]
    gaps = [rect(x - 8.6, x + 8.6, z - 1.35, z + 1.35) for z in (75.2, 70.3, 65.4, 60.5)]
    out.append(sheet("ejector", body, [ring, window, *gaps], y, y + 5.4, k))
    for z in (75.2, 70.3, 65.4, 60.5):  # the slots run on as grooves to the edges of the carrier
        for s in (-1, 1):
            out.append(block("rib", x + s * 11.6, x + s * 12.4, y + 1.2, y + 5, z + 1.3, z + 3.5, k))
    # bright rounded edges of the ring and of the scoop
    out.append(geo.pipe("rim", [(p[0], p[1]) for p in ring], 0.8, y + 0.2, k, 6))
    # scoop: a half-round basin under the bar
    basin = [
        geo.xz([(x + (px - x) * q, 97.0 + (pz - 97.0) * q) for px, pz in [*lo, (x + 10.0, 97), (x - 10.0, 97)]], y + d)
        for q, d in ((1.0, 0.2), (0.93, 2.6), (0.74, 5.0), (0.45, 6.4))
    ]
    scoop = geo.loft("scoop", basin, k, False, True)
    for p in scoop.data.polygons:
        if p.normal.y > 0:
            p.flip()
    geo.shade(scoop, math.radians(60))
    out.append(scoop)
    bar = geo.prism(
        "bar",
        [
            (x - 8.0, y - 0.6),
            (x + 8.0, y - 0.6),
            (x + 8.6, y + 0.6),
            (x + 8.6, y + 6),
            (x - 8.6, y + 6),
            (x - 8.6, y + 0.6),
        ],
        "z",
        96.4,
        100.3,
        None,
    )
    bar.data.materials.append(m["print"])
    geo.cut(bar, [block("c", x - 4.6, x + 6.0, y - 3, y + 1.6, 98.0, 102, None)], None)
    geo.bevel(bar, 0.4, 1, 40)
    out.append(paint(bar, m, arts, "maroon"))
    out.append(pic(m, arts, label, x - 10.1, x + 10.1, 53.0, 57.4, y - 0.12, X))
    return out


def disks(m, arts):
    out = []
    for i in range(3):
        out += carrier(m, arts, i)
    y = FACE + 26
    out.append(block("bayback", -44, 44, y, y + 1, 44, 164, m["dark"]))
    return out


def dvd(m, arts):
    return live.drawer(m, arts, DVD, FACE + 1.2)


def front(m, arts, by):
    moving, stays = dvd(m, arts)
    by["bezel"] += bow([*panel(m, arts), *fins(m), *strip(m, arts)])
    by["dvd"] += bow([*moving, *stays])
    by["disks"] += bow(disks(m, arts))
    by["supply"] += behind(m, arts)


def far(m, arts):
    y = FACE - 1.4
    return [
        block("f", -47, 47, y, y + 2, 34, 468, m["black"]),
        block("f", -15, 41, y - 0.2, y, 186, 464, m["dark"]),
        block("f", -40, 41, y - 0.2, y, 50, 158, m["dark"]),
    ]
