"""Front of the Xserve (Early 2008): the aluminium bezel with its row of controls, three Apple Drive Modules and the two air intakes.

x and z come from the front view on page 6 of Apple's User's Guide (SCALED); the depths from the photos in Apple's take-apart guides."""

import geo

from machines import g5_ports as gp
from machines.xserve_kit import F, UP, block, disc, lathe, rect, ring, rounded_u, sheet, swatch_uv, thumbscrew, up, well

EAR, OPEN = 241.3, 220.7  # half width over the ears, and of the opening for the drives
TOP = 44.2  # upper edge of the bezel
MODULES = ((-218.8, -111.0), (-53.94, 53.9), (111.0, 218.8))
INTAKES = (-82.38, 82.35)
THICK = 8.0
ROWS = (up(36.42), up(31.0))
CPU_X = tuple(-123.65 + 3.977 * i for i in range(8))
SLOT_X = tuple(-91.83 + 3.977 * i for i in range(21)) + tuple(12.27 + 3.977 * i for i in range(18))
BUTTON_Z = up(33.73)
POWER, LOCK, UID = -204.56, -187.97, -171.38
USB_AT = (-151.22, up(33.75))
SLIT = (92.01, 218.7, up(35.21), up(38.73))
SLIDE = 150.0  # how far a drive module comes out


def outline(i):
    a, o = EAR, OPEN
    return rounded_u(i, [(-a, UP, 6.2, 1, 1, False), (-o, UP, 1.0, -1, 1, False), (-o, up(26.18), 2.6, 1, -1, True), (o, up(26.18), 2.6, -1, -1, True),
                         (o, UP, 1.0, 1, 1, False), (a, UP, 6.2, -1, 1, False), (a, TOP, 6.2, -1, -1, False), (-a, TOP, 6.2, 1, -1, False)])  # fmt: skip


def lens(m, arts, name, x, z, r=0.86, colour="lens", y=F + 0.45):
    ob = lathe(name, [(r, y + 1.2), (r, y + 0.1), (r * 0.6, y)], m["sheet"], x, z, 10)
    return swatch_uv(ob, m, arts, colour)


def mark(m, arts, name, h, x, z, y=F - 0.05, mat="decal"):
    rect_, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, (x, y, z), (1, 0, 0), (0, 0, 1), m[mat], rect_)


def bezel(m, arts):
    r = 0.76
    holes = [disc(x, z, r, 10) for x in CPU_X for z in ROWS]
    holes += [disc(-131.6, z, r, 10) for z in ROWS]
    holes += [disc(x, up(33.72), r, 10) for x in (-198.47, -181.9, -165.3)]
    holes += [geo.rrect(1.31, 7.04, 0.65, 3, x, up(33.71)) for x in SLOT_X]
    holes += [disc(x, BUTTON_Z, 4.45, 28) for x in (POWER, LOCK, UID)]
    holes.append(geo.rrect(13.3, 5.7, 0.6, 2, *USB_AT))
    a, b, c, d = SLIT
    holes.append(geo.rrect(b - a, d - c, 1.75, 5, (a + b) / 2, (c + d) / 2))
    out = [sheet("bezel_face", outline(0.8), holes, F, F + 2.2, m["alu"], rim=False)]
    edge = [
        ring(outline(i), y)
        for i, y in (
            (0.8, F),
            (0.5, F + 0.06),
            (0.22, F + 0.25),
            (0.05, F + 0.55),
            (0.0, F + 0.9),
            (0.0, F + THICK - 0.6),
            (0.5, F + THICK),
        )
    ]
    out.append(geo.loft("bezel_rim", edge, m["alu"], False, False))
    out.append(sheet("bezel_back", outline(0.5), [], F + THICK, F + THICK - 1, m["steel"], rim=False))
    # bright ring in the mouth of the optical drive, its dust curtain behind it
    w, h, x, z = b - a, d - c, (a + b) / 2, (c + d) / 2
    lp = [
        ring(geo.rrect(w - 2 * i, h - 2 * i, 1.75 - i, 5, x, z), y)
        for i, y in ((0.02, F + 0.5), (0.02, F - 0.12), (0.8, F - 0.12), (0.8, F + 2.4))
    ]
    out.append(geo.loft("slot_ring", lp, m["steel"], False, False))
    out.append(
        geo.decal(
            "slot_curtain", w - 1.6, h - 1.6, (x, F + 2.3, z), (1, 0, 0), (0, 0, 1), m["print"], arts["curtain"][0]
        )
    )
    # behind the vents and the lamps all is dark
    out.append(block("fill_vents", -138, 90, F + 5.2, F + 5.8, 32.6, 40.9, m["black"]))
    out.append(block("fill_buttons", -210, -140, F + 5.2, F + 5.8, 32.6, 41.6, m["black"]))
    return out


def buttons(m, arts):
    out = []
    for name, x in (("button_power", POWER), ("lock_core", LOCK), ("button_uid", UID)):
        q = [(4.32, F + 2.4), (4.32, F + 0.15), (4.12, F - 0.05), (3.6, F - 0.08)]
        ob = lathe(name, q, m["steel"], x, BUTTON_Z, 28)
        out.append(ob)
    for name, x, h in (("power", POWER, 5.0), ("alert", UID, 5.2)):
        out.append(mark(m, arts, name, h, x, BUTTON_Z + (0.35 if name == "alert" else 0), F - 0.12))
    out.append(mark(m, arts, "spun", 8.4, LOCK, BUTTON_Z, F - 0.1))
    out += well("lock_hex", disc(LOCK, BUTTON_Z, 1.5, 6), F - 0.12, F - 0.13, m["black"])
    out.append(
        geo.face("lock_hole", [(x, F - 0.13, z) for x, z in disc(LOCK, BUTTON_Z, 1.46, 6)], (0, -1, 0), m["black"])
    )
    out.append(
        geo.face("lock_dot", [(x, F - 0.13, z) for x, z in disc(LOCK - 3.2, BUTTON_Z, 0.36, 8)], (0, -1, 0), m["black"])
    )
    return out


def prints(m, arts):
    out = [mark(m, arts, "arc", 6.6, LOCK, BUTTON_Z - 2.9)]
    out.append(mark(m, arts, "unlocked", 2.4, -194.05, up(36.15)))
    out.append(mark(m, arts, "locked", 2.0, -181.9, up(35.99)))
    out.append(mark(m, arts, "greydot", 1.55, -194.05, up(33.72)))
    out.append(mark(m, arts, "usb_grey", 4.75, -141.36, up(33.71)))
    out.append(mark(m, arts, "ethernet_grey", 4.0, -131.6, up(33.75)))
    out.append(mark(m, arts, "apple_inlay", 11.9, -0.36, up(33.75)))
    return out


def usb(m):
    made, _ = gp.usb_a(m)
    x, z = USB_AT
    return [geo.move(o, (x, F + 0.5, z), (0, 0, 180)) for o in made]


def intake(m, x):
    """Frame of an air intake with its tapering funnel."""
    k, z0, z1 = m["alu"], UP + 0.01, up(24.14)
    cz = (z0 + z1) / 2
    w, h = 52.28, z1 - z0

    def lp(i, r, y):
        return ring(geo.rrect(w - 2 * i, h - 2 * i, r, 3, x, cz), y)

    out = [
        geo.loft(
            "intake_frame",
            [
                lp(0, 1.2, F + 30),
                lp(0, 1.2, F + 0.9),
                lp(0.35, 1.0, F + 0.3),
                lp(1.45, 0.7, F + 0.3),
                lp(1.75, 0.5, F + 0.7),
            ],
            k,
            False,
            False,
        )
    ]
    cone = geo.loft("intake_funnel", [lp(1.75, 0.5, F + 0.7), lp(4.0, 0.5, F + 34)], m["funnel"], False, False)
    out.append(cone)
    out.append(geo.box("intake_floor", (w - 7, 0.6, h - 7), (x, F + 34, z0 + 3.5), m["black"], 0))
    return out


def module(m, arts, i):
    """Apple Drive Module: aluminium handle on two arms, dark grey carrier with its two rows of slots, and the 3.5 inch drive.
    The handle stands popped out from the carrier; shut, that lies behind the front plate where nobody sees it."""
    x0, x1 = MODULES[i]
    x, w = (x0 + x1) / 2, x1 - x0
    z0, z1 = UP + 0.02, up(24.13)
    cz, h, y = (z0 + z1) / 2, z1 - z0, F + 0.3
    g = m["plastic"]

    def lp(q, r, yy):
        return ring(geo.rrect(w - 2 * q, h - 2 * q, r, 3, x, cz), yy)

    face = [lp(0, 1.4, y + 4.0), lp(0, 1.4, y + 0.7), lp(0.2, 1.2, y + 0.2), lp(0.7, 0.8, y)]
    out = [geo.loft("module_plate", face, m["alu"], False, True)]
    back = geo.loft("module_inner", [lp(0, 1.4, y + 4.0), lp(0.8, 0.8, y + 4.0), lp(0.8, 0.8, y + 3.4)], g, False, True)
    out.append(back)
    for s in (-1, 1):  # arms of the handle
        out.append(
            block(
                "module_arm", x + s * (w / 2 - 6.9), x + s * (w / 2 - 2.2), y + 3.8, y + 50, z0 + 2.2, z1 - 2.4, g, 0.6
            )
        )
    out.append(block("module_sill", x - w / 2 + 2.4, x + w / 2 - 2.4, y + 3.8, y + 50, z0 + 1.2, z0 + 2.6, g))
    # carrier: rounded shoulders, open to the front, the grille 14 mm inside
    q = [lp(0.9, 2.4, y + 78), lp(0.9, 2.4, y + 34), lp(1.5, 2.0, y + 33.2), lp(2.6, 1.4, y + 33.2)]
    out.append(geo.loft("module_shroud", q, g, False, False))
    out += well("module_mouth", geo.rrect(w - 5.2, h - 5.2, 1.4, 3, x, cz), y + 33.2, y + 47.0, g)
    slots = [geo.rrect(1.9, 5.6, 0.9, 1, x - 34 + 4.0 * k, cz + s * 3.9) for k in range(18) for s in (-1, 1)]
    out.append(sheet("module_grille", geo.rrect(w - 5.2, h - 5.2, 1.4, 3, x, cz), slots, y + 46.8, y + 48.0, g))
    out.append(block("module_dark", x - 44, x + 44, y + 50, y + 50.5, z0 + 3, z1 - 3, m["black"]))
    # the drive itself: 101.6 x 147 mm, a cover with the round relief over its platters
    dy, d0, d1 = y + 77, z0 + 2.0, z1 - 1.6
    out.append(block("module_drive", x - 50.8, x + 50.8, dy, dy + 147, d0, d1 - 3.4, m["zinc"], 0.8))
    out.append(block("module_top", x - 49.4, x + 49.4, dy + 0.5, dy + 146, d1 - 3.5, d1 - 1.2, m["disk"], 0.6))
    for r, zz in ((46.5, d1 - 0.5), (41.0, d1 - 0.1)):
        ob = geo.loft(
            "module_disc",
            [
                geo.xy(disc(x, dy + 52, r, 40), d1 - 1.3),
                geo.xy(disc(x, dy + 52, r, 40), zz - 0.3),
                geo.xy(disc(x, dy + 52, r - 0.6, 40), zz),
            ],
            m["disk"],
            False,
            True,
        )
        out.append(ob)
    out.append(
        geo.decal(
            "module_label", 62, 34, (x - 4, dy + 118, d1 - 1.15), (1, 0, 0), (0, 1, 0), m["print"], arts["hddlabel"][0]
        )
    )
    if i == 0:
        out.append(mark(m, arts, "warning", 9.9, x0 + 38.8, cz + 2.8, y - 0.05))
    lamps = [
        lens(m, arts, f"lens_{n}", x0 + 5.45, up(zz), 0.76, "lens", y - 0.12)
        for n, zz in (("ready", 17.84), ("hd", 6.29))
    ]
    # The lamps stay in the chassis when the module comes out (the hall moves no lamp): the arm, the closed carrier and the drive cover
    # them all the way, and the plate shows its two dark holes.
    for zz in (17.84, 6.29):
        out.append(
            geo.face(
                "module_hole", [(a, y - 0.02, b) for a, b in disc(x0 + 5.45, up(zz), 0.8, 12)], (0, -1, 0), m["black"]
            )
        )
    return out, lamps


def bays(m):
    """Dark lined shafts of the three drives, as deep as a module is long."""
    out = []
    for x0, x1 in MODULES:
        p = rect(max(x0 - 1.2, -219.45), min(x1 + 1.2, 219.45), 1.4, up(26.0))
        out += well("bay_wall", p, F + 1.2, F + 232, m["dark"], m["black"])
    for a, b in ((-110.9, -108.6), (-56.1, -54.1), (54.1, 56.1), (108.6, 110.9)):
        out.append(
            geo.face(
                "bay_gap",
                [(a, F + 8.2, 1.6), (b, F + 8.2, 1.6), (b, F + 8.2, 28.6), (a, F + 8.2, 28.6)],
                (0, -1, 0),
                m["black"],
            )
        )
    return out


def front(m, arts):
    """(fixed parts, [(parts, lamps) of each drive module], {name: lens})"""
    body = bezel(m, arts) + buttons(m, arts) + prints(m, arts) + usb(m) + bays(m)
    for x in INTAKES:
        body += intake(m, x)
    for s in (-1, 1):
        body += thumbscrew(m, arts, s * 233.15, up(19.2), F, -1, "front_screw")
    lamps = {}
    for row, z in zip("ab", ROWS, strict=True):
        for i, x in enumerate(CPU_X):
            lamps[f"lamp_cpu_{row}_{i}"] = lens(m, arts, f"lens_cpu_{row}{i}", x, z)
    lamps["lamp_link_1"], lamps["lamp_link_0"] = (lens(m, arts, "lens_link", -131.6, z) for z in ROWS)
    for name, x in (("power", -198.47), ("lock", -181.9), ("uid_0", -165.3)):
        lamps["lamp_" + name] = lens(m, arts, "lens_" + name, x, up(33.72))
    return body, [module(m, arts, i) for i in range(3)], lamps
