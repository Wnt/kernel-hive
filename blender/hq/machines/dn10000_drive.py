"""What the flap of the Apollo DN10000 hides: a half-height 5.25-inch floppy drive with its lever, a grey blank under it, a plated shelf.
Read off one photo of the open flap. Sources: dn10000.sources.md."""

import geo

from machines.dim8100_live import tag
from machines.dn10000_dim import DRIVE, FLAP, SEAM, slab

MID = -10.0
X0, X1 = MID - 73.0, MID + 73.0
Z0, Z1 = 502.0, 543.2
PIVOT = (MID - 57.0, DRIVE - 2.0, 535.0)


def drive(m):
    """Front of the drive: open slot along the top, the lever at its left end, a lattice of slits with a green light in it."""
    y, k = DRIVE, m["drive"]
    face = slab("bezel", X0, X1, y, SEAM + 1, Z0, Z1 - 9.0, k, 0.5, 2)
    slits = [
        slab("c", -39.0 + 11.2 * i, -30.0 + 11.2 * i, y - 2, y + 2.4, z, z + 2.0, None)
        for i in range(8)
        for z in (517.0, 520.8, 524.6)
    ]
    geo.cut(face, slits, m["void"])
    out = [face]
    out.append(slab("bezel", X0, MID - 64, y + 0.4, SEAM + 1, Z1 - 9.2, Z1, k, 0.4, 1))
    out.append(slab("bezel", X1 - 3, X1, y + 0.4, SEAM + 1, Z1 - 9.2, Z1, k, 0.4, 1))
    out.append(slab("throat", MID - 64, X1 - 3, SEAM - 1.0, SEAM + 1, Z1 - 9.2, Z1, m["void"]))
    out.append(slab("lip", MID - 64, X1 - 3, y + 0.6, SEAM + 1, Z1 - 0.8, Z1, m["dark"]))
    # lever: turned down across the slot it holds the diskette
    x, _y, z = PIVOT
    hub = geo.cylinder("hub", 4.6, y - 1.5, y + 3, "y", k, (x, z), 16, 0.4)
    arm = slab("lever", x - 5.0, x + 5.0, y - 5.2, y - 1.4, Z0 + 1.5, Z1 - 2.0, k, 1.0, 2)
    out += tag("lever_floppy", hub, arm)
    out.append(slab("lamp_frame", 30.4, 38.6, y - 0.2, y + 2, 517.6, 526.0, m["void"], 0.2, 1))
    out += tag("lamp_floppy", slab("lens", 31.4, 37.6, y - 0.5, y + 1, 518.8, 524.8, m["lens_floppy"], 0.3, 2))
    return out


def bay(m):
    """The rest of the opening: blank panel, shelf, the metal that shows at both sides."""
    y, (a, b, z0) = DRIVE, FLAP
    out = [
        slab("blank", X0, X1, y + 1.0, SEAM + 1, 467.0, Z0 - 0.8, m["drive"], 0.4, 1),
        slab("shelf", a + 0.2, b - 0.2, y - 8, SEAM + 1, 462.0, 463.2, m["zinc"]),
        slab("shelf", a + 0.2, b - 0.2, y - 8, y - 6.8, z0 + 4, 463.0, m["zinc"]),
        slab("cheek", a + 0.1, a + 1.3, y - 6, SEAM + 1, 463, 544, m["zinc"]),
        slab("cheek", b - 1.3, b - 0.1, y - 6, SEAM + 1, 463, 544, m["zinc"]),
        geo.cylinder("stud", 5.0, y - 9.4, y - 7.6, "y", m["steel"], (MID, 451.0), 14, 0.6),
    ]
    out += [slab("shelf_slot", q - 0.7, q + 0.7, y - 8.2, y - 7, 446, 458, m["void"]) for q in (MID - 34, MID + 30)]
    return out
