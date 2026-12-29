"""Rear of the Xserve G4: power supply with its mains inlet and fan, the AGP slot, the row of ports and the riser with two PCI cards.

u and z: SCALED from the rear photo in Apple's data sheet, which shows the standard cards; `u` runs to the viewer's right. The model has the
full set of options: the AGP card with DVI, S-Video and VGA (its order of sockets ESTIMATE), Apple's Fibre Channel card in the upper PCI slot
(places of its two sockets SCALED from the drawing in the Xserve RAID guide) and the Gigabit Ethernet card, which then moves to the lower one."""

import ports

from machines import g5_ports as gp
from machines.xserveg4_kit import (
    B,
    BACK,
    FLOOR,
    UPW,
    block,
    disc,
    fix,
    geo,
    hexagon,
    lathe,
    math,
    rect,
    screw_head,
    seen,
    sheet,
    slab,
    swatch_uv,
    well,
)

Y = FLOOR
CARD = Y - 1.2  # faces of the card brackets
AGP = (-106.0, -6.0, 20.2, 34.8)
PCI = ((93.9, 192.6, 21.9, 35.9), (93.9, 192.6, 2.6, 16.2))
INLET = (-206.7, -183.0, 5.3, 36.6)
FAN = (-148.5, 21.0)
RJ = (-110.0, -94.4, 4.6, 17.2)
UID = (-50.0, 10.6)
FW = ((-36.2, 11.1), (-16.2, 11.1))
USB = ((7.0, 14.5), (17.1, 14.5))
SERIAL = (49.0, 13.1)
DVI, SVID, VGA = (-83.5, 27.5), (-56.0, 27.5), (-27.5, 27.5)
FC = ((113.6, 28.9), (133.4, 28.9))
LAN = (93.9 + 33.6, 2.6 + 7.7)


def printed(m, arts, name, h, u, z, y=Y + 0.06):
    r, asp = arts[name]
    return geo.decal("d_" + name, h * asp, h, (-u, y, z), BACK, UPW, m["decal"], r)


def fan_holes():
    """Twelve openings round the hub, cut flat above and below."""
    out = []
    for i in range(12):
        a, half = math.pi / 6 * (i + 0.5), 0.205
        p = []
        for r, sgn in ((19.2, 1), (11.6, -1)):
            for t in (-half, 0, half):
                q = a + sgn * t * (1 if r > 15 else 0.82)
                p.append((-FAN[0] + r * math.cos(q), min(max(FAN[1] + r * math.sin(q), 3.2), 36.6)))
        out.append(p)
    return out


def hex_fields():
    out = []
    for i in range(7):  # between the network jack and the identifier
        for z in (15.8, 9.6) if i % 2 == 0 else (12.7, 6.5, 18.9):
            out.append(hexagon(-90.0 + 5.42 * i, z, 5.2, 4.9, 4.4, 18.2))
    for i in range(9):  # round the serial port
        u = 24.5 + 5.46 * i
        for k in range(6):
            z = 34.6 - 6.2 * k - (3.1 if i % 2 else 0)
            if (u > 32 and z < 21.5) and not (u > 64 and z > 17):
                continue
            out.append(hexagon(u, z, 5.2, 4.9, 4.6, 36.4))
    return [[(-u, z) for u, z in reversed(p)] for p in out if len(p) > 2]


def small_holes():
    q = [
        seen(u - 1.9, u + 1.9, z - 1.9, z + 1.9, 0.5, 1)
        for u, zs in (
            (-122.5, (15.9, 10.2, 4.9)),
            (0.0, (20.2, 14.5, 9.0)),
            (214.2, (32.8, 27.4, 22.0, 16.6, 11.2, 5.8)),
        )
        for z in zs
    ]
    q += [seen(u - 1.7, u + 1.7, 2.6, 3.5) for u in (-86.5 + 5.0 * i for i in range(17))]  # low row of vents
    return q + [seen(26 + 5.0 * i, 29.4 + 5.0 * i, 2.6, 3.5) for i in range(8)]


def plate(m):
    holes = [*hex_fields(), *small_holes(), *fan_holes(), seen(*INLET), seen(*AGP), *(seen(*p) for p in PCI), seen(*RJ)]
    holes += [seen(u - 2.2, u + 2.2, 25.0, 30.4) for u in (-212.0, -176.4)]  # eyes for the clip of the mains plug
    holes += [seen(-122.5, -116.6, 23.4, 35.4)] + [seen(76.8, 84.0, a, b) for a, b in ((23.6, 35.2), (3.5, 15.4))]
    holes += [geo.rrect(12.0, 9.1, 0.8, 2, -u, z) for u, z in FW] + [
        geo.rrect(6.3, 14.0, 0.5, 1, -u, z) for u, z in USB
    ]
    holes += [ports.at(ports.dshape(19.4, 10.6, 2.2), -SERIAL[0], SERIAL[1]), disc(-UID[0], UID[1], 3.6, 20)]
    k = m["steel"]
    out = [sheet("rear_plate", rect(-220.0, 220.0, 0.6, 37.2), holes, Y, Y - 1.0, k, back=True)]
    for u in (-126.6, 73.4):  # folds beside the power supply and the riser
        out.append(slab("rear_seam", u - 0.45, u + 0.45, Y - 1, Y + 0.45, 3.0, 37.0, m["shell"], 0.15))
    out.append(slab("rear_shelf", -126.0, 0.0, Y - 1, Y + 0.8, 18.6, 19.5, k, 0.2))
    # tabs of the brackets, bent back in their openings
    for u0, u1, z0, z1 in ((-121.8, -117.2, 24.6, 34.4), (77.6, 83.2, 24.6, 34.2), (77.6, 83.2, 4.4, 14.4)):
        out.append(slab("bracket_tab", u0 + 1.2, u1, Y - 3.4, Y - 2.6, z0, z1, m["bright"], 0.3))
        out.append(slab("bracket_tab", u0 + 0.6, u0 + 1.6, Y - 3.0, Y - 0.4, z0, z1, m["bright"], 0.3))
    for u in (-212.0, -176.4):
        out.append(slab("clip_bar", u - 1.3, u + 1.3, Y - 2.4, Y + 0.3, 25.0, 30.4, m["bright"], 0.5))
    out.append(block("fill_dark", -219, 219, B - 92, B - 91, 1.4, 36.8, m["black"]))
    out.append(block("fill_floor", -219, 219, B - 91, Y - 1.4, 1.5, 1.8, m["black"]))
    return out


def supply(m, arts):
    out = []
    u0, u1, z0, z1 = INLET
    cu, cz = (u0 + u1) / 2, (z0 + z1) / 2

    def lying(w, h, ch):
        """C14 opening on its side, its cut corners towards the fan."""
        q = ports.iec_outline(w, h, ch, 1.2)
        return [(-(cu + 1.2) + b, cz + a) for a, b in q]

    hole = lying(24.6, 16.8, 4.6)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(hole, [*hole[1:], hole[0]], strict=True))
    hole = hole if area > 0 else hole[::-1]
    out.append(
        sheet(
            "psu_inlet",
            seen(u0 + 0.2, u1 - 0.2, z0 + 0.2, z1 - 0.2, 0.8),
            [hole],
            Y + 0.9,
            Y - 6,
            m["black"],
            back=True,
        )
    )
    out += well("psu_socket", hole, Y - 0.2, Y - 16, m["dark"], m["black"])
    for dz, du in ((-7.0, 1.6), (7.0, 1.6), (0.0, -3.0)):  # blades lie flat; the earth sits nearest the fan
        u = cu + 1.2 - du
        out.append(slab("psu_blade", u - 2, u + 2, Y - 15, Y - 1.2, cz + dz - 1, cz + dz + 1, m["blade"], 0.3))
    out.append(lathe("psu_dimple", [(2.9, Y + 0.05), (2.7, Y + 0.3), (2.0, Y + 0.5)], m["dimple"], 175.5, 20.8, 20))
    # rotor behind the twelve openings
    x, z = -FAN[0], FAN[1]
    out.append(lathe("fan_hub", [(11.0, Y - 20), (11.0, Y - 6), (10, Y - 5)], m["fan"], x, z, 24))
    for i in range(7):
        a = 2 * math.pi * i / 7
        q = [
            geo.Vector((x + r * math.cos(a + t), Y + d, z + r * math.sin(a + t)))
            for r, t, d in ((10.8, -0.3, -17), (20.5, -0.36, -18), (20.5, 0.34, -7), (10.8, 0.34, -7))
        ]
        out.append(geo.face("fan_blade", q, (0, 1, 0), m["fan"]))
    out.append(block("psu_backing", 128, 219, Y - 34, Y - 33, 2, 37, m["black"]))
    return out


def rj45(m, u, z, y, name, up=True):
    """Jack with pale walls, latch at the lower side, eight gilt wires."""
    a, h = 5.95, 7.6
    s = -1 if up else 1
    q = [
        (-a, -s * h / 2),
        (a, -s * h / 2),
        (a, s * (h / 2)),
        (3.0, s * (h / 2)),
        (3.0, s * (h / 2 + 1.3)),
        (-3.0, s * (h / 2 + 1.3)),
        (-3.0, s * (h / 2)),
        (-a, s * (h / 2)),
    ]
    q = [(-u + px, z - s * 0.6 + pz) for px, pz in q]
    if s < 0:
        q = q[::-1]
    out = [
        sheet(
            name + "_shell",
            rect(-u - 7.7, -u + 7.7, z - 6.2, z + 6.2),
            [q],
            y + 0.7,
            y - 4,
            m["bright"],
            inner=m["lilac"],
            back=True,
        )
    ]
    out += well(name + "_well", q, y - 0.4, y - 10.5, m["lilac"], m["dark"])
    for i in range(8):
        x = -u + (i - 3.5) * 1.02
        zz = z - s * 0.6 - s * (h / 2 - 1.3)
        out.append(block(name + "_pin", x - 0.23, x + 0.23, y - 8, y - 1.0, zz - 0.5, zz + 0.5, m["gold"]))
    return out


def firewire800(m, u, z):
    x, y = -u, Y + 0.4
    i = [(-4.6, -3.3), (4.6, -3.3), (4.6, 2.5), (2.4, 2.5), (2.4, 3.4), (-2.4, 3.4), (-2.4, 2.5), (-4.6, 2.5)]
    i = [(x + a, z + b) for a, b in i]
    p = [sheet("fw_shell", geo.rrect(11.8, 8.9, 0.7, 2, x, z), [i], y, y - 2, m["bright"], back=True)]
    p += well("fw_well", i, y - 0.6, y - 9, m["bright"], m["black"])
    p.append(block("fw_tongue", x - 3.4, x + 3.4, y - 9, y - 1.0, z - 1.8, z + 0.5, m["tongue"], 0.15))
    for k in (-2.7, -1.6, 1.6, 2.7):
        p.append(block("fw_pin", x + k - 0.3, x + k + 0.3, y - 8, y - 1.6, z + 0.4, z + 0.64, m["gold"]))
    return p


def ports_row(m, arts):
    out = rj45(m, (RJ[0] + RJ[1]) / 2, (RJ[2] + RJ[3]) / 2, Y - 0.2, "lan", False)
    for u, z in FW:
        out += firewire800(m, u, z)
    for u, z in USB:
        out += [geo.move(geo.move(o, (0, 0, 0), (0, 90, 0)), (-u, Y + 0.2, z)) for o in gp.usb_a(m)[0]]
    out += dsub(m, arts, 9, *SERIAL, Y - 0.6)
    for name, h, u, z in (
        ("ethernet_grey", 3.7, -114.0, 15.8),
        ("alert_grey", 3.6, -53.4, 15.7),
        ("firewire_grey", 4.2, -26.2, 15.6),
        ("usb_grey", 4.2, 12.1, 20.6),
        ("serial", 4.0, 35.8, 20.8),
    ):
        out.append(printed(m, arts, name, h, u, z))
    x, z = -UID[0], UID[1]
    ob = fix(lathe("uid_rear", [(3.4, Y - 1), (3.4, Y + 0.5), (2.9, Y + 0.95)], m["sheet"], x, z, 22), (x, Y - 0.5, z))
    return out, {"lamp_uid_1": swatch_uv(ob, m, arts, "lens_c")}


def dsub(m, arts, pins, u, z, y, face=None, posts=12.45):
    """D-sub with hexagonal posts; the nine-pin one is male, the VGA socket shows its printed face."""
    x = -u
    out = ports.dsub(
        {**m, "dark": m["sock"]}, arts, pins, x, z, y, face, posts=False, male=face is None, size=ports.DSUB[9]
    )
    for s in (-1, 1):
        q = lathe("post", [(2.8, y + 0.6), (2.8, y + 5.0), (2.3, y + 5.4)], m["nickel"], x + s * posts, z, 6)
        out.append(fix(q, (x + s * posts, y + 2, z)))
        out.append(
            geo.face("post_bore", [(a, y + 5.43, b) for a, b in disc(x + s * posts, z, 1.3, 10)], (0, 1, 0), m["black"])
        )
    return out


def bracket(m, slot, holes, name):
    u0, u1, z0, z1 = slot
    return sheet(name, seen(u0 + 0.35, u1 - 0.35, z0 + 0.35, z1 - 0.35), holes, CARD, CARD - 0.9, m["steel"], back=True)


def agp_card(m, arts):
    """Optional AGP card, 64 MB, with DVI, S-Video and VGA."""
    d = geo.rrect(25.4, 9.4, 1.4, 2, -DVI[0], DVI[1])
    holes = [d, disc(-SVID[0], SVID[1], 5.2, 22), ports.at(ports.dshape(18.4, 9.8, 2.2), -VGA[0], VGA[1])]
    out = [bracket(m, AGP, holes, "agp_bracket")]
    shell = [
        geo.xz(geo.rrect(25 - 2 * i, 9 - 2 * i, 1.4 - i * 0.5, 2, -DVI[0], DVI[1]), CARD + y)
        for i, y in ((0, -3), (0, 3.2), (0.45, 3.2), (0.45, -2))
    ]
    out.append(geo.loft("dvi_shell", shell, m["bright"], False, False))
    out.append(
        ports.plate(
            "dvi_face", geo.rrect(24.2, 8.2, 1.0, 2), -DVI[0], DVI[1], CARD + 2.0, m["sheet"], arts["dvi"][0], (24, 8.4)
        )
    )
    for s in (-1, 1):
        x = -DVI[0] + s * 16.4
        out.append(
            fix(
                lathe("post", [(2.8, CARD), (2.8, CARD + 4.6), (2.3, CARD + 5)], m["nickel"], x, DVI[1], 6),
                (x, CARD + 2, DVI[1]),
            )
        )
        out.append(
            geo.face("post_bore", [(a, CARD + 5.03, b) for a, b in disc(x, DVI[1], 1.3, 10)], (0, 1, 0), m["black"])
        )
    x, z = -SVID[0], SVID[1]
    c = ports.circle
    out.append(
        ports.turned(
            "svideo",
            [(c(5.1, 22), CARD - 1), (c(5.1, 22), CARD + 0.9), (c(4.4, 22), CARD + 0.9), (c(4.4, 22), CARD - 4)],
            m["nickel"],
            x,
            z,
        )
    )
    out.append(ports.plate("svideo_face", c(4.4, 22), x, z, CARD - 0.6, m["svid"]))
    for a, b in ((-1.7, 1.2), (1.7, 1.2), (-1.1, -1.0), (1.1, -1.0)):
        out.append(
            geo.face(
                "svideo_hole", [(p, CARD - 0.55, q) for p, q in disc(x + a, z + b, 0.55, 8)], (0, 1, 0), m["black"]
            )
        )
    out.append(block("svideo_key", x - 1.2, x + 1.2, CARD - 0.7, CARD - 0.5, z - 3.1, z - 2.2, m["black"]))
    return out + dsub(m, arts, 15, *VGA, CARD - 0.4, "vga", 12.45)


def fibre_card(m):
    """Apple's Fibre Channel PCI card: two HSSDC2 sockets in tin cages (size after the drawing)."""
    holes = [rect(-u - 7.4, -u + 7.4, z - 4.9, z + 4.9) for u, z in FC]
    out = [bracket(m, PCI[0], holes, "fc_bracket")]
    for u, z in FC:
        x = -u
        q = [
            (x - 6.5, z - 3.9),
            (x + 6.5, z - 3.9),
            (x + 6.5, z + 3.1),
            (x + 2.6, z + 3.1),
            (x + 2.6, z + 4.1),
            (x - 2.6, z + 4.1),
            (x - 2.6, z + 3.1),
            (x - 6.5, z + 3.1),
        ]
        out.append(
            sheet("fc_cage", rect(x - 7.3, x + 7.3, z - 4.8, z + 4.8), [q], CARD + 1.2, CARD - 4, m["fcage"], back=True)
        )
        out += well("fc_well", q, CARD + 0.4, CARD - 14, m["bright"], m["black"])
        out.append(block("fc_tongue", x - 5.2, x + 5.2, CARD - 13, CARD - 2.4, z - 1.3, z - 0.1, m["dark"], 0.2))
        for i in range(8):
            out.append(
                block(
                    "fc_pin", x - 4.4 + 1.2 * i, x - 3.9 + 1.2 * i, CARD - 12, CARD - 3.0, z - 0.1, z + 0.02, m["gold"]
                )
            )
    return out


def lan_card(m, arts):
    u, z = LAN
    holes = [rect(-u - 8.6, -u + 8.6, z - 6.3, z + 6.3)] + [disc(-v, z + 1.6, 1.4, 12) for v in (u - 14, u + 13.4)]
    out = [bracket(m, PCI[1], holes, "lan_bracket"), *rj45(m, u, z, CARD, "lan2")]
    lamps = {}
    for name, v in (("link_2", u - 14), ("net_2", u + 13.4)):
        ob = fix(
            lathe("lan_lens", [(1.3, CARD - 1), (1.3, CARD + 0.5), (0.8, CARD + 0.9)], m["sheet"], -v, z + 1.6, 12),
            (-v, CARD - 0.4, z + 1.6),
        )
        lamps["lamp_" + name] = swatch_uv(ob, m, arts, "lens_c")
    out.append(printed(m, arts, "ethernet_grey", 3.5, u - 14, z - 4.0, CARD + 0.06))
    return out, lamps


def clamps(m, arts):
    """Sprung clamp of the AGP slot and the hinged one of the riser, each with its captive screw."""
    k = m["bright"]
    out = [
        slab("clamp", 0.6, 10.2, Y, Y + 1.6, 24.7, 35.0, k, 0.5),
        slab("clamp_hinge", -2.6, 0.8, Y, Y + 2.8, 24.7, 35.0, k, 1.2),
    ]
    out += screw_head(m, arts, "agp_screw", -15.5, 30.0, Y, 1, 4.8, 9.0, 1.6)
    for z0, z1 in ((24.8, 35.6), (3.0, 13.6)):
        out.append(slab("clamp", 197.6, 211.0, Y, Y + 1.6, z0, z1, k, 0.5))
        out.append(slab("clamp_hinge", 196.0, 199.0, Y, Y + 2.8, z0, z1, k, 1.2))
    out.append(slab("clamp", 197.6, 204, Y, Y + 1.6, 13.4, 25.0, k, 0.5))
    return out + screw_head(m, arts, "pci_screw", -206.9, 19.3, Y, 1, 5.0, 9.0, 1.8)


def tag(objs, unit):
    """Marks what the opened version takes away together."""
    for o in objs:
        o["unit"] = unit
    return objs


def cards(m, arts):
    lan, lamps = lan_card(m, arts)
    return tag(agp_card(m, arts), "video") + tag(fibre_card(m), "fc") + tag([*lan], "lan"), lamps


def rear_side(m, arts):
    """(parts, {name: lens})"""
    row, a = ports_row(m, arts)
    more, b = cards(m, arts)
    tag(list(a.values()), "board")
    tag(list(b.values()), "lan")
    return plate(m) + tag(supply(m, arts), "psu") + tag(row, "board") + more + clamps(m, arts), a | b


def socket(name):
    """Mouth of a socket in the server's frame: x, y, z."""
    at = {"dvi": (*DVI, CARD + 3.2), "usb0": (*USB[0], Y + 0.4), "usb1": (*USB[1], Y + 0.4), "fc0": (*FC[0], CARD + 1.2), "fc1": (*FC[1], CARD + 1.2),
          "mains": ((INLET[0] + INLET[1]) / 2 + 1.2, (INLET[2] + INLET[3]) / 2, Y + 0.9)}[name]  # fmt: skip
    return (-at[0], at[2], at[1])
