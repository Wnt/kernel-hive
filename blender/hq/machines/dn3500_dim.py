"""Measures shared by the files of the Apollo DN3500 (Domain Series 3500, 1989). Millimetres; origin on the desk top, front -Y, +X to the
right as seen from the front, as the hall's desk machines stand. The outline is the maker's 531 x 169 x 437; places on the front and the
rear were read off two photos whose cameras were solved against it (dn3500.sources.md)."""

import geo

HALF, H = 265.5, 169.0
FRONT, BACK = -150.0, 287.0
SHEET = 284.0  # outer face of the rear sheet: the cover stands 3 mm past it
SEAM = FRONT + 27.5  # joint between the plastic front and the painted cover
FLOOR = 8.0  # under side of the chassis; the feet carry it
PITCH, BAR, LIP0 = 12.74, 6.6, 163.6  # louvre: pitch, height of a bar, lower edge of the top one
GROOVE, WRAP = 9.0, 13.5  # how deep a groove is, how far it runs round the corner
BLOCK = -85.4  # right end of the short louvre
PANEL = (-79.0, 84.2, 99.9)  # badge panel: left, right, lower edge
WINDOW = (85.3, 226.0, 108.5, 147.5)  # floppy opening
BADGE = (-34.4, 4.2, 107.7, 146.0)
LAMP_X, LAMP_Z, LAMP_STEP = (48.0, 59.3), 139.6, 6.35
DRIVE = FRONT + 5.2  # face of the floppy drive
# rear
FAN1, FAN2 = (133.0, 102.0), (-20.4, 93.8)
BAY = (62.0, -65.0, 14.0, 45.0)
SLOTS = (-74.0, -235.0, 28.0, 121.4)
CARD = 263.0  # outer face of the card brackets
IO = 263.0  # plate with P1, P2 and the switches
P1, P2 = (-57.0, 34.2), (-16.5, 30.5)
OUTLET, INLET, SWITCH = (205.0, 30.0), (149.7, 30.3), (104.0, 29.6)


def slot(n):
    """Middle of slot n; slot 7 stands nearest the fan."""
    return -145.2 - 20.32 * (5 - n)


def slab(name, x0, x1, y0, y1, z0, z1, mat, r=0.0, seg=1):
    (x0, x1), (y0, y1), (z0, z1) = sorted((x0, x1)), sorted((y0, y1)), sorted((z0, z1))
    return geo.box(name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, z0), mat, r, seg)
