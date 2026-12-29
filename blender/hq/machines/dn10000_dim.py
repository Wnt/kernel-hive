"""Measures shared by the files of the Apollo DN10000 (Domain Series 10000, 1988). Millimetres; origin on the floor under the middle of
the cabinet, front -Y, +X to the right as seen from the front.

The outline is the maker's 20 x 29 x 24 1/2 inches. Places on it were read off four photos whose cameras were solved together against
that outline (dn10000.sources.md)."""

import geo

HALF, H = 254.0, 622.0
FRONT, REAR = -368.5, 368.5
SHEET = 312.0  # outer face of the rear sheet; the hood of the fans stands behind it
SEAM = -328.0  # joint between the plastic front and the painted covers
BACK = 315.0  # rear edge of the covers
FOOT = 42.0  # lower edge of front and side panels; casters carry it
SPLIT = 453.6  # joint between the upper lids and the lower side panels
GRILLE_TOP, PITCH, GAP, DEEP = 545.0, 15.3, 7.2, 14.0  # louvres: 32 grooves from here down
BROW_Z, BROW_Y = 563.0, -335.0  # the brow slopes from the front at this height to this depth at the top
POST, EDGE = 180.0, 197.0  # right end of the louvres; where the front meets the chamfer
FLAP = (-90.0, 72.0, GRILLE_TOP - 7 * PITCH)  # floppy flap: left, right, lower edge
DRIVE = FRONT + 34.0  # face of the floppy drive behind it
HANDLE = (SEAM + 2.0, -293.0, SPLIT, 566.0)  # black grip in the front lower corner of a lid: y, y, z, z
SLOPE = (BROW_Y - FRONT, H - BROW_Z)
LONG = (SLOPE[0] ** 2 + SLOPE[1] ** 2) ** 0.5


def brow(x, s, out=0.0):
    """Point on the sloping brow: x, s mm up the slope from its foot, `out` mm off its face."""
    dy, dz = SLOPE[0] / LONG, SLOPE[1] / LONG
    return x, FRONT + dy * s - dz * out, BROW_Z + dz * s + dy * out


def groove(i):
    """Upper edge of groove i, counted from the top."""
    return GRILLE_TOP - PITCH * i


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)
