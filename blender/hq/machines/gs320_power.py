"""The power cabinet of the AlphaServer GS320 behind its doors: a shelf of six disks, two PCI boxes, four power subracks for the four
system boxes, two AC input boxes: a fully configured Model 32 by Compaq's technical summary. Places SCALED from the maker's front view
(site preparation guide, figure 1-7) and rear view (QuickSpecs); looks from photos of the same units in a GS80. See gs320.sources.md."""

import geo
import ports

from machines.gs320_shape import D
from machines.onyx_shape import captive, screws, slab

X0, X1 = 500.0, 925.0  # what stands in the 19 inch rails
CX = (X0 + X1) / 2
YF, YR = -385.0, 330.0  # front rails, rear rails
SHELF, PCI2, PCI1 = (D(259), D(129)), (D(486), D(311)), (D(672), D(497))
SUB = [(D(829), D(687)), (D(975), D(833)), (D(1121), D(979)), (D(1267), D(1125))]
AC = [(D(1481), D(1383)), (D(1583), D(1485))]
ORDER = ("orange", "brown", "blue", "green")  # rows of the outlets, from the top


def art_on(m, arts, name, w, h, x, y, z, rear=False, mat="print"):
    """Print, w x h, its middle at x, z."""
    s = -1 if rear else 1
    return geo.decal("p_" + name, w, h, (x, y, z), (s, 0, 0), (0, 0, 1), m[mat], arts[name][0])


def rails(m, arts):
    p = []
    for y, s in ((YF, 1), (YR, -1)):
        for x, e in ((X0 - 3, -1), (X1 + 3, 1)):
            p += [
                slab("rail", x, x + e * 25, *sorted((y, y + s * 2)), 135, 1630, m["zinc"]),
                slab("rail", x + e * 25, x + e * 27, *sorted((y, y + s * 60)), 135, 1630, m["zinc"]),
            ]
            for i in range(8):
                p.append(art_on(m, arts, "holes", 8, 177.8, x + e * 13, y - s * 0.4, 228 + 178.5 * i, s < 0, "decal"))
    # the pierced side walls that carry the rails
    for x in (468.0, 957.0):
        p.append(slab("side_steel", x - 1, x + 1, YF + 62, YR - 62, 140, 1628, m["zinc"]))
        for i in range(9):
            p += [
                slab("side_hole", x + e * 1.1, x + e * 1.4, YF + 84, YF + 154, 210 + 160 * i, 300 + 160 * i, m["black"])
                for e in (-1, 1)
            ]
    return p


def drive(m, x, z0, z1, kind):
    """Carrier of the storage shelf: slate front with grips at top and bottom."""
    w = 43.0
    p = [slab("carrier", x - w / 2, x + w / 2, YF - 6, YF + 20, z0 + 7, z1 - 7, m["slate"])]
    for z in (z0 + 9, z1 - 17):
        p.append(slab("grip", x - 13, x + 13, YF - 9, YF - 5, z, z + 8, m["shade"], 1, 1))
    for e in (-1, 1):
        p.append(slab("groove", x + e * 16 - 0.7, x + e * 16 + 0.7, YF - 6.4, YF - 6, z0 + 24, z1 - 24, m["shade"]))
    for z in () if kind == "blank" else (z1 - 35, z1 - 47):
        p.append(slab("led", x - 3, x + 3, YF - 6.6, YF - 6, z, z + 2, m["white"]))
    if kind == "power":
        p.append(slab("inlet", x - 9, x + 9, YF - 7, YF - 6, z0 + 26, z0 + 42, m["black"]))
    return p


def shelf(m, arts):
    """Storage shelf: its supply, six disks and the interface module at the right."""
    z0, z1 = SHELF
    p = [slab("shelf", X0 + 4, X1 - 4, YF + 14, YF + 330, z0 + 2, z1 - 2, m["shade"])]
    p += [slab("shelf_edge", X0 + 2, X1 - 2, YF - 5, YF + 14, z, z + 6, m["slate"], 1, 1) for z in (z0, z1 - 6)]
    p += [slab("shelf_edge", x, x + 14, YF - 5, YF + 14, z0 + 6, z1 - 6, m["slate"], 0) for x in (X0 + 2, X1 - 16)]
    for i in range(8):
        p += drive(m, X0 + 38 + 45 * i + 16, z0, z1, "power" if i == 0 else "blank" if i == 7 else "disk")
    p.append(art_on(m, arts, "logo", 22, 4.3, X0 + 54, YF - 6.5, z1 - 25, mat="decal"))
    y = YF + 330
    p.append(slab("shelf_rear", X0 + 10, X1 - 10, y, y + 2, z0 + 6, z1 - 6, m["meshd"]))
    c = ports.circle
    for e in (-1, 1):  # its two fans
        x = CX + e * 98
        p += [
            ports.turned(
                "fan_ring",
                [(c(r, 16), y + 2), (c(r, 16), y + 6), (c(r - 3, 16), y + 6), (c(r - 3, 16), y + 2)],
                m["black"],
                x,
                (z0 + z1) / 2,
            )
            for r in (52, 28)
        ]
        p.append(
            ports.turned("fan_hub", [(c(14, 16), y + 2), (c(14, 16), y + 6)], m["black"], x, (z0 + z1) / 2, False, True)
        )
    return p


def pci_supply(m, arts, x, z0, z1):
    """One of the two supplies in the front of a PCI box."""
    zc, w = (z0 + z1) / 2, 206.0
    p = [
        slab("supply", x - w / 2, x + w / 2, YF - 9, YF + 60, z0, z1, m["slate"], 1, 1),
        art_on(m, arts, "pci_supply", w - 26, z1 - z0 - 20, x, YF - 9.3, zc + 5),
    ]
    for a in (-1, 1):
        for b in (-1, 1):
            p += captive(m, arts, x + a * (w / 2 - 10), zc + b * ((z1 - z0) / 2 - 10), YF - 9, r=6.5, n=6)
    p += [
        slab("inlet", x - 54, x - 22, YF - 11, YF - 9, z1 - 44, z1 - 18, m["black"], 1.5, 1),
        slab("inlet_well", x - 49, x - 27, YF - 11.3, YF - 11, z1 - 39, z1 - 23, m["void"]),
    ]
    p.append(
        geo.tube(
            "pull",
            [
                (x - 48, YF - 8, z0 + 12),
                (x - 48, YF - 22, z0 + 12),
                (x + 52, YF - 22, z0 + 12),
                (x + 52, YF - 8, z0 + 12),
            ],
            3.4,
            m["steel"],
            6,
            3,
        )
    )
    p.append(slab("pull_grip", x - 40, x + 44, YF - 27, YF - 18, z0 + 8, z0 + 17, m["magenta"], 1.5, 1))
    return p + [
        slab("led", x - 88 + 9 * i, x - 85 + 9 * i, YF - 9.5, YF - 9, z0 + 9, z0 + 12, m["white"]) for i in range(3)
    ]


def pci(m, arts, place, master):
    """PCI box: drive bay and connectors above two supplies in front, fourteen slots at the rear."""
    z0, z1 = place
    zb = z1 - 52
    p = [
        slab("pci", X0 + 1, X1 - 1, YF + 2, YR - 60, z0 + 1, z1 - 1, m["zinc"], 0),
        slab("pci_front", X0, X1, YF - 8, YF + 2, zb, z1, m["slate"], 1.2, 1),
    ]
    p += pci_supply(m, arts, X0 + 105, z0, zb - 1) + pci_supply(m, arts, X1 - 105, z0, zb - 1)
    y = YF - 8
    if master:
        p += [slab("cd", X0 + 8, X0 + 156, y - 3, y, zb + 5, z1 - 8, m["shade"], 1, 1), slab("cd_line", X0 + 14, X0 + 150, y - 3.4, y - 3, zb + 25, zb + 26, m["black"]), slab("cd_key", X0 + 130, X0 + 148, y - 4.4, y - 3, zb + 10, zb + 15, m["slate"]),
              slab("bay", X0 + 158, X0 + 260, y - 1, y, zb + 20, z1 - 8, m["shade"])]  # fmt: skip
        for z in (zb + 11, zb + 27):
            p += [
                ports.turned(
                    "mouse",
                    [(ports.circle(6, 14), y), (ports.circle(6, 14), y - 1.2)],
                    m["steel"],
                    X0 + 291,
                    z,
                    False,
                    True,
                ),
                art_on(m, arts, "minidin", 9.6, 9.6, X0 + 291, y - 1.4, z),
            ]
        for name, x, z, w, h in (("d9", 317, 11, 21, 10), ("db25", 364, 11, 44, 11), ("db25", 364, 28, 44, 11)):
            p += [
                slab(
                    "dsub",
                    X0 + x - w / 2 - 4,
                    X0 + x + w / 2 + 4,
                    y - 1.5,
                    y,
                    zb + z - h / 2,
                    zb + z + h / 2,
                    m["steel"],
                    1,
                    1,
                ),
                art_on(m, arts, name, w * 0.9, h * 0.8, X0 + x, y - 1.8, zb + z),
            ]
        p += [
            slab("vent", X0 + 276 + 14 * i, X0 + 286 + 14 * i, y - 0.4, y, z1 - 10, z1 - 7, m["black"])
            for i in range(10)
        ]
    else:
        p.append(slab("bay", X0 + 8, X0 + 260, y - 1, y, zb + 20, z1 - 8, m["shade"]))
    p.append(art_on(m, arts, "logo", 72, 14, X0 + 208, y - 1.4, zb + 11, mat="decal"))
    y = YR - 60
    p += [
        art_on(m, arts, "pci_rear", 420, z1 - z0 - 62, CX, y + 0.4, z0 + (z1 - z0) / 2 - 24, True),
        slab("pci_lip", X0 + 2, X1 - 2, y, y + 9, z1 - 52, z1 - 49, m["zinc"]),
    ]
    p.append(slab("pci_grid", X0 + 4, X1 - 4, y, y + 1.5, z1 - 14, z1 - 3, m["meshd"]))
    for i in range(4):  # swinging lids over the brackets
        a = X0 + 5 + 104 * i
        p += [
            slab("pci_lid", a, a + 101, y, y + 5, z1 - 46, z1 - 17, m["zincr"], 1, 1),
            *screws(m, [(a + 12, z1 - 31)], y + 5, 5, 2.5, True, 10),
        ]
    return p


def supply(m, arts, i, j):
    """48 volt supply."""
    z0, z1 = SUB[i]
    a = X0 + 143.3 * j
    b, y = a + 138.5, YF - 10
    x = (a + b) / 2
    p = [
        slab("supply48", a, b, y, YF + 40, z0, z1, m["slate"], 1.2, 1),
        art_on(m, arts, "supply", 118, 104, x, y - 0.3, (z0 + z1) / 2 + 6),
    ]
    for e in (-1, 1):
        p += captive(m, arts, x + e * 57, z0 + 11, y, r=6, n=6)
    p += [
        slab("grip48", x - 42, x + 42, y - 14, y - 9, z0 + 9, z0 + 18, m["magenta"]),
        slab("grip48", x - 42, x - 36, y - 10, y, z0 + 10, z0 + 17, m["steel"]),
        slab("grip48", x + 36, x + 42, y - 10, y, z0 + 10, z0 + 17, m["steel"]),
    ]
    return p + [
        ports.turned(
            "led",
            [(ports.circle(3, 8), y - 0.2), (ports.circle(3, 8), y - 1.2)],
            m["white"],
            b - 9,
            z1 - d,
            False,
            True,
        )
        for d in (30, 43)
    ]


def subrack(m, i):
    """Power subrack behind three supplies: its ears in front, the distribution panel at the rear."""
    z0, z1 = SUB[i]
    p = [slab("subrack", X0, X1, YF + 40, YF + 420, z0 + 22, z1 - 22, m["zinc"], 0)]
    for x, e in ((X0, -1), (X1, 1)):
        p += [
            slab("ear", x + e * 1, x + e * 23, YF - 4, YF, z0 + 14, z1 - 1, m["zinc"], 1, 1),
            *screws(m, [(x + e * 13, z0 + d) for d in (26, 54, 104, 118)], YF - 4, 4, 1.8, n=6),
        ]
    y = YF + 420
    p += [
        slab("sub_board", X0 + 14, X1 - 14, y, y + 40, z0 + 24, z0 + 26, m["pcb"]),
        slab("sub_lip", X0, X1, y, y + 120, z0 + 20, z0 + 23, m["zinc"]),
        slab("sub_edge", X0, X1, y + 118, y + 120, z0 + 20, z0 + 50, m["zinc"]),
    ]
    return p + [
        slab("sub_plug", X0 + 150 + 38 * k, X0 + 172 + 38 * k, y + 8, y + 34, z0 + 26, z0 + 44, m["ivory"], 1.5, 1)
        for k in range(6)
    ]


def ac_box(m, arts, i):
    """AC input box: outlets in front, mains cord, lamps and circuit breakers at the rear."""
    z0, z1 = AC[i]
    p = [slab("ac", X0, X1, YF - 4, YR - 60, z0 + 1, z1 - 1, m["slate"], 1, 1)]
    y = YF - 4
    for r in range(2):
        z = z1 - 26 - 47 * r
        p.append(slab("strip", X0 + 5, X0 + 182, y - 0.6, y, z + 19.5, z + 24, m[ORDER[2 * i + r]]))
        for j in range(3):
            p += [
                slab("outlet", X0 + 5 + 62 * j, X0 + 57 + 62 * j, y - 3, y, z - 18, z + 18, m["black"], 2, 1),
                art_on(m, arts, "c19", 26, 21, X0 + 31 + 62 * j, y - 3.3, z),
            ]
        for g in range(2):
            a = X0 + 214 + 101 * g
            p.append(slab("outlets", a, a + 95, y - 2, y, z - 18, z + 18, m["black"], 1, 1))
            p += [art_on(m, arts, "c13", 17.5, 24, a + 13 + 23 * j, y - 2.3, z) for j in range(4)]
    y, zc = YR - 60, (z0 + z1) / 2
    p += [
        slab("lamp_row", X1 - 48 - 26 * j, X1 - 42 - 26 * j, y, y + 2, z1 - 24, z1 - 18, m["white"]) for j in range(3)
    ]
    p.append(geo.cylinder("gland", 22, y, y + 26, "y", m["black"], (X1 - 74, zc - 14), 8))
    p.append(slab("main_breaker", X1 - 176, X1 - 126, y, y + 14, zc - 26, zc + 26, m["black"], 1.5, 1))
    p.append(slab("breakers", X1 - 372, X1 - 200, y, y + 5, zc - 26, zc + 20, m["shade"], 1, 1))
    for j in range(10):
        a = X1 - 214 - 16 * j
        p.append(slab("breaker", a - 5, a + 5, y + 5, y + 12, zc - 12, zc + 6, m["white"], 0.8, 1))
    p.append(slab("breaker_key", X1 - 164, X1 - 138, y + 14, y + 22, zc - 5, zc + 9, m["white"], 1, 1))
    return p


def mains(m):
    """Three-phase cords of the two AC boxes, down through the open floor."""
    x, p = X1 - 74, []
    for i, (z0, z1) in enumerate(AC):
        z, y = (z0 + z1) / 2 - 14, YR - 60
        p.append(
            geo.tube(
                "mains",
                [
                    (x, y + 24, z),
                    (x + 6, y + 70, z - 20),
                    (x + 14 - 40 * i, y + 96, z - 60),
                    (x + 10 - 40 * i, y + 92, 100),
                ],
                13,
                m["cord"],
                8,
                4,
            )
        )
    return p


def distribution(m):
    """Bracket between supplies and AC boxes: switch, connector and terminator of the console serial bus."""
    z0, z1, y = D(1379), D(1305), YF - 4
    p = [
        slab("bracket", X0, X1, y, YF, z0, z1, m["zinc"], 0.5, 1),
        slab("bracket_plate", X0 + 92, X0 + 388, y - 2, y, z1 - 36, z1 - 3, m["shade"], 0.8, 1),
    ]
    p += [
        slab("bracket_key", X0 + 109 + 24 * i, X0 + 130 + 24 * i, y - 6, y - 2, z1 - 28, z1 - 12, m["black"], 1, 1)
        for i in range(2)
    ]
    c = ports.circle
    p += [
        ports.turned("earth", [(c(10, 16), y - 2), (c(9, 16), y - 5)], m["steel"], X0 + 183, z1 - 20, False, True),
        ports.turned(
            "round",
            [(c(10, 16), y - 2), (c(10, 16), y - 6), (c(8, 16), y - 6), (c(8, 16), y - 3)],
            m["steel"],
            X0 + 254,
            z1 - 20,
            False,
            True,
        ),
    ]
    return p + screws(m, [(X0 + 238, z1 - 21), (X0 + 281, z1 - 20)], y - 2, 3.4, 1.6, n=6)


def cables(m):
    """Leads from the subracks to the connector plate between the cabinets, and the cords of the supplies."""
    p = []
    for i, (z0, _) in enumerate(SUB):
        y = YF + 428
        p.append(slab("bulkhead", 470, 474, YR + 4, YR + 74, z0 + 10, z0 + 100, m["zinc"]))
        for k in range(4):
            x = X0 + 160 + 38 * k
            p.append(
                geo.tube(
                    "lead48",
                    [
                        (x, y + 22, z0 + 36),
                        (x - 6, y + 66, z0 + 64 + 6 * k),
                        (560 - 8 * k, YR + 20 + 8 * k, z0 + 74 - 10 * k),
                        (480, YR + 24 + 9 * k, z0 + 82 - 18 * k),
                    ],
                    5,
                    m["cord"],
                    5,
                    2,
                )
            )
            p.append(
                slab(
                    "lead_plug",
                    474,
                    496,
                    YR + 17 + 9 * k,
                    YR + 31 + 9 * k,
                    z0 + 74 - 18 * k,
                    z0 + 90 - 18 * k,
                    m["ivory"],
                    1.5,
                    1,
                )
            )
        x = X1 - 40
        p.append(
            geo.tube(
                "cord",
                [
                    (x, y + 6, z0 + 60),
                    (x - 10, y + 60, z0 + 96),
                    (X1 + 14, YR + 30, z0 + 70),
                    (X1 + 18, YR + 34 + 5 * i, 400),
                    (X1 + 8, YR + 30 + 5 * i, 230),
                ],
                5,
                m["cord"],
                5,
                2,
            )
        )
    return p


def parts(m, arts):
    p = {
        "power_rails": rails(m, arts),
        "shelf": shelf(m, arts),
        "pci_1": pci(m, arts, PCI1, True),
        "pci_2": pci(m, arts, PCI2, False),
        "bracket": distribution(m),
        "power_cables": cables(m),
        "mains": mains(m),
    }
    p |= {f"subrack_{i + 1}": subrack(m, i) for i in range(4)}
    p |= {f"supply_{i + 1}{j + 1}": supply(m, arts, i, j) for i in range(4) for j in range(3)}
    return p | {f"ac_{i + 1}": ac_box(m, arts, i) for i in range(2)}
