"""Circuit boards inside the Xserve G4, from the places in xserveg4_layout.py."""

import geo

from machines import xserveg4_layout as lay
from machines.dc5800_units import bx, pic
from machines.gateway_boards import sheet
from machines.xserve_board import fins, kit, knob
from machines.xserve_units import plate
from machines.xserveg4_inart import chips, turned
from machines.xserveg4_kit import FLOOR, F

REAR = FLOOR - F  # inner face of the rear plate, as d


def flat(k, name, box, edge):
    x0, d0, x1, d1 = box
    sheet(k, name, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)], box, edge)


def mainboard(m, arts):
    k = kit(arts, lay.ZB)
    sheet(k, "main", list(lay.BOARD), lay.MAIN, "blue")
    for x, d, a, b, h, c in lay.CHIPS:
        k.at(x, d).box(a, b, h, "chip", z=0.1, taper=0.2, top=None if c == "chip" else c)
    for x, d, a, b, h in lay.COILS:
        k.at(x, d).box(a, b, h, "coil", z=0.1, taper=0.4)
        k.at(x, d).box(a + 1.2, b - 6, 1.4, "copper", z=0.1)
    for x, d, a, h in lay.CANS:
        k.at(x, d).box(a + 0.4, a + 0.4, 1.4, "sock", z=0.05)
        k.tube([(a / 2, 1.4), (a / 2, h - 0.5), (a / 2 - 0.5, h)], "silver", "z", 14)
        bx(k, x - a * 0.36, x + a * 0.36, d + a * 0.1, d + a * 0.32, h - 0.2, h + 0.03, "purple")
    for rows, col in ((lay.TANTALS, "goldt"), (lay.CRYSTALS, "silver"), (lay.PLUGS, "cream")):
        for x, d, a, b, h in rows:
            k.at(x, d).box(a, b, h, col, z=0.1, taper=0.2)
    for x, d, a, b, h in lay.PLUGS:
        bx(k, x - a / 2 + 1.4, x + a / 2 - 1.4, d - b / 2 + 1.8, d + b / 2 - 1.8, h + 0.08, h + 0.12, "dark")
    x, d, a, b, h = lay.CPU_PLUG
    k.at(x, d).box(a, b, h, "cream", z=0.1, taper=0.2)
    for x, d in lay.BUTTONS:
        k.at(x, d).box(5.6, 5.6, 2.6, "zinc", z=0.1)
        k.tube([(1.6, 2.6), (1.6, 3.6)], "sock", "z", 10)
    for x, d in lay.POSTS:
        k.at(x, d).tube([(4.2, 0.1), (4.2, 6.6), (2.0, 6.8), (1.8, 7.8)], "silver", "z", 14)
    for x, d in lay.SCREWS:
        k.at(x, d).tube([(3.2, 0.1), (3.0, 1.2), (1.8, 1.8)], "silver", "z", 12)
    knob(k, *lay.KNOB, 15)
    # half-AA cell lying in its black holder
    x, d, a, b = lay.BATTERY
    k.at(x, d).box(a, b, 3.0, "sock", z=0.1)
    for s in (-1, 1):
        bx(k, x - a / 2, x + a / 2, d + s * b / 2 - 2 * (s > 0), d + s * b / 2 + 2 * (s < 0), 3, 13.6, "sock")
    k.at(x, 0, 9.0).tube(
        [
            (2.4, d - b / 2 + 2.2),
            (6.9, d - b / 2 + 3.2),
            (6.9, d - 4),
            (6.95, d - 4, "cellg"),
            (6.95, d + b / 2 - 4, "cellg"),
            (3.0, d + b / 2 - 2.4, "silver"),
        ],
        "cell",
        "y",
        18,
    )
    # memory slots, their white latches open only when a module comes
    a, b = lay.DIMM_D
    for x in lay.DIMMS:
        for s in (-1, 1):
            bx(k, x + s * 2.2 - 1.2, x + s * 2.2 + 1.2, a, b, 0.1, 7.6, "sock")
        for d in (a - 3, b + 3):
            k.at(x, d).box(6.2, 6.0, 16.0, "cream", z=0.1, taper=0.5)
    for x0, d0, x1, d1 in lay.FINGERS:  # gilt edge that carries the double riser
        sheetlike(k, x0, d0, x1, d1)
    x, d, a, b, h = lay.POWER_IN
    k.at(x, d).box(a, b, h, "sock", z=0.1, taper=0.3)
    for i in range(10):
        for s in (-1, 1):
            k.at(x + s * 3.0, d + (i - 4.5) * 5.6, h + 0.12).box(3.4, 3.6, 0.04, "dark")
    # socket of the single riser
    r = lay.RISER_X[1]
    for s in (-1, 1):
        bx(k, r + 0.8 + s * 2.6 - 1.4, r + 0.8 + s * 2.6 + 1.4, 540, 640, 0.1, 9.0, "sock")
    # bodies behind the rear ports
    e = REAR - 1.2
    for x0, x1, d, z in (
        (94.5, 110.0, 21, 13.4),
        (-10.4, -3.8, 14, 13.8),
        (-20.4, -13.8, 14, 13.8),
        (30.2, 42.2, 14, 9.4),
        (10.2, 22.2, 14, 9.4),
        (46.5, 53.5, 10, 8.0),
    ):
        bx(k, x0, x1, e - d, e, 0.1, z, "zinc")
    bx(k, -64.4, -33.6, e - 12, e - 1, 0.1, 12.0, "sock")
    return [k.make("bits_main", m["inside"])]


def sheetlike(k, x0, d0, x1, d1):
    bx(k, x0, x1 - 0.5, d0, d1, -1.6, 0.0, "blue")
    n = int((d1 - d0) / 1.8)
    for i in range(n):
        d = d0 + (i + 0.5) * (d1 - d0) / n
        bx(k, x0 + 0.4, x1 - 4, d - 0.55, d + 0.55, 0.0, 0.06, "gold")


def processor(m, arts):
    """Processor module: two PowerPC 7455 with bare dies, two cache chips and the regulator; it plugs in from above."""
    k = kit(arts, lay.CPU_Z)
    sheet(k, "cpu", list(lay.CPU), lay.CPU_BOX, "cyan")
    for x, d in lay.CORES:
        k.at(x, d).box(28.4, 28.4, 1.6, "ceramic", z=0.6, top="ppc")
        k.at(x, d).box(8.2, 9.0, 0.9, "die", z=2.2)
    for x, d in lay.CACHE:
        k.at(x, d).box(12.6, 20.2, 1.4, "chip", z=0.1, taper=0.2)
    for x, d in lay.FETS:
        k.at(x, d).box(10.0, 8.6, 2.4, "chip", z=0.1, taper=0.3)
        k.at(x, d - 5.4).box(8.8, 2.4, 1.0, "tin", z=0.1)
    for x, d in lay.TORUS:
        k.at(x, d).box(8.6, 14.0, 6.4, "torus", z=0.1, taper=1.6)
        for i in (-1, 0, 1):
            k.at(x, d + 4.2 * i).box(9.6, 1.6, 7.0, "copper", z=0.1, taper=1.2)
    k.at(*lay.CPU_CAN).tube([(4.9, 0.1), (4.9, 8.0), (4.4, 8.5)], "sock", "z", 16)
    for i, (x, d) in enumerate(lay.CPU_TANTS):
        a, b = (3.2, 7.0) if i < 2 or 5 < i < 12 else (7.0, 3.4)
        k.at(x, d).box(a if i != 12 else 6.4, b, 2.8, "goldt", z=0.1, taper=0.2)
    for x, d in lay.CPU_SCREWS:
        k.at(x, d).tube([(4.4, 0.05), (4.4, 0.6), (2.4, 0.6)], "silver", "z", 16)
    x, d, a, b, _ = lay.CPU_PLUG
    bx(k, x - a / 2 + 1, x + a / 2 - 1, d - b / 2 + 1, d + b / 2 - 1, -2.3, -1.6, "cream")
    return [k.make("bits_cpu", m["inside"])]


def cooler(m, arts):
    """One aluminium cooler for both processors under a pale plate: three captive screws, the warning of a hot part."""
    k = kit(arts)
    x0, d0, x1, d1 = lay.SINK
    z0, z1 = lay.SINK_Z
    lo = (x0, d0, 58.0, d1 - 8)  # the fins stop beside the regulator
    bx(k, lo[0], lo[2], lo[1], lo[3], z0, z0 + 5.0, "finl")
    fins(k, lo, z0 + 5.0, z1 - 1.0, 40, "finl", 0.9)
    plate(k, [(x0, d0), (x1, d0), (x1, d1), (x0, d1)], z1 - 1.0, z1, "coverg")
    bx(k, x0, x0 + 1, d0, d1, z1 - 7, z1 - 1, "coverg")
    bx(k, x1 - 1, x1, d0, d1, z1 - 7, z1 - 1, "coverg")
    for x, d in lay.CPU_SCREWS:
        k.at(x, d, z1).tube(
            [
                (7.0, 0.02),
                (6.4, 0.3),
                (5.6, 0.3, "steeld"),
                (5.6, 0.08, "dark"),
                (3.2, 0.08, "silver"),
                (3.2, 0.5, "silver"),
                (2.6, 0.8, "silver"),
            ],
            "coverg",
            "z",
            18,
        )
        k.at(x, d, z1 + 0.82).box(3.6, 0.8, 0.03, "dark")
        k.at(x, d, z0).tube([(3.0, -2.6), (3.0, 0.0)], "silver", "z", 10)
    pic(k, "heat", (70, 480, z1 + 0.03), (0, -1, 0), (1, 0, 0), 24, 20.8)
    return [k.make("bits_sink", m["inmetal"])]


def memory(m, arts):
    k = kit(arts, lay.ZB)
    mid = sum(lay.DIMM_D) / 2
    for x in lay.DIMMS:
        k.at(x, mid).box(1.2, 133.2, 31.6, "green", z=2.4, floor=True)
        for s in (-1, 1):
            pic(k, "dimm", (x + s * 0.62, mid, 18.3), (0, s, 0), (0, 0, 1), 133.3, 31.7)
            for i in range(8):
                q = 9 + 14.6 * i + (5 if i > 3 else 0) + 5.5 - 66.7
                bx(
                    k,
                    x + s * 0.65 - (s < 0) * 1.0,
                    x + s * 0.65 + (s > 0) * 1.0,
                    mid + q - 5.5,
                    mid + q + 5.5,
                    10.2,
                    28.2,
                    "chip",
                )
    return [k.make("bits_ram", m["inside"])]


def riser(m, arts, i):
    """Upright card that turns the slots on their side: two for PCI at the left, one for AGP or PCI beside the power supply."""
    k = kit(arts)
    x = lay.RISER_X[i]
    d0, d1 = lay.RISER_D
    z0, z1 = (4.0, 40.2) if i == 0 else (7.4, 39.4)
    name = f"riser{i + 1}"
    col = "blue" if i == 0 else "green"
    bx(k, x - 0.8, x + 0.8, d0, d1, z0, z1, col)
    pic(k, name, (x + 0.83, (d0 + d1) / 2, (z0 + z1) / 2), (0, 1, 0), (0, 0, 1), d1 - d0, z1 - z0)
    pic(k, name, (x - 0.83, (d0 + d1) / 2, (z0 + z1) / 2), (0, -1, 0), (0, 0, 1), d1 - d0, z1 - z0)
    names = ("fc", "lan") if i == 0 else ("video",)
    for n in names:
        z = lay.CARD_Z[n] + 0.8
        bx(k, x - 13.0, x - 0.8, d0 + 2, d1 - 2, max(z - 4.3, 1.3), z + 4.3, "slotw")
        bx(k, x - 13.05, x - 12.9, d0 + 6, d1 - 6, z - 1.1, z + 1.1, "dark")
    if i == 0:  # its own socket grips the gilt edge of the logic board
        for s in (-1, 1):
            z = lay.ZB - 0.8 + s * 2.4
            bx(k, x + 0.8, x + 12.0, d0 + 26, d0 + 131 - 1, z - 1.3, z + 1.3, "sock")
    return [k.make("bits_riser", m["inside"])]


def card(m, arts, name):
    """Option card behind its bracket, its edge in the riser's slot. The straight top view shows the solder sides of both cards, and PCI
    leaves no other way with the edge at the right: so it is drawn with its parts up and then turned over."""
    b, z = lay.CARDS[name], lay.CARD_Z[name]
    k = kit(arts, z)
    x0, d0, x1, d1 = b
    edge = "teal" if name == "lan" else "green"
    flat(k, name, b, edge)
    e = turned(name, lay.RISER_X[1 if name == "video" else 0] - 6.0)
    bx(k, e, x0, d0 + 8, min(d0 + 86, lay.RISER_D[1] - 6), -1.5, -0.1, edge)
    for i in range(38):
        d = d0 + 10 + 2 * i
        if d < lay.RISER_D[1] - 8:
            bx(k, e + 0.6, x0 + 0.4, d - 0.6, d + 0.6, -0.1, -0.02, "gold")
    for x, d, a, w, h, c in chips(name):
        k.at(x, d).box(a, w, h, "chip", z=0.1, taper=0.2, top=None if c == "chip" else c)
    for x, d in ((x1 - 8, d0 + 10), (x1 - 8, d1 - 40), (x0 + 12, d1 - 30)):
        k.at(x, d).tube([(3.0, 0.1), (3.0, 5.0), (2.6, 5.4)], "silver", "z", 12)
    if name == "fc":  # tin cages behind the two sockets
        for u in (113.6, 133.4):
            x = turned(name, -u)
            bx(k, x - 6.8, x + 6.8, d1 - 34, d1 + 0.6, 0.1, 9.6, "zinc")
        k.at(-140, 632, 2.6).box(30, 30, 3.0, "sock")
        fins(k, (-155, 617, -125, 647), 5.0, 10.0, 10, "sock", 1.2)
    elif name == "lan":
        x = turned(name, -127.5)
        bx(k, x - 7.8, x + 7.8, d1 - 16, d1 + 0.6, 0.1, 11.6, "zinc")
    else:
        for u, w, h in ((-83.5, 31, 9.4), (-56, 13, 11), (-27.5, 30, 10.0)):
            x = turned(name, -u)
            bx(k, x - w / 2, x + w / 2, d1 - 13, d1 + 0.4, 0.1, h, "slotw" if u == -83.5 else "sock")
        k.at(52, 624, 2.2).box(38, 38, 3.0, "finl")
        fins(k, (33, 605, 71, 643), 5.0, 10.0, 13, "finl", 1.0)
    return [geo.move(k.make(f"bits_{name}", m["inside"]), (0, 0, 0), (0, 180, 0), ((x0 + x1) / 2, 0, z))]


def interconnect(m, arts):
    """Drive interconnect board: a strip behind the bays, cut out round the two blowers."""
    k = kit(arts, lay.LINK_Z)
    sheet(k, "link", list(lay.LINK), lay.LINK_BOX, "blue")
    for x in (-164.7, -54.8, 54.8, 164.7):
        bx(k, x - 32, x + 32, 247, 256, -8.0, 3.0, "sock")
        bx(k, x - 29, x + 29, 245.9, 247.1, -5.0, 0.0, "dark")
    bx(k, 156, 200, 291, 298, 0.1, 5.0, "sock")
    bx(k, 72, 117, 282, 289, 0.1, lay.BRIDGE_Z - lay.LINK_Z - 1.8, "cream")
    bx(k, -127, -77, 264, 272, 0.1, 9.0, "sock")
    bx(k, -146, -132, 264, 272, 0.1, 7.0, "cream")
    for x, d in ((-184, 268), (-60, 262), (128, 262)):
        k.at(x, d).tube([(3.4, 0.1), (3.2, 1.2), (1.8, 1.8)], "silver", "z", 12)
    for x, d in ((-170, 266), (100, 268), (170, 270), (10, 264)):
        k.at(x, d).box(9, 7, 1.4, "chip", z=0.1, taper=0.2)
    bx(k, 135, 152, 293, 300, 0.1, 10.0, "cream")
    return [k.make("bits_link", m["inside"])]


def bridge(m, arts):
    """ATA controller board, plugged across the interconnect and the logic board; two white clips draw it out."""
    k = kit(arts, lay.BRIDGE_Z)
    flat(k, "bridge", lay.BRIDGE, "cyan")
    k.at(94.5, 324).box(22, 16, 2.2, "chip", z=0.1, taper=0.2, top="ata")
    for d in lay.CLIPS:
        bx(k, 72, 117, d - 3, d + 3, -4.4, -1.6, "cream")
        k.at().wire(
            [(67.5, d, -12), (67.5, d, 2), (72, d, 6.4), (95, d, 8.0), (124, d, 6.4), (129, d, 2), (129, d, -12)][::1],
            2.0,
            "white",
            6,
        )
        for x in (67.6, 128):
            k.at(x, d).box(5, 8, 5, "white", z=2.6, taper=0.6, floor=True)
    return [k.make("bits_bridge", m["inside"])]


def panel(m, arts):
    k = kit(arts, lay.PANEL_Z)
    sheet(k, "panel", list(lay.PANEL), lay.PANEL_BOX, "blue")
    bx(k, -125, -81, 44.5, 52, 0.1, 7.6, "sock")
    bx(k, -147, -133, 41, 51, 0.1, 6.6, "cream")
    k.at(-172, 34).box(12, 12, 1.4, "chip", z=0.1, taper=0.2)
    bx(k, -158.4, -144.6, 12.0, 27, 0.1, 6.4, "zinc")
    for q in (-204.56, -171.4):
        k.at(q, 20.5).box(6, 5, 5.0, "sock", z=0.1)
    return [k.make("bits_panel", m["inside"])]
