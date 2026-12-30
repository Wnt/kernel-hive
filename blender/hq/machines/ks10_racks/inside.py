"""KS10 cabinet that opens: doors, end panels, flat cables, three boards, the BA11-K option drawer (pulled out and stood on end,
as DEC's installation manual tells its engineers to), the swing-mounted H7130 power supply and the backplane's cover.

The outside comes from case.py and rear.py, so the closed and the open cabinet are one machine. Places:
layout.py; cage and drawer: cards.py; prints: inside_art.py. What each thing was drawn from
and what is an estimate: sources.md, "Inside".
"""

import math

import commodore as cbm
import geo
import openable as op
import pipeline as pl
from inside import cable, smooth
from machines.ks10_racks import (
    cards as ks10_racks_cards, case as ks10_case, ks10, layout as ks10_racks_layout, rear as ks10_rear,
    ribbons as ks10_racks_ribbons
)

lay, kc, sh = ks10_racks_layout, ks10_racks_cards, ks10_case.sh
rib = ks10_racks_ribbons
bar, facing, rod = kc.bar, kc.facing, kc.rod

STEPS = (
    "Open the front door",
    "Open the rear door",
    "Take off the end panels",
    "Unplug the flat cables and the drawer's cord",
    "Slide three boards out of the card cage",
    "Extend the stabilizers and pull out the option drawer",
    "Turn the drawer on end and uncover its backplanes",
    "Swing out the power supply",
    "Slide the cover off the main backplane",
)


def open_art(a):
    from machines.ks10_racks import inside_art as ks10_racks_inside_art

    return ks10_racks_inside_art.artwork(a)


# --- cables -------------------------------------------------------------------


def cord(k):
    """Coiled mains cord behind the drawer: straight out of its rear, down and up again as a coil, to the top of the post (C6)."""
    y, rx = lay.DRAWER[3] + 24, lay.RX

    def at(u, z, dy=0):
        return (rx - u, y + dy, z)

    lead = [at(-7, 853, -26), at(-5, 852, -8), at(24, 853, 3), at(52, 886, 5), at(62, 960, 4), at(72, 1024, 2)]
    cable(k.at(), lead, 4.6, "cord", 8, 4)
    mid = smooth(
        [
            at(72, 1024),
            at(84, 1000),
            at(78, 940),
            at(84, 872),
            at(112, 828),
            at(150, 822),
            at(180, 858),
            at(190, 930),
            at(196, 1040),
            at(200, 1140),
            at(203, 1250),
            at(212, 1330),
        ],
        24,
    )
    run, pts = 0.0, []
    for a, b in zip(mid, mid[1:], strict=False):
        d = b - a
        steps = max(1, round(d.length / 2.4))
        t = d.normalized()
        e = geo.Vector((0, 1, 0))
        o = t.cross(e).normalized()
        for i in range(steps):
            q = (run + d.length * i / steps) / 32.0 * math.tau
            pts.append(a + d * i / steps + (e * math.cos(q) + o * math.sin(q)) * 15.5)
        run += d.length
    k.at().wire(pts, 4.6, "cord", 6)
    cable(k.at(), [pts[-1], at(216, 1360), at(214, 1410), at(228, 1440, 2)], 4.6, "cord", 8, 4)


# --- frame --------------------------------------------------------------------


def panels317(k):
    """Two H317-E panels along the right side, connectors inwards: 16 plugs with 25 pins each (K6)."""
    y0, y1 = lay.PANEL_Y
    x = lay.PANEL_X
    p = (y1 - y0) / 16
    for z0, z1 in lay.PANELS:
        bar(k, x, x + 1.6, y0, y1, z0, z1, "boardgrey")
        facing(k, "l", y0, y1, z0, z1, x - 0.05, "h317")
        for i in range(16):
            y, z = y0 + p * (i + 0.5), z1 - 34
            bar(k, x - 3, x, y - 6.3, y + 6.3, z - 26.5, z + 26.5, "goldrail")
            bar(k, x - 8, x - 3, y - 4.2, y + 4.2, z - 19, z + 19, "goldrail")
            facing(k, "l", y - 3.7, y + 3.7, z - 18.4, z + 18.4, x - 8.05, "pins25")
            for s in (-23.5, 23.5):
                k.at(x - 3, y, z + s).tube([(2.4, 0), (2.4, -5)], "brass", "x", 6)
        for y in (y0 + 130, y0 + 330):
            bar(k, x - 9, x, y - 29, y + 29, z0 + 26, z0 + 36, "plugblue")


def rack_bits(k):
    """What stays on the frame: strips, clamp bar, slides, cable clips, the supply's hinge rod, the switch panel's back."""
    f, b, rx = lay.FACE, ks10_case.RACK_BACK, lay.RX
    # perforated strips in front of the foot rail, dark lip under the header, black upright at the right
    for x0, x1, y, z0, z1 in ((rx - 230, rx + 332, f - 12, 124, 146), (rx - 214, rx + 330, f - 20, 85, 123)):
        bar(k, x0, x1, y, y + 1.2, z0, z1, "cage")
        n = 6
        for i in range(n):
            a, c = x0 + (x1 - x0) * i / n, x0 + (x1 - x0) * (i + 1) / n
            facing(k, "f", a, c, z0, z1, y - 0.05, "mesh")
    bar(k, rx - 232, rx + 337, f - 28, f - 4, 1306, 1325, "cage")
    bar(k, rx + 358, rx + 382, f - 20, f - 6, 85, 271, "cage")
    for z in (238, 205):
        k.at(rx + 368, f - 20, z).tube([(4.4, 0), (4.4, -0.2)], "dkhole", "y", 10)
    for x in (rx - 104, rx + 9, rx + 107, rx + 220):  # four large holes of the middle rail
        k.at(x, f - 2, 776).tube([(5.2, 0), (5.2, -0.2)], "dkhole", "y", 14)
    # clamp bar under the console plate with its wing nuts
    y, z = lay.CLAMP
    bar(k, rx - 241, rx + 241, y - 12, y + 12, z, z + 3, "cage")
    bar(k, rx - 241, rx + 241, y - 9, y + 9, z + 3.4, z + 8, "cagelit")
    for x in (-222, -190, 110, 196, 226):
        k.at(rx + x, y, z + 8).tube([(3, 0), (3, 12)], "tin", "z", 8)
        for s in (-1, 1):
            k.at().wire([(rx + x + s * 3, y, z + 13), (rx + x + s * 11, y, z + 21)], 2.0, "tin", 4)
    # slides: fixed rail on both sides, pale plates with four screws at the rear posts
    for s, a, c in ((-1, rx - 224, rx - 219.8), (1, rx + 219.8, rx + 224)):
        bar(k, a, c, f + 8, b - 2, 872, 918, "zincdark")
        px = rx + (-230 if s < 0 else 230)
        bar(k, px - 14, px + 14, b + 2, b + 4, 847, 921, "alodine")
        for q in (862, 879, 893, 909):
            k.at(px, b + 4, q).tube([(4, 0), (4, 1.6), (2.6, 3)], "tin", "y", 10)
    # cable clips between the rear posts, black cord guards on the inner one
    for z in (997, 760, 377):
        bar(k, rx + 226, rx + 366, b + 2, b + 4, z - 8, z + 8, "cage")
        for q in (rx + 233, rx + 357):
            k.at(q, b + 4, z).tube([(6.4, 0), (6.4, 0.8), (4.2, 0.8), (4.2, 2.8)], "tin", "y", 12)
        bar(k, rx + 262, rx + 338, b + 4, b + 9, z - 5, z + 5, "nylon")
        for q in (rx + 262, rx + 328):
            bar(k, q, q + 10, b + 9, b + 24, z - 5, z + 5, "nylon")
    for z0, z1 in ((1012, 1081), (295, 358)):
        bar(k, rx + 212, rx + 272, b + 2, b + 4, z0, z1, "cage")
        bar(k, rx + 212, rx + 262, b + 22, b + 24, z0 + 8, z1 - 8, "cage")
        bar(k, rx + 260, rx + 262, b + 4, b + 24, z0 + 8, z1 - 8, "cage")
    bar(k, rx + 352, rx + 380, b + 2, b + 4, 1096, 1170, "goldrail")  # plate for the rear door's latch
    # hinge rod of the power supply on two arms from the rear post
    x, y = lay.ROD
    rod(k, 5.6, "z", 278, 655, x, y, "tin", 14)
    for z in (292, 640):
        bar(k, x - 26, x - 6, y - 5, y + 5, z - 14, z - 4, "cage")
        k.at(x, y, z - 14).tube([(9, 0), (9, 10)], "zincdark", "z", 14)
    bar(k, x - 27, x - 25, y - 60, y + 12, 268, 665, "cage")
    # back of the operator's switch panel: a black box with its wiring (K6, C6)
    hx, hy = ks10_case.LEDS[0], ks10_case.CTRL
    bar(k, hx - 36, hx + 142, hy + 9, hy + 46, 1346, 1456, "black")
    for i, c in enumerate(("wred", "wwhite", "wred", "wwhite", "wwhite", "wblack")):
        x = hx - 8 + 26 * i
        cable(
            k.at(),
            [(x, hy + 46, 1428), (x + 6, hy + 62, 1410), (x + 22 - 5 * i, hy + 66, 1386), (x + 8, hy + 46, 1370)],
            1.3,
            c,
            4,
            4,
        )
    # ground wire for the front door, taken off its stud and hanging (C2)
    pts = [
        (rx - 236, f + 4, 470),
        (rx - 234, f - 6, 420),
        (rx - 214, f - 10, 380),
        (rx - 182, f - 12, 352),
        (rx - 170, f - 12, 306),
    ]
    line = smooth(pts, 8)
    for i, (p, q) in enumerate(zip(line, line[1:], strict=False)):  # green with a yellow stripe
        k.at().wire([p, q], 2.4, "wyellow" if i % 3 == 0 else "ground", 7)
    k.at(rx - 169, f - 12, 297).tube([(6.4, -1.2), (6.4, 1.2)], "tin", "y", 12)
    # black mains lead tied along the top of the power control
    z = ks10_rear.CTL_Z + 72
    cable(
        k.at(),
        [
            (rx + 90, b - 20, z + 1),
            (rx + 40, b - 14, z + 6),
            (rx - 60, b - 14, z + 3),
            (rx - 170, b - 16, z + 3),
            (rx - 224, b - 24, z - 2),
        ],
        6,
        "cord",
        8,
        4,
    )


def grey_lines(k):
    """The thick grey round cables at the rear (C6): one from the lower clip down across the backplane and the front of the
    power control to the foot of the right-hand post, two more that hang in a loop in the narrow bay. Their ends lie on the floor pan: where they go is not seen."""
    b, rx, z = ks10_case.RACK_BACK, lay.RX, ks10_rear.CTL_Z
    y = ks10_rear.CTL_Y + 10
    long = [(344, 496, -128), (346, 506, 60), (346, 526, 215), (346, b - 130, 250), (318, b - 70, 226), (275, b - 34, 194), (238, b - 14, 178), (205, b - 2, 158), (154, b + 22, 97), (93, y - 6, 24),
            (39, y, -36), (-34, y, -79), (-100, y - 1, -101), (-160, y - 16, -106), (-190, y - 60, -104)]  # fmt: skip
    cable(k.at(), [(rx + u, q, z + v) for u, q, v in long], 8.5, "cablegrey", 10, 5)
    for u, r, q, top in ((0, 9.5, b - 44, 150), (24, 7.5, b - 74, 214)):
        loop = [(330 - u * 0.4, 492 + u, -128), (332, 500 + u, 40), (326, q - 110, top + 14), (306 + u, q - 40, top + 6), (292 + u, q + 2, 90), (291 + u, q, 10), (300 + u, q - 8, -44), (322 + u * 0.6, q - 24, -66),
                (340, q - 70, -80), (340, 530, -124), (338, 492, -128)]  # fmt: skip
        cable(k.at(), [(rx + a, c, z + v) for a, c, v in loop], r, "cablegrey", 9, 5)


def gold_rails(m):
    """Yellow zinc like the frame: the rail under the drawer, and the angles that carry the terminal panels."""
    f, b, rx, x, g = lay.FACE, ks10_case.RACK_BACK, lay.RX, lay.PANEL_X, m["gold"]
    out = [sh.box("rail", rx - 226, rx + 226, f + 26, f + 58, 800, 818, g)]
    for z, _ in lay.PANELS:
        out += [
            sh.box("angle", x - 26, x - 24, f + 36, b - 36, z - 22, z + 6, g),
            sh.box("angle", x - 26, x + 8, f + 36, b - 36, z - 24, z - 22, g),
        ]
    return ks10_case.chromate(out)


def slides(k):
    """Middle members of the drawer's slides."""
    f, rx = lay.FACE, lay.RX
    for a, c in ((rx - 219.4, rx - 216.6), (rx + 216.6, rx + 219.4)):
        bar(k, a, c, f + 14, f + 560, 878, 912, "zinc")
        for y in (f + 40, f + 200, f + 360, f + 520):
            k.at(a - 0.1, y, 895).tube([(4, 0), (4, c - a + 0.2)], "zincdark", "x", 10)


# --- drawer front, power supply, covers ---------------------------------------


def drawer_front(m):
    """Cast black frame: three windows, scalloped right ear, a tongue at the left, eight screws, ribbed strips above and below."""
    x0, x1, y0, y1, z0, z1 = lay.FRAME
    c, rx = m["char"], lay.RX
    a, b = rx - 212, rx + 186
    ob = sh.box("bezel", a, b, y0, lay.DRAWER[2], z0, z1, c, 2, 2)
    lo, hi = lay.WINDOW_Z
    geo.cut(
        ob,
        [
            geo.prism("c", geo.rrect(q - p, hi - lo, 9, 4, rx + (p + q) / 2, (lo + hi) / 2), "y", y0 - 5, y1 + 12, None)
            for p, q in lay.WINDOWS
        ],
    )
    left = [(a, z0), (a, z1), (x0, z1), (x0, 990), (x0 + 4, 990), (x0 + 4, 925), (x0, 925), (x0, z0)]
    right = [(b, z0), (b, z1), (b + 26, z1)]
    for z in (1052, 985, 925, 862):  # four hooks over the post's edge
        right += [(b + 26, z + 14), (x1, z + 11), (x1, z - 9), (b + 32, z - 13), (b + 28, z - 18), (b + 28, z - 26)]
    right += [(b + 26, z0)]
    out = [ob, geo.prism("ear", left, "y", y0 + 2, y1, c), geo.prism("ear", right, "y", y0 + 2, y1, c)]
    for x in (a - 9, b + 11):
        out += [sh.rod("screw", 3.4, y0 + 0.6, y0 + 2, x, z, m["steel"], 10, 0.4) for z in (850, 921, 992, 1064)]
    out.append(sh.rod("screw", 3.6, y0 - 2.6, y0, rx - 11, z1 - 14, m["steel"], 10, 0.5))
    return out


def drawer_mesh(k):
    x0, x1, y0, _, z0, z1 = lay.FRAME
    a, b = lay.RX - 206, lay.RX + 180
    for za, zb in ((z0 + 5, z0 + 25), (z1 - 22, z1 - 4)):
        for i in range(4):
            facing(k, "f", a + (b - a) * i / 4, a + (b - a) * (i + 1) / 4, za, zb, y0 - 0.1, "mesh")


def supply(k):
    x0, x1, y0, y1, z0, z1 = lay.PSU
    bar(k, x0, x1, y0, y1, z0, z1, "galv")
    # the broad side faces the middle of the cabinet, label upside down as on the real one
    u0, v0, u1, v1 = k.rects["psu_side"][0]
    x = x1 + 0.1
    k.at().quad([(x, y0, z0), (x, y1, z0), (x, y1, z1), (x, y0, z1)], (u1, v1, u0, v0))
    facing(k, "b", x0, x1, z0, z1, y1 + 0.1, "psu_end")
    bar(k, x0 - 5, x0, y0 + 6, y1 + 4, z0 - 4, z1 + 6, "cage")
    rx, ry = lay.ROD
    for z in (z0 + 4, z1 - 22):  # arms to the hinge rod
        bar(k, rx - 7, x0, ry - 7, ry + 7, z, z + 5, "cage")
        k.at(rx, ry, z - 3).tube([(9.5, 0), (9.5, 11)], "cage", "z", 14)
        bar(k, x0 - 14, x0 - 5, y1 - 30, ry + 7, z, z + 5, "cage")
    # terminals on top: screws at the front half, a black strip near the rear
    bar(k, x0 + 16, x1 - 14, y1 - 40, y1 - 16, z1, z1 + 14, "black")
    for i in range(7):
        q = x0 + 26 + i * 13.2
        bar(k, q - 0.7 + 6.6, q + 0.7 + 6.6, y1 - 38, y1 - 18, z1 + 14, z1 + 18, "black", False)
        k.at(q, y1 - 28, z1 + 14).tube([(4, 0), (4, 1.6)], "tin", "z", 8)
    for i, c in enumerate(("wyellow", "wyellow", "wpink", "wpink", "wyellow")):
        q = (x0 + 24 + 20 * i, y0 + 60 + 14 * (i % 2))
        k.at(*q, z1).tube([(5, 0), (5, 7), (3, 7), (3, 13)], "tin", "z", 10)
        cable(
            k.at(),
            [(q[0], q[1], z1 + 9), (q[0] - 8, q[1] + 24, z1 + 13), (x0 + 12, y1 - 74 + 4 * i, z1 + 12)],
            2.3,
            c,
            5,
            3,
        )
    for q in ((x0 + 14, y0 + 14), (x1 - 14, y0 + 14), (x1 - 14, y1 - 60), (x0 + 14, y1 - 60)):
        rod(k, 3.4, "z", z1, z1 + 26, *q, "nylon", 8)


def shield(m):
    x0, x1, y0, y1, _, z1 = lay.PSU
    return [sh.box("shield", x0 - 2, x1 + 8, y0 + 2, y1 - 4, z1 + 26, z1 + 28.5, m["smoke"])]


def cover(m):
    """Black sheet over the main backplane, its edges turned forward (K5)."""
    x0, x1 = lay.CAGE
    y, z0, z1, c = lay.CAGE_BACK + 6, lay.CARD_Z[0], 672, m["char"]
    out = [sh.box("cover", x0 + 3, x1 - 3, y, y + 1.6, z0, z1, c, 0.5, 1)]
    out += [sh.box("lip", *q, y - 5, y, z0, z1, c) for q in ((x0 + 3, x0 + 4.6), (x1 - 4.6, x1 - 3))]
    out += [
        sh.rod("screw", 3.6, y + 1.6, y + 3.6, x, z, m["steel"], 10, 0.6)
        for x in (x0 + 16, x1 - 16)
        for z in (z0 + 14, z1 - 14)
    ]
    return out


def under(m):
    """Sheet that covers the drawer's backplanes from below."""
    x0, x1, y0, _, z0, _ = lay.DRAWER
    c = m["char"]
    y1 = lay.BAY_Y + 6 * lay.ROW
    out = [sh.box("under", x0 + 2, x1 - 2, y0 + 20, y1, z0 + 2, z0 + 3.6, c, 0.5, 1)]
    out += [
        geo.cylinder("screw", 3.4, z0 + 0.4, z0 + 2, "z", m["steel"], (x, y), 10, 0.4)
        for x in (x0 + 14, x1 - 14)
        for y in (y0 + 36, y1 - 16)
    ]
    return out


# --- everything ---------------------------------------------------------------


def open_kit(a, arts):
    m = ks10_case.materials(a, arts)
    uv, rects = arts["in_uv"], arts["in"]
    m["bits"] = pl.material("bits", "#ffffff", 0.72, tex=f"{a}/ks10_inside.png")
    m["boards"] = pl.material("boards", "#ffffff", 0.6, tex=f"{a}/ks10_boards.png")
    m["smoke"] = pl.material("smoke", "#8f8778", 0.12)
    q = m["smoke"].node_tree.nodes["Principled BSDF"]
    q.inputs["Alpha"].default_value, m["smoke"].blend_method = 0.32, "BLEND"

    def plain(parts):
        cbm.swatch(parts, arts["flat"], m["plain"])
        return parts

    def kit(name, *draw):
        return [kc.kit_part(name, uv, rects, m["bits"], *draw)]

    def boards(name, draw):
        return [kc.kit_part(name, arts["board_uv"], arts["board"], m["boards"], draw)]

    def one(n):
        return boards(f"card{n}", lambda k: kc.full_board(k, n, True))

    # the dark sheets that close the empty cabinet off (fill_...) stay out
    base = [*(o for o in ks10_case.cap(m) if not o.name.startswith("fill")), *ks10_case.header(m, arts), *ks10_case.frame(m, arts), *gold_rails(m), *ks10_case.feet(m, False),
            *ks10_rear.transition(m, arts), *ks10_rear.control(m, arts)]  # fmt: skip
    P, move, hinge = op.Part, op.move, op.hinge
    n1, n2, n3 = lay.PULLED
    rod_at = (*lay.ROD, 500)
    parts = [
        P("base", "Cabinet frame", plain(base), ao=(1536, 1536),
          note="Steel rack with a yellow zinc finish. The orange header with the operator's switches stays on it."),
        # thin things would be smaller than a dot of the shade maps and come out black: they are parts without one
        P("rack_fittings", "Terminal panels, clamps and slides", kit("rack", rack_bits, grey_lines, panels317, rib.bay_cables), parent="base",
          note="The two gold-edged H317-E panels take 32 terminal lines."),
        P("panel_frontdoor", "Front door", plain(ks10_case.front_door(m)), [hinge(1, (*ks10_case.PIN, 700), (0, 0, 1), -90)], ao=(1024, 1024),
          note="A quarter turn with a hexagon key opens it. The foam frame leads air from the slots to the card cage."),
        P("panel_backdoor", "Rear door", plain(ks10_case.back_door(m, arts)), [hinge(2, (-ks10_case.KNUCKLE[0], ks10_case.D - ks10_case.KNUCKLE[1], 790), (0, 0, 1), 110)], ao=(1024, 1024), note="Sixteen rows of slots let the air through."),
        P("panel_left", "Left end panel", [ks10_case.end_panel(m, -1)], [move(3, (-620, 0, 0))], ao=(512, 512), note="Closes the side of the cabinet."),
        P("panel_right", "Right end panel", [ks10_case.end_panel(m, 1)], [move(3, (620, 0, 0))], ao=(512, 512),
          note="It comes off when an expansion cabinet is bolted on."),
        P("cable_cage", "Unibus and console cables", kit("cage_cables", rib.cage_cables), [move(4, (0, -430, 0), (0, 0.6)), move(4, (610, 0, 0), (0.45, 1))],
          note="Flat cables join the Unibus adapters to the disk controller and the option drawer. The round one is the console line."),
        P("cable_drawer", "Massbus cables", kit("drawer_cables", rib.drawer_cables), [move(4, (-30, 0, 0), (0, 0.1)), move(4, (0, 0, 34), (0.08, 0.2)), move(4, (0, -620, 0), (0.18, 0.65)), move(4, (670, 0, 0), (0.55, 1))],
          note="Three flat cables from the drawer to the connector plate at the top."),
        P("cable_cord", "Drawer power cord and rear cables", kit("cord", cord, rib.rear_cables), [move(4, (0, 330, 0))], note="Coiled, so that the drawer can be pulled out while it runs."),
        P("cardcage", "KS10 card cage", kit("cage", kc.cage, kc.blower), ao=(1024, 1024),
          note="29 slots, numbered from the right. A blower at the bottom sends air up between the boards."),
        P("cage_fittings", "Cage wiring and power distribution", kit("cage_fittings", kc.cage_screws, kc.hooks, kc.blower_lead, kc.distribution, kc.rear_wires), parent="cardcage", note="Wiring round the card cage, and the board that shares out the supply voltages. Size and place of that board are an estimate."),
        P("cards", "Boards in the cage", kit("cards", kc.boards) + boards("extended", kc.extended), parent="cardcage",
          note="From the left: disk controller (RH11), Unibus adapters, console, processor, memory."),
        P("card_console", "Console board M8616", one(n1), [move(5, (0, -345, 0), (0, 0.8))], note="Slot 18. Its own 8080 microprocessor starts and watches the main processor."),
        P("card_cpu", "Processor board M8620", one(n2), [move(5, (0, -310, 0), (0.1, 0.9))], note="Slot 13, one of the four boards of the processor. Ten 40-pin packages, the 2901 bit slices, work side by side."),
        P("card_memory", "Memory board M8629", one(n3), [move(5, (0, -275, 0), (0.2, 1))], note="Slot 4. Memory sits in slots 1 to 8, its controller in slot 9. Eight rows of memory chips cover most of it."),
        P("stabilizers", "Stabilizers", plain([*ks10_case.stabilisers(m), *(sh.box("slide", *sorted((s * 312, s * 328)), 30, 420, 52, 78, m["char"]) for s in (-1, 1))]),
          [move(6, (0, -330, 0), (0, 0.35))], note="They keep the cabinet from tipping when the drawer is out."),
        P("slides", "Drawer slides", kit("slides", slides), [move(6, (0, -lay.OUT / 2, 0), (0.3, 1))], note="They carry the option drawer out of the cabinet. Their middle members are an estimate."),
        P("drawer", "BA11-K option drawer", kit("drawer", kc.sized(kc.drawer_body, True)),
          [move(6, (0, -lay.OUT, 0), (0.3, 1)), hinge(7, (0, lay.PIVOT_Y, lay.PIVOT_Z), (1, 0, 0), -90, (0, 0.62))], ao=(1024, 1024),
          note="Unibus options: terminal lines and the magnetic tape controller. It has a power supply of its own."),
        P("drawer_rear", "Drawer front frame, guides and rear panel", plain(drawer_front(m)) + kit("drawer_rear", kc.sized(kc.drawer_body, False), kc.drawer_guides, kc.drawer_rear, drawer_mesh), parent="drawer", note="The guides hold the option boards on edge; the rear panel closes the drawer behind."),
        P("drawer_boards", "Option boards", kit("options", kc.option_boards) + boards("option_faces", kc.option_faces), parent="drawer", note="They stand on edge, with coloured guides for every other slot."),
        P("panel_drawer", "Drawer bottom cover", plain(under(m)), [move(7, (0, 0, -80), (0.6, 0.72)), move(7, (520, 0, 0), (0.72, 1))], "drawer", note="Closes the drawer from below, over its backplanes."),
        P("psu", "H7130 power supply", kit("psu", supply), [hinge(8, rod_at, (0, 0, 1), 100)],
          note="Made by LH Research and hung upside down on a swing mount, so that the backplane behind it can be reached."),
        P("psu_shield", "Plastic shield", shield(m), parent="psu", note="Keeps fingers off the terminals."),
        P("panel_backplane", "Backplane cover", plain(cover(m)), [move(9, (0, 45, 0), (0, 0.2)), move(9, (500, 0, 0), (0.2, 1))], note="Covers the wiring side of the card cage."),
    ]  # fmt: skip
    x0, x1, _, y1, _, z1 = lay.PSU
    loom = [
        "#be2420",
        "#1b1b1d",
        "#be2420",
        "#1b1b1d",
        "#d2bc28",
        "#be2420",
        "#28784a",
        "#1b1b1d",
        "#be2420",
        "#e6e4dc",
        "#1b1b1d",
        "#be2420",
        "#2a5fae",
        "#be2420",
        "#1b1b1d",
        "#c06a28",
    ]
    cables = [{"wires": loom, "r": 2.3, "a": op.end("cardcage", (lay.CAGE[0] + 16, lay.FACE + 330, 722), (-1, 0.4, 0.2), (0, 2.6, 2.4)),
               "b": op.end("psu", (x0 + 12, y1 - 66, z1 + 12), (-0.7, 0.2, 0.7), (0, 3.4, 0))}]  # fmt: skip
    return {"parts": parts, "steps": STEPS, "replaces": ["cabinet"], "cables": cables, "at": ks10.CAB}
