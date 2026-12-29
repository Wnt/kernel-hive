"""Front of the Xserve G4: aluminium bezel with its row of controls, FireWire 400 in an oval cup, the slot of the CD drive close under the
upper edge, and four Apple Drive Modules side by side.

x and z: SCALED from the front photo in the data sheet. Drive module: from the two photos in Apple's service guide (page 7)."""

from machines import g5_ports as gp
from machines.xserve_front import BUTTON_Z, CPU_X, LOCK, POWER, SLOT_X, UID, buttons, lens, mark
from machines.xserveg4_kit import F, SX, block, disc, fix, geo, lathe, rect, ring, rounded_u, screw_head, sheet, well

EAR, OPEN = 241.3, 220.7
FOOT, TOP, LINTEL = 2.4, 44.0, 28.4  # edges of the bezel, and the upper edge of the opening for the drives
MODULES = ((-218.8, -110.7), (-108.6, -0.9), (0.9, 108.6), (110.7, 218.8))
MZ = (2.9, 26.7)
THICK = 8.0
ROWS = (39.3, 33.7)
LINK_X = -131.3
FIRE = (-151.3, 36.7)
CUP = (17.7, 9.1)
SLIT = (91.4, 218.6, 38.3, 43.1)
SLIDE = 150.0  # how far a drive module comes out
SCREW = (233.8, 21.9)


def outline(i):
    a, o = EAR, OPEN
    return rounded_u(i, [(-a, FOOT, 5.0, 1, 1, False), (-o, FOOT, 1.0, -1, 1, False), (-o, LINTEL, 2.2, 1, -1, True), (o, LINTEL, 2.2, -1, -1, True),
                         (o, FOOT, 1.0, 1, 1, False), (a, FOOT, 5.0, -1, 1, False), (a, TOP, 7.0, -1, -1, False), (-a, TOP, 7.0, 1, -1, False)])  # fmt: skip


def bezel(m, arts):
    r = 0.8
    holes = [disc(x, z, r, 10) for x in (*CPU_X, LINK_X) for z in ROWS]
    holes += [disc(x, BUTTON_Z, r, 10) for x in (-198.47, -181.9, -165.3)]
    holes += [geo.rrect(1.6, 7.1, 0.79, 3, x, BUTTON_Z) for x in SLOT_X]
    holes += [disc(x, BUTTON_Z, 4.45, 28) for x in (POWER, LOCK, UID)]
    holes.append(geo.rrect(*CUP, CUP[1] / 2 - 0.01, 6, *FIRE))
    a, b, c, d = SLIT
    holes.append(geo.rrect(b - a, d - c, 2.3, 5, (a + b) / 2, (c + d) / 2))
    out = [sheet("bezel_face", outline(0.8), holes, F, F + 2.2, m["alu"], rim=False)]
    steps = ((0.8, 0), (0.5, 0.06), (0.22, 0.25), (0.05, 0.55), (0.0, 0.9), (0.0, THICK - 0.6), (0.5, THICK))
    out.append(geo.loft("bezel_rim", [ring(outline(i), F + y) for i, y in steps], m["alu"], False, False))
    out.append(sheet("bezel_back", outline(0.5), [], F + THICK, F + THICK - 1, m["steel"], rim=False))
    w, h, x, z = b - a, d - c, (a + b) / 2, (c + d) / 2
    lp = [
        ring(geo.rrect(w - 2 * i, h - 2 * i, 2.3 - i, 5, x, z), F + y)
        for i, y in ((0.02, 0.5), (0.02, -0.1), (0.35, -0.12), (0.95, 0.7), (0.95, 2.4))
    ]
    out.append(geo.loft("slot_ring", lp, m["steel"], False, False))
    out.append(
        geo.decal(
            "slot_curtain", w - 1.9, h - 1.9, (x, F + 2.3, z), (1, 0, 0), (0, 0, 1), m["print"], arts["curtain"][0]
        )
    )
    out.append(block("fill_vents", -138, 90, F + 5.2, F + 5.8, 32.0, 41.4, m["black"]))
    out.append(block("fill_buttons", -210, -141, F + 7.4, F + 7.9, 31.6, 42.0, m["black"]))
    return out


def firewire(m):
    """Socket in its shallow oval cup, the pointed end to the right."""
    x, z = FIRE
    oval = [
        ring(geo.rrect(CUP[0] - 2 * i, CUP[1] - 2 * i, CUP[1] / 2 - i - 0.01, 6, x, z), F + y)
        for i, y in ((0, 0.4), (0.25, 0.1), (0.9, 1.9))
    ]
    out = [geo.loft("fire_cup", oval, m["cup"], False, False)]
    made, mouth = gp.fw400({**m, "bright": m["slotgrey"], "pale": m["sock"], "tongue_d": m["c_mark"]})
    floor = geo.rrect(CUP[0] - 1.8, CUP[1] - 1.8, 3.6, 6, x, z)
    out.append(sheet("fire_floor", floor, [[(x - u, z + v) for u, v in mouth]], F + 1.85, F + 2.4, m["cup"], rim=False))
    return out + [geo.move(o, (x, F + 1.6, z), (0, 0, 180)) for o in made]


def prints(m, arts):
    out = [mark(m, arts, "arc", 6.6, LOCK, BUTTON_Z - 2.9)]
    for name, h, x, z in (("unlocked", 2.5, -194.0, BUTTON_Z + 2.3), ("locked", 2.4, -181.9, BUTTON_Z + 2.4), ("greydot", 1.6, -194.0, BUTTON_Z),
                          ("firewire_grey", 4.2, -139.2, BUTTON_Z), ("ethernet_grey", 4.0, LINK_X, (ROWS[0] + ROWS[1]) / 2), ("apple_inlay", 11.4, 0, BUTTON_Z)):  # fmt: skip
        out.append(mark(m, arts, name, h, x, z))
    return out


def module(m, arts, i):
    """Apple Drive Module: aluminium handle on two arms, popped out when the module comes; silver carrier with ten slots in its face; behind
    it the bare 3.5 inch ATA drive. Shut, all but the plate lies behind the front."""
    x0, x1 = MODULES[i]
    x, w = (x0 + x1) / 2, x1 - x0
    z0, z1 = MZ
    cz, h, y = (z0 + z1) / 2, z1 - z0, F + 0.3

    def lp(q, r, yy):
        return ring(geo.rrect(w - 2 * q, h - 2 * q, r, 3, x, cz), y + yy)

    out = [
        geo.loft(
            "module_plate",
            [lp(0, 0.9, 3.4), lp(0, 0.9, 0.5), lp(0.15, 0.8, 0.15), lp(0.5, 0.5, 0)],
            m["alu"],
            False,
            True,
        )
    ]
    out.append(geo.loft("module_inner", [lp(0, 0.9, 3.4), lp(0.8, 0.6, 3.4), lp(0.8, 0.6, 2.8)], m["arm"], False, True))
    for s in (-1, 1):
        out.append(
            block(
                "module_arm",
                x + s * (w / 2 - 0.9),
                x + s * (w / 2 - 2.4),
                y + 2.8,
                y + 40,
                z0 + 0.6,
                z1 - 0.6,
                m["arm"],
                0.3,
            )
        )
    # carrier
    q = [lp(1.0, 2.2, 118), lp(1.0, 2.2, 23), lp(1.5, 1.8, 22), lp(2.8, 1.0, 22)]
    out.append(geo.loft("module_shroud", q, m["shell"], True, False))
    slots = [geo.rrect(2.0, 9.0, 0.6, 1, x - 27 + 6.0 * k, cz) for k in range(10)]
    out.append(
        sheet("module_grille", geo.rrect(w - 5.6, h - 5.6, 1.0, 3, x, cz), slots, y + 22.0, y + 23.4, m["shell"])
    )
    out.append(block("module_dark", x - 40, x + 40, y + 25, y + 25.5, z0 + 4, z1 - 4, m["black"]))
    # the drive: 101.6 x 147 mm; its lid with the round relief over the platters shows behind the carrier
    dy, d0, d1 = y + 74, z0 + 1.6, z1 - 1.4
    out.append(block("module_drive", x - 50.8, x + 50.8, dy + 43, dy + 147, d0, d1 - 5.4, m["dark"], 0.6))
    out.append(block("module_top", x - 50.2, x + 50.2, dy + 43, dy + 146.4, d1 - 5.5, d1 - 1.4, m["disk"], 0.6))
    arc = [(px, py) for px, py in disc(x - 4, dy + 92, 45.5, 48) if py > dy + 44.2]
    c = [(sum(p[k] for p in arc) / len(arc)) for k in (0, 1)]
    ob = geo.loft(
        "module_disc",
        [
            geo.xy([(c[0] + (a - c[0]) * f, c[1] + (b - c[1]) * f) for a, b in arc], zz)
            for f, zz in ((1, d1 - 1.6), (1, d1 - 0.6), (0.985, d1 - 0.3))
        ],
        m["disk"],
        False,
        True,
    )
    out.append(ob)
    for a, b in ((44, 138), (-44, 138), (44, 60)):
        q = [geo.xy(disc(x + a, dy + b, r, 10), d1 - up) for r, up in ((2.2, 1.5), (2.0, 0.7))]
        out.append(geo.loft("module_screw", q, m["zinc"], False, True))
    out.append(block("module_plug", x - 30, x + 30, dy + 146, dy + 151, d0 + 1, d0 + 8, m["black"], 0.3))
    lamps = []
    for n, zz in (("ready", 21.0), ("hd", 9.8)):
        at = (x0 + 5.45, zz)
        lamps.append(lens(m, arts, f"lens_{n}", *at, 0.8, "lens", y - 0.12))
        out.append(geo.face("module_hole", [(a, y - 0.02, b) for a, b in disc(*at, 0.92, 12)], (0, -1, 0), m["black"]))
    for o in (*out, *lamps):
        o["unit"] = f"drive_{i + 1}"
    return out, lamps


def bays(m):
    """Dark lined shafts, as deep as a module, and the dark gaps and lower lip between and under the plates."""
    out = []
    for x0, x1 in MODULES:
        p = rect(max(x0 - 0.9, -219.4), min(x1 + 0.9, 219.4), 1.6, 27.8)
        out += well("bay_wall", p, F + 1.4, F + 232, m["dark"], m["black"])
    for a, b in ((-109.85, -109.4), (-0.05, 0.05), (109.4, 109.85)):
        out.append(block("bay_gap", a - 0.6, b + 0.6, F + 2.2, F + 40, 1.6, 28.0, m["black"]))
    out.append(block("front_lip", -SX, SX, F + 1.6, F + 9, 0.0, 1.6, m["lip"], 0.4))
    for s in (-1, 1):  # chamfered dark foot of the gasket below each ear, and the gasket behind the ear
        q = [(s * 221.4, 2.5), (s * 221.4, 0.2), (s * 224.5, -0.2), (s * 231.0, -0.2), (s * 238.4, 2.5)]
        out.append(geo.prism("gasket_foot", q, "y", F + 1.8, F + 11.8, m["gasket"]))
        out.append(block("gasket", s * 221.2, s * 240.2, F + THICK - 0.2, F + 11.8, 2.4, 43.0, m["gasket"], 0.6))
    return out


def front(m, arts):
    """(fixed parts, [(parts, lamps) of each drive module], {name: lens})"""
    body = bezel(m, arts) + buttons(m, arts) + prints(m, arts) + bays(m)
    fire = firewire(m)
    for o in fire[2:]:
        o["unit"] = "front_board"
    body += fire
    for s in (-1, 1):
        body.append(
            fix(
                lathe(
                    "front_cup",
                    [(8.3, F + 0.4), (8.3, F - 0.02), (6.4, F - 0.02)],
                    m["nickel"],
                    s * SCREW[0],
                    SCREW[1],
                    24,
                    False,
                    False,
                ),
                (s * SCREW[0], F + 2, SCREW[1]),
            )
        )
        body += screw_head(m, arts, "front_screw", s * SCREW[0], SCREW[1], F, -1, 6.4, 13.5)
    lamps = {}
    for row, z in zip("ab", ROWS, strict=True):
        for i, x in enumerate(CPU_X):
            lamps[f"lamp_cpu_{row}_{i}"] = lens(m, arts, f"lens_cpu_{row}{i}", x, z)
    lamps["lamp_link_1"], lamps["lamp_link_0"] = (lens(m, arts, "lens_link", LINK_X, z) for z in ROWS)
    for name, x in (("power", -198.47), ("lock", -181.9), ("uid_0", -165.3)):
        lamps["lamp_" + name] = lens(m, arts, "lens_" + name, x, BUTTON_Z)
    return body, [module(m, arts, i) for i in range(4)], lamps
