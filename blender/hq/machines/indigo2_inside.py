"""Sheet metal, drives, power supply and cables inside the Indigo2. Places: indigo2_layout.py and photos of the opened machine; what the
photos hide is listed as an estimate in indigo2.sources.md, "Inside".
"""

from machines import dl380g9_kit as kit
from machines import indigo2_layout as lay
from machines.dc5800_units import bx, pic
from machines.indigo2_boards import Kit

BOX = (-217.0, -112.0, -212.0, -131.0, 9.6, 117.0)  # sheet box round the front fan
FRONT = -209.0
TRAY = (-68.0, 85.6)
PLUGS = -2.0  # upright plate with the sockets of the drives
X, Z = (1, 0, 0), (0, 0, 1)


def chassis(m, arts):
    """Floor, front plate, fan box, the right-hand drive bay, frame of the card cage."""
    g = m["zinc"]
    out = [kit.block("floor2", -217.0, 214.0, -211.0, 220.0, 7.2, 8.4, g)]
    a, b, c, d, lo, hi = BOX
    out += [
        kit.block("box", a, b, c, c + 1.0, lo, hi, g, 0.4),
        kit.block("box", b - 1.0, b, c + 1.0, -166.0, lo, hi, g),
        kit.sheet("boxtop", [(a, c + 0.5), (-150.0, c + 0.5), (a, -145.0)], [], hi, hi - 1.0, g, axis="z"),
        kit.block("boxedge", a, a + 5.0, d - 14, d, hi - 1.0, hi, g),
        kit.block("boxedge", a, a + 1.0, d - 3.0, d, lo, hi - 1, g),
        kit.block("boxedge", a, a + 1.0, c + 1, d - 3, lo, 11.0, g),
        kit.block("boxedge", a, a + 1.0, c + 1, d - 3, 115.0, hi - 1, g),
    ]
    holes = [
        kit.rect(-94.0, -83.6, 99.0, 108.6),
        kit.disc(-85.0, 91.5, 6.2, 20),
        kit.disc(-82.0, 74.7, 4.9, 18),
        kit.rect(-93.0, -82.0, 38.0, 48.0, 1.5, 2),
    ]
    out.append(
        kit.sheet("middle", kit.rect(-112.0, TRAY[0] - 0.6, 8.4, 116.0), holes, FRONT, FRONT + 1.0, g, back=True)
    )
    out.append(kit.block("tab2", -92.0, -83.0, FRONT - 3.0, FRONT + 0.4, 36.6, 38.0, g, 0.3))
    out.append(
        kit.sheet(
            "middle",
            kit.rect(TRAY[1] + 0.6, 98.0, 8.4, 118.0),
            [kit.rect(90.0, 93.6, 91.0, 113.0)],
            FRONT,
            FRONT + 1.0,
            g,
            back=True,
        )
    )
    x0, x1 = 97.0, 214.0
    out += [
        kit.block("wall", 88.0, 89.0, FRONT + 1, 10.0, 8.4, 117.0, g),
        kit.block("walltop", 88.0, 97.0, FRONT + 1, 10.0, 117.0, 118.0, g),
        kit.block("wall", 96.0, x0, FRONT + 1, 10.0, 8.4, 117.0, g),
        kit.block("shelf", x0, 116.0, FRONT + 6, PLUGS, 73.0, 74.0, g),
        kit.block("shelf", 184.0, x1, FRONT + 6, PLUGS, 73.0, 74.0, g),
        kit.block("shelf", 116.0, 184.0, -84.0, PLUGS, 73.0, 74.0, g),
        kit.block("socketplate", x0, x1, PLUGS, PLUGS + 1.0, 8.4, 116.0, g),
        kit.sheet(
            "sidewall",
            [(FRONT + 6, 8.4), (FRONT + 6, 88.0), (-150.0, 96.0), (3.0, 116.0), (3.0, 8.4)],
            [],
            x1 + 1,
            x1,
            g,
            axis="x",
            back=True,
        ),
    ]
    a, b = lay.L + 18.0, -209.5
    out += [  # frame of the card cage
        kit.block("beam", a, b, BOX[3], 219.0, 112.4, 116.4, g, 0.5),
        kit.block("post", a, a + 1.0, 196.0, 219.0, 8.4, 112.4, g),
        kit.block("post", a, b, BOX[3], BOX[3] + 1.0, 8.4, 112.4, g),
        kit.block("beam", a, 90.0, 209.0, 219.6, 116.4, 117.4, g, 0.4),
        kit.block("sill", a, a + 1.0, BOX[3], 196.0, 8.4, 11.0, g),
    ]
    k = Kit(arts)
    wide, high = BOX[3] - BOX[2] - 4.0, BOX[5] - BOX[4] - 3.4
    pic(k, "boxside", (BOX[0], (BOX[2] + BOX[3]) / 2 - 1, 63.0), (0, -1, 0), Z, wide, high)
    pic(k, "boxside", (BOX[0] + 0.4, (BOX[2] + BOX[3]) / 2 - 1, 63.0), (0, 1, 0), Z, wide, high)
    for z in (95.0, 40.0):
        pic(k, "plugplate", (155.6, PLUGS - 0.1, z), X, Z, 114, 34)
        socket(k, 155.6, PLUGS, z)
    k.at(-121.7, BOX[2], 58.4).tube([(3.6, 0.2), (3.6, -0.8), (2.2, -1.0)], "slot", "y", 16)
    k.at(-121.7, BOX[2], 58.4).tube([(2.2, -0.9), (1.6, -1.9), (0.3, -2.3)], "ivoryd", "y", 12)
    for x, z in ((-120.0, 98.0), (92.0, 85.0), (92.0, 115.0)):
        k.at(x, FRONT - (3.4 if x < 0 else 0.6), z).box(2.6, 0.6, 2.6, "steeld", floor=True)
    return [*out, k.make("bits_chassis", m["inside"])]


def socket(k, x, y, z):
    """Socket of a drive with its two guide holes, facing the front."""
    bx(k, x - 26, x + 26, y - 5.0, y - 0.1, z - 4.0, z + 4.0, "steel")
    bx(k, x - 22, x + 22, y - 5.1, y - 5.0, z - 2.0, z + 2.0, "slot")
    for s in (-1, 1):
        bx(k, x + s * 33 - 2.6, x + s * 33 + 2.6, y - 0.4, y - 0.1, z - 2.6, z + 2.6, "slot")


def side(m, arts):
    """Panel before the card slots; it folds down on its lower edge."""
    g = m["zinc"]
    x, y0, y1, z0, z1 = -219.0, -128.4, 194.4, 14.0, 117.2
    out = [kit.block("hatch", x, x + 1.0, y0, y1, z0, z1, g)]
    out.append(kit.block("hatchlip", x - 0.2, x + 12.0, y0 + 0.5, y1 - 0.5, z1, z1 + 1.0, g))
    for y in (-60.0, -14.0):
        out.append(kit.block("bead", x - 3.4, x + 0.2, y - 9, y + 9, z0 + 6, z1 - 8, g, 2.6, 3))
    k = Kit(arts)
    mid, high = (y0 + y1) / 2, (z0 + z1) / 2
    pic(k, "hatch", (x - 0.1, mid, high), (0, -1, 0), Z, y1 - y0, z1 - z0)
    pic(k, "hatch", (x + 1.1, mid, high), (0, 1, 0), Z, y1 - y0, z1 - z0)
    for y in (y0 + 24, y1 - 24):
        pic(k, "lift", (x + 6.0, y, z1 + 1.1), (0, -1, 0), (1, 0, 0), 20, 7.7)
    return [*out, k.make("bits_hatch", m["inside"])]


def tray(m, arts):
    """Tray of the 5 1/4 inch drive: the punched front with its two captive screws, side rails, floor, plate with the socket."""
    g = m["zinc"]
    a, b = TRAY
    out = [
        kit.sheet("grille", kit.rect(a, b, 9.0, 73.0), [], FRONT - 0.6, FRONT + 0.6, g, back=True),
        kit.block("trayfloor", a, -26.0, FRONT + 0.6, PLUGS, 73.0, 74.0, g),
        kit.block("trayfloor", 44.0, b, FRONT + 0.6, PLUGS, 73.0, 74.0, g),
        kit.block("trayfloor", -26.0, 44.0, -76.0, PLUGS, 73.0, 74.0, g),
        kit.block("trayfloor", -26.0, 44.0, FRONT + 0.6, -160.0, 73.0, 74.0, g),
        kit.block("trayplate", a, b, PLUGS, PLUGS + 1.0, 60.0, 116.0, g),
        kit.block("traywall", b - 1.0, b, FRONT + 4, PLUGS, 74.0, 116.0, g),
        kit.block("traywall", a, a + 1.0, FRONT + 4, PLUGS, 74.0, 116.0, g),
        kit.block("trayrail", -78.0, a, FRONT + 1.2, PLUGS + 1, 116.0, 117.4, g, 0.4),
        kit.block("trayrail", -78.0, -77.0, FRONT + 1.2, PLUGS + 1, 74.0, 116.0, g),
        kit.block("trayrear", a, b, PLUGS + 1, PLUGS + 10.0, 115.0, 116.0, g),
    ]
    k = Kit(arts)
    pic(k, "grille", (8.0, FRONT - 0.7, 38.0), X, Z, 152, 48.6)
    pic(k, "plugplate", (8.8, PLUGS - 0.1, 95.0), X, Z, 146, 40)
    pic(k, "airtray", (9.0, -118.0, 73.6), X, (0, 1, 0), 70, 84)
    socket(k, 8.8, PLUGS, 88.0)
    k3 = Kit(arts, (0, 0, 0), ((1, 0, 0), (0, 0, 1), (0, -1, 0)))  # facing the front
    for x in (-56.6, 63.0):
        k3.at(x, 66.0, -FRONT + 0.7).tube(
            [(5.4, 0), (5.4, 1.2), (4.2, 1.2), (4.2, 3.6), (3.4, 4.4), (0.5, 4.4)], "steel", "z", 16
        )
        k3.at(x, 66.0, -FRONT + 5.15).box(4.6, 1.1, 0.06, "slot")
        k3.at(x, 66.0, -FRONT + 5.15).box(1.1, 4.6, 0.06, "slot")
    return [*out, k.make("bits_tray", m["inside"]), k3.make("bits_trayscrew", m["inside"])]


def cdrom(m, arts):
    """Body of the CD-ROM drive behind its closed front, with the ribbon at its rear."""
    k = Kit(arts)
    bx(k, -62.4, 79.4, -205.4, -36.0, 79.8, 119.6, "cdtop", "cdlabel")
    bx(k, -62.0, 79.0, -36.0, -33.0, 82.0, 117.0, "slot")
    k.at().twist(
        [(-22, -34, 92), (-22, -24, 94), (-18, -16, 100), (-6, -12, 96), (4, -9, 90)],
        [(1, 0, 0)] * 5,
        40.0,
        "ribbon",
        3,
    )
    for i in range(3):
        k.at().wire(
            [(44 + 3 * i, -34, 92), (43 + 3 * i, -22, 100), (30, -14, 99), (28 - 2 * i, -9, 91)], 0.8, "grey", 5
        )
    return [k.make("bits_cdrom", m["inside"])]


def disk(m, arts, upper):
    """3 1/2 inch disk on its sled; the lower one is the black, taller kind with a blank front."""
    k = Kit(arts)
    z = 76.6 if upper else 16.5
    x0, x1 = 104.0, 206.0
    bx(k, x0 - 4.0, x1 + 4.0, -200.0, -44.0, z, z + 1.0, "steel")
    for x in (x0 - 4.0, x1 + 3.0):
        bx(k, x, x + 1.0, -198.0, -44.0, z + 1.0, z + 7.0, "steel")
    k.at(158.0, -208.0, z - 1.6).box(56.0, 8.0, 2.6, "yellow", floor=True, taper=0.4)
    k.at(158.0, -201.0, z - 1.4).box(22.0, 12.0, 2.4, "yellow", floor=True)
    if upper:
        bx(k, x0, x1, -205.0, -58.0, z + 3.0, z + 5.0, "pcbd")
        bx(k, x0, x1, -205.0, -58.0, z + 5.2, z + 15.0, "drive")
        k.at((x0 + x1) / 2, -131.5, z + 15.0).box(x1 - x0, 147.0, 12.6, "disktop", top="disklabel", taper=1.0)
        k.at(182.0, -205.6, z + 2.6).box(14.0, 1.4, 4.4, "gold", floor=True)
    else:
        bx(k, x0, x1, -205.0, -58.0, z + 3.0, z + 43.0, "drive")
        bx(k, x0 + 14, x1 - 12, -205.4, -205.0, z + 11.0, z + 13.4, "slot")
        for i in range(6):
            bx(k, x0 + 18 + 12 * i, x0 + 26 + 12 * i, -205.3, -205.0, z + 5.6, z + 7.4, "slot")
        bx(k, 193.0, 197.0, -205.5, -205.0, z + 7.0, z + 9.0, "pcbg")
    bx(k, 126.0, 186.0, -58.0, -52.0, z + 4.0, z + 13.0, "slot")
    y = PLUGS - 5.4
    for s in (-1, 1):
        k.at(155.6 + s * 33, y - 4, z + 18.4 if upper else 40.0).box(3.0, 10.0, 3.0, "steel", floor=True)
    k.at().twist(
        [(156, -54, z + 9), (156, -42, z + 13), (155.6, -26, z + 19), (155.6, y, z + 18.4 if upper else 40.0)],
        [(1, 0, 0)] * 4,
        42.0,
        "ribbon",
        4,
    )
    return [k.make(f"bits_disk{int(upper)}", m["inside"])]


def supply(m, arts):
    """Body of the power supply; its rear face with the fan comes from the closed model."""
    g = m["zinc"]
    x0, x1, y0, y1, z1 = 99.0, 220.0, 14.0, 189.0, 112.0
    out = [
        kit.block("psu", x0, x1, y0, y1, 11.0, z1, g, 0.8, 2),
        kit.block("psu", x0, 124.0, y1, 219.8, 11.0, z1, g, 0.5),
    ]
    out += [kit.block("psu", 124.0, x1, y1, 219.8, a, b, g, 0.5) for a, b in ((11.0, 12.0), (109.0, z1))]
    out.append(kit.block("psu", x1 - 1.0, x1, y1, 219.8, 12.0, 109.0, g))
    k = Kit(arts)
    pic(k, "psulabel", (172.0, 160.0, z1 + 0.1), X, (0, 1, 0), 84, 34)
    for i in range(12):
        bx(k, x0 - 0.1, x0, 26 + 10 * i, 32 + 10 * i, 18.0, 30.0, "slot")
    for i in range(3):
        bx(k, x0 - 9.0, x0, 126 + 28 * i - 10, 126 + 28 * i + 10, 60.0, 72.0, "white")
    return [*out, k.make("bits_psu", m["inside"])]


def power(m, arts):
    """Three short looms from the power supply to the processor board."""
    k = Kit(arts)
    for i, y in enumerate((132, 160, 188)):
        for j in range(5):
            q = y + (j - 2) * 4.2
            col = ("wred", "wyellow", "wblack", "wblack", "worange")[(i + j) % 5]
            a = 126 + 28 * i + (j - 2) * 3.6
            k.at().wire(
                [(77, q, 28.0), (77, q, 50.0), (79, (q + a) / 2, 66.0), (84, a, 66.0), (89.4, a, 66.0)], 1.1, col, 5
            )
        bx(k, 72.4, 81.6, y - 11, y + 11, 26.4, 36.0, "white")
    return [k.make("bits_power", m["inside"])]


def flat(m, arts):
    """Brown flat cable of the disk bus: from the plate of the disk bay over the power supply and down to the processor board."""
    k = Kit(arts)
    z = 113.6
    k.at().twist(
        [(155, 1.0, 108.0), (155, 4.0, z + 0.6), (155, 16.0, z + 2.6), (150, 40.0, z + 1.6), (146, 66.0, z + 0.8)],
        [(1, 0, 0)] * 5,
        78.0,
        "flex",
        4,
    )
    k.at().twist(
        [
            (185, 66.0, z),
            (140, 66.0, z),
            (104, 66.0, z + 0.6),
            (90, 66.0, z + 0.2),
            (79, 64.0, z - 9),
            (73, 58.0, z - 34),
            (70, 50.0, 70.0),
            (69, 44.0, 40.0),
        ],
        [(0, 1, 0)] * 8,
        46.0,
        "flex",
        4,
    )
    bx(k, 65.4, 72.6, 18.0, 70.0, 30.0, 41.0, "slot")
    bx(k, 126.0, 184.0, -0.8, 3.0, 104.0, 110.0, "slot")
    return [k.make("bits_flex", m["inside"])]


__all__ = ["cdrom", "chassis", "disk", "flat", "power", "side", "supply", "tray"]
