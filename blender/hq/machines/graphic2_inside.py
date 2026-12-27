"""Inside the GRAPHIC-2 console, after the display bay of DEC's Type 340 (manual H-340, figures 1-1 and 4-1 to 4-3). The bench of modules,
the plenum door, the supply 728 and the fan are of the same make as those in the PDP-7, so their drawings are used again."""

import math

import geo
from machines import graphic2_desk as desk
from machines import graphic2_layout as lay
from machines import pdp7_inside as inn
from machines import pdp7_inside_art as sheet
from machines import pdp7_inside_layout as rack
from machines import pdp7_inside_units as units
from machines.pdp7_front import slab

SHIFT = lay.BAY  # from the left bay of the PDP-7 to this one
SIZE = (1536, 1536)
HANDLES = ("hblue", "hred", "hwhite")


def artwork(a):
    import inside_art as ia

    row = rack.row
    some = row("B201*32")
    pics = [
        ("wires_a", sheet.wiring(4, (some, some), 2.2)),
        ("wires_m", sheet.wiring(5, (some, some), 2.2)),  # the PDP-7's name for the wiring of its upper panels
        *((f"parts_{i}", sheet.board(rack.SINGLE, 700 + i, "parts", 3, ((1.0, 61.0),), dim=0.75)) for i in range(3)),
        ("solder_0", sheet.board(rack.SINGLE, 710, "solder", 3, ((1.0, 61.0),), dim=0.75)),
        ("sockets", sheet.sockets()),
        ("grille", sheet.mesh(430, 104, 2, (30, 30, 31), (74, 76, 76), 3.0)),
    ]
    uv, rects = ia.pack(
        pics, f"{a}/graphic2_inside.png", SIZE, sheet.PLAIN | {n: c for n, (c, _, _) in sheet.METALS.items()}
    )
    return {"uv": uv, "rects": rects}


# --- racks and supplies, one bits.Kit mesh each, in the frame of pdp7_inside_layout.py ------------------------------------------


def logic(k):
    """Rack R: two rows of modules. Which types stood in it is not known: the colours of the handles are an ESTIMATE."""
    inn.panels(k, (0,))
    for n in range(1, 33):
        for low in (0, 1):
            if (n * 5 + low * 3) % 9 == 4:
                continue
            x, z, y = rack.slot(n), rack.row_z(0, low), rack.BOARD_Y
            k.bar(
                x - 0.8,
                x + 0.8,
                y,
                y + rack.LONG,
                z - 31,
                z + 31,
                "edge",
                "lrtu",
                {"l": f"parts_{(n + low) % 3}", "r": "solder_0"},
            )
            inn.handle(k, x, z, "", colour=HANDLES[(n // 6 + low) % 3])


def amplifier(k):
    """Rack S: the deflection amplifiers, power transistors on finned plates behind a row of modules (ESTIMATE)."""
    inn.panels(k, (1,))
    z1 = rack.panel_top(1)
    for n in range(1, 33, 2):
        x, z, y = rack.slot(n), rack.row_z(1, 1), rack.BOARD_Y
        k.bar(
            x - 0.8, x + 0.8, y, y + rack.LONG, z - 31, z + 31, "edge", "lrtu", {"l": f"parts_{n % 3}", "r": "solder_0"}
        )
        inn.handle(k, x, z, "", colour="hwhite")
    for i in range(4):
        x0 = rack.MX + 6 + i * 100
        k.bar(x0, x0 + 88, 90, 94, z1 - 62, z1 - 5, "aludark")
        for f in range(12):
            k.bar(x0 + 2 + f * 7.4, x0 + 3.6 + f * 7.4, 66, 90, z1 - 62, z1 - 5, "aludark", "lrtu")
        for q in (24, 64):
            k.round((x0 + q, 94, z1 - 34), "y", [(19, 0), (19, 1.6), (11, 1.7), (11, 7), (9, 9)], "tin", 14)


def blanks(k):
    for a, b in ((rack.TOP + 1, 1744.0), (lay.STRIP1 + 3, rack.panel_top(2) - 1)):
        k.bar(rack.RX0, rack.RX1, 22, 25, a, b, "alu")


def low_supply(k):
    """Supply 770: chassis with its front panel (ESTIMATE of what stands on it)."""
    z0, z1 = 340.0, 473.0
    k.bar(rack.RX0, rack.RX1, 22, 25, z0, z1, "alu")
    x0, x1 = rack.RX0 + 20, rack.RX1 - 20
    k.bar(x0, x1, 25, 290, z0 + 6, z0 + 40, "chromate")
    k.bar(x0 + 14, x0 + 104, 60, 150, z0 + 40, z0 + 122, "trafo")
    k.bar(x0 + 28, x0 + 90, 48, 162, z0 + 52, z0 + 110, "bake")
    for i in range(3):
        for j in range(2):
            k.round((x0 + 160 + i * 84, 90 + j * 90, z0 + 40), "z", [(34, 0), (34, 70), (31, 72), (31, 74)], "alu", 20)
    for i in range(10):
        k.bar(x0 + 24 + i * 34, x0 + 44 + i * 34, 290, 294, z0 + 14, z0 + 30, "bake", "blrtu")


def high_supply(k):
    """The high voltage supply: a closed box with holes for the air (ESTIMATE)."""
    z0, z1 = 160.0, 330.0
    k.bar(rack.RX0, rack.RX1, 22, 25, z0, z1, "alu")
    x0, x1 = rack.RX0 + 34, rack.RX1 - 34
    k.bar(x0, x1, 25, 330, z0 + 8, z1 - 8, "aludark")
    k.quad(
        [(x1 - 20, 330.4, z0 + 30), (x0 + 20, 330.4, z0 + 30), (x0 + 20, 330.4, z1 - 60), (x1 - 20, 330.4, z1 - 60)],
        "grille",
    )
    k.round((x1 - 60, 330, z1 - 32), "y", [(15, 0), (15, 6), (9, 8), (9, 30), (7, 32)], "bake", 18)


def mounting(k):
    """Component mounting plate, figure 4-1: jacks of the focus and deflection coils, focus transistor, four damping resistors, two diodes."""
    x0, x1, y, z0, z1 = rack.RX1 - 178, rack.RX1, 250.0, 940.0, 1125.0
    k.bar(x0, x1, y - 2, y, z0, z1, "alu")
    k.bar(x1 - 2, x1, 62, y - 2, z0, z1, "alu", "lrtu")

    def on(
        u, v, prof, col, n=14
    ):  # u, v as in the figure, 0..1 from its upper left corner; the figure looks at the rear
        k.round((x1 - 12 - u * 160, y, z1 - 10 - v * 165), "y", prof, col, n)

    on(0.40, 0.12, [(24, 0), (24, 2), (15, 2.2), (15, 9), (13, 11)], "tin", 20)
    on(0.14, 0.13, [(13, 0), (13, 9), (11, 12), (5, 13), (5, 24)], "bake")
    on(0.23, 0.84, [(29, 0), (29, 8), (24, 13), (9, 15), (7, 34)], "bake", 22)
    for u, v in ((0.66, 0.11), (0.90, 0.11), (0.66, 0.89), (0.90, 0.89), (0.24, 0.50), (0.77, 0.50)):
        on(u, v, [(8, 0), (8, 3), (5, 3.2), (5, 8)], "steel", 6)
    for v in (0.80, 0.96):
        on(0.51, v, [(6, 0), (6, 5), (3, 6)], "bake", 10)
    for u, v in ((0.02, 0.03), (0.97, 0.03), (0.25, 0.33), (0.97, 0.33), (0.25, 0.66), (0.97, 0.66), (0.97, 0.98)):
        on(u, v, [(4, 0), (4, 1), (2.4, 2)], "tin", 8)
    for i, v in enumerate((0.12, 0.42, 0.55, 0.64, 0.72, 0.78)):
        on(0.02, v, [(4, 0), (4, 3), (1.6, 3.2), (1.6, 9)], "tin", 8)


def door(k):
    units.door(k)


def supply(k):
    units.supply_728(k, *rack.REAR["728a"])


# --- the tube and what it carries: geo objects in the frame of the tube plate, y = distance behind its face -----------------------


def ring(r, y, n=40):
    return desk.circle(r, y, n)


def turned(name, prof, mat, n=40, at=(0, 0)):
    """Turned about the axis of the tube, from front to rear."""
    ob = geo.loft(name, [ring(r, y, n) for r, y in prof], mat, False, False)
    return geo.move(ob, (at[0], 0, at[1])) if at != (0, 0) else ob


def washer(name, r0, r1, y0, y1, mat, n=40):
    """Flat ring with a hole."""
    return turned(name, [(r0, y0), (r1, y0), (r1, y1), (r0, y1), (r0, y0)], mat, n)


def bulb(m):
    """16ADP7A: funnel coated dark, clear neck, base. The length is an ESTIMATE."""
    out = [
        turned(
            "funnel",
            [(196, 25), (203, 33), (203, 66), (196, 84), (170, 120), (66, 292), (30, 318), (18.5, 330)],
            m["g2_glass"],
            64,
        )
    ]
    out.append(turned("neck", [(18.5, 330), (18.5, 536)], m["g2_neck"], 28))
    out.append(turned("base", [(18.5, 530), (19.0, 532), (19.0, 548), (0.5, 548)], m["p7_black"], 28))
    n = math.hypot(104, 172)  # on the upper side of the funnel, to be read from the rear
    label = geo.decal("danger", 54, 14, (0, 172.5, 140.0), (-1, 0, 0), (0, -172 / n, 104 / n), m["print"], (0, 0, 1, 1))
    return out, label


def casting(m):
    """Plate behind the tube plate, two arms, and the light octagon that carries coils and shield."""
    face = slab("casting", -218, 218, 7, 17, -218, 218, m["g2_shield"], 1.0, 1)
    geo.cut(face, [geo.cylinder("hole", 206, 0, 30, "y", None, (0, 0), 64)])
    out = [face]
    for s in (-1, 1):
        at = lambda x, y, z, s=s: geo.Vector((s * x, y, z))  # noqa: E731

        def leg(x0, y0, h0, x1, y1, h1, at=at, s=s):
            a = [at(x0, y0, -h0), at(x0 + 9, y0, -h0), at(x0 + 9, y0, h0), at(x0, y0, h0)]
            b = [at(x1, y1, -h1), at(x1 + 9, y1, -h1), at(x1 + 9, y1, h1), at(x1, y1, h1)]
            return geo.hull("arm", a, b, m["g2_shield"]) if s > 0 else geo.hull("arm", a[::-1], b[::-1], m["g2_shield"])

        out += [leg(207, 17, 100, 207, 84, 96), leg(207, 84, 96, 100, 300, 58)]
    q, c = 112.0, 40.0
    octagon = [(-q + c, -q), (q - c, -q), (q, -q + c), (q, q - c), (q - c, q), (-q + c, q), (-q, q - c), (-q, -q + c)]
    back = geo.prism("octagon", octagon, "y", 300, 308, m["g2_cast"], 0.8, 1)
    geo.cut(back, [geo.cylinder("hole", 70, 290, 320, "y", None, (0, 0), 40)])
    out.append(back)
    return out


def coils(m):
    """Deflection coil, main ring, focus coil in its housing with the retaining ring (figure 4-3)."""
    out = [
        washer("yoke", 24, 58, 311, 334, m["p7_black"]),
        washer("main_ring", 24, 96, 334, 343, m["g2_cast"]),
        washer("focus_flange", 24, 74, 350, 356, m["g2_cast"]),
        washer("focus_coil", 24, 58, 356, 410, m["p7_kick"]),
        washer("retaining", 24, 66, 410, 417, m["g2_cast"]),
    ]
    for i in range(3):
        t = math.radians(90 + 120 * i)
        p = lambda r, t=t: (r * math.cos(t), r * math.sin(t))  # noqa: E731
        out.append(geo.cylinder("stud", 2.6, 356, 422, "y", m["p7_steel"], p(62), 8))
        out.append(geo.cylinder("adjust", 5, 340, 353, "y", m["g2_brass"], p(70), 10))
        t = t + math.radians(60)
        out.append(geo.cylinder("bolt", 4.5, 343, 349, "y", m["p7_steel"], (86 * math.cos(t), 86 * math.sin(t)), 6))
    return out


def shield(m):
    """Magnetic shield: a short drum over the coils, open to the front."""
    prof = [(106, 311), (108, 311), (108, 430), (72, 430), (72, 428), (106, 428), (106, 311)]
    out = [turned("shield", prof, m["g2_shield"], 48), washer("shield_face", 72, 104, 430.2, 431.6, m["g2_cast"], 48)]
    for i in range(6):
        t = math.radians(30 + 60 * i)
        out.append(geo.cylinder("bolt", 4.5, 431, 435, "y", m["p7_steel"], (88 * math.cos(t), 88 * math.sin(t)), 6))
    return out


def magnet(m):
    """Centering magnet: two rings on the neck, each with its handle."""
    out = [washer("magnet", 19.5, 31, y, y + 5, m["p7_steel"], 28) for y in (446, 453)]
    for s, y in ((-1, 446), (1, 453)):
        a, b = sorted((s * 29, s * 50))
        out.append(slab("magnet_handle", a, b, y + 1, y + 4, -5, 5, m["g2_brass"], 0.6, 1))
    return out


def socket(m):
    out = [turned("socket", [(0.5, 548.6), (23, 548.6), (23, 566), (15, 572), (0.5, 572)], m["p7_black"], 24)]
    for i, (x, z) in enumerate(((-6, 3), (0, 7), (6, 3), (0, -4))):
        way = [(x, 570, z), (x * 1.2, 584, z), (x * 1.6 + 4, 602, z + 8), (x * 1.4 + 6, 616, z + 26 + i * 3)]
        out.append(geo.tube("lead", way, 1.6, m[("p7_white", "g2_label", "g2_lead", "p7_white")[i]], 6, 4))
    return out
