"""Chassis tray and top cover of the Xserve G4. The cover stays in the rack; two thumbscrews at the front hold the server, which slides out of it."""

from machines.xserveg4.kit import B, block, disc, F, fix, geo, H, ring, slab, SX, W

SEAM = F + 12.0
LID = W / 2


def tray(m):
    """Floor and walls, one bent sheet, with the rolled hem of the floor at the rear."""
    s = m["steel"]
    a, t = SX, 1.0
    q = [
        (-a, 41.6),
        (-a, 0.8),
        (-a + 0.8, 0.0),
        (a - 0.8, 0.0),
        (a, 0.8),
        (a, 41.6),
        (a - t, 41.6),
        (a - t, t),
        (-a + t, t),
        (-a + t, 41.6),
    ]
    out = [geo.prism("chassis", q, "y", F + 9.0, B - 1.7, s)]
    out.append(geo.cylinder("chassis_hem", 1.35, -210, 210, "x", s, (B - 1.0, 1.35), 12, 0.4))
    return out


def cover(m):
    """Top and sides; at the rear the top turns down in a band with two bent tabs, at the front it has two oblong holes."""
    k = m["lid"]
    a, z, t = LID, H, 0.9

    def lp(i, y):
        o = [
            (-a + i, 3.2),
            (-a + i, z - 1.0 - i),
            (-a + 0.3 + i, z - 0.3 - i),
            (-a + 1.0 + i, z - i),
            (a - 1.0 - i, z - i),
            (a - 0.3 - i, z - 0.3 - i),
            (a - i, z - 1.0 - i),
            (a - i, 3.2),
        ]
        return ring([*o, (a - t, 3.2), (a - t, z - t), (-a + t, z - t), (-a + t, 3.2)], y)

    out = [
        geo.loft(
            "cover", [lp(0.25, SEAM), lp(0, SEAM + 0.25), lp(0, B - 0.9), lp(0.27, B - 0.27), lp(0.8, B)], k, True, True
        )
    ]
    out.append(
        geo.prism(
            "cover_band",
            [(B - 1.6, 37.0), (B - 0.2, 37.0), (B + 0.1, 41.6), (B + 0.1, H - 1.4), (B - 1.6, H - 1.0)],
            "x",
            -a + 1.2,
            a - 1.2,
            k,
        )
    )
    out.append(geo.cylinder("cover_roll", 1.1, -a + 1.4, a - 1.4, "x", k, (B - 0.5, H - 1.3), 12, 0.3))
    for u in (-113.0, 40.7):
        out.append(slab("cover_tab", u - 4.8, u + 4.8, B - 0.6, B + 0.9, 36.0, 40.4, m["shell"], 0.8))
    for s in (-1, 1):
        # dark channel of the slide in the side, and the oblong hole over the end of the housing's lever
        out.append(block("cover_channel", s * (a + 0.02), s * (a - 0.4), B - 2.2, B + 0.02, 5.0, 36.0, m["lip"]))
        pts = geo.rrect(5.0, 13.0, 2.4, 3, s * 205.0, SEAM + 21)
        out.append(geo.face("cover_slot", [(x, y, H + 0.03) for x, y in pts], (0, 0, 1), m["black"]))
        for y in range(5):
            q = [
                geo.yz(disc(-250 + 130 * y, 21, r, 8), s * x)
                for r, x in ((2.8, a - 0.1), (2.8, a + 0.05), (2.1, a + 0.08))
            ]
            out.append(fix(geo.loft("cover_rivet", q, m["steel"], False, True), (0, -250 + 130 * y, 21)))
    return out


__all__ = ["SEAM", "cover", "tray"]
