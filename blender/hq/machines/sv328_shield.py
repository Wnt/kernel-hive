"""The metal box round the board of the SV-328 (first build): the cover above it, the shield below it with the bridge over the expansion
connector. The shield was measured on video frames of two opened units, flattened on the board screws; see sv328.sources.md, "Inside"."""

import geo
from bits import Kit
from machines import sv328_board as pcb
from machines import sv328_layout as lay

ZB = lay.ZB
SHIELD_Z = 5.0  # underside of the bottom shield
FLAP_Z = 7.4  # underside of the raised flaps that carry the clip nuts


def sheet(name, pts, z0, z1, cutters, m, uv, rects):
    u0, v0, u1, v1 = rects["plate"][0]

    def at(x, y):
        return u0 + (u1 - u0) * (x + 190) / 380, v0 + (v1 - v0) * (y - 25) / 190

    return pcb.slab(name, pts, z0, z1, cutters, at, m, "tinbits", "tinbits", uv["tinplate"])


def metal_cover(m, uv, rects):
    """Tinplate over the whole board, open round the cartridge connector, the big capacitors and the keyboard's lead."""
    t, z = 0.6, lay.LID_Z
    pts = [(-167, 30.6), (101, 30.6), (101, 63), (179.4, 63), (179.4, 43), (183, 43), (183, 166), (181.0, 166), (181.0, 194), (175, 194), (175, 209), (161, 209), (161, 145), (49, 145), (49, 187.6),
           (136, 187.6), (136, 209), (33.4, 209), (33.4, 194), (-61, 194), (-61, 209), (-67.4, 209), (-67.4, 197), (-70, 193.6), (-74.6, 192.4), (-79.4, 193.6), (-82, 197), (-82, 209), (-147.6, 209), (-147.6, 194.5),
           (-170, 194.5), (-170, 179), (-183, 179), (-183, 43), (-167, 43)]  # fmt: skip
    h = pcb.drill
    small = [h(-51 - 10.0 * i, y, 1.7, 10) for i in range(12) for y in (73.4, 82.6, 92.0)]
    slots = [h(56 + 8.2 * i, y, 1.6, 10) for i in range(8) for y in (194.2, 202.4)]
    big = [
        h(-173.6, 51.4, 4.7, 20),
        h(-113.8, 152.4, 4.0, 18),
        h(-128, 109, 1.7),
        h(-128.9, 166.4, 1.7),
        h(lay.X(2266), 197, 1.7),
        h(lay.X(3150), 197, 1.7),
    ]
    out = [sheet("bits_cover", pts, z - t, z, [small + slots + big], m, uv, rects)]
    k = Kit(uv, rects)
    for x0, x1, y in (
        (-167, -118, 30.9),
        (-99, -82, 30.9),
        (-64, 21, 30.9),
        (38, 57, 30.9),
        (74, 101, 30.9),
    ):  # folded edges
        k.at((x0 + x1) / 2, y, 0).box(x1 - x0, t, z - t - 11.4, "tinplate", z=11.4, floor=True)
    k.at(-182.7, 111, 0).box(t, 136, z - t - 11.4, "tinplate", z=11.4, floor=True)
    for x, y in ((-128, 109), (-128.9, 166.4)):  # pressed dimples
        k.at(x, y, z).tube([(6.4, 0.0), (5.8, 0.35), (4.6, 0.35), (3.4, 0.05)], "tinplate", "z", 24)
        k.tube([(1.7, 0.06), (1.7, 0.08)], "void", "z", 12)
    for x, y in ((lay.X(2266) + 3.4, 199.4), (lay.X(3150) + 3.2, 199.0)):  # lacquer on the screws
        k.at(x, y, z).tube([(3.6, 0.02), (3.0, 0.16)], "lacquer", "z", 11)
    # black tape round the opening for the keyboard's lead
    k.at(97.4, 55.4, z).box(13.0, 49.6, 0.14, "tape")
    k.at(140, 65.6, z).box(60.0, 6.2, 0.14, "tape")
    k.at(97.4, 30.2, z - 9).box(13.0, 0.3, 9.1, "tape", floor=True)
    return [*out, k.make("bits_coveredges", m["tinbits"])]


def cover_screws(m, uv):
    k = Kit(uv)
    for u in (2266, 3150):
        k.at(lay.X(u), 197, lay.LID_Z).tube([(3.0, 0.02), (2.9, 1.3), (1.9, 2.2)], "steel", "z", 14)
        k.box(3.0, 0.6, 0.03, "void", z=2.2)
        k.box(0.6, 3.0, 0.03, "void", z=2.2)
        k.tube([(1.3 if j % 2 else 1.05, -6.6 + j * 0.6) for j in range(11)] + [(1.3, 0.02)], "steel", "z", 8)
    return [k.make("bits_coverscrews", m["tinbits"])]


# fmt: off
PLATE = [  # outline from the front left corner, counter-clockwise seen from above; notches where the clip nuts sit
    (-171.5, 31.2), (-10.2, 31.2), (-10.2, 43.9), (6.4, 43.9), (6.4, 31.2), (168.6, 31.2), (168.6, 43.7), (180.6, 43.7), (180.6, 193), (156, 193), (156, 206), (45, 206), (45, 186.2),
    (-92, 186.2), (-92, 196.4), (-136, 196.4), (-136, 204.4), (-167, 204.4), (-167, 184.4), (-181, 184.4), (-181, 46.6), (-171.5, 46.6),
]
WINDOWS = [(85.0, 102.5, 180.0, 193.0), (111.0, 127.5, 160.6, 173.0), (44.0, 62.5, 163.2, 177.0)]  # x0, x1, y0, y1; a tongue in the first two, a nut in the third
HOLES = [
    *[(-130 + 9.9 * i, y) for i in range(9) for y in (110.0, 120.2, 130.4)],
    *[(34 + 9.7 * i, y) for i in range(11) for y in (138.6, 148.0, 157.4)],
    *[(53 + 9.7 * i, y) for i in range(10) for y in (181.6, 190.6, 199.8) if y > 195 or i in (0, 1, 2, 6, 7, 8, 9)],
]
FINGERS_FRONT = [(-108.5, 1), (-91.5, 0), (-74.0, 1), (30.0, 1), (47.5, 0), (65.0, 1)]  # middle, 1 = tall
FINGERS_LEFT = [(74.0, 1), (92.0, 0), (110.0, 1), (143.0, 1), (159.0, 0), (175.0, 1)]
# fmt: on


def bottom_shield(m, uv, rects, lugs):
    """Tinplate, yellow on the side of the board, with vent holes, windows, flaps with clip nuts and spring fingers."""
    z, t = SHIELD_Z, 0.5
    u, v, w, h = lay.POST_HOLE

    def cuts(r, n):
        oval = geo.prism("h", geo.rrect(w / 10 + 1, h / 10 + 1, h / 20 + 0.4, 6, lay.X(u), lay.Y(v)), "z", 0, 20, None)
        slot = geo.prism("h", geo.rrect(15.0, 8.6, 4.25, 6, 163.0, 104.0), "z", 0, 20, None)
        doors = [geo.box("h", (b - a, d - c, 20), ((a + b) / 2, (c + d) / 2, 0), None, 0) for a, b, c, d in WINDOWS]
        return [[pcb.drill(x, y, r, n) for x, y in HOLES], doors, [oval, slot]]

    out = [sheet("bits_shield", PLATE, z, z + t, cuts(2.0, 10), m, uv, rects)]
    film = pcb.slab(
        "bits_film",
        PLATE,
        z + t,
        z + t + 0.1,
        cuts(3.5, 8),
        lambda x, y: uv["kapton"],
        m,
        "tinbits",
        "tinbits",
        uv["kapton"],
    )
    out.append(film)
    for i, (a, b) in enumerate(lay.BOARD_SCREWS):
        if i != 7:  # that one goes through the long hole into its post
            x, y = lay.X(a), lay.Y(b)
            q = [(x - 5, y - 4.6), (x + 5, y - 4.6), (x + 5, y + 4.6), (x - 5, y + 4.6)]
            out.append(sheet("bits_flap", q, FLAP_Z, FLAP_Z + 0.5, [[pcb.drill(x, y, 1.75, 12)]], m, uv, rects))
    k = Kit(uv, rects)
    for i, (x, y, dx, dy) in enumerate(
        (
            (-179.5, 46.1, 9, 1),
            (-2, 43.4, 9, 1),
            (174.5, 43.2, 9, 1),
            (45.0, 169.5, 1, 9),
            (155.6, 202.6, 1, 6),
            (-166.7, 193, 1, 9),
        )
    ):  # where the flaps rise from the plate
        k.at(x, y, z).box(dx, dy, FLAP_Z + 0.5 - z, "tinplate", floor=True)
        if i in (3, 4):
            k.at(x + 1.2, y, FLAP_Z).box(3.4, 6, 0.5, "tinplate", floor=True)
    for x0, _, y0, y1 in WINDOWS[:2]:  # tongues
        k.at(x0 + 5.2, (y0 + y1) / 2, z + 0.9).box(10.6, 8.6, 0.5, "tinplate", floor=True)
        k.at(x0 + 0.3, (y0 + y1) / 2, z).box(0.6, 8.6, 1.2, "tinplate", floor=True)
    for c, tall in FINGERS_FRONT:
        finger(k, c, 30.2, 0, tall)
    for c, tall in FINGERS_LEFT:
        finger(k, -183.4, c, -90, tall, 1.6)
    k.at(-14, 108, z + t + 0.1).tube([(7.5, 0.0), (7.5, 0.12)], "tape", "z", 24)
    return [*out, k.make("bits_fingers", m["tinbits"]), *lugs]


def finger(k, x, y, turn, tall, lip=2.6):
    """One springy strip, 15 mm wide, standing on the edge of the shield with its end bent outwards."""
    h, look = (13.0, "spring") if tall else (9.6, "tinplate")
    k.at(x, y, SHIELD_Z, turn)
    k.box(15.0, 0.5, h, look, floor=True)
    k.box(15.0, lip, 0.5, look, y=0.1 - lip / 2, z=h - 0.5, floor=True)
    k.box(15.0, 3.2, 0.5, "tinplate", y=1.4, floor=True)


def bridge(m, uv, rects, obs):
    """Zinc bridge over the expansion connector: the closed model's face with its long hole, a roof, two ears under board screws."""
    plate = next(o for o in obs if o.name.startswith("bracket"))
    geo.cut(plate, [geo.prism("t", geo.rrect(66, 7.6, 1.2, 3, -13.8, 11.2), "y", 195, 215, None)])
    k = Kit(uv, rects)
    x0, x1, z = -61.4, 28.0, 21.1
    k.at((x0 + x1) / 2, 200.4, z - 0.6).box(x1 - x0, 7.4, 0.6, "zinc", top="bridgetop", floor=True)
    for x, s in ((x0, -1), (x1, 1)):
        k.at(x - s * 0.3, 200.0, ZB).box(0.6, 6.6, z - ZB - 0.6, "zinc", floor=True)
    k.at(-68.4, 193.4, ZB).box(14.6, 7.4, 0.8, "zinc", floor=True)
    k.at(25.6, 193.4, ZB).box(12.0, 7.4, 0.8, "zinc", floor=True)
    k.at((x0 + x1) / 2 - 3.2, 194.7, SHIELD_Z).box(
        89.4, 16.8, 0.5, "tinplate", floor=True
    )  # its floor, level with the shield
    return [*obs, k.make("bits_bridge", m["tinbits"])]
