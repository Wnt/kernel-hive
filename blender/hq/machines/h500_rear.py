"""Rear of the H500: black steel wall, seven slot covers, exhaust grille, plate of the vertical card mount, PSU frame.

Rear frame: u from the left and v from the top as seen from behind, mm, off the squared-up photo valk-takaa-suoraan (the
slots come out at 20.37 mm for a standard 20.32). R(u, v) turns them into the case's x and z.
"""

import geo
from machines import h500_holes as holes
from machines.h500_case import (
    B,
    TOP,
    Z0,
    cross_screw,
    flat,
    frame,
    lathe,
    picture,
    quarters,
    rect,
    ring,
    thumbscrew,
    tint,
)

Y1 = B - 1.2  # the sunk level of the wall
SLOT0, SLOT = 196.5, 20.35
GRILLE = (138.6, 108.1)
CARD = (1, 2)  # the graphics card has taken the covers of the second and third slot


def R(u, v):
    return 104 - u, TOP - v


def box(u0, v0, u1, v1, r=0.01, seg=3):
    a, b = R(u0, v1), R(u1, v0)
    return rect(b[0], a[1], a[0], b[1], r, seg)


def slot_v(k):
    return SLOT0 + SLOT * k


def wall(m, arts):
    k = m["black"]
    out = []
    base = geo.prism("rwall", rect(-103.6, Z0 + 0.6, 98, TOP - 1.4), "y", Y1 - 1.0, Y1, k)

    def tool(b, d=6):
        return geo.prism("c", b, "y", Y1 - d, Y1 + d, k)

    h = holes.GRID_HALF
    gx, gz = R(*GRILLE)
    cuts = [tool(box(28.75, 24.5, 73.2, 183.25)), tool(rect(gx - h, gz - h, gx + h, gz + h)),
            tool(box(33.7, 349, 175.5, 428, 1.5)), tool(box(26, slot_v(0) - 7.7, 141, slot_v(6) + 7.7, 1.5))]  # fmt: skip
    geo.cut(base, cuts)
    out.append(base)
    # its edge turned forwards, seen as a black strip beside the right-hand door; slanted where the door hides it
    edge = [(103.4, B - 1.3), (98, B - 1.3), (98, B - 14), (103.4, B - 6)]
    out.append(geo.prism("rside", edge, "z", Z0 + 0.8, TOP - 1.6, k))

    def raised(b, i=None, y=B, r=0.7):
        if i:
            out.append(frame("rz", b, i, "y", Y1 - 0.2, y, k, r))
        else:
            out.append(
                geo.loft(
                    "rz",
                    [
                        geo.xz(b, Y1 - 0.2),
                        geo.xz(b, y - r),
                        geo.xz(
                            rect(
                                min(p[0] for p in b) + r,
                                min(p[1] for p in b) + r,
                                max(p[0] for p in b) - r,
                                max(p[1] for p in b) - r,
                                1.6,
                            ),
                            y,
                        ),
                    ],
                    k,
                    False,
                    True,
                )
            )

    raised(rect(-103.6, Z0 + 0.6, 103.6, TOP - 1.4, 0.5), box(12.5, 10, 200, 428, 2.5))
    raised(box(80, 21, 193.5, 38, 2))
    raised(box(79.5, 39.5, 200, 169.5, 2.5), rect(gx - h, gz - h, gx + h, gz + h))
    raised(box(25.0, 21, 75.75, 185.6, 1.2, 1), box(28.75, 24.5, 73.2, 183.25, 0.01, 1))
    raised(box(26, 343, 182, 434.2, 2.5), box(33.7, 349, 175.5, 428, 1.5))
    # exhaust grille, two layers for its thickness
    out.extend(quarters(m, arts, "rearq2", h, (gx, B - 1.2, gz), (-1, 0, 0), (0, 0, 1)))
    out.extend(quarters(m, arts, "rearq", h, (gx, B - 0.03, gz), (-1, 0, 0), (0, 0, 1)))
    # slots: ribs between them, covers with their perforated ovals
    for i in range(8):
        v = slot_v(i) - SLOT / 2
        b = box(27.5, v - 2.3, 133, v + 2.3, 2.2)
        out.append(
            geo.loft(
                "rib",
                [
                    geo.xz(b, Y1 - 3.2),
                    geo.xz(b, Y1 - 0.4),
                    geo.xz(rect(*R(28.2, v + 1.5), *R(132.2, v - 1.5), 1.4), Y1 + 0.2),
                ],
                k,
                False,
                True,
            )
        )
        out.append(geo.box("ribb", (115.4, 1, SLOT - 15.2), (104 - 83.5, Y1 - 3.4, TOP - v - (SLOT - 15.2) / 2), k, 0))
    for i in range(7):
        if i in CARD:
            continue
        v = slot_v(i)
        out.append(
            frame(
                "cover",
                box(26.4, v - 7.6, 140.8, v + 7.6),
                box(45.5, v - 6.3, 135.5, v + 6.3),
                "y",
                Y1 - 3.0,
                Y1 - 1.8,
                k,
                0.3,
            )
        )
        c = R(90.5, v)
        out.append(picture(m, arts, "slotp", 90, 12.6, (c[0], Y1 - 1.84, c[1]), (-1, 0, 0), (0, 0, 1), "decal"))
        out.append(geo.prism("cvt", box(30.5, v - 5.4, 40.6, v + 5.4, 0.8, 2), "y", Y1 - 2, Y1 - 1.3, k, 0.2, 1))
        out.append(geo.prism("cvl", box(41.8, v - 7.4, 43.0, v + 7.4), "y", Y1 - 2, Y1 - 0.6, k))
        out.append(tint(flat("cvh", ring(1.3, 10, *R(36.6, v)), "y", Y1 - 1.27, k, (0, 1, 0)), m, arts, "light"))
    # standing flange with the slot screws, their dimples, the plate of the upright card mount
    out.append(geo.box("flange", (1.4, 8.5, 156), (104 - 142.3, B + 2.6, TOP - 336), k, 0.3, 1))
    for i in range(7):
        x, z = R(142.3, slot_v(i) - 10.6)
        out.append(lathe("ssc", [(2.9, x - 1.6), (2.9, x + 1.6), (2.2, x + 2.1)], "x", k, (B + 3.2, z), 10, True, True))
        b = box(143.5, slot_v(i) - 15.0, 151.6, slot_v(i) - 6.4, 2.4, 2)
        out.append(
            geo.loft(
                "dimple",
                [
                    geo.xz(b, Y1 - 0.2),
                    geo.xz(b, B + 1.3),
                    geo.xz(box(144.2, slot_v(i) - 14.2, 150.6, slot_v(i) - 7.2, 2, 2), B + 2.0),
                ],
                k,
                False,
                True,
            )
        )
    raised(box(142, 179.5, 174, 336, 1.2), None, B + 0.2, 0.3)
    raised(box(175.2, 179.5, 196, 336, 1.2), None, B - 0.3, 0.3)
    for v in (195, 325):
        out.append(
            tint(geo.prism("slotv", box(147, v - 1.7, 163, v + 1.7, 0.6, 1), "y", B, B + 0.24, k), m, arts, "void")
        )
        x, z = R(170.3, v)
        out.extend(thumbscrew(m, arts, (x, B + 0.2, z), r=4.0, tall=4.6))
    for u, v in ((85.9, 55.5), (190.4, 55.5), (85.9, 160.7), (190.4, 160.7)):
        x, z = R(u, v)
        out.extend(cross_screw(m, arts, (x, B - 0.2, z), r=4.2, tall=1.7))
    for u, v, y in (
        (20, 4.6, B),
        (105, 4.6, B),
        (189, 4.6, B),
        (18.5, 18, Y1),
        (18.5, 163, Y1),
        (18.5, 309, Y1),
        (39, 334, Y1),
        (133.5, 334, Y1),
        (189, 340.6, Y1),
        (204.5, 359, B),
    ):
        x, z = R(u, v)
        out.append(lathe("bush", [(4.4, y - 0.2), (4.2, y + 0.5), (3.3, y + 0.7)], "y", k, (x, z), 14, False, True))
        out.extend(cross_screw(m, arts, (x, y + 0.6, z), r=3.0, tall=1.4))
    for u, v in ((9, 80), (8.5, 351)):
        out.append(tint(flat("hole", ring(1.4, 10, *R(u, v)), "y", B + 0.03, k, (0, 1, 0)), m, arts, "void"))
    x, z = R(84, 333.4)
    lab = picture(m, arts, "label", 66, 14.5, (x, Y1 + 0.5, z), (-1, 0, 0.03), (0.03, 0, 1))
    out.append(lab)
    # corner lugs of the PSU opening
    for u, v in ((35.8, 351.5), (173.4, 351.5), (35.8, 425.5), (173.4, 425.5)):
        out.append(geo.prism("lug", box(u - 3.4, v - 3.6, u + 3.4, v + 3.6, 1.2, 1), "y", B - 1.5, B - 0.2, k))
        x, z = R(u, v)
        out.extend(cross_screw(m, arts, (x, B - 0.2, z), r=3.2, tall=1.6))
    return out


def far_backs(m, arts):
    """Dark sheets close behind the see-through grilles for the far bake: it looks 12 mm deep for the ground of a print and
    takes white paint for granted where it finds none."""
    h = holes.GRID_HALF
    gx, gz = R(*GRILLE)
    b = box(44, slot_v(0) - 7.7, 137, slot_v(6) + 7.7)
    return [tint(flat("fb", rect(gx - h, gz - h, gx + h, gz + h), "y", B - 5, m["black"], (0, 1, 0)), m, arts, "void"),
            tint(flat("fb", b, "y", Y1 - 3.3, m["black"], (0, 1, 0)), m, arts, "void")]  # fmt: skip


def far(m):
    return [geo.box("f", (12, 9, 156), (104 - 142, B + 2, TOP - 336), m["black"], 0)]
