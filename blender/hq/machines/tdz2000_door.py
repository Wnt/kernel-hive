"""Front door of the TDZ 2000 with its Z emblem, and the fascia behind it: CD-ROM drive, diskette drive, two slotted blanks and the sill with
the Standby button. Tower frame of tdz2000_dim.py."""

import math

import geo

from machines import tdz2000_dim as dim
from machines import tdz2000_front as front
from machines.dim8100_live import tag
from machines.dl380g9_kit import block, disc, pic, rect, sheet
from machines.tdz2000_dim import DOOR_LINE, NOTCH, OPEN_X, OPEN_Z, OVAL, door_top, grid, round_in, spread, swell

W = 68.5  # half width of the raised middle
FACE = 9.0  # depth of the drive fronts behind the frame
CD = (476.8, 518.2)
FD = (447.0, 475.6)
BLANKS = ((404.6, 445.8), (362.4, 403.6))
DRIVE_X = 73.2
SLOT = (-66.0, 66.0, 493.5, 514.0)  # opening of the CD tray
HINGE = (0.0, 300.0, 806.0)  # turning point and way of the door's single movement, chosen so that it clears the frame
AWAY = (0.0, 172.0, -576.0)


def crest(x):
    """Upper edge of the raised middle: it follows the emblem at a distance."""
    return OVAL[1] - 45.5 * math.sqrt(max(0.0, 1 - (x / 75.5) ** 2))


def bottom(x):
    return DOOR_LINE + 0.2 - 4.0 * max(0.0, 1 - (x / front.SCOOP) ** 2)


def leaf(m):
    """The door itself: a flat leaf with notched shoulders, and its raised middle."""
    k = m["blue"]
    a, n = OPEN_X - 0.9, NOTCH - 0.9
    xs = spread(-front.SCOOP, front.SCOOP, 10)
    pts = [
        (-a, DOOR_LINE + 0.2),
        *[(x, bottom(x)) for x in xs],
        (a, DOOR_LINE + 0.2),
        (a, OPEN_Z - 0.9),
        (n, OPEN_Z - 0.9),
    ]
    pts += [(x, door_top(x)) for x in spread(n, -n, 12)] + [(-n, OPEN_Z - 0.9), (-a, OPEN_Z - 0.9)]
    out = [geo.prism("door", pts, "y", 0.0, 6.0, k, 1.3, 2)]
    for s in (-1, 1):  # the groove beside the raised middle goes on from the lower panel and tapers out
        wedge = [(s * 66.0, 316.0), (s * 79.0, 316.0), (s * 74.0, 380.0), (s * 70.2, 456.0), (s * 66.0, 456.0)]
        geo.cut(out[0], [geo.prism("s", wedge if s > 0 else wedge[::-1], "y", -4.0, 4.6, None)], m["blue"])
    cols = [1.0, 0.993, 0.98, 0.957, 0.9, 0.75, 0.55, 0.35, 0.17]
    cols = [-c for c in cols] + [0.0] + cols[::-1]
    rows = []
    for t in (0.0, 0.01, 0.12, 0.25, 0.4, 0.55, 0.7, 0.83, 0.92, 0.965, 0.985, 0.995, 1.0):
        row = []
        for c in cols:
            x = c * W
            lo, hi = bottom(x), crest(x)
            z = lo + (hi - lo) * t
            f = swell(z) + 2.2 * (1 - c * c)
            f *= round_in(W - abs(x), 3.0) * round_in(hi - z, 2.6) * (0.85 + 0.15 * round_in(z - lo, 1.5))
            row.append((x, -max(f, 0.0) + (0.4 if f <= 0.01 else 0), z))
        rows.append(row)
    rows.insert(0, [(x, 1.0, z) for x, _y, z in rows[0]])
    out.append(grid("door_mid", rows, k, (0, -1, 0), angle=40))
    return out


def door(m, arts):
    x, z, a, b = OVAL
    out = leaf(m)
    rim = [(math.cos(math.pi * i / 24), math.sin(math.pi * i / 24)) for i in range(48)]
    halo = [[(x + (a + d) * c, y, z + (b + d) * s) for c, s in rim] for d, y in ((4.0, -0.2), (1.0, 0.0), (0.0, -1.2))]
    out.append(grid("halo", halo, m["blue"], (0, -1, 0), True))
    out.append(dim.oval("emblem", x, z, a, b, 0.0, 4.6, m, arts["z"][0], 2.0, 1.8, 48))
    lean = (swell(368.0) - swell(348.0)) / 20.0
    y = -swell(358.0) - 1.9
    r = arts["swatch"]["ring"]
    out.append(dim.oval("badge_ring", 0, 358.0, 24.4, 10.4, y + 0.5, 0.9, m, (*r, *r), 0.0, 0.4, 32, -lean))
    out.append(dim.oval("badge", 0, 358.0, 23.3, 9.4, y, 1.7, m, arts["model"][0], 0.5, 0.6, 32, -lean))
    return tag("door_front", *out)


# --- behind the door ------------------------------------------------------------------------------------------


def blank(m, z0, z1):
    holes = [rect(-59.4 + 6.6 * i, -56.4 + 6.6 * i, z0 + 6.5, z1 - 6.5, 1.4, 2) for i in range(19)]
    return [sheet("blank", rect(-DRIVE_X, DRIVE_X, z0, z1, 1.0, 1), holes, FACE, FACE + 3, m["bay"])]


def cdrom(m, arts):
    """Front of the CD-ROM drive: (what stays, tray, button). The tray runs out through a real opening."""
    k, y = m["drive"], FACE - 1.0
    x0, x1, z0, z1 = SLOT
    eject, wheel = rect(52.6, 64.6, 479.6, 485.2, 0.8), rect(-52.0, -38.0, 480.0, 486.4, 2.6, 3)
    holes = [
        rect(x0, x1, z0, z1, 1.0, 1),
        eject,
        wheel,
        disc(-62.0, 483.0, 2.1, 14),
        disc(30.5, 486.0, 0.7, 8),
        rect(38.0, 42.6, 481.6, 484.6),
    ]
    stay = [
        sheet("cdface", rect(-DRIVE_X, DRIVE_X, *CD, 1.0, 1), holes, y, y + 4, k),
        block("cdback", -56, 66, y + 3, y + 4, 478.6, 487.4, m["driveb"]),
        geo.cylinder("phones", 2.0, y + 1.6, y + 3, "y", m["void"], (-62.0, 483.0), 14),
        geo.cylinder("wheel", 7.4, 480.2, 486.2, "z", m["driveb"], (-45.0, y + 6.4), 22, 0.5),
        pic(m, arts, "eject", 56.6, 60.6, 486.6, 490.4, y - 0.05),
        *tag("lamp_cd", block("lamp", 38.2, 42.4, y + 0.3, y + 3, 481.8, 484.4, m["glass_cd"], 0.3)),
    ]
    well = block("fill_well", x0 - 1.5, x1 + 1.5, y + 4.2, y + 146, z0 - 2.2, z1 + 2.2, m["black"])
    geo.cut(well, [block("s", x0 - 0.1, x1 + 0.1, y - 2, y + 144, z0 - 0.4, z1 + 0.4, None)], m["void"])
    lid = block("trayface", x0 + 0.7, x1 - 0.7, y - 0.9, y + 3, z0 + 0.6, z1 - 0.6, k, 0.7, 2)
    deck_z = z0 + 8.5
    cy = y + 74.0
    deck = block("fill_deck", x0 + 3, x1 - 3, y + 2.8, y + 141, z0 + 3.4, deck_z, m["driveb"], 0.6)
    geo.cut(deck, [geo.cylinder("s", 60.4, deck_z - 1.9, deck_z + 3, "z", None, (0, cy), 48)], m["driveb"])
    geo.cut(deck, [geo.cylinder("s", 41.0, deck_z - 2.9, deck_z + 3, "z", None, (0, cy), 36)], m["driveb"])
    hole = [(16 * math.cos(q), cy + 16 * math.sin(q)) for q in (math.pi * i / 10 for i in range(10, 21))]
    hole += [(16.0, cy + 62), (-16.0, cy + 62)]
    geo.cut(deck, [geo.prism("s", hole, "z", z0 - 1, deck_z + 3, None)], m["void"])
    button = block("eject", 52.9, 64.3, y - 0.9, y + 3, 479.9, 484.9, m["driveb"], 0.7, 2)
    return [*stay, well], [lid, deck], [button]


def floppy(m, arts):
    """Diskette drive in the bay below, with the TDZ plate at its right end: (what stays, button)."""
    y, k = FACE - 0.6, m["drive"]
    x0, x1 = -70.4, 31.2
    z0, z1 = FD[0] + 1.0, FD[1] - 1.2
    hole = [
        rect(x0 + 6.0, x1 - 6.0, 461.4, 465.2, 0.5),
        rect(x0 + 32, x1 - 27, 456.6, 461.4),
        rect(x1 - 24.6, x1 - 11.4, 450.6, 455.6),
    ]
    mouth = [p for p in rect(x0 + 6.0, x1 - 6.0, 461.4, 465.2)]
    grip = [(x0 + 32, 461.4), (x0 + 32, 456.6), (x1 - 28, 456.6), (x1 - 28, 461.4)]
    mouth = [mouth[0], *grip, mouth[1], mouth[2], mouth[3]]
    lamp = rect(x0 + 8.0, x0 + 12.4, 452.0, 454.6)
    fascia = [rect(x0 - 0.4, x1 + 0.4, z0 - 0.4, z1 + 0.4)]
    out = [
        sheet("fdbay", rect(-DRIVE_X, DRIVE_X, *FD, 1.0, 1), fascia, FACE, FACE + 3, m["bay"]),
        sheet("fdface", rect(x0, x1, z0, z1, 0.8, 1), [mouth, hole[2], lamp], y, y + 4, k),
        block("fdback", x0 + 1, x1 - 1, y + 6, y + 7, z0 + 1, z1 - 1, m["void"]),
        block("fddoor", x0 + 6.4, x1 - 6.4, y + 2.6, y + 3.6, 461.0, 465.6, m["driveb"]),
        *tag("lamp_fd0", block("lamp", x0 + 8.2, x0 + 12.2, y + 0.3, y + 3, 452.2, 454.4, m["glass_fd"], 0.3)),
    ]
    out.append(block("plate", 33.6, 70.4, FACE - 0.7, FACE + 1, FD[0] + 0.8, FD[1] - 8.0, m["blue"], 0.8, 2))
    out.append(pic(m, arts, "number", 41.8, 61.8, 448.6, 454.6, FACE - 0.78))
    out.append(dim.oval("tdz", 52.2, 465.4, 19.3, 10.1, FACE - 0.6, 2.0, m, arts["tdz"][0], 0.6, 0.7, 40))
    button = block("fdeject", x1 - 24.3, x1 - 11.7, y - 1.6, y + 3, 450.9, 455.3, m["driveb"], 0.6, 2)
    return out, [button]


def sill(m):
    """Sloping ledge under the blanks: the Standby button at the left, a small opening at the right."""
    k = m["bay"]
    a, b = (14.0, 361.6), (7.2, 338.0)
    rows = [[(x, FACE + 3, a[1]) for x in (-DRIVE_X, 0, DRIVE_X)], [(x, *a) for x in (-DRIVE_X, 0, DRIVE_X)]]
    rows += [[(x, *b) for x in (-DRIVE_X, 0, DRIVE_X)], [(x, b[0] + 0.8, 311.0) for x in (-DRIVE_X, 0, DRIVE_X)]]
    out = [grid("sill", rows, k, (0, -1, 0.3), angle=20)]
    lean = math.degrees(math.atan2(a[0] - b[0], a[1] - b[1]))
    mid = (-58.0, (a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    ring = dim.oval("ring", 0, 0, 11.6, 6.6, 0.3, 0.9, m, (*m["uv"]["ring"], *m["uv"]["ring"]), 0.0, 0.4, 28)
    key = dim.oval("standby", 0, 0, 10.4, 5.4, 0.0, 1.9, m, (*m["uv"]["standby"], *m["uv"]["standby"]), 0.6, 0.7, 28)
    mark = [block("mark", -0.35, 0.35, -2.7, -2.0, -2.0, 2.0, m["paper"])]
    circle = [
        [(r * math.cos(math.pi * i / 12), -2.62, r * math.sin(math.pi * i / 12)) for i in range(24)] for r in (3.0, 2.6)
    ]
    mark.append(grid("mark", circle, m["paper"], (0, -1, 0), True))
    slot = block("slot", 34.0, 50.0, -0.15, 0.6, -1.6, 1.6, m["void"], 0.2)
    for ob in (ring, key, *mark):
        geo.move(ob, mid, (-lean, 0, 0))
    geo.move(slot, (0, mid[1], mid[2]), (-lean, 0, 0))
    return [*out, ring, slot], [key, *mark]


def fascia(m):
    """Dark walls beside and above the drives."""
    k = m["bay"]
    out = [
        sheet("cheek", rect(min(s * 73.4, s * 88.4), max(s * 73.4, s * 88.4), 329, 535), [], FACE - 1.5, FACE + 2, k)
        for s in (-1, 1)
    ]
    out.append(sheet("fill_back", rect(-73.6, 73.6, 309, 520), [], FACE + 9, FACE + 10, m["void"], rim=False))
    # the shelf the open door slides over: the front lip of the top sheet
    out.append(block("fill_shelf", -87.0, 87.0, FACE - 1.0, 232.0, 518.6, dim.ROOF - 1.0, m["zinc"]))
    out.append(block("fill_end", -87.0, 87.0, 231.0, 232.0, dim.ROOF - 1.0, 539.0, m["void"]))
    out.append(block("fill_lid", -69.0, 69.0, 9.5, 232.0, 544.6, 545.2, m["void"]))
    return out


__all__ = ["AWAY", "HINGE", "cdrom", "door", "fascia", "floppy", "sill"]
