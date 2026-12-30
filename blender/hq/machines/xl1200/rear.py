"""Rear of the Symbolics XL1200: the sheet with its deep opening, the card panels in it, the lower plate and the mains parts in the plinth.

SCALED from the only photo of an XL1200's rear, with the 9U panel height as the measure; what the connectors and lights are, and their order,
from the User's Guide. That machine carried cards for a colour system in slots three to seven; ours has plain covers there."""

import geo
import ports

from machines.dim8100.live import tag
from machines.symbolics3600.shape import panhead
from machines.xl1200.dim import BACK, BAND, BOARD_Z, CARDS, DECK, FOOT, HALF, LIP, PANEL, slab, SLOT, slot, turned, WELL

T = 1.5
EDGE = HALF - 12.3
TOP = BOARD_Z + 366.7
GAP = (300.0, 416.0)  # where the panels leave room for the IMbus connectors
IO = {"d25": 480.0, "d9": 263.0, "hirose": 224.0, "d15": 180.0}
MAIN_LAMPS = {
    "fault": (TOP - 30.0, "ledred"),
    "run": (TOP - 36.0, "ledgreen"),
    "u1": (TOP - 42.0, "ledyellow"),
    "u0": (TOP - 48.0, "ledyellow"),
}
IO_LAMPS = {n: (530.0 - 4.7 * i, "ledgreen") for i, n in enumerate(("12v", "rcv", "cd", "xmt", "scsi"))}
WORD = {
    "fault": "FAULT",
    "run": "RUN",
    "u1": "U1",
    "u0": "U0",
    "12v": "+12V",
    "rcv": "RCV",
    "cd": "CD",
    "xmt": "XMT",
    "scsi": "SCSI",
}
RESET = TOP - 20.0
MAINS = (74.0, 20.0)  # x, z of the switch and of the inlet's middle
INLET = (24.0, 19.5)
SCSI = (-110.5, 15.0)


def sheet(m, opened=False):
    """Fixed rear sheet and the walls of the deep opening."""
    k = m["case"]
    x0, x1, z0, z1 = WELL
    y = BACK - 0.4
    out = [slab("rear", -EDGE, EDGE, y - T, y, z1, BAND - 0.3, k)]
    out += [slab("rear", *sorted((s * EDGE, s * x1)), y - T, y, DECK + 0.4, z1, k) for s in (-1, 1)]
    out += [slab("rear", x0 + 13, x1 - 13, y - T, y, DECK + 0.4, 50.0, k)]
    out += [slab("rear", *sorted((s * x1, s * 90)), y - T, y, DECK + 0.4, 70.6, k) for s in (-1, 1)]
    for s in (-1, 1):
        out.append(slab("well", *sorted((s * x1, s * (x1 + 1.2))), CARDS + 1, y - T, z0, z1, k))
    out.append(slab("well", x0, x1, CARDS + 1, y - T, z1, z1 + 1.2, k))
    out.append(slab("well", x0, x1, CARDS + 1, y - T, z0 - 1.2, z0, k))
    # low opening for cables, with its grey floor
    out.append(slab("low_floor", -90, 90, BACK - 92, y - T, 49.0, 50.0, m["floor"]))
    return out if opened else [*out, slab("low_back", -96, 96, BACK - 93, BACK - 92, 49, 132, m["void"])]


def lower_plate(m, arts):
    x0, x1, z0, _z1 = WELL
    y = BACK - 0.4
    out = [slab("low_plate", x0 + 0.4, x1 - 0.4, y - T, y, 71.0, z0 - 1.6, m["case"], 0.4, 1)]
    return out + panhead(m, [(-97, 92), (97, 92)], y, 6.0, 3.6, n=14, arts=arts, mat="black")


def word(m, arts, name, x, z, h=1.7):
    rect, aspect = arts["w_" + name]
    return geo.decal("d_word", h * aspect, h, (x, CARDS + 0.12, z), (-1, 0, 0), (0, 0, 1), m["decal"], rect)


def lights(m, arts, table, x, side):
    out = []
    for name, (z, mat) in table.items():
        lens = turned(
            "led",
            x + side * 5.6,
            z,
            [(1.55, CARDS - 1), (1.55, CARDS + 0.8), (1.0, CARDS + 1.6)],
            m[mat],
            10,
            False,
            True,
        )
        out += tag(f"lamp_{name}", lens)
        out.append(word(m, arts, WORD[name], x - side * 2.6, z))
    return out


def finger(m, i, z0, z1):
    """Panel of one slot, with the sprung strips along its edge as on the photo of the main board."""
    x, w = slot(i), SLOT / 2 - 0.25
    return slab("panel", x - w, x + w, CARDS - 2.5, CARDS, z0, z1, m["plate"], 0.4, 1)


def ejector(m, x, z, way):
    """White handle at an end of the panel; `way` +1 at the top."""
    y = CARDS
    pts = [
        (y, z),
        (y + 5, z + way * 1),
        (y + 17, z + way * 7),
        (y + 17, z + way * 13),
        (y + 9, z + way * 14),
        (y, z + way * 9),
    ]
    return geo.prism("ejector", pts, "x", x - 4.6, x + 4.6, m["nylon"], 1.0, 2)


def stood(obs, x, z):
    """Connectors drawn lying at the origin, stood on end in their slot."""
    for ob in obs:
        geo.move(ob, (x, 0, z), (0, 90, 0))
    return obs


def main_panel(m, arts):
    x = slot(0)
    out = [finger(m, 0, PANEL[0], GAP[0]), finger(m, 0, GAP[1], PANEL[1])]
    out += [ejector(m, x, PANEL[1] - 14, 1), ejector(m, x, PANEL[0] + 14, -1)]
    out += lights(m, arts, MAIN_LAMPS, x, 1)
    out += tag(
        "button_board",
        turned(
            "reset",
            x + 5.6,
            RESET,
            [(2.0, CARDS - 1), (2.0, CARDS + 2.6), (1.6, CARDS + 3.0)],
            m["ledred"],
            12,
            False,
            True,
        ),
    )
    out.append(word(m, arts, "RESET", x - 3.4, RESET, 1.6))
    out.append(slab("imbus", x - 6, x + 6, CARDS - 12, CARDS + 1, 308, 410, m["nylon"], 0.5, 1))
    return out


def io_panel(m, arts):
    x = slot(1)
    out = [finger(m, 1, PANEL[0], GAP[0]), finger(m, 1, GAP[1], PANEL[1])]
    out += [ejector(m, x, PANEL[1] - 14, 1), ejector(m, x, PANEL[0] + 14, -1)]
    out += lights(m, arts, IO_LAMPS, x, 1)
    out += stood(ports.dsub(m, arts, 25, 0, 0, CARDS, "d25"), x, IO["d25"])
    out += stood(ports.dsub(m, arts, 9, 0, 0, CARDS, "d9"), x, IO["d9"])
    out += stood(ports.dsub(m, arts, 15, 0, 0, CARDS, "d15", posts=False), x, IO["d15"])
    z, c = IO["hirose"], ports.circle
    ring = [
        (c(7.4, 20), CARDS),
        (c(7.4, 20), CARDS + 1.4),
        (c(5.6, 20), CARDS + 1.8),
        (c(5.6, 20), CARDS + 8.5),
        (c(4.4, 20), CARDS + 8.5),
        (c(4.4, 20), CARDS + 2),
    ]
    out.append(ports.turned("hirose", ring, m["steel"], x, z))
    out.append(ports.plate("hirose_face", c(4.4, 20), x, z, CARDS + 3, m["print"], arts["hirose"][0], (9, 9)))
    out.append(slab("imbus", x - 6, x + 6, CARDS - 12, CARDS + 1, 308, 410, m["nylon"], 0.5, 1))
    return out


def bridge(m):
    """The IMbus bridge over slots one and two, held by a dark clamp at each end."""
    x0, x1 = slot(1) - 9.5, slot(0) + 9.5
    y = CARDS + 1.4
    out = [slab("bridge", x0 + 1, x1 - 1, y, y + 26, 326, 392, m["bridge"], 1.2, 2)]
    out += [slab("bridge_clamp", x0, x1, y, y + 21, a, b, m["clamp"], 0.8, 2) for a, b in ((311, 326), (392, 407))]
    return out


def covers(m, arts):
    """Slots three to seven, the plain plate beside them, and the two rails of the card cage."""
    out = []
    for i in range(2, 7):
        x = slot(i)
        out.append(finger(m, i, PANEL[0], PANEL[1]))
        out += panhead(m, [(x, PANEL[0] + 5), (x, PANEL[1] - 5)], CARDS, 2.7, 1.6, n=9, arts=arts)
    for i in (0, 1):
        x = slot(i) + (6.4 if i else -6.6)
        out += panhead(m, [(x, PANEL[0] + 4), (x, GAP[0] - 5), (x, GAP[1] + 5)], CARDS, 2.0, 1.4, n=8)
    return out


def cage_face(m, opened=False):
    """What the card cage shows round the panels; shut, a dark sheet behind them."""
    x0, x1, z0, z1 = WELL
    a = slot(6) - SLOT / 2
    y = CARDS - 3
    out = [slab("cage_side", x0, a - 0.4, y, y + 1.5, z0, z1, m["case"])]
    out.append(slab("cage_rail", a, x1, y, y + 2.4, PANEL[1] + 0.6, z1, m["rail"]))
    out.append(slab("cage_rail", a, x1, y, y + 2.4, z0, PANEL[0] - 0.6, m["rail"]))
    return out if opened else [*out, slab("cage_dark", a, x1, y - 12, y - 11, z0, z1, m["void"])]


def plinth_face(m, arts):
    """Rear of the plinth: main switch, inlet, a dark plate, the SCSI socket."""
    k, y = m["case"], BACK
    trap = [(-FOOT, 0.6), (FOOT, 0.6), (FOOT, LIP), (HALF, DECK), (-HALF, DECK), (-FOOT, LIP)]
    ob = geo.prism("foot_b", trap, "y", y - 2, y, k)
    (xs, zs), (xi, zi), (xc, zc) = MAINS, INLET, SCSI
    hole = geo.prism("c", ports.at(ports.iec_outline(27.4, 20.2, 5.2), xi, zi), "y", y - 9, y + 9, None)
    geo.cut(ob, [hole, slab("c", xc - 33, xc + 33, y - 9, y + 9, zc - 6.5, zc + 6.5, None)], k)
    out = [ob]
    # inlet
    st = [
        (ports.iec_outline(31, 24, 5.6), y - 18),
        (ports.iec_outline(31, 24, 5.6), y + 1.8),
        (ports.iec_outline(27, 19.8, 5.2), y + 1.8),
        (ports.iec_outline(27, 19.8, 5.2), y - 16),
    ]
    out.append(ports.turned("inlet", st, m["black"], xi, zi, False, True))
    out += ports.blades(m, xi, zi, y)
    # switch: black frame with a lit rocker, its lower half in
    f = slab("mains_frame", xs - 28, xs + 28, y - 2, y + 2.4, zs - 12, zs + 12, m["black"], 0.8, 2)
    geo.cut(f, [slab("c", xs - 14.5, xs + 14.5, y - 1, y + 9, zs - 8.6, zs + 8.6, None)], m["void"])
    out.append(f)
    prof = [
        (xs - 14, y - 0.6),
        (xs - 14, y + 5.6),
        (xs - 11, y + 6),
        (xs, y + 3),
        (xs + 14, y + 1.6),
        (xs + 14, y - 0.6),
    ]
    out += tag("lamp_mains", geo.prism("rocker", prof, "z", zs - 8.2, zs + 8.2, m["rocker"], 0.5, 2))
    # the dark plate between them: its print cannot be read
    out.append(slab("foot_label", -62, -1, y - 0.5, y + 0.5, 9.6, 41, m["label"], 0.3, 1))
    # SCSI socket, 50 contacts, with its two wire clips
    out.append(slab("scsi", xc - 32.8, xc + 32.8, y - 6, y + 3.6, zc - 6.3, zc + 6.3, m["steel"], 0.8, 2))
    rect = arts["scsi"][0]
    out.append(geo.decal("d_scsi", 62, 9.0, (xc, y + 3.72, zc), (-1, 0, 0), (0, 0, 1), m["print"], rect))
    for s in (-1, 1):
        x = xc + s * 34.6
        out.append(
            geo.tube(
                "clip",
                [
                    (x, y - 1, zc - 5),
                    (x, y + 6, zc - 5),
                    (x - s * 1.5, y + 8, zc),
                    (x, y + 6, zc + 5),
                    (x, y - 1, zc + 5),
                ],
                0.7,
                m["steel"],
                6,
                3,
            )
        )
    return out


def far(m):
    """The deep opening and the dark places of the plinth, flat, for the view from a distance."""
    y = BACK + 0.3
    out = [slab("f", slot(1) - 9.5, slot(0) + 9.5, CARDS - 1, CARDS + 27, 311, 407, m["clamp"])]
    out.append(slab("f", MAINS[0] - 28, MAINS[0] + 28, y - 1, y + 1, 8, 32, m["black"]))
    out.append(slab("f", INLET[0] - 15, INLET[0] + 15, y - 1, y + 1, 8, 31, m["black"]))
    out.append(slab("f", -62, -1, y - 1, y + 0.4, 9.6, 41, m["label"]))
    return out
