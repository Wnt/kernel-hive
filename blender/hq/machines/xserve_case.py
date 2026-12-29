"""Chassis tray and cover of the Xserve, and the small open rack it stands in.

The rack is no Apple product: a plain four-unit desk frame of folded black steel after EIA-310 (ESTIMATE); the server sits in its top unit."""

import geo

from machines.xserve_kit import B, F, H, PITCH, bent, block, disc, fix, geo_yz, lathe, rear, ring, sheet, thumbscrew, up

SX = 220.6  # outside of the chassis walls
LID = 221.8
SEAM = F + 8.15


def tray(m):
    """Floor and walls, one bent sheet, and the lip of the floor under the bezel."""
    s = m["steel"]
    q = [
        (-SX, 42.6),
        (-SX, 0.8),
        (-SX + 0.8, 0.0),
        (SX - 0.8, 0.0),
        (SX, 0.8),
        (SX, 42.6),
        (SX - 1.0, 42.6),
        (SX - 1.0, 1.0),
        (-SX + 1.0, 1.0),
        (-SX + 1.0, 42.6),
    ]
    out = [geo.prism("chassis", q, "y", F + 8.1, B - 1.7, s)]
    out.append(block("chassis_lip", -219.6, 219.7, F + 2.2, F + 8.4, 0.05, 1.05, s, 0.3))
    for d in (-1, 1):
        for y in (-250, -80, 90, 240):  # rivets of the slide
            out.append(
                fix(
                    geo.loft(
                        "rail_stud",
                        [
                            geo_yz(disc(y, 21, r, 12), d * x)
                            for r, x in ((3.4, SX - 0.1), (3.4, SX + 0.7), (2.6, SX + 1.1))
                        ],
                        s,
                        False,
                        True,
                    ),
                    (0, y, 21),
                )
            )
        pts = [
            (220.7, 29.8),
            (221.5, 29.8),
            (221.6, 22.0),
            (223.1, 18.4),
            (223.2, 6.2),
            (222.2, 2.6),
            (221.4, 3.0),
            (222.3, 6.6),
            (222.2, 18.0),
            (220.8, 21.6),
            (220.7, 25.0),
        ]
        out.append(geo.prism("safety_latch", [(d * x, z) for x, z in pts], "y", B - 74, B - 9, s))
        # ear behind the bezel, which the captive screw goes through
        out.append(block("ear_plate", d * 222.4, d * 240.2, F + 8.0, F + 9.6, up(0.8), 43.2, s, 0.4))
        out.append(block("ear_wall", d * 220.8, d * 222.6, F + 8.0, F + 34, up(0.8), 43.0, s, 0.3))
    return out


def cover(m, arts):
    """Top cover: slides back and up. Its rear flange has two tabs with the captive screws."""
    k = m["lid"]

    def lp(i, y):
        a, z = LID - i, H - i
        o = [
            (-a, 31.0),
            (-a, z - 0.9),
            (-a + 0.27, z - 0.27),
            (-a + 0.9, z),
            (a - 0.9, z),
            (a - 0.27, z - 0.27),
            (a, z - 0.9),
            (a, 31.0),
        ]
        n = [(LID - 1.0, 31.0), (LID - 1.0, H - 1.0), (-LID + 1.0, H - 1.0), (-LID + 1.0, 31.0)]
        return ring(o + n, y)

    top = geo.loft(
        "cover", [lp(0.25, SEAM), lp(0, SEAM + 0.25), lp(0, B - 0.9), lp(0.27, B - 0.27), lp(0.9, B)], k, True, True
    )
    q = [
        (-LID + 0.6, up(20.1)),
        (-189.8, up(20.1)),
        (-189.8, up(36.3)),
        (38.4, up(36.3)),
        (38.4, up(20.1)),
        (76.6, up(20.1)),
        (76.6, up(38.9)),
        (LID - 0.6, up(38.9)),
        (LID - 0.6, H - 0.9),
        (-LID + 0.6, H - 0.9),
    ]
    flange = sheet("cover_flange", [(-u, z) for u, z in reversed(q)], [], B, B - 1.0, k, back=True)
    out = [top, flange]
    for u in (-209.3, 66.96):
        out += thumbscrew(m, arts, rear(u), up(31.82), B, 1, "cover_screw")
    return out


# --- the rack ----------------------------------------------------------------

RACK_W = 514.0  # over the posts
POST = 31.6  # face of a post
GAP = RACK_W / 2 - POST  # half the clear width: 225.4
FOOT, BASE = 12.0, 34.0
U1 = FOOT + BASE  # foot of the lowest unit
SEAT = U1 + 3 * PITCH + 0.12  # underside of the server
TOP = U1 + 4 * PITCH + 6.0
Y0 = F + 10.0  # face of the front posts, right behind the ears
Y1 = Y0 + 640.0  # rear face of the rear posts
HOLE_X = 232.55


def post(m, s, y, d):
    """Folded post: its face towards `d` with the three holes of every unit, a side and a short return."""
    k = m["rack"]
    a, b = sorted((s * GAP, s * RACK_W / 2))
    holes = [
        geo.rrect(9.5, 9.5, 0.6, 1, s * HOLE_X, U1 + PITCH * n + z) for n in range(4) for z in (6.35, 22.225, 38.1)
    ]
    out = [sheet("post_face", [(a, FOOT + 1), (b, FOOT + 1), (b, TOP), (a, TOP)], holes, y, y - d * 2.0, k, back=True)]
    x = s * RACK_W / 2
    ya, yb = sorted((y, y - d * 38))
    out.append(block("post_side", x, x - s * 2.0, ya, yb, FOOT + 1, TOP, k, 0.5))
    out.append(
        block("post_return", s * GAP, s * (GAP + 2.0), min(y, y - d * 15), max(y, y - d * 15), FOOT + 1, TOP, k, 0.5)
    )
    return out


def rack(m, arts, blank=3):
    """`blank`: how many closing panels stand under the server; 0 leaves the three units to an Xserve RAID."""
    k, out = m["rack"], []
    for s in (-1, 1):
        out += post(m, s, Y0, -1) + post(m, s, Y1, 1)
        x0, x1 = s * (RACK_W / 2 - 3.0), s * (GAP + 3.0)
        out.append(block("rack_sill", x0, x1, Y0 + 38, Y1 - 38, FOOT + 1, FOOT + 31, k, 1.0, 2))
        out.append(block("rack_rail", x0, x1, Y0 + 38, Y1 - 38, TOP - 22, TOP - 2, k, 1.0, 2))
        # the fixed half of the slide under the server: an angle from post to post
        q = [
            (223.6, SEAT + 34),
            (225.3, SEAT + 34),
            (225.3, SEAT - 1.5),
            (213.0, SEAT - 1.5),
            (213.0, SEAT - 0.1),
            (223.6, SEAT - 0.1),
        ]
        out.append(geo.prism("rack_slide", [(s * x, z) for x, z in q], "y", Y0 + 2.2, Y1 - 2.2, m["steel"]))
        for y in (Y0 + 55, Y1 - 55):
            for z in (TOP - 12, FOOT + 16):
                out.append(
                    fix(
                        geo.loft(
                            "rack_bolt",
                            [
                                geo_yz(disc(y, z, r, 14), s * x)
                                for r, x in ((6.2, RACK_W / 2 - 3.1), (6.2, RACK_W / 2 - 1.0), (4.6, RACK_W / 2 + 0.6))
                            ],
                            m["nickel"],
                            False,
                            True,
                        ),
                        (0, y, z),
                    )
                )
        for y in (Y0 + 30, Y1 - 30):
            out.append(
                geo.cylinder("rack_foot", 15.0, 0.0, FOOT + 1.2, "z", m["washer"], (s * (RACK_W / 2 - 20), y), 20, 1.2)
            )
    for y in (Y0 + 4, Y1 - 6):
        out.append(block("rack_cross", -RACK_W / 2 + 3, RACK_W / 2 - 3, y - 1.8, y + 1.8, FOOT + 3, U1 + 1.2, k, 0.5))
    for n in range(blank):
        out += blanking(m, arts, U1 + PITCH * n)
    return out


def blanking(m, arts, z):
    """Closing panel of one unit: folded edges above and below, four slots, screws with cup washers."""
    k, z0, z1, y = m["rack"], z + 0.4, z + PITCH - 0.4, Y0 - 2.4
    lps = [
        ring(geo.rrect(482.6 - 2 * i, z1 - z0 - 2 * i, 1.6 - i, 3, 0, (z0 + z1) / 2), yy)
        for i, yy in ((0.6, y), (0.17, y + 0.17), (0, y + 0.6), (0, Y0 - 0.1))
    ]
    out = [geo.loft("blanking", lps, m["blank"], True, True)]
    for a, b in ((z0, z0 + 1.4), (z1 - 1.4, z1)):
        out.append(block("blanking_fold", -222, 222, Y0 - 0.2, Y0 + 14, a, b, k))
    for s in (-1, 1):
        for h in (6.35, 38.1):
            x, zz = s * HOLE_X, z + h
            mid = (x, y + 1, zz)
            out.append(
                fix(
                    lathe(
                        "rack_washer", [(6.2, y), (6.2, y - 0.9), (4.9, y - 1.6)], m["washer"], x, zz, 18, False, True
                    ),
                    mid,
                )
            )
            out.append(
                fix(
                    lathe(
                        "rack_screw",
                        [(4.4, y - 1.5), (4.4, y - 2.5), (3.4, y - 3.1)],
                        m["steel"],
                        x,
                        zz,
                        16,
                        False,
                        True,
                    ),
                    mid,
                )
            )
            out.append(
                geo.decal("d_cross", 3.6, 3.6, (x, y - 3.16, zz), (1, 0, 0), (0, 0, 1), m["decal"], arts["phillips"][0])
            )
    return out


__all__ = ["SEAM", "SEAT", "Y0", "Y1", "bent", "cover", "rack", "tray"]
